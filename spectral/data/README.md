# Data

The data used in the paper is not included in this repository. All of it is public. Download the files below from their original sources and place them in this folder (`spectral/data/`).

## Sources

| File | Used for | Source |
|---|---|---|
| `yellow_tripdata_2025-01.parquet` | main analysis (January 2025) | NYC Taxi and Limousine Commission, yellow taxi trip records |
| `yellow_tripdata_2025-07.parquet` | seasonal comparison (July 2025) | NYC Taxi and Limousine Commission, yellow taxi trip records |
| `yellow_tripdata_2024-01.parquet` | before congestion pricing (January 2024) | NYC Taxi and Limousine Commission, yellow taxi trip records |
| `taxi_zone_lookup.csv` | zone names and boroughs | NYC Taxi and Limousine Commission, taxi zone lookup table |
| `taxi_zones/` | taxi-zone boundaries (shapefile) | NYC Taxi and Limousine Commission, taxi zone shapefile |
| `nyc_pluto_26v1_csv/pluto_26v1.csv` | land use per taxi zone | NYC Department of City Planning, PLUTO release 26v1 (CSV) |

- Trip records, taxi zone lookup table, and taxi zone shapefile: https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page. Download the Yellow Taxi Trip Records (Parquet) for the three months above; the lookup table and the shapefile are under "Taxi Zone Maps and Lookup Tables".
- PLUTO: https://www.nyc.gov/site/planning/data-maps/open-data/dwn-pluto-mappluto.page. Download release 26v1 in CSV format.

Keep the original file names.

## Folder layout

After downloading, this folder should look like this:

```text
spectral/data/
  README.md
  yellow_tripdata_2025-01.parquet
  yellow_tripdata_2025-07.parquet
  yellow_tripdata_2024-01.parquet
  taxi_zone_lookup.csv
  taxi_zones/
    taxi_zones.shp
    taxi_zones.shx
    taxi_zones.dbf
    taxi_zones.prj
    taxi_zones.cpg
  nyc_pluto_26v1_csv/
    pluto_26v1.csv
```

The taxi-zone shapefile download is a zip archive; extract it into `taxi_zones/`. The PLUTO download is also a zip archive; extract it into `nyc_pluto_26v1_csv/`.
