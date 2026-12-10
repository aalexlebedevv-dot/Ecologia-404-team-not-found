from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

    database_url: str = "postgresql+psycopg2://ecoport:ecoport@localhost:5432/ecoport"
    jwt_secret: str = "dev-secret"
    jwt_algorithm: str = "HS256"
    jwt_expires_minutes: int = 10080  # неделя


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

SECRET_KEY = "любая-длинная-случайная-строка-abc123xyz"
ALGORITHM = "HS256"
