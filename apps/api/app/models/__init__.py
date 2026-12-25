"""Database entities. Importing this package registers every table on `Base.metadata`."""

from app.models.base import Base
from app.models.core import (
    DataSource,
    DeviceStatus,
    MonitoringSession,
    Patient,
    Threshold,
    alert_code_seq,
    session_code_seq,
)
from app.models.events import Alert, BuzzerEvent, NotificationEvent
from app.models.records import (
    AirflowReading,
    DataRecord,
    EnvironmentReading,
    RiskPrediction,
    TechniqueResult,
)

__all__ = [
    "AirflowReading",
    "Alert",
    "Base",
    "BuzzerEvent",
    "DataRecord",
    "DataSource",
    "DeviceStatus",
    "EnvironmentReading",
    "MonitoringSession",
    "NotificationEvent",
    "Patient",
    "RiskPrediction",
    "TechniqueResult",
    "Threshold",
    "alert_code_seq",
    "session_code_seq",
]
