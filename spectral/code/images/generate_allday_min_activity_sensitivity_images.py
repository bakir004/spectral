"""Generate all-day spectral clustering images for min-activity sensitivity.

Uses the same normalized shared-flow spectral clustering pipeline as
code/images/generate_allday_cluster_images.py, but varies MIN_ACTIVITY.
Default outputs cover k=4..6 and min_activity in 20, 50, 100, 200, 500.
"""

from argparse import ArgumentParser
from pathlib import Path

import geopandas as gpd
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import KMeans

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
TRIPS_PARQUET = DATA_DIR / "yellow_tripdata_2025-01.parquet"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"

RANDOM_STATE = 42
KMEANS_N_INIT = 50
COLORS = [
    "#eb6f92", "#f6c177", "#ea9a97", "#31748f", "#9ccfd8",
    "#c4a7e7", "#3e8fb0", "#f9e2af", "#94e2d5", "#89b4fa",
]


def build_normalized_shared_flow(trips: pd.DataFrame, location_ids: list[int]):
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
    return W, valid, activity


def spectral_cluster_from_affinity(W_active: np.ndarray, n_clusters: int) -> np.ndarray:
    degrees = W_active.sum(axis=1)
    inv_sqrt_degrees = np.zeros_like(degrees, dtype=np.float64)
    positive = degrees > 0
    inv_sqrt_degrees[positive] = 1.0 / np.sqrt(degrees[positive])

    normalized_affinity = W_active * inv_sqrt_degrees[:, None] * inv_sqrt_degrees[None, :]
    laplacian = np.eye(W_active.shape[0]) - normalized_affinity

    eigenvalues, eigenvectors = np.linalg.eigh(laplacian)
    embedding = eigenvectors[:, np.argsort(eigenvalues)[:n_clusters]]

    row_norms = np.linalg.norm(embedding, axis=1, keepdims=True)
    row_norms[row_norms == 0] = 1.0
    embedding = embedding / row_norms

    return KMeans(n_clusters=n_clusters, random_state=RANDOM_STATE, n_init=KMEANS_N_INIT).fit_predict(embedding)


def plot_clusters(zones: gpd.GeoDataFrame, output: Path, n_clusters: int, min_activity: int):
    fig, ax = plt.subplots(figsize=(12, 12))
    low_activity = zones[zones["cluster"] < 0]
    clustered = zones[zones["cluster"] >= 0]

    if len(low_activity) > 0:
        low_activity.plot(ax=ax, color="#dddddd", edgecolor="#777777", linewidth=0.20)

    cmap = mcolors.ListedColormap(COLORS[:n_clusters])
    clustered.plot(
        ax=ax,
        column="cluster",
        categorical=True,
        cmap=cmap,
        vmin=0,
        vmax=n_clusters - 1,
        edgecolor="#444444",
        linewidth=0.25,
        legend=False,
    )

    handles = [Patch(facecolor=COLORS[i], edgecolor="#444444", label=str(i)) for i in range(n_clusters)]
    ax.legend(
        handles=handles,
        title=f"Spectral cluster\nmin activity {min_activity}",
        loc="lower center",
        bbox_to_anchor=(0.5, -0.02),
        ncol=min(n_clusters, 5),
        frameon=True,
        fontsize=22,
        title_fontsize=23,
    )
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)


def align_labels_to_reference(labels: np.ndarray, reference_labels: np.ndarray) -> np.ndarray:
    """Relabel a partition so colors match the reference partition as closely as possible."""
    common = (labels >= 0) & (reference_labels >= 0)
    if not common.any():
        return labels

    test_clusters = sorted(np.unique(labels[labels >= 0]))
    ref_clusters = sorted(np.unique(reference_labels[reference_labels >= 0]))
    test_index = {cluster: i for i, cluster in enumerate(test_clusters)}
    ref_index = {cluster: j for j, cluster in enumerate(ref_clusters)}

    overlap = np.zeros((len(test_clusters), len(ref_clusters)), dtype=int)
    for test, ref in zip(labels[common], reference_labels[common]):
        overlap[test_index[test], ref_index[ref]] += 1

    row_ind, col_ind = linear_sum_assignment(-overlap)
    mapping = {test_clusters[row]: ref_clusters[col] for row, col in zip(row_ind, col_ind)}

    unused_ref = [cluster for cluster in ref_clusters if cluster not in mapping.values()]
    for cluster in test_clusters:
        if cluster not in mapping:
            mapping[cluster] = unused_ref.pop(0) if unused_ref else cluster

    aligned = labels.copy()
    for old_cluster, new_cluster in mapping.items():
        aligned[labels == old_cluster] = new_cluster
    return aligned


def compute_labels(n_clusters, min_activity, location_ids, W, activity):
    active_mask = activity >= min_activity
    labels = np.full(len(location_ids), -1, dtype=int)
    labels[active_mask] = spectral_cluster_from_affinity(W[np.ix_(active_mask, active_mask)], n_clusters)
    return labels, active_mask


def save_one(n_clusters, min_activity, labels, active_mask, zones_base, location_ids, activity):
    output_dir = BASE_DIR / "code" / "results" / f"all_day_k{n_clusters}_clusters_min{min_activity}"
    output_dir.mkdir(parents=True, exist_ok=True)

    label_df = pd.DataFrame({"LocationID": location_ids, "cluster": labels, "activity": activity})
    labels_path = output_dir / f"taxi_flow_clusters_all_day_k{n_clusters}_min{min_activity}_labels.csv"
    label_df.to_csv(labels_path, index=False)

    zones = zones_base.merge(label_df, on="LocationID", how="left")
    image_path = output_dir / f"taxi_flow_clusters_all_day_k{n_clusters}_min{min_activity}.png"
    plot_clusters(zones, image_path, n_clusters, min_activity)

    print(f"k={n_clusters}, min_activity={min_activity}: active={int(active_mask.sum())}; saved {image_path}")


def main():
    parser = ArgumentParser()
    parser.add_argument("--k", nargs="*", type=int, default=[4, 5, 6])
    parser.add_argument("--min-activities", nargs="*", type=int, default=[20, 50, 100, 200, 500])
    args = parser.parse_args()

    if max(args.k) > len(COLORS):
        raise ValueError(f"Need at least {max(args.k)} colors; only {len(COLORS)} configured")

    print("Loading taxi zones...")
    zones_base = gpd.read_file(ZONES_SHP).to_crs(epsg=4326)
    location_ids = sorted(zones_base["LocationID"].astype(int).tolist())

    print("Loading all-day taxi trips...")
    trips = pd.read_parquet(TRIPS_PARQUET, columns=["PULocationID", "DOLocationID"])
    W, valid, activity = build_normalized_shared_flow(trips, location_ids)
    print(f"Trips: {len(trips):,}; valid inter-zone trips: {len(valid):,}")

    for n_clusters in args.k:
        reference_labels, _ = compute_labels(n_clusters, 100, location_ids, W, activity)
        for min_activity in args.min_activities:
            labels, active_mask = compute_labels(n_clusters, min_activity, location_ids, W, activity)
            labels = align_labels_to_reference(labels, reference_labels)
            save_one(n_clusters, min_activity, labels, active_mask, zones_base, location_ids, activity)


if __name__ == "__main__":
    main()
