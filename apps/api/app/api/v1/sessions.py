"""Patients, sessions and the per-session overview."""

from typing import Annotated

from fastapi import APIRouter, Path, Query

from app.api.dependencies import (
    PATIENT_PATTERN,
    SESSION_PATTERN,
    Directory,
    Monitoring,
    PagingParams,
    SessionId,
)
from app.schemas.read import (
    Overview,
    Page,
    PatientDetail,
    PatientSummary,
    SessionDetail,
    SessionSummary,
)

router = APIRouter(tags=["sessions"])


@router.get("/dashboard/overview")
async def get_overview(
    service: Monitoring, session_id: Annotated[str, Query(pattern=SESSION_PATTERN)]
) -> Overview:
    return await service.overview(session_id)


@router.get("/patients")
async def list_patients(service: Directory, paging: PagingParams) -> Page[PatientSummary]:
    return await service.patients(paging)


@router.get("/patients/{patient_id}")
async def get_patient(
    service: Directory, patient_id: Annotated[str, Path(pattern=PATIENT_PATTERN)]
) -> PatientDetail:
    return await service.patient(patient_id)


@router.get("/sessions")
async def list_sessions(
    service: Directory,
    paging: PagingParams,
    patient_id: Annotated[str | None, Query(pattern=PATIENT_PATTERN)] = None,
) -> Page[SessionSummary]:
    return await service.sessions(patient_id, paging)


@router.get("/sessions/{session_id}")
async def get_session(service: Monitoring, session_id: SessionId) -> SessionDetail:
    return await service.session_detail(session_id)
