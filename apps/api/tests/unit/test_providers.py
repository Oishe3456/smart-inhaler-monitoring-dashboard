from datetime import timedelta

import pytest

from app.core.config import Settings
from app.demo.scenarios import SCENARIOS
from app.integrations.interfaces import NotificationRequest, SessionContext
from app.integrations.registry import ProviderConfigurationError, build_providers
from app.main import create_app
from app.schemas.enums import AirflowRating, BuzzerState, DataMode, DeliveryStatus, Metric
from tests.conftest import FIXED_NOW

EXPECTED_KEYS = {
    "normal",
    "high_risk",
    "env_breach",
    "poor_airflow",
    "wrong_technique",
    "cv_airflow_disagreement",
    "device_offline",
    "notification_failure",
}

DOMAINS = ["risk", "environment", "airflow", "technique", "buzzer", "notification"]


def context(key: str) -> SessionContext:
    return SessionContext(session_id="SES-001", started_at=FIXED_NOW, scenario_key=key)


def test_catalogue_matches_the_documented_scenarios() -> None:
    assert set(SCENARIOS) == EXPECTED_KEYS


@pytest.mark.parametrize("domain", DOMAINS)
def test_real_provider_without_an_adapter_stops_startup(settings: Settings, domain: str) -> None:
    broken = settings.model_copy(update={f"provider_{domain}": "real"})
    with pytest.raises(ProviderConfigurationError, match=f"PROVIDER_{domain.upper()}"):
        create_app(broken)


@pytest.mark.parametrize("key", sorted(EXPECTED_KEYS))
async def test_providers_are_deterministic(settings: Settings, key: str) -> None:
    async def fetch() -> list[object]:
        inbound = build_providers(settings).inbound
        return [
            await inbound.risk.fetch_predictions(context(key)),
            await inbound.environment.fetch_readings(context(key)),
            await inbound.airflow.fetch_readings(context(key)),
            await inbound.technique.fetch_results(context(key)),
        ]

    assert await fetch() == await fetch()


async def test_env_breach_uses_the_documented_series(settings: Settings) -> None:
    provider = build_providers(settings).inbound.environment
    readings = await provider.fetch_readings(context("env_breach"))
    pm25 = [r.value for r in readings if r.metric is Metric.PM25]
    assert pm25 == [20.0, 48.0, 52.0, 55.0]


async def test_a_session_without_a_scenario_gets_no_demo_data(settings: Settings) -> None:
    provider = build_providers(settings).inbound.environment
    plain = SessionContext(session_id="SES-001", started_at=FIXED_NOW, scenario_key=None)
    assert await provider.fetch_readings(plain) == []


@pytest.mark.parametrize("scenario", SCENARIOS.values(), ids=lambda s: s.key)
def test_airflow_figures_agree_with_the_curve(scenario) -> None:  # type: ignore[no-untyped-def]
    body = scenario.airflow
    area = sum(
        (b.t_s - a.t_s) * (a.flow_l_s + b.flow_l_s) / 2
        for a, b in zip(body.samples, body.samples[1:], strict=False)
    )
    assert body.inhaled_volume_l == pytest.approx(area)
    assert body.peak_flow_l_s == max(s.flow_l_s for s in body.samples)
    assert body.duration_s == body.samples[-1].t_s
    assert body.classification_method == "DEMO_ASSIGNED"


async def test_demo_buzzer_accepts_commands_as_simulated(settings: Settings) -> None:
    buzzer = build_providers(settings).outbound.buzzer
    result = await buzzer.set_state(context("normal"), on=True, reason="test")
    assert (result.accepted, result.state, result.data_mode) == (
        True,
        BuzzerState.ON,
        DataMode.SIMULATED,
    )


@pytest.mark.parametrize(
    ("key", "status"),
    [("high_risk", DeliveryStatus.SENT), ("notification_failure", DeliveryStatus.FAILED)],
)
async def test_demo_notifier_never_claims_a_real_delivery(
    settings: Settings, key: str, status: DeliveryStatus
) -> None:
    notifier = build_providers(settings).outbound.notification
    result = await notifier.send(
        NotificationRequest(session=context(key), alert_id="ALT-001", message="m")
    )
    assert result.status is status
    assert result.data_mode is DataMode.SIMULATED
    assert result.channel == "DEMO"
    assert (result.error is None) == (status is DeliveryStatus.SENT)


def test_expected_ratings() -> None:
    assert SCENARIOS["poor_airflow"].airflow.rating is AirflowRating.POOR
    assert SCENARIOS["device_offline"].environment_gap >= timedelta(minutes=5)
