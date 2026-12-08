"""PLUTO land use aggregated to taxi zones (business and residential shares).

Each tax lot is assigned to the taxi zone that contains its coordinates, and lot
attributes are summed per zone. The business share is commercial floor area (PLUTO
comarea, which already includes office, retail, garage, storage, factory, and other
commercial area) divided by lot area; the residential share is defined analogously.
Both are capped at one.
"""

import geopandas as gpd
import numpy as np
import pandas as pd

from common import pipeline as p

PLUTO_CSV = p.DATA_DIR / "nyc_pluto_26v1_csv" / "pluto_26v1.csv"
CACHE_CSV = p.RESULTS_DIR / "pluto_landuse_by_taxi_zone.csv"


def zone_landuse() -> gpd.GeoDataFrame:
    """Per-zone land-use aggregates joined to the (undissolved) taxi-zone polygons."""
    zones = gpd.read_file(p.ZONES_SHP).to_crs(epsg=4326)
    cols = [
        "landuse", "lotarea", "bldgarea", "comarea", "resarea", "officearea",
        "retailarea", "garagearea", "strgearea", "factryarea", "otherarea",
        "unitsres", "unitstotal", "latitude", "longitude",
    ]
    pluto = pd.read_csv(PLUTO_CSV, usecols=cols, low_memory=False)
    pluto = pluto.dropna(subset=["latitude", "longitude"])
    pluto = pluto[(pluto["latitude"] != 0) & (pluto["longitude"] != 0)].copy()
    pluto["landuse"] = pd.to_numeric(pluto["landuse"], errors="coerce")
    for c in cols:
        if c not in {"latitude", "longitude"}:
            pluto[c] = pd.to_numeric(pluto[c], errors="coerce").fillna(0)

    pluto_gdf = gpd.GeoDataFrame(
        pluto,
        geometry=gpd.points_from_xy(pluto["longitude"], pluto["latitude"]),
        crs="EPSG:4326",
    )
    joined = gpd.sjoin(
        pluto_gdf,
        zones[["LocationID", "zone", "borough", "geometry"]],
        how="inner",
        predicate="within",
    )

    joined["residential_area"] = joined["resarea"]
    # comarea already includes office/retail/garage/storage/factory/other commercial area;
    # adding officearea and retailarea again would double-count commercial intensity.
    joined["business_area"] = joined["comarea"]
    joined["office_area"] = joined["officearea"]
    joined["retail_area"] = joined["retailarea"]
    joined["industrial_area"] = joined["factryarea"] + joined["strgearea"]
    joined["transportation_lotarea"] = np.where(joined["landuse"] == 7, joined["lotarea"], 0)
    joined["public_facility_lotarea"] = np.where(joined["landuse"] == 8, joined["lotarea"], 0)
    joined["open_space_lotarea"] = np.where(joined["landuse"] == 9, joined["lotarea"], 0)
    joined["parking_lotarea"] = np.where(joined["landuse"] == 10, joined["lotarea"], 0)

    agg_cols = [
        "lotarea", "bldgarea", "residential_area", "business_area", "office_area",
        "retail_area", "industrial_area", "transportation_lotarea",
        "public_facility_lotarea", "open_space_lotarea", "parking_lotarea",
        "unitsres", "unitstotal",
    ]
    agg = joined.groupby("LocationID")[agg_cols].sum().reset_index()
    agg["parcel_count"] = joined.groupby("LocationID").size().reindex(agg["LocationID"]).to_numpy()

    for col in [
        "residential_area", "business_area", "office_area", "retail_area", "industrial_area",
        "transportation_lotarea", "public_facility_lotarea", "open_space_lotarea", "parking_lotarea",
    ]:
        agg[f"{col}_share"] = agg[col] / agg["lotarea"].replace(0, np.nan)
        agg[f"{col}_share"] = agg[f"{col}_share"].fillna(0).clip(0, 1)

    built_total = (agg["residential_area"] + agg["business_area"]).replace(0, np.nan)
    agg["residential_dominance"] = agg["residential_area"] / built_total
    agg["business_dominance"] = agg["business_area"] / built_total
    agg["business_residential_log_ratio"] = np.where(
        built_total.notna(),
        np.log10((agg["business_area"] + 1) / (agg["residential_area"] + 1)),
        np.nan,
    )

    function_cols = {
        "Residential": "residential_area",
        "Business/commercial": "business_area",
        "Industrial": "industrial_area",
        "Transportation/utility": "transportation_lotarea",
        "Public facilities": "public_facility_lotarea",
        "Open space": "open_space_lotarea",
        "Parking": "parking_lotarea",
    }
    function_values = agg[list(function_cols.values())].fillna(0)
    dominant_idx = function_values.to_numpy().argmax(axis=1)
    labels = list(function_cols.keys())
    agg["dominant_function"] = [labels[i] for i in dominant_idx]
    agg.loc[function_values.sum(axis=1) == 0, "dominant_function"] = "Unknown"

    zone_landuse = zones.merge(agg, on="LocationID", how="left")
    p.RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    zone_landuse.drop(columns="geometry").to_csv(CACHE_CSV, index=False)
    return zone_landuse


def landuse_table() -> pd.DataFrame:
    """Per-zone land-use aggregates as a table (computed once, then read from the cache)."""
    if not CACHE_CSV.exists():
        zone_landuse()
    return pd.read_csv(CACHE_CSV)
