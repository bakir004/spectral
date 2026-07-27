# Overleaf-ready paper folder

Upload this folder to Overleaf to compile or edit the paper.

Main source file:

```text
sn-article.tex
```

Compiled PDF:

```text
sn-article.pdf
```

Use `sn-article.pdf` as the current rendered paper preview. The old repository-root `paper.pdf` has been removed to avoid duplicate/outdated paper copies.

Folder structure:

```text
overleaf/
  sn-article.tex
  sn-article.pdf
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
