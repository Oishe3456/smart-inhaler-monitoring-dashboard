"""Data records. Every row carries its own provenance."""

from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Index, String, UniqueConstraint, desc
from sqlalchemy.orm import Mapped, declared_attr, mapped_column, relationship

from app.models.base import Base, enum_column
from app.models.core import DataSource
from app.schemas.enums import (
    AirflowRating,
    DataMode,
    ExplanationKind,
    Metric,
    Prediction,
    RiskLevel,
    TechniqueOutcome,
    ValidationStatus,
)


class DataRecord(Base):
    """Provenance columns shared by all ingested records."""

    __abstract__ = True

    session_id: Mapped[UUID] = mapped_column(ForeignKey("sessions.id"))
    data_source_id: Mapped[UUID] = mapped_column(ForeignKey("data_sources.id"))
    # Mode and version are copied at ingest so later source changes never rewrite history.
    source_version: Mapped[str] = mapped_column(String(64))
    data_mode: Mapped[DataMode] = mapped_column(enum_column(DataMode, "data_mode"))
    validation_status: Mapped[ValidationStatus] = mapped_column(
        enum_column(ValidationStatus, "validation_status")
    )
    measured_at: Mapped[datetime]
    received_at: Mapped[datetime]

    @declared_attr
    def source(cls) -> Mapped[DataSource]:
        return relationship(DataSource, lazy="raise")


class EnvironmentReading(DataRecord):
    __tablename__ = "environment_readings"

    metric: Mapped[Metric] = mapped_column(enum_column(Metric, "metric"))
    value: Mapped[float]
    unit: Mapped[str] = mapped_column(String(16))

    __table_args__ = (
        UniqueConstraint(
            "session_id",
            "data_source_id",
            "metric",
            "measured_at",
            name="uq_environment_readings_key",
        ),
        Index(None, "session_id", "metric", "measured_at"),
    )


class AirflowReading(DataRecord):
    __tablename__ = "airflow_readings"

    peak_flow_l_s: Mapped[float]
    duration_s: Mapped[float]
    inhaled_volume_l: Mapped[float]
    samples: Mapped[list[dict[str, Any]]]
    rating: Mapped[AirflowRating | None] = mapped_column(enum_column(AirflowRating, "rating"))
    classification_method: Mapped[str | None] = mapped_column(String(64))
    classification_version: Mapped[str | None] = mapped_column(String(64))

    __table_args__ = (
        UniqueConstraint("session_id", "data_source_id", "measured_at"),
        CheckConstraint(
            "peak_flow_l_s >= 0 AND duration_s >= 0 AND inhaled_volume_l >= 0",
            name="values_not_negative",
        ),
    )


class RiskPrediction(DataRecord):
    __tablename__ = "risk_predictions"

    risk_level: Mapped[RiskLevel] = mapped_column(enum_column(RiskLevel, "risk_level"))
    prediction: Mapped[Prediction] = mapped_column(enum_column(Prediction, "prediction"))
    risk_score: Mapped[float | None]
    confidence: Mapped[float]
    model_name: Mapped[str] = mapped_column(String(120))
    model_version: Mapped[str] = mapped_column(String(64))
    explanation_kind: Mapped[ExplanationKind] = mapped_column(
        enum_column(ExplanationKind, "explanation_kind")
    )
    top_factors: Mapped[list[dict[str, Any]]]

    __table_args__ = (
        UniqueConstraint("session_id", "data_source_id", "measured_at"),
        CheckConstraint("risk_score BETWEEN 0 AND 1", name="risk_score_range"),
        CheckConstraint("confidence BETWEEN 0 AND 1", name="confidence_range"),
        Index("ix_risk_predictions_session_id_measured_at", "session_id", desc("measured_at")),
    )


class TechniqueResult(DataRecord):
    __tablename__ = "technique_results"

    result: Mapped[TechniqueOutcome] = mapped_column(enum_column(TechniqueOutcome, "result"))
    confidence: Mapped[float | None]
    distance: Mapped[float | None]
    distance_unit: Mapped[str | None] = mapped_column(String(16))
    angle_deg: Mapped[float | None]
    posture: Mapped[str | None] = mapped_column(String(64))
    score: Mapped[float | None]
    score_max: Mapped[float | None]
    frame: Mapped[dict[str, Any] | None]
    detections: Mapped[list[dict[str, Any]]]
    landmarks: Mapped[list[dict[str, Any]]]
    issues: Mapped[list[dict[str, Any]]]

    __table_args__ = (
        UniqueConstraint("session_id", "data_source_id", "measured_at"),
        CheckConstraint("confidence BETWEEN 0 AND 1", name="confidence_range"),
        Index("ix_technique_results_session_id_measured_at", "session_id", desc("measured_at")),
    )
