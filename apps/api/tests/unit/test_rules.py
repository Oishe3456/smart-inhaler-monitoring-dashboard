import pytest

from app.models import Threshold
from app.schemas.enums import (
    AggregateMode,
    DataMode,
    Metric,
    MetricStatus,
    ThresholdMetric,
    ThresholdOrigin,
)
from app.services.data_mode import aggregate_mode, combine_modes
from app.services.limits import metric_status, select_limit, trailing_out_of_range

S, R = DataMode.SIMULATED, DataMode.REAL


@pytest.mark.parametrize(
    ("modes", "expected"),
    [
        ([], AggregateMode.NO_DATA),
        ([S, S], AggregateMode.SIMULATED),
        ([R], AggregateMode.REAL),
        ([R, R, S], AggregateMode.MIXED),
    ],
)
def test_br04_dashboard_mode(modes: list[DataMode], expected: AggregateMode) -> None:
    assert aggregate_mode(modes) is expected


A = AggregateMode


@pytest.mark.parametrize(
    ("modules", "expected"),
    [
        ([A.NO_DATA, A.NO_DATA], A.NO_DATA),
        ([A.REAL, A.NO_DATA], A.REAL),
        ([A.SIMULATED, A.NO_DATA], A.SIMULATED),
        ([A.REAL, A.SIMULATED], A.MIXED),
        ([A.REAL, A.MIXED], A.MIXED),
    ],
)
def test_br05_one_real_module_never_makes_the_dashboard_real(
    modules: list[AggregateMode], expected: AggregateMode
) -> None:
    assert combine_modes(modules) is expected


def limit(origin: ThresholdOrigin, low: float | None = 15, high: float | None = 30) -> Threshold:
    return Threshold(
        metric=ThresholdMetric.TEMPERATURE, min_value=low, max_value=high, unit="x", origin=origin
    )


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (15.0, MetricStatus.OK),
        (30.0, MetricStatus.OK),
        (14.99, MetricStatus.OUT_OF_RANGE),
        (30.01, MetricStatus.OUT_OF_RANGE),
        (None, MetricStatus.NO_DATA),
    ],
)
def test_br21_limits_are_inclusive(value: float | None, expected: MetricStatus) -> None:
    assert metric_status(value, limit(ThresholdOrigin.INITIAL)) is expected


def test_br21_without_a_limit_the_status_is_not_ok() -> None:
    assert metric_status(1000.0, None) is MetricStatus.NOT_CONFIGURED


def test_one_sided_limit() -> None:
    upper = limit(ThresholdOrigin.INITIAL, low=None, high=35)
    assert metric_status(-5.0, upper) is MetricStatus.OK
    assert metric_status(35.5, upper) is MetricStatus.OUT_OF_RANGE


def test_demo_placeholder_limits_never_apply_to_real_readings() -> None:
    limits = [limit(ThresholdOrigin.DEMO_PLACEHOLDER)]
    assert select_limit(limits, Metric.TEMPERATURE, S) is limits[0]
    assert select_limit(limits, Metric.TEMPERATURE, R) is None


def test_approved_limits_win() -> None:
    approved = limit(ThresholdOrigin.APPROVED)
    limits = [limit(ThresholdOrigin.INITIAL), limit(ThresholdOrigin.DEMO_PLACEHOLDER), approved]
    assert select_limit(limits, Metric.TEMPERATURE, S) is approved
    assert select_limit(limits, Metric.HUMIDITY, S) is None


@pytest.mark.parametrize(
    ("values", "expected"), [([20, 48, 52, 55], 3), ([48, 52, 20, 55], 1), ([48, 20], 0), ([], 0)]
)
def test_consecutive_out_of_range_count(values: list[float], expected: int) -> None:
    assert trailing_out_of_range(values, limit(ThresholdOrigin.INITIAL, None, 35)) == expected
