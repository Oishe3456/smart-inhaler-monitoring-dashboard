"""Response models (docs/API_SPECIFICATION.md)."""

from datetime import datetime

from pydantic import BaseModel

from app.schemas.enums import (
    AggregateMode,
    AirflowRating,
    AlertSource,
    AlertType,
    BuzzerState,
    DataMode,
    DeliveryStatus,
    DeviceState,
    ExplanationKind,
    Metric,
    MetricStatus,
    Prediction,
    RiskLevel,
    Severity,
    SourceType,
    TechniqueOutcome,
    ThresholdMetric,
    ThresholdOrigin,
    ValidationStatus,
)
from app.schemas.records import (
    Detection,
    Distance,
    FlowSample,
    Frame,
    Landmark,
    ModelInfo,
    RiskFactor,
    Score,
    TechniqueIssue,
)


class ErrorDetail(BaseModel):
    field: str
    message: str


class ErrorBody(BaseModel):
    code: str
    message: str
    details: list[ErrorDetail]
    request_id: str | None


class ErrorResponse(BaseModel):
    error: ErrorBody


class Page[T](BaseModel):
    items: list[T]
    page: int
    page_size: int
    total: int


class SourceOut(BaseModel):
    source_id: str
    source_type: SourceType
    version: str


class Provenance(BaseModel):
    patient_id: str
    session_id: str
    source: SourceOut
    data_mode: DataMode
    validation_status: ValidationStatus
    measured_at: datetime
    received_at: datetime


class PatientSummary(BaseModel):
    patient_id: str
    display_name: str
    data_mode: DataMode


class PatientDetail(PatientSummary):
    session_count: int


class SessionSummary(BaseModel):
    session_id: str
    patient_id: str
    started_at: datetime
    ended_at: datetime | None
    scenario_key: str | None


class ModuleProvenance(BaseModel):
    data_mode: AggregateMode
    record_count: int
    source: SourceOut | None
    validation_status: ValidationStatus | None
    last_measured_at: datetime | None


class SessionModules(BaseModel):
    risk: ModuleProvenance
    environment: ModuleProvenance
    airflow: ModuleProvenance
    technique: ModuleProvenance


class SessionDetail(SessionSummary):
    data_mode: AggregateMode
    modules: SessionModules


class ModuleModes(BaseModel):
    risk: AggregateMode
    environment: AggregateMode
    airflow: AggregateMode
    technique: AggregateMode


class Overview(BaseModel):
    patient_id: str
    session_id: str
    data_mode: AggregateMode
    module_modes: ModuleModes
    last_synced_at: datetime
    risk_level: RiskLevel | None
    # Null means that no reading could be compared with a limit.
    environment_out_of_range: list[Metric] | None
    airflow_rating: AirflowRating | None
    technique_result: TechniqueOutcome | None
    # Null means "not evaluated": the alert rules arrive in M5 and M8.
    active_alerts: int | None
    buzzer_on: bool | None


class RiskPredictionOut(Provenance):
    risk_level: RiskLevel
    prediction: Prediction
    risk_score: float | None
    confidence: float
    model: ModelInfo
    explanation_kind: ExplanationKind
    top_factors: list[RiskFactor]


class RiskLatest(BaseModel):
    latest: RiskPredictionOut | None


class ThresholdRange(BaseModel):
    min: float | None
    max: float | None
    origin: ThresholdOrigin


class ThresholdOut(BaseModel):
    metric: ThresholdMetric
    min: float | None
    max: float | None
    unit: str
    origin: ThresholdOrigin
    version: int


class TrendPoint(BaseModel):
    t: datetime
    value: float


class MetricOut(BaseModel):
    metric: Metric
    unit: str
    current: float | None
    status: MetricStatus
    consecutive_abnormal: int | None
    last_reading_at: datetime | None
    threshold: ThresholdRange | None
    trend: list[TrendPoint]


class EnvironmentOut(BaseModel):
    session_id: str
    data_mode: AggregateMode
    metrics: list[MetricOut]


class AirflowReadingOut(Provenance):
    peak_flow_l_s: float
    duration_s: float
    inhaled_volume_l: float
    samples: list[FlowSample]
    rating: AirflowRating | None
    classification_method: str | None
    classification_version: str | None


class AirflowOut(BaseModel):
    latest: AirflowReadingOut | None
    history: list[AirflowReadingOut]


class TechniqueResultOut(Provenance):
    result: TechniqueOutcome
    confidence: float | None
    frame: Frame | None
    detections: list[Detection]
    landmarks: list[Landmark]
    distance: Distance | None
    angle_deg: float | None
    posture: str | None
    score: Score | None
    issues: list[TechniqueIssue]


class TechniqueLatest(BaseModel):
    latest: TechniqueResultOut | None


class AlertNotification(BaseModel):
    delivery_status: DeliveryStatus
    data_mode: DataMode
    channel: str
    attempted_at: datetime | None


class AlertOut(BaseModel):
    alert_id: str
    patient_id: str
    session_id: str
    type: AlertType
    message: str
    source: AlertSource
    severity: Severity
    data_mode: DataMode
    rule_id: str
    triggered_at: datetime
    resolved_at: datetime | None
    buzzer_triggered: bool
    notification: AlertNotification | None


class NotificationOut(AlertNotification):
    alert_id: str
    session_id: str
    error: str | None


class BuzzerEventOut(BaseModel):
    state: BuzzerState
    reason: str
    sensor: str | None
    occurred_at: datetime
    data_mode: DataMode


class BuzzerOut(BaseModel):
    """`state` is null when no command has ever been recorded for the session."""

    state: BuzzerState | None
    reason: str | None
    sensor: str | None
    triggered_at: datetime | None
    data_mode: AggregateMode
    history: list[BuzzerEventOut]


class DeviceOut(BaseModel):
    source_id: str
    source_type: SourceType
    state: DeviceState
    last_seen_at: datetime | None
    data_mode: DataMode


class DeviceList(BaseModel):
    items: list[DeviceOut]


class ScenarioOut(BaseModel):
    key: str
    title: str
    description: str


class ScenarioActivated(BaseModel):
    session_id: str
    patient_id: str
