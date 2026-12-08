"""Table 10: partitions on the distance-deflated affinity W' compared with the original W.

Also prints the fitted distance-decay exponent and the R^2 of the gravity fit quoted in the text.
Writes overleaf/tables/tab10_distance_correction.tex.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import pipeline as p  # noqa: E402
from common.analyses import distance_corrected_partitions  # noqa: E402


def main():
    p.TABLES_DIR.mkdir(parents=True, exist_ok=True)
    _, _, _, gamma, _, table, _ = distance_corrected_partitions()
    print(table.to_string(index=False))

    output = p.TABLES_DIR / "tab10_distance_correction.tex"
    p.write_table(
        output,
        f"Spectral partitions on the distance-deflated affinity $W'$ compared with the original partitions on $W$ "
        f"(fitted distance-decay exponent $\\gamma={gamma:.2f}$). The last two columns give ARI against borough labels "
        "for the original and the distance-deflated partition, on the zones within the five boroughs.",
        "tab:all-day-distance-corrected",
        "rrrrrr",
        "$k$ & ARI vs.\\ $W$ & NMI vs.\\ $W$ & Matched & ARI$_\\text{bor}$ ($W$) & ARI$_\\text{bor}$ ($W'$)",
        [f"{r.k} & {r.ari_vs_original:.3f} & {r.nmi_vs_original:.3f} & {100 * r.matched_share:.1f}\\% & "
         f"{r.ari_borough_original:.3f} & {r.ari_borough_corrected:.3f} \\\\" for r in table.itertuples()],
    )
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()
