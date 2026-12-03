"""Compare January 2025 partitions with January 2024, before congestion pricing.

The Manhattan Central Business District congestion relief zone (south of 60th
Street) started charging on 5 January 2025, so the January 2025 data used in the
paper is almost entirely post-pricing. This script re-runs the unchanged pipeline
on January 2024 yellow-taxi trips and compares each partition with the January
2025 partition for the same k on zones active in both months. Maps of the 2024
partitions are saved with colors aligned to the 2025 reference.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pipeline as p  # noqa: E402

K_VALUES = [4, 5, 6, 7]
OUTPUT_DIR = p.RESULTS_DIR / "congestion_pricing"
OUTPUT_CSV = p.TABLES_OUTPUT_DIR / "table_congestion_pricing_comparison.csv"
OUTPUT_TEX = p.TABLES_OUTPUT_DIR / "tab_congestion_pricing_comparison.tex"


def load_month(month: str) -> pd.DataFrame:
    trips = p.load_trips(month, ("PULocationID", "DOLocationID", "tpep_pickup_datetime"))
    # The monthly files contain a handful of records with out-of-month timestamps.
    return trips[trips["tpep_pickup_datetime"].dt.strftime("%Y-%m") == month]


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    p.TABLES_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    zones, location_ids = p.load_zones()

    fee = pd.read_parquet(p.trips_path("2025-01"), columns=["tpep_pickup_datetime", "cbd_congestion_fee"])
    fee = fee[fee["tpep_pickup_datetime"].dt.strftime("%Y-%m") == "2025-01"]
    print(f"January 2025 trips charged the CBD congestion fee: {(fee['cbd_congestion_fee'] > 0).mean():.1%}")

    _, ref_activity, ref_W = p.normalized_shared_flow(p.flow_matrix(p.load_trips("2025-01"), location_ids))
    ref_active = ref_activity >= p.MIN_ACTIVITY
    references = {k: p.full_labels(ref_active, p.spectral_cluster(ref_W[np.ix_(ref_active, ref_active)], k)) for k in K_VALUES}

    trips = load_month("2024-01")
    F = p.flow_matrix(trips, location_ids)
    _, activity, W = p.normalized_shared_flow(F)
    active = activity >= p.MIN_ACTIVITY
    print(f"January 2024: {len(trips):,} trips, {int(F.sum()):,} inter-zone, {int(active.sum())} active zones")

    rows = []
    for k in K_VALUES:
        labels = p.full_labels(active, p.spectral_cluster(W[np.ix_(active, active)], k))
        labels = p.align_labels_to_reference(labels, references[k])
        common = (labels >= 0) & (references[k] >= 0)
        rows.append({
            "k": k,
            "trips": len(trips),
            "active_zones": int(active.sum()),
            "common_zones": int(common.sum()),
            "ari": adjusted_rand_score(references[k][common], labels[common]),
            "nmi": normalized_mutual_info_score(references[k][common], labels[common]),
            "matched_share": float((labels[common] == references[k][common]).mean()),
        })
        pd.DataFrame({"LocationID": location_ids, "cluster": labels, "activity": activity}).to_csv(
            OUTPUT_DIR / f"january_2024_k{k}_labels.csv", index=False
        )
        p.plot_clusters(zones, labels, location_ids, OUTPUT_DIR / f"january_2024_k{k}.png", "", "Spectral cluster")

    table = pd.DataFrame(rows)
    table.to_csv(OUTPUT_CSV, index=False)
    print(table.to_string(index=False))

    p.write_table(
        OUTPUT_TEX,
        "Agreement between the January 2024 partitions, computed before congestion pricing, and the January 2025 partitions "
        "with the same $k$. Both months use the unchanged pipeline; agreement is measured on the zones active in both months. "
        "Matched zones is defined as in Table~\\ref{tab:all-day-min-activity-robustness}, with the 2025 partition as reference.",
        "tab:congestion-pricing-comparison",
        "rrrrr",
        "$k$ & Common zones & ARI & NMI & Matched",
        [f"{r.k} & {r.common_zones} & {r.ari:.3f} & {r.nmi:.3f} & {100 * r.matched_share:.1f}\\% \\\\" for r in table.itertuples()],
    )
    print(f"Saved: {OUTPUT_CSV}\nSaved: {OUTPUT_TEX}")


if __name__ == "__main__":
    main()
