"""Table 1: k-selection diagnostics (eigengap, modularity, normalized cut, silhouette).

Writes overleaf/tables/tab01_k_selection.tex.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import pipeline as p  # noqa: E402
from common.analyses import k_selection  # noqa: E402


def main():
    p.TABLES_DIR.mkdir(parents=True, exist_ok=True)
    _, table = k_selection()
    print(table.to_string(index=False))
    output = p.TABLES_DIR / "tab01_k_selection.tex"
    p.write_table(
        output,
        "Model-selection diagnostics for the all-day spectral partition as a function of $k$. "
        "The eigengap is $\\lambda_{k+1}-\\lambda_k$ of the normalized Laplacian; modularity $Q$ and normalized cut (Ncut) are evaluated on $W$; "
        "the silhouette is computed on the row-normalized spectral embedding used by $k$-means.",
        "tab:all-day-k-selection",
        "rrrrr",
        "$k$ & Eigengap & $Q$ & Ncut & Silhouette",
        [f"{r.k} & {r.eigengap_after_k:.4f} & {r.modularity:.3f} & {r.normalized_cut:.3f} & {r.silhouette:.3f} \\\\" for r in table.itertuples()],
    )
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()
