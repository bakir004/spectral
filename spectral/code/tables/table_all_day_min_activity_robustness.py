"""Compare all-day clusterings across min-activity thresholds.

For each k, compares min_activity 20, 50, 200, and 500 against the reference
min_activity 100 partition on the common set of active zones. Outputs ARI/NMI
and a best-match cluster overlap summary.
"""

from argparse import ArgumentParser
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

BASE_DIR = Path(__file__).resolve().parents[2]
RESULTS_DIR = BASE_DIR / "code" / "results"
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
OUTPUT_CSV = OUTPUT_DIR / "all_day_min_activity_robustness.csv"
OUTPUT_TEX = OUTPUT_DIR / "tab_all_day_min_activity_robustness.tex"
OUTPUT_MATCHES_CSV = OUTPUT_DIR / "all_day_min_activity_cluster_matches.csv"

DEFAULT_K_VALUES = [4, 5, 6]
DEFAULT_MIN_ACTIVITIES = [20, 50, 100, 200, 500]
REFERENCE_MIN_ACTIVITY = 100


def labels_path(k: int, min_activity: int) -> Path:
    return RESULTS_DIR / f"all_day_k{k}_clusters_min{min_activity}" / f"taxi_flow_clusters_all_day_k{k}_min{min_activity}_labels.csv"


def read_active_labels(k: int, min_activity: int) -> pd.DataFrame:
    path = labels_path(k, min_activity)
    if not path.exists():
        raise FileNotFoundError(f"Missing labels file: {path}\nRun code/images/generate_allday_min_activity_sensitivity_images.py first.")
    labels = pd.read_csv(path)
    return labels.loc[labels["cluster"] >= 0, ["LocationID", "cluster", "activity"]].copy()


def best_cluster_matches(reference_labels: np.ndarray, test_labels: np.ndarray) -> tuple[list[dict], float]:
    ref_clusters = sorted(np.unique(reference_labels))
    test_clusters = sorted(np.unique(test_labels))
    ref_index = {cluster: i for i, cluster in enumerate(ref_clusters)}
    test_index = {cluster: j for j, cluster in enumerate(test_clusters)}

    overlap = np.zeros((len(ref_clusters), len(test_clusters)), dtype=int)
    for ref, test in zip(reference_labels, test_labels):
        overlap[ref_index[ref], test_index[test]] += 1

    row_ind, col_ind = linear_sum_assignment(-overlap)
    total_matched = int(overlap[row_ind, col_ind].sum())
    total = int(len(reference_labels))

    matches = []
    for row, col in zip(row_ind, col_ind):
        ref_cluster = ref_clusters[row]
        test_cluster = test_clusters[col]
        intersection = int(overlap[row, col])
        ref_size = int(overlap[row, :].sum())
        test_size = int(overlap[:, col].sum())
        union = ref_size + test_size - intersection
        matches.append({
            "reference_cluster": ref_cluster,
            "test_cluster": test_cluster,
            "intersection_zones": intersection,
            "reference_cluster_zones_on_common_set": ref_size,
            "test_cluster_zones_on_common_set": test_size,
            "jaccard": intersection / union if union else 0.0,
        })

    return matches, total_matched / total if total else 0.0


def write_latex_table(results: pd.DataFrame) -> None:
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
            f"{row.k} & {row.min_activity} & {row.common_active_zones} & "
            f"{row.ari_vs_min100:.4f} & {row.nmi_vs_min100:.4f} & "
            f"{100 * row.best_match_zone_share:.1f}\\% \\\\")
    lines.extend([r"\botrule", r"\end{tabular}", r"\end{table}", ""])
    OUTPUT_TEX.write_text("\n".join(lines))


def main() -> None:
    parser = ArgumentParser()
    parser.add_argument("--k", nargs="*", type=int, default=DEFAULT_K_VALUES)
    parser.add_argument("--min-activities", nargs="*", type=int, default=DEFAULT_MIN_ACTIVITIES)
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    match_rows = []

    for k in sorted(args.k):
        reference = read_active_labels(k, REFERENCE_MIN_ACTIVITY).rename(columns={"cluster": "cluster_ref"})
        for min_activity in sorted(args.min_activities):
            test = read_active_labels(k, min_activity).rename(columns={"cluster": "cluster_test"})
            common = reference.merge(test[["LocationID", "cluster_test"]], on="LocationID", how="inner")
            ref_labels = common["cluster_ref"].to_numpy()
            test_labels = common["cluster_test"].to_numpy()

            ari = adjusted_rand_score(ref_labels, test_labels)
            nmi = normalized_mutual_info_score(ref_labels, test_labels)
            matches, matched_share = best_cluster_matches(ref_labels, test_labels)

            rows.append({
                "k": k,
                "reference_min_activity": REFERENCE_MIN_ACTIVITY,
                "min_activity": min_activity,
                "reference_active_zones": len(reference),
                "test_active_zones": len(test),
                "common_active_zones": len(common),
                "ari_vs_min100": ari,
                "nmi_vs_min100": nmi,
                "best_match_zone_share": matched_share,
            })
            for match in matches:
                match_rows.append({
                    "k": k,
                    "reference_min_activity": REFERENCE_MIN_ACTIVITY,
                    "min_activity": min_activity,
                    **match,
                })

    results = pd.DataFrame(rows)
    matches = pd.DataFrame(match_rows)
    results.to_csv(OUTPUT_CSV, index=False)
    matches.to_csv(OUTPUT_MATCHES_CSV, index=False)
    write_latex_table(results)

    print(results[["k", "min_activity", "common_active_zones", "ari_vs_min100", "nmi_vs_min100", "best_match_zone_share"]].to_string(index=False))
    print(f"Saved: {OUTPUT_CSV}")
    print(f"Saved: {OUTPUT_MATCHES_CSV}")
    print(f"Saved: {OUTPUT_TEX}")


if __name__ == "__main__":
    main()
