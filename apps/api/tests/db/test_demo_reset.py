"""Resetting the demo removes simulated sessions and nothing else."""

import pytest
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.demo.maintenance import reset_demo_data, seed_if_empty
from app.demo.service import ScenarioService
from app.integrations.interfaces import SessionContext
from app.integrations.registry import build_providers
from app.models import EnvironmentReading, MonitoringSession
from app.schemas.enums import Domain
from app.schemas.ingest import EnvironmentReadingIn, RecordIn
from app.services.ingestion import IngestionService
from tests import factories as make
from tests.conftest import FIXED_NOW


async def count(db: AsyncSession, model: type) -> int:
    return await db.scalar(select(func.count()).select_from(model)) or 0


async def test_seed_runs_once(session: AsyncSession, settings: Settings) -> None:
    providers = build_providers(settings)
    assert await seed_if_empty(session, providers) == 8
    assert await seed_if_empty(session, providers) == 0
    assert await count(session, MonitoringSession) == 8


async def test_an_interrupted_seed_leaves_nothing_behind(
    session: AsyncSession, settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Otherwise the next start finds sessions and never loads the missing scenarios."""
    fetch = ScenarioService._fetch

    async def interrupted(self: ScenarioService, context: SessionContext) -> list[RecordIn]:
        if context.scenario_key == "normal":  # the last one to be loaded
            raise KeyboardInterrupt
        return await fetch(self, context)

    with monkeypatch.context() as patch:
        patch.setattr(ScenarioService, "_fetch", interrupted)
        with pytest.raises(KeyboardInterrupt):
            await seed_if_empty(session, build_providers(settings))
    await session.rollback()

    assert await count(session, MonitoringSession) == 0
    assert await seed_if_empty(session, build_providers(settings)) == 8


async def test_reset_keeps_real_records(session: AsyncSession, settings: Settings) -> None:
    monitoring = await make.add_session(session)
    await make.add_source(session, Domain.ENVIRONMENT, real=True)
    payload = EnvironmentReadingIn.model_validate(make.environment(session_id=monitoring.code))
    await IngestionService(session, clock=lambda: FIXED_NOW).ingest(payload)
    await seed_if_empty(session, build_providers(settings))  # not empty: does nothing
    await ScenarioService(session, build_providers(settings)).activate("normal")

    await reset_demo_data(session)

    remaining = list(await session.scalars(select(MonitoringSession.code)))
    assert remaining == [monitoring.code]
    assert await count(session, EnvironmentReading) == 1
