"""Does the spectral partition only reflect distance? A distance-deflated check.

Following the idea of removing the effect of space before detecting
communities (Expert et al., PNAS 2011), a gravity-type model is fitted to the
active zone pairs with positive flow:

    log A_ij = c + log a_i + log a_j - gamma * log d_ij,

where d_ij is the distance between zone centroids. The fitted distance decay
is then divided out of the paper's affinity,

    W'_ij = W_ij * (d_ij / median d)^gamma,

and the unchanged spectral pipeline is applied to W'. Partitions on W' that
still resemble the original ones indicate structure beyond pure proximity.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pipeline as p  # noqa: E402

K_VALUES = [4, 5, 6]
MAP_K = 4
OUTPUT_DIR = p.RESULTS_DIR / "distance_corrected"
OUTPUT_CSV = p.TABLES_OUTPUT_DIR / "table_all_day_distance_corrected.csv"
OUTPUT_TEX = p.TABLES_OUTPUT_DIR / "tab_all_day_distance_corrected.tex"


def centroid_distances_km(zones, location_ids):
    centroids = zones.set_index("LocationID").to_crs(epsg=2263).geometry.centroid
    xy = np.array([[centroids[i].x, centroids[i].y] for i in location_ids]) * 0.0003048
    return np.sqrt(((xy[:, None, :] - xy[None, :, :]) ** 2).sum(axis=2))


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    p.TABLES_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    zones, location_ids = p.load_zones()
    A, activity, W = p.normalized_shared_flow(p.flow_matrix(p.load_trips(), location_ids))
    active = activity >= p.MIN_ACTIVITY
    ids = np.array(location_ids)[active]
    A_act, a_act, W_act = A[np.ix_(active, active)], activity[active], W[np.ix_(active, active)]
    D = centroid_distances_km(zones, ids)

    iu = np.triu_indices_from(A_act, k=1)
    pos = A_act[iu] > 0
    y = np.log(A_act[iu][pos]) - np.log(a_act[iu[0]][pos]) - np.log(a_act[iu[1]][pos])
    x = np.log(D[iu][pos])
    slope, intercept = np.polyfit(x, y, 1)
    gamma = -slope
    r2 = np.corrcoef(x, y)[0, 1] ** 2
    print(f"Fitted distance decay gamma = {gamma:.3f} (R^2 of log-log fit = {r2:.3f}, {pos.sum():,} zone pairs)")

    d0 = np.median(D[iu])
    W_dist = W_act * np.where(D > 0, D / d0, 0.0) ** gamma
    np.fill_diagonal(W_dist, 0.0)

    boroughs = p.borough_labels(location_ids)[active]
    in_nyc = p.in_nyc_borough(boroughs)
    rows = []
    for k in K_VALUES:
        original = p.spectral_cluster(W_act, k)
        corrected = p.spectral_cluster(W_dist, k)
        corrected = p.align_labels_to_reference(corrected, original)
        rows.append({
            "k": k,
            "ari_vs_original": adjusted_rand_score(original, corrected),
            "nmi_vs_original": normalized_mutual_info_score(original, corrected),
            "matched_share": float((original == corrected).mean()),
            "ari_borough_original": adjusted_rand_score(boroughs[in_nyc], original[in_nyc]),
            "ari_borough_corrected": adjusted_rand_score(boroughs[in_nyc], corrected[in_nyc]),
        })
        pd.DataFrame({"LocationID": ids, "cluster": corrected}).to_csv(OUTPUT_DIR / f"distance_corrected_k{k}_labels.csv", index=False)
        if k == MAP_K:
            p.plot_clusters(zones, p.full_labels(active, corrected), location_ids, OUTPUT_DIR / f"distance_corrected_k{k}.png",
                            "", "Spectral cluster")

    table = pd.DataFrame(rows)
    table["gamma"] = gamma
    table["fit_r2"] = r2
    table.to_csv(OUTPUT_CSV, index=False)
    print(table.to_string(index=False))

    p.write_table(
        OUTPUT_TEX,
        f"Spectral partitions on the distance-deflated affinity $W'$ compared with the original partitions on $W$ "
        f"(fitted distance-decay exponent $\\gamma={gamma:.2f}$). The last two columns give ARI against borough labels "
        "for the original and the distance-deflated partition, on the zones within the five boroughs.",
        "tab:all-day-distance-corrected",
        "rrrrrr",
        "$k$ & ARI vs.\\ $W$ & NMI vs.\\ $W$ & Matched & ARI$_\\text{bor}$ ($W$) & ARI$_\\text{bor}$ ($W'$)",
        [f"{r.k} & {r.ari_vs_original:.3f} & {r.nmi_vs_original:.3f} & {100 * r.matched_share:.1f}\\% & "
         f"{r.ari_borough_original:.3f} & {r.ari_borough_corrected:.3f} \\\\" for r in table.itertuples()],
    )
    print(f"Saved: {OUTPUT_CSV}\nSaved: {OUTPUT_TEX}")


if __name__ == "__main__":
    main()
