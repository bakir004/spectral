"""Generate the nightlife k=7 non-airport inter-cluster flow matrix table."""

from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
INPUT = BASE_DIR / "time_window_k7_clusters_min100" / "nightlife_k7_cluster_movement_matrix.csv"
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
OUTPUT_CSV = OUTPUT_DIR / "table_nightlife_k7_flow_matrix.csv"
OUTPUT_TEX = OUTPUT_DIR / "tab_nightlife_k7_flow_matrix.tex"


def fmt_int(x) -> str:
    return f"{int(x):,}"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    matrix = pd.read_csv(INPUT, index_col=0)
    matrix.index = [f"C{int(i)}" for i in matrix.index]
    matrix.columns = [f"C{int(c)}" for c in matrix.columns]
    matrix.index.name = "Origin"
    matrix.to_csv(OUTPUT_CSV)

    rows = "\n".join(
        f"{idx} & " + " & ".join(fmt_int(v) for v in row) + r" \\"
        for idx, row in matrix.iterrows()
    )
    tex = f"""\\begin{{table}}[h]
\\caption{{Nightlife $k=7$ non-airport inter-cluster taxi movements. Rows are origin clusters and columns are destination clusters. The values are ride counts during 20:00--03:00, excluding trips to or from airport taxi zones.}}\\label{{tab:nightlife-k7-flow-matrix}}%
\\centering
\\scriptsize
\\begin{{tabular}}{{@{{}}lrrrrrrr@{{}}}}
\\toprule
Origin & C0 & C1 & C2 & C3 & C4 & C5 & C6 \\\\
\\midrule
{rows}
\\botrule
\\end{{tabular}}
\\end{{table}}
"""
    OUTPUT_TEX.write_text(tex)
    print(matrix.map(fmt_int).to_string())
    print(f"Saved: {OUTPUT_CSV}")
    print(f"Saved: {OUTPUT_TEX}")


if __name__ == "__main__":
    main()
