# LearDeep — Техническое задание v2.0

**AI-наставник для подготовки взрослых к профессиональным экзаменам**

> Версия: 2.0 (Май 2026)
> Статус: финальный документ для запуска разработки
> Заменяет: `ai_teacher_tz_markdown.md` (v1, оставлен как референс)

---

## Содержание

0. [Executive Summary](#0-executive-summary)
1. [Продуктовое определение](#1-продуктовое-определение)
2. [User journeys](#2-user-journeys)
3. [Функциональные требования](#3-функциональные-требования)
4. [Нефункциональные требования](#4-нефункциональные-требования)
5. [Архитектура](#5-архитектура)
6. [AI-стратегия и юнит-экономика](#6-ai-стратегия-и-юнит-экономика)
7. [Data model](#7-data-model)
8. [Design system](#8-design-system)
9. [Risk register](#9-risk-register)
10. [Roadmap](#10-roadmap)
11. [Метрики успеха](#11-метрики-успеха)
12. [Out of scope (явно отрезано)](#12-out-of-scope)
13. [Открытые решения](#13-открытые-решения)
14. [AI Team Operating Model](#14-ai-team-operating-model)

---

## 0. Executive Summary

**Продукт:** LearDeep — веб-приложение, в котором взрослый профессионал загружает учебные материалы (PDF/ePub/TXT), получает автоматически сгенерированный персональный курс подготовки к экзамену и проходит его в формате коротких ежедневных сессий с AI-наставником и интервальными повторениями.

**Аудитория v1.0:** Русскоязычные взрослые 25–45, готовящиеся к **IELTS** (flagship экзамен для запуска). Архитектура расширяется на ACCA/CFA, PMP, AWS/Azure, госэкзамены в Phase 3.

**Уникальная позиция:**
Среди существующих продуктов нет ни одного, который объединяет три вещи:
- грамотная работа со **своим** материалом (как NotebookLM)
- **системное обучение** с упражнениями и mastery (как Khan)
- **долговременное удержание** через SRS (как Anki)

**Бизнес-модель (hybrid):**
- **IELTS Sprint** ₽7900 разово — полный Pro на 90 дней (главный SKU, совпадает с exam timeline)
- **Pro Annual** ₽9900/год — безлимит для long-term learners
- **Free** — 1 курс ≤ 50 стр, 20 сообщений тьютору/день, 5 SRS-карточек/день
- **Trial** — 7 дней Pro без карты
- Биллинг: **ЮКасса** (приоритет) + CloudPayments (backup), юрлицо **ИП в РФ**

**Команда и сроки:** **AI-агенты через Claude Code** + Ренат как product owner / final code reviewer (не наём людей). Бюджет $20–50k идёт в LLM API + инфру + маркетинг. **MVP за 8–16 недель** (Phase 0 расширен до 3 нед для setup AI-команды).

**North Star Metric:** Weekly Active Days per User. Цель к концу Q1 после запуска: **3.0+**.

**Главный риск:** галлюцинации AI и плохой парсинг PDF. Митигация — strict source grounding + обязательный confirm-шаг структуры курса перед генерацией контента.

**Главный wedge перед конкурентами:** на русском рынке для взрослых self-learners аналогов нет. ChatGPT не знает плана. Anki требует ручной работы. Skyeng — это про преподавателей. NotebookLM не учит. Мы — единственные.

---

## 1. Продуктовое определение

### 1.1 Vision (1 предложение)

> «Через 12 месяцев пользователь говорит: *LearDeep — единственная причина, по которой я сдал свой экзамен, не выгорев.*»

### 1.2 Целевая аудитория

**Primary persona — «Карьерист на сертификации»**
- 28–40 лет, работает full-time
- Готовится к сертификации, нужной для повышения / релокации / смены роли
- Имеет 30–60 минут в день (вечер или утро)
- Главная боль: «начинаю учиться → нет структуры → бросаю → чувствую вину → начинаю заново»
- Готов платить $10–20/мес из своего кармана
- Примеры экзаменов: IELTS, CFA, PMP, AWS Solutions Architect, ACCA, NMC (сёстры в UK)

**Secondary persona — «Эмигрант перед экзаменом»**
- 25–45 лет, готовится к языковому/профессиональному экзамену для переезда
- Бюджет ограничен, но мотивация максимальная
- Часто учится ночью / в дороге
- Главная боль: «не могу позволить тьютора, ChatGPT не знает мой учебник»

**Anti-persona — кого мы НЕ обслуживаем в v1.0:**
- Школьники (другие регуляторные требования, родители покупают, иной UX)
- Студенты вузов на сезонные сессии (низкий ARPU, высокая seasonality)
- Корпоративные клиенты (B2B sales cycle несовместим с MVP)
- Изучающие что-то «вообще» без чёткой цели (нет success-метрики, плохая retention)

### 1.3 Ценностное предложение

**Что пользователь получает:**
1. Загружает свой учебник или официальный материал к экзамену
2. За 3–5 минут получает структурированный план подготовки с оценкой времени до готовности
3. Ежедневно проходит сессии по 15–30 минут: новые концепты + повторение забытого
4. Получает объяснения, которые ссылаются на конкретные страницы его материала
5. Перед экзаменом проходит mock-тесты в формате реального экзамена

**Что пользователь НЕ получает в v1.0 (и это нормально):**
- Преподавателя-человека (только AI)
- Расписание / классы (только self-paced)
- Социальное (только индивидуально)
- Гарантию сдачи (никто не даёт)

### 1.4 Позиционирование

Phrase-builder для маркетинга:
> «LearDeep — это **NotebookLM, который тебя реально учит**. Загрузи свой учебник — получи план, упражнения и повторения. Готовься к экзамену без преподавателя.»

### 1.5 Бизнес-модель — Hybrid

**Почему hybrid, а не классическая подписка:** exam prep — это inherently short-term (2–4 месяца до экзамена → ушёл). Чистая подписка оптимизирует под long retention, что плохо матчится с поведением аудитории. Pay-once Sprint совпадает с timeline экзамена и психологически приемлемее для adults (нет «subscription anxiety» с auto-renewal).

| Тариф | Цена | Что внутри | Кому |
|---|---|---|---|
| **Free** | ₽0 | 1 курс ≤ 50 стр, 20 сообщений тьютору/день, 5 SRS-карточек/день | Попробовать |
| **🎯 IELTS Sprint** | **₽7900 разово** | Полный Pro на **90 дней** с даты покупки | Готовлюсь к конкретной дате |
| **Pro Annual** | **₽9900/год** | Безлимит курсов и времени | Учусь долго / несколько экзаменов |
| **Trial** | 7 дней | Полный Pro без карты, после — Free | Стартовый |

**Главный SKU — Sprint.** Annual — для тех, кто остался после первого экзамена (естественный апселл на TOEFL / профессиональные certs в Phase 3).

**Платёжная инфраструктура:** **ЮКасса** основная (РФ карты, ИП), **CloudPayments** в коде как backup. Stripe держим в адаптере для будущей международной экспансии.

**Юридическое лицо:** ИП в РФ (УСН 6%).

**Refund policy:** возврат в течение 14 дней без вопросов (consumer-friendly, снижает hesitation на покупке).

**Unit economics (расчёт ниже в §6):**
- AOV (Sprint): ₽7900 за 90 дней
- LLM-стоимость на Sprint-юзера за 90 дней: ~$3.6 (~₽320)
- Платёжный процессинг: ~3% (₽240)
- **Gross margin на Sprint: ~93%** — очень здоровая экономика, можно агрессивно вкладывать в качество

**Возможный A/B на ценах** (запускаем после 200 платящих, не раньше):
- Базовая: ₽7900 Sprint / ₽9900 Annual
- B: ₽5900 / ₽12900 (дешевле вход, дороже long-term)
- C: ₽9900 / ₽14900 (премиум-позиционирование)

---

## 2. User journeys

Описаны 5 критичных пользовательских путей. Любая фича в MVP должна обслуживать хотя бы один из них.

### 2.1 Первый запуск — путь до «aha-момента» (T+0 до T+10 мин)

**Цель:** За 10 минут от первого открытия пользователь должен получить *первое объяснение*, основанное на *его* материале. Это «aha».

```
0:00  Лендинг → «Попробовать бесплатно»
0:30  Регистрация (email + magic link или Google OAuth) — без пароля
0:45  Onboarding-вопрос #1: «К какому экзамену готовишься?»
       [список топ-20 + поле «Другое»]
1:00  Onboarding-вопрос #2: «Когда экзамен?»
       [через 1 нед / 1 мес / 3 мес / нет даты]
1:15  Onboarding-вопрос #3: «Сколько минут в день готов уделять?»
       [15 / 30 / 45 / 60]
1:30  Экран: «Загрузи материал или попробуй демо-курс»
       [DEMO загружается мгновенно — IELTS Reading Sample, готовый]
2:00  [Если демо] показываем первый концепт → «Aha» наступает.
       [Если свой PDF] показываем live-progress парсинга
3:30  Парсинг завершён → показываем сгенерированную структуру курса
       Пользователь МОЖЕТ переименовать / слить / удалить концепты
4:00  Подтверждение → запуск pre-gen первых 5 концептов в фоне
4:30  Первая сессия: концепт #1 → объяснение → пример → 1 вопрос
9:30  Завершение первой сессии → «Завтра тебя ждут 3 повторения и 1 новый концепт»
       Запрос на push-уведомления / email-напоминание
```

**Контроль качества:** инструментируем каждый шаг через PostHog. Если drop-off >20% на любом шаге — это P0 для следующей итерации.

### 2.2 Ежедневная сессия (T+24h+)

```
0:00  Пользователь открывает приложение / кликает push
       Дашборд показывает ОДИН большой CTA:
       «Сегодня: 5 повторений + 1 новый концепт (≈25 мин)»
0:05  Клик → автоматически входим в сессию
0:10  SRS-карточки (повторения сначала, пока мозг свежий)
       Каждая: вопрос → ответ → confidence rating (4 кнопки)
5:00  Новый концепт: объяснение → пример → проверка понимания
       AI-тьютор доступен по «не понял» в любой момент
20:00 Финиш: показываем дельту mastery, streak обновлён
21:00 Опционально: micro-survey «Что было трудно?» (1 клик, 3 кнопки)
```

**Принципы:**
- Никакого «выбери что учить» — мы сами знаем
- Никакого «настрой алгоритм SRS» — мы сами знаем
- Никакого ожидания > 1s между шагами (всё pre-generated в фоне)

### 2.3 Загрузка нового материала (любой момент)

```
0:00  Sidebar → «Новый курс»
0:30  Drag&drop / file picker → PDF/ePub/TXT до 30МБ
0:45  Upload progress bar (server-side)
1:00  Backend начинает: OCR (если нужен) → parsing → chunking → topic extraction
       Frontend показывает honest progress: «Извлекаю текст… Нашёл 247 страниц… Выделяю темы…»
3:00  Готова draft-структура курса: 12–25 концептов, иерархия
       Пользователь видит карту, может: переименовать / слить / удалить / переставить
       Кнопка «Сгенерировать курс» disabled, пока пользователь не подтвердит
4:00  Подтверждение → pre-gen контента в фоне → возврат на дашборд
       На дашборде: «Курс «X» готовится, можно начать через ~2 минуты»
```

**Критично:** confirm-шаг структуры — это анти-галлюцинация на самом раннем этапе. Если AI неправильно разбил материал — пользователь чинит ДО того, как мы потратим деньги на генерацию.

### 2.4 Подготовка к mock exam (за 1–2 недели до даты)

```
T-14d  Система автоматически предлагает «Пробный экзамен» на дашборде
T+0    Пользователь принимает → 30–90 мин (зависит от формата экзамена)
       UI имитирует формат: таймер, навигация между вопросами, флаги
T+60m  Завершение → показываем результат + breakdown по топикам
       Слабые места автоматически добавляются в усиленные повторения
T+61m  «Следующий пробник через 5 дней» — добавлено в расписание
```

В MVP формат mock exam **унифицированный** (MCQ + short answer). Кастомизация под конкретные экзамены — Phase 2.

### 2.5 Возврат после пропуска (T+3d или более)

Самый недооценённый сценарий. Большинство платформ его проваливают.

```
0:00  Пользователь возвращается после 3+ дней пропуска
0:01  НЕ показываем «Ты пропустил! У тебя X непрочитанных карточек!»
      ВМЕСТО ЭТОГО: «С возвращением. Возьмём 10 минут лёгкого повторения?»
0:05  Запускается reduced-load сессия: только самые важные карточки, без новых концептов
0:15  Финиш → восстанавливаем streak (с freeze-механикой)
```

**Принцип:** возврат — это победа, не наказание. Drop-after-1-miss это убийца retention.

---

## 3. Функциональные требования

Каждое требование имеет ID для отслеживания (FR-NNN), статус приоритета (P0 = must, P1 = should, P2 = nice), и acceptance criteria.

### 3.1 Auth & Onboarding

| ID | Требование | Приоритет |
|---|---|---|
| FR-001 | Регистрация через email magic link (Clerk / Supabase Auth) | P0 |
| FR-002 | Регистрация через Google OAuth | P0 |
| FR-003 | Регистрация через Yandex ID | P1 |
| FR-004 | Onboarding: 3 вопроса (экзамен, дата, минут/день) сохраняются в профиль | P0 |
| FR-005 | Демо-курс «IELTS Reading Sample» доступен сразу без загрузки своего | P0 |
| FR-006 | Профиль: имя, аватар, целевой экзамен, дата, цель минут/день — редактируемые | P0 |
| FR-007 | Удаление аккаунта (GDPR/152-ФЗ) с каскадным удалением данных за ≤72ч | P0 |

**Acceptance для FR-001:** при отсутствии аккаунта email → magic link → клик → залогинен. Никаких паролей в v1.0.

### 3.2 Course Generation

| ID | Требование | Приоритет |
|---|---|---|
| FR-010 | Загрузка файлов: PDF (текстовый и сканы через OCR), ePub, TXT, max 30МБ, max 500 стр | P0 |
| FR-011 | Прогресс парсинга в реальном времени (WebSocket / SSE) | P0 |
| FR-012 | Topic extraction: 5–30 концептов на курс, иерархия до 2 уровней | P0 |
| FR-013 | **Confirm-шаг:** пользователь видит draft-структуру, может редактировать ДО запуска генерации | P0 |
| FR-014 | Pre-generation первых 5 концептов в фоне после confirm | P0 |
| FR-015 | Генерация на лету для остальных концептов (по мере прохождения) | P0 |
| FR-016 | Каждое объяснение содержит ссылки на конкретные страницы источника | P0 |
| FR-017 | Чтение из ePub-метаданных (главы) для seed-сегментации | P1 |
| FR-018 | OCR через Tesseract или Cloud Vision для сканов | P0 |
| FR-019 | Поддержка кириллицы и латиницы в OCR | P0 |
| FR-020 | Максимум 5 курсов на пользователя одновременно (Pro), 1 (Free) | P0 |

**Acceptance для FR-016:** в каждом explanation-блоке есть кнопка «📖 стр. 47» которая открывает PDF на этой странице.

### 3.3 Learning Session

| ID | Требование | Приоритет |
|---|---|---|
| FR-030 | Сессия = 1 концепт на экране (fullscreen режим, не дашборд) | P0 |
| FR-031 | Структура концепта: Explanation → Example → Mini-check (1 вопрос) → Feedback | P0 |
| FR-032 | Кнопка «Объясни проще» на любом блоке → AI перефразирует | P0 |
| FR-033 | Кнопка «Покажи другой пример» → AI генерирует новый пример | P0 |
| FR-034 | Кнопка «Подсказка» в mini-check → не сразу ответ, а наводящий вопрос | P0 |
| FR-035 | Streaming ответов везде где текст >2 предложений | P0 |
| FR-036 | Сохранение прогресса автоматически каждые 5s (нельзя потерять сессию) | P0 |
| FR-037 | Возможность поставить сессию на паузу и вернуться позже | P0 |
| FR-038 | Confidence rating после mini-check: «Снова / Трудно / Норм / Легко» (4 кнопки) | P0 |
| FR-039 | Лимит сессии настраивается: 15/30/45/60 мин, дефолт из onboarding | P0 |

**Acceptance для FR-030:** на странице сессии нет sidebar, нет дашбордовских виджетов, нет ничего кроме контента концепта и контролов навигации.

### 3.4 SRS Engine

| ID | Требование | Приоритет |
|---|---|---|
| FR-050 | Алгоритм: **FSRS v5** (использовать готовую референс-имплементацию, не писать свою) | P0 |
| FR-051 | После прохождения концепта → 3–5 карточек автоматически создаются для SRS | P0 |
| FR-052 | Карточки бывают типов: cloze, MCQ, short-answer | P0 |
| FR-053 | Ежедневный лимит «новых» карточек: 10 (Pro), 3 (Free) | P0 |
| FR-054 | Ежедневный лимит «повторений»: безлимит (Pro), 20 (Free) | P0 |
| FR-055 | Streak с **2 freeze tokens в неделю** (даём 2 дня пропуска бесплатно) | P0 |
| FR-056 | Reduced-load сессия после 3+ дней пропуска (только critical reviews) | P0 |
| FR-057 | Прогноз: «При текущем темпе ты дойдёшь до 80% mastery к: ДАТА» | P1 |

### 3.5 AI Tutor Chat

| ID | Требование | Приоритет |
|---|---|---|
| FR-070 | Чат всегда привязан к контексту: либо к курсу, либо к конкретному концепту | P0 |
| FR-071 | **Strict source grounding:** каждый ответ цитирует источник или говорит «не найдено в материале» | P0 |
| FR-072 | Streaming ответов | P0 |
| FR-073 | История чата сохраняется в БД, доступна позже | P0 |
| FR-074 | Лимит сообщений в день: безлимит Pro, 20 Free | P0 |
| FR-075 | Кнопки quick-actions: «Объясни», «Дай пример», «Запутался», «Подсказку» | P0 |
| FR-076 | При вопросе «вне материала» — мягкий отказ с предложением загрузить релевантный источник | P0 |
| FR-077 | Возможность отметить ответ как «неверный» → попадает в quality eval queue | P1 |

**Anti-hallucination протокол (детально в §6.5):**
- Каждый промпт явно требует: «отвечай ТОЛЬКО на основе предоставленного контекста из материала пользователя»
- Если контекст не содержит ответа — модель отвечает «Этой информации нет в твоём материале. Хочешь добавить источник?»
- Каждый ответ автоматически проверяется на embedding-similarity к источнику (>0.7 для «valid»)

### 3.6 Progress & Mastery

| ID | Требование | Приоритет |
|---|---|---|
| FR-090 | Mastery на концепт: 4 уровня (не начато / знакомство / уверенно / закреплено) | P0 |
| FR-091 | Расчёт mastery: смесь FSRS retrievability + recent quiz performance | P0 |
| FR-092 | Дашборд показывает overall progress, weak areas, daily streak | P0 |
| FR-093 | Course map: дерево/граф концептов с цветом по mastery | P0 |
| FR-094 | Экспорт прогресса в PDF (Pro) | P2 |
| FR-095 | Уведомление о достижениях: «Закрепил концепт X», «7 дней подряд» | P1 |

### 3.7 Mock Exams

| ID | Требование | Приоритет |
|---|---|---|
| FR-110 | Шаблон mock-теста: 20–30 MCQ + 3–5 short-answer | P0 |
| FR-111 | Таймер с countdown, имитация экзамена | P0 |
| FR-112 | Результат с breakdown по топикам | P0 |
| FR-113 | Слабые места автоматически усиливают приоритет в SRS | P0 |
| FR-114 | Возможность пройти mock не раньше 80% завершения курса (защита от деморализации) | P1 |
| FR-115 | History всех попыток mock-тестов | P1 |

### 3.8 Billing (Hybrid: Sprint + Annual)

| ID | Требование | Приоритет |
|---|---|---|
| FR-130 | Интеграция с **ЮКассой** (основной провайдер, ИП РФ, УСН 6%) | P0 |
| FR-131 | 7-дневный trial без карты, после — Free автоматически | P0 |
| FR-132 | **IELTS Sprint** ₽7900 разово, активирует Pro на 90 дней | P0 |
| FR-133 | **Pro Annual** ₽9900/год, auto-renewal с email-уведомлением за 7 дней | P0 |
| FR-134 | Отмена Annual в один клик из настроек | P0 |
| FR-135 | Возврат в течение 14 дней без вопросов (consumer-friendly policy) | P0 |
| FR-136 | По истечении Sprint (90 дней): автодаунгрейд до Free + email с предложением Annual | P0 |
| FR-137 | Adapter-layer для CloudPayments (backup провайдер) и Stripe (международные карты в будущем) | P1 |
| FR-138 | Чеки 54-ФЗ через ЮКассу (автоматически) | P0 |
| FR-139 | Грейс-период 3 дня при failed payment на Annual + retry-email | P0 |

### 3.9 Settings & Notifications

| ID | Требование | Приоритет |
|---|---|---|
| FR-150 | Email-напоминания: ежедневное в выбранное время | P0 |
| FR-151 | Web push-уведомления (после permission) | P0 |
| FR-152 | Темы оформления: light / dark / auto | P0 |
| FR-153 | Язык интерфейса: русский в v1.0, англ. через i18n-слой (готовность к расширению) | P0 |
| FR-154 | Изменение целевой даты экзамена → пересчёт расписания | P0 |
| FR-155 | Pause learning (отпуск, болезнь) на 1–30 дней | P0 |

---

## 4. Нефункциональные требования

### 4.1 Performance

| Метрика | Цель | Бенчмарк |
|---|---|---|
| **FCP** (First Contentful Paint) | < 1.2s p75 | Linear: 0.9s |
| **LCP** (Largest Contentful Paint) | < 2.0s p75 | Linear: 1.4s |
| **TTI** (Time To Interactive) | < 2.5s p75 | NotebookLM: ~2.1s |
| **API response p95** | < 500ms (без LLM) | — |
| **LLM streaming first token** | < 800ms p95 | Anthropic: 600–900ms |
| **Lighthouse Performance** | ≥ 90 на всех ключевых экранах | — |
| **Bundle size (initial)** | < 200KB gzipped | — |

### 4.2 Accessibility

- **WCAG 2.1 AA** соответствие (это нон-нейтрабельно — взрослая аудитория, многие с очками)
- Контрастность ≥ 4.5:1 для текста, ≥ 3:1 для UI
- Полная навигация с клавиатуры
- Screen reader совместимость (aria-* labels)
- Reduced motion mode (для тех у кого укачивает)
- Шрифт минимум 16px, увеличиваемый до 200% без поломки

### 4.3 Security & Privacy

- HTTPS everywhere, HSTS, secure cookies
- Шифрование загруженных файлов **at rest** (AES-256, ключи в KMS)
- Auto-delete загруженных файлов через **90 дней неактивности** (с email-предупреждением за 7 дней)
- Rate limiting на API: 100 req/min на пользователя, 10 req/min на LLM
- CSRF protection, CSP headers
- No password storage (magic link / OAuth only)
- **152-ФЗ compliance** (Россия): данные пользователей в РФ либо явный consent на трансграничную передачу
- **GDPR-ready** для будущего расширения: data export, right to be forgotten
- Privacy policy на русском, понятная (не юридический мусор)

### 4.4 Reliability

| Метрика | Цель |
|---|---|
| Uptime | 99.5% (≈ 3.6ч даунтайма/мес) |
| Crash-free sessions | > 99.5% (Sentry) |
| Data loss | 0 (автосохранение каждые 5s + транзакции) |
| Backup | Полный backup БД ежедневно, retention 30 дней |
| RTO (recovery time) | < 4h |
| RPO (recovery point) | < 1h |

### 4.5 Observability

- **Frontend:** PostHog (events + session replay) + Sentry (errors)
- **Backend:** Axiom или Better Stack (structured logs) + OpenTelemetry traces + Sentry
- **LLM:** **Langfuse** или Helicone (стоимость, латентность, качество промптов)
- **Каждое user-facing действие = событие в PostHog** с user_id, course_id, concept_id
- Dashboard с ключевыми funnels и cohort retention доступен команде ежедневно

---

## 5. Архитектура

### 5.1 High-level

```
┌──────────────────────────────────────────────────────┐
│              Browser (Next.js client)                │
└─────────────┬────────────────────────────────────────┘
              │ HTTPS
              ▼
┌──────────────────────────────────────────────────────┐
│        Next.js App Router (Vercel Edge)              │
│  - Server components / Server actions                │
│  - Auth middleware (Clerk)                           │
│  - BFF endpoints (proxy + caching)                   │
└─────────────┬────────────────────────────────────────┘
              │ HTTPS internal
              ▼
┌──────────────────────────────────────────────────────┐
│              FastAPI Backend (Railway / Fly.io)      │
│  - REST + WebSocket                                  │
│  - Business logic                                    │
└──────┬──────────────────┬─────────────────┬──────────┘
       │                  │                 │
       ▼                  ▼                 ▼
┌─────────────┐  ┌────────────────┐  ┌──────────────┐
│ PostgreSQL  │  │  Redis (cache  │  │ Celery       │
│ + pgvector  │  │  + queues)     │  │ workers      │
└─────────────┘  └────────────────┘  └──────┬───────┘
                                            │
                                            ▼
                                ┌──────────────────────┐
                                │  LLM Layer (adapter) │
                                │  - Anthropic Claude  │
                                │  - OpenAI (fallback) │
                                │  - Embeddings        │
                                └──────────────────────┘

        ┌─────────────┐
        │ S3 / R2     │ (encrypted at rest)
        │ user files  │
        └─────────────┘
```

### 5.2 Frontend stack

- **Next.js 15** (App Router, RSC где можно)
- **TypeScript 5.x** (strict mode)
- **TailwindCSS 4** + **shadcn/ui** (готовые компоненты, кастомизируем токены)
- **Framer Motion** (анимации <200ms, prefer transform/opacity)
- **TanStack Query** (server state) + **Zustand** (UI state)
- **react-hook-form + Zod** (формы)
- **Vercel AI SDK** для стриминга LLM-ответов

**Архитектурные принципы:**
- Server Components по умолчанию, Client Components только где нужно
- Никаких useEffect для server state — всегда TanStack Query
- Все формы валидируются на клиенте И сервере (одна Zod-схема)
- Skeleton screens вместо spinner-ов везде где SSR недоступен
- Optimistic UI для всех write-операций (rating карточек, etc.)

### 5.3 Backend stack

- **FastAPI** (Python 3.12)
- **SQLAlchemy 2.x** (async) + **Alembic** (миграции)
- **Pydantic 2** (валидация)
- **PostgreSQL 16** + **pgvector** extension (НЕ Weaviate — лишний сервис)
- **Redis 7** (cache + Celery broker)
- **Celery** (background tasks: парсинг, pre-gen)

**Архитектурные слои:**
```
routes/        → endpoint definitions
services/      → бизнес-логика, не знает о FastAPI
repositories/  → доступ к БД, не знает о бизнес-логике
ai/            → LLM adapters, промпт-шаблоны (версионируются)
tasks/         → Celery tasks
schemas/       → Pydantic модели
```

### 5.4 AI Layer (адаптер)

```python
# Псевдокод архитектуры адаптера
class LLMProvider(Protocol):
    async def complete(self, messages, model, **kwargs) -> Response
    async def stream(self, messages, model, **kwargs) -> AsyncIterator[Token]

class AnthropicProvider(LLMProvider): ...
class OpenAIProvider(LLMProvider): ...

# Маршрутизация по задаче, не по модели
class LLMRouter:
    async def explain_concept(self, ...) -> Response:
        # Sonnet с prompt cache
    async def generate_hint(self, ...) -> Response:
        # Haiku, дёшево
    async def grade_short_answer(self, ...) -> Response:
        # Haiku + structured output
    async def extract_topics(self, ...) -> Response:
        # Sonnet, длинный контекст
```

**Принципы:**
- Промпты — в отдельных файлах с версионированием (`prompts/explain_concept_v3.md`)
- Каждый промпт имеет eval-набор (10–20 примеров с ожидаемым результатом)
- При изменении промпта — автотесты на eval-наборе
- Structured outputs через Anthropic tool use или JSON mode — никогда не парсим free-form

### 5.5 Data tier

**PostgreSQL** (детали схемы в §7):
- Транзакционные данные
- Векторы концептов и чанков материала (pgvector)
- Полнотекстовый поиск (built-in tsvector) для быстрых lookup в материале

**Redis:**
- Session cache
- Celery broker
- Rate limit counters
- Кеш горячих LLM-ответов (типовые вопросы)

**Object storage (S3-совместимое, R2 от Cloudflare):**
- Исходные PDF/ePub файлы
- Парсенные .txt версии
- Mock exam attachments (если есть)
- Срок хранения по retention policy

### 5.6 Infrastructure

| Слой | Сервис | Почему |
|---|---|---|
| Frontend hosting | **Vercel** | Next.js native, edge functions, $20/мес стартовый |
| Backend hosting | **Railway** или **Fly.io** | Дешевле AWS на старте, простой деплой |
| Database | **Supabase** или **Neon** (Postgres + pgvector) | Managed, бэкапы, embedding-friendly |
| Object storage | **Cloudflare R2** | Без egress fees (vs AWS S3) |
| Auth | **Clerk** | Готовое, magic links + OAuth, есть free tier |
| Billing | **ЮKassa** (RU) + Stripe (для будущего EN) | Карты RU работают |
| Email | **Resend** или **Postmark** | Транзакционные письма |
| Monitoring | **Sentry** (free tier) + **PostHog** (self-host или cloud) | — |
| LLM observability | **Langfuse** (self-host free) | Дешевле Helicone |
| CI/CD | **GitHub Actions** + Vercel/Railway integrations | — |
| DNS / CDN | **Cloudflare** | Бесплатно + DDoS protection |

**Cost estimate (1000 paid users):**
- Vercel Pro: $20
- Railway: $50
- Supabase Pro: $25
- R2 storage: ~$5
- Clerk: $25 (over free tier)
- ЮKassa: % от транзакций
- Sentry/PostHog: $0 (free tier)
- LLM: см. §6 (~$250 на 1000 paid)
- **Итого:** ~$400–600/мес инфры на 1000 paid = ~₽50 на пользователя

---

## 6. AI-стратегия и юнит-экономика

### 6.1 Выбор моделей

| Задача | Модель | Обоснование |
|---|---|---|
| Topic extraction | **Claude Sonnet 4.6** | Длинный контекст, нужна точность |
| Concept explanation | **Claude Sonnet 4.6** | Качество критично, кэшируем |
| Hint / simplify | **Claude Haiku 4.5** | Простая задача, экономия 5–10× |
| Quiz generation | **Claude Sonnet 4.6** | Нужна точность |
| Quiz grading (short answer) | **Claude Haiku 4.5** | Structured output |
| Tutor chat | **Claude Sonnet 4.6** | Главный пользовательский UX |
| Embeddings | **OpenAI text-embedding-3-small** | Дёшево, $0.02/1M tokens |
| Fallback provider | **GPT-4.1 mini** (через адаптер) | Если Anthropic недоступен |

### 6.2 Кэширование (критично для unit economics)

**Три уровня кэша:**

1. **Anthropic prompt caching** (5-минутный TTL, 90% экономии на повторных вызовах)
   - Кэшируем: системный промпт, материал курса как контекст, история чата
   - Включаем на всех вызовах с контекстом > 1K токенов

2. **Application cache** (Postgres, бессрочный)
   - Сгенерированные объяснения концептов → переиспользуем для всех пользователей этого же материала
   - Если материал идентичен (по hash), концепт A объясняется один раз, используется N пользователями
   - **Это снижает стоимость на 70%+ для популярных учебников**

3. **Redis hot cache** (15 мин)
   - Типовые вопросы тьютора («что такое X»)
   - Embedding-based: ищем похожий вопрос в материале, отдаём cached ответ если similarity > 0.92

### 6.3 Pre-generation

После confirm-шага структуры курса (FR-013) Celery в фоне:
1. Генерит explanation + 1 example для первых 5 концептов (Sonnet, ~2 мин)
2. Генерит 3 SRS-карточки на концепт (Haiku)
3. Кладёт всё в Postgres
4. Помечает курс как `ready`

Остальные концепты генерятся **лениво по мере прохождения** — пользователь не платит за то, что может никогда не пройти.

### 6.4 Стоимость на пользователя (расчёт под hybrid модель)

**Сценарий — Sprint user (90 дней активной подготовки к IELTS):**
- 60 активных дней (real-world adherence)
- 30 мин/день средняя сессия
- ~40 concepts за курс (полный IELTS подразумевает охват vocab/grammar/skills)
- ~30 SRS-карточек/день после ramp-up = ~1500 проверок за 90 дней
- ~150 chat-сообщений тьютору
- 2–3 mock exam за 90 дней

| Операция | Кол-во за 90 дней | Токены (avg) | Модель | Cost ($) |
|---|---|---|---|---|
| Concept explanation | 40 | 3K out / 5K in (cached) | Sonnet | $1.20 |
| SRS card check | 1500 | 100 out / 500 in | Haiku | $0.18 |
| Chat message | 150 | 500 out / 8K in (cached) | Sonnet | $1.80 |
| Hint / simplify | 80 | 200 out / 1K in | Haiku | $0.05 |
| Mock exam generation | 3 | 5K out / 10K in | Sonnet | $0.30 |
| Mock exam grading | 3 | 2K out / 5K in | Haiku | $0.03 |
| Embeddings | 600 | 500 in | OAI small | $0.006 |
| **Итого LLM на Sprint** | | | | **~$3.6 (~₽320)** |

**Юнит-экономика Sprint (₽7900):**
- LLM: ₽320 (4%)
- Платёжный процессинг ЮКасса (3%): ₽237
- Инфра (allocated на пользователя): ~₽70
- Refunds reserve (3%): ₽237
- **Gross margin: ~₽7036 (89%)**

При такой марже можно агрессивно вкладываться в качество модели (использовать Sonnet чаще, не Haiku) — это конкурентное преимущество.

**Безопасный буфер:** даже если пользователь активничает 2× — ₽640 LLM = 8%, всё равно 85% margin.

**Annual user** (₽9900/год): пропорционально больше LLM-расход, но margin держится >80% при разумном использовании. Защита через soft caps:
- Дневной лимит chat-сообщений (200/день) — никто реально не пишет столько
- Алерт админу при usage > 5× среднего (потенциальный abuse / автоматизация)
- Rate limiting на API: 100 req/min на пользователя, 10 req/min на LLM

### 6.5 Anti-hallucination протокол

Это **главное конкурентное преимущество** перед ChatGPT. Не торгуемся.

**1. System prompt template (для всех tutor-вызовов):**
```
Ты — AI-наставник пользователя по материалу: [TITLE].

КРИТИЧЕСКИ ВАЖНО:
- Отвечай ТОЛЬКО на основе предоставленных фрагментов материала ниже.
- Если ответа в материале НЕТ — честно скажи: «В твоём материале этого нет.
  Хочешь, чтобы я добавил это как открытый вопрос?»
- Каждый фактический claim должен ссылаться на конкретный fragment_id или страницу.
- Никогда не придумывай факты, даты, имена, формулы.
- Если пользователь спрашивает мнение или интерпретацию — отвечай, но помечай это как [интерпретация].

КОНТЕКСТ ИЗ МАТЕРИАЛА:
[chunks с fragment_ids]

ВОПРОС ПОЛЬЗОВАТЕЛЯ:
[query]
```

**2. Post-generation validation:**
- Каждый ответ автоматически проверяется: embedding similarity между ответом и source chunks
- Если similarity < 0.6 → ответ помечается как «возможно неточный», логируется в Langfuse для ревью
- Если similarity < 0.4 → пересдаём с более жёстким промптом

**3. User feedback loop:**
- Кнопка «Этот ответ неверный» на каждом сообщении
- Все «red flag» ответы попадают в weekly eval review
- Eval-набор расширяется этими примерами, тестируется на изменениях промптов

**4. Citation format:**
- Каждый ответ заканчивается списком: «Источник: стр. 47, 89, 102»
- Клик на страницу → открывает PDF на этой странице (split view)

---

## 7. Data model

Упрощённая схема (полная — в Alembic-миграциях):

```sql
-- Пользователи и подписки
users (id, email, name, target_exam, exam_date, daily_minutes_goal, created_at)
subscriptions (id, user_id, plan, status, current_period_end, provider, provider_id)

-- Курсы и материалы
courses (id, owner_id, title, source_file_id, status, structure_confirmed_at, created_at)
source_files (id, course_id, filename, s3_key, content_hash, page_count, created_at)
concepts (id, course_id, parent_id, name, description, order_idx, difficulty)

-- Контент концептов (генерируется, кэшируется)
concept_content (
  id, concept_id, content_hash,  -- hash материала концепта
  explanation_md, example_md, mini_quiz_json,
  generated_at, model_used, prompt_version
)
-- ключевое: глобально-кэшируемое по content_hash, не привязано к user

-- Фрагменты материала (для RAG)
material_chunks (
  id, source_file_id, page_number, chunk_idx, text,
  embedding vector(1536)  -- pgvector
)

-- Прогресс
user_progress (
  user_id, concept_id,
  mastery_level (0-3),
  last_reviewed_at,
  retrievability_score,  -- FSRS
  difficulty_score        -- FSRS
)

-- SRS карточки
flashcards (id, concept_id, type, prompt, answer, created_at)
flashcard_reviews (
  id, user_id, flashcard_id,
  rating (1-4),  -- Snown / Hard / Good / Easy
  reviewed_at,
  scheduled_for,
  fsrs_state_json  -- состояние алгоритма
)

-- Чат
chat_conversations (id, user_id, course_id, concept_id, created_at)
chat_messages (id, conversation_id, role, content, sources_json, created_at)

-- Mock exams
mock_exams (id, course_id, structure_json, created_at)
mock_attempts (id, user_id, mock_exam_id, started_at, completed_at, score_json)

-- Streak / engagement
user_streaks (user_id, current_streak, longest_streak, freeze_tokens, last_active_date)
events (id, user_id, type, payload_json, created_at)  -- audit trail
```

**Ключевое решение:** `concept_content` — глобально кэшируемая таблица. Если два пользователя загрузили один и тот же официальный учебник IELTS, **мы не генерим объяснения дважды**. Это и есть source-grounded RAG-кеш и наша экономика.

---

## 8. Design system

### 8.1 Принципы

1. **One screen = one job.** Дашборд показывает что делать сейчас. Сессия — учит. Никакого смешения.
2. **Calm interface.** Не больше 1 акцентного цвета на экране. Не больше 3 размеров шрифта.
3. **Honest progress.** Любая операция > 500ms должна показывать что происходит и сколько осталось.
4. **Forgiveness > prevention.** Лучше undo, чем confirm dialog.
5. **Type as the design.** Хорошая типографика > декорация.
6. **Motion has purpose.** Анимации направляют внимание, не развлекают. <200ms, prefer transform/opacity.
7. **Mobile responsive, not mobile-first** (наша аудитория учится с ноутбука, но мобилка должна работать).

### 8.2 Design tokens

```yaml
# Цвета (semantic, не raw hex в компонентах)
color:
  bg: { default, subtle, muted }
  text: { default, muted, subtle, inverse }
  accent: { default, hover, pressed, subtle }  # один акцентный цвет, выбираем
  border: { default, subtle, strong }
  feedback: { success, warning, error, info }

# Типографика — system stack + 1 акцентный шрифт
font:
  sans: "Inter, system-ui, sans-serif"
  display: "Tilt Neon, Inter, sans-serif"  # для крупных заголовков
  mono: "JetBrains Mono, ui-monospace, monospace"
size:
  xs: 12, sm: 14, base: 16, lg: 18, xl: 20
  2xl: 24, 3xl: 32, 4xl: 48

# Spacing — 4px scale
space: [0, 4, 8, 12, 16, 24, 32, 48, 64, 96]

# Radius
radius: { sm: 6, md: 10, lg: 14, full: 9999 }

# Shadow — subtle, нет «иконок-приложений»
shadow:
  sm: "0 1px 2px rgba(0,0,0,0.05)"
  md: "0 4px 12px rgba(0,0,0,0.08)"
  lg: "0 12px 32px rgba(0,0,0,0.12)"

# Motion
motion:
  duration: { fast: 120ms, base: 200ms, slow: 320ms }
  easing: { default: "cubic-bezier(0.4, 0, 0.2, 1)", out: "cubic-bezier(0, 0, 0.2, 1)" }
```

### 8.3 Базовые компоненты (из shadcn/ui + кастом)

- Button (primary / secondary / ghost / destructive)
- Input, Textarea, Select, Combobox
- Dialog, Drawer, Sheet
- Toast (для подтверждений действий)
- Tooltip, Popover
- Card, Tabs, Accordion
- Progress (linear, circular)
- Skeleton (loading states)
- Avatar, Badge, Tag

**Кастомные:**
- ConceptCard (для дашборда course map)
- FlashcardReview (с гesture-based confidence rating)
- StreamingMessage (для tutor chat)
- SourceCitation (chip с номером страницы)
- MasteryRing (circular progress per concept)

### 8.4 Reference exemplars

Когда дизайнер сомневается — смотри на:
- **Linear.app** — скорость и плотность
- **Granola.ai** — typography и rest
- **NotebookLM** — calm + sources
- **Things 3** — interaction polish
- **Arc Browser** — motion choreography (умеренно)

---

## 9. Risk register

| ID | Риск | Вероятность | Воздействие | Митигация | Owner |
|---|---|---|---|---|---|
| R-01 | LLM галлюцинирует на узких темах | Высокая | Высокое | Strict source grounding, embedding validation, citation требование | AI lead |
| R-02 | PDF парсится плохо (сканы, формулы, таблицы) | Высокая | Высокое | OCR fallback + confirm-шаг структуры + user override | Backend |
| R-03 | Стоимость LLM превышает revenue | Средняя | Высокое | Prompt caching, content cache, лимиты, Haiku где можно | AI lead |
| R-04 | Пользователи бросают на 2-й день | Высокая | Высокое | SRS с первого дня, push-напоминания, streak с freeze | Product |
| R-05 | Качество объяснений нестабильное между запусками | Высокая | Среднее | Eval-набор на каждый промпт, версионирование, temperature низкая | AI lead |
| R-06 | Anthropic API недоступен | Низкая | Высокое | Адаптер с OpenAI fallback, graceful degradation | Backend |
| R-07 | ЮKassa отвергает транзакции | Средняя | Высокое | Альтернатива CloudPayments готова в коде | Backend |
| R-08 | Запрос на удаление аккаунта затягивается | Средняя | Высокое (репутация) | Auto-deletion job ≤72h с подтверждением | Backend |
| R-09 | Slow page load при росте пользователей | Средняя | Среднее | Performance budgets в CI, Lighthouse на каждый PR | Frontend |
| R-10 | Конкурент-копирует фичи (Skyeng, Khanmigo RU) | Средняя | Среднее | Ускоренный темп итераций, фокус на качестве UX | Founder |
| R-11 | Аудитория не готова платить ₽990 | Средняя | Высокое | A/B на цены, possibility ₽490 entry tier | Product |
| R-12 | Юридический риск с копирайтом учебников | Средняя | Среднее | ToS перекладывает на пользователя (его материал), не хостим публично | Legal |
| R-13 | Прокси/блокировка LLM провайдеров в РФ | Высокая | Высокое | Backend через proxy с европейскими IP, или AI-prox сервис | DevOps |
| R-14 | Email доставка в spam (Mail.ru, Yandex) | Средняя | Высокое | DKIM/SPF/DMARC настроены, прогретый домен, transactional only | DevOps |
| R-15 | Команда выгорает на длинной разработке без релиза | Высокая | Высокое | Внутренний демо каждую пятницу, alpha-юзеры на 6-й неделе | Founder |

**P0 риски** (R-01, R-02, R-03, R-04, R-13): для каждого — еженедельный health check в demo.

---

## 10. Roadmap (под AI-команду)

### Phase 0 — Setup AI-команды и инфры (3 недели)

**Цель:** Подготовить почву, чтобы AI-агенты могли работать продуктивно. Это самая важная фаза — если её пропустить или сделать поверхностно, дальше будет хаос.

**W1 — Discovery + Operating Model**
- [ ] Customer development: интервью с 10+ alpha-users (у нас уже есть waitlist) — валидируем wedge, собираем реальные «больные места»
- [ ] Финализация ТЗ + ADRs на ключевые решения (anti-hallucination, кеш-стратегия, FSRS импорт, ЮKassa)
- [ ] Регистрация ИП РФ + договор с ЮКассой (это долго, лучше начать сразу)
- [ ] Покупка домена leardeep.com / .ru
- [ ] Сбор бенчмарк-учебников IELTS (5–10 реальных PDF от alpha-users) для тестов парсинга

**W2 — Дизайн и AI-инфра**
- [ ] Дизайн ключевых экранов в Figma (Dashboard / Upload / Session / Tutor / Course Map / Pricing)
- [ ] Design tokens готовы (color, type, spacing, motion)
- [ ] Eval-framework собран: 30 «золотых» примеров на каждый ключевой промпт (topic extraction, explanation, tutor chat, anti-hallucination)
- [ ] Промпт-шаблоны v1 написаны + прогнаны через eval
- [ ] Тех. spike: парсинг 5 реальных IELTS-учебников — оцениваем quality bar

**W3 — Repo + CLAUDE.md skeleton**
- [ ] Monorepo setup: Next.js + FastAPI + общие папки (`/prompts`, `/evals`, `/adrs`, `/docs`)
- [ ] **CLAUDE.md per module** написаны: правила для каждого агента-роли (что делать, не делать, паттерны)
- [ ] CI собран: types, lint, test coverage gate (>80%), security scan, eval gate, performance budget
- [ ] Pre-commit hooks, conventional commits
- [ ] Sentry + PostHog + Langfuse подключены пустыми
- [ ] Agent playbook: как запускать каждую роль, с примерами хороших/плохих запросов
- [ ] **Internal demo: запускаем тестовый PR через AI-агентов**, проверяем что workflow работает end-to-end

### Phase 1 — MVP Build (10 недель)

**Цель:** Запуск beta для 100 alpha-users. Стандартизированный двухнедельный цикл: спецификация → RFC → имплементация → QA → review → merge.

**Sprint 1–2 (W4–W5): Foundation + Auth**
- Auth: Clerk + Yandex ID + onboarding flow (3 вопроса)
- Profile + settings
- Demo-курс «IELTS Sample Reading» — захардкоженный, загружается мгновенно
- Базовые компоненты Design System

**Sprint 3–4 (W6–W7): Course Generation**
- Upload pipeline (PDF/ePub/TXT, OCR через Tesseract)
- Topic extraction (Sonnet) + eval gate
- Confirm-step UI (drag, rename, merge, delete концептов)
- Pre-generation в Celery
- Course map view
- Material chunking + embeddings + pgvector

**Sprint 5–6 (W8–W9): Learning Session + Tutor**
- Concept screen (fullscreen, one-screen-one-job)
- Tutor chat с RAG + citations + streaming
- **Anti-hallucination протокол + automated embedding validation**
- «Объясни проще», «Другой пример», «Подсказка»
- Quiz mini-check + confidence rating

**Sprint 7–8 (W10–W11): SRS + Mock Exams**
- FSRS v5 интеграция (готовая библиотека)
- Daily session orchestration
- Streak с freeze tokens
- Mastery calculation
- Mock exam framework + IELTS-specific шаблон

**Sprint 9 (W12): Billing + Notifications**
- **ЮКасса** integration (Sprint + Annual flows)
- Trial flow (7 дней без карты)
- 54-ФЗ чеки автоматически
- Email cadence (reminders, trial ending, payment events) через Resend
- Web push uvedomleniya

**Sprint 10 (W13): Polish + Alpha Launch**
- Accessibility audit (WCAG AA) — все P0 нарушения исправлены
- Performance: Lighthouse ≥90 на всех ключевых экранах
- Eval scores ≥90% на всех промптах
- Запуск для **10–20 alpha-users из waitlist**
- Bug fixing loop, ежедневный standup с самим собой

### Phase 2 — Public Launch (W14–W16)

- Расширенный alpha → 100 users
- A/B framework, первые гипотезы (price points позже)
- Public launch на Habr / VC.ru / ProductHunt / Telegram-каналы про эмиграцию
- Контент-маркетинг: блог с IELTS-гайдами (SEO играет долго, сеять рано)
- Целевая метрика после M1 публичного запуска: 30 платящих

### Phase 3 — Expansion (M5–M6)

- 2-й экзамен (TOEFL или PMP — по запросам аудитории)
- English UI (i18n уже готов в коде)
- Stripe для международных карт
- Voice tutor experiment (Anthropic Realtime) — если LLM costs позволяют

### Phase 4 — Дифференциация (M7+)

- Математика (если рынок просит и есть бюджет)
- Native mobile (React Native, переиспользуем 80% логики)
- B2B pilot (если 3+ компании сами просят)

### Phase 2 — Post-launch (W13–W14)

- Mock exam feature (по итогам alpha feedback)
- A/B framework
- Email cadence оптимизация
- Public launch на ProductHunt + Habr + LinkedIn

### Phase 3 — Expansion (Month 5–6)

- 2-й экзаменационный домен (если IELTS взлетел)
- English UI (i18n уже готов)
- Stripe для международных карт
- Voice tutor experiment (Anthropic Realtime)

### Phase 4 — Дифференциация (Month 7+)

- Math support (если рынок просит)
- Native mobile (React Native, переиспользуем 80% логики)
- B2B pilot (если 3+ компании просят)

---

## 11. Метрики успеха

### 11.1 North Star

**Weekly Active Days per User (WADU)** — сколько дней в неделю пользователь активно учится.

| Период | Цель |
|---|---|
| Месяц 1 после запуска | 1.5 |
| Месяц 3 | 2.5 |
| Месяц 6 | 3.0+ |

Почему именно эта метрика: она объединяет engagement и retention, и она напрямую коррелирует с LTV и word-of-mouth. У Duolingo она ~3.8 (после years of optimization).

### 11.2 Activation funnel (бенчмарки целевые)

| Step | Цель |
|---|---|
| Landing → Sign up | 8% |
| Sign up → Onboarding complete | 75% |
| Onboarding → First explanation viewed | 90% |
| First explanation → First quiz answered | 75% |
| First quiz → Day 2 return | 45% |
| Day 2 → Day 7 return | 30% |
| Day 7 → Paid (post-trial) | 8% |

Если на любом шаге < 80% от целевого — это P0 на следующий sprint.

### 11.3 Quality

| Метрика | Цель |
|---|---|
| Hallucination rate (manual eval, 100 семплов/нед) | < 2% |
| User-reported wrong answers | < 5% сообщений |
| p95 tutor first-token latency | < 1s |
| Crash-free sessions | > 99.5% |
| Lighthouse Performance | > 90 |
| WCAG AA violations | 0 |

### 11.4 Business

| Метрика | Цель к концу M3 после запуска |
|---|---|
| Paid users | 200 |
| MRR | ₽180K (~$2000) |
| Free-to-paid conversion | 5% |
| Monthly churn (paid) | < 8% |
| Refund rate | < 3% |
| CAC | < ₽1500 |
| LTV (12-month rolling) | > ₽5000 |
| LTV/CAC | > 3 |

---

## 12. Out of scope

**Явно НЕ делаем в v1.0** (это не «потом», это «никогда, пока не будут данные показывающие что нужно»):

- ❌ Native iOS/Android app (PWA достаточно)
- ❌ Voice tutor (дорого, не валидировано)
- ❌ Видео-контент / multimodal (только текст в v1)
- ❌ Совместное обучение, leaderboards (анти-pattern для adults)
- ❌ Создание flashcards вручную (наш UVP — генерация)
- ❌ Интеграции с LMS / corporate
- ❌ Математика с пошаговой проверкой (Phase 4)
- ❌ Поддержка > 1 пользователя на аккаунт (никаких family plans)
- ❌ Offline mode (только online — упрощает многократно)
- ❌ Кастомные темы / customization UI (одна тема, light/dark)
- ❌ Public sharing курсов (privacy first)
- ❌ Внутренняя социальная сеть, комменты

**Это критично.** Каждое «давайте ещё добавим X» на этапе MVP — потеря фокуса. Соблазн будет огромный. Запрет на изменения этого списка без явного product-review.

---

## 13. Открытые решения

### ✅ Решено (2026-05-22)

| Вопрос | Решение |
|---|---|
| **Flagship exam** | **IELTS** (огромный спрос в RU/СНГ, чёткая структура 4 секций) |
| **Команда** | **AI-агенты через Claude Code** + Ренат (product owner / final reviewer). См. §14 |
| **Бренд** | **LearDeep**, домен leardeep.com / .ru — взять в W1 Phase 0 |
| **Юрисдикция** | **ИП в РФ**, УСН 6%, биллинг через ЮКассу |
| **Pricing** | **Hybrid**: ₽7900 Sprint (90 дней) + ₽9900 Annual + Free + Trial 7 дней |
| **Alpha-аудитория** | **10+ людей в waitlist**, customer dev в W1 Phase 0 |

### ⏳ Открыто (нужно решить в W1 Phase 0)

1. **Бенчмарк-учебники IELTS:** Какие 5–10 реальных PDF используем для тестов парсинга? Соберём у alpha-users в W1. **Owner:** Ренат.

2. **Бренд-айдентика:** цвета, лого, тон голоса. **Owner:** Design Agent + Ренат, делается в W2 параллельно с Figma-экранами.

3. **Хостинг данных в РФ или ЕС?** При работе с RU-юзерами 152-ФЗ предпочитает РФ-хостинг для PII. Решение: Supabase (Frankfurt) для MVP с явным consent в onboarding на трансграничную передачу, либо Yandex Cloud / Selectel для compliance-чистоты. **Решить в W1.**

4. **LLM-доступ из РФ:** Anthropic API не работает напрямую с RU IP без обхода. Варианты: (a) backend в EU/US (Railway eu-west / Fly.io ams), (b) AI proxy сервис типа Vercel AI Gateway, (c) использовать Russian-friendly прокси. **Решить в W3 на технической части Phase 0.**

5. **Контент-стратегия для маркетинга:** SEO играет долго, нужен план посеять блог в W3 (раньше, чем продукт готов). **Owner:** Ренат, обсудим отдельно.

---

## Приложение A — Глоссарий

- **Концепт** — атомарная единица учебного материала (одна тема, ~10 мин изучения)
- **Mastery** — степень освоения концепта (0–3)
- **SRS** — Spaced Repetition System, интервальные повторения
- **FSRS** — Free Spaced Repetition Scheduler v5, алгоритм SRS
- **RAG** — Retrieval-Augmented Generation, генерация на основе извлечённых документов
- **Grounding** — привязка ответа LLM к источнику
- **WADU** — Weekly Active Days per User
- **Streak** — последовательность дней подряд с активностью
- **Pre-generation** — фоновая генерация контента до запроса пользователем

---

## Приложение B — Что мы делаем когда что-то идёт не так

**Если…**

- **парсинг PDF сломался** → пользователь видит экран «Не удалось разобрать. Можешь попробовать другой формат или связаться с нами?» + кнопка сабмита тикета с автоприкреплением файла
- **LLM медленно отвечает** → skeleton + «Думаю..» индикатор + после 5s «Это занимает дольше обычного, продолжаю..»
- **LLM API недоступно** → graceful: «Тьютор сейчас недоступен. Ты всё ещё можешь учиться по сгенерированным материалам. Мы починим в течение часа.»
- **Платёж не прошёл** → НЕ блокируем доступ сразу. Grace period 3 дня + email с retry-ссылкой
- **Пользователь жалуется на качество объяснения** → 1-click «сообщить» → попадает в eval queue → ответ команды в 48ч
- **Streak сломался по нашей вине** → автоматически восстанавливаем + извинение
- **Данные потеряны (не должно случиться)** → восстановление из бэкапа + публичный postmortem

---

## 14. AI Team Operating Model

Этот раздел описывает, **как именно** будет производиться разработка LearDeep командой AI-агентов. Это не философия — это набор обязательных процессов, без которых проект развалится.

### 14.1 Принципы

1. **Документация — первоклассный артефакт.** Агенты не догадываются — они читают. CLAUDE.md, ADRs, RFCs — основа работы.
2. **PR-driven workflow без исключений.** Никаких direct push в main, даже на мелочи. Каждое изменение проходит CI + cross-agent review + final approve Рената.
3. **Specialized roles, не «один агент на всё».** У каждой роли — свой CLAUDE.md, своя зона ответственности, своя сессия Claude Code.
4. **Eval gates критичны.** Изменения промптов не мерджатся, если eval score ниже baseline. Это защита anti-hallucination invariant.
5. **Ренат — bottleneck, и это нормально.** Тайм-бокс: 4 часа/день максимум на code review. Остальное — продукт, alpha-users, маркетинг.
6. **Cross-agent review до final review.** QA-agent ревьюит код Frontend/Backend agents → Ренат смотрит final → merge.

### 14.2 Роли агентов

Каждая роль — отдельная сессия Claude Code с собственным CLAUDE.md в зоне ответственности.

| Роль | Зона ответственности | Главный артефакт | Где живёт CLAUDE.md |
|---|---|---|---|
| **Architect** | Разбивка stories → tickets, ADRs, design docs, обновление архитектурной документации | RFC + tickets | `/docs/CLAUDE.md` |
| **Frontend** | Next.js, Tailwind, shadcn, анимации, accessibility | PR в `/web` | `/web/CLAUDE.md` |
| **Backend** | FastAPI, Postgres, Celery, бизнес-логика | PR в `/api` | `/api/CLAUDE.md` |
| **AI / Prompt** | Промпты, RAG, eval-наборы, кеш, anti-hallucination | PR в `/prompts`, `/api/ai` | `/prompts/CLAUDE.md` |
| **QA** | Тесты, eval-проверки, security scan, accessibility audit | Review-комменты + tests | `/tests/CLAUDE.md` |
| **Design** | UI спецификации, токены, новые компоненты | Figma + tokens.json | `/web/design/CLAUDE.md` |

Один корневой CLAUDE.md содержит общие правила проекта (тон коммитов, правила PR, что нельзя делать никогда).

### 14.3 Workflow одной фичи

```
1. Ренат пишет user story (1–3 предложения, проблема + критерий успеха)
   ↓
2. Architect Agent читает story, существующую архитектуру, ADRs
   → пишет RFC (1–2 страницы): подход, альтернативы, риски, тикеты
   ↓
3. Ренат ревьюит RFC (15 мин), правит/одобряет
   ↓
4. Architect Agent декомпозирует RFC в тикеты:
   #123 [BE] Endpoint /api/courses/structure POST
   #124 [FE] Confirm-step UI на /upload/[id]/confirm
   #125 [AI] Промпт для topic-extraction v3 + eval
   #126 [QA] e2e тест happy path + edge cases
   ↓
5. Specialized agents работают параллельно в worktrees
   - Каждый создаёт ветку, делает изменения, открывает draft PR
   - CI прогоняет: types, lint, tests, eval-gate, security, perf budget
   - Если красное — агент чинит, не Ренат
   ↓
6. QA Agent ревьюит каждый PR от других агентов:
   - Тесты покрывают acceptance criteria?
   - Нет ли OWASP-уязвимостей?
   - Accessibility violations нет?
   - Оставляет review-комменты, агент-автор исправляет
   ↓
7. QA Agent помечает PR как ready-for-final-review
   ↓
8. Ренат делает final review (5–10 мин на PR):
   - Понимаю что код делает?
   - Соответствует RFC?
   - Тесты осмысленны?
   → approve и merge
   ↓
9. Deploy через GitHub Actions автоматически
```

**Среднее время от story до prod: 1–3 дня** (зависит от размера). Параллельно идут несколько таких циклов.

### 14.4 CI Gates (всё блокирует merge)

| Gate | Tool | Threshold |
|---|---|---|
| Type check | TypeScript strict / mypy strict | 0 errors |
| Lint | ESLint + Ruff | 0 errors, 0 warnings |
| Unit tests | Vitest + pytest | 100% pass |
| Coverage | c8 / coverage.py | ≥80% на новом коде |
| Integration tests | Playwright | 100% pass |
| Eval (если менялись промпты) | Custom eval runner | ≥baseline на golden set |
| Security | Snyk / Bandit | 0 high/critical |
| Performance | Lighthouse CI | ≥90 на ключевых routes |
| Accessibility | axe-core | 0 violations |
| Secret scanning | trufflehog | 0 leaks |

### 14.5 Структура репо (важна для агентов)

```
leardeep/
├── CLAUDE.md                      # Общие правила проекта
├── README.md
├── docs/
│   ├── CLAUDE.md                  # Правила для Architect agent
│   ├── adrs/                      # Architecture Decision Records
│   │   ├── 0001-stack-choice.md
│   │   ├── 0002-anti-hallucination.md
│   │   └── ...
│   ├── rfcs/                      # Request For Comments (фичи)
│   └── product/                   # Это ТЗ, persona-доки
├── web/
│   ├── CLAUDE.md                  # Правила для Frontend agent
│   ├── app/                       # Next.js App Router
│   ├── components/
│   └── design/
│       ├── CLAUDE.md              # Правила для Design agent
│       └── tokens.json
├── api/
│   ├── CLAUDE.md                  # Правила для Backend agent
│   ├── routes/
│   ├── services/
│   ├── repositories/
│   └── ai/
│       └── CLAUDE.md              # Правила для AI/Prompt agent (если внутри backend)
├── prompts/
│   ├── CLAUDE.md                  # Правила работы с промптами
│   ├── topic_extraction/
│   │   ├── v3.md                  # текущая версия
│   │   ├── changelog.md
│   │   └── eval_set.jsonl
│   └── ...
├── tests/
│   └── CLAUDE.md                  # Правила для QA agent
├── evals/
│   └── runner.py                  # Запускает eval на промптах
├── .github/workflows/             # CI с всеми gates
└── infra/
    └── terraform/                 # IaC, если нужен
```

### 14.6 Что в CLAUDE.md каждой роли (пример Frontend)

```markdown
# Frontend Agent — CLAUDE.md

## Кто ты
Ты — Frontend Agent проекта LearDeep. Работаешь с Next.js 15, TypeScript,
TailwindCSS 4, shadcn/ui.

## ВСЕГДА
- Server Components по умолчанию, Client Components только когда нужно
  (state, effects, browser APIs)
- TanStack Query для server state, Zustand для UI state. Никаких useEffect для server state.
- Все формы — react-hook-form + Zod
- Skeleton loading вместо spinner-ов
- aria-* атрибуты на интерактивных элементах
- Tokens из /web/design/tokens.json. Никаких raw hex / px в JSX.
- Markdown ссылки в коммитах: [filename.ts:42](path/filename.ts#L42)

## НИКОГДА
- Не пиши классы Tailwind с raw значениями — используй design tokens через @apply или config
- Не делай `any` в TypeScript
- Не добавляй npm dependencies без согласования (есть отдельный ADR)
- Не делай direct fetch в компонентах — всегда через TanStack Query hook
- Не используй `useState` для server state
- Не пиши кастомные dropdown/modal — есть shadcn

## Паттерны
[Конкретные code snippets для типовых задач]
```

Аналогично — для каждой роли. Эти файлы — главный инструмент управления качеством.

### 14.7 Защита от типовых провалов AI-агентов

| Провал | Как защищаемся |
|---|---|
| Агент пишет «работающий, но плохой» код | Жёсткий CI + cross-agent QA review + code review checklist в QA CLAUDE.md |
| Агент дублирует функциональность | Architect Agent держит карту модулей; перед новой фичей — поиск существующего |
| Драфт превращается в production без review | Branch protection на main: требуется approve от Рената |
| Промпт сломан, но тесты не ловят | Eval gate с >30 примерами; manual review раз в неделю |
| Архитектурный дрейф | ADRs обновляются Architect agent на каждое нетривиальное решение |
| Контекст «протух» (модель устарела) | ADR с актуальной версией стека; CLAUDE.md обновляется при апгрейдах |
| Расходы на LLM растут неконтролируемо | Langfuse-дашборд, weekly review, hard cap на dev-API |
| Ренат не успевает на review → бутылочное горло | Тайм-бокс 4ч/день; QA agent должен дать «ready for final» (не сырое); максимум 2 фичи в параллель |

### 14.8 Когда нужен живой человек (не сейчас, но иметь в виду)

Эти роли AI пока не закроет хорошо — если бюджет позволит подключить фрилансера:
- **Senior UX-аудит** перед public launch (1 человеко-день, ~$500)
- **Безопасность / pentest** перед массовым запуском (1 неделя, $2–3k)
- **SEO / контент-стратегия на старте** (если делать всерьёз)

---

> Документ — живой. Любое изменение требует:
> 1. PR с обоснованием
> 2. Update CHANGELOG в начале
> 3. Sign-off Рената для изменений в §1–3 (продукт) и §14 (operating model)
> 4. Sign-off Architect agent для изменений в §5–7 (архитектура)
