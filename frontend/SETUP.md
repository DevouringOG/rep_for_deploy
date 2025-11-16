# 🚀 Инструкция по запуску фронтенда

## Шаг 1: Установка Node.js

Убедитесь, что у вас установлен Node.js 18+ и npm:
```bash
node --version
npm --version
```

Если нет, скачайте с https://nodejs.org/

## Шаг 2: Установка зависимостей

```bash
cd frontend
npm install
```

## Шаг 3: Запуск в режиме разработки

```bash
npm run dev
```

Фронтенд будет доступен по адресу: http://localhost:3000

## Шаг 4 (опционально): Сборка для production

```bash
npm run build
npm run preview
```

## 🐳 Запуск через Docker

Альтернативный способ - использовать Docker Compose из корня проекта:

```bash
cd ..
docker-compose up frontend
```

Фронтенд будет доступен на http://localhost:3000

## ✅ Проверка

1. Откройте http://localhost:3000
2. Пройдите онбординг (введите имя и возраст)
3. Опишите сон и получите анализ

## 🔧 Переменные окружения

Создайте файл `.env` (уже создан):
```env
VITE_API_URL=http://localhost:8000
```

## 📝 Возможные проблемы

### npm: command not found
Установите Node.js с https://nodejs.org/

### CORS ошибки
Убедитесь, что API запущен на http://localhost:8000 и CORS настроен правильно (уже настроен в api/src/api.py)

### Не подключается к API
Проверьте, что:
1. API запущен: `docker-compose ps` (dreaimy_api должен быть Up)
2. API доступен: откройте http://localhost:8000/docs

## 📚 Дополнительная информация

См. frontend/README.md
