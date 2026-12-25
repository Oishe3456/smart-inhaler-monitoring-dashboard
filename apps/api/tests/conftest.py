"""Shared fixtures. Tests run against a dedicated PostgreSQL database, never the demo one.

With `pytest -n 4` every worker gets its own database, so the workers cannot disturb each other.
"""

import asyncio
import os
from collections.abc import AsyncIterator, Iterator
from datetime import UTC, datetime
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from httpx import ASGITransport, AsyncClient
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import text
from sqlalchemy.engine import URL, make_url
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import Settings
from app.core.database import get_session
from app.main import create_app

API_ROOT = Path(__file__).resolve().parent.parent
FIXED_NOW = datetime(2026, 1, 15, 9, 30, tzinfo=UTC)


class _TestEnvironment(BaseSettings):
    model_config = SettingsConfigDict(env_file=API_ROOT / ".env", extra="ignore")
    test_database_url: str


def alembic_config(url: str) -> Config:
    config = Config(str(API_ROOT / "alembic.ini"))
    config.set_main_option("script_location", str(API_ROOT / "migrations"))
    config.attributes["database_url"] = url
    return config


async def _create_database_if_missing(server: URL, name: str) -> None:
    engine = create_async_engine(server, isolation_level="AUTOCOMMIT", poolclass=NullPool)
    async with engine.connect() as conn:
        found = await conn.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :name"), {"name": name}
        )
        if not found:
            await conn.execute(text(f'CREATE DATABASE "{name}"'))
    await engine.dispose()


@pytest.fixture(scope="session")
def database_url() -> str:
    url = make_url(_TestEnvironment().test_database_url)  # type: ignore[call-arg]
    database = url.database or ""
    if not database.endswith("_test"):
        pytest.exit("TEST_DATABASE_URL must name a database ending in _test", returncode=2)
    if worker := os.environ.get("PYTEST_XDIST_WORKER"):
        own = f"{database.removesuffix('_test')}_{worker}_test"
        asyncio.run(_create_database_if_missing(url, own))
        url = url.set(database=own)
    return url.render_as_string(hide_password=False)


@pytest.fixture(scope="session")
def migrated_database(database_url: str) -> Iterator[str]:
    command.upgrade(alembic_config(database_url), "head")
    yield database_url


@pytest.fixture
def settings(database_url: str) -> Settings:
    return Settings(_env_file=None, app_env="demo", database_url=database_url)


@pytest.fixture
async def connection(migrated_database: str) -> AsyncIterator[AsyncConnection]:
    """A connection whose outer transaction is always rolled back."""
    engine = create_async_engine(migrated_database, poolclass=NullPool)
    async with engine.connect() as conn:
        transaction = await conn.begin()
        yield conn
        await transaction.rollback()
    await engine.dispose()


@pytest.fixture
async def session(connection: AsyncConnection) -> AsyncIterator[AsyncSession]:
    async with AsyncSession(
        connection, expire_on_commit=False, join_transaction_mode="create_savepoint"
    ) as db:
        yield db


@pytest.fixture
async def client(settings: Settings, connection: AsyncConnection) -> AsyncIterator[AsyncClient]:
    app = create_app(settings)

    async def override() -> AsyncIterator[AsyncSession]:
        async with AsyncSession(
            connection, expire_on_commit=False, join_transaction_mode="create_savepoint"
        ) as db:
            yield db

    app.dependency_overrides[get_session] = override
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as http:
        yield http
    await app.state.database.dispose()
