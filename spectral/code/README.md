# Reproducibility code

This folder contains the code and input data used to generate the paper figures and tables.

Structure:

- `images/` — Python scripts that generate clustering maps, heatmaps, validation images, and intermediate analysis outputs.
- `tables/` — one Python script per paper table; generated CSV/TeX table outputs are written to `tables/outputs/`.
- `data/` — local input datasets used by the scripts, including NYC taxi trips, taxi zones, taxi-zone lookup, PLUTO, and liquor-license records.

Most image scripts write their outputs back to the analysis folders under `naucni/spectral/` so the existing reports remain reproducible.
