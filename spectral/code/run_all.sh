#!/usr/bin/env bash
# Reproduce every figure and table of the paper from the raw data in spectral/data/.
#
#   pip install -r code/requirements.txt
#   bash code/run_all.sh            # from the spectral/ folder (the one containing code/ and data/)
#
# Set PYTHON to choose the interpreter (default: python3). Intermediate outputs go to
# code/results/ and code/tables/outputs/; the files used by the paper are then copied to
# overleaf/images/, overleaf/tables/, and the Wiley version in overleaf/wiley/.
# If tectonic is installed, both manuscripts are compiled at the end.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
PY="${PYTHON:-python3}"
export MPLBACKEND=Agg

for f in yellow_tripdata_2025-01.parquet yellow_tripdata_2025-07.parquet yellow_tripdata_2024-01.parquet \
         taxi_zone_lookup.csv taxi_zones/taxi_zones.shp nyc_pluto_26v1_csv/pluto_26v1.csv; do
  [[ -e "data/$f" ]] || { echo "Missing data/$f (see README.md)"; exit 1; }
done

run() { echo; echo "=== $*"; "$PY" "$@"; }

# 1. Clustering and figures (order matters: later scripts read earlier outputs).
run code/images/generate_allday_cluster_images.py 2 3 4 5 6 7 8 9 10
run code/images/generate_allday_min_activity_sensitivity_images.py
run code/images/plot_k_selection.py
run code/images/generate_temporal_seasonal_clusters.py
run code/images/plot_taxi_activity_log_heatmap.py
run code/images/plot_boroughs_rose_pine.py
run code/images/plot_pluto_landuse.py
run code/images/analyze_allday_k7_airport_ratios_all_zones.py
run code/images/plot_allday_airport_volume_dependence_dominance.py

# 2. Tables and in-text numbers.
for f in code/tables/table_*.py; do run "$f"; done
run code/tables/calculate_all_day_k4_borough_ari_nmi.py
run code/tables/numbers_congestion_pricing_brooklyn.py

# 3. Copy the files used by the paper, under the names the LaTeX sources expect.
R=code/results
IMG=overleaf/images
mkdir -p "$IMG"
for k in 2 4 5 6 7 8 9 10; do
  cp "$R/all_day_k${k}_clusters_min100/taxi_flow_clusters_all_day_k${k}_min100.png" "$IMG/"
done
for k in 4 5 6; do for m in 20 50 100 500; do
  cp "$R/all_day_k${k}_clusters_min${m}/taxi_flow_clusters_all_day_k${k}_min${m}_sensitivity.png" "$IMG/"
done; done
cp "$R/k_selection/all_day_k_selection.png" "$IMG/"
cp "$R/taxi_activity_analysis/taxi_pickup_dropoff_activity_log_heatmap.png" "$IMG/"
cp "$R/boroughs/nyc_boroughs_rose_pine.png" "$IMG/"
cp "$R/pluto_landuse_analysis/business_share_heatmap.png" "$IMG/"
cp "$R/all_day_k7_clusters_min100/all_day_jfk_share_of_airport_rides_by_zone.png" "$IMG/"
cp "$R/all_day_k7_clusters_min100/all_day_lga_share_of_airport_rides_by_zone.png" "$IMG/"
for w in weekday_morning weekday_evening night weekend; do
  cp "$R/temporal_seasonal/${w}_k5.png" "$IMG/taxi_flow_clusters_${w}_k5_min100.png"
done
cp "$R/temporal_seasonal/july_all_day_k5.png" "$IMG/taxi_flow_clusters_july_all_day_k5_min100.png"
cp "$R/congestion_pricing/january_2024_k7.png" "$IMG/taxi_flow_clusters_january_2024_k7_min100.png"
cp "$R/distance_corrected/distance_corrected_k4.png" "$IMG/taxi_flow_clusters_all_day_k4_distance_corrected.png"

TABLES="tab_all_day_k_selection tab_all_day_k2_cluster_traffic tab_all_day_k5_business_cluster_support
        tab_all_day_k6_airport_cluster_shares tab_all_day_k7_south_brooklyn_support tab_all_day_method_comparison
        tab_all_day_min_activity_robustness tab_temporal_seasonal_stability tab_congestion_pricing_comparison
        tab_all_day_distance_corrected"
for t in $TABLES; do
  cp "code/tables/outputs/$t.tex" overleaf/tables/
  cp "code/tables/outputs/$t.tex" overleaf/wiley/tables/
done

# Wiley version: one file per figure panel, numbered by figure.
W=overleaf/wiley/figures
mkdir -p "$W"
wfig() { local n=$1; shift; for f in "$@"; do cp "$IMG/$f.png" "$W/Fig$n-$f.png"; done; }
wfig 01 all_day_k_selection
wfig 02 taxi_pickup_dropoff_activity_log_heatmap taxi_flow_clusters_all_day_k2_min100
wfig 03 taxi_flow_clusters_all_day_k4_min100 nyc_boroughs_rose_pine
wfig 04 taxi_flow_clusters_all_day_k5_min100 business_share_heatmap
wfig 05 all_day_jfk_share_of_airport_rides_by_zone all_day_lga_share_of_airport_rides_by_zone taxi_flow_clusters_all_day_k6_min100
wfig 06 taxi_flow_clusters_all_day_k7_min100 taxi_flow_clusters_all_day_k8_min100
wfig 07 taxi_flow_clusters_all_day_k9_min100 taxi_flow_clusters_all_day_k10_min100
for k in 4 5 6; do for m in 20 50 100 500; do wfig 08 "taxi_flow_clusters_all_day_k${k}_min${m}_sensitivity"; done; done
wfig 09 taxi_flow_clusters_all_day_k5_min100 taxi_flow_clusters_weekday_morning_k5_min100 taxi_flow_clusters_weekday_evening_k5_min100 \
        taxi_flow_clusters_night_k5_min100 taxi_flow_clusters_weekend_k5_min100 taxi_flow_clusters_july_all_day_k5_min100
wfig 10 taxi_flow_clusters_january_2024_k7_min100 taxi_flow_clusters_all_day_k7_min100
wfig 11 taxi_flow_clusters_all_day_k4_min100 taxi_flow_clusters_all_day_k4_distance_corrected

# 4. Compile the manuscripts if tectonic is available (otherwise upload overleaf/ to Overleaf).
if command -v tectonic >/dev/null; then
  echo; echo "=== Compiling manuscripts"
  (cd overleaf && tectonic -X compile sn-article.tex)
  (cd overleaf/wiley && tectonic -X compile tgis-manuscript.tex && tectonic -X compile tgis-manuscript-nolines.tex)
fi
echo; echo "Done."
