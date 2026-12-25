"""Read side for one session: its modules, their latest records and the overview."""

from collections.abc import Iterable

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import NotFoundError
from app.models import (
    AirflowReading,
    DataRecord,
    EnvironmentReading,
    MonitoringSession,
    RiskPrediction,
    TechniqueResult,
    Threshold,
)
from app.repositories.events import EventRepository
from app.repositories.records import RecordRepository, RecordSummary, TimeRange
from app.repositories.sessions import SessionRepository
from app.repositories.sources import ThresholdRepository
from app.schemas.enums import AggregateMode, Metric, MetricStatus
from app.schemas.read import (
    AirflowOut,
    BuzzerOut,
    EnvironmentOut,
    MetricOut,
    ModuleModes,
    ModuleProvenance,
    Overview,
    RiskLatest,
    SessionDetail,
    SessionModules,
    TechniqueLatest,
    ThresholdRange,
    TrendPoint,
)
from app.schemas.records import METRIC_UNITS
from app.services import presenters
from app.services.data_mode import aggregate_mode, combine_modes
from app.services.ingestion import Clock, utc_now
from app.services.limits import metric_status, select_limit, trailing_out_of_range


def _module(summary: RecordSummary[DataRecord]) -> ModuleProvenance:
    latest = summary.latest
    return ModuleProvenance(
        data_mode=aggregate_mode(summary.modes),
        record_count=summary.count,
        source=presenters.source(latest) if latest else None,
        validation_status=latest.validation_status if latest else None,
        last_measured_at=latest.measured_at if latest else None,
    )


def _metric(
    metric: Metric,
    readings: list[EnvironmentReading],
    limits: list[Threshold],
    period: TimeRange,
) -> MetricOut:
    """`readings` holds the whole session, oldest first. The period narrows only the trend."""
    latest = readings[-1] if readings else None
    limit = select_limit(limits, metric, latest.data_mode) if latest else None
    return MetricOut(
        metric=metric,
        unit=latest.unit if latest else METRIC_UNITS[metric],
        current=latest.value if latest else None,
        status=metric_status(latest.value if latest else None, limit),
        consecutive_abnormal=trailing_out_of_range([r.value for r in readings], limit)
        if limit
        else None,
        last_reading_at=latest.measured_at if latest else None,
        threshold=ThresholdRange(min=limit.min_value, max=limit.max_value, origin=limit.origin)
        if limit
        else None,
        trend=[
            TrendPoint(t=r.measured_at, value=r.value)
            for r in readings
            if (period.start is None or r.measured_at >= period.start)
            and (period.end is None or r.measured_at <= period.end)
        ],
    )


def _out_of_range(metrics: list[MetricOut]) -> list[Metric] | None:
    """None if no reading has a limit. An empty list would claim that all of them are in range."""
    judged = [m for m in metrics if m.status in (MetricStatus.OK, MetricStatus.OUT_OF_RANGE)]
    if not judged:
        return None
    return [m.metric for m in judged if m.status is MetricStatus.OUT_OF_RANGE]


class MonitoringService:
    def __init__(self, db: AsyncSession, clock: Clock = utc_now) -> None:
        self._clock = clock
        self._sessions = SessionRepository(db)
        self._records = RecordRepository(db)
        self._thresholds = ThresholdRepository(db)
        self._events = EventRepository(db)

    async def _session(self, code: str) -> MonitoringSession:
        session = await self._sessions.get(code)
        if session is None:
            raise NotFoundError("Session", code)
        return session

    async def _modules(self, session: MonitoringSession) -> SessionModules:
        return SessionModules(
            risk=_module(await self._records.summary(RiskPrediction, session.id)),
            environment=_module(await self._records.summary(EnvironmentReading, session.id)),
            airflow=_module(await self._records.summary(AirflowReading, session.id)),
            technique=_module(await self._records.summary(TechniqueResult, session.id)),
        )

    async def _metrics(
        self, session: MonitoringSession, wanted: Iterable[Metric], period: TimeRange
    ) -> tuple[AggregateMode, list[MetricOut]]:
        rows = await self._records.history(EnvironmentReading, session.id, TimeRange())
        limits = await self._thresholds.list_active()
        metrics = [
            _metric(metric, [row for row in rows if row.metric is metric], limits, period)
            for metric in wanted
        ]
        return aggregate_mode(row.data_mode for row in rows), metrics

    async def session_detail(self, code: str) -> SessionDetail:
        session = await self._session(code)
        modules = await self._modules(session)
        return SessionDetail(
            **dict(presenters.session_summary(session)),
            data_mode=combine_modes(module.data_mode for _, module in modules),
            modules=modules,
        )

    async def risk(self, code: str) -> RiskLatest:
        session = await self._session(code)
        row = await self._records.latest(RiskPrediction, session.id)
        return RiskLatest(latest=presenters.risk(session, row) if row else None)

    async def technique(self, code: str) -> TechniqueLatest:
        session = await self._session(code)
        row = await self._records.latest(TechniqueResult, session.id)
        return TechniqueLatest(latest=presenters.technique(session, row) if row else None)

    async def airflow(self, code: str, period: TimeRange) -> AirflowOut:
        session = await self._session(code)
        latest = await self._records.latest(AirflowReading, session.id)
        history = await self._records.history(AirflowReading, session.id, period)
        return AirflowOut(
            latest=presenters.airflow(session, latest) if latest else None,
            history=[presenters.airflow(session, row) for row in history],
        )

    async def environment(
        self, code: str, *, metric: Metric | None, period: TimeRange
    ) -> EnvironmentOut:
        session = await self._session(code)
        mode, metrics = await self._metrics(session, [metric] if metric else Metric, period)
        return EnvironmentOut(session_id=session.code, data_mode=mode, metrics=metrics)

    async def buzzer(self, code: str) -> BuzzerOut:
        session = await self._session(code)
        history = await self._events.buzzer_history(session.id)
        current = history[0] if history else None
        return BuzzerOut(
            state=current.state if current else None,
            reason=current.reason if current else None,
            sensor=current.sensor if current else None,
            triggered_at=current.occurred_at if current else None,
            data_mode=aggregate_mode(event.data_mode for event in history),
            history=[presenters.buzzer_event(event) for event in history],
        )

    async def overview(self, code: str) -> Overview:
        session = await self._session(code)
        modules = await self._modules(session)
        _, metrics = await self._metrics(session, Metric, TimeRange())
        risk = await self._records.latest(RiskPrediction, session.id)
        airflow = await self._records.latest(AirflowReading, session.id)
        technique = await self._records.latest(TechniqueResult, session.id)
        return Overview(
            patient_id=session.patient.code,
            session_id=session.code,
            data_mode=combine_modes(module.data_mode for _, module in modules),
            module_modes=ModuleModes(**{name: module.data_mode for name, module in modules}),
            last_synced_at=self._clock(),
            risk_level=risk.risk_level if risk else None,
            environment_out_of_range=_out_of_range(metrics),
            airflow_rating=airflow.rating if airflow else None,
            technique_result=technique.result if technique else None,
            # No rule engine exists before M5/M8, so nothing has been evaluated yet.
            active_alerts=None,
            buzzer_on=None,
        )
