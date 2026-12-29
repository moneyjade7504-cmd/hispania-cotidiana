import os, sys; sys.path.insert(0, '.')
import full
from PIL import Image
names = sys.argv[1].split(","); out = sys.argv[2]
n0 = len(full.b01.IDS); tiles = []
for i, (end, fn, look) in enumerate(full.PARTS):
    nm = getattr(fn, "__name__", "")
    if nm in names:
        sid = "SC%04d" % (n0 + i + 1); s = next(x for x in full.SC if x["id"] == sid)
        for u in (0.3, 0.8):
            tiles.append((f"{sid} {nm}", full.FUN[sid](s["D"] * u, s["D"]).resize((640, 360), Image.LANCZOS)))
cols = 4; rows = (len(tiles) + cols - 1) // cols
sheet = Image.new("RGB", (cols * 640, rows * 360))
from PIL import ImageDraw
for k, (lab, im) in enumerate(tiles):
    sheet.paste(im, ((k % cols) * 640, (k // cols) * 360)); ImageDraw.Draw(sheet).text(((k % cols) * 640 + 8, (k // cols) * 360 + 6), lab, fill=(255, 255, 0))
sheet.save(out); print(len(tiles))
