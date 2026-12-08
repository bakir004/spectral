# Functional regions of New York City from taxi flows

Code and manuscript for *Functional regions of New York City from taxi flows: a multi-resolution spectral clustering analysis* (Bakir Činjarević, Kenan Šehić).

Every figure, table, and number in the paper can be regenerated from the public raw data with one script.

## Layout

```text
spectral/
  code/
    figures/         # one script per figure:  figNN_*.py -> overleaf/images/figNN*.png
    tables/          # one script per table:   tabNN_*.py -> overleaf/tables/tabNN_*.tex
    numbers/         # numbers quoted in the text
    common/          # shared graph construction, spectral clustering, and map drawing
    run_all.sh       # runs everything and compiles the manuscripts
    requirements.txt
  data/              # raw input data (not in git, see below)
  overleaf/
    sn-article.tex   # paper (Springer Nature template), compiled to sn-article.pdf
    images/ tables/  # figures and tables used by the paper, written by the code
    wiley/           # Transactions in GIS (Wiley) submission version and cover letter
```

## Data

All inputs are public. The whole data folder can be downloaded from Google Drive:

https://drive.google.com/drive/folders/1j7f6mE_eB-ofWsE8Pb69IJc0hbwjHt7B?usp=sharing

Place its contents in `spectral/data/` (see `spectral/data/README.md` for a step-by-step guide):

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

`run_all.sh` writes every figure to `overleaf/images/` and every table to `overleaf/tables/` under the names the manuscripts use, prints the numbers quoted in the text, copies the figures and tables into `overleaf/wiley/`, and compiles the manuscripts if [tectonic](https://tectonic-typesetting.github.io) is installed. Otherwise, upload `spectral/overleaf/` to Overleaf. The whole run takes a few minutes. See `spectral/code/README.md` for which script produces which figure, table, and number.

Tested with Python 3.12 and the versions pinned in `code/requirements.txt`.
