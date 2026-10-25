"""Generate all-day k=2 cluster traffic summary table.

For each of the two k=2 clusters, report external outgoing movement,
external incoming movement, and intracluster movement from January 2025 yellow
 taxi trips. The script prints the table to the console and writes CSV/TeX
outputs under code/tables/outputs/.
"""

from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
TRIPS = BASE_DIR / "data" / "yellow_tripdata_2025-01.parquet"
LABELS = BASE_DIR / "code" / "results" / "all_day_k2_clusters_min100" / "taxi_flow_clusters_all_day_k2_min100_labels.csv"
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
OUTPUT_CSV = OUTPUT_DIR / "table_all_day_k2_cluster_traffic.csv"
OUTPUT_TEX = OUTPUT_DIR / "tab_all_day_k2_cluster_traffic.tex"


def fmt_int(x) -> str:
    return f"{int(x):,}"


def make_tex(table: pd.DataFrame) -> str:
    rows = "\n".join(
        f"{r['Cluster']} & {r['Zones']} & {fmt_int(r['Outgoing to other cluster'])} & "
        f"{fmt_int(r['Incoming from other cluster'])} & {fmt_int(r['Intracluster movement'])} & "
        f"{fmt_int(r['Total reported movement'])} \\\\" 
        for _, r in table.iterrows()
    )

    return f"""\\begin{{table}}[!htbp]
\\caption{{All-day $k=2$ cluster traffic summary. Outgoing and incoming movements count trips between the given cluster and the other active cluster; intracluster movement counts trips whose pickup and dropoff are both inside the same cluster. Only zones passing the 100-trip activity threshold are included.}}\\label{{tab:all-day-k2-cluster-traffic}}%
\\centering
\\small
\\begin{{tabular}}{{@{{}}lrrrrr@{{}}}}
\\toprule
Cluster & Zones & Outgoing & Incoming & Intracluster & Total \\\\
\\midrule
{rows}
\\botrule
\\end{{tabular}}
\\end{{table}}
"""


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    labels = pd.read_csv(LABELS)
    active = labels.loc[labels["cluster"] >= 0, ["LocationID", "cluster"]].copy()
    active["cluster"] = active["cluster"].astype(int)
    cluster_by_zone = dict(zip(active["LocationID"], active["cluster"]))
    zone_counts = active.groupby("cluster").size().to_dict()

    trips = pd.read_parquet(TRIPS, columns=["PULocationID", "DOLocationID"])
    trips["origin_cluster"] = trips["PULocationID"].map(cluster_by_zone)
    trips["destination_cluster"] = trips["DOLocationID"].map(cluster_by_zone)
    valid = trips.dropna(subset=["origin_cluster", "destination_cluster"]).copy()
    valid["origin_cluster"] = valid["origin_cluster"].astype(int)
    valid["destination_cluster"] = valid["destination_cluster"].astype(int)

    flow = pd.crosstab(valid["origin_cluster"], valid["destination_cluster"])
    flow = flow.reindex(index=[0, 1], columns=[0, 1], fill_value=0)

    records = []
    for c in [0, 1]:
        other = 1 - c
        outgoing = int(flow.loc[c, other])
        incoming = int(flow.loc[other, c])
        intra = int(flow.loc[c, c])
        total_touching = outgoing + incoming + intra
        records.append(
            {
                "Cluster": f"C{c}",
                "Zones": int(zone_counts.get(c, 0)),
                "Outgoing to other cluster": outgoing,
                "Incoming from other cluster": incoming,
                "Intracluster movement": intra,
                "Total reported movement": total_touching,
            }
        )

    table = pd.DataFrame(records)
    table.to_csv(OUTPUT_CSV, index=False)

    OUTPUT_TEX.write_text(make_tex(table))

    printable = table.copy()
    for col in printable.columns[2:]:
        printable[col] = printable[col].map(fmt_int)
    print(printable.to_string(index=False))
    print("\nFlow matrix, rows=origin cluster, columns=destination cluster:")
    print(flow.map(fmt_int).to_string())
    print(f"Saved: {OUTPUT_CSV}")
    print(f"Saved: {OUTPUT_TEX}")


if __name__ == "__main__":
    main()
