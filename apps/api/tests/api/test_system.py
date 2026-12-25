from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.exc import TimeoutError as PoolTimeoutError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.database import get_session
from app.main import create_app


async def test_health_reports_api_and_database(client: AsyncClient) -> None:
    response = await client.get("/api/v1/system/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok", "version": "0.1.0"}


async def test_health_is_503_when_the_database_is_down() -> None:
    settings = Settings(
        _env_file=None,
        app_env="demo",
        database_url="postgresql+asyncpg://u:secret@127.0.0.1:1/x",
    )
    app = create_app(settings)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as http:
        health = await http.get("/api/v1/system/health")
        patients = await http.get("/api/v1/patients")
    assert health.status_code == 503
    assert health.json() == {"status": "degraded", "database": "unavailable", "version": "0.1.0"}
    assert patients.status_code == 503
    assert patients.json()["error"]["code"] == "SERVICE_UNAVAILABLE"
    assert "secret" not in patients.text


@pytest.mark.parametrize(
    ("fault", "status"),
    [
        (ConnectionRefusedError(), 503),
        # How asyncio reports a host name with several addresses, or a host without a route.
        (OSError("Multiple exceptions: [Errno 111], [Errno 111]"), 503),
        (PoolTimeoutError("QueuePool limit of size 5 overflow 10 reached"), 503),
        (FileNotFoundError("frame-placeholder.svg"), 500),
    ],
)
async def test_only_connection_faults_count_as_a_missing_database(
    settings: Settings, fault: Exception, status: int
) -> None:
    app = create_app(settings)

    async def no_session() -> AsyncIterator[AsyncSession]:
        raise fault
        yield

    app.dependency_overrides[get_session] = no_session
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as http:
        response = await http.get("/api/v1/patients")
    assert response.status_code == status


async def test_unknown_route_uses_the_error_envelope(client: AsyncClient) -> None:
    response = await client.get("/api/v1/nope")
    assert response.status_code == 404
    error = response.json()["error"]
    assert error["code"] == "NOT_FOUND"
    assert error["details"] == []
    assert response.headers["x-request-id"] == error["request_id"]


async def test_unexpected_fault_hides_internals_and_keeps_cors(settings: Settings) -> None:
    app = create_app(settings)
    origin = settings.cors_origins[0]

    @app.get("/boom")
    async def boom() -> None:
        raise RuntimeError("private detail")

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as http:
        response = await http.get("/boom", headers={"Origin": origin})
    assert response.status_code == 500
    assert response.json()["error"]["code"] == "INTERNAL_ERROR"
    assert "private detail" not in response.text
    assert response.headers["access-control-allow-origin"] == origin


async def test_cors_refuses_unknown_origins(client: AsyncClient) -> None:
    response = await client.get("/api/v1/system/health", headers={"Origin": "http://evil.test"})
    assert "access-control-allow-origin" not in response.headers
