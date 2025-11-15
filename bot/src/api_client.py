import httpx
from typing import Optional
from config import settings


class DreamAPIClient:
    """Client for DreamBook API"""
    
    def __init__(self):
        self.base_url = settings.api_base_url
        self.timeout = 120.0  # GigaChat can take longer
    
    async def interpret_dream(
        self,
        dream_text: str,
        mode: str = "detailed",
        emotions: Optional[str] = None,
        memorable_scene: Optional[str] = None,
        recurring: Optional[str] = None,
        life_themes: Optional[list[str]] = None,
        most_memorable: Optional[str] = None,
    ) -> dict:
        """
        Call API to interpret dream
        
        Returns:
            dict with keys: summary, interpretation, recommendations
        """
        payload = {
            "dream_text": dream_text,
            "mode": mode,
        }
        
        # Add context if provided
        context = {}
        if emotions:
            context["emotions"] = emotions
        if memorable_scene:
            context["memorable_scene"] = memorable_scene
        if recurring:
            context["recurring"] = recurring
        if life_themes:
            context["life_themes"] = life_themes
        if most_memorable:
            context["most_memorable"] = most_memorable
        
        if context:
            payload["context"] = context
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/api/v1/interpret-dream",
                json=payload,
            )
            response.raise_for_status()
            return response.json()


# Global instance
api_client = DreamAPIClient()
