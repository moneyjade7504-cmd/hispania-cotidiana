"""QC: the 1525 cast in side, 3/4 and front views, with their weapons."""
import sys; sys.path.insert(0, ".")
from PIL import Image, ImageDraw, ImageFont
from ink import Pen, W, H
from civil import civ, pose, CAST
import cast25, outfits, arms
names = ["francisco", "francisco_helm", "carlos", "leyva", "pescara", "lannoy", "borbon", "frundsberg", "urbieta", "davila", "pita", "margarita",
         "principe1", "francisco_preso"]
troops = [cast25.make(k, i) for k, i in (("arcabucero", 1), ("arcabucero", 2), ("piquero_es", 1), ("lansquenete", 1), ("lansquenete", 2), ("lansquenete", 3),
                                          ("gendarme", 1), ("suizo", 1), ("artillero_fr", 1), ("zapador", 1), ("rodelero", 1), ("caballero_fr_pie", 1))]
rows = [names[:7], names[7:], troops[:6], troops[6:]]
sheet = Image.new("RGB", (1920, 1080 * 2), (236, 226, 200)); f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
for ri, row in enumerate(rows):
    pen = Pen()
    for ci, who in enumerate(row):
        x = 140 + ci * (1700 / max(1, len(row) - 1 if len(row) > 1 else 1)) * (0.97 if len(row) == 7 else 1.0)
        x = 130 + ci * 270
        for vi, view in enumerate(("side", "front34", "front")):
            P = pose(); o = civ(pen, who, P, x - 60 + vi * 70, 900, 300 if vi == 0 else 230, 1, view=view)
            if vi == 0:
                sh, wp = outfits.KIT.get(who, (None, None))
                if wp: arms.kit(sh, wp, 300, 1)(pen, o, 0.3)
    im = pen.img.convert("RGB") if hasattr(pen, "img") else None
    bg = Image.new("RGBA", (W, H), (236, 226, 200, 255)); bg.alpha_composite(pen.img.resize((W, H)) if pen.img.size != (W, H) else pen.img)
    sheet.paste(bg.convert("RGB").resize((1920, 540)), (0, ri * 540))
    d = ImageDraw.Draw(sheet)
    for ci, who in enumerate(row): d.text((40 + ci * 270, ri * 540 + 6), who, font=f, fill=(60, 40, 30))
sheet.save("qc/cast25.jpg", quality=85); print("qc/cast25.jpg")
