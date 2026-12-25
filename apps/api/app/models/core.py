"""Patients, sessions, data sources, device status and thresholds."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Index, Sequence, String, desc, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, enum_column
from app.schemas.enums import (
    DataMode,
    DeviceState,
    Domain,
    SourceType,
    ThresholdMetric,
    ThresholdOrigin,
)

session_code_seq = Sequence("session_code_seq", metadata=Base.metadata)
alert_code_seq = Sequence("alert_code_seq", metadata=Base.metadata)


class Patient(Base):
    __tablename__ = "patients"

    code: Mapped[str] = mapped_column(String(32), unique=True)
    display_name: Mapped[str] = mapped_column(String(120))
    data_mode: Mapped[DataMode] = mapped_column(enum_column(DataMode, "data_mode"))


class MonitoringSession(Base):
    __tablename__ = "sessions"

    code: Mapped[str] = mapped_column(String(32), unique=True)
    patient_id: Mapped[UUID] = mapped_column(ForeignKey("patients.id"))
    started_at: Mapped[datetime]
    ended_at: Mapped[datetime | None]
    # Set only for sessions created by a demo scenario.
    scenario_key: Mapped[str | None] = mapped_column(String(64))

    patient: Mapped[Patient] = relationship(lazy="raise")

    __table_args__ = (
        CheckConstraint("ended_at IS NULL OR ended_at >= started_at", name="ends_after_start"),
        Index("ix_sessions_patient_id_started_at", "patient_id", desc("started_at")),
    )


class DataSource(Base):
    __tablename__ = "data_sources"

    code: Mapped[str] = mapped_column(String(64), unique=True)
    type: Mapped[SourceType] = mapped_column(enum_column(SourceType, "type"))
    domain: Mapped[Domain] = mapped_column(enum_column(Domain, "domain"))
    version: Mapped[str] = mapped_column(String(64))
    data_mode: Mapped[DataMode] = mapped_column(enum_column(DataMode, "data_mode"))
    is_verified: Mapped[bool] = mapped_column(default=False)

    __table_args__ = (
        CheckConstraint("data_mode <> 'REAL' OR is_verified", name="real_requires_verified"),
        CheckConstraint("type <> 'DEMO' OR data_mode = 'SIMULATED'", name="demo_is_simulated"),
    )


class DeviceStatus(Base):
    __tablename__ = "device_status"

    data_source_id: Mapped[UUID] = mapped_column(ForeignKey("data_sources.id"), unique=True)
    state: Mapped[DeviceState] = mapped_column(enum_column(DeviceState, "state"))
    last_seen_at: Mapped[datetime | None]

    source: Mapped[DataSource] = relationship(lazy="raise")


class Threshold(Base):
    __tablename__ = "thresholds"

    metric: Mapped[ThresholdMetric] = mapped_column(enum_column(ThresholdMetric, "metric"))
    min_value: Mapped[float | None]
    max_value: Mapped[float | None]
    unit: Mapped[str] = mapped_column(String(16))
    origin: Mapped[ThresholdOrigin] = mapped_column(enum_column(ThresholdOrigin, "origin"))
    version: Mapped[int] = mapped_column(default=1)
    active: Mapped[bool] = mapped_column(default=True)

    __table_args__ = (
        CheckConstraint("min_value IS NOT NULL OR max_value IS NOT NULL", name="has_a_bound"),
        CheckConstraint("min_value < max_value", name="min_below_max"),
        Index(
            "uq_thresholds_active_metric_origin",
            "metric",
            "origin",
            unique=True,
            postgresql_where=text("active"),
        ),
    )
