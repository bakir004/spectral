from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
TRIPS_PARQUET = DATA_DIR / "yellow_tripdata_2025-01.parquet"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"
OUTPUT_DIR = BASE_DIR / "time_window_heatmaps"

FIGSIZE = (12, 12)
DPI = 300
TIME_WINDOWS = [
    ("morning_commute", "Morning commute", [6, 7, 8, 9]),
    ("midday", "Midday / daytime", [10, 11, 12, 13, 14, 15]),
    ("evening_commute", "Evening commute", [16, 17, 18, 19]),
    ("nightlife", "Nightlife", [20, 21, 22, 23, 0, 1, 2, 3]),
    ("late_night", "Late night", [0, 1, 2, 3, 4]),
]


def hour_label(hours: list[int]) -> str:
    return ", ".join(f"{h:02d}:00" for h in hours)


def plot_heatmap(zones_base, counts, count_col, log_col, title, legend_label, output):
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
    for slug, label, hours in TIME_WINDOWS:
        print(f"Generating heatmaps for {label}: hours {hours}")
        window_trips = trips[trips["hour"].isin(hours)]

        pickup_counts = (
            window_trips["PULocationID"]
            .value_counts()
            .rename_axis("LocationID")
            .reset_index(name="pickup_count")
        )
        dropoff_counts = (
            window_trips["DOLocationID"]
            .value_counts()
            .rename_axis("LocationID")
            .reset_index(name="dropoff_count")
        )

        pickup_output = OUTPUT_DIR / f"pickup_heatmap_{slug}.png"
        dropoff_output = OUTPUT_DIR / f"dropoff_heatmap_{slug}.png"

        plot_heatmap(
            zones_base,
            pickup_counts,
            "pickup_count",
            "log_pickup_count",
            f"NYC taxi pickup heatmap, {label} ({hour_label(hours)})",
            "log10(1 + pickup rides)",
            pickup_output,
        )
        plot_heatmap(
            zones_base,
            dropoff_counts,
            "dropoff_count",
            "log_dropoff_count",
            f"NYC taxi dropoff heatmap, {label} ({hour_label(hours)})",
            "log10(1 + dropoff rides)",
            dropoff_output,
        )

        summary_rows.append(
            {
                "window": slug,
                "label": label,
                "hours": hours,
                "trips": len(window_trips),
                "pickup_zones": len(pickup_counts),
                "dropoff_zones": len(dropoff_counts),
                "max_pickups": int(pickup_counts["pickup_count"].max()) if len(pickup_counts) else 0,
                "max_dropoffs": int(dropoff_counts["dropoff_count"].max()) if len(dropoff_counts) else 0,
            }
        )

    summary = pd.DataFrame(summary_rows)
    summary_path = OUTPUT_DIR / "time_window_heatmap_summary.csv"
    summary.to_csv(summary_path, index=False)
    print(f"Saved summary: {summary_path}")


if __name__ == "__main__":
    main()
