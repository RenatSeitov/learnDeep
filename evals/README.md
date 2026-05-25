# Evals

Eval runner для регрессионных тестов промптов. Гейт в CI на изменения в `/prompts/`.

## Как это работает

1. Каждый промпт имеет `eval_set.jsonl` (golden examples)
2. Runner запускает промпт на всех примерах, сравнивает с expected
3. Считает aggregate score (accuracy, grounding score, etc.)
4. Сравнивает с baseline предыдущей версии
5. Если регрессия > 5% — fail

## Запуск локально

```bash
# Один промпт
$ uv run python evals/runner.py --task explain_concept --version v3

# Все промпты
$ uv run python evals/runner.py --task all

# С verbose output
$ uv run python evals/runner.py --task explain_concept --version v3 --verbose

# Сравнить с baseline (предыдущая версия)
$ uv run python evals/runner.py --task explain_concept --baseline v2
```

## Метрики

| Метрика | Что меряет | Threshold |
|---|---|---|
| `accuracy` | % примеров где expected совпадает | ≥0.85 для production prompts |
| `grounding_score` | avg embedding similarity к источнику | ≥0.7 для tutor responses |
| `hallucination_rate` | % ответов с claim'ами не из источника | <2% |
| `citation_coverage` | % фактических claims со ссылкой | ≥95% |
| `output_validity` | % выходов прошедших schema validation | 100% (или fail) |
| `latency_p95` | p95 LLM latency (информационно) | — |
| `cost_per_run` | $ cost средний на пример | информационно |

Какие метрики применимы — зависит от задачи. См. `prompts/<task>/eval_set.jsonl` для expected fields.

## Структура eval примера

```json
{
  "id": "ex_001",
  "description": "Тестируем понимание discriminant",
  "input": {
    "course_id": "test_course_1",
    "query": "что такое discriminant"
  },
  "context": {
    "chunks": [
      {"fragment_id": "frag_47_1", "page": 47, "text": "Дискриминант квадратного уравнения..."}
    ]
  },
  "expected": {
    "contains_phrases": ["дискриминант", "квадратное уравнение"],
    "must_cite_pages": [47],
    "must_not_hallucinate": true,
    "min_grounding_score": 0.7,
    "must_not_contain": ["извини, не знаю"],
    "max_length_words": 300
  }
}
```

## Добавление новых примеров

Расширение eval-набора — постоянная работа AI/Prompt + QA agents.

Источники:
1. **User feedback queue:** «этот ответ неверный» → ручное review → новый пример
2. **Production logs:** аномальные ответы в Langfuse → новый пример
3. **Adversarial test cases:** edge cases, придуманные руками
4. **Регрессии после смены модели:** если новый Claude хуже на конкретном кейсе — пример

## CI

`/.github/workflows/ci-evals.yml` запускает runner на каждом PR, изменяющем `/prompts/` или `/api/ai/`.

Результат публикуется как comment в PR:

```
🧪 Eval Results

✅ topic_extraction v3: 0.91 (baseline 0.87, +0.04)
✅ explain_concept v4: 0.89 (baseline 0.85, +0.04)
❌ tutor_chat v2: 0.78 (baseline 0.84, -0.06) — REGRESSION
```

## Ключевые ссылки

- [Prompts CLAUDE.md](../prompts/CLAUDE.md)
- [AI/Prompt CLAUDE.md](../api/ai/CLAUDE.md)
- [ADR-0002: Anti-hallucination](../docs/adrs/0002-anti-hallucination.md)
- [`runner_template.py`](runner_template.py) — скелет, который полным реализуется в Phase 0 W3
