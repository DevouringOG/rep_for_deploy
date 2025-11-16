# 🌙 Dreaimy AI - Frontend

Современный веб-интерфейс для анализа снов на базе React + TypeScript.

## ✨ Возможности

- 💬 Чат-интерфейс в стиле DeepSeek
- 🌙 Пошаговый сбор информации о сне
- 🎨 Темная тема с адаптивным дизайном
- 📱 Полная поддержка мобильных устройств
- 📚 История всех проанализированных снов
- 🔒 Анонимные сессии

## 🚀 Быстрый старт

### Установка зависимостей

```bash
npm install
```

### Запуск в режиме разработки

```bash
npm run dev
```

Приложение будет доступно по адресу: http://localhost:3000

### Сборка для production

```bash
npm run build
```

### Предпросмотр production сборки

```bash
npm run preview
```

## 🛠️ Технологии

- **React 18** - UI библиотека
- **TypeScript** - типизация
- **Vite** - сборщик
- **TailwindCSS** - стилизация
- **Zustand** - управление состоянием
- **Axios** - HTTP клиент
- **React Markdown** - отображение Markdown
- **Lucide React** - иконки

## 📁 Структура проекта

```
frontend/
├── src/
│   ├── api/              # API клиент
│   │   └── client.ts
│   ├── components/       # React компоненты
│   │   ├── ChatWindow.tsx
│   │   ├── Sidebar.tsx
│   │   └── Onboarding.tsx
│   ├── store/            # Zustand хранилище
│   │   └── useStore.ts
│   ├── App.tsx           # Главный компонент
│   ├── main.tsx          # Точка входа
│   └── index.css         # Глобальные стили
├── public/               # Статичные файлы
├── index.html
├── package.json
├── tsconfig.json
├── vite.config.ts
└── tailwind.config.js
```

## 🔧 Конфигурация

Создайте файл `.env` на основе `.env.example`:

```env
VITE_API_URL=http://localhost:8000
```

## 🐳 Docker

Фронтенд интегрирован в `docker-compose.yml` в корне проекта.

```bash
# Запуск всех сервисов (включая фронтенд)
docker-compose up -d

# Только фронтенд
docker-compose up frontend
```

Фронтенд будет доступен на порту 3000.

## 📄 Лицензия

MIT
