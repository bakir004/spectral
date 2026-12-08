# Functional regions of New York City from taxi flows

Code and manuscript for *Functional regions of New York City from taxi flows: a multi-resolution spectral clustering analysis* (Bakir Činjarević, Kenan Šehić).

Every figure, table, and number in the paper can be regenerated from the public raw data with one script.

## Layout

```text
spectral/
  code/
    pipeline.py      # graph construction and spectral clustering shared by the scripts
    images/          # one script per figure (some also write a table)
    tables/          # one script per table, plus in-text numbers
    run_all.sh       # runs everything in order and copies outputs into overleaf/
    requirements.txt
  data/              # raw input data (not in git, see below)
  overleaf/
    sn-article.tex   # paper (Springer Nature template), compiled to sn-article.pdf
    images/ tables/  # figures and tables used by the paper, written by run_all.sh
    wiley/           # Transactions in GIS (Wiley) submission version and cover letter
```

## Data

All inputs are public. Place them in `spectral/data/`:

```text
spectral/data/
  yellow_tripdata_2025-01.parquet   # main analysis
  yellow_tripdata_2025-07.parquet   # seasonal check
  yellow_tripdata_2024-01.parquet   # before congestion pricing
  taxi_zone_lookup.csv
  taxi_zones/taxi_zones.shp (+ .shx .dbf .prj .cpg)
  nyc_pluto_26v1_csv/pluto_26v1.csv
```

- Trip records, taxi-zone shapefile, and lookup table: NYC Taxi and Limousine Commission, https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page. The monthly files can also be fetched directly, e.g. `https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2025-01.parquet`.
- PLUTO 26v1: NYC Department of City Planning, https://www.nyc.gov/site/planning/data-maps/open-data/dwn-pluto-mappluto.page.

## Reproducing the paper

From the `spectral/` folder:

```bash
python3 -m venv .venv && .venv/bin/pip install -r code/requirements.txt
PYTHON=.venv/bin/python bash code/run_all.sh
```

`run_all.sh` writes intermediate outputs to `code/results/` and `code/tables/outputs/` (both gitignored), copies the paper's figures and tables into `overleaf/images/`, `overleaf/tables/`, and `overleaf/wiley/`, and compiles the manuscripts if [tectonic](https://tectonic-typesetting.github.io) is installed. Otherwise, upload `spectral/overleaf/` to Overleaf. The whole run takes a few minutes.

Tested with Python 3.12 and the versions pinned in `code/requirements.txt`.
