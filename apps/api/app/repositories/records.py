"""Queries over the four record tables."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy import ColumnElement, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models import DataRecord, EnvironmentReading
from app.schemas.enums import DataMode, Metric


@dataclass(frozen=True)
class TimeRange:
    start: datetime | None = None
    end: datetime | None = None

    def conditions(self, model: type[DataRecord]) -> list[ColumnElement[bool]]:
        result: list[ColumnElement[bool]] = []
        if self.start is not None:
            result.append(model.measured_at >= self.start)
        if self.end is not None:
            result.append(model.measured_at <= self.end)
        return result


@dataclass(frozen=True)
class RecordSummary[R: DataRecord]:
    count: int
    modes: frozenset[DataMode]
    latest: R | None


class RecordRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def find_by_key[R: DataRecord](
        self,
        model: type[R],
        *,
        session_id: UUID,
        source_id: UUID,
        measured_at: datetime,
        metric: Metric | None,
    ) -> R | None:
        query = select(model).where(
            model.session_id == session_id,
            model.data_source_id == source_id,
            model.measured_at == measured_at,
        )
        if metric is not None:
            query = query.where(EnvironmentReading.metric == metric)
        return await self._db.scalar(query)

    async def modes(self, model: type[DataRecord], session_id: UUID) -> frozenset[DataMode]:
        rows = await self._db.scalars(
            select(model.data_mode).where(model.session_id == session_id).distinct()
        )
        return frozenset(rows)

    async def latest[R: DataRecord](self, model: type[R], session_id: UUID) -> R | None:
        return await self._db.scalar(
            select(model)
            .where(model.session_id == session_id)
            .options(joinedload(model.source))
            .order_by(model.measured_at.desc(), model.received_at.desc(), model.id)
            .limit(1)
        )

    async def history[R: DataRecord](
        self, model: type[R], session_id: UUID, period: TimeRange
    ) -> Sequence[R]:
        """Oldest first, by measurement time rather than arrival (BR-25)."""
        rows = await self._db.scalars(
            select(model)
            .where(model.session_id == session_id, *period.conditions(model))
            .options(joinedload(model.source))
            .order_by(model.measured_at, model.received_at, model.id)
        )
        return rows.all()

    async def summary[R: DataRecord](self, model: type[R], session_id: UUID) -> RecordSummary[R]:
        count = await self._db.scalar(
            select(func.count()).select_from(model).where(model.session_id == session_id)
        )
        return RecordSummary(
            count=count or 0,
            modes=await self.modes(model, session_id),
            latest=await self.latest(model, session_id),
        )
