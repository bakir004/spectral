# Reproducibility code

This folder contains the Python code used to generate the paper figures, tables, and validation summaries.

## Folder structure

```text
spectral/code/
  images/   # scripts for maps, cluster figures, heatmaps, and validation analyses
  tables/   # one script per paper table
```

The input data are **not** stored here. They should be placed one level above, in:

```text
spectral/data/
```

See the repository-level `README.md` for the required data-folder structure.

## Image and analysis scripts

Scripts in `images/` generally write their outputs back to analysis folders under `spectral/`, for example:

```text
spectral/time_window_k7_clusters_min100/
spectral/pluto_landuse_analysis/
spectral/all_day_k7_clusters_min100/
```

These generated folders are mostly gitignored. The final paper-ready images are kept separately in:

```text
spectral/overleaf/images/
```

## Table scripts

Scripts in `tables/` generate CSV and LaTeX versions of paper tables. Outputs go to:

```text
spectral/code/tables/outputs/
```

That output folder is gitignored because tables used by the paper are copied/imported in:

```text
spectral/overleaf/tables/
```
