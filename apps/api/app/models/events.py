"""Alerts and the events derived from them."""

from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import ForeignKey, Index, String, Text, desc, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, enum_column
from app.models.core import MonitoringSession
from app.schemas.enums import (
    AlertSource,
    AlertType,
    BuzzerState,
    DataMode,
    DeliveryStatus,
    Metric,
    Severity,
)


class Alert(Base):
    __tablename__ = "alerts"

    code: Mapped[str] = mapped_column(String(32), unique=True)
    session_id: Mapped[UUID] = mapped_column(ForeignKey("sessions.id"))
    type: Mapped[AlertType] = mapped_column(enum_column(AlertType, "type"))
    source: Mapped[AlertSource] = mapped_column(enum_column(AlertSource, "source"))
    severity: Mapped[Severity] = mapped_column(enum_column(Severity, "severity"))
    message: Mapped[str] = mapped_column(Text)
    rule_id: Mapped[str] = mapped_column(String(16))
    metric: Mapped[Metric | None] = mapped_column(enum_column(Metric, "metric"))
    evidence: Mapped[dict[str, Any]]
    data_mode: Mapped[DataMode] = mapped_column(enum_column(DataMode, "data_mode"))
    triggered_at: Mapped[datetime]
    resolved_at: Mapped[datetime | None]

    session: Mapped[MonitoringSession] = relationship(lazy="raise")
    notifications: Mapped[list["NotificationEvent"]] = relationship(
        lazy="raise", back_populates="alert", order_by="NotificationEvent.created_at"
    )
    buzzer_events: Mapped[list["BuzzerEvent"]] = relationship(lazy="raise")

    __table_args__ = (
        Index("ix_alerts_session_id_triggered_at", "session_id", desc("triggered_at")),
        # A risk alert has no metric; NULLS NOT DISTINCT keeps it to one open alert as well.
        Index(
            "uq_alerts_open_episode",
            "session_id",
            "type",
            "metric",
            unique=True,
            postgresql_where=text("resolved_at IS NULL"),
            postgresql_nulls_not_distinct=True,
        ),
    )


class NotificationEvent(Base):
    __tablename__ = "notification_events"

    alert_id: Mapped[UUID] = mapped_column(ForeignKey("alerts.id"), index=True)
    channel: Mapped[str] = mapped_column(String(32))
    delivery_status: Mapped[DeliveryStatus] = mapped_column(
        enum_column(DeliveryStatus, "delivery_status"), index=True
    )
    data_mode: Mapped[DataMode] = mapped_column(enum_column(DataMode, "data_mode"))
    attempted_at: Mapped[datetime | None]
    error: Mapped[str | None] = mapped_column(Text)

    alert: Mapped[Alert] = relationship(lazy="raise", back_populates="notifications")


class BuzzerEvent(Base):
    __tablename__ = "buzzer_events"

    session_id: Mapped[UUID] = mapped_column(ForeignKey("sessions.id"))
    alert_id: Mapped[UUID | None] = mapped_column(ForeignKey("alerts.id"))
    state: Mapped[BuzzerState] = mapped_column(enum_column(BuzzerState, "state"))
    reason: Mapped[str] = mapped_column(Text)
    sensor: Mapped[str | None] = mapped_column(String(64))
    data_mode: Mapped[DataMode] = mapped_column(enum_column(DataMode, "data_mode"))
    occurred_at: Mapped[datetime]

    __table_args__ = (
        Index("ix_buzzer_events_session_id_occurred_at", "session_id", desc("occurred_at")),
    )
