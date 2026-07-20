from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite+aiosqlite:///./study_cards.db"
    flashcards_generator: Literal["heuristic", "openai"] = "heuristic"
    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-5.6-luna"
    max_upload_bytes: int = 5 * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
