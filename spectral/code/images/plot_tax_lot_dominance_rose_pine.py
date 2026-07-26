"""Plot dominant PLUTO tax-lot function by NYC taxi zone.

The map uses PLUTO-derived area proxies already aggregated to taxi zones in
pluto_landuse_analysis/pluto_landuse_by_taxi_zone.csv. No weights are applied:
the dominant class is simply the function with the largest PLUTO area proxy in
each taxi zone.
"""

from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"
PLUTO_BY_ZONE = BASE_DIR / "pluto_landuse_analysis" / "pluto_landuse_by_taxi_zone.csv"
OUTPUT_DIR = BASE_DIR / "pluto_landuse_analysis"
OUTPUT_IMAGE = OUTPUT_DIR / "tax_lot_dominance_rose_pine.png"
OUTPUT_CSV = OUTPUT_DIR / "tax_lot_dominance_by_taxi_zone.csv"

# Rose Pine-inspired palette, matching the rest of the paper figures.
FUNCTION_COLORS = {
    "Business/commercial": "#eb6f92",      # love / rose
    "Residential": "#9ccfd8",              # foam
    "Industrial": "#6e6a86",               # muted
    "Transportation/utility": "#f6c177",   # gold
    "Public facilities": "#c4a7e7",        # iris
    "Open space/recreation": "#31748f",    # pine
    "Parking": "#ebbcba",                  # rose
    "Unknown / no PLUTO area": "#dddddd",  # uncolored gray
}

AREA_COLUMNS = {
    "Business/commercial": "business_area",
    "Residential": "residential_area",
    "Industrial": "industrial_area",
    "Transportation/utility": "transportation_lotarea",
    "Public facilities": "public_facility_lotarea",
    "Open space/recreation": "open_space_lotarea",
    "Parking": "parking_lotarea",
}


def add_dominance(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    area_cols = list(AREA_COLUMNS.values())
    for col in area_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    areas = df[area_cols]
    labels_by_area_col = {col: label for label, col in AREA_COLUMNS.items()}
    df["total_function_area"] = areas.sum(axis=1)
    df["dominant_tax_lot_function"] = areas.idxmax(axis=1).map(labels_by_area_col)
    df.loc[df["total_function_area"] <= 0, "dominant_tax_lot_function"] = "Unknown / no PLUTO area"
    df["dominance_share"] = areas.max(axis=1) / df["total_function_area"].replace(0, pd.NA)
    return df


def plot_map(zones: gpd.GeoDataFrame) -> None:
    fig, ax = plt.subplots(figsize=(12, 12))

    present_labels = []
    for label, color in FUNCTION_COLORS.items():
        subset = zones[zones["dominant_tax_lot_function"] == label]
        if subset.empty:
            continue
        subset.plot(ax=ax, color=color, edgecolor="#444444", linewidth=0.25)
        present_labels.append(label)

    handles = [
        Patch(facecolor=FUNCTION_COLORS[label], edgecolor="#444444", label=label)
        for label in present_labels
    ]
    legend = ax.legend(
        handles=handles,
        title="Dominant\nPLUTO function",
        loc="lower left",
        frameon=True,
        fontsize=14,
        title_fontsize=16,
    )
    legend.get_frame().set_facecolor("white")
    legend.get_frame().set_alpha(0.92)

    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(OUTPUT_IMAGE, dpi=300, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading taxi-zone geometries...")
    zones = gpd.read_file(ZONES_SHP).to_crs(epsg=4326)

    print("Loading PLUTO land-use aggregation...")
    pluto = pd.read_csv(PLUTO_BY_ZONE)
    pluto["LocationID"] = pluto["LocationID"].astype(int)
    pluto = add_dominance(pluto)

    export_cols = [
        "LocationID", "zone", "borough", "dominant_tax_lot_function",
        "total_function_area", "dominance_share",
    ] + list(AREA_COLUMNS.values())
    pluto[export_cols].to_csv(OUTPUT_CSV, index=False)

    zones = zones.merge(
        pluto[["LocationID", "dominant_tax_lot_function", "total_function_area", "dominance_share"]],
        on="LocationID",
        how="left",
    )
    zones["dominant_tax_lot_function"] = zones["dominant_tax_lot_function"].fillna("Unknown / no PLUTO area")

    print("Dominance counts:")
    print(zones["dominant_tax_lot_function"].value_counts().to_string())

    plot_map(zones)
    print(f"Saved image: {OUTPUT_IMAGE}")
    print(f"Saved table: {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
