# 🌙 DreamBook AI

Telegram-бот для анализа и интерпретации снов с использованием искусственного интеллекта.

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green.svg)](https://fastapi.tiangolo.com/)
[![aiogram](https://img.shields.io/badge/aiogram-3.x-blue.svg)](https://docs.aiogram.dev/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue.svg)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)

## ✨ Возможности

### 🎙️ Голосовые функции (NEW!)

- **Запись снов голосом** - рассказывайте свои сны вместо того, чтобы печатать
- **Озвучивание анализа** - слушайте интерпретации и рекомендации
- **Выбор голоса** - женский (Natalya) или мужской (Boris)
- **Автоматическое разделение** - длинные тексты автоматически разбиваются на части

### 🧠 Анализ снов

- **Психологическая интерпретация** с использованием GigaChat AI
- **Два режима анализа**: краткий и развернутый
- **Структурированный результат**:
  - Психологическое значение
  - Основные символы
  - Связь с жизненными темами
  - Связь с предыдущими снами

### 💡 Рекомендации

- Вопросы для саморефлексии
- Практические советы
- Упражнения для работы с подсознанием

### 👤 Персонализация

- Учет имени и возраста пользователя
- Анализ паттернов в истории снов
- Отслеживание повторяющихся символов и эмоций

### 📚 История снов

- Хранение всех записанных снов
- Просмотр прошлых анализов
- Отслеживание личных паттернов

## 🚀 Быстрый старт

### Предварительные требования

- Docker и Docker Compose
- Telegram Bot Token
- GigaChat API Key
- SaluteSpeech API Key (для голосовых функций)

### Установка

1. **Клонировать репозиторий:**

```bash
git clone <repository-url>
cd DreamBookAI
```

2. **Создать файл `.env`:**

```env
# Telegram
TELEGRAM_BOT_TOKEN=your_bot_token_here

# GigaChat
GIGACHAT_AUTH_KEY=your_gigachat_key_here

# SaluteSpeech (для голосовых функций)
SALUTE_SPEECH_AUTH_KEY=your_salutespeech_key_here

# Database
POSTGRES_USER=user
POSTGRES_PASSWORD=password
POSTGRES_DB=dreambook
```

3. **Запустить контейнеры:**

```bash
docker-compose up -d
```

4. **Проверить статус:**

```bash
docker-compose ps
```

Бот готов к работе! Найдите его в Telegram и отправьте `/start`.

## 📖 Использование

### Основные команды

- `/start` - начать работу с ботом
- Нажмите "✨ Новый сон" для записи сна
- Нажмите "📚 История снов" для просмотра прошлых записей
- Нажмите "⚙️ Настройки" для выбора голоса

### Запись сна

**Текстом:**

1. Главное меню → "✨ Новый сон"
2. Введите текст сна
3. Ответьте на дополнительные вопросы
4. Получите анализ

**Голосом:**

1. Главное меню → "✨ Новый сон"
2. Запишите голосовое сообщение (до 60 сек)
3. Бот распознает речь автоматически
4. Продолжите диалог

### Озвучивание анализа

1. После получения интерпретации или рекомендаций
2. Нажмите "🔊 Озвучить"
3. Получите голосовое сообщение

### Настройки голоса

1. Главное меню → "⚙️ Настройки"
2. Выберите предпочитаемый голос:
   - 👩 Женский (Natalya) - по умолчанию
   - 👨 Мужской (Boris)

## 🏗️ Архитектура

```
DreamBookAI/
├── api/                    # FastAPI backend
│   ├── src/
│   │   ├── api.py         # Main API app
│   │   ├── models.py      # SQLAlchemy models
│   │   ├── schemas.py     # Pydantic schemas
│   │   ├── gigachat_client.py      # GigaChat integration
│   │   ├── salutespeech_client.py  # SaluteSpeech integration
│   │   └── routers/
│   │       ├── users.py   # User endpoints
│   │       ├── dreams.py  # Dream endpoints
│   │       └── speech.py  # Speech endpoints
│   ├── settings.toml      # Configuration
│   └── requirements.txt
├── bot/                   # Telegram bot
│   ├── src/
│   │   ├── dialogs/      # aiogram-dialog flows
│   │   │   ├── main_menu.py
│   │   │   ├── onboarding.py
│   │   │   ├── dream_collection.py
│   │   │   ├── analysis.py
│   │   │   ├── history.py
│   │   │   └── settings.py
│   │   ├── states/       # FSM states
│   │   └── api_client.py # API client
│   ├── bot.py            # Main bot file
│   └── requirements.txt
├── docker-compose.yml    # Docker orchestration
└── .env                  # Environment variables
```

### Технологический стек

**Backend:**

- FastAPI - современный веб-фреймворк
- SQLAlchemy - ORM для работы с БД
- PostgreSQL - реляционная база данных
- GigaChat - AI для анализа снов
- SaluteSpeech - распознавание и синтез речи
- httpx - асинхронный HTTP клиент

**Bot:**

- aiogram 3.x - Telegram Bot framework
- aiogram-dialog - диалоги и меню
- httpx - API client

**Infrastructure:**

- Docker & Docker Compose
- Nginx (опционально, для production)

## 📊 API Документация

API документация доступна по адресу: http://localhost:8000/docs

### Основные эндпоинты

**Users:**

- `POST /api/v1/users` - создать/получить пользователя
- `GET /api/v1/users/{telegram_id}` - получить пользователя
- `PATCH /api/v1/users/{telegram_id}` - обновить профиль

**Dreams:**

- `POST /api/v1/dreams` - создать сон и получить анализ
- `GET /api/v1/dreams/{dream_id}` - получить сон
- `GET /api/v1/dreams/user/{telegram_id}` - получить сны пользователя
- `PATCH /api/v1/dreams/{dream_id}` - обновить сон
- `DELETE /api/v1/dreams/{dream_id}` - удалить сон

**Speech:**

- `POST /api/v1/speech/recognize` - распознать речь из аудио
- `POST /api/v1/speech/synthesize` - синтезировать речь из текста

## 🗄️ База данных

### Схема

**users:**

- `id` - UUID (PK)
- `telegram_id` - уникальный ID пользователя в Telegram
- `username` - имя пользователя в Telegram
- `nickname` - имя из onboarding
- `age` - возраст
- `voice_preference` - предпочитаемый голос для озвучивания
- `can_save_dreams` - разрешение на сохранение
- `can_process_voice` - разрешение на обработку голоса
- `onboarding_completed` - флаг завершения онбординга
- `created_at`, `updated_at` - временные метки

**dreams:**

- `id` - Integer (PK)
- `user_id` - UUID (FK → users)
- `dream_text` - текст сна
- `mode` - режим анализа (short/detailed)
- `interpretation` - структурированная интерпретация (JSONB)
- `recommendations` - структурированные рекомендации (JSONB)
- Дополнительные поля для детального анализа
- `created_at`, `updated_at` - временные метки

## 🔧 Конфигурация

### settings.toml

```toml
[api]
host = "0.0.0.0"
port = 8000

[database]
host = "postgres"
port = 5432
name = "dreambook"

[gigachat]
base_url = "https://gigachat.devices.sberbank.ru/api/v1"
scope = "GIGACHAT_API_PERS"
model = "GigaChat"
timeout = 180
max_retries = 3

[salutespeech]
oauth_url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
base_url = "https://smartspeech.sber.ru/rest/v1"
scope = "SALUTE_SPEECH_PERS"
token_cache_minutes = 25
```

## 🧪 Разработка

### Локальная разработка

**API:**

```bash
cd api
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn src.api:app --reload
```

**Bot:**

```bash
cd bot
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python bot.py
```

### Логи

```bash
# Все логи
docker-compose logs -f

# Только API
docker logs -f dreambook_api

# Только Bot
docker logs -f dreambook_bot

# Только PostgreSQL
docker logs -f dreambook_postgres
```

### Миграции БД

```bash
# Подключиться к PostgreSQL
docker exec -it dreambook_postgres psql -U user -d dreambook

# Выполнить SQL команды
\dt  # Показать таблицы
SELECT * FROM users;
SELECT * FROM dreams;
```

## 📝 Документация

Дополнительная документация:

- [VOICE_FEATURES.md](VOICE_FEATURES.md) - подробное описание голосовых функций
- [VOICE_QUICK_START.md](VOICE_QUICK_START.md) - быстрый старт для разработчиков
- [VOICE_IMPLEMENTATION_SUMMARY.md](VOICE_IMPLEMENTATION_SUMMARY.md) - детали реализации
- [TESTING_CHECKLIST.md](TESTING_CHECKLIST.md) - чеклист для тестирования

## 🐛 Troubleshooting

### Бот не отвечает

1. Проверить, что контейнер запущен: `docker ps`
2. Проверить логи: `docker logs dreambook_bot`
3. Проверить токен в `.env`

### API возвращает ошибки

1. Проверить логи: `docker logs dreambook_api`
2. Проверить подключение к БД
3. Проверить GigaChat/SaluteSpeech ключи

### Не работает распознавание голоса

1. Проверить размер файла (< 2 MB)
2. Проверить длительность (< 60 сек)
3. Проверить `SALUTE_SPEECH_AUTH_KEY` в `.env`

### Не работает озвучивание

1. Проверить API: `docker ps`
2. Проверить логи синтеза: `docker logs dreambook_api | grep synthesize`
3. Перезапустить: `docker-compose restart`

## 🤝 Вклад в проект

Приветствуются Pull Requests! Перед отправкой:

1. Создайте issue с описанием изменений
2. Следуйте существующему стилю кода
3. Добавьте тесты, если применимо
4. Обновите документацию

## 📄 Лицензия

MIT License - см. файл LICENSE

## 👥 Авторы

- Основной разработчик: [ваше имя]
- AI интеграция: GigaChat (Sber), SaluteSpeech (Sber)

## 🙏 Благодарности

- [aiogram](https://github.com/aiogram/aiogram) - отличный Telegram Bot framework
- [FastAPI](https://github.com/tiangolo/fastapi) - современный веб-фреймворк
- [GigaChat](https://developers.sber.ru/gigachat) - AI для анализа снов
- [SaluteSpeech](https://developers.sber.ru/salutespeech) - распознавание и синтез речи

---

**Версия:** 1.0.0
**Статус:** ✅ Production Ready
**Последнее обновление:** 16 ноября 2025
