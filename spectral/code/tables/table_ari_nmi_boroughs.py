"""Generate Table: ARI/NMI agreement between spectral clusters and boroughs.

Input: all_times_k234_clusters_min100/all_times_k234_min100_summary.csv
Output:
  - tables/outputs/table_ari_nmi_boroughs.csv
  - tables/outputs/table_ari_nmi_boroughs.tex
"""

from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[2]
INPUT = BASE_DIR / "all_times_k234_clusters_min100" / "all_times_k234_min100_summary.csv"
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
OUTPUT_CSV = OUTPUT_DIR / "table_ari_nmi_boroughs.csv"
OUTPUT_TEX = OUTPUT_DIR / "table_ari_nmi_boroughs.tex"


def dataframe_to_latex(df: pd.DataFrame) -> str:
    header = " & ".join(map(str, df.columns)) + r" \\"
    rows = [" & ".join(map(str, row)) + r" \\" for row in df.to_numpy()]
    return "\\begin{tabular}{" + "l" * len(df.columns) + "}\n\\toprule\n" + header + "\n\\midrule\n" + "\n".join(rows) + "\n\\botrule\n\\end{tabular}\n"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(INPUT)
    table = df[["k", "active_zones", "filtered_zones", "ari_vs_borough_active_zones", "nmi_vs_borough_active_zones"]].copy()
    table = table.rename(columns={
        "k": "k",
        "active_zones": "Active zones",
        "filtered_zones": "Filtered zones",
        "ari_vs_borough_active_zones": "ARI vs boroughs",
        "nmi_vs_borough_active_zones": "NMI vs boroughs",
    })
    table["ARI vs boroughs"] = table["ARI vs boroughs"].round(3)
    table["NMI vs boroughs"] = table["NMI vs boroughs"].round(3)

    table.to_csv(OUTPUT_CSV, index=False)
    OUTPUT_TEX.write_text(dataframe_to_latex(table))
    print(table.to_string(index=False))
    print(f"Saved: {OUTPUT_CSV}")
    print(f"Saved: {OUTPUT_TEX}")


if __name__ == "__main__":
    main()
