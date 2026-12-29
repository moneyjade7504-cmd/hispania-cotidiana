import sys; sys.path.insert(0, '.')
from PIL import Image
from ink import Pen, W, H
import cast_n
from acts import Hum
rows = []
def strip(make, times, who):
    tiles = []
    for t in times:
        pen = Pen(); a = make(); a.draw(pen, t, 20, "day")
        im = Image.new("RGB", (W, H), (226, 216, 190)); im = Image.alpha_composite(im.convert("RGBA"), pen.result()).convert("RGB")
        bb = pen.result().getbbox() or (0, 0, W, H); cx = (bb[0] + bb[2]) // 2
        tiles.append(im.crop((cx - 170, 560, cx + 170, 1080)).resize((240, 367)))
    return tiles
rows.append(strip(lambda: Hum("guerrero", 960, 1000, 420, 1, "turn", turn=[(0, 0), (8, 360)]), [i for i in range(8)], "spin"))
rows.append(strip(lambda: Hum("guerrero", 960, 1000, 420, 1, "go", route=[(960, 1000), (960, 1400)], horizon=300), [i * 0.13 for i in range(8)], "front"))
rows.append(strip(lambda: Hum("numantina", 960, 1000, 420, 1, "go", route=[(960, 1000), (960, 400)], horizon=300), [i * 0.13 for i in range(8)], "back"))
rows.append(strip(lambda: Hum("retogenes", 300, 1000, 420, 1, "go", route=[(300, 1000), (3000, 1000)], run=True), [i * 0.08 for i in range(8)], "run"))
sheet = Image.new("RGB", (240 * 8, 367 * 4))
for r, row in enumerate(rows):
    for c, tile in enumerate(row): sheet.paste(tile, (c * 240, r * 367))
sheet.save("qc/motion8b.jpg", quality=86); print("ok")
