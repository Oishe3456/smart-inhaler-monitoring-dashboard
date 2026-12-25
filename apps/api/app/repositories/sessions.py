"""Patients and monitoring sessions."""

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models import MonitoringSession, Patient, session_code_seq
from app.schemas.enums import DataMode


class SessionRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get(self, code: str) -> MonitoringSession | None:
        return await self._db.scalar(
            select(MonitoringSession)
            .where(MonitoringSession.code == code)
            .options(joinedload(MonitoringSession.patient))
        )

    async def get_for_update(self, code: str) -> MonitoringSession | None:
        """Lock the session so that writes to it happen one at a time."""
        return await self._db.scalar(
            select(MonitoringSession).where(MonitoringSession.code == code).with_for_update()
        )

    async def list(
        self, *, patient_code: str | None, offset: int, limit: int
    ) -> tuple[list[MonitoringSession], int]:
        query = select(MonitoringSession).join(MonitoringSession.patient)
        if patient_code is not None:
            query = query.where(Patient.code == patient_code)
        total = await self._db.scalar(select(func.count()).select_from(query.subquery()))
        rows = await self._db.scalars(
            query.options(joinedload(MonitoringSession.patient))
            .order_by(MonitoringSession.started_at.desc(), MonitoringSession.id)
            .offset(offset)
            .limit(limit)
        )
        return list(rows), total or 0

    async def add(
        self, *, patient: Patient, started_at: datetime, scenario_key: str | None
    ) -> MonitoringSession:
        # A sequence keeps codes unique even when two sessions are created at once.
        number = await self._db.scalar(session_code_seq)
        session = MonitoringSession(
            code=f"SES-{number:03d}",
            patient=patient,
            started_at=started_at,
            scenario_key=scenario_key,
        )
        self._db.add(session)
        await self._db.flush()
        return session


class PatientRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get(self, code: str) -> Patient | None:
        return await self._db.scalar(select(Patient).where(Patient.code == code))

    async def list(self, *, offset: int, limit: int) -> tuple[list[Patient], int]:
        total = await self._db.scalar(select(func.count()).select_from(Patient))
        rows = await self._db.scalars(
            select(Patient).order_by(Patient.code).offset(offset).limit(limit)
        )
        return list(rows), total or 0

    async def count_sessions(self, patient: Patient) -> int:
        return (
            await self._db.scalar(
                select(func.count())
                .select_from(MonitoringSession)
                .where(MonitoringSession.patient_id == patient.id)
            )
            or 0
        )

    async def ensure_synthetic(self, code: str, display_name: str) -> Patient:
        await self._db.execute(
            insert(Patient)
            .values(code=code, display_name=display_name, data_mode=DataMode.SIMULATED)
            .on_conflict_do_nothing(index_elements=[Patient.code])
        )
        patient = await self.get(code)
        assert patient is not None
        return patient
