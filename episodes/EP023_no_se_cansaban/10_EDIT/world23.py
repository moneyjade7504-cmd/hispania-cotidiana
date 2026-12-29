# -*- coding: utf-8 -*-
"""v23 places of EP023 «No se cansaban»: the covered drill hall and its three kinds of roof (Vegetius 2, 23), the harbour of New Carthage (209 BC), the northern plain of the Cimbri, a marsh, Gergovia on its table mountain and the slope under its wall (52 BC),
the rampart of the great camp seen from outside, the summer camps on the Danube and the Rhine (AD 14), the exercise ground of Lambaesis and the wall built in one day (AD 128), the study"""
import math, os, random
import numpy as np
from PIL import Image
from ink import Pen, W, H, lerp, mix
from civil import OUT
import world12 as W12
from world12 import sh, sea, land, finish, reg, hall, bush, cypress, CAM12, HAZE
from world13 import poplar, oak
from world17 import stones, tuft, peaks
from world18 import olivo, muro_seco, hills
from world19 import agua, juncos
from world20 import tienda
from world21 import empal, torre, carro
from world22 import abeto, arbolon, senda


def post(pen, x, y, s):
    pen.poly([(x - s * .06, y), (x - s * .05, y - s), (x + s * .05, y - s), (x + s * .06, y)], fill=(160, 114, 72), outline=OUT, w=2 + s * .01); pen.ellipse(x, y - s, s * .05, s * .016, fill=(206, 164, 112), outline=OUT, w=2); [pen.line([(x - s * .035, y - s * a), (x + s * .03, y - s * (a + .03))], (104, 72, 46), 2 + s * .008) for a in (.9, .82, .6, .55, .32)]
def p_sala():
    """inside the covered drill hall: timber posts and trusses, light from high windows, sand floor"""
    pen = Pen(); reg("sala23", 430, .84); hz = 560; pen.poly([(-20, -20), (W + 20, -20), (W + 20, H + 20), (-20, H + 20)], fill=(196, 168, 126), outline=None, w=0); C_ = (214, 188, 146); pen.poly([(330, 170), (1590, 170), (1590, hz), (330, hz)], fill=C_, outline=OUT, w=5); pen.poly([(-20, -60), (330, 170), (330, hz), (-20, 860)], fill=sh(C_, .84), outline=OUT, w=5); pen.poly([(W + 20, -60), (1590, 170), (1590, hz), (W + 20, 860)], fill=sh(C_, .84), outline=OUT, w=5)
    for i in range(6): x = 430 + i * 212; pen.poly([(x - 62, 330), (x - 62, 226), (x + 62, 226), (x + 62, 330)], fill=(206, 228, 232), outline=OUT, w=5); pen.line([(x, 226), (x, 330)], (110, 78, 52), 6)
    [pen.line([(330, y), (1590, y)], sh(C_, .82), 3) for y in (380, 450, 520)]; pen.poly([(-20, 860), (330, hz), (1590, hz), (W + 20, 860), (W + 20, H + 20), (-20, H + 20)], fill=(206, 178, 124), outline=OUT, w=5); r = random.Random(3); [pen.line([(x, y), (x + r.uniform(8, 40), y + r.uniform(-2, 2))], sh((206, 178, 124), r.choice([.86, 1.08])), 3) for x, y in [(r.uniform(0, W), hz + 20 + (H - hz) * r.random()) for _ in range(260)]]
    pen.poly([(-20, -20), (W + 20, -20), (W + 20, -50), (1590, 172), (330, 172), (-20, -50)], fill=(126, 82, 52), outline=OUT, w=5); 
    for k, y in enumerate((150, 96, 30)): q = 60 + k * 150; pen.line([(330 - q * 1.5, y), (1590 + q * 1.5, y)], OUT, 26 + k * 12); pen.line([(330 - q * 1.5, y), (1590 + q * 1.5, y)], (160, 110, 68), 18 + k * 12); [pen.line([(960, y - 90), (960 + a * (560 + q), y)], (146, 98, 60), 12 + 6 * k) for a in (-1, -.5, .5, 1)]
    for x, y, w_ in ((330, 566, 34), (1590, 566, 34), (120, 760, 62), (1800, 760, 62)): pen.poly([(x - w_ / 2, y), (x - w_ / 2, 0), (x + w_ / 2, 0), (x + w_ / 2, y)], fill=(166, 116, 72), outline=OUT, w=5); pen.line([(x - w_ * .2, 20), (x - w_ * .2, y - 6)], (190, 140, 92), 4); pen.poly([(x - w_ * .8, y + 10), (x - w_ * .7, y - w_ * .5), (x + w_ * .7, y - w_ * .5), (x + w_ * .8, y + 10)], fill=(186, 176, 158), outline=OUT, w=4)
    [post(pen, x, 640, 120) for x in (520, 740, 960, 1180, 1400)]; return finish(pen)
def p_salas():
    """three winter halls in a row: roof of tiles, of shingles, of reed and straw"""
    pen = Pen(); hz = 440; reg("salas23", hz, .82); hills(pen, hz, 2601, ((-40, 90, (156, 172, 176)),)); land(pen, hz + 4, H + 20, (174, 168, 120), (148, 140, 94), seed=2602, n=240)
    for x, c, kind in ((330, (190, 96, 66), "teja"), (960, (146, 112, 80), "tabla"), (1590, (216, 184, 112), "paja")):
        pen.poly([(x - 250, 700), (x - 250, 470), (x + 250, 470), (x + 250, 700)], fill=(222, 204, 168), outline=OUT, w=5); [pen.poly([(x + a - 26, 560), (x + a - 26, 510), (x + a + 26, 510), (x + a + 26, 560)], fill=(96, 84, 76), outline=OUT, w=4) for a in (-190, -110, 110, 190)]; pen.poly([(x - 60, 700), (x - 60, 540), (x + 60, 540), (x + 60, 700)], fill=(104, 72, 50), outline=OUT, w=5); [pen.line([(x + a, 700), (x + a, 470)], (150, 108, 70), 10) for a in (-248, -80, 80, 248)]; T = [(x - 300, 486), (x - 220, 290), (x + 220, 290), (x + 300, 486)]; pen.poly(T, fill=c, outline=OUT, w=6); r = random.Random(int(x))
        if kind == "teja": [pen.line([(x + a * 220, 294), (x + a * 296, 482)], sh(c, .78), 5) for a in np.linspace(-1, 1, 22)]; [pen.line([(x - 226 - j * 15, 300 + j * 38), (x + 226 + j * 15, 300 + j * 38)], sh(c, .84), 3) for j in range(5)]
        elif kind == "tabla": [(pen.line([(x - 224 - j * 13, 300 + j * 31), (x + 224 + j * 13, 300 + j * 31)], sh(c, .74), 4), [pen.line([(x - 224 + i * 30 + (j % 2) * 15, 300 + j * 31), (x - 226 + i * 30 + (j % 2) * 15, 330 + j * 31)], sh(c, .74), 3) for i in range(16)]) for j in range(6)]
        else: [pen.line([(a, b), (a + r.uniform(-9, 9), b + r.uniform(26, 52))], sh(c, r.choice([.8, .9, 1.1])), 4) for a, b in [(x + r.uniform(-226, 226), r.uniform(294, 440)) for _ in range(230)]]; [pen.line([(a, 480), (a + r.uniform(-5, 5), 506)], sh(c, .8), 5) for a in np.arange(x - 296, x + 296, 11)]
        pen.poly([(x - 228, 296), (x - 228, 276), (x + 228, 276), (x + 228, 296)], fill=sh(c, .9), outline=OUT, w=4)
    return finish(pen)
def p_puerto():
    """the harbour of New Carthage: the bay between bare hills, the city wall with towers at the right, slipways, the quay"""
    pen = Pen(); hz = 430; reg("puerto23", hz, .82); hills(pen, hz, 2611, ((-70, 90, (206, 178, 140)), (-20, 50, (196, 164, 122)))); sea(pen, hz + 14, 800, (92, 168, 196), (56, 128, 164), seed=2612, n=70); C_ = (222, 198, 156); pen.poly([(1230, 640), (1230, 470), (W + 20, 440), (W + 20, 700)], fill=C_, outline=OUT, w=5); [pen.line([(1234, 494 + j * 26), (W + 20, 470 + j * 28)], sh(C_, .86), 3) for j in range(6)]; [pen.poly([(1262 + i * 96, 480 - i * 5), (1262 + i * 96, 420 - i * 9), (1340 + i * 96, 416 - i * 9), (1340 + i * 96, 476 - i * 5)], fill=((226, 206, 170), (214, 186, 146), (236, 218, 184))[i % 3], outline=OUT, w=4) for i in range(7)]; pen.poly([(1480, 400), (1480, 340), (1560, 300), (1640, 340), (1640, 396)], fill=(232, 216, 184), outline=OUT, w=4)
    [torre(pen, x, y, 50, h_, C_) for x, y, h_ in ((1230, 652, 220), (1540, 660, 240), (1850, 690, 270))]; land(pen, 790, H + 20, (214, 188, 140), (186, 156, 108), seed=2613, n=160, kind="dirt"); pen.poly([(-20, 790), (W + 20, 790), (W + 20, 830), (-20, 830)], fill=(196, 176, 144), outline=OUT, w=5); [pen.line([(x, 792), (x, 828)], (150, 130, 102), 3) for x in range(20, W, 92)]; [(pen.poly([(x - 14, 800), (x - 12, 730), (x + 12, 730), (x + 14, 800)], fill=(140, 98, 62), outline=OUT, w=4)) for x in (240, 700, 1160)]; return finish(pen)
def p_norte():
    """the great plain of the north: grey sky country, pools, the wagons of a whole people on the move"""
    pen = Pen(); hz = 450; reg("norte23", hz, .82); r = random.Random(5); hills(pen, hz, 2621, ((-14, 50, (140, 158, 150)),)); [abeto(pen, x, hz + 26, r.uniform(50, 120), (68, 94, 80)) for x in range(-10, W + 40, 34)]; land(pen, hz + 20, H + 20, (142, 150, 104), (116, 124, 82), seed=2622, n=260)
    for x, y, a, b in ((420, 640, 200, 22), (1500, 700, 260, 30), (960, 560, 130, 12)): pen.ellipse(x, y, a, b, fill=(150, 176, 184), outline=(96, 110, 90), w=3)
    [carro(pen, x, y, s) for x, y, s in ((300, 540, 50), (520, 520, 40), (1340, 530, 46), (1640, 556, 58), (1180, 512, 36), (760, 510, 34))]; return finish(pen)
def p_pantano():
    """a marsh: still water, reeds, dead trees, midges — and at the right a bare stony slope"""
    pen = Pen(); hz = 440; reg("pantano23", hz, .82); hills(pen, hz, 2631, ((-20, 60, (150, 160, 140)),)); land(pen, hz + 4, H + 20, (142, 146, 96), (112, 118, 74), seed=2632, n=240); r = random.Random(6)
    for x, y, a, b in ((300, 560, 330, 34), (820, 640, 300, 44), (260, 780, 420, 66), (1000, 860, 420, 60), (420, 1010, 560, 70)): pen.ellipse(x, y, a, b, fill=(112, 130, 104), outline=(74, 84, 58), w=5); [pen.line([(x + r.uniform(-.7, .5) * a, y + r.uniform(-.5, .5) * b), (x + r.uniform(-.4, .7) * a, y + r.uniform(-.5, .5) * b)], (150, 164, 134), 3) for _ in range(6)]
    [juncos(pen, x, y, s, i) if False else [pen.line([(x + q, y), (x + q + r.uniform(-8, 8), y - s * r.uniform(.6, 1))], (96, 110, 58), 4) for q in np.arange(-s * .4, s * .4, 7)] for i, (x, y, s) in enumerate(((90, 600, 90), (560, 590, 70), (640, 760, 120), (60, 880, 160), (1180, 800, 110), (820, 1000, 150)))]
    for x, y, s in ((190, 520, 220), (700, 520, 160)): pen.line([(x, y), (x + 8, y - s)], OUT, 18); pen.line([(x, y), (x + 8, y - s)], (120, 104, 88), 11); [(pen.line([(x + 4, y - s * a), (x + b * s, y - s * (a + .28))], OUT, 9), pen.line([(x + 4, y - s * a), (x + b * s, y - s * (a + .28))], (120, 104, 88), 5)) for a, b in ((.4, .3), (.55, -.32), (.75, .22), (.85, -.18))]
    pen.poly([(1240, 444), (1340, 420), (1440, 372), (1540, 316), (1660, 268), (1790, 226), (W + 20, 196), (W + 20, H + 20), (1500, H + 20), (1460, 960), (1400, 800), (1340, 640), (1280, 530)], fill=(196, 176, 142), outline=OUT, w=5); stones_ = [(r.uniform(1380, W), r.uniform(420, 1040)) for _ in range(46)]; [pen.poly([(x - s, y), (x - s * .6, y - s * .7), (x + s * .5, y - s * .8), (x + s, y)], fill=sh((178, 162, 138), r.uniform(.9, 1.12)), outline=OUT, w=3) for x, y in stones_ for s in [10 + (y - 300) * .035]]; return finish(pen)
def mesa(pen, hz, x0, x1, top, base, c):
    P = [(x0, base)] + [(lerp(x0, x1, u), base - (base - top) * min(1, (math.sin(math.pi * u) * 1.9)) ** 1.3) for u in np.linspace(0, 1, 40)] + [(x1, base)]; pen.poly(P, fill=c, outline=OUT, w=5); return P
def p_gergovia():
    """Gergovia, 52 BC: the table mountain with the wall of the Arverni, woods on its sides, the Roman camp in the plain"""
    pen = Pen(); hz = 470; reg("gergovia23", hz, .82); hills(pen, hz, 2641, ((-60, 90, (150, 172, 170)), (-10, 60, (134, 158, 126)))); mesa(pen, hz, 300, 1640, 190, 520, (150, 164, 104)); r = random.Random(7); C_ = (196, 180, 152); pen.poly([(620, 226), (620, 194), (1320, 194), (1320, 226)], fill=C_, outline=OUT, w=4); [pen.line([(620, 205 + j * 10), (1320, 205 + j * 10)], sh(C_, .8), 2) for j in range(2)]; [pen.poly([(x, 196), (x + 22, 164), (x + 44, 196)], fill=(214, 182, 116), outline=OUT, w=3) for x in range(650, 1280, 40)]
    [arbolon(pen, x, y, r.uniform(36, 60), (92, 124, 72), i) for i, (x, y) in enumerate([(r.uniform(400, 1560), 0) for _ in range(46)]) for y in [330 + 150 * r.random()] if abs(x - 960) < 330 + (y - 330) * 1.7]; land(pen, 500, H + 20, (184, 184, 112), (156, 156, 86), seed=2642, n=260); pen.poly([(300, 600), (360, 566), (1560, 566), (1620, 600)], fill=(150, 120, 84), outline=OUT, w=4); empal(pen, 570, 34, 360, 1560, dx=16); [tienda(pen, x, 566, 34, (214, 188, 146), i) for i, x in enumerate(range(420, 1540, 58))]; empal(pen, 600, 40, 306, 1616, dx=18); return finish(pen)
def p_ladera():
    """the steep slope right under the wall of Gergovia"""
    pen = Pen(); hz = 400; reg("ladera23", hz, .82); C_ = (190, 176, 150); pen.poly([(-20, 470), (-20, 236), (W + 20, 200), (W + 20, 440)], fill=C_, outline=OUT, w=6); r = random.Random(8)
    for j in range(7):
        for i in range(24): x = i * 86 + (j % 2) * 40 - 40; y = 246 + j * 32 - x * .018; pen.poly([(x, y), (x + 80, y - 1.5), (x + 80, y + 27), (x, y + 29)], fill=sh(C_, r.uniform(.88, 1.1)), outline=(120, 106, 88), w=3)
    [(pen.poly([(x - 12, 256 + 0 * x), (x - 12, 236 - x * .018), (x + 12, 236 - x * .018), (x + 12, 256)], fill=(130, 92, 60), outline=OUT, w=3)) for x in range(30, W, 130)]; land(pen, 440, H + 20, (164, 170, 100), (134, 142, 78), seed=2652, n=300); stones(pen, 480, H, 60, 2653, (190, 178, 156)); [bush(pen, x, y, 14 + (y - 440) * .06, (110, 130, 72), i) for i, (x, y) in enumerate([(r.choice([r.uniform(0, 420), r.uniform(1500, W)]), r.uniform(490, 900)) for _ in range(16)])]; [pen.line([(x, y), (x + 260, y - 12)], (140, 146, 84), 3) for x, y in [(r.uniform(-100, W), r.uniform(500, H)) for _ in range(26)]]; return finish(pen)
FUERTE = 508
def p_fuerte():
    """the rampart of the great camp before Gergovia, seen from the attackers' side: ditch, bank of turf, palisade with breastworks, two towers"""
    pen = Pen(); hz = 420; reg("fuerte23", hz, .82); hills(pen, hz, 2661, ((-60, 90, (146, 166, 162)),)); land(pen, 430, H + 20, (176, 170, 108), (148, 142, 84), seed=2662, n=200); pen.poly([(-20, 720), (-20, FUERTE + 6), (W + 20, FUERTE + 6), (W + 20, 720)], fill=(138, 142, 84), outline=OUT, w=5); [pen.line([(-20, FUERTE + 40 + j * 34), (W + 20, FUERTE + 40 + j * 34)], (112, 116, 66), 4) for j in range(5)]; [pen.line([(x + (j % 2) * 40, FUERTE + 40 + j * 34), (x + (j % 2) * 40, FUERTE + 74 + j * 34)], (112, 116, 66), 3) for j in range(5) for x in range(0, W, 84)]
    empal(pen, FUERTE + 20, 118, -20, W + 20, dx=36); 
    for x in (260, 1660): [pen.line([(x + q, FUERTE + 30), (x + q, 210)], OUT, 28) for q in (-90, 90)]; [pen.line([(x + q, FUERTE + 30), (x + q, 210)], (146, 102, 64), 19) for q in (-90, 90)]; pen.line([(x - 84, 400), (x + 84, 300)], (120, 84, 54), 9); pen.line([(x + 84, 400), (x - 84, 300)], (120, 84, 54), 9); pen.poly([(x - 124, 268), (x - 124, 190), (x + 124, 190), (x + 124, 268)], fill=(166, 120, 78), outline=OUT, w=5); [pen.line([(x + a, 192), (x + a, 266)], (120, 84, 54), 3) for a in range(-100, 120, 28)]
    pen.poly([(-20, 716), (W + 20, 716), (W + 20, 790), (-20, 790)], fill=(104, 78, 56), outline=OUT, w=5); [pen.line([(x, 720), (x + 26, 786)], (86, 62, 44), 4) for x in range(-10, W, 74)]; return finish(pen)
def rio_camp(name, hz, seed, agua_c, bosque_c, otono=False):
    pen = Pen(); reg(name, hz, .82); r = random.Random(seed); hills(pen, hz, seed + 1, ((-44, 90, (150, 168, 172)),)); C3 = ((196, 140, 66), (176, 104, 56), (150, 140, 70)) if otono else ((92, 122, 72), (76, 106, 72), (104, 132, 78)); [abeto(pen, x + r.uniform(-9, 9), hz + 24, r.uniform(80, 140), bosque_c) if i % 3 == 0 or not otono and i % 2 else arbolon(pen, x, hz + 24, r.uniform(70, 110), C3[i % 3], i) for i, x in enumerate(range(-10, W + 40, 40))]; agua(pen, hz + 22, hz + 120, seed + 2, agua_c, sh(agua_c, .78), 60, refl=None); land(pen, hz + 118, H + 20, (182, 170, 118), (154, 140, 90), seed=seed + 3, n=240, kind="dirt"); empal(pen, hz + 170, 54, -20, W + 20, dx=24); return pen, r
def p_danubio():
    """summer camp of the three Pannonian legions, AD 14: the wide river, tents, the standards on their mound of turf"""
    pen, r = rio_camp("danubio23", 420, 2671, (120, 164, 180), (70, 100, 78)); [tienda(pen, x, y, s, ((206, 180, 136), (190, 162, 118))[i % 2], i) for i, (x, y, s) in enumerate([(120 + i * 150, 630, 84) for i in range(4)] + [(1350 + i * 150, 630, 84) for i in range(4)] + [(60, 760, 150), (1860, 760, 150)])]; pen.poly([(820, 640), (860, 596), (1060, 596), (1100, 640)], fill=(130, 136, 80), outline=OUT, w=4); [(pen.line([(x, 600), (x, 440)], OUT, 11), pen.line([(x, 600), (x, 440)], (176, 130, 70), 6), pen.poly([(x - 26, 452), (x - 26, 500), (x + 26, 500), (x + 26, 452)], fill=(176, 44, 40), outline=OUT, w=3), pen.ellipse(x, 436, 13, 11, fill=(222, 180, 84), outline=OUT, w=3)) for x in (890, 960, 1030)]; return finish(pen)
def p_rin():
    """camp on the lower Rhine in the autumn of AD 14: grey water, yellow woods, huts and leather tents, mud"""
    pen, r = rio_camp("rin23", 420, 2681, (140, 160, 166), (72, 96, 80), True); [tienda(pen, x, y, s, ((176, 142, 104), (190, 158, 116))[i % 2], i) for i, (x, y, s) in enumerate([(90 + i * 170, 640, 92) for i in range(4)] + [(1320 + i * 170, 640, 92) for i in range(4)] + [(30, 790, 170), (1890, 790, 170)])]; [pen.ellipse(x, y, a, a * .12, fill=(150, 138, 110), outline=(120, 104, 78), w=3) for x, y, a in ((640, 860, 120), (1330, 940, 160), (960, 720, 90))]; return finish(pen)
def fondo_numidia(pen, hz, seed):
    peaks(pen, hz + 6, seed, 190, (190, 160, 140), (206, 178, 156), 8); hills(pen, hz, seed + 1, ((-20, 70, (206, 178, 132)),))
def p_lambaesis():
    """the exercise ground of Lambaesis, AD 128: the Aures mountains, the stone wall and gate of the legion's base, juniper and dry grass"""
    pen = Pen(); hz = 440; reg("lamb23", hz, .82); fondo_numidia(pen, hz, 2691); land(pen, hz + 2, H + 20, (226, 200, 140), (198, 168, 108), seed=2693, n=260, kind="dirt"); C_ = (228, 208, 166); pen.poly([(330, 560), (330, 472), (1590, 472), (1590, 560)], fill=C_, outline=OUT, w=4); [pen.line([(330, 488 + j * 17), (1590, 488 + j * 17)], sh(C_, .86), 2) for j in range(4)]; [pen.poly([(x, 474), (x, 456), (x + 20, 456), (x + 20, 474)], fill=C_, outline=OUT, w=2.4) for x in range(334, 1580, 36)]; [pen.poly([(x, 474), (x + 20, 430), (x + 110, 430), (x + 130, 474)], fill=(194, 104, 72), outline=OUT, w=3) for x in (420, 580, 1180, 1340)]
    [torre(pen, x, 566, 38, 140, C_) for x in (340, 620, 1300, 1580)]; pen.poly([(850, 566), (850, 390), (1070, 390), (1070, 566)], fill=sh(C_, 1.03), outline=OUT, w=5); [pen.poly([(x - 34, 566), (x - 34, 486)] + [(x + 34 * math.cos(a), 486 - 34 * math.sin(a)) for a in np.linspace(math.pi, 0, 10)] + [(x + 34, 566)], fill=(110, 82, 62), outline=OUT, w=4) for x in (910, 1010)]; pen.poly([(836, 394), (836, 370), (1084, 370), (1084, 394)], fill=C_, outline=OUT, w=4); r = random.Random(9); [bush(pen, r.choice([r.uniform(0, 330), r.uniform(1600, W)]), y, 12 + (y - hz) * .05, (130, 140, 88), i) for i, y in enumerate(sorted([r.uniform(500, 820) for _ in range(16)]))]; return finish(pen)
def p_obra():
    """the dry field where the wall went up in one day: heaps of rough stone, the trench in the gravel, mountains"""
    pen = Pen(); hz = 440; reg("obra23", hz, .82); fondo_numidia(pen, hz, 2701); land(pen, hz + 2, H + 20, (222, 194, 136), (192, 162, 106), seed=2703, n=300, kind="dirt"); r = random.Random(10)
    for cx, cy, n, s in ((150, 660, 16, 34), (1780, 660, 16, 34), (90, 900, 12, 56), (1850, 900, 12, 56)): [pen.poly([(x - q, y), (x - q * .8, y - q * .8), (x + q * .3, y - q * .95), (x + q, y - q * .3), (x + q * .9, y + q * .1)], fill=sh((196, 180, 152), r.uniform(.88, 1.1)), outline=OUT, w=3.4) for x, y, q in sorted([(cx + r.gauss(0, s * 2.6), cy - abs(r.gauss(0, s * .8)), s * r.uniform(.6, 1.1)) for _ in range(n)], key=lambda p: p[1])]
    pen.poly([(-20, 740), (W + 20, 740), (W + 20, 806), (-20, 806)], fill=(150, 122, 86), outline=OUT, w=5); [pen.ellipse(r.uniform(0, W), r.uniform(752, 798), r.uniform(4, 11), r.uniform(3, 7), fill=(186, 164, 128), outline=(120, 98, 70), w=2) for _ in range(120)]; return finish(pen)
def p_estudio23():
    im = W12.p_estudio().copy(); reg("estudio23", 470, .98); im.paste(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps", "mun23.png")).convert("RGB").resize((792, 446), Image.LANCZOS), (564, 96)); return im
def table(): return {"salas23": p_salas, "puerto23": p_puerto, "norte23": p_norte, "pantano23": p_pantano, "gergovia23": p_gergovia, "ladera23": p_ladera, "fuerte23": p_fuerte, "danubio23": p_danubio, "rin23": p_rin, "lamb23": p_lambaesis, "obra23": p_obra}


def register(BG, plate, over_sky):
    import json
    cd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plates")
    def keep(fn, n):
        def f(): r = fn(); json.dump(CAM12[n], open(os.path.join(cd, "cam_" + n + ".json"), "w")); return r
        return f
    for n, f in table().items(): BG[n] = over_sky("day", n + "_A", keep(f, n))
    BG["estudio23"] = lambda t: plate("estudio23", keep(p_estudio23, "estudio23")); BG["sala23"] = lambda t: plate("sala23", keep(p_sala, "sala23"))
