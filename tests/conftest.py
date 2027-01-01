"""Shared pytest fixtures for the EnzyBot API."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from enzybot.config import Settings
from enzybot.main import create_app
from enzybot.store import MemoryStatusStore


@pytest.fixture
def settings() -> Settings:
    return Settings(
        mongo_url="mongodb://localhost:27017",
        db_name="enzybot_test",
        cors_origins=["http://localhost:8081"],
    )


@pytest.fixture
def client(settings: Settings) -> TestClient:
    app = create_app(store=MemoryStatusStore(), settings=settings)
    with TestClient(app) as test_client:
        yield test_client
