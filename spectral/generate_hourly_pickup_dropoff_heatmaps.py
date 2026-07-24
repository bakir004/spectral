from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
TRIPS_PARQUET = DATA_DIR / "yellow_tripdata_2025-01.parquet"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"
OUTPUT_DIR = BASE_DIR / "hourly_heatmaps"

FIGSIZE = (12, 12)
DPI = 300


def plot_hourly_heatmap(zones_base, counts, count_col, log_col, title, legend_label, output):
    zones = zones_base.merge(counts, on="LocationID", how="left")
    zones[count_col] = zones[count_col].fillna(0)
    zones[log_col] = np.log10(1 + zones[count_col])

    fig, ax = plt.subplots(figsize=FIGSIZE)
    zones.plot(
        ax=ax,
        column=log_col,
        cmap="YlOrRd",
        linewidth=0.25,
        edgecolor="#444444",
        legend=True,
        legend_kwds={"label": legend_label, "shrink": 0.65},
    )
    ax.set_title(title, fontsize=14)
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(output, dpi=DPI, bbox_inches="tight")
    plt.close(fig)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading taxi zones...")
    zones_base = gpd.read_file(ZONES_SHP).to_crs(epsg=4326)

    print("Loading taxi trips...")
    trips = pd.read_parquet(
        TRIPS_PARQUET,
        columns=["PULocationID", "DOLocationID", "tpep_pickup_datetime"],
    )
    trips["hour"] = trips["tpep_pickup_datetime"].dt.hour

    summary_rows = []

    for hour in range(24):
        print(f"Generating heatmaps for hour {hour:02d}:00--{hour + 1:02d}:00")
        hour_trips = trips[trips["hour"] == hour]

        pickup_counts = (
            hour_trips["PULocationID"]
            .value_counts()
            .rename_axis("LocationID")
            .reset_index(name="pickup_count")
        )
        dropoff_counts = (
            hour_trips["DOLocationID"]
            .value_counts()
            .rename_axis("LocationID")
            .reset_index(name="dropoff_count")
        )

        pickup_output = OUTPUT_DIR / f"pickup_heatmap_hour_{hour:02d}.png"
        dropoff_output = OUTPUT_DIR / f"dropoff_heatmap_hour_{hour:02d}.png"

        plot_hourly_heatmap(
            zones_base,
            pickup_counts,
            "pickup_count",
            "log_pickup_count",
            f"NYC taxi pickup heatmap, hour {hour:02d}:00--{hour + 1:02d}:00",
            "log10(1 + pickup rides)",
            pickup_output,
        )
        plot_hourly_heatmap(
            zones_base,
            dropoff_counts,
            "dropoff_count",
            "log_dropoff_count",
            f"NYC taxi dropoff heatmap, hour {hour:02d}:00--{hour + 1:02d}:00",
            "log10(1 + dropoff rides)",
            dropoff_output,
        )

        summary_rows.append(
            {
                "hour": hour,
                "trips": len(hour_trips),
                "pickup_zones": len(pickup_counts),
                "dropoff_zones": len(dropoff_counts),
                "max_pickups": int(pickup_counts["pickup_count"].max()) if len(pickup_counts) else 0,
                "max_dropoffs": int(dropoff_counts["dropoff_count"].max()) if len(dropoff_counts) else 0,
            }
        )

    summary = pd.DataFrame(summary_rows)
    summary_path = OUTPUT_DIR / "hourly_heatmap_summary.csv"
    summary.to_csv(summary_path, index=False)
    print(f"Saved summary: {summary_path}")


if __name__ == "__main__":
    main()
