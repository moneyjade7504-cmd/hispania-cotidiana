import sys; sys.path.insert(0, '.')
from navidad import *
bg = parchment(); pen = Pen()
xs = [140, 360, 560, 760, 980, 1200, 1430, 1680]
for x, who, h, p in zip(xs, ["mama","nino","nina","abuela","vecino","vecina","papa","abuelo"], [560,400,370,500,590,560,600,580],
                        [pose(armR=(40,60,"open")), pose(cold=1, mouth="brr", armL=(20,-60,"fist"), armR=(20,-60,"fist"), shoulders_up=1),
                         pose(mouth="sing", armR=(30,90,"fist")), pose(mouth="talk"), pose(), pose(eyes="happy", mouth="laugh"), pose(turn=0.5), pose(turn=-0.4)]):
    o = draw_person(pen, who, p, x, 1000, h)
    if who == "nina": candle(pen, o["handR"][0], o["handR"][1] - 4, 1.0, 0.3)
composite(bg, pen.result()).save('qc/cast_sheet.png')
for mode in ("dusk", "night"):
    img = Image.new("RGB", (W, H)); pen = Pen(); place = vecindad(pen, 1.0, mode, decor=True)
    for X, z, who in ((-1.3, 5, "nino"), (1.2, 6, "nina"), (-1.8, 10, "mama")):
        gx, gy, hh = place(X, z, 1.25 if who != "mama" else 1.62)
        draw_person(pen, who, pose(), gx, gy, hh, light=((40, 50, 90), 0.5) if mode == "night" else None)
    composite(img, pen.result()).save(f'qc/vecindad_{mode}.png')
img = Image.new("RGB", (W, H)); pen = Pen(); skyline(pen, 1.0); composite(img, pen.result()).save('qc/skyline.png')
img = parchment(); pen = Pen(); anafre_ponche(pen, 960, 1060, 1.0, 1.0); composite(img, pen.result()).save('qc/ponche.png')
img = parchment(); pen = Pen(); wall_calendar(pen, 960, 150, 12, 1955, 1.25, circle=([16], 1)); composite(img, pen.result()).save('qc/calendar.png')
print("ok")
