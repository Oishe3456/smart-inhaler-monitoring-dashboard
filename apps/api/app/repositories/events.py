"""Alerts, notification events and buzzer events."""

from dataclasses import dataclass
from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import contains_eager, joinedload, selectinload

from app.models import Alert, BuzzerEvent, MonitoringSession, NotificationEvent
from app.schemas.enums import AlertSource, AlertType, DeliveryStatus, Severity


@dataclass(frozen=True)
class AlertFilter:
    session_code: str | None = None
    type: AlertType | None = None
    severity: Severity | None = None
    source: AlertSource | None = None
    start: datetime | None = None
    end: datetime | None = None


class EventRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def list_alerts(
        self, criteria: AlertFilter, *, offset: int, limit: int
    ) -> tuple[list[Alert], int]:
        query = select(Alert).join(Alert.session)
        for column, value in (
            (MonitoringSession.code, criteria.session_code),
            (Alert.type, criteria.type),
            (Alert.severity, criteria.severity),
            (Alert.source, criteria.source),
        ):
            if value is not None:
                query = query.where(column == value)
        if criteria.start is not None:
            query = query.where(Alert.triggered_at >= criteria.start)
        if criteria.end is not None:
            query = query.where(Alert.triggered_at <= criteria.end)

        total = await self._count(query)
        rows = await self._db.scalars(
            query.options(
                contains_eager(Alert.session).joinedload(MonitoringSession.patient),
                selectinload(Alert.notifications),
                selectinload(Alert.buzzer_events),
            )
            .order_by(Alert.triggered_at.desc(), Alert.code.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(rows), total

    async def list_notifications(
        self,
        *,
        session_code: str | None,
        status: DeliveryStatus | None,
        offset: int,
        limit: int,
    ) -> tuple[list[NotificationEvent], int]:
        query = select(NotificationEvent).join(NotificationEvent.alert).join(Alert.session)
        if session_code is not None:
            query = query.where(MonitoringSession.code == session_code)
        if status is not None:
            query = query.where(NotificationEvent.delivery_status == status)
        total = await self._count(query)
        rows = await self._db.scalars(
            query.options(joinedload(NotificationEvent.alert).joinedload(Alert.session))
            .order_by(NotificationEvent.created_at.desc(), NotificationEvent.id)
            .offset(offset)
            .limit(limit)
        )
        return list(rows), total

    async def buzzer_history(self, session_id: UUID) -> list[BuzzerEvent]:
        """Newest first."""
        rows = await self._db.scalars(
            select(BuzzerEvent)
            .where(BuzzerEvent.session_id == session_id)
            .order_by(BuzzerEvent.occurred_at.desc(), BuzzerEvent.created_at.desc())
        )
        return list(rows)

    async def _count(self, query: Select[Any]) -> int:
        return await self._db.scalar(select(func.count()).select_from(query.subquery())) or 0
