"""Figure 10: k=7 partitions of January 2024 (a, colors matched to 2025) and January 2025 (b).

Writes overleaf/images/fig10a_january_2024_k7.png and fig10b_january_2025_k7.png.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import maps, pipeline as p  # noqa: E402
from common.analyses import january_2024_partitions  # noqa: E402

MAP_K = 7


def main():
    p.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    zones, location_ids, _, labels_by = january_2024_partitions()
    output = p.IMAGES_DIR / f"fig10a_january_2024_k{MAP_K}.png"
    p.plot_clusters(zones, labels_by[MAP_K], location_ids, output, "", "Spectral cluster")
    print(f"Saved: {output}")
    maps.all_day_map(MAP_K, p.IMAGES_DIR / f"fig10b_january_2025_k{MAP_K}.png")


if __name__ == "__main__":
    main()
