"""Simulated outbound providers. No device sounds and nobody receives a message."""

from app.demo.scenarios import SCENARIOS
from app.integrations.interfaces import (
    CommandResult,
    DeliveryResult,
    NotificationRequest,
    SessionContext,
)
from app.schemas.enums import BuzzerState, DataMode, DeliveryStatus

DEMO_CHANNEL = "DEMO"


class DemoBuzzerProvider:
    async def set_state(self, session: SessionContext, *, on: bool, reason: str) -> CommandResult:
        state = BuzzerState.ON if on else BuzzerState.OFF
        return CommandResult(accepted=True, state=state, data_mode=DataMode.SIMULATED)


class DemoNotificationProvider:
    """`SENT` with mode `SIMULATED` is displayed as "Simulated", never as "Sent" (BR-62)."""

    async def send(self, request: NotificationRequest) -> DeliveryResult:
        key = request.session.scenario_key
        scenario = SCENARIOS.get(key) if key else None
        status = scenario.notification_outcome if scenario else DeliveryStatus.SENT
        failed = status is DeliveryStatus.FAILED
        return DeliveryResult(
            status=status,
            data_mode=DataMode.SIMULATED,
            channel=DEMO_CHANNEL,
            error="Failure simulated by the demo scenario." if failed else None,
        )
