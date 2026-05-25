---
id: T-0001-01
rfc: RFC-0001
role: architect
status: todo
priority: P0
depends_on: []
---

# T-0001-01: ADR-0006 — Data residency и 152-ФЗ consent

**RFC:** [RFC-0001](../rfcs/0001-onboarding-flow.md)

## Контекст

Onboarding собирает PII (email, имя) и сразу требует consent на трансграничную передачу данных. Без принятого решения по хостингу api/db и финальной формулировки consent — нельзя финализировать UI на `/sign-up` ([T-0001-06](0001-06-fe-clerk-consent.md)).

[ТЗ §10, открытый вопрос #3](../../техническое%20задание/ai_teacher_tz_v2.md): «Решить в W1.» — этот тикет и есть W1.

## Скоуп

**Входит:**
- Выбор региона хостинга для api (FastAPI) и Postgres: EU (Frankfurt, Supabase/Railway/Fly) vs РФ (Yandex Cloud / Selectel).
- Финальная юридическая формулировка consent v1 (RU).
- Версионирование consent (`consent_version`).
- Обновление [ADR-0005](../adrs/0005-llm-access-russia.md) — связка с LLM-трафиком.

**Не входит:**
- Полная privacy policy (отдельный документ, делает Ренат + юрист).
- DPA с под-процессорами (Clerk, Anthropic, OpenAI) — отдельный тикет в Phase 2.

## Acceptance criteria

- [ ] Файл `docs/adrs/0006-data-residency.md` создан по шаблону из [docs/CLAUDE.md](../CLAUDE.md), Status = Accepted.
- [ ] В разделе Decision явно указан хостинг api и db (регион, провайдер) с обоснованием против альтернативы.
- [ ] Раздел Consequences покрывает: latency для RU-юзеров, юридические риски, стоимость, путь миграции если регулятор изменит требования.
- [ ] Текст consent v1 (RU) приложен как приложение к ADR. Длина ≤ 2 предложений. Версия `consent_version = "2026-05-v1"`.
- [ ] Строка добавлена в [docs/adrs/README.md](../adrs/README.md).
- [ ] В RFC-0001 раздел «Consent (152-ФЗ)» обновлён ссылкой на ADR-0006.
- [ ] В ADR-0005 добавлена cross-ref на ADR-0006.

## Definition of Done

- [ ] Все acceptance criteria выполнены.
- [ ] PR с ADR апрувлен Ренатом.
- [ ] Все ссылки в новом ADR и обновлённых документах рабочие.

## Блокирует

- [T-0001-06](0001-06-fe-clerk-consent.md) — финальный consent-текст.
- [T-0001-02](0001-02-be-migration-users-onboarding.md) — значение `consent_version` в миграции.
