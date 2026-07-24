from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.linalg import eigh
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
TRIPS_PARQUET = DATA_DIR / "yellow_tripdata_2025-01.parquet"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"
OUTPUT_DIR = BASE_DIR / "k_selection"

MIN_ACTIVITY = 10
RANDOM_STATE = 42
K_MIN = 2
K_MAX = 15
N_EIGENVALUES = 25


def load_location_ids():
    import geopandas as gpd

    zones = gpd.read_file(ZONES_SHP)
    return sorted(zones["LocationID"].astype(int).tolist())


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
    return W, activity


def normalized_laplacian(W: np.ndarray):
    degrees = W.sum(axis=1)
    safe_degrees = degrees.copy()
    safe_degrees[safe_degrees == 0] = 1e-12
    d_inv_sqrt = 1.0 / np.sqrt(safe_degrees)
    return np.eye(W.shape[0]) - (d_inv_sqrt[:, None] * W * d_inv_sqrt[None, :])


def spectral_embedding(eigenvectors: np.ndarray, k: int):
    emb = eigenvectors[:, :k]
    return emb / (np.linalg.norm(emb, axis=1, keepdims=True) + 1e-12)


def normalized_cut(W: np.ndarray, labels: np.ndarray):
    degrees = W.sum(axis=1)
    value = 0.0
    for c in np.unique(labels):
        mask = labels == c
        assoc = degrees[mask].sum()
        if assoc <= 0:
            continue
        cut = W[np.ix_(mask, ~mask)].sum()
        value += cut / assoc
    return value


def modularity(W: np.ndarray, labels: np.ndarray):
    # Weighted undirected modularity.
    m2 = W.sum()
    if m2 <= 0:
        return np.nan
    degrees = W.sum(axis=1)
    q = 0.0
    for c in np.unique(labels):
        mask = labels == c
        internal = W[np.ix_(mask, mask)].sum()
        degree_sum = degrees[mask].sum()
        q += internal / m2 - (degree_sum / m2) ** 2
    return q


def choose_k_by_eigengap(eigenvalues: np.ndarray):
    gaps = np.diff(eigenvalues)
    lo = K_MIN - 1
    hi = min(K_MAX, len(gaps))
    best_gap_index = lo + int(np.argmax(gaps[lo:hi]))
    return best_gap_index + 1, gaps


def analyze_period(name: str, trips: pd.DataFrame, location_ids: list[int]):
    W, activity = build_normalized_shared_flow(trips, location_ids)
    active_mask = activity >= MIN_ACTIVITY
    W = W[np.ix_(active_mask, active_mask)]

    L = normalized_laplacian(W)
    eigenvalues, eigenvectors = eigh(L)
    order = np.argsort(eigenvalues)
    eigenvalues = eigenvalues[order]
    eigenvectors = eigenvectors[:, order]

    suggested_k, gaps = choose_k_by_eigengap(eigenvalues[: N_EIGENVALUES + 1])

    rows = []
    for k in range(K_MIN, K_MAX + 1):
        emb = spectral_embedding(eigenvectors, k)
        labels = KMeans(n_clusters=k, n_init=50, random_state=RANDOM_STATE).fit_predict(emb)
        rows.append(
            {
                "period": name,
                "k": k,
                "eigengap_after_k": gaps[k - 1] if k - 1 < len(gaps) else np.nan,
                "silhouette": silhouette_score(emb, labels) if len(set(labels)) > 1 else np.nan,
                "normalized_cut": normalized_cut(W, labels),
                "modularity": modularity(W, labels),
                "active_zones": int(active_mask.sum()),
                "suggested_k_by_eigengap": suggested_k,
            }
        )

    period_dir = OUTPUT_DIR / name
    period_dir.mkdir(parents=True, exist_ok=True)

    pd.DataFrame({
        "index": np.arange(1, min(N_EIGENVALUES, len(eigenvalues)) + 1),
        "eigenvalue": eigenvalues[:N_EIGENVALUES],
    }).to_csv(period_dir / "eigenvalues.csv", index=False)

    plt.figure(figsize=(8, 5))
    xs = np.arange(1, min(N_EIGENVALUES, len(eigenvalues)) + 1)
    plt.plot(xs, eigenvalues[: len(xs)], marker="o")
    plt.axvline(suggested_k, color="red", linestyle="--", label=f"eigengap k={suggested_k}")
    plt.xlabel("Eigenvalue index")
    plt.ylabel("Eigenvalue")
    plt.title(f"Laplacian spectrum: {name}")
    plt.legend()
    plt.tight_layout()
    plt.savefig(period_dir / "eigengap.png", dpi=200)
    plt.close()

    return rows


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    location_ids = load_location_ids()

    trips = pd.read_parquet(
        TRIPS_PARQUET,
        columns=["PULocationID", "DOLocationID", "tpep_pickup_datetime"],
    )
    trips["hour"] = trips["tpep_pickup_datetime"].dt.hour

    periods = {"all_day": trips}
    for hour in range(24):
        periods[f"hour_{hour:02d}"] = trips[trips["hour"] == hour]

    all_rows = []
    for name, period_trips in periods.items():
        print(f"Analyzing {name} ({len(period_trips):,} trips)")
        all_rows.extend(analyze_period(name, period_trips, location_ids))

    results = pd.DataFrame(all_rows)
    results.to_csv(OUTPUT_DIR / "k_selection_metrics.csv", index=False)

    summary = (
        results[["period", "suggested_k_by_eigengap", "active_zones"]]
        .drop_duplicates()
        .sort_values("period")
    )
    summary.to_csv(OUTPUT_DIR / "suggested_k_summary.csv", index=False)
    print(f"Saved: {OUTPUT_DIR / 'k_selection_metrics.csv'}")
    print(f"Saved: {OUTPUT_DIR / 'suggested_k_summary.csv'}")


if __name__ == "__main__":
    main()
