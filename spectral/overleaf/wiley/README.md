# Transactions in GIS (Wiley) version

Manuscript prepared following the TGIS author guidelines.

- `tgis-manuscript.tex` / `tgis-manuscript.pdf`: the main document, with line numbers for reviewers. Upload the PDF as "Main Document" at initial submission. The `.tex` file and its resource files are only needed after acceptance.
- `tgis-manuscript-nolines.tex` / `tgis-manuscript-nolines.pdf`: the same document without line numbers. The `.tex` file only sets a flag and inputs `tgis-manuscript.tex`.
- `references.bib`: bibliography in APA 7 author-date style (apacite), with DOIs and without issue numbers, as TGIS asks.
- `tables/`: table fragments. They are typeset one per page after the reference list.
- `figures/`: figure files, named like the paper's `images/` (`fig04a_clusters_k5.png` is Figure 4, panel a). Upload them as separate figure files at revision.
- `cover-letter/`: cover letter for the submission portal.

`tables/` and `figures/` are written by `code/run_all.sh`; do not edit them by hand.

Upload bundle for the portal (main manuscript as one archive): zip `tgis-manuscript.tex`, `tgis-manuscript.pdf`, its `.bbl` (`tectonic -X compile --keep-intermediates`), `references.bib`, `tables/`, and `figures/`.

Document order: title page (running title, authors, affiliations, emails, conflict of interest, acknowledgments, data availability), abstract and keywords, main text, references, tables, figure legends, figures.

Still to do before submitting:
- Make https://github.com/bakir004/spectral public, since the data availability statement links to it.

Build: `tectonic -X compile tgis-manuscript.tex`, or Overleaf with pdfLaTeX.
