# Functional regions of New York City from taxi flows: a multi-resolution spectral clustering analysis

Code and manuscript for the paper submitted to *Transactions in GIS* (Wiley).

**Authors**

- Bakir Činjarević (corresponding author), bcinjarevi1@etf.unsa.ba, ORCID [0009-0001-9108-7134](https://orcid.org/0009-0001-9108-7134)
- Kenan Šehić, ksehic@etf.unsa.ba

Department of Computing and Informatics, Faculty of Electrical Engineering, University of Sarajevo, Sarajevo, Bosnia and Herzegovina

## Abstract

Cities are usually described through administrative boundaries, but everyday movement may follow different functional patterns. This paper builds an activity-normalized flow graph from 3.5 million New York City yellow taxi trips in January 2025, the first month of congestion pricing in Manhattan, and partitions its taxi zones with normalized spectral clustering at several resolutions. A four-cluster partition, favoured by modularity, eigengap, and silhouette diagnostics, agrees closely but not exactly with the borough map (adjusted Rand index 0.79). Finer partitions reveal a Midtown business core, a JFK airport catchment, and a southern Brooklyn region, each supported by land-use or trip data. The coarse structure is stable across initializations, activity thresholds, times of day, a distance correction, and a comparison with January 2024, while the finer structure is not: before congestion pricing, northern and western Brooklyn clustered with lower Manhattan across the East River, and in 2025 with central Brooklyn.

**Keywords:** spectral clustering, graph Laplacian, urban mobility, taxi trip data, functional regions, community detection

## Repository layout

```text
spectral/
  code/
    figures/         one script per figure:  figNN_*.py -> overleaf/images/figNN*.png
    tables/          one script per table:   tabNN_*.py -> overleaf/tables/tabNN_*.tex
    numbers/         numbers quoted in the text
    common/          shared graph construction, spectral clustering, and map drawing
    run_all.sh       runs all scripts in order
    requirements.txt pinned Python dependencies (tested with Python 3.12)
  data/              raw input data, not included (see data/README.md)
  overleaf/
    sn-article.tex   manuscript source
    images/ tables/  figures and tables of the paper, written by the code
    wiley/           Transactions in GIS version of the manuscript
```

## Data

The data is not included in this repository. All inputs are public and are published by the New York City Taxi and Limousine Commission (trip records, taxi-zone shapefile and lookup table) and the New York City Department of City Planning (PLUTO). See [`spectral/data/README.md`](spectral/data/README.md) for the list of files, where to download them, and where to put them.

## Code

Every figure, table, and number in the paper is produced by a script in `spectral/code/`. Scripts are numbered like the figures and tables they produce, and `run_all.sh` runs all of them. See [`spectral/code/README.md`](spectral/code/README.md) for which script produces which figure, table, and number.

## Citation

The paper is under review. Until it is published, please cite it as:

```bibtex
@unpublished{cinjarevic_sehic_taxi_regions,
  author = {\v{C}injarevi\'{c}, Bakir and \v{S}ehi\'{c}, Kenan},
  title  = {Functional regions of {New York City} from taxi flows: a multi-resolution spectral clustering analysis},
  note   = {Submitted to Transactions in GIS},
  year   = {2026}
}
```

## License

Released under the [MIT License](LICENSE).
