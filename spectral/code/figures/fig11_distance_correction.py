"""Figure 11: the k=4 partition on the original affinity W (a) and on the distance-deflated W' (b).

Colors of (b) are matched to (a).
Writes overleaf/images/fig11a_original_k4.png and fig11b_distance_corrected_k4.png.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import maps, pipeline as p  # noqa: E402
from common.analyses import distance_corrected_partitions  # noqa: E402

MAP_K = 4


def main():
    p.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    maps.all_day_map(MAP_K, p.IMAGES_DIR / f"fig11a_original_k{MAP_K}.png")
    zones, location_ids, active, _, _, _, corrected_by = distance_corrected_partitions()
    output = p.IMAGES_DIR / f"fig11b_distance_corrected_k{MAP_K}.png"
    p.plot_clusters(zones, p.full_labels(active, corrected_by[MAP_K]), location_ids, output, "", "Spectral cluster")
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()
