import sys; sys.path.insert(0, ".")
from PIL import Image
from ink import Pen, W, H
import cast25, horse
frames = []
cases = [("walk", 0.3, None), ("trot", 0.2, None), ("gallop", 0.1, None), ("gallop", 0.33, None), ("rear", 0.9, None), ("fall", 0.0, 0.5), ("fall", 0.0, 1.0), ("fall", 0.0, 2.0)]
sheet = Image.new("RGB", (1920, 1080), (236, 226, 200))
for i, (g, t, fa) in enumerate(cases):
    pen = Pen()
    kw = dict(bard=(44, 72, 150), fleur=(214, 172, 70), weapon="lance", speed=0)
    who = "francisco_helm" if i % 2 == 0 else cast25.make("gendarme", i)
    if fa is not None: kw.update(fall_at=0.0)
    r = horse.Rider(who, 900, 900, 420, 1 if i % 3 else -1, g if g != "fall" else "gallop", **kw)
    r.draw(pen, fa if fa is not None else t, 5, "day")
    bg = Image.new("RGBA", (W, H), (236, 226, 200, 255)); bg.alpha_composite(pen.img.resize((W, H)))
    sheet.paste(bg.convert("RGB").resize((480, 270)), ((i % 4) * 480, (i // 4) * 270))
pen = Pen()
for k in range(3):
    horse.Rider(cast25.make("gendarme", 10 + k), 300 + k * 500, 980, 300, 1, "gallop", hcol=["bay", "black", "grey"][k], bard=[None, (150, 40, 40), (240, 236, 226)][k], weapon=["estoque", "lance", "banner_fleur"][k], swing=1.2).draw(pen, 0.4 + k * 0.1, 5, "day")
bg = Image.new("RGBA", (W, H), (236, 226, 200, 255)); bg.alpha_composite(pen.img.resize((W, H)))
sheet.paste(bg.convert("RGB").resize((1920, 540)), (0, 540))
sheet.save("qc/horse.jpg", quality=85); print("ok")
