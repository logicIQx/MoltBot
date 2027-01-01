"""Runtime configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

DEFAULT_CORS_ORIGINS = (
    "http://localhost:8081",
    "http://localhost:19006",
    "http://127.0.0.1:8081",
    "http://127.0.0.1:19006",
)


def split_cors_origins(raw: str | None) -> list[str]:
    if not raw or not raw.strip():
        return list(DEFAULT_CORS_ORIGINS)
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


@dataclass(frozen=True)
class Settings:
    mongo_url: str
    db_name: str
    cors_origins: list[str]
    app_name: str = "EnzyBot"


def get_settings() -> Settings:
    mongo_url = os.environ.get("MONGO_URL", "").strip()
    db_name = os.environ.get("DB_NAME", "").strip()
    if not mongo_url:
        raise RuntimeError("MONGO_URL is required")
    if not db_name:
        raise RuntimeError("DB_NAME is required")
    return Settings(
        mongo_url=mongo_url,
        db_name=db_name,
        cors_origins=split_cors_origins(os.environ.get("CORS_ORIGINS")),
    )
