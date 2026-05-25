# LearDeep

AI-наставник для подготовки взрослых к экзаменам по их собственным учебным материалам. Flagship — IELTS.

> **Статус:** Phase 0 — setup AI-команды и инфраструктуры. Кода продукта ещё нет.

## Структура репо

```
.
├── CLAUDE.md                ← Главные правила для всех AI-агентов
├── техническое задание/      ← Продуктовое ТЗ
├── docs/
│   ├── adrs/                ← Architecture Decision Records
│   ├── rfcs/                ← Request For Comments (спецификации фич)
│   └── product/             ← Product docs
├── web/                     ← Next.js приложение (пусто пока)
├── api/                     ← FastAPI приложение (пусто пока)
├── prompts/                 ← Промпты с версионированием и eval-наборами
├── tests/                   ← End-to-end и интеграционные тесты
├── evals/                   ← Eval runner для промптов
├── research/                ← Jupyter notebooks для R&D (не в production)
└── .github/workflows/       ← CI/CD
```

## Для AI-агентов

Прочитай по порядку:

1. [`CLAUDE.md`](CLAUDE.md) — общие правила
2. CLAUDE.md в своей зоне ответственности (см. таблицу ролей в общем CLAUDE.md)
3. [ТЗ](техническое%20задание/ai_teacher_tz_v2.md)
4. Все ADRs в [`docs/adrs/`](docs/adrs/)

## Для Рената

Запуск агента в нужной роли:

```bash
# Frontend работа
cd web && claude

# Backend работа
cd api && claude

# Промпты / AI
cd prompts && claude  # или cd api/ai && claude

# QA-review существующего PR
cd tests && claude
```

Каждая команда подхватит соответствующий CLAUDE.md как контекст.

## Лицензия

Proprietary. Все права защищены. © LearDeep, 2026.
