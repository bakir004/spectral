"""Generate morning-commute k=7 spectral clusters and movement report.

This is the k=7 analogue of the existing k=8 morning analysis. It recomputes only the
morning-commute clustering, saves a cluster map and labels, then analyzes movement
between the resulting clusters.

Outputs are written to:
  spectral/time_window_k7_clusters_min100/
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

N_CLUSTERS = 7
MIN_ACTIVITY = 100
RANDOM_STATE = 42
MORNING_HOURS = [6, 7, 8, 9]
TOP_ZONES_PER_CLUSTER = 8

ROSE_PINE_COLORS = [
    "#eb6f92",  # love
    "#f6c177",  # gold
    "#ea9a97",  # rose
    "#31748f",  # pine
    "#9ccfd8",  # foam
    "#c4a7e7",  # iris
    "#3e8fb0",  # blue
]


def comma_int(x: int | float) -> str:
    return f"{int(x):,}"


def build_normalized_shared_flow(trips: pd.DataFrame, location_ids: list[int]):
    """Build directed flow F and symmetric normalized similarity W."""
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
    safe_activity = activity.copy()
    safe_activity[safe_activity == 0] = 1e-12

    W = A / np.sqrt(np.outer(safe_activity, safe_activity))
    np.fill_diagonal(W, 0.0)

    return F, W, valid, activity


def plot_clusters(zones: gpd.GeoDataFrame, output: Path) -> None:
    fig, ax = plt.subplots(figsize=(12, 12))

    low_activity = zones[zones["cluster"] < 0]
    clustered = zones[zones["cluster"] >= 0]

    if len(low_activity) > 0:
        low_activity.plot(
            ax=ax,
            color="#dddddd",
            edgecolor="#777777",
            linewidth=0.20,
            label=f"< {MIN_ACTIVITY} rides",
        )

    cmap = mcolors.ListedColormap(ROSE_PINE_COLORS[:N_CLUSTERS])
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


def infer_flow_role(row: pd.Series) -> str:
    ext_in = row["incoming_external"]
    ext_out = row["outgoing_external"]
    internal = row["internal"]
    external = ext_in + ext_out
    if external == 0:
        return "isolated/low external movement"

    net_share = row["net_in_minus_out"] / external
    internal_share = internal / row["total_trips_touching_cluster"] if row["total_trips_touching_cluster"] else 0

    if net_share >= 0.10:
        return "morning destination / employment attractor candidate"
    if net_share <= -0.15:
        return "morning origin / residential-source candidate"
    if internal_share >= 0.45:
        return "self-contained morning activity cluster"
    return "mixed / exchange cluster"


def make_movement_report(valid: pd.DataFrame, labels: pd.DataFrame, lookup: pd.DataFrame) -> None:
    active_labels = labels[labels["cluster"] >= 0].merge(lookup, on="LocationID", how="left")
    label_by_zone = dict(zip(active_labels["LocationID"], active_labels["cluster"]))

    valid = valid[
        valid["PULocationID"].isin(label_by_zone)
        & valid["DOLocationID"].isin(label_by_zone)
        & (valid["PULocationID"] != valid["DOLocationID"])
    ].copy()
    valid["from_cluster"] = valid["PULocationID"].map(label_by_zone).astype(int)
    valid["to_cluster"] = valid["DOLocationID"].map(label_by_zone).astype(int)

    matrix = pd.crosstab(valid["from_cluster"], valid["to_cluster"]).reindex(
        index=range(N_CLUSTERS), columns=range(N_CLUSTERS), fill_value=0
    )
    matrix.index.name = "from_cluster"
    matrix.columns.name = "to_cluster"
    matrix_out = OUTPUT_DIR / "morning_k7_cluster_movement_matrix.csv"
    matrix.to_csv(matrix_out)

    long_rows = []
    for i in range(N_CLUSTERS):
        for j in range(N_CLUSTERS):
            long_rows.append(
                {
                    "from_cluster": i,
                    "to_cluster": j,
                    "trips": int(matrix.loc[i, j]),
                    "is_internal": i == j,
                }
            )
    flows_long = pd.DataFrame(long_rows).sort_values(["is_internal", "trips"], ascending=[True, False])
    long_out = OUTPUT_DIR / "morning_k7_cluster_movement_long.csv"
    flows_long.to_csv(long_out, index=False)

    summary_rows = []
    for cluster_id in range(N_CLUSTERS):
        cluster_zones = active_labels[active_labels["cluster"] == cluster_id].copy()
        borough_counts = cluster_zones["Borough"].value_counts().to_dict()
        top_zones = (
            cluster_zones.sort_values("activity", ascending=False)
            .head(TOP_ZONES_PER_CLUSTER)
            .assign(zone_label=lambda d: d["Zone"] + " (" + d["Borough"] + ")")
        )

        incoming_total = int(matrix[cluster_id].sum())
        outgoing_total = int(matrix.loc[cluster_id].sum())
        internal = int(matrix.loc[cluster_id, cluster_id])
        incoming_external = incoming_total - internal
        outgoing_external = outgoing_total - internal
        net = incoming_external - outgoing_external
        total_touching = incoming_external + outgoing_external + internal

        top_external_dest = matrix.loc[cluster_id].drop(cluster_id).sort_values(ascending=False)
        top_external_origin = matrix[cluster_id].drop(cluster_id).sort_values(ascending=False)

        summary_rows.append(
            {
                "cluster": cluster_id,
                "n_zones": len(cluster_zones),
                "borough_counts": borough_counts,
                "top_zones_by_activity": "; ".join(top_zones["zone_label"].tolist()),
                "incoming_total": incoming_total,
                "outgoing_total": outgoing_total,
                "internal": internal,
                "incoming_external": incoming_external,
                "outgoing_external": outgoing_external,
                "net_in_minus_out": net,
                "external_in_out_ratio": incoming_external / outgoing_external if outgoing_external else np.inf,
                "total_trips_touching_cluster": total_touching,
                "largest_external_destination": int(top_external_dest.index[0]),
                "largest_external_destination_trips": int(top_external_dest.iloc[0]),
                "largest_external_origin": int(top_external_origin.index[0]),
                "largest_external_origin_trips": int(top_external_origin.iloc[0]),
            }
        )

    summary = pd.DataFrame(summary_rows)
    summary["flow_role"] = summary.apply(infer_flow_role, axis=1)
    summary_out = OUTPUT_DIR / "morning_k7_cluster_identity_summary.csv"
    summary.to_csv(summary_out, index=False)

    influx_ranking = summary.sort_values("incoming_total", ascending=False)[
        ["cluster", "incoming_total", "incoming_external", "internal", "top_zones_by_activity"]
    ].copy()
    outflux_ranking = summary.sort_values("outgoing_total", ascending=False)[
        ["cluster", "outgoing_total", "outgoing_external", "internal", "top_zones_by_activity"]
    ].copy()
    self_containment_ranking = summary.assign(
        internal_share_of_touching=lambda d: d["internal"] / d["total_trips_touching_cluster"],
        internal_share_of_outgoing=lambda d: d["internal"] / d["outgoing_total"],
    ).sort_values("internal", ascending=False)[
        [
            "cluster",
            "internal",
            "internal_share_of_touching",
            "internal_share_of_outgoing",
            "total_trips_touching_cluster",
            "top_zones_by_activity",
        ]
    ].copy()

    influx_out = OUTPUT_DIR / "morning_k7_clusters_ranked_by_total_influx.csv"
    outflux_out = OUTPUT_DIR / "morning_k7_clusters_ranked_by_total_outflux.csv"
    self_containment_out = OUTPUT_DIR / "morning_k7_clusters_ranked_by_intracluster_movement.csv"
    influx_ranking.to_csv(influx_out, index=False)
    outflux_ranking.to_csv(outflux_out, index=False)
    self_containment_ranking.to_csv(self_containment_out, index=False)

    matrix_md = matrix.map(comma_int).to_markdown()
    top_external_md = flows_long[~flows_long["is_internal"]].head(20).copy()
    top_external_md["trips"] = top_external_md["trips"].map(comma_int)

    summary_md = summary[
        [
            "cluster",
            "n_zones",
            "flow_role",
            "incoming_external",
            "outgoing_external",
            "net_in_minus_out",
            "top_zones_by_activity",
        ]
    ].copy()
    for col in ["incoming_external", "outgoing_external", "net_in_minus_out"]:
        summary_md[col] = summary_md[col].map(comma_int)

    influx_md = influx_ranking.copy()
    outflux_md = outflux_ranking.copy()
    self_md = self_containment_ranking.copy()
    for df, cols in [
        (influx_md, ["incoming_total", "incoming_external", "internal"]),
        (outflux_md, ["outgoing_total", "outgoing_external", "internal"]),
        (self_md, ["internal", "total_trips_touching_cluster"]),
    ]:
        for col in cols:
            df[col] = df[col].map(comma_int)
    for col in ["internal_share_of_touching", "internal_share_of_outgoing"]:
        self_md[col] = self_md[col].map(lambda x: f"{x:.2%}")

    report = f"""# Morning k=7 inter-cluster movement analysis

Source labels: `taxi_flow_clusters_morning_commute_k7_min100_labels.csv`  
Trip data: `{TRIPS_PARQUET.name}`  
Time window: pickup hours {MORNING_HOURS}  
Filtered to active clustered zones and inter-zone taxi trips.

Valid morning inter-zone trips used: **{len(valid):,}**

## Ride-count matrix: rows = origin cluster, columns = destination cluster

{matrix_md}

## Cluster identity summary from morning flows and dominant zones

{summary_md.to_markdown(index=False)}

## Clusters ranked by total influx

`incoming_total` includes both external arrivals from other clusters and internal trips that start/end inside the same cluster.

{influx_md.to_markdown(index=False)}

## Clusters ranked by total outflux

`outgoing_total` includes both external departures to other clusters and internal trips that start/end inside the same cluster.

{outflux_md.to_markdown(index=False)}

## Clusters ranked by intracluster movement / self-containment

`internal` is the number of rides whose origin and destination are both in the same cluster.

{self_md.to_markdown(index=False)}

## Top 20 external cluster-to-cluster movements

{top_external_md[["from_cluster", "to_cluster", "trips"]].to_markdown(index=False)}

Note: `flow_role` is inferred only from morning movement balance. It should be treated as a hypothesis and checked against the cluster map and external data.
"""
    report_out = OUTPUT_DIR / "morning_k7_cluster_movement_report.md"
    report_out.write_text(report)

    print("\nRide-count matrix, rows=origin cluster, columns=destination cluster:")
    print(matrix.to_string())
    print("\nCluster identity summary:")
    print(summary[["cluster", "n_zones", "flow_role", "incoming_external", "outgoing_external", "net_in_minus_out", "top_zones_by_activity"]].to_string(index=False))
    print("\nSaved movement outputs:")
    for path in [matrix_out, long_out, summary_out, influx_out, outflux_out, self_containment_out, report_out]:
        print(f"- {path}")


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading taxi zones...")
    zones_base = gpd.read_file(ZONES_SHP).to_crs(epsg=4326)
    location_ids = sorted(zones_base["LocationID"].astype(int).tolist())

    print("Loading taxi trips...")
    trips = pd.read_parquet(
        TRIPS_PARQUET,
        columns=["PULocationID", "DOLocationID", "tpep_pickup_datetime"],
    )
    trips["hour"] = trips["tpep_pickup_datetime"].dt.hour
    window_trips = trips[trips["hour"].isin(MORNING_HOURS)].copy()

    print(f"Clustering morning commute only: hours {MORNING_HOURS}")
    _F, W, valid, activity = build_normalized_shared_flow(window_trips, location_ids)

    active_mask = activity >= MIN_ACTIVITY
    n_active = int(active_mask.sum())
    print(f"Trips: {len(window_trips):,}; valid inter-zone trips: {len(valid):,}")
    print(f"Active zones with at least {MIN_ACTIVITY} rides: {n_active}/{len(location_ids)}")

    labels_arr = np.full(len(location_ids), -1, dtype=int)
    if n_active < N_CLUSTERS:
        raise RuntimeError(f"Fewer than k={N_CLUSTERS} active zones")

    model = SpectralClustering(
        n_clusters=N_CLUSTERS,
        affinity="precomputed",
        assign_labels="kmeans",
        random_state=RANDOM_STATE,
        n_init=50,
    )
    labels_arr[active_mask] = model.fit_predict(W[np.ix_(active_mask, active_mask)])

    label_df = pd.DataFrame({"LocationID": location_ids, "cluster": labels_arr, "activity": activity})
    labels_path = OUTPUT_DIR / "taxi_flow_clusters_morning_commute_k7_min100_labels.csv"
    label_df.to_csv(labels_path, index=False)

    zones = zones_base.merge(label_df, on="LocationID", how="left")
    image_path = OUTPUT_DIR / "taxi_flow_clusters_morning_commute_k7_min100.png"
    plot_clusters(zones, image_path)

    clustered_labels = labels_arr[labels_arr >= 0]
    clustered_boroughs = zones.loc[zones["cluster"] >= 0, "borough"].to_numpy()
    ari = adjusted_rand_score(clustered_boroughs, clustered_labels) if len(clustered_labels) else np.nan
    nmi = normalized_mutual_info_score(clustered_boroughs, clustered_labels) if len(clustered_labels) else np.nan
    summary = pd.DataFrame(
        [
            {
                "window": "morning_commute",
                "label": "Morning commute",
                "hours": MORNING_HOURS,
                "k": N_CLUSTERS,
                "min_activity": MIN_ACTIVITY,
                "trips": len(window_trips),
                "valid_interzone_trips": len(valid),
                "active_zones": n_active,
                "filtered_zones": len(location_ids) - n_active,
                "ari_vs_borough_active_zones": ari,
                "nmi_vs_borough_active_zones": nmi,
                "cluster_zone_counts": pd.Series(clustered_labels).value_counts().sort_index().to_dict(),
            }
        ]
    )
    summary_path = OUTPUT_DIR / "morning_k7_clustering_summary.csv"
    summary.to_csv(summary_path, index=False)

    print(f"Saved cluster image: {image_path}")
    print(f"Saved labels: {labels_path}")
    print(f"Saved clustering summary: {summary_path}")
    print(f"ARI vs boroughs on active zones only: {ari:.4f}")
    print(f"NMI vs boroughs on active zones only: {nmi:.4f}")

    lookup = pd.read_csv(LOOKUP_CSV)
    make_movement_report(valid, label_df, lookup)


if __name__ == "__main__":
    main()
