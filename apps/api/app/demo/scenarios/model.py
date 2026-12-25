"""Shape of a demo scenario. All content is synthetic."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import timedelta

from app.schemas.enums import DeliveryStatus, DeviceState, Metric
from app.schemas.records import AirflowBody, RiskBody, TechniqueBody

READING_INTERVAL = timedelta(seconds=30)
READINGS_PER_METRIC = 12
READING_SPAN = READING_INTERVAL * (READINGS_PER_METRIC - 1)


@dataclass(frozen=True)
class DemoDevice:
    source_id: str
    state: DeviceState


ONLINE_DEVICE = DemoDevice("SRC-DEMO-ENV", DeviceState.ONLINE)
# A separate device, so that viewing the offline scenario never changes other sessions.
OFFLINE_DEVICE = DemoDevice("SRC-DEMO-ENV-OFFLINE", DeviceState.OFFLINE)


@dataclass(frozen=True)
class Scenario:
    key: str
    title: str
    description: str
    patient_code: str
    environment: Mapping[Metric, tuple[float, ...]]
    risk: RiskBody
    airflow: AirflowBody
    technique: TechniqueBody
    device: DemoDevice = field(default=ONLINE_DEVICE)
    # Silence between the last environment reading and "now".
    environment_gap: timedelta = timedelta(0)
    notification_outcome: DeliveryStatus = DeliveryStatus.SENT

    @property
    def duration(self) -> timedelta:
        return READING_SPAN + self.environment_gap
