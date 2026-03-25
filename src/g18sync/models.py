from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class GolfRound:
    activity_id: int
    name: str
    course_name: str | None
    started_at_utc: datetime
    date: str
    score: int | None
    duration_seconds: int | None
    raw: dict[str, Any]

