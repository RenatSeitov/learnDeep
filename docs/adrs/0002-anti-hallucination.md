# ADR-0002: Anti-hallucination протокол

**Status:** Accepted
**Date:** 2026-05-22
**Deciders:** Renat + Architect Agent

## Context

Главное конкурентное преимущество LearDeep перед ChatGPT — **AI не выдумывает за пределами материала пользователя**. Это позиция NotebookLM, и она критична для доверия аудитории (взрослые self-learners, которые готовятся к экзаменам и не могут учиться на неверной информации).

Без явного протокола AI-агентам легко срезать углы: написать промпт «ответь на вопрос», получить вроде-работающий ответ, отгрузить. Через месяц обнаружим, что 15% ответов содержат фактические ошибки → потеря пользователей.

Этот ADR — **не торгуемое требование**. Любой PR, нарушающий протокол, отклоняется.

## Decision

### 1. System prompt template (обязательный)

Каждый промпт, отвечающий пользователю по контенту, использует этот шаблон (адаптированный под задачу):

```
Ты — AI-наставник пользователя по материалу: [TITLE].

КРИТИЧЕСКИ ВАЖНО:
- Отвечай ТОЛЬКО на основе предоставленных фрагментов материала ниже.
- Если ответа в материале НЕТ — честно скажи: «В твоём материале этого нет. Хочешь, чтобы я добавил это как открытый вопрос?»
- Каждый фактический claim должен ссылаться на конкретный fragment_id или страницу.
- Никогда не придумывай факты, даты, имена, формулы.
- Если пользователь спрашивает мнение или интерпретацию — отвечай, но помечай это как [интерпретация].

КОНТЕКСТ ИЗ МАТЕРИАЛА:
[chunks с fragment_ids]

ВОПРОС ПОЛЬЗОВАТЕЛЯ:
[query]
```

### 2. Post-generation validation (обязательная)

После каждого ответа AI запускается embedding-based проверка:

```python
similarity = cosine(embed(answer), embed(source_chunks))

if similarity < 0.4:
    # Возможная галлюцинация — перегенерируем с более строгим промптом
    regenerate_with_strict_prompt()
elif similarity < 0.6:
    # Помечаем для weekly eval review
    log_to_review_queue(answer, source_chunks)
    return answer
else:
    return answer
```

Точные thresholds калибруются на eval-наборе и могут меняться. Изменения порогов — через PR с обоснованием.

### 3. Citation requirements

Каждый ответ AI содержит блок:
```
Источник: стр. 47, 89, 102
```

Клик по странице открывает PDF на этой странице в split view. Это **визуальное доказательство** для пользователя, что AI не выдумывает.

### 4. User feedback loop

На каждом сообщении AI — кнопка «Этот ответ неверный». Все «red flag» ответы:
- Логируются в Langfuse с full context
- Попадают в weekly eval review
- Используются для расширения eval-набора

### 5. Eval gates в CI

Перед merge любого изменения промпта:
```
1. Запускается eval runner на golden set (≥30 примеров на промпт)
2. Сравнивается accuracy / hallucination rate с baseline
3. Если регрессия > 5% — CI красный, merge заблокирован
```

### 6. Запрещённые паттерны

```python
# ❌ НИКОГДА
response = await llm.complete(f"Ответь на вопрос: {user_query}")

# ❌ НИКОГДА — без контекста из материала
response = await llm.complete(messages=[
    {"role": "system", "content": "Ты — учитель IELTS"},
    {"role": "user", "content": user_query}
])

# ✅ ВСЕГДА
chunks = await rag.retrieve(user_query, course_id, top_k=5)
response = await llm.complete(
    messages=build_grounded_messages(
        system_template=ANTI_HALLUCINATION_SYSTEM,
        material_chunks=chunks,
        user_query=user_query,
    )
)
validated_response = await validate_grounding(response, chunks)
return validated_response
```

## Consequences

### Что это даёт
- **Доверие пользователей** — главное конкурентное преимущество
- **Защита от деградации** — eval gates ловят регрессии до прода
- **Юридическая защита** — мы можем доказать, что не вводили пользователя в заблуждение (audit trail в Langfuse)

### Что становится труднее / дороже
- **Стоимость +10–15%:** валидация embeddings, retry на низкой similarity
- **Latency +200–400ms:** на проверку
- **Сложнее ответы на широкие вопросы:** «расскажи в общем про X» — если в материале нет, AI скажет «нет». Это правильно, но может фрустрировать пользователя — нужен хороший UX отказа.
- **Поддержка eval-наборов** — постоянная работа AI/Prompt agent, не разовая

## Alternatives Considered

| Альтернатива | Почему отвергли |
|---|---|
| **Доверять модели «не галлюцинировать» без validation** | Опыт показывает что 5–15% ответов на узких темах содержат ошибки даже с хорошим промптом |
| **Только prompt-based grounding без post-validation** | Промпт может быть проигнорирован модели в 1–5% случаев — нужна страховка |
| **RLHF / fine-tune собственной модели** | Не реалистично для нашего бюджета и сроков |
| **Использовать GPT-4 как «judge»** | Дорого ($0.05 на проверку), и судья тоже может ошибаться. Embedding-based дешевле и детерминированнее. |

## References

- [ТЗ §6.5 Anti-hallucination protocol](../../техническое%20задание/ai_teacher_tz_v2.md)
- [NotebookLM Source Grounding](https://blog.google/technology/ai/notebooklm-google-ai/) — концепция, на которой основан наш подход
- [`prompts/CLAUDE.md`](../../prompts/CLAUDE.md) — правила работы с промптами
- [`api/ai/CLAUDE.md`](../../api/ai/CLAUDE.md) — правила для AI/Prompt agent
