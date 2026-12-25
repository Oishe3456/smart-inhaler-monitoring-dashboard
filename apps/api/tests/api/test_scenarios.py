"""Every scenario loads, repeatably, with provenance on every record."""

import asyncio
from datetime import datetime
from typing import Any

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from app.core.config import Settings
from app.demo.scenarios import SCENARIOS
from app.main import create_app

VOLATILE = {"session_id", "received_at", "last_synced_at"}


async def activate(client: AsyncClient, key: str) -> str:
    response = await client.post(f"/api/v1/demo/scenarios/{key}/activate")
    assert response.status_code == 201, response.text
    session_id: str = response.json()["session_id"]
    return session_id


async def read_all(client: AsyncClient, session_id: str) -> dict[str, Any]:
    result = {}
    for module in ("risk", "environment", "airflow", "technique"):
        response = await client.get(f"/api/v1/{module}/{session_id}")
        assert response.status_code == 200, response.text
        result[module] = response.json()
    return result


def relative(value: Any, origin: datetime) -> Any:
    """Replace absolute times by offsets so that two activations can be compared."""
    if isinstance(value, dict):
        return {k: relative(v, origin) for k, v in value.items() if k not in VOLATILE}
    if isinstance(value, list):
        return [relative(item, origin) for item in value]
    if isinstance(value, str) and value.endswith("Z") and "T" in value:
        return (datetime.fromisoformat(value) - origin).total_seconds()
    return value


async def snapshot(client: AsyncClient, key: str) -> Any:
    session_id = await activate(client, key)
    session = (await client.get(f"/api/v1/sessions/{session_id}")).json()
    origin = datetime.fromisoformat(session["started_at"])
    return relative(await read_all(client, session_id), origin)


@pytest.mark.parametrize("key", sorted(SCENARIOS))
async def test_scenario_is_repeatable(client: AsyncClient, key: str) -> None:
    assert await snapshot(client, key) == await snapshot(client, key)


@pytest.mark.parametrize("key", sorted(SCENARIOS))
async def test_every_record_carries_simulated_provenance(client: AsyncClient, key: str) -> None:
    session_id = await activate(client, key)
    modules = await read_all(client, session_id)
    for module in ("risk", "airflow", "technique"):
        record = modules[module]["latest"]
        assert record["session_id"] == session_id
        assert record["patient_id"].startswith("PAT-")
        assert record["data_mode"] == "SIMULATED"
        assert record["validation_status"] == "UNVALIDATED"
        assert record["source"]["source_type"] == "DEMO"
        assert record["measured_at"] <= record["received_at"]
    assert modules["environment"]["data_mode"] == "SIMULATED"
    session = (await client.get(f"/api/v1/sessions/{session_id}")).json()
    assert session["data_mode"] == "SIMULATED"
    assert set(session["modules"]) == {"risk", "environment", "airflow", "technique"}
    for module in session["modules"].values():
        assert module["data_mode"] == "SIMULATED"
        assert module["source"]["source_type"] == "DEMO"
        assert module["record_count"] > 0


async def test_expected_inputs(client: AsyncClient) -> None:
    async def overview(key: str) -> dict[str, Any]:
        session_id = await activate(client, key)
        response = await client.get("/api/v1/dashboard/overview", params={"session_id": session_id})
        body: dict[str, Any] = response.json()
        return body

    normal = await overview("normal")
    assert (normal["risk_level"], normal["airflow_rating"]) == ("LOW", "GOOD")
    assert normal["technique_result"] == "CORRECT"
    assert normal["environment_out_of_range"] == []
    assert (await overview("high_risk"))["risk_level"] == "HIGH"
    assert (await overview("env_breach"))["environment_out_of_range"] == ["PM25"]
    assert (await overview("poor_airflow"))["airflow_rating"] == "POOR"
    assert (await overview("wrong_technique"))["technique_result"] == "WRONG_INHALER_POSITION"
    disagreement = await overview("cv_airflow_disagreement")
    assert disagreement["technique_result"] == "CORRECT"
    assert disagreement["airflow_rating"] == "POOR"


async def test_overview_does_not_pretend_that_alert_rules_ran(client: AsyncClient) -> None:
    """The rule engine arrives in M5/M8. Until then the answer is unknown, not zero."""
    session_id = await activate(client, "high_risk")
    body = (
        await client.get("/api/v1/dashboard/overview", params={"session_id": session_id})
    ).json()
    assert body["active_alerts"] is None
    assert body["buzzer_on"] is None


async def test_environment_detail_for_the_breach(client: AsyncClient) -> None:
    session_id = await activate(client, "env_breach")
    body = (await client.get(f"/api/v1/environment/{session_id}")).json()
    metrics = {item["metric"]: item for item in body["metrics"]}
    assert len(metrics) == 8
    pm25 = metrics["PM25"]
    assert pm25["current"] == 55.0
    assert pm25["status"] == "OUT_OF_RANGE"
    assert pm25["consecutive_abnormal"] == 3
    assert pm25["threshold"]["origin"] == "DEMO_PLACEHOLDER"
    assert [point["value"] for point in pm25["trend"]] == [20.0, 48.0, 52.0, 55.0]
    assert metrics["TEMPERATURE"]["status"] == "OK"
    assert metrics["NO2"]["status"] == "NOT_CONFIGURED"
    assert metrics["NO2"]["consecutive_abnormal"] is None


async def test_offline_device_does_not_affect_other_sessions(client: AsyncClient) -> None:
    offline = await activate(client, "device_offline")
    normal = await activate(client, "normal")
    devices = {
        item["source_id"]: item
        for item in (await client.get("/api/v1/devices/status")).json()["items"]
    }

    async def device_of(session_id: str) -> dict[str, Any]:
        session = (await client.get(f"/api/v1/sessions/{session_id}")).json()
        found: dict[str, Any] = devices[session["modules"]["environment"]["source"]["source_id"]]
        return found

    assert (await device_of(offline))["state"] == "OFFLINE"
    assert (await device_of(offline))["last_seen_at"] is not None
    assert (await device_of(normal))["state"] == "ONLINE"


async def test_unknown_scenario(client: AsyncClient) -> None:
    response = await client.post("/api/v1/demo/scenarios/nope/activate")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "SCENARIO_NOT_FOUND"


async def test_scenario_list(client: AsyncClient) -> None:
    items = (await client.get("/api/v1/demo/scenarios")).json()
    assert {item["key"] for item in items} == set(SCENARIOS)
    assert all(item["title"] for item in items)


async def test_demo_endpoints_do_not_exist_outside_demo_mode(settings: Settings) -> None:
    app = create_app(settings.model_copy(update={"app_env": "production"}))
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as http:
        listing = await http.get("/api/v1/demo/scenarios")
        activation = await http.post("/api/v1/demo/scenarios/normal/activate")
    assert (listing.status_code, activation.status_code) == (404, 404)


async def test_simultaneous_activations_get_their_own_sessions(
    settings: Settings, migrated_database: str
) -> None:
    """Uses real commits, because the shared-connection fixture cannot run in parallel."""
    app = create_app(settings)
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as http:
            sessions = await asyncio.gather(*(activate(http, "normal") for _ in range(5)))
        assert len(set(sessions)) == 5
    finally:
        await app.state.database.dispose()
        engine = create_async_engine(migrated_database)
        async with engine.begin() as connection:
            await connection.execute(
                text("TRUNCATE patients, sessions, data_sources, device_status CASCADE")
            )
        await engine.dispose()
