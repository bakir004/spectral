"""Plot NYC taxi zones whose PLUTO business share exceeds a threshold.

Business share is computed as:

    business_area / (residential + business + industrial + transportation
                     + public facilities + open space + parking)

Zones below the threshold are shown in light gray; zones above the threshold are
colored by their business-share value.
"""

from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"
PLUTO_BY_ZONE = BASE_DIR / "pluto_landuse_analysis" / "pluto_landuse_by_taxi_zone.csv"
OUTPUT = BASE_DIR / "pluto_landuse_analysis" / "business_share_above_035_heatmap.png"

THRESHOLD = 0.35

FUNCTIONAL_AREA_COLUMNS = [
    "residential_area",
    "business_area",
    "industrial_area",
    "transportation_lotarea",
    "public_facility_lotarea",
    "open_space_lotarea",
    "parking_lotarea",
]


def main() -> None:
    zones = gpd.read_file(ZONES_SHP).to_crs(epsg=4326)
    pluto = pd.read_csv(PLUTO_BY_ZONE)
    pluto["LocationID"] = pluto["LocationID"].astype(int)

    for col in FUNCTIONAL_AREA_COLUMNS:
        pluto[col] = pd.to_numeric(pluto[col], errors="coerce").fillna(0)

    total_functional = pluto[FUNCTIONAL_AREA_COLUMNS].sum(axis=1).replace(0, pd.NA)
    pluto["business_share_functional"] = pluto["business_area"] / total_functional

    gdf = zones.merge(
        pluto[["LocationID", "business_share_functional"]],
        on="LocationID",
        how="left",
    )
    gdf["business_share_above_threshold"] = gdf["business_share_functional"].where(
        gdf["business_share_functional"] >= THRESHOLD,
        np.nan,
    ).astype(float)

    fig, ax = plt.subplots(figsize=(12, 12))

    below = gdf[gdf["business_share_above_threshold"].isna()]
    above = gdf[gdf["business_share_above_threshold"].notna()]

    below.plot(ax=ax, color="#e0def4", edgecolor="#444444", linewidth=0.20, alpha=0.55)
    above.plot(
        ax=ax,
        column="business_share_above_threshold",
        cmap="magma",
        vmin=THRESHOLD,
        vmax=1.0,
        edgecolor="#444444",
        linewidth=0.25,
        legend=True,
        legend_kwds={
            "label": f"Business share, zones >= {THRESHOLD:.2f}",
            "shrink": 0.65,
        },
    )

    cax = fig.axes[-1] if len(fig.axes) > 1 else None
    if cax is not None:
        cax.tick_params(labelsize=13)
        cax.set_ylabel(f"Business share, zones >= {THRESHOLD:.2f}", fontsize=15)

    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(OUTPUT, dpi=300, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)

    print(f"Threshold: business_share_functional >= {THRESHOLD:.2f}")
    print(f"Zones above threshold: {len(above)}")
    print(f"Saved: {OUTPUT}")


if __name__ == "__main__":
    main()
