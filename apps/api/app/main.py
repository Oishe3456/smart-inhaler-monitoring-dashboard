"""Application factory."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.api.v1.router import build_router
from app.core.config import Settings, get_settings
from app.core.database import Database
from app.core.errors import register_error_handlers
from app.core.logging import configure_logging
from app.core.middleware import request_context
from app.integrations.registry import build_providers


def create_app(settings: Settings | None = None) -> FastAPI:
    configure_logging()
    settings = settings or get_settings()
    # Built first: a provider that is not available must stop startup.
    providers = build_providers(settings)
    database = Database(settings.database_url)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        await database.dispose()

    app = FastAPI(
        title="Smart Inhaler Monitoring Dashboard API",
        version=__version__,
        description="Prototype. Not a medical device. Demo data is always labelled SIMULATED.",
        lifespan=lifespan,
    )
    app.state.database = database
    app.state.providers = providers

    register_error_handlers(app)
    app.middleware("http")(request_context)
    # Added last, so it wraps everything else and also applies to error responses.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST", "PUT"],
        allow_headers=["Content-Type"],
        expose_headers=["X-Request-ID"],
    )
    app.include_router(build_router(include_demo=settings.is_demo))
    return app
