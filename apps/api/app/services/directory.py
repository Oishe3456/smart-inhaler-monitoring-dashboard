"""Lists of patients, sessions, alerts, notifications, devices and limits."""

from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import NotFoundError
from app.models import Patient
from app.repositories.events import AlertFilter, EventRepository
from app.repositories.sessions import PatientRepository, SessionRepository
from app.repositories.sources import SourceRepository, ThresholdRepository
from app.schemas.enums import DeliveryStatus
from app.schemas.read import (
    AlertOut,
    DeviceList,
    DeviceOut,
    NotificationOut,
    Page,
    PatientDetail,
    PatientSummary,
    SessionSummary,
    ThresholdOut,
)
from app.services import presenters


@dataclass(frozen=True)
class Paging:
    page: int
    page_size: int

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size

    def wrap[T](self, items: list[T], total: int) -> Page[T]:
        return Page(items=items, page=self.page, page_size=self.page_size, total=total)


class DirectoryService:
    def __init__(self, db: AsyncSession) -> None:
        self._patients = PatientRepository(db)
        self._sessions = SessionRepository(db)
        self._sources = SourceRepository(db)
        self._thresholds = ThresholdRepository(db)
        self._events = EventRepository(db)

    async def _patient(self, code: str) -> Patient:
        patient = await self._patients.get(code)
        if patient is None:
            raise NotFoundError("Patient", code)
        return patient

    async def _refuse_unknown_session(self, code: str | None) -> None:
        """An empty list would say that the session exists and has nothing to show."""
        if code is not None and await self._sessions.get(code) is None:
            raise NotFoundError("Session", code)

    async def patients(self, paging: Paging) -> Page[PatientSummary]:
        rows, total = await self._patients.list(offset=paging.offset, limit=paging.page_size)
        items = [
            PatientSummary(patient_id=r.code, display_name=r.display_name, data_mode=r.data_mode)
            for r in rows
        ]
        return paging.wrap(items, total)

    async def patient(self, code: str) -> PatientDetail:
        row = await self._patient(code)
        return PatientDetail(
            patient_id=row.code,
            display_name=row.display_name,
            data_mode=row.data_mode,
            session_count=await self._patients.count_sessions(row),
        )

    async def sessions(self, patient_code: str | None, paging: Paging) -> Page[SessionSummary]:
        if patient_code is not None:
            await self._patient(patient_code)
        rows, total = await self._sessions.list(
            patient_code=patient_code, offset=paging.offset, limit=paging.page_size
        )
        return paging.wrap([presenters.session_summary(row) for row in rows], total)

    async def alerts(self, criteria: AlertFilter, paging: Paging) -> Page[AlertOut]:
        await self._refuse_unknown_session(criteria.session_code)
        rows, total = await self._events.list_alerts(
            criteria, offset=paging.offset, limit=paging.page_size
        )
        return paging.wrap([presenters.alert(row) for row in rows], total)

    async def notifications(
        self, session_code: str | None, status: DeliveryStatus | None, paging: Paging
    ) -> Page[NotificationOut]:
        await self._refuse_unknown_session(session_code)
        rows, total = await self._events.list_notifications(
            session_code=session_code, status=status, offset=paging.offset, limit=paging.page_size
        )
        return paging.wrap([presenters.notification(row) for row in rows], total)

    async def devices(self) -> DeviceList:
        return DeviceList(
            items=[
                DeviceOut(
                    source_id=row.source.code,
                    source_type=row.source.type,
                    state=row.state,
                    last_seen_at=row.last_seen_at,
                    data_mode=row.source.data_mode,
                )
                for row in await self._sources.list_devices()
            ]
        )

    async def thresholds(self) -> list[ThresholdOut]:
        return [presenters.threshold(row) for row in await self._thresholds.list_active()]
