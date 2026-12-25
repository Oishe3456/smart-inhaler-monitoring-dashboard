"""The database refuses bad rows even if the application layer is bypassed."""

from typing import Any

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import (
    Alert,
    DataSource,
    EnvironmentReading,
    MonitoringSession,
    RiskPrediction,
    Threshold,
)
from app.schemas.enums import (
    AlertSource,
    AlertType,
    DataMode,
    Domain,
    ExplanationKind,
    Metric,
    Prediction,
    RiskLevel,
    Severity,
    SourceType,
    ThresholdMetric,
    ThresholdOrigin,
    ValidationStatus,
)
from tests.conftest import FIXED_NOW
from tests.factories import add_session, add_source


async def expect_violation(db: AsyncSession, row: object, constraint: str) -> None:
    db.add(row)
    with pytest.raises(IntegrityError, match=constraint):
        await db.flush()


def source(**changes: Any) -> DataSource:
    values = {
        "code": "SRC-X",
        "type": SourceType.ESP32,
        "domain": Domain.ENVIRONMENT,
        "version": "1",
        "data_mode": DataMode.SIMULATED,
        "is_verified": False,
    }
    return DataSource(**{**values, **changes})


async def test_real_source_must_be_verified(session: AsyncSession) -> None:
    await expect_violation(session, source(data_mode=DataMode.REAL), "real_requires_verified")


async def test_demo_source_can_never_be_real(session: AsyncSession) -> None:
    row = source(type=SourceType.DEMO, data_mode=DataMode.REAL, is_verified=True)
    await expect_violation(session, row, "demo_is_simulated")


def provenance(monitoring: MonitoringSession, origin: DataSource) -> dict[str, Any]:
    return {
        "session_id": monitoring.id,
        "data_source_id": origin.id,
        "source_version": "1",
        "data_mode": DataMode.SIMULATED,
        "validation_status": ValidationStatus.UNVALIDATED,
        "measured_at": FIXED_NOW,
        "received_at": FIXED_NOW,
    }


async def test_duplicate_reading_key_is_refused(session: AsyncSession) -> None:
    keys = provenance(await add_session(session), await add_source(session, Domain.ENVIRONMENT))
    session.add(EnvironmentReading(**keys, metric=Metric.PM25, value=1, unit="ug_m3"))
    await session.flush()
    again = EnvironmentReading(**keys, metric=Metric.PM25, value=2, unit="ug_m3")
    await expect_violation(session, again, "uq_environment_readings_key")


async def test_risk_score_above_one_is_refused(session: AsyncSession) -> None:
    keys = provenance(await add_session(session), await add_source(session, Domain.RISK))
    row = RiskPrediction(
        **keys,
        risk_level=RiskLevel.HIGH,
        prediction=Prediction.HIGH_RISK,
        risk_score=1.2,
        confidence=0.5,
        model_name="m",
        model_version="1",
        explanation_kind=ExplanationKind.ILLUSTRATIVE,
        top_factors=[],
    )
    await expect_violation(session, row, "risk_score_range")


async def test_only_one_active_limit_per_metric_and_origin(session: AsyncSession) -> None:
    # The migration already installs an active INITIAL temperature limit.
    row = Threshold(
        metric=ThresholdMetric.TEMPERATURE,
        min_value=1,
        max_value=2,
        unit="degC",
        origin=ThresholdOrigin.INITIAL,
        version=2,
    )
    await expect_violation(session, row, "uq_thresholds_active_metric_origin")


async def test_only_one_open_risk_alert_per_session(session: AsyncSession) -> None:
    monitoring = await add_session(session)

    def alert(code: str) -> Alert:
        return Alert(
            code=code,
            session_id=monitoring.id,
            type=AlertType.RISK,
            source=AlertSource.ML,
            severity=Severity.CRITICAL,
            message="m",
            rule_id="BR-13",
            evidence={},
            data_mode=DataMode.SIMULATED,
            triggered_at=FIXED_NOW,
        )

    session.add(alert("ALT-T1"))
    await session.flush()
    await expect_violation(session, alert("ALT-T2"), "uq_alerts_open_episode")
