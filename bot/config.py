
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Bot configuration settings"""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    telegram_bot_token: SecretStr

    database_url: str
    api_base_url: str

    webhook_url: str | None = None
    webhook_path: str = "/webhook"

    bot_name: str = "DreamBook AI"
    bot_version: str = "1.0.0"


settings = Settings()
