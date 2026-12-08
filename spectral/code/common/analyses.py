"""Analyses whose results appear in both a figure and a table.

- k-selection diagnostics (Figure 1, Table 1)
- time-of-day and July subsets (Figure 9, Table 8)
- January 2024, before congestion pricing (Figure 10, Table 9)
- distance-deflated affinity (Figure 11, Table 10)
"""

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score, silhouette_score

from common import pipeline as p

TRIP_COLUMNS = ("PULocationID", "DOLocationID", "tpep_pickup_datetime")


def load_month(month: str) -> pd.DataFrame:
    """Trips of one month with timestamps; drops the few records with out-of-month timestamps."""
    trips = p.load_trips(month, TRIP_COLUMNS)
    return trips[trips["tpep_pickup_datetime"].dt.strftime("%Y-%m") == month]


def compare(labels: np.ndarray, reference: np.ndarray) -> dict:
    """Agreement of two full-length partitions on the zones active in both."""
    common = (labels >= 0) & (reference >= 0)
    return {
        "common_zones": int(common.sum()),
        "ari": adjusted_rand_score(reference[common], labels[common]),
        "nmi": normalized_mutual_info_score(reference[common], labels[common]),
        "matched_share": float((labels[common] == reference[common]).mean()),
    }


# ---------------------------------------------------------------- k selection

K_SELECTION_VALUES = list(range(2, 13))


def k_selection():
    """Eigenvalues of L_sym and, per k, eigengap, modularity, Ncut, and silhouette."""
    _, location_ids = p.load_zones()
    _, activity, W = p.normalized_shared_flow(p.flow_matrix(p.load_trips(), location_ids))
    active = activity >= p.MIN_ACTIVITY
    W_active = W[np.ix_(active, active)]

    eigenvalues, _ = p.spectral_embedding(W_active, 1)
    rows = []
    for k in K_SELECTION_VALUES:
        _, embedding = p.spectral_embedding(W_active, k)
        labels = KMeans(n_clusters=k, random_state=p.RANDOM_STATE, n_init=p.KMEANS_N_INIT).fit_predict(embedding)
        rows.append({
            "k": k,
            "eigenvalue_k": eigenvalues[k - 1],
            "eigengap_after_k": eigenvalues[k] - eigenvalues[k - 1],
            "modularity": p.modularity(W_active, labels),
            "normalized_cut": p.normalized_cut(W_active, labels),
            "silhouette": silhouette_score(embedding, labels),
        })
    return eigenvalues, pd.DataFrame(rows)


# ---------------------------------------------------------------- time of day and season

TEMPORAL_K_VALUES = [4, 5, 6]


def temporal_subsets(january: pd.DataFrame, july: pd.DataFrame):
    hour = january["tpep_pickup_datetime"].dt.hour
    weekday = january["tpep_pickup_datetime"].dt.dayofweek < 5
    return [
        ("weekday_morning", "Jan., weekday morning (06--10)", january[weekday & hour.between(6, 9)]),
        ("weekday_evening", "Jan., weekday evening (16--20)", january[weekday & hour.between(16, 19)]),
        ("night", "Jan., night (22--04)", january[(hour >= 22) | (hour <= 3)]),
        ("weekend", "Jan., weekend, all day", january[~weekday]),
        ("july", "July 2025, all day", july),
    ]


def temporal_partitions():
    """Partitions of each trip subset, colors aligned to the January all-day partition.

    Returns the zones, zone IDs, a table of agreement scores, and labels[(key, k)].
    """
    zones, location_ids = p.load_zones()
    january = load_month("2025-01")
    july = load_month("2025-07")

    _, ref_activity, ref_W = p.normalized_shared_flow(p.flow_matrix(january, location_ids))
    ref_active = ref_activity >= p.MIN_ACTIVITY
    references = {k: p.full_labels(ref_active, p.spectral_cluster(ref_W[np.ix_(ref_active, ref_active)], k))
                  for k in TEMPORAL_K_VALUES}

    rows, labels_by = [], {}
    for key, name, trips in temporal_subsets(january, july):
        _, activity, W = p.normalized_shared_flow(p.flow_matrix(trips, location_ids))
        active = activity >= p.MIN_ACTIVITY
        for k in TEMPORAL_K_VALUES:
            labels = p.full_labels(active, p.spectral_cluster(W[np.ix_(active, active)], k))
            labels = p.align_labels_to_reference(labels, references[k])
            labels_by[(key, k)] = labels
            rows.append({"subset": name, "trips": len(trips), "active_zones": int(active.sum()), "k": k}
                        | compare(labels, references[k]))
    return zones, location_ids, pd.DataFrame(rows), labels_by


# ---------------------------------------------------------------- before congestion pricing

CONGESTION_K_VALUES = [4, 5, 6, 7]


def january_2024_partitions():
    """January 2024 partitions, colors aligned to January 2025, with agreement scores."""
    zones, location_ids = p.load_zones()
    _, ref_activity, ref_W = p.normalized_shared_flow(p.flow_matrix(p.load_trips("2025-01"), location_ids))
    ref_active = ref_activity >= p.MIN_ACTIVITY
    references = {k: p.full_labels(ref_active, p.spectral_cluster(ref_W[np.ix_(ref_active, ref_active)], k))
                  for k in CONGESTION_K_VALUES}

    trips = load_month("2024-01")
    F = p.flow_matrix(trips, location_ids)
    _, activity, W = p.normalized_shared_flow(F)
    active = activity >= p.MIN_ACTIVITY
    print(f"January 2024: {len(trips):,} trips, {int(F.sum()):,} inter-zone, {int(active.sum())} active zones")

    rows, labels_by = [], {}
    for k in CONGESTION_K_VALUES:
        labels = p.full_labels(active, p.spectral_cluster(W[np.ix_(active, active)], k))
        labels = p.align_labels_to_reference(labels, references[k])
        labels_by[k] = labels
        rows.append({"k": k, "trips": len(trips), "active_zones": int(active.sum())} | compare(labels, references[k]))
    return zones, location_ids, pd.DataFrame(rows), labels_by


# ---------------------------------------------------------------- distance correction

DISTANCE_K_VALUES = [4, 5, 6]


def centroid_distances_km(zones, location_ids):
    centroids = zones.set_index("LocationID").to_crs(epsg=2263).geometry.centroid
    xy = np.array([[centroids[i].x, centroids[i].y] for i in location_ids]) * 0.0003048
    return np.sqrt(((xy[:, None, :] - xy[None, :, :]) ** 2).sum(axis=2))


def distance_corrected_partitions():
    """Fit log A_ij = c + log a_i + log a_j - gamma log d_ij, divide the decay out of W, recluster.

    Returns zones, zone IDs, the active mask, gamma, R^2 of the fit, a table of
    agreement scores, and the corrected labels (on active zones, aligned to the original).
    """
    zones, location_ids = p.load_zones()
    A, activity, W = p.normalized_shared_flow(p.flow_matrix(p.load_trips(), location_ids))
    active = activity >= p.MIN_ACTIVITY
    ids = np.array(location_ids)[active]
    A_act, a_act, W_act = A[np.ix_(active, active)], activity[active], W[np.ix_(active, active)]
    D = centroid_distances_km(zones, ids)

    iu = np.triu_indices_from(A_act, k=1)
    pos = A_act[iu] > 0
    y = np.log(A_act[iu][pos]) - np.log(a_act[iu[0]][pos]) - np.log(a_act[iu[1]][pos])
    x = np.log(D[iu][pos])
    slope, _ = np.polyfit(x, y, 1)
    gamma = -slope
    r2 = np.corrcoef(x, y)[0, 1] ** 2
    print(f"Fitted distance decay gamma = {gamma:.3f} (R^2 of log-log fit = {r2:.3f}, {pos.sum():,} zone pairs)")

    d0 = np.median(D[iu])
    W_dist = W_act * np.where(D > 0, D / d0, 0.0) ** gamma
    np.fill_diagonal(W_dist, 0.0)

    boroughs = p.borough_labels(location_ids)[active]
    in_nyc = p.in_nyc_borough(boroughs)
    rows, corrected_by = [], {}
    for k in DISTANCE_K_VALUES:
        original = p.spectral_cluster(W_act, k)
        corrected = p.align_labels_to_reference(p.spectral_cluster(W_dist, k), original)
        corrected_by[k] = corrected
        rows.append({
            "k": k,
            "ari_vs_original": adjusted_rand_score(original, corrected),
            "nmi_vs_original": normalized_mutual_info_score(original, corrected),
            "matched_share": float((original == corrected).mean()),
            "ari_borough_original": adjusted_rand_score(boroughs[in_nyc], original[in_nyc]),
            "ari_borough_corrected": adjusted_rand_score(boroughs[in_nyc], corrected[in_nyc]),
        })
    return zones, location_ids, active, gamma, r2, pd.DataFrame(rows), corrected_by
