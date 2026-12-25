"""The four data modules."""

from fastapi import APIRouter

from app.api.dependencies import Monitoring, Period, SessionId
from app.schemas.enums import Metric
from app.schemas.read import AirflowOut, EnvironmentOut, RiskLatest, TechniqueLatest

router = APIRouter(tags=["modules"])


@router.get("/risk/{session_id}")
async def get_risk(service: Monitoring, session_id: SessionId) -> RiskLatest:
    return await service.risk(session_id)


@router.get("/environment/{session_id}")
async def get_environment(
    service: Monitoring, session_id: SessionId, period: Period, metric: Metric | None = None
) -> EnvironmentOut:
    return await service.environment(session_id, metric=metric, period=period)


@router.get("/airflow/{session_id}")
async def get_airflow(service: Monitoring, session_id: SessionId, period: Period) -> AirflowOut:
    return await service.airflow(session_id, period)


@router.get("/technique/{session_id}")
async def get_technique(service: Monitoring, session_id: SessionId) -> TechniqueLatest:
    return await service.technique(session_id)
