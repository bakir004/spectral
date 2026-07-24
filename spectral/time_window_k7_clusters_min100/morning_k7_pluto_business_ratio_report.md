# Morning k=7 PLUTO business/commercial ratio by cluster

This table joins the morning k=7 spectral clusters to PLUTO land-use area proxies by taxi zone.

Key definitions:

- `business_share_of_functional_area` = business/commercial area divided by all measured functional area: residential + business + industrial + transport + public facilities + open space + parking.
- `business_to_nonbusiness_ratio` = business/commercial area divided by all non-business functional area.
- `business_dominance_vs_residential` = business/commercial area divided by residential + business/commercial area.
- `business_to_residential_ratio` = business/commercial area divided by residential area.

## Cluster table, sorted by external morning influx

|   cluster | flow_role                                            |   incoming_external |   net_in_minus_out |   business_share_of_functional_area |   business_to_nonbusiness_ratio |   business_dominance_vs_residential |   business_area |   residential_area | top_zones_by_activity                                                                                                                                                                                                                                             |
|----------:|:-----------------------------------------------------|--------------------:|-------------------:|------------------------------------:|--------------------------------:|------------------------------------:|----------------:|-------------------:|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|         3 | morning destination / employment attractor candidate |              89,670 |             48,732 |                               0.564 |                           1.291 |                               0.612 |     628,112,744 |        397,402,293 | Midtown Center (Manhattan); Midtown East (Manhattan); Penn Station/Madison Sq West (Manhattan); Murray Hill (Manhattan); Times Sq/Theatre District (Manhattan); Midtown North (Manhattan); East Chelsea (Manhattan); Union Sq (Manhattan)                         |
|         6 | morning origin / residential-source candidate        |              40,764 |            -37,438 |                               0.221 |                           0.283 |                               0.255 |     176,239,019 |        516,110,741 | Upper East Side North (Manhattan); Upper East Side South (Manhattan); Lenox Hill East (Manhattan); Upper West Side South (Manhattan); Lenox Hill West (Manhattan); Lincoln Square East (Manhattan); Upper West Side North (Manhattan); Yorkville West (Manhattan) |
|         1 | mixed / exchange cluster                             |               7,221 |               -558 |                               0.225 |                           0.291 |                               0.284 |     283,103,989 |        712,153,895 | Crown Heights North (Brooklyn); East New York (Brooklyn); Brooklyn Heights (Brooklyn); Prospect-Lefferts Gardens (Brooklyn); Downtown Brooklyn/MetroTech (Brooklyn); Flatbush/Ditmas Park (Brooklyn); Canarsie (Brooklyn); Park Slope (Brooklyn)                  |
|         4 | morning origin / residential-source candidate        |               5,663 |             -9,316 |                               0.129 |                           0.148 |                               0.239 |     127,402,039 |        405,778,636 | JFK Airport (Queens); South Ozone Park (Queens); Jamaica (Queens); Richmond Hill (Queens); Forest Hills (Queens); Baisley Park (Queens); South Jamaica (Queens); Briarwood/Jamaica Hills (Queens)                                                                 |
|         5 | mixed / exchange cluster                             |               4,728 |               -285 |                               0.219 |                           0.28  |                               0.315 |     181,212,127 |        393,352,531 | Sunnyside (Queens); Astoria (Queens); East Elmhurst (Queens); Long Island City/Hunters Point (Queens); Jackson Heights (Queens); Elmhurst (Queens); Old Astoria (Queens); Long Island City/Queens Plaza (Queens)                                                  |
|         2 | morning origin / residential-source candidate        |               2,084 |             -1,503 |                               0.198 |                           0.247 |                               0.26  |     188,384,598 |        534,811,098 | Mott Haven/Port Morris (Bronx); East Concourse/Concourse Village (Bronx); Melrose South (Bronx); Soundview/Castle Hill (Bronx); Parkchester (Bronx); West Concourse (Bronx); Williamsbridge/Olinville (Bronx); Co-Op City (Bronx)                                 |
|         0 | morning destination / employment attractor candidate |               1,728 |                368 |                               0.156 |                           0.184 |                               0.201 |      86,077,963 |        342,191,033 | Bay Ridge (Brooklyn); Borough Park (Brooklyn); Midwood (Brooklyn); Coney Island (Brooklyn); Marine Park/Mill Basin (Brooklyn); Kensington (Brooklyn); Sheepshead Bay (Brooklyn); Homecrest (Brooklyn)                                                             |

## Correlation between morning influx and PLUTO business/commercial metrics

Use cautiously because this is only n=7 clusters, but it is useful descriptive validation.

| flow_metric       | landuse_metric                    |   pearson_corr |   spearman_corr |   n_clusters |
|:------------------|:----------------------------------|---------------:|----------------:|-------------:|
| incoming_external | business_share_of_functional_area |          0.921 |           0.75  |            7 |
| incoming_external | business_to_nonbusiness_ratio     |          0.923 |           0.75  |            7 |
| incoming_external | retail_area                       |          0.763 |           0.607 |            7 |
| incoming_external | business_area                     |          0.872 |           0.571 |            7 |
| incoming_external | business_dominance_vs_residential |          0.88  |           0.536 |            7 |
| incoming_external | business_to_residential_ratio     |          0.9   |           0.536 |            7 |
| incoming_external | office_area                       |          0.903 |           0.464 |            7 |
| incoming_external | residential_area                  |         -0.157 |           0.321 |            7 |
| incoming_total    | business_share_of_functional_area |          0.892 |           0.75  |            7 |
| incoming_total    | business_to_nonbusiness_ratio     |          0.891 |           0.75  |            7 |
| incoming_total    | retail_area                       |          0.72  |           0.607 |            7 |
| incoming_total    | business_area                     |          0.836 |           0.571 |            7 |
| incoming_total    | business_dominance_vs_residential |          0.842 |           0.536 |            7 |
| incoming_total    | business_to_residential_ratio     |          0.863 |           0.536 |            7 |
| incoming_total    | office_area                       |          0.867 |           0.464 |            7 |
| incoming_total    | residential_area                  |         -0.146 |           0.321 |            7 |
| net_in_minus_out  | office_area                       |          0.853 |           0.464 |            7 |
| net_in_minus_out  | business_dominance_vs_residential |          0.832 |           0.429 |            7 |
| net_in_minus_out  | business_to_residential_ratio     |          0.848 |           0.429 |            7 |
| net_in_minus_out  | retail_area                       |          0.808 |           0.393 |            7 |
| net_in_minus_out  | business_share_of_functional_area |          0.794 |           0.321 |            7 |
| net_in_minus_out  | business_to_nonbusiness_ratio     |          0.824 |           0.321 |            7 |
| net_in_minus_out  | business_area                     |          0.806 |           0.321 |            7 |
| net_in_minus_out  | residential_area                  |         -0.255 |          -0.571 |            7 |

## Main reading

If the high-influx cluster also has the highest or among-highest business/commercial share/dominance, that supports interpreting morning influx as commuting into a business/employment cluster rather than arbitrary movement.

Outputs:

- `morning_k7_pluto_business_ratio_by_cluster.csv`
- `morning_k7_pluto_business_influx_correlation.csv`
