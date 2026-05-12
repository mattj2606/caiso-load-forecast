"""Verify the environment is healthy.

Checks:
1. Imports of all project modules succeed.
2. Open-Meteo (no API key required) returns a parseable response.
3. EIA client either initializes (key present) or raises a clear error.

Run with:
    uv run python src/scripts/smoke_test.py
"""

from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone

from common.data import City, EIAClient, OpenMeteoClient


def check_open_meteo() -> bool:
    print("[1/2] Open-Meteo fetch...", end=" ", flush=True)
    client = OpenMeteoClient()
    end = datetime.now(timezone.utc).date()
    start = end - timedelta(days=2)
    city = City(name="LA", lat=34.05, lon=-118.24, weight=1.0)
    df = client.fetch_historical(
        city,
        start=datetime.combine(start, datetime.min.time()),
        end=datetime.combine(end, datetime.min.time()),
    )
    expected_cols = {"timestamp", "temperature_2m", "dew_point_2m", "wind_speed_10m", "city"}
    missing = expected_cols - set(df.columns)
    if missing:
        print(f"FAIL — missing cols {missing}")
        return False
    if len(df) < 24:
        print(f"FAIL — only {len(df)} rows returned")
        return False
    print(f"OK ({len(df)} rows, {len(df.columns)} cols)")
    return True


def check_eia() -> bool:
    print("[2/2] EIA client init...", end=" ", flush=True)
    try:
        EIAClient()
    except RuntimeError as e:
        print(f"SKIP — {e}")
        return True
    print("OK (key present — not testing actual fetch to save quota)")
    return True


def main() -> int:
    checks = [check_open_meteo, check_eia]
    results = [c() for c in checks]
    print()
    print("All checks passed." if all(results) else "Some checks failed.")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
