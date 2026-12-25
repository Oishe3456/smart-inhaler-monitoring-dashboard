"""Conversion from database rows to response models."""

from app.models import (
    AirflowReading,
    Alert,
    BuzzerEvent,
    DataRecord,
    MonitoringSession,
    NotificationEvent,
    RiskPrediction,
    TechniqueResult,
    Threshold,
)
from app.schemas.read import (
    AirflowReadingOut,
    AlertNotification,
    AlertOut,
    BuzzerEventOut,
    NotificationOut,
    Provenance,
    RiskPredictionOut,
    SessionSummary,
    SourceOut,
    TechniqueResultOut,
    ThresholdOut,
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


def session_summary(session: MonitoringSession) -> SessionSummary:
    return SessionSummary(
        session_id=session.code,
        patient_id=session.patient.code,
        started_at=session.started_at,
        ended_at=session.ended_at,
        scenario_key=session.scenario_key,
    )


def source(record: DataRecord) -> SourceOut:
    return SourceOut(
        source_id=record.source.code,
        source_type=record.source.type,
        version=record.source_version,
    )


def _provenance(session: MonitoringSession, record: DataRecord) -> Provenance:
    return Provenance(
        patient_id=session.patient.code,
        session_id=session.code,
        source=source(record),
        data_mode=record.data_mode,
        validation_status=record.validation_status,
        measured_at=record.measured_at,
        received_at=record.received_at,
    )


def risk(session: MonitoringSession, row: RiskPrediction) -> RiskPredictionOut:
    return RiskPredictionOut(
        **dict(_provenance(session, row)),
        risk_level=row.risk_level,
        prediction=row.prediction,
        risk_score=row.risk_score,
        confidence=row.confidence,
        model=ModelInfo(name=row.model_name, version=row.model_version),
        explanation_kind=row.explanation_kind,
        top_factors=[RiskFactor.model_validate(item) for item in row.top_factors],
    )


def airflow(session: MonitoringSession, row: AirflowReading) -> AirflowReadingOut:
    return AirflowReadingOut(
        **dict(_provenance(session, row)),
        peak_flow_l_s=row.peak_flow_l_s,
        duration_s=row.duration_s,
        inhaled_volume_l=row.inhaled_volume_l,
        samples=[FlowSample.model_validate(item) for item in row.samples],
        rating=row.rating,
        classification_method=row.classification_method,
        classification_version=row.classification_version,
    )


def technique(session: MonitoringSession, row: TechniqueResult) -> TechniqueResultOut:
    has_distance = row.distance is not None and row.distance_unit is not None
    has_score = row.score is not None and row.score_max is not None
    return TechniqueResultOut(
        **dict(_provenance(session, row)),
        result=row.result,
        confidence=row.confidence,
        frame=Frame.model_validate(row.frame) if row.frame else None,
        detections=[Detection.model_validate(item) for item in row.detections],
        landmarks=[Landmark.model_validate(item) for item in row.landmarks],
        distance=Distance.model_validate({"value": row.distance, "unit": row.distance_unit})
        if has_distance
        else None,
        angle_deg=row.angle_deg,
        posture=row.posture,
        score=Score.model_validate({"value": row.score, "max": row.score_max})
        if has_score
        else None,
        issues=[TechniqueIssue.model_validate(item) for item in row.issues],
    )


def threshold(row: Threshold) -> ThresholdOut:
    return ThresholdOut(
        metric=row.metric,
        min=row.min_value,
        max=row.max_value,
        unit=row.unit,
        origin=row.origin,
        version=row.version,
    )


def _delivery(event: NotificationEvent) -> AlertNotification:
    return AlertNotification(
        delivery_status=event.delivery_status,
        data_mode=event.data_mode,
        channel=event.channel,
        attempted_at=event.attempted_at,
    )


def alert(row: Alert) -> AlertOut:
    return AlertOut(
        alert_id=row.code,
        patient_id=row.session.patient.code,
        session_id=row.session.code,
        type=row.type,
        message=row.message,
        source=row.source,
        severity=row.severity,
        data_mode=row.data_mode,
        rule_id=row.rule_id,
        triggered_at=row.triggered_at,
        resolved_at=row.resolved_at,
        buzzer_triggered=bool(row.buzzer_events),
        notification=_delivery(row.notifications[-1]) if row.notifications else None,
    )


def notification(row: NotificationEvent) -> NotificationOut:
    return NotificationOut(
        **dict(_delivery(row)),
        alert_id=row.alert.code,
        session_id=row.alert.session.code,
        error=row.error,
    )


def buzzer_event(row: BuzzerEvent) -> BuzzerEventOut:
    return BuzzerEventOut(
        state=row.state,
        reason=row.reason,
        sensor=row.sensor,
        occurred_at=row.occurred_at,
        data_mode=row.data_mode,
    )
