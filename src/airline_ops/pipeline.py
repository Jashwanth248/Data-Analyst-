from __future__ import annotations

import argparse
from .generate import GenerationConfig, generate_flights
from .quality import validate_frame
from .warehouse import initialize_database


def main() -> None:
    parser = argparse.ArgumentParser(description="Build airline operations analytics warehouse")
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--flights-per-day", type=int, default=900)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    flights = generate_flights(GenerationConfig(args.days, args.flights_per_day, args.seed))
    failed = [c for c in validate_frame(flights) if not c["passed"]]
    if failed:
        raise RuntimeError(f"Data quality failed: {failed}")
    initialize_database(flights)
    print(f"Warehouse built with {len(flights):,} flights.")
    print("Run: streamlit run dashboard/app.py")


if __name__ == "__main__":
    main()
