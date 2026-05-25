# LearDeep — Главный CLAUDE.md

> Это первое, что должен прочитать любой AI-агент, работающий с этим репозиторием. Все остальные `CLAUDE.md` (per-role) расширяют эти правила, но не противоречат им.

## Что это за проект

**LearDeep** — AI-наставник для подготовки взрослых к экзаменам по их собственным учебным материалам. Flagship v1.0 — **IELTS**. Аудитория — русскоязычные self-learners 25–45.

Wedge: **NotebookLM + Anki + Khanmigo в одном продукте** — никто на рынке этого не сочетает.

**Главная ценность для пользователя:**
> «У меня есть AI-преподаватель, который знает мой материал, знает что я понял, возвращает забытое в нужный момент и не выдумывает за пределами учебника.»

Полное ТЗ: [`техническое задание/ai_teacher_tz_v2.md`](техническое%20задание/ai_teacher_tz_v2.md)

## Команда — кто работает над репо

**Исполнители — AI-агенты через Claude Code, не люди.** Каждый агент — это отдельная сессия с собственным CLAUDE.md в своей зоне ответственности:

| Роль | Зона | CLAUDE.md |
|---|---|---|
| Architect | RFCs, ADRs, разбивка на тикеты | [`docs/CLAUDE.md`](docs/CLAUDE.md) |
| Frontend | Next.js, UI, accessibility | [`web/CLAUDE.md`](web/CLAUDE.md) |
| Backend | FastAPI, Postgres, бизнес-логика | [`api/CLAUDE.md`](api/CLAUDE.md) |
| AI / Prompt | Промпты, RAG, eval, кеш | [`api/ai/CLAUDE.md`](api/ai/CLAUDE.md) и [`prompts/CLAUDE.md`](prompts/CLAUDE.md) |
| QA | Тесты, security, accessibility audit | [`tests/CLAUDE.md`](tests/CLAUDE.md) |
| Design | Tokens, motion, новые компоненты | [`web/design/CLAUDE.md`](web/design/CLAUDE.md) |

**Финальный reviewer — Ренат (человек).** Без его approve PR не мерджится.

## Технологический стек (детали в [ADR-0001](docs/adrs/0001-stack-choice.md))

- **Frontend:** Next.js 15 (App Router) + TypeScript strict + TailwindCSS 4 + shadcn/ui + Framer Motion + TanStack Query + Zustand
- **Backend:** FastAPI (Python 3.12) + SQLAlchemy 2.x async + Alembic + Pydantic 2
- **Database:** PostgreSQL 16 + pgvector
- **Cache/Queue:** Redis 7 + Celery
- **AI:** Anthropic Claude (Sonnet 4.6 + Haiku 4.5) через адаптер, OpenAI fallback
- **Embeddings:** OpenAI text-embedding-3-small
- **Auth:** Clerk
- **Storage:** Cloudflare R2
- **Billing:** ЮКасса (основа) + CloudPayments (backup)
- **Hosting:** Vercel (web) + Railway/Fly.io eu-west (api)
- **Monitoring:** Sentry + PostHog + Langfuse

## Workflow для каждой фичи

```
1. Ренат пишет user story (1–3 предложения)
2. Architect agent → пишет RFC в docs/rfcs/
3. Ренат ревьюит и одобряет RFC
4. Architect agent → разбивает на тикеты с acceptance criteria
5. Specialized agents работают параллельно в feature-ветках
6. CI должен быть зелёный (см. ниже)
7. QA agent ревьюит каждый PR
8. Ренат — final approve и merge
9. Auto-deploy через GitHub Actions
```

## ВСЕГДА (универсальные правила)

- **Anti-hallucination:** любой ответ AI пользователю строго grounded в его материале. Если ответа нет — честно сказать. См. [ADR-0002](docs/adrs/0002-anti-hallucination.md).
- **PR-driven workflow:** никогда не пушим в main напрямую. Каждое изменение через PR + CI + review.
- **TypeScript strict / Python mypy strict.** Никаких `any`/`Any` без явного обоснования в комментарии.
- **Conventional commits:** `feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:` + опциональная область `feat(api):`
- **Markdown ссылки на код в коммитах и PR:** `[filename.ts:42](path/filename.ts#L42)`, не backticks.
- **CLAUDE.md обновляется при изменении правил.** Если ты как агент нашёл паттерн, который другой агент не знал — добавь его в нужный CLAUDE.md этим же PR.
- **Тесты на новый код.** Coverage gate >80%. Без тестов PR не мерджится.
- **Документация при изменении публичных API.** README, ADRs, RFCs обновляются вместе с кодом.

## НИКОГДА

- Не используй `notebooklm-py` или другие reverse-engineered обёртки над сторонними сервисами. Только официальные API.
- Не делай direct push в main, даже на «мелочи».
- Не делай `--no-verify` или другой обход pre-commit hooks.
- Не коммить секреты (.env, ключи, токены). Если случайно — немедленно revoke и переcrypted.
- Не добавляй npm/pip зависимости без явного RFC или согласования с Ренатом (есть ADR на каждый weighty пакет).
- Не пиши код вне scope текущего тикета. Нашёл проблему рядом — создай отдельный тикет, не расширяй PR.
- Не используй emoji в коде, в commit messages, в технической документации. Только если Ренат явно попросил (для UI это другая история — там tokens design system решает).
- Не пиши «обширные» комментарии — код должен быть самообъясняющим. Комментарий — только когда «WHY non-obvious».
- Не отключай CI gates (security, perf, a11y, eval) — если красное, чини, не отключай.

## CI Gates (всё блокирует merge)

См. [`.github/workflows/`](.github/workflows/) для конкретных конфигов.

| Gate | Threshold |
|---|---|
| TypeScript / mypy | 0 errors |
| ESLint / Ruff | 0 errors, 0 warnings |
| Unit + integration tests | 100% pass |
| Test coverage (новый код) | ≥80% |
| Eval gate (при изменении промптов) | ≥baseline на golden set |
| Security (Snyk / Bandit) | 0 high/critical |
| Lighthouse Performance | ≥90 на ключевых routes |
| Accessibility (axe-core) | 0 violations |
| Secret scanning (trufflehog) | 0 leaks |

## Ключевые ссылки

- **ТЗ:** [`техническое задание/ai_teacher_tz_v2.md`](техническое%20задание/ai_teacher_tz_v2.md) — продукт, требования, метрики
- **ADRs:** [`docs/adrs/`](docs/adrs/) — архитектурные решения
- **RFCs:** [`docs/rfcs/`](docs/rfcs/) — спецификации фич перед имплементацией
- **Промпты:** [`prompts/`](prompts/) — версионированные с eval-наборами

## Когда что-то не сходится

Если правила в этом файле противоречат твоей роль-специфичной `CLAUDE.md` — **этот файл побеждает**, кроме случая когда роль-специфичная явно усиливает правило (например, более строгий threshold).

Если правило противоречит ТЗ — **ТЗ побеждает в продуктовых вопросах**, **этот файл побеждает в технических**.

Если ты сомневаешься — **спроси в PR-комментарии «Ренат, нужно решение»**. Не догадывайся в одиночку.
