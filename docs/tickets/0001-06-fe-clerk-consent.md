---
id: T-0001-06
rfc: RFC-0001
role: fe
status: todo
priority: P0
depends_on: [T-0001-01, T-0001-03]
---

# T-0001-06: Clerk + consent-чекбокс на `/sign-up`

**RFC:** [RFC-0001 → раздел «Consent (152-ФЗ)»](../rfcs/0001-onboarding-flow.md)

## Контекст

Страница `/sign-up` — единственная точка где собираем consent на трансграничную передачу. Должна быть совместима и с email magic link, и с Google OAuth flow.

## Скоуп

**Входит:**
- Страница `app/(auth)/sign-up/page.tsx` с Clerk-компонентом.
- Consent-чекбокс с текстом из ADR-0006 ([T-0001-01](0001-01-architect-adr-data-residency.md)).
- Логика: submit / OAuth кнопки disabled пока чекбокс не отмечен.
- После успешной auth — `POST /v1/onboarding/profile` (или dedicated `POST /v1/auth/consent`, если решено в [T-0001-03](0001-03-be-endpoints-onboarding.md)) с `consent_cross_border = true` и `consent_version`.
- Редирект на `/onboarding/exam` после сохранения consent.

**Не входит:**
- Sign-in flow (отдельный тикет, не блокирует onboarding).
- Yandex ID (P1, Phase 2).

## Acceptance criteria

- [ ] Чекбокс с текстом из ADR-0006, ссылка на полную политику (placeholder если документ ещё не готов).
- [ ] Magic link CTA и Google OAuth кнопка disabled (визуально и aria-disabled) пока чекбокс не отмечен.
- [ ] При OAuth callback (Google) — если consent не сохранён в БД, юзер попадает на промежуточный экран `/sign-up/consent` (минималистичный, только чекбокс + continue), а не сразу на `/onboarding/exam`.
- [ ] Edge-case: юзер открывает `/sign-up` повторно после auth — редирект на актуальный шаг onboarding из `GET /v1/onboarding/state`.
- [ ] Lighthouse Perf ≥ 90, axe 0 violations.
- [ ] TS strict без `any`.
- [ ] Текст consent версионируется (`consent_version` из конфига, не hardcoded в JSX).

## Definition of Done

- [ ] Все acceptance criteria выполнены.
- [ ] Coverage ≥80%.
- [ ] Playwright spec для consent-blocking flow.
- [ ] CI зелёный.
- [ ] Ревью QA agent + approve Ренат.

## Зависит от

- [T-0001-01](0001-01-architect-adr-data-residency.md) — текст consent.
- [T-0001-03](0001-03-be-endpoints-onboarding.md) — endpoint для сохранения.
