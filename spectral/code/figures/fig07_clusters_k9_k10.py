"""Figure 7: all-day spectral partitions for k=9 (a) and k=10 (b).

Writes overleaf/images/fig07a_clusters_k9.png and fig07b_clusters_k10.png.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import maps, pipeline as p  # noqa: E402


def main():
    p.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    maps.all_day_map(9, p.IMAGES_DIR / "fig07a_clusters_k9.png")
    maps.all_day_map(10, p.IMAGES_DIR / "fig07b_clusters_k10.png")


if __name__ == "__main__":
    main()
