"""Generate nightlife k=7 spectral clusters, movement report, and liquor-license validation.

Nightlife window: pickup hours [20, 21, 22, 23, 0, 1, 2, 3].
Outputs are written to spectral/time_window_k7_clusters_min100/.
"""

from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import SpectralClustering
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "time_window_k7_clusters_min100"
TRIPS_PARQUET = DATA_DIR / "yellow_tripdata_2025-01.parquet"
LOOKUP_CSV = DATA_DIR / "taxi_zone_lookup.csv"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"
LIQUOR_ZONE_CSV = BASE_DIR / "liquor_license_analysis" / "liquor_license_counts_by_taxi_zone.csv"

# Keep the k=7 cluster assignment unchanged, but exclude airport zones from the
# nightlife validation statistics so airport passenger flows do not affect the
# nightlife interpretation.
AIRPORT_LOCATION_IDS = {1, 132, 138}  # Newark/EWR, JFK, LaGuardia

N_CLUSTERS = 7
MIN_ACTIVITY = 100
RANDOM_STATE = 42
NIGHTLIFE_HOURS = [20, 21, 22, 23, 0, 1, 2, 3]
TOP_ZONES_PER_CLUSTER = 8
COLORS = ["#eb6f92", "#f6c177", "#ea9a97", "#31748f", "#9ccfd8", "#c4a7e7", "#3e8fb0"]


def comma_int(x):
    return "" if pd.isna(x) else f"{int(round(x)):,}"


def fmt(x, d=3):
    return "" if pd.isna(x) else f"{x:.{d}f}"


def build_normalized_shared_flow(trips, location_ids):
    id_to_idx = {loc_id: idx for idx, loc_id in enumerate(location_ids)}
    n = len(location_ids)
    valid = trips[
        trips["PULocationID"].isin(id_to_idx)
        & trips["DOLocationID"].isin(id_to_idx)
        & (trips["PULocationID"] != trips["DOLocationID"])
    ].copy()
    pu_idx = valid["PULocationID"].map(id_to_idx).to_numpy()
    do_idx = valid["DOLocationID"].map(id_to_idx).to_numpy()
    F = np.zeros((n, n), dtype=np.float64)
    np.add.at(F, (pu_idx, do_idx), 1.0)
    A = F + F.T
    np.fill_diagonal(A, 0.0)
    activity = F.sum(axis=1) + F.sum(axis=0)
    safe = activity.copy()
    safe[safe == 0] = 1e-12
    W = A / np.sqrt(np.outer(safe, safe))
    np.fill_diagonal(W, 0.0)
    return F, W, valid, activity


def plot_clusters(zones, output):
    fig, ax = plt.subplots(figsize=(12, 12))
    low = zones[zones["cluster"] < 0]
    clustered = zones[zones["cluster"] >= 0]
    if len(low):
        low.plot(ax=ax, color="#dddddd", edgecolor="#777777", linewidth=0.20)
    cmap = mcolors.ListedColormap(COLORS[:N_CLUSTERS])
    clustered.plot(
        ax=ax,
        column="cluster",
        categorical=True,
        cmap=cmap,
        vmin=0,
        vmax=N_CLUSTERS - 1,
        edgecolor="#444444",
        linewidth=0.25,
        legend=True,
        legend_kwds={"title": "Spectral cluster", "loc": "lower left", "fontsize": 14},
    )
    legend = ax.get_legend()
    if legend is not None:
        legend.get_title().set_fontsize(16)
        for text in legend.get_texts():
            text.set_fontsize(14)
        for handle in legend.legend_handles:
            handle.set_markersize(14)
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)


def infer_flow_role(row):
    ext_in, ext_out, internal = row["incoming_external"], row["outgoing_external"], row["internal"]
    external = ext_in + ext_out
    if external == 0:
        return "isolated/low external movement"
    net_share = row["net_in_minus_out"] / external
    internal_share = internal / row["total_trips_touching_cluster"] if row["total_trips_touching_cluster"] else 0
    if net_share >= 0.10:
        return "nightlife destination / evening attractor candidate"
    if net_share <= -0.15:
        return "nightlife source / departure-region candidate"
    if internal_share >= 0.45:
        return "self-contained nightlife activity cluster"
    return "mixed / exchange cluster"


def movement_report(valid, labels, lookup):
    active = labels[(labels["cluster"] >= 0) & (~labels["LocationID"].isin(AIRPORT_LOCATION_IDS))].merge(lookup, on="LocationID", how="left")
    label_by_zone = dict(zip(active["LocationID"], active["cluster"]))
    valid = valid[
        valid["PULocationID"].isin(label_by_zone)
        & valid["DOLocationID"].isin(label_by_zone)
        & (~valid["PULocationID"].isin(AIRPORT_LOCATION_IDS))
        & (~valid["DOLocationID"].isin(AIRPORT_LOCATION_IDS))
        & (valid["PULocationID"] != valid["DOLocationID"])
    ].copy()
    valid["from_cluster"] = valid["PULocationID"].map(label_by_zone).astype(int)
    valid["to_cluster"] = valid["DOLocationID"].map(label_by_zone).astype(int)
    matrix = pd.crosstab(valid["from_cluster"], valid["to_cluster"]).reindex(index=range(N_CLUSTERS), columns=range(N_CLUSTERS), fill_value=0)
    matrix.index.name = "from_cluster"
    matrix.columns.name = "to_cluster"
    matrix_out = OUTPUT_DIR / "nightlife_k7_cluster_movement_matrix.csv"
    matrix.to_csv(matrix_out)

    flows_long = pd.DataFrame([
        {"from_cluster": i, "to_cluster": j, "trips": int(matrix.loc[i, j]), "is_internal": i == j}
        for i in range(N_CLUSTERS) for j in range(N_CLUSTERS)
    ]).sort_values(["is_internal", "trips"], ascending=[True, False])
    long_out = OUTPUT_DIR / "nightlife_k7_cluster_movement_long.csv"
    flows_long.to_csv(long_out, index=False)

    rows = []
    for c in range(N_CLUSTERS):
        cz = active[active["cluster"] == c].copy()
        top_zones = cz.sort_values("activity", ascending=False).head(TOP_ZONES_PER_CLUSTER)
        top_label = "; ".join((top_zones["Zone"] + " (" + top_zones["Borough"] + ")").tolist())
        incoming_total = int(matrix[c].sum())
        outgoing_total = int(matrix.loc[c].sum())
        internal = int(matrix.loc[c, c])
        incoming_external = incoming_total - internal
        outgoing_external = outgoing_total - internal
        total_touching = incoming_external + outgoing_external + internal
        rows.append({
            "cluster": c,
            "n_zones": len(cz),
            "borough_counts": cz["Borough"].value_counts().to_dict(),
            "top_zones_by_activity": top_label,
            "incoming_total": incoming_total,
            "outgoing_total": outgoing_total,
            "internal": internal,
            "incoming_external": incoming_external,
            "outgoing_external": outgoing_external,
            "net_in_minus_out": incoming_external - outgoing_external,
            "external_in_out_ratio": incoming_external / outgoing_external if outgoing_external else np.inf,
            "total_trips_touching_cluster": total_touching,
        })
    summary = pd.DataFrame(rows)
    summary["flow_role"] = summary.apply(infer_flow_role, axis=1)
    summary_out = OUTPUT_DIR / "nightlife_k7_cluster_identity_summary.csv"
    summary.to_csv(summary_out, index=False)

    influx = summary.sort_values("incoming_total", ascending=False)[["cluster", "incoming_total", "incoming_external", "internal", "top_zones_by_activity"]]
    outflux = summary.sort_values("outgoing_total", ascending=False)[["cluster", "outgoing_total", "outgoing_external", "internal", "top_zones_by_activity"]]
    selfc = summary.assign(
        internal_share_of_touching=lambda d: d["internal"] / d["total_trips_touching_cluster"],
        internal_share_of_outgoing=lambda d: d["internal"] / d["outgoing_total"],
    ).sort_values("internal", ascending=False)[["cluster", "internal", "internal_share_of_touching", "internal_share_of_outgoing", "total_trips_touching_cluster", "top_zones_by_activity"]]
    influx.to_csv(OUTPUT_DIR / "nightlife_k7_clusters_ranked_by_total_influx.csv", index=False)
    outflux.to_csv(OUTPUT_DIR / "nightlife_k7_clusters_ranked_by_total_outflux.csv", index=False)
    selfc.to_csv(OUTPUT_DIR / "nightlife_k7_clusters_ranked_by_intracluster_movement.csv", index=False)

    def md_int(df, cols):
        df = df.copy()
        for col in cols:
            df[col] = df[col].map(comma_int)
        return df

    summary_md = md_int(summary[["cluster", "n_zones", "flow_role", "incoming_external", "outgoing_external", "net_in_minus_out", "top_zones_by_activity"]], ["incoming_external", "outgoing_external", "net_in_minus_out"])
    influx_md = md_int(influx, ["incoming_total", "incoming_external", "internal"])
    outflux_md = md_int(outflux, ["outgoing_total", "outgoing_external", "internal"])
    self_md = md_int(selfc, ["internal", "total_trips_touching_cluster"])
    for col in ["internal_share_of_touching", "internal_share_of_outgoing"]:
        self_md[col] = self_md[col].map(lambda x: f"{x:.2%}")
    top_external = flows_long[~flows_long["is_internal"]].head(20).copy()
    top_external["trips"] = top_external["trips"].map(comma_int)

    report = f"""# Nightlife k=7 inter-cluster movement analysis

Time window: pickup hours {NIGHTLIFE_HOURS}  
Valid non-airport nightlife inter-zone trips used: **{len(valid):,}**

## Ride-count matrix: rows = origin cluster, columns = destination cluster

{matrix.map(comma_int).to_markdown()}

## Cluster identity summary from nightlife flows and dominant zones

{summary_md.to_markdown(index=False)}

## Clusters ranked by total influx

{influx_md.to_markdown(index=False)}

## Clusters ranked by total outflux

{outflux_md.to_markdown(index=False)}

## Clusters ranked by intracluster movement / self-containment

{self_md.to_markdown(index=False)}

## Top 20 external cluster-to-cluster movements

{top_external[["from_cluster", "to_cluster", "trips"]].to_markdown(index=False)}
"""
    report_out = OUTPUT_DIR / "nightlife_k7_cluster_movement_report.md"
    report_out.write_text(report)
    return summary, matrix


def liquor_validation(labels, movement_summary):
    liquor = pd.read_csv(LIQUOR_ZONE_CSV)
    active = labels[(labels["cluster"] >= 0) & (~labels["LocationID"].isin(AIRPORT_LOCATION_IDS))][["LocationID", "cluster", "activity"]]
    z = active.merge(liquor, on="LocationID", how="left")
    for col in ["liquor_license_count", "nightlife_license_count"]:
        z[col] = pd.to_numeric(z[col], errors="coerce").fillna(0)
    z["zone_label"] = z["zone"].fillna(z["LocationID"].astype(str)) + " (" + z["borough"].fillna("") + ")"

    agg = z.groupby("cluster").agg(
        n_zones=("LocationID", "size"),
        taxi_activity=("activity", "sum"),
        liquor_license_count=("liquor_license_count", "sum"),
        nightlife_license_count=("nightlife_license_count", "sum"),
    ).reset_index()
    agg["liquor_per_zone"] = agg["liquor_license_count"] / agg["n_zones"]
    agg["nightlife_licenses_per_zone"] = agg["nightlife_license_count"] / agg["n_zones"]
    agg["nightlife_share_of_licenses"] = agg["nightlife_license_count"] / agg["liquor_license_count"].replace(0, np.nan)
    total_nightlife = agg["nightlife_license_count"].sum()
    agg["share_of_all_nightlife_licenses"] = agg["nightlife_license_count"] / total_nightlife if total_nightlife else np.nan

    top_license_zones = (z.sort_values(["cluster", "nightlife_license_count"], ascending=[True, False])
        .groupby("cluster")["zone_label"].apply(lambda s: "; ".join(s.head(8))).rename("top_zones_by_nightlife_licenses").reset_index())
    result = movement_summary[["cluster", "flow_role", "incoming_external", "outgoing_external", "net_in_minus_out", "internal"]].merge(agg, on="cluster", how="left").merge(top_license_zones, on="cluster", how="left")
    result["influx_rank"] = result["incoming_external"].rank(ascending=False, method="min").astype(int)
    result["nightlife_license_rank"] = result["nightlife_license_count"].rank(ascending=False, method="min").astype(int)
    result["nightlife_per_zone_rank"] = result["nightlife_licenses_per_zone"].rank(ascending=False, method="min").astype(int)
    result = result.sort_values("nightlife_license_count", ascending=False)

    out_csv = OUTPUT_DIR / "nightlife_k7_liquor_by_cluster.csv"
    result.to_csv(out_csv, index=False)

    metrics = ["liquor_license_count", "nightlife_license_count", "liquor_per_zone", "nightlife_licenses_per_zone", "share_of_all_nightlife_licenses"]
    flow_metrics = ["incoming_external", "net_in_minus_out", "internal", "taxi_activity"]
    corr_rows = []
    for f in flow_metrics:
        for m in metrics:
            sub = result[[f, m]].replace([np.inf, -np.inf], np.nan).dropna()
            corr_rows.append({"flow_metric": f, "license_metric": m, "pearson_corr": sub[f].corr(sub[m]) if len(sub) >= 2 else np.nan, "spearman_corr": sub[f].corr(sub[m], method="spearman") if len(sub) >= 2 else np.nan, "n_clusters": len(sub)})
    corr = pd.DataFrame(corr_rows)
    corr_csv = OUTPUT_DIR / "nightlife_k7_liquor_cluster_correlation.csv"
    corr.to_csv(corr_csv, index=False)

    md = result.copy()
    for col in ["incoming_external", "outgoing_external", "net_in_minus_out", "internal", "taxi_activity", "liquor_license_count", "nightlife_license_count"]:
        md[col] = md[col].map(comma_int)
    for col in ["liquor_per_zone", "nightlife_licenses_per_zone", "nightlife_share_of_licenses", "share_of_all_nightlife_licenses"]:
        md[col] = md[col].map(lambda x: fmt(x, 3))
    compact = ["cluster", "flow_role", "incoming_external", "net_in_minus_out", "internal", "nightlife_license_count", "nightlife_licenses_per_zone", "share_of_all_nightlife_licenses", "top_zones_by_nightlife_licenses"]
    corr_md = corr.sort_values(["flow_metric", "spearman_corr"], ascending=[True, False]).copy()
    corr_md["pearson_corr"] = corr_md["pearson_corr"].map(lambda x: fmt(x, 3))
    corr_md["spearman_corr"] = corr_md["spearman_corr"].map(lambda x: fmt(x, 3))

    report = f"""# Nightlife k=7 liquor-license validation

Liquor-license counts are aggregated from non-airport taxi zones into the generated k=7 nightlife clusters. The cluster assignment is unchanged; airport zones are excluded only from these validation statistics.

## Cluster table, sorted by nightlife-proxy license count

{md[compact].to_markdown(index=False)}

## Correlation between nightlife movement and liquor-license metrics

Use cautiously because this is only n=7 clusters.

{corr_md.to_markdown(index=False)}

Main validation idea: clusters with high nightlife taxi activity, strong nightlife inflow, or high self-contained nighttime movement should also concentrate nightlife-proxy liquor licenses.

Outputs:

- `{out_csv.name}`
- `{corr_csv.name}`
"""
    report_out = OUTPUT_DIR / "nightlife_k7_liquor_validation_report.md"
    report_out.write_text(report)
    return result, corr


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    zones_base = gpd.read_file(ZONES_SHP).to_crs(epsg=4326)
    location_ids = sorted(zones_base["LocationID"].astype(int).tolist())
    trips = pd.read_parquet(TRIPS_PARQUET, columns=["PULocationID", "DOLocationID", "tpep_pickup_datetime"])
    trips["hour"] = trips["tpep_pickup_datetime"].dt.hour
    window_trips = trips[trips["hour"].isin(NIGHTLIFE_HOURS)].copy()

    print(f"Clustering nightlife only: hours {NIGHTLIFE_HOURS}")
    _F, W, valid, activity = build_normalized_shared_flow(window_trips, location_ids)
    active_mask = activity >= MIN_ACTIVITY
    print(f"Trips: {len(window_trips):,}; valid inter-zone trips: {len(valid):,}")
    print(f"Active zones with at least {MIN_ACTIVITY} rides: {int(active_mask.sum())}/{len(location_ids)}")

    labels_arr = np.full(len(location_ids), -1, dtype=int)
    labels_arr[active_mask] = SpectralClustering(n_clusters=N_CLUSTERS, affinity="precomputed", assign_labels="kmeans", random_state=RANDOM_STATE, n_init=50).fit_predict(W[np.ix_(active_mask, active_mask)])
    label_df = pd.DataFrame({"LocationID": location_ids, "cluster": labels_arr, "activity": activity})
    labels_path = OUTPUT_DIR / "taxi_flow_clusters_nightlife_k7_min100_labels.csv"
    label_df.to_csv(labels_path, index=False)

    zones = zones_base.merge(label_df, on="LocationID", how="left")
    image_path = OUTPUT_DIR / "taxi_flow_clusters_nightlife_k7_min100.png"
    plot_clusters(zones, image_path)

    clustered_labels = labels_arr[labels_arr >= 0]
    clustered_boroughs = zones.loc[zones["cluster"] >= 0, "borough"].to_numpy()
    ari = adjusted_rand_score(clustered_boroughs, clustered_labels)
    nmi = normalized_mutual_info_score(clustered_boroughs, clustered_labels)
    pd.DataFrame([{"window": "nightlife", "hours": NIGHTLIFE_HOURS, "k": N_CLUSTERS, "min_activity": MIN_ACTIVITY, "trips": len(window_trips), "valid_interzone_trips": len(valid), "active_zones": int(active_mask.sum()), "filtered_zones": len(location_ids) - int(active_mask.sum()), "ari_vs_borough_active_zones": ari, "nmi_vs_borough_active_zones": nmi, "cluster_zone_counts": pd.Series(clustered_labels).value_counts().sort_index().to_dict()}]).to_csv(OUTPUT_DIR / "nightlife_k7_clustering_summary.csv", index=False)

    lookup = pd.read_csv(LOOKUP_CSV)
    movement_summary, _ = movement_report(valid, label_df, lookup)
    liquor_result, _ = liquor_validation(label_df, movement_summary)

    print(f"Saved cluster image: {image_path}")
    print(f"Saved labels: {labels_path}")
    print(f"Saved movement report: {OUTPUT_DIR / 'nightlife_k7_cluster_movement_report.md'}")
    print(f"Saved liquor validation report: {OUTPUT_DIR / 'nightlife_k7_liquor_validation_report.md'}")
    print("\nLiquor validation table:")
    print(liquor_result[["cluster", "incoming_external", "net_in_minus_out", "internal", "nightlife_license_count", "nightlife_licenses_per_zone", "top_zones_by_nightlife_licenses"]].to_string(index=False))


if __name__ == "__main__":
    main()
