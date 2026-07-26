"""Generate the borough-agreement table used in the paper."""

from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
INPUT = BASE_DIR / "all_times_k234_clusters_min100" / "all_times_k234_min100_summary.csv"
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
OUTPUT_CSV = OUTPUT_DIR / "table_ari_nmi_boroughs.csv"
OUTPUT_TEX = OUTPUT_DIR / "tab_ari_nmi_boroughs.tex"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(INPUT)
    table = pd.DataFrame({
        "Number of clusters": [f"$k={int(k)}$" for k in df["k"]],
        "ARI": [f"{x:.4f}" for x in df["ari_vs_borough_active_zones"]],
        "NMI": [f"{x:.4f}" for x in df["nmi_vs_borough_active_zones"]],
    })
    table.to_csv(OUTPUT_CSV, index=False)

    rows = "\n".join(
        f"{r['Number of clusters']} & {r['ARI']} & {r['NMI']} \\\\"
        for _, r in table.iterrows()
    )
    tex = f"""\\begin{{table}}[h]
\\caption{{Agreement between spectral taxi-flow clusters and borough labels on active zones only.}}\\label{{tab:ari-nmi-boroughs}}%
\\begin{{tabular}}{{@{{}}lll@{{}}}}
\\toprule
Number of clusters & ARI & NMI \\\\
\\midrule
{rows}
\\botrule
\\end{{tabular}}
\\end{{table}}
"""
    OUTPUT_TEX.write_text(tex)
    print(table.to_string(index=False))
    print(f"Saved: {OUTPUT_CSV}")
    print(f"Saved: {OUTPUT_TEX}")


if __name__ == "__main__":
    main()
