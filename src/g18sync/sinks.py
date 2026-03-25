from __future__ import annotations

import csv
import json
from dataclasses import asdict
from pathlib import Path

from .models import GolfRound


class EighteenBirdiesQueueSink:
    """Write rounds into local queue files for manual 18Birdies entry.

    18Birdies currently does not expose a public create-round API, so this adapter
    captures prepared records that can be entered quickly in the app.
    """

    def __init__(self, export_dir: Path = Path("exports")) -> None:
        self.export_dir = export_dir
        self.export_dir.mkdir(parents=True, exist_ok=True)
        self.jsonl_path = self.export_dir / "18birdies_import_queue.jsonl"
        self.csv_path = self.export_dir / "18birdies_import_queue.csv"

    def write(self, rounds: list[GolfRound]) -> None:
        if not rounds:
            return

        with self.jsonl_path.open("a", encoding="utf-8") as handle:
            for round_ in rounds:
                payload = asdict(round_)
                payload["started_at_utc"] = round_.started_at_utc.isoformat()
                handle.write(json.dumps(payload) + "\n")

        csv_exists = self.csv_path.exists()
        with self.csv_path.open("a", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=[
                    "activity_id",
                    "date",
                    "name",
                    "course_name",
                    "score",
                    "duration_seconds",
                    "started_at_utc",
                ],
            )
            if not csv_exists:
                writer.writeheader()
            for round_ in rounds:
                writer.writerow(
                    {
                        "activity_id": round_.activity_id,
                        "date": round_.date,
                        "name": round_.name,
                        "course_name": round_.course_name or "",
                        "score": "" if round_.score is None else round_.score,
                        "duration_seconds": ""
                        if round_.duration_seconds is None
                        else round_.duration_seconds,
                        "started_at_utc": round_.started_at_utc.isoformat(),
                    }
                )

