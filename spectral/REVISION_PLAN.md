# Revision plan: professor's feedback

Figure and table numbers below refer to the version the professor reviewed
(`paper-improvements`, commit `a6b1eaf`). Adding the congestion-pricing section
shifts later numbers by one.

| # | Comment | Type | Status |
|---|---------|------|--------|
| 1 | Congestion pricing in January 2025 | New analysis + text | Done on branch `revision` |
| 2 | Undefined-borough zones assigned to Staten Island | Check + text fix | Done on branch `revision` |
| 3 | Airport shares excluding JFK/LGA zones | New analysis + text | Done on branch `revision` |
| 4 | Promote the night-time result | Text | Done on branch `revision` |
| 5 | "Matched zones" used before it is defined | Text | Done on branch `revision` |
| 6 | Shorten the random-seed subsection | Text | Done on branch `revision` |
| 7 | More specific title | Text | Done on branch `revision` |
| 8 | Figure legends, Fig. 1 styling, longer captions | Figures + text | Done on branch `revision` |

## 1. Congestion pricing (done)

**Comment.** The Manhattan congestion charge (south of 60th Street) started in
January 2025, the month analysed; July 2025 is also after it. Be transparent
about this in the data description and the limitations. Ideally, run the same
pipeline on January 2024 and compare.

**Done.**
- Data section: the toll zone, its start on 5 January 2025, the $0.75 per-trip
  taxi charge (cited to the MTA), and that 64.6% of January 2025 trips carry it.
- New subsection "Before and after congestion pricing" with
  `tables/table_congestion_pricing_comparison.py`, a table, and a k=7 map
  comparison for January 2024 and January 2025.
- Result: k=4 and k=5 are nearly unchanged (ARI 0.91 and 0.90, the k=5 Midtown
  cluster is identical). At k=6–7, northern/western Brooklyn moves from a
  cross-river cluster with lower Manhattan (2024) to a cluster with central
  Brooklyn (2025). This is consistent with the charge, but not attributed to it
  alone.
- Limitations, abstract, contributions, conclusion, and data availability updated.

## 2. Undefined-borough zones and ARI (done)

**Comment.** Zones without a defined borough are assigned to Staten Island
before computing ARI. Excluding them would be methodologically cleaner; check
whether the result changes.

**Finding so far.** The zones with no borough are IDs 264 ("Unknown") and 265
("Outside of NYC"). Neither is in the taxi-zone shapefile, which has IDs 1–263,
so neither is among the 230 clustered zones. The reassignment therefore has no
effect on ARI.

**Done.**
- Newark Airport (zone 1, borough "EWR") is active and acted as a sixth
  "borough" in the ARI. All borough comparisons now use only the 229 active
  zones that lie within the five boroughs, which excludes Newark Airport.
- k=4: ARI 0.7816 → 0.7857 and NMI 0.7931 → 0.7984. The abstract and
  Discussion now say 0.79. The borough columns of the baseline comparison and
  distance-correction tables shift by 0.001–0.006; no conclusion changes.
- The paper text now explains the exclusion and that the undefined lookup rows
  never enter the graph.
- Code: `pipeline.borough_labels` no longer reassigns boroughs; new
  `pipeline.in_nyc_borough` mask; `calculate_all_day_k4_borough_ari_nmi.py`,
  `table_all_day_method_comparison.py` and `table_all_day_distance_corrected.py`
  updated and re-run.
- Not changed: `code/images/generate_allday_cluster_images.py` still writes an
  ARI that includes EWR into its per-k summary CSVs. That value is not used in
  the paper.

## 3. Airport shares without the airport zones (Table 4) (done)

**Comment.** A high airport-trip share in the cluster that contains the airport
is partly true by definition. Add the share computed without the JFK and LGA
zones; if it stays high, the argument is much stronger.

**Done.**
- `table_all_day_k6_airport_cluster_shares.py` now also computes the shares
  with the airport zones (JFK 132, LGA 138, EWR 1) removed from their clusters.
  Table 4 has an "All zones" and an "Airport zones excluded" group, and the
  caption gives the city-wide airport share (8.4%).
- JFK cluster: 82.8% → 36.4% without the JFK zone. That is still the highest
  of any cluster and more than four times the city-wide share, and almost all
  of it is JFK traffic. The catchment claim holds.
- LaGuardia cluster: 62.4% → 24.9% without the LGA zone. That is only slightly
  above the Brooklyn cluster C5 (22.0%, no airport), and more of it is JFK
  traffic (15.4%) than LGA traffic (9.5%). The paper now describes it as a
  northern and central Queens region that contains the airport, not as an
  airport catchment.
- Text updated to match in the k=6 results, abstract, Discussion and
  Conclusion; they now name only the JFK catchment.

## 4. Promote the night-time result (done)

**Comment.** The night result is good: the Manhattan business cluster disappears
and a Williamsburg–Astoria–LaGuardia cluster appears. It is currently hidden in
the robustness section; highlight it in the discussion and in the abstract.

**Done.**
- New Discussion paragraph on the night partition. Between 22:00 and 04:00,
  all 60 active Manhattan zones form one cluster. A new 46-zone cluster joins
  northern/western Brooklyn (Williamsburg, Greenpoint, Park Slope) with western
  Queens (Astoria, Long Island City) and LaGuardia, crossing the borough
  boundary. It is interpreted as consistent with leisure and late airport
  travel.
- The abstract now has a sentence on the time dependence and the night
  cluster.


## 5. Define "matched zones" at first use (done)

**Comment.** "Matched zones" is used in Table 8 (activity threshold) before it
is defined with Table 9 (time of day and season).

**Done.**
- Defined in the activity-threshold subsection text (as a share of zones after
  one-to-one Hungarian matching of clusters) and in the caption of the
  activity-threshold table.
- The temporal/seasonal and congestion-pricing table captions now refer back
  to that table. The generating scripts were updated with the same wording.


## 6. Shorten the random-seed subsection (done)

**Comment.** With such a clearly separated spectral embedding, ARI = 1.000
across seeds is expected; a few sentences are enough.

**Done.**
- Reduced to one paragraph: 100 seeds per k = 4–10 give identical partitions
  except k=6 and k=10 (lowest pairwise ARI 0.991 and 0.976), which is expected
  for a well-separated embedding; k=6 matches the small eigengap.
- The random-seed table was dropped from the paper. Its script still exists,
  and its numbers are now in the text.


## 7. Title (done)

**Comment.** The title is still generic. Suggested: "Functional regions of New
York City from taxi flows: a multi-resolution spectral clustering analysis".

**Done.** New title, as the professor suggested: "Functional regions of New York
City from taxi flows: a multi-resolution spectral clustering analysis" (short
title "Functional regions of New York City from taxi flows"). Easy to change if
you prefer another.


## 8. Figures (done)

**Comment.** The legends in Figs. 8–10 are nearly unreadable; enlarge the font
or use one shared legend. In Fig. 1, limit the y-axis range and draw it in
black. All other captions must say briefly what the reader is looking at, not
just one sentence or a few words.

**Done.**
- **Threshold-sensitivity figures (previously Figs. 8–10):** maps regenerated
  without per-panel legends. Each figure now has one shared legend in the
  paper's font, with cluster colors and "below threshold", drawn with LaTeX
  color swatches. Cluster labels are unchanged (byte-identical label files).
- **Fig. 1 (k-selection):** redrawn in black, with fixed y-ranges and round
  ticks per panel (eigenvalues 0–0.9, modularity 0.30–0.45, silhouette
  0.45–0.85), and larger fonts.
- **Captions:** every figure caption now says what each panel shows, what the
  gray zones and colors mean, and the main takeaway.


## Workflow

- All changes go on branch `revision`.
- One cumulative diff, `overleaf/sn-article-diff-revision.pdf`, shows every
  change since the reviewed version (`a6b1eaf`). Regenerate it after each step
  with `code/paper_diff/make_diff.sh`. In it, new text is blue, deleted text is
  red strikethrough, and replaced text is shown in blue only.
