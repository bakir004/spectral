"""Compute JFK/LGA/other ride ratios for every taxi zone under all-day k=7 labels.

For each taxi zone, counts all-day inter-zone rides touching that zone:
  - rides between the zone and JFK (both directions)
  - rides between the zone and LaGuardia (both directions)
  - all other inter-zone rides touching the zone

This lets us see whether the airport clusters are uniquely airport-oriented, or
whether other zones/clusters have stronger airport ratios.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "code" / "results" / "all_day_k7_clusters_min100"
TRIPS_PARQUET = DATA_DIR / "yellow_tripdata_2025-01.parquet"
LOOKUP_CSV = DATA_DIR / "taxi_zone_lookup.csv"
LABELS_CSV = OUTPUT_DIR / "taxi_flow_clusters_all_day_k7_min100_labels.csv"

JFK_ID = 132
LGA_ID = 138


def comma_int(x):
    return "" if pd.isna(x) else f"{int(round(x)):,}"


def fmt(x, d=4):
    return "" if pd.isna(x) else f"{x:.{d}f}"


def main() -> None:
    labels = pd.read_csv(LABELS_CSV)
    lookup = pd.read_csv(LOOKUP_CSV)
    zones = labels.merge(lookup, on="LocationID", how="left")
    zone_ids = zones["LocationID"].astype(int).tolist()

    trips = pd.read_parquet(TRIPS_PARQUET, columns=["PULocationID", "DOLocationID"])
    trips = trips[
        trips["PULocationID"].isin(zone_ids)
        & trips["DOLocationID"].isin(zone_ids)
        & (trips["PULocationID"] != trips["DOLocationID"])
    ].copy()

    outgoing = trips.groupby("PULocationID").size().rename("outgoing_total")
    incoming = trips.groupby("DOLocationID").size().rename("incoming_total")

    rows = []
    for zid in zone_ids:
        outgoing_total = int(outgoing.get(zid, 0))
        incoming_total = int(incoming.get(zid, 0))
        total_touching = outgoing_total + incoming_total

        # Directional airport counts.
        to_jfk = int(((trips["PULocationID"] == zid) & (trips["DOLocationID"] == JFK_ID)).sum()) if zid != JFK_ID else 0
        from_jfk = int(((trips["PULocationID"] == JFK_ID) & (trips["DOLocationID"] == zid)).sum()) if zid != JFK_ID else 0
        to_lga = int(((trips["PULocationID"] == zid) & (trips["DOLocationID"] == LGA_ID)).sum()) if zid != LGA_ID else 0
        from_lga = int(((trips["PULocationID"] == LGA_ID) & (trips["DOLocationID"] == zid)).sum()) if zid != LGA_ID else 0

        total_jfk = to_jfk + from_jfk
        total_lga = to_lga + from_lga
        airport_related = total_jfk + total_lga
        other_touching = total_touching - airport_related

        rows.append({
            "LocationID": zid,
            "outgoing_total": outgoing_total,
            "incoming_total": incoming_total,
            "total_touching": total_touching,
            "to_JFK": to_jfk,
            "from_JFK": from_jfk,
            "total_JFK": total_jfk,
            "to_LGA": to_lga,
            "from_LGA": from_lga,
            "total_LGA": total_lga,
            "airport_related_total": airport_related,
            "other_zone_total": other_touching,
        })

    result = zones.merge(pd.DataFrame(rows), on="LocationID", how="left")
    result["jfk_ratio_of_all"] = result["total_JFK"] / result["total_touching"].replace(0, np.nan)
    result["lga_ratio_of_all"] = result["total_LGA"] / result["total_touching"].replace(0, np.nan)
    result["airport_ratio_of_all"] = result["airport_related_total"] / result["total_touching"].replace(0, np.nan)
    result["other_ratio_of_all"] = result["other_zone_total"] / result["total_touching"].replace(0, np.nan)
    result["jfk_share_of_airport"] = result["total_JFK"] / result["airport_related_total"].replace(0, np.nan)
    result["lga_share_of_airport"] = result["total_LGA"] / result["airport_related_total"].replace(0, np.nan)
    result["jfk_lga_log_ratio"] = np.log10((result["total_JFK"] + 1) / (result["total_LGA"] + 1))
    result["airport_preference"] = np.select(
        [result["jfk_share_of_airport"] > 0.60, result["lga_share_of_airport"] > 0.60],
        ["JFK-dominant", "LGA-dominant"],
        default="mixed/boundary",
    )
    result.loc[result["airport_related_total"] == 0, "airport_preference"] = "no airport rides"
    result["is_airport_zone"] = result["LocationID"].isin([JFK_ID, LGA_ID])

    out_csv = OUTPUT_DIR / "all_day_k7_airport_ratios_all_zones.csv"
    result.sort_values("airport_ratio_of_all", ascending=False).to_csv(out_csv, index=False)

    # Cluster-level totals and ratios across all clusters.
    cluster = result[result["cluster"] >= 0].groupby("cluster").agg(
        n_zones=("LocationID", "size"),
        total_touching=("total_touching", "sum"),
        total_JFK=("total_JFK", "sum"),
        total_LGA=("total_LGA", "sum"),
        airport_related_total=("airport_related_total", "sum"),
        other_zone_total=("other_zone_total", "sum"),
        median_airport_ratio=("airport_ratio_of_all", "median"),
        median_jfk_share_of_airport=("jfk_share_of_airport", "median"),
        median_lga_share_of_airport=("lga_share_of_airport", "median"),
    ).reset_index()
    cluster["jfk_ratio_of_all"] = cluster["total_JFK"] / cluster["total_touching"].replace(0, np.nan)
    cluster["lga_ratio_of_all"] = cluster["total_LGA"] / cluster["total_touching"].replace(0, np.nan)
    cluster["airport_ratio_of_all"] = cluster["airport_related_total"] / cluster["total_touching"].replace(0, np.nan)
    cluster["other_ratio_of_all"] = cluster["other_zone_total"] / cluster["total_touching"].replace(0, np.nan)
    cluster["jfk_share_of_airport"] = cluster["total_JFK"] / cluster["airport_related_total"].replace(0, np.nan)
    cluster["lga_share_of_airport"] = cluster["total_LGA"] / cluster["airport_related_total"].replace(0, np.nan)
    cluster_out = OUTPUT_DIR / "all_day_k7_airport_ratios_by_cluster.csv"
    cluster.sort_values("airport_ratio_of_all", ascending=False).to_csv(cluster_out, index=False)

    # Markdown report with the most important rankings.
    cluster_md = cluster.sort_values("airport_ratio_of_all", ascending=False).copy()
    for c in ["total_touching", "total_JFK", "total_LGA", "airport_related_total", "other_zone_total"]:
        cluster_md[c] = cluster_md[c].map(comma_int)
    for c in ["jfk_ratio_of_all", "lga_ratio_of_all", "airport_ratio_of_all", "other_ratio_of_all", "jfk_share_of_airport", "lga_share_of_airport", "median_airport_ratio", "median_jfk_share_of_airport", "median_lga_share_of_airport"]:
        cluster_md[c] = cluster_md[c].map(lambda x: fmt(x, 4))

    top_cols = ["LocationID", "Zone", "Borough", "cluster", "total_touching", "total_JFK", "total_LGA", "airport_related_total", "airport_ratio_of_all", "jfk_share_of_airport", "lga_share_of_airport", "airport_preference"]
    top_airport_ratio = result[~result["is_airport_zone"]].sort_values("airport_ratio_of_all", ascending=False).head(40)[top_cols].copy()
    top_jfk_share = result[(~result["is_airport_zone"]) & (result["airport_related_total"] >= 100)].sort_values("jfk_share_of_airport", ascending=False).head(30)[top_cols].copy()
    top_lga_share = result[(~result["is_airport_zone"]) & (result["airport_related_total"] >= 100)].sort_values("lga_share_of_airport", ascending=False).head(30)[top_cols].copy()

    def format_zone_md(df):
        df = df.copy()
        for c in ["total_touching", "total_JFK", "total_LGA", "airport_related_total"]:
            df[c] = df[c].map(comma_int)
        for c in ["airport_ratio_of_all", "jfk_share_of_airport", "lga_share_of_airport"]:
            df[c] = df[c].map(lambda x: fmt(x, 4))
        return df

    report = f"""# All-day k=7 airport ratios for every taxi zone

For every taxi zone, this counts all inter-zone all-day taxi rides touching that zone and partitions them into:

- JFK-related rides: zone ↔ JFK Airport
- LaGuardia-related rides: zone ↔ LaGuardia Airport
- other-zone rides: all other inter-zone rides touching the zone

Airport zones themselves are excluded from the zone rankings below because their same-airport ratio is not meaningful.

## Cluster-level airport ratios

{cluster_md.to_markdown(index=False)}

## Top zones by airport-related ratio of all taxi rides

{format_zone_md(top_airport_ratio).to_markdown(index=False)}

## Top JFK-dominant zones among zones with at least 100 airport-related rides

{format_zone_md(top_jfk_share).to_markdown(index=False)}

## Top LaGuardia-dominant zones among zones with at least 100 airport-related rides

{format_zone_md(top_lga_share).to_markdown(index=False)}

Outputs:

- `{out_csv.name}`
- `{cluster_out.name}`
"""
    report_out = OUTPUT_DIR / "all_day_k7_airport_ratios_all_zones_report.md"
    report_out.write_text(report)

    print("Cluster-level airport ratios:")
    print(cluster.sort_values("airport_ratio_of_all", ascending=False).to_string(index=False))
    print("\nSaved:")
    print(f"- {out_csv}")
    print(f"- {cluster_out}")
    print(f"- {report_out}")


if __name__ == "__main__":
    main()
