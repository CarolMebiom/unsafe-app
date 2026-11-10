from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_path: Path = Path("data/unsafe_app.db")
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    mistral_api_key: str = ""
    mistral_model: str = "mistral-small-latest"
    demo_host: str = "127.0.0.1"
    demo_port: int = 8000


@lru_cache
def get_settings() -> Settings:
    return Settings()
