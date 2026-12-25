"""What a source may send. The server adds everything else."""

from datetime import UTC, datetime
from typing import Annotated

from pydantic import AfterValidator, AwareDatetime

from app.schemas.records import (
    AirflowBody,
    Contract,
    EnvironmentBody,
    RiskBody,
    ShortText,
    TechniqueBody,
)


def _to_utc(value: datetime) -> datetime:
    return value.astimezone(UTC)


UtcDatetime = Annotated[AwareDatetime, AfterValidator(_to_utc)]


class SourceRef(Contract):
    source_id: ShortText
    version: ShortText


class IngestEnvelope(Contract):
    session_id: ShortText
    source: SourceRef
    measured_at: UtcDatetime


class EnvironmentReadingIn(IngestEnvelope, EnvironmentBody):
    pass


class RiskPredictionIn(IngestEnvelope, RiskBody):
    pass


class AirflowReadingIn(IngestEnvelope, AirflowBody):
    pass


class TechniqueResultIn(IngestEnvelope, TechniqueBody):
    pass


RecordIn = EnvironmentReadingIn | RiskPredictionIn | AirflowReadingIn | TechniqueResultIn
