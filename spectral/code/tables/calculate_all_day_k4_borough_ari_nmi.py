"""Calculate all-day k=4 agreement with borough labels.

Undefined taxi-zone borough labels (Unknown/N/A) are assigned to Staten Island
before evaluation, as requested. The script prints the result for use in the
paper paragraph and saves a small CSV record for reproducibility.
"""

from pathlib import Path

import pandas as pd
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

BASE_DIR = Path(__file__).resolve().parents[2]
LABELS = BASE_DIR / "code" / "results" / "all_day_k4_clusters_min100" / "taxi_flow_clusters_all_day_k4_min100_labels.csv"
ZONES = BASE_DIR / "data" / "taxi_zone_lookup.csv"
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
OUTPUT_CSV = OUTPUT_DIR / "all_day_k4_borough_ari_nmi.csv"


def normalized_borough(value: str) -> str:
    if pd.isna(value) or value in {"Unknown", "N/A"}:
        return "Staten Island"
    return str(value)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    labels = pd.read_csv(LABELS)
    zones = pd.read_csv(ZONES)
    zones["borough_for_eval"] = zones["Borough"].map(normalized_borough)

    active = labels.loc[labels["cluster"] >= 0, ["LocationID", "cluster", "activity"]]
    merged = active.merge(zones[["LocationID", "borough_for_eval"]], on="LocationID", how="left")
    merged["borough_for_eval"] = merged["borough_for_eval"].map(normalized_borough)

    ari = adjusted_rand_score(merged["borough_for_eval"], merged["cluster"])
    nmi = normalized_mutual_info_score(merged["borough_for_eval"], merged["cluster"])
    counts = merged["borough_for_eval"].value_counts().sort_index()

    result = pd.DataFrame(
        [{
            "k": 4,
            "active_zones": len(merged),
            "ari": ari,
            "nmi": nmi,
            "borough_counts": dict(counts),
        }]
    )
    result.to_csv(OUTPUT_CSV, index=False)

    print("All-day k=4 agreement with borough labels")
    print(f"Active zones evaluated: {len(merged)}")
    print("Borough counts after assigning Unknown/N/A to Staten Island:")
    for borough, count in counts.items():
        print(f"  {borough}: {count}")
    print(f"ARI: {ari:.4f}")
    print(f"NMI: {nmi:.4f}")
    print(f"Saved: {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
