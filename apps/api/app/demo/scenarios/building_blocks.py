"""Reusable synthetic inputs. None of these values was measured, predicted or detected."""

from app.schemas.enums import (
    AirflowRating,
    DetectionLabel,
    ExplanationKind,
    Metric,
    Prediction,
    RiskLevel,
    TechniqueOutcome,
)
from app.schemas.records import (
    AirflowBody,
    Box,
    Detection,
    FlowSample,
    Frame,
    Landmark,
    ModelInfo,
    RiskBody,
    RiskFactor,
    Score,
    TechniqueBody,
    TechniqueIssue,
)

NORMAL_ENVIRONMENT: dict[Metric, tuple[float, ...]] = {
    Metric.TEMPERATURE: (22.4, 22.4, 22.5, 22.6, 22.6, 22.7, 22.8, 22.8, 22.9, 22.9, 23.0, 23.0),
    Metric.HUMIDITY: (45.0, 45.2, 45.1, 45.4, 45.8, 46.0, 46.1, 45.9, 46.2, 46.4, 46.3, 46.5),
    Metric.PM25: (11.8, 12.1, 12.0, 12.6, 13.1, 12.9, 12.4, 12.2, 12.7, 13.0, 12.8, 12.5),
    Metric.PM10: (21.0, 21.6, 22.3, 22.0, 21.8, 22.6, 23.1, 22.9, 22.4, 22.0, 21.7, 22.2),
    Metric.NO2: (0.31, 0.32, 0.31, 0.33, 0.34, 0.34, 0.33, 0.32, 0.33, 0.34, 0.33, 0.32),
    Metric.SO2: (0.11, 0.11, 0.12, 0.12, 0.11, 0.12, 0.13, 0.12, 0.12, 0.11, 0.12, 0.12),
    Metric.CO: (0.52, 0.53, 0.52, 0.54, 0.55, 0.55, 0.54, 0.53, 0.54, 0.55, 0.54, 0.54),
    Metric.AQI: (41.0, 41.0, 42.0, 42.0, 43.0, 43.0, 42.0, 42.0, 43.0, 44.0, 43.0, 43.0),
}

DEMO_MODEL = ModelInfo(name="XGBoost (demo)", version="demo-1")


def _risk(level: RiskLevel, score: float, confidence: float) -> RiskBody:
    return RiskBody(
        risk_level=level,
        prediction=Prediction(f"{level}_RISK"),
        risk_score=score,
        confidence=confidence,
        model=DEMO_MODEL,
        explanation_kind=ExplanationKind.ILLUSTRATIVE,
        top_factors=[
            RiskFactor(feature="PM2.5", impact="HIGH"),
            RiskFactor(feature="Smoking History", impact="MEDIUM"),
            RiskFactor(feature="Humidity", impact="LOW"),
        ],
    )


LOW_RISK = _risk(RiskLevel.LOW, 0.18, 0.88)
HIGH_RISK = _risk(RiskLevel.HIGH, 0.78, 0.82)


def _airflow(
    flow: tuple[float, ...], *, peak: float, volume: float, rating: AirflowRating
) -> AirflowBody:
    step = 0.5
    return AirflowBody(
        peak_flow_l_s=peak,
        duration_s=step * (len(flow) - 1),
        inhaled_volume_l=volume,
        samples=[FlowSample(t_s=i * step, flow_l_s=value) for i, value in enumerate(flow)],
        rating=rating,
        classification_method="DEMO_ASSIGNED",
        classification_version="demo-1",
    )


GOOD_AIRFLOW = _airflow(
    (0.0, 0.7, 1.0, 0.9, 0.7, 0.4, 0.0), peak=1.0, volume=1.85, rating=AirflowRating.GOOD
)
POOR_AIRFLOW = _airflow(
    (0.0, 0.2, 0.3, 0.3, 0.2, 0.1, 0.0), peak=0.3, volume=0.55, rating=AirflowRating.POOR
)

PLACEHOLDER_FRAME = Frame(url="/api/v1/technique/frames/demo-placeholder", width=1280, height=720)
FACE = Detection(
    label=DetectionLabel.FACE, confidence=0.97, box=Box(x=0.32, y=0.10, width=0.34, height=0.52)
)
MOUTH = Landmark(name="mouth_center", x=0.49, y=0.47, confidence=0.95)

CORRECT_TECHNIQUE = TechniqueBody(
    result=TechniqueOutcome.CORRECT,
    confidence=0.94,
    frame=PLACEHOLDER_FRAME,
    detections=[
        FACE,
        Detection(
            label=DetectionLabel.INHALER,
            confidence=0.91,
            box=Box(x=0.46, y=0.44, width=0.12, height=0.20),
        ),
        Detection(
            label=DetectionLabel.HAND,
            confidence=0.89,
            box=Box(x=0.44, y=0.56, width=0.22, height=0.28),
        ),
    ],
    landmarks=[MOUTH],
    score=Score(value=4, max=5),
)
WRONG_INHALER_TECHNIQUE = TechniqueBody(
    result=TechniqueOutcome.WRONG_INHALER_POSITION,
    confidence=0.92,
    frame=PLACEHOLDER_FRAME,
    detections=[
        FACE,
        Detection(
            label=DetectionLabel.INHALER,
            confidence=0.90,
            box=Box(x=0.60, y=0.50, width=0.12, height=0.20),
        ),
        Detection(
            label=DetectionLabel.HAND,
            confidence=0.88,
            box=Box(x=0.58, y=0.60, width=0.22, height=0.28),
        ),
    ],
    landmarks=[MOUTH],
    score=Score(value=2, max=5),
    issues=[
        TechniqueIssue(
            code="INHALER_TOO_FAR",
            message="Inhaler is too far from the mouth.",
            recommendation="Hold the inhaler closer to your mouth.",
        )
    ],
)
