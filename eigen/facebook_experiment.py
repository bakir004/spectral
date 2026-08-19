#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "scikit-learn"]
# ///

"""Sparse spectral influence experiment on the Facebook ego-network data."""

from __future__ import annotations

import csv
import glob
import time
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import eigsh
from scipy.sparse.csgraph import connected_components
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score

DATA_DIR = "facebook"
K = 3
EDGE_SAMPLE = 300
TOP_TO_VALIDATE = 30
MAX_CUMULATIVE_REMOVALS = 50
ARI_DROP_STOP = 0.50
SEED = 42


def load_graph():
    pairs = set()
    for path in glob.glob(f"{DATA_DIR}/*.edges"):
        with open(path, encoding="utf-8") as file:
            for line in file:
                values = line.split()
                if len(values) >= 2:
                    u, v = map(int, values[:2])
                    if u != v:
                        pairs.add((min(u, v), max(u, v)))
    nodes = sorted({x for edge in pairs for x in edge})
    mapping = {node: i for i, node in enumerate(nodes)}
    edges = np.asarray([(mapping[u], mapping[v]) for u, v in sorted(pairs)], dtype=int)
    rows = np.r_[edges[:, 0], edges[:, 1]]
    cols = np.r_[edges[:, 1], edges[:, 0]]
    data = np.ones(len(rows))
    adjacency = coo_matrix((data, (rows, cols)), shape=(len(nodes), len(nodes))).tocsr()
    return adjacency, edges


def laplacian(adjacency):
    return diags(np.asarray(adjacency.sum(axis=1)).ravel()) - adjacency


def embedding(adjacency):
    values, vectors = eigsh(laplacian(adjacency), k=K + 1, which="SM", tol=1e-5)
    order = np.argsort(values)
    return values[order], vectors[:, order][:, 1:K + 1]


def main():
    rng = np.random.default_rng(SEED)
    adjacency, edges = load_graph()
    components, component_labels = connected_components(adjacency, directed=False)
    largest_component = np.argmax(np.bincount(component_labels))
    keep = np.flatnonzero(component_labels == largest_component)
    remap = -np.ones(adjacency.shape[0], dtype=int)
    remap[keep] = np.arange(len(keep))
    adjacency = adjacency[keep][:, keep]
    edges = np.asarray([(remap[u], remap[v]) for u, v in edges if component_labels[u] == largest_component and component_labels[v] == largest_component])
    print(f"Učitano čvorova: {adjacency.shape[0]}")
    print(f"Učitano grana: {len(edges)}")
    print(f"Komponenti prije filtriranja: {components}; koristi se najveća komponenta")

    start = time.perf_counter()
    eigenvalues, x = embedding(adjacency)
    original_labels = KMeans(n_clusters=K, n_init=10, random_state=SEED).fit_predict(x)
    original_projector = x @ x.T
    print(f"Početni eigensolver + clustering: {time.perf_counter() - start:.2f}s")
    print("Najmanje svojstvene vrijednosti:", eigenvalues)

    sample_size = min(EDGE_SAMPLE, len(edges))
    sampled_indices = rng.choice(len(edges), sample_size, replace=False)
    # Za kumulativni eksperiment rangiramo svih 84k grana pomoću jeftinog
    # spectralnog scorea, umjesto samo uzorka.
    all_scores = np.sum((x[edges[:, 0], :] - x[edges[:, 1], :]) ** 2, axis=1)
    all_order = np.argsort(all_scores)[::-1]

    with open("facebook_predicted_ranking.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["rank", "u", "v", "edge_weight", "predicted_score"])
        for rank, edge_index in enumerate(all_order, start=1):
            u, v = edges[edge_index]
            writer.writerow([rank, u, v, 1.0, all_scores[edge_index]])

    print("\\nTop 20 grana prema našem predicted influence scoreu:")
    for rank, edge_index in enumerate(all_order[:20], start=1):
        u, v = edges[edge_index]
        print(f"{rank:2d}. ({u}, {v}) | score={all_scores[edge_index]:.9f}")

    predicted = []
    for index in sampled_indices:
        u, v = edges[index]
        # Za graf sa težinom 1, promjena jedne grane mijenja Laplasijan
        # matricom ranga 1. Prva derivacija eigenvalue-a je (u_r(u)-u_r(v))^2.
        spectral_score = np.sum((x[u, :] - x[v, :]) ** 2)
        predicted.append((index, spectral_score))
    predicted.sort(key=lambda item: item[1], reverse=True)

    results = []
    validation_start = time.perf_counter()
    for rank, (index, score) in enumerate(predicted[:TOP_TO_VALIDATE], start=1):
        u, v = edges[index]
        changed = adjacency.tolil(copy=True)
        changed[u, v] = changed[v, u] = 0.0
        changed = changed.tocsr()
        _, new_x = embedding(changed)
        new_labels = KMeans(n_clusters=K, n_init=10, random_state=SEED).fit_predict(new_x)
        ari_drop = 1.0 - adjusted_rand_score(original_labels, new_labels)
        new_projector = new_x @ new_x.T
        projector_change = np.linalg.norm(new_projector - original_projector, ord="fro")
        results.append((rank, u, v, score, projector_change, ari_drop))
    elapsed = time.perf_counter() - validation_start

    with open("facebook_edge_influence.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["rank", "u", "v", "predicted_score", "projector_change", "ari_drop"])
        writer.writerows(results)

    print(f"\nValidirano top {len(results)} grana za {elapsed:.2f}s")
    print("rank | edge | predicted | projector change | ARI drop")
    for row in results[:10]:
        print(f"{row[0]:4d} | ({row[1]}, {row[2]}) | {row[3]:.6f} | {row[4]:.6f} | {row[5]:.6f}")
    print("Rezultati: facebook_edge_influence.csv")
    print("Kompletan ranking: facebook_predicted_ranking.csv")

    # Kumulativna fragility analiza: uklanjamo grane jednu po jednu,
    # po predicted influence rangu, i nakon svakog uklanjanja mjerimo ARI.
    cumulative = adjacency.tolil(copy=True)
    cumulative_rows = []
    cumulative_start = time.perf_counter()
    for removed_count, edge_index in enumerate(all_order[:MAX_CUMULATIVE_REMOVALS], start=1):
        u, v = edges[edge_index]
        cumulative[u, v] = cumulative[v, u] = 0.0
        _, changed_x = embedding(cumulative.tocsr())
        changed_labels = KMeans(n_clusters=K, n_init=10, random_state=SEED).fit_predict(changed_x)
        ari = adjusted_rand_score(original_labels, changed_labels)
        ari_drop = 1.0 - ari
        cumulative_rows.append((removed_count, u, v, all_scores[edge_index], ari, ari_drop))
        print(f"kumulativno {removed_count:3d}: uklonjena ({u}, {v}), ARI={ari:.6f}, pad={ari_drop:.6f}")
        if ari_drop >= ARI_DROP_STOP:
            print(f"Zaustavljeno: ARI pad je dostigao {ARI_DROP_STOP:.0%}.")
            break

    with open("facebook_cumulative_fragility.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["removed_count", "u", "v", "predicted_score", "ari", "ari_drop"])
        writer.writerows(cumulative_rows)
    print(f"Kumulativni eksperiment završen za {time.perf_counter() - cumulative_start:.2f}s")
    print("Rezultati: facebook_cumulative_fragility.csv")


if __name__ == "__main__":
    main()
