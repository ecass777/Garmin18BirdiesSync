from __future__ import annotations

import os
from datetime import date, datetime, timezone

from .models import GolfRound


class GarminGolfSource:
    def __init__(self, email: str | None = None, password: str | None = None) -> None:
        self.email = email or os.getenv("GARMIN_EMAIL")
        self.password = password or os.getenv("GARMIN_PASSWORD")
        if not self.email or not self.password:
            raise ValueError("GARMIN_EMAIL and GARMIN_PASSWORD are required")

        from garminconnect import Garmin

        self.client = Garmin(self.email, self.password)
        self.client.login()

    def fetch_golf_rounds(
        self,
        pages: int = 3,
        page_size: int = 50,
        from_date: date | None = None,
        to_date: date | None = None,
    ) -> list[GolfRound]:
        rounds: list[GolfRound] = []

        for page in range(pages):
            start = page * page_size
            activities = self.client.get_activities(start, page_size)
            if not activities:
                break

            for item in activities:
                type_key = ((item.get("activityType") or {}).get("typeKey") or "").lower()
                if type_key != "golf":
                    continue

                started_at = _parse_datetime(item.get("startTimeGMT"))
                round_date = started_at.date()
                if from_date and round_date < from_date:
                    continue
                if to_date and round_date > to_date:
                    continue

                summary = item.get("summaryDTO") or {}
                metadata = item.get("metadataDTO") or {}
                rounds.append(
                    GolfRound(
                        activity_id=int(item["activityId"]),
                        name=item.get("activityName") or "Garmin Golf Round",
                        course_name=metadata.get("locationName") or metadata.get("lapCourseName"),
                        started_at_utc=started_at,
                        date=round_date.isoformat(),
                        score=_coerce_int(summary.get("score")),
                        duration_seconds=_coerce_int(summary.get("duration")),
                        raw=item,
                    )
                )

        rounds.sort(key=lambda r: (r.started_at_utc, r.activity_id))
        return rounds


def _parse_datetime(value: str | None) -> datetime:
    if not value:
        return datetime.now(tz=timezone.utc)

    # Garmin usually returns YYYY-MM-DD HH:MM:SS in GMT
    value = value.replace("Z", "")
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S"):
        try:
            parsed = datetime.strptime(value, fmt)
            return parsed.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return datetime.now(tz=timezone.utc)


def _coerce_int(value: object) -> int | None:
    try:
        if value is None:
            return None
        return int(float(str(value)))
    except (TypeError, ValueError):
        return None
