"""Compare the spectral partition with baseline partitions of the same zones.

Methods (all on the 230 zones passing the 100-trip activity threshold):
  - Spectral (W):   the paper's pipeline on the activity-normalized graph W.
  - Spectral (A):   same pipeline on raw symmetrized counts A (normalization ablation).
  - Louvain (W):    modularity maximization on W, resolution tuned to give k communities.
  - Geographic k-means: k-means on projected zone centroids (distance-only baseline).

Each partition is scored by modularity Q and normalized cut on W, and by
ARI/NMI against borough labels and against the spectral (W) partition.
"""

import sys
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pipeline as p  # noqa: E402

K_VALUES = [4, 5, 6]
OUTPUT_CSV = p.TABLES_OUTPUT_DIR / "table_all_day_method_comparison.csv"
OUTPUT_TEX = p.TABLES_OUTPUT_DIR / "tab_all_day_method_comparison.tex"


def louvain_labels(W: np.ndarray, resolution: float) -> np.ndarray:
    graph = nx.from_numpy_array(W)
    communities = nx.community.louvain_communities(graph, weight="weight", resolution=resolution, seed=p.RANDOM_STATE)
    labels = np.empty(W.shape[0], dtype=int)
    for c, members in enumerate(communities):
        labels[list(members)] = c
    return labels


def louvain_with_k(W: np.ndarray, k: int):
    """Smallest resolution on a fine grid whose Louvain partition has exactly k communities."""
    for resolution in np.round(np.arange(0.05, 3.0001, 0.01), 2):
        labels = louvain_labels(W, resolution)
        if len(np.unique(labels)) == k:
            return labels, resolution
    return None, None


def score(name, k, labels, W, boroughs, reference):
    in_nyc = p.in_nyc_borough(boroughs)
    return {
        "Method": name,
        "k": k,
        "modularity": p.modularity(W, labels),
        "normalized_cut": p.normalized_cut(W, labels),
        "ari_borough": adjusted_rand_score(boroughs[in_nyc], labels[in_nyc]),
        "nmi_borough": normalized_mutual_info_score(boroughs[in_nyc], labels[in_nyc]),
        "ari_spectral": adjusted_rand_score(reference, labels),
    }


def main():
    p.TABLES_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    zones, location_ids = p.load_zones()
    A, activity, W = p.normalized_shared_flow(p.flow_matrix(p.load_trips(), location_ids))
    active = activity >= p.MIN_ACTIVITY
    W_active = W[np.ix_(active, active)]
    A_active = A[np.ix_(active, active)]
    boroughs = p.borough_labels(location_ids)[active]

    centroids = zones.set_index("LocationID").to_crs(epsg=2263).geometry.centroid
    xy = np.array([[centroids[i].x, centroids[i].y] for i in np.array(location_ids)[active]])

    louvain_default = louvain_labels(W_active, 1.0)
    rows = []
    for k in K_VALUES:
        spectral = p.spectral_cluster(W_active, k)
        rows.append(score("Spectral, normalized $W$ (ours)", k, spectral, W_active, boroughs, spectral))
        rows.append(score("Spectral, raw counts $A$", k, p.spectral_cluster(A_active, k), W_active, boroughs, spectral))
        louvain, resolution = louvain_with_k(W_active, k)
        if louvain is not None:
            rows.append(score("Louvain on $W$", k, louvain, W_active, boroughs, spectral) | {"resolution": resolution})
        geo = KMeans(n_clusters=k, random_state=p.RANDOM_STATE, n_init=p.KMEANS_N_INIT).fit_predict(xy)
        rows.append(score("Geographic $k$-means", k, geo, W_active, boroughs, spectral))

    k_default = len(np.unique(louvain_default))
    rows.append(score("Louvain on $W$, resolution 1", k_default, louvain_default, W_active, boroughs, p.spectral_cluster(W_active, k_default)) | {"resolution": 1.0})

    table = pd.DataFrame(rows)
    table.to_csv(OUTPUT_CSV, index=False)
    print(table.to_string(index=False))

    tex_rows = []
    for i, r in table.iterrows():
        if i > 0 and r.k != table.k[i - 1]:
            tex_rows.append("\\midrule")
        tex_rows.append(
            f"{r.Method} & {r.k} & {r.modularity:.3f} & {r.normalized_cut:.3f} & "
            f"{r.ari_borough:.3f} & {r.nmi_borough:.3f} & {r.ari_spectral:.3f} \\\\"
        )
    p.write_table(
        OUTPUT_TEX,
        "Comparison of the spectral partition with baseline partitions of the same 230 active zones. "
        "$Q$ is weighted modularity and Ncut the normalized cut, both evaluated on $W$ (higher $Q$ and lower Ncut are better). "
        "ARI and NMI are measured against borough labels on the 229 zones that lie within the five boroughs (Newark Airport excluded); the last column is ARI against the spectral partition with the same $k$. "
        "For Louvain, the resolution parameter was tuned to return exactly $k$ communities; the last row uses the default resolution.",
        "tab:all-day-method-comparison",
        "lrrrrrr",
        "Method & $k$ & $Q$ & Ncut & ARI$_\\text{bor}$ & NMI$_\\text{bor}$ & ARI$_\\text{spec}$",
        tex_rows,
        size="scriptsize",
    )
    print(f"Saved: {OUTPUT_CSV}\nSaved: {OUTPUT_TEX}")


if __name__ == "__main__":
    main()
