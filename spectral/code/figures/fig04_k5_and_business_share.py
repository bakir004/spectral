"""Figure 4: the k=5 spectral partition (a) and the business share of each zone (b).

Writes overleaf/images/fig04a_clusters_k5.png and fig04b_business_share.png.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import maps, pipeline as p  # noqa: E402
from common.landuse import zone_landuse  # noqa: E402


def main():
    p.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    maps.all_day_map(5, p.IMAGES_DIR / "fig04a_clusters_k5.png")
    maps.plot_share(zone_landuse(), "business_area_share", "Business share",
                    p.IMAGES_DIR / "fig04b_business_share.png", "magma")


if __name__ == "__main__":
    main()
