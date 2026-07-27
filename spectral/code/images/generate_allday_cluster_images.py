"""Generate all-day spectral clustering images for taxi zones for one or more k values.

Uses all pickup hours from yellow_tripdata_2025-01.parquet, min activity 100,
and the normalized shared-flow similarity used in the other cluster scripts.
"""

from argparse import ArgumentParser
from pathlib import Path

import geopandas as gpd
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
TRIPS_PARQUET = DATA_DIR / "yellow_tripdata_2025-01.parquet"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"

MIN_ACTIVITY = 100
RANDOM_STATE = 42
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
    """Spectral clustering for a precomputed affinity matrix.

    This reimplements the standard normalized-Laplacian pipeline instead of
    calling sklearn.cluster.SpectralClustering:
      1. build L_sym = I - D^{-1/2} W D^{-1/2}
      2. take the k eigenvectors with the smallest eigenvalues
      3. row-normalize the spectral embedding
      4. run k-means on the embedded rows
    """
    degrees = W_active.sum(axis=1)
    inv_sqrt_degrees = np.zeros_like(degrees, dtype=np.float64)
    positive = degrees > 0
    inv_sqrt_degrees[positive] = 1.0 / np.sqrt(degrees[positive])

    normalized_affinity = (
        W_active
        * inv_sqrt_degrees[:, None]
        * inv_sqrt_degrees[None, :]
    )
    laplacian = np.eye(W_active.shape[0]) - normalized_affinity

    eigenvalues, eigenvectors = np.linalg.eigh(laplacian)
    embedding = eigenvectors[:, np.argsort(eigenvalues)[:n_clusters]]

    row_norms = np.linalg.norm(embedding, axis=1, keepdims=True)
    row_norms[row_norms == 0] = 1.0
    embedding = embedding / row_norms

    return KMeans(
        n_clusters=n_clusters,
        random_state=RANDOM_STATE,
        n_init=50,
    ).fit_predict(embedding)


def plot_clusters(zones: gpd.GeoDataFrame, output: Path, n_clusters: int):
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

    handles = [
        Patch(facecolor=COLORS[i], edgecolor="#444444", label=str(i))
        for i in range(n_clusters)
    ]
    ax.legend(
        handles=handles,
        title="Spectral cluster",
        loc="lower center",
        bbox_to_anchor=(0.5, -0.02),
        ncol=min(n_clusters, 5),
        frameon=True,
        handlelength=2.0,
        handleheight=1.6,
        handletextpad=0.5,
        columnspacing=1.0,
        fontsize=24,
        title_fontsize=26,
    )
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)


def generate_for_k(n_clusters: int, zones_base: gpd.GeoDataFrame, location_ids: list[int], W, valid, activity, active_mask, trip_count: int):
    output_dir = BASE_DIR / "code" / "results" / f"all_day_k{n_clusters}_clusters_min100"
    output_dir.mkdir(parents=True, exist_ok=True)

    labels = np.full(len(location_ids), -1, dtype=int)
    labels[active_mask] = spectral_cluster_from_affinity(
        W[np.ix_(active_mask, active_mask)],
        n_clusters,
    )

    label_df = pd.DataFrame({"LocationID": location_ids, "cluster": labels, "activity": activity})
    labels_path = output_dir / f"taxi_flow_clusters_all_day_k{n_clusters}_min100_labels.csv"
    label_df.to_csv(labels_path, index=False)

    zones = zones_base.merge(label_df, on="LocationID", how="left")
    image_path = output_dir / f"taxi_flow_clusters_all_day_k{n_clusters}_min100.png"
    plot_clusters(zones, image_path, n_clusters)

    clustered_labels = labels[labels >= 0]
    clustered_boroughs = zones.loc[zones["cluster"] >= 0, "borough"].to_numpy()
    ari = adjusted_rand_score(clustered_boroughs, clustered_labels)
    nmi = normalized_mutual_info_score(clustered_boroughs, clustered_labels)
    summary = pd.DataFrame([{
        "window": "all_day",
        "k": n_clusters,
        "min_activity": MIN_ACTIVITY,
        "trips": trip_count,
        "valid_interzone_trips": len(valid),
        "active_zones": int(active_mask.sum()),
        "filtered_zones": len(location_ids) - int(active_mask.sum()),
        "ari_vs_borough_active_zones": ari,
        "nmi_vs_borough_active_zones": nmi,
        "cluster_zone_counts": pd.Series(clustered_labels).value_counts().sort_index().to_dict(),
    }])
    summary_path = output_dir / f"all_day_k{n_clusters}_clustering_summary.csv"
    summary.to_csv(summary_path, index=False)

    print(f"k={n_clusters}: saved image: {image_path}")
    print(f"k={n_clusters}: saved labels: {labels_path}")
    print(f"k={n_clusters}: saved summary: {summary_path}")
    print(f"k={n_clusters}: ARI={ari:.4f}, NMI={nmi:.4f}")


def main():
    parser = ArgumentParser()
    parser.add_argument("k", nargs="*", type=int, default=[8, 9, 10])
    args = parser.parse_args()

    if max(args.k) > len(COLORS):
        raise ValueError(f"Need at least {max(args.k)} colors; only {len(COLORS)} configured")

    print("Loading taxi zones...")
    zones_base = gpd.read_file(ZONES_SHP).to_crs(epsg=4326)
    location_ids = sorted(zones_base["LocationID"].astype(int).tolist())

    print("Loading all-day taxi trips...")
    trips = pd.read_parquet(TRIPS_PARQUET, columns=["PULocationID", "DOLocationID"])

    W, valid, activity = build_normalized_shared_flow(trips, location_ids)
    active_mask = activity >= MIN_ACTIVITY
    print(f"Trips: {len(trips):,}; valid inter-zone trips: {len(valid):,}")
    print(f"Active zones with at least {MIN_ACTIVITY} rides: {int(active_mask.sum())}/{len(location_ids)}")

    for n_clusters in args.k:
        generate_for_k(n_clusters, zones_base, location_ids, W, valid, activity, active_mask, len(trips))


if __name__ == "__main__":
    main()
