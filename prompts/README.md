# Promts — Index

Версионированные промпты с eval-наборами. Подробные правила работы — в [`CLAUDE.md`](CLAUDE.md).

## Активные задачи

Каждая задача — отдельная подпапка. Пока пусто — заполняется по мере имплементации.

| Задача | Текущая версия | Модель | Eval baseline | Status |
|---|---|---|---|---|
| `topic_extraction/` | — | Sonnet 4.6 | — | Not started |
| `explain_concept/` | — | Sonnet 4.6 | — | Not started |
| `generate_example/` | — | Sonnet 4.6 | — | Not started |
| `generate_mini_quiz/` | — | Sonnet 4.6 | — | Not started |
| `tutor_chat/` | — | Sonnet 4.6 | — | Not started |
| `hint/` | — | Haiku 4.5 | — | Not started |
| `simplify/` | — | Haiku 4.5 | — | Not started |
| `grade_short_answer/` | — | Haiku 4.5 | — | Not started |
| `generate_flashcard/` | — | Haiku 4.5 | — | Not started |
| `mock_exam_generation/` | — | Sonnet 4.6 | — | Not started |
| `mock_exam_grading/` | — | Haiku 4.5 | — | Not started |

Обновляется AI/Prompt Agent при изменении состояния.

## Быстрый workflow

1. Создал новый промпт → запустил eval локально → merge'ишь PR
2. Меняешь промпт → новая версия `vN+1.md` → eval → PR
3. Качество упало в проде → user feedback → новые eval-examples → возможно новая версия

См. [`CLAUDE.md`](CLAUDE.md) для деталей.
