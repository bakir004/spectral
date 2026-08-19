#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "numpy",
#   "matplotlib",
# ]
# ///

"""Plot Laplacian spectra while varying one edge weight.

Run with:
    uv run spectrum_edge_perturbation.py
"""

from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt


SEED = 42
N_NODES = 12
EDGE_PROBABILITY = 0.30
MIN_WEIGHT = 0.2
MAX_WEIGHT = 1.0


def random_weighted_graph(n: int, probability: float, rng: np.random.Generator):
    """Create a random symmetric weighted adjacency matrix."""
    weights = rng.uniform(MIN_WEIGHT, MAX_WEIGHT, size=(n, n))
    mask = rng.random((n, n)) < probability
    mask = np.triu(mask, k=1)
    adjacency = np.zeros((n, n), dtype=float)
    adjacency[mask] = weights[mask]
    adjacency += adjacency.T
    return adjacency


def laplacian(adjacency: np.ndarray) -> np.ndarray:
    """Return the ordinary weighted graph Laplacian L = D - W."""
    degrees = adjacency.sum(axis=1)
    return np.diag(degrees) - adjacency


def plot_graph(adjacency: np.ndarray, highlighted_edge: tuple[int, int], rng: np.random.Generator) -> None:
    """Plot the weighted graph and highlight the perturbed edge."""
    n = adjacency.shape[0]
    positions = rng.uniform(0.08, 0.92, size=(n, 2))
    i, j = highlighted_edge

    plt.figure(figsize=(8, 7))
    max_weight = adjacency[adjacency > 0].max()
    for u, v in np.argwhere(np.triu(adjacency > 0, k=1)):
        is_highlighted = {u, v} == {i, j}
        plt.plot(
            [positions[u, 0], positions[v, 0]],
            [positions[u, 1], positions[v, 1]],
            color="crimson" if is_highlighted else "steelblue",
            linewidth=3.5 if is_highlighted else 0.8 + 2.2 * adjacency[u, v] / max_weight,
            alpha=1.0 if is_highlighted else 0.65,
            zorder=1,
        )

    plt.scatter(positions[:, 0], positions[:, 1], s=450, color="white", edgecolor="black", zorder=2)
    for node, (x, y) in enumerate(positions):
        plt.text(x, y, str(node), ha="center", va="center", zorder=3)

    plt.title(f"Randomni ponderisani neusmjereni graf\nCrveno: perturbovana grana ({i}, {j})")
    plt.axis("off")
    plt.tight_layout()
    output_path = "weighted_graph.png"
    plt.savefig(output_path, dpi=200, bbox_inches="tight")
    print(f"Graf sačuvan u: {output_path}")
    plt.close()


def main() -> None:
    rng = np.random.default_rng(SEED)
    adjacency = random_weighted_graph(N_NODES, EDGE_PROBABILITY, rng)

    edges = np.argwhere(np.triu(adjacency > 0, k=1))
    if len(edges) == 0:
        raise RuntimeError("Graf nema nijednu granu; povećaj EDGE_PROBABILITY.")

    # Izaberi jednu postojeću granu koju ćemo perturbovati.
    # Perturbujemo najuticajniju granu iz prethodne rang-liste: (5, 8).
    requested_edge = (5, 8)
    matching_edges = np.where((edges[:, 0] == requested_edge[0]) & (edges[:, 1] == requested_edge[1]))[0]
    if len(matching_edges) == 0:
        raise RuntimeError(f"Grana {requested_edge} ne postoji u generisanom grafu.")
    edge_index = matching_edges[0]
    i, j = edges[edge_index]
    original_weight = adjacency[i, j]

    # Svojstveni vektori početnog Laplasijana.
    # Za granu (i, j), osjetljivost r-tog moda je (u_r(i) - u_r(j))^2.
    base_eigenvalues, base_eigenvectors = np.linalg.eigh(laplacian(adjacency))
    eigenvector_sensitivity = (base_eigenvectors[i, :] - base_eigenvectors[j, :]) ** 2

    # Izračunaj sensitivity za svaku granu i svaki svojstveni vektor.
    all_sensitivity = np.asarray([
        (base_eigenvectors[u, :] - base_eigenvectors[v, :]) ** 2
        for u, v in edges
    ])
    # Ne sabiramo sve modove: za kompletnu ortonormiranu bazu zbir je
    # uvijek približno 2 za svaku granu i tada rangiranje nema smisla.
    # Koristimo modove 2-6, tj. prvih pet ne-trivijalnih modova.
    relevant_modes = slice(1, 6)
    total_sensitivity = all_sensitivity[:, relevant_modes].sum(axis=1)
    top_mode = all_sensitivity[:, relevant_modes].argmax(axis=1) + 2
    ranking = np.argsort(total_sensitivity)[::-1]

    # Tabela sa rangom svih grana.
    table_path = "edge_sensitivity.csv"
    with open(table_path, "w", encoding="utf-8") as table:
        table.write("rank,edge_u,edge_v,weight,total_sensitivity,most_sensitive_mode\\n")
        for rank, edge_position in enumerate(ranking, start=1):
            u, v = edges[edge_position]
            table.write(
                f"{rank},{u},{v},{adjacency[u, v]:.8f},"
                f"{total_sensitivity[edge_position]:.8f},{top_mode[edge_position]}\\n"
            )

    print(f"\\nTabela svih grana sačuvana u: {table_path}")
    print("Top 10 najuticajnijih grana:")
    for rank, edge_position in enumerate(ranking[:10], start=1):
        u, v = edges[edge_position]
        print(
            f"  {rank:2d}. ({u}, {v}) | težina={adjacency[u, v]:.4f} | "
            f"score={total_sensitivity[edge_position]:.6f} | "
            f"najosjetljiviji mod={top_mode[edge_position]}"
        )

    # Heatmap: redovi su grane, kolone svojstveni vektori.
    plt.figure(figsize=(12, max(6, len(edges) * 0.28)))
    heatmap = all_sensitivity[ranking]
    image = plt.imshow(heatmap, aspect="auto", cmap="magma")
    plt.colorbar(image, label="(u(i) - u(j))²")
    plt.yticks(
        np.arange(len(edges)),
        [f"({edges[k, 0]}, {edges[k, 1]})" for k in ranking],
        fontsize=8,
    )
    plt.xticks(np.arange(N_NODES), np.arange(1, N_NODES + 1))
    plt.xlabel("Indeks svojstvenog vektora")
    plt.ylabel("Grane, sortirane po ukupnoj osjetljivosti")
    plt.title("Heatmap osjetljivosti svih grana")
    plt.tight_layout()
    heatmap_path = "edge_sensitivity_heatmap.png"
    plt.savefig(heatmap_path, dpi=200, bbox_inches="tight")
    print(f"Heatmap sačuvan u: {heatmap_path}")
    plt.close()

    # 10%, 20%, ..., 100% daje 10 spektara.
    percentages = np.arange(10, 101, 10)
    spectra = []

    for percentage in percentages:
        perturbed = adjacency.copy()
        new_weight = original_weight * percentage / 100.0
        perturbed[i, j] = new_weight
        perturbed[j, i] = new_weight

        # Laplacian je simetričan, pa eigvalsh daje realne, sortirane vrijednosti.
        eigenvalues = np.linalg.eigvalsh(laplacian(perturbed))
        spectra.append(eigenvalues)

    spectra = np.asarray(spectra)

    print(f"Graf: {N_NODES} čvorova, {len(edges)} grana")
    print(f"Perturbovana grana: ({i}, {j})")
    print(f"Originalna težina: {original_weight:.6f}")
    print(f"Izračunato spektara: {len(percentages)}")
    print("\nOsjetljivost svojstvenih vektora za izabranu granu:")
    for mode, (eigenvalue, sensitivity) in enumerate(
        zip(base_eigenvalues, eigenvector_sensitivity), start=1
    ):
        print(
            f"  svojstvena vrijednost {mode:2d} ({eigenvalue:8.5f}): "
            f"{sensitivity:.8f}"
        )

    most_sensitive = np.argsort(eigenvector_sensitivity)[::-1][:5]
    print("Najosjetljiviji modovi:", ", ".join(str(mode + 1) for mode in most_sensitive))

    plt.figure(figsize=(10, 5))
    plt.bar(np.arange(1, N_NODES + 1), eigenvector_sensitivity, color="darkorange")
    plt.xlabel("Indeks svojstvenog vektora")
    plt.ylabel("(u(i) - u(j))²")
    plt.title(f"Osjetljivost svojstvenih vektora na granu ({i}, {j})")
    plt.xticks(np.arange(1, N_NODES + 1))
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    sensitivity_path = "eigenvector_sensitivity.png"
    plt.savefig(sensitivity_path, dpi=200, bbox_inches="tight")
    print(f"Plot osjetljivosti sačuvan u: {sensitivity_path}")
    plt.close()

    plot_graph(adjacency, (i, j), rng)

    plt.figure(figsize=(10, 6))
    for percentage, eigenvalues in zip(percentages, spectra):
        plt.plot(
            np.arange(1, N_NODES + 1),
            eigenvalues,
            marker="o",
            linewidth=1.5,
            label=f"{percentage}% težine",
        )

    plt.title(
        f"Laplacijanski spektar pri promjeni težine grane "
        f"({i}, {j})\n"
        f"originalna težina = {original_weight:.3f}"
    )
    plt.xlabel("Indeks svojstvene vrijednosti")
    plt.ylabel("Svojstvena vrijednost")
    plt.xticks(np.arange(1, N_NODES + 1))
    plt.grid(True, alpha=0.3)
    plt.legend(ncol=2)
    plt.tight_layout()

    output_path = "spectrum_edge_perturbation.png"
    plt.savefig(output_path, dpi=200, bbox_inches="tight")
    print(f"Slika sačuvana u: {output_path}")
    plt.close()


if __name__ == "__main__":
    main()
