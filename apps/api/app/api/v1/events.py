"""Alert, notification and buzzer history, device connectivity and limits."""

from fastapi import APIRouter

from app.api.dependencies import (
    Directory,
    Monitoring,
    PagingParams,
    Period,
    SessionFilter,
    SessionId,
)
from app.repositories.events import AlertFilter
from app.schemas.enums import AlertSource, AlertType, DeliveryStatus, Severity
from app.schemas.read import (
    AlertOut,
    BuzzerOut,
    DeviceList,
    NotificationOut,
    Page,
    ThresholdOut,
)

router = APIRouter(tags=["events"])


@router.get("/alerts")
async def list_alerts(
    service: Directory,
    paging: PagingParams,
    period: Period,
    session_id: SessionFilter = None,
    type: AlertType | None = None,
    severity: Severity | None = None,
    source: AlertSource | None = None,
) -> Page[AlertOut]:
    criteria = AlertFilter(session_id, type, severity, source, period.start, period.end)
    return await service.alerts(criteria, paging)


@router.get("/notifications")
async def list_notifications(
    service: Directory,
    paging: PagingParams,
    session_id: SessionFilter = None,
    delivery_status: DeliveryStatus | None = None,
) -> Page[NotificationOut]:
    return await service.notifications(session_id, delivery_status, paging)


@router.get("/buzzer/{session_id}")
async def get_buzzer(service: Monitoring, session_id: SessionId) -> BuzzerOut:
    return await service.buzzer(session_id)


@router.get("/devices/status")
async def list_devices(service: Directory) -> DeviceList:
    return await service.devices()


@router.get("/config/thresholds")
async def list_thresholds(service: Directory) -> list[ThresholdOut]:
    return await service.thresholds()
