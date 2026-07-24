"""Generate all-day k=6 spectral clustering image for taxi zones.

Uses all pickup hours from yellow_tripdata_2025-01.parquet, min activity 100,
and the same normalized shared-flow similarity used in the other cluster scripts.
"""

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
OUTPUT_DIR = BASE_DIR / "all_day_k6_clusters_min100"

N_CLUSTERS = 6
MIN_ACTIVITY = 100
RANDOM_STATE = 42
COLORS = ["#eb6f92", "#f6c177", "#ea9a97", "#31748f", "#9ccfd8", "#c4a7e7", "#3e8fb0"]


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


def plot_clusters(zones: gpd.GeoDataFrame, output: Path):
    fig, ax = plt.subplots(figsize=(12, 12))
    low_activity = zones[zones["cluster"] < 0]
    clustered = zones[zones["cluster"] >= 0]

    if len(low_activity) > 0:
        low_activity.plot(ax=ax, color="#dddddd", edgecolor="#777777", linewidth=0.20)

    cmap = mcolors.ListedColormap(COLORS[:N_CLUSTERS])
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
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading taxi zones...")
    zones_base = gpd.read_file(ZONES_SHP).to_crs(epsg=4326)
    location_ids = sorted(zones_base["LocationID"].astype(int).tolist())

    print("Loading all-day taxi trips...")
    trips = pd.read_parquet(TRIPS_PARQUET, columns=["PULocationID", "DOLocationID"])

    W, valid, activity = build_normalized_shared_flow(trips, location_ids)
    active_mask = activity >= MIN_ACTIVITY
    print(f"Trips: {len(trips):,}; valid inter-zone trips: {len(valid):,}")
    print(f"Active zones with at least {MIN_ACTIVITY} rides: {int(active_mask.sum())}/{len(location_ids)}")

    labels = np.full(len(location_ids), -1, dtype=int)
    labels[active_mask] = SpectralClustering(
        n_clusters=N_CLUSTERS,
        affinity="precomputed",
        assign_labels="kmeans",
        random_state=RANDOM_STATE,
        n_init=50,
    ).fit_predict(W[np.ix_(active_mask, active_mask)])

    label_df = pd.DataFrame({"LocationID": location_ids, "cluster": labels, "activity": activity})
    labels_path = OUTPUT_DIR / "taxi_flow_clusters_all_day_k6_min100_labels.csv"
    label_df.to_csv(labels_path, index=False)

    zones = zones_base.merge(label_df, on="LocationID", how="left")
    image_path = OUTPUT_DIR / "taxi_flow_clusters_all_day_k6_min100.png"
    plot_clusters(zones, image_path)

    clustered_labels = labels[labels >= 0]
    clustered_boroughs = zones.loc[zones["cluster"] >= 0, "borough"].to_numpy()
    ari = adjusted_rand_score(clustered_boroughs, clustered_labels)
    nmi = normalized_mutual_info_score(clustered_boroughs, clustered_labels)
    summary = pd.DataFrame([
        {
            "window": "all_day",
            "k": N_CLUSTERS,
            "min_activity": MIN_ACTIVITY,
            "trips": len(trips),
            "valid_interzone_trips": len(valid),
            "active_zones": int(active_mask.sum()),
            "filtered_zones": len(location_ids) - int(active_mask.sum()),
            "ari_vs_borough_active_zones": ari,
            "nmi_vs_borough_active_zones": nmi,
            "cluster_zone_counts": pd.Series(clustered_labels).value_counts().sort_index().to_dict(),
        }
    ])
    summary_path = OUTPUT_DIR / "all_day_k6_clustering_summary.csv"
    summary.to_csv(summary_path, index=False)

    print(f"Saved image: {image_path}")
    print(f"Saved labels: {labels_path}")
    print(f"Saved summary: {summary_path}")
    print(f"ARI vs boroughs on active zones only: {ari:.4f}")
    print(f"NMI vs boroughs on active zones only: {nmi:.4f}")


if __name__ == "__main__":
    main()
