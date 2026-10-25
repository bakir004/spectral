"""Temporal and seasonal stability of the spectral partitions.

Re-runs the unchanged pipeline on subsets of trips and compares each partition
with the January 2025 all-day reference partition for the same k:
  - January weekday morning   (Mon-Fri, pickups 06:00-09:59)
  - January weekday evening   (Mon-Fri, pickups 16:00-19:59)
  - January night             (all days, pickups 22:00-03:59)
  - January weekend           (Sat-Sun, all hours)
  - July 2025 all day         (second month, summer)
Agreement is measured on zones active in both graphs. Maps are saved for k=5,
with colors aligned to the reference partition.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pipeline as p  # noqa: E402

K_VALUES = [4, 5, 6]
MAP_K = 5
OUTPUT_DIR = p.RESULTS_DIR / "temporal_seasonal"
OUTPUT_CSV = p.TABLES_OUTPUT_DIR / "table_temporal_seasonal_stability.csv"
OUTPUT_TEX = p.TABLES_OUTPUT_DIR / "tab_temporal_seasonal_stability.tex"


def subsets(january: pd.DataFrame, july: pd.DataFrame):
    hour = january["tpep_pickup_datetime"].dt.hour
    weekday = january["tpep_pickup_datetime"].dt.dayofweek < 5
    return [
        ("weekday_morning", "Jan., weekday morning (06--10)", january[weekday & hour.between(6, 9)]),
        ("weekday_evening", "Jan., weekday evening (16--20)", january[weekday & hour.between(16, 19)]),
        ("night", "Jan., night (22--04)", january[(hour >= 22) | (hour <= 3)]),
        ("weekend", "Jan., weekend, all day", january[~weekday]),
        ("july_all_day", "July 2025, all day", july),
    ]


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    p.TABLES_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    zones, location_ids = p.load_zones()
    columns = ("PULocationID", "DOLocationID", "tpep_pickup_datetime")
    january = p.load_trips("2025-01", columns)
    # The monthly files contain a handful of records with out-of-month timestamps.
    january = january[january["tpep_pickup_datetime"].dt.strftime("%Y-%m") == "2025-01"]
    july = p.load_trips("2025-07", columns)
    july = july[july["tpep_pickup_datetime"].dt.strftime("%Y-%m") == "2025-07"]

    _, ref_activity, ref_W = p.normalized_shared_flow(p.flow_matrix(january, location_ids))
    ref_active = ref_activity >= p.MIN_ACTIVITY
    references = {k: p.full_labels(ref_active, p.spectral_cluster(ref_W[np.ix_(ref_active, ref_active)], k)) for k in K_VALUES}

    rows = []
    for key, name, trips in subsets(january, july):
        _, activity, W = p.normalized_shared_flow(p.flow_matrix(trips, location_ids))
        active = activity >= p.MIN_ACTIVITY
        for k in K_VALUES:
            labels = p.full_labels(active, p.spectral_cluster(W[np.ix_(active, active)], k))
            labels = p.align_labels_to_reference(labels, references[k])
            common = (labels >= 0) & (references[k] >= 0)
            rows.append({
                "subset": name,
                "trips": len(trips),
                "active_zones": int(active.sum()),
                "k": k,
                "common_zones": int(common.sum()),
                "ari": adjusted_rand_score(references[k][common], labels[common]),
                "nmi": normalized_mutual_info_score(references[k][common], labels[common]),
                "matched_share": float((labels[common] == references[k][common]).mean()),
            })
            pd.DataFrame({"LocationID": location_ids, "cluster": labels, "activity": activity}).to_csv(
                OUTPUT_DIR / f"{key}_k{k}_labels.csv", index=False
            )
            if k == MAP_K:
                p.plot_clusters(zones, labels, location_ids, OUTPUT_DIR / f"{key}_k{k}.png", "", "Spectral cluster")

    table = pd.DataFrame(rows)
    table.to_csv(OUTPUT_CSV, index=False)
    print(table.to_string(index=False))

    tex_rows = []
    for subset, group in table.groupby("subset", sort=False):
        if tex_rows:
            tex_rows.append("\\midrule")
        for i, r in enumerate(group.itertuples()):
            lead = f"{subset} & {r.trips:,} & {r.active_zones}" if i == 0 else " & & "
            tex_rows.append(f"{lead} & {r.k} & {r.ari:.3f} & {r.nmi:.3f} & {100 * r.matched_share:.1f}\\% \\\\")
    p.write_table(
        OUTPUT_TEX,
        "Temporal and seasonal stability of the spectral partitions. Each subset of trips is clustered with the unchanged pipeline "
        "(100-trip activity threshold within the subset) and compared with the January 2025 all-day partition for the same $k$ on zones active in both. "
        "Matched zones is the share of zones assigned to the corresponding reference cluster after optimal label matching.",
        "tab:temporal-seasonal-stability",
        "lrrrrrr",
        "Trip subset & Trips & Active & $k$ & ARI & NMI & Matched",
        tex_rows,
        size="scriptsize",
    )
    print(f"Saved: {OUTPUT_CSV}\nSaved: {OUTPUT_TEX}")


if __name__ == "__main__":
    main()
