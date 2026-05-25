# ADR-0003: Стратегия кэширования контента

**Status:** Accepted
**Date:** 2026-05-22
**Deciders:** Renat + Architect Agent

## Context

LLM API — основная статья операционных расходов LearDeep (60–70% costs). При ARPU ₽7900 на Sprint и Sonnet pricing нужна агрессивная стратегия кэширования, чтобы держать gross margin ≥85%.

Кроме экономики, кэш улучшает latency: повторные запросы возвращаются за <100ms вместо 2–5s генерации.

Особенность LearDeep: **многие пользователи готовятся к IELTS по одним и тем же официальным учебникам** (Cambridge IELTS 17/18/19, Official Guide, etc). Это даёт огромный потенциал для cross-user caching.

## Decision

Используем **трёхуровневый кеш**:

### Уровень 1: Anthropic prompt caching (5-минутный TTL)

**Что кэшируем:** длинные стабильные части промпта — системный промпт, материал курса как контекст, история чата.

**Когда включаем:** на всех LLM-вызовах с контекстом >1K токенов. Маркируем cache_control в Anthropic API.

**Экономия:** до 90% на кэш-хитах (Anthropic берёт 10% от обычной цены за cached input tokens).

**Пример:**
```python
messages = [
    {
        "role": "system",
        "content": [
            {"type": "text", "text": SYSTEM_PROMPT, "cache_control": {"type": "ephemeral"}},
            {"type": "text", "text": material_chunks, "cache_control": {"type": "ephemeral"}},
        ]
    },
    {"role": "user", "content": user_query},
]
```

### Уровень 2: Application cache в Postgres (бессрочный)

**Ключевая идея:** **глобальный кеш контента по hash материала**, не привязанный к пользователю.

Если два пользователя загрузили `Cambridge IELTS 17.pdf` (одинаковый content_hash), мы **генерим объяснения концептов один раз** и переиспользуем для обоих.

**Что кэшируем:**
- `concept_content` — explanation, example, mini_quiz_json — ключ `(content_hash, concept_id, model_version, prompt_version)`
- `flashcards` для концепта — ключ `(content_hash, concept_id, model_version, prompt_version)`
- `topic_extraction` результат для всего материала — ключ `(content_hash, model_version, prompt_version)`

**Инвалидация:**
- При смене `model_version` (например, Sonnet 4.6 → 5.0) — не инвалидируем, оставляем старые версии как валидные, новые генерим при следующем запросе
- При смене `prompt_version` — то же

**Эффективность:** На популярных учебниках (top 20 IELTS) ожидаем **60–80% cache hit rate** уже на первой сотне пользователей.

### Уровень 3: Redis hot cache (15 минут)

**Что кэшируем:** результаты типовых tutor-вопросов («что такое X», «объясни Y проще»).

**Ключ:** `hash(course_id + normalized_query)` или embedding-based lookup:
```python
similar = await vector_search_questions(query_embedding, course_id, threshold=0.92)
if similar:
    return cached[similar.id]
```

**Эффективность:** На второй неделе работы тьютор увидит, что 30–40% вопросов в курсе повторяются между пользователями.

### Защита от cache poisoning

- Кэшируем только успешные ответы (`validated_response` от anti-hallucination протокола, ADR-0002)
- TTL/invalidation на user-feedback: «этот ответ неверный» → удаляем из кеша + добавляем в eval queue
- Версионирование промптов — старые версии не отдаются новым запросам

## Consequences

### Что это даёт

- **LLM-расход на популярных учебниках падает в 4–6×** vs no-cache
- **Latency повторных запросов <100ms** vs 2–5s генерация
- **Gross margin Sprint остаётся >85%** даже при росте использования
- **Network effects:** чем больше пользователей с одним материалом, тем выше cache hit rate

### Что становится труднее

- **Сложность кода:** трёхуровневый кеш — больше abstraction layers
- **Версионирование:** каждый промпт и модель версионируется, нужен дисциплинированный процесс
- **Storage cost:** Postgres растёт быстрее (но это копейки — несколько GB на тысячи пользователей)
- **Persona drift risk:** если все пользователи получают один и тот же текст объяснения концепта, теряется personalization. **Mitigation:** personalization-слой через AI/Prompt agent — explanation генерится один раз, simplify/example variants — на лету для конкретного пользователя.

## Alternatives Considered

| Альтернатива | Почему отвергли |
|---|---|
| **Только Anthropic prompt cache, без app cache** | Не покрывает 5-минутным TTL разные пользователи разное время — нужен бессрочный |
| **Per-user content cache (не глобальный)** | Теряем главное преимущество — network effects от популярных учебников |
| **Redis для всего** | Дорого хранить большие объяснения бессрочно в RAM; Postgres дешевле и надёжнее для cold storage |
| **Не кэшировать вообще, полагаться на Haiku** | Sonnet даёт ощутимо лучшее качество объяснений; экономия через кеш > экономия через downgrade |

## References

- [ТЗ §6 AI-стратегия](../../техническое%20задание/ai_teacher_tz_v2.md)
- [Anthropic Prompt Caching docs](https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching)
- [ADR-0002: Anti-hallucination](0002-anti-hallucination.md)
