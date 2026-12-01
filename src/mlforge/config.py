"""Validated application settings."""

from functools import lru_cache
from typing import Literal

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Environment-backed settings with safe development defaults."""

    model_config = SettingsConfigDict(
        env_prefix="MLFORGE_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "MLForge API"
    app_env: Literal["development", "test", "production"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    api_v1_prefix: str = "/api/v1"
    database_url: str | None = None
    supabase_jwks_url: str | None = None
    supabase_issuer: str | None = None
    supabase_audience: str = "authenticated"
    owner_subject: str | None = None

    @model_validator(mode="after")
    def validate_auth_configuration(self) -> "Settings":
        """Require all single-owner JWT settings together or none at all."""
        auth_values = (
            self.supabase_jwks_url,
            self.supabase_issuer,
            self.owner_subject,
        )
        if any(auth_values) and not all(auth_values):
            raise ValueError(
                "Supabase JWKS URL, issuer, and owner subject must be configured together."
            )
        return self

    @property
    def is_production(self) -> bool:
        """Return whether production-safe documentation settings apply."""
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide immutable-by-convention settings instance."""
    return Settings()
