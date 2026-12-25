"""One pipeline for demo and real sources (C-06)."""

from datetime import timedelta

import pytest
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import ConflictError, ForbiddenError, InvalidInputError, NotFoundError
from app.models import EnvironmentReading, RiskPrediction, TechniqueResult
from app.schemas.enums import DataMode, Domain, ValidationStatus
from app.schemas.ingest import (
    EnvironmentReadingIn,
    RiskPredictionIn,
    SourceRef,
    TechniqueResultIn,
)
from app.services.ingestion import IngestionService
from tests import factories as make
from tests.conftest import FIXED_NOW


def service(db: AsyncSession) -> IngestionService:
    return IngestionService(db, clock=lambda: FIXED_NOW)


async def reading_for(db: AsyncSession, **changes: object) -> EnvironmentReadingIn:
    session = await make.add_session(db)
    await make.add_source(db, Domain.ENVIRONMENT)
    return EnvironmentReadingIn.model_validate(make.environment(session_id=session.code, **changes))


async def test_server_assigns_provenance(session: AsyncSession) -> None:
    result = await service(session).ingest(await reading_for(session))
    row = await session.get(EnvironmentReading, result.record_id)
    assert row is not None
    assert row.data_mode is DataMode.SIMULATED
    assert row.validation_status is ValidationStatus.UNVALIDATED
    assert row.received_at == FIXED_NOW
    assert row.source_version == "1.0.0"


async def test_verified_real_source_yields_real_records(session: AsyncSession) -> None:
    monitoring = await make.add_session(session)
    await make.add_source(session, Domain.ENVIRONMENT, real=True)
    payload = EnvironmentReadingIn.model_validate(make.environment(session_id=monitoring.code))
    assert (await service(session).ingest(payload)).data_mode is DataMode.REAL


async def test_identical_repeat_is_idempotent(session: AsyncSession) -> None:
    payload = await reading_for(session)
    first = await service(session).ingest(payload)
    second = await service(session).ingest(payload)
    assert (first.created, second.created) == (True, False)
    assert first.record_id == second.record_id
    assert await session.scalar(select(func.count()).select_from(EnvironmentReading)) == 1


@pytest.mark.parametrize(
    "change", [{"value": 99.0}, {"source": SourceRef(source_id="SRC-TEST", version="2.0.0")}]
)
async def test_changed_content_for_the_same_key_conflicts(
    session: AsyncSession, change: dict[str, object]
) -> None:
    payload = await reading_for(session)
    await service(session).ingest(payload)
    with pytest.raises(ConflictError):
        await service(session).ingest(payload.model_copy(update=change))


async def test_nested_payloads_are_idempotent_too(session: AsyncSession) -> None:
    monitoring = await make.add_session(session)
    await make.add_source(session, Domain.TECHNIQUE)
    await make.add_source(session, Domain.RISK, "SRC-RISK")
    technique = TechniqueResultIn.model_validate(make.technique(session_id=monitoring.code))
    risk = RiskPredictionIn.model_validate(
        {
            **make.risk(session_id=monitoring.code),
            "source": {"source_id": "SRC-RISK", "version": "1"},
        }
    )
    for payload, model in ((technique, TechniqueResult), (risk, RiskPrediction)):
        first = await service(session).ingest(payload)
        session.expire_all()
        assert (await service(session).ingest(payload)).record_id == first.record_id
        with pytest.raises(ConflictError):
            await service(session).ingest(payload.model_copy(update={"confidence": 0.11}))
        assert await session.scalar(select(func.count()).select_from(model)) == 1


async def test_one_domain_never_mixes_modes(session: AsyncSession) -> None:
    payload = await reading_for(session)
    await service(session).ingest(payload)
    await make.add_source(session, Domain.ENVIRONMENT, "SRC-REAL", real=True)
    real = payload.model_copy(
        update={"source": payload.source.model_copy(update={"source_id": "SRC-REAL"})}
    )
    with pytest.raises(ConflictError, match="SIMULATED"):
        await service(session).ingest(real)


async def test_source_must_belong_to_the_domain(session: AsyncSession) -> None:
    monitoring = await make.add_session(session)
    await make.add_source(session, Domain.RISK)
    payload = EnvironmentReadingIn.model_validate(make.environment(session_id=monitoring.code))
    with pytest.raises(ForbiddenError):
        await service(session).ingest(payload)


async def test_unregistered_source_is_forbidden(session: AsyncSession) -> None:
    monitoring = await make.add_session(session)
    payload = EnvironmentReadingIn.model_validate(make.environment(session_id=monitoring.code))
    with pytest.raises(ForbiddenError):
        await service(session).ingest(payload)


async def test_unknown_session_is_not_found(session: AsyncSession) -> None:
    payload = EnvironmentReadingIn.model_validate(make.environment(session_id="SES-999999"))
    with pytest.raises(NotFoundError):
        await service(session).ingest(payload)


async def test_a_refused_record_is_logged_without_its_values(
    session: AsyncSession, caplog: pytest.LogCaptureFixture
) -> None:
    payload = await reading_for(session, value=25.4321)
    source = payload.source.model_copy(update={"source_id": "SRC-OTHER"})
    with pytest.raises(ForbiddenError):
        await service(session).ingest(payload.model_copy(update={"source": source}))
    [record] = [record for record in caplog.records if record.name == "app.ingestion"]
    message = record.getMessage()
    for part in ("FORBIDDEN", "EnvironmentReading", payload.session_id, "SRC-OTHER"):
        assert part in message
    assert "25.4321" not in message


async def test_far_future_measurement_is_rejected(session: AsyncSession) -> None:
    payload = await reading_for(session, measured_at=(FIXED_NOW + timedelta(hours=1)).isoformat())
    with pytest.raises(InvalidInputError):
        await service(session).ingest(payload)


async def test_batch_reports_each_record_and_spots_repeats_inside_it(
    session: AsyncSession,
) -> None:
    first = await reading_for(session)
    later = first.model_copy(update={"measured_at": FIXED_NOW - timedelta(seconds=30)})
    results = await service(session).ingest_all([first, later, first])
    assert [item.created for item in results] == [True, True, False]
    assert results[0].record_id == results[2].record_id


async def test_batch_refuses_mixed_modes_inside_it(session: AsyncSession) -> None:
    simulated = await reading_for(session)
    await make.add_source(session, Domain.ENVIRONMENT, "SRC-REAL", real=True)
    real = simulated.model_copy(
        update={"source": simulated.source.model_copy(update={"source_id": "SRC-REAL"})}
    )
    with pytest.raises(ConflictError, match="SIMULATED"):
        await service(session).ingest_all([simulated, real])
