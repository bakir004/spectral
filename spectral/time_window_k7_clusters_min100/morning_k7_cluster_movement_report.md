# Morning k=7 inter-cluster movement analysis

Source labels: `taxi_flow_clusters_morning_commute_k7_min100_labels.csv`  
Trip data: `yellow_tripdata_2025-01.parquet`  
Time window: pickup hours [6, 7, 8, 9]  
Filtered to active clustered zones and inter-zone taxi trips.

Valid morning inter-zone trips used: **410,851**

## Ride-count matrix: rows = origin cluster, columns = destination cluster

|   from_cluster |   0 |     1 |     2 |       3 |     4 |     5 |      6 |
|---------------:|----:|------:|------:|--------:|------:|------:|-------:|
|              0 | 625 |   632 |    28 |     468 |    45 |    23 |    164 |
|              1 | 957 | 6,223 |   224 |   4,190 |   749 |   572 |  1,087 |
|              2 |  31 |   298 | 1,572 |   1,307 |   164 |   167 |  1,620 |
|              3 | 174 | 2,146 |   481 | 156,329 | 3,050 | 1,128 | 33,959 |
|              4 | 441 | 2,968 |   447 |   6,137 | 3,883 | 2,275 |  2,711 |
|              5 |  69 |   614 |   195 |   2,451 |   461 | 1,439 |  1,223 |
|              6 |  56 |   563 |   709 |  75,117 | 1,194 |   563 | 88,922 |

## Cluster identity summary from morning flows and dominant zones

|   cluster |   n_zones | flow_role                                            |   incoming_external |   outgoing_external |   net_in_minus_out | top_zones_by_activity                                                                                                                                                                                                                                             |
|----------:|----------:|:-----------------------------------------------------|--------------------:|--------------------:|-------------------:|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|         0 |        17 | morning destination / employment attractor candidate |               1,728 |               1,360 |                368 | Bay Ridge (Brooklyn); Borough Park (Brooklyn); Midwood (Brooklyn); Coney Island (Brooklyn); Marine Park/Mill Basin (Brooklyn); Kensington (Brooklyn); Sheepshead Bay (Brooklyn); Homecrest (Brooklyn)                                                             |
|         1 |        40 | mixed / exchange cluster                             |               7,221 |               7,779 |               -558 | Crown Heights North (Brooklyn); East New York (Brooklyn); Brooklyn Heights (Brooklyn); Prospect-Lefferts Gardens (Brooklyn); Downtown Brooklyn/MetroTech (Brooklyn); Flatbush/Ditmas Park (Brooklyn); Canarsie (Brooklyn); Park Slope (Brooklyn)                  |
|         2 |        35 | morning origin / residential-source candidate        |               2,084 |               3,587 |             -1,503 | Mott Haven/Port Morris (Bronx); East Concourse/Concourse Village (Bronx); Melrose South (Bronx); Soundview/Castle Hill (Bronx); Parkchester (Bronx); West Concourse (Bronx); Williamsbridge/Olinville (Bronx); Co-Op City (Bronx)                                 |
|         3 |        40 | morning destination / employment attractor candidate |              89,670 |              40,938 |             48,732 | Midtown Center (Manhattan); Midtown East (Manhattan); Penn Station/Madison Sq West (Manhattan); Murray Hill (Manhattan); Times Sq/Theatre District (Manhattan); Midtown North (Manhattan); East Chelsea (Manhattan); Union Sq (Manhattan)                         |
|         4 |        28 | morning origin / residential-source candidate        |               5,663 |              14,979 |             -9,316 | JFK Airport (Queens); South Ozone Park (Queens); Jamaica (Queens); Richmond Hill (Queens); Forest Hills (Queens); Baisley Park (Queens); South Jamaica (Queens); Briarwood/Jamaica Hills (Queens)                                                                 |
|         5 |        25 | mixed / exchange cluster                             |               4,728 |               5,013 |               -285 | Sunnyside (Queens); Astoria (Queens); East Elmhurst (Queens); Long Island City/Hunters Point (Queens); Jackson Heights (Queens); Elmhurst (Queens); Old Astoria (Queens); Long Island City/Queens Plaza (Queens)                                                  |
|         6 |        23 | morning origin / residential-source candidate        |              40,764 |              78,202 |            -37,438 | Upper East Side North (Manhattan); Upper East Side South (Manhattan); Lenox Hill East (Manhattan); Upper West Side South (Manhattan); Lenox Hill West (Manhattan); Lincoln Square East (Manhattan); Upper West Side North (Manhattan); Yorkville West (Manhattan) |

## Clusters ranked by total influx

`incoming_total` includes both external arrivals from other clusters and internal trips that start/end inside the same cluster.

|   cluster |   incoming_total |   incoming_external |   internal | top_zones_by_activity                                                                                                                                                                                                                                             |
|----------:|-----------------:|--------------------:|-----------:|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|         3 |          245,999 |              89,670 |    156,329 | Midtown Center (Manhattan); Midtown East (Manhattan); Penn Station/Madison Sq West (Manhattan); Murray Hill (Manhattan); Times Sq/Theatre District (Manhattan); Midtown North (Manhattan); East Chelsea (Manhattan); Union Sq (Manhattan)                         |
|         6 |          129,686 |              40,764 |     88,922 | Upper East Side North (Manhattan); Upper East Side South (Manhattan); Lenox Hill East (Manhattan); Upper West Side South (Manhattan); Lenox Hill West (Manhattan); Lincoln Square East (Manhattan); Upper West Side North (Manhattan); Yorkville West (Manhattan) |
|         1 |           13,444 |               7,221 |      6,223 | Crown Heights North (Brooklyn); East New York (Brooklyn); Brooklyn Heights (Brooklyn); Prospect-Lefferts Gardens (Brooklyn); Downtown Brooklyn/MetroTech (Brooklyn); Flatbush/Ditmas Park (Brooklyn); Canarsie (Brooklyn); Park Slope (Brooklyn)                  |
|         4 |            9,546 |               5,663 |      3,883 | JFK Airport (Queens); South Ozone Park (Queens); Jamaica (Queens); Richmond Hill (Queens); Forest Hills (Queens); Baisley Park (Queens); South Jamaica (Queens); Briarwood/Jamaica Hills (Queens)                                                                 |
|         5 |            6,167 |               4,728 |      1,439 | Sunnyside (Queens); Astoria (Queens); East Elmhurst (Queens); Long Island City/Hunters Point (Queens); Jackson Heights (Queens); Elmhurst (Queens); Old Astoria (Queens); Long Island City/Queens Plaza (Queens)                                                  |
|         2 |            3,656 |               2,084 |      1,572 | Mott Haven/Port Morris (Bronx); East Concourse/Concourse Village (Bronx); Melrose South (Bronx); Soundview/Castle Hill (Bronx); Parkchester (Bronx); West Concourse (Bronx); Williamsbridge/Olinville (Bronx); Co-Op City (Bronx)                                 |
|         0 |            2,353 |               1,728 |        625 | Bay Ridge (Brooklyn); Borough Park (Brooklyn); Midwood (Brooklyn); Coney Island (Brooklyn); Marine Park/Mill Basin (Brooklyn); Kensington (Brooklyn); Sheepshead Bay (Brooklyn); Homecrest (Brooklyn)                                                             |

## Clusters ranked by total outflux

`outgoing_total` includes both external departures to other clusters and internal trips that start/end inside the same cluster.

|   cluster |   outgoing_total |   outgoing_external |   internal | top_zones_by_activity                                                                                                                                                                                                                                             |
|----------:|-----------------:|--------------------:|-----------:|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|         3 |          197,267 |              40,938 |    156,329 | Midtown Center (Manhattan); Midtown East (Manhattan); Penn Station/Madison Sq West (Manhattan); Murray Hill (Manhattan); Times Sq/Theatre District (Manhattan); Midtown North (Manhattan); East Chelsea (Manhattan); Union Sq (Manhattan)                         |
|         6 |          167,124 |              78,202 |     88,922 | Upper East Side North (Manhattan); Upper East Side South (Manhattan); Lenox Hill East (Manhattan); Upper West Side South (Manhattan); Lenox Hill West (Manhattan); Lincoln Square East (Manhattan); Upper West Side North (Manhattan); Yorkville West (Manhattan) |
|         4 |           18,862 |              14,979 |      3,883 | JFK Airport (Queens); South Ozone Park (Queens); Jamaica (Queens); Richmond Hill (Queens); Forest Hills (Queens); Baisley Park (Queens); South Jamaica (Queens); Briarwood/Jamaica Hills (Queens)                                                                 |
|         1 |           14,002 |               7,779 |      6,223 | Crown Heights North (Brooklyn); East New York (Brooklyn); Brooklyn Heights (Brooklyn); Prospect-Lefferts Gardens (Brooklyn); Downtown Brooklyn/MetroTech (Brooklyn); Flatbush/Ditmas Park (Brooklyn); Canarsie (Brooklyn); Park Slope (Brooklyn)                  |
|         5 |            6,452 |               5,013 |      1,439 | Sunnyside (Queens); Astoria (Queens); East Elmhurst (Queens); Long Island City/Hunters Point (Queens); Jackson Heights (Queens); Elmhurst (Queens); Old Astoria (Queens); Long Island City/Queens Plaza (Queens)                                                  |
|         2 |            5,159 |               3,587 |      1,572 | Mott Haven/Port Morris (Bronx); East Concourse/Concourse Village (Bronx); Melrose South (Bronx); Soundview/Castle Hill (Bronx); Parkchester (Bronx); West Concourse (Bronx); Williamsbridge/Olinville (Bronx); Co-Op City (Bronx)                                 |
|         0 |            1,985 |               1,360 |        625 | Bay Ridge (Brooklyn); Borough Park (Brooklyn); Midwood (Brooklyn); Coney Island (Brooklyn); Marine Park/Mill Basin (Brooklyn); Kensington (Brooklyn); Sheepshead Bay (Brooklyn); Homecrest (Brooklyn)                                                             |

## Clusters ranked by intracluster movement / self-containment

`internal` is the number of rides whose origin and destination are both in the same cluster.

|   cluster |   internal | internal_share_of_touching   | internal_share_of_outgoing   |   total_trips_touching_cluster | top_zones_by_activity                                                                                                                                                                                                                                             |
|----------:|-----------:|:-----------------------------|:-----------------------------|-------------------------------:|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|         3 |    156,329 | 54.48%                       | 79.25%                       |                        286,937 | Midtown Center (Manhattan); Midtown East (Manhattan); Penn Station/Madison Sq West (Manhattan); Murray Hill (Manhattan); Times Sq/Theatre District (Manhattan); Midtown North (Manhattan); East Chelsea (Manhattan); Union Sq (Manhattan)                         |
|         6 |     88,922 | 42.77%                       | 53.21%                       |                        207,888 | Upper East Side North (Manhattan); Upper East Side South (Manhattan); Lenox Hill East (Manhattan); Upper West Side South (Manhattan); Lenox Hill West (Manhattan); Lincoln Square East (Manhattan); Upper West Side North (Manhattan); Yorkville West (Manhattan) |
|         1 |      6,223 | 29.32%                       | 44.44%                       |                         21,223 | Crown Heights North (Brooklyn); East New York (Brooklyn); Brooklyn Heights (Brooklyn); Prospect-Lefferts Gardens (Brooklyn); Downtown Brooklyn/MetroTech (Brooklyn); Flatbush/Ditmas Park (Brooklyn); Canarsie (Brooklyn); Park Slope (Brooklyn)                  |
|         4 |      3,883 | 15.83%                       | 20.59%                       |                         24,525 | JFK Airport (Queens); South Ozone Park (Queens); Jamaica (Queens); Richmond Hill (Queens); Forest Hills (Queens); Baisley Park (Queens); South Jamaica (Queens); Briarwood/Jamaica Hills (Queens)                                                                 |
|         2 |      1,572 | 21.70%                       | 30.47%                       |                          7,243 | Mott Haven/Port Morris (Bronx); East Concourse/Concourse Village (Bronx); Melrose South (Bronx); Soundview/Castle Hill (Bronx); Parkchester (Bronx); West Concourse (Bronx); Williamsbridge/Olinville (Bronx); Co-Op City (Bronx)                                 |
|         5 |      1,439 | 12.87%                       | 22.30%                       |                         11,180 | Sunnyside (Queens); Astoria (Queens); East Elmhurst (Queens); Long Island City/Hunters Point (Queens); Jackson Heights (Queens); Elmhurst (Queens); Old Astoria (Queens); Long Island City/Queens Plaza (Queens)                                                  |
|         0 |        625 | 16.83%                       | 31.49%                       |                          3,713 | Bay Ridge (Brooklyn); Borough Park (Brooklyn); Midwood (Brooklyn); Coney Island (Brooklyn); Marine Park/Mill Basin (Brooklyn); Kensington (Brooklyn); Sheepshead Bay (Brooklyn); Homecrest (Brooklyn)                                                             |

## Top 20 external cluster-to-cluster movements

|   from_cluster |   to_cluster |   trips |
|---------------:|-------------:|--------:|
|              6 |            3 |  75,117 |
|              3 |            6 |  33,959 |
|              4 |            3 |   6,137 |
|              1 |            3 |   4,190 |
|              3 |            4 |   3,050 |
|              4 |            1 |   2,968 |
|              4 |            6 |   2,711 |
|              5 |            3 |   2,451 |
|              4 |            5 |   2,275 |
|              3 |            1 |   2,146 |
|              2 |            6 |   1,620 |
|              2 |            3 |   1,307 |
|              5 |            6 |   1,223 |
|              6 |            4 |   1,194 |
|              3 |            5 |   1,128 |
|              1 |            6 |   1,087 |
|              1 |            0 |     957 |
|              1 |            4 |     749 |
|              6 |            2 |     709 |
|              0 |            1 |     632 |

Note: `flow_role` is inferred only from morning movement balance. It should be treated as a hypothesis and checked against the cluster map and external data.
