"""Table 2: trips within and between the two clusters of the all-day k=2 partition.

Writes overleaf/tables/tab02_k2_cluster_traffic.tex.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402

from common import pipeline as p  # noqa: E402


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


def main():
    p.TABLES_DIR.mkdir(parents=True, exist_ok=True)
    labels = p.all_day_labels(2)
    active = labels.loc[labels["cluster"] >= 0, ["LocationID", "cluster"]]
    cluster_by_zone = dict(zip(active["LocationID"], active["cluster"]))
    zone_counts = active.groupby("cluster").size().to_dict()

    trips = p.load_trips()
    trips["origin_cluster"] = trips["PULocationID"].map(cluster_by_zone)
    trips["destination_cluster"] = trips["DOLocationID"].map(cluster_by_zone)
    valid = trips.dropna(subset=["origin_cluster", "destination_cluster"]).astype({"origin_cluster": int, "destination_cluster": int})
    flow = pd.crosstab(valid["origin_cluster"], valid["destination_cluster"]).reindex(index=[0, 1], columns=[0, 1], fill_value=0)

    records = []
    for c in [0, 1]:
        other = 1 - c
        outgoing, incoming, intra = int(flow.loc[c, other]), int(flow.loc[other, c]), int(flow.loc[c, c])
        records.append({
            "Cluster": f"C{c}",
            "Zones": int(zone_counts.get(c, 0)),
            "Outgoing to other cluster": outgoing,
            "Incoming from other cluster": incoming,
            "Intracluster movement": intra,
            "Total reported movement": outgoing + incoming + intra,
        })
    table = pd.DataFrame(records)
    print(table.to_string(index=False))

    output = p.TABLES_DIR / "tab02_k2_cluster_traffic.tex"
    output.write_text(make_tex(table))
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()
