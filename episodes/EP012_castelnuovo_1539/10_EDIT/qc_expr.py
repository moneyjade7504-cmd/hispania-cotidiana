import sys; sys.path.insert(0, '.')
from PIL import Image, ImageDraw, ImageFont
from ink import Pen, W, H
from civil import *
F = ImageFont.truetype('C:/Windows/Fonts/BOOKOSB.TTF', 24)
EX = [("neutral", {}), ("alegre", dict(mouth="smile", eyes="happy")), ("risa", dict(mouth="laugh", eyes="happy", blush=True)),
      ("sonrisa", dict(mouth="smile_open")), ("triste", dict(brow="sad", mouth="sad")), ("llanto", dict(brow="worried", mouth="open", mouth_open=0.4, eyes="closed", tears=True)),
      ("sorpresa", dict(eyes="wide", brow="raised", mouth="o")), ("miedo", dict(eyes="wide", brow="worried", mouth="scream", sweat=True)),
      ("enfado", dict(eyes="angry", brow="angry", mouth="grin", anger=True)), ("cansancio", dict(eyes="sleepy", brow="sad", mouth="line", sweat=True)),
      ("duda", dict(eyes="look_l", brow="raised", mouth="pout")), ("ilusión", dict(eyes="wide", brow="raised", mouth="smile_open", sparkle=True))]
for who, view, fn in (("elvira", "front", "qc/expr_elvira_front.png"), ("pedro", "front34", "qc/expr_pedro_34.png")):
    img = Image.new("RGB", (W, H), (236, 224, 198)); pen = Pen()
    for i, (nm, e) in enumerate(EX):
        cx = 170 + (i % 6) * 316; gy = 1280 + (i // 6) * 520
        civ(pen, who, pose(**e), cx, gy - 0 , 1100, 1, key="day", view=view, shadow=False)
    img.paste(Image.alpha_composite(img.convert("RGBA"), pen.result()).convert("RGB"))
    dr = ImageDraw.Draw(img)
    for i, (nm, e) in enumerate(EX):
        dr.text((120 + (i % 6) * 316, 470 + (i // 6) * 520), nm, font=F, fill=(80, 50, 40))
    img.save(fn)
