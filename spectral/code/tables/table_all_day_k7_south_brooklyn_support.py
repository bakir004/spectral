"""Generate support table for the k=7 southern Brooklyn cluster interpretation."""
from pathlib import Path
import pandas as pd

BASE_DIR=Path(__file__).resolve().parents[2]
TRIPS=BASE_DIR/"data"/"yellow_tripdata_2025-01.parquet"
LABELS=BASE_DIR/"code"/"results"/"all_day_k7_clusters_min100"/"taxi_flow_clusters_all_day_k7_min100_labels.csv"
ZONES=BASE_DIR/"data"/"taxi_zone_lookup.csv"
LANDUSE=BASE_DIR/"code"/"results"/"pluto_landuse_analysis"/"pluto_landuse_by_taxi_zone.csv"
OUTDIR=Path(__file__).resolve().parent/"outputs"
OUTCSV=OUTDIR/"table_all_day_k7_south_brooklyn_support.csv"
OUTTEX=OUTDIR/"tab_all_day_k7_south_brooklyn_support.tex"
SOUTH_CLUSTER=5
NORTH_BK_CLUSTER=0

def pct(x): return f"{100*x:.1f}"
def tex_escape(s): return str(s).replace('%', r'\%')


def make_tex(rows: pd.DataFrame, top_zones: str) -> str:
    texrows = "\n".join(f"{tex_escape(r.Measure)} & {tex_escape(r.Value)} \\\\" for _,r in rows.iterrows())
    return f"""\\begin{{table}}[h]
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
    OUTDIR.mkdir(parents=True, exist_ok=True)
    lab=pd.read_csv(LABELS)
    zones=pd.read_csv(ZONES)
    land=pd.read_csv(LANDUSE)
    active=lab[lab.cluster>=0].merge(zones,on="LocationID").merge(land[["LocationID","residential_area_share"]],on="LocationID",how="left")
    zone_to_cluster=dict(zip(lab[lab.cluster>=0].LocationID, lab[lab.cluster>=0].cluster.astype(int)))
    manhattan=set(zones[zones.Borough=="Manhattan"].LocationID)
    south=set(active[active.cluster==SOUTH_CLUSTER].LocationID)
    north_bk=set(active[active.cluster==NORTH_BK_CLUSTER].LocationID)
    trips=pd.read_parquet(TRIPS, columns=["PULocationID","DOLocationID"])
    touch=trips[trips.PULocationID.isin(south)|trips.DOLocationID.isin(south)].copy()
    n=len(touch)
    intra=((touch.PULocationID.isin(south))&(touch.DOLocationID.isin(south))).sum()
    man=((touch.PULocationID.isin(manhattan))|(touch.DOLocationID.isin(manhattan))).sum()
    nbk=((touch.PULocationID.isin(north_bk))|(touch.DOLocationID.isin(north_bk))).sum()
    other=n-intra-man-nbk
    g=active[active.cluster==SOUTH_CLUSTER]
    top="; ".join(g.sort_values("activity",ascending=False).Zone.head(8))
    res_mean=g.residential_area_share.mean()
    rows=pd.DataFrame([
        {"Measure":"Zones in southern Brooklyn cluster","Value":len(g)},
        {"Measure":"Mean residential building-area share","Value":f"{pct(res_mean)}%"},
        {"Measure":"Trips touching cluster","Value":f"{n:,}"},
        {"Measure":"Intracluster trips","Value":f"{intra:,} ({pct(intra/n)}%)"},
        {"Measure":"Trips linked to Manhattan","Value":f"{man:,} ({pct(man/n)}%)"},
        {"Measure":"Trips linked to northwestern Brooklyn cluster","Value":f"{nbk:,} ({pct(nbk/n)}%)"},
    ])
    rows.to_csv(OUTCSV,index=False)
    OUTTEX.write_text(make_tex(rows, top))
    print(rows.to_string(index=False))
    print("Top zones:", top)
    print(f"Saved: {OUTCSV}\nSaved: {OUTTEX}")
if __name__=="__main__": main()
