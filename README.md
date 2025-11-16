# Dreaimy AI
**Телеграм Бот** - @Dreaimy_bot

**Апи** - http://79.174.91.152:8000 

(http://79.174.91.152:8000/docs - swagger документация)

Telegram-бот для анализа и интерпретации снов с использованием искусственного интеллекта.

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green.svg)](https://fastapi.tiangolo.com/)
[![aiogram](https://img.shields.io/badge/aiogram-3.x-blue.svg)](https://docs.aiogram.dev/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue.svg)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)


## Запуск

 Предварительные требования: Docker + Telegram Bot Token

**Создайте файл `.env` по шаблону '.env.example' ( там же оставил свои апи ключи для gigachat и salute-speech ):**

**Запустить контейнеры:**

```bash
docker-compose up -d
```


## **Backend:**

- FastAPI
- SQLAlchemy
- PostgreSQL
- httpx
- GigaChat API
- SaluteSpeech API

## **Bot:**

- aiogram 3.x
- aiogram-dialog
- httpx

## **Frontend:**

- React 18 + TypeScript
- Vite
- TailwindCSS
- Zustand
- React Markdown
- Axios
- Lucide React
