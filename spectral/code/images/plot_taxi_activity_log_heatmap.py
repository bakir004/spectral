from pathlib import Path
import shutil

import geopandas as gpd
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import pandas as pd

from map_style import COLORBAR_KWDS, style_colorbar


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
TRIPS_PARQUET = DATA_DIR / "yellow_tripdata_2025-01.parquet"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"
OUTPUT_DIR = BASE_DIR / "code" / "results" / "taxi_activity_analysis"
OUTPUT = OUTPUT_DIR / "taxi_pickup_dropoff_activity_log_heatmap.png"
OVERLEAF_OUTPUT = BASE_DIR / "overleaf" / "images" / OUTPUT.name

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    OVERLEAF_OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    print("Loading taxi zones...")
    zones = gpd.read_file(ZONES_SHP).to_crs(epsg=4326)

    print("Loading taxi trips...")
    trips = pd.read_parquet(TRIPS_PARQUET, columns=["PULocationID", "DOLocationID"])

    pickups = trips["PULocationID"].value_counts()
    dropoffs = trips["DOLocationID"].value_counts()
    activity = pickups.add(dropoffs, fill_value=0).rename("pickup_dropoff_activity")

    zones = zones.merge(
        activity.astype(int),
        left_on="LocationID",
        right_index=True,
        how="left",
    )
    zones["pickup_dropoff_activity"] = zones["pickup_dropoff_activity"].fillna(0).astype(int)

    positive = zones.loc[zones["pickup_dropoff_activity"] > 0, "pickup_dropoff_activity"]
    if positive.empty:
        raise ValueError("No pickup/dropoff activity found to plot")

    fig, ax = plt.subplots(figsize=(12, 12), facecolor="white")
    zones.plot(ax=ax, color="#f2f0e7", edgecolor="#4a3f55", linewidth=0.20)
    zones[zones["pickup_dropoff_activity"] > 0].plot(
        ax=ax,
        column="pickup_dropoff_activity",
        norm=mcolors.LogNorm(vmin=positive.min(), vmax=positive.max()),
        linewidth=0.20,
        edgecolor="#4a3f55",
        legend=True,
        legend_kwds=COLORBAR_KWDS,
    )
    style_colorbar(fig, "Pickups + dropoffs (log scale)")

    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(OUTPUT, dpi=300, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)

    shutil.copyfile(OUTPUT, OVERLEAF_OUTPUT)
    print(f"Saved: {OUTPUT}")
    print(f"Saved: {OVERLEAF_OUTPUT}")


if __name__ == "__main__":
    main()
