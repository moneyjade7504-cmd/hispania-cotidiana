import sys; sys.path.insert(0, '.')
from PIL import Image, ImageDraw, ImageFont
from ink import Pen, W, H
import props2 as P2
F = ImageFont.truetype('C:/Windows/Fonts/BOOKOSB.TTF', 26)
img = Image.new("RGB", (W, H), (236, 224, 198)); pen = Pen()
L = [("cántaro", lambda: P2.cantaro(pen, 160, 420, 2.2)), ("odre", lambda: P2.odre(pen, 430, 420, 2.0)), ("queso", lambda: P2.queso(pen, 690, 420, 2.0)),
     ("cuenco", lambda: P2.cuenco(pen, 940, 420, 2.2, steam=1.0, t=0.6)), ("arca", lambda: P2.arca(pen, 1220, 420, 1.8)),
     ("gallinero", lambda: P2.gallinero_huevos(pen, 1520, 420, 2.0)), ("escoba", lambda: P2.escoba(pen, 1780, 420, 1.9)),
     ("banco", lambda: P2.banco(pen, 180, 960, 1.6)), ("mesa", lambda: P2.mesa(pen, 520, 960, 1.6, items=("cuenco", "pan", "queso", "cantaro"))),
     ("caldero", lambda: P2.caldero(pen, 900, 960, 2.0, t=0.4)), ("telar", lambda: P2.telar(pen, 1220, 960, 2.0, t=0.2)),
     ("rastrillo", lambda: P2.rastrillo(pen, (1450, 940), (1560, 640), 2.0)), ("pala de horno", lambda: P2.pala_horno(pen, (1640, 940), (1760, 700), 2.0))]
pos = [160, 430, 690, 940, 1220, 1520, 1780, 180, 520, 900, 1220, 1500, 1700]
for nm, fn in L: fn()
img.paste(Image.alpha_composite(img.convert("RGBA"), pen.result()).convert("RGB"))
dr = ImageDraw.Draw(img)
for i, (nm, _) in enumerate(L):
    dr.text((pos[i] - 50, 450 if i < 7 else 990), nm, font=F, fill=(80, 50, 40))
img.save("qc/props_v02.png")
