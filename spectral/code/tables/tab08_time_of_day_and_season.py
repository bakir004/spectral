"""Table 8: agreement of time-of-day and July partitions with the January all-day partition.

Writes overleaf/tables/tab08_time_of_day_and_season.tex.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import pipeline as p  # noqa: E402
from common.analyses import temporal_partitions  # noqa: E402


def main():
    p.TABLES_DIR.mkdir(parents=True, exist_ok=True)
    _, _, table, _ = temporal_partitions()
    print(table.to_string(index=False))

    tex_rows = []
    for subset, group in table.groupby("subset", sort=False):
        if tex_rows:
            tex_rows.append("\\midrule")
        for i, r in enumerate(group.itertuples()):
            lead = f"{subset} & {r.trips:,} & {r.active_zones}" if i == 0 else " & & "
            tex_rows.append(f"{lead} & {r.k} & {r.ari:.3f} & {r.nmi:.3f} & {100 * r.matched_share:.1f}\\% \\\\")
    output = p.TABLES_DIR / "tab08_time_of_day_and_season.tex"
    p.write_table(
        output,
        "Temporal and seasonal stability of the spectral partitions. Each subset of trips is clustered with the unchanged pipeline "
        "(100-trip activity threshold within the subset) and compared with the January 2025 all-day partition for the same $k$ on zones active in both. "
        "Matched zones is defined as in Table~\\ref{tab:all-day-min-activity-robustness}.",
        "tab:temporal-seasonal-stability",
        "lrrrrrr",
        "Trip subset & Trips & Active & $k$ & ARI & NMI & Matched",
        tex_rows,
        size="scriptsize",
    )
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()
