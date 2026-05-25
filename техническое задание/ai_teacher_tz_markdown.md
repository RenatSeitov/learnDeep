# Техническое задание (ТЗ)
## AI-платформа для самостоятельного обучения с персональным AI-учителем

---

# 1. Общая концепция

## Цель системы

Создать AI-платформу, которая позволяет пользователю:

- загружать любые учебные материалы
- автоматически превращать их в структурированный курс
- обучаться без преподавателя
- получать объяснения
- решать задачи
- проходить проверку знаний
- получать персонализированную адаптацию обучения

---

# 2. Основные сценарии использования

## Математика

Пользователь:
1. Загружает PDF учебника
2. AI извлекает темы
3. Генерирует объяснения
4. Создает упражнения
5. Проверяет решения
6. Отслеживает mastery

---

## Английский язык

Пользователь:
1. Загружает материал
2. AI выделяет:
   - vocabulary
   - grammar
   - exercises
3. Система проводит обучение и повторение

---

# 3. Архитектура системы

```text
Frontend (Next.js)
       ↓
API Gateway
       ↓
Microservices Layer
       ↓
AI Services / DB / Vector DB
```

---

# 4. Frontend

## Стек

- Next.js
- React
- TypeScript
- TailwindCSS
- Zustand
- Framer Motion

---

# 5. Основные страницы

## Dashboard

Показывает:
- текущий курс
- progress
- weak areas
- daily tasks
- streak

---

## Upload Screen

Функции:
- Drag & Drop
- Upload PDF/ePub/TXT
- Analyze progress

---

## Learning Session

Содержит:
1. Explanation
2. Example
3. Mini Quiz
4. Practice
5. Feedback

---

# 6. Backend

## Стек

- FastAPI
- PostgreSQL
- Redis
- Celery

---

# 7. AI Modules

## Content Processing Service
- OCR
- Parsing
- Chunking
- Topic extraction

---

## Tutor AI Service
- Explain
- Simplify
- Give hints
- Detect misunderstanding

---

## Evaluation Engine
- Quiz checking
- Exercise validation
- Step-by-step verification

Для математики:
- SymPy
- symbolic math

---

## Adaptive Learning Engine

Отслеживает:
- mastery
- retention
- weak concepts
- learning speed

---

## SRS Engine

Реализует:
- spaced repetition
- review scheduling
- forgetting prediction

---

# 8. Database Design

## Основные таблицы

### users
```sql
id
email
password_hash
created_at
```

### courses
```sql
id
title
source_file
owner_id
```

### concepts
```sql
id
course_id
name
description
difficulty
```

### exercises
```sql
id
concept_id
problem
solution
difficulty
```

### user_progress
```sql
user_id
concept_id
mastery
last_reviewed
```

---

# 9. Vector Database

Использование:
- semantic search
- related concepts
- context retrieval

Stack:
- pgvector
- Weaviate

---

# 10. MVP

## Phase 1
- upload PDF
- topic extraction
- explanations
- quizzes
- math checking

## Phase 2
- adaptive learning
- mastery tracking
- SRS

## Phase 3
- English support
- vocabulary
- grammar

## Phase 4
- voice AI tutor
- multimodal learning
- conversational tutoring

---

# 11. Главная ценность

Система должна создавать ощущение:

> «У меня есть персональный AI-преподаватель,
> который знает:
> - что я понимаю
> - где я ошибаюсь
> - как мне объяснить лучше
> - что мне учить дальше»

