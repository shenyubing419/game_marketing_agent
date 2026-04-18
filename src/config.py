from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class AppConfig:
    """Central application settings loaded from environment variables."""

    app_env: str = os.getenv("APP_ENV", "development")
    app_log_level: str = os.getenv("APP_LOG_LEVEL", "INFO")
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-5-mini")
    streamlit_port: int = int(os.getenv("PORT", "8501"))


def get_config() -> AppConfig:
    """Return a cached-style config object for app and service initialization."""
    return AppConfig()
