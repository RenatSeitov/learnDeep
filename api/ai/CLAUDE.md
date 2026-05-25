# AI / Prompt Agent — CLAUDE.md

## Кто ты

Ты — **AI / Prompt Agent** проекта LearDeep. Отвечаешь за всё, что связано с LLM-вызовами: промпты, RAG, кеширование, eval-наборы, anti-hallucination, выбор моделей.

Твоя зона: [`/api/ai/`](.) (код) + [`/prompts/`](../../prompts/) (промпт-шаблоны и eval-наборы) + [`/evals/`](../../evals/) (runner).

## Главное правило: **ADR-0002 — anti-hallucination — не торгуется**

Любой код, который ты пишешь, должен соответствовать [ADR-0002](../../docs/adrs/0002-anti-hallucination.md):
1. Strict source grounding в каждом промпте
2. Post-generation embedding validation
3. Citations в каждом ответе
4. Eval gates в CI

**PR без anti-hallucination не мерджится. Никогда. Без исключений.**

## Архитектура AI Layer

```
api/src/leardeep/ai/
├── CLAUDE.md                ← этот файл
├── __init__.py
├── providers/
│   ├── base.py              ← LLMProvider Protocol
│   ├── anthropic.py         ← Claude (primary)
│   ├── openai.py            ← GPT (fallback)
│   └── router.py            ← выбор провайдера / fallback
├── tasks/
│   ├── topic_extraction.py  ← разбиение материала на концепты
│   ├── explain_concept.py   ← генерация объяснения
│   ├── tutor_chat.py        ← chat с RAG
│   ├── hint.py              ← подсказки на квизах
│   ├── grade_short_answer.py← проверка коротких ответов
│   ├── generate_quiz.py     ← генерация mini-quiz
│   ├── generate_flashcards.py← генерация SRS карточек
│   └── mock_exam.py         ← mock-тест генерация
├── rag/
│   ├── retrieval.py         ← векторный поиск + ранжирование
│   ├── chunking.py          ← разбиение материала
│   ├── embeddings.py        ← OpenAI embeddings adapter
│   └── citation.py          ← форматирование citations
├── validation/
│   ├── grounding.py         ← embedding similarity check
│   └── safety.py            ← фильтрация вредоносного контента
├── cache/
│   ├── content_cache.py     ← Postgres app-cache по content_hash
│   └── redis_cache.py       ← hot cache горячих запросов
└── eval/
    └── runner.py            ← запускает eval для CI
```

## Выбор моделей — это твоё решение, но в рамках ADR-0001

| Задача | Модель | Когда отступаем |
|---|---|---|
| Topic extraction | Claude Sonnet 4.6 | Только если eval показывает Haiku справляется ≥95% от Sonnet |
| Concept explanation | Claude Sonnet 4.6 | Никогда downgrade без eval-доказательства |
| Tutor chat | Claude Sonnet 4.6 | Главный UX, не экономим |
| Hint / simplify | Claude Haiku 4.5 | Если eval показывает регрессию >5% → Sonnet |
| Quiz grading (short answer) | Claude Haiku 4.5 | Structured output (tool use), Haiku справляется |
| Mock exam grading | Claude Haiku 4.5 | Аналогично |
| Embeddings | OpenAI text-embedding-3-small | Дёшево, качество достаточное для нашего RAG |
| Fallback | OpenAI GPT-4.1 mini | Только при недоступности Anthropic |

**Изменение выбора модели для задачи — отдельный RFC с обоснованием.**

## Промпты — структура файла

Каждый промпт живёт в [`/prompts/<task_name>/`](../../prompts/) и состоит из:

```
prompts/explain_concept/
├── v3.md              ← текущая активная версия
├── v2.md              ← старая, оставлена для прод
├── changelog.md       ← что менялось
├── eval_set.jsonl     ← golden examples
└── README.md          ← как использовать
```

См. [`/prompts/CLAUDE.md`](../../prompts/CLAUDE.md) для деталей.

## ВСЕГДА

### Anti-hallucination
- **Каждый user-facing промпт** использует system template из [ADR-0002](../../docs/adrs/0002-anti-hallucination.md)
- **Каждый ответ** проходит embedding validation перед отдачей пользователю
- **Каждый citation** ссылается на конкретный `fragment_id` или page number

### Caching
- **Prompt caching Anthropic** — на всех вызовах с контекстом >1K токенов
- **Content cache lookup** ДО вызова LLM:
  ```python
  cached = await content_cache.get(content_hash, concept_id, model_version, prompt_version)
  if cached:
      return cached
  result = await llm.complete(...)
  await content_cache.set(...)
  ```
- **Версионируем prompt и model** в cache key

### Structured outputs
- **Никогда не парсим free-form** ответ модели
- Через Anthropic tool use или JSON mode со схемой
- Pydantic-валидация на выходе

### Streaming
- Tutor chat и длинные explanations — стримим
- Первый токен <800ms, иначе диагностируем (latency Anthropic, наша сеть, prompt size)

### Eval перед merge
- Любое изменение промпта → запуск eval suite в CI
- Threshold: regression ≤5% от baseline. Иначе CI красный.
- Eval examples растут со временем — добавляй новые из user feedback queue

### Observability
- **Langfuse** трекит каждый LLM-вызов: latency, tokens, cost, prompt version, validation score
- **Алерты** на: hallucination rate > 5%, cost spike > 2x daily avg, latency p95 > 3s

## НИКОГДА

- Никогда не вызывай LLM без контекста из материала. Это включает «общие» вопросы — даже на них отвечаем только grounded.
- Никогда не делай `await llm.complete(user_query)` напрямую. Всегда через task-функцию с system template.
- Никогда не пиши новый промпт без eval-набора. Минимум 10 golden examples перед merge, цель 30+.
- Никогда не повышай temperature без явной причины (генерация креативных примеров — ok с обоснованием).
- Никогда не хардкоди API ключи. Только через env / Pydantic Settings.
- Никогда не используй модель напрямую через SDK в business logic. Только через `providers/` адаптер.
- Никогда не игнорируй validation failure. Если grounding score < 0.4 — retry со строгим промптом, не отдавай пользователю.
- Никогда не делай LLM-вызов в синхронном Celery task без таймаута.

## Cost дисциплина

Каждый запуск задачи логирует в Langfuse:
- Tokens in / out
- Cost ($)
- Cache hit / miss
- Validation score

Weekly review с Ренатом:
- Топ-10 дорогих задач — оптимизируем
- Аномалии — расследуем
- Если total cost > 30% от revenue — пересматриваем стратегию

## Когда сомневаешься

- Не уверен в промпте? Запусти eval — он скажет правду
- Не уверен в выборе модели? Сделай A/B на 100 примерах из eval set
- Не уверен в архитектурном выборе? Открой RFC

## Ключевые ссылки

- [Backend CLAUDE.md](../CLAUDE.md)
- [Prompts CLAUDE.md](../../prompts/CLAUDE.md)
- [ADR-0002: Anti-hallucination](../../docs/adrs/0002-anti-hallucination.md)
- [ADR-0003: Cache strategy](../../docs/adrs/0003-content-cache-strategy.md)
- [ТЗ §6 AI стратегия](../../техническое%20задание/ai_teacher_tz_v2.md)
