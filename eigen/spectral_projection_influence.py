#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "matplotlib"]
# ///

"""Edge influence on the spectral-clustering subspace.

For every edge, its weight is reduced by 10%. We recompute the spectral
subspace, form P = U U.T, and measure ||P_perturbed - P_original||F.
This measures how much that edge moves the spectral representation.
"""

from __future__ import annotations

import csv
import numpy as np
import matplotlib.pyplot as plt

SEED = 42
N_NODES = 12
EDGE_PROBABILITY = 0.30
MIN_WEIGHT = 0.2
MAX_WEIGHT = 1.0
N_CLUSTERS = 3
PERTURBATION = 0.10  # smanjenje težine za 10%


def make_graph(rng: np.random.Generator) -> np.ndarray:
    weights = rng.uniform(MIN_WEIGHT, MAX_WEIGHT, size=(N_NODES, N_NODES))
    mask = np.triu(rng.random((N_NODES, N_NODES)) < EDGE_PROBABILITY, k=1)
    adjacency = np.zeros((N_NODES, N_NODES))
    adjacency[mask] = weights[mask]
    return adjacency + adjacency.T


def laplacian(adjacency: np.ndarray) -> np.ndarray:
    return np.diag(adjacency.sum(axis=1)) - adjacency


def spectral_projector(adjacency: np.ndarray, k: int) -> np.ndarray:
    """Projector onto the first k non-trivial Laplacian eigenvectors."""
    eigenvalues, eigenvectors = np.linalg.eigh(laplacian(adjacency))
    # Eigenvector 1 is constant for a connected graph; skip it.
    U = eigenvectors[:, 1 : k + 1]
    return U @ U.T


def main() -> None:
    rng = np.random.default_rng(SEED)
    adjacency = make_graph(rng)
    edges = np.argwhere(np.triu(adjacency > 0, k=1))
    original_projector = spectral_projector(adjacency, N_CLUSTERS)

    results = []
    sensitivity_by_edge = {}

    for u, v in edges:
        perturbed = adjacency.copy()
        perturbed_weight = adjacency[u, v] * (1.0 - PERTURBATION)
        perturbed[u, v] = perturbed[v, u] = perturbed_weight

        new_projector = spectral_projector(perturbed, N_CLUSTERS)
        difference = new_projector - original_projector
        influence = np.linalg.norm(difference, ord="fro")
        # Za heatmap prikazujemo promjenu dijagonale projektora po čvorovima.
        sensitivity_by_edge[(int(u), int(v))] = np.diag(np.abs(difference))
        results.append((int(u), int(v), adjacency[u, v], influence))

    results.sort(key=lambda row: row[3], reverse=True)

    # Prikaži originalni i perturbovani 2D spektralni prostor za
    # najuticajniju granu. Koristimo eigenvektore 2 i 3 (prva dva
    # netrivijalna moda), a znak poravnamo radi lakšeg vizuelnog poređenja.
    selected_u, selected_v, selected_weight, _ = results[0]
    selected_graph = adjacency.copy()
    selected_graph[selected_u, selected_v] = selected_graph[selected_v, selected_u] = selected_weight * (1.0 - PERTURBATION)
    _, original_vectors = np.linalg.eigh(laplacian(adjacency))
    _, perturbed_vectors = np.linalg.eigh(laplacian(selected_graph))
    original_embedding = original_vectors[:, 1 : N_CLUSTERS + 1]
    perturbed_embedding = perturbed_vectors[:, 1 : N_CLUSTERS + 1]
    for column in range(N_CLUSTERS):
        if np.dot(original_embedding[:, column], perturbed_embedding[:, column]) < 0:
            perturbed_embedding[:, column] *= -1

    figure, axes = plt.subplots(1, 2, figsize=(12, 5))
    for axis, embedding, title in [
        (axes[0], original_embedding, "Originalni spektalni prostor"),
        (axes[1], perturbed_embedding, f"Nakon smanjenja grane ({selected_u}, {selected_v}) za 10%"),
    ]:
        axis.scatter(embedding[:, 0], embedding[:, 1], s=90, color="royalblue")
        for node in range(N_NODES):
            axis.annotate(str(node), (embedding[node, 0], embedding[node, 1]), xytext=(5, 5), textcoords="offset points")
        axis.axhline(0, color="gray", linewidth=0.5)
        axis.axvline(0, color="gray", linewidth=0.5)
        axis.set_xlabel("Eigenvektor 2")
        axis.set_ylabel("Eigenvektor 3")
        axis.set_title(title)
        axis.grid(alpha=0.25)
    figure.suptitle("Poređenje 2D spektralnih prostora", fontsize=14)
    figure.tight_layout()
    figure.savefig("spectral_space_comparison.png", dpi=200, bbox_inches="tight")
    plt.close(figure)
    print("2D poređenje prostora: spectral_space_comparison.png")

    with open("projection_edge_influence.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["rank", "edge_u", "edge_v", "original_weight", "projector_influence"])
        for rank, (u, v, weight, influence) in enumerate(results, start=1):
            writer.writerow([rank, u, v, f"{weight:.8f}", f"{influence:.8f}"])

    print(f"Broj klastera / dimenzija projekcije: {N_CLUSTERS}")
    print(f"Perturbacija svake grane: -{PERTURBATION * 100:.0f}% težine")
    print("\nNajuticajnije grane prema promjeni projektora:")
    for rank, (u, v, weight, influence) in enumerate(results[:10], start=1):
        print(f"{rank:2d}. ({u}, {v}) | težina={weight:.4f} | influence={influence:.8f}")

    # Heatmap matrice uticaja: svaki red je jedna grana, vrijednosti su |dP|.
    matrix = np.asarray([sensitivity_by_edge[(u, v)] for u, v, _, _ in results])
    labels = [f"({u}, {v})" for u, v, _, _ in results]
    plt.figure(figsize=(9, max(6, len(edges) * 0.3)))
    image = plt.imshow(matrix, aspect="auto", cmap="viridis")
    plt.colorbar(image, label="|promjena projektora P|")
    plt.yticks(np.arange(len(labels)), labels, fontsize=8)
    plt.xlabel("Čvor")
    plt.ylabel("Grana, sortirana po influence scoreu")
    plt.title("Edge influence za spectral clustering")
    plt.tight_layout()
    plt.savefig("projection_influence_heatmap.png", dpi=200, bbox_inches="tight")
    plt.close()

    print("\nTabela: projection_edge_influence.csv")
    print("Heatmap: projection_influence_heatmap.png")


if __name__ == "__main__":
    main()
