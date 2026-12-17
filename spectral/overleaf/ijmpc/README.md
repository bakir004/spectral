# International Journal of Modern Physics C version

The manuscript formatted for the *International Journal of Modern Physics C* (World Scientific), using the journal's LaTeX2e style files.

- `ijmpc-manuscript.tex`, `ijmpc-manuscript.pdf`: the manuscript.
- `ws-ijmpc.cls`, `ws-ijmpc.bst`: World Scientific document class and bibliography style (class version 15-04-2025).
- `references.bib`: references. Same entries as `../wiley/references.bib`, with publishers added to the conference papers and URLs and DOI links moved into `note`, because `ws-ijmpc.bst` needs the former and does not print `url` or `doi` fields.
- `figures/`: copies of the paper's figures, under the same names as in `../images/`.
- `figures-eps/`: the same figures as EPS files, written by `code/ijmpc_eps.py`, because the journal asks for figures as PostScript files. They contain the pixels of the PNG figures on a white background, losslessly compressed.
- `tables/`: the tables of `../tables/` rewritten by `code/ijmpc_tables.py` into the class's `\tbl{caption}{body}` form.
- `cover-letter/`: cover letter.

In this version the main results are presented in a different order than in the other versions, so two figures and two tables have different numbers:

| IJMPC number | File |
|---|---|
| Fig. 9 | `fig10a_january_2024_k7`, `fig10b_january_2025_k7` |
| Fig. 10 | `fig09a_january_all_day` … `fig09f_july` |
| Table 8 | `tab09_before_congestion_pricing` |
| Table 9 | `tab08_time_of_day_and_season` |

All other figures and tables have the number in their file name.
