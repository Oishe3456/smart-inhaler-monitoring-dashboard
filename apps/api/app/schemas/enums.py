"""Enumerations owned by docs/DATA_CONTRACTS.md."""

from enum import StrEnum


class DataMode(StrEnum):
    SIMULATED = "SIMULATED"
    REAL = "REAL"


class AggregateMode(StrEnum):
    SIMULATED = "SIMULATED"
    REAL = "REAL"
    MIXED = "MIXED"
    NO_DATA = "NO_DATA"


class ValidationStatus(StrEnum):
    UNVALIDATED = "UNVALIDATED"
    VALIDATED = "VALIDATED"
    SUSPECT = "SUSPECT"


class SourceType(StrEnum):
    DEMO = "DEMO"
    ESP32 = "ESP32"
    ML_MODEL = "ML_MODEL"
    CV = "CV"
    AIRFLOW = "AIRFLOW"


class Domain(StrEnum):
    RISK = "RISK"
    ENVIRONMENT = "ENVIRONMENT"
    AIRFLOW = "AIRFLOW"
    TECHNIQUE = "TECHNIQUE"


class Metric(StrEnum):
    TEMPERATURE = "TEMPERATURE"
    HUMIDITY = "HUMIDITY"
    PM25 = "PM25"
    PM10 = "PM10"
    NO2 = "NO2"
    SO2 = "SO2"
    CO = "CO"
    AQI = "AQI"


class ThresholdMetric(StrEnum):
    """Environment metrics plus the risk score, which shares the thresholds table."""

    TEMPERATURE = "TEMPERATURE"
    HUMIDITY = "HUMIDITY"
    PM25 = "PM25"
    PM10 = "PM10"
    NO2 = "NO2"
    SO2 = "SO2"
    CO = "CO"
    AQI = "AQI"
    RISK_SCORE = "RISK_SCORE"


class MetricStatus(StrEnum):
    OK = "OK"
    OUT_OF_RANGE = "OUT_OF_RANGE"
    NOT_CONFIGURED = "NOT_CONFIGURED"
    NO_DATA = "NO_DATA"


class ThresholdOrigin(StrEnum):
    INITIAL = "INITIAL"
    DEMO_PLACEHOLDER = "DEMO_PLACEHOLDER"
    APPROVED = "APPROVED"


class RiskLevel(StrEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class Prediction(StrEnum):
    LOW_RISK = "LOW_RISK"
    MEDIUM_RISK = "MEDIUM_RISK"
    HIGH_RISK = "HIGH_RISK"


class ExplanationKind(StrEnum):
    ILLUSTRATIVE = "ILLUSTRATIVE"
    SHAP = "SHAP"


class FactorDirection(StrEnum):
    INCREASES = "INCREASES"
    DECREASES = "DECREASES"


class AirflowRating(StrEnum):
    GOOD = "GOOD"
    MODERATE = "MODERATE"
    POOR = "POOR"


class TechniqueOutcome(StrEnum):
    """`TechniqueResult` in the data contract; renamed to avoid clashing with the record."""

    CORRECT = "CORRECT"
    WRONG_MOUTH_POSITION = "WRONG_MOUTH_POSITION"
    WRONG_INHALER_POSITION = "WRONG_INHALER_POSITION"
    UNABLE_TO_DETERMINE = "UNABLE_TO_DETERMINE"


class DetectionLabel(StrEnum):
    FACE = "FACE"
    INHALER = "INHALER"
    HAND = "HAND"


class AlertType(StrEnum):
    RISK = "RISK"
    ENVIRONMENT = "ENVIRONMENT"
    AIRFLOW = "AIRFLOW"
    TECHNIQUE = "TECHNIQUE"


class AlertSource(StrEnum):
    ESP32 = "ESP32"
    ML = "ML"
    CV = "CV"
    AIRFLOW = "AIRFLOW"


class Severity(StrEnum):
    INFO = "INFO"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


class DeliveryStatus(StrEnum):
    PENDING = "PENDING"
    SENT = "SENT"
    FAILED = "FAILED"


class DeviceState(StrEnum):
    ONLINE = "ONLINE"
    OFFLINE = "OFFLINE"
    UNKNOWN = "UNKNOWN"


class BuzzerState(StrEnum):
    ON = "ON"
    OFF = "OFF"
