from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"
OUTPUT = BASE_DIR / "code" / "results" / "boroughs" / "nyc_boroughs_rose_pine.png"

BOROUGH_COLORS = {
    "Manhattan": "#eb6f92",      # dark rose / love
    "Bronx": "#ebbcba",          # light rose
    "Queens": "#f6c177",         # yellow / gold
    "Brooklyn": "#3e8fb0",       # blue
    "Staten Island": "#dddddd",  # gray / uncolored
}


def main():
    zones = gpd.read_file(ZONES_SHP).to_crs(epsg=4326)
    zones = zones[zones["borough"].isin(BOROUGH_COLORS)].copy()

    boroughs = zones.dissolve(by="borough", as_index=False)

    fig, ax = plt.subplots(figsize=(10, 10))

    for borough, color in BOROUGH_COLORS.items():
        subset = boroughs[boroughs["borough"] == borough]
        if subset.empty:
            continue
        subset.plot(
            ax=ax,
            color=color,
            edgecolor="#444444",
            linewidth=0.45,
        )

    handles = [
        Patch(facecolor=color, edgecolor="#444444", label=borough)
        for borough, color in BOROUGH_COLORS.items()
    ]
    ax.legend(
        handles=handles,
        loc="lower center",
        bbox_to_anchor=(0.5, -0.02),
        ncol=3,
        frameon=True,
        handlelength=2.0,
        handleheight=1.6,
        fontsize=18,
        title="Borough",
        title_fontsize=20,
    )
    ax.set_axis_off()
    plt.tight_layout()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(OUTPUT, dpi=300, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    print(f"Saved: {OUTPUT}")


if __name__ == "__main__":
    main()
