# Reproducibility code

This folder contains only the scripts still relevant to the current paper draft.

## Folder structure

```text
spectral/code/
  images/   # scripts for paper figures and figure-related analyses
  tables/   # one script per reproducible paper table
```

Input data should be placed in:

```text
spectral/data/
```

See the repository-level `README.md` for the required data-folder structure and Google Drive link.

## Current figure/analysis scripts

- `cluster_taxi_zones_all_times_k234.py` — all-day `k=2,3,4` borough-comparison cluster maps.
- `plot_boroughs_rose_pine.py` — borough reference map.
- `analyze_nightlife_k7_clusters_and_liquor.py` — nightlife `k=7` cluster map, movement tables, and liquor-license validation.
- `analyze_nightlife_k7_core_cluster_exchange.py` — exchange among nightlife clusters 2, 3, 5, and 6.
- `plot_liquor_license_data.py` — liquor-license heatmap.
- `analyze_morning_k7_cluster_movements.py` — morning commute `k=7` cluster map and flow matrix.
- `analyze_morning_k7_pluto_business_ratio.py` — morning commute/business-land-use validation.
- `plot_pluto_landuse.py` — PLUTO land-use maps, including business-share heatmap.
- `plot_tax_lot_dominance_rose_pine.py` — dominant PLUTO tax-lot function map.
- `generate_allday_k7_cluster_image.py` — all-day `k=7` cluster map.
- `generate_allday_k6_cluster_image.py` — all-day `k=6` diagnostic airport-boundary map.
- `analyze_allday_k7_airport_ratios_all_zones.py` — airport-related ride ratios by zone.
- `plot_allday_airport_volume_dependence_dominance.py` — JFK/LGA airport-share maps used for airport validation.
- `select_k_combined_score.py` — all-day `k` selection score over the interpretable range.

Older exploratory scripts, including unused hourly and `k=8` scripts, have been removed from this cleaned handoff version.
