"""In-text numbers for the cross-river Brooklyn zones (Section "Before and after congestion pricing").

In the January 2024 k=7 partition, one cluster joins lower Manhattan with northern and
western Brooklyn. For the Brooklyn zones of that cluster, this script compares January 2024
with January 2025:

- activity: pickups plus dropoffs of inter-zone trips (the zone activity a_i of the paper),
  summed over the Brooklyn zones;
- share with lower Manhattan: share of that activity whose other endpoint is one of the
  Manhattan zones of the same 2024 cluster;
- share within Brooklyn: share of that activity whose other endpoint is any Brooklyn zone.

Requires the January 2024 labels written by table_congestion_pricing_comparison.py.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pipeline as p  # noqa: E402

LABELS_2024 = p.RESULTS_DIR / "congestion_pricing" / "january_2024_k7_labels.csv"
OUTPUT_CSV = p.TABLES_OUTPUT_DIR / "numbers_congestion_pricing_brooklyn.csv"


def load_month(month: str) -> pd.DataFrame:
    trips = p.load_trips(month, ("PULocationID", "DOLocationID", "tpep_pickup_datetime"))
    return trips[trips["tpep_pickup_datetime"].dt.strftime("%Y-%m") == month]


def main():
    p.TABLES_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    _, location_ids = p.load_zones()
    borough = p.borough_labels(location_ids)

    labels = pd.read_csv(LABELS_2024).set_index("LocationID")["cluster"].reindex(location_ids).to_numpy()
    # The cross-river cluster is the one with the most zones in both Manhattan and Brooklyn
    # (other clusters contain at most a stray zone of either borough).
    clusters = np.unique(labels[labels >= 0])
    both = [min(((labels == c) & (borough == "Manhattan")).sum(), ((labels == c) & (borough == "Brooklyn")).sum())
            for c in clusters]
    cross = [clusters[int(np.argmax(both))]]
    in_cluster = labels == cross[0]
    bk = np.flatnonzero(in_cluster & (borough == "Brooklyn"))
    mn = np.flatnonzero(in_cluster & (borough == "Manhattan"))
    all_bk = np.flatnonzero(borough == "Brooklyn")
    print(f"Cross-river cluster {cross[0]}: {len(bk)} Brooklyn zones, {len(mn)} Manhattan zones")
    print("Brooklyn zones:", ", ".join(str(location_ids[i]) for i in bk))

    rows = []
    for month in ("2024-01", "2025-01"):
        F = p.flow_matrix(load_month(month), location_ids)
        A = F + F.T  # each trip counted once per endpoint in the group
        activity = F[bk].sum() + F[:, bk].sum()
        rows.append({
            "month": month,
            "activity": int(activity),
            "share_with_lower_manhattan": A[np.ix_(bk, mn)].sum() / activity,
            "share_within_brooklyn": A[np.ix_(bk, all_bk)].sum() / activity,
        })
    table = pd.DataFrame(rows)
    growth = table.activity.iloc[1] / table.activity.iloc[0] - 1
    table.to_csv(OUTPUT_CSV, index=False)
    print(table.to_string(index=False))
    print(f"Activity growth 2024 -> 2025: {growth:.1%}")
    print(f"Saved: {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
