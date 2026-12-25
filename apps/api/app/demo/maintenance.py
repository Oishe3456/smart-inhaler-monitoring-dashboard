"""Demo database maintenance: `python -m app.demo.maintenance seed|reset`."""

import argparse
import asyncio

from sqlalchemy import delete, exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import Database
from app.demo.scenarios import SCENARIOS
from app.demo.service import ScenarioService
from app.integrations.interfaces import Providers
from app.integrations.registry import build_providers
from app.models import (
    AirflowReading,
    Alert,
    BuzzerEvent,
    EnvironmentReading,
    MonitoringSession,
    NotificationEvent,
    RiskPrediction,
    TechniqueResult,
)
from app.schemas.enums import DataMode

# Children first, because of the foreign keys.
SESSION_TABLES = (
    BuzzerEvent,
    Alert,
    EnvironmentReading,
    AirflowReading,
    RiskPrediction,
    TechniqueResult,
)


async def seed_if_empty(db: AsyncSession, providers: Providers) -> int:
    """Load every scenario once, unless any session already exists.

    All or none: after an interrupted first start, the next one begins again.
    """
    if await db.scalar(select(exists().select_from(MonitoringSession))):
        return 0
    service = ScenarioService(db, providers)
    # Reversed, so that the first scenario ends up as the most recent session.
    for key in reversed(SCENARIOS):
        await service.load(key)
    await db.commit()
    return len(SCENARIOS)


async def reset_demo_data(db: AsyncSession) -> None:
    """Delete SIMULATED rows, then the scenario sessions that are left with no data."""
    await db.execute(
        delete(NotificationEvent).where(NotificationEvent.data_mode == DataMode.SIMULATED)
    )
    for table in SESSION_TABLES:
        await db.execute(delete(table).where(table.data_mode == DataMode.SIMULATED))
    still_used = [
        exists().where(table.session_id == MonitoringSession.id) for table in SESSION_TABLES
    ]
    await db.execute(
        delete(MonitoringSession).where(
            MonitoringSession.scenario_key.is_not(None), *(~used for used in still_used)
        )
    )
    await db.commit()


async def _run(command: str) -> None:
    settings = get_settings()
    if not settings.is_demo:
        raise SystemExit("Demo maintenance needs APP_ENV=demo.")
    database = Database(settings.database_url)
    try:
        async with database.session_factory() as db:
            if command == "reset":
                await reset_demo_data(db)
                print("Simulated sessions removed.")
            created = await seed_if_empty(db, build_providers(settings))
            print(f"Demo sessions created: {created}")
    finally:
        await database.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["seed", "reset"])
    asyncio.run(_run(parser.parse_args().command))
