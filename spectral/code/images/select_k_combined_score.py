from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[2]
METRICS_CSV = BASE_DIR / "code" / "results" / "k_selection" / "k_selection_metrics.csv"
OUTPUT_CSV = BASE_DIR / "code" / "results" / "k_selection" / "all_day_k_scores.csv"
SUMMARY_TXT = BASE_DIR / "code" / "results" / "k_selection" / "all_day_k_choice.txt"

# We use the interpretable functional-cluster range rather than the very coarse
# k=2 split selected by a raw eigengap. In this range the all-day graph chooses k=7.
K_MIN = 4
K_MAX = 10


def add_combined_score(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in ["modularity", "silhouette", "eigengap_after_k"]:
        std = df[col].std(ddof=0)
        df[f"z_{col}"] = 0.0 if std == 0 else (df[col] - df[col].mean()) / std

    # Lower normalized cut is better, so its z-score is negated.
    std = df["normalized_cut"].std(ddof=0)
    df["z_normalized_cut"] = 0.0 if std == 0 else -(
        df["normalized_cut"] - df["normalized_cut"].mean()
    ) / std

    df["combined_score"] = df[
        ["z_modularity", "z_silhouette", "z_eigengap_after_k", "z_normalized_cut"]
    ].sum(axis=1)
    return df


def main():
    metrics = pd.read_csv(METRICS_CSV)
    all_day = metrics[
        (metrics["period"] == "all_day") & metrics["k"].between(K_MIN, K_MAX)
    ][
        ["k", "modularity", "silhouette", "normalized_cut", "eigengap_after_k", "active_zones"]
    ].copy()

    all_day_scored = add_combined_score(all_day)
    all_day_scored.to_csv(OUTPUT_CSV, index=False)

    best = all_day_scored.loc[all_day_scored["combined_score"].idxmax()]
    text = (
        f"All-day k-selection over k={K_MIN}..{K_MAX}\n"
        "Score = z(modularity) + z(silhouette) + z(eigengap) - z(normalized_cut)\n\n"
        f"Best k for all-day graph: k={int(best['k'])} "
        f"(score={best['combined_score']:.4f})\n"
    )
    SUMMARY_TXT.write_text(text)
    print(text)
    print(f"Saved: {OUTPUT_CSV}")
    print(f"Saved: {SUMMARY_TXT}")


if __name__ == "__main__":
    main()
