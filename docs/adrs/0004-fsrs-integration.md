# ADR-0004: Интеграция FSRS (SRS алгоритм)

**Status:** Accepted
**Date:** 2026-05-22
**Deciders:** Renat + Architect Agent

## Context

LearDeep использует Spaced Repetition System (SRS) для долговременного запоминания концептов и vocabulary. Это критичная функция: без SRS пользователь забывает 80% выученного за месяц.

Возможные алгоритмы:
- **SM-2** (Anki classic) — простой, но не оптимальный
- **FSRS v4/v5** — современный, основан на data-driven моделировании забывания
- **Собственный алгоритм** — слишком рискованно для MVP

**Главная задача этого ADR:** не позволить агентам написать свою «упрощённую» имплементацию SRS. Ошибки в SRS-расчётах = потеря доверия пользователей.

## Decision

### 1. Используем **FSRS v5**

Алгоритм с открытыми исследованиями, доказанной эффективностью, реализациями на всех языках.

### 2. Используем **готовую референс-имплементацию**, не пишем свою

**Python (backend):** [`open-spaced-repetition/py-fsrs`](https://github.com/open-spaced-repetition/py-fsrs)
- MIT license
- Активная разработка
- Используется в Anki, RemNote, и десятках других продуктов
- Версия для зависимости: ≥3.0.0 (с поддержкой FSRS v5)

**TypeScript (frontend, для optimistic UI):** [`open-spaced-repetition/ts-fsrs`](https://github.com/open-spaced-repetition/ts-fsrs)
- Та же группа поддерживает
- Используем для немедленного обновления UI после рейтинга карточки

### 3. Что мы НЕ делаем

- Не пишем свою SRS-логику. Никогда. Даже «упрощённую».
- Не модифицируем FSRS-параметры без научного обоснования (есть подсказки в их docs про personalization, не туда сейчас).
- Не используем SM-2 даже временно. FSRS лучше для нашего use case.

### 4. Confidence rating UI

После каждого review пользователь выбирает 1 из 4:

| Кнопка | Значение FSRS | Описание |
|---|---|---|
| Снова | 1 (Again) | Не вспомнил / забыл |
| Трудно | 2 (Hard) | Вспомнил с большим усилием |
| Норм | 3 (Good) | Вспомнил нормально |
| Легко | 4 (Easy) | Сразу понял, без усилий |

Это стандартный Anki-style rating, на котором FSRS обучен.

### 5. Состояние карточки

В таблице `flashcard_reviews` храним `fsrs_state_json` — полное состояние FSRS card (stability, difficulty, scheduled_for, reps, lapses). Никогда не выводим это поля «руками» — только через `py-fsrs`.

```python
from fsrs import Scheduler, Card, Rating

scheduler = Scheduler()  # параметры из БД per-user или дефолт

# Обновление после review
card = Card.from_dict(stored_card_state)
card, review_log = scheduler.review_card(card, Rating.GOOD)
new_state = card.to_dict()
next_review = card.due  # datetime
```

### 6. Daily session orchestration

- Получаем все карточки с `due <= now()` для пользователя
- Сортируем: critical (lapsed) первыми, потом по `due`
- Ограничиваем лимитами тарифа (Free: 20 reviews/day, Pro: безлимит)
- Новые концепты — после повторений (свежий мозг идёт на знакомое сначала, контр-интуитивно но FSRS docs рекомендуют)

## Consequences

### Что это даёт

- **Доказанное retention:** FSRS показывает 15–25% лучше retention vs SM-2 на тех же данных
- **Не пишем свою библиотеку:** экономим недели работы и риск багов
- **Совместимость:** будущая миграция в/из Anki возможна (тот же алгоритм)

### Что становится труднее

- **Зависимость от 3rd party библиотеки:** mitigation — pin версию, мониторим upstream
- **FSRS-параметры персонализируются на длинной истории:** в MVP используем дефолтные, personalization — Phase 3 (если будут данные)

## Alternatives Considered

| Альтернатива | Почему отвергли |
|---|---|
| **SM-2 (классический Anki)** | Хуже retention на данных open-spaced-repetition исследований |
| **Свой упрощённый алгоритм** | Высокий риск багов в матчасти. Доверие пользователей дороже. |
| **SuperMemo алгоритмы (SM-15, SM-17)** | Закрытые, нет open-source реализаций, лицензионно неясно |
| **Leitner box system** | Слишком примитивный, не учитывает индивидуальные паттерны забывания |

## References

- [FSRS Algorithm Paper](https://github.com/open-spaced-repetition/fsrs4anki/wiki) — теоретическая основа
- [py-fsrs](https://github.com/open-spaced-repetition/py-fsrs) — Python implementation
- [ts-fsrs](https://github.com/open-spaced-repetition/ts-fsrs) — TypeScript implementation
- [ТЗ §3.4 SRS Engine](../../техническое%20задание/ai_teacher_tz_v2.md)
