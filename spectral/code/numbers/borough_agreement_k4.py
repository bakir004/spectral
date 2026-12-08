"""Agreement of the all-day k=4 partition with the borough map (ARI and NMI quoted in the text).

Agreement is evaluated on active zones that belong to one of the five boroughs.
Newark Airport (borough "EWR") lies outside New York City and is excluded. The
lookup rows with undefined boroughs (264 "Unknown", 265 "Outside of NYC") have
no polygon in the taxi-zone shapefile, so they never enter the graph.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score  # noqa: E402

from common import pipeline as p  # noqa: E402


def main():
    labels = p.all_day_labels(4)
    zones = pd.read_csv(p.ZONE_LOOKUP)
    active = labels.loc[labels["cluster"] >= 0]
    merged = active.merge(zones[["LocationID", "Borough", "Zone"]], on="LocationID", how="left")
    excluded = merged[~merged["Borough"].isin(p.NYC_BOROUGHS)]
    merged = merged[merged["Borough"].isin(p.NYC_BOROUGHS)]

    print("All-day k=4 agreement with borough labels")
    print(f"Active zones: {len(active)}; evaluated: {len(merged)}; excluded: {list(excluded['Zone'])}")
    for borough, count in merged["Borough"].value_counts().sort_index().items():
        print(f"  {borough}: {count}")
    print(f"ARI: {adjusted_rand_score(merged['Borough'], merged['cluster']):.4f}")
    print(f"NMI: {normalized_mutual_info_score(merged['Borough'], merged['cluster']):.4f}")


if __name__ == "__main__":
    main()
