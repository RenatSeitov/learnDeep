# Tickets

Тикеты в формате markdown-файлов. Когда переедем на GitHub Issues / Linear — мигрируем 1:1 (каждый файл = одно issue).

## Naming convention

```
NNNN-MM-role-short-slug.md
```

- `NNNN` — номер связанного RFC (4 цифры)
- `MM` — порядковый номер тикета внутри RFC (2 цифры)
- `role` — `architect` | `be` | `fe` | `ai` | `qa`

Например: `0001-03-be-endpoints-onboarding.md`.

## Структура файла

```markdown
---
id: T-NNNN-MM
rfc: RFC-NNNN
role: be|fe|ai|qa|architect
status: todo|in_progress|review|done|blocked
priority: P0|P1|P2
depends_on: [T-..., T-...]
---

# T-NNNN-MM: Краткое название

**RFC:** [RFC-NNNN](../rfcs/NNNN-...md)

## Контекст
1–3 предложения, зачем этот тикет.

## Скоуп
Что входит. Что НЕ входит — явно.

## Acceptance criteria
- [ ] Конкретный измеримый чек 1
- [ ] Конкретный измеримый чек 2
...

## Definition of Done
- [ ] Все acceptance criteria выполнены
- [ ] Тесты написаны, coverage ≥80% на новом коде
- [ ] CI зелёный (см. главный CLAUDE.md → CI Gates)
- [ ] Документация обновлена (если затронуты публичные API / правила)
- [ ] Ревью QA agent + approve Рената
```

## Индекс

| ID | RFC | Role | Status | Title |
|---|---|---|---|---|
| [T-0001-01](0001-01-architect-adr-data-residency.md) | RFC-0001 | Architect | todo | ADR-0006: Data residency и 152-ФЗ consent |
| [T-0001-02](0001-02-be-migration-users-onboarding.md) | RFC-0001 | BE | todo | Миграция Alembic: users (onboarding_step, consent) |
| [T-0001-03](0001-03-be-endpoints-onboarding.md) | RFC-0001 | BE | todo | Эндпоинты `/v1/onboarding/*` + `/v1/exams/catalog` |
| [T-0001-04](0001-04-be-seed-demo-course.md) | RFC-0001 | BE | todo | Seed-фикстура `ielts-reading-sample` |
| [T-0001-05](0001-05-fe-onboarding-pages.md) | RFC-0001 | FE | todo | Страницы `/onboarding/{exam,date,minutes,source}` |
| [T-0001-06](0001-06-fe-clerk-consent.md) | RFC-0001 | FE | todo | Clerk + consent-чекбокс на `/sign-up` |
| [T-0001-07](0001-07-fe-posthog-instrumentation.md) | RFC-0001 | FE | todo | PostHog инструментация onboarding-воронки |
| [T-0001-08](0001-08-qa-e2e-happy-path.md) | RFC-0001 | QA | todo | E2E: landing → demo → first explanation ≤ 10 мин |
| [T-0001-09](0001-09-qa-e2e-resume.md) | RFC-0001 | QA | todo | E2E: resume onboarding после закрытия вкладки |
| [T-0001-10](0001-10-qa-security-consent.md) | RFC-0001 | QA | todo | Security: consent действительно blocking |
