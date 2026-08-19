#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "matplotlib", "scikit-learn"]
# ///

"""Edge-wise explanation and fragility evaluation for spectral clustering."""

from __future__ import annotations

import csv
import time
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

SEED = 42
N_NODES = 30
EDGE_PROBABILITY = 0.18
N_CLUSTERS = 3
MIN_WEIGHT, MAX_WEIGHT = 0.2, 1.0


def make_graph(rng):
    weights = rng.uniform(MIN_WEIGHT, MAX_WEIGHT, (N_NODES, N_NODES))
    mask = np.triu(rng.random((N_NODES, N_NODES)) < EDGE_PROBABILITY, 1)
    adjacency = np.zeros((N_NODES, N_NODES))
    adjacency[mask] = weights[mask]
    return adjacency + adjacency.T


def laplacian(w):
    return np.diag(w.sum(axis=1)) - w


def embedding(w):
    values, vectors = np.linalg.eigh(laplacian(w))
    return vectors[:, 1:N_CLUSTERS + 1], values


def cluster(w):
    x, _ = embedding(w)
    labels = KMeans(n_clusters=N_CLUSTERS, n_init=20, random_state=SEED).fit_predict(x)
    return x, labels


def projector_score(original_x, changed_w):
    changed_x, _ = embedding(changed_w)
    p0 = original_x @ original_x.T
    p1 = changed_x @ changed_x.T
    return np.linalg.norm(p1 - p0, ord="fro")


def ranks(values):
    order = np.argsort(values)
    output = np.empty(len(values), dtype=float)
    output[order] = np.arange(len(values), dtype=float)
    return output


def spearman(a, b):
    ra, rb = ranks(np.asarray(a)), ranks(np.asarray(b))
    return float(np.corrcoef(ra, rb)[0, 1])


def effective_resistance_scores(w, edges):
    # Za ponderisani graf koristimo pseudoinverz Laplasijana.
    pinv = np.linalg.pinv(laplacian(w))
    return np.array([pinv[u, u] + pinv[v, v] - 2 * pinv[u, v] for u, v in edges])


def local_margin_scores(x, labels, edges):
    centroids = np.array([x[labels == c].mean(axis=0) for c in range(N_CLUSTERS)])
    margins = []
    for u, v in edges:
        values = []
        for node in (u, v):
            distances = np.linalg.norm(centroids - x[node], axis=1)
            own = distances[labels[node]]
            other = np.min(np.delete(distances, labels[node]))
            values.append(max(other - own, 0.0))
        margins.append(1.0 / (np.mean(values) + 1e-12))
    return np.asarray(margins)


def main():
    rng = np.random.default_rng(SEED)
    w = make_graph(rng)
    edges = np.argwhere(np.triu(w > 0, 1))
    x, original_labels = cluster(w)

    predicted = []
    actual_ari_drop = []
    actual_nmi_drop = []
    start = time.perf_counter()

    for u, v in edges:
        changed = w.copy()
        changed[u, v] = changed[v, u] = 0.0
        predicted.append(projector_score(x, changed))
        _, new_labels = cluster(changed)
        similarity_ari = adjusted_rand_score(original_labels, new_labels)
        similarity_nmi = normalized_mutual_info_score(original_labels, new_labels)
        actual_ari_drop.append(1.0 - similarity_ari)
        actual_nmi_drop.append(1.0 - similarity_nmi)

    elapsed = time.perf_counter() - start
    predicted = np.asarray(predicted)
    actual_ari_drop = np.asarray(actual_ari_drop)
    actual_nmi_drop = np.asarray(actual_nmi_drop)

    baselines = {
        "predicted_projector": predicted,
        "edge_weight": w[edges[:, 0], edges[:, 1]],
        "effective_resistance": effective_resistance_scores(w, edges),
        "local_cluster_margin": local_margin_scores(x, original_labels, edges),
        "random": rng.random(len(edges)),
    }

    actual_top = set(np.argsort(actual_ari_drop)[-max(1, len(edges) // 10):])
    rows = []
    for name, scores in baselines.items():
        predicted_top = set(np.argsort(scores)[-max(1, len(edges) // 10):])
        precision = len(predicted_top & actual_top) / len(predicted_top)
        rows.append((name, spearman(scores, actual_ari_drop), spearman(scores, actual_nmi_drop), precision))

    with open("edge_influence_results.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["edge_u", "edge_v", "weight", "predicted_projector", "ari_drop", "nmi_drop"])
        for edge, p, a, n in zip(edges, predicted, actual_ari_drop, actual_nmi_drop):
            writer.writerow([edge[0], edge[1], w[tuple(edge)], p, a, n])

    with open("baseline_comparison.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["method", "spearman_ari", "spearman_nmi", "precision_at_10_percent"])
        writer.writerows(rows)

    print(f"Čvorova: {N_NODES}, grana: {len(edges)}, klastera: {N_CLUSTERS}")
    print(f"Brute-force evaluacija: {elapsed:.3f} sekundi")
    print("\nPoređenje metoda:")
    for name, corr_ari, corr_nmi, precision in rows:
        print(f"{name:24s} ARI korelacija={corr_ari: .3f} | NMI={corr_nmi: .3f} | precision@10%={precision:.3f}")
    print("\nRezultati: edge_influence_results.csv, baseline_comparison.csv")


if __name__ == "__main__":
    main()
