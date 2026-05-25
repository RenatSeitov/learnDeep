---
id: T-0001-02
rfc: RFC-0001
role: be
status: todo
priority: P0
depends_on: [T-0001-01]
---

# T-0001-02: Миграция Alembic — users (onboarding_step, consent)

**RFC:** [RFC-0001 → раздел «Изменения БД»](../rfcs/0001-onboarding-flow.md)

## Контекст

Расширяем таблицу `users` полями для прохождения onboarding и фиксации consent на трансграничную передачу. Эти поля используются [T-0001-03](0001-03-be-endpoints-onboarding.md) и [T-0001-06](0001-06-fe-clerk-consent.md).

## Скоуп

**Входит:**
- Alembic-миграция up/down.
- SQLAlchemy 2.x async модель `User` обновляется новыми колонками.
- Unit-тест миграции на testcontainers Postgres.

**Не входит:**
- Backfill для существующих юзеров — на момент миграции prod пустой.
- Endpoints — отдельный тикет.

## Acceptance criteria

- [ ] Миграция добавляет колонки:
  - `onboarding_step text NOT NULL DEFAULT 'exam'` с CHECK constraint `('exam','date','minutes','source','done')`.
  - `consent_cross_border_at timestamptz` (nullable).
  - `consent_version text` (nullable).
- [ ] `users.target_exam`, `users.exam_date`, `users.daily_minutes_goal` существуют (если уже есть в базовой миграции из ТЗ §7 — оставить как есть; если нет — добавить как nullable).
- [ ] `downgrade()` корректно откатывает все изменения.
- [ ] Модель `User` в `api/models/user.py` обновлена, типы strict mypy.
- [ ] Тест: применить миграцию → INSERT юзера без consent-полей → значения по умолчанию корректны → downgrade → колонки исчезли.
- [ ] Миграция не приводит к долгому write-lock на ≥1M rows (валидация через комментарий в коде или EXPLAIN-замечание).

## Definition of Done

- [ ] Все acceptance criteria выполнены.
- [ ] mypy strict зелёный, ruff чисто.
- [ ] Coverage нового кода ≥80%.
- [ ] Ревью QA agent + approve Ренат.

## Зависит от

- [T-0001-01](0001-01-architect-adr-data-residency.md) — нужен `consent_version` string из ADR-0006.
