"""Measure JFK-vs-LaGuardia taxi influence inside all-day k=7 airport clusters.

Uses all-day k=7 labels. For every taxi zone in the clusters containing JFK and
LaGuardia, counts all-day trips between that zone and JFK/LGA, both directions.

Outputs:
  - all_day_k7_airport_zone_influence.csv
  - all_day_k7_airport_cluster_influence_summary.csv
  - all_day_k7_airport_influence_report.md
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
OUTPUT_DIR = BASE_DIR / "all_day_k7_clusters_min100"

TRIPS_PARQUET = DATA_DIR / "yellow_tripdata_2025-01.parquet"
LOOKUP_CSV = DATA_DIR / "taxi_zone_lookup.csv"
LABELS_CSV = OUTPUT_DIR / "taxi_flow_clusters_all_day_k7_min100_labels.csv"

JFK_ID = 132
LGA_ID = 138
AIRPORT_IDS = {"JFK": JFK_ID, "LGA": LGA_ID}


def comma_int(x):
    return "" if pd.isna(x) else f"{int(round(x)):,}"


def fmt(x, d=3):
    return "" if pd.isna(x) else f"{x:.{d}f}"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    labels = pd.read_csv(LABELS_CSV)
    lookup = pd.read_csv(LOOKUP_CSV)
    labels = labels.merge(lookup, on="LocationID", how="left")

    airport_clusters = {
        airport: int(labels.loc[labels["LocationID"] == loc, "cluster"].iloc[0])
        for airport, loc in AIRPORT_IDS.items()
    }
    target_clusters = sorted(set(airport_clusters.values()))
    target_zones = labels[labels["cluster"].isin(target_clusters)].copy()
    target_zone_ids = set(target_zones["LocationID"].astype(int))

    print(f"JFK cluster: {airport_clusters['JFK']}")
    print(f"LGA cluster: {airport_clusters['LGA']}")
    print(f"Zones in airport clusters {target_clusters}: {len(target_zone_ids)}")

    trips = pd.read_parquet(TRIPS_PARQUET, columns=["PULocationID", "DOLocationID"])

    rows = []
    for _, z in target_zones.sort_values(["cluster", "LocationID"]).iterrows():
        zid = int(z["LocationID"])
        row = {
            "LocationID": zid,
            "cluster": int(z["cluster"]),
            "activity": z["activity"],
            "Borough": z["Borough"],
            "Zone": z["Zone"],
        }
        for airport, aid in AIRPORT_IDS.items():
            to_airport = int(((trips["PULocationID"] == zid) & (trips["DOLocationID"] == aid)).sum())
            from_airport = int(((trips["PULocationID"] == aid) & (trips["DOLocationID"] == zid)).sum())
            # For airport zone itself, this measures only trips between JFK and LGA if aid differs;
            # same-zone trips are not represented as meaningful airport influence.
            if zid == aid:
                to_airport = 0
                from_airport = 0
            row[f"to_{airport}"] = to_airport
            row[f"from_{airport}"] = from_airport
            row[f"total_{airport}"] = to_airport + from_airport
        rows.append(row)

    zone_inf = pd.DataFrame(rows)
    zone_inf["total_airport_related"] = zone_inf["total_JFK"] + zone_inf["total_LGA"]
    zone_inf["jfk_share"] = zone_inf["total_JFK"] / zone_inf["total_airport_related"].replace(0, np.nan)
    zone_inf["lga_share"] = zone_inf["total_LGA"] / zone_inf["total_airport_related"].replace(0, np.nan)
    zone_inf["jfk_lga_log_ratio"] = np.log10((zone_inf["total_JFK"] + 1) / (zone_inf["total_LGA"] + 1))
    zone_inf["dominant_airport"] = np.select(
        [zone_inf["jfk_share"] > 0.60, zone_inf["lga_share"] > 0.60],
        ["JFK-dominant", "LGA-dominant"],
        default="mixed/boundary",
    )
    zone_inf["is_airport_zone"] = zone_inf["LocationID"].isin([JFK_ID, LGA_ID])
    zone_inf["expected_by_cluster"] = np.where(
        zone_inf["cluster"] == airport_clusters["JFK"],
        "JFK cluster",
        np.where(zone_inf["cluster"] == airport_clusters["LGA"], "LGA cluster", "other"),
    )
    zone_inf["matches_cluster_airport"] = np.where(
        zone_inf["cluster"] == airport_clusters["JFK"],
        zone_inf["jfk_share"] > zone_inf["lga_share"],
        np.where(zone_inf["cluster"] == airport_clusters["LGA"], zone_inf["lga_share"] > zone_inf["jfk_share"], np.nan),
    )

    zone_out = OUTPUT_DIR / "all_day_k7_airport_zone_influence.csv"
    zone_inf.sort_values(["cluster", "total_airport_related"], ascending=[True, False]).to_csv(zone_out, index=False)

    # Cluster summary excludes the airport zones themselves, because a zone cannot have
    # meaningful same-zone trips to its own airport. This measures the surrounding AoE/catchment.
    non_airport_zone_inf = zone_inf[~zone_inf["is_airport_zone"]].copy()
    summary = non_airport_zone_inf.groupby("cluster").agg(
        n_zones=("LocationID", "size"),
        n_zones_with_airport_trips=("total_airport_related", lambda s: int((s > 0).sum())),
        total_JFK=("total_JFK", "sum"),
        total_LGA=("total_LGA", "sum"),
        total_airport_related=("total_airport_related", "sum"),
        median_jfk_share=("jfk_share", "median"),
        mean_jfk_share=("jfk_share", "mean"),
        matching_zones=("matches_cluster_airport", lambda s: int(pd.Series(s).fillna(False).sum())),
    ).reset_index()
    summary["jfk_share_of_cluster_airport_trips"] = summary["total_JFK"] / summary["total_airport_related"].replace(0, np.nan)
    summary["lga_share_of_cluster_airport_trips"] = summary["total_LGA"] / summary["total_airport_related"].replace(0, np.nan)
    summary["matching_zone_share"] = summary["matching_zones"] / summary["n_zones_with_airport_trips"].replace(0, np.nan)
    summary["cluster_airport_identity"] = summary["cluster"].map({airport_clusters["JFK"]: "JFK cluster", airport_clusters["LGA"]: "LGA cluster"})

    summary_out = OUTPUT_DIR / "all_day_k7_airport_cluster_influence_summary.csv"
    summary.to_csv(summary_out, index=False)

    # Markdown report.
    zone_md = zone_inf.sort_values(["cluster", "total_airport_related"], ascending=[True, False]).copy()
    zone_md = zone_md[[
        "cluster", "LocationID", "Zone", "Borough", "total_JFK", "total_LGA",
        "total_airport_related", "jfk_share", "lga_share", "dominant_airport", "matches_cluster_airport"
    ]]
    for c in ["total_JFK", "total_LGA", "total_airport_related"]:
        zone_md[c] = zone_md[c].map(comma_int)
    for c in ["jfk_share", "lga_share"]:
        zone_md[c] = zone_md[c].map(lambda x: fmt(x, 3))

    sum_md = summary.copy()
    for c in ["total_JFK", "total_LGA", "total_airport_related"]:
        sum_md[c] = sum_md[c].map(comma_int)
    for c in ["median_jfk_share", "mean_jfk_share", "jfk_share_of_cluster_airport_trips", "lga_share_of_cluster_airport_trips", "matching_zone_share"]:
        sum_md[c] = sum_md[c].map(lambda x: fmt(x, 3))

    report = f"""# All-day k=7 airport influence inside airport clusters

Airport zones:

- JFK Airport: LocationID `{JFK_ID}`, cluster `{airport_clusters['JFK']}`
- LaGuardia Airport: LocationID `{LGA_ID}`, cluster `{airport_clusters['LGA']}`

For each taxi zone inside the JFK and LaGuardia clusters, this counts all-day taxi rides between that zone and each airport, both directions. Cluster-level summaries exclude the airport zones themselves to measure the surrounding catchment/AoE.

Definitions:

- `total_JFK` = zone → JFK + JFK → zone
- `total_LGA` = zone → LaGuardia + LaGuardia → zone
- `jfk_share` = total_JFK / (total_JFK + total_LGA)
- `dominant_airport`: JFK-dominant if jfk_share > 0.60, LGA-dominant if lga_share > 0.60, otherwise mixed/boundary.

## Cluster-level airport influence summary

{sum_md.to_markdown(index=False)}

## Zone-level airport influence in JFK/LGA clusters

{zone_md.to_markdown(index=False)}

Main interpretation: if zones in the JFK cluster mostly have higher `total_JFK` than `total_LGA`, and zones in the LGA cluster mostly have higher `total_LGA` than `total_JFK`, this supports the interpretation of airport catchment areas / airport zones of influence.
"""
    report_out = OUTPUT_DIR / "all_day_k7_airport_influence_report.md"
    report_out.write_text(report)

    print("\nCluster summary:")
    print(summary.to_string(index=False))
    print("\nTop zone rows:")
    print(zone_inf.sort_values(["cluster", "total_airport_related"], ascending=[True, False]).head(30).to_string(index=False))
    print("\nSaved:")
    print(f"- {zone_out}")
    print(f"- {summary_out}")
    print(f"- {report_out}")


if __name__ == "__main__":
    main()
