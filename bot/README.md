# DreamBook AI - Telegram Bot

Telegram бот для анализа снов с использованием GigaChat AI.

## Возможности

- 📝 Сбор информации о снах (текст и голос)
- 🧠 Два режима анализа (быстрый и глубокий)
- 📚 История всех снов пользователя
- ⭐ Система оценок анализа
- 🔒 Конфиденциальное хранение данных

## Технологии

- **aiogram 3.x** - фреймворк для Telegram ботов
- **aiogram_dialog** - система диалогов
- **SQLAlchemy** - ORM для работы с БД
- **PostgreSQL** - база данных
- **Alembic** - миграции БД
- **httpx** - HTTP клиент для API

## Установка

### 1. Клонировать репозиторий

```bash
git clone <repo>
cd bot
```

### 2. Создать виртуальное окружение

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# или
.venv\Scripts\activate  # Windows
```

### 3. Установить зависимости

```bash
pip install -e .
```

### 4. Настроить переменные окружения

Создать файл `.env` на основе `.env.example`:

```bash
cp .env.example .env
```

Заполнить:
- `TELEGRAM_BOT_TOKEN` - токен бота от @BotFather
- `DATABASE_URL` - строка подключения к PostgreSQL
- `API_BASE_URL` - URL FastAPI приложения
- `WEBHOOK_URL` - URL для webhook (опционально)

### 5. Запустить миграции

```bash
alembic upgrade head
```

### 6. Запустить бота

```bash
python bot.py
```

## Структура проекта

```
bot/
├── src/
│   ├── database/         # Модели и репозитории БД
│   ├── dialogs/          # aiogram_dialog диалоги
│   ├── states/           # FSM состояния
│   ├── api_client.py     # Клиент для FastAPI
│   └── texts.py          # Тексты сообщений
├── alembic/              # Миграции БД
├── config.py             # Конфигурация
├── bot.py                # Точка входа
└── pyproject.toml        # Зависимости

```

## База данных

### Таблицы:

**users**
- id (Telegram user ID)
- username, first_name
- nickname, age
- can_save_dreams, can_process_voice
- onboarding_completed
- created_at, updated_at

**dreams**
- id
- user_id (FK)
- dream_text
- mode (short/detailed)
- emotions, memorable_scene, recurring, life_themes, most_memorable
- summary, interpretation, recommendations
- rating
- created_at, updated_at

## API Integration

Бот взаимодействует с FastAPI через endpoint:

```
POST /api/v1/interpret-dream
```

Payload:
```json
{
  "dream_text": "...",
  "mode": "detailed",
  "context": {
    "emotions": "...",
    "memorable_scene": "...",
    ...
  }
}
```

Response:
```json
{
  "summary": "...",
  "interpretation": "...",
  "recommendations": "..."
}
```

## Разработка

### Создание новой миграции

```bash
alembic revision --autogenerate -m "Description"
```

### Применение миграций

```bash
alembic upgrade head
```

### Откат миграций

```bash
alembic downgrade -1
```

## Docker

Бот включён в `docker-compose.yml` в корне проекта:

```bash
cd ..
docker-compose up bot
```

## Лицензия

MIT
