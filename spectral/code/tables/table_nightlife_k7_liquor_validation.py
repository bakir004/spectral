"""Generate Table: nightlife-license validation for k=7 clusters.

Input: time_window_k7_clusters_min100/nightlife_k7_liquor_by_cluster.csv
Output:
  - tables/outputs/table_nightlife_k7_liquor_validation.csv
  - tables/outputs/table_nightlife_k7_liquor_validation.tex

The upstream validation keeps the k=7 cluster labels fixed but excludes airport
zones from the movement and liquor-license validation statistics.
"""

from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[2]
INPUT = BASE_DIR / "time_window_k7_clusters_min100" / "nightlife_k7_liquor_by_cluster.csv"
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
OUTPUT_CSV = OUTPUT_DIR / "table_nightlife_k7_liquor_validation.csv"
OUTPUT_TEX = OUTPUT_DIR / "table_nightlife_k7_liquor_validation.tex"


def dataframe_to_latex(df: pd.DataFrame) -> str:
    header = " & ".join(map(str, df.columns)) + r" \\"
    rows = [" & ".join(map(str, row)) + r" \\" for row in df.to_numpy()]
    return "\\begin{tabular}{" + "l" * len(df.columns) + "}\n\\toprule\n" + header + "\n\\midrule\n" + "\n".join(rows) + "\n\\botrule\n\\end{tabular}\n"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(INPUT)
    table = df[[
        "cluster",
        "incoming_external",
        "net_in_minus_out",
        "internal",
        "nightlife_license_count",
        "nightlife_licenses_per_zone",
    ]].copy()
    table = table.rename(columns={
        "cluster": "Cluster",
        "incoming_external": "External in",
        "net_in_minus_out": "Net in--out",
        "internal": "Internal",
        "nightlife_license_count": "Nightlife licenses",
        "nightlife_licenses_per_zone": "Licenses/zone",
    })
    table["Licenses/zone"] = table["Licenses/zone"].round(2)

    # Match paper ordering: sorted by nightlife-license count descending.
    table = table.sort_values("Nightlife licenses", ascending=False)
    table.to_csv(OUTPUT_CSV, index=False)

    printable = table.copy()
    for col in ["External in", "Net in--out", "Internal", "Nightlife licenses"]:
        printable[col] = printable[col].map(lambda x: f"{int(x):,}")
    printable["Licenses/zone"] = printable["Licenses/zone"].map(lambda x: f"{float(x):.2f}")

    OUTPUT_TEX.write_text(dataframe_to_latex(printable))
    print(printable.to_string(index=False))
    print(f"Saved: {OUTPUT_CSV}")
    print(f"Saved: {OUTPUT_TEX}")


if __name__ == "__main__":
    main()
