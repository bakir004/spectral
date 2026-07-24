# Morning k=8 inter-cluster movement analysis

Source labels: `taxi_flow_clusters_morning_commute_k8_min100_labels.csv`  
Trip data: `yellow_tripdata_2025-01.parquet`  
Time window: pickup hours [6, 7, 8, 9]  
Filtered to active clustered zones and inter-zone taxi trips.

Valid morning inter-zone trips used: **410,851**

## Ride-count matrix: rows = origin cluster, columns = destination cluster

|   from_cluster |     0 |      1 |     2 |     3 |      4 |     5 |   6 |       7 |
|---------------:|------:|-------:|------:|------:|-------:|------:|----:|--------:|
|              0 | 1,572 |  1,007 |   298 |   164 |  1,091 |   167 |  31 |     829 |
|              1 |   362 |  7,771 |   132 |   250 |  6,668 |   105 |  21 |  15,991 |
|              2 |   224 |    296 | 6,223 |   749 |  3,520 |   572 | 957 |   1,461 |
|              3 |   447 |    961 | 2,968 | 3,883 |  4,981 | 2,275 | 441 |   2,906 |
|              4 |   419 |  2,756 | 1,865 | 2,250 | 95,359 |   903 | 158 |  48,269 |
|              5 |   195 |    282 |   614 |   461 |  1,802 | 1,439 |  69 |   1,590 |
|              6 |    28 |     15 |   632 |    45 |    368 |    23 | 625 |     249 |
|              7 |   409 | 12,568 |   712 | 1,744 | 56,438 |   683 |  51 | 108,507 |

## Cluster identity summary from morning flows and dominant zones

|   cluster |   n_zones | flow_role                                            |   incoming_external |   outgoing_external |   net_in_minus_out | top_zones_by_activity                                                                                                                                                                                                                                         |
|----------:|----------:|:-----------------------------------------------------|--------------------:|--------------------:|-------------------:|:--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|         0 |        35 | morning origin / residential-source candidate        |               2,084 |               3,587 |             -1,503 | Mott Haven/Port Morris (Bronx); East Concourse/Concourse Village (Bronx); Melrose South (Bronx); Soundview/Castle Hill (Bronx); Parkchester (Bronx); West Concourse (Bronx); Williamsbridge/Olinville (Bronx); Co-Op City (Bronx)                             |
|         1 |        12 | mixed / exchange cluster                             |              17,885 |              23,529 |             -5,644 | Upper West Side North (Manhattan); Manhattan Valley (Manhattan); Morningside Heights (Manhattan); East Harlem North (Manhattan); Central Harlem (Manhattan); Central Harlem North (Manhattan); Washington Heights South (Manhattan); Bloomingdale (Manhattan) |
|         2 |        40 | mixed / exchange cluster                             |               7,221 |               7,779 |               -558 | Crown Heights North (Brooklyn); East New York (Brooklyn); Brooklyn Heights (Brooklyn); Prospect-Lefferts Gardens (Brooklyn); Downtown Brooklyn/MetroTech (Brooklyn); Flatbush/Ditmas Park (Brooklyn); Canarsie (Brooklyn); Park Slope (Brooklyn)              |
|         3 |        28 | morning origin / residential-source candidate        |               5,663 |              14,979 |             -9,316 | JFK Airport (Queens); South Ozone Park (Queens); Jamaica (Queens); Richmond Hill (Queens); Forest Hills (Queens); Baisley Park (Queens); South Jamaica (Queens); Briarwood/Jamaica Hills (Queens)                                                             |
|         4 |        35 | morning destination / employment attractor candidate |              74,868 |              56,620 |             18,248 | Penn Station/Madison Sq West (Manhattan); Murray Hill (Manhattan); Times Sq/Theatre District (Manhattan); East Chelsea (Manhattan); Union Sq (Manhattan); Clinton East (Manhattan); Gramercy (Manhattan); West Chelsea/Hudson Yards (Manhattan)               |
|         5 |        25 | mixed / exchange cluster                             |               4,728 |               5,013 |               -285 | Sunnyside (Queens); Astoria (Queens); East Elmhurst (Queens); Long Island City/Hunters Point (Queens); Jackson Heights (Queens); Elmhurst (Queens); Old Astoria (Queens); Long Island City/Queens Plaza (Queens)                                              |
|         6 |        17 | morning destination / employment attractor candidate |               1,728 |               1,360 |                368 | Bay Ridge (Brooklyn); Borough Park (Brooklyn); Midwood (Brooklyn); Coney Island (Brooklyn); Marine Park/Mill Basin (Brooklyn); Kensington (Brooklyn); Sheepshead Bay (Brooklyn); Homecrest (Brooklyn)                                                         |
|         7 |        16 | mixed / exchange cluster                             |              71,295 |              72,605 |             -1,310 | Upper East Side North (Manhattan); Midtown Center (Manhattan); Upper East Side South (Manhattan); Midtown East (Manhattan); Lenox Hill East (Manhattan); Upper West Side South (Manhattan); Lenox Hill West (Manhattan); Lincoln Square East (Manhattan)      |

## Clusters ranked by total influx

`incoming_total` includes both external arrivals from other clusters and internal trips that start/end inside the same cluster.

|   cluster |   incoming_total |   incoming_external |   internal | top_zones_by_activity                                                                                                                                                                                                                                         |
|----------:|-----------------:|--------------------:|-----------:|:--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|         7 |          179,802 |              71,295 |    108,507 | Upper East Side North (Manhattan); Midtown Center (Manhattan); Upper East Side South (Manhattan); Midtown East (Manhattan); Lenox Hill East (Manhattan); Upper West Side South (Manhattan); Lenox Hill West (Manhattan); Lincoln Square East (Manhattan)      |
|         4 |          170,227 |              74,868 |     95,359 | Penn Station/Madison Sq West (Manhattan); Murray Hill (Manhattan); Times Sq/Theatre District (Manhattan); East Chelsea (Manhattan); Union Sq (Manhattan); Clinton East (Manhattan); Gramercy (Manhattan); West Chelsea/Hudson Yards (Manhattan)               |
|         1 |           25,656 |              17,885 |      7,771 | Upper West Side North (Manhattan); Manhattan Valley (Manhattan); Morningside Heights (Manhattan); East Harlem North (Manhattan); Central Harlem (Manhattan); Central Harlem North (Manhattan); Washington Heights South (Manhattan); Bloomingdale (Manhattan) |
|         2 |           13,444 |               7,221 |      6,223 | Crown Heights North (Brooklyn); East New York (Brooklyn); Brooklyn Heights (Brooklyn); Prospect-Lefferts Gardens (Brooklyn); Downtown Brooklyn/MetroTech (Brooklyn); Flatbush/Ditmas Park (Brooklyn); Canarsie (Brooklyn); Park Slope (Brooklyn)              |
|         3 |            9,546 |               5,663 |      3,883 | JFK Airport (Queens); South Ozone Park (Queens); Jamaica (Queens); Richmond Hill (Queens); Forest Hills (Queens); Baisley Park (Queens); South Jamaica (Queens); Briarwood/Jamaica Hills (Queens)                                                             |
|         5 |            6,167 |               4,728 |      1,439 | Sunnyside (Queens); Astoria (Queens); East Elmhurst (Queens); Long Island City/Hunters Point (Queens); Jackson Heights (Queens); Elmhurst (Queens); Old Astoria (Queens); Long Island City/Queens Plaza (Queens)                                              |
|         0 |            3,656 |               2,084 |      1,572 | Mott Haven/Port Morris (Bronx); East Concourse/Concourse Village (Bronx); Melrose South (Bronx); Soundview/Castle Hill (Bronx); Parkchester (Bronx); West Concourse (Bronx); Williamsbridge/Olinville (Bronx); Co-Op City (Bronx)                             |
|         6 |            2,353 |               1,728 |        625 | Bay Ridge (Brooklyn); Borough Park (Brooklyn); Midwood (Brooklyn); Coney Island (Brooklyn); Marine Park/Mill Basin (Brooklyn); Kensington (Brooklyn); Sheepshead Bay (Brooklyn); Homecrest (Brooklyn)                                                         |

## Clusters ranked by total outflux

`outgoing_total` includes both external departures to other clusters and internal trips that start/end inside the same cluster.

|   cluster |   outgoing_total |   outgoing_external |   internal | top_zones_by_activity                                                                                                                                                                                                                                         |
|----------:|-----------------:|--------------------:|-----------:|:--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|         7 |          181,112 |              72,605 |    108,507 | Upper East Side North (Manhattan); Midtown Center (Manhattan); Upper East Side South (Manhattan); Midtown East (Manhattan); Lenox Hill East (Manhattan); Upper West Side South (Manhattan); Lenox Hill West (Manhattan); Lincoln Square East (Manhattan)      |
|         4 |          151,979 |              56,620 |     95,359 | Penn Station/Madison Sq West (Manhattan); Murray Hill (Manhattan); Times Sq/Theatre District (Manhattan); East Chelsea (Manhattan); Union Sq (Manhattan); Clinton East (Manhattan); Gramercy (Manhattan); West Chelsea/Hudson Yards (Manhattan)               |
|         1 |           31,300 |              23,529 |      7,771 | Upper West Side North (Manhattan); Manhattan Valley (Manhattan); Morningside Heights (Manhattan); East Harlem North (Manhattan); Central Harlem (Manhattan); Central Harlem North (Manhattan); Washington Heights South (Manhattan); Bloomingdale (Manhattan) |
|         3 |           18,862 |              14,979 |      3,883 | JFK Airport (Queens); South Ozone Park (Queens); Jamaica (Queens); Richmond Hill (Queens); Forest Hills (Queens); Baisley Park (Queens); South Jamaica (Queens); Briarwood/Jamaica Hills (Queens)                                                             |
|         2 |           14,002 |               7,779 |      6,223 | Crown Heights North (Brooklyn); East New York (Brooklyn); Brooklyn Heights (Brooklyn); Prospect-Lefferts Gardens (Brooklyn); Downtown Brooklyn/MetroTech (Brooklyn); Flatbush/Ditmas Park (Brooklyn); Canarsie (Brooklyn); Park Slope (Brooklyn)              |
|         5 |            6,452 |               5,013 |      1,439 | Sunnyside (Queens); Astoria (Queens); East Elmhurst (Queens); Long Island City/Hunters Point (Queens); Jackson Heights (Queens); Elmhurst (Queens); Old Astoria (Queens); Long Island City/Queens Plaza (Queens)                                              |
|         0 |            5,159 |               3,587 |      1,572 | Mott Haven/Port Morris (Bronx); East Concourse/Concourse Village (Bronx); Melrose South (Bronx); Soundview/Castle Hill (Bronx); Parkchester (Bronx); West Concourse (Bronx); Williamsbridge/Olinville (Bronx); Co-Op City (Bronx)                             |
|         6 |            1,985 |               1,360 |        625 | Bay Ridge (Brooklyn); Borough Park (Brooklyn); Midwood (Brooklyn); Coney Island (Brooklyn); Marine Park/Mill Basin (Brooklyn); Kensington (Brooklyn); Sheepshead Bay (Brooklyn); Homecrest (Brooklyn)                                                         |

## Clusters ranked by intracluster movement / self-containment

`internal` is the number of rides whose origin and destination are both in the same cluster.

|   cluster |   internal | internal_share_of_touching   | internal_share_of_outgoing   |   total_trips_touching_cluster | top_zones_by_activity                                                                                                                                                                                                                                         |
|----------:|-----------:|:-----------------------------|:-----------------------------|-------------------------------:|:--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|         7 |    108,507 | 42.99%                       | 59.91%                       |                        252,407 | Upper East Side North (Manhattan); Midtown Center (Manhattan); Upper East Side South (Manhattan); Midtown East (Manhattan); Lenox Hill East (Manhattan); Upper West Side South (Manhattan); Lenox Hill West (Manhattan); Lincoln Square East (Manhattan)      |
|         4 |     95,359 | 42.04%                       | 62.74%                       |                        226,847 | Penn Station/Madison Sq West (Manhattan); Murray Hill (Manhattan); Times Sq/Theatre District (Manhattan); East Chelsea (Manhattan); Union Sq (Manhattan); Clinton East (Manhattan); Gramercy (Manhattan); West Chelsea/Hudson Yards (Manhattan)               |
|         1 |      7,771 | 15.80%                       | 24.83%                       |                         49,185 | Upper West Side North (Manhattan); Manhattan Valley (Manhattan); Morningside Heights (Manhattan); East Harlem North (Manhattan); Central Harlem (Manhattan); Central Harlem North (Manhattan); Washington Heights South (Manhattan); Bloomingdale (Manhattan) |
|         2 |      6,223 | 29.32%                       | 44.44%                       |                         21,223 | Crown Heights North (Brooklyn); East New York (Brooklyn); Brooklyn Heights (Brooklyn); Prospect-Lefferts Gardens (Brooklyn); Downtown Brooklyn/MetroTech (Brooklyn); Flatbush/Ditmas Park (Brooklyn); Canarsie (Brooklyn); Park Slope (Brooklyn)              |
|         3 |      3,883 | 15.83%                       | 20.59%                       |                         24,525 | JFK Airport (Queens); South Ozone Park (Queens); Jamaica (Queens); Richmond Hill (Queens); Forest Hills (Queens); Baisley Park (Queens); South Jamaica (Queens); Briarwood/Jamaica Hills (Queens)                                                             |
|         0 |      1,572 | 21.70%                       | 30.47%                       |                          7,243 | Mott Haven/Port Morris (Bronx); East Concourse/Concourse Village (Bronx); Melrose South (Bronx); Soundview/Castle Hill (Bronx); Parkchester (Bronx); West Concourse (Bronx); Williamsbridge/Olinville (Bronx); Co-Op City (Bronx)                             |
|         5 |      1,439 | 12.87%                       | 22.30%                       |                         11,180 | Sunnyside (Queens); Astoria (Queens); East Elmhurst (Queens); Long Island City/Hunters Point (Queens); Jackson Heights (Queens); Elmhurst (Queens); Old Astoria (Queens); Long Island City/Queens Plaza (Queens)                                              |
|         6 |        625 | 16.83%                       | 31.49%                       |                          3,713 | Bay Ridge (Brooklyn); Borough Park (Brooklyn); Midwood (Brooklyn); Coney Island (Brooklyn); Marine Park/Mill Basin (Brooklyn); Kensington (Brooklyn); Sheepshead Bay (Brooklyn); Homecrest (Brooklyn)                                                         |

## Top 20 external cluster-to-cluster movements

|   from_cluster |   to_cluster |   trips |
|---------------:|-------------:|--------:|
|              7 |            4 |  56,438 |
|              4 |            7 |  48,269 |
|              1 |            7 |  15,991 |
|              7 |            1 |  12,568 |
|              1 |            4 |   6,668 |
|              3 |            4 |   4,981 |
|              2 |            4 |   3,520 |
|              3 |            2 |   2,968 |
|              3 |            7 |   2,906 |
|              4 |            1 |   2,756 |
|              3 |            5 |   2,275 |
|              4 |            3 |   2,250 |
|              4 |            2 |   1,865 |
|              5 |            4 |   1,802 |
|              7 |            3 |   1,744 |
|              5 |            7 |   1,590 |
|              2 |            7 |   1,461 |
|              0 |            4 |   1,091 |
|              0 |            1 |   1,007 |
|              3 |            1 |     961 |

Note: `flow_role` is inferred only from morning movement balance. It should be treated as a hypothesis and checked against the cluster map and external data.
