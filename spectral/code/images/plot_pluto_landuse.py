from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np
import pandas as pd

from map_style import COLORBAR_KWDS, style_colorbar


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
PLUTO_CSV = DATA_DIR / "nyc_pluto_26v1_csv" / "pluto_26v1.csv"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"
OUTPUT_DIR = BASE_DIR / "code" / "results" / "pluto_landuse_analysis"

# PLUTO landuse codes, simplified.
LANDUSE_LABELS = {
    1: "one_two_family",
    2: "multifamily_walkup",
    3: "multifamily_elevator",
    4: "mixed_residential_commercial",
    5: "commercial_office",
    6: "industrial_manufacturing",
    7: "transportation_utility",
    8: "public_facilities",
    9: "open_space_recreation",
    10: "parking",
    11: "vacant_land",
}


def plot_heatmap(zones, column, title, legend_label, output, cmap="viridis"):
    zones = zones.copy()
    zones[column] = zones[column].fillna(0)
    zones[f"log_{column}"] = np.log10(1 + zones[column])

    fig, ax = plt.subplots(figsize=(12, 12))
    zones.plot(
        ax=ax,
        column=f"log_{column}",
        cmap=cmap,
        linewidth=0.25,
        edgecolor="#444444",
        legend=True,
        legend_kwds={"label": legend_label, "shrink": 0.65},
    )
    ax.set_title(title, fontsize=14)
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_share(zones, column, title, legend_label, output, cmap="viridis"):
    zones = zones.copy()
    fig, ax = plt.subplots(figsize=(12, 12))
    zones.plot(
        ax=ax,
        column=column,
        cmap=cmap,
        vmin=0,
        vmax=1,
        linewidth=0.25,
        edgecolor="#444444",
        missing_kwds={"color": "#dddddd", "edgecolor": "#777777", "label": "No relevant built area"},
        legend=True,
        legend_kwds=COLORBAR_KWDS,
    )
    style_colorbar(fig, legend_label)
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_ratio(zones, column, title, legend_label, output):
    zones = zones.copy()
    zones[column] = zones[column].replace([np.inf, -np.inf], np.nan)
    vmax = float(np.nanpercentile(np.abs(zones[column].dropna()), 95))
    vmax = max(vmax, 0.1)
    fig, ax = plt.subplots(figsize=(12, 12))
    zones.plot(
        ax=ax,
        column=column,
        cmap="RdBu_r",
        vmin=-vmax,
        vmax=vmax,
        linewidth=0.25,
        edgecolor="#444444",
        missing_kwds={"color": "#dddddd", "edgecolor": "#777777", "label": "No relevant built area"},
        legend=True,
        legend_kwds={"label": legend_label, "shrink": 0.65},
    )
    ax.set_title(title, fontsize=14)
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_dominant_function(zones, output):
    colors = {
        "Residential": "#9ccfd8",
        "Business/commercial": "#f6c177",
        "Industrial": "#6e6a86",
        "Transportation/utility": "#eb6f92",
        "Public facilities": "#c4a7e7",
        "Open space": "#31748f",
        "Parking": "#ebbcba",
        "Unknown": "#dddddd",
    }
    fig, ax = plt.subplots(figsize=(12, 12))
    present_labels = []
    for label, color in colors.items():
        subset = zones[zones["dominant_function"].fillna("Unknown") == label]
        if len(subset) > 0:
            subset.plot(ax=ax, color=color, edgecolor="#444444", linewidth=0.25)
            present_labels.append(label)
    ax.set_title("Dominant PLUTO function by taxi zone", fontsize=14)
    handles = [Patch(facecolor=colors[label], edgecolor="#444444", label=label) for label in present_labels]
    ax.legend(handles=handles, title="Dominant function", loc="lower left", fontsize=8)
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading taxi zones...")
    zones = gpd.read_file(ZONES_SHP).to_crs(epsg=4326)

    output_csv = OUTPUT_DIR / "pluto_landuse_by_taxi_zone.csv"
    if not PLUTO_CSV.exists() and output_csv.exists():
        # Redraw the paper's business-share map from the saved per-zone aggregates.
        print(f"{PLUTO_CSV} not found; plotting the business share from {output_csv}")
        saved = pd.read_csv(output_csv, usecols=["LocationID", "business_area_share"])
        zone_landuse = zones.merge(saved, on="LocationID", how="left")
        plot_share(zone_landuse, "business_area_share", "", "Business share", OUTPUT_DIR / "business_share_heatmap.png", "magma")
        return

    cols = [
        "landuse", "lotarea", "bldgarea", "comarea", "resarea", "officearea",
        "retailarea", "garagearea", "strgearea", "factryarea", "otherarea",
        "unitsres", "unitstotal", "latitude", "longitude",
    ]
    print("Loading PLUTO CSV...")
    pluto = pd.read_csv(PLUTO_CSV, usecols=cols, low_memory=False)
    pluto = pluto.dropna(subset=["latitude", "longitude"])
    pluto = pluto[(pluto["latitude"] != 0) & (pluto["longitude"] != 0)].copy()
    pluto["landuse"] = pd.to_numeric(pluto["landuse"], errors="coerce")

    for c in cols:
        if c not in {"latitude", "longitude"}:
            pluto[c] = pd.to_numeric(pluto[c], errors="coerce").fillna(0)

    print(f"PLUTO parcels with coordinates: {len(pluto):,}")
    pluto_gdf = gpd.GeoDataFrame(
        pluto,
        geometry=gpd.points_from_xy(pluto["longitude"], pluto["latitude"]),
        crs="EPSG:4326",
    )

    print("Spatial join: PLUTO parcel points -> taxi zones...")
    joined = gpd.sjoin(
        pluto_gdf,
        zones[["LocationID", "zone", "borough", "geometry"]],
        how="inner",
        predicate="within",
    )

    # Function-oriented area proxies.
    joined["residential_area"] = joined["resarea"]
    # PLUTO comarea already includes office/retail/garage/storage/factory/other commercial area.
    # Do not add officearea and retailarea again, otherwise commercial intensity is double-counted.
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
    zone_landuse.drop(columns="geometry").to_csv(output_csv, index=False)

    # Absolute intensity maps.
    plot_heatmap(zone_landuse, "residential_area", "PLUTO residential building area by taxi zone", "log10(1 + residential area)", OUTPUT_DIR / "residential_area_heatmap.png", "YlGn")
    plot_heatmap(zone_landuse, "business_area", "PLUTO business/commercial area by taxi zone", "log10(1 + commercial + office + retail area)", OUTPUT_DIR / "business_area_heatmap.png", "magma")
    plot_heatmap(zone_landuse, "office_area", "PLUTO office area by taxi zone", "log10(1 + office area)", OUTPUT_DIR / "office_area_heatmap.png", "magma")
    plot_heatmap(zone_landuse, "retail_area", "PLUTO retail area by taxi zone", "log10(1 + retail area)", OUTPUT_DIR / "retail_area_heatmap.png", "YlOrRd")
    plot_heatmap(zone_landuse, "industrial_area", "PLUTO industrial/storage/factory area by taxi zone", "log10(1 + industrial area)", OUTPUT_DIR / "industrial_area_heatmap.png", "cividis")
    plot_heatmap(zone_landuse, "transportation_lotarea", "PLUTO transportation/utility lot area by taxi zone", "log10(1 + transportation/utility lot area)", OUTPUT_DIR / "transportation_area_heatmap.png", "OrRd")
    plot_heatmap(zone_landuse, "unitsres", "PLUTO residential units by taxi zone", "log10(1 + residential units)", OUTPUT_DIR / "residential_units_heatmap.png", "YlGn")

    # Share maps.
    plot_share(zone_landuse, "residential_area_share", "Residential area share by taxi zone", "residential area / lot area", OUTPUT_DIR / "residential_share_heatmap.png", "YlGn")
    plot_share(zone_landuse, "business_area_share", "Business/commercial area share by taxi zone", "Business share", OUTPUT_DIR / "business_share_heatmap.png", "magma")
    plot_share(zone_landuse, "transportation_lotarea_share", "Transportation/utility land-use share by taxi zone", "transportation lot area / lot area", OUTPUT_DIR / "transportation_share_heatmap.png", "OrRd")

    # More interpretable comparison maps: dominance/ratios instead of raw log intensity.
    plot_share(zone_landuse, "residential_dominance", "Residential dominance vs business area", "residential / (residential + business)", OUTPUT_DIR / "residential_dominance_heatmap.png", "YlGn")
    plot_share(zone_landuse, "business_dominance", "Business dominance vs residential area", "business / (residential + business)", OUTPUT_DIR / "business_dominance_heatmap.png", "magma")
    plot_ratio(zone_landuse, "business_residential_log_ratio", "Business-to-residential log ratio by taxi zone", "log10((business area + 1)/(residential area + 1))", OUTPUT_DIR / "business_residential_log_ratio_heatmap.png")
    plot_dominant_function(zone_landuse, OUTPUT_DIR / "dominant_function_by_taxi_zone.png")

    print("Top zones by residential area:")
    for _, row in zone_landuse.sort_values("residential_area", ascending=False).head(10).iterrows():
        print(f"  {int(row['LocationID']):3d} | {row['zone']} | {row['borough']} | residential_area={row['residential_area']:,.0f}")

    print("\nTop zones by business area:")
    for _, row in zone_landuse.sort_values("business_area", ascending=False).head(10).iterrows():
        print(f"  {int(row['LocationID']):3d} | {row['zone']} | {row['borough']} | business_area={row['business_area']:,.0f}")

    print(f"\nSaved outputs to: {OUTPUT_DIR}")
    print(f"Saved CSV: {output_csv}")


if __name__ == "__main__":
    main()
