"""Map drawing shared by the figure scripts.

The maps are drawn on a 12 x 12 inch canvas and shrunk to about a quarter of that size
in the paper, so legend and colorbar text is large.
"""

from pathlib import Path

import geopandas as gpd
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np
import pandas as pd

from common import pipeline as p

# A horizontal colorbar under the map keeps the map itself as wide as possible.
COLORBAR_KWDS = {"orientation": "horizontal", "shrink": 0.75, "pad": 0.01, "aspect": 25}
TICK_SIZE = 26
LABEL_SIZE = 28


def style_colorbar(fig, label):
    cax = fig.axes[-1]
    cax.tick_params(labelsize=TICK_SIZE)
    cax.set_xlabel(label, fontsize=LABEL_SIZE, labelpad=10)


def all_day_partition(n_clusters: int, min_activity: int = p.MIN_ACTIVITY):
    """All-day January 2025 partition on the undissolved zones (as drawn in the cluster maps)."""
    zones_base, location_ids = p.load_zones_raw()
    trips = p.load_trips()
    _, activity, W = p.normalized_shared_flow(p.flow_matrix(trips, location_ids))
    active = activity >= min_activity
    labels = p.full_labels(active, p.spectral_cluster(W[np.ix_(active, active)], n_clusters))
    return zones_base, location_ids, labels, activity


def plot_partition(zones_base, location_ids, labels, activity, n_clusters: int, output: Path, legend: bool = True):
    """Cluster map with gray below-threshold zones; colors follow the cluster number."""
    zones = zones_base.merge(pd.DataFrame({"LocationID": location_ids, "cluster": labels, "activity": activity}),
                             on="LocationID", how="left")
    fig, ax = plt.subplots(figsize=(12, 12))
    low_activity = zones[zones["cluster"] < 0]
    clustered = zones[zones["cluster"] >= 0]

    if len(low_activity) > 0:
        low_activity.plot(ax=ax, color="#dddddd", edgecolor="#777777", linewidth=0.20)

    cmap = mcolors.ListedColormap(p.COLORS[:n_clusters])
    clustered.plot(
        ax=ax,
        column="cluster",
        categorical=True,
        cmap=cmap,
        vmin=0,
        vmax=n_clusters - 1,
        edgecolor="#444444",
        linewidth=0.25,
        legend=False,
    )

    if legend:
        handles = [
            Patch(facecolor=p.COLORS[i], edgecolor="#444444", label=str(i))
            for i in range(n_clusters)
        ]
        ax.legend(
            handles=handles,
            title="Spectral cluster",
            loc="lower center",
            bbox_to_anchor=(0.5, -0.02),
            ncol=min(n_clusters, 5),
            frameon=True,
            handlelength=2.0,
            handleheight=1.6,
            handletextpad=0.5,
            columnspacing=1.0,
            fontsize=24,
            title_fontsize=26,
        )
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {output}")


def all_day_map(n_clusters: int, output: Path):
    """The all-day partition map with legend (Figures 2-7, 9a, 10b, 11a)."""
    zones_base, location_ids, labels, activity = all_day_partition(n_clusters)
    plot_partition(zones_base, location_ids, labels, activity, n_clusters, output)


def plot_share(zones, column, legend_label, output, cmap="viridis"):
    """Choropleth of a share in [0, 1] with a horizontal colorbar."""
    zones = zones.copy()
    fig, ax = plt.subplots(figsize=(12, 12))
    zones.plot(
        ax=ax,
        column=column,
        cmap=cmap,
        vmin=0,
        vmax=1,
        linewidth=0.25,
        edgecolor="#444444",
        missing_kwds={"color": "#dddddd", "edgecolor": "#777777", "label": "No relevant built area"},
        legend=True,
        legend_kwds=COLORBAR_KWDS,
    )
    style_colorbar(fig, legend_label)
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {output}")


def plot_airport_share(zones, column, output, legend_label, missing_label, jfk_id=132, lga_id=138):
    """Choropleth of an airport share in [0, 1] with the airport zones outlined."""
    fig, ax = plt.subplots(figsize=(12, 12))
    zones.plot(
        ax=ax,
        column=column,
        cmap="magma",
        vmin=0,
        vmax=1,
        linewidth=0.25,
        edgecolor="#444444",
        missing_kwds={"color": "#dddddd", "edgecolor": "#777777", "label": missing_label},
        legend=True,
        legend_kwds=COLORBAR_KWDS,
    )
    style_colorbar(fig, legend_label)
    jfk = zones[zones["LocationID"] == jfk_id]
    lga = zones[zones["LocationID"] == lga_id]
    if len(jfk):
        jfk.boundary.plot(ax=ax, color="#00ffcc", linewidth=2.0)
    if len(lga):
        lga.boundary.plot(ax=ax, color="#ffff00", linewidth=2.0)
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {output}")
