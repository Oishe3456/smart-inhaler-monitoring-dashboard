"""Registered data sources, device connectivity and limits."""

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models import DataSource, DeviceStatus, Threshold
from app.schemas.enums import DataMode, DeviceState, Domain, SourceType


class SourceRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get(self, code: str) -> DataSource | None:
        return await self._db.scalar(select(DataSource).where(DataSource.code == code))

    async def ensure_demo(self, code: str, domain: Domain, version: str) -> DataSource:
        await self._db.execute(
            insert(DataSource)
            .values(
                code=code,
                type=SourceType.DEMO,
                domain=domain,
                version=version,
                data_mode=DataMode.SIMULATED,
                is_verified=False,
            )
            .on_conflict_do_nothing(index_elements=[DataSource.code])
        )
        source = await self.get(code)
        assert source is not None
        return source

    async def set_device_state(
        self, source: DataSource, state: DeviceState, last_seen_at: datetime | None
    ) -> None:
        values = {"state": state, "last_seen_at": last_seen_at}
        await self._db.execute(
            insert(DeviceStatus)
            .values(data_source_id=source.id, **values)
            .on_conflict_do_update(
                index_elements=[DeviceStatus.data_source_id],
                set_={**values, "updated_at": func.now()},
            )
        )

    async def list_devices(self) -> list[DeviceStatus]:
        rows = await self._db.scalars(
            select(DeviceStatus)
            .join(DeviceStatus.source)
            .options(joinedload(DeviceStatus.source))
            .order_by(DataSource.code)
        )
        return list(rows)


class ThresholdRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def list_active(self) -> list[Threshold]:
        rows = await self._db.scalars(
            select(Threshold).where(Threshold.active).order_by(Threshold.metric, Threshold.origin)
        )
        return list(rows)
