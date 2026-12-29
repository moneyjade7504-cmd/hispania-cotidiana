import sys; sys.path.insert(0,'.')
from navidad import *
from people import draw_people
img = Image.new("RGB", (W, H)); pen = Pen(); place = vecindad(pen, 1.0, "night", decor=True)
row = [("vecino", 230, 600), ("vecina", 610, 560), ("nino", 960, 600), ("nina", 1290, 420), ("mama", 1640, 580)]
for i, (who, x, h) in enumerate(row):
    k = h / 100
    o = draw_people(pen, who, pose(smile=0.5, armR={"target": (x + h * 0.12, 1020 - h * 0.36), "hand": "open"}), x, 1020, h, "C", ((60, 70, 120), 0.18))
    candle(pen, o["handR"][0] + 6, o["handR"][1] - 2, h / 340, 0.5, i)
composite(img, pen.result()).save('qc/style_C_scene.png')
bg = parchment(); pen = Pen()
for i, (who, p) in enumerate([("abuela", pose(mouth="talk", t=.1)), ("abuelo", pose(eyes="happy", mouth="laugh")), ("papa", pose(turn=0.4)), ("nino", pose(cold=1, mouth="brr")),
                              ("nina", pose(mouth="sing")), ("tamalero", pose()), ("pastor", pose()), ("diablo", pose(mouth="grin"))]):
    draw_people(pen, who, p, 130 + i * 236, 1000, 520 if who not in ("nino", "nina", "pastor", "diablo") else 400, "C")
composite(bg, pen.result()).save('qc/style_C_cast.png'); print('ok')
