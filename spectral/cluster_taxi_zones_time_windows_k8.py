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
OUTPUT_DIR = BASE_DIR / "time_window_k8_clusters_min100"

N_CLUSTERS = 8
MIN_ACTIVITY = 100
RANDOM_STATE = 42
ROSE_PINE_COLORS = [
    "#eb6f92",  # love
    "#f6c177",  # gold
    "#ea9a97",  # rose
    "#31748f",  # pine
    "#9ccfd8",  # foam
    "#c4a7e7",  # iris
    "#3e8fb0",  # blue
    "#b4637a",  # strong rose / distinct from filtered-zone gray
]

TIME_WINDOWS = [
    ("morning_commute", "Morning commute", [6, 7, 8, 9]),
    ("midday", "Midday / daytime", [10, 11, 12, 13, 14, 15]),
    ("evening_commute", "Evening commute", [16, 17, 18, 19]),
    ("nightlife", "Nightlife", [20, 21, 22, 23, 0, 1, 2, 3]),
    ("late_night", "Late night", [0, 1, 2, 3, 4]),
]


def build_normalized_shared_flow(trips: pd.DataFrame, location_ids: list[int]):
    """Build directed flow F and symmetric normalized similarity W."""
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


def plot_clusters(zones: gpd.GeoDataFrame, window_label: str, output: Path):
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

    # No title: cleaner for paper figures.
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

    summary_rows = []

    for slug, label, hours in TIME_WINDOWS:
        print(f"\nProcessing {label}: hours {hours}")
        window_trips = trips[trips["hour"].isin(hours)]
        _F, W, valid, activity = build_normalized_shared_flow(window_trips, location_ids)

        active_mask = activity >= MIN_ACTIVITY
        n_active = int(active_mask.sum())
        print(f"Trips: {len(window_trips):,}; valid inter-zone trips: {len(valid):,}")
        print(f"Active zones with at least {MIN_ACTIVITY} rides: {n_active}/{len(location_ids)}")

        labels = np.full(len(location_ids), -1, dtype=int)
        if n_active >= N_CLUSTERS:
            labels[active_mask] = cluster_with_library(W[np.ix_(active_mask, active_mask)])
        else:
            print(f"Skipping clustering: fewer than k={N_CLUSTERS} active zones")

        label_df = pd.DataFrame({"LocationID": location_ids, "cluster": labels, "activity": activity})
        zones = zones_base.merge(label_df, on="LocationID", how="left")

        output = OUTPUT_DIR / f"taxi_flow_clusters_{slug}_k{N_CLUSTERS}_min{MIN_ACTIVITY}.png"
        plot_clusters(zones, label, output)
        print(f"Saved: {output}")

        labels_path = OUTPUT_DIR / f"taxi_flow_clusters_{slug}_k{N_CLUSTERS}_min{MIN_ACTIVITY}_labels.csv"
        label_df.to_csv(labels_path, index=False)
        print(f"Saved: {labels_path}")

        clustered_labels = labels[labels >= 0]
        clustered_boroughs = zones.loc[zones["cluster"] >= 0, "borough"].to_numpy()
        ari = adjusted_rand_score(clustered_boroughs, clustered_labels) if len(clustered_labels) else np.nan
        nmi = normalized_mutual_info_score(clustered_boroughs, clustered_labels) if len(clustered_labels) else np.nan
        borough_counts = pd.Series(clustered_boroughs).value_counts().sort_index().to_dict()
        cluster_counts = pd.Series(clustered_labels).value_counts().sort_index().to_dict()
        print(f"ARI vs boroughs on active zones only: {ari:.4f}")
        print(f"NMI vs boroughs on active zones only: {nmi:.4f}")
        print(f"Active-zone borough counts: {borough_counts}")

        summary_rows.append(
            {
                "window": slug,
                "label": label,
                "hours": hours,
                "k": N_CLUSTERS,
                "trips": len(window_trips),
                "valid_interzone_trips": len(valid),
                "active_zones": n_active,
                "filtered_zones": len(location_ids) - n_active,
                "ari_vs_borough_active_zones": ari,
                "nmi_vs_borough_active_zones": nmi,
                "active_zone_borough_counts": borough_counts,
                "cluster_zone_counts": cluster_counts,
            }
        )

    summary = pd.DataFrame(summary_rows)
    summary_path = OUTPUT_DIR / f"time_windows_k{N_CLUSTERS}_min{MIN_ACTIVITY}_summary.csv"
    summary.to_csv(summary_path, index=False)
    print(f"\nSaved summary: {summary_path}")


if __name__ == "__main__":
    main()
