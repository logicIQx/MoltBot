"""FastAPI application factory for EnzyBot."""

from __future__ import annotations

import logging
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI, HTTPException
from starlette.middleware.cors import CORSMiddleware

from enzybot.config import Settings, get_settings, split_cors_origins
from enzybot.models import HealthResponse, RootResponse, StatusCheck, StatusCheckCreate
from enzybot.store import MongoStatusStore, StatusStore

logger = logging.getLogger(__name__)

APP_NAME = "EnzyBot"
SHORT_NAME = "NZ Bot"


def create_app(
    store: StatusStore | None = None,
    settings: Settings | None = None,
) -> FastAPI:
    resolved_settings = settings
    resolved_store = store

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        nonlocal resolved_settings, resolved_store
        if resolved_store is None:
            resolved_settings = resolved_settings or get_settings()
            resolved_store = MongoStatusStore(
                resolved_settings.mongo_url,
                resolved_settings.db_name,
            )
        app.state.store = resolved_store
        app.state.settings = resolved_settings
        try:
            yield
        finally:
            await resolved_store.close()

    app = FastAPI(title=APP_NAME, lifespan=lifespan)
    if resolved_settings is not None:
        origins = resolved_settings.cors_origins
    else:
        origins = split_cors_origins(os.environ.get("CORS_ORIGINS"))
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )

    api_router = APIRouter(prefix="/api")

    @api_router.get("/", response_model=RootResponse)
    async def root() -> RootResponse:
        return RootResponse(
            message="EnzyBot API",
            app=APP_NAME,
            short_name=SHORT_NAME,
        )

    @api_router.get("/health", response_model=HealthResponse)
    async def health() -> HealthResponse:
        current_store: StatusStore = app.state.store
        try:
            await current_store.ping()
        except Exception as exc:  # pragma: no cover - depends on live MongoDB
            logger.exception("Database ping failed")
            raise HTTPException(status_code=503, detail="database unavailable") from exc
        return HealthResponse(status="ok", app=APP_NAME, database="ok")

    @api_router.post("/status", response_model=StatusCheck)
    async def create_status_check(payload: StatusCheckCreate) -> StatusCheck:
        status = StatusCheck(client_name=payload.client_name)
        current_store: StatusStore = app.state.store
        await current_store.insert_status(status.model_dump())
        return status

    @api_router.get("/status", response_model=list[StatusCheck])
    async def get_status_checks() -> list[StatusCheck]:
        current_store: StatusStore = app.state.store
        documents = await current_store.list_status()
        return [StatusCheck(**document) for document in documents]

    app.include_router(api_router)
    return app
