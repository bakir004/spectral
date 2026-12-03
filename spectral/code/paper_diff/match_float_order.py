"""Put figures and tables of the new paper back where the base version had them.

latexdiff cannot detect moved text: a figure or table that was only moved shows
up as a deletion in one place and an addition in another, and the paragraphs
around it get misaligned. This rewrites the new .tex in place so that every
float that also exists in the base follows the same paragraph as in the base.
The text of the paper is unchanged; only float positions in the diff differ
from the real paper. Floats that are new in this version stay where they are.

Usage: python3 match_float_order.py base.tex new.tex
"""

import difflib
import re
import sys
from pathlib import Path

FIGURE = re.compile(r"\\begin\{figure\*?\}.*?\\end\{figure\*?\}", re.S)
MIN_ANCHOR_SIMILARITY = 0.5


def split_body(tex):
    start = tex.index("\\begin{document}") + len("\\begin{document}")
    end = tex.index("\\end{document}")
    body = tex[start:end]
    figures = FIGURE.findall(body)
    for i, fig in enumerate(figures):
        body = body.replace(fig, f"\n\n@@FIGURE{i}@@\n\n", 1)
    blocks = [b.strip("\n") for b in re.split(r"\n\s*\n", body) if b.strip()]
    blocks = [re.sub(r"@@FIGURE(\d+)@@", lambda m: figures[int(m.group(1))], b) for b in blocks]
    return tex[:start], blocks, tex[end:]


def float_key(block):
    if FIGURE.fullmatch(block):
        label = re.search(r"\\label\{([^}]*)\}", block)
        return label.group(1) if label else None
    match = re.fullmatch(r"\\input\{(tables/[^}]*)\}", block.strip())
    return match.group(1) if match else None


def main():
    base_path, new_path = Path(sys.argv[1]), Path(sys.argv[2])
    _, base_blocks, _ = split_body(base_path.read_text())
    head, new_blocks, tail = split_body(new_path.read_text())

    # In the base, each float lies between the nearest non-float blocks before and after it.
    anchors, last_text, waiting = {}, "", []
    for block in base_blocks:
        key = float_key(block)
        if key is None:
            for k in waiting:
                anchors[k] = (anchors[k][0], block)
            last_text, waiting = block, []
        else:
            anchors[key] = (last_text, "")
            waiting.append(key)

    moved = {float_key(b): b for b in new_blocks if float_key(b) in anchors}
    text_blocks = [b for b in new_blocks if float_key(b) not in moved]

    def best_match(anchor):
        candidates = [i for i, b in enumerate(text_blocks) if float_key(b) is None]
        scores = [difflib.SequenceMatcher(None, anchor, text_blocks[i], autojunk=False).ratio() for i in candidates]
        best = max(range(len(candidates)), key=scores.__getitem__)
        return candidates[best], scores[best]

    # Place each float after the block that preceded it in the base, or else before the block that followed it.
    placed_after = {}
    for key, (before, after) in anchors.items():
        if key not in moved:
            continue
        index, score = best_match(before)
        if score < MIN_ANCHOR_SIMILARITY and after:
            index, score = best_match(after)
            index = max(index - 1, 0)
        if score < MIN_ANCHOR_SIMILARITY:
            print(f"match_float_order: no anchor found for {key}, left in place", file=sys.stderr)
            continue
        placed_after.setdefault(index, []).append(moved.pop(key))

    # Floats without an anchor return to their own position in the new file.
    result, remaining = [], set(moved)
    for i, block in enumerate(text_blocks):
        result.append(block)
        result.extend(placed_after.get(i, []))
    for key in remaining:
        index = new_blocks.index(moved[key])
        previous = next(b for b in reversed(new_blocks[:index]) if float_key(b) not in anchors or float_key(b) in remaining)
        result.insert(result.index(previous) + 1, moved[key])

    if sorted(result) != sorted(new_blocks):
        sys.exit("match_float_order: reordering lost or duplicated a block")
    new_path.write_text(head + "\n\n" + "\n\n".join(result) + "\n\n" + tail)


if __name__ == "__main__":
    main()
