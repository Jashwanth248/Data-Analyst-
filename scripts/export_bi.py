from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
from src.airline_ops.warehouse import query_df

OUT = ROOT / "outputs" / "generated"
OUT.mkdir(parents=True, exist_ok=True)

TABLES = {
    "daily_network_kpis": "SELECT * FROM mart_daily_kpis ORDER BY flight_date",
    "route_performance": "SELECT * FROM mart_route_performance ORDER BY total_delay_minutes DESC",
    "airport_performance": """
        SELECT origin AS airport, COUNT(*) AS scheduled_flights,
               ROUND(AVG(CASE WHEN NOT cancelled THEN arrival_delay_min END), 2) AS avg_arrival_delay_min,
               ROUND(100 * AVG(CASE WHEN NOT cancelled AND arrival_delay_min < 15 THEN 1 ELSE 0 END), 2) AS on_time_rate_pct,
               ROUND(100 * AVG(CASE WHEN cancelled THEN 1 ELSE 0 END), 2) AS cancellation_rate_pct,
               ROUND(100 * AVG(CASE WHEN NOT cancelled AND arrival_delay_min >= 60 THEN 1 ELSE 0 END), 2) AS severe_delay_rate_pct
        FROM mart_flight_performance GROUP BY origin ORDER BY scheduled_flights DESC
    """,
}

frames = {name: query_df(sql) for name, sql in TABLES.items()}
for name, frame in frames.items():
    frame.to_csv(OUT / f"{name}.csv", index=False)

with pd.ExcelWriter(OUT / "airline_operations_analytics.xlsx", engine="openpyxl") as writer:
    for name, frame in frames.items():
        frame.to_excel(writer, sheet_name=name[:31], index=False)

print(f"Wrote {len(frames)} curated datasets to {OUT}")
