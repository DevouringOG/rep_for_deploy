# 🎙️ Голосовые функции - Быстрый старт

## Для пользователя

### 📝 Записать сон голосом
1. Открыть бота → "✨ Новый сон"
2. Вместо текста нажать 🎤 и записать голосовое сообщение
3. Бот распознает речь и продолжит диалог

**Ограничения:**
- Максимум 60 секунд
- Максимум 2 МБ

### 🔊 Прослушать анализ
1. После получения интерпретации или рекомендаций
2. Нажать кнопку "🔊 Озвучить"
3. Получить голосовое сообщение с прочтением

**Особенности:**
- Длинные тексты разбиваются на несколько сообщений
- Повторное озвучивание работает быстрее (используется кэш)

### ⚙️ Выбрать голос
1. Главное меню → "⚙️ Настройки"
2. Выбрать голос:
   - 👩 Женский (Natalya) - по умолчанию
   - 👨 Мужской (Boris)
3. Настройка сохраняется для всех будущих озвучиваний

---

## Для разработчика

### API эндпоинты

**Распознавание:**
```bash
curl -X POST http://localhost:8000/api/v1/speech/recognize \
  -F "audio=@voice.ogg"
```

**Синтез:**
```bash
curl -X POST http://localhost:8000/api/v1/speech/synthesize \
  -H "Content-Type: application/json" \
  -d '{"text": "Привет, мир!", "voice": "Nec_24000"}' \
  --output audio.ogg
```

### Конфигурация

**Environment:**
```env
SALUTE_SPEECH_AUTH_KEY=<base64(client_id:secret)>
```

**Settings (settings.toml):**
```toml
[salutespeech]
oauth_url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
base_url = "https://smartspeech.sber.ru/rest/v1"
scope = "SALUTE_SPEECH_PERS"
token_cache_minutes = 25
```

### База данных

```sql
-- Проверить настройки пользователя
SELECT telegram_id, nickname, voice_preference 
FROM users;

-- Обновить голос вручную
UPDATE users 
SET voice_preference = 'Bys_24000' 
WHERE telegram_id = 123456789;
```

### Логи

**Проверить работу синтеза:**
```bash
docker logs dreambook_api | grep synthesize
```

**Проверить работу распознавания:**
```bash
docker logs dreambook_bot | grep recognize
```

**Проверить ошибки:**
```bash
docker logs dreambook_api --tail=50 | grep ERROR
docker logs dreambook_bot --tail=50 | grep ERROR
```

### Перезапуск

```bash
# Перезапустить API
docker-compose restart api

# Перезапустить бота
docker-compose restart bot

# Перезапустить всё
docker-compose restart
```

---

## Архитектура

```
User (Telegram)
    ↓
Bot (aiogram)
    ↓
API Client (httpx)
    ↓
FastAPI Backend
    ↓
SaluteSpeech Client
    ↓
SaluteSpeech API (Sber)
```

### Поток данных - Распознавание

```
Voice Message (.ogg) 
  → Bot downloads 
  → API /speech/recognize 
  → SaluteSpeech API 
  → Text 
  → Bot continues dialog
```

### Поток данных - Синтез

```
Text (interpretation/recommendations)
  → Split into chunks (<900 chars)
  → API /speech/synthesize
  → SaluteSpeech API
  → Audio (.ogg)
  → Cache in memory
  → Bot sends voice message
```

---

## Troubleshooting

### Проблема: Не распознается голос

**Решение:**
1. Проверить размер файла: `< 2 MB`
2. Проверить длительность: `< 60 сек`
3. Проверить логи API: `docker logs dreambook_api --tail=20`
4. Проверить токен SaluteSpeech в `.env`

### Проблема: Не работает озвучивание

**Решение:**
1. Проверить, что API запущен: `docker ps`
2. Проверить логи синтеза: `docker logs dreambook_api | grep synthesize`
3. Проверить кэш: перезапустить бота `docker-compose restart bot`
4. Проверить длину текста: должна быть < 1000 символов за запрос

### Проблема: Не сохраняются настройки голоса

**Решение:**
1. Проверить миграцию: `docker exec -it dreambook_postgres psql -U user -d dreambook -c "\d users"`
2. Проверить, что поле `voice_preference` существует
3. Проверить права доступа к таблице
4. Попробовать обновить вручную через SQL

### Проблема: Ошибка OAuth

**Решение:**
1. Проверить `SALUTE_SPEECH_AUTH_KEY` в `.env`
2. Убедиться, что ключ в формате Base64
3. Проверить срок действия токена (должен обновляться автоматически)
4. Проверить логи: `docker logs dreambook_api | grep -i oauth`

---

## Мониторинг

### Полезные команды

```bash
# Статус всех контейнеров
docker-compose ps

# Логи в реальном времени
docker-compose logs -f

# Только API логи
docker logs -f dreambook_api

# Только Bot логи
docker logs -f dreambook_bot

# Проверка БД
docker exec -it dreambook_postgres psql -U user -d dreambook
```

### Метрики

Можно отслеживать:
- Количество распознаваний в час
- Количество синтезов в час
- Размер кэша
- Популярность голосов (Nec vs Bys)
- Средняя длина голосовых сообщений

---

## Полезные ссылки

- **API документация:** http://localhost:8000/docs
- **SaluteSpeech документация:** https://developers.sber.ru/docs/ru/salutespeech/recognition/overview
- **Telegram Bot API:** https://core.telegram.org/bots/api

---

**Версия:** 1.0  
**Дата:** 16 ноября 2025  
**Статус:** ✅ Production Ready
