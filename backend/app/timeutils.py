"""The database stores naive UTC; the API always states the timezone."""
from datetime import datetime, timezone
from typing import Annotated

from pydantic import AfterValidator, PlainSerializer


def to_naive_utc(value: datetime) -> datetime:
    """Convert an aware datetime to naive UTC. Naive input is already taken to be UTC."""
    if value.tzinfo is None:
        return value
    return value.astimezone(timezone.utc).replace(tzinfo=None)


UtcInput = Annotated[datetime, AfterValidator(to_naive_utc)]
UtcOutput = Annotated[datetime, PlainSerializer(lambda v: v.isoformat() + "Z", when_used="json")]
