"""Shared graph construction and spectral clustering.

All figure, table, and number scripts use these functions, so every result in the
paper comes from the same pipeline: activity-normalized flow graph, 100-trip activity
threshold, normalized Laplacian, row-normalized eigenvectors, k-means.
"""

from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import KMeans

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
RESULTS_DIR = BASE_DIR / "code" / "results"          # intermediate outputs (gitignored)
IMAGES_DIR = BASE_DIR / "overleaf" / "images"        # figure panels used by the paper
TABLES_DIR = BASE_DIR / "overleaf" / "tables"        # table fragments used by the paper
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"
ZONE_LOOKUP = DATA_DIR / "taxi_zone_lookup.csv"

NYC_BOROUGHS = ["Manhattan", "Brooklyn", "Queens", "Bronx", "Staten Island"]

MIN_ACTIVITY = 100
RANDOM_STATE = 42
KMEANS_N_INIT = 50
COLORS = [
    "#eb6f92", "#f6c177", "#ea9a97", "#31748f", "#9ccfd8",
    "#c4a7e7", "#3e8fb0", "#f9e2af", "#94e2d5", "#89b4fa",
]


def trips_path(month: str = "2025-01") -> Path:
    return DATA_DIR / f"yellow_tripdata_{month}.parquet"


def load_zones_raw():
    """Taxi zones as stored in the shapefile (a few zones span several rows) and their sorted IDs.

    The all-day cluster maps, the activity map, and the airport maps were drawn from this
    undissolved version; the clustering itself does not depend on it.
    """
    zones = gpd.read_file(ZONES_SHP).to_crs(epsg=4326)
    location_ids = sorted(zones["LocationID"].astype(int).tolist())
    return zones, location_ids


def load_zones():
    zones = gpd.read_file(ZONES_SHP).to_crs(epsg=4326)
    zones["LocationID"] = zones["LocationID"].astype(int)
    # Some LocationIDs are split into several polygons; dissolve to one row per zone.
    zones = zones.dissolve(by="LocationID", as_index=False)
    location_ids = sorted(zones["LocationID"].tolist())
    return zones, location_ids


def load_trips(month: str = "2025-01", columns=("PULocationID", "DOLocationID")) -> pd.DataFrame:
    return pd.read_parquet(trips_path(month), columns=list(columns))


def flow_matrix(trips: pd.DataFrame, location_ids: list[int]) -> np.ndarray:
    """Directed inter-zone trip counts F (within-zone trips excluded)."""
    id_to_idx = {loc_id: idx for idx, loc_id in enumerate(location_ids)}
    valid = trips[
        trips["PULocationID"].isin(id_to_idx)
        & trips["DOLocationID"].isin(id_to_idx)
        & (trips["PULocationID"] != trips["DOLocationID"])
    ]
    F = np.zeros((len(location_ids), len(location_ids)), dtype=np.float64)
    np.add.at(F, (valid["PULocationID"].map(id_to_idx).to_numpy(), valid["DOLocationID"].map(id_to_idx).to_numpy()), 1.0)
    return F


def normalized_shared_flow(F: np.ndarray):
    """Return A = F + F^T, activity a, and W_ij = A_ij / sqrt(a_i a_j)."""
    A = F + F.T
    np.fill_diagonal(A, 0.0)
    activity = F.sum(axis=1) + F.sum(axis=0)
    safe_activity = activity.copy()
    safe_activity[safe_activity == 0] = 1e-12
    W = A / np.sqrt(np.outer(safe_activity, safe_activity))
    np.fill_diagonal(W, 0.0)
    return A, activity, W


def spectral_embedding(W_active: np.ndarray, n_clusters: int):
    """Eigenvalues of L_sym and the row-normalized k-dimensional embedding."""
    degrees = W_active.sum(axis=1)
    inv_sqrt_degrees = np.zeros_like(degrees, dtype=np.float64)
    positive = degrees > 0
    inv_sqrt_degrees[positive] = 1.0 / np.sqrt(degrees[positive])

    normalized_affinity = W_active * inv_sqrt_degrees[:, None] * inv_sqrt_degrees[None, :]
    laplacian = np.eye(W_active.shape[0]) - normalized_affinity

    eigenvalues, eigenvectors = np.linalg.eigh(laplacian)
    order = np.argsort(eigenvalues)
    embedding = eigenvectors[:, order[:n_clusters]]

    row_norms = np.linalg.norm(embedding, axis=1, keepdims=True)
    row_norms[row_norms == 0] = 1.0
    return eigenvalues[order], embedding / row_norms


def spectral_cluster(W_active: np.ndarray, n_clusters: int, random_state: int = RANDOM_STATE) -> np.ndarray:
    _, embedding = spectral_embedding(W_active, n_clusters)
    return KMeans(n_clusters=n_clusters, random_state=random_state, n_init=KMEANS_N_INIT).fit_predict(embedding)


def full_labels(active_mask: np.ndarray, active_labels: np.ndarray) -> np.ndarray:
    labels = np.full(len(active_mask), -1, dtype=int)
    labels[active_mask] = active_labels
    return labels


def all_day_labels(n_clusters: int, min_activity: int = MIN_ACTIVITY) -> pd.DataFrame:
    """All-day January 2025 partition: one row per zone with cluster (-1 below threshold) and activity."""
    _, location_ids = load_zones()
    _, activity, W = normalized_shared_flow(flow_matrix(load_trips(), location_ids))
    active = activity >= min_activity
    labels = full_labels(active, spectral_cluster(W[np.ix_(active, active)], n_clusters))
    return pd.DataFrame({"LocationID": location_ids, "cluster": labels, "activity": activity})


def modularity(W: np.ndarray, labels: np.ndarray) -> float:
    """Weighted Newman modularity of a partition of an undirected affinity matrix."""
    degrees = W.sum(axis=1)
    two_m = degrees.sum()
    q = 0.0
    for c in np.unique(labels):
        idx = labels == c
        q += W[np.ix_(idx, idx)].sum() / two_m - (degrees[idx].sum() / two_m) ** 2
    return float(q)


def normalized_cut(W: np.ndarray, labels: np.ndarray) -> float:
    """Sum over clusters of cut(C, V \\ C) / vol(C)."""
    degrees = W.sum(axis=1)
    total = 0.0
    for c in np.unique(labels):
        idx = labels == c
        vol = degrees[idx].sum()
        cut = W[np.ix_(idx, ~idx)].sum()
        total += cut / vol if vol > 0 else 0.0
    return float(total)


def borough_labels(location_ids: list[int]) -> np.ndarray:
    """Borough per zone from the TLC lookup ("EWR" for Newark Airport, "" if undefined)."""
    lookup = pd.read_csv(ZONE_LOOKUP).set_index("LocationID")["Borough"]
    return np.array([str(lookup.get(loc_id, "")) if pd.notna(lookup.get(loc_id)) else "" for loc_id in location_ids])


def in_nyc_borough(boroughs: np.ndarray) -> np.ndarray:
    """Zones that belong to one of the five boroughs; borough agreement is evaluated on these only."""
    return np.isin(boroughs, NYC_BOROUGHS)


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

    spare = [c for c in range(max(len(test_clusters), len(ref_clusters)) + len(test_clusters)) if c not in mapping.values()]
    for cluster in test_clusters:
        if cluster not in mapping:
            mapping[cluster] = spare.pop(0)

    aligned = labels.copy()
    for old_cluster, new_cluster in mapping.items():
        aligned[labels == old_cluster] = new_cluster
    return aligned


def plot_clusters(zones: gpd.GeoDataFrame, labels: np.ndarray, location_ids: list[int], output: Path, title: str, legend_title: str = "Cluster"):
    zones = zones.merge(pd.DataFrame({"LocationID": location_ids, "cluster": labels}), on="LocationID", how="left")
    zones["cluster"] = zones["cluster"].fillna(-1).astype(int)
    used = sorted(c for c in zones["cluster"].unique() if c >= 0)
    colors = (COLORS * ((max(used) // len(COLORS)) + 1))[: max(used) + 1]

    fig, ax = plt.subplots(figsize=(12, 12))
    low_activity = zones[zones["cluster"] < 0]
    if len(low_activity) > 0:
        low_activity.plot(ax=ax, color="#dddddd", edgecolor="#777777", linewidth=0.20)
    zones[zones["cluster"] >= 0].plot(
        ax=ax,
        color=[colors[c] for c in zones.loc[zones["cluster"] >= 0, "cluster"]],
        edgecolor="#444444",
        linewidth=0.25,
    )
    handles = [Patch(facecolor=colors[c], edgecolor="#444444", label=str(c)) for c in used]
    ax.legend(
        handles=handles,
        title=legend_title,
        loc="lower center",
        bbox_to_anchor=(0.5, -0.02),
        ncol=min(len(used), 5),
        frameon=True,
        handlelength=2.0,
        handleheight=1.6,
        handletextpad=0.5,
        columnspacing=1.0,
        fontsize=24,
        title_fontsize=26,
    )
    if title:
        ax.set_title(title, fontsize=30)
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)


def write_table(path: Path, caption: str, label: str, columns: str, header: str, rows: list[str], size: str = "small"):
    body = "\n".join(rows)
    path.write_text(f"""\\begin{{table}}[!htbp]
\\caption{{{caption}}}\\label{{{label}}}%
\\centering
\\{size}
\\begin{{tabular}}{{@{{}}{columns}@{{}}}}
\\toprule
{header} \\\\
\\midrule
{body}
\\botrule
\\end{{tabular}}
\\end{{table}}
""")
