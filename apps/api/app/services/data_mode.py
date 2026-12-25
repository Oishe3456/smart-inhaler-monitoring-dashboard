"""Aggregation of data modes (BR-04, BR-05)."""

from collections.abc import Iterable

from app.schemas.enums import AggregateMode, DataMode


def aggregate_mode(modes: Iterable[DataMode]) -> AggregateMode:
    """Mode of a set of records."""
    return combine_modes(AggregateMode(mode.value) for mode in modes)


def combine_modes(modes: Iterable[AggregateMode]) -> AggregateMode:
    """Mode of a set of modules. Modules without data do not count."""
    distinct = set(modes) - {AggregateMode.NO_DATA}
    if not distinct:
        return AggregateMode.NO_DATA
    return distinct.pop() if len(distinct) == 1 else AggregateMode.MIXED
