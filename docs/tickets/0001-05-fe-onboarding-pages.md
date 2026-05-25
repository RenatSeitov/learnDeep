---
id: T-0001-05
rfc: RFC-0001
role: fe
status: todo
priority: P0
depends_on: [T-0001-03]
---

# T-0001-05: Страницы `/onboarding/{exam,date,minutes,source}`

**RFC:** [RFC-0001 → раздел «UI flow»](../rfcs/0001-onboarding-flow.md)

## Контекст

4 шага onboarding после auth. Каждый — отдельная страница (App Router route), идемпотентная, поддерживает resume.

## Скоуп

**Входит:**
- 4 страницы под `app/(onboarding)/onboarding/[step]/page.tsx` (или раздельные routes).
- Управление состоянием через TanStack Query (server state из `GET /v1/onboarding/state`) + Zustand (UI-локально, если нужно).
- Layout с прогресс-индикатором (3/4 шага, без шага source чтобы не пугать пустотой).
- Анимации перехода между шагами — Framer Motion, ≤ 200ms.
- Mobile-first вёрстка.

**Не входит:**
- Страница `/sign-up` (это в [T-0001-06](0001-06-fe-clerk-consent.md)).
- Карточка демо-курса с реальными данными — заглушка под seed-фикстуру.
- A/B копирайтинга — фиксированный текст в этом тикете.

## Acceptance criteria

- [ ] `/onboarding/exam`: список топ-20 экзаменов из `GET /v1/exams/catalog` + поле «Другое» (free-text). IELTS первый, дефолт-выбран.
- [ ] `/onboarding/date`: 4 радио-варианта (1 нед / 1 мес / 3 мес / Нет даты). Сохраняется как ISO date или null.
- [ ] `/onboarding/minutes`: сегментированный контрол 15 / 30 / 45 / 60, дефолт 30.
- [ ] `/onboarding/source`: 2 карточки — «Свой PDF» (заглушка, ведёт на placeholder pipeline) и «Демо: IELTS Reading Sample» (вызывает `POST /v1/onboarding/demo` и редиректит в сессию).
- [ ] Resume: при загрузке любой страницы — `GET /v1/onboarding/state`, если шаг не соответствует — редирект на актуальный незавершённый.
- [ ] Каждый submit вызывает `POST /v1/onboarding/profile` (для шагов 1–3) и оптимистично обновляет UI.
- [ ] При network error — toast + retry button, без потери введённых данных.
- [ ] Lighthouse Performance ≥ 90 для каждой страницы (mobile + desktop).
- [ ] axe-core: 0 violations.
- [ ] TS strict без `any`.
- [ ] Все интерактивные элементы доступны с клавиатуры, фокус-кольцо видимое.

## Definition of Done

- [ ] Все acceptance criteria выполнены.
- [ ] Coverage компонентов ≥80% (component-tests).
- [ ] Cypress / Playwright happy-path смок включён в этот тикет.
- [ ] CI зелёный, включая Lighthouse и axe gates.
- [ ] Ревью Design agent + QA agent + approve Ренат.

## Зависит от

- [T-0001-03](0001-03-be-endpoints-onboarding.md) — API endpoints.
