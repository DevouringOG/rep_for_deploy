import os
from dynaconf import Dynaconf
from pydantic import BaseModel, SecretStr


class GigaChatConfig(BaseModel):
    base_url: str
    oauth_url: str
    model: str
    token_cache_minutes: int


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


class EnvConfig(BaseModel):
    gigachat_auth_key: SecretStr
    gigachat_scope: str = "GIGACHAT_API_PERS"


class Config(BaseModel):
    gigachat: GigaChatConfig
    prompts: PromptsConfig
    validation: ValidationConfig
    app: AppConfig
    env: EnvConfig


def parse_config() -> Config:
    settings_obj = Dynaconf(
        settings_files=["settings.toml"],
        environments=False,
        load_dotenv=False,
    )

    config_dict = {
        "gigachat": settings_obj.get("gigachat", {}),
        "prompts": settings_obj.get("prompts", {}),
        "validation": settings_obj.get("validation", {}),
        "app": settings_obj.get("app", {}),
        "env": {
            "gigachat_auth_key": os.getenv("GIGACHAT_AUTH_KEY", ""),
            "gigachat_scope": os.getenv("GIGACHAT_SCOPE", "GIGACHAT_API_PERS"),
        },
    }

    return Config.model_validate(config_dict)


settings = parse_config()
