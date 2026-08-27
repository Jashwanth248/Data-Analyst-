from __future__ import annotations

import argparse
import time
from .config import DB_PATH
from .generate import generate_realtime_batch
from .quality import validate_frame
from .warehouse import append_flights, initialize_database


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulate near-real-time airline events")
    parser.add_argument("--interval", type=float, default=3.0)
    parser.add_argument("--batch-size", type=int, default=12)
    args = parser.parse_args()

    if not DB_PATH.exists():
        initialize_database(generate_realtime_batch(rows=200, seed=123))
    counter = 0
    print("Streaming simulated flight operations. Ctrl+C to stop.")
    try:
        while True:
            counter += 1
            batch = generate_realtime_batch(rows=args.batch_size)
            failed = [x for x in validate_frame(batch) if not x["passed"]]
            if failed:
                print("Skipped invalid batch:", failed)
            else:
                append_flights(batch)
                print(f"batch={counter} rows={len(batch)} appended")
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
