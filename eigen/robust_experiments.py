#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scikit-learn"]
# ///

"""Robust experiments for edge influence in spectral clustering.

Covers: many graphs, known synthetic clusters, several k values, perturbation
sizes, edge removal versus weight reduction, runtime, k-means stability,
projection-mode choice, and bootstrap confidence intervals.
"""

from __future__ import annotations

import csv
import time
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score

SEED = 42
REPLICATES = 30
N_NODES_PER_CLUSTER = 6
TRUE_K = 3
P_VALUES = (0.10, 0.50, 1.00)
K_VALUES = (2, 3, 4)
KMEANS_REPEATS = 10


def sbm_graph(rng, clusters=TRUE_K):
    labels = np.repeat(np.arange(clusters), N_NODES_PER_CLUSTER)
    n = len(labels)
    w = np.zeros((n, n))
    for u in range(n):
        for v in range(u + 1, n):
            same = labels[u] == labels[v]
            probability = 0.30 if same else 0.045
            if rng.random() < probability:
                weight = rng.uniform(0.4, 1.0) if same else rng.uniform(0.1, 0.5)
                w[u, v] = w[v, u] = weight
    # Osiguraj da svaki klaster ima barem jednu međuklastersku vezu.
    for c in range(clusters - 1):
        u, v = c * N_NODES_PER_CLUSTER, (c + 1) * N_NODES_PER_CLUSTER
        w[u, v] = w[v, u] = 0.2
    return w, labels


def laplacian(w):
    return np.diag(w.sum(axis=1)) - w


def spectral_data(w, k):
    values, vectors = np.linalg.eigh(laplacian(w))
    return values, vectors[:, 1:k + 1]


def labels_from_embedding(x, seed, n_init=10):
    return KMeans(n_clusters=x.shape[1], n_init=n_init, random_state=seed).fit_predict(x)


def projector_influence(w, edges, k, reduction):
    _, vectors = spectral_data(w, k)
    p0 = vectors @ vectors.T
    scores = []
    for u, v in edges:
        changed = w.copy()
        changed[u, v] = changed[v, u] = w[u, v] * (1 - reduction)
        _, new_vectors = spectral_data(changed, k)
        p1 = new_vectors @ new_vectors.T
        scores.append(np.linalg.norm(p1 - p0, ord="fro"))
    return np.asarray(scores)


def actual_ari_drop(w, edges, k, reduction, seed):
    _, x = spectral_data(w, k)
    old_clusters = labels_from_embedding(x, seed)
    drops = []
    for u, v in edges:
        changed = w.copy()
        changed[u, v] = changed[v, u] = w[u, v] * (1 - reduction)
        _, new_x = spectral_data(changed, k)
        new_clusters = labels_from_embedding(new_x, seed)
        drops.append(1 - adjusted_rand_score(old_clusters, new_clusters))
    return np.asarray(drops)


def spearman(a, b):
    def rank(x):
        order = np.argsort(x)
        r = np.empty(len(x))
        r[order] = np.arange(len(x))
        return r
    return float(np.corrcoef(rank(a), rank(b))[0, 1])


def bootstrap_ci(x, rng, repetitions=1000):
    x = np.asarray(x)
    samples = [np.mean(rng.choice(x, len(x), replace=True)) for _ in range(repetitions)]
    return np.percentile(samples, [2.5, 97.5])


def stability(w, k, seeds):
    _, x = spectral_data(w, k)
    partitions = [labels_from_embedding(x, seed, n_init=1) for seed in seeds]
    values = []
    for i in range(len(partitions)):
        for j in range(i):
            values.append(adjusted_rand_score(partitions[i], partitions[j]))
    return float(np.mean(values))


def main():
    rng = np.random.default_rng(SEED)
    rows = []
    for replicate in range(REPLICATES):
        w, true_labels = sbm_graph(rng)
        edges = np.argwhere(np.triu(w > 0, 1))
        for k in K_VALUES:
            # Stabilnost k-meansa na originalnom embeddingu.
            stability_value = stability(w, k, range(KMEANS_REPEATS))
            for reduction in P_VALUES:
                start = time.perf_counter()
                predicted = projector_influence(w, edges, k, reduction)
                predicted_time = time.perf_counter() - start
                start = time.perf_counter()
                actual = actual_ari_drop(w, edges, k, reduction, SEED + replicate)
                brute_time = time.perf_counter() - start
                rows.append({
                    "replicate": replicate, "k": k, "reduction": reduction,
                    "spearman": spearman(predicted, actual),
                    "stability": stability_value,
                    "predicted_seconds": predicted_time,
                    "bruteforce_seconds": brute_time,
                    "speedup": brute_time / max(predicted_time, 1e-12),
                    "true_cluster_ari": adjusted_rand_score(true_labels, labels_from_embedding(spectral_data(w, k)[1], SEED)),
                })

    fields = list(rows[0])
    with open("robust_experiment_results.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Grafova: {REPLICATES}, k vrijednosti: {K_VALUES}, perturbacije: {P_VALUES}")
    print("Rezultati agregirani po (k, perturbacija):")
    for k in K_VALUES:
        for reduction in P_VALUES:
            selected = [r for r in rows if r["k"] == k and r["reduction"] == reduction]
            correlations = np.array([r["spearman"] for r in selected])
            speeds = np.array([r["speedup"] for r in selected])
            ci = bootstrap_ci(correlations, rng)
            print(
                f"  k={k}, smanjenje={reduction:.0%}: "
                f"korelacija={correlations.mean():.3f} "
                f"(95% CI {ci[0]:.3f}–{ci[1]:.3f}), "
                f"speedup={speeds.mean():.1f}x"
            )
    stability_values = np.array([r["stability"] for r in rows])
    print(f"Prosječna stabilnost K-meansa: {stability_values.mean():.3f}")
    print("Detalji su sačuvani u: robust_experiment_results.csv")


if __name__ == "__main__":
    main()
