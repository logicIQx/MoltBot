"""Pydantic models for the EnzyBot status API."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from pydantic import BaseModel, Field, field_validator


def utc_now() -> datetime:
    return datetime.now(UTC)


class StatusCheckCreate(BaseModel):
    client_name: str = Field(min_length=1, max_length=80)

    @field_validator("client_name")
    @classmethod
    def strip_client_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("client_name must not be blank")
        return cleaned


class StatusCheck(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=utc_now)


class HealthResponse(BaseModel):
    status: str
    app: str
    database: str


class RootResponse(BaseModel):
    message: str
    app: str
    short_name: str
