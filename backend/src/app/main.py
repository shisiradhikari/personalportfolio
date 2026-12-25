import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.v1.router import router
from app.core.config import Settings, get_settings
from app.core.exceptions import register_exception_handlers
from app.db.indexes import ensure_indexes
from app.db.mongo import create_client
from app.seed.content import seed_content
from app.services.auth import AuthService
from app.services.github import GithubService


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    logging.basicConfig(level=logging.INFO)
    # httpx logs every request URL at INFO.
    logging.getLogger("httpx").setLevel(logging.WARNING)
    settings.media_dir.mkdir(parents=True, exist_ok=True)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        async with create_client(settings.mongodb_uri) as client:
            db = client[settings.mongodb_database]
            await db.command("ping")
            await ensure_indexes(db)
            await AuthService(db, settings).ensure_admin()
            if settings.seed_content:
                await seed_content(db, settings.media_dir)
            app.state.db = db
            app.state.github = GithubService(settings)
            yield

    app = FastAPI(
        title="Portfolio API",
        lifespan=lifespan,
        docs_url="/api/docs" if settings.debug else None,
        openapi_url="/api/openapi.json" if settings.debug else None,
        redoc_url=None,
    )
    app.state.settings = settings
    register_exception_handlers(app)
    app.include_router(router)
    app.mount("/media", StaticFiles(directory=settings.media_dir), name="media")
    return app
