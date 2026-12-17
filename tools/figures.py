"""Figures for the article, cut from page renders: python tools/figures.py <renders> <German renders> <small renders> <out>"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

src, de, small, out = map(Path, sys.argv[1:5])
out.mkdir(parents=True, exist_ok=True)
W = 1600
GAP, INK = 24, "#243b42"


def page(name, right, src=src):
    p = (4 if name[0] in "CE" else 2) + right
    return Image.open(src / f"{name}_p{p}.png").convert("RGB")


def cut(im, left, top, right, bottom):
    """Crop in millimetres on an A4 page."""
    k = im.width / 210
    return im.crop(tuple(round(v * k) for v in (left, top, right, bottom)))


def row(parts, file, cols=None):
    """Captioned images side by side, all the same width."""
    cols = cols or len(parts)
    w = (W - GAP * (cols + 1)) // cols
    ims = [(t, im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)) for t, im in parts]
    size = 30 if cols < 4 else 24
    font, head = ImageFont.truetype("arialbd.ttf", size), size + 26
    h = max(im.height for _, im in ims)
    rows = -(-len(ims) // cols)
    sheet = Image.new("RGB", (W, rows * (head + h) + GAP), "#e4e8e8")
    d = ImageDraw.Draw(sheet)
    for i, (t, im) in enumerate(ims):
        x, y = GAP + (i % cols) * (w + GAP), (i // cols) * (head + h)
        d.text((x, y + 12), t, font=font, fill=INK)
        sheet.paste(im, (x, y + head))
    sheet.save(out / file, optimize=True)
    print(file, sheet.size)


lamp = (10, 115, 200, 200)
text = (72, 115, 200, 200)
row([("Template only", cut(page("B1", 1), *text)), ("Template + written rules", cut(page("D1", 1), *text))], "fig1-prices.png")
names = {"A": "A  Words only", "B": "B  Template", "C": "C  + Sample spread", "D": "D  + Rules", "E": "E  + Both"}
row([(names[c] if n == "1" else f"{c}, run {n}", page(f"{c}{n}", 1, small)) for n in "123" for c in "ABCDE"], "fig4-all-runs.png", 5)
row([("Template only", cut(page("B3", 1), 72, 253, 200, 284)), ("Template + sample spread", cut(page("C3", 1), 72, 253, 200, 284))], "fig2-tables.png")
row([("Run A1", cut(page("A1", 1), *lamp)), ("Run A2", cut(page("A2", 1), *lamp))], "fig3-outlines.png")
row([("English", cut(page("D1", 0), 72, 199, 200, 284)), ("German", cut(Image.open(de / "D1_p2.png").convert("RGB"), 72, 199, 200, 284))], "fig5-german.png")
row([("Rules, first version", cut(page("D1", 1), *text)), ("Rules and template, revised", cut(page("F1", 1), *text))], "fig6-revised.png")
