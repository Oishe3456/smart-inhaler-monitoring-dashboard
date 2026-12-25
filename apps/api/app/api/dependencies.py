"""Shared request parameters and service construction."""

from typing import Annotated, Any

from fastapi import Depends, Path, Query, Request
from pydantic import AwareDatetime
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.errors import InvalidInputError
from app.demo.service import ScenarioService
from app.repositories.records import TimeRange
from app.schemas.read import ErrorResponse
from app.services.directory import DirectoryService, Paging
from app.services.monitoring import MonitoringService

SESSION_PATTERN = r"^SES-\d+$"
PATIENT_PATTERN = r"^PAT-\d+$"

ERRORS: dict[int | str, dict[str, Any]] = {
    status: {"model": ErrorResponse} for status in (404, 422, 500, 503)
}

DbSession = Annotated[AsyncSession, Depends(get_session)]
SessionId = Annotated[str, Path(pattern=SESSION_PATTERN)]
SessionFilter = Annotated[str | None, Query(pattern=SESSION_PATTERN)]


def monitoring_service(db: DbSession) -> MonitoringService:
    return MonitoringService(db)


def directory_service(db: DbSession) -> DirectoryService:
    return DirectoryService(db)


def scenario_service(request: Request, db: DbSession) -> ScenarioService:
    return ScenarioService(db, request.app.state.providers)


def paging(
    page: Annotated[int, Query(ge=1, le=1_000_000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=200)] = 50,
) -> Paging:
    return Paging(page, page_size)


def time_range(
    start: Annotated[AwareDatetime | None, Query(alias="from")] = None,
    end: Annotated[AwareDatetime | None, Query(alias="to")] = None,
) -> TimeRange:
    if start and end and start > end:
        raise InvalidInputError("'from' must not be after 'to'.")
    return TimeRange(start, end)


Monitoring = Annotated[MonitoringService, Depends(monitoring_service)]
Directory = Annotated[DirectoryService, Depends(directory_service)]
Scenarios = Annotated[ScenarioService, Depends(scenario_service)]
PagingParams = Annotated[Paging, Depends(paging)]
Period = Annotated[TimeRange, Depends(time_range)]
