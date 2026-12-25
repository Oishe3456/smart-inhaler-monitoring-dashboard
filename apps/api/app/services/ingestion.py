"""The single entry point for data, whether simulated or real (C-06)."""

import logging
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import (
    AppError,
    ConflictError,
    ForbiddenError,
    InvalidInputError,
    NotFoundError,
)
from app.models import (
    AirflowReading,
    DataRecord,
    DataSource,
    EnvironmentReading,
    MonitoringSession,
    RiskPrediction,
    TechniqueResult,
)
from app.repositories.records import RecordRepository
from app.repositories.sessions import SessionRepository
from app.repositories.sources import SourceRepository
from app.schemas.enums import DataMode, Domain, ValidationStatus
from app.schemas.ingest import (
    AirflowReadingIn,
    EnvironmentReadingIn,
    RecordIn,
    RiskPredictionIn,
    TechniqueResultIn,
)

logger = logging.getLogger("app.ingestion")

Clock = Callable[[], datetime]

# Allowance for device clocks that run slightly ahead (provisional, P-08).
MAX_CLOCK_SKEW = timedelta(minutes=5)

ENVELOPE_FIELDS = {"session_id", "source", "measured_at"}


def utc_now() -> datetime:
    return datetime.now(UTC)


@dataclass(frozen=True)
class IngestResult:
    record_id: UUID
    data_mode: DataMode
    created: bool


def _to_columns(payload: RecordIn) -> tuple[type[DataRecord], Domain, dict[str, Any]]:
    """Translate a contract payload into its table, domain and column values."""
    body = payload.model_dump(exclude=ENVELOPE_FIELDS)
    as_json = payload.model_dump(mode="json", exclude=ENVELOPE_FIELDS)
    match payload:
        case EnvironmentReadingIn():
            return EnvironmentReading, Domain.ENVIRONMENT, body
        case AirflowReadingIn():
            body["samples"] = as_json["samples"]
            return AirflowReading, Domain.AIRFLOW, body
        case RiskPredictionIn():
            model = body.pop("model")
            body |= {
                "model_name": model["name"],
                "model_version": model["version"],
                "top_factors": as_json["top_factors"],
            }
            return RiskPrediction, Domain.RISK, body
        case TechniqueResultIn():
            distance = body.pop("distance") or {"value": None, "unit": None}
            score = body.pop("score") or {"value": None, "max": None}
            body |= {
                "distance": distance["value"],
                "distance_unit": distance["unit"],
                "score": score["value"],
                "score_max": score["max"],
                **{key: as_json[key] for key in ("frame", "detections", "landmarks", "issues")},
            }
            return TechniqueResult, Domain.TECHNIQUE, body


@dataclass
class _Batch:
    """Lookups shared by the records of one call. Valid while the session lock is held."""

    received_at: datetime
    sessions: dict[str, MonitoringSession] = field(default_factory=dict)
    sources: dict[str, DataSource] = field(default_factory=dict)
    modes: dict[tuple[UUID, Domain], frozenset[DataMode]] = field(default_factory=dict)


class IngestionService:
    """Validates context, assigns provenance and stores records. The caller commits."""

    def __init__(self, db: AsyncSession, clock: Clock = utc_now) -> None:
        self._db = db
        self._clock = clock
        self._sessions = SessionRepository(db)
        self._sources = SourceRepository(db)
        self._records = RecordRepository(db)

    async def ingest(self, payload: RecordIn) -> IngestResult:
        return (await self.ingest_all([payload]))[0]

    async def ingest_all(self, payloads: Iterable[RecordIn]) -> list[IngestResult]:
        batch = _Batch(received_at=self._clock())
        return [await self._ingest_one(payload, batch) for payload in payloads]

    async def _ingest_one(self, payload: RecordIn, batch: _Batch) -> IngestResult:
        try:
            return await self._store(payload, batch)
        except AppError as exc:
            # The key of the record, but none of its values (BR-10).
            logger.warning(
                "refused %s: %s session=%r source=%r measured_at=%s",
                type(payload).__name__,
                exc.code,
                payload.session_id,
                payload.source.source_id,
                payload.measured_at.isoformat(),
            )
            raise

    async def _store(self, payload: RecordIn, batch: _Batch) -> IngestResult:
        model, domain, columns = _to_columns(payload)
        columns["source_version"] = payload.source.version
        if payload.measured_at > batch.received_at + MAX_CLOCK_SKEW:
            raise InvalidInputError("measured_at is too far in the future.")

        session = await self._locked_session(payload.session_id, batch)
        source = await self._authorised_source(payload.source.source_id, domain, batch)

        existing = await self._records.find_by_key(
            model,
            session_id=session.id,
            source_id=source.id,
            measured_at=payload.measured_at,
            metric=payload.metric if isinstance(payload, EnvironmentReadingIn) else None,
        )
        if existing is not None:
            if any(getattr(existing, name) != value for name, value in columns.items()):
                raise ConflictError(
                    "A different record already exists for this source and measurement time."
                )
            return IngestResult(existing.id, existing.data_mode, created=False)

        await self._refuse_mixed_modes(model, domain, session, source, batch)
        record = model(
            session_id=session.id,
            data_source_id=source.id,
            data_mode=source.data_mode,
            validation_status=ValidationStatus.UNVALIDATED,
            measured_at=payload.measured_at,
            received_at=batch.received_at,
            **columns,
        )
        self._db.add(record)
        await self._db.flush()
        return IngestResult(record.id, record.data_mode, created=True)

    async def _locked_session(self, code: str, batch: _Batch) -> MonitoringSession:
        if code not in batch.sessions:
            session = await self._sessions.get_for_update(code)
            if session is None:
                raise NotFoundError("Session", code)
            batch.sessions[code] = session
        return batch.sessions[code]

    async def _authorised_source(self, code: str, domain: Domain, batch: _Batch) -> DataSource:
        if code not in batch.sources:
            source = await self._sources.get(code)
            if source is None:
                raise ForbiddenError(f"Source {code} is not registered.")
            batch.sources[code] = source
        source = batch.sources[code]
        if source.domain is not domain:
            raise ForbiddenError(f"Source {code} may not send {domain} records.")
        return source

    async def _refuse_mixed_modes(
        self,
        model: type[DataRecord],
        domain: Domain,
        session: MonitoringSession,
        source: DataSource,
        batch: _Batch,
    ) -> None:
        key = (session.id, domain)
        if key not in batch.modes:
            batch.modes[key] = await self._records.modes(model, session.id)
        others = batch.modes[key] - {source.data_mode}
        if others:
            raise ConflictError(
                f"Session {session.code} already holds {min(others)} {domain} records. "
                "Start a new session to change the data mode."
            )
        batch.modes[key] = frozenset({source.data_mode})
