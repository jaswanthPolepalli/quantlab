"""Application configuration via Pydantic Settings.

Settings are read from environment variables with an optional .env file.
"""

from __future__ import annotations

from enum import StrEnum
from functools import lru_cache
from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(StrEnum):
    """Deployment environment."""

    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class LogLevel(StrEnum):
    """Application log level."""

    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="QUANTLAB_",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Application ───────────────────────────────────────────────────────────
    app_name: str = "QuantLab API"
    app_version: str = "0.1.0"
    environment: Environment = Environment.DEVELOPMENT
    debug: bool = False

    # ── Server ────────────────────────────────────────────────────────────────
    host: str = "0.0.0.0"
    port: Annotated[int, Field(ge=1, le=65535)] = 8000
    workers: Annotated[int, Field(ge=1, le=32)] = 1
    reload: bool = False

    # ── Logging ───────────────────────────────────────────────────────────────
    log_level: LogLevel = LogLevel.INFO
    log_json: bool = False

    # ── CORS ──────────────────────────────────────────────────────────────────
    cors_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    cors_allow_credentials: bool = True

    # ── API ───────────────────────────────────────────────────────────────────
    api_prefix: str = "/api/v1"

    # ── Auth ──────────────────────────────────────────────────────────────────
    # Provider mode: "api_key", "bearer", or "composite" (default).
    auth_provider_mode: str = "composite"

    # Pre-hashed API keys: mapping of sha256_hex(raw_key) → identity dict.
    # Format: {"<sha256>": {"user_id": str, "username": str, "role": str}}
    # Loaded from QUANTLAB_AUTH_API_KEYS env var (JSON string) or left empty.
    auth_api_keys: dict[str, object] = {}

    # Pre-hashed bearer tokens: same schema as auth_api_keys plus optional
    # "expires_at" (ISO-8601 UTC string).
    auth_token_store: dict[str, object] = {}

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: str | list[str]) -> list[str]:
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    @property
    def is_development(self) -> bool:
        return self.environment == Environment.DEVELOPMENT

    @property
    def is_production(self) -> bool:
        return self.environment == Environment.PRODUCTION


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
