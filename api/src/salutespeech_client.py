import uuid
from datetime import datetime, timedelta
from typing import Optional

import httpx

from config import parse_config

settings = parse_config()


class TokenCache:
    """Simple in-memory token cache for SaluteSpeech"""

    def __init__(self):
        self.token: Optional[str] = None
        self.expires_at: Optional[datetime] = None

    def get(self) -> Optional[str]:
        if self.token and self.expires_at and datetime.now() < self.expires_at:
            return self.token
        return None

    def set(self, token: str, expires_minutes: int):
        self.token = token
        self.expires_at = datetime.now() + timedelta(minutes=expires_minutes)


token_cache = TokenCache()


async def get_access_token() -> str:
    """Get or refresh SaluteSpeech access token"""
    cached_token = token_cache.get()
    if cached_token:
        return cached_token

    async with httpx.AsyncClient(verify=False) as client:
        response = await client.post(
            str(settings.salutespeech.oauth_url),
            headers={
                "Authorization": f"Basic {settings.salutespeech.auth_key.get_secret_value()}",
                "RqUID": str(uuid.uuid4()),
                "Content-Type": "application/x-www-form-urlencoded",
            },
            data={"scope": settings.salutespeech.scope},
        )
        response.raise_for_status()
        data = response.json()

        token = data["access_token"]
        token_cache.set(token, settings.salutespeech.token_cache_minutes)
        return token


async def recognize_speech(audio_data: bytes, content_type: str = "audio/ogg;codecs=opus") -> str:
    """
    Recognize speech from audio data
    
    Args:
        audio_data: Binary audio data
        content_type: Audio format (e.g., "audio/ogg;codecs=opus")
    
    Returns:
        Recognized text
    
    Raises:
        Exception: If recognition fails
    """
    token = await get_access_token()
    
    # Timeout: 60 секунд для распознавания (аудио до 1 минуты)
    timeout = httpx.Timeout(60.0, connect=10.0)

    async with httpx.AsyncClient(verify=False, timeout=timeout) as client:
        response = await client.post(
            f"{settings.salutespeech.base_url}/speech:recognize",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": content_type,
            },
            content=audio_data,
        )
        response.raise_for_status()
        data = response.json()
        
        # Извлекаем распознанный текст
        # SaluteSpeech возвращает результат в виде списка строк или одной строки
        if "result" in data:
            result = data["result"]
            # Если результат - список, объединяем в одну строку
            if isinstance(result, list):
                return " ".join(result)
            return result
        else:
            raise Exception("Не удалось распознать речь")
