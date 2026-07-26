"""Generate the morning k=7 business-land-use validation table used in the paper."""

from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
INPUT = BASE_DIR / "time_window_k7_clusters_min100" / "morning_k7_pluto_business_ratio_by_cluster.csv"
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
OUTPUT_CSV = OUTPUT_DIR / "table_morning_k7_business_validation.csv"
OUTPUT_TEX = OUTPUT_DIR / "tab_morning_k7_business_validation.tex"


def fmt_int(x) -> str:
    return f"{int(x):,}"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(INPUT).sort_values("incoming_external", ascending=False)
    table = df[[
        "cluster",
        "incoming_external",
        "net_in_minus_out",
        "business_share_of_functional_area",
        "business_to_nonbusiness_ratio",
        "business_dominance_vs_residential",
    ]].copy()
    table.to_csv(OUTPUT_CSV, index=False)

    rows = "\n".join(
        f"{int(r.cluster)} & {fmt_int(r.incoming_external)} & {fmt_int(r.net_in_minus_out)} & {r.business_share_of_functional_area:.3f} & {r.business_to_nonbusiness_ratio:.3f} & {r.business_dominance_vs_residential:.3f} \\\\"
        for r in table.itertuples(index=False)
    )
    tex = f"""\\begin{{table}}[h]
\\caption{{Morning $k=7$ flow and PLUTO business-land-use validation by cluster. Business share is business/commercial area divided by total measured functional area.}}\\label{{tab:morning-k7-business-validation}}%
\\centering
\\scriptsize
\\begin{{tabular}}{{@{{}}lrrrrr@{{}}}}
\\toprule
Cluster & Ext. in & Net & Bus. share & Bus./nonbus. & Bus./res. \\\\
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
