# Paper table generators

This folder contains one Python script per reproducible paper table or numeric paragraph support item.

Each script reads source data from `spectral/data/` and generated analysis results from:

```text
spectral/code/results/
```

Each table script writes CSV and LaTeX versions to:

```text
spectral/code/tables/outputs/
```

The table files actually imported by the paper live in:

```text
spectral/overleaf/tables/
```

## Run all table scripts

From the repository root:

```bash
for f in code/tables/table_*.py; do .venv/bin/python "$f"; done
.venv/bin/python code/tables/calculate_all_day_k4_borough_ari_nmi.py
```

## Scripts

- `table_all_day_k2_cluster_traffic.py` — outgoing, incoming, and intracluster movement for the all-day `k=2` split.
- `calculate_all_day_k4_borough_ari_nmi.py` — all-day `k=4` ARI/NMI against borough labels, with undefined borough labels assigned to Staten Island.
- `table_all_day_k5_business_cluster_support.py` — PLUTO business-share support for the all-day `k=5` business-oriented Manhattan cluster.
- `table_all_day_k6_airport_cluster_shares.py` — airport-related ride share by all-day `k=6` cluster.
- `table_all_day_k7_south_brooklyn_support.py` — residential-share and movement support for the all-day `k=7` southern Brooklyn cluster.
- `table_all_day_method_comparison.py` — modularity, normalized cut, and ARI/NMI of the spectral partition and three baselines (requires `networkx`).
- `table_all_day_distance_corrected.py` — agreement between the original and distance-deflated spectral partitions.
- `table_congestion_pricing_comparison.py` — agreement between January 2024 (before congestion pricing) and January 2025 partitions.

The k-selection and temporal/seasonal tables are written by `code/images/plot_k_selection.py` and `code/images/generate_temporal_seasonal_clusters.py`, which also produce the corresponding figures.
