from pathlib import Path

import geopandas as gpd
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import SpectralClustering


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
TRIPS_PARQUET = DATA_DIR / "yellow_tripdata_2025-01.parquet"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"
OUTPUT_DIR = BASE_DIR / "hourly_k7_clusters"

N_CLUSTERS = 7
MIN_ACTIVITY = 10
RANDOM_STATE = 42
ROSE_PINE_COLORS = [
    "#eb6f92",  # love
    "#f6c177",  # gold
    "#ebbcba",  # rose
    "#31748f",  # pine
    "#9ccfd8",  # foam
    "#c4a7e7",  # iris
    "#6e6a86",  # muted
]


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


def cluster_with_library(W_active: np.ndarray) -> np.ndarray:
    model = SpectralClustering(
        n_clusters=N_CLUSTERS,
        affinity="precomputed",
        assign_labels="kmeans",
        random_state=RANDOM_STATE,
        n_init=50,
    )
    return model.fit_predict(W_active)


def align_labels_to_reference(labels: np.ndarray, reference_labels: np.ndarray) -> np.ndarray:
    """Relabel clusters to maximize overlap with a reference clustering.

    SpectralClustering assigns arbitrary numeric labels each run. This keeps
    colors comparable across hours by mapping current labels to the all-day
    reference labels using maximum overlap on zones present in both labelings.
    """
    aligned = labels.copy()
    valid = (labels >= 0) & (reference_labels >= 0)
    if valid.sum() == 0:
        return aligned

    overlap = np.zeros((N_CLUSTERS, N_CLUSTERS), dtype=int)
    for current in range(N_CLUSTERS):
        for reference in range(N_CLUSTERS):
            overlap[current, reference] = np.sum(
                valid & (labels == current) & (reference_labels == reference)
            )

    current_ids, reference_ids = linear_sum_assignment(-overlap)
    mapping = {current: reference for current, reference in zip(current_ids, reference_ids)}
    for current, reference in mapping.items():
        aligned[labels == current] = reference
    return aligned


def plot_clusters(zones: gpd.GeoDataFrame, hour: int, output: Path):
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
        legend_kwds={"title": "Spectral cluster", "loc": "lower left", "fontsize": 8},
    )

    ax.set_title(
        f"NYC taxi-flow spectral clustering, hour {hour:02d}:00--{hour + 1:02d}:00, k={N_CLUSTERS}",
        fontsize=14,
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

    print("Loading taxi trips...")
    trips = pd.read_parquet(
        TRIPS_PARQUET,
        columns=["PULocationID", "DOLocationID", "tpep_pickup_datetime"],
    )
    trips["hour"] = trips["tpep_pickup_datetime"].dt.hour

    print("Computing all-day reference clustering for stable colors...")
    _, W_ref, _, activity_ref = build_normalized_shared_flow(trips, location_ids)
    ref_active_mask = activity_ref >= MIN_ACTIVITY
    reference_labels = np.full(len(location_ids), -1, dtype=int)
    reference_labels[ref_active_mask] = cluster_with_library(
        W_ref[np.ix_(ref_active_mask, ref_active_mask)]
    )

    summary_rows = []

    for hour in range(24):
        print(f"\nProcessing hour {hour:02d}:00--{hour + 1:02d}:00")
        hour_trips = trips[trips["hour"] == hour]
        F, W, valid, activity = build_normalized_shared_flow(hour_trips, location_ids)

        active_mask = activity >= MIN_ACTIVITY
        n_active = int(active_mask.sum())
        print(f"Trips in hour: {len(hour_trips):,}; valid inter-zone trips: {len(valid):,}")
        print(f"Active zones with at least {MIN_ACTIVITY} rides: {n_active}/{len(location_ids)}")

        labels = np.full(len(location_ids), -1, dtype=int)
        if n_active >= N_CLUSTERS:
            labels[active_mask] = cluster_with_library(W[np.ix_(active_mask, active_mask)])
            labels = align_labels_to_reference(labels, reference_labels)
        else:
            print(f"Skipping clustering: fewer than k={N_CLUSTERS} active zones")

        label_df = pd.DataFrame({"LocationID": location_ids, "cluster": labels})
        zones = zones_base.merge(label_df, on="LocationID", how="left")

        output = OUTPUT_DIR / f"taxi_flow_clusters_hour_{hour:02d}_k{N_CLUSTERS}.png"
        plot_clusters(zones, hour, output)
        print(f"Saved: {output}")

        summary_rows.append(
            {
                "hour": hour,
                "trips": len(hour_trips),
                "valid_interzone_trips": len(valid),
                "active_zones": n_active,
                "filtered_zones": len(location_ids) - n_active,
            }
        )

    summary = pd.DataFrame(summary_rows)
    summary_path = OUTPUT_DIR / f"hourly_k{N_CLUSTERS}_summary.csv"
    summary.to_csv(summary_path, index=False)
    print(f"\nSaved summary: {summary_path}")


if __name__ == "__main__":
    main()
