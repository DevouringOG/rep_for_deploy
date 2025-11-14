import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr


class Settings(BaseSettings):
    """Bot configuration settings"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    # Telegram
    telegram_bot_token: SecretStr
    
    # Database
    database_url: str
    
    # API
    api_base_url: str
    
    # Webhook
    webhook_url: str | None = None
    webhook_path: str = "/webhook"
    
    # Bot Info
    bot_name: str = "DreamBook AI"
    bot_version: str = "1.0.0"


settings = Settings()
