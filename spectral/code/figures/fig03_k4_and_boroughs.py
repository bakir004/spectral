"""Figure 3: the k=4 spectral partition (a) and the administrative boroughs (b).

Writes overleaf/images/fig03a_clusters_k4.png and fig03b_boroughs.png.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import geopandas as gpd  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

from common import maps, pipeline as p  # noqa: E402

BOROUGH_COLORS = {
    "Manhattan": "#eb6f92",
    "Bronx": "#ebbcba",
    "Queens": "#f6c177",
    "Brooklyn": "#3e8fb0",
    "Staten Island": "#dddddd",
}


def borough_map(output):
    zones = gpd.read_file(p.ZONES_SHP).to_crs(epsg=4326)
    zones = zones[zones["borough"].isin(BOROUGH_COLORS)].copy()
    boroughs = zones.dissolve(by="borough", as_index=False)

    fig, ax = plt.subplots(figsize=(10, 10))
    for borough, color in BOROUGH_COLORS.items():
        subset = boroughs[boroughs["borough"] == borough]
        if not subset.empty:
            subset.plot(ax=ax, color=color, edgecolor="#444444", linewidth=0.45)

    handles = [Patch(facecolor=color, edgecolor="#444444", label=borough) for borough, color in BOROUGH_COLORS.items()]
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
    plt.savefig(output, dpi=300, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    print(f"Saved: {output}")


def main():
    p.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    maps.all_day_map(4, p.IMAGES_DIR / "fig03a_clusters_k4.png")
    borough_map(p.IMAGES_DIR / "fig03b_boroughs.png")


if __name__ == "__main__":
    main()
