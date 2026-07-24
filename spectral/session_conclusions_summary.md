# Session conclusions summary

This file summarizes the main conclusions, generated artifacts, and interpretation decisions from the taxi-flow spectral clustering work.

## Core paper framing

The central claim is that spectral clustering of taxi-flow graphs should be interpreted as revealing **functional urban areas**, not administrative areas. Clusters group taxi zones according to mobility-flow relationships, so they may cross borough boundaries or assign geographically unexpected zones together when their taxi-flow behavior is similar.

A useful phrasing:

> The goal is not to recover boroughs. The goal is to expose mobility-based functional regions. Deviations from administrative boundaries are not necessarily errors; they can be the most informative part of the result.

## Basic spectral graph theory section

Added a concise background section to `naucni/spectral/sn-article.tex` explaining:

- weighted graph representation of taxi zones,
- adjacency/similarity matrix `W`,
- degree matrix `D`,
- unnormalized and normalized graph Laplacians,
- Laplacian quadratic form,
- small eigenvalues/eigenvectors and Fiedler-vector intuition,
- spectral embedding and final k-means step,
- why clusters can be interpreted as functional areas.

## All-day k=2,3,4 clustering

Script:

```text
naucni/spectral/cluster_taxi_zones_all_times_k234.py
```

Generated root/working images originally in:

```text
naucni/spectral/all_times_k234_clusters_min100/
```

Important generated files:

```text
taxi_flow_clusters_all_times_k2_min100.png
taxi_flow_clusters_all_times_k3_min100.png
taxi_flow_clusters_all_times_k4_min100.png
all_times_k234_min100_summary.csv
```

Settings:

- all January 2025 trips aggregated across all hours,
- `MIN_ACTIVITY = 100`,
- Rose Pine-style colors,
- no plot titles.

ARI/NMI against borough labels, active zones only:

| k | ARI | NMI |
|---:|---:|---:|
| 2 | 0.3432 | 0.5374 |
| 3 | 0.6415 | 0.7787 |
| 4 | 0.8164 | 0.7952 |

Active-zone borough counts:

- Bronx: 39
- Brooklyn: 60
- EWR: 1
- Manhattan: 66
- Queens: 63
- Staten Island: 1

Important interpretation: Staten Island is mostly below threshold, so borough comparison is active-zone-only and not a full five-borough evaluation.

Conclusion: agreement with boroughs improves as k increases, but the match is not perfect. This supports the functional-area framing.

## Time-window clustering

Created scripts:

```text
naucni/spectral/cluster_taxi_zones_time_windows_k4.py
naucni/spectral/cluster_taxi_zones_time_windows_k8.py
```

Time windows used:

- morning commute: 06:00--09:00
- midday/daytime: 10:00--15:00
- evening commute: 16:00--19:00
- nightlife: 20:00--03:00
- late night: 00:00--04:00

Generated k=4 images in:

```text
naucni/spectral/time_window_k4_clusters_min100/
```

Generated k=8 images in:

```text
naucni/spectral/time_window_k8_clusters_min100/
```

Important k=8 image files:

```text
taxi_flow_clusters_morning_commute_k8_min100.png
taxi_flow_clusters_midday_k8_min100.png
taxi_flow_clusters_evening_commute_k8_min100.png
taxi_flow_clusters_nightlife_k8_min100.png
taxi_flow_clusters_late_night_k8_min100.png
```

Copied some exact filenames to `naucni/spectral/` root for LaTeX inclusion:

```text
taxi_flow_clusters_nightlife_k8_min100.png
taxi_flow_clusters_morning_commute_k8_min100.png
taxi_flow_clusters_midday_k8_min100.png
```

Important interpretation: k=8 clusters across times are not wildly different. Do **not** claim the maps reveal completely different spatial clusters. Better claim:

> The spatial support of clusters is relatively stable, suggesting persistent functional regions. What changes by time of day is the direction, intensity, and external meaning of flows between those regions.

Use examples:

- morning: business commute sink,
- midday: airport gateway behavior,
- nightlife: nightlife-license validation.

## Nightlife validation with liquor-license data

Relevant external data:

```text
naucni/spectral/liquor_license_analysis/liquor_license_counts_by_taxi_zone.csv
naucni/spectral/liquor_license_analysis/liquor_license_heatmap_by_taxi_zone.png
```

Copied root image for LaTeX:

```text
naucni/spectral/liquor_license_heatmap_by_taxi_zone.png
```

Report saved:

```text
naucni/spectral/time_window_k8_clusters_min100/nightlife_k8_liquor_correlation_report.md
```

CSV outputs:

```text
naucni/spectral/time_window_k8_clusters_min100/nightlife_k8_liquor_cluster_correlation.csv
naucni/spectral/time_window_k8_clusters_min100/nightlife_k8_liquor_by_cluster.csv
```

Overall active-zone averages:

- liquor licenses: 105.77 per active zone,
- nightlife-related licenses: 63.36 per active zone.

Selected cluster results for nightlife k=8:

| Cluster | Zones | Liquor mean | Liquor lift | Nightlife-license mean | Nightlife lift | Interpretation |
|---:|---:|---:|---:|---:|---:|---|
| 0 | 37 | 182.35 | 1.72x | 150.62 | 2.38x | strong nightlife cluster |
| 2 | 43 | 111.91 | 1.06x | 59.70 | 0.94x | localized Brooklyn nightlife pockets, not high overall |
| 6 | 29 | 106.52 | 1.01x | 53.72 | 0.85x | not nightlife-heavy overall |
| 7 | 25 | 115.48 | 1.09x | 77.36 | 1.22x | weak/secondary nightlife signal |

Main conclusion:

- Cluster 0 is strongly validated as nightlife-related.
- Cluster 7 has mild nightlife signal.
- Clusters 2 and 6 contain some nightlife-relevant zones but are not uniformly nightlife-dense.

Useful wording:

> Cluster 0 contains only 37 of 218 active zones but accounts for 40.4% of nightlife-related licenses and has a nightlife-license lift of 2.38x.

## Morning commute business validation

External land-use data:

```text
naucni/spectral/pluto_landuse_analysis/pluto_landuse_by_taxi_zone.csv
naucni/spectral/pluto_landuse_analysis/business_share_heatmap.png
```

Copied root image:

```text
naucni/spectral/business_share_heatmap.png
```

Business/office comparison files:

```text
naucni/spectral/time_window_k8_clusters_min100/morning_k8_business_by_cluster.csv
naucni/spectral/time_window_k8_clusters_min100/morning_k8_business_cluster_correlation.csv
```

Overall active-zone averages:

- business floor area: 8.03M sq ft per active zone,
- office floor area: 3.16M sq ft per active zone.

Selected morning k=8 business results:

| Cluster | Zones | Business mean | Business lift | Office mean | Office lift |
|---:|---:|---:|---:|---:|---:|
| 4 | 35 | 13.89M | 1.73x | 9.34M | 2.95x |
| 7 | 16 | 13.90M | 1.73x | 8.52M | 2.69x |
| 2 | 40 | 7.08M | 0.88x | 1.69M | 0.54x |
| 6 | 17 | 5.06M | 0.63x | 1.27M | 0.40x |

Interpretation:

- Morning clusters 4 and 7 are business-oriented.
- Cluster 4 is especially strong as a business commute sink.
- Cluster 7 is also business-heavy, including Midtown Center, Midtown East, Midtown North, etc.

## Morning commute divergence / directed flow

Code saved:

```text
naucni/spectral/analyze_morning_k8_commute_divergence.py
```

Outputs:

```text
naucni/spectral/time_window_k8_clusters_min100/morning_k8_intercluster_flow_matrix.csv
naucni/spectral/time_window_k8_clusters_min100/morning_k8_cluster_divergence.csv
naucni/spectral/time_window_k8_clusters_min100/morning_k8_intercluster_flows_long.csv
naucni/spectral/time_window_k8_clusters_min100/morning_k8_top_net_destination_zones.csv
```

Definition:

```text
net divergence = external incoming trips - external outgoing trips
```

Positive = net morning destination. Negative = net origin.

Divergence results:

| Cluster | External incoming | External outgoing | Net divergence | Interpretation |
|---:|---:|---:|---:|---|
| 0 | 2,084 | 3,587 | -1,503 | net origin |
| 1 | 17,885 | 23,529 | -5,644 | net origin |
| 2 | 7,221 | 7,779 | -558 | nearly balanced |
| 3 | 5,663 | 14,979 | -9,316 | strong net origin |
| 4 | 74,868 | 56,620 | +18,248 | strong net destination |
| 5 | 4,728 | 5,013 | -285 | nearly balanced |
| 6 | 1,728 | 1,360 | +368 | weak net destination |
| 7 | 71,295 | 72,605 | -1,310 | nearly balanced |

Largest directed inter-cluster flows:

| From | To | Trips |
|---:|---:|---:|
| 7 | 4 | 56,438 |
| 4 | 7 | 48,269 |
| 1 | 7 | 15,991 |
| 7 | 1 | 12,568 |
| 1 | 4 | 6,668 |
| 3 | 4 | 4,981 |
| 2 | 4 | 3,520 |

Interpretation:

- Cluster 4 is the clearest morning commute sink.
- Cluster 7 is high-volume and business-heavy but nearly balanced overall due to large exchange with cluster 4.
- Net between 7 and 4 is toward 4: `56,438 - 48,269 = 8,169`.

Top net destination zones:

- Midtown Center: +20,382
- West Chelsea/Hudson Yards: +9,491
- Midtown North: +6,565
- Midtown East: +5,763
- Union Square: +5,148
- East Chelsea: +4,657
- Times Sq/Theatre District: +4,633
- Kips Bay: +3,433

## Midday airport gateway analysis

Code saved:

```text
naucni/spectral/analyze_midday_k8_airport_flows.py
```

Outputs:

```text
naucni/spectral/time_window_k8_clusters_min100/midday_k8_airport_clusters.csv
naucni/spectral/time_window_k8_clusters_min100/midday_k8_airport_cluster_summary.csv
naucni/spectral/time_window_k8_clusters_min100/midday_k8_airport_directed_cluster_flows.csv
naucni/spectral/time_window_k8_clusters_min100/midday_k8_airport_top_zone_flows.csv
```

Airport cluster assignment for midday k=8:

| LocationID | Airport | Cluster | Midday activity |
|---:|---|---:|---:|
| 1 | Newark Airport | 7 | 3,238 |
| 132 | JFK Airport | 0 | 44,895 |
| 138 | LaGuardia Airport | 7 | 47,543 |

Important interpretation:

- LaGuardia is geographically in Queens but clusters with Manhattan business/visitor zones in cluster 7.
- JFK remains in cluster 0, a Queens-oriented airport/catchment cluster.
- This supports functional interpretation: two airports in/near the region are assigned according to mobility role, not merely geography.

LaGuardia cluster 7 includes high-activity Manhattan zones such as:

- Times Sq/Theatre District,
- Penn Station/Madison Sq West,
- Murray Hill,
- Union Sq,
- East Chelsea,
- Midtown South,
- West Chelsea/Hudson Yards,
- Garment District,
- TriBeCa/Civic Center,
- Battery Park City,
- World Trade Center.

JFK cluster 0 includes Queens zones such as:

- Jamaica,
- South Ozone Park,
- Baisley Park,
- Richmond Hill,
- Forest Hills,
- Elmhurst,
- Flushing,
- South Jamaica,
- Saint Albans,
- Springfield Gardens.

Directed airport-cluster flows:

| Airport | Other cluster | Airport -> cluster | Cluster -> airport | Net airport -> cluster |
|---|---:|---:|---:|---:|
| LaGuardia | 7 | 13,183 | 6,421 | 6,762 |
| LaGuardia | 2 | 9,740 | 6,011 | 3,729 |
| LaGuardia | 3 | 2,816 | 873 | 1,943 |
| LaGuardia | 1 | 3,208 | 124 | 3,084 |
| JFK | 7 | 12,952 | 5,919 | 7,033 |
| JFK | 2 | 6,005 | 3,636 | 2,369 |
| JFK | 1 | 5,278 | 175 | 5,103 |
| JFK | 0 | 4,796 | 431 | 4,365 |
| Newark | 7 | 3 | 1,987 | -1,984 |
| Newark | 2 | 0 | 1,049 | -1,049 |

Caution about validation:

Comparing airport clusters with airport flows from the same taxi dataset is internal interpretation, not independent validation. For real-world external support, use:

- Port Authority airport passenger statistics,
- airport access geography,
- LaGuardia's closer proximity to Midtown Manhattan,
- JFK AirTrain links to Jamaica/Howard Beach and its deeper Queens location,
- airport ground-access reports if available.

Good wording:

> The airport interpretation is supported externally by airport access geography, while the taxi-flow statistics explain the internal mechanism of the cluster assignment.

## Airport heatmaps

Script:

```text
naucni/spectral/generate_airport_jfk_lga_heatmaps.py
```

Outputs:

```text
naucni/spectral/airport_jfk_lga_heatmaps/
```

Generated heatmaps for:

- JFK,
- LaGuardia,
- JFK + LaGuardia combined,

for windows:

- all day,
- morning commute,
- midday,
- evening commute,
- nightlife,
- late night.

Each has:

- `airport_to_zone` heatmap,
- `zone_to_airport` heatmap.

The current version includes airport zones in the heatmaps. Earlier we briefly excluded airport-to-airport and airport self-loop trips, but the user requested restoring the previous version including airports.

Observation: in `zone_to_laguardia_heatmap_all_day.png`, JFK and LGA appear high because the dataset contains many airport-zone trips:

- JFK -> LaGuardia: 2,158 trips,
- LaGuardia -> LaGuardia: 1,723 trips.

This is not necessarily wrong, but it should not be overinterpreted. Airport zones are broad TLC zones and can include terminal/hotel/airport-area movements, airport transfers, and possible noisy records.

## Time-window pickup/dropoff heatmaps

Script:

```text
naucni/spectral/generate_time_window_pickup_dropoff_heatmaps.py
```

Outputs:

```text
naucni/spectral/time_window_heatmaps/
```

Files:

```text
pickup_heatmap_morning_commute.png
dropoff_heatmap_morning_commute.png
pickup_heatmap_midday.png
dropoff_heatmap_midday.png
pickup_heatmap_evening_commute.png
dropoff_heatmap_evening_commute.png
pickup_heatmap_nightlife.png
dropoff_heatmap_nightlife.png
pickup_heatmap_late_night.png
dropoff_heatmap_late_night.png
time_window_heatmap_summary.csv
```

## Paper image root references

For LaTeX in `naucni/spectral/sn-article.tex`, the user wants images referenced by exact filename in the root, not folder paths. Current copied root images include:

```text
liquor_license_heatmap_by_taxi_zone.png
taxi_flow_clusters_nightlife_k8_min100.png
business_share_heatmap.png
taxi_flow_clusters_morning_commute_k8_min100.png
taxi_flow_clusters_midday_k8_min100.png
```

Earlier all-day k=2,3,4 image references in the paper may still use folder paths:

```latex
all_times_k234_clusters_min100/taxi_flow_clusters_all_times_k2_min100.png
all_times_k234_clusters_min100/taxi_flow_clusters_all_times_k3_min100.png
all_times_k234_clusters_min100/taxi_flow_clusters_all_times_k4_min100.png
```

If needed, copy those images to root and update references.

## Important methodological note

For external validation:

- Liquor-license data and PLUTO land-use data are independent external datasets.
- Airport flow tables computed from TLC taxi data are internal explanations of the clustering mechanism, not independent validation.
- External airport support should come from real-world airport geography, Port Authority statistics, or airport ground-access reports.
