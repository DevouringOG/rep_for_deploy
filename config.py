import os
from pathlib import Path
import tomli
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment and TOML config"""
    
    # Environment variables
    gigachat_auth_key: str
    gigachat_scope: str = "GIGACHAT_API_PERS"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    
    # TOML configuration
    _toml_config: dict = {}
    
    class Config:
        env_file = ".env"
        extra = "ignore"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._load_toml_config()
    
    def _load_toml_config(self):
        """Load configuration from settings.toml"""
        config_path = Path(__file__).parent / "settings.toml"
        with open(config_path, "rb") as f:
            self._toml_config = tomli.load(f)
    
    # GigaChat settings
    @property
    def gigachat_base_url(self) -> str:
        return self._toml_config["gigachat"]["base_url"]
    
    @property
    def gigachat_oauth_url(self) -> str:
        return self._toml_config["gigachat"]["oauth_url"]
    
    @property
    def gigachat_model(self) -> str:
        return self._toml_config["gigachat"]["model"]
    
    @property
    def token_cache_minutes(self) -> int:
        return self._toml_config["gigachat"]["token_cache_minutes"]
    
    # Prompts
    @property
    def system_prompt(self) -> str:
        return self._toml_config["prompts"]["system_base"]
    
    @property
    def instruction_short(self) -> str:
        return self._toml_config["prompts"]["instruction_short"]
    
    @property
    def instruction_detailed(self) -> str:
        return self._toml_config["prompts"]["instruction_detailed"]
    
    # Validation
    @property
    def dream_text_min_length(self) -> int:
        return self._toml_config["validation"]["dream_text_min_length"]
    
    @property
    def context_field_max_length(self) -> int:
        return self._toml_config["validation"]["context_field_max_length"]


settings = Settings()
