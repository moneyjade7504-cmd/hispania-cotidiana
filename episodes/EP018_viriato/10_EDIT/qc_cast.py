import sys; sys.path.insert(0, '.')
from PIL import Image
from ink import Pen, W, H
import stage
from civil import CAST, civ, pose
names = ["carpintero", "tejedor", "monje", "senor", "mercader", "soldado1", "soldado2", "soldado3", "pastora", "moza", "anciana", "juglar", "tamborilero",
         "nino2", "nino3", "nina2", "nina3"] + [f"vil{i:02d}" for i in range(1, 45)]
img = Image.new("RGB", (W, H), (236, 224, 198)); pen = Pen()
for i, n in enumerate(names):
    col, row = i % 16, i // 16
    hh = 220 * (0.66 if CAST[n]["age"] < 13 else 1.0)
    view = ["side", "front34", "front", "side"][(i // 3) % 4]
    civ(pen, n, pose(mouth=["line", "smile", "smile_open"][i % 3]), 70 + col * 118, 250 + row * 265, hh, 1 if i % 2 else -1, key="day", view=view)
img.paste(Image.alpha_composite(img.convert("RGBA"), pen.result()).convert("RGB")); img.save("qc/cast_v02.png"); print(len(names))
