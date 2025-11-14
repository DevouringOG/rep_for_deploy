import os

from dynaconf import Dynaconf
from pydantic import BaseModel, SecretStr, HttpUrl, ConfigDict
from dotenv import load_dotenv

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


class Config(BaseModel):
    model_config = ConfigDict(alias_generator=str.upper)

    gigachat: GigaChatConfig
    prompts: PromptsConfig
    validation: ValidationConfig
    app: AppConfig


def parse_config() -> Config:
    settings = Dynaconf(settings_files=["settings.toml"])
    
    config_dict = settings.as_dict()
    
    auth_key = os.getenv("GIGACHAT_AUTH_KEY")
    if not auth_key:
        raise ValueError("GIGACHAT_AUTH_KEY not found in environment variables")
    
    config_dict["GIGACHAT"]["auth_key"] = auth_key
    
    return Config.model_validate(config_dict)


settings = parse_config()
