import sys; sys.path.insert(0, '.')
from PIL import Image
from ink import Pen, W, H
from civil import *
img = Image.new("RGB", (W, H), (236, 224, 198)); pen = Pen()
for i,(n,ex) in enumerate([("elvira",dict()),("pedro",dict(mouth="smile")),("urraca",dict(brow="sad",mouth="frown")),("mingo",dict(eyes="wide",mouth="open")),("aldeano1",dict()),("elvira",dict(cheek=True,mouth="o",eyes="half",brow="focused"))]):
    civ(pen, n, pose(**ex), 160+i*320, (2360 if CAST[n]["age"]>12 else 1560), (2300 if CAST[n]["age"]>12 else 1500), 1, key="day")
img.paste(Image.alpha_composite(img.convert("RGBA"), pen.result()).convert("RGB")); img.save("qc/faces_v02.png")
