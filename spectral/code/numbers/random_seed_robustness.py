"""Random-seed robustness of the all-day partitions (Section "Random initialization").

This script uses the same all-day taxi-flow graph and normalized-Laplacian
spectral clustering pipeline as the rest of the paper.
It varies only the random seed used by the final k-means step, then compares the
resulting partitions with pairwise ARI and NMI.

Prints the pairwise ARI/NMI quoted in the text; also writes them to code/results/numbers/.
"""

from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
TRIPS_PARQUET = DATA_DIR / "yellow_tripdata_2025-01.parquet"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"
OUTPUT_DIR = BASE_DIR / "code" / "results" / "numbers"
OUTPUT_CSV = OUTPUT_DIR / "all_day_random_seed_robustness.csv"
OUTPUT_TEX = OUTPUT_DIR / "tab_all_day_random_seed_robustness.tex"

MIN_ACTIVITY = 100
DEFAULT_K_VALUES = list(range(4, 11))
DEFAULT_SEEDS = list(range(100))
KMEANS_N_INIT = 50


def build_normalized_shared_flow(trips: pd.DataFrame, location_ids: list[int]):
    """Build the same normalized shared-flow affinity matrix as the other scripts."""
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


def spectral_eigenvectors_from_affinity(W_active: np.ndarray, max_k: int) -> np.ndarray:
    """Compute ordered normalized-Laplacian eigenvectors up to max_k."""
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
    return eigenvectors[:, np.argsort(eigenvalues)[:max_k]]


def cluster_embedding(eigenvectors: np.ndarray, n_clusters: int, seed: int) -> np.ndarray:
    """Row-normalize the k-vector embedding and run k-means with the requested seed."""
    embedding = eigenvectors[:, :n_clusters]
    row_norms = np.linalg.norm(embedding, axis=1, keepdims=True)
    row_norms[row_norms == 0] = 1.0
    embedding = embedding / row_norms

    return KMeans(
        n_clusters=n_clusters,
        random_state=seed,
        n_init=KMEANS_N_INIT,
    ).fit_predict(embedding)


def summarize_pairwise_scores(labels_by_seed: dict[int, np.ndarray]) -> dict[str, float]:
    ari_scores = []
    nmi_scores = []

    for seed_a, seed_b in combinations(labels_by_seed, 2):
        labels_a = labels_by_seed[seed_a]
        labels_b = labels_by_seed[seed_b]
        ari_scores.append(adjusted_rand_score(labels_a, labels_b))
        nmi_scores.append(normalized_mutual_info_score(labels_a, labels_b))

    ari_scores = np.asarray(ari_scores, dtype=float)
    nmi_scores = np.asarray(nmi_scores, dtype=float)

    return {
        "mean_pairwise_ari": ari_scores.mean(),
        "min_pairwise_ari": ari_scores.min(),
        "std_pairwise_ari": ari_scores.std(ddof=0),
        "mean_pairwise_nmi": nmi_scores.mean(),
        "min_pairwise_nmi": nmi_scores.min(),
        "std_pairwise_nmi": nmi_scores.std(ddof=0),
    }


def write_latex_table(results: pd.DataFrame) -> None:
    lines = [
        r"\begin{table}[!htbp]",
        r"\caption{Random-seed robustness of all-day spectral clustering. The taxi-flow graph, activity threshold, Laplacian eigenvectors, and $k$ are fixed; only the random seed of the final $k$-means step is varied.}\label{tab:all-day-random-seed-robustness}%",
        r"\centering",
        r"\small",
        r"\begin{tabular}{@{}rrrrr@{}}",
        r"\toprule",
        r"$k$ & Mean ARI & Min ARI & Mean NMI & Min NMI \\",
        r"\midrule",
    ]
    for row in results.itertuples(index=False):
        lines.append(
            f"{row.k} & {row.mean_pairwise_ari:.4f} & {row.min_pairwise_ari:.4f} & "
            f"{row.mean_pairwise_nmi:.4f} & {row.min_pairwise_nmi:.4f} \\\\")
    lines.extend([r"\botrule", r"\end{tabular}", r"\end{table}", ""])
    OUTPUT_TEX.write_text("\n".join(lines))


def main() -> None:
    parser = ArgumentParser()
    parser.add_argument("--k", nargs="*", type=int, default=DEFAULT_K_VALUES)
    parser.add_argument("--seeds", type=int, default=len(DEFAULT_SEEDS), help="Number of seeds, starting at 0.")
    args = parser.parse_args()

    if args.seeds < 2:
        raise ValueError("At least two seeds are required for pairwise robustness metrics.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    seeds = list(range(args.seeds))
    k_values = sorted(args.k)

    print("Loading taxi zone IDs...")
    # Use pyogrio/fiona through geopandas only as in the other scripts.
    import geopandas as gpd
    zones_base = gpd.read_file(ZONES_SHP)
    location_ids = sorted(zones_base["LocationID"].astype(int).tolist())

    print("Loading all-day taxi trips...")
    trips = pd.read_parquet(TRIPS_PARQUET, columns=["PULocationID", "DOLocationID"])

    W, valid, activity = build_normalized_shared_flow(trips, location_ids)
    active_mask = activity >= MIN_ACTIVITY
    W_active = W[np.ix_(active_mask, active_mask)]

    print(f"Trips: {len(trips):,}; valid inter-zone trips: {len(valid):,}")
    print(f"Active zones with at least {MIN_ACTIVITY} rides: {int(active_mask.sum())}/{len(location_ids)}")
    print(f"Seeds: {seeds[0]}-{seeds[-1]} ({len(seeds)} total)")

    eigenvectors = spectral_eigenvectors_from_affinity(W_active, max(k_values))

    rows = []
    for n_clusters in k_values:
        print(f"Computing robustness for k={n_clusters}...")
        labels_by_seed = {
            seed: cluster_embedding(eigenvectors, n_clusters, seed)
            for seed in seeds
        }
        row = {
            "window": "all_day",
            "k": n_clusters,
            "min_activity": MIN_ACTIVITY,
            "active_zones": int(active_mask.sum()),
            "n_seeds": len(seeds),
            "pairwise_comparisons": len(seeds) * (len(seeds) - 1) // 2,
        }
        row.update(summarize_pairwise_scores(labels_by_seed))
        rows.append(row)

    results = pd.DataFrame(rows)
    results.to_csv(OUTPUT_CSV, index=False)
    write_latex_table(results)

    print(results[["k", "mean_pairwise_ari", "min_pairwise_ari", "mean_pairwise_nmi", "min_pairwise_nmi"]].to_string(index=False))
    print(f"Saved: {OUTPUT_CSV}")
    print(f"Saved: {OUTPUT_TEX}")


if __name__ == "__main__":
    main()
