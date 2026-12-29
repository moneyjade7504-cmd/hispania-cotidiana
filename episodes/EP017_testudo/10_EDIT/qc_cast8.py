import sys; sys.path.insert(0, '.')
from PIL import Image
from ink import Pen, W, H
from civil import CAST, civ, pose
import cast_n, arms
from civil8 import VIEWS8
img = Image.new("RGB", (W, H), (236, 224, 198)); pen = Pen()
row1 = [("rom01", "scutum", "pilum"), ("rom05", "scutum", "gladius"), ("mario", "scutum", "pilum"), ("consul", None, "eagle"), ("escipion", None, None),
        ("tgraco", None, None), ("senador1", None, None), ("senador2", None, None), ("polibio", None, None), ("yugurta", None, "spear"),
        ("guerrero", "caetra", "falcata"), ("retogenes", "caetra", "spear"), ("anciano_n", None, None), ("herrero_n", None, None), ("alfarera", None, None),
        ("numantina", None, None)]
for i, (n, sh, wp) in enumerate(row1):
    x = 70 + i * 118; h = 250
    o = civ(pen, n, pose(mouth="line"), x, 280, h, 1, key="day")
    arms.kit(sh, wp, h, 1)(pen, o, 0.3)
for i, (v, d) in enumerate(VIEWS8):
    civ(pen, "escipion", pose(), 80 + i * 120, 560, 240, d, key="day", view=v)
    civ(pen, "guerrero", pose(), 1040 + i * 110, 560, 240, d, key="day", view=v)
for i in range(16):
    n = cast_n.NUMS[i] if i % 2 else cast_n.ROMANS[i]
    civ(pen, n, pose(mouth="smile" if i % 3 == 0 else "line"), 70 + i * 118, 840, 230 * (0.7 if CAST[n]["age"] < 13 else 1), 1 if i % 2 else -1, key="day", view=["side", "front34", "front"][i % 3])
arms.elephant(pen, 1500, 1060, 0.6, 0.4, -1, True, panic=0.0)
arms.elephant(pen, 1850, 1060, 0.45, 0.4, -1, False, panic=1.0)
img.paste(Image.alpha_composite(img.convert("RGBA"), pen.result()).convert("RGB")); img.save("qc/cast8.png")
