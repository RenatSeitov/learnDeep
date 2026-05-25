---
id: T-0001-10
rfc: RFC-0001
role: qa
status: todo
priority: P0
depends_on: [T-0001-03, T-0001-06]
---

# T-0001-10: Security — consent действительно blocking

**RFC:** [RFC-0001 → раздел «Consent (152-ФЗ)»](../rfcs/0001-onboarding-flow.md)

## Контекст

UI-чекбокс легко обойти (DevTools, прямой API-вызов). 152-ФЗ требует, чтобы PII не обрабатывалась без consent. Бэк должен enforced'ить это независимо от FE.

## Скоуп

**Входит:**
- Pytest integration tests против реального FastAPI app.
- Snyk/Bandit прогон на BE-коде.
- Проверка двойного POST consent (race condition).

**Не входит:**
- Penetration testing внешним подрядчиком — Phase 2.
- Аудит Clerk-конфигурации — отдельный тикет в security-эпике.

## Acceptance criteria

- [ ] Тест: `POST /v1/onboarding/profile` без `consent_cross_border=true` → 422 с `application/problem+json`, `type=/errors/consent-required`, `users.consent_cross_border_at` остаётся NULL.
- [ ] Тест: `POST /v1/onboarding/profile` с `consent_cross_border=false` → тоже 422.
- [ ] Тест: `POST /v1/onboarding/demo` без consent в профиле → 403 с понятной ошибкой (не даём создавать курсы без consent).
- [ ] Тест на race: 10 параллельных `POST /v1/onboarding/profile` от одного юзера → только одна запись consent_at, `consent_version` консистентен.
- [ ] Bandit на api/: 0 high/critical.
- [ ] Snyk SCA: 0 high/critical в зависимостях.
- [ ] Логирование: при попытке обхода consent — WARN в Sentry с `user_id` (без PII в payload).

## Definition of Done

- [ ] Все acceptance criteria выполнены.
- [ ] Coverage security-тестов ≥80%.
- [ ] Все security gates в CI зелёные.
- [ ] Approve Ренат.

## Зависит от

- [T-0001-03](0001-03-be-endpoints-onboarding.md) — endpoints для проверки.
- [T-0001-06](0001-06-fe-clerk-consent.md) — FE-flow для smoke.
