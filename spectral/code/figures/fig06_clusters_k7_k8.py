"""Figure 6: all-day spectral partitions for k=7 (a) and k=8 (b).

Writes overleaf/images/fig06a_clusters_k7.png and fig06b_clusters_k8.png.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import maps, pipeline as p  # noqa: E402


def main():
    p.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    maps.all_day_map(7, p.IMAGES_DIR / "fig06a_clusters_k7.png")
    maps.all_day_map(8, p.IMAGES_DIR / "fig06b_clusters_k8.png")


if __name__ == "__main__":
    main()
