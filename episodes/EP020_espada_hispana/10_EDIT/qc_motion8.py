"""QC for motion v3: a walker on a square route (all 8 headings) + a spinning character, sampled over time."""
import sys; sys.path.insert(0, '.')
from PIL import Image
from ink import Pen, W, H
import cast_n
from acts import Hum
route = [(300, 760), (1500, 760), (1500, 980), (300, 980), (300, 760)]
walker = Hum("guerrero", 300, 760, 300, 1, "go", route=route, horizon=420)
runner = Hum("numantina", 200, 1000, 300, 1, "go", route=[(200, 1000), (1700, 800)], run=True, horizon=420)
spinner = Hum("escipion", 1750, 1000, 330, 1, "turn", turn=[(0, 0), (4.0, 360)])
frames = []
for t in [0.4 * i for i in range(30)]:
    img = Image.new("RGB", (W, H), (226, 216, 190)); pen = Pen()
    for a in sorted([walker, runner, spinner], key=lambda a: a.g): a.draw(pen, t, 12, "day")
    img = Image.alpha_composite(img.convert("RGBA"), pen.result()).convert("RGB"); frames.append(img.resize((384, 216)))
sheet = Image.new("RGB", (384 * 6, 216 * 5))
for i, f in enumerate(frames): sheet.paste(f, ((i % 6) * 384, (i // 6) * 216))
sheet.save("qc/motion8.jpg", quality=85); print("ok")
