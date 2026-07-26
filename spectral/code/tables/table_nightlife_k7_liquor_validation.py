"""Generate the nightlife liquor-license validation table used in the paper."""

from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
INPUT = BASE_DIR / "time_window_k7_clusters_min100" / "nightlife_k7_liquor_by_cluster.csv"
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
OUTPUT_CSV = OUTPUT_DIR / "table_nightlife_k7_liquor_validation.csv"
OUTPUT_TEX = OUTPUT_DIR / "tab_nightlife_k7_liquor.tex"


def fmt_int(x) -> str:
    return f"{int(x):,}"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(INPUT).sort_values("nightlife_license_count", ascending=False)
    table = df[["cluster", "incoming_external", "net_in_minus_out", "internal", "nightlife_license_count", "nightlife_licenses_per_zone"]].copy()
    table.to_csv(OUTPUT_CSV, index=False)

    rows = "\n".join(
        f"{int(r.cluster)} & {fmt_int(r.incoming_external)} & {fmt_int(r.net_in_minus_out)} & {fmt_int(r.internal)} & {fmt_int(r.nightlife_license_count)} & {r.nightlife_licenses_per_zone:.2f} \\\\"
        for r in table.itertuples(index=False)
    )
    tex = f"""\\begin{{table}}[h]
\\caption{{Nightlife-license validation for the $k=7$ nighttime taxi-flow clusters.}}\\label{{tab:nightlife-k7-liquor}}%
\\centering
\\scriptsize
\\begin{{tabular}}{{@{{}}lrrrrr@{{}}}}
\\toprule
Cluster & External in & Net in--out & Internal & Nightlife licenses & Licenses/zone \\\\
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
