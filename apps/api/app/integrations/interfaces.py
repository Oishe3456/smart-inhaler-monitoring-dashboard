"""Provider interfaces. Services depend on these, never on an implementation.

Inbound providers return contract payloads for the ingestion service. Outbound providers carry
out a command and report what really happened.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from app.schemas.enums import BuzzerState, DataMode, DeliveryStatus
from app.schemas.ingest import (
    AirflowReadingIn,
    EnvironmentReadingIn,
    RiskPredictionIn,
    TechniqueResultIn,
)


@dataclass(frozen=True)
class SessionContext:
    session_id: str
    started_at: datetime
    # Only demo providers read this. It is None for sessions not created by a scenario.
    scenario_key: str | None = None


class RiskProvider(Protocol):
    async def fetch_predictions(self, session: SessionContext) -> Sequence[RiskPredictionIn]: ...


class EnvironmentProvider(Protocol):
    async def fetch_readings(self, session: SessionContext) -> Sequence[EnvironmentReadingIn]: ...


class AirflowProvider(Protocol):
    async def fetch_readings(self, session: SessionContext) -> Sequence[AirflowReadingIn]: ...


class TechniqueProvider(Protocol):
    async def fetch_results(self, session: SessionContext) -> Sequence[TechniqueResultIn]: ...


@dataclass(frozen=True)
class CommandResult:
    accepted: bool
    state: BuzzerState
    data_mode: DataMode
    error: str | None = None


class BuzzerProvider(Protocol):
    async def set_state(
        self, session: SessionContext, *, on: bool, reason: str
    ) -> CommandResult: ...


@dataclass(frozen=True)
class NotificationRequest:
    session: SessionContext
    alert_id: str
    message: str


@dataclass(frozen=True)
class DeliveryResult:
    status: DeliveryStatus
    data_mode: DataMode
    channel: str
    error: str | None = None


class NotificationProvider(Protocol):
    async def send(self, request: NotificationRequest) -> DeliveryResult: ...


@dataclass(frozen=True)
class InboundProviders:
    risk: RiskProvider
    environment: EnvironmentProvider
    airflow: AirflowProvider
    technique: TechniqueProvider


@dataclass(frozen=True)
class OutboundProviders:
    buzzer: BuzzerProvider
    notification: NotificationProvider


@dataclass(frozen=True)
class Providers:
    inbound: InboundProviders
    outbound: OutboundProviders
