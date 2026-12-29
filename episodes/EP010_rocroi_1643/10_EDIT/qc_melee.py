import sys; sys.path.insert(0, ".")
from PIL import Image
from ink import Pen, W, H
from acts import Hum
import cast43, actions3, stage
sheet = Image.new("RGB", (1920, 1080))
for i, t in enumerate((0.2, 0.55, 0.9, 1.3)):
    img = stage.BG["rocroi_llano"](t).convert("RGBA"); pen = Pen()
    actions3.battle_fx(pen, t)
    for k in range(2):
        Hum(cast43.make("piquero43", 800 + k), 500 + k * 700, 1000, 440, 1, "duel", per=1.5, off=0).draw(pen, t, 3, "day")
        Hum(cast43.make("piquero_fr", 810 + k), 720 + k * 700, 1000, 440, -1, "duel", per=1.5, off=0.75).draw(pen, t, 3, "day")
    Hum(cast43.make("mosquetero", 820), 300, 1040, 460, 1, "brawl", weapon="musket").draw(pen, t, 3, "day")
    Hum(cast43.make("piquero_fr", 821), 1700, 1040, 460, -1, "hit", at=0.3).draw(pen, t, 3, "day")
    img.alpha_composite(pen.img.resize((W, H))); sheet.paste(img.convert("RGB").resize((960, 540)), ((i % 2) * 960, (i // 2) * 540))
sheet.save("qc/melee.jpg"); print("ok")
