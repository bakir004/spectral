"""Analyze movements between existing k=8 morning-commute spectral clusters.

This script does not recompute spectral clustering. It uses the already saved labels from:
  time_window_k8_clusters_min100/taxi_flow_clusters_morning_commute_k8_min100_labels.csv

Outputs:
  - morning_k8_cluster_movement_matrix.csv
  - morning_k8_cluster_movement_long.csv
  - morning_k8_cluster_identity_summary.csv
  - morning_k8_cluster_movement_report.md
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
OUTPUT_DIR = BASE_DIR / "time_window_k8_clusters_min100"

TRIPS_PARQUET = DATA_DIR / "yellow_tripdata_2025-01.parquet"
LOOKUP_CSV = DATA_DIR / "taxi_zone_lookup.csv"
LABELS_CSV = OUTPUT_DIR / "taxi_flow_clusters_morning_commute_k8_min100_labels.csv"

MORNING_HOURS = [6, 7, 8, 9]
N_CLUSTERS = 8
TOP_ZONES_PER_CLUSTER = 8


def comma_int(x: int | float) -> str:
    return f"{int(x):,}"


def infer_flow_role(row: pd.Series) -> str:
    """Simple flow-only label; final semantic interpretation should use maps/external data."""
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


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading existing morning k=8 labels...")
    labels = pd.read_csv(LABELS_CSV)
    lookup = pd.read_csv(LOOKUP_CSV)
    labels = labels.merge(lookup, on="LocationID", how="left")
    active_labels = labels[labels["cluster"] >= 0].copy()
    label_by_zone = dict(zip(active_labels["LocationID"], active_labels["cluster"]))

    print("Loading January 2025 yellow taxi trips for morning hours 06-09...")
    trips = pd.read_parquet(
        TRIPS_PARQUET,
        columns=["PULocationID", "DOLocationID", "tpep_pickup_datetime"],
    )
    trips["hour"] = trips["tpep_pickup_datetime"].dt.hour
    trips = trips[trips["hour"].isin(MORNING_HOURS)].copy()

    valid = trips[
        trips["PULocationID"].isin(label_by_zone)
        & trips["DOLocationID"].isin(label_by_zone)
        & (trips["PULocationID"] != trips["DOLocationID"])
    ].copy()
    valid["from_cluster"] = valid["PULocationID"].map(label_by_zone).astype(int)
    valid["to_cluster"] = valid["DOLocationID"].map(label_by_zone).astype(int)

    matrix = pd.crosstab(valid["from_cluster"], valid["to_cluster"]).reindex(
        index=range(N_CLUSTERS), columns=range(N_CLUSTERS), fill_value=0
    )
    matrix.index.name = "from_cluster"
    matrix.columns.name = "to_cluster"

    matrix_out = OUTPUT_DIR / "morning_k8_cluster_movement_matrix.csv"
    matrix.to_csv(matrix_out)

    long_rows = []
    for i in range(N_CLUSTERS):
        for j in range(N_CLUSTERS):
            trips_ij = int(matrix.loc[i, j])
            long_rows.append(
                {
                    "from_cluster": i,
                    "to_cluster": j,
                    "trips": trips_ij,
                    "is_internal": i == j,
                }
            )
    flows_long = pd.DataFrame(long_rows).sort_values(
        ["is_internal", "trips"], ascending=[True, False]
    )
    long_out = OUTPUT_DIR / "morning_k8_cluster_movement_long.csv"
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
    summary_out = OUTPUT_DIR / "morning_k8_cluster_identity_summary.csv"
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

    influx_out = OUTPUT_DIR / "morning_k8_clusters_ranked_by_total_influx.csv"
    outflux_out = OUTPUT_DIR / "morning_k8_clusters_ranked_by_total_outflux.csv"
    self_containment_out = OUTPUT_DIR / "morning_k8_clusters_ranked_by_intracluster_movement.csv"
    influx_ranking.to_csv(influx_out, index=False)
    outflux_ranking.to_csv(outflux_out, index=False)
    self_containment_ranking.to_csv(self_containment_out, index=False)

    # Markdown report for quick paper-facing inspection.
    report_out = OUTPUT_DIR / "morning_k8_cluster_movement_report.md"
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

    report = f"""# Morning k=8 inter-cluster movement analysis

Source labels: `{LABELS_CSV.name}`  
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
    report_out.write_text(report)

    print("\nRide-count matrix, rows=origin cluster, columns=destination cluster:")
    print(matrix.to_string())
    print("\nCluster identity summary:")
    print(summary[["cluster", "n_zones", "flow_role", "incoming_external", "outgoing_external", "net_in_minus_out", "top_zones_by_activity"]].to_string(index=False))
    print("\nSaved outputs:")
    print(f"- {matrix_out}")
    print(f"- {long_out}")
    print(f"- {summary_out}")
    print(f"- {influx_out}")
    print(f"- {outflux_out}")
    print(f"- {self_containment_out}")
    print(f"- {report_out}")


if __name__ == "__main__":
    main()
