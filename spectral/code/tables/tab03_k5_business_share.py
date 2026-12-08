"""Table 3: business land use of the clusters of the all-day k=5 partition.

Writes overleaf/tables/tab03_k5_business_share.tex.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402

from common import pipeline as p  # noqa: E402
from common.landuse import landuse_table  # noqa: E402


def make_tex(table: pd.DataFrame) -> str:
    texrows = "\n".join(
        f"{r.Cluster} & {r.Zones} & {100*r['Mean business share']:.1f} & "
        f"{100*r['Median business share']:.1f} & {int(r['Total business area']):,} \\\\"
        for _, r in table.iterrows()
    )
    return f"""\\begin{{table}}[!htbp]
\\caption{{Business land-use support for the all-day $k=5$ partition. Business share is the commercial floor area of a taxi zone divided by its lot area, capped at 100\\% (see Section~\\ref{{sec:data}}); business area is total commercial floor area in square feet.}}\\label{{tab:all-day-k5-business-support}}%
\\centering
\\small
\\begin{{tabular}}{{@{{}}lrrrr@{{}}}}
\\toprule
Cluster & Zones & Mean business \\% & Median business \\% & Business area \\\\
\\midrule
{texrows}
\\botrule
\\end{{tabular}}
\\end{{table}}
"""


def main():
    p.TABLES_DIR.mkdir(parents=True, exist_ok=True)
    lab = p.all_day_labels(5)
    land = landuse_table()
    df = lab[lab.cluster >= 0].merge(land[["LocationID", "business_area_share", "business_area"]], on="LocationID", how="left")
    rows = []
    for c, g in df.groupby("cluster"):
        rows.append({
            "Cluster": f"C{int(c)}",
            "Zones": len(g),
            "Mean business share": g.business_area_share.mean(),
            "Median business share": g.business_area_share.median(),
            "Total business area": g.business_area.sum(skipna=True),
        })
    table = pd.DataFrame(rows).sort_values("Mean business share", ascending=False)
    print(table.to_string(index=False))

    output = p.TABLES_DIR / "tab03_k5_business_share.tex"
    output.write_text(make_tex(table))
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()
