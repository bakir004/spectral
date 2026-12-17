# Functional regions of New York City before and during congestion pricing: spectral clustering of taxi flows

Code and manuscript for the paper submitted to the *International Journal of Modern Physics C* (World Scientific) on 17 December 2026.

**Authors**

- Bakir Činjarević (corresponding author), bcinjarevi1@etf.unsa.ba, ORCID [0009-0001-9108-7134](https://orcid.org/0009-0001-9108-7134)
- Kenan Šehić, ksehic@etf.unsa.ba

Department of Computing and Informatics, Faculty of Electrical Engineering, University of Sarajevo, Sarajevo, Bosnia and Herzegovina

## Abstract

Regions derived from human mobility are known to resemble administrative units, also for New York City taxi trips. We take this as a starting point and ask which parts of the regional structure change with policy and with the time of day, and whether the structure survives once geographic distance is removed. Taxi zones are partitioned by normalized spectral clustering of an activity-normalized flow graph of 3.3 million yellow-taxi trips in January 2025, the first month of congestion pricing in Manhattan, and the result is compared with January 2024. In 2024, northern and western Brooklyn formed one region with lower Manhattan across the East River. In 2025, the same zones joined central Brooklyn, as their share of trips to lower Manhattan fell from 29.9% to 26.8% and their share of trips within Brooklyn nearly doubled. At night, the Midtown business region disappears and a region joining northern Brooklyn, western Queens, and LaGuardia Airport forms across the borough boundary. After a fitted gravity-type distance decay is divided out of the flows, 90.4% of zones keep their four-region assignment, whose agreement with the borough map is high but not exact (adjusted Rand index 0.79).

**Keywords:** spectral clustering; urban mobility networks; functional regions; congestion pricing; taxi trips

## Repository layout

```text
spectral/
  code/
    figures/         one script per figure:  figNN_*.py -> overleaf/images/figNN*.png
    tables/          one script per table:   tabNN_*.py -> overleaf/tables/tabNN_*.tex
    numbers/         numbers quoted in the text
    common/          shared graph construction, spectral clustering, and map drawing
    ijmpc_tables.py  tables in the layout of the IJMPC class
    ijmpc_figures.py figures at 100 dpi as PNG and EPS for the IJMPC submission
    run_all.sh       runs all scripts in order
    requirements.txt pinned Python dependencies (tested with Python 3.12)
  data/              raw input data, not included (see data/README.md)
  overleaf/
    sn-article.tex   manuscript source
    images/ tables/  figures and tables of the paper, written by the code
    wiley/           Transactions in GIS version of the manuscript
    ijmpc/           International Journal of Modern Physics C version of the manuscript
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
  title  = {Functional regions of {New York City} before and during congestion pricing: spectral clustering of taxi flows},
  note   = {Submitted to International Journal of Modern Physics C, December 2026},
  year   = {2026}
}
```

## License

Released under the [MIT License](LICENSE).
