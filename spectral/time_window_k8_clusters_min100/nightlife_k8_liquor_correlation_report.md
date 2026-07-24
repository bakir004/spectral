# Nightlife k=8 clusters vs. liquor-license concentration

This report compares the **k=8 nightlife spectral clusters** against liquor-license counts by NYC taxi zone.

Inputs:

- `taxi_flow_clusters_nightlife_k8_min100_labels.csv`
- `liquor_license_analysis/liquor_license_counts_by_taxi_zone.csv`

Only zones active in the nightlife clustering are used, i.e. zones with `cluster >= 0` after applying the minimum activity threshold of 100 rides. This gives **218 active taxi zones**.

Two license measures are considered:

1. `liquor_license_count`: all liquor licenses assigned to a taxi zone.
2. `nightlife_license_count`: subset of licenses more directly associated with nightlife activity.

The overall active-zone averages are:

| Measure | Overall mean per active zone |
|---|---:|
| Liquor licenses | 105.77 |
| Nightlife licenses | 63.36 |

The clusters of interest are **0, 2, 6, and 7**.

## Summary table

| Cluster | Zones | Liquor mean | Liquor lift vs avg | Nightlife mean | Nightlife lift vs avg | Interpretation |
|---:|---:|---:|---:|---:|---:|---|
| 0 | 37 | 182.35 | 1.72x | 150.62 | 2.38x | Strong nightlife cluster |
| 2 | 43 | 111.91 | 1.06x | 59.70 | 0.94x | Moderate liquor presence, not strongly nightlife-heavy overall |
| 6 | 29 | 106.52 | 1.01x | 53.72 | 0.85x | Approximately average liquor, below-average nightlife |
| 7 | 25 | 115.48 | 1.09x | 77.36 | 1.22x | Mild nightlife signal |

## Correlation-style indicators

Point-biserial correlation treats membership in a given cluster as a binary variable and compares it with license counts.

| Measure | Cluster | Point-biserial r | Mean lift vs avg | Result |
|---|---:|---:|---:|---|
| Liquor licenses | 0 | 0.385 | 1.72x | Positive association |
| Liquor licenses | 2 | 0.034 | 1.06x | Very weak / almost neutral |
| Liquor licenses | 6 | 0.003 | 1.01x | No meaningful association |
| Liquor licenses | 7 | 0.039 | 1.09x | Very weak positive association |
| Nightlife licenses | 0 | 0.514 | 2.38x | Strong positive association |
| Nightlife licenses | 2 | -0.024 | 0.94x | No positive association |
| Nightlife licenses | 6 | -0.049 | 0.85x | Slightly below average |
| Nightlife licenses | 7 | 0.066 | 1.22x | Weak positive association |

## Relative nightlife interpretation

Cluster 0 is the clearest nightlife-related cluster. It has only **37 of 218 active zones** (**17.0%** of active zones), but contains:

- **29.3%** of all liquor licenses,
- **40.4%** of nightlife-related licenses.

Its mean nightlife-license count is **2.38 times** the active-zone average. This makes cluster 0 the strongest evidence that the spectral clustering is capturing a functional nightlife core. The top zones in this cluster include East Village, Times Square/Theatre District, Midtown Center, Midtown South, Lower East Side, West Village, Union Square, Penn Station/Madison Square West, West Chelsea/Hudson Yards, and East Chelsea.

Cluster 2 contains several recognizable Brooklyn nightlife areas, including Park Slope, Williamsburg, Greenpoint, Bushwick, Crown Heights North, Fort Greene, Boerum Hill, and Prospect Heights. However, as a full cluster it is only slightly above average for total liquor licenses and slightly below average for nightlife-specific licenses. Its nightlife lift is **0.94x**, so it should not be described as a globally strong nightlife cluster. A better interpretation is that cluster 2 contains **localized Brooklyn nightlife subareas**, but also enough lower-license zones that the cluster average is diluted.

Cluster 6 contains Queens areas such as Astoria, Long Island City/Hunters Point, Jackson Heights, Ridgewood, Forest Hills, Sunnyside, Elmhurst, and Steinway. Despite some high-license zones, the cluster average is approximately equal to the overall average for total liquor licenses and below average for nightlife licenses. Its nightlife lift is **0.85x**, so it does not provide strong evidence of a nightlife cluster overall.

Cluster 7 has a mild nightlife signal. Its nightlife-license mean is **1.22 times** the overall active-zone average. It includes zones such as Clinton East, Midtown North, Lincoln Square East, Upper West Side South, Upper East Side South, Yorkville West, and Lenox Hill. This suggests a secondary Manhattan nightlife/entertainment-residential corridor, but the relationship is much weaker than for cluster 0.

## Conclusion

Among clusters 0, 2, 6, and 7, the strongest nightlife correlation is clearly in **cluster 0**. Cluster 7 has a weaker but still above-average nightlife signal. Clusters 2 and 6 contain some well-known nightlife zones, but their overall license densities are not high enough to classify the entire clusters as strongly nightlife-related.

Therefore, the evidence supports the following ranking by relative nightlife association:

1. **Cluster 0**: strong nightlife cluster.
2. **Cluster 7**: mild/secondary nightlife cluster.
3. **Cluster 2**: localized nightlife pockets, but not strong as a whole.
4. **Cluster 6**: not nightlife-heavy overall.

This is useful for the paper because it shows that spectral clusters are not simply administrative areas. They can isolate functional urban zones, but the interpretation must be validated with external data. In this case, liquor-license data strongly validates cluster 0 as a nightlife-related functional area, while clusters 2, 6, and 7 require more nuanced interpretation.
