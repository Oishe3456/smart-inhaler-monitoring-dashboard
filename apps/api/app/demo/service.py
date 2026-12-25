"""Loads a scenario into a new session through the normal ingestion path."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import NotFoundError
from app.demo.providers import DEMO_SOURCE_IDS, DEMO_SOURCE_VERSION
from app.demo.scenarios import SCENARIOS, SYNTHETIC_PATIENTS, Scenario
from app.integrations.interfaces import Providers, SessionContext
from app.repositories.sessions import PatientRepository, SessionRepository
from app.repositories.sources import SourceRepository
from app.schemas.enums import Domain
from app.schemas.ingest import RecordIn
from app.services.ingestion import Clock, IngestionService, utc_now


class ScenarioService:
    def __init__(self, db: AsyncSession, providers: Providers, clock: Clock = utc_now) -> None:
        self._db = db
        self._inbound = providers.inbound
        self._clock = clock
        self._patients = PatientRepository(db)
        self._sessions = SessionRepository(db)
        self._sources = SourceRepository(db)
        self._ingestion = IngestionService(db, clock)

    async def activate(self, key: str) -> str:
        """Create a session for the scenario, save it and return its code."""
        code = await self.load(key)
        await self._db.commit()
        return code

    async def load(self, key: str) -> str:
        """Like `activate`, but the caller commits."""
        scenario = SCENARIOS.get(key)
        if scenario is None:
            raise NotFoundError("Scenario", key)

        patient = await self._patients.ensure_synthetic(
            scenario.patient_code, SYNTHETIC_PATIENTS[scenario.patient_code]
        )
        session = await self._sessions.add(
            patient=patient,
            started_at=self._clock() - scenario.duration,
            scenario_key=scenario.key,
        )
        context = SessionContext(session.code, session.started_at, scenario.key)
        await self._register_sources(scenario, context)
        await self._ingestion.ingest_all(await self._fetch(context))
        return session.code

    async def _register_sources(self, scenario: Scenario, context: SessionContext) -> None:
        for domain, source_id in DEMO_SOURCE_IDS.items():
            await self._sources.ensure_demo(source_id, domain, DEMO_SOURCE_VERSION)
        device = await self._sources.ensure_demo(
            scenario.device.source_id, Domain.ENVIRONMENT, DEMO_SOURCE_VERSION
        )
        last_reading_at = context.started_at + scenario.duration - scenario.environment_gap
        await self._sources.set_device_state(device, scenario.device.state, last_reading_at)

    async def _fetch(self, context: SessionContext) -> list[RecordIn]:
        return [
            *await self._inbound.environment.fetch_readings(context),
            *await self._inbound.airflow.fetch_readings(context),
            *await self._inbound.technique.fetch_results(context),
            *await self._inbound.risk.fetch_predictions(context),
        ]
