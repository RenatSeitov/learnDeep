# RFC-0001: Onboarding flow (auth → 3 вопроса → демо/загрузка → первая сессия)

**Status:** Approved
**Author:** Architect Agent
**Reviewer:** Renat
**Created:** 2026-05-25
**Approved:** 2026-05-25

## Контекст

Onboarding — единственный путь от лендинга до «aha-момента». ТЗ ставит жёсткий бюджет: **T+0 → T+10 минут** до первого объяснения, грунтованного в материале пользователя ([ТЗ §2.1](../../техническое%20задание/ai_teacher_tz_v2.md#21-первый-запуск--путь-до-aha-момента-t0-до-t10-мин)). Без рабочего onboarding мы не можем измерять верх воронки и не можем запустить даже internal demo.

User story от Рената (устно): «Юзер заходит, регистрируется без пароля, отвечает на 3 вопроса, и через 10 минут уже видит первое объяснение из материала — своего или демо.»

Покрывает требования: FR-001, FR-002, FR-004, FR-005, FR-006 (все P0). FR-003 (Yandex ID) и FR-007 (удаление аккаунта) — **не-цели** этого RFC.

## Цели

- [ ] **G1.** Sign-up → Onboarding complete ≥ 75% (целевая воронка из [ТЗ §11.2](../../техническое%20задание/ai_teacher_tz_v2.md#112-activation-funnel-бенчмарки-целевые)).
- [ ] **G2.** Onboarding → First explanation viewed ≥ 90%.
- [ ] **G3.** p95 от «клик на CTA лендинга» до «первое объяснение на экране» ≤ 10 минут при выборе демо-курса.
- [ ] **G4.** Каждый шаг инструментирован в PostHog (свой event с props). Drop-off > 20% на любом шаге автоматически становится P0 в следующий sprint.
- [ ] **G5.** 152-ФЗ: на шаге регистрации явный consent на трансграничную передачу данных (хостинг api/db за пределами РФ для MVP).

## Не-цели

- Yandex ID (FR-003, P1) — Phase 2 после MVP.
- Удаление аккаунта (FR-007) — отдельный RFC.
- Загрузка собственного материала (FR-010+) — этот RFC покрывает **только** точку входа в pipeline загрузки (передача файла и редирект на экран парсинга). Сам парсинг/topic extraction — отдельный RFC «Course Generation».
- Push-уведомления — отдельный RFC «Notifications». Onboarding **сохраняет** intent (consent flag), но не настраивает channel.
- A/B тесты копи/порядка вопросов — Phase 2.

## Предлагаемое решение

### UI flow

```
┌──────────────────────────────────────────────────────────────┐
│ Landing → CTA «Попробовать бесплатно»                        │
└──────────┬───────────────────────────────────────────────────┘
           ▼
[Step 0] /sign-up — Clerk-виджет: email magic link | Google OAuth
         Чекбокс consent (см. ниже). Без consent — кнопка disabled.
           ▼ (magic link → /onboarding или OAuth callback → /onboarding)
[Step 1] /onboarding/exam — «К какому экзамену готовишься?»
         Список топ-20 (IELTS first, флаг is_default) + поле «Другое».
           ▼
[Step 2] /onboarding/date — «Когда экзамен?»
         Радио: 1 неделя | 1 месяц | 3 месяца | Нет даты.
         (Сохраняем как target_date = now + interval или NULL.)
           ▼
[Step 3] /onboarding/minutes — «Сколько минут в день?»
         Сегментированный контрол: 15 | 30 | 45 | 60.
           ▼
[Step 4] /onboarding/source — «Загрузи материал или попробуй демо-курс»
         Две карточки: «Свой PDF/ePub/TXT» | «Демо: IELTS Reading Sample».
           ▼
        ┌───────────────┴───────────────┐
        ▼                               ▼
[Demo branch]                     [Upload branch]
Сразу создаём курс из            Редирект в pipeline «Course Generation»
seed-фикстуры, статус             (см. отдельный RFC). Возврат сюда после
ready, и редирект в сессию.       confirm-шага структуры.
        │                               │
        └───────────────┬───────────────┘
                        ▼
[Step 5] /session/:id — Первая сессия: концепт #1 → explanation →
         example → mini-check. На этом моменте onboarding считается
         завершённым (event: `onboarding_completed`).
```

**Resume-поведение:** все шаги 1–4 идемпотентны. Если юзер закрыл вкладку — при следующем входе попадает на первый незавершённый шаг (определяется по `users.onboarding_step`). Шаг 0 — точка невозврата (после auth юзер уже в системе).

### API design

| Method | Path | Auth | Описание |
|---|---|---|---|
| POST | `/v1/onboarding/profile` | Clerk session | Body: `{ target_exam: string, exam_date: ISO date \| null, daily_minutes_goal: 15\|30\|45\|60, consent_cross_border: true }`. Идемпотентно (upsert по `user_id`). |
| GET | `/v1/onboarding/state` | Clerk session | Возвращает `{ step: 'exam'\|'date'\|'minutes'\|'source'\|'done', profile: {...} }`. Источник правды для resume. |
| POST | `/v1/onboarding/demo` | Clerk session | Создаёт курс из seed-фикстуры `ielts-reading-sample`. Возвращает `{ course_id, first_concept_id }`. Запрещён если у юзера уже есть курс из этой фикстуры (409). |
| GET | `/v1/exams/catalog` | public | Список топ-20 экзаменов для шага 1. Статичный JSON. |

Все ответы — Pydantic 2 модели; ошибки в формате RFC 9457 (problem+json).

### Изменения БД

Расширение существующей таблицы `users` ([ТЗ §7](../../техническое%20задание/ai_teacher_tz_v2.md#7-data-model)):

```sql
ALTER TABLE users
  ADD COLUMN onboarding_step text NOT NULL DEFAULT 'exam'
    CHECK (onboarding_step IN ('exam','date','minutes','source','done')),
  ADD COLUMN consent_cross_border_at timestamptz,
  ADD COLUMN consent_version text;
```

`target_exam`, `exam_date`, `daily_minutes_goal` уже зарезервированы в ТЗ §7 — добавляем nullable, заполняются по мере прохождения шагов.

### Демо-курс

Seed-фикстура `ielts-reading-sample`:
- 1 PDF (open licence или собственный) в R2 под фиксированным ключом.
- Pre-computed `course`, `concepts` (5 штук), `concept_content` (все 5 заполнены), `material_chunks` с эмбеддингами.
- Сидится миграцией + загрузкой ассетов при первом деплое окружения. Без сети, без LLM-вызовов на runtime → демо-ветка показывает первый концепт за < 1 секунду.
- При `POST /v1/onboarding/demo` копируется только запись `courses` с `owner_id=user`, остальное — общие read-only ссылки (через `concept_content` cache — см. [ADR-0003](../adrs/0003-content-cache-strategy.md)).

### Consent (152-ФЗ)

На шаге 0 чекбокс с текстом из [ADR-0006, Приложение A](../adrs/0006-data-residency.md#приложение-a--текст-consent-v1-ru). Без галки — submit задизейблен. Сохраняем `consent_cross_border_at` и `consent_version` (`"2026-05-v1"`). При bump версии — принудительный re-consent на промежуточном экране. Полное решение по data residency и выбору EU-хостинга — в [ADR-0006](../adrs/0006-data-residency.md).

### Telemetry

PostHog events (имя → ключевые props):
- `onboarding_started` — `{ source: 'landing'|'direct' }`
- `onboarding_step_completed` — `{ step, ms_since_step_start }`
- `onboarding_source_chosen` — `{ source: 'demo'|'upload' }`
- `onboarding_completed` — `{ total_ms, source }`
- `onboarding_abandoned` — `{ last_step }` (отправляется на `beforeunload` если `step != 'done'`)

Дашборд в PostHog: воронка из 6 шагов, цель ≥75% Step0→Step5 ([ТЗ §11.2](../../техническое%20задание/ai_teacher_tz_v2.md#112-activation-funnel-бенчмарки-целевые)).

## Альтернативы

| Альтернатива | Почему отвергли |
|---|---|
| Single-page onboarding (все вопросы на одной форме) | Хуже воронка по индустриальным бенчмаркам (Duolingo, Notion). Каждый шаг = маленькая победа + точка для drop-off диагностики. |
| Spinner вместо ascii-progress при загрузке материала | Honest progress ([ТЗ §2.3](../../техническое%20задание/ai_teacher_tz_v2.md#23-загрузка-нового-материала-любой-момент)) — принципиальное требование, отнесён в Course Generation RFC. |
| Сразу заставить юзера загрузить свой материал, без демо | Убивает 10-минутный бюджет: парсинг занимает 1–3 мин. Демо-ветка даёт «aha» за <2 мин для тех, кто пришёл «посмотреть». |
| Отложить consent на момент загрузки файла | 152-ФЗ требует consent **до** обработки PII, а email + имя — это PII. Должен быть на шаге 0. |
| Сохранять onboarding-ответы только в LocalStorage до finish | Resume между устройствами невозможен. Лучше сразу в БД. |

## Риски

| Риск | Митигация |
|---|---|
| Юзер бросает на шаге 1 (выбор экзамена), потому что нет нужного экзамена в топ-20 | Поле «Другое» с free-text. В analytics дашборд — top-N запросов, чтобы расширять список. |
| Magic link не приходит / в спаме | Резервный канал — Google OAuth на той же странице. Sentry alert при >5% bounce rate на Clerk-вебхуке. |
| Демо-курс кажется «фейковым», юзер не возвращается | После завершения первой сессии демо — модалка «Хочешь учиться на своих материалах? Загрузить →». Не блокирует, но видимый CTA. |
| Парсинг своего PDF падает посреди onboarding | Course Generation RFC обязан показать fallback-экран с офером перейти в демо-курс. Этот RFC только передаёт файл. |
| Consent-формулировка не пройдёт юридический ревью | Версионируем (`consent_version`), ставим placeholder-текст в Draft, финальный — после legal-ревью. PR с финальным текстом отдельным тикетом. |
| Превышение 10-минутного бюджета из-за медленного Clerk magic link | Измеряем p95 отдельным метриком. Если >2 мин на доставку — рассматриваем код-вход (6-digit) в Phase 2. |

## Тикеты

- [ ] `[Architect]` ADR-0006: Data residency и 152-ФЗ consent (хостинг api/db в EU vs RU)
  - Acceptance: выбран хостинг для PII, описан consent-flow, обновлены ссылки в RFC-0001 и ADR-0005.
- [ ] `[BE]` Миграция Alembic: расширение `users` (onboarding_step, consent_*)
  - Acceptance: миграция up/down, нет блокирующего ALTER на больших таблицах (используем `NOT NULL DEFAULT` корректно), mypy strict проходит.
- [ ] `[BE]` Эндпоинты `/v1/onboarding/{profile,state,demo}` и `/v1/exams/catalog`
  - Acceptance: Pydantic 2 модели, RFC 9457 ошибки, идемпотентность profile, 100% покрытие тестами, OpenAPI генерируется.
- [ ] `[BE]` Seed-фикстура `ielts-reading-sample` (миграция + R2 upload script)
  - Acceptance: при `make seed` фикстура доступна в dev/staging/prod, demo создаётся за < 500ms (p95).
- [ ] `[FE]` Страницы `/sign-up`, `/onboarding/{exam,date,minutes,source}`
  - Acceptance: Lighthouse Perf ≥90, a11y axe 0 violations, resume работает (Cypress E2E), TS strict без `any`.
- [ ] `[FE]` Интеграция Clerk + consent-чекбокс на `/sign-up`
  - Acceptance: submit disabled без consent, при OAuth callback consent применяется тем же UI до редиректа в `/onboarding`.
- [ ] `[FE]` PostHog инструментация (5 events) + проверка в Capture-debugger
  - Acceptance: все events видны в PostHog dev-проекте с корректными props.
- [ ] `[AI]` Не требуется в этом RFC (демо использует pre-computed `concept_content`).
- [ ] `[QA]` E2E happy path: landing → demo → first explanation за < 10 мин
  - Acceptance: Playwright spec, прогон в CI, p95 latency assertion.
- [ ] `[QA]` E2E resume: закрытие вкладки на step 2 → возврат → step 2
  - Acceptance: Playwright spec, БД проверки через testcontainers.
- [ ] `[QA]` Security: consent действительно blocking; нельзя дёрнуть `/v1/onboarding/profile` без `consent_cross_border=true`
  - Acceptance: тест возвращает 422 с problem+json, Snyk/Bandit чисто.

## Метрики успеха

Мониторим первые 30 дней после релиза:

| Метрика | Источник | Цель |
|---|---|---|
| Sign-up → Onboarding complete | PostHog funnel | ≥ 75% |
| Onboarding → First explanation viewed | PostHog funnel | ≥ 90% |
| p95 total onboarding time (demo branch) | PostHog `onboarding_completed.total_ms` | ≤ 10 мин |
| p95 magic-link доставки | Clerk webhook + PostHog | ≤ 60 сек |
| Drop-off per step | PostHog | < 20% на каждом |
| Hallucination в первом объяснении демо | Langfuse manual eval (выборка 50) | 0% (демо pre-computed, должно быть гарантированно) |
| Crash-free onboarding sessions | Sentry | > 99.5% |

Если любая из метрик ниже цели — open issue с label `P0-onboarding` и тикет в следующий sprint.

## References

- [ТЗ §2.1 — Первый запуск](../../техническое%20задание/ai_teacher_tz_v2.md#21-первый-запуск--путь-до-aha-момента-t0-до-t10-мин)
- [ТЗ §3.1 — Auth & Onboarding](../../техническое%20задание/ai_teacher_tz_v2.md#31-auth--onboarding)
- [ТЗ §7 — Data model](../../техническое%20задание/ai_teacher_tz_v2.md#7-data-model)
- [ТЗ §11.2 — Activation funnel](../../техническое%20задание/ai_teacher_tz_v2.md#112-activation-funnel-бенчмарки-целевые)
- [ADR-0001 — Stack choice](../adrs/0001-stack-choice.md) (Clerk, Next.js, FastAPI)
- [ADR-0003 — Content cache strategy](../adrs/0003-content-cache-strategy.md) (используется демо-веткой)
- [ADR-0005 — LLM access from Russia](../adrs/0005-llm-access-russia.md) (связь с consent на трансграничную передачу)
- [ADR-0006 — Data residency и 152-ФЗ consent](../adrs/0006-data-residency.md) (финальное решение по хостингу PII + consent v1)
