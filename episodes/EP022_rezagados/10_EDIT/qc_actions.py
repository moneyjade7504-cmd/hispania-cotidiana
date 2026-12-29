import sys; sys.path.insert(0, '.')
from PIL import Image
from ink import Pen, W, H
import outfits, actions2
from acts import Hum
rows = [["strike", "block", "thrust", "throw", "sling", "guard", "shout", "cheer"],
        ["salute", "argue", "bow", "mourn", "surrender", "collapse", "look_far", "weak"],
        ["drink", "write", "carry_stone", "lift_stone", "climb", "charge", "charge", "strike"]]
who = {"strike": ("hastatus", dict(weapon="gladius")), "block": ("hastatus", dict(shield="scutum", weapon="gladius")), "thrust": ("lancero", dict(weapon="spear")),
       "throw": ("veles", dict(weapon="pilum")), "sling": ("hondero", {}), "guard": ("triarius", dict(weapon="spear", shield="scutum")), "shout": ("guerrero_c", dict(weapon="falcata")),
       "cheer": ("campesino", {}), "salute": ("centurion", {}), "argue": ("mercader", {}), "bow": ("anciano", {}), "mourn": ("mujer", {}), "surrender": ("guerrero_c", {}),
       "collapse": ("hastatus", {}), "look_far": ("pastor", {}), "weak": ("campesino", {}), "drink": ("herrero", {}), "write": ("mercader", {}), "carry_stone": ("campesino", {}),
       "lift_stone": ("alfarero", {}), "climb": ("hastatus", {}), "charge": ("guerrero_c", dict(weapon="spear"))}
sheet = Image.new("RGB", (8 * 240, 3 * 330), (226, 216, 190))
for r, row in enumerate(rows):
    for c, a in enumerate(row):
        ro, kw = who[a]; key = outfits.make(ro, c % 3)
        if a == "charge": kw = dict(kw, route=[(400, 1000), (3000, 1000)])
        hm = Hum(key, 960, 1000, 520, 1, a, **kw)
        t = {"throw": 0.95, "sling": 0.5, "strike": 0.62 if c < 7 else 0.2, "collapse": 2.0, "surrender": 2.0, "bow": 2.0, "climb": 1.5, "drink": 0.6, "lift_stone": 1.0}.get(a, 0.7)
        pen = Pen(); hm.draw(pen, t, 10, "day"); lay = pen.result(); bb = lay.getbbox() or (0, 0, W, H); cx = (bb[0] + bb[2]) // 2
        im = Image.new("RGB", (W, H), (226, 216, 190)); im = Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")
        sheet.paste(im.crop((cx - 330, 330, cx + 330, 1080)).resize((240, 272)), (c * 240, r * 330 + 40))
from PIL import ImageDraw, ImageFont
dr = ImageDraw.Draw(sheet); f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 20)
for r, row in enumerate(rows):
    for c, a in enumerate(row): dr.text((c * 240 + 8, r * 330 + 8), a, font=f, fill=(60, 40, 30))
sheet.save("qc/actions.jpg", quality=86); print("ok", len(actions2.ACTS), "new acts")
