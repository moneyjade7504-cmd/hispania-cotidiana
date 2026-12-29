# -*- coding: utf-8 -*-
"""v20 places of EP020 «La espada hispana»: Philip's camp among the mountains of Macedonia (200 BC), the Po plain (223 BC), the cold Meseta and the Moncayo, Bilbilis over the river Salo, a Celtiberian smithy,
the plain of Cannae by the Aufidus (216 BC), New Carthage between its lagoon and the sea, the street of the forges and the great workshop (209 BC), the training ground under the wall, a Byzantine scriptorium,
Zama, Numantia with Scipio's ring, the bridge over the Anio (361 BC), three digs of our time (Šmihel, Delos, Alfaro), a room of the museum, the study"""
import math, os, random
import numpy as np
from PIL import Image
from ink import Pen, W, H, lerp, mix
from civil import OUT
from castilla import ridge
import world12 as W12, world14 as W14
from world12 import sh, sea, land, finish, reg, flatcam, hall, bush, cypress, CAM12, HAZE
from world13 import poplar, oak, room
from world14 import X_, Z_, cam_of
from world17 import crag, stones, tuft, peaks
from world18 import olivo, alcornoque, berrocal, choza, muro_seco, hills, FAR
from world19 import aliso, agua, orilla, juncos, columnas
from rig3 import V
from fig3 import GOLD, WHITE, RED
W14.CAMS.update({"forjas20": ((0, 3.0, -20), 0, 4.2, 60), "campo20": ((0, 3.2, -20), 0, 3.6, 60)})
SECO = ((-34, 110, (182, 178, 160)), (-14, 60, (190, 172, 124)))


def tienda(pen, x, y, s, c=(224, 208, 172), seed=1):
    """a ridge tent seen from its front"""
    pen.poly([(x - s * .62, y), (x, y - s * .74), (x + s * .62, y)], fill=c, outline=OUT, w=1.6 + s * .012); pen.poly([(x, y - s * .74), (x + s * .62, y), (x + s * .92, y - s * .16), (x + s * .30, y - s * .84)], fill=sh(c, .8), outline=OUT, w=1.6 + s * .012); pen.poly([(x - s * .16, y), (x, y - s * .52), (x + s * .16, y)], fill=(84, 64, 54), outline=OUT, w=1.4 + s * .008); [pen.line([(x + a * s, y - .02 * s), (x + a * s * 1.24, y + .06 * s)], (120, 96, 70), 2) for a in (-.6, .6)]
def casa_ctb(pen, x, y, s, seed=1):
    """Celtiberian house: stone base, mud wall, thatch, rectangular"""
    r = random.Random(seed); c = ((206, 174, 126), (194, 160, 116), (214, 186, 140))[seed % 3]; pen.poly([(x - s * .6, y), (x - s * .6, y - s * .44), (x + s * .6, y - s * .44), (x + s * .6, y)], fill=c, outline=OUT, w=2 + s * .008); pen.poly([(x - s * .6, y), (x - s * .6, y - s * .14), (x + s * .6, y - s * .14), (x + s * .6, y)], fill=(160, 146, 126), outline=OUT, w=1.6); [pen.line([(x + a * s, y - s * .13), (x + a * s, y - s * .02)], (118, 106, 92), 1.6) for a in (-.42, -.2, .1, .3, .46)]
    pen.poly([(x - s * .74, y - s * .38), (x - s * .50, y - s * .88), (x + s * .50, y - s * .88), (x + s * .74, y - s * .38)], fill=(190, 160, 100), outline=OUT, w=2 + s * .008); [pen.line([(x + a * s * .50, y - s * .86), (x + a * s * .72, y - s * .40)], (146, 116, 70), 1.4 + s * .005) for a in np.linspace(-.9, .9, 11)]; pen.poly([(x - s * .12, y), (x - s * .12, y - s * .34), (x + s * .12, y - s * .34), (x + s * .12, y)], fill=(80, 56, 44), outline=OUT, w=1.6)
def moncayo(pen, x, y, w, h):
    """the lonely mountain with snow on it"""
    P = [(x - w, y), (x - w * .55, y - h * .42), (x - w * .20, y - h * .86), (x + w * .06, y - h), (x + w * .34, y - h * .80), (x + w * .66, y - h * .36), (x + w, y)]; pen.poly(P, fill=(150, 160, 176), outline=mix(OUT, HAZE, .4), w=2.6); pen.poly([(x - w * .40, y - h * .61), (x - w * .20, y - h * .86), (x + w * .06, y - h), (x + w * .34, y - h * .80), (x + w * .50, y - h * .58), (x + w * .36, y - h * .66), (x + w * .24, y - h * .54), (x + w * .10, y - h * .72), (x - w * .06, y - h * .56), (x - w * .20, y - h * .70)], fill=(238, 242, 246), outline=None, w=0); pen.poly([(x + w * .06, y - h), (x + w * .34, y - h * .80), (x + w * .66, y - h * .36), (x + w, y), (x + w * .30, y), (x + w * .16, y - h * .5)], fill=(96, 110, 134, 70), outline=None, w=0)


def p_mace():
    """Philip's camp, 200 BC: high mountains, tents in lines, the open field where the army stands"""
    pen = Pen(); hz = 430; reg("mace20", hz, .82); peaks(pen, hz, 2101, 260, (150, 158, 170), (232, 236, 240), 8); hills(pen, hz, 2102, ((-20, 80, (140, 152, 140)), (-4, 44, (142, 150, 108)))); land(pen, hz + 4, H + 20, (172, 164, 104), (150, 142, 84), seed=2103, n=320); r = random.Random(1); [oak(pen, x, 470, r.uniform(26, 44), (92, 116, 76)) for x in range(-10, 560, 44)]; [oak(pen, x, 470, r.uniform(26, 44), (92, 116, 76)) for x in range(1380, W + 40, 44)]
    for j, (y, s) in enumerate(((478, 54), (510, 72), (556, 100))): [tienda(pen, 960 + d * (150 + j * 46 + i * s * 1.5), y, s, ((224, 208, 172), (206, 184, 146), (190, 120, 90))[(i + j) % 3], i) for d in (-1, 1) for i in range(6 - j)]
    stones(pen, 640, H, 40, 2104, (166, 156, 134)); return finish(pen)
def p_po():
    """the plain of the Po, 223 BC: rows of poplars, wet green land, the Alps far away"""
    pen = Pen(); hz = 450; reg("po20", hz, .82); peaks(pen, hz - 10, 2111, 190, (176, 186, 200), (238, 242, 246), 14); hills(pen, hz, 2112, ((-6, 26, (156, 174, 146)),)); land(pen, hz + 2, H + 20, (156, 172, 100), (128, 146, 76), seed=2113, n=420); r = random.Random(2); [poplar(pen, x + r.uniform(-8, 8), 486, r.uniform(56, 92), (112, 138, 82)) for x in list(range(-10, 640, 74)) + list(range(1300, W + 40, 74))]; pen.poly([(-40, 520), (700, 512), (1300, 526), (W + 40, 512), (W + 40, 540), (1300, 556), (700, 540), (-40, 552)], fill=(136, 172, 184), outline=OUT, w=2.6)
    [poplar(pen, x, y, s, (104, 132, 76)) for x, y, s in ((70, 620, 250), (210, 580, 180), (1730, 586, 190), (1860, 626, 260))]; return finish(pen)
def p_meseta():
    """the high cold land of the Celtiberians: thin grass, holm oaks, frost, the Moncayo with snow, a village"""
    pen = Pen(); hz = 440; reg("meseta20", hz, .82); moncayo(pen, 1330, hz + 10, 620, 290); hills(pen, hz, 2121, ((-20, 60, (166, 172, 172)), (-2, 30, (176, 170, 134)))); land(pen, hz + 4, H + 20, (188, 178, 132), (162, 150, 104), seed=2123, n=380); r = random.Random(3); [oak(pen, x + r.uniform(-20, 20), y, s, (90, 106, 74)) for x, y, s in [(q, 480, r.uniform(16, 26)) for q in range(20, W, 90)] + [(130, 600, 120), (330, 540, 64), (1600, 545, 70), (1810, 610, 130)]]
    [casa_ctb(pen, 560 + i * 78, 500 + (i % 2) * 14, 60, i) for i in range(7)]; berrocal(pen, 1660, 760, 80, 5); berrocal(pen, 250, 820, 80, 8); [pen.ellipse(r.uniform(-20, W), y, 40 + (y - hz) * .22, 5 + (y - hz) * .02, fill=(236, 240, 242, 120), outline=None, w=0) for y in [r.uniform(520, H) for _ in range(44)]]; [tuft(pen, r.uniform(0, W), y, 16 + (y - hz) * .06, (176, 160, 100)) for y in sorted(r.uniform(560, H) for _ in range(44))]; return finish(pen)
def p_bilbilis():
    """Bilbilis on its steep hill, the Salo running fast at its foot"""
    pen = Pen(); hz = 420; reg("bilbilis20", hz, .82); hills(pen, hz, 2131, ((-30, 100, (176, 172, 166)), (-10, 56, (184, 164, 128)))); land(pen, hz + 4, 600, (182, 164, 112), (170, 150, 100), seed=2132, n=80); M = lambda x: 560 - 380 * math.exp(-((x - 1180) / 330) ** 2) - 90 * math.exp(-((x - 700) / 220) ** 2); xs = range(-40, W + 60, 30); pen.poly([(x, M(x)) for x in xs] + [(W + 40, 640), (-40, 640)], fill=(190, 160, 114), outline=OUT, w=4); r = random.Random(4); [pen.line([(x, M(x) + d), (x + r.uniform(-14, 14), M(x) + d + r.uniform(20, 50))], (152, 122, 86), 2.4) for x, d in [(r.uniform(700, 1680), r.uniform(20, 160)) for _ in range(90)]]
    for y0, n, s, sp in ((40, 5, 54, 62), (92, 8, 60, 72), (150, 10, 66, 82)): [casa_ctb(pen, 1180 + (i - (n - 1) / 2) * sp + r.uniform(-6, 6), M(1180 + (i - (n - 1) / 2) * sp) + y0 * (1.0 if abs(i - (n - 1) / 2) < n / 4 else .7), s, i + n) for i in range(n)]
    muro_seco(pen, 830, 1530, 420, 46, 9, (182, 162, 130)); [poplar(pen, x + r.uniform(-10, 10), 590, r.uniform(44, 84), (130, 146, 84)) for x in list(range(-10, 760, 64)) + list(range(1600, W + 40, 64))]; agua(pen, 588, 860, 2133, (124, 178, 190), (62, 124, 146), 260, refl=(140, 120, 86))
    for _ in range(46): x, y = r.uniform(0, W), r.uniform(620, 840); L = r.uniform(30, 90); pen.line([(x + i * L / 6, y + 4 * math.sin(i * 1.4)) for i in range(7)], (232, 244, 246), 3.4)
    [pen.ellipse(x, y, s, s * .5, fill=(168, 160, 148), outline=OUT, w=3) for x, y, s in ((280, 760, 50), (340, 780, 32), (1500, 730, 44), (1700, 790, 58), (960, 700, 28))]; orilla(pen, lambda x: 846 + 12 * math.sin(x * .006), H + 40, (182, 166, 116)); land(pen, 874, H + 20, (178, 166, 112), (154, 142, 90), seed=2134, n=170); stones(pen, 850, 940, 60, 2135, (176, 168, 154)); return finish(pen)
def p_cannas():
    """Cannae, 2 August 216 BC: flat burnt plain, the hill of the village, the Aufidus on one side, dust"""
    pen = Pen(); hz = 450; reg("cannas20", hz, .82); hills(pen, hz, 2141, ((-10, 34, (186, 178, 150)),)); sea(pen, hz - 6, hz + 6, (140, 180, 196), (120, 166, 184), seed=2142, n=20); land(pen, hz + 4, H + 20, (216, 190, 120), (194, 162, 96), seed=2143, n=460); pen.poly([(1180, hz + 10), (1300, 420), (1460, 396), (1640, 392), (1800, 420), (W + 40, hz + 6), (W + 40, 480), (1180, 480)], fill=(198, 172, 112), outline=OUT, w=3); r = random.Random(5); [pen.poly([(x, 398), (x, 398 - h_), (x + 26, 398 - h_), (x + 26, 398)], fill=(232, 212, 172), outline=OUT, w=2) for x, h_ in [(1470 + i * 27, r.uniform(14, 30)) for i in range(7)]]
    P = [(-40, 540), (240, 528), (420, 506), (560, 480), (700, 462)]; pen.line(P, OUT, 26); pen.line(P, (126, 168, 180), 19); [bush(pen, x, y, s, (122, 134, 76), int(x)) for x, y, s in ((40, 524, 22), (150, 520, 20), (300, 508, 18), (430, 496, 15), (540, 474, 12), (90, 572, 26), (330, 548, 22))]; [tuft(pen, r.uniform(0, W), y, 14 + (y - hz) * .07, (206, 172, 92)) for y in sorted(r.uniform(540, H) for _ in range(70))]; return finish(pen)
def p_cnova():
    """New Carthage from the camp on the neck of land: walls, five hills, the lagoon on one side, the harbour and the sea on the other"""
    pen = Pen(); hz = 400; reg("cnova20", hz, .82); sea(pen, hz, 640, (96, 164, 184), (62, 130, 158), seed=2151, n=220); crag(pen, [(-40, 330), (160, 300), (330, 350), (460, 402)], [(-40, 470), (160, 462), (330, 450), (460, 430)], (178, 158, 124), 71, cols=10); crag(pen, [(1500, 404), (1660, 330), (1830, 300), (1960, 290)], [(1500, 430), (1660, 456), (1830, 470), (1960, 480)], (170, 148, 116), 72, cols=10)
    M = lambda x: 560 - sum(h_ * math.exp(-((x - c) / w_) ** 2) for c, w_, h_ in ((560, 120, 120), (780, 100, 90), (980, 130, 170), (1190, 100, 100), (1390, 120, 140))); xs = range(380, 1580, 20); pen.poly([(380, 590)] + [(x, M(x)) for x in xs] + [(1580, 590)], fill=(196, 176, 122), outline=OUT, w=4); r = random.Random(6)
    for k in range(3):
        for i in range(22): x = 450 + i * 48 + r.uniform(-10, 10); y = M(x) + 30 + k * 32; s = 38 + k * 5; pen.poly([(x - s * .5, y), (x - s * .5, y - s * .72), (x + s * .5, y - s * .72), (x + s * .5, y)], fill=((242, 226, 192), (226, 196, 150), (236, 212, 172))[(i + k) % 3], outline=OUT, w=2.2); (pen.poly([(x - s * .5, y - s * .72), (x - s * .3, y - s * .86), (x + s * .64, y - s * .86), (x + s * .5, y - s * .72)], fill=(214, 180, 134), outline=OUT, w=2)); pen.poly([(x - 4, y - s * .3), (x - 4, y - s * .52), (x + 4, y - s * .52), (x + 4, y - s * .3)], fill=(96, 74, 62), outline=None, w=0)
    pen.poly([(920, 392), (920, 352), (1040, 352), (1040, 392)], fill=(240, 226, 196), outline=OUT, w=3); pen.poly([(908, 352), (980, 322), (1052, 352)], fill=(196, 110, 74), outline=OUT, w=3); [pen.line([(x, 390), (x, 354)], (200, 176, 140), 5) for x in range(930, 1040, 17)]
    c = (214, 194, 154); [(pen.poly([(x0, 640), (x0, 540), (x1, 540), (x1, 640)], fill=c, outline=OUT, w=4), [pen.poly([(x, 542), (x, 524), (x + 16, 524), (x + 16, 542)], fill=c, outline=OUT, w=2.4) for x in range(x0 + 2, x1 - 14, 28)], [pen.line([(x + (j % 2) * 24, 556 + j * 20), (x + 44 + (j % 2) * 24, 556 + j * 20)], sh(c, .78), 2) for j in range(4) for x in range(x0 + 8, x1 - 60, 52)]) for x0, x1 in ((360, 1600),)]
    for x in (360, 660, 860, 1100, 1310, 1600): pen.poly([(x - 40, 646), (x - 36, 490), (x + 36, 490), (x + 40, 646)], fill=sh(c, .96), outline=OUT, w=4); [pen.poly([(x + q, 492), (x + q, 474), (x + q + 15, 474), (x + q + 15, 492)], fill=sh(c, .96), outline=OUT, w=2.4) for q in (-36, -8, 20)]
    pen.poly([(930, 640), (930, 580), (980, 556), (1030, 580), (1030, 640)], fill=(110, 74, 50), outline=OUT, w=4); land(pen, 636, H + 20, (200, 178, 122), (176, 150, 98), seed=2152, n=240); pen.poly([(-40, 600), (300, 596), (380, 640), (300, 720), (-40, 760)], fill=(130, 180, 186), outline=OUT, w=3); pen.poly([(944, 642), (1016, 642), (1240, H + 20), (640, H + 20)], fill=(216, 194, 146), outline=None, w=0); [juncos(pen, x, y, s, int(x)) for x, y, s in ((60, 770, 90), (200, 750, 80), (330, 700, 60))]; [olivo(pen, x, y, s, int(x)) for x, y, s in ((1760, 760, 190),)]; return finish(pen)
def casas3(S, L, seed=1):
    """flat-roofed Punic houses of plastered mud brick"""
    for i, (x, z, w, d, h) in enumerate(L): c = ((238, 220, 184), (224, 192, 146), (230, 206, 168), (210, 176, 134))[(i + seed) % 4]; S.box(V(x, 0, z), X_, Z_, w / 2, h, d / 2, c); S.box(V(x, h, z), X_, Z_, w / 2 + .12, .3, d / 2 + .12, sh(c, .9)); [S.poly([(x + a - .35, h * .56, z - d / 2 - .03), (x + a + .35, h * .56, z - d / 2 - .03), (x + a + .35, h * .56 + .8, z - d / 2 - .03), (x + a - .35, h * .56 + .8, z - d / 2 - .03)], (92, 70, 60), 1, lit=1, bias=-1) for a in np.linspace(-w * .3, w * .3, max(1, int(w // 2.2)))]
def p_forjas():
    """the street of the smiths, 209 BC: open workshops with hearths, awnings, heaps of iron and charcoal, the citadel behind"""
    pen = Pen(); S = cam_of("forjas20"); S.foot = 0; S.haze = 420; flatcam(S, "forjas20"); hz = S.hz; sea(pen, hz - 10, hz + 14, (110, 170, 186), (96, 156, 176), seed=2161, n=30); hills(pen, hz, 2162, ((0, 70, (184, 174, 146)),)); land(pen, hz + 8, H + 20, (206, 182, 136), (184, 156, 110), seed=2163, n=60, kind="dirt"); casas3(S, [(-30 + i * 6.3, 46 + (i % 3) * 4, 5.6, 5, 4 + (i * 7 % 5) * .8) for i in range(11)], 2); casas3(S, [(-7, 32, 6, 5, 4.4), (8, 34, 7, 5, 5.2), (1.5, 40, 6, 5, 5.8)], 1)
    for s in (-1, 1):
        for k in range(3):
            z = 5.5 + k * 7.6; x = s * 13.4; c = ((230, 206, 164), (216, 184, 138), (236, 218, 182))[(k + (s > 0)) % 3]; S.box(V(x + s * 1.6, 0, z), X_, Z_, 3.0, 5.2 + .5 * (k % 2), 3.3, c); S.poly([(x - s * 1.42, .0, z - 2.2), (x - s * 1.42, .0, z + 2.2), (x - s * 1.42, 3.2, z + 2.2), (x - s * 1.42, 3.2, z - 2.2)], (74, 52, 46), 1.4, lit=1, bias=-1); S.poly([(x - s * 1.46, .9, z - 1.0), (x - s * 1.46, .9, z + 1.0), (x - s * 1.46, 1.9, z + .5), (x - s * 1.46, 2.2, z), (x - s * 1.46, 1.8, z - .5)], (244, 140, 56), 0, lit=1, bias=-2); S.poly([(x - s * 1.48, .9, z - .55), (x - s * 1.48, .9, z + .55), (x - s * 1.48, 1.6, z)], (255, 224, 130), 0, lit=1, bias=-3)
            S.poly([(x - s * 1.4, 3.7, z - 2.9), (x - s * 1.4, 3.7, z + 2.9), (x - s * 4.0, 2.9, z + 2.9), (x - s * 4.0, 2.9, z - 2.9)], ((186, 70, 54), (214, 176, 110), (120, 60, 90))[(k + (s > 0)) % 3], 1.4, lit=1, bias=-4); [S.box(V(x - s * 3.9, 0, z + q), X_, Z_, .07, 2.95, .07, (130, 92, 60)) for q in (-2.7, 2.7)]
            for j in range(5): S.box(V(x - s * (2.0 + .1 * j), .0 + .12 * j, z - 2.2), Z_, X_, .8, .11, .10, (120, 122, 134))
    S.paint(pen); r = random.Random(7); [pen.ellipse(x + r.uniform(-40, 40), y - r.uniform(0, 26), 13, 9, fill=(58, 50, 50), outline=(30, 24, 24), w=1.4) for x, y in ((270, 860), (1660, 868)) for _ in range(34)]; return finish(pen)
def p_campo():
    """the training ground under the wall of New Carthage: beaten earth, posts, the sea with ships"""
    pen = Pen(); S = cam_of("campo20"); S.foot = 0; S.haze = 420; flatcam(S, "campo20"); hz = S.hz; hills(pen, hz, 2171, ((-6, 56, (182, 172, 146)),)); sea(pen, hz + 2, hz + 130, (100, 168, 186), (66, 134, 160), seed=2172, n=150); r = random.Random(8)
    for x, s in ((210, 70), (420, 54), (600, 44)): y = hz + 60; pen.poly([(x - s, y - 12), (x + s, y - 12), (x + s * .8, y + 10), (x - s * .8, y + 10)], fill=(150, 96, 62), outline=OUT, w=2.6); pen.line([(x, y - 12), (x, y - s * 1.3)], OUT, 4); pen.poly([(x - s * .6, y - s * 1.2), (x + s * .6, y - s * 1.2), (x + s * .5, y - s * .4), (x - s * .5, y - s * .4)], fill=(238, 224, 192), outline=OUT, w=2.4)
    S.poly([(-70, 0, 26), (70, 0, 26), (70, 0, -24), (-70, 0, -24)], (212, 186, 134), 1, lit=1, flat=True, bias=30); S.wall((1, 0, 26), (40, 0, 19), 5.6, col=(216, 196, 156), seed=81, step=6, joints=18); [S.tower(x, 0, z, 2.1, 7.6, col=(214, 192, 152), seed=int(x) + 3) for x, z in ((1, 26), (13, 23.8), (25, 21.6))]; casas3(S, [(6 + i * 5, 33, 4.6, 4, 7.4 + (i % 3)) for i in range(7)], 1)
    for x, z in ((-13, 12), (-9.5, 15), (-16, 16), (13, 12), (16.5, 9)): S.box(V(x, 0, z), X_, Z_, .13, 1.9, .13, (150, 106, 66))
    S.paint(pen); [pen.line([(x, y), (x + r.uniform(20, 70), y + r.uniform(-3, 3))], (190, 162, 112), 3) for x, y in [(r.uniform(0, W), r.uniform(640, H)) for _ in range(120)]]; return finish(pen)
def p_zama():
    """the plain of Zama, 202 BC: red earth, dry mountains, a few palms and prickly bushes"""
    pen = Pen(); hz = 440; reg("zama20", hz, .82); hills(pen, hz, 2181, ((-40, 130, (190, 160, 140)), (-16, 80, (200, 160, 118)), (-2, 34, (210, 172, 116)))); land(pen, hz + 4, H + 20, (222, 178, 112), (196, 144, 86), seed=2182, n=380, kind="dirt"); r = random.Random(9); [bush(pen, r.uniform(0, W), y, 7 + (y - hz) * .06, (150, 144, 80), i) for i, y in enumerate(sorted(r.uniform(466, 620) for _ in range(40)))]; stones(pen, 560, H, 70, 2183, (190, 146, 104))
    for x, y, s in ((120, 540, 150), (190, 550, 120), (1790, 545, 160), (1720, 540, 120)): pen.line([(x, y), (x + 5, y - s * .5), (x + 2, y - s)], OUT, 13); pen.line([(x, y), (x + 5, y - s * .5), (x + 2, y - s)], (150, 112, 72), 8); [pen.line([(x + 2, y - s), (x + 2 + s * .22 * math.cos(a), y - s - s * .20 * math.sin(a) - 6), (x + 2 + s * .42 * math.cos(a), y - s - s * .20 * math.sin(a) + s * .12)], (104, 128, 66), 6) for a in np.linspace(-.3, 3.44, 9)]
    return finish(pen)
def p_numancia():
    """Numantia, 133 BC: the town on its hill in cold light, Scipio's wall with towers and palisade around it, the Duero"""
    pen = Pen(); hz = 440; reg("numancia20", hz, .82); moncayo(pen, 260, hz + 6, 420, 150); hills(pen, hz, 2191, ((-14, 56, (170, 172, 160)),)); land(pen, hz + 4, 600, (180, 168, 118), (168, 156, 106), seed=2192, n=100); M = lambda x: 520 - 250 * math.exp(-((x - 980) / 470) ** 4); xs = range(-40, W + 60, 30); pen.poly([(x, M(x)) for x in xs] + [(W + 40, 620), (-40, 620)], fill=(184, 168, 116), outline=OUT, w=4); [casa_ctb(pen, 600 + i * 84, 312 + (i % 2) * 12, 74, i) for i in range(10)]; [casa_ctb(pen, 570 + i * 88, 372 + (i % 2) * 10, 84, i + 5) for i in range(11)]; muro_seco(pen, 500, 1470, 428, 66, 12, (172, 160, 140)); pen.poly([(930, 430), (930, 376), (1020, 376), (1020, 430)], fill=(90, 62, 46), outline=OUT, w=3)
    land(pen, 560, H + 20, (176, 164, 110), (150, 138, 88), seed=2193, n=240); c = (196, 176, 140); pen.poly([(-40, 640), (-40, 572), (W + 40, 572), (W + 40, 640)], fill=c, outline=OUT, w=4); [pen.line([(x + (j % 2) * 30, 588 + j * 18), (x + 52 + (j % 2) * 30, 588 + j * 18)], sh(c, .78), 2) for j in range(3) for x in range(-40, W, 62)]; [pen.poly([(x, 574), (x, 546), (x + 7, 536), (x + 14, 546), (x + 14, 574)], fill=(150, 108, 68), outline=OUT, w=2) for x in range(-30, W + 30, 21)]
    for x in (130, 560, 1360, 1790): pen.poly([(x - 52, 646), (x - 46, 470), (x + 46, 470), (x + 52, 646)], fill=(166, 120, 76), outline=OUT, w=4); [pen.line([(x - 48, y), (x + 48, y - 40)], (120, 82, 52), 5) for y in (636, 580, 530)]; pen.poly([(x - 58, 474), (x - 58, 440), (x + 58, 440), (x + 58, 474)], fill=(182, 136, 88), outline=OUT, w=4)
    pen.poly([(-40, 646), (W + 40, 646), (W + 40, 690), (-40, 690)], fill=(96, 72, 54), outline=OUT, w=3.4); stones(pen, 720, H, 50, 2194, (170, 158, 136)); return finish(pen)
def p_anio():
    """the wooden bridge over the Anio, 361 BC: early Rome's country, willows, the Gauls' side beyond"""
    pen = Pen(); hz = 420; reg("anio20", hz, .82); hills(pen, hz, 2201, ((-30, 100, (168, 178, 176)), (-8, 56, (150, 164, 118)))); land(pen, hz + 4, 610, (154, 166, 98), (140, 152, 86), seed=2202, n=120); r = random.Random(10); [oak(pen, x, 480, r.uniform(30, 60), (104, 128, 74)) for x in range(-10, W + 40, 70)]; [tienda(pen, x, 520, 56, (170, 130, 90), int(x)) for x in (240, 330, 1560, 1660)]; agua(pen, 596, 830, 2203, (126, 168, 176), (74, 124, 138), 200, refl=(110, 124, 78)); [aliso(pen, x, 600, s, int(x)) for x, s in ((90, 240), (240, 180), (1690, 190), (1840, 250))]
    orilla(pen, lambda x: 816 + 12 * math.sin(x * .006), H + 40, (150, 158, 92)); land(pen, 850, H + 20, (150, 158, 92), (128, 140, 74), seed=2204, n=160); [juncos(pen, x, 830, s, int(x)) for x, s in ((60, 100), (170, 80), (1780, 90), (1880, 110))]
    pen.poly([(700, 590), (1220, 590), (1620, H + 20), (300, H + 20)], fill=(176, 130, 82), outline=OUT, w=5)
    for i in range(17): v = (i / 16) ** 1.5; y = 590 + (H + 10 - 590) * v; a, b = lerp(700, 300, v), lerp(1220, 1620, v); pen.line([(a, y), (b, y)], (122, 84, 52), 2.4 + 3 * v)
    for s in (0, 1):
        for i in range(6): v = (i / 5) ** 1.5; y = 590 + 440 * v; x = lerp(700, 330, v) if s == 0 else lerp(1220, 1590, v); h_ = 60 + 130 * v; pen.line([(x, y), (x, y - h_)], OUT, 12 + 12 * v); pen.line([(x, y), (x, y - h_)], (150, 106, 66), 7 + 9 * v)
        pen.line([(700, 536), (330, 850)] if s == 0 else [(1220, 536), (1590, 850)], OUT, 15); pen.line([(700, 536), (330, 850)] if s == 0 else [(1220, 536), (1590, 850)], (166, 120, 76), 10)
    return finish(pen)
def zanja(pen, x0, x1, y0, y1, c, seed=1):
    """an excavation square with strings, layers, tools"""
    pen.poly([(x0 + 60, y0), (x1 - 60, y0), (x1, y1), (x0, y1)], fill=sh(c, .86), outline=OUT, w=4); pen.poly([(x0 + 60, y0), (x1 - 60, y0), (x1 - 84, y0 + 40), (x0 + 84, y0 + 40)], fill=sh(c, .6), outline=OUT, w=3); pen.line([(x0 + 72, y0 + 18), (x1 - 72, y0 + 18)], sh(c, .8), 5); P = [(x0 + 50, y0 - 10), (x1 - 50, y0 - 10), (x1 + 16, y1 + 14), (x0 - 16, y1 + 14)]; pen.line(P + P[:1], (240, 240, 232), 3); [(pen.line([(x, y + 8), (x, y - 26)], OUT, 9), pen.line([(x, y + 8), (x, y - 26)], (206, 60, 50), 5)) for x, y in P]; stones(pen, y0 + 50, y1 - 8, 26, seed, sh(c, 1.08), x0 + 80, x1 - 80)
def p_smihel():
    """Šmihel, Slovenia: green wooded hills, the prehistoric hillfort, a square of excavation"""
    pen = Pen(); hz = 430; reg("smihel20", hz, .82); hills(pen, hz, 2211, ((-50, 170, (150, 170, 178)), (-22, 110, (118, 148, 122)), (-2, 64, (100, 136, 88)))); land(pen, hz + 6, H + 20, (136, 166, 88), (112, 144, 70), seed=2212, n=420); r = random.Random(11); [oak(pen, x + r.uniform(-12, 12), 500 + abs(x - 960) * .05, r.uniform(60, 110), (84, 118, 66)) for x in list(range(-10, 560, 66)) + list(range(1360, W + 40, 66))]; pen.poly([(1056, 448), (1056, 404), (1190, 404), (1190, 448)], fill=(240, 232, 214), outline=OUT, w=3); pen.poly([(1050, 406), (1072, 372), (1180, 372), (1200, 406)], fill=(186, 100, 70), outline=OUT, w=3); pen.poly([(1000, 448), (1000, 380), (1060, 380), (1060, 448)], fill=(244, 238, 224), outline=OUT, w=3); pen.poly([(1000, 380), (1016, 300), (1030, 270), (1044, 300), (1060, 380)], fill=(190, 96, 66), outline=OUT, w=3); zanja(pen, 420, 1500, 640, 960, (168, 124, 82), 2213); return finish(pen)
def p_delos():
    """Delos: white bare island, broken columns, the marble lions, the blue Aegean"""
    pen = Pen(); hz = 420; reg("delos20", hz, .82); sea(pen, hz, 580, (70, 150, 190), (44, 112, 160), seed=2221, n=170); ridge(pen, hz + 2, 60, (176, 168, 160), seed=2222, bottom=hz + 6, x0=1100, outline=mix(OUT, HAZE, .5), w=2); land(pen, 560, H + 20, (214, 198, 156), (194, 176, 130), seed=2223, n=240, kind="dirt"); L = (242, 236, 222)
    for x, y, s, k in ((220, 660, 300, 1), (340, 640, 260, 1), (450, 626, 230, .55), (1480, 636, 250, .4), (1600, 650, 290, 1), (1730, 670, 330, 1)):
        pen.poly([(x - s * .08, y), (x - s * .07, y - s * k), (x + s * .07, y - s * k), (x + s * .08, y)], fill=L, outline=OUT, w=3.4); [pen.line([(x + a * s, y - 4), (x + a * s * .9, y - s * k + 4)], (206, 196, 176), 2.4) for a in (-.04, 0, .04)]; (pen.poly([(x - s * .11, y - s * k), (x + s * .11, y - s * k), (x + s * .11, y - s * k - 16), (x - s * .11, y - s * k - 16)], fill=L, outline=OUT, w=3) if k == 1 else None); pen.poly([(x - s * .12, y + 12), (x - s * .12, y), (x + s * .12, y), (x + s * .12, y + 12)], fill=sh(L, .92), outline=OUT, w=3)
    for i, x in enumerate((760, 880, 1000, 1120)): y = 612; pen.poly([(x - 34, y), (x - 34, y - 30), (x + 34, y - 30), (x + 34, y)], fill=sh(L, .9), outline=OUT, w=3); Q = lambda *p: [(x + u, y - 30 - v) for u, v in p]; pen.poly(Q((30, 0), (34, 26), (18, 62), (2, 84), (-14, 84), (-16, 40), (-18, 0)), fill=L, outline=OUT, w=3); pen.poly(Q((-18, 0), (-20, 50), (-8, 50), (-6, 0)), fill=sh(L, 1.03), outline=OUT, w=2.6); pen.ellipse(x - 12, y - 122, 20, 19, fill=L, outline=OUT, w=3); pen.poly(Q((-26, 90), (-40, 88), (-40, 76), (-24, 74)), fill=L, outline=OUT, w=2.6); pen.ellipse(x - 2, y - 138, 5, 6, fill=L, outline=OUT, w=2); pen.ellipse(x - 18, y - 124, 2.4, 2.4, fill=OUT, outline=None, w=0)
    zanja(pen, 560, 1380, 720, 960, (206, 178, 130), 2224); return finish(pen)
def p_alfaro():
    """Alfaro, La Rioja: vineyards over the Ebro, the dig beside them"""
    pen = Pen(); hz = 430; reg("alfaro20", hz, .82); moncayo(pen, 1500, hz + 4, 420, 150); hills(pen, hz, 2231, ((-10, 44, (184, 172, 130)),)); land(pen, hz + 4, H + 20, (200, 172, 112), (180, 146, 90), seed=2232, n=200); P = [(-40, 490), (400, 480), (900, 494), (1400, 480), (W + 40, 492)]; pen.line(P, OUT, 24); pen.line(P, (120, 168, 184), 17); r = random.Random(12); [poplar(pen, x, 484, r.uniform(50, 80), (126, 146, 82)) for x in range(0, W, 84)]
    for s in (-1, 1):
        for j in range(7):
            for i in range(9): v = (i / 8) ** 1.4; x = 960 + s * lerp(250 + j * 46, 640 + j * 190, v); y = lerp(520, 1040, v); q = 11 + 26 * v; (pen.ellipse(x, y - q * .7, q, q * .72, fill=((112, 140, 66), (134, 150, 70), (150, 130, 60))[(i + j) % 3], outline=OUT, w=1.6 + v), pen.line([(x, y), (x, y - q * .3)], (110, 76, 50), 3 + 3 * v)) if -40 < x < W + 40 else None
    zanja(pen, 520, 1400, 680, 960, (190, 142, 92), 2233); return finish(pen)


# ------------------------------------------------------------------ interiors
def espada_pared(S, x, y, z, L=1.4, horiz=False, col=(196, 202, 212)):
    q = (lambda u, v: (x + u, y + v, z)) if horiz else (lambda u, v: (x + v, y - u, z)); S.poly([q(0, -.05), q(L * .7, -.05), q(L, 0), q(L * .7, .05), q(0, .05)], col, 1, lit=1, bias=-3); S.poly([q(-.03, -.13), q(.03, -.13), q(.03, .13), q(-.03, .13)], (120, 124, 134), .8, lit=1, bias=-4); S.poly([q(-.30, -.03), q(0, -.03), q(0, .03), q(-.30, .03)], (120, 78, 50), .8, lit=1, bias=-4)
def hogar(S, x, z, w=1.7):
    S.box(V(x, 0, z), X_, Z_, w, 1.1, .8, (138, 124, 110)); S.poly([(x - w * .8, 1.1, z - .7), (x + w * .8, 1.1, z - .7), (x + w * .8, 1.35, z - .5), (x - w * .8, 1.35, z - .5)], (240, 110, 44), .8, lit=1, bias=-4); [S.poly([(x + a - .22, 1.3, z - .6), (x + a + .22, 1.3, z - .6), (x + a + .04, 1.3 + h_, z - .6)], c, 0, lit=1, bias=-5 - k * .1) for k, (f, c) in enumerate(((1, (246, 140, 56)), (.55, (255, 222, 130)))) for a, h_ in [(-.9 * w * .8 + i * w * .32, (.7 + .25 * (i % 3)) * f) for i in range(6)]]; S.poly([(x - w, 3.0, z - .5), (x + w, 3.0, z - .5), (x + w * .5, 5.4, z), (x - w * .5, 5.4, z)], (112, 98, 88), 1.4, lit=1, bias=-3)
def f_fragua(S, pen):
    """a Celtiberian smithy: thatch and beams, hearth, swords and scabbards on the wall, a tub, pots"""
    z = 8.8; [S.box(V(0, 4.1 + .1 * (i % 2), 1 + i * 1.6), X_, Z_, 6, .16, .12, (110, 74, 48)) for i in range(5)]; hogar(S, -2.7, 7.8, 1.3); [espada_pared(S, x, 3.3, z, 1.5) for x in (.2, .75, 1.3, 1.85)]; S.poly([(-.1, 3.5, z), (2.2, 3.5, z), (2.2, 3.62, z), (-.1, 3.62, z)], (120, 80, 50), 1, lit=1, bias=-2); S.box(V(3.4, 0, 7.4), X_, Z_, .9, 1.0, .7, (146, 102, 64)); [S.box(V(3.0 + .3 * i, 1.0, 7.3), X_, Z_, .1, .16 + .05 * i, .1, (150, 90, 62)) for i in range(4)]; r = random.Random(3); [S.poly([(x, .02, q), (x + .3, .02, q + .05), (x + .26, .02, q + .2), (x + .02, .02, q + .16)], (70, 60, 58), .3, lit=1, bias=4, flat=True) for x, q in [(r.uniform(-4, 3.6), r.uniform(1, 8)) for _ in range(50)]]
def f_taller(S, pen):
    """the great workshop of New Carthage: three hearths in a row, racks full of swords, columns, windows on the harbour"""
    z = 11.0; [hogar(S, x, 9.8, 1.15) for x in (-4.6, 0, 4.6)]; [S.poly([(x - .8, 2.3, z), (x + .8, 2.3, z), (x + .8, 4.6, z), (x - .8, 4.6, z)], (150, 196, 210), 1.4, lit=1, bias=-1) for x in (-2.3, 2.3)]; [S.poly([(x - .8, 2.3, z), (x + .8, 2.3, z), (x + .8, 3.1, z), (x - .8, 3.1, z)], (78, 140, 164), 0, lit=1, bias=-2) for x in (-2.3, 2.3)]
    for s in (-1, 1):
        for q in (3.4, 6.6): S.box(V(s * 6.0, 0, q), X_, Z_, .35, 1.7, 1.3, (140, 96, 60)); [S.poly([(s * 5.6, 1.62, q + a), (s * 5.6, 1.62, q + a + .10), (s * 5.6, .55, q + a + .09), (s * 5.6, .3, q + a + .05), (s * 5.6, .55, q + a + .01)], (200, 206, 214), .8, lit=1, bias=-3) for a in np.linspace(-1.1, 1.0, 8)]
def f_suda(S, pen):
    """Constantinople, 10th century: round arches, gold ground with a cross-free ornament, shelves of codices, a window on the city"""
    z = 9.0; S.poly([(-1.3, 1.5, z)] + [(1.3 * math.cos(q), 3.4 + 1.3 * math.sin(q), z) for q in np.linspace(3.1416, 0, 12)][:0] + [(1.3, 1.5, z)] + [(1.3 * math.cos(q), 3.4 + 1.1 * math.sin(q), z) for q in np.linspace(0, 3.1416, 12)], (170, 206, 222), 1.6, lit=1, bias=-1); S.poly([(-1.3, 1.5, z), (1.3, 1.5, z), (1.3, 2.1, z), (-1.3, 2.1, z)], (196, 160, 116), .8, lit=1, bias=-2); S.poly([(.7 * math.cos(q), 2.1 + .8 * math.sin(q), z) for q in np.linspace(0, 3.1416, 10)], (176, 150, 128), 1, lit=1, bias=-3)
    for s in (-1, 1):
        S.box(V(s * 3.4, 0, 8.4), X_, Z_, 1.5, 4.2, .4, (126, 84, 54)); [S.box(V(s * 3.4 - 1.25 + i * .28, .3 + j * .95, 8.0), X_, Z_, .11, .58 + .06 * (i % 3), .1, ((130, 46, 42), (84, 60, 46), (60, 80, 92), (176, 130, 70))[(i * 3 + j) % 4], line=.7) for i in range(10) for j in range(4)]
    [S.poly([(x, 4.55, z), (x + .3, 4.72, z), (x + .6, 4.55, z), (x + .3, 4.38, z)], GOLD if i % 2 else (60, 100, 130), .8, lit=1, bias=-1) for i, x in enumerate(np.arange(-4.8, 4.8, .62))]
def f_museo(S, pen):
    """a room of a museum today: glass cases with corroded swords, a map, soft lamps"""
    z = 9.4; OX = (150, 118, 92)
    for x in (-3.3, 3.3): S.box(V(x, 0, 8.6), X_, Z_, 1.7, .9, .5, (236, 232, 222)); S.poly([(x - 1.7, .9, 8.1), (x + 1.7, .9, 8.1), (x + 1.7, 3.6, 8.1), (x - 1.7, 3.6, 8.1)], (206, 226, 230), 1.2, lit=1, bias=-1); [espada_pared(S, x - .9 + .3 * (k % 2), 1.45 + k * .55, 8.05, 1.6 - .1 * k, True, sh(OX, .95 + .06 * k)) for k in range(4)]
    S.poly([(-1.1, 1.3, z), (1.1, 1.3, z), (1.1, 3.6, z), (-1.1, 3.6, z)], (232, 220, 190), 1.4, lit=1, bias=-1); S.poly([(-.8, 1.7, z), (-.1, 1.5, z), (.5, 1.8, z), (.8, 2.6, z), (.6, 3.2, z), (-.7, 3.2, z), (-.9, 2.5, z)], (206, 186, 132), .8, lit=1, bias=-2); S.poly([(-.1, 2.6, z), (.35, 2.7, z), (.3, 3.0, z), (-.15, 2.9, z)], (160, 60, 60), .6, lit=1, bias=-3)
IND = {"fragua20": room("fragua20", hall("fragua20", (178, 144, 104), ((142, 118, 92), (128, 104, 82)), w=8.6, h=4.6, d=16, ceil=(150, 120, 74), seed=2241, deco="none", dais=False, win=False), f_fragua),
       "taller20": room("taller20", hall("taller20", (222, 196, 152), ((190, 164, 124), (176, 148, 108)), w=12.0, h=6.2, d=20, ceil=(130, 92, 60), seed=2242, deco="none", dais=False, win=False), f_taller),
       "suda20": room("suda20", hall("suda20", (206, 170, 120), ((176, 84, 66), (214, 190, 150)), w=9.0, h=5.0, d=17, ceil=(120, 80, 56), seed=2243, deco="none", dais=False, win=False), f_suda),
       "museo20": room("museo20", hall("museo20", (214, 210, 198), ((168, 128, 90), (156, 116, 80)), w=11.0, h=5.0, d=17.4, ceil=(236, 234, 228), seed=2244, deco="none", dais=False, win=False), f_museo)}
def p_estudio20():
    """the study: the map of the sword's Hispania behind the presenter, three swords of the chapter hanging under it"""
    import espada20 as E
    pen = Pen(); im = W12.p_estudio().copy(); reg("estudio20", 470, .98); im.paste(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps", "ib20.png")).convert("RGB").resize((792, 446), Image.LANCZOS), (564, 96)); q = Image.new("RGB", im.size); pen.img.paste(im.resize(pen.img.size, Image.LANCZOS).convert(pen.img.mode), (0, 0)); [E.espada2(pen, x, y, 2.6, k) for x, y, k in ((630, 584, "xifos"), (840, 584, "hispana"), (1100, 584, "gala"))]; r = pen.result().convert("RGB"); return r
def table(): return {"mace20": p_mace, "po20": p_po, "meseta20": p_meseta, "bilbilis20": p_bilbilis, "cannas20": p_cannas, "cnova20": p_cnova, "forjas20": p_forjas, "campo20": p_campo, "zama20": p_zama, "numancia20": p_numancia, "anio20": p_anio, "smihel20": p_smihel, "delos20": p_delos, "alfaro20": p_alfaro}


def register(BG, plate, over_sky):
    import json
    cd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plates")
    def keep(fn, n):
        def f(): r = fn(); json.dump(CAM12[n], open(os.path.join(cd, "cam_" + n + ".json"), "w")); return r
        return f
    for n, f in table().items(): BG[n] = over_sky("day", n + "_A", keep(f, n))
    for n, f in dict(IND, estudio20=p_estudio20).items(): BG[n] = (lambda n, f: (lambda t: plate(n, f)))(n, keep(f, n))
