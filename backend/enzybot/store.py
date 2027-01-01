"""Persistence for status checks.

The API talks to a small store interface so tests can use memory
instead of a live MongoDB.
"""

from __future__ import annotations

from typing import Any, Protocol

from motor.motor_asyncio import AsyncIOMotorClient


class StatusStore(Protocol):
    async def ping(self) -> bool: ...

    async def insert_status(self, document: dict[str, Any]) -> None: ...

    async def list_status(self, limit: int = 100) -> list[dict[str, Any]]: ...

    async def close(self) -> None: ...


class MemoryStatusStore:
    """In-memory store used by tests."""

    def __init__(self) -> None:
        self._items: list[dict[str, Any]] = []

    async def ping(self) -> bool:
        return True

    async def insert_status(self, document: dict[str, Any]) -> None:
        self._items.append(dict(document))

    async def list_status(self, limit: int = 100) -> list[dict[str, Any]]:
        newest_first = list(reversed(self._items))
        return newest_first[:limit]

    async def close(self) -> None:
        return None


class MongoStatusStore:
    """MongoDB-backed store used when the API is running for real."""

    def __init__(self, mongo_url: str, db_name: str) -> None:
        self._client = AsyncIOMotorClient(mongo_url)
        self._collection = self._client[db_name]["status_checks"]

    async def ping(self) -> bool:
        await self._client.admin.command("ping")
        return True

    async def insert_status(self, document: dict[str, Any]) -> None:
        await self._collection.insert_one(dict(document))

    async def list_status(self, limit: int = 100) -> list[dict[str, Any]]:
        cursor = self._collection.find({}, {"_id": 0}).sort("timestamp", -1)
        return await cursor.to_list(limit)

    async def close(self) -> None:
        self._client.close()
