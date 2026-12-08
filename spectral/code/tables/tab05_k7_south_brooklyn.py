"""Table 5: profile of the southern Brooklyn cluster of the all-day k=7 partition.

Writes overleaf/tables/tab05_k7_south_brooklyn.tex.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402

from common import pipeline as p  # noqa: E402
from common.landuse import landuse_table  # noqa: E402

SOUTH_CLUSTER = 5       # southern Brooklyn in the k=7 partition
NORTH_BK_CLUSTER = 0    # northwestern Brooklyn and lower Manhattan


def pct(x):
    return f"{100*x:.1f}"


def tex_escape(s):
    return str(s).replace('%', r'\%')


def make_tex(rows: pd.DataFrame, top_zones: str) -> str:
    texrows = "\n".join(f"{tex_escape(r.Measure)} & {tex_escape(r.Value)} \\\\" for _, r in rows.iterrows())
    return f"""\\begin{{table}}[!htbp]
\\caption{{Quantitative profile of the all-day $k=7$ southern Brooklyn cluster. The cluster contains zones such as {top_zones}.}}\\label{{tab:all-day-k7-south-brooklyn-support}}%
\\centering
\\small
\\begin{{tabular}}{{@{{}}lr@{{}}}}
\\toprule
Measure & Value \\\\
\\midrule
{texrows}
\\botrule
\\end{{tabular}}
\\end{{table}}
"""


def main():
    p.TABLES_DIR.mkdir(parents=True, exist_ok=True)
    lab = p.all_day_labels(7)
    zones = pd.read_csv(p.ZONE_LOOKUP)
    land = landuse_table()
    active = lab[lab.cluster >= 0].merge(zones, on="LocationID").merge(land[["LocationID", "residential_area_share"]], on="LocationID", how="left")
    manhattan = set(zones[zones.Borough == "Manhattan"].LocationID)
    south = set(active[active.cluster == SOUTH_CLUSTER].LocationID)
    north_bk = set(active[active.cluster == NORTH_BK_CLUSTER].LocationID)

    trips = p.load_trips()
    touch = trips[trips.PULocationID.isin(south) | trips.DOLocationID.isin(south)]
    n = len(touch)
    intra = ((touch.PULocationID.isin(south)) & (touch.DOLocationID.isin(south))).sum()
    man = ((touch.PULocationID.isin(manhattan)) | (touch.DOLocationID.isin(manhattan))).sum()
    nbk = ((touch.PULocationID.isin(north_bk)) | (touch.DOLocationID.isin(north_bk))).sum()

    g = active[active.cluster == SOUTH_CLUSTER]
    top = "; ".join(g.sort_values("activity", ascending=False).Zone.head(8))
    rows = pd.DataFrame([
        {"Measure": "Zones in southern Brooklyn cluster", "Value": len(g)},
        {"Measure": "Mean residential share", "Value": f"{pct(g.residential_area_share.mean())}%"},
        {"Measure": "Trips touching cluster", "Value": f"{n:,}"},
        {"Measure": "Intracluster trips", "Value": f"{intra:,} ({pct(intra/n)}%)"},
        {"Measure": "Trips linked to Manhattan", "Value": f"{man:,} ({pct(man/n)}%)"},
        {"Measure": "Trips linked to northwestern Brooklyn cluster", "Value": f"{nbk:,} ({pct(nbk/n)}%)"},
    ])
    print(rows.to_string(index=False))
    print("Top zones:", top)

    output = p.TABLES_DIR / "tab05_k7_south_brooklyn.tex"
    output.write_text(make_tex(rows, top))
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()
