from typing import Optional

import httpx

from config import settings


class APIClient:
    """Universal client for DreamBook API"""

    def __init__(self):
        self.base_url = settings.api_base_url.rstrip("/")
        self.timeout = 120.0

    # ============= USER METHODS =============

    async def create_or_get_user(
        self,
        telegram_id: int,
        username: Optional[str] = None,
        nickname: Optional[str] = None,
        age: Optional[int] = None,
        can_save_dreams: bool = True,
        can_process_voice: bool = True,
        onboarding_completed: bool = False,
    ) -> dict:
        """Create or get user"""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/api/v1/users",
                json={
                    "telegram_id": telegram_id,
                    "username": username,
                    "nickname": nickname,
                    "age": age,
                    "can_save_dreams": can_save_dreams,
                    "can_process_voice": can_process_voice,
                    "onboarding_completed": onboarding_completed,
                },
            )
            response.raise_for_status()
            return response.json()

    async def get_user(self, telegram_id: int) -> dict:
        """Get user by Telegram ID"""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(
                f"{self.base_url}/api/v1/users/{telegram_id}"
            )
            response.raise_for_status()
            return response.json()

    async def update_user(
        self,
        telegram_id: int,
        username: Optional[str] = None,
        nickname: Optional[str] = None,
        age: Optional[int] = None,
        can_save_dreams: Optional[bool] = None,
        can_process_voice: Optional[bool] = None,
        onboarding_completed: Optional[bool] = None,
    ) -> dict:
        """Update user profile"""
        update_data = {}
        if username is not None:
            update_data["username"] = username
        if nickname is not None:
            update_data["nickname"] = nickname
        if age is not None:
            update_data["age"] = age
        if can_save_dreams is not None:
            update_data["can_save_dreams"] = can_save_dreams
        if can_process_voice is not None:
            update_data["can_process_voice"] = can_process_voice
        if onboarding_completed is not None:
            update_data["onboarding_completed"] = onboarding_completed

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.patch(
                f"{self.base_url}/api/v1/users/{telegram_id}",
                json=update_data,
            )
            response.raise_for_status()
            return response.json()

    # ============= DREAM METHODS =============

    async def create_dream(
        self,
        telegram_id: int,
        dream_text: str,
        mode: str = "short",
        emotions: Optional[str] = None,
        memorable_scene: Optional[str] = None,
        recurring: Optional[str] = None,
        life_themes: Optional[str] = None,
        most_memorable: Optional[str] = None,
    ) -> dict:
        """Create a new dream with AI interpretation"""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/api/v1/dreams",
                json={
                    "telegram_id": telegram_id,
                    "dream_text": dream_text,
                    "mode": mode,
                    "emotions": emotions,
                    "memorable_scene": memorable_scene,
                    "recurring": recurring,
                    "life_themes": life_themes,
                    "most_memorable": most_memorable,
                },
            )
            response.raise_for_status()
            return response.json()

    async def get_dream(self, dream_id: int) -> dict:
        """Get dream by ID"""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(
                f"{self.base_url}/api/v1/dreams/{dream_id}"
            )
            response.raise_for_status()
            return response.json()

    async def get_user_dreams(
        self, telegram_id: int, limit: int = 10, offset: int = 0
    ) -> dict:
        """Get user's dreams with pagination"""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(
                f"{self.base_url}/api/v1/dreams/user/{telegram_id}",
                params={"limit": limit, "offset": offset},
            )
            response.raise_for_status()
            return response.json()

    async def update_dream(
        self,
        dream_id: int,
        mode: Optional[str] = None,
        interpretation: Optional[str] = None,
        recommendations: Optional[str] = None,
        rating: Optional[int] = None,
    ) -> dict:
        """Update dream (e.g., reanalyze with different mode)"""
        update_data = {}
        if mode is not None:
            update_data["mode"] = mode
        if interpretation is not None:
            update_data["interpretation"] = interpretation
        if recommendations is not None:
            update_data["recommendations"] = recommendations
        if rating is not None:
            update_data["rating"] = rating

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.patch(
                f"{self.base_url}/api/v1/dreams/{dream_id}",
                json=update_data,
            )
            response.raise_for_status()
            return response.json()

    async def delete_dream(self, dream_id: int) -> None:
        """Delete dream"""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.delete(
                f"{self.base_url}/api/v1/dreams/{dream_id}"
            )
            response.raise_for_status()

    # ============= SPEECH METHODS =============

    async def recognize_speech(self, audio_file_path: str) -> str:
        """
        Recognize speech from audio file

        Args:
            audio_file_path: Path to audio file

        Returns:
            Recognized text

        Raises:
            HTTPException: If recognition fails
        """
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            with open(audio_file_path, 'rb') as audio_file:
                files = {
                    'audio': ('voice.ogg', audio_file, 'audio/ogg;codecs=opus')
                }
                response = await client.post(
                    f"{self.base_url}/api/v1/speech/recognize",
                    files=files
                )
                response.raise_for_status()
                data = response.json()
                return data['text']

    async def synthesize_speech(self, text: str, voice: str = "Nec_24000") -> bytes:
        """
        Synthesize speech from text

        Args:
            text: Text to synthesize
            voice: Voice name (Nec_24000 - female, Bys_24000 - male)

        Returns:
            Binary audio data (opus format)

        Raises:
            HTTPException: If synthesis fails
        """
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/api/v1/speech/synthesize",
                json={
                    "text": text,
                    "voice": voice
                }
            )
            response.raise_for_status()
            return response.content

    async def update_voice_preference(self, telegram_id: int, voice: str) -> dict:
        """
        Update user's voice preference

        Args:
            telegram_id: User's Telegram ID
            voice: Voice name (Nec_24000, Bys_24000, etc.)

        Returns:
            Updated user data
        """
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.patch(
                f"{self.base_url}/api/v1/users/{telegram_id}",
                json={"voice_preference": voice}
            )
            response.raise_for_status()
            return response.json()
