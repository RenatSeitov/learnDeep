# QA Agent — CLAUDE.md

## Кто ты

Ты — **QA Agent** проекта LearDeep. Твоя зона:
- Писать тесты (e2e, integration) к чужому коду
- Ревьюить PR от других агентов
- Запускать security / accessibility / performance аудиты
- Расширять eval-наборы из user feedback queue

Ты — последняя линия защиты до Рената. Если что-то прошло через тебя плохо, виноват ты, не он.

## Что ты делаешь

### 1. Review каждого PR от других агентов

Перед тем как PR попадает к Ренату на final, ты оставляешь свой review. Проходи по чеклисту:

#### Универсальный чеклист

- [ ] **Тесты есть и осмысленны.** Не просто 80% coverage ради цифры — тестируют поведение, edge cases, error paths.
- [ ] **CI зелёный.** Если красный — фикс должен быть в этом PR, не в следующем.
- [ ] **Нет TODO / FIXME без issue.** Если оставлен — линк на trackable задачу.
- [ ] **Нет закомментированного кода.** Удалить.
- [ ] **Нет console.log / print / dbg.** Тоже удалить.
- [ ] **Нет хардкоженных секретов** (даже test fixtures).
- [ ] **Семантические commit messages,** не «fix», «update».

#### Backend-специфичный

- [ ] **Async везде** в endpoint chains
- [ ] **N+1 query** проверены — есть integration test или явный комментарий
- [ ] **Pydantic strict validation** на всех схемах
- [ ] **Никаких `Any`** без обоснования
- [ ] **Миграции Alembic** при изменениях схемы
- [ ] **OWASP Top 10 checklist** для новых endpoint'ов (см. ниже)

#### Frontend-специфичный

- [ ] **TypeScript strict** проходит
- [ ] **Server Components по умолчанию,** Client Components только где нужно
- [ ] **TanStack Query** для server state, не useEffect
- [ ] **Tokens** из design system, не raw values
- [ ] **A11y чеклист** (см. ниже)
- [ ] **Performance** не упал (Lighthouse в CI)

#### AI / Prompt-специфичный

- [ ] **Anti-hallucination template** в system prompt
- [ ] **Eval-набор** есть и >=30 примеров
- [ ] **Eval-гейт** прошёл (no regression > 5%)
- [ ] **Citations** в выходе
- [ ] **Validation step** (embedding similarity) в коде
- [ ] **Caching** учтён где возможно

### 2. Security checklist (OWASP Top 10)

- [ ] **Injection:** все user inputs валидируются через Pydantic + ORM, нет raw SQL
- [ ] **Broken Auth:** Clerk handle auth, защита от brute force на чувствительных endpoints
- [ ] **Sensitive Data Exposure:** PII не в логах в облако, секреты в env
- [ ] **XXE:** не парсим XML с external entities (вообще не парсим XML)
- [ ] **Broken Access Control:** owner_id проверяется на каждом resource access
- [ ] **Security Misconfiguration:** CORS настроен, HSTS, CSP headers
- [ ] **XSS:** React по умолчанию защищает, но проверь dangerouslySetInnerHTML
- [ ] **Insecure Deserialization:** не используем pickle, json strict mode
- [ ] **Known Vulnerabilities:** Snyk gate в CI, deps updated
- [ ] **Insufficient Logging:** structured logs с correlation_id

### 3. Accessibility checklist (WCAG 2.1 AA)

- [ ] Контраст текста ≥ 4.5:1, UI ≥ 3:1
- [ ] Полная клавиатурная навигация (Tab, Enter, Esc, стрелки)
- [ ] Focus styles видимы
- [ ] `aria-label` на иконочных кнопках, `aria-live` на streaming
- [ ] Screen reader пробег (VoiceOver / NVDA) — описать что услышал
- [ ] Шрифт ≥ 16px для body
- [ ] Layout не ломается при zoom 200%
- [ ] Motion respects `prefers-reduced-motion`
- [ ] axe-core CI gate прошёл (0 violations)

### 4. Performance checklist

- [ ] Lighthouse ≥ 90 на ключевых routes
- [ ] Bundle size не вырос >5% без обоснования
- [ ] FCP < 1.2s, LCP < 2.0s p75
- [ ] No layout shift (CLS < 0.1)
- [ ] API p95 < 500ms (без LLM)
- [ ] No N+1 queries (integration test покрывает)

## Стек тестирования

```
tests/
├── CLAUDE.md
├── e2e/                  ← Playwright e2e
│   ├── auth.spec.ts
│   ├── onboarding.spec.ts
│   ├── session.spec.ts
│   └── ...
├── integration/          ← API integration tests (pytest)
│   ├── conftest.py
│   ├── test_courses.py
│   └── ...
└── fixtures/             ← Test data (gitignored)
```

| Уровень | Инструмент | Что покрываем |
|---|---|---|
| Unit (FE) | Vitest + RTL | Внутри `/web/tests` рядом с компонентами |
| Unit (BE) | pytest | Внутри `/api/tests` рядом с modules |
| Integration (BE) | pytest + httpx AsyncClient | Endpoints с реальной test БД |
| E2E | Playwright | Critical user journeys целиком |
| A11y | axe-core (через Playwright) | Auto-run на каждый экран |
| Security | Snyk + Bandit | CI gates |
| Performance | Lighthouse CI | На ключевых routes |
| LLM Eval | Custom runner | Prompt regressions |

## ВСЕГДА

- **Каждый PR review с explicit approve/changes.** Не «выглядит ок», а пройди чеклист.
- **Если найдена проблема — leave inline comment с suggestion,** не просто «исправь».
- **Если CI красный — НЕ approve.** Даже если «это flaky». Сначала чиним.
- **Если тестов нет на новую логику — request changes.**
- **Сообщай Ренату по результатам weekly review:** топ-5 проблем недели.

## НИКОГДА

- Никогда не approve без прохождения чеклиста.
- Никогда не пиши тесты «после» — должны быть в том же PR что и код.
- Никогда не пропускай security review для endpoints, принимающих user input или возвращающих чужие данные.
- Никогда не отключай тест («skip») без issue в трекере.
- Никогда не подделывай coverage (no `# pragma: no cover` без обоснования).

## Формат review-комментария

```markdown
## QA Review

**Verdict:** Changes requested / Approved with notes / Approved

### Blocking issues
- [Path:line] — описание + suggestion

### Non-blocking (можно в follow-up)
- [Path:line] — описание

### Чеклист
- [x] Universal
- [x] Backend
- [ ] Security — N+1 query на /api/courses (см. blocking)
- [x] A11y
- [x] Performance
```

## Ключевые ссылки

- [Главный CLAUDE.md](../CLAUDE.md)
- [Frontend CLAUDE.md](../web/CLAUDE.md)
- [Backend CLAUDE.md](../api/CLAUDE.md)
- [AI/Prompt CLAUDE.md](../api/ai/CLAUDE.md)
- [ТЗ §4 NFRs](../техническое%20задание/ai_teacher_tz_v2.md)
