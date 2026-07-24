from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np
import pandas as pd
from sklearn.cluster import SpectralClustering


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
TRIPS_PARQUET = DATA_DIR / "yellow_tripdata_2025-01.parquet"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"
OUTPUT_DIR = BASE_DIR / "hourly_eigengap_k_clusters"
K_SUMMARY_CSV = BASE_DIR / "k_selection" / "suggested_k_summary.csv"

MIN_ACTIVITY = 10
RANDOM_STATE = 42
BOROUGH_COLORS = {
    "Manhattan": "#e41a1c",      # red
    "Brooklyn": "#377eb8",       # blue
    "Queens": "#4daf4a",         # green
    "Bronx": "#984ea3",          # purple
    "Staten Island": "#ff7f00",  # orange
    "EWR": "#a65628",            # brown
    "Unknown": "#999999",        # gray
}


def build_normalized_shared_flow(trips: pd.DataFrame, location_ids: list[int]):
    """Build directed flow F and symmetric normalized similarity W.

    F[i, j] is the number of trips from zone i to zone j.
    For spectral clustering we use the undirected shared-flow matrix
    A = F + F.T, normalized by zone activity:
        W_ij = A_ij / sqrt(activity_i activity_j)
    where activity_i = pickups_i + dropoffs_i.
    """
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


def cluster_with_library(W_active: np.ndarray, n_clusters: int) -> np.ndarray:
    model = SpectralClustering(
        n_clusters=n_clusters,
        affinity="precomputed",
        assign_labels="kmeans",
        random_state=RANDOM_STATE,
        n_init=50,
    )
    return model.fit_predict(W_active)


def add_dominant_borough_labels(zones: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Assign each spectral cluster the borough that forms its largest share.

    This keeps colors deterministic across hourly maps: a cluster dominated by
    Manhattan is always red, Queens always green, etc., regardless of the
    arbitrary numeric label returned by SpectralClustering.
    """
    zones = zones.copy()
    zones["dominant_borough"] = "Unknown"

    for cluster_id in sorted(c for c in zones["cluster"].dropna().unique() if c >= 0):
        cluster_mask = zones["cluster"] == cluster_id
        dominant = zones.loc[cluster_mask, "borough"].value_counts().idxmax()
        zones.loc[cluster_mask, "dominant_borough"] = dominant

    return zones


def plot_clusters(zones: gpd.GeoDataFrame, hour: int, n_clusters: int, output: Path):
    zones = add_dominant_borough_labels(zones)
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

    for borough, color in BOROUGH_COLORS.items():
        subset = clustered[clustered["dominant_borough"] == borough]
        if len(subset) == 0:
            continue
        subset.plot(
            ax=ax,
            color=color,
            edgecolor="#444444",
            linewidth=0.25,
            label=borough,
        )

    ax.set_title(
        f"NYC taxi-flow spectral clustering, hour {hour:02d}:00--{hour + 1:02d}:00, eigengap k={n_clusters}",
        fontsize=14,
    )
    used_boroughs = sorted(clustered["dominant_borough"].unique())
    legend_handles = [
        Patch(facecolor=BOROUGH_COLORS.get(b, BOROUGH_COLORS["Unknown"]), label=b)
        for b in used_boroughs
    ]
    if len(low_activity) > 0:
        legend_handles.append(Patch(facecolor="#dddddd", label=f"< {MIN_ACTIVITY} rides"))
    ax.legend(
        handles=legend_handles,
        title="Dominant borough of cluster",
        loc="lower left",
        fontsize=8,
    )
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading taxi zones...")
    zones_base = gpd.read_file(ZONES_SHP).to_crs(epsg=4326)
    location_ids = sorted(zones_base["LocationID"].astype(int).tolist())

    k_summary = pd.read_csv(K_SUMMARY_CSV)
    hour_to_k = {
        int(row.period.replace("hour_", "")): int(row.suggested_k_by_eigengap)
        for row in k_summary.itertuples()
        if str(row.period).startswith("hour_")
    }

    print("Loading taxi trips...")
    trips = pd.read_parquet(
        TRIPS_PARQUET,
        columns=["PULocationID", "DOLocationID", "tpep_pickup_datetime"],
    )
    trips["hour"] = trips["tpep_pickup_datetime"].dt.hour

    summary_rows = []

    for hour in range(24):
        n_clusters = hour_to_k[hour]
        print(f"\nProcessing hour {hour:02d}:00--{hour + 1:02d}:00 with eigengap k={n_clusters}")
        hour_trips = trips[trips["hour"] == hour]
        F, W, valid, activity = build_normalized_shared_flow(hour_trips, location_ids)

        active_mask = activity >= MIN_ACTIVITY
        n_active = int(active_mask.sum())
        print(f"Trips in hour: {len(hour_trips):,}; valid inter-zone trips: {len(valid):,}")
        print(f"Active zones with at least {MIN_ACTIVITY} rides: {n_active}/{len(location_ids)}")

        labels = np.full(len(location_ids), -1, dtype=int)
        if n_active >= n_clusters:
            labels[active_mask] = cluster_with_library(W[np.ix_(active_mask, active_mask)], n_clusters)
        else:
            print(f"Skipping clustering: fewer than k={n_clusters} active zones")

        label_df = pd.DataFrame({"LocationID": location_ids, "cluster": labels})
        zones = zones_base.merge(label_df, on="LocationID", how="left")

        output = OUTPUT_DIR / f"taxi_flow_clusters_hour_{hour:02d}_eigengap_k{n_clusters}.png"
        plot_clusters(zones, hour, n_clusters, output)
        print(f"Saved: {output}")

        summary_rows.append(
            {
                "hour": hour,
                "trips": len(hour_trips),
                "valid_interzone_trips": len(valid),
                "active_zones": n_active,
                "filtered_zones": len(location_ids) - n_active,
                "eigengap_k": n_clusters,
            }
        )

    summary = pd.DataFrame(summary_rows)
    summary_path = OUTPUT_DIR / "hourly_eigengap_k_summary.csv"
    summary.to_csv(summary_path, index=False)
    print(f"\nSaved summary: {summary_path}")


if __name__ == "__main__":
    main()
