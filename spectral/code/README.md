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
  yellow_tripdata_2025-01.parquet   # TLC yellow taxi trips, January 2025
  yellow_tripdata_2025-07.parquet   # TLC yellow taxi trips, July 2025 (seasonal check)
  yellow_tripdata_2024-01.parquet   # TLC yellow taxi trips, January 2024 (before congestion pricing)
  taxi_zone_lookup.csv              # TLC taxi zone lookup table
  taxi_zones/taxi_zones.shp         # TLC taxi zone shapefile (+ .dbf/.shx/.prj)
  nyc_pluto_26v1_csv/pluto_26v1.csv # DCP PLUTO (only for plot_pluto_landuse.py)
```

All TLC files are available from https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page.

`code/pipeline.py` holds the shared graph construction and spectral clustering
code used by the extended-analysis scripts listed below.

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
- `images/generate_allday_min_activity_sensitivity_images.py` — minimum-activity sensitivity maps without legends; the paper adds one shared legend per figure (copy to `overleaf/images/` with the `_sensitivity.png` suffix).
- `images/plot_k_selection.py` — eigenvalue, modularity, and silhouette diagnostics for choosing `k`.
- `images/generate_temporal_seasonal_clusters.py` — partitions for time-of-day subsets and July 2025, compared with the January all-day reference.

## Current table/support scripts

- `tables/table_all_day_k2_cluster_traffic.py` — outgoing, incoming, and intracluster movement for the all-day `k=2` split.
- `tables/calculate_all_day_k4_borough_ari_nmi.py` — all-day `k=4` ARI/NMI against borough labels.
- `tables/table_all_day_k5_business_cluster_support.py` — PLUTO business-share support for the `k=5` business cluster.
- `tables/table_all_day_k6_airport_cluster_shares.py` — airport-related ride shares by `k=6` cluster, with and without the airport zones.
- `tables/table_all_day_k7_south_brooklyn_support.py` — movement and residential-share support for the southern Brooklyn `k=7` cluster.
- `tables/table_all_day_method_comparison.py` — spectral vs. raw-count spectral, Louvain, and geographic k-means baselines.
- `tables/table_all_day_distance_corrected.py` — spectral partitions after removing a fitted gravity-model distance decay.
- `tables/table_congestion_pricing_comparison.py` — partitions for January 2024, before congestion pricing, compared with January 2025; also writes the 2024 maps.
- `tables/table_all_day_random_seed_robustness.py` — random-seed robustness; the paper now reports its numbers in the text instead of as a table.

## Paper diff

- `paper_diff/make_diff.sh` — builds `overleaf/sn-article-diff-revision.pdf`, the paper marked up against the reviewed version `a6b1eaf` (new text blue, deleted text red, replaced text blue only). Pass another git ref as the first argument to compare against a different version. Requires `latexdiff` and `latexmk`.
- `paper_diff/match_float_order.py` — used by `make_diff.sh`: puts figures and tables back at their positions in the base version before diffing, so that moved floats do not show up as deleted and re-added text.
