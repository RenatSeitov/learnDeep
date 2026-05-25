# Prompts — CLAUDE.md

## Что это

Версионированные промпты + golden eval-наборы для каждой задачи LLM. Это **главный артефакт качества** продукта. Изменения здесь напрямую влияют на пользовательский опыт.

## Кто работает с этой папкой

- **AI / Prompt Agent** — главный owner. Создаёт, версионирует, eval'ит.
- **QA Agent** — расширяет eval-наборы из user feedback queue.
- **Architect Agent** — пишет RFC при добавлении нового типа задачи.

## Структура одной задачи

```
prompts/<task_name>/
├── README.md          ← описание задачи, как её вызывать
├── changelog.md       ← история изменений промпта
├── vN.md              ← активная версия (highest N)
├── vN-1.md            ← предыдущая (для постепенной миграции)
└── eval_set.jsonl     ← golden examples с ожидаемыми результатами
```

Пример для `topic_extraction`:
```
prompts/topic_extraction/
├── README.md
├── changelog.md
├── v3.md              ← текущая
├── v2.md              ← старая (если ещё в проде)
└── eval_set.jsonl
```

## Формат vN.md

```markdown
---
version: 3
task: explain_concept
model: claude-sonnet-4-6
model_alternatives: [claude-sonnet-4-5]  # совместимо
temperature: 0.3
max_tokens: 2000
cache_control: true
created: 2026-05-25
author: AI/Prompt Agent
eval_baseline_score: 0.87
---

# System
[Системный промпт. Включает anti-hallucination template из ADR-0002]

# User template
[Шаблон с плейсхолдерами {placeholder_name}]

# Output schema (если structured)
```json
{
  "type": "object",
  "properties": { ... }
}
```

# Notes
- Особенности использования
- Известные edge cases
```

## Формат eval_set.jsonl

Каждая строка — один пример:

```jsonl
{"id": "ex_001", "input": {"course_id": "...", "query": "что такое discriminant"}, "context": {"chunks": [...]}, "expected": {"contains_phrases": ["discriminant", "квадратное уравнение"], "must_cite_pages": [47], "must_not_hallucinate": true, "min_grounding_score": 0.7}}
{"id": "ex_002", "input": {...}, "context": {...}, "expected": {...}}
```

**Минимум 30 примеров на промпт перед merge.** Цель — 50+.

Источники примеров:
1. Manually собранные на стадии разработки промпта
2. User feedback queue (когда пользователь жмёт «неверный ответ»)
3. Edge cases от QA Agent
4. Регрессии после обновления модели

## Версионирование

### Когда новая версия (vN+1)?

- Изменение system prompt
- Изменение user template structure
- Изменение output schema
- Смена модели (если меняет behavior)

### Когда НЕ новая версия?

- Опечатки в комментариях / docstrings
- Refactor вызывающего кода без изменения промпта
- Добавление новых eval examples

### Lifecycle

```
Draft  → выбрана baseline, eval запущен локально
        ↓
Active → новая версия активна в production
        ↓
Deprecated → старая версия, но ещё используется для миграции
        ↓
Retired → удалена из кода (но файл остаётся в репо для истории)
```

## Eval workflow

```bash
# Локально перед PR
$ python evals/runner.py --task explain_concept --version v3

# В CI (автоматически на изменения в prompts/)
$ python evals/runner.py --task all --baseline previous_version

# Результат
✓ topic_extraction v3: 0.91 (baseline 0.87, +0.04) ✅
✓ explain_concept v4: 0.89 (baseline 0.85, +0.04) ✅
✗ tutor_chat v2: 0.78 (baseline 0.84, -0.06) ❌ REGRESSION
```

Gate: **regression ≤5% от baseline**. Иначе CI красный.

## ВСЕГДА

- **Anti-hallucination template** из ADR-0002 в каждом user-facing промпте
- **Минимум 30 eval examples** перед merge нового промпта
- **changelog.md обновляется** при каждой новой версии (что меняется и зачем)
- **README.md** для каждой задачи объясняет как вызывать и какие inputs
- **Семантические placeholders** (`{user_query}`, `{material_chunks}`), не позиционные

## НИКОГДА

- Никогда не редактируй активную версию `vN.md`. Создавай `vN+1.md`.
- Никогда не удаляй `eval_set.jsonl` примеры. Только добавляй или помечай как `deprecated: true`.
- Никогда не merge'и без зелёного eval-гейта.
- Никогда не пишем промпты без указания версии модели (она важна — поведение меняется между моделями).
- Никогда не используй reasoning'/internal thoughts на русском когда output должен быть на русском — модель путается.

## Начальные задачи (создать в W2 Phase 0)

Список задач, для которых нужны промпты v1 + eval-наборы:

1. **`topic_extraction`** — разбиение материала на концепты
2. **`explain_concept`** — генерация объяснения концепта
3. **`generate_example`** — пример к объяснению
4. **`generate_mini_quiz`** — 1 проверочный вопрос
5. **`tutor_chat`** — главный chat
6. **`hint`** — подсказка на квизе (Haiku)
7. **`simplify`** — переписать объяснение проще
8. **`grade_short_answer`** — проверка короткого ответа (Haiku, structured)
9. **`generate_flashcard`** — SRS карточка для концепта
10. **`mock_exam_generation`** — пакет IELTS-задач
11. **`mock_exam_grading`** — оценка mock exam

Каждая в отдельной подпапке. Создаются по мере имплементации соответствующих фич, не все сразу.

## Ключевые ссылки

- [AI/Prompt CLAUDE.md](../api/ai/CLAUDE.md)
- [ADR-0002: Anti-hallucination](../docs/adrs/0002-anti-hallucination.md)
- [Eval runner](../evals/runner_template.py)
