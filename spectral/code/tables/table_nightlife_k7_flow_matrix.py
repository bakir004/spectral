"""Generate Table: nightlife k=7 non-airport inter-cluster flow matrix.

Input: time_window_k7_clusters_min100/nightlife_k7_cluster_movement_matrix.csv
Output:
  - tables/outputs/table_nightlife_k7_flow_matrix.csv
  - tables/outputs/table_nightlife_k7_flow_matrix.tex

The upstream movement matrix is generated with airport zones excluded from the
validation counts while preserving the original k=7 cluster labels.
"""

from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[2]
INPUT = BASE_DIR / "time_window_k7_clusters_min100" / "nightlife_k7_cluster_movement_matrix.csv"
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
OUTPUT_CSV = OUTPUT_DIR / "table_nightlife_k7_flow_matrix.csv"
OUTPUT_TEX = OUTPUT_DIR / "table_nightlife_k7_flow_matrix.tex"


def dataframe_to_latex(df: pd.DataFrame) -> str:
    header = " & ".join([df.index.name or ""] + list(map(str, df.columns))) + r" \\"
    rows = []
    for idx, row in df.iterrows():
        rows.append(" & ".join([str(idx)] + [str(v) for v in row.to_list()]) + r" \\")
    return "\\begin{tabular}{" + "l" * (len(df.columns) + 1) + "}\n\\toprule\n" + header + "\n\\midrule\n" + "\n".join(rows) + "\n\\botrule\n\\end{tabular}\n"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    matrix = pd.read_csv(INPUT, index_col=0)
    matrix.index = [f"C{int(i)}" for i in matrix.index]
    matrix.columns = [f"C{int(c)}" for c in matrix.columns]
    matrix.index.name = "Origin"

    matrix.to_csv(OUTPUT_CSV)
    printable = matrix.map(lambda x: f"{int(x):,}")
    OUTPUT_TEX.write_text(dataframe_to_latex(printable))
    print(printable.to_string())
    print(f"Saved: {OUTPUT_CSV}")
    print(f"Saved: {OUTPUT_TEX}")


if __name__ == "__main__":
    main()
