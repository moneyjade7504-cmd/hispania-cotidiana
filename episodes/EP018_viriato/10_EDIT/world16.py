# -*- coding: utf-8 -*-
"""v16 places of EP016: Jemmingen and the Ems (1568), the heath of Mook (1574), the park of Pavía (1525), the flooded island of Bommel and the same
water frozen (1585), Antwerp's great square with its town hall and the spire, Amsterdam's quay, the dunes of Nieuwpoort (1600), museum, print shop, halls"""
import math, os, random
import numpy as np
from PIL import Image
from ink import Pen, SS, W, H, lerp, mix
from civil import OUT
from castilla import texture, ridge
import world12 as W12, world13 as W13, world14 as W14
from world12 import Scene, sh, sea, land, finish, reg, flatcam, hall, CAM12, HAZE, STONE, STONE2
from world13 import poplar, oak, reeds, room, tents, BRICK, STRAW
from world14 import X_, Z_, cam_of
from rig3 import V
from fig3 import GOLD, WHITE
W14.CAMS.update({"amberes": ((0, 3.4, -20), 0, 8.0, 64), "amsterdam": ((0, 3.2, -18), 0, 4.0, 62), "museo16": ((0, 2.5, -9), 0, 1.5, 60), "empel": ((0, 6.0, -30), 0, -1.0, 58)})
F0, F1 = (146, 162, 108), (152, 154, 98); EMS0, EMS1 = (150, 170, 170), (78, 108, 116); ICE0, ICE1 = (206, 218, 226), (176, 196, 212)


def windmill(pen, x, y, s, c=(150, 116, 80)):
    """a post mill of the 16th century"""
    pen.poly([(x - 10 * s, y), (x + 10 * s, y), (x + 3 * s, y - 40 * s), (x - 3 * s, y - 40 * s)], fill=(110, 84, 60), outline=OUT, w=2); pen.poly([(x - 24 * s, y - 36 * s), (x + 24 * s, y - 36 * s), (x + 24 * s, y - 92 * s), (x, y - 116 * s), (x - 24 * s, y - 92 * s)], fill=c, outline=OUT, w=2.5)
    for a in (.5, 2.07, 3.64, 5.21): q = [(x + math.cos(a + d) * r * s, y - 84 * s + math.sin(a + d) * r * s) for d, r in ((-.05, 8), (-.05, 76), (.18, 76), (.22, 12))]; pen.poly(q, fill=(236, 226, 202), outline=OUT, w=1.8)
def church16(pen, x, y, s, c=(186, 128, 98)):
    """brick village church with a saddle-roof tower"""
    pen.poly([(x, y), (x + 92 * s, y), (x + 92 * s, y - 40 * s), (x, y - 40 * s)], fill=c, outline=OUT, w=2.5); pen.poly([(x - 4 * s, y - 40 * s), (x + 96 * s, y - 40 * s), (x + 84 * s, y - 74 * s), (x + 8 * s, y - 74 * s)], fill=(120, 92, 84), outline=OUT, w=2.5); pen.poly([(x - 34 * s, y), (x + 2 * s, y), (x + 2 * s, y - 104 * s), (x - 34 * s, y - 104 * s)], fill=sh(c, 1.06), outline=OUT, w=2.5); pen.poly([(x - 38 * s, y - 104 * s), (x + 6 * s, y - 104 * s), (x - 16 * s, y - 150 * s)], fill=(110, 84, 78), outline=OUT, w=2.5)
    [pen.poly([(x + a * s, y - 8 * s), (x + (a + 9) * s, y - 8 * s), (x + (a + 9) * s, y - 28 * s), (x + (a + 4.5) * s, y - 34 * s), (x + a * s, y - 28 * s)], fill=(70, 62, 66), outline=None, w=0) for a in (14, 36, 58, 78)]; pen.poly([(x - 22 * s, y - 70 * s), (x - 10 * s, y - 70 * s), (x - 10 * s, y - 88 * s), (x - 22 * s, y - 88 * s)], fill=(70, 62, 66), outline=None, w=0)
def cottage(pen, x, y, s, c=(206, 184, 150), roof=(150, 112, 78)):
    pen.poly([(x, y), (x + 60 * s, y), (x + 60 * s, y - 24 * s), (x, y - 24 * s)], fill=c, outline=OUT, w=2); pen.poly([(x - 6 * s, y - 22 * s), (x + 66 * s, y - 22 * s), (x + 52 * s, y - 56 * s), (x + 8 * s, y - 56 * s)], fill=roof, outline=OUT, w=2); pen.poly([(x + 14 * s, y), (x + 24 * s, y), (x + 24 * s, y - 17 * s), (x + 14 * s, y - 17 * s)], fill=(90, 64, 50), outline=None, w=0)


def p_jemgum():
    """the peninsula of Jemmingen: flat meadows, a dike, the village, and the broad Ems closing the way behind"""
    pen = Pen(); hz = 450; reg("jemgum", hz, .80); ridge(pen, hz - 6, 16, (160, 176, 168), seed=601, bottom=hz + 20); sea(pen, hz + 4, hz + 92, c0=EMS0, c1=(112, 142, 148), seed=602, n=120); r = random.Random(3)
    [poplar(pen, x, hz + 4, r.uniform(20, 32), (138, 154, 128)) for x in range(40, W, 130)]; land(pen, hz + 86, H + 20, F0, F1, seed=603, n=330)
    pen.poly([(-40, hz + 118), (520, hz + 100), (1240, hz + 104), (W + 40, hz + 88), (W + 40, hz + 74), (1240, hz + 86), (520, hz + 82), (-40, hz + 96)], fill=(126, 142, 88), outline=OUT, w=3); church16(pen, 1370, hz + 92, 1.15); [cottage(pen, x, hz + y, s, c) for x, y, s, c in ((1240, 100, .8, (206, 184, 150)), (1540, 100, 1.0, (190, 130, 100)), (1640, 104, .85, (214, 196, 160)), (1180, 98, .6, (190, 150, 116)))]; windmill(pen, 330, hz + 100, 1.15)
    for i, (y, w_) in enumerate(((640, 10), (742, 16), (880, 26))): pts = [(x, y + 8 * math.sin(x * .004 + i)) for x in range(-40, W + 80, 60)]; pen.line(pts, (92, 116, 108), w_); pen.line([(x, y_ - w_ * .3) for x, y_ in pts], (156, 178, 170), w_ * .4)
    return finish(pen)


def p_ems():
    """in the river itself: grey-green water, the far bank a line"""
    pen = Pen(); hz = 390; reg("ems", hz, .80); ridge(pen, hz - 6, 18, (164, 178, 168), seed=611, bottom=hz + 22); r = random.Random(5); land(pen, hz + 2, hz + 30, F0, F1, seed=612, n=30); [poplar(pen, x, hz + 22, r.uniform(24, 40), (124, 144, 104)) for x in range(30, W, 96)]; church16(pen, 420, hz + 24, .62); windmill(pen, 1500, hz + 24, .7); sea(pen, hz + 26, H + 20, c0=EMS0, c1=EMS1, seed=613, n=420); reeds(pen, -20, 220, 1050, 34, 190, 7); reeds(pen, 1720, W + 20, 1050, 34, 190, 8); return finish(pen)


def p_mook():
    """the heath above the Meuse: heather, sand, birches, low hills"""
    pen = Pen(); hz = 460; reg("mook", hz, .80); [ridge(pen, hz - 34 + k * 14, a, c, seed=621 + k, bottom=hz + 30, outline=mix(OUT, HAZE, .6), w=2) for k, (a, c) in enumerate(((84, (176, 184, 178)), (56, (160, 156, 140)), (34, (146, 142, 104))))]; land(pen, hz, H + 20, (160, 150, 108), (150, 132, 98), seed=622, n=240); r = random.Random(6)
    pen.poly([(-40, hz + 40), (760, hz + 34), (W + 40, hz + 46), (W + 40, hz + 62), (760, hz + 48), (-40, hz + 58)], fill=(150, 172, 172), outline=mix(OUT, HAZE, .4), w=2)
    for _ in range(210): v = r.random() ** 1.3; x, y = r.uniform(-20, W + 20), hz + 66 + (H - hz - 66) * v; s = 9 + 34 * v; [pen.ellipse(x + r.uniform(-1, 1) * s, y - r.uniform(0, .5) * s, s * r.uniform(.4, .8), s * r.uniform(.22, .40), fill=sh(r.choice([(140, 104, 118), (126, 110, 84), (150, 120, 104)]), r.uniform(.86, 1.1)), outline=None, w=0) for _ in range(3)]
    for x, y, s in ((90, 560, 1.0), (170, 575, 1.2), (1760, 560, 1.1), (1850, 590, 1.35), (1500, 530, .7)): pen.poly([(x - 5 * s, y), (x + 5 * s, y), (x + 3 * s, y - 150 * s), (x - 3 * s, y - 150 * s)], fill=(236, 232, 222), outline=OUT, w=2); [pen.line([(x - 4 * s, y - k * 24 * s), (x + 3 * s, y - k * 24 * s - 3)], (70, 60, 58), 3) for k in range(1, 6)]; [pen.ellipse(x + r.uniform(-26, 26) * s, y - r.uniform(110, 190) * s, r.uniform(14, 24) * s, r.uniform(10, 18) * s, fill=sh((166, 176, 104), r.uniform(.86, 1.1)), outline=None, w=0) for _ in range(14)]
    return finish(pen)


def bare(pen, x, y, s, seed):
    """a winter tree"""
    r = random.Random(seed); col = sh((112, 90, 74), r.uniform(.8, 1.1))
    def br(x0, y0, a, L, w_, d):
        x1, y1 = x0 + math.cos(a) * L, y0 - math.sin(a) * L; pen.line([(x0, y0), (x1, y1)], OUT, w_ + 3) if w_ > 3 else None; pen.line([(x0, y0), (x1, y1)], col if w_ > 3 else sh(col, .8), w_)
        if d: [br(x1, y1, a + e + r.uniform(-.15, .15), L * r.uniform(.60, .78), w_ * .58, d - 1) for e in ((-.55, .5) if d < 3 else (-.6, .05, .62))]
    br(x, y, math.pi / 2 + r.uniform(-.06, .06), s * .75, s * .13, 4)
def p_parque():
    """the walled hunting park of Mirabello in February: bare trees left and right, wet leaves, mist between the trunks"""
    pen = Pen(); hz = 450; reg("parque16", hz, .82); [ridge(pen, hz - 20 + k * 12, a, c, seed=631 + k, bottom=hz + 30, outline=None) for k, (a, c) in enumerate(((60, (186, 190, 190)), (36, (170, 172, 164))))]; r = random.Random(7); [bare(pen, x, hz + 14, r.uniform(80, 120), int(x)) for x in range(10, W, 58)]; pen.poly([(-40, hz + 26), (W + 40, hz + 20), (W + 40, hz - 34), (-40, hz - 28)], fill=(196, 150, 118), outline=OUT, w=3); [pen.line([(x, hz - 30), (x, hz + 22)], (160, 116, 90), 2) for x in range(0, W, 64)]
    land(pen, hz + 20, H + 20, (156, 148, 110), (140, 118, 82), seed=632, n=240)
    for _ in range(260): v = r.random() ** 1.3; x, y = r.uniform(0, W), hz + 30 + (H - hz) * v; s = 4 + 13 * v; pen.ellipse(x, y, s, s * .4, fill=sh(r.choice([(166, 116, 66), (140, 96, 60), (186, 144, 84)]), r.uniform(.8, 1.1)), outline=None, w=0)
    for x, y, s in ((250, 590, 210), (1690, 590, 220), (480, 540, 150), (1440, 536, 150), (60, 700, 330), (1880, 700, 340), (700, 512, 100), (1220, 510, 104)): bare(pen, x, y, s, int(x) + 3)
    return finish(pen)


def isle(pen, hz, snow):
    """what is left of the land: the dike of Empel with its church"""
    G_ = (222, 226, 226) if snow else (126, 128, 88); pen.poly([(180, hz + 92), (420, hz + 54), (900, hz + 46), (1180, hz + 60), (1360, hz + 92)], fill=G_, outline=OUT, w=3); church16(pen, 620, hz + 58, 1.35, (170, 118, 92)); [cottage(pen, x, hz + 68, s, c, (232, 234, 234) if snow else (140, 104, 74)) for x, s, c in ((430, .9, (196, 168, 132)), (860, 1.0, (178, 124, 96)), (980, .85, (200, 178, 146)))]
    if snow: pen.poly([(616, hz - 40), (750, hz - 40), (734, hz - 64), (634, hz - 64)], fill=(236, 238, 238), outline=None, w=0)
def p_empel():
    """December 1585: the dikes are cut, the island is a grey sea; only a strip of dike is dry"""
    pen = Pen(); hz = 430; reg("empel", hz, .80); ridge(pen, hz - 4, 12, (166, 176, 178), seed=641, bottom=hz + 14); sea(pen, hz + 6, H, c0=(150, 164, 168), c1=(92, 112, 120), seed=642, n=360); r = random.Random(8); [poplar(pen, x, hz + 30 + (x % 5) * 3, r.uniform(20, 34), (112, 104, 88)) for x in (1480, 1530, 1590, 1720, 1790, 60, 110)]; isle(pen, hz, False)
    [pen.poly([(x, y), (x + 60 * s, y), (x + 48 * s, y - 30 * s), (x + 12 * s, y - 30 * s)], fill=(140, 104, 74), outline=OUT, w=2) for x, y, s in ((1560, 560, 1.0), (1330, 520, .6))]       # drowned roofs
    pts = [(x, 850 + 22 * math.sin(x * .003 + 1) + 6 * math.sin(x * .02)) for x in range(-40, W + 80, 40)]; pen.poly(pts + [(W + 60, H + 40), (-40, H + 40)], fill=(112, 98, 72), outline=OUT, w=4); [pen.ellipse(r.uniform(0, W), r.uniform(880, H), r.uniform(10, 40), r.uniform(4, 12), fill=sh((112, 98, 72), r.uniform(.78, 1.14)), outline=None, w=0) for _ in range(120)]; reeds(pen, -20, 260, 890, 26, 90, 3); reeds(pen, 1640, W + 20, 890, 26, 90, 4); return finish(pen)
def frozen(pen, hz, y1, seed, n=60):
    for i in range(14): a, b = hz + (y1 - hz) * (i / 14) ** 1.4, hz + (y1 - hz) * ((i + 1) / 14) ** 1.4; pen.poly([(-40, a), (W + 40, a), (W + 40, b + 2), (-40, b + 2)], fill=mix(ICE0, ICE1, i / 13), outline=None, w=0)
    r = random.Random(seed)
    for _ in range(n):       # cracks
        v = r.random() ** 1.2; x, y = r.uniform(0, W), hz + 8 + (y1 - hz) * v; P = [(x, y)]
        for _ in range(r.randint(3, 6)): x += r.uniform(-90, 90) * (.25 + v); y += r.uniform(-14, 22) * (.25 + v); P.append((x, y))
        pen.line(P, (236, 244, 248), 2 + 3 * v); pen.line([(a + 2, b + 2) for a, b in P], (140, 164, 186), 1.2 + 1.6 * v)
    for _ in range(46): v = r.random() ** 1.2; x, y = r.uniform(0, W), hz + 10 + (y1 - hz) * v; s = 40 + 200 * v; pen.ellipse(x, y, s, s * .13, fill=(240, 246, 248, 120), outline=None, w=0)       # blown snow
    for _ in range(26): v = r.random() ** 1.2; x, y = r.uniform(0, W), hz + 10 + (y1 - hz) * v; s = 6 + 30 * v; pen.poly([(x - s, y), (x - s * .3, y - s * .7), (x + s * .5, y - s * .5), (x + s, y)], fill=(222, 234, 242), outline=(120, 140, 160), w=1.5 + v)
def p_empel_h():
    """the same view after the night of the frost"""
    pen = Pen(); hz = 430; reg("empel_h", hz, .80); ridge(pen, hz - 4, 12, (196, 206, 214), seed=641, bottom=hz + 14); frozen(pen, hz + 6, H, 651); r = random.Random(8); [bare(pen, x, hz + 30 + (x % 5) * 3, r.uniform(26, 40), int(x)) for x in (1480, 1530, 1590, 1720, 1790, 60, 110)]; isle(pen, hz, True); [pen.poly([(x, y), (x + 60 * s, y), (x + 48 * s, y - 30 * s), (x + 12 * s, y - 30 * s)], fill=(230, 234, 236), outline=OUT, w=2) for x, y, s in ((1560, 560, 1.0), (1330, 520, .6))]
    pts = [(x, 850 + 22 * math.sin(x * .003 + 1) + 6 * math.sin(x * .02)) for x in range(-40, W + 80, 40)]; pen.poly(pts + [(W + 60, H + 40), (-40, H + 40)], fill=(214, 220, 222), outline=OUT, w=4); [pen.ellipse(r.uniform(0, W), r.uniform(880, H), r.uniform(14, 60), r.uniform(5, 14), fill=sh((214, 220, 222), r.uniform(.90, 1.06)), outline=None, w=0) for _ in range(100)]; reeds(pen, -20, 260, 890, 26, 90, 3); return finish(pen)
def p_hielo():
    """out on the ice, the dike behind"""
    pen = Pen(); hz = 420; reg("hielo", hz, .80); ridge(pen, hz - 4, 14, (190, 202, 212), seed=661, bottom=hz + 14); frozen(pen, hz + 4, H + 20, 662, 80); isle(pen, hz - 14, True); r = random.Random(9); [bare(pen, x, hz + 22, r.uniform(24, 40), int(x)) for x in (1500, 1580, 1690, 1800, 60)]; return finish(pen)


def gable(S, x, z, w, h, c, face, n=5, step=1.0):
    K = (lambda a, y: (x, y, z + a)) if face else (lambda a, y: (x + a, y, z)); P = [K(-w / 2, 0), K(w / 2, 0), K(w / 2, h)]
    for i in range(n): P += [K(w / 2 - w * i / (2 * n), h + i * step + step), K(w / 2 - w * (i + 1) / (2 * n), h + i * step + step)]
    for i in range(n - 1, -1, -1): P += [K(-(w / 2 - w * (i + 1) / (2 * n)), h + i * step + step), K(-(w / 2 - w * i / (2 * n)), h + i * step + step)]
    S.poly(P + [K(-w / 2, h)], c, 1.2)
    for fl in range(int((h + 2) / 2.8)):
        for q in (-.28, 0, .28):
            a = q * w; b = .3 + fl * 2.8; S.poly([K(a - .42, b + .5), K(a + .42, b + .5), K(a + .42, b + 2.2), K(a - .42, b + 2.2)], (74, 70, 76) if fl else (96, 66, 48), 1.2, bias=-.4, lit=1); S.poly([K(a - .04, b + .5), K(a + .04, b + .5), K(a + .04, b + 2.2), K(a - .04, b + 2.2)], (226, 216, 196), 0, bias=-.5, lit=1); S.poly([K(a - .5, b + 2.24), K(a + .5, b + 2.24), K(a + .5, b + 2.44), K(a - .5, b + 2.44)], sh(c, 1.18), 0, bias=-.5, lit=1)
def paving(S, c=(188, 180, 164), x0=-15, n=20, m=24, seed=13):
    r = random.Random(seed)
    for i in range(n):
        for j in range(m): a, b = x0 + i * 1.5, -17 + j * 1.6; S.poly([(a, 0, b), (a + 1.5, 0, b), (a + 1.5, 0, b + 1.6), (a, 0, b + 1.6)], sh(c, r.uniform(.92, 1.05)), .5, bias=20)
def p_amberes():
    """the Grote Markt of Antwerp in 1576: the new town hall, guild houses, the cathedral spire above the roofs"""
    pen = Pen(); S = cam_of("amberes"); S.foot = 0; S.haze = 620; flatcam(S, "amberes"); hz = S.hz; land(pen, hz - 2, H + 20, (190, 182, 166), (180, 170, 150), seed=671, n=20, kind="dirt"); paving(S); LS = (222, 206, 172); C = [(184, 104, 80), (214, 186, 146), (166, 92, 74), (226, 206, 170), (192, 124, 92)]
    for k in range(5): gable(S, -17, -8 + k * 6.6, 6.3, 9.5 + (k * 7 % 4), C[k % 5], True); gable(S, 17, -8 + k * 6.6, 6.3, 10 + (k * 5 % 4), C[(k + 2) % 5], True)
    # spire of Our Lady
    S.box(V(-13.5, 0, 52), X_, Z_, 3.0, 40, 3.0, (206, 192, 164)); [S.box(V(-13.5 + a * 2.6, 0, 52 - 2.8), X_, Z_, .5, 43, .5, (216, 202, 174)) for a in (-1, 1)]; S.box(V(-13.5, 40, 52), X_, Z_, 1.9, 9, 1.9, (212, 198, 170)); S.box(V(-13.5, 49, 52), X_, Z_, 1.1, 6, 1.1, (212, 198, 170)); S.poly([(-14.8, 55, 50.8), (-12.2, 55, 50.8), (-13.5, 68, 52)], (190, 176, 150), 1, lit=1, bias=-2)
    for b in (8, 18, 28, 41): S.poly([(-14.4, b, 48.9), (-12.6, b, 48.9), (-12.6, b + 6, 48.9), (-13.5, b + 7.6, 48.9), (-14.4, b + 6, 48.9)], (88, 80, 80), 1.2, lit=1, bias=-3)
    S.house(-24, 0, 54, 16, 14, 15, 0, col=(206, 190, 160), roof=(110, 100, 104), seed=5, win=False)
    # town hall: rustic arcade, two floors of cross windows, open gallery, tall central gable
    z = 30; x0, x1 = -9.5, 13.5; S.box(V(2, 0, z + 5), X_, Z_, 11.5, 13.4, 5, LS)
    for i in range(12): x = x0 + 1 + i * 1.92; S.poly([(x - .62, 0, z - .04), (x + .62, 0, z - .04), (x + .62, 2.3, z - .04), (x, 2.9, z - .04), (x - .62, 2.3, z - .04)], (92, 72, 62), 1, lit=1, bias=-2); [S.poly([(x - .55, y, z - .04), (x + .55, y, z - .04), (x + .55, y + 2.3, z - .04), (x - .55, y + 2.3, z - .04)], (84, 88, 100), 1, lit=1, bias=-2) for y in (4.0, 7.4)]; [S.poly([(x - .55, y + 1.1, z - .06), (x + .55, y + 1.1, z - .06), (x + .55, y + 1.25, z - .06), (x - .55, y + 1.25, z - .06)], LS, 0, lit=1, bias=-3) for y in (4.0, 7.4)]; S.poly([(x - .62, 10.9, z - .04), (x + .62, 10.9, z - .04), (x + .62, 12.7, z - .04), (x - .62, 12.7, z - .04)], (96, 78, 70), .8, lit=1, bias=-2)
    [S.poly([(x0, y, z - .1), (x1, y, z - .1), (x1, y + .3, z - .1), (x0, y + .3, z - .1)], sh(LS, 1.08), .8, lit=1, bias=-3) for y in (3.3, 6.8, 10.4, 13.2)]; S.poly([(x0 - .4, 13.4, z - .2), (x1 + .4, 13.4, z - .2), (x1 - 1.6, 18, z + 4.6), (x0 + 1.6, 18, z + 4.6)], (112, 104, 112), 1.2, bias=-1)
    S.box(V(2, 0, z - .3), X_, Z_, 3.3, 14, .5, sh(LS, 1.03)); [S.poly([(2 - w_, y, z - .9), (2 + w_, y, z - .9), (2 + w_ * .92, y + 3.0, z - .9), (2 - w_ * .92, y + 3.0, z - .9)], sh(LS, 1.05), 1.1, lit=1, bias=-4) for w_, y in ((3.1, 14), (2.3, 17), (1.4, 20))]; S.poly([(.6, 23, z - .9), (3.4, 23, z - .9), (2, 26, z - .9)], (214, 176, 104), 1.1, lit=1, bias=-4)
    for y, n_ in ((1.2, 1), (4.4, 2), (7.8, 2), (14.6, 1), (17.6, 1)): [S.poly([(2 + (i - (n_ - 1) / 2) * 2.4 - .7, y, z - 1.0), (2 + (i - (n_ - 1) / 2) * 2.4 + .7, y, z - 1.0), (2 + (i - (n_ - 1) / 2) * 2.4 + .7, y + 1.9, z - 1.0), (2 + (i - (n_ - 1) / 2) * 2.4, y + 2.4, z - 1.0), (2 + (i - (n_ - 1) / 2) * 2.4 - .7, y + 1.9, z - 1.0)], (110, 76, 62), 1, lit=1, bias=-5) for i in range(n_)]
    [S.box(V(x, 18, z + 3), X_, Z_, .3, 4, .3, (214, 176, 104)) for x in (-7, 11)]; S.paint(pen); return finish(pen)


def p_amsterdam():
    """a canal of Amsterdam: warehouses, gables, masts"""
    pen = Pen(); S = cam_of("amsterdam"); S.foot = 0; S.haze = 620; flatcam(S, "amsterdam"); hz = S.hz; land(pen, hz - 2, H + 20, (176, 168, 150), (168, 156, 134), seed=681, n=20, kind="dirt"); S.poly([(-30, -.3, 4), (30, -.3, 4), (30, -.3, 26), (-30, -.3, 26)], (112, 142, 146), .5, bias=30, lit=1); [S.poly([(x, -.28, z), (x + 3, -.28, z), (x + 3, -.28, z + .16), (x, -.28, z + .16)], (176, 200, 200), 0, bias=29, lit=1) for x, z in [(random.Random(i).uniform(-28, 26), random.Random(i + 50).uniform(5, 25)) for i in range(60)]]; paving(S, (182, 170, 150), -21, 28, 13, 14); C = [(150, 78, 64), (176, 100, 76), (134, 74, 66), (206, 178, 140), (164, 92, 70)]
    for k in range(9): gable(S, -26 + k * 6.4, 27, 6.1, 9 + (k * 5 % 4), C[k % 5], False, 4 if k % 2 else 6, .9); S.poly([(-26 + k * 6.4 - .1, 12, 26.9), (-26 + k * 6.4 + .1, 12, 26.9), (-26 + k * 6.4 + .1, 12.4, 25.6), (-26 + k * 6.4 - .1, 12.4, 25.6)], (90, 66, 50), .6, bias=-3)
    S.box(V(9, 0, 44), X_, Z_, 2.4, 26, 2.4, (176, 110, 84)); S.poly([(6.4, 26, 41.4), (11.6, 26, 41.4), (9, 38, 44)], (96, 104, 104), 1, lit=1, bias=-1); S.paint(pen); return finish(pen)


def p_dunas():
    """Nieuwpoort, July 1600: dunes with marram grass, the beach, the North Sea"""
    pen = Pen(); hz = 440; reg("dunas16", hz, .80); sea(pen, hz, hz + 130, c0=(150, 184, 194), c1=(120, 164, 176), seed=691, n=160); r = random.Random(10); [pen.poly([(x, y), (x + 26 * s, y), (x + 22 * s, y + 6 * s), (x + 4 * s, y + 6 * s)], fill=(110, 84, 64), outline=OUT, w=1.6) or pen.poly([(x + 12 * s, y), (x + 13 * s, y - 30 * s), (x + 24 * s, y - 6 * s)], fill=(236, 228, 206), outline=OUT, w=1.6) for x, y, s in ((300, hz + 14, 1.0), (520, hz + 10, .8), (860, hz + 18, 1.2), (980, hz + 8, .7))]
    [pen.line([(x, hz + 118 + 5 * math.sin(x * .02)) for x in range(-20, 1500, 30)], (244, 250, 250), 7)]; land(pen, hz + 122, H + 20, (226, 208, 160), (214, 188, 134), seed=692, n=140, kind="dirt")
    for (x, y, w_, h_, c) in ((1500, hz + 190, 620, 190, (214, 194, 140)), (1820, hz + 250, 560, 250, (206, 182, 126)), (60, hz + 330, 460, 150, (212, 190, 136))):
        P = [(x + w_ * u, y - h_ * max(0, math.cos(u * math.pi / 2)) ** 1.3 * (1 + .06 * math.sin(u * 9))) for u in np.linspace(-1, 1, 30)]; pen.poly(P, fill=c, outline=OUT, w=3)
        for _ in range(80): u = r.uniform(-.85, .85); yy = y - h_ * max(0, math.cos(u * math.pi / 2)) ** 1.3 * r.uniform(.55, 1.0); xx = x + w_ * u; s = r.uniform(12, 30); [pen.line([(xx, yy), (xx + k * s * .5, yy - s)], (130, 142, 84), 2.4) for k in (-1, 0, 1)]
    return finish(pen)


# ------------------------------------------------------------------ interiors
def f_museo(S, pen):
    """the great canvas of the lances and two smaller frames"""
    z = 11.4; fr = lambda x0, x1, y0, y1, c, b: S.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], c, 1.4, lit=1, bias=b); fr(-3.9, 3.9, 1.3, 6.3, (176, 134, 66), -1); fr(-3.6, 3.6, 1.6, 6.0, (156, 176, 186), -2); fr(-3.6, 3.6, 1.6, 3.4, (150, 140, 96), -3)
    for i in range(22): x = -.4 + i * .17; S.poly([(x, 2.6, z), (x + .035, 2.6, z), (x + .06 + .02 * (i % 3), 5.7 - .12 * (i % 4), z), (x + .03 + .02 * (i % 3), 5.7 - .12 * (i % 4), z)], (104, 74, 52), 0, lit=1, bias=-4)
    r = random.Random(4)
    for i in range(26): x = -3.3 + i * .26; y = 1.7 + r.uniform(0, .5); c = r.choice([(120, 60, 50), (70, 74, 90), (150, 120, 80), (60, 56, 60), (206, 190, 150)]); S.poly([(x - .16, y, z), (x + .16, y, z), (x + .12, y + 1.0, z), (x - .12, y + 1.0, z)], c, .6, lit=1, bias=-5 - y * -.2); S.poly([(x + .11 * math.cos(a), y + 1.14 + .13 * math.sin(a), z) for a in np.linspace(0, 6.28, 8)[:-1]], (214, 170, 130), .5, lit=1, bias=-6)
    for x0 in (-6.6, 5.0): fr(x0, x0 + 1.7, 2.4, 4.8, (176, 134, 66), -1); fr(x0 + .15, x0 + 1.55, 2.55, 4.65, (90, 60, 54), -2); S.poly([(x0 + .85 + .32 * math.cos(a), 3.9 + .40 * math.sin(a), z) for a in np.linspace(0, 6.28, 12)[:-1]], (214, 170, 130), .8, lit=1, bias=-3); S.poly([(x0 + .3, 2.6, z), (x0 + 1.4, 2.6, z), (x0 + 1.1, 3.4, z), (x0 + .6, 3.4, z)], (60, 50, 54), .8, lit=1, bias=-3)
    [S.poly([(x, .75, z - 2.2), (x + 2.4, .75, z - 2.2), (x + 2.4, .82, z - 2.2), (x, .82, z - 2.2)], (170, 40, 40), 0, lit=1, bias=-6) for x in (-3.6, -1.2, 1.2)]; [S.box(V(x, 0, z - 2.2), X_, Z_, .06, .9, .06, (206, 170, 90)) for x in (-3.6, -1.2, 1.2, 3.6)]
def f_imprenta(S, pen):
    """sheets drying on lines, cases of type"""
    for j, z in enumerate((4.5, 8.0)):
        S.poly([(-5, 3.5, z), (5, 3.5, z), (5, 3.53, z), (-5, 3.53, z)], (110, 80, 56), 0, lit=1)
        for i in range(8): x = -4.5 + i * 1.2; S.poly([(x, 2.5, z), (x + .8, 2.5, z), (x + .8, 3.6, z - .05), (x, 3.6, z - .05)], (244, 236, 214), 1, lit=1, bias=-.3); [S.poly([(x + .12, 2.65 + k * .16, z - .06), (x + .66, 2.65 + k * .16, z - .06), (x + .66, 2.69 + k * .16, z - .06), (x + .12, 2.69 + k * .16, z - .06)], (120, 104, 92), 0, lit=1, bias=-.5) for k in range(5)]
    for s in (-1, 1): S.box(V(s * 5.2, 0, 7), X_, Z_, .9, 1.1, 2.4, (134, 96, 62)); [S.poly([(s * 4.3, 1.12, 5 + k * .6), (s * 6.1, 1.12, 5 + k * .6), (s * 6.1, 1.12, 5.4 + k * .6), (s * 4.3, 1.12, 5.4 + k * .6)], (80, 62, 50), .6, lit=1, bias=-1) for k in range(7)]
def f_gante(S, pen): S.box(V(0, 0, 8.6), X_, Z_, 3.4, .95, .7, (60, 100, 76)); S.box(V(0, .95, 8.6), X_, Z_, 3.5, .06, .8, (76, 120, 92)); [S.poly([(x, 1.02, 8.3), (x + .5, 1.02, 8.3), (x + .5, 1.02, 8.7), (x, 1.02, 8.7)], (244, 236, 214), .7, lit=1, bias=-1) for x in (-1.6, -.2, 1.0)]
IND = {"museo16": room("museo16", hall("museo16", (176, 64, 58), ((186, 140, 96), (170, 124, 84)), w=11, h=7.4, d=20, ceil=(226, 216, 196), seed=701, deco="none", dais=False, win=False), f_museo),
       "imprenta": room("imprenta", hall("imprenta", (206, 184, 148), ((168, 126, 88), (156, 116, 80)), w=9.4, h=4.6, d=18, ceil=(110, 78, 54), seed=702, deco="none", dais=False), f_imprenta),
       "gante": room("gante", hall("gante", (196, 176, 140), ((206, 196, 176), (120, 112, 108)), w=10.5, h=6.4, d=19, ceil=(104, 74, 52), seed=703, deco="tapestry", c1=(56, 96, 74), c2=GOLD, dais=False), f_gante),
       "escorial": room("escorial", hall("escorial", (206, 200, 188), ((196, 180, 150), (170, 150, 122)), w=8.6, h=5.0, d=16.5, ceil=(150, 140, 128), seed=704, deco="none", dais=False), lambda S, pen: None),
       "salon18": room("salon18", hall("salon18", (226, 216, 194), ((206, 180, 140), (178, 140, 100)), w=11, h=7.4, d=20, ceil=(236, 228, 208), seed=705, deco="tapestry", c1=(58, 82, 146), c2=GOLD), lambda S, pen: None)}
def table(): return {"jemgum": p_jemgum, "ems": p_ems, "mook": p_mook, "parque16": p_parque, "empel": p_empel, "empel_h": p_empel_h, "hielo": p_hielo, "amberes": p_amberes, "amsterdam": p_amsterdam, "dunas16": p_dunas}


def register(BG, plate, over_sky):
    import json
    cd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plates")
    def keep(fn, n):
        def f(): r = fn(); json.dump(CAM12[n], open(os.path.join(cd, "cam_" + n + ".json"), "w")); return r
        return f
    for n, f in table().items(): BG[n] = over_sky("day", n + "_A", keep(f, n))
    for n, f in dict(IND, estudio16=p_estudio16).items(): BG[n] = (lambda n, f: (lambda t: plate(n, f)))(n, keep(f, n))
def p_estudio16(): im = W12.p_estudio().copy(); reg("estudio16", 470, .98); im.paste(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps", "eu16.png")).convert("RGB").resize((792, 446), Image.LANCZOS), (564, 96)); return im
