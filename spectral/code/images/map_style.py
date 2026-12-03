"""Shared styling for choropleth maps that are printed at half page width.

The maps are drawn on a 12 x 12 inch canvas and shrunk to about a quarter of
that size in the paper, so colorbar text has to be large to stay readable.
"""

# A horizontal colorbar under the map keeps the map itself as wide as possible.
COLORBAR_KWDS = {"orientation": "horizontal", "shrink": 0.75, "pad": 0.01, "aspect": 25}
TICK_SIZE = 26
LABEL_SIZE = 28


def style_colorbar(fig, label):
    cax = fig.axes[-1]
    cax.tick_params(labelsize=TICK_SIZE)
    cax.set_xlabel(label, fontsize=LABEL_SIZE, labelpad=10)
