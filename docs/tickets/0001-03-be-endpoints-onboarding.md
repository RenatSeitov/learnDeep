---
id: T-0001-03
rfc: RFC-0001
role: be
status: todo
priority: P0
depends_on: [T-0001-02, T-0001-04]
---

# T-0001-03: Эндпоинты `/v1/onboarding/*` + `/v1/exams/catalog`

**RFC:** [RFC-0001 → раздел «API design»](../rfcs/0001-onboarding-flow.md)

## Контекст

API-поверхность для FE-онбординга. 4 эндпоинта, все идемпотентные где это имеет смысл.

## Скоуп

**Входит:**
- `POST /v1/onboarding/profile` — upsert профиля по `user_id` (auth через Clerk session).
- `GET /v1/onboarding/state` — `{ step, profile }` для resume.
- `POST /v1/onboarding/demo` — клонирование demo-курса юзеру.
- `GET /v1/exams/catalog` — публичный список топ-20 экзаменов (статичный JSON в репо, не БД).
- Pydantic 2 модели запросов и ответов.
- RFC 9457 problem+json для ошибок.
- OpenAPI генерируется автоматически (`/openapi.json`).
- Integration tests с реальным Postgres (testcontainers).

**Не входит:**
- Endpoint загрузки своего материала — отдельный RFC «Course Generation».
- Rate limiting — глобальный middleware в отдельном тикете.

## Acceptance criteria

- [ ] `POST /v1/onboarding/profile`:
  - Body: `{ target_exam: str, exam_date: date | null, daily_minutes_goal: Literal[15,30,45,60], consent_cross_border: true }`.
  - Без `consent_cross_border=true` → 422 problem+json с `type=/errors/consent-required`.
  - При успехе обновляет `users.target_exam`, `exam_date`, `daily_minutes_goal`, `consent_cross_border_at = now()`, `consent_version` (из конфига), `onboarding_step` сдвигает на следующий незавершённый.
  - Идемпотентность: повторный POST с теми же данными возвращает 200 и не дублирует записи.
- [ ] `GET /v1/onboarding/state` возвращает `{ step: 'exam'|'date'|'minutes'|'source'|'done', profile: { target_exam, exam_date, daily_minutes_goal } }`. Поля профиля null если ещё не заполнены.
- [ ] `POST /v1/onboarding/demo`:
  - Создаёт `courses` запись с `owner_id = current_user`, ссылающуюся на seed-фикстуру.
  - Возвращает `{ course_id, first_concept_id }`.
  - Идемпотентность: если у юзера уже есть demo-курс → 409 с `existing_course_id` в теле.
  - p95 latency ≤ 500ms (измеряется в тесте).
- [ ] `GET /v1/exams/catalog` отдаёт статичный JSON, версионируется в репо (`api/data/exams_catalog_v1.json`). Кэш-контроль `Cache-Control: public, max-age=86400`.
- [ ] Все эндпоинты под `/v1/onboarding/*` требуют валидную Clerk session, без неё → 401.
- [ ] OpenAPI генерируется, схема включает примеры запросов/ответов для каждой ошибки.

## Definition of Done

- [ ] Все acceptance criteria выполнены.
- [ ] Coverage нового кода ≥80%, unit + integration tests.
- [ ] mypy strict, ruff чисто.
- [ ] CI зелёный.
- [ ] Ревью QA agent + approve Ренат.

## Зависит от

- [T-0001-02](0001-02-be-migration-users-onboarding.md) — колонки в `users`.
- [T-0001-04](0001-04-be-seed-demo-course.md) — фикстура для `POST /demo`.
