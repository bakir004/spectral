"""Figure 9: k=5 partitions for different trip subsets.

(a) January all day (reference), (b) weekday morning, (c) weekday evening, (d) night,
(e) weekend, (f) July 2025. Colors of (b)-(f) are matched to the reference.
Writes overleaf/images/fig09a_january_all_day.png ... fig09f_july.png.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import maps, pipeline as p  # noqa: E402
from common.analyses import temporal_partitions  # noqa: E402

MAP_K = 5
PANELS = {"weekday_morning": "b", "weekday_evening": "c", "night": "d", "weekend": "e", "july": "f"}


def main():
    p.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    maps.all_day_map(MAP_K, p.IMAGES_DIR / "fig09a_january_all_day.png")
    zones, location_ids, _, labels_by = temporal_partitions()
    for key, letter in PANELS.items():
        output = p.IMAGES_DIR / f"fig09{letter}_{key}.png"
        p.plot_clusters(zones, labels_by[(key, MAP_K)], location_ids, output, "", "Spectral cluster")
        print(f"Saved: {output}")


if __name__ == "__main__":
    main()
