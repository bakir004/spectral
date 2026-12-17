# Reproducibility code

Scripts that regenerate every figure, table, and number of the paper from the raw data. The data must first be placed in `spectral/data/` (see `data/README.md`). Dependencies are pinned in `requirements.txt`; `run_all.sh` runs all scripts in order.

The code mirrors the paper: one script per figure, one per table, and one per group of numbers quoted in the text. Each script can also be run on its own.

```text
code/
  figures/figNN_*.py   ->  overleaf/images/figNN<panel>_<name>.png
  tables/tabNN_*.py    ->  overleaf/tables/tabNN_<name>.tex
  numbers/*.py         ->  numbers quoted in the text (printed)
  ijmpc_tables.py      ->  overleaf/ijmpc/tables/ (the tables in the IJMPC class layout)
  ijmpc_figures.py     ->  overleaf/ijmpc/figures/, figures-eps/ (the figures at 100 dpi as PNG and EPS, for IJMPC)
  common/              shared code used by all scripts
  paper_diff/          script for a marked-up diff of the manuscript against an earlier version
```

## Figures

| Figure | Script | Panels in `overleaf/images/` |
|---|---|---|
| 1 | `fig01_k_selection.py` | `fig01_k_selection` |
| 2 | `fig02_activity_and_k2.py` | `fig02a_activity`, `fig02b_clusters_k2` |
| 3 | `fig03_k4_and_boroughs.py` | `fig03a_clusters_k4`, `fig03b_boroughs` |
| 4 | `fig04_k5_and_business_share.py` | `fig04a_clusters_k5`, `fig04b_business_share` |
| 5 | `fig05_airports_and_k6.py` | `fig05a_jfk_share`, `fig05b_lga_share`, `fig05c_clusters_k6` |
| 6 | `fig06_clusters_k7_k8.py` | `fig06a_clusters_k7`, `fig06b_clusters_k8` |
| 7 | `fig07_clusters_k9_k10.py` | `fig07a_clusters_k9`, `fig07b_clusters_k10` |
| 8 | `fig08_activity_threshold.py` | `fig08_k{4,5,6}_min{20,50,100,500}` |
| 9 | `fig09_time_of_day_and_season.py` | `fig09a_january_all_day` … `fig09f_july` |
| 10 | `fig10_before_congestion_pricing.py` | `fig10a_january_2024_k7`, `fig10b_january_2025_k7` |
| 11 | `fig11_distance_correction.py` | `fig11a_original_k4`, `fig11b_distance_corrected_k4` |

## Tables

| Table | Script and output in `overleaf/tables/` |
|---|---|
| 1 | `tab01_k_selection` |
| 2 | `tab02_k2_cluster_traffic` |
| 3 | `tab03_k5_business_share` |
| 4 | `tab04_k6_airport_shares` |
| 5 | `tab05_k7_south_brooklyn` |
| 6 | `tab06_method_comparison` |
| 7 | `tab07_activity_threshold` |
| 8 | `tab08_time_of_day_and_season` |
| 9 | `tab09_before_congestion_pricing` |
| 10 | `tab10_distance_correction` (also prints the distance-decay exponent and fit quoted in the text) |

## Numbers in the text

| Script | Numbers |
|---|---|
| `numbers/data_summary.py` | trips, inter-zone trips, and active zones per month; share of trips charged the congestion fee |
| `numbers/borough_agreement_k4.py` | ARI and NMI of the k = 4 partition against the borough map |
| `numbers/random_seed_robustness.py` | pairwise ARI/NMI over 100 k-means seeds |
| `numbers/cross_river_brooklyn.py` | activity growth and trip shares of the cross-river Brooklyn zones, 2024 vs 2025 |

## Shared code (`common/`)

- `pipeline.py`: data loading, flow graph, activity normalization, spectral clustering, scores, generic cluster map, LaTeX table writer.
- `maps.py`: the all-day cluster maps and the colorbar maps.
- `analyses.py`: analyses used by both a figure and a table (k selection, time of day, January 2024, distance correction).
- `landuse.py`: PLUTO land use per taxi zone (cached in `code/results/`).
- `airports.py`: JFK and LaGuardia rides per taxi zone.
