"""Pure functions that compare readings with configured limits. No alerting happens here."""

from collections.abc import Iterable, Sequence

from app.models import Threshold
from app.schemas.enums import DataMode, Metric, MetricStatus, ThresholdOrigin

ORIGIN_PRIORITY = (
    ThresholdOrigin.APPROVED,
    ThresholdOrigin.INITIAL,
    ThresholdOrigin.DEMO_PLACEHOLDER,
)


def select_limit(
    thresholds: Iterable[Threshold], metric: Metric, mode: DataMode
) -> Threshold | None:
    """Pick the strongest limit. Demo placeholders are never applied to real readings."""
    candidates = {t.origin: t for t in thresholds if t.metric.value == metric.value}
    if mode is DataMode.REAL:
        candidates.pop(ThresholdOrigin.DEMO_PLACEHOLDER, None)
    return next((candidates[o] for o in ORIGIN_PRIORITY if o in candidates), None)


def is_out_of_range(value: float, limit: Threshold) -> bool:
    """A value equal to a limit is in range (BR-21)."""
    below = limit.min_value is not None and value < limit.min_value
    above = limit.max_value is not None and value > limit.max_value
    return below or above


def metric_status(value: float | None, limit: Threshold | None) -> MetricStatus:
    if value is None:
        return MetricStatus.NO_DATA
    if limit is None:
        return MetricStatus.NOT_CONFIGURED
    return MetricStatus.OUT_OF_RANGE if is_out_of_range(value, limit) else MetricStatus.OK


def trailing_out_of_range(values: Sequence[float], limit: Threshold) -> int:
    """How many of the most recent readings in a row are out of range (BR-22, BR-23)."""
    count = 0
    for value in reversed(values):
        if not is_out_of_range(value, limit):
            break
        count += 1
    return count
