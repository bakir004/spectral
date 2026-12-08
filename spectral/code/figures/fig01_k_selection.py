"""Figure 1: diagnostics for choosing k (eigenvalues, modularity, silhouette).

Writes overleaf/images/fig01_k_selection.png.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from common import pipeline as p  # noqa: E402
from common.analyses import K_SELECTION_VALUES, k_selection  # noqa: E402

N_EIGENVALUES = 15
HIGHLIGHT = "#e6e6e6"
# Fixed y-ranges so each panel shows the informative range with round ticks.
Y_LIMITS = {
    "eigenvalues": (0.0, 0.9, 0.1),
    "modularity": (0.30, 0.45, 0.03),
    "silhouette": (0.45, 0.85, 0.1),
}


def style(ax, title, xlabel):
    ax.set_title(title, fontsize=13, color="black", loc="left")
    ax.set_xlabel(xlabel, fontsize=12, color="black")
    ax.tick_params(labelsize=11, colors="black")
    ax.grid(axis="y", color="#d0d0d0", linewidth=0.6)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("black")


def set_y_range(ax, key):
    low, high, step = Y_LIMITS[key]
    ax.set_ylim(low, high)
    ax.set_yticks(np.round(np.arange(low, high + step / 2, step), 2))


def main():
    p.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    eigenvalues, table = k_selection()
    print("First eigenvalues:", np.round(eigenvalues[:N_EIGENVALUES], 4))

    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6))
    ax = axes[0]
    idx = np.arange(1, N_EIGENVALUES + 1)
    ax.axvspan(3.5, 6.5, color=HIGHLIGHT, zorder=0)
    ax.plot(idx, eigenvalues[:N_EIGENVALUES], color="black", linewidth=2, marker="o", markersize=4)
    ax.set_xticks(idx[::2])
    style(ax, "(a) Smallest eigenvalues of $L_{\\mathrm{sym}}$", "index $i$")
    ax.set_ylabel("$\\lambda_i$", fontsize=12, color="black")
    set_y_range(ax, "eigenvalues")

    for ax, column, title in [
        (axes[1], "modularity", "(b) Modularity $Q$ of the partition"),
        (axes[2], "silhouette", "(c) Silhouette in spectral embedding"),
    ]:
        ax.axvspan(3.5, 6.5, color=HIGHLIGHT, zorder=0)
        ax.plot(table["k"], table[column], color="black", linewidth=2, marker="o", markersize=4)
        ax.set_xticks(K_SELECTION_VALUES[::2])
        style(ax, title, "number of clusters $k$")
        set_y_range(ax, column)

    fig.tight_layout()
    output = p.IMAGES_DIR / "fig01_k_selection.png"
    fig.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()
