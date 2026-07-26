"""Generate Table: external exchange among main nightlife clusters.

Input: time_window_k7_clusters_min100/nightlife_k7_core_cluster_exchange_summary.csv
Output:
  - tables/outputs/table_nightlife_k7_core_exchange.csv
  - tables/outputs/table_nightlife_k7_core_exchange.tex

The table reports how much external outbound traffic from clusters 2, 3, 5, and
6 goes to the other clusters in that same set, after airport zones are excluded
from validation counts.
"""

from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[2]
INPUT = BASE_DIR / "time_window_k7_clusters_min100" / "nightlife_k7_core_cluster_exchange_summary.csv"
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
OUTPUT_CSV = OUTPUT_DIR / "table_nightlife_k7_core_exchange.csv"
OUTPUT_TEX = OUTPUT_DIR / "table_nightlife_k7_core_exchange.tex"


def dataframe_to_latex(df: pd.DataFrame) -> str:
    header = " & ".join(map(str, df.columns)) + r" \\"
    rows = [" & ".join(map(str, row)) + r" \\" for row in df.to_numpy()]
    return "\\begin{tabular}{" + "l" * len(df.columns) + "}\n\\toprule\n" + header + "\n\\midrule\n" + "\n".join(rows) + "\n\\botrule\n\\end{tabular}\n"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(INPUT)
    table = df[[
        "cluster",
        "outbound_external",
        "outbound_to_core_2356",
        "outbound_to_other_clusters",
        "outbound_core_share",
    ]].copy()
    table = table.rename(columns={
        "cluster": "Cluster",
        "outbound_external": "External outbound",
        "outbound_to_core_2356": "To clusters {2,3,5,6}",
        "outbound_to_other_clusters": "To other clusters",
        "outbound_core_share": "Core share",
    })

    total_external = int(table["External outbound"].sum())
    total_core = int(table["To clusters {2,3,5,6}"].sum())
    total_other = int(table["To other clusters"].sum())
    total_share = total_core / total_external if total_external else 0
    total_row = pd.DataFrame([{
        "Cluster": "Total",
        "External outbound": total_external,
        "To clusters {2,3,5,6}": total_core,
        "To other clusters": total_other,
        "Core share": total_share,
    }])
    table = pd.concat([table, total_row], ignore_index=True)

    table.to_csv(OUTPUT_CSV, index=False)

    printable = table.copy()
    for col in ["External outbound", "To clusters {2,3,5,6}", "To other clusters"]:
        printable[col] = printable[col].map(lambda x: f"{int(x):,}")
    printable["Core share"] = printable["Core share"].map(lambda x: f"{100 * float(x):.1f}\\%")

    OUTPUT_TEX.write_text(dataframe_to_latex(printable))
    print(printable.to_string(index=False))
    print(f"Saved: {OUTPUT_CSV}")
    print(f"Saved: {OUTPUT_TEX}")


if __name__ == "__main__":
    main()
