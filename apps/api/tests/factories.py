"""Builders for synthetic rows and payloads."""

from datetime import datetime
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import DataSource, MonitoringSession, Patient, session_code_seq
from app.schemas.enums import DataMode, Domain, SourceType
from tests.conftest import FIXED_NOW


async def add_session(
    db: AsyncSession, patient_code: str = "PAT-900", started_at: datetime = FIXED_NOW
) -> MonitoringSession:
    patient = Patient(
        code=patient_code, display_name="Synthetic test patient", data_mode=DataMode.SIMULATED
    )
    db.add(patient)
    await db.flush()
    number = await db.scalar(session_code_seq)
    session = MonitoringSession(
        code=f"SES-{number:03d}", patient_id=patient.id, started_at=started_at
    )
    db.add(session)
    await db.flush()
    return session


async def add_source(
    db: AsyncSession, domain: Domain, code: str = "SRC-TEST", *, real: bool = False
) -> DataSource:
    source = DataSource(
        code=code,
        type=SourceType.ESP32 if real else SourceType.DEMO,
        domain=domain,
        version="1.0.0",
        data_mode=DataMode.REAL if real else DataMode.SIMULATED,
        is_verified=real,
    )
    db.add(source)
    await db.flush()
    return source


def envelope(session_id: str = "SES-001", source_id: str = "SRC-TEST") -> dict[str, Any]:
    return {
        "session_id": session_id,
        "source": {"source_id": source_id, "version": "1.0.0"},
        "measured_at": FIXED_NOW.isoformat(),
    }


def environment(**changes: Any) -> dict[str, Any]:
    return {**envelope(), "metric": "TEMPERATURE", "value": 25.5, "unit": "degC", **changes}


def risk(**changes: Any) -> dict[str, Any]:
    factor = {"impact": "HIGH", "direction": None, "shap_value": None}
    return {
        **envelope(),
        "risk_level": "HIGH",
        "prediction": "HIGH_RISK",
        "risk_score": 0.78,
        "confidence": 0.82,
        "model": {"name": "XGBoost (demo)", "version": "demo-1"},
        "explanation_kind": "ILLUSTRATIVE",
        "top_factors": [{"feature": name, **factor} for name in ("PM2.5", "Humidity")],
        **changes,
    }


def airflow(**changes: Any) -> dict[str, Any]:
    return {
        **envelope(),
        "peak_flow_l_s": 1.0,
        "duration_s": 1.0,
        "inhaled_volume_l": 0.5,
        "samples": [
            {"t_s": 0.0, "flow_l_s": 0.0},
            {"t_s": 0.5, "flow_l_s": 1.0},
            {"t_s": 1.0, "flow_l_s": 0.0},
        ],
        "rating": "GOOD",
        "classification_method": "DEMO_ASSIGNED",
        "classification_version": "demo-1",
        **changes,
    }


def technique(**changes: Any) -> dict[str, Any]:
    return {
        **envelope(),
        "result": "CORRECT",
        "confidence": 0.92,
        "frame": {"url": "/api/v1/technique/frames/demo-placeholder", "width": 1280, "height": 720},
        "detections": [
            {
                "label": "FACE",
                "confidence": 0.97,
                "box": {"x": 0.32, "y": 0.1, "width": 0.34, "height": 0.52},
            }
        ],
        "landmarks": [{"name": "mouth_center", "x": 0.49, "y": 0.47, "confidence": 0.95}],
        "distance": None,
        "angle_deg": None,
        "posture": None,
        "score": {"value": 4, "max": 5},
        "issues": [],
        **changes,
    }
