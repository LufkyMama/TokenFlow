"""Application settings loaded from environment variables (prefix ``TOKENFLOW_``).

Defaults are safe for local development only. No secrets are defined here.
"""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
DEFAULT_SQLITE_PATH = BACKEND_DIR / "var" / "tokenflow.db"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="TOKENFLOW_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    environment: Literal["local", "test", "ci"] = "local"
    log_level: str = "INFO"
    database_url: str = f"sqlite+aiosqlite:///{DEFAULT_SQLITE_PATH.as_posix()}"
    # Explicit local frontend origins only; never a wildcard.
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://127.0.0.1:3000"]
    )
    ready_timeout_seconds: float = 2.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
