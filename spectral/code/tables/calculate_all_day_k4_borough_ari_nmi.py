"""Calculate all-day k=4 agreement with borough labels.

Agreement is evaluated on active zones that belong to one of the five boroughs.
Newark Airport (borough "EWR") lies outside New York City and is excluded. The
lookup rows with undefined boroughs (264 "Unknown", 265 "Outside of NYC") have
no polygon in the taxi-zone shapefile, so they never enter the graph. The
script prints the result for use in the paper paragraph and saves a small CSV
record for reproducibility.
"""

from pathlib import Path

import pandas as pd
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

BASE_DIR = Path(__file__).resolve().parents[2]
LABELS = BASE_DIR / "code" / "results" / "all_day_k4_clusters_min100" / "taxi_flow_clusters_all_day_k4_min100_labels.csv"
ZONES = BASE_DIR / "data" / "taxi_zone_lookup.csv"
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
OUTPUT_CSV = OUTPUT_DIR / "all_day_k4_borough_ari_nmi.csv"
NYC_BOROUGHS = {"Manhattan", "Brooklyn", "Queens", "Bronx", "Staten Island"}


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    labels = pd.read_csv(LABELS)
    zones = pd.read_csv(ZONES)

    active = labels.loc[labels["cluster"] >= 0, ["LocationID", "cluster", "activity"]]
    merged = active.merge(zones[["LocationID", "Borough", "Zone"]], on="LocationID", how="left")
    excluded = merged[~merged["Borough"].isin(NYC_BOROUGHS)]
    merged = merged[merged["Borough"].isin(NYC_BOROUGHS)]

    ari = adjusted_rand_score(merged["Borough"], merged["cluster"])
    nmi = normalized_mutual_info_score(merged["Borough"], merged["cluster"])
    counts = merged["Borough"].value_counts().sort_index()

    result = pd.DataFrame(
        [{
            "k": 4,
            "active_zones": len(active),
            "evaluated_zones": len(merged),
            "excluded_zones": list(excluded["Zone"]),
            "ari": ari,
            "nmi": nmi,
            "borough_counts": dict(counts),
        }]
    )
    result.to_csv(OUTPUT_CSV, index=False)

    print("All-day k=4 agreement with borough labels")
    print(f"Active zones: {len(active)}; evaluated: {len(merged)}; excluded: {list(excluded['Zone'])}")
    for borough, count in counts.items():
        print(f"  {borough}: {count}")
    print(f"ARI: {ari:.4f}")
    print(f"NMI: {nmi:.4f}")
    print(f"Saved: {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
