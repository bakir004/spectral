from pathlib import Path

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
TRIPS_PARQUET = DATA_DIR / "yellow_tripdata_2025-01.parquet"
LOOKUP_CSV = DATA_DIR / "taxi_zone_lookup.csv"
LABELS_CSV = BASE_DIR / "time_window_k8_clusters_min100" / "taxi_flow_clusters_midday_k8_min100_labels.csv"
OUTPUT_DIR = BASE_DIR / "time_window_k8_clusters_min100"

MIDDAY_HOURS = [10, 11, 12, 13, 14, 15]
N_CLUSTERS = 8
AIRPORTS = {
    1: "Newark Airport",
    132: "JFK Airport",
    138: "LaGuardia Airport",
}


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    labels = pd.read_csv(LABELS_CSV)
    lookup = pd.read_csv(LOOKUP_CSV)
    label_by_zone = dict(zip(labels["LocationID"], labels["cluster"]))

    trips = pd.read_parquet(
        TRIPS_PARQUET,
        columns=["PULocationID", "DOLocationID", "tpep_pickup_datetime"],
    )
    trips["hour"] = trips["tpep_pickup_datetime"].dt.hour
    trips = trips[trips["hour"].isin(MIDDAY_HOURS)].copy()

    valid = trips[
        trips["PULocationID"].map(label_by_zone).fillna(-1).ge(0)
        & trips["DOLocationID"].map(label_by_zone).fillna(-1).ge(0)
        & (trips["PULocationID"] != trips["DOLocationID"])
    ].copy()
    valid["origin_cluster"] = valid["PULocationID"].map(label_by_zone).astype(int)
    valid["dest_cluster"] = valid["DOLocationID"].map(label_by_zone).astype(int)

    # Cluster of each airport zone.
    airport_cluster_rows = []
    for loc_id, name in AIRPORTS.items():
        airport_cluster_rows.append(
            {
                "LocationID": loc_id,
                "airport": name,
                "cluster": int(label_by_zone.get(loc_id, -1)),
                "activity": float(labels.loc[labels["LocationID"].eq(loc_id), "activity"].iloc[0]),
            }
        )
    airport_clusters = pd.DataFrame(airport_cluster_rows)
    airport_clusters.to_csv(OUTPUT_DIR / "midday_k8_airport_clusters.csv", index=False)

    # Overall cluster-level airport shares.
    cluster_rows = []
    airport_ids = set(AIRPORTS)
    for cluster_id in range(N_CLUSTERS):
        cluster_origin = valid["origin_cluster"].eq(cluster_id)
        cluster_dest = valid["dest_cluster"].eq(cluster_id)
        any_cluster = cluster_origin | cluster_dest
        total_touching_cluster = int(any_cluster.sum())
        airport_touching_cluster = int(
            (any_cluster & (valid["PULocationID"].isin(airport_ids) | valid["DOLocationID"].isin(airport_ids))).sum()
        )
        airport_pickups_from_cluster = int((cluster_origin & valid["DOLocationID"].isin(airport_ids)).sum())
        airport_dropoffs_to_cluster = int((cluster_dest & valid["PULocationID"].isin(airport_ids)).sum())
        outgoing_from_cluster = int(cluster_origin.sum())
        incoming_to_cluster = int(cluster_dest.sum())
        cluster_rows.append(
            {
                "cluster": cluster_id,
                "total_trips_touching_cluster": total_touching_cluster,
                "airport_related_trips_touching_cluster": airport_touching_cluster,
                "airport_related_share": airport_touching_cluster / total_touching_cluster if total_touching_cluster else 0,
                "trips_from_cluster_to_airports": airport_pickups_from_cluster,
                "share_of_cluster_outgoing_to_airports": airport_pickups_from_cluster / outgoing_from_cluster if outgoing_from_cluster else 0,
                "trips_from_airports_to_cluster": airport_dropoffs_to_cluster,
                "share_of_cluster_incoming_from_airports": airport_dropoffs_to_cluster / incoming_to_cluster if incoming_to_cluster else 0,
            }
        )
    cluster_summary = pd.DataFrame(cluster_rows)
    city_airport_share = (
        valid["PULocationID"].isin(airport_ids) | valid["DOLocationID"].isin(airport_ids)
    ).mean()
    cluster_summary["airport_related_lift_vs_city_valid_trips"] = (
        cluster_summary["airport_related_share"] / city_airport_share
    )
    cluster_summary.to_csv(OUTPUT_DIR / "midday_k8_airport_cluster_summary.csv", index=False)

    # Directed airport -> cluster and cluster -> airport flows by airport.
    directed_rows = []
    for loc_id, name in AIRPORTS.items():
        airport_origin = valid["PULocationID"].eq(loc_id)
        airport_dest = valid["DOLocationID"].eq(loc_id)
        for cluster_id in range(N_CLUSTERS):
            from_airport_to_cluster = int((airport_origin & valid["dest_cluster"].eq(cluster_id)).sum())
            from_cluster_to_airport = int((airport_dest & valid["origin_cluster"].eq(cluster_id)).sum())
            directed_rows.append(
                {
                    "airport_id": loc_id,
                    "airport": name,
                    "airport_cluster": int(label_by_zone.get(loc_id, -1)),
                    "other_cluster": cluster_id,
                    "from_airport_to_cluster": from_airport_to_cluster,
                    "from_cluster_to_airport": from_cluster_to_airport,
                    "net_airport_to_cluster": from_airport_to_cluster - from_cluster_to_airport,
                    "total_between_airport_and_cluster": from_airport_to_cluster + from_cluster_to_airport,
                }
            )
    directed = pd.DataFrame(directed_rows)
    directed.to_csv(OUTPUT_DIR / "midday_k8_airport_directed_cluster_flows.csv", index=False)

    # Top zone flows from each airport and to each airport.
    top_rows = []
    for loc_id, name in AIRPORTS.items():
        from_airport = (
            valid[valid["PULocationID"].eq(loc_id)]
            .groupby("DOLocationID")
            .size()
            .rename("trips")
            .reset_index()
            .rename(columns={"DOLocationID": "LocationID"})
        )
        from_airport["direction"] = "from_airport"
        to_airport = (
            valid[valid["DOLocationID"].eq(loc_id)]
            .groupby("PULocationID")
            .size()
            .rename("trips")
            .reset_index()
            .rename(columns={"PULocationID": "LocationID"})
        )
        to_airport["direction"] = "to_airport"
        both = pd.concat([from_airport, to_airport], ignore_index=True)
        both["airport_id"] = loc_id
        both["airport"] = name
        both["cluster"] = both["LocationID"].map(label_by_zone).astype(int)
        both = both.merge(lookup, on="LocationID", how="left")
        top_rows.append(both.sort_values("trips", ascending=False).groupby("direction").head(15))
    top_zone_flows = pd.concat(top_rows, ignore_index=True)
    top_zone_flows.to_csv(OUTPUT_DIR / "midday_k8_airport_top_zone_flows.csv", index=False)

    print("Airport clusters:")
    print(airport_clusters.to_string(index=False))
    print("\nCluster airport summary:")
    print(cluster_summary.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    print("\nDirected airport-cluster flows with total > 500:")
    print(
        directed[directed["total_between_airport_and_cluster"].gt(500)]
        .sort_values(["airport_id", "total_between_airport_and_cluster"], ascending=[True, False])
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
