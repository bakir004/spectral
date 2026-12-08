"""Table 7: sensitivity of the k=4, 5, 6 partitions to the minimum-activity threshold.

Each threshold (20, 50, 100, 200, 500 rides) is compared with the 100-ride reference
on the zones active under both. Matched zones is the share of these zones that lie in
the paired cluster after optimal (Hungarian) one-to-one matching of the clusters.
Writes overleaf/tables/tab07_activity_threshold.tex.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.optimize import linear_sum_assignment  # noqa: E402
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score  # noqa: E402

from common import pipeline as p  # noqa: E402

K_VALUES = [4, 5, 6]
THRESHOLDS = [20, 50, 100, 200, 500]
REFERENCE = 100


def matched_share(reference_labels: np.ndarray, test_labels: np.ndarray) -> float:
    ref_clusters = sorted(np.unique(reference_labels))
    test_clusters = sorted(np.unique(test_labels))
    ref_index = {c: i for i, c in enumerate(ref_clusters)}
    test_index = {c: j for j, c in enumerate(test_clusters)}
    overlap = np.zeros((len(ref_clusters), len(test_clusters)), dtype=int)
    for ref, test in zip(reference_labels, test_labels):
        overlap[ref_index[ref], test_index[test]] += 1
    rows, cols = linear_sum_assignment(-overlap)
    return int(overlap[rows, cols].sum()) / len(reference_labels)


def active_labels(k: int, threshold: int) -> pd.DataFrame:
    labels = p.all_day_labels(k, threshold)
    return labels.loc[labels["cluster"] >= 0, ["LocationID", "cluster"]]


def write_latex_table(results: pd.DataFrame, output: Path) -> None:
    lines = [
        r"\begin{table}[!htbp]",
        r"\caption{Sensitivity of all-day clustering to the minimum-activity threshold. Each threshold is compared with the reference threshold of 100 rides on zones active under both thresholds. Matched zones is the share of these zones that are assigned to the corresponding reference cluster after the clusters of the two partitions are paired one-to-one by optimal (Hungarian) matching.}\label{tab:all-day-min-activity-robustness}%",
        r"\centering",
        r"\small",
        r"\begin{tabular}{@{}rrrrrr@{}}",
        r"\toprule",
        r"$k$ & Min activity & Common zones & ARI & NMI & Matched zones \\",
        r"\midrule",
    ]
    previous_k = None
    for row in results.itertuples(index=False):
        if previous_k is not None and row.k != previous_k:
            lines.append(r"\midrule")
        previous_k = row.k
        lines.append(
            f"{row.k} & {row.min_activity} & {row.common_zones} & "
            f"{row.ari:.4f} & {row.nmi:.4f} & {100 * row.matched_share:.1f}\\% \\\\")
    lines.extend([r"\botrule", r"\end{tabular}", r"\end{table}", ""])
    output.write_text("\n".join(lines))


def main():
    p.TABLES_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for k in K_VALUES:
        reference = active_labels(k, REFERENCE).rename(columns={"cluster": "cluster_ref"})
        for threshold in THRESHOLDS:
            test = active_labels(k, threshold).rename(columns={"cluster": "cluster_test"})
            common = reference.merge(test, on="LocationID", how="inner")
            ref, tst = common["cluster_ref"].to_numpy(), common["cluster_test"].to_numpy()
            rows.append({
                "k": k,
                "min_activity": threshold,
                "common_zones": len(common),
                "ari": adjusted_rand_score(ref, tst),
                "nmi": normalized_mutual_info_score(ref, tst),
                "matched_share": matched_share(ref, tst),
            })
    results = pd.DataFrame(rows)
    print(results.to_string(index=False))

    output = p.TABLES_DIR / "tab07_activity_threshold.tex"
    write_latex_table(results, output)
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()
