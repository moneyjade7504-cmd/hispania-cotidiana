# -*- coding: utf-8 -*-
"""v18 places of EP018 «Viriato»: the plain where Galba called the Lusitanians and the same plain with the ditch, a village of round huts, the granite range with sheep, the Atlantic
cliffs, a port of the Mediterranean, a valley without a way out, the thicket of Tribola, the mountain of Venus with its olive trees, a Roman camp of c. 145 BC, Erisana with trenches, the edge
of the precipice, the Senate, the chief's tent by night, the hall of Astolpas, Carthage in flames; Zamora, Viseu, Lisbon 1572 and 1934, an office and a school of the 1930s, a trench of 1937,
Angola 1961, a television set, the sky of HD 45652, the study"""
import math, os, random
import numpy as np
from PIL import Image
from ink import Pen, SS, W, H, lerp, mix
from civil import OUT
from castilla import texture, ridge
import world12 as W12, world13 as W13, world14 as W14, world17 as W17
from world12 import Scene, sh, sea, land, finish, reg, flatcam, hall, bush, cypress, CAM12, HAZE
from world13 import poplar, oak, room, tents
from world14 import X_, Z_, cam_of
from world17 import crag, stones, tuft, peaks, facade
from rig3 import V
from fig3 import GOLD, WHITE, RED
W14.CAMS.update({"camp18": ((0, 3.0, -20), 0, 3.0, 60), "zamora18": ((0, 2.8, -17), 0, 6.0, 62), "puerto18": ((0, 3.4, -20), 0, 3.0, 60), "cartago18": ((0, 5.0, -26), 0, 3.0, 60), "plato18": ((0, 2.6, -14), 0, 6.0, 62)})
G0, G1 = (170, 168, 104), (156, 142, 86); GR = (166, 162, 158)


def olivo(pen, x, y, s, seed=1, c=(142, 156, 116)):
    r = random.Random(seed); pen.poly([(x - s * .16, y), (x - s * .05, y - s * .30), (x - s * .22, y - s * .62), (x - s * .10, y - s * .64), (x + s * .02, y - s * .42), (x + s * .16, y - s * .66), (x + s * .27, y - s * .62), (x + s * .11, y - s * .28), (x + s * .18, y)], fill=(118, 100, 82), outline=OUT, w=2.4 + s * .006); pen.line([(x - s * .02, y - s * .02), (x + s * .03, y - s * .34)], (84, 70, 58), 2)
    P = [(r.uniform(-.52, .52), r.uniform(-1.02, -.60), r.uniform(.20, .30)) for _ in range(9)]
    for a, b, q in P: pen.ellipse(x + a * s, y + b * s, q * s, q * s * .74, fill=sh(c, .82), outline=OUT, w=2.4)
    for a, b, q in P: pen.ellipse(x + a * s - q * s * .10, y + b * s - q * s * .12, q * s * .80, q * s * .54, fill=sh(c, r.uniform(1.0, 1.16)), outline=None, w=0)
    for _ in range(int(s * .16)): a, b = r.uniform(-.66, .66), r.uniform(-1.12, -.52); pen.line([(x + a * s, y + b * s), (x + a * s + 7, y + b * s - 4)], (184, 194, 156), 2)
def alcornoque(pen, x, y, s, seed=1, c=(92, 112, 68), dark=1.0):
    """cork oak: thick, red where the bark was taken, flat wide crown"""
    r = random.Random(seed); w = s * .11; pen.poly([(x - w * 1.5, y), (x - w, y - s * .34), (x - s * .34, y - s * .72), (x - s * .26, y - s * .76), (x - w * .1, y - s * .46), (x + w * .2, y - s * .80), (x + w * .9, y - s * .80), (x + w * .7, y - s * .46), (x + s * .30, y - s * .74), (x + s * .37, y - s * .69), (x + w * 1.1, y - s * .32), (x + w * 1.4, y)], fill=sh((112, 88, 72), dark), outline=OUT, w=3 + s * .004); pen.poly([(x - w * 1.4, y), (x - w, y - s * .30), (x + w * 1.05, y - s * .28), (x + w * 1.3, y)], fill=sh((150, 84, 58), dark), outline=OUT, w=2.4)
    [pen.line([(x - w * .7 + i * w * .5, y - s * .03), (x - w * .6 + i * w * .45, y - s * .26)], sh((110, 60, 44), dark), 2) for i in range(4)]; P = [(r.uniform(-.62, .62), r.uniform(-1.02, -.74), r.uniform(.20, .32)) for _ in range(12)]
    for a, b, q in P: pen.ellipse(x + a * s, y + b * s, q * s, q * s * .66, fill=sh(c, .74 * dark), outline=OUT, w=2.6)
    for a, b, q in P: pen.ellipse(x + a * s - q * s * .08, y + b * s - q * s * .12, q * s * .82, q * s * .48, fill=sh(c, r.uniform(.96, 1.14) * dark), outline=None, w=0)
    for _ in range(int(s * .12)): a, b = r.uniform(-.8, .8), r.uniform(-1.14, -.66); pen.line([(x + a * s, y + b * s), (x + a * s + 8, y + b * s + 3)], sh(c, 1.28 * dark), 2)
def berrocal(pen, x, y, s, seed=1, c=GR):
    """round granite boulders one on another"""
    r = random.Random(seed)
    for dx, dy, w_, h_ in ((-.62, 0, .52, .40), (.58, .02, .56, .44), (0, .04, .70, .56), (-.18, -.44, .42, .30), (.24, -.60, .30, .20)):
        n = 14; P = [(x + (dx + w_ * math.cos(a) * r.uniform(.93, 1.05)) * s, y - max(0, (-dy + h_ * .72 + h_ * math.sin(a) * r.uniform(.94, 1.05))) * s) for a in np.linspace(0, 6.283, n + 1)[:-1]]; k = sh(c, r.uniform(.90, 1.06)); pen.poly(P, fill=k, outline=OUT, w=2.4 + s * .008)
        pen.poly([(x + (dx + w_ * .8 * math.cos(a) - .06 * w_) * s, y - max(0, (-dy + h_ * .82 + h_ * .66 * math.sin(a))) * s) for a in np.linspace(.3, 3.3, 9)], fill=sh(k, 1.12), outline=None, w=0); pen.line([(x + (dx - w_ * .5) * s, y - (-dy + h_ * .5) * s), (x + (dx - w_ * .1) * s, y - (-dy + h_ * .4) * s), (x + (dx + w_ * .2) * s, y - (-dy + h_ * .55) * s)], sh(k, .72), 2)
        for _ in range(3): pen.ellipse(x + (dx + r.uniform(-.6, .6) * w_) * s, y - (-dy + h_ * r.uniform(.5, 1.2)) * s, 6 + s * .03, 3 + s * .014, fill=(150, 156, 110), outline=None, w=0)
def choza(pen, x, y, s, seed=1, smoke=False):
    """round house: stone wall, clay, conical thatch"""
    r = random.Random(seed); w, h = s * .52, s * .40; pen.poly([(x - w, y - h * .1)] + [(x + w * math.cos(a), y + h * .16 * math.sin(a)) for a in np.linspace(3.1416, 0, 14)] + [(x + w, y - h)] + [(x - w, y - h)], fill=(176, 164, 144), outline=OUT, w=3)
    for j in range(5):
        for i in range(8 + j % 2): a = -1 + (i + .5 * (j % 2)) * .25; (pen.ellipse(x + w * math.sin(a * 1.5), y - h * (.10 + j * .17), w * .13 * math.cos(a * 1.4) + 2, h * .085, fill=sh((178, 166, 146), r.uniform(.84, 1.12)), outline=(110, 96, 82), w=1.6) if abs(a) < .98 else None)
    pen.poly([(x - s * .11, y + h * .14), (x - s * .11, y - h * .74), (x + s * .11, y - h * .74), (x + s * .11, y + h * .14)], fill=(60, 44, 38), outline=OUT, w=3); pen.line([(x - s * .14, y - h * .78), (x + s * .14, y - h * .78)], (120, 84, 54), 7)
    T_ = [(x - w * 1.28, y - h * .80), (x - w * .5, y - h * 1.7), (x - w * .06, y - h * 2.55), (x + w * .06, y - h * 2.55), (x + w * .5, y - h * 1.7), (x + w * 1.28, y - h * .80), (x + w * .6, y - h * .66), (x, y - h * .62), (x - w * .6, y - h * .66)]; pen.poly(T_, fill=(196, 164, 104), outline=OUT, w=3.4); pen.poly([(x + w * .06, y - h * 2.55), (x + w * .5, y - h * 1.7), (x + w * 1.28, y - h * .80), (x + w * .6, y - h * .66), (x + w * .2, y - h * .64)], fill=(170, 136, 84), outline=None, w=0)
    for i in range(16): a = -1.15 + i * .153; pen.line([(x + w * .05 * a, y - h * 2.45), (x + w * a * .55, y - h * 1.6), (x + w * a * 1.02, y - h * (.72 + .02 * (i % 3)))], (146, 112, 66), 1.8)
    [pen.line([(x - w * k, y - h * q), (x, y - h * (q - .10)), (x + w * k, y - h * q)], (126, 92, 54), 2.6) for k, q in ((.92, 1.14), (.46, 1.78))]; pen.ellipse(x, y - h * 2.56, 7, 5, fill=(110, 80, 50), outline=OUT, w=2)
def muro_seco(pen, x0, x1, y, h, seed=1, c=(166, 154, 136), gap=None):
    r = random.Random(seed); pen.poly([(x0, y), (x0, y - h), (x1, y - h), (x1, y)], fill=sh(c, .86), outline=OUT, w=3); n = 4
    for j in range(n):
        x = x0 + 4 + (j % 2) * 14
        while x < x1 - 10: w = r.uniform(.7, 1.5) * h * .42; q = min(w, x1 - 4 - x); pen.poly([(x + 2, y - h * (j + .08) / n), (x, y - h * (j + .55) / n), (x + q * .2, y - h * (j + .94) / n), (x + q * .85, y - h * (j + .96) / n), (x + q - 2, y - h * (j + .5) / n), (x + q * .9, y - h * (j + .06) / n)], fill=sh(c, r.uniform(.92, 1.14)), outline=(104, 90, 78), w=1.8); x += w
    if gap: pen.poly([(gap[0], y + 2), (gap[0], y - h * 1.15), (gap[1], y - h * 1.15), (gap[1], y + 2)], fill=(188, 170, 118), outline=None, w=0); [pen.poly([(g - 12, y), (g - 10, y - h * 1.35), (g + 10, y - h * 1.35), (g + 12, y)], fill=c, outline=OUT, w=3) for g in gap]
def hills(pen, hz, seed, ks): [ridge(pen, hz + dy, a, c, seed=seed + i, bottom=hz + 40, outline=mix(OUT, HAZE, .62 - .12 * i), w=2 + .3 * i) for i, (dy, a, c) in enumerate(ks)]
FAR = ((-34, 120, (164, 172, 172)), (-18, 74, (154, 164, 140)), (-4, 38, (156, 160, 110)))


def p_llanura():
    """a plain of the west: holm oaks, granite, a river far away"""
    pen = Pen(); hz = 450; reg("llanura18", hz, .82); hills(pen, hz, 1801, FAR); r = random.Random(1); [oak(pen, x, hz + 10, r.uniform(20, 34), (100, 120, 74)) for x in range(20, W, 118)]; land(pen, hz + 4, H + 20, G0, G1, seed=1802, n=360); pen.poly([(-40, hz + 44), (420, hz + 36), (900, hz + 50), (1400, hz + 34), (W + 40, hz + 44), (W + 40, hz + 60), (1400, hz + 48), (900, hz + 66), (420, hz + 50), (-40, hz + 60)], fill=(124, 160, 172), outline=OUT, w=2)
    berrocal(pen, 150, 640, 90, 2); berrocal(pen, 1790, 620, 80, 3); alcornoque(pen, 1640, 610, 150, 4); alcornoque(pen, 300, 590, 130, 5); return finish(pen)
def p_foso():
    """the same plain, shut in by a ditch and its bank"""
    pen = Pen(); hz = 450; reg("foso18", hz, .82); hills(pen, hz, 1801, FAR); r = random.Random(1); [oak(pen, x, hz + 10, r.uniform(20, 34), (100, 120, 74)) for x in range(20, W, 118)]; land(pen, hz + 4, H + 20, G0, (150, 132, 84), seed=1802, n=300); f = lambda x: 640 + 34 * math.cos((x - 960) / 960 * 1.5); xs = list(range(-40, W + 60, 40)); q = random.Random(6)
    top = [(x, f(x) - 34 - q.uniform(0, 12)) for x in xs]; pen.poly(top + [(x, f(x) + 8) for x in xs[::-1]], fill=(166, 128, 86), outline=OUT, w=4); [pen.line([(x + 6, f(x) - 26), (x + 12, f(x) + 2)], (126, 92, 62), 2.4) for x in xs]; pen.poly([(x, f(x) + 8) for x in xs] + [(x, f(x) + 74) for x in xs[::-1]], fill=(88, 62, 48), outline=OUT, w=4); pen.poly([(x, f(x) + 40) for x in xs] + [(x, f(x) + 74) for x in xs[::-1]], fill=(66, 46, 38), outline=None, w=0)
    [pen.line([(x + q.uniform(0, 20), f(x) + 14), (x + q.uniform(0, 20), f(x) + 38)], (120, 86, 62), 3) for x in xs]; pen.line([(x, f(x) + 76) for x in xs], (190, 154, 104), 7); [pen.ellipse(q.uniform(0, W), q.uniform(735, 760), q.uniform(16, 40), q.uniform(6, 12), fill=(150, 114, 76), outline=OUT, w=2) for _ in range(26)]; return finish(pen)
def p_castro():
    """village of round huts behind a dry-stone wall"""
    pen = Pen(); hz = 460; reg("castro18", hz, .82); hills(pen, hz, 1811, ((-40, 150, (160, 170, 170)), (-22, 96, (148, 162, 136)), (-4, 50, (146, 154, 104)))); land(pen, hz + 4, H + 20, (168, 160, 104), (164, 140, 92), seed=1812, n=260, kind="grass")
    pen.poly([(760, 620), (1160, 620), (1420, H + 20), (500, H + 20)], fill=(188, 164, 114), outline=None, w=0); r = random.Random(3); [choza(pen, x, y, s, i) for i, (x, y, s) in enumerate(((420, 540, 130), (760, 530, 120), (1120, 536, 124), (1500, 544, 134), (600, 580, 170), (1330, 584, 176)))]; muro_seco(pen, -40, W + 40, 626, 44, 4, gap=(850, 1070)); choza(pen, 190, 700, 270, 8); choza(pen, 1740, 704, 280, 9); berrocal(pen, 1500, 668, 60, 5); return finish(pen)
def p_sierra():
    """the granite range, sheep country"""
    pen = Pen(); hz = 470; reg("sierra18", hz, .82); peaks(pen, hz + 4, 18, 300, (152, 156, 160), (226, 230, 230), 7); hills(pen, hz, 1821, ((-30, 110, (146, 158, 134)), (-6, 60, (140, 152, 100)))); land(pen, hz + 4, H + 20, (156, 164, 98), (140, 146, 82), seed=1822, n=420); r = random.Random(4)
    for x, y, s in ((120, 700, 180), (1800, 720, 200), (1500, 590, 90), (480, 580, 80), (980, 540, 46)): berrocal(pen, x, y, s, int(x))
    stones(pen, hz + 30, H - 20, 46, 1823, GR); [bush(pen, x, y, s, (150, 140, 70), int(x)) for x, y, s in ((620, 640, 34), (1330, 660, 38), (300, 800, 50), (1640, 830, 54))]; return finish(pen)
def p_oceano():
    """the Atlantic edge of Lusitania"""
    pen = Pen(); hz = 420; reg("oceano18", hz, .80); sea(pen, hz, 900, (88, 142, 156), (58, 116, 138), seed=1831, n=200); L = [(-40, 470), (200, 480), (420, 540), (520, 640), (660, 700)]; crag(pen, L, [(-40, 820), (200, 800), (420, 790), (520, 780), (660, 770)], (178, 156, 128), 11, cols=16); pen.poly([(-40, 474), (200, 482), (420, 542), (430, 520), (240, 440), (-40, 420)], fill=(158, 160, 98), outline=OUT, w=4); [choza(pen, x, y, s, i + 30) for i, (x, y, s) in enumerate(((70, 460, 96), (190, 470, 90)))]
    pen.poly([(-40, 800), (400, 780), (800, 790), (1200, 830), (1600, 880), (W + 40, 900), (W + 40, H + 20), (-40, H + 20)], fill=(222, 200, 152), outline=OUT, w=3); [pen.line([(400 + i * 60, 778 + i * 5.4 + 6 * math.sin(i)) for i in range(27)], c, w) for c, w in (((244, 246, 240), 12), ((206, 226, 226), 5))]; r = random.Random(5); [pen.line([(x, y), (x + 90, y + 3)], (200, 176, 128), 3) for x, y in [(r.uniform(-20, W), r.uniform(900, H)) for _ in range(40)]]; stones(pen, 800, H, 30, 1833, (150, 140, 128)); return finish(pen)
def p_puerto():
    """a port of the Mediterranean in Roman hands"""
    pen = Pen(); S = cam_of("puerto18"); S.foot = 0; flatcam(S, "puerto18"); hz = S.hz; hills(pen, hz, 1841, ((-20, 90, (176, 176, 160)), (-6, 50, (176, 168, 124)))); sea(pen, hz + 2, hz + 190, (84, 150, 170), (60, 128, 154), seed=1842, n=150); r = random.Random(6)
    for i in range(16): x = -44 + i * 5.8; S.house(x, .5 + (i % 3) * 1.2, 46 + (i % 3) * 6, 5.4, 5, 3.4 + (i % 2), 0, col=((236, 222, 192), (226, 200, 160), (240, 232, 212))[i % 3], roof=(196, 108, 74), seed=1840 + i)
    for x in (-9, 9): S.tower(x * 2.6, 0, 42, 2.4, 8, col=(222, 198, 156), seed=int(x) + 40, n=12)
    S.poly([(-40, 0, 6), (40, 0, 6), (40, 0, -24), (-40, 0, -24)], (206, 188, 152), 1, lit=1, flat=True, bias=30); [S.poly([(x, .01, 6), (x + .06, .01, 6), (x + .06, .01, -20), (x, .01, -20)], (170, 150, 118), 0, lit=1, flat=True, bias=29) for x in range(-30, 31, 3)]; S.box(V(0, -.8, 6.2), X_, Z_, 40, .85, .4, (190, 170, 134)); [S.tower(x, 0, 5.2, .26, .9, col=(150, 106, 66), cren=False, n=8, seed=3) for x in range(-24, 25, 6)]; S.paint(pen)
    for x, s in ((330, 1.0), (1560, 1.1)):
        y = hz + 150; pen.poly([(x - 210 * s, y - 60 * s), (x - 170 * s, y), (x + 170 * s, y), (x + 230 * s, y - 80 * s), (x + 180 * s, y - 46 * s), (x - 160 * s, y - 44 * s)], fill=(140, 92, 58), outline=OUT, w=4); pen.line([(x, y - 46 * s), (x, y - 270 * s)], (110, 76, 50), 9); pen.poly([(x - 110 * s, y - 240 * s), (x + 110 * s, y - 240 * s), (x + 96 * s, y - 110 * s), (x, y - 92 * s), (x - 96 * s, y - 110 * s)], fill=(234, 222, 192), outline=OUT, w=4); [pen.line([(x + q * s, y - 238 * s), (x + q * .88 * s, y - 106 * s)], (190, 170, 130), 2) for q in (-60, 0, 60)]
    [pen.poly([(x - 16, y), (x - 24, y - 34), (x - 9, y - 56), (x + 9, y - 56), (x + 24, y - 34), (x + 16, y)], fill=(196, 118, 76), outline=OUT, w=3) for x, y in ((90, 800), (140, 812), (1800, 806), (1850, 818))]; return finish(pen)
def p_trampa():
    """a valley shut on every side"""
    pen = Pen(); hz = 420; reg("trampa18", hz, .82); peaks(pen, hz, 22, 220, (160, 156, 150), (208, 200, 186), 6); land(pen, hz + 60, H + 20, (188, 166, 114), (170, 142, 96), seed=1851, n=220); crag(pen, [(500, 300), (720, 250), (960, 270), (1200, 246), (1430, 300)], [(500, 560), (720, 548), (960, 556), (1200, 546), (1430, 560)], (184, 152, 118), 21, cols=22)
    crag(pen, [(-40, 40), (150, 80), (320, 180), (460, 290), (560, 380)], [(-40, 800), (150, 712), (320, 640), (460, 586), (560, 556)], (172, 140, 108), 22, cols=18); crag(pen, [(1370, 380), (1470, 280), (1610, 176), (1770, 80), (1960, 30)], [(1370, 556), (1470, 590), (1610, 640), (1770, 716), (1960, 810)], (164, 132, 102), 23, cols=18); r = random.Random(9); [bush(pen, x, y, s, (118, 130, 78), int(x)) for x, y, s in ((520, 566, 26), (700, 560, 20), (1240, 558, 24), (1410, 572, 28), (240, 720, 44), (1690, 726, 46))]
    stones(pen, 580, H - 10, 90, 1852, (176, 150, 120)); return finish(pen)
def p_tribola():
    """thicket: cork oaks close together, brambles, one path"""
    pen = Pen(); hz = 470; reg("tribola18", hz, .82); hills(pen, hz, 1861, ((-20, 120, (128, 146, 124)), (0, 70, (110, 130, 92)))); r = random.Random(12); [alcornoque(pen, x + r.uniform(-20, 20), hz + 26, r.uniform(150, 190), int(x), (84, 106, 66), .80) for x in range(-20, W + 60, 92)]; land(pen, hz + 20, H + 20, (116, 124, 72), (104, 104, 62), seed=1862, n=420)
    pen.poly([(900, hz + 30), (980, hz + 30), (1090, 660), (1330, H + 20), (560, H + 20), (820, 660)], fill=(156, 130, 88), outline=None, w=0); [alcornoque(pen, x, y, s, int(x) + 3, (92, 114, 70), .94) for x, y, s in ((560, 580, 250), (1350, 584, 260), (300, 640, 330), (1640, 650, 340))]; [bush(pen, x, y, s, (92, 112, 60), int(x)) for x, y, s in ((760, 590, 36), (1180, 596, 40), (640, 650, 50), (1290, 660, 54), (470, 720, 66), (1500, 730, 70))]
    alcornoque(pen, 60, 800, 520, 71, (86, 108, 64), .90); alcornoque(pen, 1880, 810, 540, 72, (86, 108, 64), .90); [bush(pen, x, y, s, (84, 104, 56), int(x)) for x, y, s in ((220, 840, 80), (1700, 850, 84), (60, 960, 110), (1880, 970, 116))]; return finish(pen)
def p_venus():
    """the mountain that the sources call of Venus, covered with olive trees"""
    pen = Pen(); hz = 440; reg("venus18", hz, .82); hills(pen, hz, 1871, ((-30, 90, (170, 174, 166)), (-10, 50, (168, 168, 124)))); M = lambda x: 470 - 300 * math.exp(-((x - 1080) / 430) ** 2) - 120 * math.exp(-((x - 520) / 300) ** 2); xs = range(-40, W + 60, 30); pen.poly([(x, M(x)) for x in xs] + [(W + 40, 620), (-40, 620)], fill=(172, 164, 112), outline=OUT, w=4); r = random.Random(14)
    pts = sorted([(x, M(x) + (600 - M(x)) * r.uniform(.12, .95)) for x in [r.uniform(0, W) for _ in range(120)] if M(x) < 440], key=lambda q: q[1]); [olivo(pen, x, y, 22 + (y - 170) * .085, int(x)) for x, y in pts]; land(pen, 590, H + 20, (180, 166, 110), (172, 142, 92), seed=1872, n=260); [olivo(pen, x, y, s, int(x)) for x, y, s in ((90, 700, 190), (430, 640, 130), (1480, 644, 136), (1800, 716, 210))]; stones(pen, 610, H - 10, 50, 1873, (186, 166, 134)); return finish(pen)
def p_camp():
    """marching camp c. 145 BC: bank, palisade, leather tents in rows"""
    pen = Pen(); S = cam_of("camp18"); S.foot = 0; S.haze = 420; flatcam(S, "camp18"); hz = S.hz; hills(pen, hz, 1881, ((-30, 110, (170, 172, 160)), (-10, 56, (166, 164, 116)))); land(pen, hz - 2, H + 20, (182, 166, 112), (174, 148, 100), seed=1882, n=240)
    for s in (-1, 1): W14.bank(S, (s * 3.2, 46), (s * 70, 46), (0, -1), h=2.2, seed=31 + s, n=14)
    for i in range(250): x = -69 + i * .55; (S.box(V(x, 2.2, 45), X_, Z_, .24, 1.4 + .12 * (i * 7 % 3), .1, sh((156, 114, 72), .88 + .06 * (i % 4)), line=.6) if abs(x) > 3.2 else None)
    [W14.wtower(S, x, 46, y=2.2, seed=int(x) + 50, h=3.6) for x in (-4.8, 4.8)]
    for j in range(5):
        for s in (-1, 1): [W14.ltent(S, s * (7.4 + k * 5.6), 2 + j * 7.4, 0, l=2.8, w=2.0, h=2.5, col=((176, 134, 92), (164, 122, 82), (186, 146, 102))[(j + k) % 3], seed=j * 5 + k) for k in range(5)]
    S.paint(pen); return finish(pen)
def p_erisana():
    """Erisana besieged: the walled town on its hill, the Roman trench around"""
    pen = Pen(); hz = 460; reg("erisana18", hz, .82); hills(pen, hz, 1891, FAR); M = lambda x: 480 - 250 * math.exp(-((x - 960) / 480) ** 4); xs = range(-40, W + 60, 30); pen.poly([(x, M(x)) for x in xs] + [(W + 40, 640), (-40, 640)], fill=(176, 158, 110), outline=OUT, w=4); r = random.Random(15)
    for j, (y, n, s) in enumerate(((214, 9, 54), (240, 11, 60))): 
        for i in range(n): x = 960 + (i - (n - 1) / 2) * s * 1.25; w_, h_ = s, s * .74; c = ((228, 206, 166), (214, 188, 146), (236, 220, 190))[(i + j) % 3]; pen.poly([(x - w_ / 2, y), (x - w_ / 2, y - h_), (x + w_ / 2, y - h_), (x + w_ / 2, y)], fill=c, outline=OUT, w=2.6); pen.poly([(x - w_ * .58, y - h_), (x + w_ * .58, y - h_), (x + w_ * .46, y - h_ * 1.36), (x - w_ * .46, y - h_ * 1.36)], fill=(184, 128, 84), outline=OUT, w=2.6); pen.poly([(x - 6, y), (x - 6, y - 20), (x + 6, y - 20), (x + 6, y)], fill=(80, 58, 48), outline=None, w=0)
    muro_seco(pen, 520, 1400, 296, 66, 5, (196, 176, 140)); [(pen.poly([(x - 34, 300), (x - 30, 204), (x + 30, 204), (x + 34, 300)], fill=(188, 166, 130), outline=OUT, w=3.4), [pen.line([(x - 28, y), (x + 28, y + 2)], (150, 130, 100), 2) for y in range(220, 296, 16)]) for x in (520, 740, 1180, 1400)]; pen.poly([(930, 298), (930, 246), (990, 246), (990, 298)], fill=(74, 54, 44), outline=OUT, w=3); stones(pen, 320, 600, 60, 1892, (190, 170, 136), 420, 1500)
    land(pen, 600, H + 20, (180, 164, 108), (166, 140, 92), seed=1893, n=200); pen.poly([(-40, 640), (W + 40, 640), (W + 40, 690), (-40, 690)], fill=(92, 66, 50), outline=OUT, w=4); q = random.Random(4); T_ = [(x, 690 - 0) for x in range(-40, W + 60, 40)]; pen.poly([(x, 684 - q.uniform(0, 14)) for x in range(-40, W + 60, 40)] + [(W + 40, 716), (-40, 716)], fill=(176, 138, 94), outline=OUT, w=3.4); return finish(pen)
def p_precipicio():
    """the ledge where the Romans were shut in: rock behind, nothing in front of the right edge"""
    pen = Pen(); hz = 380; reg("precipicio18", hz, .84); peaks(pen, hz + 40, 25, 180, (168, 170, 176), (214, 214, 214), 8); [ridge(pen, y, a, c, seed=1901 + i, x0=1040, bottom=H + 40, outline=mix(OUT, HAZE, .6 - .1 * i), w=2) for i, (y, a, c) in enumerate(((436, 26, (158, 168, 172)), (520, 50, (146, 158, 156)), (650, 60, (132, 146, 134)), (800, 60, (114, 132, 108))))]
    crag(pen, [(-40, 20), (200, 60), (460, 40), (700, 90), (900, 170), (1060, 260)], [(-40, 590), (200, 580), (460, 572), (700, 566), (900, 560), (1060, 556)], (176, 146, 116), 31, cols=30); L = [(1060, 556), (1240, 580), (1330, 660), (1400, 780), (1480, 920), (1560, H + 20)]; pen.poly([(-40, 584)] + L + [(-40, H + 20)], fill=(192, 166, 120), outline=OUT, w=4); crag(pen, L, [(1180, 760), (1330, 900), (1420, 1000), (1500, H + 60), (1600, H + 140), (1700, H + 200)][:6], (150, 120, 94), 32, cols=14) if False else None
    pen.poly(L + [(1660, H + 20), (1560, 900), (1470, 760), (1400, 650), (1300, 566), (1120, 545)], fill=(140, 112, 90), outline=OUT, w=4); r = random.Random(7); [pen.line([(a, b), (a + 40 + 20 * r.random(), b + 70)], (112, 88, 70), 3) for a, b in ((1250, 590), (1340, 670), (1400, 770), (1470, 880), (1530, 980))]; stones(pen, 610, H - 10, 60, 1903, (180, 152, 120), -20, 1240); return finish(pen)
def p_cartago():
    """Carthage 146 BC, burning"""
    pen = Pen(); S = cam_of("cartago18"); S.foot = 0; flatcam(S, "cartago18"); hz = S.hz; hills(pen, hz, 1911, ((-16, 80, (176, 150, 130)),)); sea(pen, hz + 2, hz + 40, seed=1912, n=60, x0=1300); land(pen, hz + 10, H + 20, (190, 164, 118), (164, 134, 96), seed=1913, n=120, kind="dirt"); r = random.Random(16)
    for j in range(4):
        for i in range(13): S.house(-42 + i * 7 + r.uniform(-1, 1), 0 + j * 1.6, 26 + j * 9, 6, 6, r.uniform(3.4, 7.5), 0, col=((222, 196, 156), (206, 176, 136), (196, 160, 122))[(i + j) % 3], roof=(120, 84, 68), seed=1910 + j * 20 + i)
    S.wall((-60, 0, 14), (60, 0, 14), 7.4, col=(206, 180, 138), seed=41, step=6, joints=20, dmg=.42); S.rubble(-10, 0, 9, 9, 4, 40, seed=5, col=(190, 164, 126), s0=.4, s1=1.2); S.rubble(20, 0, 9, 9, 4, 40, seed=6, col=(190, 164, 126), s0=.4, s1=1.2); S.paint(pen); return finish(pen)


# ------------------------------------------------------------------ inside
def f_curia(S, pen):
    """the Curia Hostilia: plain walls, wooden benches on steps at both sides, an altar"""
    for s in (-1, 1): [S.box(V(s * (3.0 + k * .8), 0, 6), X_, Z_, .40, .32 + k * .34, 5.4, sh((190, 160, 118), 1 - .06 * k)) for k in range(3)]
    z = 11.8; [S.tower(x, 0, 11.0, .32, 5.6, col=(224, 206, 172), cren=False, n=12, taper=.9, seed=int(x) + 9) for x in (-4.4, -2.4, 2.4, 4.4)]; S.box(V(0, 0, 10.6), X_, Z_, 1.4, .30, .9, (206, 186, 150)); S.box(V(0, .30, 10.8), X_, Z_, .40, .9, .40, (226, 212, 186)); S.poly([(-1.1, 1.8, z), (1.1, 1.8, z), (1.1, 4.4, z), (-1.1, 4.4, z)], (150, 50, 44), 1.4, lit=1, bias=-2); [S.poly([(a * .9 + .5 * math.cos(q), 3.1 + .5 * math.sin(q), z) for q in np.linspace(0, 6.28, 18)[:-1]], GOLD, 1.2, lit=1, bias=-3) for a in (0,)]
def f_banquete(S, pen):
    """hall of a rich Iberian: painted friezes, hangings, carpets, a hearth"""
    z = 11.4; [S.poly([(-5.4 + i * .9, 3.6, z), (-4.5 + i * .9, 3.6, z), (-4.95 + i * .9, 4.3, z)], ((176, 60, 48), (60, 90, 110))[i % 2], .8, lit=1, bias=-2) for i in range(12)]; S.poly([(-5.6, 3.45, z), (5.6, 3.45, z), (5.6, 3.6, z), (-5.6, 3.6, z)], (96, 50, 44), .6, lit=1, bias=-2)
    for x, c in ((-3.3, (130, 46, 80)), (0, (50, 90, 110)), (3.3, (186, 120, 50))): S.poly([(x - 1.1, .8, z), (x + 1.1, .8, z), (x + 1.1, 3.3, z), (x - 1.1, 3.3, z)], c, 1.2, lit=1, bias=-3); S.poly([(x - .95, .95, z), (x + .95, .95, z), (x + .95, 3.15, z), (x - .95, 3.15, z)], sh(c, 1.18), .8, lit=1, bias=-3.4); [S.poly([(x + .45 * k * math.cos(q), 2.05 + .6 * k * math.sin(q), z) for q in np.linspace(0, 6.28, 9)[:-1]], cc, .8, lit=1, bias=-4 - k_) for k_, (k, cc) in enumerate(((1.0, GOLD), (.6, c)))]
    [S.poly([(x - 1.5, .02, a), (x + 1.5, .02, a), (x + 1.5, .02, b), (x - 1.5, .02, b)], c, 1, lit=1, bias=8, flat=True) for x, a, b, c in ((-3.0, 3, 8.6, (150, 50, 60)), (3.0, 3, 8.6, (56, 84, 110)), (0, 1, 9.2, (176, 130, 60)))]; [S.tower(x, 0, 10.8, .20, 3.4, col=(130, 86, 56), cren=False, n=10, taper=1, seed=3) for x in (-5, -1.7, 1.7, 5)]
def f_camoes(S, pen):
    """a poor room in Lisbon, the Tagus in the window"""
    z = 8.8; q = lambda x0, x1, y0, y1, c, b, l=0: S.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], c, l, lit=1, bias=b); q(-1.8, 1.8, 1.2, 3.8, (164, 200, 212), -1, 1.6); q(-1.8, 1.8, 1.2, 2.3, (74, 130, 150), -2); [q(x, x + .3, y, y + .03, (180, 212, 218), -2.4) for x, y in ((-1.4, 1.5), (-.4, 1.8), (.6, 1.4), (1.1, 2.0), (-.9, 2.1))]
    for x in (-.8, .7): S.poly([(x - .42, 1.95, z), (x + .42, 1.95, z), (x + .5, 2.12, z), (x - .5, 2.12, z)], (120, 78, 50), .8, lit=1, bias=-3); [S.poly([(x + a - .16, 2.2, z), (x + a + .16, 2.2, z), (x + a + .13, 2.8, z), (x + a - .13, 2.8, z)], (242, 236, 218), .8, lit=1, bias=-3) for a in (-.22, .22)]
    [q(-1.8 + i * 1.2 - .05, -1.8 + i * 1.2 + .05, 1.2, 3.8, (110, 74, 50), -4, .6) for i in range(4)]; q(-1.8, 1.8, 2.45, 2.55, (110, 74, 50), -4, .6); [S.box(V(s * 3.6, 0, 7.6), X_, Z_, .9, 2.6, .4, (120, 82, 54)) for s in (-1, 1)]; [S.box(V(s * 3.6 - .7 + i * .2, .5 + j * .7, 7.1), X_, Z_, .08, .45, .1, ((150, 60, 50), (70, 90, 110), (190, 150, 80))[(i + j) % 3], line=.6) for s in (-1, 1) for i in range(8) for j in range(3)]
def f_cafe(S, pen):
    """a Lisbon café of the 1930s: mirrors, marble tables, bentwood chairs"""
    z = 9.4
    for x in (-3.4, 0, 3.4): S.poly([(x - 1.3, 1.5, z), (x + 1.3, 1.5, z), (x + 1.3, 3.5, z), (x + .8, 4.0, z), (x, 4.2, z), (x - .8, 4.0, z), (x - 1.3, 3.5, z)], GOLD, 1, lit=1, bias=-1); S.poly([(x - 1.15, 1.62, z), (x + 1.15, 1.62, z), (x + 1.15, 3.42, z), (x + .7, 3.86, z), (x, 4.04, z), (x - .7, 3.86, z), (x - 1.15, 3.42, z)], (186, 206, 208), .8, lit=1, bias=-2); S.poly([(x - .8, 1.7, z), (x - .3, 1.7, z), (x + .6, 3.7, z), (x + .2, 3.7, z)], (214, 228, 228), 0, lit=1, bias=-3); S.box(V(x + 1.7, 3.0, 9.2), X_, Z_, .12, .34, .12, (255, 236, 170))
    for x, z_ in ((-3.6, 5.4), (3.6, 5.4), (-2.2, 7.6), (2.2, 7.6)): S.box(V(x, .78, z_), X_, Z_, .62, .07, .5, (236, 232, 222)); S.tower(x, 0, z_, .07, .78, col=(60, 50, 48), cren=False, n=8, seed=2, taper=1); S.box(V(x + .1, .85, z_ - .1), X_, Z_, .09, .12, .09, (246, 244, 238)); [S.box(V(x + s * .95, 0, z_), X_, Z_, .26, .48, .26, (96, 62, 44)) for s in (-1, 1)]; [S.box(V(x + s * 1.18, .48, z_), X_, Z_, .04, .5, .24, (96, 62, 44)) for s in (-1, 1)]
def bandera_pt(S, x, y, z, w, h): S.poly([(x - w, y - h, z), (x - w * .2, y - h, z), (x - w * .2, y + h, z), (x - w, y + h, z)], (40, 110, 70), 1, lit=1, bias=-3); S.poly([(x - w * .2, y - h, z), (x + w, y - h, z), (x + w, y + h, z), (x - w * .2, y + h, z)], (190, 40, 44), 1, lit=1, bias=-3); S.poly([(x - w * .2 + h * .42 * math.cos(q), y + h * .42 * math.sin(q), z) for q in np.linspace(0, 6.28, 16)[:-1]], (232, 200, 80), .8, lit=1, bias=-4); S.poly([(x - w * .2 + h * .20 * math.cos(q), y + h * .24 * math.sin(q), z) for q in np.linspace(0, 6.28, 10)[:-1]], (240, 236, 226), .8, lit=1, bias=-5)
def f_estado(S, pen):
    """government office, Lisbon, 1930s"""
    z = 9.6; bandera_pt(S, 0, 3.1, z, 1.5, 1.0); W13._table(S, 0, 5.4, 2.4, .9, 1.0, (110, 66, 44)); [S.box(V(x, 1.0, 5.2), X_, Z_, .3, .1, .2, (240, 234, 214)) for x in (-1.2, .9)]; [S.box(V(s * 4.3, 0, 8.6), X_, Z_, .9, 3.2, .4, (110, 70, 48)) for s in (-1, 1)]; [S.box(V(s * 4.3 - .7 + i * .2, .5 + j * .7, 8.1), X_, Z_, .08, .5, .1, ((150, 60, 50), (70, 90, 80), (190, 150, 80))[(i * 2 + j) % 3], line=.6) for s in (-1, 1) for i in range(8) for j in range(4)]
def f_escuela(S, pen):
    """classroom of the 1930s: blackboard, crucifix, desks at the back"""
    z = 9.4; S.poly([(-2.6, 1.3, z), (2.6, 1.3, z), (2.6, 3.7, z), (-2.6, 3.7, z)], (130, 88, 56), 1.2, lit=1, bias=-1); S.poly([(-2.45, 1.45, z), (2.45, 1.45, z), (2.45, 3.55, z), (-2.45, 3.55, z)], (52, 74, 66), 1, lit=1, bias=-2); S.poly([(-.05, 4.0, z), (.05, 4.0, z), (.05, 4.9, z), (-.05, 4.9, z)], (110, 72, 48), .8, lit=1, bias=-2); S.poly([(-.28, 4.55, z), (.28, 4.55, z), (.28, 4.65, z), (-.28, 4.65, z)], (110, 72, 48), .8, lit=1, bias=-2)
    [S.box(V(s * (3.4 + .2 * k), 0, 7.4 - k * 1.8), X_, Z_, .8, .75, .4, (156, 108, 68)) for s in (-1, 1) for k in range(3)]
def f_obs(S, pen):
    """observatory control room: a dome, a screen with a light curve"""
    z = 9.4; S.poly([(-3.2, 1.3, z), (3.2, 1.3, z), (3.2, 4.1, z), (-3.2, 4.1, z)], (60, 66, 84), 1.4, lit=1, bias=-1); S.poly([(-3.0, 1.5, z), (3.0, 1.5, z), (3.0, 3.9, z), (-3.0, 3.9, z)], (24, 30, 52), 1, lit=1, bias=-2); P = [(-2.7 + i * .18, 2.9 - (.55 if 12 <= i <= 18 else .0) + .04 * math.sin(i * 5)) for i in range(31)]; [S.poly([(a - .05, b - .05, z), (a + .05, b - .05, z), (a + .05, b + .05, z), (a - .05, b + .05, z)], (255, 206, 110), 0, lit=1, bias=-3) for a, b in P]
    for x in (-2.6, 2.6): S.box(V(x, 0, 6.8), X_, Z_, 1.5, .85, .5, (150, 154, 164)); S.box(V(x, .85, 7.0), X_, Z_, .6, .75, .06, (40, 44, 56)); S.poly([(x - .52, .95, 6.92), (x + .52, .95, 6.92), (x + .52, 1.52, 6.92), (x - .52, 1.52, 6.92)], (110, 160, 190), .4, lit=1, bias=-3)
IND = {"curia18": room("curia18", hall("curia18", (222, 204, 170), ((206, 196, 176), (170, 90, 72)), w=10.4, h=7.0, d=20, ceil=(120, 84, 56), seed=1921, deco="none", dais=False, win=False), f_curia),
       "banquete18": room("banquete18", hall("banquete18", (226, 200, 156), ((186, 140, 100), (170, 122, 86)), w=10.8, h=5.2, d=19, ceil=(110, 74, 50), seed=1922, deco="none", dais=False, win=False), f_banquete),
       "camoes18": room("camoes18", hall("camoes18", (214, 196, 160), ((160, 112, 74), (146, 100, 66)), w=9.0, h=4.8, d=16, ceil=(100, 68, 48), seed=1923, deco="none", dais=False, win=False), f_camoes),
       "cafe18": room("cafe18", hall("cafe18", (176, 130, 86), ((232, 224, 206), (70, 66, 70)), w=9.8, h=5.2, d=17, ceil=(226, 214, 190), seed=1924, deco="none", dais=False, win=False), f_cafe),
       "estado18": room("estado18", hall("estado18", (190, 176, 140), ((150, 104, 70), (134, 92, 62)), w=10.4, h=5.4, d=17, ceil=(226, 216, 196), seed=1925, deco="none", dais=False), f_estado),
       "escuela18": room("escuela18", hall("escuela18", (226, 216, 186), ((170, 126, 84), (156, 114, 76)), w=10.0, h=5.4, d=17, ceil=(206, 190, 160), seed=1926, deco="none", dais=False), f_escuela),
       "obs18": room("obs18", hall("obs18", (110, 122, 144), ((130, 134, 146), (120, 124, 136)), w=9.6, h=5.0, d=17, ceil=(90, 98, 118), seed=1927, deco="none", dais=False, win=False), f_obs)}
def p_tienda18():
    """the chief's tent by night: hides on poles, skins on the ground, shield and javelins, one lamp"""
    pen = Pen(); hz = 560; reg("tienda18", hz, .98); C = (128, 88, 60); r = random.Random(17); pen.poly([(-40, -40), (W + 40, -40), (W + 40, H + 40), (-40, H + 40)], fill=(96, 66, 48), outline=None, w=0); top = (960, -260)
    for i in range(14): a, b = -300 + i * 180, -120 + i * 180; pen.poly([top, (a, 700), (b, 700)], fill=sh(C, .82 + .20 * (i % 2) + r.uniform(-.04, .04)), outline=OUT, w=3.5); m = (a + b) / 2; [pen.line([(lerp(top[0], b, u) - 7, lerp(top[1], 700, u)), (lerp(top[0], b, u) + 7, lerp(top[1], 700, u) + 5)], (70, 48, 36), 3) for u in np.linspace(.35, .98, 13)]
    pen.poly([(860, 700), (900, 330), (960, 270), (1020, 330), (1060, 700)], fill=(38, 48, 78), outline=OUT, w=5); ridge(pen, 620, 40, (30, 38, 58), seed=1931, x0=872, x1=1030, step=20, bottom=700); [pen.ellipse(x, y, 2.4, 2.4, fill=(236, 236, 220), outline=None, w=0) for x, y in [(r.uniform(900, 1020), r.uniform(350, 560)) for _ in range(16)]]; [pen.poly(P, fill=sh(C, 1.06), outline=OUT, w=4) for P in ([(860, 700), (900, 330), (930, 380), (900, 700)], [(1060, 700), (1020, 330), (990, 380), (1020, 700)])]
    pen.poly([(-40, 690), (W + 40, 690), (W + 40, H + 40), (-40, H + 40)], fill=(112, 82, 58), outline=OUT, w=4); [pen.line([(x, y), (x + r.uniform(20, 60), y + 4)], (90, 64, 46), 3) for x, y in [(r.uniform(-20, W), r.uniform(710, H)) for _ in range(90)]]
    for x, y, a, b, c in ((960, 930, 720, 120, (150, 112, 76)), (960, 922, 600, 90, (176, 138, 96))): pen.poly([(x + a * (1 + .05 * math.sin(q * 9)) * math.cos(q), y + b * (1 + .07 * math.sin(q * 7)) * math.sin(q)) for q in np.linspace(0, 6.28, 50)[:-1]], fill=c, outline=OUT, w=4)
    for x in (330, 1590): pen.line([(x, 0), (x, 760)], OUT, 32); pen.line([(x, 0), (x, 760)], (120, 82, 54), 24)
    [(pen.line([(x, 760), (x + 40, 260)], OUT, 11), pen.line([(x, 760), (x + 40, 260)], (170, 126, 80), 6), pen.poly([(x + 40, 262), (x + 32, 236), (x + 44, 204), (x + 52, 238)], fill=(206, 150, 80), outline=OUT, w=2.5)) for x in (1660, 1700, 1740)]; pen.ellipse(330, 420, 104, 104, fill=(60, 78, 84), outline=OUT, w=7); pen.ellipse(330, 420, 78, 78, fill=None, outline=(226, 182, 92), w=6); pen.ellipse(330, 420, 24, 24, fill=(190, 196, 206), outline=OUT, w=4); [pen.line([(330 + math.cos(j * 2.09 + 1.9 * u) * (28 + 36 * u), 420 + math.sin(j * 2.09 + 1.9 * u) * (28 + 36 * u)) for u in np.linspace(0, 1, 9)], (226, 182, 92), 7) for j in range(3)]
    return finish(pen)


# ------------------------------------------------------------------ our time
def p_zamora():
    """plaza de Viriato, Zamora: old fronts, plane trees, granite paving, a church tower"""
    pen = Pen(); S = cam_of("zamora18"); S.foot = 0; S.haze = 480; flatcam(S, "zamora18"); hz = S.hz; land(pen, hz - 2, H + 20, (200, 190, 172), (186, 176, 158), seed=1941, n=20, kind="dirt"); W15_p(S)
    facade(S, -30, -9, 24, 10, (226, 200, 156), fl=3, n=6); facade(S, -9, 9, 27, 11.5, (214, 184, 140), fl=3, n=6); facade(S, 9, 30, 24, 10.5, (230, 214, 182), fl=3, n=6); S.box(V(-16, 9, 40), X_, Z_, 3, 12, 3, (210, 180, 134)); [S.box(V(-16 + a, 14, 36.9), X_, Z_, .5, 3, .1, (90, 72, 60)) for a in (-1.4, 1.4)]; S.tower(17, 8, 44, 5, 5, col=(206, 176, 130), cren=False, n=16, seed=5); S.poly([(17 + 5 * math.cos(q), 13 + 4.4 * math.sin(q), 41) for q in np.linspace(0, 3.1416, 16)], (150, 140, 126), 1.2, lit=1, bias=-1); S.paint(pen)
    for x, s, k in ((190, 420, 1), (1740, 430, 2)): r = random.Random(k); y = 660; pen.poly([(x - 16, y), (x - 12, y - s * .5), (x + 12, y - s * .5), (x + 16, y)], fill=(170, 156, 132), outline=OUT, w=4); P = [(r.uniform(-.40, .40), r.uniform(-1.0, -.5), r.uniform(.16, .24)) for _ in range(11)]; [pen.ellipse(x + a * s, y + b * s, q * s, q * s * .8, fill=(98, 130, 74), outline=OUT, w=3) for a, b, q in P]; [pen.ellipse(x + a * s - 6, y + b * s - 8, q * s * .8, q * s * .6, fill=sh((116, 150, 84), r.uniform(.95, 1.12)), outline=None, w=0) for a, b, q in P]
    return finish(pen)
def W15_p(S):
    r = random.Random(13)
    for i in range(24):
        for j in range(24): x, z = -15 + i * 1.25, -14 + j * 1.6; S.poly([(x, .01, z), (x + 1.2, .01, z), (x + 1.2, .01, z + 1.54), (x, .01, z + 1.54)], sh((196, 188, 176), r.uniform(.92, 1.06)), .5, lit=1, bias=30, flat=True)
def p_viseu():
    """Viseu: park with great trees and a mound of granite"""
    pen = Pen(); hz = 450; reg("viseu18", hz, .82); hills(pen, hz, 1951, FAR); r = random.Random(19); [oak(pen, x, hz + 16, r.uniform(46, 70), (92, 122, 72)) for x in range(0, W + 40, 96)]; [pen.poly([(x, hz + 16), (x, hz - h_), (x + 60, hz - h_ - 26), (x + 120, hz - h_), (x + 120, hz + 16)], fill=(236, 230, 214), outline=OUT, w=3) for x, h_ in ((640, 60), (1180, 66))]; land(pen, hz + 14, H + 20, (142, 164, 92), (128, 148, 80), seed=1952, n=300); pen.poly([(700, 620), (1220, 620), (1460, H + 20), (460, H + 20)], fill=(214, 198, 164), outline=OUT, w=3)
    berrocal(pen, 760, 640, 130, 41); berrocal(pen, 1170, 644, 140, 42); berrocal(pen, 960, 640, 170, 43); [oak(pen, x, y, s, (88, 116, 66)) for x, y, s in ((160, 720, 210), (1770, 730, 220))]; return finish(pen)
def acacia(pen, x, y, s, seed=1):
    r = random.Random(seed); pen.poly([(x - s * .04, y), (x - s * .02, y - s * .5), (x - s * .30, y - s * .86), (x - s * .26, y - s * .88), (x, y - s * .60), (x + s * .24, y - s * .90), (x + s * .28, y - s * .88), (x + s * .04, y - s * .48), (x + s * .05, y)], fill=(120, 88, 66), outline=OUT, w=3); [pen.ellipse(x + a * s, y - b * s, s * .34, s * .085, fill=sh((112, 126, 62), r.uniform(.86, 1.1)), outline=OUT, w=2.6) for a, b in ((-.34, .88), (.34, .92), (0, .98), (-.14, .92), (.18, 1.0))]
def p_angola():
    """northern Angola 1961: red track, tall grass, trees felled across the way"""
    pen = Pen(); hz = 450; reg("angola18", hz, .82); hills(pen, hz, 1961, ((-16, 60, (156, 164, 142)), (0, 34, (138, 146, 92)))); [acacia(pen, x, hz + 14, s, x) for x, s in ((120, 120), (420, 90), (760, 100), (1250, 96), (1560, 130), (1840, 100))]; land(pen, hz + 8, H + 20, (164, 154, 82), (146, 128, 66), seed=1962, n=420); pen.poly([(900, hz + 12), (990, hz + 12), (1130, 660), (1500, H + 20), (420, H + 20), (800, 660)], fill=(186, 98, 62), outline=OUT, w=3); [pen.line([(960 + s * 22, hz + 14), (960 + s * 90, 660), (960 + s * 300, H + 10)], (156, 78, 50), 9) for s in (-1, 1)]
    r = random.Random(21); [tuft(pen, x, y, 30 + (y - hz) * .17, (176, 164, 84)) for x, y in sorted([(q, r.uniform(520, H)) for q in [r.choice((r.uniform(-20, 520), r.uniform(1420, W + 20))) for _ in range(110)]], key=lambda q: q[1])]; acacia(pen, 200, 760, 460, 7); acacia(pen, 1760, 740, 420, 8); pen.poly([(640, 640), (1290, 596), (1300, 650), (650, 704)], fill=(124, 90, 66), outline=OUT, w=4); [pen.line([(660 + i * 90, 668 - i * 6), (730 + i * 90, 663 - i * 6)], (92, 66, 50), 3) for i in range(7)]; pen.ellipse(646, 672, 16, 33, fill=(196, 156, 110), outline=OUT, w=3.4); [bush(pen, 1300 + q, 640 - abs(q) * .1, 44, (104, 126, 62), q + 90) for q in (0, 60, 110)]; return finish(pen)
def p_frente():
    """a trench of the war of 1936–39"""
    pen = Pen(); hz = 440; reg("frente18", hz, .82); hills(pen, hz, 1971, ((-20, 80, (170, 164, 150)), (0, 40, (170, 156, 112)))); land(pen, hz + 6, H + 20, (182, 160, 112), (156, 128, 88), seed=1972, n=200, kind="dirt"); r = random.Random(23); [W14.bare(pen, x, y, s, int(x), (92, 76, 66)) for x, y, s in ((230, 560, 120), (1640, 570, 130), (880, 500, 60))]
    [(pen.line([(x, 600), (x - 14, 540)], (90, 66, 50), 8), pen.line([(x, 600), (x + 14, 540)], (90, 66, 50), 8)) for x in range(60, W, 190)]; [pen.line([(x, 556 + 12 * j + 8 * math.sin(x * .05 + j * 2)) for x in range(-20, W + 30, 12)], (80, 74, 76), 2.4) for j in range(3)]
    for j in range(3):
        for i in range(30): x = -30 + i * 70 + (j % 2) * 34; y = 716 - j * 26; pen.ellipse(x, y, 38, 17, fill=sh((196, 172, 128), r.uniform(.9, 1.08)), outline=OUT, w=3)
    pen.poly([(-40, 728), (W + 40, 728), (W + 40, H + 20), (-40, H + 20)], fill=(142, 108, 78), outline=OUT, w=4); [pen.line([(x, 736), (x + r.uniform(-8, 8), 800)], (116, 86, 62), 4) for x in range(0, W, 46)]; pen.poly([(-40, 806), (W + 40, 806), (W + 40, H + 20), (-40, H + 20)], fill=(164, 130, 94), outline=OUT, w=3); return finish(pen)
def p_plato():
    """the set of a television series: a village of board and paint, lights, rails"""
    pen = Pen(); S = cam_of("plato18"); S.foot = 0; flatcam(S, "plato18"); hz = S.hz; pen.poly([(-40, -40), (W + 40, -40), (W + 40, hz + 6), (-40, hz + 6)], fill=(56, 58, 70), outline=None, w=0); pen.poly([(300, 90), (1620, 90), (1620, hz + 4), (300, hz + 4)], fill=(150, 190, 206), outline=OUT, w=6); ridge(pen, hz - 60, 70, (140, 156, 130), seed=1981, x0=300, x1=1620, bottom=hz + 4); ridge(pen, hz - 20, 40, (150, 156, 104), seed=1982, x0=300, x1=1620, bottom=hz + 4); land(pen, hz, H + 20, (176, 150, 104), (120, 104, 88), seed=1983, n=80, kind="dirt")
    [choza(pen, x, y, s, i + 60) for i, (x, y, s) in enumerate(((560, hz + 50, 230), (1360, hz + 56, 250)))]; [pen.line([(x, -20), (x, 60)], (30, 32, 40), 8) for x in range(140, W, 260)]; pen.line([(-20, 62), (W + 20, 62)], (40, 42, 52), 12)
    for x in range(140, W, 260): pen.poly([(x - 34, 64), (x + 34, 64), (x + 46, 128), (x - 46, 128)], fill=(44, 46, 56), outline=OUT, w=4); pen.ellipse(x, 130, 44, 12, fill=(255, 240, 190), outline=OUT, w=3)
    for x in (130, 1790): pen.line([(x, 300), (x, 820)], (60, 62, 72), 10); [pen.line([(x, 760), (x + q, 850)], (60, 62, 72), 8) for q in (-70, 70)]; pen.poly([(x - 60, 220), (x + 60, 220), (x + 50, 320), (x - 50, 320)], fill=(50, 52, 62), outline=OUT, w=4); pen.poly([(x - 44, 234), (x + 44, 234), (x + 38, 306), (x - 38, 306)], fill=(255, 244, 204), outline=OUT, w=3)
    [pen.line([(-20, y), (W + 20, y)], (96, 98, 110), 8) for y in (940, 1000)]; return finish(pen)
def p_espacio():
    pen = Pen(); reg("espacio18", 540, .98); im = pen.img; g = np.linspace(0, 1, im.height)[:, None]; a = np.array([14, 18, 40]) * (1 - g[..., None]) + np.array([34, 26, 58]) * g[..., None]; a = np.repeat(a, im.width, 1).astype(np.uint8); pen.img.paste(Image.fromarray(a).convert(im.mode), (0, 0)); r = random.Random(29); [pen.ellipse(r.uniform(0, W), r.uniform(0, H), q, q, fill=c, outline=None, w=0) for q, c in [(r.choice((1.2, 1.6, 2.2, 3.2)), r.choice(((255, 255, 246), (206, 220, 255), (255, 226, 190)))) for _ in range(420)]]; return finish(pen)
def table(): return {"llanura18": p_llanura, "foso18": p_foso, "castro18": p_castro, "sierra18": p_sierra, "oceano18": p_oceano, "puerto18": p_puerto, "trampa18": p_trampa, "tribola18": p_tribola, "venus18": p_venus, "camp18": p_camp, "erisana18": p_erisana, "precipicio18": p_precipicio, "cartago18": p_cartago, "zamora18": p_zamora, "viseu18": p_viseu, "angola18": p_angola, "frente18": p_frente}
FIX = {"tienda18": p_tienda18, "plato18": p_plato, "espacio18": p_espacio}


def register(BG, plate, over_sky):
    import json
    cd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plates")
    def keep(fn, n):
        def f(): r = fn(); json.dump(CAM12[n], open(os.path.join(cd, "cam_" + n + ".json"), "w")); return r
        return f
    for n, f in table().items(): BG[n] = over_sky("day", n + "_A", keep(f, n))
    for n, f in dict(IND, estudio18=p_estudio18, **FIX).items(): BG[n] = (lambda n, f: (lambda t: plate(n, f)))(n, keep(f, n))
def p_estudio18(): im = W12.p_estudio().copy(); reg("estudio18", 470, .98); im.paste(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps", "ib18.png")).convert("RGB").resize((792, 446), Image.LANCZOS), (564, 96)); return im
