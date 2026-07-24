# Scientific Paper Idea Conversation

## User message

I want to write a scientific paper based on this called **Exposing ffunctional clusters with spectral graph theory**, where the point is the taxi dataset in the BSc thesis. The flow of the paper should be this:

First I introduce spectral theory and clustering but very shortly compared to my thesis, like a summary. Then I present the clustering on the taxi dataset in the same way as in the thesis.

From now on, this is new stuff that isn't in the thesis: I measure the clustering against the administrative boroughs of New York and see that it isn't very precise and matching, but that's the point. Clustering reveals structure that doesn't really match some predetermined groups like in this case these boroughs.

I compare the functional groups of taxi rides with real world data of what parts of NYC have most taxi traffic and in which parts. Also, very important, I compare traffic based on the time of day, and try to look out for, say, many taxi rides at night when people are coming back home from night clubs, and maybe taxi rides during the working hours for business district or others. I will need your help to give me more ideas.

This will conclude the scientific paper about clustering exposing functional groups, and my main point would be: we can separate a domain into parts for some purpose, but it is better to treat domains not based on properties of the elements we're dividing, but based on their shared behaviour, since properties are less meaningful than the behaviour.

For example — and I'm not racist — if we are trying to measure success of white people and black people, if a black person grew up around white people, then he shares similar behaviour, and then should be treated for analysis not based on race, but his behaviour, which is different if he were in a different environment.

What do you think?

---

## Assistant response

I think the paper idea is **strong**, and it has a clear research message:

> Administrative or predefined divisions do not necessarily reflect how a system actually behaves. Spectral clustering on taxi-flow graphs can reveal functional urban regions based on mobility behavior rather than official boundaries.

That is a good scientific-paper angle.

One small note: your race example is understandable as an intuition, but I would **not use it in the paper**. It is socially sensitive and could distract from the technical argument. Use urban examples instead: boroughs, neighborhoods, business districts, nightlife areas, airports, tourist zones, residential zones.

A safer version of your main point:

> Spatial units should not always be grouped according to administrative labels or static attributes. For many analytical tasks, it is more meaningful to group them according to observed interaction patterns, such as mobility flows.

---

## Suggested paper title

Your title has a typo: **ffunctional** → **functional**.

Use:

> **Exposing functional clusters with spectral graph theory**

Or slightly more formal:

> **Exposing Functional Urban Clusters with Spectral Graph Theory**

The second one is more specific and probably better for the taxi dataset.

---

## Proposed paper structure

### 1. Introduction

Explain the problem:

- Cities are usually divided into administrative regions: boroughs, districts, taxi zones.
- But human mobility does not always follow these boundaries.
- Taxi rides create a weighted graph of movement between zones.
- Spectral graph theory can reveal groups of zones that are strongly connected by actual movement.
- These groups can be interpreted as **functional urban clusters**.

Possible thesis statement:

> This paper investigates whether spectral clustering of New York City taxi flows reveals functional urban regions that differ from official borough boundaries, and how these clusters vary across different periods of the day.

---

### 2. Short background: spectral graph theory and spectral clustering

This should be much shorter than your BSc thesis.

Include only:

- graph representation;
- adjacency/similarity matrix \(W\);
- degree matrix \(D\);
- normalized Laplacian:

\[
L_{sym}=I-D^{-1/2}WD^{-1/2}
\]

- eigenvectors as spectral embedding;
- \(k\)-means on the embedding.

Do not include long proofs. Maybe one paragraph of intuition:

> The smallest eigenvectors of the Laplacian encode slowly varying functions on the graph. Therefore, nodes that are strongly connected tend to receive similar coordinates in the spectral embedding.

---

### 3. Dataset and graph construction

Use your NYC taxi dataset section from the thesis.

Describe:

- Yellow taxi trip data, January 2025;
- pickup zone;
- dropoff zone;
- taxi zone shapefile;
- each taxi zone as a node;
- rides as edges.

Important choice: because taxi rides are directed, but standard spectral clustering usually uses an undirected symmetric graph. So define something like:

\[
W_{ij}=T_{ij}+T_{ji}
\]

where \(T_{ij}\) is the number of rides from zone \(i\) to zone \(j\).

Possible variants:

- full day graph;
- morning graph;
- afternoon graph;
- evening graph;
- night graph.

---

### 4. Spectral clustering of taxi zones

This is your thesis part.

Show:

- base map of taxi zones;
- heatmaps of pickup/dropoff activity;
- spectral clusters on the NYC map;
- maybe compare several values of \(k\), e.g. \(k=4,5,6,8\).

You can discuss likely clusters:

- Manhattan core;
- airports;
- Brooklyn/Queens mixed mobility regions;
- nightlife/central Manhattan zones;
- outer borough low-traffic zones.

---

### 5. Comparison with administrative boroughs

This is the new important part.

You compare your clusters to NYC borough labels:

- Manhattan,
- Brooklyn,
- Queens,
- Bronx,
- Staten Island,
- maybe EWR if included separately.

Use quantitative metrics:

#### Adjusted Rand Index

\[
ARI
\]

Measures agreement between spectral clusters and borough labels.

#### Normalized Mutual Information

\[
NMI
\]

Measures shared information between cluster assignment and borough assignment.

#### Purity

For each spectral cluster, check which borough dominates.

Example interpretation:

> Low ARI/NMI does not mean the clustering failed. Instead, it suggests that mobility-based functional regions do not coincide with administrative boundaries.

This is central to your argument.

---

### 6. Functional interpretation of clusters

This is where you compare clusters to real-world city behavior.

Ideas to analyze:

#### A. Total taxi activity per cluster

For each cluster:

- number of pickups;
- number of dropoffs;
- internal rides within the cluster;
- rides leaving the cluster;
- rides entering the cluster.

This can tell you whether a cluster is:

- self-contained,
- mostly origin,
- mostly destination,
- transit hub.

#### B. Internal mobility ratio

Define:

\[
r_C = \frac{\text{rides within cluster } C}{\text{all rides involving cluster } C}
\]

High value means the cluster is functionally self-contained.

#### C. Inflow/outflow balance

\[
b_C = \frac{\text{dropoffs in } C - \text{pickups in } C}{\text{dropoffs in } C + \text{pickups in } C}
\]

Interpretation:

- positive: destination-heavy cluster;
- negative: origin-heavy cluster;
- near zero: balanced.

#### D. Airport behavior

Airports may form separate or special clusters because rides to/from JFK, LaGuardia, Newark behave differently from ordinary neighborhood mobility.

#### E. Manhattan dominance

Central Manhattan may not behave like one borough. It may split into:

- Midtown/business/tourism;
- Lower Manhattan/financial district;
- nightlife areas;
- residential edges.

This supports your point that boroughs are too coarse.

---

### 7. Time-of-day analysis

This is probably the strongest addition.

Split the day into periods, for example:

| Period | Time |
|---|---|
| Night | 00:00–06:00 |
| Morning commute | 06:00–10:00 |
| Midday | 10:00–16:00 |
| Evening commute | 16:00–20:00 |
| Late evening | 20:00–24:00 |

Then construct a separate graph for each period and cluster each graph.

Questions to ask:

#### Morning commute

Expected:

- many rides into Midtown, Financial District, business areas;
- pickups from residential zones;
- strong flows toward Manhattan.

#### Working hours

Expected:

- high within-Manhattan movement;
- business/tourist movement;
- airport-to-Manhattan rides;
- shorter trips.

#### Evening commute

Expected:

- flows out of business districts;
- Manhattan to residential Brooklyn/Queens/Bronx;
- dropoffs in residential areas.

#### Night / late evening

Expected:

- nightlife zones become important:
  - Lower East Side,
  - East Village,
  - Williamsburg,
  - Midtown,
  - Chelsea,
  - West Village;
- more rides from entertainment districts to residential zones;
- airports may remain active but with different pattern.

You could measure for each cluster:

- hourly pickup curve;
- hourly dropoff curve;
- peak hour;
- entropy of activity over time;
- ratio of night activity to daytime activity.

Example metric:

\[
NightRatio_C = \frac{\text{rides in cluster } C \text{ between 22:00 and 04:00}}{\text{all rides in cluster } C}
\]

Clusters with high night ratio may correspond to nightlife or late-return residential flows.

---

## Main scientific contribution

Your contribution could be stated like this:

> The paper demonstrates that spectral clustering of taxi-flow graphs reveals mobility-based functional regions of New York City that only partially align with administrative boroughs. This mismatch is not a weakness of the method, but evidence that functional urban structure is defined by shared mobility behavior rather than static geographic labels.

That is a good argument.

---

## Be careful with the philosophical conclusion

Your general claim is good, but phrase it carefully.

Instead of:

> properties are less meaningful than behavior

say:

> For many analytical tasks, behavioral similarity may be more informative than static categorical attributes.

This is more scientific and less absolute.

Better final statement:

> Administrative categories remain useful for governance, but they are not always the most appropriate units for modeling mobility, demand, or urban function. Spectral clustering offers a data-driven way to identify regions whose elements are connected by shared behavior.

---

## User follow-up: max-cut idea, directed divergence, and choosing k

Okay, I just thought of some ideas: since clustering splits based on mincut, I can reverse the idea and split on max cut so I can find the clusters that have the most traffic between them. Also, I'm thinking of proving this point by somehow trying to measure the divergence of the graph at one cluster's node in a directed graph representation, to actually see how much outgoing traffic there is.

Also I have a question: since spectral clustering requires a parameter k to be set, how do I defend a certain k I chose? How do I handle that parameter?

---

## Assistant response

Your ideas are good, but I would slightly reframe them so they become scientifically clean.

### 1. About “reverse min-cut” / max-cut idea

Spectral clustering is related to finding groups with:

- high internal similarity/flow;
- low external cut.

In taxi terms:

> zones in the same cluster exchange many rides with each other, and relatively fewer rides with zones outside the cluster.

Your idea is:

> What if I look for pairs of clusters with the strongest traffic between them?

That is useful, but I would **not call it max-cut clustering** directly unless you are actually solving a max-cut problem. Max-cut usually means partitioning a graph so that the total edge weight crossing the partition is maximized. In mobility analysis, that would intentionally separate strongly connected zones into different groups, which is opposite of clustering.

Instead, call it something like:

### Inter-cluster flow analysis

After obtaining spectral clusters, measure:

\[
F_{ab} = \sum_{i \in C_a}\sum_{j \in C_b} T_{ij}
\]

where \(T_{ij}\) is the number of taxi trips from zone \(i\) to zone \(j\).

Then \(F_{ab}\) tells you how much traffic goes from cluster \(a\) to cluster \(b\).

This gives you a **cluster-level mobility graph**:

- nodes = clusters;
- directed weighted edges = number of rides between clusters.

That is a very good addition to the paper.

You can then say:

> Spectral clustering identifies internally coherent functional regions. Inter-cluster flow analysis then reveals which functional regions are most strongly connected to each other.

This is stronger than trying to reverse the algorithm.

---

### 2. Directed graph divergence idea

This is also very good.

Because taxi trips are naturally directed:

\[
T_{ij} = \text{number of rides from zone } i \text{ to zone } j
\]

For a zone \(i\), define:

\[
\operatorname{out}(i)=\sum_j T_{ij}
\]

\[
\operatorname{in}(i)=\sum_j T_{ji}
\]

Then define net flow/divergence:

\[
\operatorname{div}(i)=\operatorname{out}(i)-\operatorname{in}(i)
\]

Interpretation:

- \(\operatorname{div}(i)>0\): more pickups than dropoffs; zone acts as a source.
- \(\operatorname{div}(i)<0\): more dropoffs than pickups; zone acts as a sink.
- \(\operatorname{div}(i)\approx 0\): balanced zone.

For a whole cluster \(C\):

\[
\operatorname{out}(C)=\sum_{i\in C}\sum_{j\notin C}T_{ij}
\]

\[
\operatorname{in}(C)=\sum_{i\notin C}\sum_{j\in C}T_{ij}
\]

\[
\operatorname{div}(C)=\operatorname{out}(C)-\operatorname{in}(C)
\]

Or normalized:

\[
\operatorname{DivRatio}(C)
=
\frac{\operatorname{out}(C)-\operatorname{in}(C)}
{\operatorname{out}(C)+\operatorname{in}(C)}
\]

This is excellent for interpretation.

Example:

- morning: residential cluster may have positive divergence, sending people out;
- business district may have negative divergence, receiving people;
- evening: signs may reverse;
- nightlife zones may be positive late at night if people leave them by taxi.

This directly supports the “functional clusters” argument.

---

### 3. Important distinction: clustering graph vs flow graph

For spectral clustering, you may use a symmetric matrix:

\[
W_{ij}=T_{ij}+T_{ji}
\]

because standard spectral clustering works best on undirected similarity graphs.

But for interpretation, you should preserve the directed matrix \(T\).

So the pipeline can be:

1. Build directed taxi-flow matrix:

\[
T_{ij} = \text{rides from zone } i \text{ to zone } j
\]

2. Symmetrize for spectral clustering:

\[
W_{ij}=T_{ij}+T_{ji}
\]

3. Perform spectral clustering on \(W\).

4. Interpret clusters using directed \(T\), using:

- inflow;
- outflow;
- divergence;
- inter-cluster flows;
- time-of-day variation.

This is a very defensible methodology.

---

## 4. How to defend the choice of \(k\)

This is important. Spectral clustering requires choosing the number of clusters \(k\), so you need a principled way to justify it.

### A. Eigengap heuristic

This is the most natural method for spectral clustering.

Compute the smallest eigenvalues:

\[
0=\lambda_1 \leq \lambda_2 \leq \cdots \leq \lambda_n
\]

Then look for a large gap:

\[
\lambda_{k+1}-\lambda_k
\]

If the gap after \(\lambda_k\) is large, it suggests \(k\) clusters.

Reason:

- small eigenvalues correspond to weakly connected components or near-components;
- if \(\lambda_1,\ldots,\lambda_k\) are small and \(\lambda_{k+1}\) jumps, the graph approximately has \(k\) coherent groups.

So you can plot:

> eigenvalue index vs eigenvalue

and choose \(k\) at the visible elbow/gap.

In the paper, say:

> The number of clusters was selected using the eigengap heuristic, by identifying values of \(k\) after which the Laplacian spectrum exhibits a significant increase.

---

### B. Stability analysis across \(k\)

Try several values, for example:

\[
k \in \{4,5,6,7,8,9,10\}
\]

Then show that your main conclusion is stable:

- clusters do not match boroughs exactly for all reasonable \(k\);
- functional patterns persist;
- Manhattan/airports/nightlife/business areas remain meaningful.

This is scientifically stronger than choosing one \(k\) only.

You can write:

> Since no unique ground-truth number of functional urban regions exists, we evaluate several values of \(k\) and focus on structures that remain stable across nearby choices.

---

### C. Compare with borough count

NYC has five boroughs, plus sometimes airport/external zones.

You can choose:

\[
k=5
\]

as a direct comparison with boroughs.

But be careful: if you choose \(k=5\), you are partly forcing the same number of groups as boroughs.

This is useful for one experiment:

> To compare mobility-based clusters with administrative boroughs, we first set \(k=5\), matching the number of boroughs.

Then later:

> Additional values of \(k\) were tested to examine whether finer functional divisions emerge.

This is probably the best narrative.

---

### D. Use clustering quality metrics

Because you do not have real ground-truth functional clusters, you cannot simply use ARI/NMI as objective optimization.

But you can use unsupervised scores:

#### Silhouette score in spectral embedding

After spectral embedding and \(k\)-means, compute silhouette score.

Higher means clusters are separated in embedding space.

#### Modularity

Treat the taxi graph as a weighted network and compute modularity of the partition:

\[
Q
\]

Higher modularity means more internal edge weight than expected under a null model.

This is very relevant.

#### Normalized cut value

Since spectral clustering approximates normalized cut, compute the final normalized cut for each \(k\).

Lower is better, but it often decreases with larger \(k\), so use it carefully.

---

### E. Interpretability

For an urban paper, interpretability matters.

A \(k\) is defensible if clusters correspond to meaningful urban functions:

- business core;
- airports;
- nightlife;
- residential zones;
- inter-borough connectors;
- tourist/hotel zones.

You can say:

> The selected value of \(k\) balances spectral evidence, partition quality, and interpretability.

That is a perfectly acceptable argument.

---

## Recommended strategy for the paper

Use a combination:

### Main experiment

Set:

\[
k=5
\]

because NYC has five boroughs, so this makes the comparison fair:

> Can five mobility-based clusters reproduce the five administrative boroughs?

Then show:

- they do not match very well;
- that mismatch is meaningful.

### Secondary experiment

Use eigengap to find natural \(k\).

Maybe the eigengap suggests \(k=6\), \(7\), or \(8\).

Then say:

> The natural mobility structure appears to require a different number of regions than the administrative partition.

### Robustness experiment

Show maps for several \(k\), e.g.:

\[
k=5,6,8
\]

and compare:

- ARI/NMI against boroughs;
- modularity;
- interpretability.

This makes the paper much more convincing.

---

## Suggested methodology paragraph

You can later use something like this in the paper:

> The number of clusters in spectral clustering is not known a priori, since functional urban regions do not have an established ground-truth partition. We therefore consider \(k\) both as a modeling parameter and as an object of analysis. First, \(k=5\) is used to enable direct comparison with the five administrative boroughs of New York City. Second, the eigengap heuristic is applied to the spectrum of the normalized Laplacian to identify natural scales of separation in the taxi-flow graph. Finally, nearby values of \(k\) are evaluated to test the stability and interpretability of the resulting clusters.

That is exactly how to defend it.

---

## User question: finding data to support expected functional clusters

Okay, how do I find data to support my functional clusters I expect?

---

## Assistant response

To support that your clusters are **functional clusters**, you need external data that describes what different parts of NYC actually do: business, residential, nightlife, airport, tourism, transit, etc. Then you compare your taxi-flow clusters against those external signals.

The goal is not to show that clusters match boroughs. The goal is to show:

> zones grouped by taxi behavior also share real-world urban function.

---

### 1. NYC TLC taxi zone metadata

Start with the official taxi zone shapefile / lookup table.

Useful fields usually include:

- `LocationID`
- `Borough`
- `Zone`
- `service_zone`

This lets you map each taxi zone to borough and named neighborhood.

Use it for:

- borough comparison;
- interpreting cluster names;
- mapping results.

Source: NYC TLC Taxi Zone Lookup / Taxi Zone Shapefile.

---

### 2. Pickup and dropoff intensity

You already have this from the taxi dataset.

For each zone or cluster, compute:

- total pickups;
- total dropoffs;
- pickups by hour;
- dropoffs by hour;
- internal trips;
- incoming trips;
- outgoing trips.

This is your most important behavioral evidence.

Example cluster interpretations:

- high pickups and dropoffs all day → central activity district;
- high morning dropoffs → business district;
- high evening pickups → office/commercial district emptying;
- high night pickups → nightlife district;
- high airport-zone flows → airport mobility cluster;
- high internal trips → self-contained functional region.

---

### 3. NYC land-use data

Use land-use data to see whether a cluster is mostly:

- residential;
- commercial;
- industrial;
- mixed use;
- parks/open space;
- transportation/infrastructure.

Good source:

> NYC PLUTO / MapPLUTO dataset

This is probably one of the best external datasets for the paper.

You can aggregate land-use categories by taxi zone or cluster.

Example:

| Cluster | dominant land use | interpretation |
|---|---|---|
| Cluster 1 | commercial/mixed | business/tourism core |
| Cluster 2 | residential | residential origin cluster |
| Cluster 3 | transportation | airport/transit cluster |

This supports functional meaning.

---

### 4. Employment / business district data

To support business-district clusters, use employment or workplace density.

Possible sources:

- LEHD Origin-Destination Employment Statistics, LODES;
- Census OnTheMap;
- NYC business establishment data;
- commercial land-use from PLUTO.

Useful indicators:

- number of jobs per zone;
- number of businesses;
- office/commercial floor area;
- daytime population.

Expected:

- Midtown Manhattan and Financial District should have high workday dropoffs;
- morning inflow and evening outflow should be strong.

---

### 5. Population / residential data

To identify residential clusters, use census population data.

Possible sources:

- US Census ACS;
- NYC Neighborhood Tabulation Areas;
- census tracts.

Useful indicators:

- residential population;
- population density;
- household count.

Expected:

- residential zones may show morning outgoing flows;
- evening/night incoming flows;
- lower midday taxi circulation compared to Manhattan core.

---

### 6. Points of interest data

Use POI data to identify nightlife, tourism, airports, hospitals, universities, etc.

Possible sources:

- OpenStreetMap;
- NYC Open Data;
- Google Places is useful but harder due to API limits;
- Foursquare-type datasets if available.

Categories to count per taxi zone/cluster:

- bars;
- nightclubs;
- restaurants;
- hotels;
- offices;
- museums;
- hospitals;
- airports;
- train stations;
- universities.

For nightlife clusters, especially count:

- bars;
- clubs;
- restaurants;
- entertainment venues.

Expected areas:

- Lower East Side;
- East Village;
- West Village;
- Chelsea;
- Williamsburg;
- Midtown.

Then compare with night taxi pickups/dropoffs.

---

### 7. Liquor license data for nightlife

This is a very good specific dataset.

Use liquor license locations as a proxy for nightlife density.

Possible source:

> New York State Liquor Authority license data  
> or NYC Open Data if mirrored there.

Aggregate number of active liquor licenses per taxi zone.

Then test:

- do night-heavy taxi clusters have high liquor-license density?
- do zones with high night pickup ratio overlap with nightlife POI density?

This would strongly support the night-cluster interpretation.

---

### 8. Airport data

Airport clusters are easy to validate.

Use:

- taxi zones for JFK, LaGuardia, Newark;
- airport passenger statistics if needed;
- direct taxi flows to/from airport zones.

Metrics:

\[
AirportShare_C =
\frac{\text{rides between cluster } C \text{ and airport zones}}
{\text{all rides involving } C}
\]

If a cluster has high airport share, you can label it as airport-connected.

---

### 9. Subway / transit station data

Taxi use is affected by transit availability.

Use:

- NYC subway station locations;
- MTA ridership;
- commuter rail stations.

This helps interpret clusters:

- areas with dense subway may have different taxi behavior;
- airports and poorly connected areas may rely more on taxis;
- nightlife areas may have taxi peaks despite transit access.

---

### 10. Tourism and hotel data

For tourist/hotel clusters, use:

- hotel locations;
- tourist attractions;
- museums;
- theaters;
- Times Square / Broadway POIs.

Expected taxi behavior:

- high activity throughout day and evening;
- strong airport connections;
- high dropoffs near hotels/tourist areas.

---

## Practical validation methods

Once you have external data, use simple statistics.

### A. Cluster profiles

For each cluster, create a table:

| Cluster | pickups | dropoffs | night ratio | internal ratio | dominant borough | dominant land use | interpretation |
|---|---:|---:|---:|---:|---|---|---|

This may be the strongest result table.

---

### B. Correlations

Example:

\[
\text{NightRatio}_z
\]

versus

\[
\text{bar/nightclub density}_z
\]

If correlation is positive, that supports the claim.

Other correlations:

- morning dropoffs vs employment density;
- evening pickups vs employment density;
- evening/night dropoffs vs residential population;
- airport-flow share vs distance/connection to airport zones;
- total taxi activity vs commercial land use.

---

### C. Enrichment analysis

Ask:

> Is this cluster enriched in some external feature compared to the city average?

Example:

Cluster 3 contains 12% of zones but 45% of liquor licenses.

Then it is nightlife-enriched.

Or:

Cluster 1 contains 8% of zones but 60% of taxi pickups.

Then it is taxi-activity-enriched.

---

### D. Time-of-day signatures

For each cluster, plot hourly pickups/dropoffs.

Then label patterns:

- morning receiver;
- evening source;
- night source;
- airport all-day connector;
- balanced central circulation;
- residential sink at night.

This is probably the most convincing evidence of “function.”

---

## Best datasets to start with

If you want the most useful and realistic set, use these:

1. **NYC TLC taxi trip data**  
   Main behavior data.

2. **NYC Taxi Zone Shapefile + lookup table**  
   Spatial mapping and borough labels.

3. **NYC PLUTO / MapPLUTO**  
   Land use: residential, commercial, mixed, transportation.

4. **US Census / ACS population data**  
   Residential interpretation.

5. **LODES / OnTheMap employment data**  
   Business district interpretation.

6. **OpenStreetMap POIs**  
   Bars, restaurants, hotels, attractions, hospitals, universities.

7. **Liquor license data**  
   Nightlife validation.

You do not need all of them. For a paper, even taxi data + PLUTO + POI/nightlife data + borough comparison can be enough.

---

## Core argument

You can say:

> We validate the functional interpretation of the clusters by comparing them with independent urban indicators, including land use, employment or commercial density, residential population, nightlife-related points of interest, and airport connectivity. The clusters exhibit distinct temporal and directional taxi-flow profiles, supporting the claim that they represent behavioral urban regions rather than merely administrative divisions.
