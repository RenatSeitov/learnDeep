# ADR-0005: Доступ к LLM API из РФ

**Status:** Draft — финальное решение в W3 Phase 0 после тех. spike
**Date:** 2026-05-22
**Deciders:** Renat + Architect Agent

## Context

LearDeep работает с русскоязычными пользователями в РФ/СНГ. Anthropic API напрямую **не доступен с российских IP** без обхода (геоблокировка). OpenAI — аналогично.

При этом:
- Frontend (Vercel Edge) живёт в EU/US — нет проблем
- Backend нужен где-то с доступом к LLM API
- Платёжный шлюз ЮКасса — нужен доступ из РФ к РФ-сервису
- 152-ФЗ предпочитает хостинг данных в РФ для PII

**Это блокер для production.** Нужно решить до запуска первого реального LLM-вызова.

## Decision (Draft — требует подтверждения после spike)

### Основной подход: **Backend в EU + Anthropic напрямую**

```
[User в РФ]
    ↓ HTTPS
[Vercel Edge — global CDN]
    ↓ HTTPS internal
[Railway / Fly.io — eu-west region (Amsterdam / Frankfurt)]
    ↓ HTTPS
[Anthropic API — us-east, через legitimate EU egress]
```

**Почему это работает:**
- Anthropic не блокирует EU IPs
- Российский пользователь видит наш домен (leardeep.com на Vercel CDN с РФ-edge)
- Сервер-к-серверу из EU в Anthropic — стандартная enterprise схема
- Юридически: мы — российское ИП с зарубежным cloud provider, это легально

### Платёжный шлюз — отдельная зона

ЮКасса webhooks приходят на backend → backend в EU должен быть доступен с РФ IP ЮКассы. Это работает по умолчанию, никаких блокировок в эту сторону нет.

### Хостинг данных

**Решение по 152-ФЗ:** Supabase **Frankfurt** регион (EU), с явным consent в onboarding на трансграничную передачу. Это **серая зона юридически**, но:
- Многие RU-сервисы делают так же (включая enterprise)
- Альтернативы (Yandex Cloud, Selectel) — дороже и сложнее в setup
- Можно мигрировать в РФ-хостинг позже при росте до уровня, когда compliance критичен

**Альтернатива на полную compliance:** Yandex Cloud Managed PostgreSQL + Yandex Object Storage. Стоимость +30–50%, время setup +2 недели.

### Fallback провайдер AI

Если Anthropic недоступен по любой причине (downtime, geo-block ужесточение, billing проблемы):
- **OpenAI GPT-4.1 mini** через тот же EU egress
- Адаптер LLM (см. [ТЗ §5.4](../../техническое%20задание/ai_teacher_tz_v2.md)) переключает провайдера без кода-чейнджей
- Eval-наборы запускаются на обоих провайдерах в CI, чтобы знать качество fallback

### Что мы НЕ делаем

- **Не используем нелегальные прокси / VPN в production.** Риск блокировки аккаунта Anthropic и потери всего проекта.
- **Не зависим от стороннего "AI proxy" сервиса** (типа Vercel AI Gateway как middleware между нашими серверами и Anthropic) для production. Только как fallback или для R&D.
- **Не делаем backend в РФ с проксированием Anthropic** — это нарушение их ToS.

## Открытые вопросы (решить в W3 Phase 0)

1. **Vercel vs Cloudflare Pages** для фронта — Vercel в РФ работает, но иногда тормозит на RU-edge. Альтернатива — CF Pages с manual CDN config.
2. **Latency RU-пользователь → EU-backend** — ожидаем 50–100ms RTT. Если измерения покажут >150ms p95 — нужен intermediary edge в Москве для статики (но не для API).
3. **Yandex Cloud экспериментировать?** В W3 потратим 1 день на оценку — сколько стоит, сколько setup, какие compliance плюсы. Если +20% cost и +1 неделя — отказываемся, остаёмся на Supabase Frankfurt.

## Consequences

### Что это даёт
- **Доступ к Anthropic стабильный** через легитимный EU-egress
- **Скорость разработки:** Supabase/Railway гораздо быстрее в setup vs Yandex Cloud
- **Готовность к международной экспансии:** EU-хостинг — норма для глобального продукта

### Что становится труднее
- **152-ФЗ серая зона:** при росте может потребоваться миграция в РФ-хостинг. Mitigation — Postgres-схема стандартная, миграция возможна за 1–2 недели.
- **Latency:** RU-пользователь → EU-backend ~50–100ms. В пределах нормы для веб-приложения, но для voice (Phase 4) может потребовать пересмотра.
- **Юридический риск:** при ужесточении регулирования возможны проблемы. Mitigation — мониторим, готовимся к миграции.

## Alternatives Considered

| Альтернатива | Почему отвергли |
|---|---|
| **Backend в РФ + прокси к Anthropic** | Нарушение Anthropic ToS, риск блокировки аккаунта |
| **Backend на Yandex Cloud + Yandex GPT** | Yandex GPT слабее Claude, качество страдает. И мы лишаемся prompt caching, embeddings |
| **VPN через Tor / нелегальные прокси** | Категорически нет в production |
| **Self-hosted LLM (Llama, Qwen)** | Не достигает качества Sonnet, нужны GPU расходы, не подходит для MVP |
| **Полностью на Yandex Cloud с компромиссом по качеству** | Сильно ограничивает продуктовые возможности — теряем главный wedge |

## References

- [ТЗ §5.4 AI Layer](../../техническое%20задание/ai_teacher_tz_v2.md)
- [ТЗ §13 Открытые решения](../../техническое%20задание/ai_teacher_tz_v2.md)
- [ADR-0001: Stack Choice](0001-stack-choice.md)
- Anthropic Acceptable Use Policy — https://www.anthropic.com/legal/aup
- 152-ФЗ "О персональных данных" — текущая редакция
