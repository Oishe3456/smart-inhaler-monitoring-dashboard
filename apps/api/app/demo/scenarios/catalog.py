"""The eight documented scenarios (docs/DEMO_DATA_STRATEGY.md).

Descriptions state the input only. Alerts, buzzer and notification results depend on the rule
engine, which arrives in M5 and M8.
"""

from datetime import timedelta

from app.demo.scenarios import building_blocks as blocks
from app.demo.scenarios.model import OFFLINE_DEVICE, Scenario
from app.schemas.enums import DeliveryStatus, Metric

SYNTHETIC_PATIENTS = {
    "PAT-001": "Synthetic patient 1",
    "PAT-002": "Synthetic patient 2",
    "PAT-003": "Synthetic patient 3",
}

_ALL = (
    Scenario(
        key="normal",
        title="All values normal",
        description="Low risk, normal environment, good airflow, correct technique.",
        patient_code="PAT-001",
        environment=blocks.NORMAL_ENVIRONMENT,
        risk=blocks.LOW_RISK,
        airflow=blocks.GOOD_AIRFLOW,
        technique=blocks.CORRECT_TECHNIQUE,
    ),
    Scenario(
        key="high_risk",
        title="High risk score",
        description="Risk score 0.78 against a demo limit of 0.70.",
        patient_code="PAT-002",
        environment=blocks.NORMAL_ENVIRONMENT,
        risk=blocks.HIGH_RISK,
        airflow=blocks.GOOD_AIRFLOW,
        technique=blocks.CORRECT_TECHNIQUE,
    ),
    Scenario(
        key="env_breach",
        title="PM2.5 above limit",
        description="Three readings in a row above a demo limit of 35 µg/m³.",
        patient_code="PAT-001",
        environment={**blocks.NORMAL_ENVIRONMENT, Metric.PM25: (20.0, 48.0, 52.0, 55.0)},
        risk=blocks.LOW_RISK,
        airflow=blocks.GOOD_AIRFLOW,
        technique=blocks.CORRECT_TECHNIQUE,
    ),
    Scenario(
        key="poor_airflow",
        title="Poor airflow",
        description="Low flow curve and wrong inhaler position.",
        patient_code="PAT-003",
        environment=blocks.NORMAL_ENVIRONMENT,
        risk=blocks.LOW_RISK,
        airflow=blocks.POOR_AIRFLOW,
        technique=blocks.WRONG_INHALER_TECHNIQUE,
    ),
    Scenario(
        key="wrong_technique",
        title="Wrong inhaler position",
        description="Inhaler held too far from the mouth, with one recommendation.",
        patient_code="PAT-003",
        environment=blocks.NORMAL_ENVIRONMENT,
        risk=blocks.LOW_RISK,
        airflow=blocks.GOOD_AIRFLOW,
        technique=blocks.WRONG_INHALER_TECHNIQUE,
    ),
    Scenario(
        key="cv_airflow_disagreement",
        title="Camera and airflow disagree",
        description="Technique looks correct while airflow is rated poor.",
        patient_code="PAT-002",
        environment=blocks.NORMAL_ENVIRONMENT,
        risk=blocks.LOW_RISK,
        airflow=blocks.POOR_AIRFLOW,
        technique=blocks.CORRECT_TECHNIQUE,
    ),
    Scenario(
        key="device_offline",
        title="Environment device offline",
        description="The environment device stopped sending ten minutes ago.",
        patient_code="PAT-001",
        environment=blocks.NORMAL_ENVIRONMENT,
        risk=blocks.LOW_RISK,
        airflow=blocks.GOOD_AIRFLOW,
        technique=blocks.CORRECT_TECHNIQUE,
        device=OFFLINE_DEVICE,
        environment_gap=timedelta(minutes=10),
    ),
    Scenario(
        key="notification_failure",
        title="Notification failure",
        description="High risk score with a demo notifier that is set to fail.",
        patient_code="PAT-002",
        environment=blocks.NORMAL_ENVIRONMENT,
        risk=blocks.HIGH_RISK,
        airflow=blocks.GOOD_AIRFLOW,
        technique=blocks.CORRECT_TECHNIQUE,
        notification_outcome=DeliveryStatus.FAILED,
    ),
)

SCENARIOS: dict[str, Scenario] = {scenario.key: scenario for scenario in _ALL}
