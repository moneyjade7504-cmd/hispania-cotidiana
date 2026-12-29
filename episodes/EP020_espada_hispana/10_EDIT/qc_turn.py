import sys, math; sys.path.insert(0, '.')
from PIL import Image, ImageDraw, ImageFont
from ink import Pen, W, H
from civil import *
from civil8 import VIEWS8
img = Image.new("RGB", (W, H), (236, 224, 198)); pen = Pen()
F = ImageFont.truetype('C:/Windows/Fonts/BOOKOSB.TTF', 22)
cast = ["elvira", "pedro", "mingo", "sancha"]
for r, n in enumerate(cast):
    hh = 250 * (0.7 if CAST[n]["age"] < 13 else 1.0)
    for i, (v, d) in enumerate(VIEWS8):
        civ(pen, n, pose(eyes="open", mouth="smile" if r % 2 else "line"), 130 + i * 225, 255 + r * 270, hh, d, key="day", view=v)
img.paste(Image.alpha_composite(img.convert("RGBA"), pen.result()).convert("RGB"))
dr = ImageDraw.Draw(img)
for i, (v, d) in enumerate(VIEWS8):
    dr.text((90 + i * 225, 2), f"{v} {'→' if d > 0 else '←'}", font=F, fill=(80, 50, 40))
img.save("qc/turnaround_v02.png")
