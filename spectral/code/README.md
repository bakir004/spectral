# Reproducibility code

Run everything with `bash code/run_all.sh` from the `spectral/` folder (see the top-level README for data and setup). The scripts can also be run one by one in the order used by `run_all.sh`; later scripts read outputs of earlier ones from `results/`.

`pipeline.py` holds the shared graph construction (activity-normalized flow graph, 100-trip activity threshold) and normalized spectral clustering (row-normalized eigenvectors, k-means with 50 initializations, random state 42).

## Figures

| Paper | Script | Output in `results/` |
|---|---|---|
| Fig. 1 k-selection diagnostics, Table 1 | `images/plot_k_selection.py` | `k_selection/` |
| Fig. 2 left, activity heatmap | `images/plot_taxi_activity_log_heatmap.py` | `taxi_activity_analysis/` |
| Fig. 2 right, 3 left, 4 left, 5 bottom, 6, 7 (k = 2...10 maps) | `images/generate_allday_cluster_images.py` | `all_day_k*_clusters_min100/` |
| Fig. 3 right, borough map | `images/plot_boroughs_rose_pine.py` | `boroughs/` |
| Fig. 4 right, business share | `images/plot_pluto_landuse.py` | `pluto_landuse_analysis/` |
| Fig. 5 top, JFK and LaGuardia shares | `images/analyze_allday_k7_airport_ratios_all_zones.py`, then `images/plot_allday_airport_volume_dependence_dominance.py` | `all_day_k7_clusters_min100/` |
| Fig. 8 activity-threshold maps | `images/generate_allday_min_activity_sensitivity_images.py` | `all_day_k*_clusters_min*/…_sensitivity.png` |
| Fig. 9 time-of-day and July maps, Table 8 | `images/generate_temporal_seasonal_clusters.py` | `temporal_seasonal/` |
| Fig. 10 January 2024 map, Table 9 | `tables/table_congestion_pricing_comparison.py` | `congestion_pricing/` |
| Fig. 11 distance-corrected map, Table 10 | `tables/table_all_day_distance_corrected.py` | `distance_corrected/` |

## Tables and in-text numbers

Table scripts write CSV and LaTeX to `tables/outputs/`; `run_all.sh` copies the LaTeX into `overleaf/tables/`.

| Paper | Script |
|---|---|
| Table 2, k = 2 cluster traffic | `tables/table_all_day_k2_cluster_traffic.py` |
| ARI/NMI of the k = 4 partition against boroughs | `tables/calculate_all_day_k4_borough_ari_nmi.py` |
| Table 3, business share of the k = 5 clusters | `tables/table_all_day_k5_business_cluster_support.py` |
| Table 4, airport ride shares of the k = 6 clusters | `tables/table_all_day_k6_airport_cluster_shares.py` |
| Table 5, southern Brooklyn k = 7 cluster | `tables/table_all_day_k7_south_brooklyn_support.py` |
| Table 6, comparison with baselines | `tables/table_all_day_method_comparison.py` |
| Table 7, activity-threshold robustness | `tables/table_all_day_min_activity_robustness.py` |
| Random-seed robustness (reported in the text) | `tables/table_all_day_random_seed_robustness.py` |
| Share of January 2025 trips charged the congestion fee | printed by `tables/table_congestion_pricing_comparison.py` |
| Distance-decay exponent and fit | printed by `tables/table_all_day_distance_corrected.py` |
| Cross-river Brooklyn zones, 2024 vs 2025 (activity growth, shares) | `tables/numbers_congestion_pricing_brooklyn.py` |

## Paper diff

`paper_diff/make_diff.sh <git-ref> <output.pdf>` builds a marked-up PDF of `overleaf/sn-article.tex` against an earlier version (needs `latexdiff` and `latexmk`). TGIS asks for such a marked version at revision.
