"""Generate the nightlife core-cluster exchange table used in the paper."""

from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
INPUT = BASE_DIR / "time_window_k7_clusters_min100" / "nightlife_k7_core_cluster_exchange_summary.csv"
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
OUTPUT_CSV = OUTPUT_DIR / "table_nightlife_k7_core_exchange.csv"
OUTPUT_TEX = OUTPUT_DIR / "tab_nightlife_k7_core_exchange.tex"


def fmt_int(x) -> str:
    return f"{int(x):,}"


def fmt_pct(x) -> str:
    return f"{100 * float(x):.1f}\\%"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(INPUT)
    table = df[["cluster", "outbound_external", "outbound_to_core_2356", "outbound_to_other_clusters", "outbound_core_share"]].copy()
    total_external = int(table["outbound_external"].sum())
    total_core = int(table["outbound_to_core_2356"].sum())
    total_other = int(table["outbound_to_other_clusters"].sum())
    table = pd.concat([
        table,
        pd.DataFrame([{
            "cluster": "Total",
            "outbound_external": total_external,
            "outbound_to_core_2356": total_core,
            "outbound_to_other_clusters": total_other,
            "outbound_core_share": total_core / total_external,
        }]),
    ], ignore_index=True)
    table.to_csv(OUTPUT_CSV, index=False)

    body = []
    for _, r in table.iterrows():
        prefix = "\\midrule\n" if r["cluster"] == "Total" else ""
        body.append(
            prefix
            + f"{r['cluster']} & {fmt_int(r['outbound_external'])} & {fmt_int(r['outbound_to_core_2356'])} & {fmt_int(r['outbound_to_other_clusters'])} & {fmt_pct(r['outbound_core_share'])} \\\\"
        )
    rows = "\n".join(body)
    tex = f"""\\begin{{table}}[h]
\\caption{{External exchange among the main nightlife clusters. The core share is the percentage of external outbound trips from a cluster that go to one of the other clusters in the set \\{{2,3,5,6\\}}.}}\\label{{tab:nightlife-k7-core-exchange}}%
\\centering
\\scriptsize
\\begin{{tabular}}{{@{{}}lrrrr@{{}}}}
\\toprule
Cluster & External outbound & To clusters \\{{2,3,5,6\\}} & To other clusters & Core share \\\\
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
