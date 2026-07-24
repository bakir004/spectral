from pathlib import Path

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
TRIPS_PARQUET = DATA_DIR / "yellow_tripdata_2025-01.parquet"
LOOKUP_CSV = DATA_DIR / "taxi_zone_lookup.csv"
LABELS_CSV = BASE_DIR / "time_window_k8_clusters_min100" / "taxi_flow_clusters_morning_commute_k8_min100_labels.csv"
OUTPUT_DIR = BASE_DIR / "time_window_k8_clusters_min100"

MORNING_HOURS = [6, 7, 8, 9]
N_CLUSTERS = 8


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    trips = pd.read_parquet(
        TRIPS_PARQUET,
        columns=["PULocationID", "DOLocationID", "tpep_pickup_datetime"],
    )
    trips["hour"] = trips["tpep_pickup_datetime"].dt.hour
    trips = trips[trips["hour"].isin(MORNING_HOURS)].copy()

    labels = pd.read_csv(LABELS_CSV)
    label_by_zone = dict(zip(labels["LocationID"], labels["cluster"]))

    valid = trips[
        trips["PULocationID"].map(label_by_zone).fillna(-1).ge(0)
        & trips["DOLocationID"].map(label_by_zone).fillna(-1).ge(0)
        & (trips["PULocationID"] != trips["DOLocationID"])
    ].copy()
    valid["origin_cluster"] = valid["PULocationID"].map(label_by_zone).astype(int)
    valid["dest_cluster"] = valid["DOLocationID"].map(label_by_zone).astype(int)

    flow_matrix = pd.crosstab(valid["origin_cluster"], valid["dest_cluster"]).reindex(
        index=range(N_CLUSTERS), columns=range(N_CLUSTERS), fill_value=0
    )
    flow_matrix.to_csv(OUTPUT_DIR / "morning_k8_intercluster_flow_matrix.csv")

    divergence_rows = []
    for cluster_id in range(N_CLUSTERS):
        outgoing_total = int(flow_matrix.loc[cluster_id].sum())
        incoming_total = int(flow_matrix[cluster_id].sum())
        internal = int(flow_matrix.loc[cluster_id, cluster_id])
        outgoing_external = outgoing_total - internal
        incoming_external = incoming_total - internal
        divergence = incoming_external - outgoing_external
        total_external = incoming_external + outgoing_external
        divergence_rows.append(
            {
                "cluster": cluster_id,
                "incoming_total": incoming_total,
                "outgoing_total": outgoing_total,
                "internal": internal,
                "incoming_external": incoming_external,
                "outgoing_external": outgoing_external,
                "net_divergence_in_minus_out": divergence,
                "divergence_share": divergence / total_external if total_external else 0,
                "incoming_outgoing_ratio": incoming_external / outgoing_external
                if outgoing_external
                else np.inf,
            }
        )
    divergence = pd.DataFrame(divergence_rows)
    divergence.to_csv(OUTPUT_DIR / "morning_k8_cluster_divergence.csv", index=False)

    flow_rows = []
    for i in range(N_CLUSTERS):
        for j in range(N_CLUSTERS):
            if i != j and flow_matrix.loc[i, j] > 0:
                flow_rows.append(
                    {"from_cluster": i, "to_cluster": j, "trips": int(flow_matrix.loc[i, j])}
                )
    flows = pd.DataFrame(flow_rows).sort_values("trips", ascending=False)
    flows.to_csv(OUTPUT_DIR / "morning_k8_intercluster_flows_long.csv", index=False)

    zone_out = (
        valid.groupby(["origin_cluster", "PULocationID"])
        .size()
        .rename("outgoing")
        .reset_index()
        .rename(columns={"origin_cluster": "cluster", "PULocationID": "LocationID"})
    )
    zone_in = (
        valid.groupby(["dest_cluster", "DOLocationID"])
        .size()
        .rename("incoming")
        .reset_index()
        .rename(columns={"dest_cluster": "cluster", "DOLocationID": "LocationID"})
    )
    zone = labels[["LocationID", "cluster"]].merge(zone_in, on=["LocationID", "cluster"], how="left")
    zone = zone.merge(zone_out, on=["LocationID", "cluster"], how="left")
    zone[["incoming", "outgoing"]] = zone[["incoming", "outgoing"]].fillna(0)
    zone["net_in_minus_out"] = zone["incoming"] - zone["outgoing"]
    lookup = pd.read_csv(LOOKUP_CSV)
    zone = zone.merge(lookup, on="LocationID", how="left")
    zone[zone["cluster"] >= 0].sort_values("net_in_minus_out", ascending=False).to_csv(
        OUTPUT_DIR / "morning_k8_top_net_destination_zones.csv", index=False
    )

    print("Saved:")
    print(OUTPUT_DIR / "morning_k8_intercluster_flow_matrix.csv")
    print(OUTPUT_DIR / "morning_k8_cluster_divergence.csv")
    print(OUTPUT_DIR / "morning_k8_intercluster_flows_long.csv")
    print(OUTPUT_DIR / "morning_k8_top_net_destination_zones.csv")


if __name__ == "__main__":
    main()
