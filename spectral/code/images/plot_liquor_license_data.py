from pathlib import Path
import shutil

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from shapely import wkt


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
LICENSES_CSV = DATA_DIR / "Current_Liquor_Authority_Active_Licenses_20260721.csv"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"
OUTPUT_DIR = BASE_DIR / "liquor_license_analysis"

NYC_COUNTIES = {"New York", "Kings", "Queens", "Bronx", "Richmond"}
NIGHTLIFE_KEYWORDS = [
    "bar",
    "club",
    "cabaret",
    "theatre",
    "theater",
    "restaurant",
    "hotel",
    "food & beverage",
    "catering",
]


def read_licenses() -> gpd.GeoDataFrame:
    cols = [
        "License Permit ID",
        "Premises County",
        "Description",
        "LegalName",
        "DBA",
        "City",
        "Georeference",
    ]
    df = pd.read_csv(LICENSES_CSV, usecols=cols, dtype=str, low_memory=False)
    df = df[df["Premises County"].isin(NYC_COUNTIES)].copy()
    df = df[df["Georeference"].notna()].copy()
    df["geometry"] = df["Georeference"].apply(wkt.loads)
    gdf = gpd.GeoDataFrame(df, geometry="geometry", crs="EPSG:4326")

    desc = gdf["Description"].fillna("").str.lower()
    gdf["is_nightlife_proxy"] = desc.apply(
        lambda x: any(keyword in x for keyword in NIGHTLIFE_KEYWORDS)
    )
    return gdf


def plot_zone_heatmap(zones, column, _title, legend_label, output):
    zones = zones.copy()
    zones[column] = zones[column].fillna(0)

    fig, ax = plt.subplots(figsize=(12, 12))
    zones.plot(
        ax=ax,
        column=column,
        cmap="magma",
        linewidth=0.25,
        edgecolor="#444444",
        legend=True,
        legend_kwds={"label": legend_label, "shrink": 0.65},
    )
    # No title: paper figures should carry titles in their captions.
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_points(gdf, title, output):
    zones = gpd.read_file(ZONES_SHP).to_crs(epsg=4326)
    fig, ax = plt.subplots(figsize=(12, 12))
    zones.plot(ax=ax, color="#f2f0e7", edgecolor="#444444", linewidth=0.25)
    gdf.plot(ax=ax, markersize=0.6, color="#eb6f92", alpha=0.35)
    ax.set_title(title, fontsize=14)
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Reading liquor licenses...")
    licenses = read_licenses()
    zones = gpd.read_file(ZONES_SHP).to_crs(epsg=4326)

    print(f"NYC geocoded licenses: {len(licenses):,}")
    print(f"Nightlife proxy licenses: {licenses['is_nightlife_proxy'].sum():,}")

    joined = gpd.sjoin(
        licenses,
        zones[["LocationID", "zone", "borough", "geometry"]],
        how="inner",
        predicate="within",
    )

    counts = joined.groupby("LocationID").size().rename("liquor_license_count")
    nightlife_counts = (
        joined[joined["is_nightlife_proxy"]]
        .groupby("LocationID")
        .size()
        .rename("nightlife_license_count")
    )

    zone_counts = zones.merge(counts, on="LocationID", how="left")
    zone_counts = zone_counts.merge(nightlife_counts, on="LocationID", how="left")
    zone_counts["liquor_license_count"] = zone_counts["liquor_license_count"].fillna(0).astype(int)
    zone_counts["nightlife_license_count"] = zone_counts["nightlife_license_count"].fillna(0).astype(int)

    zone_counts[[
        "LocationID",
        "zone",
        "borough",
        "liquor_license_count",
        "nightlife_license_count",
    ]].sort_values("liquor_license_count", ascending=False).to_csv(
        OUTPUT_DIR / "liquor_license_counts_by_taxi_zone.csv", index=False
    )

    licenses["Description"].value_counts().head(50).to_csv(
        OUTPUT_DIR / "top_license_descriptions.csv"
    )

    plot_points(
        licenses,
        "Active liquor licenses in NYC",
        OUTPUT_DIR / "liquor_license_points_nyc.png",
    )
    plot_points(
        licenses[licenses["is_nightlife_proxy"]],
        "Nightlife-proxy liquor licenses in NYC",
        OUTPUT_DIR / "nightlife_license_points_nyc.png",
    )
    plot_zone_heatmap(
        zone_counts,
        "liquor_license_count",
        "Active liquor licenses by taxi zone",
        "Active liquor licenses",
        OUTPUT_DIR / "liquor_license_heatmap_by_taxi_zone.png",
    )
    plot_zone_heatmap(
        zone_counts,
        "nightlife_license_count",
        "Nightlife-proxy liquor licenses by taxi zone",
        "Nightlife-proxy liquor licenses",
        OUTPUT_DIR / "nightlife_license_heatmap_by_taxi_zone.png",
    )

    # Keep a root-level copy for the paper, whose figures are included relative
    # to naucni/spectral/sn-article.tex.
    shutil.copyfile(
        OUTPUT_DIR / "liquor_license_heatmap_by_taxi_zone.png",
        BASE_DIR / "liquor_license_heatmap_by_taxi_zone.png",
    )
    shutil.copyfile(
        OUTPUT_DIR / "nightlife_license_heatmap_by_taxi_zone.png",
        BASE_DIR / "nightlife_license_heatmap_by_taxi_zone.png",
    )

    print("Top zones by nightlife-proxy license count:")
    top = zone_counts.sort_values("nightlife_license_count", ascending=False).head(15)
    for _, row in top.iterrows():
        print(
            f"  {int(row['LocationID']):3d} | {row['zone']} | {row['borough']} | "
            f"nightlife={int(row['nightlife_license_count'])} | all={int(row['liquor_license_count'])}"
        )
    print(f"Saved outputs to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
