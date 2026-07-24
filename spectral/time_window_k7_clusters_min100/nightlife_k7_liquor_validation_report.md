# Nightlife k=7 liquor-license validation

Liquor-license counts are aggregated from taxi zones into the generated k=7 nightlife clusters.

## Cluster table, sorted by nightlife-proxy license count

|   cluster | flow_role                                           |   incoming_external |   net_in_minus_out |   internal |   nightlife_license_count |   nightlife_licenses_per_zone |   share_of_all_nightlife_licenses | top_zones_by_nightlife_licenses                                                                                                                                                                                                                                          |
|----------:|:----------------------------------------------------|--------------------:|-------------------:|-----------:|--------------------------:|------------------------------:|----------------------------------:|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|         2 | self-contained nightlife activity cluster           |             134,563 |            -43,088 |    306,641 |                     4,700 |                       138.235 |                             0.34  | East Village (Manhattan); Midtown South (Manhattan); Lower East Side (Manhattan); West Village (Manhattan); Union Sq (Manhattan); Penn Station/Madison Sq West (Manhattan); West Chelsea/Hudson Yards (Manhattan); East Chelsea (Manhattan)                              |
|         6 | nightlife destination / evening attractor candidate |             173,367 |             47,374 |    189,807 |                     2,813 |                        97     |                             0.204 | Times Sq/Theatre District (Manhattan); Midtown Center (Manhattan); Clinton East (Manhattan); Midtown North (Manhattan); Lincoln Square East (Manhattan); Upper West Side South (Manhattan); Sutton Place/Turtle Bay North (Manhattan); Upper East Side South (Manhattan) |
|         5 | mixed / exchange cluster                            |              35,235 |             -8,061 |     16,681 |                     2,753 |                        59.848 |                             0.199 | Park Slope (Brooklyn); Williamsburg (South Side) (Brooklyn); Williamsburg (North Side) (Brooklyn); Greenpoint (Brooklyn); Bushwick North (Brooklyn); East Williamsburg (Brooklyn); Bushwick South (Brooklyn); Ridgewood (Queens)                                         |
|         3 | nightlife source / departure-region candidate       |              18,808 |             -9,288 |      6,820 |                     1,834 |                        53.941 |                             0.133 | Astoria (Queens); Flushing (Queens); Jackson Heights (Queens); Murray Hill-Queens (Queens); Long Island City/Hunters Point (Queens); Forest Hills (Queens); Sunnyside (Queens); Elmhurst (Queens)                                                                        |
|         1 | nightlife destination / evening attractor candidate |               5,074 |              4,101 |      1,168 |                       726 |                        20.743 |                             0.053 | West Concourse (Bronx); Schuylerville/Edgewater Park (Bronx); Belmont (Bronx); Spuyten Duyvil/Kingsbridge (Bronx); Mott Haven/Port Morris (Bronx); Co-Op City (Bronx); Van Nest/Morris Park (Bronx); West Farms/Bronx River (Bronx)                                      |
|         4 | nightlife destination / evening attractor candidate |               3,627 |              3,118 |        372 |                       547 |                        32.176 |                             0.04  | Sunset Park East (Brooklyn); Bay Ridge (Brooklyn); Bensonhurst East (Brooklyn); Coney Island (Brooklyn); Bensonhurst West (Brooklyn); Sheepshead Bay (Brooklyn); Homecrest (Brooklyn); Marine Park/Mill Basin (Brooklyn)                                                 |
|         0 | nightlife destination / evening attractor candidate |               8,046 |              5,844 |      1,342 |                       439 |                        19.087 |                             0.032 | South Ozone Park (Queens); Richmond Hill (Queens); Jamaica (Queens); Rockaway Park (Queens); Douglaston (Queens); Howard Beach (Queens); Hammels/Arverne (Queens); Ozone Park (Queens)                                                                                   |

## Correlation between nightlife movement and liquor-license metrics

Use cautiously because this is only n=7 clusters.

| flow_metric       | license_metric                  |   pearson_corr |   spearman_corr |   n_clusters |
|:------------------|:--------------------------------|---------------:|----------------:|-------------:|
| incoming_external | nightlife_license_count         |          0.781 |           0.857 |            7 |
| incoming_external | share_of_all_nightlife_licenses |          0.781 |           0.857 |            7 |
| incoming_external | liquor_per_zone                 |          0.829 |           0.821 |            7 |
| incoming_external | nightlife_licenses_per_zone     |          0.877 |           0.821 |            7 |
| incoming_external | liquor_license_count            |          0.624 |           0.786 |            7 |
| internal          | nightlife_license_count         |          0.866 |           0.893 |            7 |
| internal          | share_of_all_nightlife_licenses |          0.866 |           0.893 |            7 |
| internal          | liquor_license_count            |          0.669 |           0.857 |            7 |
| internal          | liquor_per_zone                 |          0.881 |           0.857 |            7 |
| internal          | nightlife_licenses_per_zone     |          0.949 |           0.857 |            7 |
| net_in_minus_out  | nightlife_license_count         |         -0.402 |          -0.393 |            7 |
| net_in_minus_out  | share_of_all_nightlife_licenses |         -0.402 |          -0.393 |            7 |
| net_in_minus_out  | liquor_per_zone                 |         -0.299 |          -0.429 |            7 |
| net_in_minus_out  | nightlife_licenses_per_zone     |         -0.291 |          -0.429 |            7 |
| net_in_minus_out  | liquor_license_count            |         -0.403 |          -0.536 |            7 |
| taxi_activity     | nightlife_license_count         |          0.877 |           0.893 |            7 |
| taxi_activity     | share_of_all_nightlife_licenses |          0.877 |           0.893 |            7 |
| taxi_activity     | liquor_license_count            |          0.691 |           0.857 |            7 |
| taxi_activity     | liquor_per_zone                 |          0.897 |           0.857 |            7 |
| taxi_activity     | nightlife_licenses_per_zone     |          0.958 |           0.857 |            7 |

Main validation idea: clusters with high nightlife taxi activity, strong nightlife inflow, or high self-contained nighttime movement should also concentrate nightlife-proxy liquor licenses.

Outputs:

- `nightlife_k7_liquor_by_cluster.csv`
- `nightlife_k7_liquor_cluster_correlation.csv`
