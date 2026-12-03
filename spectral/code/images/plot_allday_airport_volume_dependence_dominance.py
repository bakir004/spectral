"""Plot stronger airport influence validation maps: volume, dependence, dominance.

Metrics from all_day_k7_airport_ratios_all_zones.csv:
  1. Airport volume: JFK + LGA rides touching each zone, log scaled.
  2. Airport dependence: (JFK + LGA rides) / all rides touching each zone.
  3. Separate JFK dominance: max(log10((JFK rides + 1) / (LGA rides + 1)), 0).
  4. Separate LaGuardia dominance: max(log10((LGA rides + 1) / (JFK rides + 1)), 0).

These separate absolute airport traffic, relative airport importance, and which
airport dominates conditional airport activity without using a combined red-vs-blue map.
"""

from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from map_style import COLORBAR_KWDS, style_colorbar

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"
INPUT_CSV = BASE_DIR / "code" / "results" / "all_day_k7_clusters_min100" / "all_day_k7_airport_ratios_all_zones.csv"
OUTPUT_DIR = BASE_DIR / "code" / "results" / "all_day_k7_clusters_min100"

JFK_ID = 132
LGA_ID = 138
MIN_AIRPORT_RIDES_FOR_DOMINANCE = 100


def add_airport_boundaries(ax, zones):
    jfk = zones[zones["LocationID"] == JFK_ID]
    lga = zones[zones["LocationID"] == LGA_ID]
    if len(jfk):
        jfk.boundary.plot(ax=ax, color="#00ffcc", linewidth=2.0)
    if len(lga):
        lga.boundary.plot(ax=ax, color="#ffff00", linewidth=2.0)


def save_map(zones, column, output, title, legend_label, cmap="magma", vmin=None, vmax=None, missing_label="No data"):
    fig, ax = plt.subplots(figsize=(12, 12))
    zones.plot(
        ax=ax,
        column=column,
        cmap=cmap,
        vmin=vmin,
        vmax=vmax,
        linewidth=0.25,
        edgecolor="#444444",
        missing_kwds={"color": "#dddddd", "edgecolor": "#777777", "label": missing_label},
        legend=True,
        legend_kwds=COLORBAR_KWDS,
    )
    style_colorbar(fig, legend_label)
    add_airport_boundaries(ax, zones)
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    zones = gpd.read_file(ZONES_SHP).to_crs(epsg=4326)
    ratios = pd.read_csv(INPUT_CSV)

    merged = zones.merge(ratios, on="LocationID", how="left")
    merged["airport_volume_log10"] = np.log10(1 + merged["airport_related_total"].fillna(0))

    # Dependence: cap at 95th percentile excluding airport zones to avoid the color scale
    # being dominated by a few very small/airport-specific zones.
    non_airport = merged[~merged["is_airport_zone"].fillna(False)]
    dependence_vmax = float(non_airport["airport_ratio_of_all"].quantile(0.95))
    dependence_vmax = max(dependence_vmax, 0.001)

    # Dominance: use only zones with enough airport-related rides for a meaningful JFK/LGA comparison.
    enough_airport = merged["airport_related_total"].fillna(0) >= MIN_AIRPORT_RIDES_FOR_DOMINANCE
    merged["jfk_dominance_log_ratio"] = np.where(enough_airport, merged["jfk_lga_log_ratio"].clip(lower=0), np.nan)
    merged["lga_dominance_log_ratio"] = np.where(enough_airport, (-merged["jfk_lga_log_ratio"]).clip(lower=0), np.nan)
    jfk_dom_vmax = max(float(np.nanpercentile(merged["jfk_dominance_log_ratio"].dropna(), 95)), 0.1)
    lga_dom_vmax = max(float(np.nanpercentile(merged["lga_dominance_log_ratio"].dropna(), 95)), 0.1)

    volume_out = OUTPUT_DIR / "all_day_airport_volume_jfk_lga_log.png"
    dependence_out = OUTPUT_DIR / "all_day_airport_dependence_ratio.png"
    jfk_dominance_out = OUTPUT_DIR / "all_day_jfk_dominance_log_ratio_by_zone.png"
    lga_dominance_out = OUTPUT_DIR / "all_day_lga_dominance_log_ratio_by_zone.png"
    jfk_share_out = OUTPUT_DIR / "all_day_jfk_share_of_airport_rides_by_zone.png"
    lga_share_out = OUTPUT_DIR / "all_day_lga_share_of_airport_rides_by_zone.png"
    jfk_volume_out = OUTPUT_DIR / "all_day_jfk_volume_log_by_zone.png"
    lga_volume_out = OUTPUT_DIR / "all_day_lga_volume_log_by_zone.png"

    merged["jfk_share_filtered"] = np.where(enough_airport, merged["jfk_share_of_airport"], np.nan)
    merged["lga_share_filtered"] = np.where(enough_airport, merged["lga_share_of_airport"], np.nan)
    merged["jfk_volume_log10"] = np.log10(1 + merged["total_JFK"].fillna(0))
    merged["lga_volume_log10"] = np.log10(1 + merged["total_LGA"].fillna(0))

    save_map(
        merged,
        "airport_volume_log10",
        volume_out,
        "Airport taxi volume by zone, all day",
        "log10(1 + JFK/LGA rides touching zone)",
        cmap="magma",
    )
    save_map(
        merged,
        "airport_ratio_of_all",
        dependence_out,
        "Airport taxi dependence by zone, all day",
        "(JFK/LGA rides) / all rides touching zone",
        cmap="viridis",
        vmin=0,
        vmax=dependence_vmax,
    )
    save_map(
        merged,
        "jfk_dominance_log_ratio",
        jfk_dominance_out,
        "JFK dominance by taxi zone, all day",
        "max(log10((JFK rides + 1) / (LGA rides + 1)), 0)",
        cmap="magma",
        vmin=0,
        vmax=jfk_dom_vmax,
        missing_label=f"< {MIN_AIRPORT_RIDES_FOR_DOMINANCE} airport rides",
    )
    save_map(
        merged,
        "lga_dominance_log_ratio",
        lga_dominance_out,
        "LaGuardia dominance by taxi zone, all day; zeros mean JFK >= LGA",
        "max(log10((LGA rides + 1) / (JFK rides + 1)), 0)",
        cmap="viridis",
        vmin=0,
        vmax=lga_dom_vmax,
        missing_label=f"< {MIN_AIRPORT_RIDES_FOR_DOMINANCE} airport rides",
    )
    # More readable alternatives to clipped dominance: airport share and raw airport volume.
    # These do not collapse JFK-dominant zones to zero, so they are better when LGA is weak/diffuse.
    save_map(
        merged,
        "jfk_share_filtered",
        jfk_share_out,
        "JFK share of airport rides by taxi zone, all day",
        "JFK share of airport rides",
        cmap="magma",
        vmin=0,
        vmax=1,
        missing_label=f"< {MIN_AIRPORT_RIDES_FOR_DOMINANCE} airport rides",
    )
    save_map(
        merged,
        "lga_share_filtered",
        lga_share_out,
        "LaGuardia share of airport rides by taxi zone, all day",
        "LaGuardia share of airport rides",
        cmap="magma",
        vmin=0,
        vmax=1,
        missing_label=f"< {MIN_AIRPORT_RIDES_FOR_DOMINANCE} airport rides",
    )
    save_map(
        merged,
        "jfk_volume_log10",
        jfk_volume_out,
        "JFK taxi volume by zone, all day",
        "log10(1 + JFK rides touching zone)",
        cmap="magma",
    )
    save_map(
        merged,
        "lga_volume_log10",
        lga_volume_out,
        "LaGuardia taxi volume by zone, all day",
        "log10(1 + LGA rides touching zone)",
        cmap="viridis",
    )

    # Compact summary of top zones for quick inspection.
    top_cols = [
        "LocationID", "Zone", "Borough", "cluster", "total_touching", "total_JFK", "total_LGA",
        "airport_related_total", "airport_ratio_of_all", "jfk_share_of_airport", "lga_share_of_airport",
        "jfk_lga_log_ratio", "airport_preference",
    ]
    top_volume = ratios[~ratios["is_airport_zone"]].sort_values("airport_related_total", ascending=False).head(25)[top_cols]
    top_dependence = ratios[~ratios["is_airport_zone"]].sort_values("airport_ratio_of_all", ascending=False).head(25)[top_cols]
    dominance = ratios[(~ratios["is_airport_zone"]) & (ratios["airport_related_total"] >= MIN_AIRPORT_RIDES_FOR_DOMINANCE)]
    top_jfk = dominance.sort_values("jfk_lga_log_ratio", ascending=False).head(20)[top_cols]
    top_lga = dominance.sort_values("jfk_lga_log_ratio", ascending=True).head(20)[top_cols]

    summary_path = OUTPUT_DIR / "all_day_airport_volume_dependence_dominance_report.md"
    report = f"""# All-day airport validation maps: volume, dependence, dominance

Generated three complementary airport influence maps:

1. **Airport volume**: `log10(1 + JFK/LGA rides touching zone)`
2. **Airport dependence**: `(JFK/LGA rides touching zone) / all rides touching zone`
3. **JFK dominance**: `max(log10((JFK rides + 1) / (LGA rides + 1)), 0)`
4. **LaGuardia dominance**: `max(log10((LGA rides + 1) / (JFK rides + 1)), 0)`

Dominance is only mapped for zones with at least **{MIN_AIRPORT_RIDES_FOR_DOMINANCE}** JFK/LGA-related rides. The dominance maps are separate sequential maps, not a combined red-vs-blue diverging chart.

## Images

- `{volume_out.name}`
- `{dependence_out.name}`
- `{jfk_dominance_out.name}`
- `{lga_dominance_out.name}`
- `{jfk_share_out.name}`
- `{lga_share_out.name}`
- `{jfk_volume_out.name}`
- `{lga_volume_out.name}`

## Top zones by airport volume

{top_volume.to_markdown(index=False)}

## Top zones by airport dependence

{top_dependence.to_markdown(index=False)}

## Most JFK-dominant zones, minimum {MIN_AIRPORT_RIDES_FOR_DOMINANCE} airport rides

{top_jfk.to_markdown(index=False)}

## Most LaGuardia-dominant zones, minimum {MIN_AIRPORT_RIDES_FOR_DOMINANCE} airport rides

{top_lga.to_markdown(index=False)}
"""
    summary_path.write_text(report)

    print("Saved:")
    print(f"- {volume_out}")
    print(f"- {dependence_out}")
    print(f"- {jfk_dominance_out}")
    print(f"- {lga_dominance_out}")
    print(f"- {jfk_share_out}")
    print(f"- {lga_share_out}")
    print(f"- {jfk_volume_out}")
    print(f"- {lga_volume_out}")
    print(f"- {summary_path}")


if __name__ == "__main__":
    main()
