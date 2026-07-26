"""Compute PLUTO business/commercial ratios for morning k=7 taxi-flow clusters.

Uses existing outputs:
  - time_window_k7_clusters_min100/taxi_flow_clusters_morning_commute_k7_min100_labels.csv
  - time_window_k7_clusters_min100/morning_k7_cluster_identity_summary.csv
  - pluto_landuse_analysis/pluto_landuse_by_taxi_zone.csv

Outputs:
  - time_window_k7_clusters_min100/morning_k7_pluto_business_ratio_by_cluster.csv
  - time_window_k7_clusters_min100/morning_k7_pluto_business_influx_correlation.csv
  - time_window_k7_clusters_min100/morning_k7_pluto_business_ratio_report.md
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[2]
OUTPUT_DIR = BASE_DIR / "time_window_k7_clusters_min100"
PLUTO_ZONE_CSV = BASE_DIR / "pluto_landuse_analysis" / "pluto_landuse_by_taxi_zone.csv"
LABELS_CSV = OUTPUT_DIR / "taxi_flow_clusters_morning_commute_k7_min100_labels.csv"
FLOW_SUMMARY_CSV = OUTPUT_DIR / "morning_k7_cluster_identity_summary.csv"

FUNCTION_AREA_COLS = [
    "residential_area",
    "business_area",
    "industrial_area",
    "transportation_lotarea",
    "public_facility_lotarea",
    "open_space_lotarea",
    "parking_lotarea",
]


def comma_int(x: int | float) -> str:
    if pd.isna(x):
        return ""
    return f"{int(round(x)):,}"


def fmt_float(x: float, digits: int = 3) -> str:
    if pd.isna(x):
        return ""
    return f"{x:.{digits}f}"


def main() -> None:
    labels = pd.read_csv(LABELS_CSV)
    pluto = pd.read_csv(PLUTO_ZONE_CSV)
    flows = pd.read_csv(FLOW_SUMMARY_CSV)

    active = labels[labels["cluster"] >= 0][["LocationID", "cluster", "activity"]].copy()
    zone = active.merge(pluto, on="LocationID", how="left")

    # Fill missing PLUTO area values with 0 for aggregation.
    area_cols = [
        "lotarea",
        "bldgarea",
        "residential_area",
        "business_area",
        "office_area",
        "retail_area",
        "industrial_area",
        "transportation_lotarea",
        "public_facility_lotarea",
        "open_space_lotarea",
        "parking_lotarea",
        "unitsres",
        "unitstotal",
        "parcel_count",
    ]
    for c in area_cols:
        if c in zone.columns:
            zone[c] = pd.to_numeric(zone[c], errors="coerce").fillna(0)

    agg = zone.groupby("cluster")[area_cols].sum().reset_index()
    agg["n_zones"] = zone.groupby("cluster").size().reindex(agg["cluster"]).to_numpy()

    functional_total = agg[FUNCTION_AREA_COLS].sum(axis=1)
    built_res_business = agg["residential_area"] + agg["business_area"]
    non_business_functional = functional_total - agg["business_area"]

    agg["business_share_of_functional_area"] = agg["business_area"] / functional_total.replace(0, np.nan)
    agg["business_to_nonbusiness_ratio"] = agg["business_area"] / non_business_functional.replace(0, np.nan)
    agg["business_dominance_vs_residential"] = agg["business_area"] / built_res_business.replace(0, np.nan)
    agg["business_to_residential_ratio"] = agg["business_area"] / agg["residential_area"].replace(0, np.nan)
    agg["office_share_of_business"] = agg["office_area"] / agg["business_area"].replace(0, np.nan)
    agg["retail_share_of_business"] = agg["retail_area"] / agg["business_area"].replace(0, np.nan)
    agg["business_area_per_zone"] = agg["business_area"] / agg["n_zones"].replace(0, np.nan)

    # Dominant zone names by activity for interpretability.
    zone["zone_label"] = zone["zone"].fillna(zone["LocationID"].astype(str)) + " (" + zone["borough"].fillna("") + ")"
    top_zones = (
        zone.sort_values(["cluster", "activity"], ascending=[True, False])
        .groupby("cluster")["zone_label"]
        .apply(lambda s: "; ".join(s.head(8)))
        .rename("top_zones_by_activity")
        .reset_index()
    )
    agg = agg.merge(top_zones, on="cluster", how="left")

    flow_cols = [
        "cluster",
        "incoming_external",
        "outgoing_external",
        "net_in_minus_out",
        "incoming_total",
        "outgoing_total",
        "internal",
        "flow_role",
    ]
    result = flows[flow_cols].merge(agg, on="cluster", how="left")

    # Useful rankings.
    result["influx_rank"] = result["incoming_external"].rank(ascending=False, method="min").astype(int)
    result["net_influx_rank"] = result["net_in_minus_out"].rank(ascending=False, method="min").astype(int)
    result["business_share_rank"] = result["business_share_of_functional_area"].rank(ascending=False, method="min").astype(int)
    result["business_dominance_rank"] = result["business_dominance_vs_residential"].rank(ascending=False, method="min").astype(int)

    ordered_cols = [
        "cluster",
        "flow_role",
        "incoming_external",
        "outgoing_external",
        "net_in_minus_out",
        "incoming_total",
        "outgoing_total",
        "internal",
        "influx_rank",
        "net_influx_rank",
        "business_share_of_functional_area",
        "business_to_nonbusiness_ratio",
        "business_dominance_vs_residential",
        "business_to_residential_ratio",
        "business_share_rank",
        "business_dominance_rank",
        "business_area",
        "office_area",
        "retail_area",
        "residential_area",
        "functional_total_area",
        "n_zones",
        "top_zones_by_activity",
    ]
    result["functional_total_area"] = functional_total.to_numpy()
    result = result[ordered_cols].sort_values("incoming_external", ascending=False)

    out_csv = OUTPUT_DIR / "morning_k7_pluto_business_ratio_by_cluster.csv"
    result.to_csv(out_csv, index=False)

    # Correlations across clusters. n=7, so use as descriptive evidence only.
    metrics = [
        "business_share_of_functional_area",
        "business_to_nonbusiness_ratio",
        "business_dominance_vs_residential",
        "business_to_residential_ratio",
        "business_area",
        "office_area",
        "retail_area",
        "residential_area",
    ]
    flow_metrics = ["incoming_external", "net_in_minus_out", "incoming_total"]
    corr_rows = []
    for f in flow_metrics:
        for m in metrics:
            sub = result[[f, m]].replace([np.inf, -np.inf], np.nan).dropna()
            corr_rows.append(
                {
                    "flow_metric": f,
                    "landuse_metric": m,
                    "pearson_corr": sub[f].corr(sub[m], method="pearson") if len(sub) >= 2 else np.nan,
                    "spearman_corr": sub[f].corr(sub[m], method="spearman") if len(sub) >= 2 else np.nan,
                    "n_clusters": len(sub),
                }
            )
    corr = pd.DataFrame(corr_rows)
    corr_csv = OUTPUT_DIR / "morning_k7_pluto_business_influx_correlation.csv"
    corr.to_csv(corr_csv, index=False)

    # Markdown report.
    md = result.copy()
    int_cols = [
        "incoming_external",
        "outgoing_external",
        "net_in_minus_out",
        "business_area",
        "office_area",
        "retail_area",
        "residential_area",
        "functional_total_area",
    ]
    for c in int_cols:
        md[c] = md[c].map(comma_int)
    for c in [
        "business_share_of_functional_area",
        "business_to_nonbusiness_ratio",
        "business_dominance_vs_residential",
        "business_to_residential_ratio",
    ]:
        md[c] = md[c].map(lambda x: fmt_float(x, 3))

    compact_cols = [
        "cluster",
        "flow_role",
        "incoming_external",
        "net_in_minus_out",
        "business_share_of_functional_area",
        "business_to_nonbusiness_ratio",
        "business_dominance_vs_residential",
        "business_area",
        "residential_area",
        "top_zones_by_activity",
    ]

    corr_md = corr.sort_values(["flow_metric", "spearman_corr"], ascending=[True, False]).copy()
    corr_md["pearson_corr"] = corr_md["pearson_corr"].map(lambda x: fmt_float(x, 3))
    corr_md["spearman_corr"] = corr_md["spearman_corr"].map(lambda x: fmt_float(x, 3))

    report = f"""# Morning k=7 PLUTO business/commercial ratio by cluster

This table joins the morning k=7 spectral clusters to PLUTO land-use area proxies by taxi zone.

Key definitions:

- `business_share_of_functional_area` = business/commercial area divided by all measured functional area: residential + business + industrial + transport + public facilities + open space + parking.
- `business_to_nonbusiness_ratio` = business/commercial area divided by all non-business functional area.
- `business_dominance_vs_residential` = business/commercial area divided by residential + business/commercial area.
- `business_to_residential_ratio` = business/commercial area divided by residential area.

## Cluster table, sorted by external morning influx

{md[compact_cols].to_markdown(index=False)}

## Correlation between morning influx and PLUTO business/commercial metrics

Use cautiously because this is only n=7 clusters, but it is useful descriptive validation.

{corr_md.to_markdown(index=False)}

## Main reading

If the high-influx cluster also has the highest or among-highest business/commercial share/dominance, that supports interpreting morning influx as commuting into a business/employment cluster rather than arbitrary movement.

Outputs:

- `{out_csv.name}`
- `{corr_csv.name}`
"""
    report_path = OUTPUT_DIR / "morning_k7_pluto_business_ratio_report.md"
    report_path.write_text(report)

    print("Business/commercial ratio table sorted by external influx:")
    print(result[compact_cols].to_string(index=False))
    print("\nSaved:")
    print(f"- {out_csv}")
    print(f"- {corr_csv}")
    print(f"- {report_path}")


if __name__ == "__main__":
    main()
