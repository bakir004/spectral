# Paper table generators

This folder contains one Python script per paper table. Each script reads the corresponding analysis output CSV, formats the table used in the paper, and writes both CSV and LaTeX versions to `outputs/`.

Run all tables from the repository root with:

```bash
for f in naucni/spectral/code/tables/table_*.py; do .venv/bin/python "$f"; done
```

Scripts:

- `table_ari_nmi_boroughs.py`  
  Generates the borough-agreement ARI/NMI table.

- `table_nightlife_k7_flow_matrix.py`  
  Generates the non-airport nightlife `k=7` inter-cluster flow matrix.

- `table_nightlife_k7_core_exchange.py`  
  Generates the table showing that clusters 2, 3, 5, and 6 mostly exchange traffic with each other.

- `table_nightlife_k7_liquor_validation.py`  
  Generates the nightlife-license validation table for the `k=7` nighttime clusters.
