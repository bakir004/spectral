"""Generate k=5 business-share support table by cluster."""
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
LABELS = BASE_DIR / "code" / "results" / "all_day_k5_clusters_min100" / "taxi_flow_clusters_all_day_k5_min100_labels.csv"
LANDUSE = BASE_DIR / "code" / "results" / "pluto_landuse_analysis" / "pluto_landuse_by_taxi_zone.csv"
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
OUTPUT_TEX = OUTPUT_DIR / "tab_all_day_k5_business_cluster_support.tex"
OUTPUT_CSV = OUTPUT_DIR / "table_all_day_k5_business_cluster_support.csv"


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
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    lab = pd.read_csv(LABELS)
    land = pd.read_csv(LANDUSE)
    df = lab[lab.cluster >= 0].merge(land[["LocationID","zone","borough","business_area_share","business_area","bldgarea"]], on="LocationID", how="left")
    rows=[]
    for c,g in df.groupby("cluster"):
        rows.append({
            "Cluster": f"C{int(c)}",
            "Zones": len(g),
            "Mean business share": g.business_area_share.mean(),
            "Median business share": g.business_area_share.median(),
            "Total business area": g.business_area.sum(skipna=True),
            "Top active zones": "; ".join(lab[lab.cluster==c].merge(land[["LocationID","zone"]], on="LocationID").sort_values("activity", ascending=False).zone.head(3))
        })
    out=pd.DataFrame(rows).sort_values("Mean business share", ascending=False)
    out.to_csv(OUTPUT_CSV,index=False)
    OUTPUT_TEX.write_text(make_tex(out))
    p=out.copy()
    p["Mean business share"]=p["Mean business share"].map(lambda x:f"{100*x:.1f}%")
    p["Median business share"]=p["Median business share"].map(lambda x:f"{100*x:.1f}%")
    p["Total business area"]=p["Total business area"].map(lambda x:f"{int(x):,}")
    print(p.to_string(index=False))
    print(f"Saved: {OUTPUT_CSV}\nSaved: {OUTPUT_TEX}")
if __name__ == "__main__": main()
