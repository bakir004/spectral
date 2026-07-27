# k=8 Cluster 7 taxi-attribute interpretation

This note records evidence that the new Manhattan cluster appearing when moving from `k=7` to `k=8` is behaviorally distinct in the yellow taxi data.

## Context

In the all-day spectral clustering with `k=8`, Manhattan separates into three meaningful parts:

- **Cluster 1**: lower/midtown Manhattan core
- **Cluster 6**: Upper West Side / Harlem / Washington Heights / Inwood corridor
- **Cluster 7**: Midtown East / Upper East Side / Lincoln Square / Central Park-edge corridor

The key question was whether cluster 7 is just a geographic artifact or whether it has a distinct taxi-mobility profile.

## Taxi-attribute evidence

Taxi attributes were summarized by pickup cluster using:

```text
all_day_k8_clusters_min100/k8_taxi_attribute_summary_by_pickup_cluster.csv
```

Cluster 7 stands out in several ways.

### 1. Very high ride volume

Cluster 7 has about **1.29 million pickup rides**, making it the second-largest pickup cluster after cluster 1.

```text
cluster 1: ~1.53M rides
cluster 7: ~1.29M rides
cluster 6: ~0.25M rides
```

This shows that cluster 7 is not a marginal residential area. It is a major all-day yellow-taxi market.

### 2. Short, dense Manhattan trips

Cluster 7 has one of the shortest median trip distances:

```text
cluster 7 median distance: ~1.43 miles
cluster 1 median distance: ~1.60 miles
cluster 6 median distance: ~1.64 miles
```

Outer-borough and airport clusters have much longer median distances. This suggests cluster 7 is dominated by dense, local Manhattan circulation rather than long-distance travel.

### 3. High credit-card and tipping profile

Cluster 7 has the highest credit-card share among the k=8 clusters:

```text
cluster 7 credit-card share: ~75.6%
cluster 1 credit-card share: ~69.7%
cluster 6 credit-card share: ~65.8%
```

It also has one of the highest card-tip percentages:

```text
cluster 7 median tip percentage: ~27.7%
cluster 1 median tip percentage: ~27.6%
cluster 6 median tip percentage: ~26.6%
```

Tips and payment type should not be treated as direct income measures, but they are consistent with a high-value, high-card-use Manhattan taxi market.

### 4. Strong CBD/congestion-zone connection

Cluster 7 has a much higher CBD congestion-fee share than the Upper Manhattan cluster:

```text
cluster 1 CBD congestion fee share: ~87.4%
cluster 7 CBD congestion fee share: ~57.0%
cluster 6 CBD congestion fee share: ~22.7%
```

This indicates that cluster 7 is much more connected to Manhattan's congestion-priced business core than cluster 6.

### 5. High internal circulation

Cluster 7 has a high same-cluster trip share:

```text
cluster 1 same-cluster share: ~65.2%
cluster 7 same-cluster share: ~56.3%
cluster 6 same-cluster share: ~38.6%
```

This means many trips starting in cluster 7 also end in cluster 7, suggesting a self-contained taxi circulation zone around Midtown East, the Upper East Side, Lincoln Square, and nearby central Manhattan areas.

## Interpretation

The taxi attributes support the claim that cluster 7 is behaviorally distinct from cluster 6 and from the outer-borough/airport clusters.

Cluster 7 is best interpreted as:

> a high-volume, short-distance, high-card-use, high-tip, CBD-connected Manhattan taxi corridor centered on Midtown East, the Upper East Side, Lincoln Square, and Central Park-edge zones.

By contrast, cluster 6 behaves more like:

> a more residential uptown corridor covering the Upper West Side, Harlem, Washington Heights, and Inwood, with lower ride volume, weaker CBD connection, and less internal taxi circulation.

Therefore, the transition from `k=7` to `k=8` is meaningful: the model separates a broad northern Manhattan group into two different mobility regimes.

## Additional socioeconomic support to use later

This interpretation can also be supported with external socioeconomic data, especially Census/ACS income data.

Potential Census/ACS variables:

```text
B19013_001E = Median household income
B19001      = Household income distribution
B19001_017E = Households earning $200,000 or more
B25077_001E = Median home value
B25105_001E = Median monthly housing costs
```

Possible sources:

- NYC Population FactFinder
- NYC Planning ACS/NTA data downloads
- Census Reporter
- IPUMS NHGIS
- Census API, if accessible later

The claim to test later:

> Cluster 7 should align with higher-income / higher-property-value areas than cluster 6, especially around the Upper East Side, Midtown East, Lincoln Square, and nearby central Manhattan zones.

Current PLUTO proxy evidence already supports this: cluster 7 has much higher assessed-value-per-residential-square-foot than cluster 6. Census/ACS income data would provide a stronger direct socioeconomic validation.
