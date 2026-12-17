"""Convert the generated tables to the layout of the IJMPC class (ws-ijmpc.cls).

overleaf/tables/tabNN_*.tex  ->  overleaf/ijmpc/tables/tabNN_*.tex

ws-ijmpc.cls typesets a table caption only through its \\tbl{caption}{body} macro;
a plain \\caption inside a table is stored but never printed. This script rewrites
each table produced by code/tables/ into that form and leaves the numbers untouched.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "overleaf" / "tables"
DST = ROOT / "overleaf" / "ijmpc" / "tables"


def braced(text: str, start: int) -> tuple[str, int]:
    """Return the contents of the brace group opening at text[start] and the index after it."""
    assert text[start] == "{"
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:i], i + 1
    raise ValueError("unbalanced braces")


def convert(src: str) -> str:
    pos = src.index("\\caption{")
    caption, end = braced(src, pos + len("\\caption"))
    label = re.search(r"\\label\{([^}]*)\}", src[end:]).group(1)
    body = src[src.index("\\begin{tabular}"):src.index("\\end{tabular}") + len("\\end{tabular}")]
    # Keep size and spacing settings of wide tables; \small is replaced by the class's \tablefont.
    head = src[end:src.index("\\begin{tabular}")]
    settings = "".join(m.group(0) for m in re.finditer(r"\\scriptsize|\\setlength\{[^}]*\}\{[^}]*\}", head))
    return (
        "\\begin{table}[!htbp]\n"
        f"\\tbl{{{caption}}}\n"
        f"{{{settings}{body}}}\\label{{{label}}}\n"
        "\\end{table}\n"
    )


def main() -> None:
    DST.mkdir(parents=True, exist_ok=True)
    for old in DST.glob("tab*.tex"):
        old.unlink()
    for path in sorted(SRC.glob("tab*.tex")):
        (DST / path.name).write_text(convert(path.read_text()))
        print(f"{path.relative_to(ROOT)} -> {(DST / path.name).relative_to(ROOT)}")


if __name__ == "__main__":
    main()
