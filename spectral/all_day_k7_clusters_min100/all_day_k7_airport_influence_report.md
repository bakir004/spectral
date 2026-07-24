# All-day k=7 airport influence inside airport clusters

Airport zones:

- JFK Airport: LocationID `132`, cluster `1`
- LaGuardia Airport: LocationID `138`, cluster `4`

For each taxi zone inside the JFK and LaGuardia clusters, this counts all-day taxi rides between that zone and each airport, both directions. Cluster-level summaries exclude the airport zones themselves to measure the surrounding catchment/AoE.

Definitions:

- `total_JFK` = zone → JFK + JFK → zone
- `total_LGA` = zone → LaGuardia + LaGuardia → zone
- `jfk_share` = total_JFK / (total_JFK + total_LGA)
- `dominant_airport`: JFK-dominant if jfk_share > 0.60, LGA-dominant if lga_share > 0.60, otherwise mixed/boundary.

## Cluster-level airport influence summary

|   cluster |   n_zones |   n_zones_with_airport_trips |   total_JFK |   total_LGA |   total_airport_related |   median_jfk_share |   mean_jfk_share |   matching_zones |   jfk_share_of_cluster_airport_trips |   lga_share_of_cluster_airport_trips |   matching_zone_share | cluster_airport_identity   |
|----------:|----------:|-----------------------------:|------------:|------------:|------------------------:|-------------------:|-----------------:|-----------------:|-------------------------------------:|-------------------------------------:|----------------------:|:---------------------------|
|         1 |        33 |                           33 |      18,597 |       2,958 |                  21,555 |              0.872 |            0.831 |               33 |                                0.863 |                                0.137 |                 1     | JFK cluster                |
|         4 |        28 |                           28 |      11,840 |       7,590 |                  19,430 |              0.55  |            0.585 |               10 |                                0.609 |                                0.391 |                 0.357 | LGA cluster                |

## Zone-level airport influence in JFK/LGA clusters

|   cluster |   LocationID | Zone                             | Borough   |   total_JFK |   total_LGA |   total_airport_related |   jfk_share |   lga_share | dominant_airport   |   matches_cluster_airport |
|----------:|-------------:|:---------------------------------|:----------|------------:|------------:|------------------------:|------------:|------------:|:-------------------|--------------------------:|
|         1 |          132 | JFK Airport                      | Queens    |           0 |       2,997 |                   2,997 |       0     |       1     | LGA-dominant       |                         0 |
|         1 |           10 | Baisley Park                     | Queens    |       2,444 |         122 |                   2,566 |       0.952 |       0.048 | JFK-dominant       |                         1 |
|         1 |          216 | South Ozone Park                 | Queens    |       2,421 |         140 |                   2,561 |       0.945 |       0.055 | JFK-dominant       |                         1 |
|         1 |           95 | Forest Hills                     | Queens    |       1,360 |         674 |                   2,034 |       0.669 |       0.331 | JFK-dominant       |                         1 |
|         1 |          130 | Jamaica                          | Queens    |       1,139 |         163 |                   1,302 |       0.875 |       0.125 | JFK-dominant       |                         1 |
|         1 |          219 | Springfield Gardens South        | Queens    |       1,139 |          33 |                   1,172 |       0.972 |       0.028 | JFK-dominant       |                         1 |
|         1 |           28 | Briarwood/Jamaica Hills          | Queens    |         767 |          89 |                     856 |       0.896 |       0.104 | JFK-dominant       |                         1 |
|         1 |          197 | Richmond Hill                    | Queens    |         725 |         112 |                     837 |       0.866 |       0.134 | JFK-dominant       |                         1 |
|         1 |          215 | South Jamaica                    | Queens    |         757 |          55 |                     812 |       0.932 |       0.068 | JFK-dominant       |                         1 |
|         1 |          205 | Saint Albans                     | Queens    |         701 |          56 |                     757 |       0.926 |       0.074 | JFK-dominant       |                         1 |
|         1 |          134 | Kew Gardens                      | Queens    |         574 |         142 |                     716 |       0.802 |       0.198 | JFK-dominant       |                         1 |
|         1 |          135 | Kew Gardens Hills                | Queens    |         435 |         183 |                     618 |       0.704 |       0.296 | JFK-dominant       |                         1 |
|         1 |          218 | Springfield Gardens North        | Queens    |         578 |          34 |                     612 |       0.944 |       0.056 | JFK-dominant       |                         1 |
|         1 |          124 | Howard Beach                     | Queens    |         542 |          25 |                     567 |       0.956 |       0.044 | JFK-dominant       |                         1 |
|         1 |          203 | Rosedale                         | Queens    |         492 |          28 |                     520 |       0.946 |       0.054 | JFK-dominant       |                         1 |
|         1 |          139 | Laurelton                        | Queens    |         430 |          23 |                     453 |       0.949 |       0.051 | JFK-dominant       |                         1 |
|         1 |           38 | Cambria Heights                  | Queens    |         424 |          21 |                     445 |       0.953 |       0.047 | JFK-dominant       |                         1 |
|         1 |          258 | Woodhaven                        | Queens    |         381 |          56 |                     437 |       0.872 |       0.128 | JFK-dominant       |                         1 |
|         1 |          191 | Queens Village                   | Queens    |         361 |          60 |                     421 |       0.857 |       0.143 | JFK-dominant       |                         1 |
|         1 |          131 | Jamaica Estates                  | Queens    |         297 |         118 |                     415 |       0.716 |       0.284 | JFK-dominant       |                         1 |
|         1 |           86 | Far Rockaway                     | Queens    |         333 |          26 |                     359 |       0.928 |       0.072 | JFK-dominant       |                         1 |
|         1 |           19 | Bellerose                        | Queens    |         286 |          43 |                     329 |       0.869 |       0.131 | JFK-dominant       |                         1 |
|         1 |           16 | Bayside                          | Queens    |         179 |         134 |                     313 |       0.572 |       0.428 | mixed/boundary     |                         1 |
|         1 |          121 | Hillcrest/Pomonok                | Queens    |         213 |         100 |                     313 |       0.681 |       0.319 | JFK-dominant       |                         1 |
|         1 |          180 | Ozone Park                       | Queens    |         288 |          14 |                     302 |       0.954 |       0.046 | JFK-dominant       |                         1 |
|         1 |           64 | Douglaston                       | Queens    |         205 |          79 |                     284 |       0.722 |       0.278 | JFK-dominant       |                         1 |
|         1 |           15 | Bay Terrace/Fort Totten          | Queens    |         140 |         135 |                     275 |       0.509 |       0.491 | mixed/boundary     |                         1 |
|         1 |           98 | Fresh Meadows                    | Queens    |         141 |          84 |                     225 |       0.627 |       0.373 | JFK-dominant       |                         1 |
|         1 |          175 | Oakland Gardens                  | Queens    |         171 |          54 |                     225 |       0.76  |       0.24  | JFK-dominant       |                         1 |
|         1 |            9 | Auburndale                       | Queens    |         115 |          66 |                     181 |       0.635 |       0.365 | JFK-dominant       |                         1 |
|         1 |          201 | Rockaway Park                    | Queens    |         166 |          12 |                     178 |       0.933 |       0.067 | JFK-dominant       |                         1 |
|         1 |          117 | Hammels/Arverne                  | Queens    |         152 |          12 |                     164 |       0.927 |       0.073 | JFK-dominant       |                         1 |
|         1 |          101 | Glen Oaks                        | Queens    |         112 |          44 |                     156 |       0.718 |       0.282 | JFK-dominant       |                         1 |
|         1 |          122 | Hollis                           | Queens    |         129 |          21 |                     150 |       0.86  |       0.14  | JFK-dominant       |                         1 |
|         4 |          138 | LaGuardia Airport                | Queens    |       2,997 |           0 |                   2,997 |       1     |       0     | JFK-dominant       |                         0 |
|         4 |          145 | Long Island City/Hunters Point   | Queens    |       1,122 |         728 |                   1,850 |       0.606 |       0.394 | JFK-dominant       |                         0 |
|         4 |           93 | Flushing Meadows-Corona Park     | Queens    |       1,706 |          49 |                   1,755 |       0.972 |       0.028 | JFK-dominant       |                         0 |
|         4 |            7 | Astoria                          | Queens    |         720 |         877 |                   1,597 |       0.451 |       0.549 | mixed/boundary     |                         1 |
|         4 |          129 | Jackson Heights                  | Queens    |         645 |         842 |                   1,487 |       0.434 |       0.566 | mixed/boundary     |                         1 |
|         4 |          226 | Sunnyside                        | Queens    |         871 |         580 |                   1,451 |       0.6   |       0.4   | JFK-dominant       |                         0 |
|         4 |           82 | Elmhurst                         | Queens    |       1,017 |         210 |                   1,227 |       0.829 |       0.171 | JFK-dominant       |                         0 |
|         4 |          223 | Steinway                         | Queens    |         589 |         628 |                   1,217 |       0.484 |       0.516 | mixed/boundary     |                         1 |
|         4 |           92 | Flushing                         | Queens    |         503 |         545 |                   1,048 |       0.48  |       0.52  | mixed/boundary     |                         1 |
|         4 |           70 | East Elmhurst                    | Queens    |         423 |         596 |                   1,019 |       0.415 |       0.585 | mixed/boundary     |                         1 |
|         4 |          157 | Maspeth                          | Queens    |         687 |          98 |                     785 |       0.875 |       0.125 | JFK-dominant       |                         0 |
|         4 |          260 | Woodside                         | Queens    |         413 |         308 |                     721 |       0.573 |       0.427 | mixed/boundary     |                         0 |
|         4 |          179 | Old Astoria                      | Queens    |         335 |         338 |                     673 |       0.498 |       0.502 | mixed/boundary     |                         1 |
|         4 |           56 | Corona                           | Queens    |         508 |         119 |                     627 |       0.81  |       0.19  | JFK-dominant       |                         0 |
|         4 |          196 | Rego Park                        | Queens    |         424 |         127 |                     551 |       0.77  |       0.23  | JFK-dominant       |                         0 |
|         4 |          146 | Long Island City/Queens Plaza    | Queens    |         226 |         297 |                     523 |       0.432 |       0.568 | mixed/boundary     |                         1 |
|         4 |          252 | Whitestone                       | Queens    |         225 |         176 |                     401 |       0.561 |       0.439 | mixed/boundary     |                         0 |
|         4 |          160 | Middle Village                   | Queens    |         246 |         144 |                     390 |       0.631 |       0.369 | JFK-dominant       |                         0 |
|         4 |          202 | Roosevelt Island                 | Manhattan |         188 |         151 |                     339 |       0.555 |       0.445 | mixed/boundary     |                         0 |
|         4 |          102 | Glendale                         | Queens    |         255 |          63 |                     318 |       0.802 |       0.198 | JFK-dominant       |                         0 |
|         4 |          171 | Murray Hill-Queens               | Queens    |         152 |         131 |                     283 |       0.537 |       0.463 | mixed/boundary     |                         0 |
|         4 |           83 | Elmhurst/Maspeth                 | Queens    |         107 |         170 |                     277 |       0.386 |       0.614 | LGA-dominant       |                         1 |
|         4 |           53 | College Point                    | Queens    |         110 |         103 |                     213 |       0.516 |       0.484 | mixed/boundary     |                         0 |
|         4 |          173 | North Corona                     | Queens    |         111 |          91 |                     202 |       0.55  |       0.45  | mixed/boundary     |                         0 |
|         4 |          193 | Queensbridge/Ravenswood          | Queens    |          87 |          92 |                     179 |       0.486 |       0.514 | mixed/boundary     |                         1 |
|         4 |          192 | Queensboro Hill                  | Queens    |          74 |          38 |                     112 |       0.661 |       0.339 | JFK-dominant       |                         0 |
|         4 |           73 | East Flushing                    | Queens    |          59 |          48 |                     107 |       0.551 |       0.449 | mixed/boundary     |                         0 |
|         4 |          194 | Randalls Island                  | Manhattan |          24 |          22 |                      46 |       0.522 |       0.478 | mixed/boundary     |                         0 |
|         4 |          207 | Saint Michaels Cemetery/Woodside | Queens    |          13 |          19 |                      32 |       0.406 |       0.594 | mixed/boundary     |                         1 |

Main interpretation: if zones in the JFK cluster mostly have higher `total_JFK` than `total_LGA`, and zones in the LGA cluster mostly have higher `total_LGA` than `total_JFK`, this supports the interpretation of airport catchment areas / airport zones of influence.
