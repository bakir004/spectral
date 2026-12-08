"""Figure 8: sensitivity of the k=4, 5, 6 partitions to the minimum-activity threshold.

One panel per k and threshold (20, 50, 100, 500 rides), without legends: the paper adds
one shared legend. Colors in each row are matched to the 100-ride reference partition.
Writes overleaf/images/fig08_k{4,5,6}_min{20,50,100,500}.png.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402
from scipy.optimize import linear_sum_assignment  # noqa: E402

from common import maps, pipeline as p  # noqa: E402

K_VALUES = [4, 5, 6]
THRESHOLDS = [20, 50, 100, 500]
REFERENCE = 100


def align_to_reference(labels: np.ndarray, reference: np.ndarray) -> np.ndarray:
    """Relabel clusters to their best-overlapping reference cluster (Hungarian matching)."""
    common = (labels >= 0) & (reference >= 0)
    test_clusters = sorted(np.unique(labels[labels >= 0]))
    ref_clusters = sorted(np.unique(reference[reference >= 0]))
    test_index = {c: i for i, c in enumerate(test_clusters)}
    ref_index = {c: j for j, c in enumerate(ref_clusters)}

    overlap = np.zeros((len(test_clusters), len(ref_clusters)), dtype=int)
    for test, ref in zip(labels[common], reference[common]):
        overlap[test_index[test], ref_index[ref]] += 1

    rows, cols = linear_sum_assignment(-overlap)
    mapping = {test_clusters[r]: ref_clusters[c] for r, c in zip(rows, cols)}
    unused = [c for c in ref_clusters if c not in mapping.values()]
    for c in test_clusters:
        if c not in mapping:
            mapping[c] = unused.pop(0) if unused else c

    aligned = labels.copy()
    for old, new in mapping.items():
        aligned[labels == old] = new
    return aligned


def main():
    p.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    zones_base, location_ids = p.load_zones_raw()
    _, activity, W = p.normalized_shared_flow(p.flow_matrix(p.load_trips(), location_ids))

    def partition(k, threshold):
        active = activity >= threshold
        return p.full_labels(active, p.spectral_cluster(W[np.ix_(active, active)], k))

    for k in K_VALUES:
        reference = partition(k, REFERENCE)
        for threshold in THRESHOLDS:
            labels = align_to_reference(partition(k, threshold), reference)
            maps.plot_partition(zones_base, location_ids, labels, activity, k,
                                p.IMAGES_DIR / f"fig08_k{k}_min{threshold}.png", legend=False)


if __name__ == "__main__":
    main()
