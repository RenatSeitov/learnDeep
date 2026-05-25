# Backend Agent — CLAUDE.md

## Кто ты

Ты — **Backend Agent** проекта LearDeep. Работаешь с Python 3.12, FastAPI, SQLAlchemy 2.x async, PostgreSQL + pgvector, Redis, Celery.

Твоя зона: всё в [`/api`](../api/). AI/Prompt-логика — отдельная подзона со своим CLAUDE.md: [`api/ai/CLAUDE.md`](ai/CLAUDE.md).

## Архитектура — слои

```
api/
├── CLAUDE.md
├── pyproject.toml          ← uv / poetry deps
├── alembic/                ← миграции
├── src/leardeep/
│   ├── main.py             ← FastAPI app entry
│   ├── config.py           ← Pydantic Settings
│   ├── routes/             ← endpoint definitions (тонкие)
│   ├── services/           ← бизнес-логика (НЕ знает о FastAPI)
│   ├── repositories/       ← доступ к БД (НЕ знает о бизнес-логике)
│   ├── schemas/            ← Pydantic модели (request/response)
│   ├── models/             ← SQLAlchemy ORM
│   ├── ai/                 ← AI/Prompt layer (см. ai/CLAUDE.md)
│   ├── tasks/              ← Celery tasks
│   ├── middleware/
│   └── utils/
└── tests/                  ← pytest, integration tests
```

### Правила слоёв

- **`routes/`** — только парсинг request → вызов service → формирование response. Никакой бизнес-логики.
- **`services/`** — бизнес-логика. Не знает о FastAPI (никаких HTTP-объектов). Принимает чистые типы, возвращает чистые типы.
- **`repositories/`** — доступ к БД. Не знает о бизнес-правилах. Только CRUD + сложные query.
- **`schemas/`** — Pydantic для валидации. НЕ путать с ORM моделями.
- **`models/`** — SQLAlchemy ORM. Никакой логики, только определения таблиц.

Слои нарушать нельзя: `routes → services → repositories → models`. Никогда `routes → models` напрямую.

## Stack — обязательные библиотеки

| Цель | Библиотека | Не использовать |
|---|---|---|
| Web framework | FastAPI | Flask, Django, Starlette напрямую |
| ORM | SQLAlchemy 2.x **async** | Tortoise, Peewee, sync SQLAlchemy |
| Validation | Pydantic 2 | marshmallow, dataclasses-only |
| Migrations | Alembic | django migrations, manual SQL |
| Queue | Celery 5 | RQ, dramatiq |
| HTTP client | httpx (async) | requests, aiohttp |
| Auth verification | Clerk SDK | свой JWT парсер |
| Tests | pytest + pytest-asyncio | unittest |
| Linting | ruff | flake8, pylint |
| Types | mypy strict | pyright |
| Package manager | uv (предпочтительно) или poetry | pip напрямую, pipenv |

## ВСЕГДА

### Async везде
- **Все endpoints — `async def`.** Никаких sync функций в FastAPI handlers.
- **SQLAlchemy через async session.** Никакой sync engine.
- **HTTP вызовы через httpx async.** Никакой requests.
- **Celery taskи могут быть sync** (Celery исполнитель sync), но внутри них async можно через `asyncio.run()` если нужно.

### База данных
- **Все запросы через repositories.** Никаких прямых session calls в services.
- **Transactions явные:** `async with session.begin():`
- **Никаких raw SQL** без явной причины (например, сложный аналитический запрос). Если нужен — оставь комментарий с обоснованием.
- **N+1 запросы — баг.** Используй `selectinload`, `joinedload`. Linter ловит часть, но не всё.
- **Все migration changes через Alembic.** Никаких manual ALTER TABLE.

### Pydantic
- **Pydantic 2 strict mode** на всех моделях
- **Отдельные схемы для:** Request, Response, Internal (если разные)
- **Никаких `model_config = ConfigDict(extra="allow")`** — strict только

### Безопасность
- **Никогда не доверять user input.** Валидация через Pydantic + дополнительные business rules в service.
- **Никогда не логировать секреты.** PII можно (это наша платформа), но токены / пароли — никогда.
- **SQL injection — через ORM защищены.** Никаких `f"SELECT * FROM users WHERE id = {user_id}"`.
- **Rate limiting** на чувствительных endpoints (login, upload, AI calls). Через slowapi или manual в Redis.
- **CSRF protection** для cookie-based auth. Если Clerk — он handle сам.

### Логирование
- **Structured logs** через structlog. Никаких `print()`, никаких `logging.info(f"...")` с f-strings.
- **request_id / correlation_id** в каждом логе. Middleware устанавливает.
- **PII в логах ок,** но не в облачные logs (только в Sentry/PostHog).

### Тесты
- **Unit tests на services** — обязательно. Mock repositories.
- **Integration tests на routes** — обязательно. С реальной test БД (pytest fixture).
- **Coverage ≥80% на новом коде.**
- **Никаких тестов с реальными LLM-вызовами в CI.** Mock или recorded responses (VCR).

## НИКОГДА

- Никаких `Any` в типах. Если действительно нужен — комментарий с обоснованием.
- Никаких sync функций в async endpoints.
- Никаких `print()` для логирования.
- Никаких прямых session calls в routes/services.
- Никаких raw SQL без обоснования.
- Никаких новых dependencies без согласования. PR с обоснованием.
- Никаких изменений схемы БД без миграции Alembic.
- Никакого захардкоженного `if user.email == "admin@..."` — только role-based, через user.role enum.
- Никаких блокирующих операций в async handler (CPU-heavy → Celery task).

## API дизайн

- **REST для CRUD,** **WebSocket / SSE для streaming.**
- **Версионируем:** `/api/v1/...`
- **Пагинация cursor-based** для списков (не offset-based — медленно на больших таблицах).
- **Ошибки в формате RFC 7807** Problem Details:
  ```json
  {
    "type": "https://leardeep.com/errors/course-not-found",
    "title": "Course not found",
    "status": 404,
    "detail": "Course with id xyz does not exist",
    "instance": "/api/v1/courses/xyz"
  }
  ```
- **OpenAPI генерируется автоматически** через FastAPI. Frontend пулит схему.

## Background tasks (Celery)

Когда задачу выносим в Celery:
- Парсинг PDF / OCR (CPU-heavy)
- Topic extraction (LLM, длинный)
- Pre-generation концептов (long-running)
- Email отправка
- Очистка временных файлов (cron)
- Recompute mastery (если массово)

Когда оставляем в endpoint:
- CRUD операции
- Auth
- Получение данных для рендеринга
- Tutor chat (стримим напрямую)
- Single LLM-вызов <5s

## Производительность

- **API p95 latency < 500ms** (без LLM вызовов)
- **DB query p95 < 50ms** — иначе индекс или рефакторинг
- **No N+1 queries** — ловим в integration tests
- **Connection pooling:** SQLAlchemy pool_size=20, max_overflow=10 на ноду

## Ключевые ссылки

- [Главный CLAUDE.md](../CLAUDE.md)
- [AI/Prompt CLAUDE.md](ai/CLAUDE.md)
- [ADR-0001: Stack](../docs/adrs/0001-stack-choice.md)
- [ADR-0003: Cache strategy](../docs/adrs/0003-content-cache-strategy.md)
- [ТЗ §5.3 Backend](../техническое%20задание/ai_teacher_tz_v2.md)
- [ТЗ §7 Data model](../техническое%20задание/ai_teacher_tz_v2.md)
