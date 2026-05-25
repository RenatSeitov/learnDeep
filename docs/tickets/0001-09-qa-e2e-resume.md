---
id: T-0001-09
rfc: RFC-0001
role: qa
status: todo
priority: P0
depends_on: [T-0001-03, T-0001-05]
---

# T-0001-09: E2E — resume onboarding после закрытия вкладки

**RFC:** [RFC-0001 → раздел «UI flow / Resume-поведение»](../rfcs/0001-onboarding-flow.md)

## Контекст

Resume — ключевая гарантия UX: юзер может закрыть вкладку на любом шаге и вернуться на тот же. Без E2E теста легко регрессировать (например, оптимистично обновляя UI без сохранения в БД).

## Скоуп

**Входит:**
- Playwright spec, проверяющий resume для каждого из 4 шагов.
- testcontainers Postgres для прямой проверки `users.onboarding_step` после каждого submit.

**Не входит:**
- Resume через разные устройства (десктоп → мобильный) — отдельный тикет в Phase 2.

## Acceptance criteria

- [ ] Playwright spec `e2e/onboarding-resume.spec.ts` покрывает 4 кейса:
  1. Юзер прошёл `/onboarding/exam`, закрыл контекст браузера → новая сессия → редирект на `/onboarding/date`. БД: `users.onboarding_step = 'date'`.
  2. То же для `/onboarding/date` → `minutes`.
  3. То же для `/onboarding/minutes` → `source`.
  4. Юзер прямо стучится на `/onboarding/minutes` будучи на шаге `date` → редирект назад на `date`.
- [ ] Каждый кейс проверяет: (а) URL после resume, (б) состояние БД, (в) сохранённые значения профиля доступны на UI.
- [ ] Тест включён в CI matrix.
- [ ] При падении — артефакты Playwright + дамп БД-состояния.

## Definition of Done

- [ ] Все acceptance criteria выполнены.
- [ ] 10 последовательных прогонов в CI зелёные.
- [ ] Approve Ренат.

## Зависит от

- [T-0001-03](0001-03-be-endpoints-onboarding.md) — `GET /v1/onboarding/state`.
- [T-0001-05](0001-05-fe-onboarding-pages.md) — страницы.
