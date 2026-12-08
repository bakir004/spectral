"""Figure 2: taxi activity per zone (a) and the k=2 spectral partition (b).

Writes overleaf/images/fig02a_activity.png and fig02b_clusters_k2.png.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib.colors as mcolors  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

from common import maps, pipeline as p  # noqa: E402


def activity_map(output):
    """Pickups plus dropoffs per zone (all January 2025 trips), log color scale."""
    zones, _ = p.load_zones_raw()
    trips = p.load_trips()
    pickups = trips["PULocationID"].value_counts()
    dropoffs = trips["DOLocationID"].value_counts()
    activity = pickups.add(dropoffs, fill_value=0).rename("pickup_dropoff_activity")

    zones = zones.merge(activity.astype(int), left_on="LocationID", right_index=True, how="left")
    zones["pickup_dropoff_activity"] = zones["pickup_dropoff_activity"].fillna(0).astype(int)
    positive = zones.loc[zones["pickup_dropoff_activity"] > 0, "pickup_dropoff_activity"]

    fig, ax = plt.subplots(figsize=(12, 12), facecolor="white")
    zones.plot(ax=ax, color="#f2f0e7", edgecolor="#4a3f55", linewidth=0.20)
    zones[zones["pickup_dropoff_activity"] > 0].plot(
        ax=ax,
        column="pickup_dropoff_activity",
        norm=mcolors.LogNorm(vmin=positive.min(), vmax=positive.max()),
        linewidth=0.20,
        edgecolor="#4a3f55",
        legend=True,
        legend_kwds=maps.COLORBAR_KWDS,
    )
    maps.style_colorbar(fig, "Pickups + dropoffs (log scale)")
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    print(f"Saved: {output}")


def main():
    p.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    activity_map(p.IMAGES_DIR / "fig02a_activity.png")
    maps.all_day_map(2, p.IMAGES_DIR / "fig02b_clusters_k2.png")


if __name__ == "__main__":
    main()
