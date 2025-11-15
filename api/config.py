import os

from dotenv import load_dotenv
from dynaconf import Dynaconf
from pydantic import BaseModel, HttpUrl, SecretStr

load_dotenv()


class GigaChatConfig(BaseModel):
    base_url: HttpUrl
    oauth_url: HttpUrl
    auth_key: SecretStr
    model: str
    token_cache_minutes: int
    scope: str = "GIGACHAT_API_PERS"


class PromptsConfig(BaseModel):
    system_base: str
    instruction_short: str
    instruction_detailed: str


class ValidationConfig(BaseModel):
    dream_text_min_length: int
    context_field_max_length: int


class AppConfig(BaseModel):
    host: str
    port: int


class DatabaseConfig(BaseModel):
    url: str


class Config(BaseModel):
    gigachat: GigaChatConfig
    prompts: PromptsConfig
    validation: ValidationConfig
    app: AppConfig
    database: DatabaseConfig
    
    @property
    def database_url(self) -> str:
        """Get database URL"""
        return self.database.url


def parse_config() -> Config:
    settings = Dynaconf(settings_files=["settings.toml"])

    # Dynaconf возвращает ключи в UPPERCASE, преобразуем в lowercase для Pydantic
    raw_dict = settings.to_dict()
    config_dict = {k.lower(): v for k, v in raw_dict.items()}

    auth_key = os.getenv("GIGACHAT_AUTH_KEY")
    if not auth_key:
        raise ValueError("GIGACHAT_AUTH_KEY not found in environment variables")

    config_dict["gigachat"]["auth_key"] = auth_key

    return Config.model_validate(config_dict)


settings = parse_config()
