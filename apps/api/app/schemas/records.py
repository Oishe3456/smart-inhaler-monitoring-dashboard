"""Record bodies shared by ingestion and read models (docs/DATA_CONTRACTS.md)."""

import itertools
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.enums import (
    AirflowRating,
    DetectionLabel,
    ExplanationKind,
    FactorDirection,
    Metric,
    Prediction,
    RiskLevel,
    TechniqueOutcome,
)

Fraction = Annotated[float, Field(ge=0, le=1)]
NotNegative = Annotated[float, Field(ge=0)]
ShortText = Annotated[str, Field(min_length=1, max_length=64)]

# Rounding allowance when a box touches the edge of the frame.
FRAME_EDGE_TOLERANCE = 1e-6

METRIC_UNITS: dict[Metric, str] = {
    Metric.TEMPERATURE: "degC",
    Metric.HUMIDITY: "percent",
    Metric.PM25: "ug_m3",
    Metric.PM10: "ug_m3",
    # Gas units are undecided (OQ-05).
    Metric.NO2: "demo_unit",
    Metric.SO2: "demo_unit",
    Metric.CO: "demo_unit",
    Metric.AQI: "index",
}


class Contract(BaseModel):
    """Unknown fields are refused, so a payload cannot smuggle in its own `data_mode` (BR-02)."""

    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class EnvironmentBody(Contract):
    metric: Metric
    value: float
    unit: str

    @model_validator(mode="after")
    def _unit_and_physical_range(self) -> Self:
        expected = METRIC_UNITS[self.metric]
        if self.unit != expected:
            raise ValueError(f"{self.metric} must use unit {expected}")
        # Physically impossible values only. Alert limits are configuration, not validation.
        if self.metric is not Metric.TEMPERATURE and self.value < 0:
            raise ValueError(f"{self.metric} cannot be negative")
        if self.metric is Metric.HUMIDITY and self.value > 100:
            raise ValueError("HUMIDITY cannot exceed 100 percent")
        return self


class ModelInfo(Contract):
    name: Annotated[str, Field(min_length=1, max_length=120)]
    version: ShortText


class RiskFactor(Contract):
    feature: Annotated[str, Field(min_length=1, max_length=120)]
    impact: Literal["LOW", "MEDIUM", "HIGH"]
    direction: FactorDirection | None = None
    shap_value: float | None = None


class RiskBody(Contract):
    risk_level: RiskLevel
    prediction: Prediction
    risk_score: Fraction | None = None
    confidence: Fraction
    model: ModelInfo
    explanation_kind: ExplanationKind
    top_factors: Annotated[list[RiskFactor], Field(max_length=3)]

    @model_validator(mode="after")
    def _consistent(self) -> Self:
        if self.prediction != f"{self.risk_level}_RISK":
            raise ValueError("prediction does not match risk_level")
        if self.explanation_kind is ExplanationKind.ILLUSTRATIVE and any(
            factor.shap_value is not None or factor.direction is not None
            for factor in self.top_factors
        ):
            raise ValueError("illustrative factors cannot carry SHAP values or directions")
        return self


class FlowSample(Contract):
    t_s: NotNegative
    flow_l_s: NotNegative


class AirflowBody(Contract):
    peak_flow_l_s: NotNegative
    duration_s: NotNegative
    inhaled_volume_l: NotNegative
    samples: Annotated[list[FlowSample], Field(max_length=10_000)]
    rating: AirflowRating | None = None
    classification_method: ShortText | None = None
    classification_version: ShortText | None = None

    @model_validator(mode="after")
    def _consistent(self) -> Self:
        times = [sample.t_s for sample in self.samples]
        if any(later <= earlier for earlier, later in itertools.pairwise(times)):
            raise ValueError("samples must have strictly increasing t_s")
        if self.rating is not None and not (
            self.classification_method and self.classification_version
        ):
            raise ValueError("a rating needs its classification method and version")
        return self


class Box(Contract):
    x: Fraction
    y: Fraction
    width: Fraction
    height: Fraction

    @model_validator(mode="after")
    def _inside_frame(self) -> Self:
        limit = 1 + FRAME_EDGE_TOLERANCE
        if self.x + self.width > limit or self.y + self.height > limit:
            raise ValueError("box extends outside the frame")
        return self


class Detection(Contract):
    label: DetectionLabel
    confidence: Fraction | None = None
    box: Box


class Landmark(Contract):
    name: ShortText
    x: Fraction
    y: Fraction
    confidence: Fraction | None = None


class Frame(Contract):
    url: Annotated[str, Field(pattern=r"^/api/v1/technique/frames/[A-Za-z0-9_-]+$")]
    width: Annotated[int, Field(gt=0)]
    height: Annotated[int, Field(gt=0)]


class Distance(Contract):
    value: NotNegative
    unit: Annotated[str, Field(min_length=1, max_length=16)]


class Score(Contract):
    value: NotNegative
    max: Annotated[float, Field(gt=0)]

    @model_validator(mode="after")
    def _within_scale(self) -> Self:
        if self.value > self.max:
            raise ValueError("score exceeds its own maximum")
        return self


class TechniqueIssue(Contract):
    code: ShortText
    message: Annotated[str, Field(min_length=1, max_length=300)]
    recommendation: Annotated[str, Field(max_length=300)] | None = None


class TechniqueBody(Contract):
    result: TechniqueOutcome
    confidence: Fraction | None = None
    frame: Frame | None = None
    detections: Annotated[list[Detection], Field(max_length=50)] = []
    landmarks: Annotated[list[Landmark], Field(max_length=200)] = []
    distance: Distance | None = None
    angle_deg: float | None = None
    posture: ShortText | None = None
    score: Score | None = None
    issues: Annotated[list[TechniqueIssue], Field(max_length=20)] = []
