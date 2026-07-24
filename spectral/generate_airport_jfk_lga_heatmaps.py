from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
TRIPS_PARQUET = DATA_DIR / "yellow_tripdata_2025-01.parquet"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"
OUTPUT_DIR = BASE_DIR / "airport_jfk_lga_heatmaps"

FIGSIZE = (12, 12)
DPI = 300
AIRPORTS = {
    "jfk": {"name": "JFK Airport", "ids": [132]},
    "laguardia": {"name": "LaGuardia Airport", "ids": [138]},
    "jfk_laguardia": {"name": "JFK + LaGuardia", "ids": [132, 138]},
}
TIME_WINDOWS = [
    ("all_day", "All day", list(range(24))),
    ("morning_commute", "Morning commute", [6, 7, 8, 9]),
    ("midday", "Midday / daytime", [10, 11, 12, 13, 14, 15]),
    ("evening_commute", "Evening commute", [16, 17, 18, 19]),
    ("nightlife", "Nightlife", [20, 21, 22, 23, 0, 1, 2, 3]),
    ("late_night", "Late night", [0, 1, 2, 3, 4]),
]


def plot_heatmap(zones_base, counts, count_col, title, output):
    zones = zones_base.merge(counts, on="LocationID", how="left")
    zones[count_col] = zones[count_col].fillna(0)
    zones[f"log_{count_col}"] = np.log10(1 + zones[count_col])

    fig, ax = plt.subplots(figsize=FIGSIZE)
    zones.plot(
        ax=ax,
        column=f"log_{count_col}",
        cmap="YlOrRd",
        linewidth=0.25,
        edgecolor="#444444",
        legend=True,
        legend_kwds={"label": f"log10(1 + {count_col.replace('_', ' ')})", "shrink": 0.65},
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

    for airport_slug, airport_info in AIRPORTS.items():
        airport_ids = airport_info["ids"]
        airport_name = airport_info["name"]

        for window_slug, window_label, hours in TIME_WINDOWS:
            print(f"Generating {airport_name} heatmaps for {window_label}")
            window_trips = trips[trips["hour"].isin(hours)].copy()
            airport_trips = window_trips[
                window_trips["PULocationID"].isin(airport_ids)
                | window_trips["DOLocationID"].isin(airport_ids)
            ].copy()

            # Destination zones for trips starting at JFK/LGA.
            from_airport = airport_trips[airport_trips["PULocationID"].isin(airport_ids)]
            airport_to_zone_counts = (
                from_airport["DOLocationID"]
                .value_counts()
                .rename_axis("LocationID")
                .reset_index(name="airport_to_zone_count")
            )

            # Origin zones for trips ending at JFK/LGA.
            to_airport = airport_trips[airport_trips["DOLocationID"].isin(airport_ids)]
            zone_to_airport_counts = (
                to_airport["PULocationID"]
                .value_counts()
                .rename_axis("LocationID")
                .reset_index(name="zone_to_airport_count")
            )

            airport_to_zone_output = OUTPUT_DIR / f"{airport_slug}_to_zone_heatmap_{window_slug}.png"
            zone_to_airport_output = OUTPUT_DIR / f"zone_to_{airport_slug}_heatmap_{window_slug}.png"

            plot_heatmap(
                zones_base,
                airport_to_zone_counts,
                "airport_to_zone_count",
                f"{airport_name} to taxi zones, {window_label}",
                airport_to_zone_output,
            )
            plot_heatmap(
                zones_base,
                zone_to_airport_counts,
                "zone_to_airport_count",
                f"Taxi zones to {airport_name}, {window_label}",
                zone_to_airport_output,
            )

            summary_rows.append(
                {
                    "airport_group": airport_slug,
                    "airport_name": airport_name,
                    "airport_ids": airport_ids,
                    "window": window_slug,
                    "label": window_label,
                    "hours": hours,
                    "airport_related_trips": len(airport_trips),
                    "from_airport_trips": len(from_airport),
                    "to_airport_trips": len(to_airport),
                    "from_airport_zones": len(airport_to_zone_counts),
                    "to_airport_zones": len(zone_to_airport_counts),
                    "max_airport_to_zone": int(airport_to_zone_counts["airport_to_zone_count"].max()) if len(airport_to_zone_counts) else 0,
                    "max_zone_to_airport": int(zone_to_airport_counts["zone_to_airport_count"].max()) if len(zone_to_airport_counts) else 0,
                }
            )

    summary = pd.DataFrame(summary_rows)
    summary_path = OUTPUT_DIR / "airport_jfk_lga_heatmap_summary.csv"
    summary.to_csv(summary_path, index=False)
    print(f"Saved summary: {summary_path}")


if __name__ == "__main__":
    main()
