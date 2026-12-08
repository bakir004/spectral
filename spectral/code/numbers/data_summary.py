"""Data counts quoted in the text: trips, inter-zone trips, and active zones per month.

Also prints the share of January 2025 trips charged the congestion relief zone fee.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402

from common import pipeline as p  # noqa: E402
from common.analyses import load_month  # noqa: E402


def main():
    _, location_ids = p.load_zones()
    for month, trips in [("2025-01", p.load_trips("2025-01")), ("2025-07", load_month("2025-07")),
                         ("2024-01", load_month("2024-01"))]:
        F = p.flow_matrix(trips, location_ids)
        _, activity, _ = p.normalized_shared_flow(F)
        print(f"{month}: {len(trips):,} trips, {int(F.sum()):,} between two different zones, "
              f"{int((activity >= p.MIN_ACTIVITY).sum())} zones with at least {p.MIN_ACTIVITY} trips")

    fee = pd.read_parquet(p.trips_path("2025-01"), columns=["tpep_pickup_datetime", "cbd_congestion_fee"])
    fee = fee[fee["tpep_pickup_datetime"].dt.strftime("%Y-%m") == "2025-01"]
    print(f"January 2025 trips charged the congestion relief zone fee: {(fee['cbd_congestion_fee'] > 0).mean():.1%}")


if __name__ == "__main__":
    main()
