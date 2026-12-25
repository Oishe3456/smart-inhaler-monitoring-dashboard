from datetime import timedelta
from typing import Any

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Alert, BuzzerEvent, MonitoringSession, NotificationEvent
from app.schemas.enums import (
    AlertSource,
    AlertType,
    BuzzerState,
    DataMode,
    DeliveryStatus,
    Domain,
    Severity,
)
from app.schemas.ingest import EnvironmentReadingIn
from app.services.ingestion import IngestionService
from tests.api.test_scenarios import activate
from tests.conftest import FIXED_NOW
from tests.factories import add_session, add_source, environment

EMPTY_PAGE = {"items": [], "page": 1, "page_size": 50, "total": 0}


async def test_an_empty_database_gives_empty_lists(client: AsyncClient) -> None:
    for path in ("patients", "sessions", "alerts", "notifications"):
        response = await client.get(f"/api/v1/{path}")
        assert (response.status_code, response.json()) == (200, EMPTY_PAGE), path
    assert (await client.get("/api/v1/devices/status")).json() == {"items": []}


async def test_a_session_without_data_is_not_an_error(
    client: AsyncClient, session: AsyncSession
) -> None:
    code = (await add_session(session)).code
    await session.commit()
    assert (await client.get(f"/api/v1/risk/{code}")).json() == {"latest": None}
    assert (await client.get(f"/api/v1/technique/{code}")).json() == {"latest": None}
    assert (await client.get(f"/api/v1/airflow/{code}")).json() == {"latest": None, "history": []}
    readings = (await client.get(f"/api/v1/environment/{code}")).json()
    assert readings["data_mode"] == "NO_DATA"
    assert {item["status"] for item in readings["metrics"]} == {"NO_DATA"}
    buzzer = (await client.get(f"/api/v1/buzzer/{code}")).json()
    assert (buzzer["state"], buzzer["data_mode"], buzzer["history"]) == (None, "NO_DATA", [])
    for path in ("alerts", "notifications"):
        response = await client.get(f"/api/v1/{path}", params={"session_id": code})
        assert response.json() == EMPTY_PAGE, path
    overview = (await client.get("/api/v1/dashboard/overview", params={"session_id": code})).json()
    assert overview["data_mode"] == "NO_DATA"
    assert overview["risk_level"] is None


async def test_readings_without_any_limit_are_not_reported_as_in_range(
    client: AsyncClient, session: AsyncSession
) -> None:
    code = (await add_session(session)).code
    # Demo limits never apply to a real source, and no other limit for NO2 exists.
    await add_source(session, Domain.ENVIRONMENT, real=True)
    reading = environment(session_id=code, metric="NO2", value=12.0, unit="demo_unit")
    await IngestionService(session, clock=lambda: FIXED_NOW).ingest(
        EnvironmentReadingIn.model_validate(reading)
    )
    await session.commit()

    async def overview(session_id: str) -> dict[str, Any]:
        response = await client.get("/api/v1/dashboard/overview", params={"session_id": session_id})
        body: dict[str, Any] = response.json()
        return body

    assert (await overview(code))["environment_out_of_range"] is None
    assert (await overview(await activate(client, "normal")))["environment_out_of_range"] == []


@pytest.mark.parametrize(
    "path",
    ["sessions/{}", "risk/{}", "environment/{}", "airflow/{}", "technique/{}", "buzzer/{}"],
)
async def test_unknown_and_malformed_sessions(client: AsyncClient, path: str) -> None:
    missing = await client.get(f"/api/v1/{path.format('SES-999999')}")
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "SESSION_NOT_FOUND"
    malformed = await client.get(f"/api/v1/{path.format('abc')}")
    assert malformed.status_code == 422
    assert malformed.json()["error"]["code"] == "VALIDATION_ERROR"


async def test_unknown_patient(client: AsyncClient) -> None:
    response = await client.get("/api/v1/patients/PAT-999")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "PATIENT_NOT_FOUND"


async def test_patients_and_sessions(client: AsyncClient) -> None:
    first = await activate(client, "normal")
    second = await activate(client, "normal")
    listing = (await client.get("/api/v1/sessions")).json()
    assert listing["total"] == 2
    assert {item["session_id"] for item in listing["items"]} == {first, second}
    patient_id = listing["items"][0]["patient_id"]
    patient = (await client.get(f"/api/v1/patients/{patient_id}")).json()
    assert patient["session_count"] == 2
    assert patient["data_mode"] == "SIMULATED"
    assert "synthetic" in patient["display_name"].lower()
    page = (await client.get("/api/v1/sessions", params={"page": 2, "page_size": 1})).json()
    assert (len(page["items"]), page["total"]) == (1, 2)


async def test_sessions_can_be_limited_to_one_patient(client: AsyncClient) -> None:
    own = await activate(client, "normal")
    await activate(client, "high_risk")
    listing = (await client.get("/api/v1/sessions", params={"patient_id": "PAT-001"})).json()
    assert [item["session_id"] for item in listing["items"]] == [own]
    assert listing["total"] == 1


@pytest.mark.parametrize(
    ("path", "filters", "code"),
    [
        ("sessions", {"patient_id": "PAT-999"}, "PATIENT_NOT_FOUND"),
        ("alerts", {"session_id": "SES-999999"}, "SESSION_NOT_FOUND"),
        ("notifications", {"session_id": "SES-999999"}, "SESSION_NOT_FOUND"),
    ],
)
async def test_an_unknown_id_in_a_filter_is_not_an_empty_list(
    client: AsyncClient, path: str, filters: dict[str, str], code: str
) -> None:
    response = await client.get(f"/api/v1/{path}", params=filters)
    assert response.status_code == 404
    assert response.json()["error"]["code"] == code


async def test_data_does_not_cross_between_sessions(client: AsyncClient) -> None:
    breach = await activate(client, "env_breach")
    normal = await activate(client, "normal")

    async def pm25(code: str) -> float:
        body = (await client.get(f"/api/v1/environment/{code}", params={"metric": "PM25"})).json()
        value: float = body["metrics"][0]["current"]
        return value

    assert await pm25(breach) == 55.0
    assert await pm25(normal) < 35


@pytest.mark.parametrize("page_size", [0, 201])
async def test_page_size_limits(client: AsyncClient, page_size: int) -> None:
    response = await client.get("/api/v1/patients", params={"page_size": page_size})
    assert response.status_code == 422


async def test_time_filter(client: AsyncClient) -> None:
    code = await activate(client, "env_breach")
    url = f"/api/v1/environment/{code}"
    full = (await client.get(url, params={"metric": "PM25"})).json()["metrics"][0]
    assert len(full["trend"]) == 4
    cut = full["trend"][1]["t"]
    filtered = (await client.get(url, params={"metric": "PM25", "to": cut})).json()["metrics"][0]
    assert [point["value"] for point in filtered["trend"]] == [20.0, 48.0]
    # Narrowing the chart must not change what is reported as the current state.
    assert (filtered["current"], filtered["status"]) == (55.0, "OUT_OF_RANGE")
    reversed_range = await client.get(url, params={"from": full["trend"][3]["t"], "to": cut})
    assert reversed_range.status_code == 422
    naive = await client.get(url, params={"from": "2026-01-01T00:00:00"})
    assert naive.status_code == 422


async def test_thresholds(client: AsyncClient) -> None:
    items = {
        item["metric"]: item for item in (await client.get("/api/v1/config/thresholds")).json()
    }
    assert items["TEMPERATURE"] == {
        "metric": "TEMPERATURE",
        "min": 15.0,
        "max": 30.0,
        "unit": "degC",
        "origin": "INITIAL",
        "version": 1,
    }
    assert items["PM25"]["origin"] == "DEMO_PLACEHOLDER"


async def test_demo_frame_is_served(client: AsyncClient) -> None:
    code = await activate(client, "normal")
    frame = (await client.get(f"/api/v1/technique/{code}")).json()["latest"]["frame"]
    image = await client.get(frame["url"])
    assert image.status_code == 200
    assert image.headers["content-type"].startswith("image/svg+xml")
    assert (await client.get("/api/v1/technique/frames/other")).status_code == 404


async def add_alert(db: AsyncSession, owner: MonitoringSession, code: str, **changes: Any) -> Alert:
    values: dict[str, Any] = {
        "code": code,
        "session_id": owner.id,
        "type": AlertType.RISK,
        "source": AlertSource.ML,
        "severity": Severity.CRITICAL,
        "message": "Risk score above configured limit.",
        "rule_id": "BR-13",
        "evidence": {},
        "data_mode": DataMode.SIMULATED,
        "triggered_at": FIXED_NOW,
    }
    alert = Alert(**{**values, **changes})
    db.add(alert)
    await db.flush()
    return alert


async def test_alert_history(client: AsyncClient, session: AsyncSession) -> None:
    owner = await add_session(session)
    risk = await add_alert(session, owner, "ALT-T1")
    await add_alert(
        session,
        owner,
        "ALT-T2",
        type=AlertType.ENVIRONMENT,
        source=AlertSource.ESP32,
        severity=Severity.WARNING,
        triggered_at=FIXED_NOW + timedelta(minutes=5),
    )
    session.add_all(
        [
            NotificationEvent(
                alert_id=risk.id,
                channel="DEMO",
                delivery_status=DeliveryStatus.FAILED,
                data_mode=DataMode.SIMULATED,
                attempted_at=FIXED_NOW,
                error="simulated failure",
            ),
            BuzzerEvent(
                session_id=owner.id,
                alert_id=risk.id,
                state=BuzzerState.ON,
                reason="Risk alert",
                data_mode=DataMode.SIMULATED,
                occurred_at=FIXED_NOW,
            ),
        ]
    )
    await session.commit()

    async def ids(**params: str) -> list[str]:
        body = (await client.get("/api/v1/alerts", params=params)).json()
        return [item["alert_id"] for item in body["items"]]

    assert await ids(session_id=owner.code) == ["ALT-T2", "ALT-T1"]
    assert await ids(type="RISK") == ["ALT-T1"]
    assert await ids(severity="WARNING") == ["ALT-T2"]
    assert await ids(source="ESP32") == ["ALT-T2"]
    assert await ids(to=FIXED_NOW.isoformat()) == ["ALT-T1"]
    assert (await client.get("/api/v1/alerts", params={"type": "X"})).status_code == 422

    detail = (await client.get("/api/v1/alerts", params={"type": "RISK"})).json()["items"][0]
    assert detail["patient_id"] == "PAT-900"
    assert detail["buzzer_triggered"] is True
    assert detail["notification"]["delivery_status"] == "FAILED"
    assert detail["notification"]["data_mode"] == "SIMULATED"

    events = (await client.get("/api/v1/notifications", params={"session_id": owner.code})).json()
    assert [item["alert_id"] for item in events["items"]] == ["ALT-T1"]
    buzzer = (await client.get(f"/api/v1/buzzer/{owner.code}")).json()
    assert (buzzer["state"], buzzer["reason"], buzzer["data_mode"]) == (
        "ON",
        "Risk alert",
        "SIMULATED",
    )
