import uuid
from datetime import datetime, timedelta
from typing import Optional

import httpx

from config import parse_config

settings = parse_config()


class TokenCache:
    """Simple in-memory token cache"""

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
    """Get or refresh GigaChat access token"""
    cached_token = token_cache.get()
    if cached_token:
        return cached_token

    async with httpx.AsyncClient(verify=False) as client:
        response = await client.post(
            str(settings.gigachat.oauth_url),
            headers={
                "Authorization": f"Basic {settings.gigachat.auth_key.get_secret_value()}",
                "RqUID": str(uuid.uuid4()),
                "Content-Type": "application/x-www-form-urlencoded",
            },
            data={"scope": settings.gigachat.scope},
        )
        response.raise_for_status()
        data = response.json()

        token = data["access_token"]
        token_cache.set(token, settings.gigachat.token_cache_minutes)
        return token


async def call_gigachat(
    system_prompt: str, user_message: str, max_retries: int = 3
) -> str:
    """Call GigaChat API with messages"""
    token = await get_access_token()

    # Увеличенный timeout для сложных запросов (3 минуты)
    timeout = httpx.Timeout(180.0, connect=10.0)

    for attempt in range(max_retries):
        try:
            async with httpx.AsyncClient(
                verify=False, timeout=timeout
            ) as client:
                response = await client.post(
                    f"{settings.gigachat.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {token}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": settings.gigachat.model,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_message},
                        ],
                    },
                )
                response.raise_for_status()
                data = response.json()

                return data["choices"][0]["message"]["content"]

        except (httpx.TimeoutException, httpx.HTTPError) as e:
            if attempt == max_retries - 1:
                # Last attempt failed
                raise Exception(
                    f"GigaChat API error after {max_retries} attempts: {str(e)}"
                )
            # Wait before retry (exponential backoff)
            import asyncio

            await asyncio.sleep(2**attempt)
