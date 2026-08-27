from __future__ import annotations

import json
from typing import Any
import pandas as pd
from .config import DB_PATH
from .warehouse import query_df


def validate_frame(df: pd.DataFrame) -> list[dict[str, Any]]:
    checks = []
    def add(name: str, passed: bool, detail: str):
        checks.append({"check": name, "passed": bool(passed), "detail": detail})

    required = ["flight_id", "carrier", "origin", "destination", "scheduled_departure", "scheduled_arrival", "cancelled", "status"]
    add("required_columns", all(c in df.columns for c in required), f"required={required}")
    add("flight_id_not_null", df["flight_id"].notna().all(), "flight_id must never be null")
    add("flight_id_unique", df["flight_id"].is_unique, "flight_id must be unique")
    add("airport_codes_valid_length", df["origin"].astype(str).str.len().eq(3).all() and df["destination"].astype(str).str.len().eq(3).all(), "IATA codes must be 3 characters")
    add("different_origin_destination", df["origin"].ne(df["destination"]).all(), "origin and destination cannot match")
    add("schedule_order", (pd.to_datetime(df["scheduled_arrival"]) > pd.to_datetime(df["scheduled_departure"])).all(), "arrival must be after departure")
    completed = ~df["cancelled"].astype(bool)
    if completed.any():
        add("reasonable_arrival_delay", df.loc[completed, "arrival_delay_min"].between(-120, 1440).all(), "delay range")
    return checks


def validate_warehouse() -> list[dict[str, Any]]:
    if not DB_PATH.exists():
        return [{"check": "warehouse_exists", "passed": False, "detail": str(DB_PATH)}]
    summary = query_df("SELECT COUNT(*) n, COUNT(DISTINCT flight_id) unique_ids, SUM(CASE WHEN origin IS NULL OR destination IS NULL THEN 1 ELSE 0 END) null_airports FROM fact_flights").iloc[0]
    return [
        {"check": "warehouse_nonempty", "passed": summary.n > 0, "detail": f"rows={summary.n}"},
        {"check": "warehouse_unique_ids", "passed": summary.n == summary.unique_ids, "detail": f"rows={summary.n}, unique={summary.unique_ids}"},
        {"check": "warehouse_airports_not_null", "passed": summary.null_airports == 0, "detail": f"null_airports={summary.null_airports}"},
    ]


def main():
    checks = validate_warehouse()
    print(json.dumps(checks, indent=2, default=str))
    if not all(c["passed"] for c in checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
