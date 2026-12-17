"""Write the figures as EPS files for the IJMPC submission.

overleaf/images/*.png  ->  overleaf/ijmpc/figures-eps/*.eps

The journal asks for figures as PostScript files. Each PNG is placed on a white
background (PostScript has no transparency) and embedded at its full resolution
as a losslessly compressed (Flate) RGB image, so the EPS files contain exactly
the pixels of the PNG figures used in the manuscript PDF.
"""
from base64 import a85encode
from pathlib import Path
import zlib

from PIL import Image  # installed with matplotlib

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "overleaf" / "images"
DST = ROOT / "overleaf" / "ijmpc" / "figures-eps"
DPI = 300  # resolution at which the figures are saved by the figure scripts


def to_eps(png: Path, eps: Path) -> None:
    im = Image.open(png)
    if im.mode != "RGB":
        rgba = im.convert("RGBA")
        im = Image.new("RGB", rgba.size, "white")
        im.paste(rgba, mask=rgba.getchannel("A"))
    w, h = im.size
    pw, ph = w * 72 / DPI, h * 72 / DPI
    data = a85encode(zlib.compress(im.tobytes(), 9), wrapcol=76).decode("ascii")
    # Indent lines that would otherwise start with "%" and look like DSC comments;
    # whitespace is ignored by the ASCII85 decoder.
    data = "\n".join(" " + line if line.startswith("%") else line for line in data.splitlines())
    header = (
        "%!PS-Adobe-3.0 EPSF-3.0\n"
        f"%%BoundingBox: 0 0 {round(pw)} {round(ph)}\n"
        f"%%HiResBoundingBox: 0 0 {pw:.2f} {ph:.2f}\n"
        f"%%Title: {png.stem}\n"
        "%%LanguageLevel: 2\n"
        "%%Pages: 1\n"
        "%%EndComments\n"
        "%%Page: 1 1\n"
        "gsave\n"
        f"{pw:.4f} {ph:.4f} scale\n"
        "/DeviceRGB setcolorspace\n"
        f"<< /ImageType 1 /Width {w} /Height {h} /BitsPerComponent 8\n"
        "   /Decode [0 1 0 1 0 1]\n"
        f"   /ImageMatrix [{w} 0 0 -{h} 0 {h}]\n"
        "   /DataSource currentfile /ASCII85Decode filter /FlateDecode filter\n"
        ">> image\n"
    )
    footer = "~>\ngrestore\nshowpage\n%%EOF\n"
    eps.write_text(header + data + footer)


def main() -> None:
    DST.mkdir(parents=True, exist_ok=True)
    for old in DST.glob("*.eps"):
        old.unlink()
    for png in sorted(SRC.glob("*.png")):
        to_eps(png, DST / f"{png.stem}.eps")
        print(f"{png.relative_to(ROOT)} -> {(DST / png.stem).relative_to(ROOT)}.eps")


if __name__ == "__main__":
    main()
