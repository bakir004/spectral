"""Table 4: airport-related ride shares of the clusters of the all-day k=6 partition.

A ride touches a cluster if either endpoint is in it, and is airport-related if either
endpoint is Newark (1), JFK (132), or LaGuardia (138). Because every ride touching an
airport zone is airport-related, the shares are also computed with the airport zones
removed from their clusters.
Writes overleaf/tables/tab04_k6_airport_shares.tex.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402

from common import pipeline as p  # noqa: E402

AIRPORT_ZONES = {1: "EWR", 132: "JFK", 138: "LGA"}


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


def main():
    p.TABLES_DIR.mkdir(parents=True, exist_ok=True)
    labels = p.all_day_labels(6)
    active = labels.loc[labels["cluster"] >= 0, ["LocationID", "cluster"]]

    trips = p.load_trips()
    airport_ids = set(AIRPORT_ZONES)
    is_airport = trips["PULocationID"].isin(airport_ids) | trips["DOLocationID"].isin(airport_ids)
    is_jfk = (trips["PULocationID"] == 132) | (trips["DOLocationID"] == 132)
    is_lga = (trips["PULocationID"] == 138) | (trips["DOLocationID"] == 138)

    records = []
    for cluster, group in sorted(active.groupby("cluster")):
        zones = set(group["LocationID"])
        touches = trips["PULocationID"].isin(zones) | trips["DOLocationID"].isin(zones)
        total = int(touches.sum())
        other_zones = zones - airport_ids
        touches_other = trips["PULocationID"].isin(other_zones) | trips["DOLocationID"].isin(other_zones)
        total_other = int(touches_other.sum())
        records.append({
            "Cluster": f"C{cluster}",
            "Zones": len(zones),
            "Trips touching cluster": total,
            "Airport-related share": is_airport[touches].mean() if total else 0,
            "JFK share": is_jfk[touches].mean() if total else 0,
            "LGA share": is_lga[touches].mean() if total else 0,
            "Contains airport zone": ", ".join(name for zid, name in AIRPORT_ZONES.items() if zid in zones) or "--",
            "Airport-related share excl. airport zones": is_airport[touches_other].mean() if total_other else 0,
            "JFK share excl. airport zones": is_jfk[touches_other].mean() if total_other else 0,
            "LGA share excl. airport zones": is_lga[touches_other].mean() if total_other else 0,
        })
    table = pd.DataFrame(records).sort_values("Airport-related share", ascending=False)
    print(f"City-wide airport-related share: {fmt_pct(is_airport.mean())}%")
    print(table.to_string(index=False))

    output = p.TABLES_DIR / "tab04_k6_airport_shares.tex"
    output.write_text(make_tex(table, is_airport.mean()))
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()
