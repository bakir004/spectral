#!/usr/bin/env bash
# Reproduce every figure, table, and in-text number of the paper from the raw data in data/.
#
#   pip install -r code/requirements.txt
#   bash code/run_all.sh            # from the spectral/ folder (the one containing code/ and data/)
#
# Set PYTHON to choose the interpreter (default: python3).
#   code/figures/figNN_*.py  ->  overleaf/images/figNN*.png      (one script per figure)
#   code/tables/tabNN_*.py   ->  overleaf/tables/tabNN_*.tex     (one script per table)
#   code/numbers/*.py        ->  numbers quoted in the text, printed to the log
# The Wiley (overleaf/wiley/) and IJMPC (overleaf/ijmpc/) versions get copies of the same files;
# for IJMPC, code/ijmpc_tables.py rewrites the tables into the ws-ijmpc class layout and
# code/ijmpc_eps.py writes the figures as EPS files, as the journal asks.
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

for f in code/figures/fig*.py; do run "$f"; done
for f in code/tables/tab*.py; do run "$f"; done
for f in code/numbers/*.py; do run "$f"; done

# Wiley version: same figure and table files.
mkdir -p overleaf/wiley/figures overleaf/wiley/tables
rm -f overleaf/wiley/figures/*.png overleaf/wiley/tables/*.tex
cp overleaf/images/*.png overleaf/wiley/figures/
cp overleaf/tables/*.tex overleaf/wiley/tables/

# IJMPC version: same figure files; tables rewritten for the ws-ijmpc class.
mkdir -p overleaf/ijmpc/figures
rm -f overleaf/ijmpc/figures/*.png
cp overleaf/images/*.png overleaf/ijmpc/figures/
run code/ijmpc_tables.py
run code/ijmpc_eps.py

if command -v tectonic >/dev/null; then
  echo; echo "=== Compiling manuscripts"
  (cd overleaf && tectonic -X compile sn-article.tex)
  (cd overleaf/wiley && tectonic -X compile tgis-manuscript.tex && tectonic -X compile tgis-manuscript-nolines.tex)
  (cd overleaf/ijmpc && tectonic -X compile ijmpc-manuscript.tex)
fi
echo; echo "Done."
