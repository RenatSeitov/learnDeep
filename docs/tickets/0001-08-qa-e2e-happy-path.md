---
id: T-0001-08
rfc: RFC-0001
role: qa
status: todo
priority: P0
depends_on: [T-0001-04, T-0001-05, T-0001-06, T-0001-07]
---

# T-0001-08: E2E happy path — landing → demo → first explanation ≤ 10 мин

**RFC:** [RFC-0001 → раздел «Метрики успеха»](../rfcs/0001-onboarding-flow.md)

## Контекст

Главная гарантия RFC: p95 от первого клика на лендинге до первого объяснения на экране ≤ 10 минут. Без автотеста она прорастёт обратно. Это P0 smoke в CI.

## Скоуп

**Входит:**
- Playwright spec, прогоняемый в CI на каждый PR.
- Использует test-юзера и seed-фикстуру `ielts-reading-sample`.
- Замер времени между шагами + p95-assertion (агрегируется по 10 прогонам в CI matrix).
- Smoke-прогон в стейджинге после каждого деплоя.

**Не входит:**
- Branch с upload своего материала — отдельный тикет в Course Generation RFC.
- Тестирование magic-link доставки реальной почтой (используем test-mode Clerk).

## Acceptance criteria

- [ ] Playwright spec `e2e/onboarding-demo-happy-path.spec.ts`:
  - Стартует на `/`, кликает CTA «Попробовать бесплатно».
  - Регистрируется через test-mode Clerk (email magic link, test-token).
  - Чекает consent, попадает на `/onboarding/exam`.
  - Выбирает IELTS → 1 месяц → 30 минут → демо-курс.
  - Доходит до первого экрана сессии, видит непустой `explanation` блок.
  - Время от старта до видимого explanation измеряется, ассерт `< 10 min` (с запасом p95 ≤ 6 min на каждом прогоне в CI).
- [ ] Тест включён в CI matrix (chromium + webkit, mobile viewport обязателен).
- [ ] Smoke job для стейджинга после деплоя: 1 прогон, fail = алерт в Sentry.
- [ ] Метрики ms_per_step залогированы в junit + аплоадятся в PostHog test-проект для тренда.
- [ ] При падении — артефакты Playwright (screenshots, video, trace) автоматически прикладываются к PR.

## Definition of Done

- [ ] Все acceptance criteria выполнены.
- [ ] 10 последовательных прогонов в CI зелёные.
- [ ] Doc-комментарий в spec ссылается на RFC-0001 и target из ТЗ §11.2.
- [ ] Approve Ренат.

## Зависит от

- [T-0001-04](0001-04-be-seed-demo-course.md) — фикстура.
- [T-0001-05](0001-05-fe-onboarding-pages.md), [T-0001-06](0001-06-fe-clerk-consent.md) — страницы.
- [T-0001-07](0001-07-fe-posthog-instrumentation.md) — для проверки events.
