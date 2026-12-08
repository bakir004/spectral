# Data

The raw data is not stored in git because it is too large. Download it and put the files in this folder (`spectral/data/`).

## Option 1: Google Drive (everything at once)

Download the whole folder from

https://drive.google.com/drive/folders/1j7f6mE_eB-ofWsE8Pb69IJc0hbwjHt7B?usp=sharing

and copy its contents here, so that the layout matches the one below.

## Option 2: official sources

| File | Used for | Source |
|---|---|---|
| `yellow_tripdata_2025-01.parquet` | main analysis (January 2025) | NYC TLC trip records |
| `yellow_tripdata_2025-07.parquet` | seasonal check (July 2025) | NYC TLC trip records |
| `yellow_tripdata_2024-01.parquet` | before congestion pricing (January 2024) | NYC TLC trip records |
| `taxi_zone_lookup.csv` | zone names and boroughs | NYC TLC |
| `taxi_zones/` | taxi-zone shapefile (`.shp`, `.shx`, `.dbf`, `.prj`, `.cpg`) | NYC TLC |
| `nyc_pluto_26v1_csv/pluto_26v1.csv` | land use per taxi zone | NYC Department of City Planning, PLUTO 26v1 |

- NYC Taxi and Limousine Commission: https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page. The monthly trip files can also be downloaded directly, e.g. `https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2025-01.parquet` (change the month in the name for the other two). The zone lookup table and the shapefile are on the same page, under "Taxi Zone Maps and Lookup Tables".
- PLUTO 26v1: https://www.nyc.gov/site/planning/data-maps/open-data/dwn-pluto-mappluto.page (CSV version).

## Expected layout

```text
spectral/data/
  README.md
  yellow_tripdata_2025-01.parquet
  yellow_tripdata_2025-07.parquet
  yellow_tripdata_2024-01.parquet
  taxi_zone_lookup.csv
  taxi_zones/
    taxi_zones.shp  taxi_zones.shx  taxi_zones.dbf  taxi_zones.prj  taxi_zones.cpg
  nyc_pluto_26v1_csv/
    pluto_26v1.csv
```

`code/run_all.sh` checks that these files exist before it starts. Any other files in this folder are ignored by the code.

Then, from the `spectral/` folder:

```bash
python3 -m venv .venv && .venv/bin/pip install -r code/requirements.txt
PYTHON=.venv/bin/python bash code/run_all.sh
```
