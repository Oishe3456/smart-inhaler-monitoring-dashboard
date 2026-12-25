"""Simulated inbound providers. They read the scenario and return contract payloads."""

from datetime import datetime, timedelta

from app.demo.scenarios import SCENARIOS, Scenario
from app.demo.scenarios.model import READING_INTERVAL, READING_SPAN
from app.integrations.interfaces import SessionContext
from app.schemas.enums import Domain
from app.schemas.ingest import (
    AirflowReadingIn,
    EnvironmentReadingIn,
    RiskPredictionIn,
    SourceRef,
    TechniqueResultIn,
)
from app.schemas.records import METRIC_UNITS

DEMO_SOURCE_VERSION = "1.0.0"
DEMO_SOURCE_IDS = {
    Domain.RISK: "SRC-DEMO-RISK",
    Domain.AIRFLOW: "SRC-DEMO-AIRFLOW",
    Domain.TECHNIQUE: "SRC-DEMO-TECHNIQUE",
}

# When each single-shot record is taken, measured from the start of the session.
INHALATION_OFFSET = timedelta(minutes=3)
PREDICTION_OFFSET = READING_SPAN


def _scenario(session: SessionContext) -> Scenario | None:
    return SCENARIOS.get(session.scenario_key) if session.scenario_key else None


def _ref(source_id: str) -> SourceRef:
    return SourceRef(source_id=source_id, version=DEMO_SOURCE_VERSION)


def _reading_times(session: SessionContext, count: int) -> list[datetime]:
    """Align series of different lengths on their last reading."""
    last = session.started_at + READING_SPAN
    return [last - READING_INTERVAL * (count - 1 - index) for index in range(count)]


class DemoRiskProvider:
    async def fetch_predictions(self, session: SessionContext) -> list[RiskPredictionIn]:
        scenario = _scenario(session)
        if scenario is None:
            return []
        return [
            RiskPredictionIn(
                session_id=session.session_id,
                source=_ref(DEMO_SOURCE_IDS[Domain.RISK]),
                measured_at=session.started_at + PREDICTION_OFFSET,
                **dict(scenario.risk),
            )
        ]


class DemoEnvironmentProvider:
    async def fetch_readings(self, session: SessionContext) -> list[EnvironmentReadingIn]:
        scenario = _scenario(session)
        if scenario is None:
            return []
        return [
            EnvironmentReadingIn(
                session_id=session.session_id,
                source=_ref(scenario.device.source_id),
                measured_at=measured_at,
                metric=metric,
                value=value,
                unit=METRIC_UNITS[metric],
            )
            for metric, values in scenario.environment.items()
            for measured_at, value in zip(_reading_times(session, len(values)), values, strict=True)
        ]


class DemoAirflowProvider:
    async def fetch_readings(self, session: SessionContext) -> list[AirflowReadingIn]:
        scenario = _scenario(session)
        if scenario is None:
            return []
        return [
            AirflowReadingIn(
                session_id=session.session_id,
                source=_ref(DEMO_SOURCE_IDS[Domain.AIRFLOW]),
                measured_at=session.started_at + INHALATION_OFFSET,
                **dict(scenario.airflow),
            )
        ]


class DemoTechniqueProvider:
    async def fetch_results(self, session: SessionContext) -> list[TechniqueResultIn]:
        scenario = _scenario(session)
        if scenario is None:
            return []
        return [
            TechniqueResultIn(
                session_id=session.session_id,
                source=_ref(DEMO_SOURCE_IDS[Domain.TECHNIQUE]),
                measured_at=session.started_at + INHALATION_OFFSET,
                **dict(scenario.technique),
            )
        ]
