# DreamBook AI

Приложение для интерпретации снов на основе GigaChat API.

## Описание

API-прослойка между пользователем и GigaChat для психологической интерпретации снов. Использует современные подходы психологии, избегает эзотерики.

## Структура проекта

```
DreamBookAI/
├── src/
│   ├── api.py              # FastAPI приложение
│   ├── models.py           # Pydantic модели
│   ├── gigachat_client.py  # Клиент для GigaChat API
│   └── prompt_builder.py   # Построение промптов
├── app.py                  # Точка входа
├── config.py               # Конфигурация
├── settings.toml           # Настройки промптов и параметров
├── .env                    # Переменные окружения (создать из .env.example)
├── pyproject.toml          # UV конфигурация
└── requirements.txt        # Зависимости
```

## Установка

1. Клонируйте репозиторий
2. Создайте `.env` файл из `.env.example`:
```bash
cp .env.example .env
```

3. Добавьте ваш ключ GigaChat в `.env`:
```
GIGACHAT_AUTH_KEY=your_actual_key_here
```

4. Установите зависимости с помощью UV:
```bash
uv sync
```

Или с помощью pip:
```bash
pip install -r requirements.txt
```

## Запуск

```bash
python app.py
```

Или с помощью UV:
```bash
uv run app.py
```

API будет доступно по адресу: `http://localhost:8000`

## API Endpoint

### POST /api/v1/interpret-dream

Интерпретация сна.

**Request body:**
```json
{
  "dream_text": "Мне приснился странный сон про летающих кошек над городом...",
  "mode": "detailed",
  "context": {
    "emotions": "страх, удивление",
    "memorable_scene": "момент когда кошка заговорила",
    "recurring": "кошки снятся часто",
    "life_themes": ["работа", "отношения"],
    "most_memorable": "разговор с кошкой о смысле жизни"
  }
}
```

**Поля:**
- `dream_text` (обязательно): описание сна, минимум 20 символов
- `mode` (опционально): `"short"` или `"detailed"` (по умолчанию `"detailed"`)
- `context` (опционально): дополнительный контекст
  - `emotions`: эмоции во сне
  - `memorable_scene`: самая запоминающаяся сцена
  - `recurring`: повторяющиеся элементы
  - `life_themes`: актуальные жизненные темы (массив)
  - `most_memorable`: самое яркое воспоминание

**Response:**
```json
{
  "message": "Интерпретация сна от GigaChat..."
}
```

### GET /health

Проверка здоровья сервиса.

## Конфигурация

### settings.toml

- Настройка системного промпта
- Инструкции для режимов `short` и `detailed`
- Параметры валидации

### .env

- `GIGACHAT_AUTH_KEY`: ключ авторизации GigaChat
- `GIGACHAT_SCOPE`: версия API (по умолчанию `GIGACHAT_API_PERS`)
- `APP_HOST`: хост приложения (по умолчанию `0.0.0.0`)
- `APP_PORT`: порт приложения (по умолчанию `8000`)

## Особенности

- Кэширование токенов GigaChat (30 минут)
- Валидация входных данных
- Гибкая настройка промптов через TOML
- Минималистичная архитектура
- Stateless API

## Технологии

- FastAPI
- Pydantic
- httpx
- GigaChat API
