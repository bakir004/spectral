# Reproducibility code

This folder contains the scripts and generated analysis results used by the current paper draft.

## Folder structure

```text
spectral/code/
  images/    # scripts for paper figures and figure-related analyses
  tables/    # one script per reproducible paper table
  results/   # generated clustering and PLUTO/taxi analysis outputs
```

Input source data should be placed in:

```text
spectral/data/
```

The compiled paper PDF is in:

```text
spectral/overleaf/sn-article.pdf
```

## Results folder

Generated data products that were previously at repository root now live under `code/results/`, including:

- `all_day_k*_clusters_min100/` — all-day clustering labels, summaries, and generated cluster maps.
- `pluto_landuse_analysis/` — PLUTO land-use summaries by taxi zone.
- `pluto_value_proxy_analysis/` — PLUTO value-proxy outputs.
- `taxi_activity_analysis/` — taxi pickup/dropoff activity outputs.

## Current figure/analysis scripts

- `images/generate_allday_cluster_images.py` — generates all-day spectral clustering outputs for selected `k` values.
- `images/plot_taxi_activity_log_heatmap.py` — taxi pickup/dropoff activity heatmap.
- `images/plot_boroughs_rose_pine.py` — borough reference map.
- `images/plot_pluto_landuse.py` — PLUTO land-use maps, including business-share heatmap.
- `images/analyze_allday_k7_airport_ratios_all_zones.py` — airport-related ride ratios by zone.
- `images/plot_allday_airport_volume_dependence_dominance.py` — JFK/LGA airport-share maps.
- `images/select_k_combined_score.py` — all-day `k` selection score outputs.

## Current table/support scripts

- `tables/table_all_day_k2_cluster_traffic.py` — outgoing, incoming, and intracluster movement for the all-day `k=2` split.
- `tables/calculate_all_day_k4_borough_ari_nmi.py` — all-day `k=4` ARI/NMI against borough labels.
- `tables/table_all_day_k5_business_cluster_support.py` — PLUTO business-share support for the `k=5` business cluster.
- `tables/table_all_day_k6_airport_cluster_shares.py` — airport-related ride shares by `k=6` cluster.
- `tables/table_all_day_k7_south_brooklyn_support.py` — movement and residential-share support for the southern Brooklyn `k=7` cluster.
