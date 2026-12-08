"""Table 9: agreement of the January 2024 partitions (before congestion pricing) with January 2025.

Writes overleaf/tables/tab09_before_congestion_pricing.tex.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import pipeline as p  # noqa: E402
from common.analyses import january_2024_partitions  # noqa: E402


def main():
    p.TABLES_DIR.mkdir(parents=True, exist_ok=True)
    _, _, table, _ = january_2024_partitions()
    print(table.to_string(index=False))

    output = p.TABLES_DIR / "tab09_before_congestion_pricing.tex"
    p.write_table(
        output,
        "Agreement between the January 2024 partitions, computed before congestion pricing, and the January 2025 partitions "
        "with the same $k$. Both months use the unchanged pipeline; agreement is measured on the zones active in both months. "
        "Matched zones is defined as in Table~\\ref{tab:all-day-min-activity-robustness}, with the 2025 partition as reference.",
        "tab:congestion-pricing-comparison",
        "rrrrr",
        "$k$ & Common zones & ARI & NMI & Matched",
        [f"{r.k} & {r.common_zones} & {r.ari:.3f} & {r.nmi:.3f} & {100 * r.matched_share:.1f}\\% \\\\" for r in table.itertuples()],
    )
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()
