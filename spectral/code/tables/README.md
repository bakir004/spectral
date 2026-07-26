# Paper table generators

This folder contains one Python script per reproducible paper table.

Each script reads analysis-output CSV files from the relevant `spectral/` analysis folders, formats the table used in the paper, and writes both CSV and LaTeX versions to:

```text
spectral/code/tables/outputs/
```

The `outputs/` folder is gitignored. The table files actually imported by the paper live in:

```text
spectral/overleaf/tables/
```

## Run all table scripts

From the repository root:

```bash
for f in spectral/code/tables/table_*.py; do .venv/bin/python "$f"; done
```

## Scripts

- `table_ari_nmi_boroughs.py` — borough-agreement ARI/NMI table.
- `table_nightlife_k7_flow_matrix.py` — non-airport nightlife `k=7` inter-cluster flow matrix.
- `table_nightlife_k7_core_exchange.py` — exchange among the main nightlife clusters 2, 3, 5, and 6.
- `table_nightlife_k7_liquor_validation.py` — nightlife-license validation table for the `k=7` nighttime clusters.
