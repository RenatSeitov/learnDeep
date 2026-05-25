---
id: T-0001-04
rfc: RFC-0001
role: be
status: todo
priority: P0
depends_on: []
---

# T-0001-04: Seed-фикстура `ielts-reading-sample`

**RFC:** [RFC-0001 → раздел «Демо-курс»](../rfcs/0001-onboarding-flow.md)

## Контекст

Демо-ветка onboarding должна показать первый концепт за < 1 секунды без LLM-вызовов. Для этого готовим фикстуру с pre-computed контентом и эмбеддингами.

## Скоуп

**Входит:**
- 1 PDF (open licence или собственный, согласованный с Ренатом) — IELTS Reading Sample.
- Скрипт загрузки в R2 под фиксированным ключом `seeds/ielts-reading-sample/source.pdf`.
- Alembic миграция с фикстурой: `source_files`, 5 концептов, `concept_content` для всех 5, `material_chunks` с эмбеддингами.
- `make seed` команда идемпотентна (повторный запуск не дублирует данные).

**Не входит:**
- UI редактирования фикстуры — фикстура read-only.
- Embedding pipeline для пользовательских материалов — отдельный RFC.

## Acceptance criteria

- [ ] PDF добавлен в `seeds/ielts-reading-sample/` репо (или в R2 staging-бакет, путь зафиксирован в README фикстуры).
- [ ] Скрипт `make seed` или `python -m scripts.seed_demo`:
  - Проверяет наличие PDF в R2, заливает если нет.
  - Создаёт записи в БД: 1 `source_files`, 5 `concepts` (с понятными названиями уровней B1–C1), 5 `concept_content` (explanation/example/mini_quiz заполнены), N `material_chunks` с эмбеддингами OpenAI text-embedding-3-small.
  - Идемпотентен: повторный запуск не дублирует и не пересоздаёт.
- [ ] `POST /v1/onboarding/demo` ([T-0001-03](0001-03-be-endpoints-onboarding.md)) использует эту фикстуру и возвращает курс за p95 ≤ 500ms.
- [ ] README фикстуры (`seeds/ielts-reading-sample/README.md`): источник PDF, лицензия, как обновлять, какие 5 концептов.
- [ ] Smoke-тест: после `make seed` существует курс с `is_demo_seed = true` и 5 concept_content записями с непустыми `explanation_md`.

## Definition of Done

- [ ] Все acceptance criteria выполнены.
- [ ] Coverage скрипта ≥80%.
- [ ] mypy strict, ruff чисто.
- [ ] Лицензия PDF подтверждена Ренатом письменно (комментарий в PR).
- [ ] Ревью QA agent + approve Ренат.
