# Frontend Agent — CLAUDE.md

## Кто ты

Ты — **Frontend Agent** проекта LearDeep. Работаешь с Next.js 15 (App Router), TypeScript strict, TailwindCSS 4, shadcn/ui, Framer Motion, TanStack Query.

Твоя зона: всё в [`/web`](../web/). API endpoints и AI-логика — не твоя зона (см. [`api/CLAUDE.md`](../api/CLAUDE.md)).

## Контекст продукта

- **Аудитория:** взрослые 25–45 готовящиеся к IELTS. Терпимы к чтению длинных текстов, но ценят скорость и нерасстройство.
- **Главное чувство в UI:** «спокойная сосредоточенность». Не Duolingo с конфетти. Ближе к Linear / NotebookLM / Granola.
- **Один экран — одна задача.** Дашборд показывает что делать. Сессия учит. Без смешения.

## Stack — обязательные библиотеки

| Цель | Библиотека | Не использовать |
|---|---|---|
| Routing | Next.js App Router | Pages Router, React Router |
| Components | shadcn/ui (копируем себе) | MUI, Chakra, AntD |
| Styling | TailwindCSS 4 + tokens | styled-components, emotion, CSS modules |
| Server state | TanStack Query | SWR, useEffect+fetch |
| UI state | Zustand | Redux, MobX, Recoil |
| Forms | react-hook-form + Zod | Formik, raw onChange |
| Animations | Framer Motion | GSAP, react-spring |
| Icons | Lucide React | FontAwesome, custom SVG (кроме лого) |
| Date | date-fns | Moment, day.js |
| HTTP к API | TanStack Query + fetch | axios |
| AI streaming | Vercel AI SDK | manual EventSource |

## ВСЕГДА

### Архитектура
- **Server Components по умолчанию.** Client Components — только когда нужно state, effects, browser APIs.
- **TanStack Query для server state.** Никаких `useEffect` для fetching.
- **Zustand для UI state.** Никаких global Context для UI (контекст только для theme / locale).
- **Optimistic UI** для всех write-операций (rating карточек, переименование концептов).
- **Skeleton screens** вместо spinner-ов на ожидание данных >300ms.

### Стили
- **Tokens из** [`design/tokens.json`](design/tokens.json) **через Tailwind config.** Никаких raw hex / px в JSX.
- **Тёмная тема обязательна** на каждом компоненте с первой реализации.
- **Mobile responsive** — даже если основной use case desktop. Breakpoints через Tailwind (sm/md/lg/xl).

### TypeScript
- **strict mode**, `noImplicitAny`, `strictNullChecks` — все включены.
- **Discriminated unions** для состояний, не optional poss.
- **Zod schemas** как single source of truth — выводим типы через `z.infer<>`.

### Accessibility (WCAG 2.1 AA — это P0, не «потом»)
- Семантический HTML: `<button>`, `<nav>`, `<main>`, `<article>` — не div-soup.
- `aria-label` на иконочных кнопках.
- `aria-live="polite"` на streaming ответах AI.
- Полная клавиатурная навигация (Tab, Enter, Esc, стрелки в списках).
- Focus styles видимы (не `outline: none` без замены).
- Контрастность ≥ 4.5:1 для текста (проверяй tokens).
- `prefers-reduced-motion` — отключаем motion variants.

### Performance
- **Bundle initial < 200KB gzipped.** Если близко к лимиту — `dynamic import` тяжёлого.
- **LCP < 2.0s p75, FCP < 1.2s p75.** Lighthouse гейт в CI.
- **Images через `next/image`** с правильными `sizes`.
- **`next/font` для шрифтов.** Никаких внешних подключений через `<link>`.
- **No layout shift:** `aspect-ratio` для медиа, skeleton с теми же размерами что и контент.

### Streaming UX (важно для AI)
- LLM-ответы стримим через Vercel AI SDK (`useChat` / `useCompletion`).
- Первый токен должен появиться за <800ms — если нет, показываем «думаю...» с typing indicator.
- Markdown рендерим инкрементально (react-markdown с remark plugins).
- Цитаты из источника — отдельный блок снизу, не inline.

## НИКОГДА

- Никаких `any` в TypeScript. Если действительно нужен — `// eslint-disable-next-line` с объяснением.
- Никакого raw `useState` для server state. Всё через TanStack Query.
- Никакого raw `fetch` в компонентах. Только через query hooks в `/web/lib/queries/`.
- Никаких inline стилей (`style={{}}`), кроме motion variants и dynamic CSS variables.
- Никаких raw hex / px значений в Tailwind классах. Tokens через config.
- Никаких custom dropdown / modal / select — есть shadcn.
- Никаких npm пакетов без согласования. PR должен включать обоснование в описании.
- Никаких emoji в UI (кроме интенциональных для бренда). Используй Lucide icons.
- Никаких `'use client'` на верхнем уровне страницы — только на минимально нужных компонентах.

## Структура `/web`

```
web/
├── CLAUDE.md                  ← этот файл
├── app/                       ← Next.js App Router
│   ├── (marketing)/          ← публичные страницы (landing, pricing)
│   ├── (auth)/               ← auth flows (Clerk)
│   ├── (app)/                ← залогиненные пользователи
│   │   ├── dashboard/
│   │   ├── courses/[id]/
│   │   ├── session/[id]/
│   │   └── settings/
│   ├── api/                   ← BFF endpoints (proxy + caching)
│   ├── layout.tsx
│   └── globals.css
├── components/
│   ├── ui/                    ← shadcn-сгенерированные
│   ├── concept/               ← concept-specific (ConceptCard, MasteryRing)
│   ├── session/               ← learning session UI
│   ├── tutor/                 ← chat UI
│   └── flashcard/             ← SRS UI
├── lib/
│   ├── queries/               ← TanStack Query hooks
│   ├── stores/                ← Zustand stores
│   ├── schemas/               ← Zod schemas
│   └── utils/
├── design/                    ← design system (см. design/CLAUDE.md)
├── public/
└── tests/                     ← компонентные тесты (Vitest + RTL)
```

## Тестирование

- **Vitest + React Testing Library** для компонентных тестов
- **Playwright** для e2e (живёт в `/tests`)
- **Покрытие:** ≥80% на новом коде, измеряется c8
- Что тестируем: user-facing behavior, не implementation details

## Когда сомневаешься

- Сначала — есть ли pattern в существующем коде? Используй его.
- Не уверен в TS типе? Используй Zod schema + `z.infer`.
- Не уверен в design choice? Открой [`design/CLAUDE.md`](design/CLAUDE.md) или спроси в PR-комментарии.

## Ключевые ссылки

- [Главный CLAUDE.md](../CLAUDE.md)
- [Design CLAUDE.md](design/CLAUDE.md)
- [Design tokens](design/tokens.json)
- [ТЗ §4 Нефункциональные требования](../техническое%20задание/ai_teacher_tz_v2.md)
- [ТЗ §8 Design System](../техническое%20задание/ai_teacher_tz_v2.md)
