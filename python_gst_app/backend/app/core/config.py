"""Application configuration."""
from __future__ import annotations

from functools import lru_cache
from typing import Annotated

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: Annotated[str, Field(alias="DATABASE_URL")] = "sqlite:///./dev.db"
    jwt_secret: Annotated[str, Field(alias="JWT_SECRET")] = "changeme"
    allowed_origins: Annotated[str, Field(alias="ALLOWED_ORIGINS")] = "*"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"  # Ignore extra environment variables


@lru_cache(1)
def get_settings() -> Settings:
    return Settings()

