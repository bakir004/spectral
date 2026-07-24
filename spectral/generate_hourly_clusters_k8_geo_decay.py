from pathlib import Path
import sys
import geopandas as gpd
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import SpectralClustering

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
TRIPS_PARQUET = DATA_DIR / "yellow_tripdata_2025-01.parquet"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"
PLUTO_ZONE_CSV = BASE_DIR / "pluto_landuse_analysis" / "pluto_landuse_by_taxi_zone.csv"
LIQUOR_ZONE_CSV = BASE_DIR / "liquor_license_analysis" / "liquor_license_counts_by_taxi_zone.csv"
MIN_ACTIVITY = 10
RANDOM_STATE = 42
ROSE_PINE = ["#eb6f92", "#f6c177", "#ebbcba", "#31748f", "#9ccfd8", "#c4a7e7", "#6e6a86", "#908caa", "#e0def4", "#f2e9e1"]
DISTANCE_DECAY_KM = 12.0


def build_flow(trips, location_ids, distance_decay=None):
    id_to_idx = {loc_id: idx for idx, loc_id in enumerate(location_ids)}
    n = len(location_ids)
    valid = trips[trips.PULocationID.isin(id_to_idx) & trips.DOLocationID.isin(id_to_idx) & (trips.PULocationID != trips.DOLocationID)]
    F = np.zeros((n, n), dtype=float)
    if len(valid):
        np.add.at(F, (valid.PULocationID.map(id_to_idx).to_numpy(), valid.DOLocationID.map(id_to_idx).to_numpy()), 1.0)
    A = F + F.T
    np.fill_diagonal(A, 0)
    activity = F.sum(1) + F.sum(0)
    safe = activity.copy(); safe[safe == 0] = 1e-12
    W = A / np.sqrt(np.outer(safe, safe))
    if distance_decay is not None:
        W = W * distance_decay
    np.fill_diagonal(W, 0)
    return F, W, activity, len(valid)


def run_cluster(W, k):
    return SpectralClustering(n_clusters=k, affinity="precomputed", assign_labels="kmeans", random_state=RANDOM_STATE, n_init=50).fit_predict(W)


def align(labels, ref, k):
    out = labels.copy(); valid = (labels >= 0) & (ref >= 0)
    if valid.sum() == 0: return out
    overlap = np.zeros((k, k), dtype=int)
    for c in range(k):
        for r in range(k): overlap[c, r] = np.sum(valid & (labels == c) & (ref == r))
    rows, cols = linear_sum_assignment(-overlap)
    for c, r in zip(rows, cols): out[labels == c] = r
    return out


def plot(zones, hour, k, out):
    fig, ax = plt.subplots(figsize=(12, 12))
    low = zones[zones.cluster < 0]; cl = zones[zones.cluster >= 0]
    if len(low): low.plot(ax=ax, color="#dddddd", edgecolor="#777777", linewidth=.2)
    cmap = mcolors.ListedColormap(ROSE_PINE[:k])
    cl.plot(ax=ax, column="cluster", categorical=True, cmap=cmap, vmin=0, vmax=k-1, edgecolor="#444444", linewidth=.25, legend=True, legend_kwds={"title":"Cluster","loc":"lower left","fontsize":8})
    ax.set_title(f"NYC taxi-flow spectral clustering, hour {hour:02d}:00--{hour+1:02d}:00, k={k}", fontsize=14)
    ax.set_axis_off(); plt.tight_layout(); plt.savefig(out, dpi=300, bbox_inches="tight"); plt.close(fig)


def flow_metrics(F, labels):
    rows=[]
    for c in sorted(x for x in np.unique(labels) if x >= 0):
        m=labels==c; internal=F[np.ix_(m,m)].sum(); outgoing=F[np.ix_(m,~m)].sum(); incoming=F[np.ix_(~m,m)].sum(); total=internal+outgoing+incoming
        rows.append({"cluster":int(c),"internal_trips":internal,"outgoing_trips":outgoing,"incoming_trips":incoming,"external_trips":outgoing+incoming,"total_involving_trips":total,"internal_ratio":internal/total if total else np.nan,"divergence":outgoing-incoming,"divergence_ratio":(outgoing-incoming)/(outgoing+incoming) if outgoing+incoming else np.nan})
    return pd.DataFrame(rows)


def build_distance_decay(zones_g, location_ids):
    zones_m = zones_g.to_crs(epsg=3857)
    centroids = zones_m.set_index("LocationID").loc[location_ids].geometry.centroid
    xy = np.column_stack([centroids.x.to_numpy(), centroids.y.to_numpy()])
    dist_km = np.sqrt(((xy[:, None, :] - xy[None, :, :]) ** 2).sum(axis=2)) / 1000.0
    decay = np.exp(-dist_km / DISTANCE_DECAY_KM)
    np.fill_diagonal(decay, 1.0)
    return decay


def process_k(k):
    img_dir = BASE_DIR / f"hourly_k{k}_geo_decay_clusters"
    tab_dir = BASE_DIR / "analysis_tables" / f"k{k}_geo_decay"
    img_dir.mkdir(parents=True, exist_ok=True); tab_dir.mkdir(parents=True, exist_ok=True)
    zones_g = gpd.read_file(ZONES_SHP).to_crs(epsg=4326)
    base = zones_g[["LocationID","zone","borough"]].copy(); ids = sorted(base.LocationID.astype(int).tolist())
    distance_decay = build_distance_decay(zones_g, ids)
    trips = pd.read_parquet(TRIPS_PARQUET, columns=["PULocationID","DOLocationID","tpep_pickup_datetime"])
    trips["hour"] = trips.tpep_pickup_datetime.dt.hour
    pluto = pd.read_csv(PLUTO_ZONE_CSV)
    keep = [c for c in ["LocationID","residential_area","business_area","office_area","retail_area","industrial_area","transportation_lotarea","unitsres","residential_dominance","business_dominance","business_residential_log_ratio","dominant_function"] if c in pluto.columns]
    pluto = pluto[keep]
    liquor = pd.read_csv(LIQUOR_ZONE_CSV)
    _, Wref, aref, _ = build_flow(trips, ids, distance_decay); refmask = aref >= MIN_ACTIVITY; ref = np.full(len(ids), -1, dtype=int); ref[refmask] = run_cluster(Wref[np.ix_(refmask, refmask)], k)
    zone_rows=[]; cluster_rows=[]; inter_rows=[]; summary=[]
    for hour in range(24):
        print(f"k={k} hour={hour:02d}")
        ht=trips[trips.hour==hour]; F,W,activity,nvalid = build_flow(ht, ids, distance_decay); mask=activity>=MIN_ACTIVITY
        labels=np.full(len(ids),-1,dtype=int)
        if mask.sum()>=k:
            labels[mask]=run_cluster(W[np.ix_(mask,mask)], k); labels=align(labels, ref, k)
        z=base.copy(); z["hour"]=hour; z["cluster"]=labels; z["pickup_count"]=F.sum(1); z["dropoff_count"]=F.sum(0); z["activity"]=activity; z["net_outflow"]=z.pickup_count-z.dropoff_count; z["net_outflow_ratio"]=np.where(activity>0,z.net_outflow/activity,np.nan)
        zone_rows.append(z)
        plot(zones_g.merge(z[["LocationID","cluster"]], on="LocationID", how="left"), hour, k, img_dir / f"taxi_flow_clusters_hour_{hour:02d}_k{k}.png")
        merged=z.merge(pluto,on="LocationID",how="left").merge(liquor,on=["LocationID","zone","borough"],how="left")
        fm=flow_metrics(F, labels)
        for c in sorted(x for x in np.unique(labels) if x>=0):
            part=merged[merged.cluster==c]
            row={"hour":hour,"cluster":int(c),"zone_count":len(part),"dominant_borough":part.borough.mode().iat[0] if len(part) else None,"pickup_count":part.pickup_count.sum(),"dropoff_count":part.dropoff_count.sum(),"activity":part.activity.sum(),"liquor_license_count":part.get("liquor_license_count",pd.Series(dtype=float)).sum(),"nightlife_license_count":part.get("nightlife_license_count",pd.Series(dtype=float)).sum(),"residential_area":part.get("residential_area",pd.Series(dtype=float)).sum(),"business_area":part.get("business_area",pd.Series(dtype=float)).sum(),"office_area":part.get("office_area",pd.Series(dtype=float)).sum(),"retail_area":part.get("retail_area",pd.Series(dtype=float)).sum(),"unitsres":part.get("unitsres",pd.Series(dtype=float)).sum(),"dominant_pluto_function":part.dominant_function.mode().iat[0] if "dominant_function" in part and part.dominant_function.notna().any() else None}
            row.update(fm[fm.cluster==c].iloc[0].to_dict()); cluster_rows.append(row)
        for a in sorted(x for x in np.unique(labels) if x>=0):
            for b in sorted(x for x in np.unique(labels) if x>=0): inter_rows.append({"hour":hour,"from_cluster":int(a),"to_cluster":int(b),"trips":F[np.ix_(labels==a,labels==b)].sum()})
        summary.append({"hour":hour,"k":k,"trips":len(ht),"valid_interzone_trips":nvalid,"active_zones":int(mask.sum())})
    pd.concat(zone_rows).to_csv(tab_dir/f"zone_hour_features_k{k}.csv",index=False)
    pd.DataFrame(cluster_rows).to_csv(tab_dir/f"cluster_hour_profiles_k{k}.csv",index=False)
    pd.DataFrame(inter_rows).to_csv(tab_dir/f"intercluster_flows_hourly_k{k}.csv",index=False)
    pd.DataFrame(summary).to_csv(tab_dir/f"hourly_k{k}_geo_decay_summary.csv",index=False)

if __name__ == "__main__":
    ks = [int(x) for x in sys.argv[1:]] or [8]
    for k in ks: process_k(k)
