from __future__ import annotations

import sqlite3
from pathlib import Path


class SyncState:
    def __init__(self, db_path: Path = Path("state/sync_state.sqlite3")) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self._migrate()

    def _migrate(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS synced_rounds (
                activity_id INTEGER PRIMARY KEY,
                synced_at_utc TEXT NOT NULL
            )
            """
        )
        self.conn.commit()

    def is_synced(self, activity_id: int) -> bool:
        row = self.conn.execute(
            "SELECT 1 FROM synced_rounds WHERE activity_id = ?", (activity_id,)
        ).fetchone()
        return row is not None

    def mark_synced(self, activity_id: int, synced_at_utc: str) -> None:
        self.conn.execute(
            "INSERT OR IGNORE INTO synced_rounds (activity_id, synced_at_utc) VALUES (?, ?)",
            (activity_id, synced_at_utc),
        )
        self.conn.commit()

