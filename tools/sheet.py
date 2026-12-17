"""Join page images side by side: python tools/sheet.py out.png a.png b.png ... (needs Pillow)"""
import sys

from PIL import Image

pages = [Image.open(p) for p in sys.argv[2:]]
w = sum(p.width + 6 for p in pages) - 6
out, x = Image.new("RGB", (w, max(p.height for p in pages)), "grey"), 0
for p in pages:
    out.paste(p, (x, 0))
    x += p.width + 6
out.save(sys.argv[1])
