"""Environment-based configuration."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

API_ROOT = Path(__file__).resolve().parents[2]

ProviderMode = Literal["demo", "real"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=API_ROOT / ".env", extra="ignore")

    # Demo endpoints exist only when APP_ENV=demo, so the default is the restrictive one.
    app_env: Literal["demo", "production"] = "production"
    database_url: str = Field(repr=False)
    cors_origins: list[str] = ["http://localhost:3100"]

    provider_risk: ProviderMode = "demo"
    provider_environment: ProviderMode = "demo"
    provider_airflow: ProviderMode = "demo"
    provider_technique: ProviderMode = "demo"
    provider_buzzer: ProviderMode = "demo"
    provider_notification: ProviderMode = "demo"

    @field_validator("cors_origins")
    @classmethod
    def _no_wildcard(cls, origins: list[str]) -> list[str]:
        if "*" in origins:
            raise ValueError("list the allowed origins explicitly")
        return origins

    @property
    def is_demo(self) -> bool:
        return self.app_env == "demo"


@lru_cache
def get_settings() -> Settings:
    return Settings()
