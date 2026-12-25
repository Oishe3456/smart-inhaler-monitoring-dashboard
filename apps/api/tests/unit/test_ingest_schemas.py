"""Contract rules from docs/DATA_CONTRACTS.md and docs/API_SPECIFICATION.md."""

from datetime import UTC
from typing import Any

import pytest
from pydantic import BaseModel, ValidationError

from app.schemas.ingest import (
    AirflowReadingIn,
    EnvironmentReadingIn,
    RiskPredictionIn,
    TechniqueResultIn,
)
from tests import factories as make


def test_documented_shapes_are_accepted() -> None:
    EnvironmentReadingIn.model_validate(make.environment())
    RiskPredictionIn.model_validate(make.risk())
    AirflowReadingIn.model_validate(make.airflow())
    TechniqueResultIn.model_validate(make.technique())


def test_measurement_time_is_normalised_to_utc() -> None:
    reading = EnvironmentReadingIn.model_validate(
        make.environment(measured_at="2026-01-15T14:30:00+05:00")
    )
    assert reading.measured_at.tzinfo is UTC
    assert reading.measured_at.hour == 9


FACTOR = {"feature": "x", "impact": "LOW", "direction": None, "shap_value": None}
BOX = {"x": 0.8, "y": 0.1, "width": 0.4, "height": 0.1}


@pytest.mark.parametrize(
    ("schema", "payload"),
    [
        pytest.param(EnvironmentReadingIn, make.environment(data_mode="REAL"), id="claims-real"),
        pytest.param(EnvironmentReadingIn, make.environment(unit="degF"), id="wrong-unit"),
        pytest.param(EnvironmentReadingIn, make.environment(value=float("nan")), id="nan"),
        pytest.param(
            EnvironmentReadingIn, make.environment(measured_at="2026-01-15T09:30:00"), id="no-tz"
        ),
        pytest.param(
            EnvironmentReadingIn,
            make.environment(metric="HUMIDITY", unit="percent", value=101),
            id="humidity-over-100",
        ),
        pytest.param(
            EnvironmentReadingIn,
            make.environment(metric="PM25", unit="ug_m3", value=-1),
            id="negative-concentration",
        ),
        pytest.param(RiskPredictionIn, make.risk(risk_score=1.01), id="score-over-1"),
        pytest.param(RiskPredictionIn, make.risk(confidence=-0.1), id="negative-confidence"),
        pytest.param(RiskPredictionIn, make.risk(risk_level="SEVERE"), id="unknown-level"),
        pytest.param(RiskPredictionIn, make.risk(prediction="LOW_RISK"), id="level-mismatch"),
        pytest.param(RiskPredictionIn, make.risk(top_factors=[FACTOR] * 4), id="four-factors"),
        pytest.param(
            RiskPredictionIn,
            make.risk(top_factors=[{**FACTOR, "shap_value": 0.3}]),
            id="illustrative-with-shap",
        ),
        pytest.param(AirflowReadingIn, make.airflow(peak_flow_l_s=-1), id="negative-flow"),
        pytest.param(
            AirflowReadingIn,
            make.airflow(samples=[{"t_s": 1, "flow_l_s": 0}, {"t_s": 1, "flow_l_s": 0}]),
            id="time-not-increasing",
        ),
        pytest.param(
            AirflowReadingIn, make.airflow(classification_method=None), id="rating-without-method"
        ),
        pytest.param(
            TechniqueResultIn,
            make.technique(detections=[{"label": "FACE", "confidence": 0.9, "box": BOX}]),
            id="box-outside-frame",
        ),
        pytest.param(
            TechniqueResultIn, make.technique(score={"value": 6, "max": 5}), id="score-over-max"
        ),
    ],
)
def test_contract_violations_are_rejected(schema: type[BaseModel], payload: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        schema.model_validate(payload)


def test_unknown_values_stay_null() -> None:
    result = TechniqueResultIn.model_validate(make.technique(confidence=None, score=None))
    assert result.confidence is None
    assert result.score is None
    unrated = make.airflow(rating=None, classification_method=None, classification_version=None)
    assert AirflowReadingIn.model_validate(unrated).rating is None
