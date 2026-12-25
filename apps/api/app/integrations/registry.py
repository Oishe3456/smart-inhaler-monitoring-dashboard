"""Chooses the provider for each domain from configuration.

To connect a real source, implement the matching interface and return it here when its setting is
`real`. There is deliberately no fallback from real to demo.
"""

from app.core.config import Settings
from app.demo.providers import (
    DemoAirflowProvider,
    DemoBuzzerProvider,
    DemoEnvironmentProvider,
    DemoNotificationProvider,
    DemoRiskProvider,
    DemoTechniqueProvider,
)
from app.integrations.interfaces import InboundProviders, OutboundProviders, Providers

DOMAINS = ("risk", "environment", "airflow", "technique", "buzzer", "notification")


class ProviderConfigurationError(RuntimeError):
    """Raised at startup so that a wrong setting is never discovered later."""


def build_providers(settings: Settings) -> Providers:
    for domain in DOMAINS:
        if getattr(settings, f"provider_{domain}") == "real":
            raise ProviderConfigurationError(
                f"PROVIDER_{domain.upper()}=real, but no real {domain} adapter exists yet. "
                "Set it to demo."
            )
    return Providers(
        inbound=InboundProviders(
            risk=DemoRiskProvider(),
            environment=DemoEnvironmentProvider(),
            airflow=DemoAirflowProvider(),
            technique=DemoTechniqueProvider(),
        ),
        outbound=OutboundProviders(
            buzzer=DemoBuzzerProvider(), notification=DemoNotificationProvider()
        ),
    )
