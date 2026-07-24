# Analysis conclusions so far

This document summarizes the conclusions supported by the generated analyses, with file/data references.

## 1. Morning commute, k=7: business/employment attractor structure

**Main conclusion:** the k=7 morning commute clustering reveals a clear functional separation between a central business/employment attractor and surrounding source regions.

**Evidence:**

- Cluster image: `time_window_k7_clusters_min100/taxi_flow_clusters_morning_commute_k7_min100.png`
- Movement report: `time_window_k7_clusters_min100/morning_k7_cluster_movement_report.md`
- Movement matrix: `time_window_k7_clusters_min100/morning_k7_cluster_movement_matrix.csv`
- Cluster summary: `time_window_k7_clusters_min100/morning_k7_cluster_identity_summary.csv`

**Key numbers:**

- Cluster 3 is the dominant morning destination:
  - incoming external rides: `89,670`
  - outgoing external rides: `40,938`
  - net influx: `+48,732`
- Cluster 3 contains zones such as Midtown Center, Midtown East, Penn Station/Madison Sq West, Murray Hill, Times Sq/Theatre District, Midtown North, East Chelsea, and Union Sq.
- The largest external movement is from Cluster 6 to Cluster 3:
  - `6 → 3 = 75,117`
  - `3 → 6 = 33,959`

**Interpretation:** Cluster 3 functions as a morning employment/business destination. Cluster 6 and other negative-net clusters act as source/exchange regions feeding the central business core.

## 2. Morning commute, k=7: PLUTO business validation

**Main conclusion:** the high-influx morning cluster is also the most business/commercial-heavy cluster according to PLUTO land-use data.

**Evidence:**

- Script: `analyze_morning_k7_pluto_business_ratio.py`
- Business ratio table: `time_window_k7_clusters_min100/morning_k7_pluto_business_ratio_by_cluster.csv`
- Correlation table: `time_window_k7_clusters_min100/morning_k7_pluto_business_influx_correlation.csv`
- Report: `time_window_k7_clusters_min100/morning_k7_pluto_business_ratio_report.md`
- PLUTO zone data source: `pluto_landuse_analysis/pluto_landuse_by_taxi_zone.csv`

**Key numbers for Cluster 3:**

- incoming external rides: `89,670`
- net influx: `+48,732`
- business share of functional area: `0.564`
- business-to-nonbusiness ratio: `1.291`
- business dominance vs residential: `0.612`
- business area: `628,112,744`
- residential area: `397,402,293`

**Correlation evidence across k=7 clusters:**

- incoming external vs business share of functional area:
  - Pearson: `0.921`
  - Spearman: `0.750`
- incoming external vs business-to-nonbusiness ratio:
  - Pearson: `0.923`
  - Spearman: `0.750`

**Interpretation:** morning taxi influx is strongly associated with business/commercial land-use intensity, supporting the interpretation that the clustering identifies an employment center rather than an arbitrary spatial partition.

## 3. Morning commute, k=8: finer Manhattan substructure

**Main conclusion:** k=8 splits the central Manhattan morning core into two strongly interacting central clusters, while k=7 merges the main business attractor more cleanly.

**Evidence:**

- Cluster image: `time_window_k8_clusters_min100/taxi_flow_clusters_morning_commute_k8_min100.png`
- Movement report: `time_window_k8_clusters_min100/morning_k8_cluster_movement_report.md`
- Movement matrix: `time_window_k8_clusters_min100/morning_k8_cluster_movement_matrix.csv`
- Cluster summary: `time_window_k8_clusters_min100/morning_k8_cluster_identity_summary.csv`

**Key numbers:**

- Cluster 4 is the strongest k=8 morning destination:
  - incoming external: `74,868`
  - outgoing external: `56,620`
  - net influx: `+18,248`
- Cluster 7 is very large and internally active:
  - incoming total: `179,802`
  - outgoing total: `181,112`
  - internal movement: `108,507`
- Biggest external movements:
  - `7 → 4 = 56,438`
  - `4 → 7 = 48,269`

**Interpretation:** k=8 reveals functional substructure inside Manhattan. It does not simply reproduce administrative Manhattan as one unit; it separates central subregions with strong reciprocal morning movement.

## 4. Nightlife, k=7: liquor-license validation

**Main conclusion:** nightlife k=7 reveals Manhattan nightlife/entertainment clusters that are externally validated by liquor-license concentration.

**Evidence:**

- Cluster image: `time_window_k7_clusters_min100/taxi_flow_clusters_nightlife_k7_min100.png`
- Movement report: `time_window_k7_clusters_min100/nightlife_k7_cluster_movement_report.md`
- Liquor validation report: `time_window_k7_clusters_min100/nightlife_k7_liquor_validation_report.md`
- Liquor by cluster table: `time_window_k7_clusters_min100/nightlife_k7_liquor_by_cluster.csv`
- Liquor correlation table: `time_window_k7_clusters_min100/nightlife_k7_liquor_cluster_correlation.csv`
- Liquor source zone counts: `liquor_license_analysis/liquor_license_counts_by_taxi_zone.csv`

**Nightlife time window used:** pickup hours `[20, 21, 22, 23, 0, 1, 2, 3]`, i.e. 8 PM through 3:59 AM.

**Key numbers:**

- Cluster 2 has the highest nightlife-license concentration:
  - nightlife licenses: `4,700`
  - nightlife licenses per zone: `138.24`
  - internal nightlife taxi movement: `306,641`
  - top zones include East Village, Midtown South, Lower East Side, West Village, Union Sq, Penn Station/Madison Sq West, West Chelsea/Hudson Yards, East Chelsea.
- Cluster 6 is also a major nightlife/tourism/entertainment destination:
  - nightlife licenses: `2,813`
  - nightlife licenses per zone: `97.00`
  - net influx: `+47,374`
  - top zones include Times Sq/Theatre District, Midtown Center, Clinton East, Midtown North, Lincoln Square East, Upper West Side South.
- Biggest external nightlife movements:
  - `2 → 6 = 148,026`
  - `6 → 2 = 111,571`

**Interpretation:** Cluster 2 appears to be a highly self-contained nightlife core, while Cluster 6 appears to be a nightlife/tourism destination with strong net inflow. Liquor-license concentration supports the functional interpretation.

## 5. Airport analysis, all-day k=7: JFK catchment is clear, LGA is mixed

**Main conclusion:** airport validation shows an asymmetric airport influence pattern. JFK has a clear surrounding catchment, while LaGuardia's surrounding cluster is mixed and still strongly affected by JFK.

**Evidence:**

- All-day k=7 cluster image: `all_day_k7_clusters_min100/taxi_flow_clusters_all_day_k7_min100.png`
- All-day k=7 labels: `all_day_k7_clusters_min100/taxi_flow_clusters_all_day_k7_min100_labels.csv`
- Airport influence report: `all_day_k7_clusters_min100/all_day_k7_airport_influence_report.md`
- Zone influence table: `all_day_k7_clusters_min100/all_day_k7_airport_zone_influence.csv`
- Cluster influence summary: `all_day_k7_clusters_min100/all_day_k7_airport_cluster_influence_summary.csv`

**Airport clusters found:**

- JFK Airport, LocationID `132`: cluster `1`
- LaGuardia Airport, LocationID `138`: cluster `4`

**Key numbers, excluding the airport zones themselves:**

- JFK cluster:
  - JFK-related rides: `18,597`
  - LGA-related rides: `2,958`
  - JFK share: `0.863`
  - matching non-airport zones: `33 / 33`
- LGA cluster:
  - JFK-related rides: `11,840`
  - LGA-related rides: `7,590`
  - JFK share: `0.609`
  - LGA share: `0.391`
  - matching non-airport zones: `10 / 28`

**Interpretation:** the JFK cluster is strongly JFK-dominant and supports a clear JFK catchment-area interpretation. The LaGuardia cluster is not LaGuardia-dominant; it is better interpreted as a mixed airport-access or transition region. Therefore, the data does **not** support the claim that JFK and LGA each form clean symmetric catchments. It supports an asymmetric claim: JFK has a stronger and broader taxi-flow catchment, while LaGuardia influence overlaps with JFK and broader Queens mobility.

## 6. Airport ratios for all zones

**Main conclusion:** ratio alone is not sufficient; airport validation should separate volume, dependence, and dominance.

**Evidence:**

- All-zone airport ratios: `all_day_k7_clusters_min100/all_day_k7_airport_ratios_all_zones.csv`
- Cluster airport ratios: `all_day_k7_clusters_min100/all_day_k7_airport_ratios_by_cluster.csv`
- All-zone airport ratio report: `all_day_k7_clusters_min100/all_day_k7_airport_ratios_all_zones_report.md`

**Metrics used:**

- airport volume: `JFK + LGA rides touching zone`
- airport dependence: `(JFK + LGA rides touching zone) / all rides touching zone`
- JFK share among airport rides: `JFK / (JFK + LGA)`
- LGA share among airport rides: `LGA / (JFK + LGA)`
- dominance log ratio: `log10((JFK rides + 1) / (LGA rides + 1))`

**Important result:** the airport clusters are not necessarily the clusters with the highest aggregate airport-related ratio of all rides. Cluster-level airport-ratio ranking showed:

- cluster 3: airport ratio of all rides `0.206`
- cluster 6: `0.186`
- cluster 5: `0.131`
- JFK cluster 1: `0.117`
- LGA cluster 4: `0.110`

**Interpretation:** airport-relatedness can be measured in several different ways. Some zones/clusters may have high airport dependence even if they do not contain an airport. Therefore, airport analysis is best framed as influence/catchment analysis, not simply airport-zone membership.

## 7. Airport influence maps

**Main conclusion:** separate airport influence maps are better than a single red-vs-blue dominance map, especially because LaGuardia dominance is weak/diffuse and many zones collapse to zero in a clipped dominance map.

**Evidence/images:**

Initial separate influence-share maps:

- `all_day_k7_clusters_min100/all_day_jfk_zone_of_influence_share.png`
- `all_day_k7_clusters_min100/all_day_lga_zone_of_influence_share.png`

Improved airport validation maps:

- airport volume: `all_day_k7_clusters_min100/all_day_airport_volume_jfk_lga_log.png`
- airport dependence: `all_day_k7_clusters_min100/all_day_airport_dependence_ratio.png`
- JFK dominance log ratio: `all_day_k7_clusters_min100/all_day_jfk_dominance_log_ratio_by_zone.png`
- LGA dominance log ratio: `all_day_k7_clusters_min100/all_day_lga_dominance_log_ratio_by_zone.png`
- JFK share of airport rides: `all_day_k7_clusters_min100/all_day_jfk_share_of_airport_rides_by_zone.png`
- LGA share of airport rides: `all_day_k7_clusters_min100/all_day_lga_share_of_airport_rides_by_zone.png`
- JFK volume: `all_day_k7_clusters_min100/all_day_jfk_volume_log_by_zone.png`
- LGA volume: `all_day_k7_clusters_min100/all_day_lga_volume_log_by_zone.png`

Map-generation script:

- `plot_allday_airport_volume_dependence_dominance.py`

**Interpretation:** use volume maps to show where airport traffic is large, dependence maps to show where airport traffic is important relative to local taxi activity, and share/dominance maps to show JFK-vs-LGA preference.

## 8. All-day k=6 quick comparison

**Evidence:**

- k=6 all-day image: `all_day_k6_clusters_min100/taxi_flow_clusters_all_day_k6_min100.png`
- labels: `all_day_k6_clusters_min100/taxi_flow_clusters_all_day_k6_min100_labels.csv`
- summary: `all_day_k6_clusters_min100/all_day_k6_clustering_summary.csv`
- script: `generate_allday_k6_cluster_image.py`

**Reported statistics:**

- ARI vs boroughs on active zones: `0.4673`
- NMI vs boroughs on active zones: `0.6496`

**Interpretation:** k=6 is available for visual comparison. Since ARI/NMI vs boroughs are lower than all-day k=7, it may deviate more from administrative borough structure, but visual/functional validation would be needed before preferring it.

## Overall paper-level synthesis

The analyses support the broader paper argument that spectral clustering can expose mobility-defined functional regions rather than merely reproducing administrative boundaries.

Supported examples:

1. **Morning commute/business:** a central Manhattan employment attractor has strong net morning influx and high PLUTO business/commercial intensity.
2. **Nightlife:** nighttime clusters correspond to liquor-license/nightlife-license concentrations and strong self-contained nighttime taxi movement.
3. **Airport influence:** JFK forms a clear taxi-flow catchment, while LaGuardia influence is more diffuse and overlapping, showing fuzzy functional boundaries rather than clean administrative ones.

Important caveat:

The validations do not prove that every cluster has a single clean semantic meaning. They support a more careful claim: selected clusters and aggregate metrics demonstrate that the clustering captures functional mobility structure beyond administrative geography.
