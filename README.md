# Garmin ➜ 18Birdies Sync

This project syncs golf rounds from Garmin Connect/Garmin Golf into an **import queue** for 18Birdies.

## Reality check (API research)

- Garmin has official business APIs (Garmin Connect Developer Program + Premium Garmin Golf API), but they require approval and (for Golf API) a paid license.
- 18Birdies does not publish a public developer API for creating rounds.
- 18Birdies supports entering historical rounds manually in-app (`Me` → `Rounds Played` → `Enter a Past Round`).

Because of that, this repo provides:

1. **Automatic pull from Garmin** (polling Garmin Connect for golf rounds)
2. **Deduped local sync state** (SQLite)
3. **Bulk backfill** of old Garmin rounds
4. **18Birdies import queue files** (`.jsonl` and `.csv`) you can quickly key into 18Birdies

If you later obtain a private/partner 18Birdies ingestion API, replace the sink adapter in `src/g18sync/sinks.py`.

---

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

Set Garmin credentials:

```bash
export GARMIN_EMAIL="you@example.com"
export GARMIN_PASSWORD="your-password"
```

> Tip: use an app password / secure secret manager for real usage.

---

## Commands

### 1) Incremental sync (new rounds only)

```bash
g18sync sync --pages 5 --page-size 50
```

This polls Garmin activities, filters `typeKey == golf`, and writes new rounds to:

- `exports/18birdies_import_queue.jsonl`
- `exports/18birdies_import_queue.csv`

### 2) Bulk backfill old rounds

```bash
g18sync backfill --from-date 2018-01-01 --to-date 2026-03-25 --pages 200 --page-size 50
```

This scans a larger window and exports all unsynced golf rounds.

### 3) Dry-run without writing queue files

```bash
g18sync sync --dry-run
```

---

## What gets exported

Each exported round includes:

- Garmin activity id
- activity name
- course name (if present)
- start time (UTC)
- date (YYYY-MM-DD)
- score (if present in summary)
- duration (seconds)
- source raw payload (JSON)

This preserves enough data to enter/verify rounds in 18Birdies quickly.

---

## Automation strategy

To run automatically when Garmin uploads new rounds, schedule:

```bash
*/15 * * * * /path/to/.venv/bin/g18sync sync --pages 3 --page-size 50 >> /var/log/g18sync.log 2>&1
```

This checks every 15 minutes and appends unseen Garmin golf rounds to the queue.

