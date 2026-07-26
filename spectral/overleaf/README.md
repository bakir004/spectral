# Overleaf-ready paper folder

Upload this folder to Overleaf to compile or edit the paper.

Main file:

```text
sn-article.tex
```

Folder structure:

```text
overleaf/
  sn-article.tex
  sn-jnl.cls
  sn-*.bst
  sn-bibliography.bib
  images/   # only images used by the paper
  tables/   # LaTeX table fragments imported with \input{...}
```

The paper expects images at paths like:

```latex
\includegraphics{images/...}
```

and tables at paths like:

```latex
\input{tables/...}
```

Do not move files out of `images/` or `tables/` unless you also update the paths in `sn-article.tex`.
