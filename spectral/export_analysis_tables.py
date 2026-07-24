from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import SpectralClustering


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
TRIPS_PARQUET = DATA_DIR / "yellow_tripdata_2025-01.parquet"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"
PLUTO_ZONE_CSV = BASE_DIR / "pluto_landuse_analysis" / "pluto_landuse_by_taxi_zone.csv"
LIQUOR_ZONE_CSV = BASE_DIR / "liquor_license_analysis" / "liquor_license_counts_by_taxi_zone.csv"
OUTPUT_DIR = BASE_DIR / "analysis_tables"

N_CLUSTERS = 7
MIN_ACTIVITY = 10
RANDOM_STATE = 42


def build_flow(trips: pd.DataFrame, location_ids: list[int]):
    id_to_idx = {loc_id: idx for idx, loc_id in enumerate(location_ids)}
    n = len(location_ids)
    valid = trips[
        trips["PULocationID"].isin(id_to_idx)
        & trips["DOLocationID"].isin(id_to_idx)
        & (trips["PULocationID"] != trips["DOLocationID"])
    ].copy()

    F = np.zeros((n, n), dtype=np.float64)
    if len(valid) > 0:
        pu_idx = valid["PULocationID"].map(id_to_idx).to_numpy()
        do_idx = valid["DOLocationID"].map(id_to_idx).to_numpy()
        np.add.at(F, (pu_idx, do_idx), 1.0)

    A = F + F.T
    np.fill_diagonal(A, 0.0)
    activity = F.sum(axis=1) + F.sum(axis=0)
    safe_activity = activity.copy()
    safe_activity[safe_activity == 0] = 1e-12
    W = A / np.sqrt(np.outer(safe_activity, safe_activity))
    np.fill_diagonal(W, 0.0)
    return F, W, activity


def cluster(W_active: np.ndarray):
    model = SpectralClustering(
        n_clusters=N_CLUSTERS,
        affinity="precomputed",
        assign_labels="kmeans",
        random_state=RANDOM_STATE,
        n_init=50,
    )
    return model.fit_predict(W_active)


def align_labels(labels: np.ndarray, reference: np.ndarray):
    aligned = labels.copy()
    valid = (labels >= 0) & (reference >= 0)
    overlap = np.zeros((N_CLUSTERS, N_CLUSTERS), dtype=int)
    for c in range(N_CLUSTERS):
        for r in range(N_CLUSTERS):
            overlap[c, r] = np.sum(valid & (labels == c) & (reference == r))
    current_ids, reference_ids = linear_sum_assignment(-overlap)
    mapping = dict(zip(current_ids, reference_ids))
    for c, r in mapping.items():
        aligned[labels == c] = r
    return aligned


def cluster_flow_metrics(F: np.ndarray, labels: np.ndarray):
    rows = []
    for c in sorted(x for x in np.unique(labels) if x >= 0):
        mask = labels == c
        internal = F[np.ix_(mask, mask)].sum()
        outgoing = F[np.ix_(mask, ~mask)].sum()
        incoming = F[np.ix_(~mask, mask)].sum()
        total_involving = internal + outgoing + incoming
        rows.append({
            "cluster": int(c),
            "internal_trips": float(internal),
            "outgoing_trips": float(outgoing),
            "incoming_trips": float(incoming),
            "external_trips": float(outgoing + incoming),
            "total_involving_trips": float(total_involving),
            "internal_ratio": float(internal / total_involving) if total_involving else np.nan,
            "divergence": float(outgoing - incoming),
            "divergence_ratio": float((outgoing - incoming) / (outgoing + incoming)) if outgoing + incoming else np.nan,
        })
    return pd.DataFrame(rows)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    zones = gpd.read_file(ZONES_SHP).to_crs(epsg=4326)
    base = zones[["LocationID", "zone", "borough"]].copy()
    location_ids = sorted(base["LocationID"].astype(int).tolist())

    trips = pd.read_parquet(
        TRIPS_PARQUET,
        columns=["PULocationID", "DOLocationID", "tpep_pickup_datetime"],
    )
    trips["hour"] = trips["tpep_pickup_datetime"].dt.hour

    pluto_cols = [
        "LocationID", "residential_area", "business_area", "office_area", "retail_area",
        "industrial_area", "transportation_lotarea", "unitsres", "residential_dominance",
        "business_dominance", "business_residential_log_ratio", "dominant_function",
    ]
    pluto = pd.read_csv(PLUTO_ZONE_CSV, usecols=lambda c: c in pluto_cols)
    liquor = pd.read_csv(LIQUOR_ZONE_CSV)

    # All-day reference labels for color/cluster consistency.
    _, W_ref, activity_ref = build_flow(trips, location_ids)
    ref_mask = activity_ref >= MIN_ACTIVITY
    reference_labels = np.full(len(location_ids), -1, dtype=int)
    reference_labels[ref_mask] = cluster(W_ref[np.ix_(ref_mask, ref_mask)])

    zone_hour_rows = []
    cluster_hour_rows = []
    intercluster_rows = []

    for hour in range(24):
        print(f"Exporting hour {hour:02d}")
        ht = trips[trips["hour"] == hour]
        F, W, activity = build_flow(ht, location_ids)
        active = activity >= MIN_ACTIVITY

        labels = np.full(len(location_ids), -1, dtype=int)
        labels[active] = cluster(W[np.ix_(active, active)])
        labels = align_labels(labels, reference_labels)

        pickups = F.sum(axis=1)
        dropoffs = F.sum(axis=0)
        zone_df = base.copy()
        zone_df["hour"] = hour
        zone_df["cluster"] = labels
        zone_df["pickup_count"] = pickups
        zone_df["dropoff_count"] = dropoffs
        zone_df["activity"] = activity
        zone_df["net_outflow"] = pickups - dropoffs
        zone_df["net_outflow_ratio"] = np.where(activity > 0, (pickups - dropoffs) / activity, np.nan)
        zone_hour_rows.append(zone_df)

        merged = zone_df.merge(pluto, on="LocationID", how="left").merge(liquor, on=["LocationID", "zone", "borough"], how="left")
        flow_metrics = cluster_flow_metrics(F, labels)

        for c in sorted(x for x in np.unique(labels) if x >= 0):
            part = merged[merged["cluster"] == c]
            row = {
                "hour": hour,
                "cluster": int(c),
                "zone_count": len(part),
                "dominant_borough": part["borough"].mode().iat[0] if len(part) else None,
                "pickup_count": part["pickup_count"].sum(),
                "dropoff_count": part["dropoff_count"].sum(),
                "activity": part["activity"].sum(),
                "liquor_license_count": part.get("liquor_license_count", pd.Series(dtype=float)).sum(),
                "nightlife_license_count": part.get("nightlife_license_count", pd.Series(dtype=float)).sum(),
                "residential_area": part["residential_area"].sum(),
                "business_area": part["business_area"].sum(),
                "office_area": part["office_area"].sum(),
                "retail_area": part["retail_area"].sum(),
                "unitsres": part["unitsres"].sum(),
                "dominant_pluto_function": part["dominant_function"].mode().iat[0] if part["dominant_function"].notna().any() else None,
            }
            row.update(flow_metrics[flow_metrics["cluster"] == c].iloc[0].to_dict())
            cluster_hour_rows.append(row)

        for a in sorted(x for x in np.unique(labels) if x >= 0):
            for b in sorted(x for x in np.unique(labels) if x >= 0):
                intercluster_rows.append({
                    "hour": hour,
                    "from_cluster": int(a),
                    "to_cluster": int(b),
                    "trips": float(F[np.ix_(labels == a, labels == b)].sum()),
                })

    zone_hour = pd.concat(zone_hour_rows, ignore_index=True)
    cluster_hour = pd.DataFrame(cluster_hour_rows)
    intercluster = pd.DataFrame(intercluster_rows)

    zone_hour.to_csv(OUTPUT_DIR / "zone_hour_features_k7.csv", index=False)
    cluster_hour.to_csv(OUTPUT_DIR / "cluster_hour_profiles_k7.csv", index=False)
    intercluster.to_csv(OUTPUT_DIR / "intercluster_flows_hourly_k7.csv", index=False)

    # Compact summaries useful for reading without opening images.
    cluster_hour.sort_values(["hour", "cluster"]).to_csv(OUTPUT_DIR / "cluster_hour_profiles_k7_sorted.csv", index=False)
    print(f"Saved tables to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
