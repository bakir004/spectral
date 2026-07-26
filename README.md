# Scientific paper repository

This repository contains the spectral-clustering paper and the supporting code used to generate its figures and tables.

## Data folder setup

The analysis scripts expect the input datasets to be placed in:

```text
spectral/data/
```

This folder is intentionally ignored by git because it contains large local data files. To reproduce the analysis, create or copy the folder with the following structure:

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

Optional PLUTO geodatabase files can also be kept in:

```text
spectral/data/nyc_mappluto_26v1_fgdb/
```

## Data sources

The expected files come from public NYC/New York State datasets:

- NYC TLC yellow taxi trip records: `yellow_tripdata_2025-01.parquet`
- NYC TLC taxi zone shapefile and lookup table
- NYC Department of City Planning PLUTO / MapPLUTO data
- New York State Liquor Authority active license records

## Running code

Figure and analysis scripts are in:

```text
spectral/code/images/
```

Table-generation scripts are in:

```text
spectral/code/tables/
```

For example, to regenerate paper table outputs:

```bash
for f in spectral/code/tables/table_*.py; do .venv/bin/python "$f"; done
```

The Overleaf-ready paper files are in:

```text
spectral/overleaf/
```
