# Spectral clustering paper repository

This repository contains the paper, Overleaf-ready LaTeX source, and reproducibility code for the NYC taxi-flow spectral clustering analysis.

## Quick orientation

- `spectral/overleaf/sn-article.pdf` — compiled PDF of the current paper draft.
- `spectral/overleaf/` — Overleaf-ready LaTeX project.
- `spectral/code/` — Python scripts used to generate figures, tables, and validation outputs.
- `spectral/data/` — local input data folder. This folder is kept in git with `.gitkeep`, but the actual data files are ignored because they are large.

## Overleaf project

The folder below can be uploaded directly to Overleaf:

```text
spectral/overleaf/
```

It is organized as:

```text
spectral/overleaf/
  sn-article.tex
  sn-jnl.cls
  sn-*.bst
  sn-bibliography.bib
  images/
  tables/
```

The paper imports tables from `tables/` and images from `images/`, so coauthors should edit `sn-article.tex` inside this folder.

## Data setup for reproducing results

The data folder can be downloaded from Google Drive:

```text
https://drive.google.com/drive/folders/1j7f6mE_eB-ofWsE8Pb69IJc0hbwjHt7B?usp=sharing
```

After downloading, place/copy the contents into:

```text
spectral/data/
```

Expected structure:

```text
spectral/data/
  yellow_tripdata_2025-01.parquet
  taxi_zone_lookup.csv
  taxi_zones/
    taxi_zones.shp
    taxi_zones.shx
    taxi_zones.dbf
    taxi_zones.prj
    taxi_zones.cpg
  nyc_pluto_26v1_csv/
    pluto_26v1.csv
    pluto_readme.pdf
    pluto_datadictionary.pdf
  Current_Liquor_Authority_Active_Licenses_20260721.csv
```

The data sources are public:

- NYC TLC yellow taxi trip records
- NYC TLC taxi zone shapefile and lookup table
- NYC Department of City Planning PLUTO / MapPLUTO
- New York State Liquor Authority active license records

## Reproducing tables

Table-generation scripts are in:

```text
spectral/code/tables/
```

Run all table scripts from the repository root with:

```bash
for f in spectral/code/tables/table_*.py; do .venv/bin/python "$f"; done
```

Generated table CSV/TeX files are written to `spectral/code/tables/outputs/` and are intentionally gitignored.

## Reproducing images and analysis outputs

Figure and analysis scripts are in:

```text
spectral/code/images/
```

Most scripts write outputs to generated-results folders under `spectral/code/results/`. Final paper images used by the Overleaf project are stored in `spectral/overleaf/images/`.
