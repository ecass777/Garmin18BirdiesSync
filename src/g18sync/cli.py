from __future__ import annotations

import argparse
from datetime import date, datetime, timezone

from .garmin_source import GarminGolfSource
from .sinks import EighteenBirdiesQueueSink
from .state import SyncState


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    source = GarminGolfSource()
    state = SyncState()
    sink = EighteenBirdiesQueueSink()

    from_date = _parse_date(args.from_date) if args.from_date else None
    to_date = _parse_date(args.to_date) if args.to_date else None

    rounds = source.fetch_golf_rounds(
        pages=args.pages,
        page_size=args.page_size,
        from_date=from_date,
        to_date=to_date,
    )

    new_rounds = [round_ for round_ in rounds if not state.is_synced(round_.activity_id)]

    if args.dry_run:
        print(f"[dry-run] Found {len(new_rounds)} new golf rounds.")
        for round_ in new_rounds:
            print(f"- {round_.date} | {round_.name} | id={round_.activity_id}")
        return

    sink.write(new_rounds)

    synced_at = datetime.now(timezone.utc).isoformat()
    for round_ in new_rounds:
        state.mark_synced(round_.activity_id, synced_at)

    print(f"Synced {len(new_rounds)} new rounds from Garmin into local 18Birdies queue files.")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Garmin to 18Birdies sync helper")
    sub = parser.add_subparsers(dest="command", required=True)

    for cmd in ("sync", "backfill"):
        subp = sub.add_parser(cmd)
        subp.add_argument("--pages", type=int, default=3)
        subp.add_argument("--page-size", type=int, default=50)
        subp.add_argument("--from-date", type=str)
        subp.add_argument("--to-date", type=str)
        subp.add_argument("--dry-run", action="store_true")

    return parser


def _parse_date(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()


if __name__ == "__main__":
    main()
