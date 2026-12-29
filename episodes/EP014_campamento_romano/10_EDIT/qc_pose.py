import sys; sys.path.insert(0, '.')
from PIL import Image
from ink import Pen, W, H
from civil import *
img = Image.new("RGB", (W, H), (236, 224, 198)); pen = Pen()
# kneel / sit on heels variants
for i,(hy,lean,legs) in enumerate([(0.62,22,((-0.16,0.0),(-0.22,0.0))),(0.66,28,((-0.20,0.0),(-0.24,0.0))),(0.55,18,((0.02,0.0),(-0.26,0.0)))]):
    civ(pen,"elvira",pose(lean=lean,tilt=20,hip=(0,hy),legs=legs,handN=(330+i*420,480),handF=(310+i*420,490),eyes="half",mouth="o",cheek=True),150+i*420,500,420,1,key="day")
# sitting up variants
for i,ln in enumerate([-80,-45,-5]):
    civ(pen,"elvira",pose(lean=ln,hip=(0,0.93),legs=((0.40,0.02),(0.38,0.0)),armN=(30,20),armF=(-20,30)),250+i*450,1000,420,1,key="day",shadow=False)
img.paste(Image.alpha_composite(img.convert("RGBA"), pen.result()).convert("RGB")); img.save("qc/pose_test.png")
