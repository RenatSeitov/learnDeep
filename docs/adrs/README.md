# Architecture Decision Records

Список всех ADRs проекта. Обновляется Architect agent при добавлении новой записи.

| # | Название | Status | Date |
|---|---|---|---|
| [0001](0001-stack-choice.md) | Выбор технологического стека | Accepted | 2026-05-22 |
| [0002](0002-anti-hallucination.md) | Anti-hallucination протокол | Accepted | 2026-05-22 |
| [0003](0003-content-cache-strategy.md) | Стратегия кэширования контента | Accepted | 2026-05-22 |
| [0004](0004-fsrs-integration.md) | Интеграция FSRS (SRS алгоритм) | Accepted | 2026-05-22 |
| [0005](0005-llm-access-russia.md) | Доступ к LLM API из РФ | Draft | 2026-05-22 |
| [0006](0006-data-residency.md) | Data residency и 152-ФЗ consent | Draft | 2026-05-25 |

## Как добавлять новый ADR

1. Скопируй шаблон из [`docs/CLAUDE.md`](../CLAUDE.md) (раздел «Структура ADR»)
2. Назови файл `NNNN-short-name.md`, где NNNN — следующий номер
3. Добавь строку в таблицу выше
4. Открой PR

## Когда нужен ADR

См. [`docs/CLAUDE.md`](../CLAUDE.md) → раздел «Когда писать новый ADR».
