"""Write the figures of the IJMPC version at 100 dpi, as PNG and as EPS.

overleaf/images/*.png  ->  overleaf/ijmpc/figures/*.png       (used to compile the PDF)
                       ->  overleaf/ijmpc/figures-eps/*.eps   (sent to the journal)

The figure scripts save at 300 dpi, which makes the submission too large to send by
email. Here each figure is placed on a white background (PostScript has no
transparency) and resampled to a third of the resolution at the same physical size;
at the size printed in the manuscript this is still at least 240 dpi. The
journal asks for figures as PostScript files, so each one is also written as an EPS
with the same pixels, losslessly compressed (Flate). The manuscript includes the
figures without a file extension, so pdfLaTeX/XeLaTeX use the PNG files and
LaTeX with dvips uses the EPS files.
"""
from base64 import a85encode
from pathlib import Path
import zlib

from PIL import Image  # installed with matplotlib

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "overleaf" / "images"
PNG_DST = ROOT / "overleaf" / "ijmpc" / "figures"
EPS_DST = ROOT / "overleaf" / "ijmpc" / "figures-eps"
SRC_DPI = 300  # resolution at which the figure scripts save the figures
DPI = 100      # resolution of the IJMPC figures


def flatten_and_resample(png: Path) -> Image.Image:
    rgba = Image.open(png).convert("RGBA")
    im = Image.new("RGB", rgba.size, "white")
    im.paste(rgba, mask=rgba.getchannel("A"))
    w, h = im.size
    size = (round(w * DPI / SRC_DPI), round(h * DPI / SRC_DPI))
    return im.resize(size, Image.LANCZOS)


def write_eps(im: Image.Image, title: str, eps: Path) -> None:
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
        f"%%Title: {title}\n"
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
    for folder, pattern in ((PNG_DST, "*.png"), (EPS_DST, "*.eps")):
        folder.mkdir(parents=True, exist_ok=True)
        for old in folder.glob(pattern):
            old.unlink()
    for png in sorted(SRC.glob("*.png")):
        im = flatten_and_resample(png)
        im.save(PNG_DST / png.name, dpi=(DPI, DPI), optimize=True)
        write_eps(im, png.stem, EPS_DST / f"{png.stem}.eps")
        print(f"{png.relative_to(ROOT)} -> overleaf/ijmpc/figures{{,-eps}}/{png.stem} ({DPI} dpi)")


if __name__ == "__main__":
    main()
