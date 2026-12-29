import sys; sys.path.insert(0, '.')
from PIL import Image
from ink import Pen, W, H
from civil import civ, pose, CAST
import outfits, arms
img = Image.new("RGB", (W, H), (230, 220, 196)); pen = Pen()
rows = [outfits.ROMAN + outfits.CELT, outfits.CIVIL]
for r_, roles in enumerate(rows):
    for c, ro in enumerate(roles):
        for j in range(2):
            key = outfits.make(ro, j); x = 60 + (c * 2 + j) * (1800 / (len(roles) * 2)); g = 480 + r_ * 500
            h = 360 * (0.7 if CAST[key]["age"] < 13 else 1)
            o = civ(pen, key, pose(mouth="line"), x, g, h, 1, key="day", view=["side", "front34", "front"][(c + j) % 3])
            sh, wp = outfits.KIT.get(key, (None, None))
            if sh or wp: arms.kit(sh, wp, h, 1)(pen, o, 0.3)
img = Image.alpha_composite(img.convert("RGBA"), pen.result()).convert("RGB"); img.save("qc/outfits.png"); print("ok", len(outfits.ROLES), "roles")
