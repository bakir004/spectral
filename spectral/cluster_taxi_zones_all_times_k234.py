from pathlib import Path

import geopandas as gpd
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import SpectralClustering
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
TRIPS_PARQUET = DATA_DIR / "yellow_tripdata_2025-01.parquet"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"
OUTPUT_DIR = BASE_DIR / "all_times_k234_clusters_min100"

K_VALUES = [2, 3, 4]
MIN_ACTIVITY = 100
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


def cluster_with_library(W_active: np.ndarray, n_clusters: int) -> np.ndarray:
    model = SpectralClustering(
        n_clusters=n_clusters,
        affinity="precomputed",
        assign_labels="kmeans",
        random_state=RANDOM_STATE,
        n_init=50,
    )
    return model.fit_predict(W_active)


def plot_clusters(zones: gpd.GeoDataFrame, n_clusters: int, output: Path):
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

    cmap = mcolors.ListedColormap(ROSE_PINE_COLORS[:n_clusters])
    clustered.plot(
        ax=ax,
        column="cluster",
        categorical=True,
        cmap=cmap,
        vmin=0,
        vmax=n_clusters - 1,
        edgecolor="#444444",
        linewidth=0.25,
        legend=True,
        legend_kwds={"title": "Spectral cluster", "loc": "lower left", "fontsize": 8},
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
        columns=["PULocationID", "DOLocationID"],
    )

    print("Building all-times similarity matrix...")
    F, W, valid, activity = build_normalized_shared_flow(trips, location_ids)
    active_mask = activity >= MIN_ACTIVITY
    n_active = int(active_mask.sum())
    print(f"Trips: {len(trips):,}; valid inter-zone trips: {len(valid):,}")
    print(f"Active zones with at least {MIN_ACTIVITY} rides: {n_active}/{len(location_ids)}")

    summary_rows = []
    for n_clusters in K_VALUES:
        print(f"\nClustering k={n_clusters}")
        labels = np.full(len(location_ids), -1, dtype=int)
        if n_active >= n_clusters:
            labels[active_mask] = cluster_with_library(W[np.ix_(active_mask, active_mask)], n_clusters)
        else:
            print(f"Skipping clustering: fewer than k={n_clusters} active zones")

        label_df = pd.DataFrame({"LocationID": location_ids, "cluster": labels, "activity": activity})
        zones = zones_base.merge(label_df, on="LocationID", how="left")

        output = OUTPUT_DIR / f"taxi_flow_clusters_all_times_k{n_clusters}_min{MIN_ACTIVITY}.png"
        plot_clusters(zones, n_clusters, output)
        print(f"Saved: {output}")

        labels_path = OUTPUT_DIR / f"taxi_flow_clusters_all_times_k{n_clusters}_min{MIN_ACTIVITY}_labels.csv"
        label_df.to_csv(labels_path, index=False)
        print(f"Saved: {labels_path}")

        clustered_labels = labels[labels >= 0]
        clustered_boroughs = zones.loc[zones["cluster"] >= 0, "borough"].to_numpy()
        counts = pd.Series(clustered_labels).value_counts().sort_index().to_dict()
        borough_counts = pd.Series(clustered_boroughs).value_counts().sort_index().to_dict()
        ari = adjusted_rand_score(clustered_boroughs, clustered_labels)
        nmi = normalized_mutual_info_score(clustered_boroughs, clustered_labels)
        print(f"ARI vs boroughs on active zones only: {ari:.4f}")
        print(f"NMI vs boroughs on active zones only: {nmi:.4f}")
        print(f"Active-zone borough counts: {borough_counts}")
        summary_rows.append(
            {
                "k": n_clusters,
                "trips": len(trips),
                "valid_interzone_trips": len(valid),
                "active_zones": n_active,
                "filtered_zones": len(location_ids) - n_active,
                "ari_vs_borough_active_zones": ari,
                "nmi_vs_borough_active_zones": nmi,
                "active_zone_borough_counts": borough_counts,
                "cluster_zone_counts": counts,
            }
        )

    summary = pd.DataFrame(summary_rows)
    summary_path = OUTPUT_DIR / f"all_times_k234_min{MIN_ACTIVITY}_summary.csv"
    summary.to_csv(summary_path, index=False)
    print(f"\nSaved summary: {summary_path}")


if __name__ == "__main__":
    main()
