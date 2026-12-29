import sys; sys.path.insert(0, '.')
from PIL import Image
from ink import Pen, W, H
from civil import *
img = Image.new("RGB", (W, H), (236, 224, 198))
pen = Pen()
names = list(CAST)
for i, n in enumerate(names):
    x = 90 + i * 150; g = 470 if i < 12 else 0
    hgt = 380 * (0.62 if CAST[n].get("age",30) < 13 else 1.0)
    civ(pen, n, pose(eyes="open"), x, 470, hgt, 1, key="day")
# walk cycle row for elvira and pedro
for k in range(8):
    t = k * 1.05 / 8
    civ(pen, "pedro", walk_pose(t, 380), 120 + k * 230, 980, 380, 1, key="day")
img.paste(Image.alpha_composite(img.convert("RGBA"), pen.result()).convert("RGB"))
img.save("qc/model_sheet_v02.png")
