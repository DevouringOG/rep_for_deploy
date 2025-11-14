FROM python:3.11-slim

WORKDIR /app

# Установка зависимостей
COPY pyproject.toml ./
RUN pip install --no-cache-dir -e .

# Копирование кода
COPY . .

# Порт
EXPOSE 8000

# Команда запуска
CMD ["uvicorn", "src.api:app", "--host", "0.0.0.0", "--port", "8000"]
