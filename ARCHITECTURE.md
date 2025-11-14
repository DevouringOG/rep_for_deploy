# 🏗️ Архитектура проекта DreamBook AI

## 📁 Структура проекта

```
DreamBookAI/
│
├── 📂 api/                          # FastAPI приложение (анализ снов)
│   ├── src/
│   │   ├── __init__.py
│   │   ├── api.py                   # FastAPI endpoints
│   │   ├── models.py                # Pydantic models (Request/Response)
│   │   ├── gigachat_client.py       # GigaChat API client
│   │   └── prompt_builder.py        # Построение промптов
│   ├── config.py                    # Dynaconf + Pydantic конфигурация
│   ├── settings.toml                # Настройки (промпты, API urls)
│   ├── app.py                       # Entry point (uvicorn)
│   ├── pyproject.toml               # Зависимости
│   ├── Dockerfile
│   ├── .env.example
│   ├── .gitignore
│   └── README.md
│
├── 📂 bot/                          # Telegram бот (сбор данных + UI)
│   ├── src/
│   │   ├── __init__.py
│   │   ├── database/                # SQLAlchemy models & repos
│   │   │   ├── __init__.py
│   │   │   ├── models.py            # User, Dream таблицы
│   │   │   ├── engine.py            # Async engine & sessions
│   │   │   └── repositories.py      # CRUD операции
│   │   ├── dialogs/                 # aiogram_dialog диалоги
│   │   │   ├── __init__.py
│   │   │   ├── onboarding.py        # TODO
│   │   │   ├── dream_collection.py  # TODO
│   │   │   ├── analysis.py          # TODO
│   │   │   └── history.py           # TODO
│   │   ├── states/
│   │   │   ├── __init__.py
│   │   │   └── states.py            # FSM States
│   │   ├── api_client.py            # HTTP client для FastAPI
│   │   └── texts.py                 # Все тексты сообщений
│   ├── alembic/                     # Database migrations
│   │   ├── versions/
│   │   ├── env.py
│   │   └── script.py.mako
│   ├── config.py                    # pydantic-settings конфигурация
│   ├── bot.py                       # Entry point
│   ├── alembic.ini
│   ├── pyproject.toml
│   ├── Dockerfile
│   ├── .env.example
│   ├── .gitignore
│   └── README.md
│
├── 📄 docker-compose.yml            # Orchestration (PostgreSQL + API + Bot)
├── 📄 .env.example                  # Общий шаблон переменных
├── 📄 .gitignore
├── 📄 README.md                     # Главная документация
└── 📄 SETUP.md                      # Инструкция по установке

```

## 🔄 Поток данных

```
User (Telegram) 
    ↓
Bot (aiogram + aiogram_dialog)
    ↓
PostgreSQL (хранение User, Dreams)
    ↓
Bot → HTTP Request
    ↓
API (FastAPI)
    ↓
GigaChat API
    ↓
API → JSON Response {summary, interpretation, recommendations}
    ↓
Bot → Save to PostgreSQL
    ↓
Bot → Display to User
```

## 🎯 Компоненты

### 1. API (FastAPI)

**Назначение**: Анализ снов через GigaChat AI

**Технологии**:
- FastAPI (web framework)
- GigaChat AI (анализ)
- Dynaconf (конфигурация)
- Pydantic (валидация)

**Endpoints**:
- `POST /api/v1/interpret-dream` - основной endpoint
- `GET /health` - health check

**Конфигурация**:
- `settings.toml` - промпты, API URLs
- `.env` - секреты (GIGACHAT_AUTH_KEY)

**База данных**: НЕ использует

---

### 2. Bot (Telegram)

**Назначение**: Взаимодействие с пользователем, сбор данных, отображение результатов

**Технологии**:
- aiogram 3.x (Telegram bot framework)
- aiogram_dialog (система диалогов)
- SQLAlchemy 2.0 (ORM)
- PostgreSQL (хранилище)
- Alembic (миграции)
- httpx (HTTP client)

**Функции**:
1. Onboarding пользователя
2. Сбор информации о снах
3. Интеграция с API для анализа
4. Сохранение истории
5. Система оценок

**База данных**:
- **users**: профили пользователей
- **dreams**: сны + анализ + оценки

**Конфигурация**:
- `.env` - все настройки (токен, DB, API URL, webhook)

---

### 3. PostgreSQL

**Назначение**: Хранилище данных бота

**Используется**: только ботом

**Таблицы**:
- `users` - пользователи Telegram
- `dreams` - сны с анализом и рейтингами

**Доступ**: через SQLAlchemy async

---

## 🔐 Безопасность

### Секреты (не в git):
- `GIGACHAT_AUTH_KEY` - ключ API GigaChat
- `TELEGRAM_BOT_TOKEN` - токен Telegram бота
- `DATABASE_URL` - строка подключения к БД

### Конфигурации (в git):
- `api/settings.toml` - промпты, URLs (без секретов)
- `bot/alembic.ini` - настройки миграций

---

## 🚀 Deployment

### Варианты запуска:

**1. Docker Compose (рекомендуется)**
```bash
docker-compose up -d
```
Запускает: PostgreSQL + API + Bot

**2. Раздельный запуск**
```bash
# PostgreSQL
docker-compose up -d postgres

# API (локально)
cd api && python app.py

# Bot (локально)  
cd bot && python bot.py
```

**3. Production (с webhook)**
- Настроить `WEBHOOK_URL` в `.env`
- API и Bot в разных контейнерах
- Nginx как reverse proxy (опционально)

---

## 📊 База данных - Schema

### Table: `users`

| Column | Type | Description |
|--------|------|-------------|
| id | BIGINT (PK) | Telegram user ID |
| username | VARCHAR(255) | Telegram username |
| first_name | VARCHAR(255) | First name |
| nickname | VARCHAR(100) | User's chosen name |
| age | INTEGER | Age |
| can_save_dreams | BOOLEAN | Permission to save dreams |
| can_process_voice | BOOLEAN | Permission to process voice |
| onboarding_completed | BOOLEAN | Onboarding status |
| created_at | TIMESTAMP | Creation time |
| updated_at | TIMESTAMP | Last update |

### Table: `dreams`

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER (PK) | Dream ID |
| user_id | BIGINT (FK) | Reference to users.id |
| dream_text | TEXT | Dream description |
| mode | VARCHAR(20) | 'short' or 'detailed' |
| emotions | TEXT | Emotions in dream |
| memorable_scene | TEXT | Most memorable scene |
| recurring | VARCHAR(50) | Is recurring? |
| life_themes | VARCHAR(500) | Life themes (CSV) |
| most_memorable | TEXT | Most memorable detail |
| summary | TEXT | AI analysis: summary |
| interpretation | TEXT | AI analysis: interpretation |
| recommendations | TEXT | AI analysis: recommendations |
| rating | INTEGER | User rating (1-5) |
| created_at | TIMESTAMP | Creation time |
| updated_at | TIMESTAMP | Last update |

**Indexes**:
- `idx_user_created` on (user_id, created_at) - для быстрого поиска истории

---

## 🎨 User Flow (Bot)

```
/start 
  → Welcome Screen
    → [Начать] → Onboarding
    → [О боте] → About Screen

Onboarding:
  → Consent (save dreams)
  → Consent (process voice)
  → Name/nickname
  → Age
  → Dream Collection

Dream Collection:
  → Mode Select (short/detailed)
  → Dream Text (text or voice)
  
  IF short mode:
    → API Request → Summary
  
  IF detailed mode:
    → Emotions
    → Memorable scene
    → Recurring?
    → Life themes
    → Most memorable detail
    → API Request → Summary

Summary Screen:
  → [Summary] → показать summary
  → [Interpretation] → показать interpretation
  → [Recommendations] → показать recommendations
  → [Edit Dream] → обратно к Dream Text
  
After viewing all sections:
  → Rating (1-5)
  → [New Dream] → Dream Collection
  → [History] → History Screen
```

---

## 🧩 API Integration

### Request to API:

```http
POST http://api:8000/api/v1/interpret-dream
Content-Type: application/json

{
  "dream_text": "Описание сна...",
  "mode": "detailed",  // or "short"
  "context": {
    "emotions": "Спокойствие, радость",
    "memorable_scene": "Полет над городом",
    "recurring": "Да",
    "life_themes": ["Работа", "Отношения"],
    "most_memorable": "Чувство свободы"
  }
}
```

### Response from API:

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "summary": "Краткая выжимка сна...",
  "interpretation": "Психологическая интерпретация...",
  "recommendations": "Рекомендации для саморефлексии..."
}
```

---

## 🔧 Настройка окружения

### API Environment (.env):
```env
GIGACHAT_AUTH_KEY=your_key_here
```

### Bot Environment (.env):
```env
TELEGRAM_BOT_TOKEN=your_token_here
DATABASE_URL=postgresql://dreambook:password@postgres:5432/dreambot
API_BASE_URL=http://api:8000
WEBHOOK_URL=https://yourdomain.com/webhook  # optional
```

### Docker Compose Environment:
```env
GIGACHAT_AUTH_KEY=...
TELEGRAM_BOT_TOKEN=...
WEBHOOK_URL=...  # optional
```

---

## 📝 TODO (Следующие шаги)

### Bot:
- [ ] Реализовать все dialogs (onboarding, dream_collection, analysis, history)
- [ ] Добавить handlers для команд /start, /history
- [ ] Реализовать voice message processing (заглушка)
- [ ] Добавить inline keyboards
- [ ] Тестирование flow

### API:
- [ ] Добавить rate limiting
- [ ] Логирование запросов
- [ ] Метрики (Prometheus)

### DevOps:
- [ ] CI/CD pipeline
- [ ] Продакшн конфигурация
- [ ] Мониторинг

---

## 📚 Дополнительные ресурсы

- **aiogram docs**: https://docs.aiogram.dev/
- **aiogram_dialog**: https://github.com/Tishka17/aiogram_dialog
- **FastAPI**: https://fastapi.tiangolo.com/
- **SQLAlchemy**: https://docs.sqlalchemy.org/
- **GigaChat API**: https://developers.sber.ru/gigachat

---

**Версия документа**: 1.0
**Дата**: 2025-11-15
