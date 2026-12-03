#!/bin/sh
# Build a marked-up PDF of the paper against an earlier version.
# New text is blue, deleted text is red, and replaced text is shown in blue only.
#
# Usage: code/paper_diff/make_diff.sh [base-ref] [output.pdf]
# The base defaults to a6b1eaf, the version the professor reviewed; the new side
# is the working tree, including uncommitted changes.
set -e

BASE_REF=${1:-a6b1eaf}
REPO=$(git rev-parse --show-toplevel)
PAPER="$REPO/spectral/overleaf"
OUTPUT=${2:-$PAPER/sn-article-diff-revision.pdf}
HERE=$(cd "$(dirname "$0")" && pwd)
WORK=$(mktemp -d)
[ -n "$KEEP_WORK" ] && echo "Work dir: $WORK" || trap 'rm -rf "$WORK"' EXIT

mkdir -p "$WORK/old"
git -C "$REPO" archive "$BASE_REF" spectral/overleaf | tar -x -C "$WORK/old"
OLD="$WORK/old/spectral/overleaf"
NEW="$WORK/new"
cp -R "$PAPER" "$NEW"
# Gitignored images are missing from the archive; borrow them from the working tree.
cp -n "$PAPER"/images/*.png "$OLD/images/" 2>/dev/null || true

for dir in "$OLD" "$NEW"; do
    (cd "$dir" && latexmk -pdf -interaction=nonstopmode -silent sn-article.tex >/dev/null 2>&1 || true)
done

# Moved figures and tables would show up as deleted and re-added text; compare them at their old positions.
python3 "$HERE/match_float_order.py" "$OLD/sn-article.tex" "$NEW/sn-article.tex"

# Tables are compared as whole blocks; diffing inside tabular breaks when columns change.
latexdiff --flatten -t UNDERLINE -s COLOR --math-markup=coarse \
    --config="PICTUREENV=(?:picture|DIFnomarkup|tabular)[\w\d*@]*" \
    "$OLD/sn-article.tex" "$NEW/sn-article.tex" > "$WORK/raw.tex" 2>"$WORK/latexdiff.log"
python3 "$HERE/postprocess_diff.py" "$WORK/raw.tex" "$NEW/diff.tex"
cp "$NEW/sn-article.bbl" "$NEW/diff.bbl"
(cd "$NEW" && latexmk -pdf -interaction=nonstopmode -silent diff.tex >/dev/null 2>&1 || true)

if grep -q '^!' "$NEW/diff.log"; then
    echo "LaTeX errors in the diff build:" >&2
    grep -A3 '^!' "$NEW/diff.log" >&2
    exit 1
fi
cp "$NEW/diff.pdf" "$OUTPUT"
echo "Saved: $OUTPUT"
