"""k-selection diagnostics for the all-day graph.

Computes, for k = 2..12 on the 230 active zones:
  - eigenvalues of the normalized Laplacian and the eigengap lambda_{k+1} - lambda_k
  - weighted modularity and normalized cut of the spectral partition (on W)
  - silhouette score of the partition in its row-normalized spectral embedding
and saves a small-multiples figure plus a CSV/LaTeX table.
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pipeline as p  # noqa: E402

K_VALUES = list(range(2, 13))
N_EIGENVALUES = 15
OUTPUT_DIR = p.RESULTS_DIR / "k_selection"
OUTPUT_PNG = OUTPUT_DIR / "all_day_k_selection.png"
OUTPUT_CSV = OUTPUT_DIR / "all_day_k_selection_metrics.csv"
OUTPUT_TEX = p.TABLES_OUTPUT_DIR / "tab_all_day_k_selection.tex"

INK = "#1f2933"
MUTED = "#6b7280"
SERIES = "#3e6fb0"
HIGHLIGHT = "#d9e3f1"


def style(ax, title, xlabel):
    ax.set_title(title, fontsize=10, color=INK, loc="left")
    ax.set_xlabel(xlabel, fontsize=9, color=MUTED)
    ax.tick_params(labelsize=8, colors=MUTED)
    ax.grid(axis="y", color="#e5e7eb", linewidth=0.6)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#9ca3af")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    p.TABLES_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    _, location_ids = p.load_zones()
    _, activity, W = p.normalized_shared_flow(p.flow_matrix(p.load_trips(), location_ids))
    active = activity >= p.MIN_ACTIVITY
    W_active = W[np.ix_(active, active)]

    eigenvalues, _ = p.spectral_embedding(W_active, 1)
    rows = []
    for k in K_VALUES:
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
    table = pd.DataFrame(rows)
    table.to_csv(OUTPUT_CSV, index=False)
    print(table.to_string(index=False))
    print("First eigenvalues:", np.round(eigenvalues[:N_EIGENVALUES], 4))

    fig, axes = plt.subplots(1, 3, figsize=(11, 3.1))
    ax = axes[0]
    idx = np.arange(1, N_EIGENVALUES + 1)
    ax.axvspan(3.5, 6.5, color=HIGHLIGHT, zorder=0)
    ax.plot(idx, eigenvalues[:N_EIGENVALUES], color=SERIES, linewidth=2, marker="o", markersize=4)
    ax.set_xticks(idx[::2])
    style(ax, "(a) Smallest eigenvalues of $L_{\\mathrm{sym}}$", "index $i$")
    ax.set_ylabel("$\\lambda_i$", fontsize=9, color=MUTED)

    for ax, column, title in [
        (axes[1], "modularity", "(b) Modularity $Q$ of the partition"),
        (axes[2], "silhouette", "(c) Silhouette in spectral embedding"),
    ]:
        ax.axvspan(3.5, 6.5, color=HIGHLIGHT, zorder=0)
        ax.plot(table["k"], table[column], color=SERIES, linewidth=2, marker="o", markersize=4)
        ax.set_xticks(K_VALUES[::2])
        style(ax, title, "number of clusters $k$")

    fig.tight_layout()
    fig.savefig(OUTPUT_PNG, dpi=300, bbox_inches="tight")
    plt.close(fig)

    p.write_table(
        OUTPUT_TEX,
        "Model-selection diagnostics for the all-day spectral partition as a function of $k$. "
        "The eigengap is $\\lambda_{k+1}-\\lambda_k$ of the normalized Laplacian; modularity $Q$ and normalized cut (Ncut) are evaluated on $W$; "
        "the silhouette is computed on the row-normalized spectral embedding used by $k$-means.",
        "tab:all-day-k-selection",
        "rrrrr",
        "$k$ & Eigengap & $Q$ & Ncut & Silhouette",
        [f"{r.k} & {r.eigengap_after_k:.4f} & {r.modularity:.3f} & {r.normalized_cut:.3f} & {r.silhouette:.3f} \\\\" for r in table.itertuples()],
    )
    print(f"Saved: {OUTPUT_PNG}\nSaved: {OUTPUT_CSV}\nSaved: {OUTPUT_TEX}")


if __name__ == "__main__":
    main()
