# 🌙 dreaimy AI

Telegram-бот для анализа и интерпретации снов с использованием искусственного интеллекта.

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green.svg)](https://fastapi.tiangolo.com/)
[![aiogram](https://img.shields.io/badge/aiogram-3.x-blue.svg)](https://docs.aiogram.dev/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue.svg)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)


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
cd DreaimyAI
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
POSTGRES_USER=dreaimy
POSTGRES_PASSWORD=dreaimy_password
POSTGRES_DB=dreambot
DATABASE_URL=postgresql+asyncpg://dreaimy:dreaimy_password@postgres:5432/dreambot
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

## � Веб-приложение (Frontend)

Также доступен современный веб-интерфейс:

```bash
cd frontend
npm install
npm run dev
```

Откройте http://localhost:3000 в браузере.

Подробнее см. [frontend/SETUP.md](frontend/SETUP.md)

## �🏗️ Архитектура

```
dreaimyAI/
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
├── frontend/              # React web application
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── api/         # API client
│   │   ├── store/       # State management
│   │   └── App.tsx      # Main app
│   ├── package.json
│   └── Dockerfile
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

**Frontend:**

- React 18 + TypeScript - UI библиотека
- Vite - современный сборщик
- TailwindCSS - utility-first CSS
- Zustand - управление состоянием
- React Markdown - рендеринг Markdown
- Axios - HTTP клиент
- Lucide React - иконки

**Infrastructure:**

- Docker & Docker Compose
- Nginx (для production фронтенда)
- PostgreSQL 16

## 📊 API Документация

API документация доступна по адресу: http://localhost:8000/docs

## 🎯 Доступные интерфейсы

1. **Telegram Bot**: @Dreaimy_bot
2. **Web App**: http://localhost:3000 (после запуска фронтенда)
3. **API**: http://localhost:8000

## 📄 Лицензия

MIT License - см. файл LICENSE

## 👥 Авторы

- Основной разработчик: [ваше имя]
- AI интеграция: GigaChat (Sber), SaluteSpeech (Sber)
- [GigaChat](https://developers.sber.ru/gigachat) - AI для анализа снов
- [SaluteSpeech](https://developers.sber.ru/salutespeech) - распознавание и синтез речи

**Статус:** ✅ Production Ready
