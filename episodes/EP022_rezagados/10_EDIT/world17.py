# -*- coding: utf-8 -*-
"""v17 places of EP017: the mountains between Armenia and Media (36 BC), a pass, a ravine in section, the plain and the sand hill of Carrhae (53 BC), Heracleum under
Olympus (169 BC), Aquilonia (293), Sentinum (295), the camp of Cremona whole and broken (AD 69), Dura Europos dug in the 1930s, a shield maker's shop, a hall in Alexandria,
the Byzantine frontier, Barcelona besieged in 801, Kiev in the winter of 2014, a police yard, the study"""
import math, os, random
import numpy as np
from PIL import Image
from ink import Pen, SS, W, H, lerp, mix
from civil import OUT
from castilla import texture, ridge
import world12 as W12, world13 as W13, world14 as W14, world15 as W15
from world12 import Scene, sh, sea, land, finish, reg, flatcam, hall, bush, cypress, CAM12, HAZE, STONE, STONE2
from world13 import poplar, oak, reeds, room, tents
from world14 import X_, Z_, cam_of
from world16 import paving, bare
from rig3 import V
from fig3 import GOLD, WHITE, RED
W14.CAMS.update({"heraclea": ((0, 2.8, -20), 0, 6.0, 60), "aquilonia": ((0, 2.8, -20), 0, 5.0, 60), "aquilonia_ab": ((0, 2.8, -20), 0, 5.0, 60), "cremona": ((0, 3.0, -21), 0, 3.0, 60), "cremona_r": ((0, 3.0, -21), 0, 3.0, 60), "barna801": ((0, 3.0, -26), 0, 6.0, 60),
                 "kiev14": ((0, 3.0, -16), 0, 6.0, 62), "patio17": ((0, 3.0, -16), 0, 3.0, 62)})
ARM0, ARM1 = (178, 166, 122), (166, 144, 102); DES0, DES1 = (226, 200, 148), (212, 180, 122)


def crag(pen, top, base, col, seed, w=3.5, cols=16):
    """a rock face between a top line and a bottom line (same number of points), cut in facets"""
    r = random.Random(seed); n = len(top); P = lambda L, u: (lambda q: (lerp(L[min(n - 2, int(q))][0], L[min(n - 2, int(q)) + 1][0], q - min(n - 2, int(q))), lerp(L[min(n - 2, int(q))][1], L[min(n - 2, int(q)) + 1][1], q - min(n - 2, int(q)))))(u * (n - 1))
    pen.poly(list(top) + list(base)[::-1], fill=col, outline=OUT, w=w); us = sorted([0, 1] + [clamp_((i + r.uniform(-.35, .35)) / cols) for i in range(1, cols)])
    for a, b in zip(us, us[1:]):
        t0, t1, b0, b1 = P(top, a), P(top, b), P(base, a), P(base, b); k = r.uniform(.80, 1.12); m = r.uniform(.35, .7); q0, q1 = (lerp(t0[0], b0[0], m) + r.uniform(-9, 9), lerp(t0[1], b0[1], m)), (lerp(t1[0], b1[0], m) + r.uniform(-9, 9), lerp(t1[1], b1[1], m) + r.uniform(-16, 16)); pen.poly([t0, t1, q1, q0], fill=sh(col, k * 1.06), outline=None, w=0); pen.poly([q0, q1, b1, b0], fill=sh(col, k * .90), outline=None, w=0); pen.line([t0, q0, b0], sh(col, .62), 1.8)
        for _ in range(2): v = r.random(); c = (lerp(lerp(t0[0], t1[0], .5), lerp(b0[0], b1[0], .5), v), lerp(lerp(t0[1], t1[1], .5), lerp(b0[1], b1[1], .5), v)); pen.line([c, (c[0] + r.uniform(12, 40), c[1] + r.uniform(-6, 8))], sh(col, .66), 1.8)
    pen.line(list(top), OUT, w)
def clamp_(v): return max(0.0, min(1.0, v))
def stones(pen, y0, y1, n, seed, col=(160, 146, 122), x0=-20, x1=W + 20, big=1.0):
    r = random.Random(seed)
    for v in sorted(r.random() ** 1.5 for _ in range(n)): x, y = r.uniform(x0, x1), y0 + (y1 - y0) * v; s = (4 + 20 * v) * big * r.uniform(.5, 1.2); c = sh(col, r.uniform(.84, 1.12)); pen.poly([(x - s, y), (x - s * .7, y - s * .6), (x - s * .1, y - s * .85), (x + s * .6, y - s * .55), (x + s, y)], fill=c, outline=OUT, w=1.2 + 1.4 * v); pen.poly([(x - s * .7, y - s * .6), (x - s * .1, y - s * .85), (x + s * .6, y - s * .55), (x, y - s * .4)], fill=sh(c, 1.12), outline=None, w=0)
def tuft(pen, x, y, s, c=(170, 160, 96)): [pen.line([(x, y), (x + k * s * .32, y - s * (1 - .12 * abs(k)))], sh(c, .8 + .06 * k), 2.2) for k in (-2, -1, 0, 1, 2)]
def peaks(pen, hz, seed, h=250, col=(150, 150, 152), snow=(236, 238, 238), n=9):
    """high range with snow caps"""
    r = random.Random(seed); xs = [-160 + i * (W + 320) / n for i in range(n + 1)]
    for x in xs:
        a = h * r.uniform(.6, 1.1); w_ = a * r.uniform(1.0, 1.35); L = [(x - w_, hz + 20), (x - w_ * .52, hz - a * .46), (x - w_ * .22, hz - a * .70), (x, hz - a), (x + w_ * .26, hz - a * .66), (x + w_ * .55, hz - a * .42), (x + w_, hz + 20)]; c = mix(col, HAZE, .30); pen.poly(L, fill=c, outline=mix(OUT, HAZE, .5), w=2.5); pen.poly([L[3], L[4], L[5], L[6], (x + w_ * .1, hz + 20), (x + w_ * .06, hz - a * .5)], fill=sh(c, .88), outline=None, w=0)
        pen.poly([L[2], L[3], L[4], (x + w_ * .14, hz - a * .60), (x + w_ * .04, hz - a * .72), (x - w_ * .08, hz - a * .58)], fill=snow, outline=None, w=0)


def p_sierra36():
    """high valley between Armenia and Media: snow on the peaks, dry grass and stones"""
    pen = Pen(); hz = 450; reg("sierra36", hz, .82); peaks(pen, hz - 20, 3, 280); [ridge(pen, hz - 26 + k * 16, a, c, seed=711 + k, bottom=hz + 40, outline=mix(OUT, HAZE, .5 - .15 * k), w=2.4) for k, (a, c) in enumerate(((90, (170, 160, 136)), (56, (166, 150, 112))))]; land(pen, hz, H + 20, ARM0, ARM1, seed=712, n=300); pen.poly([(820, hz + 6), (900, hz + 6), (980, 640), (1240, H + 20), (520, H + 20), (840, 640)], fill=(194, 172, 128), outline=None, w=0); stones(pen, hz + 14, H - 10, 90, 713); return finish(pen)
def p_paso36():
    """a narrow pass: the retreat is squeezed between two walls of rock"""
    pen = Pen(); hz = 440; reg("paso36", hz, .82); peaks(pen, hz, 8, 230, n=6); ridge(pen, hz - 6, 60, (170, 156, 126), seed=721, bottom=hz + 40); land(pen, hz + 6, H + 20, (190, 170, 128), (170, 146, 104), seed=722, n=220, kind="dirt")
    crag(pen, [(-40, 60), (180, 96), (330, 190), (470, 300), (600, 380), (720, 430)], [(-40, 830), (180, 720), (330, 640), (470, 566), (600, 512), (720, 470)], (176, 146, 112), 1, cols=20); crag(pen, [(1200, 430), (1330, 372), (1450, 290), (1590, 180), (1740, 90), (1960, 40)], [(1200, 470), (1330, 516), (1450, 570), (1590, 640), (1740, 724), (1960, 840)], (166, 136, 106), 2, cols=20)
    stones(pen, hz + 40, H - 10, 90, 723, (170, 146, 116)); [tuft(pen, x, y, s) for x, y, s in ((300, 700, 40), (430, 640, 30), (1560, 690, 40), (1480, 620, 28), (120, 880, 60), (1840, 900, 60))]; return finish(pen)
def p_barranco17():
    """a ravine cut across the picture: rim at y = 600, bottom at y = 985; the gap runs from x = 470 to 1450"""
    pen = Pen(); hz = 380; reg("barranco17", hz, .84); peaks(pen, hz - 6, 5, 210, n=7); ridge(pen, hz - 4, 50, (176, 164, 128), seed=731, bottom=hz + 30); land(pen, hz + 10, 720, ARM0, (176, 156, 112), seed=732, n=150); pen.poly([(470, 560), (1450, 560), (1450, H + 20), (470, H + 20)], fill=(132, 106, 84), outline=OUT, w=4)
    crag(pen, [(430, 556), (700, 548), (960, 556), (1220, 546), (1490, 556)], [(430, 900), (700, 890), (960, 896), (1220, 888), (1490, 900)], (150, 122, 96), 3, cols=22); land(pen, 890, H + 20, (150, 126, 94), (140, 114, 84), seed=733, n=60, kind="dirt", x0=430, x1=1490)
    crag(pen, [(-40, 610), (160, 604), (330, 612), (470, 606), (500, 640)], [(-40, H + 20), (160, H + 20), (330, H + 20), (440, H + 20), (560, H + 20)], (178, 148, 114), 4, cols=10); crag(pen, [(1420, 640), (1450, 606), (1600, 612), (1770, 604), (1960, 610)], [(1360, H + 20), (1480, H + 20), (1600, H + 20), (1770, H + 20), (1960, H + 20)], (170, 140, 108), 5, cols=10)
    pen.poly([(-40, 560), (440, 560), (474, 606), (-40, 612)], fill=(186, 168, 120), outline=OUT, w=3); pen.poly([(1480, 560), (W + 40, 560), (W + 40, 612), (1446, 606)], fill=(186, 168, 120), outline=OUT, w=3); stones(pen, 940, H, 26, 734, (150, 128, 102), 540, 1380); return finish(pen)


def p_carras():
    """the flat land of Carrhae: no tree, no hill, only heat"""
    pen = Pen(); hz = 460; reg("carras", hz, .80); ridge(pen, hz - 8, 22, (214, 196, 160), seed=741, bottom=hz + 20, outline=mix(OUT, HAZE, .7), w=1.6); land(pen, hz, H + 20, DES0, DES1, seed=742, n=240, kind="dirt"); r = random.Random(4)
    for i in range(26): v = r.random() ** 1.3; x, y = r.uniform(-100, W), hz + 24 + (H - hz) * v; s = 90 + 380 * v; pen.line([(x + q * s, y + math.sin(q * 5 + i) * (2 + 8 * v)) for q in [j / 12 for j in range(13)]], sh(mix(DES0, DES1, v), .90), 2 + 3 * v)
    [tuft(pen, r.uniform(0, W), y, 12 + (y - hz) * .07, (176, 160, 100)) for y in sorted(r.uniform(hz + 40, H) for _ in range(34))]; return finish(pen)
def p_colina17():
    """the hillock of sand where Publius' men made their last stand"""
    pen = Pen(); hz = 500; reg("colina17", hz, .80); land(pen, hz, H + 20, DES0, DES1, seed=751, n=160, kind="dirt"); f = lambda x: 780 - 300 * math.exp(-((x - 960) / 520) ** 2) - 10 * math.sin(x * .012); T_ = [(x, f(x)) for x in range(-40, W + 60, 40)]; pen.poly(T_ + [(W + 40, H + 20), (-40, H + 20)], fill=(222, 194, 138), outline=OUT, w=4); r = random.Random(5)
    for i in range(40): x = r.uniform(0, W); y0 = f(x) + r.uniform(14, 300); s = r.uniform(80, 260); pen.line([(x + q * s, y0 + (f(x + q * s) - f(x)) * .9 + 5 * math.sin(q * 6 + i)) for q in [j / 10 for j in range(11)]], (200, 170, 116), 3)
    pen.poly([(960, f(960))] + [(x, f(x)) for x in range(960, W + 60, 40)] + [(W + 40, H + 20), (1240, H + 20)], fill=(150, 104, 60, 40), outline=None, w=0); return finish(pen)
def p_estepa17():
    """the eastern frontier of the Greek empire"""
    pen = Pen(); hz = 450; reg("estepa17", hz, .80); [ridge(pen, hz - 30 + k * 14, a, c, seed=761 + k, bottom=hz + 30, outline=mix(OUT, HAZE, .6), w=2) for k, (a, c) in enumerate(((100, (186, 176, 170)), (60, (186, 170, 136)), (30, (180, 166, 112))))]; land(pen, hz, H + 20, (196, 180, 118), (178, 154, 96), seed=762, n=320); pen.poly([(1380, hz + 8), (1620, hz + 8), (1620, hz - 38), (1380, hz - 38)], fill=(206, 184, 144), outline=OUT, w=2.5); [pen.poly([(x, hz + 8), (x + 40, hz + 8), (x + 40, hz - 70), (x, hz - 70)], fill=(214, 192, 152), outline=OUT, w=2.5) for x in (1360, 1480, 1604)]; return finish(pen)
def p_sentino():
    """a valley of the Apennines, green, with white rock above"""
    pen = Pen(); hz = 450; reg("sentino", hz, .80); peaks(pen, hz - 14, 12, 200, (150, 160, 150), (216, 214, 204), 8); [ridge(pen, hz - 26 + k * 14, a, c, seed=771 + k, bottom=hz + 30, outline=mix(OUT, HAZE, .5), w=2) for k, (a, c) in enumerate(((90, (132, 152, 120)), (54, (128, 146, 96))))]; r = random.Random(6); [oak(pen, x, hz + 12, r.uniform(22, 38), (104, 126, 76)) for x in range(10, W, 90)]; land(pen, hz + 4, H + 20, (152, 164, 98), (146, 146, 84), seed=772, n=340); return finish(pen)


def rocky(S, x, y, z, w, h, d, seed, col=(176, 160, 134)):
    """stepped rock under a town"""
    r = random.Random(seed); n = int(w / 3)
    for i in range(n): a = x - w / 2 + i * w / n; hh = h * r.uniform(.82, 1.1); S.poly([(a, y - 1, z + r.uniform(-.8, .8)), (a + w / n * 1.05, y - 1, z + r.uniform(-.8, .8)), (a + w / n * .98, y + hh, z + 2 + r.uniform(0, 1)), (a + w / n * .06, y + hh, z + 2)], sh(col, r.uniform(.86, 1.10)), 1.0)
def p_heraclea():
    """Heracleum: a small town on its rock over the river mouth, low wall in front, Olympus behind, the Aegean at the right"""
    pen = Pen(); S = cam_of("heraclea"); S.foot = 0; S.haze = 600; flatcam(S, "heraclea"); hz = S.hz; peaks(pen, hz - 10, 21, 330, (158, 160, 166), n=5); ridge(pen, hz - 12, 50, (150, 160, 116), seed=781, bottom=hz + 30); sea(pen, hz + 2, hz + 60, seed=782, n=60, x0=1300, x1=W + 40); land(pen, hz + 14, H + 20, (190, 176, 120), (180, 158, 106), seed=783, n=260)
    rocky(S, 0, 4.4, 14, 54, 4.6, 3, 5); rocky(S, 0, 7.6, 19, 66, 2.6, 3, 6); S.box(V(0, 4, 40), X_, Z_, 34, 6.4, 18, (172, 168, 120)); [S.house(x, 8.8 + (i % 2) * .7, 22 + (i % 3) * 5, 7, 6, 4.2, (-8, 6, 0)[i % 3], col=((230, 214, 180), (218, 190, 150), (236, 226, 200))[i % 3], roof=(192, 106, 72), seed=900 + i) for i, x in enumerate((-22, -14, -6, 3, 11, 19, 26))]; S.wall((-46, 0, 6), (46, 0, 6), 4.6, col=(210, 190, 152), seed=7, step=5.5, joints=12)
    [S.tower(x, 0, 5.4, 2.6, 7.4, col=(200, 178, 140), seed=int(x) + 60) for x in (-26, 26)]; S.paint(pen); [cypress(pen, x, y, s) for x, y, s in ((90, hz + 66, 90), (170, hz + 60, 70))]; return finish(pen)
def p_aquilonia(op):
    def f():
        """a Samnite hill town: wall of great irregular blocks, one gate"""
        nm = "aquilonia_ab" if op else "aquilonia"; pen = Pen(); S = cam_of(nm); S.foot = 0; S.haze = 560; flatcam(S, nm); hz = S.hz; [ridge(pen, hz - 30 + k * 14, a, c, seed=791 + k, bottom=hz + 30, outline=mix(OUT, HAZE, .55), w=2) for k, (a, c) in enumerate(((190, (160, 172, 164)), (110, (146, 160, 122)), (50, (140, 152, 98))))]; land(pen, hz - 2, H + 20, (168, 166, 106), (170, 148, 98), seed=792, n=300); C = (190, 176, 146)
        for s in (-1, 1): S.wall((s * 2.6, 0, 8), (s * 48, 0, 8), 6.0, col=C, seed=11 + s, step=5, joints=26, cren=False)
        S.box(V(0, 4.0, 8), X_, Z_, 2.8, 2.0, .9, sh(C, .96)); [S.box(V(s * 5.2, 0, 7.4), X_, Z_, 2.4, 8.6, 2.4, sh(C, .98)) for s in (-1, 1)]; [S.box(V(s * 5.2 + a * 1.6, 8.6, 5.4), X_, Z_, .5, .9, .4, C) for s in (-1, 1) for a in (-1, 0, 1)]
        S.poly([(-2.4, 0, 7.2), (2.4, 0, 7.2), (2.4, 4.1, 7.2), (-2.4, 4.1, 7.2)], (70, 52, 44), 1, lit=1, bias=-.5)
        if op: [S.poly([(s * 2.4, 0, 7.1), (s * 1.7, 0, 9.6), (s * 1.7, 4.0, 9.6), (s * 2.4, 4.0, 7.1)], (140, 98, 62), 1, bias=-1) for s in (-1, 1)]; S.poly([(-1.8, 0, 7.15), (1.8, 0, 7.15), (1.8, 3.2, 7.15), (-1.8, 3.2, 7.15)], (214, 188, 140), .5, lit=1, bias=-.7)
        else:
            for i in range(8): x = -2.4 + i * .6; S.poly([(x, 0, 7.0), (x + .58, 0, 7.0), (x + .58, 4.0, 7.0), (x, 4.0, 7.0)], sh((146, 102, 64), .92 + .05 * (i % 3)), .8, lit=1, bias=-1)
            [S.poly([(-2.4, y, 6.95), (2.4, y, 6.95), (2.4, y + .24, 6.95), (-2.4, y + .24, 6.95)], (96, 92, 94), .7, lit=1, bias=-2) for y in (.7, 2.9)]
        S.poly([(-2.2, .02, -20), (2.2, .02, -20), (2.2, .02, 8), (-2.2, .02, 8)], (194, 166, 118), .3, bias=20, lit=1, flat=True); [S.house(x, 3.4, 20 + (i % 3) * 6, 7, 6, 4, 0, col=((214, 186, 144), (200, 166, 124))[i % 2], roof=(176, 104, 70), seed=930 + i) for i, x in enumerate((-30, -20, -11, 0, 10, 20, 31))]; S.paint(pen); return finish(pen)
    return f
def p_cremona(brk):
    def f():
        """the Vitellian camp by Cremona: bank, palisade, wooden towers and gate in the flat country of the Po"""
        nm = "cremona_r" if brk else "cremona"; pen = Pen(); S = cam_of(nm); S.foot = 0; S.haze = 560; flatcam(S, nm); hz = S.hz; ridge(pen, hz - 6, 22, (150, 164, 150), seed=801, bottom=hz + 20); r = random.Random(7); [poplar(pen, x, hz + 6, r.uniform(44, 80), (104, 128, 86)) for x in range(20, W, 74)]; land(pen, hz - 2, H + 20, (150, 154, 98), (146, 126, 86), seed=802, n=260)
        Hh = 3.6; z = 4.6
        for s in (-1, 1): W14.bank(S, (s * 3.4, z), (s * 48, z), (0, -1), h=Hh, seed=21 + s, n=14)
        for s in (-1, 1):
            a, b = (3.4, 48) if s > 0 else (-48, -3.4)
            for i in range(int((b - a) / .55)):
                x = a + i * .55
                if brk and 6.0 < x < 13.5: continue
                S.box(V(x, Hh, z - .9), X_, Z_, .25, 1.35 + .12 * ((i * 7) % 3), .09, sh((158, 114, 70), .88 + .06 * (i % 4)), line=.8)
        [W14.wtower(S, x, z + .5, y=Hh, seed=int(x) + 40, h=4.0) for x in (-25, -5.4, 5.4, 25)]
        if brk: S.rubble(9.5, 0, 1.2, 6, 3.4, 30, seed=3, col=(150, 118, 84), s0=.25, s1=.8); [S.poly([(6.4 + i * .8, .1, -.4 + (i * 3 % 4) * .7), (7.6 + i * .8, .9, .2 + (i % 3)), (7.7 + i * .8, 1.05, .2 + (i % 3)), (6.5 + i * .8, .25, -.4 + (i * 3 % 4) * .7)], (150, 106, 66), 1, bias=-3) for i in range(8)]
        S.poly([(-3.4, 0, z - .8), (3.4, 0, z - .8), (3.4, 3.4, z - .8), (-3.4, 3.4, z - .8)], (60, 44, 38), .8, lit=1)
        if not brk: [S.poly([(-3.3 + i * .66, 0, z - 1), (-2.68 + i * .66, 0, z - 1), (-2.68 + i * .66, 3.3, z - 1), (-3.3 + i * .66, 3.3, z - 1)], sh((146, 102, 62), .9 + .05 * (i % 3)), .8, lit=1, bias=-1) for i in range(10)]; [S.poly([(-3.3, y, z - 1.1), (3.3, y, z - 1.1), (3.3, y + .22, z - 1.1), (-3.3, y + .22, z - 1.1)], (90, 84, 86), .6, lit=1, bias=-2) for y in (.7, 2.5)]
        else: [S.poly([(-3.3 + i * .66, 0, z - 1), (-2.68 + i * .66, 0, z - 1), (-2.72 + i * .66 + .2 * (i % 2), (3.3, .9, 1.6, 0, 0, .3, 2.4, 3.3, 3.3, 3.3)[i], z - 1), (-3.3 + i * .66, (3.3, 1.4, .9, 0, 0, .2, 1.8, 3.3, 3.3, 3.3)[i], z - 1)], sh((146, 102, 62), .9 + .05 * (i % 3)), .8, lit=1, bias=-1) for i in range(10) if i not in (3, 4)]
        S.box(V(0, 3.4, z - .6), X_, Z_, 3.8, .5, .5, (134, 92, 58)); S.paint(pen); return finish(pen)
    return f
def p_barna801():
    """Barcelona under siege: the old Roman wall with its towers, the sea, the hills, the Frankish tents"""
    pen = Pen(); S = cam_of("barna801"); S.foot = 0; S.haze = 620; flatcam(S, "barna801"); hz = S.hz; [ridge(pen, hz - 30 + k * 14, a, c, seed=811 + k, bottom=hz + 30, outline=mix(OUT, HAZE, .55), w=2) for k, (a, c) in enumerate(((150, (150, 168, 158)), (80, (140, 156, 118))))]; sea(pen, hz, hz + 40, seed=812, n=60, x0=1480, x1=W + 40); land(pen, hz + 10, H + 20, (186, 172, 116), (176, 150, 100), seed=813, n=260); C = (214, 188, 142)
    S.wall((-60, 0, 6), (60, 0, 6), 8.6, col=C, seed=31, step=6, joints=20)
    for i, x in enumerate((-42, -30, -18, -6.4, 6.4, 18, 30, 42)): (S.tower(x, 0, 5, 3.0, 12.4, col=sh(C, .95), seed=int(x) + 90) if abs(x) < 8 else S.box(V(x, 0, 4.6), X_, Z_, 2.6, 12, 2.4, sh(C, .96))); [S.box(V(x + a * 1.9, 12, 2.6), X_, Z_, .55, 1.1, .4, C) for a in (-1, 0, 1)] if abs(x) >= 8 else None; [S.poly([(x + a - .4, 8.2, 2.1), (x + a + .4, 8.2, 2.1), (x + a + .4, 9.7, 2.1), (x + a, 10.2, 2.1), (x + a - .4, 9.7, 2.1)], (70, 54, 50), .8, lit=1, bias=-2) for a in (-1, 1)] if abs(x) >= 8 else None
    S.poly([(-2.2, 0, 5.1), (2.2, 0, 5.1), (2.2, 3.4, 5.1), (1.4, 4.8, 5.1), (0, 5.4, 5.1), (-1.4, 4.8, 5.1), (-2.2, 3.4, 5.1)], (96, 66, 48), 1.2, lit=1, bias=-1); S.box(V(-13, 8, 24), X_, Z_, 1.6, 13, 1.6, (226, 206, 166)); S.box(V(-13, 21, 24), X_, Z_, 1.1, 2.6, 1.1, (226, 206, 166)); [S.house(x, 6, 20, 8, 7, 5, 0, col=(230, 210, 170), roof=(184, 98, 66), seed=950 + int(x)) for x in (-34, -23, 0, 12, 24, 36)]; S.paint(pen); return finish(pen)


# ------------------------------------------------------------------ today and yesterday
def facade(S, x0, x1, z, h, c, face=None, fl=4, n=7, lit_=(0,)):
    """a street front with rows of windows; face = +-x wall when given"""
    K = (lambda a, y: (face, y, lerp(x0, x1, a))) if face is not None else (lambda a, y: (lerp(x0, x1, a), y, z)); S.poly([K(0, 0), K(1, 0), K(1, h), K(0, h)], c, 1.2); r = random.Random(int(h * 10 + x0))
    for f in range(fl):
        y = 1.0 + f * (h - 1) / fl; hh = (h - 1) / fl * .60
        for i in range(n): a = (i + .5) / n; w_ = .26 / n; L_ = r.random() < .18; S.poly([K(a - w_, y), K(a + w_, y), K(a + w_, y + hh), K(a - w_, y + hh)], (250, 214, 130) if L_ else (84, 92, 108), .8, lit=1, bias=-.4); S.poly([K(a - w_ * 1.4, y + hh), K(a + w_ * 1.4, y + hh), K(a + w_ * 1.4, y + hh + .16), K(a - w_ * 1.4, y + hh + .16)], sh(c, 1.12), .4, lit=1, bias=-.5)
    S.poly([K(-.01, h), K(1.01, h), K(1.01, h + .5), K(-.01, h + .5)], (236, 238, 240), .8, lit=1, bias=-.6)
def p_kiev14():
    """a snowy avenue in central Kiev, February 2014: grand fronts, a barricade of tyres and sacks, lamps"""
    pen = Pen(); S = cam_of("kiev14"); S.foot = 0; S.haze = 420; flatcam(S, "kiev14"); hz = S.hz; land(pen, hz - 2, H + 20, (206, 212, 220), (222, 226, 230), seed=821, n=40, kind="dirt")
    for k in range(3): facade(S, -6 + k * 17, 10 + k * 17, 0, 13 + k % 2 * 2, ((222, 200, 150), (206, 178, 150), (196, 196, 180))[k], face=-14); facade(S, -6 + k * 17, 10 + k * 17, 0, 14 - k % 2 * 2, ((206, 184, 150), (222, 206, 170), (190, 170, 150))[k], face=14)
    facade(S, -12, 12, 50, 15, (226, 212, 176), fl=4, n=9); [S.tower(-6 + i * 3, 0, 49, .5, 11, col=(240, 232, 208), cren=False, n=10, seed=i) for i in range(5)]; S.poly([(-7.4, 11, 48.3), (7.4, 11, 48.3), (0, 14.6, 48.3)], (232, 220, 186), 1.2, lit=1, bias=-2); r = random.Random(9)
    for i in range(80): x = r.uniform(-9.5, 9.5); y = r.uniform(0, 1.5) * (1 - abs(x) / 14); z = 20 + r.uniform(-1, 1); R_ = .5; S.poly([(x + R_ * math.cos(a), y + .3 + .34 * math.sin(a), z) for a in np.linspace(0, 6.28, 9)[:-1]], (56, 54, 60) if i % 3 else (196, 196, 190), .8, lit=1, bias=-y)
    for s in (-1, 1): [(S.box(V(s * 9, 0, z), X_, Z_, .08, 5.4, .08, (70, 74, 82)), S.poly([(s * 9 - .3, 5.4, z), (s * 9 + .3, 5.4, z), (s * 9 + .2, 6.0, z), (s * 9 - .2, 6.0, z)], (255, 230, 160), .8, lit=1.1)) for z in (0, 12, 26)]
    S.paint(pen); [pen.ellipse(r.uniform(0, W), y, 40 + (y - hz) * .4, 6 + (y - hz) * .03, fill=(180, 186, 196, 120), outline=None, w=0) for y in [r.uniform(hz + 40, H) for _ in range(40)]]; return finish(pen)
def p_patio17():
    """training yard of a police unit"""
    pen = Pen(); S = cam_of("patio17"); S.foot = 0; S.haze = 620; flatcam(S, "patio17"); hz = S.hz; ridge(pen, hz - 6, 30, (150, 164, 140), seed=831, bottom=hz + 20); land(pen, hz - 2, H + 20, (166, 168, 170), (150, 152, 156), seed=832, n=30, kind="dirt"); facade(S, -26, 26, 30, 8, (214, 208, 196), fl=2, n=14); [S.poly([(x, .02, -10), (x + .16, .02, -10), (x + .16, .02, 26), (x, .02, 26)], (240, 236, 220), 0, bias=20, lit=1, flat=True) for x in (-9, -3, 3, 9)]
    for x in (-15, 15): S.box(V(x, 0, 18), X_, Z_, 2.6, 2.3, 1.2, (56, 78, 120)); S.poly([(x - 2.2, 1.2, 16.7), (x + 2.2, 1.2, 16.7), (x + 2.2, 2.0, 16.7), (x - 2.2, 2.0, 16.7)], (150, 176, 196), .8, lit=1, bias=-1); S.poly([(x - 2.6, .75, 16.7), (x + 2.6, .75, 16.7), (x + 2.6, 1.0, 16.7), (x - 2.6, 1.0, 16.7)], (240, 240, 236), 0, lit=1, bias=-1); [S.poly([(x + a + .45 * math.cos(u), .45 + .45 * math.sin(u), 16.65) for u in np.linspace(0, 6.28, 12)[:-1]], (36, 36, 42), .8, lit=1, bias=-2) for a in (-1.6, 1.6)]
    S.paint(pen); return finish(pen)
def dura(pen, hz, dig):
    r = random.Random(11); C = (206, 178, 130); pen.poly([(-40, hz + 60), (700, hz + 60), (1240, hz + 34), (W + 40, hz + 20), (W + 40, hz + 90), (-40, hz + 120)], fill=(116, 156, 160), outline=OUT, w=3); [pen.line([(x, y), (x + 60, y)], (170, 200, 200), 3) for x, y in [(r.uniform(0, W), r.uniform(hz + 50, hz + 90)) for _ in range(26)]]; [pen.ellipse(r.uniform(0, W), hz + 56 + r.uniform(-8, 8), 40, 12, fill=(110, 134, 84), outline=None, w=0) for _ in range(30)]
    top = [(-40, hz + 96), (300, hz + 86), (620, hz + 92), (980, hz + 110), (1300, hz + 104), (1620, hz + 92), (W + 40, hz + 98)]; crag(pen, top, [(x, y + 60) for x, y in top], (196, 164, 116), 9, cols=36)
    for i, (x, w_, hh) in enumerate(((40, 170, 90), (250, 120, 54), (420, 150, 120), (1180, 140, 66), (1350, 200, 130), (1600, 120, 60), (1750, 170, 100))):
        P = [(x, hz + 170), (x + w_, hz + 170)] + ([(x + w_ - k * w_ / 6, hz + 170 - hh * (r.uniform(.45, 1.0) if dig else 1)) for k in range(7)] if dig else [(x + w_, hz + 170 - hh), (x, hz + 170 - hh)]); pen.poly(P, fill=sh(C, r.uniform(.9, 1.08)), outline=OUT, w=3); [pen.line([(x + 6, y), (x + w_ - 6, y)], sh(C, .76), 1.6) for y in range(int(hz + 170 - hh * .4), int(hz + 168), 14)]; (pen.poly([(x + w_ * .4, hz + 170), (x + w_ * .6, hz + 170), (x + w_ * .6, hz + 134), (x + w_ * .4, hz + 134)], fill=(104, 76, 58), outline=OUT, w=2) if hh > 80 else None)
    land(pen, hz + 160, H + 20, (218, 190, 138), (204, 172, 116), seed=842, n=150, kind="dirt")
def p_dura17():
    """the excavations of Dura Europos in the 1930s, the Euphrates below"""
    pen = Pen(); hz = 380; reg("dura17", hz, .82); dura(pen, hz, True); r = random.Random(12)
    for x0, x1, y0, y1 in ((180, 760, 690, 790), (1180, 1760, 700, 800)): pen.poly([(x0 + 40, y0), (x1 - 20, y0), (x1 + 20, y1), (x0, y1)], fill=(150, 116, 78), outline=OUT, w=4); pen.poly([(x0 + 40, y0), (x1 - 20, y0), (x1 - 12, y0 + 34), (x0 + 34, y0 + 34)], fill=(116, 86, 60), outline=None, w=0); [pen.line([(x, y0 - 12), (x, y0 + 12)], (230, 220, 196), 5) for x in (x0 + 44, (x0 + x1) // 2, x1 - 24)]; pen.line([(x0 + 44, y0 - 10), (x1 - 24, y0 - 10)], (246, 240, 220), 2.4)
    stones(pen, 640, H - 10, 40, 843, (196, 166, 120)); [pen.poly([(x, 620), (x + 150, 620), (x + 128, 556), (x + 75, 530), (x + 22, 556)], fill=(238, 230, 208), outline=OUT, w=3.5) for x in (840, 1010)]; return finish(pen)
def p_dura_ant(): pen = Pen(); hz = 380; reg("dura_ant", hz, .82); dura(pen, hz, False); return finish(pen)


def rack(S, x, y, z, c, kind="rect"):
    """a shield hanging on the wall"""
    P = [(x - .34, y), (x + .34, y), (x + .34, y + 1.1), (x - .34, y + 1.1)] if kind == "rect" else [(x + .34 * math.cos(a), y + .55 + .60 * math.sin(a)) for a in np.linspace(0, 6.28, 20)[:-1]]
    S.poly([(a, b, z) for a, b in P], c, 1.4, lit=1, bias=-2); S.poly([(x + (a - x) * .84, y + .55 + (b - y - .55) * .88, z) for a, b in P], sh(c, 1.10), .8, lit=1, bias=-2.5); S.poly([(x + .10 * math.cos(a), y + .55 + .10 * math.sin(a), z) for a in np.linspace(0, 6.28, 12)[:-1]], (200, 190, 170), 1, lit=1, bias=-3)
def f_taller(S, pen):
    """benches, planks, shields on the wall, glue pots"""
    z = 9.2; [rack(S, x, 1.6, z, c, k) for x, c, k in ((-3.8, (170, 44, 38), "oval"), (-2.6, (214, 176, 96), "oval"), (2.6, (176, 40, 36), "rect"), (3.8, (60, 90, 130), "rect"))]
    for s in (-1, 1):
        S.box(V(s * 4.4, 0, 6), X_, Z_, .8, .95, 1.9, (150, 106, 66)); [S.box(V(s * 4.4 + (i - 2) * .22, .95, 6), X_, Z_, .09, .03 + .03 * (i % 3), 1.6, (222, 186, 130)) for i in range(5)]
    for i in range(7): S.poly([(-5.6 + i * .16, 0, 8.6), (-5.5 + i * .16, 0, 8.6), (-5.3 + i * .16, 3.2, 9.0), (-5.4 + i * .16, 3.2, 9.0)], sh((196, 156, 104), .9 + .05 * (i % 3)), .8, lit=1)
    [S.box(V(x, .95, 5.2), X_, Z_, .12, .22, .12, (150, 84, 60)) for x in (4.2, 4.6)]; r = random.Random(3); [S.poly([(x, .02, q), (x + .3, .02, q + .06), (x + .28, .02, q + .1)], (232, 204, 150), .4, lit=1, bias=4) for x, q in [(r.uniform(-4, 4), r.uniform(1, 8)) for _ in range(60)]]
def f_alej(S, pen):
    """columns open on the harbour and its lighthouse"""
    z = 11.6; q = lambda x0, x1, y0, y1, c, b, l=.0: S.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], c, l, lit=1, bias=b); q(-4.4, 4.4, .9, 5.6, (150, 190, 206), -1, 1.4); q(-4.4, 4.4, .9, 2.4, (70, 124, 144), -2); [q(x, x + .5, y, y + .04, (170, 206, 214), -2.5) for x, y in [(random.Random(i).uniform(-4.2, 3.6), random.Random(i + 9).uniform(1.0, 2.2)) for i in range(26)]]
    L = (238, 226, 196); S.poly([(1.6, 2.3, z), (3.0, 2.3, z), (2.8, 3.6, z), (1.8, 3.6, z)], L, 1, lit=1, bias=-3); S.poly([(1.95, 3.6, z), (2.65, 3.6, z), (2.55, 4.5, z), (2.05, 4.5, z)], L, 1, lit=1, bias=-3); q(2.15, 2.45, 4.5, 4.95, L, -3, 1); S.poly([(2.15, 4.95, z), (2.45, 4.95, z), (2.3, 5.4, z)], (255, 170, 70), .6, lit=1.1, bias=-3); S.poly([(.6, 2.2, z), (4.0, 2.2, z), (3.6, 2.45, z), (1.0, 2.45, z)], (200, 176, 130), .8, lit=1, bias=-4)
    [S.tower(x, 0, 10.6, .30, 5.8, col=(206, 90, 60), cren=False, n=12, taper=.92, seed=int(x * 3) + 20) for x in (-4.6, -1.5, 1.4, 4.6)]; [S.box(V(x, 5.6, 10.6), X_, Z_, .5, .5, .5, GOLD) for x in (-4.6, -1.5, 1.4, 4.6)]
IND = {"taller17": room("taller17", hall("taller17", (206, 178, 136), ((190, 160, 118), (176, 146, 104)), w=9.6, h=4.8, d=18, ceil=(120, 84, 56), seed=851, deco="none", dais=False), f_taller),
       "alejandria": room("alejandria", hall("alejandria", (226, 200, 156), ((226, 210, 180), (150, 84, 70)), w=10.8, h=6.6, d=20, ceil=(60, 92, 120), seed=852, deco="none", dais=False, win=False), f_alej)}
def table(): return {"sierra36": p_sierra36, "paso36": p_paso36, "barranco17": p_barranco17, "carras": p_carras, "colina17": p_colina17, "estepa17": p_estepa17, "sentino": p_sentino, "heraclea": p_heraclea, "aquilonia": p_aquilonia(0), "aquilonia_ab": p_aquilonia(1), "cremona": p_cremona(0), "cremona_r": p_cremona(1), "barna801": p_barna801, "kiev14": p_kiev14, "patio17": p_patio17, "dura17": p_dura17, "dura_ant": p_dura_ant}


def register(BG, plate, over_sky):
    import json
    cd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plates")
    def keep(fn, n):
        def f(): r = fn(); json.dump(CAM12[n], open(os.path.join(cd, "cam_" + n + ".json"), "w")); return r
        return f
    for n, f in table().items(): BG[n] = over_sky("day", n + "_A", keep(f, n))
    for n, f in dict(IND, estudio17=p_estudio17).items(): BG[n] = (lambda n, f: (lambda t: plate(n, f)))(n, keep(f, n))
def p_estudio17(): im = W12.p_estudio().copy(); reg("estudio17", 470, .98); im.paste(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps", "or17.png")).convert("RGB").resize((792, 446), Image.LANCZOS), (564, 96)); return im
