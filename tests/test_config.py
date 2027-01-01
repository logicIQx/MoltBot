"""Configuration loading tests."""

from __future__ import annotations

import pytest

from enzybot.config import get_settings


def test_get_settings_reads_required_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MONGO_URL", "mongodb://localhost:27017")
    monkeypatch.setenv("DB_NAME", "enzybot")
    monkeypatch.setenv("CORS_ORIGINS", "http://localhost:8081, http://example.test")
    settings = get_settings()
    assert settings.mongo_url == "mongodb://localhost:27017"
    assert settings.db_name == "enzybot"
    assert settings.cors_origins == ["http://localhost:8081", "http://example.test"]
    assert settings.app_name == "EnzyBot"


def test_get_settings_requires_mongo_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("MONGO_URL", raising=False)
    monkeypatch.setenv("DB_NAME", "enzybot")
    with pytest.raises(RuntimeError, match="MONGO_URL"):
        get_settings()
