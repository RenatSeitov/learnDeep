---
id: T-0001-07
rfc: RFC-0001
role: fe
status: todo
priority: P0
depends_on: [T-0001-05, T-0001-06]
---

# T-0001-07: PostHog инструментация onboarding-воронки

**RFC:** [RFC-0001 → раздел «Telemetry»](../rfcs/0001-onboarding-flow.md)

## Контекст

Без инструментации мы не можем измерить целевую воронку из [ТЗ §11.2](../../техническое%20задание/ai_teacher_tz_v2.md#112-activation-funnel-бенчмарки-целевые) и не сможем определить drop-off > 20% по шагам.

## Скоуп

**Входит:**
- 5 events с правильными props (см. acceptance).
- Идентификация юзера (`posthog.identify(user_id)`) сразу после auth.
- Dashboard в PostHog dev-проекте с воронкой из 6 шагов.
- Проверка через PostHog Capture-debugger.

**Не входит:**
- BE-side события (бэк не шлёт PostHog в этом RFC).
- Sentry breadcrumbs — отдельный тикет в общей observability-эпике.

## Acceptance criteria

- [ ] Event `onboarding_started` — отправляется при загрузке `/sign-up`. Props: `{ source: 'landing'|'direct', referrer }`.
- [ ] Event `onboarding_step_completed` — на каждом successful submit. Props: `{ step: 'auth'|'exam'|'date'|'minutes'|'source', ms_since_step_start: number }`.
- [ ] Event `onboarding_source_chosen` — при клике на demo/upload. Props: `{ source: 'demo'|'upload' }`.
- [ ] Event `onboarding_completed` — отправляется на странице сессии после первой загрузки концепта. Props: `{ total_ms, source: 'demo'|'upload' }`.
- [ ] Event `onboarding_abandoned` — на `beforeunload` если `step != 'done'`. Props: `{ last_step }`. Использовать `sendBeacon`.
- [ ] `posthog.identify(user_id)` вызывается сразу после Clerk-auth, до первого ивента, идущего с авторизованной сессии.
- [ ] Voronka-дашборд в PostHog dev-проекте создан и сохранён, ссылка приложена в PR description.
- [ ] Все events видны в Capture-debugger при ручной прогонке flow (скриншоты в PR).
- [ ] TS strict, type-safe wrapper для PostHog (нельзя послать event с произвольным именем).

## Definition of Done

- [ ] Все acceptance criteria выполнены.
- [ ] Coverage wrapper-кода ≥80%.
- [ ] Никаких PII в props events (email/имя не отправляются).
- [ ] CI зелёный.
- [ ] Ревью QA agent + approve Ренат.

## Зависит от

- [T-0001-05](0001-05-fe-onboarding-pages.md), [T-0001-06](0001-06-fe-clerk-consent.md) — страницы существуют.
