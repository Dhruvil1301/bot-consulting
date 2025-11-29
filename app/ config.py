import logging
from pydantic_settings import BaseSettings
from functools import lru_cache

logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    app_name: str = "BOT GPT Backend"
    app_env: str = "local"

    # DB (Postgres or SQLite)
    database_url: str

    # Gemini
    gemini_api_key: str

    # Qdrant
    qdrant_url: str = "http://qdrant:6333"
    qdrant_api_key: str | None = None

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    logger.info("Settings loaded (env=%s)", settings.app_env)
    # avoid logging secrets
    logger.debug("Database URL driver: %s", settings.database_url.split("://", 1)[0])
    logger.debug("Qdrant URL: %s", settings.qdrant_url)
    return settings
