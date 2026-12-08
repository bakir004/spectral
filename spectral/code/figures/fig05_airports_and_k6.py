"""Figure 5: JFK (a) and LaGuardia (b) share of each zone's airport rides, and the k=6 partition (c).

Zones with fewer than 100 airport rides are shown in gray.
Writes overleaf/images/fig05a_jfk_share.png, fig05b_lga_share.png, and fig05c_clusters_k6.png.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402

from common import maps, pipeline as p  # noqa: E402
from common.airports import zone_airport_ratios  # noqa: E402

MIN_AIRPORT_RIDES = 100


def main():
    p.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    zones, _ = p.load_zones_raw()
    merged = zones.merge(zone_airport_ratios(), on="LocationID", how="left")
    enough = merged["airport_related_total"].fillna(0) >= MIN_AIRPORT_RIDES
    merged["jfk_share_filtered"] = np.where(enough, merged["jfk_share_of_airport"], np.nan)
    merged["lga_share_filtered"] = np.where(enough, merged["lga_share_of_airport"], np.nan)

    missing = f"< {MIN_AIRPORT_RIDES} airport rides"
    maps.plot_airport_share(merged, "jfk_share_filtered", p.IMAGES_DIR / "fig05a_jfk_share.png",
                            "JFK share of airport rides", missing)
    maps.plot_airport_share(merged, "lga_share_filtered", p.IMAGES_DIR / "fig05b_lga_share.png",
                            "LaGuardia share of airport rides", missing)
    maps.all_day_map(6, p.IMAGES_DIR / "fig05c_clusters_k6.png")


if __name__ == "__main__":
    main()
