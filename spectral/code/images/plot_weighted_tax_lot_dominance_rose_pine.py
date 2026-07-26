"""Plot weighted dominant PLUTO tax-lot function by NYC taxi zone.

The map uses PLUTO-derived area proxies already aggregated to taxi zones in
pluto_landuse_analysis/pluto_landuse_by_taxi_zone.csv.  Each function receives
an interpretable taxi-demand weight before selecting the dominant class:

- business/commercial: 3.5, because commercial/office/retail floor area is more
  taxi-trip-intensive per unit area than ordinary residential floor area;
- transportation/utility: 2.0, because airports, terminals, and infrastructure
  are also taxi-flow generators;
- industrial: 1.5, a moderate non-residential activity weight;
- residential, public facilities, parking: 1.0;
- open space/recreation: 0.5, because large open areas have lower taxi demand
  per unit lot area.

This is a transparent sensitivity-style dominance rule, not a universal land-use
classification standard.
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
OUTPUT_IMAGE = OUTPUT_DIR / "weighted_tax_lot_dominance_rose_pine.png"
OUTPUT_CSV = OUTPUT_DIR / "weighted_tax_lot_dominance_by_taxi_zone.csv"

# Rose Pine-inspired palette, matching the rest of the paper figures.
FUNCTION_COLORS = {
    "Business/commercial": "#eb6f92",      # love / rose: strongest taxi-demand land use
    "Residential": "#9ccfd8",              # foam
    "Industrial": "#6e6a86",               # muted
    "Transportation/utility": "#f6c177",   # gold
    "Public facilities": "#c4a7e7",        # iris
    "Open space/recreation": "#31748f",    # pine
    "Parking": "#ebbcba",                  # rose
    "Unknown / no PLUTO area": "#dddddd",  # uncolored gray
}

# Central weights for a taxi-flow interpretation of land-use dominance.
WEIGHTS = {
    "Business/commercial": 1.5,
    "Residential": 1.0,
    "Industrial": 1,
    "Transportation/utility": 1.0,
    "Public facilities": 1.0,
    "Open space/recreation": 1,
    "Parking": 1.0,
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


def add_weighted_dominance(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    score_cols = []
    for label, col in AREA_COLUMNS.items():
        score_col = f"weighted_score_{label.lower().replace('/', '_').replace(' ', '_')}"
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
        df[score_col] = WEIGHTS[label] * df[col]
        score_cols.append(score_col)

    scores = df[score_cols]
    labels_by_score_col = dict(zip(score_cols, AREA_COLUMNS.keys()))
    df["weighted_total_score"] = scores.sum(axis=1)
    df["weighted_dominant_function"] = scores.idxmax(axis=1).map(labels_by_score_col)
    df.loc[df["weighted_total_score"] <= 0, "weighted_dominant_function"] = "Unknown / no PLUTO area"
    df["weighted_dominance_share"] = scores.max(axis=1) / df["weighted_total_score"].replace(0, pd.NA)
    return df


def plot_map(zones: gpd.GeoDataFrame) -> None:
    fig, ax = plt.subplots(figsize=(12, 12))

    present_labels = []
    for label, color in FUNCTION_COLORS.items():
        subset = zones[zones["weighted_dominant_function"] == label]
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
        title="Weighted dominant\nPLUTO function",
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
    pluto = add_weighted_dominance(pluto)

    export_cols = [
        "LocationID", "zone", "borough", "weighted_dominant_function",
        "weighted_total_score", "weighted_dominance_share",
    ] + [f"weighted_score_{label.lower().replace('/', '_').replace(' ', '_')}" for label in AREA_COLUMNS]
    pluto[export_cols].to_csv(OUTPUT_CSV, index=False)

    zones = zones.merge(
        pluto[["LocationID", "weighted_dominant_function", "weighted_total_score", "weighted_dominance_share"]],
        on="LocationID",
        how="left",
    )
    zones["weighted_dominant_function"] = zones["weighted_dominant_function"].fillna("Unknown / no PLUTO area")

    print("Weighted dominance counts:")
    print(zones["weighted_dominant_function"].value_counts().to_string())

    plot_map(zones)
    print(f"Saved image: {OUTPUT_IMAGE}")
    print(f"Saved table: {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
