"""Generate all-day k=6 airport-ride share by cluster.

For each k=6 cluster, this script computes the share of rides touching the
cluster that are airport-related. A ride touches a cluster if either its pickup
or dropoff zone is in that cluster. A ride is airport-related if either endpoint
is Newark (1), JFK (132), or LaGuardia (138). The output demonstrates whether
the airport-oriented clusters have the largest airport-ride shares.

A cluster that contains an airport zone has a high share partly by definition,
because every ride touching the airport zone is airport-related. The shares are
therefore also computed with the airport zones removed from every cluster, so
that they describe only the rides touching the cluster's other zones.
"""

from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
TRIPS = BASE_DIR / "data" / "yellow_tripdata_2025-01.parquet"
LABELS = BASE_DIR / "code" / "results" / "all_day_k6_clusters_min100" / "taxi_flow_clusters_all_day_k6_min100_labels.csv"
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
OUTPUT_CSV = OUTPUT_DIR / "table_all_day_k6_airport_cluster_shares.csv"
OUTPUT_TEX = OUTPUT_DIR / "tab_all_day_k6_airport_cluster_shares.tex"

AIRPORT_ZONES = {
    1: "EWR",
    132: "JFK",
    138: "LGA",
}


def fmt_int(x) -> str:
    return f"{int(x):,}"


def fmt_pct(x) -> str:
    return f"{100 * float(x):.1f}"


def make_tex(table: pd.DataFrame, city_share: float) -> str:
    def cluster_name(r):
        return f"{r['Cluster']} ({r['Contains airport zone']})" if r["Contains airport zone"] != "--" else r["Cluster"]

    tex_rows = "\n".join(
        f"{cluster_name(r)} & {r['Zones']} & {fmt_int(r['Trips touching cluster'])} & "
        f"{fmt_pct(r['Airport-related share'])} & {fmt_pct(r['JFK share'])} & {fmt_pct(r['LGA share'])} & "
        f"{fmt_pct(r['Airport-related share excl. airport zones'])} & "
        f"{fmt_pct(r['JFK share excl. airport zones'])} & {fmt_pct(r['LGA share excl. airport zones'])} \\\\"
        for _, r in table.iterrows()
    )
    return f"""\\begin{{table}}[!htbp]
\\caption{{Airport-related ride share by all-day $k=6$ cluster. A ride is counted for a cluster if either endpoint is in that cluster, and it is airport-related if either endpoint is EWR, JFK, or LaGuardia. Shares are percentages of rides touching the cluster; the airport zone a cluster contains is given in parentheses. The right-hand columns repeat the calculation with the airport zones removed from their clusters, so that rides are counted only if they touch one of the cluster's other zones. Across the whole city, {fmt_pct(city_share)}\\% of rides are airport-related.}}\\label{{tab:all-day-k6-airport-cluster-shares}}%
\\centering
\\scriptsize
\\setlength{{\\tabcolsep}}{{3.5pt}}
\\begin{{tabular}}{{@{{}}lrrrrrrrr@{{}}}}
\\toprule
& & & \\multicolumn{{3}}{{c}}{{All zones}} & \\multicolumn{{3}}{{c}}{{Airport zones excluded}} \\\\
\\cmidrule(lr){{4-6}}\\cmidrule(l){{7-9}}
Cluster & Zones & Trips & Airport \\% & JFK \\% & LGA \\% & Airport \\% & JFK \\% & LGA \\% \\\\
\\midrule
{tex_rows}
\\botrule
\\end{{tabular}}
\\end{{table}}
"""


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    labels = pd.read_csv(LABELS)
    active = labels.loc[labels["cluster"] >= 0, ["LocationID", "cluster"]].copy()
    active["cluster"] = active["cluster"].astype(int)

    trips = pd.read_parquet(TRIPS, columns=["PULocationID", "DOLocationID"])
    airport_ids = set(AIRPORT_ZONES)
    is_airport = trips["PULocationID"].isin(airport_ids) | trips["DOLocationID"].isin(airport_ids)
    is_jfk = (trips["PULocationID"] == 132) | (trips["DOLocationID"] == 132)
    is_lga = (trips["PULocationID"] == 138) | (trips["DOLocationID"] == 138)
    records = []

    for cluster, group in sorted(active.groupby("cluster")):
        zones = set(group["LocationID"])
        touches_cluster = trips["PULocationID"].isin(zones) | trips["DOLocationID"].isin(zones)
        cluster_trips = trips.loc[touches_cluster]
        total = len(cluster_trips)

        airport_related = cluster_trips["PULocationID"].isin(airport_ids) | cluster_trips["DOLocationID"].isin(airport_ids)
        jfk_related = (cluster_trips["PULocationID"] == 132) | (cluster_trips["DOLocationID"] == 132)
        lga_related = (cluster_trips["PULocationID"] == 138) | (cluster_trips["DOLocationID"] == 138)
        ewr_related = (cluster_trips["PULocationID"] == 1) | (cluster_trips["DOLocationID"] == 1)

        other_zones = zones - airport_ids
        touches_other = trips["PULocationID"].isin(other_zones) | trips["DOLocationID"].isin(other_zones)
        total_other = int(touches_other.sum())

        records.append(
            {
                "Cluster": f"C{cluster}",
                "Zones": len(zones),
                "Trips touching cluster": total,
                "Airport-related rides": int(airport_related.sum()),
                "Airport-related share": airport_related.mean() if total else 0,
                "JFK share": jfk_related.mean() if total else 0,
                "LGA share": lga_related.mean() if total else 0,
                "EWR share": ewr_related.mean() if total else 0,
                "Contains airport zone": ", ".join(name for zid, name in AIRPORT_ZONES.items() if zid in zones) or "--",
                "Trips excl. airport zones": total_other,
                "Airport-related share excl. airport zones": is_airport[touches_other].mean() if total_other else 0,
                "JFK share excl. airport zones": is_jfk[touches_other].mean() if total_other else 0,
                "LGA share excl. airport zones": is_lga[touches_other].mean() if total_other else 0,
            }
        )

    table = pd.DataFrame(records).sort_values("Airport-related share", ascending=False)
    table.to_csv(OUTPUT_CSV, index=False)

    OUTPUT_TEX.write_text(make_tex(table, is_airport.mean()))
    print(f"City-wide airport-related share: {fmt_pct(is_airport.mean())}%")

    printable = table.copy()
    for col in ["Trips touching cluster", "Airport-related rides", "Trips excl. airport zones"]:
        printable[col] = printable[col].map(fmt_int)
    for col in [c for c in printable.columns if "share" in c]:
        printable[col] = printable[col].map(lambda x: fmt_pct(x) + "%")
    print(printable.to_string(index=False))
    print(f"Saved: {OUTPUT_CSV}")
    print(f"Saved: {OUTPUT_TEX}")


if __name__ == "__main__":
    main()
