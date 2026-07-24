from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
METRICS_CSV = BASE_DIR / "k_selection" / "k_selection_metrics.csv"
OUTPUT_CSV = BASE_DIR / "k_selection" / "combined_k_scores.csv"
SUMMARY_TXT = BASE_DIR / "k_selection" / "combined_k_choice.txt"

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
    metrics = metrics[metrics["k"].between(K_MIN, K_MAX)].copy()

    hourly = metrics[metrics["period"] != "all_day"]
    hourly_avg = (
        hourly.groupby("k")
        .agg(
            modularity=("modularity", "mean"),
            silhouette=("silhouette", "mean"),
            normalized_cut=("normalized_cut", "mean"),
            eigengap_after_k=("eigengap_after_k", "mean"),
            active_zones=("active_zones", "mean"),
        )
        .reset_index()
    )
    hourly_avg["scope"] = "hourly_mean"
    hourly_scored = add_combined_score(hourly_avg)

    all_day = metrics[metrics["period"] == "all_day"][
        ["k", "modularity", "silhouette", "normalized_cut", "eigengap_after_k", "active_zones"]
    ].copy()
    all_day["scope"] = "all_day"
    all_day_scored = add_combined_score(all_day)

    result = pd.concat([hourly_scored, all_day_scored], ignore_index=True)
    result = result[
        [
            "scope",
            "k",
            "modularity",
            "silhouette",
            "normalized_cut",
            "eigengap_after_k",
            "combined_score",
            "active_zones",
        ]
    ]
    result.to_csv(OUTPUT_CSV, index=False)

    hourly_best = hourly_scored.loc[hourly_scored["combined_score"].idxmax()]
    all_day_best = all_day_scored.loc[all_day_scored["combined_score"].idxmax()]

    text = (
        f"Combined k-selection over k={K_MIN}..{K_MAX}\n"
        "Score = z(modularity) + z(silhouette) + z(eigengap) - z(normalized_cut)\n\n"
        f"Best k for hourly comparison: k={int(hourly_best['k'])} "
        f"(score={hourly_best['combined_score']:.4f})\n"
        f"Best k for all-day graph: k={int(all_day_best['k'])} "
        f"(score={all_day_best['combined_score']:.4f})\n"
    )
    SUMMARY_TXT.write_text(text)
    print(text)
    print(f"Saved: {OUTPUT_CSV}")
    print(f"Saved: {SUMMARY_TXT}")


if __name__ == "__main__":
    main()
