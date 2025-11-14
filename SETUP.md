# DreamBook AI - Быстрый старт

## 📋 Требования

- Python 3.11+
- Docker & Docker Compose
- Telegram Bot Token (от @BotFather)
- GigaChat API Key

## 🚀 Установка (через Docker)

### 1. Клонировать репозиторий

```bash
git clone <repo-url>
cd DreamBookAI
```

### 2. Создать .env файл

```bash
cp .env.example .env
```

Заполнить:
```env
GIGACHAT_AUTH_KEY=ваш_ключ_gigachat
TELEGRAM_BOT_TOKEN=ваш_токен_бота
WEBHOOK_URL=https://yourdomain.com/webhook  # для продакшена
```

### 3. Запустить все сервисы

```bash
docker-compose up -d
```

Это запустит:
- ✅ PostgreSQL (порт 5432)
- ✅ API (порт 8000) 
- ✅ Bot (webhook mode)

### 4. Проверить что все работает

API:
```bash
curl http://localhost:8000/health
# {"status":"ok"}
```

Бот:
```bash
docker-compose logs bot
# Должно быть: "Bot started!"
```

### 5. Создать миграции БД

```bash
docker-compose exec bot alembic upgrade head
```

## 🛠️ Локальная разработка

### API

```bash
cd api
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e .

# Создать api/.env
echo "GIGACHAT_AUTH_KEY=your_key" > .env

# Запустить
python app.py
# API: http://localhost:8000
# Docs: http://localhost:8000/docs
```

### Bot

```bash
cd bot
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e .

# Создать bot/.env
cat > .env << EOF
TELEGRAM_BOT_TOKEN=your_token
DATABASE_URL=postgresql://dreambook:dreambook_password@localhost:5432/dreambot
API_BASE_URL=http://localhost:8000
EOF

# Запустить PostgreSQL
docker-compose up -d postgres

# Миграции
alembic upgrade head

# Запустить бота
python bot.py
```

## 📊 Структура проекта

```
DreamBookAI/
├── api/                    # FastAPI приложение
│   ├── src/
│   │   ├── api.py         # Главный файл API
│   │   ├── models.py      # Pydantic модели
│   │   ├── gigachat_client.py
│   │   └── prompt_builder.py
│   ├── config.py
│   ├── settings.toml
│   ├── app.py
│   └── Dockerfile
│
├── bot/                    # Telegram бот
│   ├── src/
│   │   ├── database/      # SQLAlchemy модели
│   │   ├── dialogs/       # aiogram_dialog
│   │   ├── states/        # FSM состояния
│   │   ├── api_client.py
│   │   └── texts.py
│   ├── alembic/           # Миграции БД
│   ├── config.py
│   ├── bot.py
│   └── Dockerfile
│
├── docker-compose.yml
├── .env.example
└── README.md
```

## 🔧 Полезные команды

### Docker

```bash
# Посмотреть логи
docker-compose logs -f api
docker-compose logs -f bot

# Перезапустить сервис
docker-compose restart api
docker-compose restart bot

# Остановить все
docker-compose down

# Остановить и удалить volumes
docker-compose down -v
```

### Миграции БД

```bash
cd bot

# Создать новую миграцию
alembic revision --autogenerate -m "description"

# Применить миграции
alembic upgrade head

# Откатить миграцию
alembic downgrade -1

# Посмотреть историю
alembic history
```

### API

```bash
# Проверить здоровье
curl http://localhost:8000/health

# Тест API
curl -X POST http://localhost:8000/api/v1/interpret-dream \
  -H "Content-Type: application/json" \
  -d '{
    "dream_text": "Мне приснился сон...",
    "mode": "short"
  }'
```

## 📝 Конфигурация

### API (api/settings.toml)

```toml
[gigachat]
base_url = "https://gigachat.devices.sberbank.ru/api/v1"
model = "GigaChat"

[app]
host = "0.0.0.0"
port = 8000
```

### Bot (bot/.env)

```env
TELEGRAM_BOT_TOKEN=...
DATABASE_URL=postgresql://user:pass@host:5432/db
API_BASE_URL=http://api:8000
WEBHOOK_URL=https://domain.com/webhook  # опционально
```

## 🐛 Troubleshooting

### Проблема: "Database connection failed"

```bash
# Проверить что PostgreSQL запущен
docker-compose ps postgres

# Посмотреть логи
docker-compose logs postgres
```

### Проблема: "Failed to parse AI response"

- Проверить что GIGACHAT_AUTH_KEY корректный
- Проверить логи API: `docker-compose logs api`

### Проблема: "Bot not responding"

```bash
# Проверить что токен корректный
docker-compose logs bot

# Проверить что webhook не установлен (для polling)
curl -X POST https://api.telegram.org/bot<TOKEN>/deleteWebhook
```

## 📚 Документация

- **API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 🤝 Поддержка

Если возникли вопросы:
1. Проверьте логи: `docker-compose logs`
2. Создайте issue в репозитории
3. Напишите в поддержку

## 📄 Лицензия

MIT
