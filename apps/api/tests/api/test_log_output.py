"""Every error can be traced through the log, and the log never repeats values."""

import logging
from collections.abc import Callable

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient, Response
from sqlalchemy import text

from app.api.dependencies import DbSession
from app.core.config import Settings
from app.main import create_app

ReadLog = Callable[[], str]

SECRET = "private detail"


@pytest.fixture
def read_log(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> ReadLog:
    """What the application has written.

    Create the application inside the test: pytest opens a new stream after the fixtures have run.
    """
    monkeypatch.setattr(logging.getLogger("app"), "handlers", [])
    return lambda: capsys.readouterr().err


async def get(app: FastAPI, path: str, **params: int) -> Response:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as http:
        response = await http.get(path, params=params or None)
    await app.state.database.dispose()
    return response


@pytest.mark.parametrize(
    ("path", "outcome"),
    [
        ("/api/v1/nope", "404 NOT_FOUND"),
        ("/api/v1/patients/PAT-999", "404 PATIENT_NOT_FOUND"),
        ("/api/v1/patients/abc", "422 VALIDATION_ERROR"),
    ],
)
async def test_a_refused_request_is_found_by_its_id(
    read_log: ReadLog, settings: Settings, migrated_database: str, path: str, outcome: str
) -> None:
    request_id = (await get(create_app(settings), path)).json()["error"]["request_id"]
    [line] = [line for line in read_log().splitlines() if f"GET {path}" in line]
    assert request_id in line
    assert outcome in line


async def test_an_invalid_request_is_logged_by_field_name_only(
    read_log: ReadLog, settings: Settings
) -> None:
    await get(create_app(settings), "/api/v1/patients", page_size=987654)
    log = read_log()
    assert "query.page_size" in log
    assert "987654" not in log


async def test_a_request_cannot_forge_a_log_line(read_log: ReadLog, settings: Settings) -> None:
    response = await get(create_app(settings), "/api/v1/nope%0AINFO%C2%85forged")
    lines = read_log().splitlines()
    assert lines
    assert all(response.headers["x-request-id"] in line for line in lines)


async def test_a_fault_is_logged_with_its_place_but_without_its_message(
    read_log: ReadLog, settings: Settings
) -> None:
    app = create_app(settings)

    @app.get("/boom")
    async def faulty_endpoint() -> None:
        raise RuntimeError(SECRET)

    response = await get(app, "/boom")
    log = read_log()
    assert response.status_code == 500
    assert response.json()["error"]["request_id"] in log
    assert "RuntimeError" in log
    assert "in faulty_endpoint" in log
    assert SECRET not in log


async def test_a_failed_statement_is_logged_without_its_values(
    read_log: ReadLog, settings: Settings, migrated_database: str
) -> None:
    app = create_app(settings)

    @app.get("/boom")
    async def faulty_endpoint(db: DbSession) -> None:
        await db.execute(
            text(
                "INSERT INTO patients (id, code, display_name, data_mode)"
                " VALUES (gen_random_uuid(), 'PAT-1', :name, 'WRONG')"
            ),
            {"name": SECRET},
        )

    response = await get(app, "/boom")
    log = read_log()
    assert response.status_code == 500
    assert response.json()["error"]["code"] == "INTERNAL_ERROR"
    assert "ck_patients_data_mode" in log
    assert "in faulty_endpoint" in log
    assert SECRET not in log


async def test_a_database_outage_is_logged_with_its_request(read_log: ReadLog) -> None:
    unreachable = "postgresql+asyncpg://u:secret@127.0.0.1:1/x"
    app = create_app(Settings(_env_file=None, app_env="demo", database_url=unreachable))
    response = await get(app, "/api/v1/patients")
    log = read_log()
    request_id = response.json()["error"]["request_id"]
    assert response.status_code == 503
    assert all(request_id in line for line in log.splitlines())
    assert "database unavailable" in log
    assert "secret" not in log
