# Nightlife k=7 inter-cluster movement analysis

Time window: pickup hours [20, 21, 22, 23, 0, 1, 2, 3]  
Valid nightlife inter-zone trips used: **901,551**

## Ride-count matrix: rows = origin cluster, columns = destination cluster

|   from_cluster |     0 |     1 |       2 |     3 |     4 |      5 |       6 |
|---------------:|------:|------:|--------:|------:|------:|-------:|--------:|
|              0 | 1,342 |   130 |     256 |   636 |    80 |    787 |     313 |
|              1 |    48 | 1,168 |     161 |   118 |    11 |    138 |     497 |
|              2 |   313 | 1,045 | 306,641 | 5,958 |   852 | 21,457 | 148,026 |
|              3 | 1,204 |   877 |   8,533 | 6,820 |   363 |  5,613 |  11,506 |
|              4 |    34 |    11 |      54 |    26 |   372 |    343 |      41 |
|              5 | 6,209 | 1,161 |  13,988 | 6,964 | 1,990 | 16,681 |  12,984 |
|              6 |   238 | 1,850 | 111,571 | 5,106 |   331 |  6,897 | 189,807 |

## Cluster identity summary from nightlife flows and dominant zones

|   cluster |   n_zones | flow_role                                           |   incoming_external |   outgoing_external |   net_in_minus_out | top_zones_by_activity                                                                                                                                                                                                                                            |
|----------:|----------:|:----------------------------------------------------|--------------------:|--------------------:|-------------------:|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|         0 |        23 | nightlife destination / evening attractor candidate |               8,046 |               2,202 |              5,844 | South Ozone Park (Queens); Jamaica (Queens); Baisley Park (Queens); Richmond Hill (Queens); Briarwood/Jamaica Hills (Queens); Springfield Gardens South (Queens); South Jamaica (Queens); Saint Albans (Queens)                                                  |
|         1 |        35 | nightlife destination / evening attractor candidate |               5,074 |                 973 |              4,101 | Mott Haven/Port Morris (Bronx); East Concourse/Concourse Village (Bronx); Spuyten Duyvil/Kingsbridge (Bronx); West Concourse (Bronx); Riverdale/North Riverdale/Fieldston (Bronx); Van Cortlandt Village (Bronx); Melrose South (Bronx); Mount Hope (Bronx)      |
|         2 |        34 | self-contained nightlife activity cluster           |             134,563 |             177,651 |            -43,088 | East Village (Manhattan); West Village (Manhattan); Murray Hill (Manhattan); Union Sq (Manhattan); East Chelsea (Manhattan); Penn Station/Madison Sq West (Manhattan); Gramercy (Manhattan); Greenwich Village South (Manhattan)                                 |
|         3 |        34 | nightlife source / departure-region candidate       |              18,808 |              28,096 |             -9,288 | LaGuardia Airport (Queens); Astoria (Queens); Long Island City/Hunters Point (Queens); East Elmhurst (Queens); Sunnyside (Queens); Jackson Heights (Queens); Forest Hills (Queens); Steinway (Queens)                                                            |
|         4 |        17 | nightlife destination / evening attractor candidate |               3,627 |                 509 |              3,118 | Bay Ridge (Brooklyn); Midwood (Brooklyn); Borough Park (Brooklyn); Marine Park/Mill Basin (Brooklyn); Sunset Park East (Brooklyn); Bensonhurst West (Brooklyn); Homecrest (Brooklyn); Coney Island (Brooklyn)                                                    |
|         5 |        46 | mixed / exchange cluster                            |              35,235 |              43,296 |             -8,061 | JFK Airport (Queens); Williamsburg (North Side) (Brooklyn); Park Slope (Brooklyn); Williamsburg (South Side) (Brooklyn); Greenpoint (Brooklyn); Brooklyn Heights (Brooklyn); Boerum Hill (Brooklyn); East Williamsburg (Brooklyn)                                |
|         6 |        29 | nightlife destination / evening attractor candidate |             173,367 |             125,993 |             47,374 | Times Sq/Theatre District (Manhattan); Midtown Center (Manhattan); Clinton East (Manhattan); Lincoln Square East (Manhattan); Upper East Side South (Manhattan); Upper East Side North (Manhattan); Upper West Side South (Manhattan); Midtown North (Manhattan) |

## Clusters ranked by total influx

|   cluster |   incoming_total |   incoming_external |   internal | top_zones_by_activity                                                                                                                                                                                                                                            |
|----------:|-----------------:|--------------------:|-----------:|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|         2 |          441,204 |             134,563 |    306,641 | East Village (Manhattan); West Village (Manhattan); Murray Hill (Manhattan); Union Sq (Manhattan); East Chelsea (Manhattan); Penn Station/Madison Sq West (Manhattan); Gramercy (Manhattan); Greenwich Village South (Manhattan)                                 |
|         6 |          363,174 |             173,367 |    189,807 | Times Sq/Theatre District (Manhattan); Midtown Center (Manhattan); Clinton East (Manhattan); Lincoln Square East (Manhattan); Upper East Side South (Manhattan); Upper East Side North (Manhattan); Upper West Side South (Manhattan); Midtown North (Manhattan) |
|         5 |           51,916 |              35,235 |     16,681 | JFK Airport (Queens); Williamsburg (North Side) (Brooklyn); Park Slope (Brooklyn); Williamsburg (South Side) (Brooklyn); Greenpoint (Brooklyn); Brooklyn Heights (Brooklyn); Boerum Hill (Brooklyn); East Williamsburg (Brooklyn)                                |
|         3 |           25,628 |              18,808 |      6,820 | LaGuardia Airport (Queens); Astoria (Queens); Long Island City/Hunters Point (Queens); East Elmhurst (Queens); Sunnyside (Queens); Jackson Heights (Queens); Forest Hills (Queens); Steinway (Queens)                                                            |
|         0 |            9,388 |               8,046 |      1,342 | South Ozone Park (Queens); Jamaica (Queens); Baisley Park (Queens); Richmond Hill (Queens); Briarwood/Jamaica Hills (Queens); Springfield Gardens South (Queens); South Jamaica (Queens); Saint Albans (Queens)                                                  |
|         1 |            6,242 |               5,074 |      1,168 | Mott Haven/Port Morris (Bronx); East Concourse/Concourse Village (Bronx); Spuyten Duyvil/Kingsbridge (Bronx); West Concourse (Bronx); Riverdale/North Riverdale/Fieldston (Bronx); Van Cortlandt Village (Bronx); Melrose South (Bronx); Mount Hope (Bronx)      |
|         4 |            3,999 |               3,627 |        372 | Bay Ridge (Brooklyn); Midwood (Brooklyn); Borough Park (Brooklyn); Marine Park/Mill Basin (Brooklyn); Sunset Park East (Brooklyn); Bensonhurst West (Brooklyn); Homecrest (Brooklyn); Coney Island (Brooklyn)                                                    |

## Clusters ranked by total outflux

|   cluster |   outgoing_total |   outgoing_external |   internal | top_zones_by_activity                                                                                                                                                                                                                                            |
|----------:|-----------------:|--------------------:|-----------:|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|         2 |          484,292 |             177,651 |    306,641 | East Village (Manhattan); West Village (Manhattan); Murray Hill (Manhattan); Union Sq (Manhattan); East Chelsea (Manhattan); Penn Station/Madison Sq West (Manhattan); Gramercy (Manhattan); Greenwich Village South (Manhattan)                                 |
|         6 |          315,800 |             125,993 |    189,807 | Times Sq/Theatre District (Manhattan); Midtown Center (Manhattan); Clinton East (Manhattan); Lincoln Square East (Manhattan); Upper East Side South (Manhattan); Upper East Side North (Manhattan); Upper West Side South (Manhattan); Midtown North (Manhattan) |
|         5 |           59,977 |              43,296 |     16,681 | JFK Airport (Queens); Williamsburg (North Side) (Brooklyn); Park Slope (Brooklyn); Williamsburg (South Side) (Brooklyn); Greenpoint (Brooklyn); Brooklyn Heights (Brooklyn); Boerum Hill (Brooklyn); East Williamsburg (Brooklyn)                                |
|         3 |           34,916 |              28,096 |      6,820 | LaGuardia Airport (Queens); Astoria (Queens); Long Island City/Hunters Point (Queens); East Elmhurst (Queens); Sunnyside (Queens); Jackson Heights (Queens); Forest Hills (Queens); Steinway (Queens)                                                            |
|         0 |            3,544 |               2,202 |      1,342 | South Ozone Park (Queens); Jamaica (Queens); Baisley Park (Queens); Richmond Hill (Queens); Briarwood/Jamaica Hills (Queens); Springfield Gardens South (Queens); South Jamaica (Queens); Saint Albans (Queens)                                                  |
|         1 |            2,141 |                 973 |      1,168 | Mott Haven/Port Morris (Bronx); East Concourse/Concourse Village (Bronx); Spuyten Duyvil/Kingsbridge (Bronx); West Concourse (Bronx); Riverdale/North Riverdale/Fieldston (Bronx); Van Cortlandt Village (Bronx); Melrose South (Bronx); Mount Hope (Bronx)      |
|         4 |              881 |                 509 |        372 | Bay Ridge (Brooklyn); Midwood (Brooklyn); Borough Park (Brooklyn); Marine Park/Mill Basin (Brooklyn); Sunset Park East (Brooklyn); Bensonhurst West (Brooklyn); Homecrest (Brooklyn); Coney Island (Brooklyn)                                                    |

## Clusters ranked by intracluster movement / self-containment

|   cluster |   internal | internal_share_of_touching   | internal_share_of_outgoing   |   total_trips_touching_cluster | top_zones_by_activity                                                                                                                                                                                                                                            |
|----------:|-----------:|:-----------------------------|:-----------------------------|-------------------------------:|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|         2 |    306,641 | 49.55%                       | 63.32%                       |                        618,855 | East Village (Manhattan); West Village (Manhattan); Murray Hill (Manhattan); Union Sq (Manhattan); East Chelsea (Manhattan); Penn Station/Madison Sq West (Manhattan); Gramercy (Manhattan); Greenwich Village South (Manhattan)                                 |
|         6 |    189,807 | 38.80%                       | 60.10%                       |                        489,167 | Times Sq/Theatre District (Manhattan); Midtown Center (Manhattan); Clinton East (Manhattan); Lincoln Square East (Manhattan); Upper East Side South (Manhattan); Upper East Side North (Manhattan); Upper West Side South (Manhattan); Midtown North (Manhattan) |
|         5 |     16,681 | 17.52%                       | 27.81%                       |                         95,212 | JFK Airport (Queens); Williamsburg (North Side) (Brooklyn); Park Slope (Brooklyn); Williamsburg (South Side) (Brooklyn); Greenpoint (Brooklyn); Brooklyn Heights (Brooklyn); Boerum Hill (Brooklyn); East Williamsburg (Brooklyn)                                |
|         3 |      6,820 | 12.69%                       | 19.53%                       |                         53,724 | LaGuardia Airport (Queens); Astoria (Queens); Long Island City/Hunters Point (Queens); East Elmhurst (Queens); Sunnyside (Queens); Jackson Heights (Queens); Forest Hills (Queens); Steinway (Queens)                                                            |
|         0 |      1,342 | 11.58%                       | 37.87%                       |                         11,590 | South Ozone Park (Queens); Jamaica (Queens); Baisley Park (Queens); Richmond Hill (Queens); Briarwood/Jamaica Hills (Queens); Springfield Gardens South (Queens); South Jamaica (Queens); Saint Albans (Queens)                                                  |
|         1 |      1,168 | 16.19%                       | 54.55%                       |                          7,215 | Mott Haven/Port Morris (Bronx); East Concourse/Concourse Village (Bronx); Spuyten Duyvil/Kingsbridge (Bronx); West Concourse (Bronx); Riverdale/North Riverdale/Fieldston (Bronx); Van Cortlandt Village (Bronx); Melrose South (Bronx); Mount Hope (Bronx)      |
|         4 |        372 | 8.25%                        | 42.22%                       |                          4,508 | Bay Ridge (Brooklyn); Midwood (Brooklyn); Borough Park (Brooklyn); Marine Park/Mill Basin (Brooklyn); Sunset Park East (Brooklyn); Bensonhurst West (Brooklyn); Homecrest (Brooklyn); Coney Island (Brooklyn)                                                    |

## Top 20 external cluster-to-cluster movements

|   from_cluster |   to_cluster |   trips |
|---------------:|-------------:|--------:|
|              2 |            6 | 148,026 |
|              6 |            2 | 111,571 |
|              2 |            5 |  21,457 |
|              5 |            2 |  13,988 |
|              5 |            6 |  12,984 |
|              3 |            6 |  11,506 |
|              3 |            2 |   8,533 |
|              5 |            3 |   6,964 |
|              6 |            5 |   6,897 |
|              5 |            0 |   6,209 |
|              2 |            3 |   5,958 |
|              3 |            5 |   5,613 |
|              6 |            3 |   5,106 |
|              5 |            4 |   1,990 |
|              6 |            1 |   1,850 |
|              3 |            0 |   1,204 |
|              5 |            1 |   1,161 |
|              2 |            1 |   1,045 |
|              3 |            1 |     877 |
|              2 |            4 |     852 |
