# ADR-0001: Выбор технологического стека

**Status:** Accepted
**Date:** 2026-05-22
**Deciders:** Renat + Architect Agent

## Context

LearDeep — веб-приложение для подготовки взрослых к экзаменам. Команда: AI-агенты через Claude Code + 1 человек (founder/reviewer). Бюджет $20–50k, MVP за 8–16 недель. Требования к стеку:

1. **Зрелость:** AI-агенты лучше работают с устоявшимися фреймворками, у которых много обучающих данных
2. **Скорость разработки:** managed сервисы > self-host
3. **Себестоимость:** $400–600/мес инфры на 1000 paid users — потолок
4. **AI-first:** удобная интеграция с Anthropic API, prompt caching, RAG
5. **Качество UX:** анимации, accessibility, мгновенный отклик — на уровне NotebookLM
6. **Расширяемость:** возможность добавить voice (Phase 4), mobile (Phase 2)
7. **Доступ из РФ:** работа с RU-юзерами, но не блокировка по геолокации Anthropic

## Decision

### Frontend
- **Next.js 15** (App Router, RSC)
- **TypeScript 5+** в strict mode
- **TailwindCSS 4** + **shadcn/ui** для компонентов
- **Framer Motion** для анимаций
- **TanStack Query** для server state, **Zustand** для UI state
- **react-hook-form + Zod** для форм
- **Vercel AI SDK** для streaming LLM-ответов

### Backend
- **Python 3.12** + **FastAPI**
- **SQLAlchemy 2.x async** + **Alembic**
- **Pydantic 2** для валидации
- **Celery 5** для background tasks
- **httpx** для внешних HTTP вызовов

### Database
- **PostgreSQL 16** + **pgvector** extension (вместо отдельной Weaviate / Pinecone)
- **Redis 7** для cache + Celery broker

### AI Layer
- **Anthropic Claude** — Sonnet 4.6 (генерация), Haiku 4.5 (простые задачи)
- **OpenAI text-embedding-3-small** — embeddings
- **OpenAI GPT-4.1 mini** — fallback через адаптер при недоступности Anthropic
- **Langfuse** — observability LLM-вызовов

### Infrastructure
- **Vercel** — фронт (Pro tier, $20/мес базово)
- **Railway** или **Fly.io eu-west** — backend
- **Supabase** или **Neon** — managed Postgres + pgvector (eu-central)
- **Cloudflare R2** — object storage (без egress fees)
- **Clerk** — auth (magic link + OAuth)
- **ЮКасса** — биллинг (primary), **CloudPayments** — backup
- **Resend** — transactional email
- **Sentry** — errors, **PostHog** — analytics/session replay
- **GitHub Actions** — CI/CD
- **Cloudflare** — DNS + CDN

## Consequences

### Что это даёт
- **Скорость:** managed-сервисы экономят 4–6 недель setup vs self-host
- **AI-агенты пишут код качественнее:** Next.js + FastAPI = огромная база примеров в обучении моделей
- **Дешёвая инфра на старте:** ~$400/мес total на 1000 paid users (см. ТЗ §5.6)
- **pgvector вместо Weaviate:** один сервис вместо двух, проще ops, ~$25 экономии/мес
- **R2 вместо S3:** нулевые egress fees — важно для PDF-storage
- **Vercel AI SDK:** готовый streaming + tool use, не пишем сами

### Что становится труднее
- **Lock-in в Vercel:** при росте 10K+ users возможно нужно мигрировать на свой K8s. Mitigation: Next.js portable, миграция возможна.
- **Python для AI/Celery + TS для фронта:** два языка, два package manager. Mitigation: чёткое разделение `/api` vs `/web` + общие OpenAPI-схемы.
- **Anthropic как primary провайдер AI:** зависим от их uptime. Mitigation: OpenAI fallback через адаптер (см. ADR-0005).

## Alternatives Considered

| Альтернатива | Почему отвергли |
|---|---|
| **Remix вместо Next.js** | Меньше шаблонов / документации, AI-агенты хуже работают |
| **Django вместо FastAPI** | Тяжелее, не async-first, медленнее для AI-вызовов |
| **Node.js backend (NestJS)** | Один язык — плюс, но AI/ML экосистема в Python мощнее |
| **Weaviate / Pinecone для векторов** | Доп. сервис не нужен пока ≤10M эмбеддингов — pgvector справляется |
| **Supabase Auth вместо Clerk** | Clerk проще в setup для RU/EN + magic link встроен |
| **Stripe primary** | Не работает надёжно с RU картами; держим в адаптере для будущего |
| **AWS вместо Vercel+Railway** | В 2–3× дороже на стадии MVP, больше времени на DevOps |

## References

- [ТЗ §5 Архитектура](../../техническое%20задание/ai_teacher_tz_v2.md)
- [ADR-0005: LLM Access из РФ](0005-llm-access-russia.md)
