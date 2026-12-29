import sys, time; sys.path.insert(0, ".")
from PIL import Image
from ink import Pen, W, H
import stage, formation as FM
t0 = time.time()
img = stage.BG["land_meseta_2"](0.5).convert("RGBA"); pen = Pen()
FM.square(pen, 0.5, 960, 760, 1100, 380, 180)
img.alpha_composite(pen.img.resize((W, H))); a = img.convert("RGB"); t1 = time.time()
pen = Pen(); img2 = stage.BG["land_meseta_2"](1.3).convert("RGBA"); FM.square(pen, 1.3, 960, 760, 1100, 380, 180, gaps=0.35); img2.alpha_composite(pen.img.resize((W, H)))
t2 = time.time()
units = [dict(side="es", kind="inf", keys=[(0, 900, 520)], w=260, h=80, label="Tercios"), dict(side="es", kind="cav", keys=[(0, 520, 520), (2, 380, 380)], label="Isenburg"),
         dict(side="es", kind="cav", keys=[(0, 1340, 520)], label="Alburquerque", fade=(1.5, 2.5)), dict(side="fr", kind="cav", keys=[(0, 1340, 820), (2, 1340, 560)], label="Enghien")]
d = FM.diagram(units, 1.6, arrows=[([(1340, 820), (1340, 560), (1000, 330), (500, 330)], 0.5, 3.0, "fr")])
s = Image.new("RGB", (1920, 1080 * 3 // 2)); s.paste(a.resize((960, 540)), (0, 0)); s.paste(img2.convert("RGB").resize((960, 540)), (960, 0)); s.paste(d.resize((960, 540)), (480, 540))
s.save("qc/form.jpg"); print(round(t1 - t0, 1), round(t2 - t1, 1))
