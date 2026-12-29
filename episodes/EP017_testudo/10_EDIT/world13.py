# -*- coding: utf-8 -*-
"""v13 places of EP013: the Elbe at Mühlberg, a Castilian village, tavern, camp of huts, comrades' room, battlefields seen from the ground
and from above, the hospital of Malines, a Flemish square, an army base today. Built with the Scene engine of world12."""
import math, os, random
import numpy as np
from PIL import Image
from ink import Pen, SS, W, H, lerp, mix
from civil import OUT
from castilla import texture, ridge
import world12 as W12, things3, act3, rig3
from world12 import Scene, sh, sea, land, bush, cypress, finish, reg, flatcam, hall, far_shore, STONE, STONE2, ROOF, GRASS, DIRT, SEA0, SEA1, HAZE, CAM12
from rig3 import V, unit, Rig
from fig3 import WOOD, GOLD, RED, WHITE, BLACK, STEEL

STRAW = (206, 176, 108); BRICK = (176, 100, 78); RIV0, RIV1 = (150, 168, 162), (86, 112, 112)


def poplar(pen, x, y, s, col=(120, 140, 84)):
    pen.poly([(x - s * .05, y), (x + s * .05, y), (x + s * .04, y - s * .4), (x - s * .04, y - s * .4)], fill=(110, 84, 60), outline=OUT, w=max(1, s * .02)); pen.poly([(x, y - s * 2.1), (x + s * .20, y - s * 1.3), (x + s * .24, y - s * .6), (x + s * .08, y - s * .25), (x - s * .08, y - s * .25), (x - s * .24, y - s * .6), (x - s * .20, y - s * 1.3)], fill=col, outline=OUT, w=max(1, s * .03)); pen.line([(x + s * .07, y - s * 1.7), (x + s * .10, y - s * .5)], sh(col, .8), max(1, s * .04))
def oak(pen, x, y, s, col=(104, 124, 72), seed=1):
    r = random.Random(seed); pen.poly([(x - s * .07, y), (x + s * .07, y), (x + s * .05, y - s * .7), (x - s * .05, y - s * .7)], fill=(104, 78, 56), outline=OUT, w=max(1, s * .02)); P = [(x + r.uniform(-.5, .5) * s, y - s * r.uniform(.8, 1.4), s * r.uniform(.28, .42)) for _ in range(8)]; [pen.ellipse(a, b, c + s * .03, c * .85 + s * .03, fill=OUT, outline=None, w=0) for a, b, c in P]; [pen.ellipse(a, b, c, c * .85, fill=sh(col, r.uniform(.9, 1.08)), outline=None, w=0) for a, b, c in P]
def tents(pen, specs, cols, flag=None):
    for i, (x, g, s) in enumerate(specs): q = Rig(x, g, s, "day", pitch=7, lw=max(.8, s * .0060)); a, b = cols[i % len(cols)]; things3.tent3(q, V(0, 0, 0), col=a, col2=b, flag=flag if flag and i % 3 == 0 else None, n=8 if i % 2 else 12); q.flush(pen, contour=False)
def reeds(pen, x0, x1, y, n, s, seed=1):
    r = random.Random(seed)
    for _ in range(n): x = r.uniform(x0, x1); h = s * r.uniform(.6, 1.2); b = r.uniform(-.2, .2) * h; pen.line([(x, y + r.uniform(0, s * .2)), (x + b * .4, y - h * .6), (x + b, y - h)], (116, 124, 72), max(1.5, s * .05))


# ------------------------------------------------------------------ the Elbe
def p_elba(name="elba", camp=True):
    """from our bank: mud and reeds in front, the wide river, the Saxon camp beyond"""
    def f():
        pen = Pen(); hz = 430; reg(name, hz, .62);
        for k, (a, c) in enumerate(((60, (172, 182, 180)), (36, (150, 164, 150)))): ridge(pen, hz - 24 + k * 14, a, c, seed=201 + k, bottom=hz + 40)
        land(pen, hz, 520, (160, 168, 128), (150, 156, 108), seed=31, n=40); r = random.Random(5); [poplar(pen, 60 + i * 96 + r.uniform(-30, 30), hz + 18 + r.uniform(0, 14), r.uniform(34, 58)) for i in range(20)]
        if camp: tents(pen, [(r.uniform(260, 1660), 474 + i * 1.4, 54 + i * 1.6) for i in range(22)], [((206, 166, 60), (70, 66, 70)), ((236, 226, 200), (206, 166, 60)), ((120, 110, 96), (230, 214, 170))], flag=((230, 200, 90), "stripe", (44, 42, 48)))
        pen.poly([(-40, 512), (500, 508), (1200, 514), (W + 40, 506), (W + 40, 540), (-40, 540)], fill=(140, 124, 90), outline=OUT, w=2); sea(pen, 532, 900, c0=RIV0, c1=RIV1, seed=32, n=260)
        pts = [(x, 884 + 16 * math.sin(x * .005 + 2) + 5 * math.sin(x * .03)) for x in range(-40, W + 80, 40)]; pen.poly(pts + [(W + 60, H + 40), (-40, H + 40)], fill=(146, 132, 92), outline=OUT, w=4); r = random.Random(8)
        for _ in range(120): x, y = r.uniform(0, W), r.uniform(900, H); s = 3 + 9 * (y - 890) / 190; pen.ellipse(x, y, s * 1.4, s * .5, fill=sh((146, 132, 92), r.uniform(.82, 1.1)), outline=None, w=0)
        reeds(pen, -20, 420, 910, 60, 120, 3); reeds(pen, 1480, W + 20, 910, 60, 130, 4); return finish(pen)
    return f


def p_orilla(name="orilla"):
    """from the far bank: the water we must come out of, our side lost in the distance"""
    def f():
        pen = Pen(); hz = 400; reg(name, hz, .78); [ridge(pen, hz - 20 + k * 12, a, c, seed=211 + k, bottom=hz + 40) for k, (a, c) in enumerate(((56, (174, 184, 182)), (30, (152, 166, 152))))]; r = random.Random(6); [poplar(pen, 40 + i * 110 + r.uniform(-40, 40), hz + 22, r.uniform(30, 48)) for i in range(18)]
        sea(pen, hz + 16, 960, c0=RIV0, c1=RIV1, seed=33, n=330); pts = [(x, 946 + 14 * math.sin(x * .006) + 5 * math.sin(x * .03)) for x in range(-40, W + 80, 40)]; pen.poly(pts + [(W + 60, H + 40), (-40, H + 40)], fill=(140, 130, 88), outline=OUT, w=4); reeds(pen, -20, 330, 975, 46, 170, 5); reeds(pen, 1600, W + 20, 975, 46, 180, 6)
        for x, y, s in ((1250, 560, 60), (1330, 566, 60), (1410, 560, 60)): pen.poly([(x - s, y - 12), (x + s, y - 12), (x + s * .8, y + 14), (x - s * .8, y + 14)], fill=(134, 98, 64), outline=OUT, w=3)
        return finish(pen)
    return f


def field(name, hz=500, k=.80, far=((120, (170, 182, 180)), (70, (148, 162, 142))), g0=(158, 160, 106), g1=(170, 156, 104), deco=None, seed=41, kind="grass"):
    def f():
        pen = Pen(); reg(name, hz, k); [ridge(pen, hz - 46 + i * 22, a, c, seed=seed + i, bottom=hz + 40, outline=mix(OUT, HAZE, .6), w=2) for i, (a, c) in enumerate(far)]; land(pen, hz, H + 20, g0, g1, seed=seed, n=300, kind=kind); r = random.Random(seed)
        if deco == "trees": [oak(pen, x, hz + 14 + r.uniform(0, 12), r.uniform(44, 76), seed=i) for i, x in enumerate(list(range(20, 620, 70)) + list(range(1320, W + 40, 74)))]
        if deco == "italia":
            [cypress(pen, x, hz + 16, r.uniform(34, 52)) for x in (120, 170, 240, 1560, 1640, 1700)]; S = Scene((0, 12, -200), 0, 1, 40, haze=900); [S.house(x, 0, z, 12, 10, h, 0, col=(230, 206, 164), seed=i) for i, (x, z, h) in enumerate(((-96, 60, 8), (-82, 66, 12), (70, 70, 8)))]; S.paint(pen)
        if deco in ("flandes", "rocroi"):
            for x, s in ((330, 1.0), (1530, .8)) if deco == "flandes" else ():
                y = hz + 12; pen.poly([(x - 34 * s, y), (x + 34 * s, y), (x + 22 * s, y - 110 * s), (x - 22 * s, y - 110 * s)], fill=(206, 186, 156), outline=OUT, w=3); pen.poly([(x - 28 * s, y - 108 * s), (x + 28 * s, y - 108 * s), (x, y - 144 * s)], fill=(130, 76, 58), outline=OUT, w=3); [pen.poly([(x + math.cos(a) * 10 * s, y - 112 * s + math.sin(a) * 10 * s), (x + math.cos(a - .10) * 88 * s, y - 112 * s + math.sin(a - .10) * 88 * s), (x + math.cos(a + .12) * 88 * s, y - 112 * s + math.sin(a + .12) * 88 * s)], fill=(238, 230, 208), outline=OUT, w=2) for a in (.5, 2.07, 3.64, 5.21)]
            [poplar(pen, x, hz + 16, r.uniform(44, 66)) for x in list(range(620, 1300, 46)) if r.random() < .8]; pen.poly([(-40, hz + 70), (700, hz + 60), (W + 40, hz + 74), (W + 40, hz + 88), (700, hz + 72), (-40, hz + 84)], fill=RIV0, outline=mix(OUT, HAZE, .4), w=2)
            if deco == "rocroi": [pen.ellipse(x, y, rx, ry, fill=(132, 150, 146), outline=sh(g1, .7), w=2) for x, y, rx, ry in ((300, 720, 190, 22), (1500, 690, 160, 18), (1180, 860, 220, 24))]
        return finish(pen)
    return f


def p_alto_campo(name="campo_alto", g0=(162, 164, 108), g1=(150, 152, 96)):
    """the field seen from a hill: no horizon, men keep nearly the same size"""
    def f():
        pen = Pen(); reg(name, -900, .062); land(pen, -10, H + 20, g0, g1, seed=47, n=520); r = random.Random(9); pen.poly([(-40, 60), (500, 20), (1100, 48), (W + 40, 8), (W + 40, 48), (1100, 92), (500, 62), (-40, 104)], fill=(190, 166, 118), outline=None); [oak(pen, x, y, s, seed=i) for i, (x, y, s) in enumerate(((60, 150, 70), (170, 110, 60), (1820, 140, 74), (1700, 96, 60), (90, 1010, 110), (1850, 1000, 110)))]; return finish(pen)
    return f


# ------------------------------------------------------------------ village and town
def p_pueblo(name="pueblo"):
    """square of a Castilian village: arcade, balconies, church tower with a stork's nest, dry hills"""
    def f():
        pen = Pen(); S = Scene((0, 3.6, -15), 0, 2.0, 62, haze=700); flatcam(S, name); hz = S.hz; [ridge(pen, hz - 120 + k * 50, a, c, seed=221 + k, bottom=hz + 20, outline=mix(OUT, HAZE, .6), w=2) for k, (a, c) in enumerate(((90, (206, 190, 156)), (60, (200, 176, 124))))]; land(pen, hz - 2, H + 20, (206, 182, 134), (200, 172, 124), seed=51, n=200, kind="dirt"); r = random.Random(12)
        for k, (x, z, h, c) in enumerate(((-17, -2, 6.4, (226, 206, 170)), (-17, 8, 7.4, (210, 182, 138)), (-17, 18, 6.4, (232, 216, 186)), (17, -2, 7.4, (214, 190, 150)), (17, 8, 6.4, (232, 214, 178)), (17, 18, 7.0, (206, 176, 136)))):
            S.house(x, 0, z, 9.6, 9.6, h, 90, col=c, roof=(178, 104, 70), seed=530 + k); sd = 1 if x < 0 else -1
            for j in range(4): zc = z - 4.4 + j * 2.9; xx = x + sd * 6.3; S.box(V(xx, 0, zc), V(1, 0, 0), V(0, 0, 1), .16, 2.7, .16, (140, 102, 66))     # wooden arcade
            a, b = z - 4.8, z + 4.8; xx = x + sd * 6.5; S.poly([(x + sd * 4.8, 3.6, a), (x + sd * 4.8, 3.6, b), (xx, 2.75, b), (xx, 2.75, a)], (178, 104, 70), 1, bias=-.5); S.poly([(xx, 2.75, a), (xx, 2.75, b), (xx, 2.5, b), (xx, 2.5, a)], (120, 84, 56), 1, bias=-.6)
        S.house(3, 0, 34, 12, 16, 8, 90, col=(214, 194, 154), roof=(170, 98, 66), seed=541, win=False); S.box(V(-7, 0, 31), V(1, 0, 0), V(0, 0, 1), 2.6, 17, 2.6, (206, 186, 146)); S.house(-7, 17, 31, 5.8, 5.8, .4, 0, col=STONE, win=False, seed=3)
        [S.poly([(-8.3 + i * 1.9, 12.2, 28.3), (-7.3 + i * 1.9, 12.2, 28.3), (-7.3 + i * 1.9, 14.4, 28.3), (-7.8 + i * 1.9, 15.1, 28.3), (-8.3 + i * 1.9, 14.4, 28.3)], (90, 70, 56), 1.4, lit=1, bias=-3) for i in range(2)]; S.poly([(1.6, 0, 25.9), (4.4, 0, 25.9), (4.4, 3.2, 25.9), (3, 4.4, 25.9), (1.6, 3.2, 25.9)], (84, 58, 44), 1.4, bias=-3, lit=1)
        S.tower(8.5, 0, 14, 1.3, .9, col=STONE2, seed=9, cren=False, taper=1.0); S.paint(pen); q = S.P((-7, 19.6, 31)); pen.poly([(q[0] - 34, q[1]), (q[0] + 34, q[1]), (q[0] + 24, q[1] + 18), (q[0] - 24, q[1] + 18)], fill=(130, 100, 66), outline=OUT, w=3); pen.line([(q[0], q[1]), (q[0], q[1] - 24)], (190, 70, 50), 3); pen.ellipse(q[0] + 6, q[1] - 34, 17, 10, fill=WHITE, outline=OUT, w=2.5); pen.line([(q[0] + 18, q[1] - 42), (q[0] + 34, q[1] - 38)], (206, 90, 50), 3); return finish(pen)
    return f


def p_malinas(name="malinas"):
    """Grote Markt of a Brabant town: stepped gables, the great tower"""
    def f():
        pen = Pen(); S = Scene((0, 3.6, -15), 0, 2.4, 62, haze=600); flatcam(S, name); hz = S.hz; ridge(pen, hz - 14, 30, (164, 178, 168), seed=231, bottom=hz + 20); land(pen, hz - 2, H + 20, (190, 182, 166), (180, 170, 150), seed=52, n=20, kind="dirt"); r = random.Random(13)
        for i in range(16):
            for j in range(22): x0, z0 = -12 + i * 1.5, -11 + j * 1.6; S.poly([(x0, 0, z0), (x0 + 1.5, 0, z0), (x0 + 1.5, 0, z0 + 1.6), (x0, 0, z0 + 1.6)], sh((186, 178, 162), r.uniform(.93, 1.05)), .5, bias=20)
        def gable(x, z, w, h, c, face):      # a tall house whose stepped gable looks at the square
            n = 5; K = (lambda a, y: (x, y, z + a)) if face else (lambda a, y: (x + a, y, z)); P = [K(-w / 2, 0), K(w / 2, 0), K(w / 2, h)]
            for i in range(n): P += [K(w / 2 - w * i / (2 * n), h + i * 1.0 + 1.0), K(w / 2 - w * (i + 1) / (2 * n), h + i * 1.0 + 1.0)]
            for i in range(n - 1, -1, -1): P += [K(-(w / 2 - w * (i + 1) / (2 * n)), h + i * 1.0 + 1.0), K(-(w / 2 - w * i / (2 * n)), h + i * 1.0 + 1.0)]
            P += [K(-w / 2, h)]; S.poly(P, c, 1.2)
            for fl in range(int((h + 2) / 2.8)):
                for q in (-.28, 0, .28):
                    a = q * w; b = .3 + fl * 2.8; S.poly([K(a - .42, b + .5), K(a + .42, b + .5), K(a + .42, b + 2.2), K(a - .42, b + 2.2)], (70, 66, 70) if fl else (96, 66, 48), 1.2, bias=-.4, lit=1); S.poly([K(a - .04, b + .5), K(a + .04, b + .5), K(a + .04, b + 2.2), K(a - .04, b + 2.2)], (226, 216, 196), 0, bias=-.5, lit=1)
        C = [(184, 104, 80), (214, 186, 146), (160, 88, 70), (226, 206, 170), (190, 116, 88)]
        for k in range(5): gable(-12.5, -6 + k * 6.4, 6.2, 8 + (k * 7 % 4), C[k % 5], True); gable(12.5, -6 + k * 6.4, 6.2, 8.5 + (k * 5 % 4), C[(k + 2) % 5], True)
        for k in range(4): gable(-9.2 + k * 6.1, 28, 5.9, 9 + (k * 3 % 4), C[(k + 1) % 5], False)
        S.box(V(2, 0, 46), V(1, 0, 0), V(0, 0, 1), 5.2, 44, 5, (196, 180, 150)); [S.box(V(2 + s * 4.8, 0, 40.6), V(1, 0, 0), V(0, 0, 1), .7, 48, .7, (206, 190, 160)) for s in (1, -1)]; [S.poly([(2 + a - .9, b, 40.8), (2 + a + .9, b, 40.8), (2 + a + .9, b + 7, 40.8), (2 + a, b + 9, 40.8), (2 + a - .9, b + 7, 40.8)], (86, 78, 76), 1.4, lit=1, bias=-4) for a in (-1.9, 1.9) for b in (18, 31)]
        S.paint(pen); return finish(pen)
    return f


def p_base(name="base"):
    """an army base in Córdoba today: hangars, asphalt, flagpole, sierra"""
    def f():
        pen = Pen(); S = Scene((0, 3.4, -15), 0, 1, 60, haze=700); flatcam(S, name); hz = S.hz; [ridge(pen, hz - 60 + k * 26, a, c, seed=241 + k, bottom=hz + 20, outline=mix(OUT, HAZE, .6), w=2) for k, (a, c) in enumerate(((90, (160, 172, 160)), (56, (134, 146, 104))))]; land(pen, hz - 2, H + 20, (176, 172, 162), (164, 160, 150), seed=53, n=16, kind="dirt")
        for x in (-30, -11, 14, 33): S.house(x, 0, 40, 16, 16, 6, 0, col=(206, 200, 180), roof=(112, 128, 112), seed=int(x) + 99, win=False); S.poly([(x - 5, 0, 31.9), (x + 5, 0, 31.9), (x + 5, 4.8, 31.9), (x - 5, 4.8, 31.9)], (96, 106, 96), 1.6, lit=1, bias=-4); [S.poly([(x - 5, y, 31.8), (x + 5, y, 31.8), (x + 5, y + .08, 31.8), (x - 5, y + .08, 31.8)], (70, 78, 72), 0, lit=1, bias=-5) for y in (1.2, 2.4, 3.6)]
        S.poly([(-9, .02, -12), (-8.7, .02, -12), (-8.7, .02, 30), (-9, .02, 30)], (236, 230, 210), 0, lit=1); S.poly([(9, .02, -12), (9.3, .02, -12), (9.3, .02, 30), (9, .02, 30)], (236, 230, 210), 0, lit=1); S.paint(pen); a, b = S.P((4.5, 0, 22)), S.P((4.5, 11, 22)); pen.line([a, b], OUT, 8); pen.line([a, b], (214, 214, 208), 4); return finish(pen)
    return f


def p_campamento(name="campamento13"):
    """winter quarters in the field: lanes of huts of branches and straw, a few tents, smoke"""
    def f():
        pen = Pen(); S = Scene((0, 3.4, -14), 0, 1, 60, haze=500); flatcam(S, name); hz = S.hz; ridge(pen, hz - 40, 60, (160, 174, 160), seed=251, bottom=hz + 20); land(pen, hz - 2, H + 20, (164, 154, 106), (176, 152, 104), seed=54, n=260); r = random.Random(15); [poplar(pen, 30 + i * 80, hz + 10, r.uniform(40, 64)) for i in range(25)]
        for sd in (-1, 1):
            for k in range(7):
                x, z = sd * (8.5 + (k % 2) * .6), -5 + k * 6.2; c = V(x, 0, z); d = V(1, 0, 0); w, h, l = 2.5, 2.9, 2.4; A = lambda a, y, b: (x + a, y, z + b)
                S.poly([A(-w, 0, -l), A(0, h, -l), A(0, h, l), A(-w, 0, l)], sh(STRAW, r.uniform(.88, 1.05)), 1.1); S.poly([A(w, 0, -l), A(0, h, -l), A(0, h, l), A(w, 0, l)], sh(STRAW, r.uniform(.8, .95)), 1.1); S.poly([A(-w, 0, -l), A(w, 0, -l), A(0, h, -l)], (150, 116, 74), 1.2, bias=-.2); S.poly([A(-.7, 0, -l - .03), A(.7, 0, -l - .03), A(.5, 1.7, -l - .03), A(-.5, 1.7, -l - .03)], (70, 52, 42), 1, lit=1, bias=-.6)
                for i in range(7): u = (i + .5) / 7; a = A(-w + w * u, h * u, -l - .05) if sd > 0 else A(w - w * u, h * u, -l - .05); b = A(-w + w * u, h * u, l) if sd > 0 else A(w - w * u, h * u, l); S.poly([a, (a[0], a[1] + .05, a[2]), (b[0], b[1] + .05, b[2]), b], sh(STRAW, .7), 0, lit=1, bias=-.3)
        S.paint(pen); tents(pen, [(700, hz + 60, 120), (1220, hz + 62, 126), (960, hz + 40, 100)], [((190, 60, 50), (238, 226, 196)), ((238, 226, 196), (190, 160, 90))], flag=((240, 236, 226), "aspa", RED)); return finish(pen)
    return f


# ------------------------------------------------------------------ interiors
def room(name, base, fn):
    """an interior of world12.hall with furniture painted on top through the same camera"""
    def f(): im = base(); pen = Pen(); S = Scene((0, 2.5, -9), 0, 1.5, 60, haze=9000); S.foot = 0.0; fn(S, pen); S.paint(pen); out = im.convert("RGBA"); out.alpha_composite(pen.result()); return out.convert("RGB")
    return f
def _bed(S, x, z, w=1.0, l=2.1, sheet=(240, 236, 226), blanket=(150, 90, 80), head=1):
    c = (124, 86, 56); S.box(V(x, 0, z), V(1, 0, 0), V(0, 0, 1), w, .55, l, c); S.box(V(x, .55, z), V(1, 0, 0), V(0, 0, 1), w * .96, .16, l * .97, sheet); S.box(V(x, .57, z - head * l * .28), V(1, 0, 0), V(0, 0, 1), w * .98, .17, l * .66, blanket); S.box(V(x, .70, z + head * l * .76), V(1, 0, 0), V(0, 0, 1), w * .7, .16, l * .16, WHITE); S.box(V(x, 0, z + head * l), V(1, 0, 0), V(0, 0, 1), w, 1.25, .08, sh(c, .9))
def _barrel(S, pen, x, y, z, r=.55, h=1.2): S.tower(x, y, z, r, h, col=(150, 104, 64), cren=False, taper=1.0, n=12, seed=3)
def _table(S, x, z, w=1.5, d=.7, h=.95, col=(140, 98, 62)): S.box(V(x, h - .12, z), V(1, 0, 0), V(0, 0, 1), w, .12, d, col); [S.box(V(x + a * w * .86, 0, z + b * d * .7), V(1, 0, 0), V(0, 0, 1), .08, h - .12, .08, sh(col, .85)) for a in (1, -1) for b in (1, -1)]
def f_taberna(S, pen):
    for i, (x, y, z) in enumerate(((-6.6, 0, 8.6), (-5.4, 0, 9.2), (-6.0, 1.2, 8.9), (-4.2, 0, 9.6), (6.4, 0, 9), (5.2, 0, 9.4))): _barrel(S, pen, x, y, z)
    S.box(V(0, 0, 11.4), V(1, 0, 0), V(0, 0, 1), 1.7, 2.3, .7, (150, 136, 120)); S.poly([(-1.2, 0, 10.6), (1.2, 0, 10.6), (1.2, 1.5, 10.6), (-1.2, 1.5, 10.6)], (60, 40, 34), 1, lit=1, bias=-1); S.poly([(-1.8, 2.3, 10.5), (1.8, 2.3, 10.5), (1.0, 5.0, 11), (-1.0, 5.0, 11)], (168, 152, 132), 1, bias=-.5)
    _table(S, -4.6, 3.6); _table(S, 4.6, 4.2); [S.box(V(x, 4.6, z), V(0, 0, 1), V(1, 0, 0), .05, .05, .05, OUT) for x, z in ((0, 0),)]
def f_cuarto(S, pen): _bed(S, -4.3, 5.2, blanket=(120, 80, 66)); _bed(S, -1.5, 6.0, blanket=(90, 96, 80)); _bed(S, 1.5, 6.0, blanket=(134, 90, 60)); _bed(S, 4.3, 5.2, blanket=(84, 84, 104))
def f_hospital(S, pen):
    for k in range(5):
        for s in (-1, 1): z = -1.2 + k * 3.1; x = s * 5.7; c = (124, 86, 56); S.box(V(x, 0, z), V(1, 0, 0), V(0, 0, 1), 1.9, .55, .95, c); S.box(V(x, .55, z), V(1, 0, 0), V(0, 0, 1), 1.85, .16, .92, (242, 238, 228)); S.box(V(x - s * .5, .58, z), V(1, 0, 0), V(0, 0, 1), 1.2, .17, .94, [(150, 90, 80), (90, 110, 120)][k % 2]); S.box(V(x + s * 1.45, .7, z), V(1, 0, 0), V(0, 0, 1), .32, .17, .7, WHITE); S.box(V(x + s * 1.9, 0, z), V(1, 0, 0), V(0, 0, 1), .08, 1.4, .95, sh(c, .9))
def f_despacho(S, pen): _table(S, 0, 4.6, 2.3, .9, 1.0); S.box(V(-.9, 1.0, 4.4), V(1, 0, 0), V(0, 0, 1), .55, .02, .35, (244, 234, 206)); S.box(V(.7, 1.0, 4.7), V(1, 0, 0), V(0, 0, 1), .30, .16, .22, (150, 50, 44)); S.box(V(.72, 1.16, 4.7), V(1, 0, 0), V(0, 0, 1), .28, .14, .20, (60, 80, 96))


_HA = dict(deco="none", dais=False)
IND = {"taberna": room("taberna", hall("taberna", (196, 160, 116), ((150, 112, 76), (138, 102, 68)), w=10, h=5.0, d=21, ceil=(96, 66, 46), seed=61, **_HA), f_taberna),
       "cuarto": room("cuarto", hall("cuarto", (206, 184, 148), ((168, 126, 88), (156, 116, 80)), w=8.4, h=4.4, d=17.5, ceil=(110, 78, 54), seed=62, **_HA), f_cuarto),
       "hospital": room("hospital", hall("hospital", (222, 212, 190), ((196, 184, 162), (176, 162, 140)), w=11, h=7.0, d=25, ceil=(120, 88, 62), seed=63, **_HA), f_hospital),
       "despacho": room("despacho", hall("despacho", (186, 156, 118), ((160, 118, 80), (148, 108, 72)), w=9, h=5.2, d=17, ceil=(104, 72, 50), seed=64, **_HA), f_despacho)}


def p_estudio13():
    im = W12.p_estudio().copy(); reg("estudio13", 470, .98); im.paste(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps", "europa13.png")).convert("RGB").resize((792, 446), Image.LANCZOS), (564, 96)); return im


def table():
    return {"elba": p_elba(), "orilla": p_orilla(), "llano": field("llano", deco="trees"), "llano_it": field("llano_it", deco="italia", g0=(170, 160, 104), g1=(184, 160, 104), seed=43), "llano_fl": field("llano_fl", deco="flandes", far=((24, (168, 182, 176)),), g0=(146, 160, 104), g1=(154, 156, 100), seed=44), "rocroi13": field("rocroi13", deco="rocroi", far=((50, (166, 178, 174)), (30, (146, 160, 138))), g0=(144, 150, 102), g1=(148, 140, 96), seed=45),
            "campo_alto": p_alto_campo(), "pueblo": p_pueblo(), "malinas": p_malinas(), "base": p_base(), "campamento13": p_campamento()}


def register(BG, plate, over_sky):
    import json
    cd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plates")
    def keep(fn, n):
        def f(): r = fn(); json.dump(CAM12[n], open(os.path.join(cd, "cam_" + n + ".json"), "w")); return r
        return f
    for n, f in table().items(): BG[n] = over_sky("day", n + "_A", keep(f, n))
    for n, f in dict(IND, estudio13=p_estudio13).items(): BG[n] = (lambda n, f: (lambda t: plate(n, f)))(n, keep(f, n))
