# -*- coding: utf-8 -*-
"""v21 places of EP021 «El pilum»: the hill near Bibracte seen from the Helvetian side (Romans above) and from the Roman side (the valley below, wagons), 58 BC; a hill of Latium (350 BC); Saguntum on its ridge and the breach
in its wall (219 BC); the rough valley with rocks and brushwood of Silanus (207 BC); Cicero's winter camp from inside and from outside, snow (54 BC); the dusty plain of Vercellae under the Alps (101 BC); an Iberian cemetery;
the dig before Numantia, a smith's yard for the tests and his workshop (today); the study with the map of the pilum"""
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
from world20 import tienda, casa_ctb, moncayo, zanja, hogar
from rig3 import V
from fig3 import GOLD, WHITE, RED


def carro(pen, x, y, s, c=(170, 124, 78), toldo=(214, 200, 168)):
    """a Helvetian wagon: planks, spoked wheels, a hoop cover"""
    pen.poly([(x - s, y - s * .42), (x + s, y - s * .42), (x + s * .92, y - s * .74), (x - s * .92, y - s * .74)], fill=c, outline=OUT, w=2 + s * .012); [pen.line([(x - s * .95, y - s * q), (x + s * .95, y - s * q)], sh(c, .7), 1.5 + s * .008) for q in (.52, .63)]
    if toldo: pen.poly([(x - s * .86, y - s * .74), (x - s * .80, y - s * 1.20), (x - s * .4, y - s * 1.36), (x + s * .4, y - s * 1.36), (x + s * .80, y - s * 1.20), (x + s * .86, y - s * .74)], fill=toldo, outline=OUT, w=2 + s * .012); [pen.line([(x + a * s, y - s * .76), (x + a * s * .94, y - s * 1.32)], sh(toldo, .8), 2) for a in (-.4, 0, .4)]
    for a in (-.58, .58): cx, cy, r = x + a * s, y - s * .30, s * .30; pen.ellipse(cx, cy, r, r, fill=None, outline=OUT, w=s * .10 + 2); pen.ellipse(cx, cy, r, r, fill=None, outline=(140, 98, 60), w=s * .07); [pen.line([(cx, cy), (cx + r * math.cos(q), cy + r * math.sin(q))], (120, 82, 50), 2 + s * .02) for q in np.linspace(0, 6.28, 9)]; pen.ellipse(cx, cy, r * .2, r * .2, fill=(90, 62, 44), outline=OUT, w=2)
def p_ladera():
    """from below: the long slope that climbs to the Roman line; the top of the hill with its earth work and the baggage"""
    pen = Pen(); hz = 372; reg("ladera21", hz, .82); hills(pen, hz + 40, 2301, ((-60, 90, (150, 172, 170)), (-24, 70, (132, 158, 128)))); M = lambda x: 330 + 170 * ((x - 960) / 1150) ** 2 + 8 * math.sin(x * .012); xs = range(-40, W + 60, 20); pen.poly([(-60, H + 40)] + [(x, M(x)) for x in xs] + [(W + 60, H + 40)], fill=(164, 176, 98), outline=OUT, w=4)
    land(pen, 470, H + 20, (166, 178, 98), (136, 152, 76), seed=2302, n=460); pen.poly([(x, M(x) + 1) for x in xs] + [(x, 500) for x in xs][::-1], fill=(170, 182, 104), outline=None, w=0); r = random.Random(21); [oak(pen, x, M(x) + 8, r.uniform(26, 52), (96, 124, 70)) for x in list(range(0, 460, 52)) + list(range(1470, W + 20, 54))]
    [pen.line([(x, M(x) + 6 + q), (x + 60, M(x + 60) + 6 + q)], (136, 104, 66), 6 - q * .4) for x in range(620, 1300, 60) for q in (0, 7)]; [pen.line([(x, M(x) + 6), (x, M(x) - 22)], (120, 84, 54), 5) for x in range(620, 1310, 20)]
    [tuft(pen, r.uniform(0, W), y, 1.0) for y in [r.uniform(520, H) for _ in range(60)]]; [pen.line([(r.uniform(0, W - 200), y), (r.uniform(0, W), y - r.uniform(4, 16))], (150, 162, 86), 3) for y in np.linspace(520, 1000, 15)]; return finish(pen)
def p_valle():
    """from above: the grass falls away, the valley with the river, the ring of wagons, woods, the town of the Aedui on its mount far off"""
    pen = Pen(); hz = 360; reg("valle21", hz, .82); hills(pen, hz, 2311, ((-90, 150, (158, 176, 182)), (-40, 100, (134, 160, 138)), (-8, 60, (120, 148, 104)))); pen.poly([(420, 300), (520, 262), (700, 252), (800, 268), (880, 304)], fill=(150, 168, 140), outline=mix(OUT, HAZE, .4), w=2.4); [pen.poly([(x, 262), (x, 250), (x + 12, 242), (x + 24, 250), (x + 24, 262)], fill=(206, 182, 130), outline=mix(OUT, HAZE, .3), w=1.6) for x in range(540, 760, 26)]
    land(pen, hz + 4, 704, (168, 182, 106), (152, 168, 90), seed=2312, n=200); P = [(-40, 470), (300, 456), (640, 474), (1000, 452), (1400, 470), (W + 40, 448)]; pen.line(P, OUT, 20); pen.line(P, (128, 172, 186), 14); r = random.Random(22); [oak(pen, x, 446 + r.uniform(-14, 30), r.uniform(18, 34), (92, 122, 74)) for x in range(-10, W + 40, 44)]
    [carro(pen, 1230 + 250 * math.cos(a), 556 + 34 * math.sin(a), 32, toldo=((214, 200, 168), (196, 170, 130), None)[i % 3]) for i, a in enumerate(sorted(np.linspace(0, 6.0, 15), key=math.sin))]; pen.poly([(-60, 690), (400, 640), (960, 626), (1500, 640), (W + 60, 684), (W + 60, H + 40), (-60, H + 40)], fill=(158, 172, 92), outline=OUT, w=4); land(pen, 690, H + 20, (160, 174, 92), (132, 148, 72), seed=2313, n=320)
    [tuft(pen, r.uniform(0, W), y, 1.3) for y in [r.uniform(700, H) for _ in range(70)]]; return finish(pen)
def p_lacio():
    """a hill of Latium, 350 BC: oaks, olive trees, the first rampart of an unfinished camp, the Alban hills"""
    pen = Pen(); hz = 400; reg("lacio21", hz, .82); hills(pen, hz, 2321, ((-70, 130, (168, 176, 178)), (-20, 76, (160, 164, 116)))); land(pen, hz + 4, H + 20, (200, 184, 112), (170, 154, 86), seed=2322, n=420); r = random.Random(23); [olivo(pen, x, y, s, i) if False else oak(pen, x, y, s, (104, 122, 70)) for i, (x, y, s) in enumerate(((80, 520, 90), (260, 480, 60), (1640, 480, 64), (1840, 530, 96), (1500, 456, 40), (430, 452, 36)))]
    pen.poly([(560, 486), (640, 448), (1290, 448), (1370, 486)], fill=(176, 142, 92), outline=OUT, w=3.4); [pen.line([(x, 452), (x, 418 - 6 * (i % 2))], OUT, 9) for i, x in enumerate(range(650, 1100, 22))]; [pen.line([(x, 452), (x, 419 - 6 * (i % 2))], (166, 122, 76), 5) for i, x in enumerate(range(650, 1100, 22))]; [tienda(pen, x, 446, 44, (222, 206, 170), i) for i, x in enumerate((1130, 1200, 1260))]; stones(pen, 640, H, 30, 2324, (186, 170, 134)); return finish(pen)
def muralla(pen, xs, y, h, c, seed=1, rota=None):
    """a wall of big stones with towers; rota = (x0, x1) fallen part"""
    r = random.Random(seed); x0, x1 = xs
    for x in range(x0, x1, 46):
        k = 1.0
        if rota and rota[0] < x < rota[1]: q = min(x - rota[0], rota[1] - x) / max(1, (rota[1] - rota[0]) / 2); k = max(.12, 1 - q * 1.5) * r.uniform(.8, 1.1)
        t_ = y - h * k; pen.poly([(x, y + 6), (x, t_), (x + 47, t_ + r.uniform(-6, 6) * (k < 1)), (x + 47, y + 6)], fill=c, outline=OUT, w=2.4); [pen.line([(x + (j % 2) * 18, y - j * 20), (x + 46, y - j * 20)], sh(c, .76), 2) for j in range(1, int(h * k / 20))]; [pen.line([(x + 12 + (j % 2) * 18, y - j * 20), (x + 12 + (j % 2) * 18, y - j * 20 - 20)], sh(c, .76), 2) for j in range(1, int(h * k / 20))]
        if k == 1.0: pen.poly([(x + 8, t_ + 2), (x + 8, t_ - 16), (x + 32, t_ - 16), (x + 32, t_ + 2)], fill=c, outline=OUT, w=2.2)
def torre(pen, x, y, w, h, c, rota=False):
    P = [(x - w, y + 8), (x - w * .94, y - h), (x + w * .94, y - h), (x + w, y + 8)] if not rota else [(x - w, y + 8), (x - w * .96, y - h * .44), (x - w * .4, y - h * .30), (x, y - h * .50), (x + w * .5, y - h * .22), (x + w, y - h * .12), (x + w, y + 8)]; pen.poly(P, fill=sh(c, 1.03), outline=OUT, w=4); [pen.line([(x - w * .9, y - j * 24), (x + w * .9, y - j * 24)], sh(c, .78), 2) for j in range(1, int(h * (.22 if rota else 1) / 24))]
    if not rota: [pen.poly([(x + q * w - w * .16, y - h + 2), (x + q * w - w * .16, y - h - 20), (x + q * w + w * .16, y - h - 20), (x + q * w + w * .16, y - h + 2)], fill=c, outline=OUT, w=2.6) for q in (-.76, -.25, .25, .76)]; pen.poly([(x - 9, y - h * .56), (x - 9, y - h * .72), (x + 9, y - h * .72), (x + 9, y - h * .56)], fill=(70, 52, 44), outline=OUT, w=2)
def p_sagunto():
    """Saguntum on its long ridge a mile from the sea, 219 BC: walls, towers, terraces; the camp of Hannibal below, siege sheds"""
    pen = Pen(); hz = 430; reg("sagunto21", hz, .82); sea(pen, hz - 8, hz + 30, (90, 162, 186), (76, 146, 174), seed=2331, n=50); hills(pen, hz, 2332, ((-30, 80, (186, 178, 160)),)); C_ = (214, 190, 146); M = lambda x: 590 - 250 * math.exp(-((x - 900) / 520) ** 4) - 24 * math.sin(x * .008); xs = range(-40, W + 60, 20); land(pen, hz + 26, 620, (196, 180, 118), (182, 164, 104), seed=2333, n=120); pen.poly([(x, M(x)) for x in xs] + [(W + 60, 660), (-60, 660)], fill=(196, 172, 118), outline=OUT, w=4); r = random.Random(24)
    for k in range(4): [pen.poly([(x - 20, M(x) + 20 + k * 26), (x - 20, M(x) - 8 + k * 26), (x + 20, M(x) - 8 + k * 26), (x + 20, M(x) + 20 + k * 26)], fill=((240, 222, 184), (222, 190, 142), (232, 206, 164))[(int(x) + k) % 3], outline=OUT, w=2) for x in np.arange(500 + k * 12, 1300, 52) + np.array([r.uniform(-8, 8) for _ in np.arange(500 + k * 12, 1300, 52)])]
    pen.poly([(860, 336), (860, 290), (960, 290), (960, 336)], fill=(238, 222, 188), outline=OUT, w=3); pen.poly([(846, 292), (910, 262), (974, 292)], fill=(196, 110, 74), outline=OUT, w=3)
    for i, x in enumerate(range(390, 1420, 46)): y = M(x) + 150 * math.exp(-((x - 900) / 560) ** 6) + 14; pen.poly([(x, y + 4), (x, y - 56), (x + 47, y - 56), (x + 47, y + 4)], fill=C_, outline=OUT, w=2.4); [pen.line([(x, y - j * 18), (x + 46, y - j * 18)], sh(C_, .76), 2) for j in (1, 2)]; pen.poly([(x + 8, y - 54), (x + 8, y - 68), (x + 30, y - 68), (x + 30, y - 54)], fill=C_, outline=OUT, w=2)
    [torre(pen, x, M(x) + 150 * math.exp(-((x - 900) / 560) ** 6) + 16, 32, 108, C_) for x in (396, 640, 900, 1160, 1416)]; land(pen, 640, H + 20, (206, 184, 122), (176, 152, 94), seed=2334, n=260)
    [olivo(pen, x, y, s) for x, y, s in ((90, 700, 70), (230, 670, 52), (1720, 676, 56), (1860, 716, 76))]; [tienda(pen, 360 + i * 74, 690 + (i % 2) * 12, 34, ((214, 176, 120), (150, 70, 80))[i % 2], i) for i in range(5)]; [tienda(pen, 1330 + i * 74, 690 + (i % 2) * 12, 34, ((214, 176, 120), (150, 70, 80))[i % 2], i) for i in range(5)]
    return finish(pen)
def p_brecha():
    """the breach: two broken towers, the wall between them down, a slope of rubble; houses behind"""
    pen = Pen(); hz = 420; reg("brecha21", hz, .82); C_ = (212, 188, 144); hills(pen, hz, 2341, ((-40, 90, (190, 180, 158)),)); r = random.Random(25)
    for k in range(3): [pen.poly([(x - 44, 470 - k * 54), (x - 44, 410 - k * 54), (x + 44, 410 - k * 54), (x + 44, 470 - k * 54)], fill=((238, 220, 184), (220, 188, 140), (230, 204, 162))[(i + k) % 3], outline=OUT, w=3) for i, x in enumerate(range(620 + k * 40, 1340 - k * 40, 96))]
    land(pen, 470, H + 20, (206, 184, 128), (176, 150, 98), seed=2342, n=160, kind="dirt"); muralla(pen, (-40, W + 40), 590, 210, C_, 5, (470, 1450)); torre(pen, 420, 604, 104, 330, C_, True); torre(pen, 1500, 604, 104, 330, C_, True); torre(pen, 60, 606, 92, 350, C_); torre(pen, 1860, 606, 92, 350, C_)
    for _ in range(190): v = r.random() ** .8; x = 960 + r.gauss(0, 1) * lerp(260, 420, v); y = lerp(570, 720, v); s = r.uniform(14, 34) * (.7 + v * .7); a = r.uniform(-.4, .4); pen.poly([(x - s, y), (x - s * .9 + a * 8, y - s * .8), (x + s * .7, y - s * (.9 + a * .3)), (x + s, y - s * .1)], fill=sh(C_, r.uniform(.84, 1.06)), outline=OUT, w=2.6)
    [pen.line([(x, y), (x + dx, y - dy)], OUT, 15) for x, y, dx, dy in ((640, 640, 150, 60), (1240, 650, -130, 80))]; [pen.line([(x, y), (x + dx, y - dy)], (120, 82, 54), 9) for x, y, dx, dy in ((640, 640, 150, 60), (1240, 650, -130, 80))]; stones(pen, 740, H, 46, 2343, (196, 174, 134)); return finish(pen)
def p_matorral():
    """the rough valley of 207 BC: granite rocks, brushwood, holm oaks, narrow ground"""
    pen = Pen(); hz = 430; reg("matorral21", hz, .82); hills(pen, hz, 2351, ((-90, 160, (172, 176, 172)), (-30, 110, (164, 160, 122)), (-2, 60, (150, 146, 92)))); land(pen, hz + 4, H + 20, (184, 168, 112), (156, 140, 88), seed=2352, n=300); r = random.Random(26)
    for x, y, s, sd in ((150, 620, 96, 1), (420, 520, 56, 2), (700, 486, 34, 3), (1240, 490, 38, 4), (1500, 530, 62, 5), (1800, 640, 104, 6), (60, 860, 120, 7), (1890, 900, 124, 8)): berrocal(pen, x, y, s, sd)
    [alcornoque(pen, x, y, s) for x, y, s in ((290, 500, 70), (1640, 506, 76))] if False else [oak(pen, x, y, s, (88, 108, 66)) for x, y, s in ((290, 512, 76), (1640, 516, 82), (880, 470, 30), (1080, 468, 28))]; [bush(pen, r.uniform(0, W), y, 14 + (y - hz) * .07, ((112, 124, 70), (134, 130, 74), (96, 112, 66))[i % 3], i) for i, y in enumerate(sorted([r.uniform(500, 700) for _ in range(46)]))]; [bush(pen, x, y, 46, (112, 124, 70), i) for i, (x, y) in enumerate(((240, 980), (1700, 1000)))]; stones(pen, 600, H, 40, 2354, (170, 164, 148)); return finish(pen)
def nieve(pen, r, y0, y1, n=60): [pen.ellipse(r.uniform(-20, W), y, 60 + (y - y0) * .28, 6 + (y - y0) * .03, fill=(240, 244, 248, 190), outline=None, w=0) for y in sorted([r.uniform(y0, y1) for _ in range(n)])]
def empal(pen, y, h, x0=-20, x1=W + 20, c=(150, 108, 68), dx=30):
    """palisade of split logs"""
    [pen.poly([(x, y), (x, y - h + 6 * (i % 2)), (x + dx * .5, y - h - 14 + 6 * (i % 2)), (x + dx, y - h + 6 * (i % 2)), (x + dx, y)], fill=sh(c, .92 + .08 * (i % 3)), outline=OUT, w=3) for i, x in enumerate(range(x0, x1, dx))]
def p_cerco_in():
    """inside Cicero's winter camp, 54 BC: huts with snow on the thatch, the rampart with its palisade and towers behind"""
    pen = Pen(); hz = 430; reg("cerco21", hz, .82); hills(pen, hz, 2361, ((-60, 110, (176, 186, 196)), (-20, 80, (156, 168, 170)))); r = random.Random(27); [oak(pen, x, 440, r.uniform(26, 50), (120, 116, 112)) for x in range(-10, W + 30, 48)]; land(pen, 470, H + 20, (214, 216, 212), (190, 190, 180), seed=2362, n=80, kind="dirt"); pen.poly([(-40, 560), (-40, 490), (W + 40, 490), (W + 40, 560)], fill=(150, 124, 92), outline=OUT, w=4); empal(pen, 494, 78, dx=26)
    for x in (260, 960, 1660): [pen.line([(x + a, 560), (x + a * .9, 330)], OUT, 18) for a in (-62, 62)]; [pen.line([(x + a, 560), (x + a * .9, 330)], (140, 98, 62), 12) for a in (-62, 62)]; [pen.line([(x - 60, y), (x + 60, y - 52)], (120, 84, 54), 7) for y in (548, 480, 420)]; pen.poly([(x - 76, 336), (x - 76, 296), (x + 76, 296), (x + 76, 336)], fill=(164, 118, 76), outline=OUT, w=4); pen.poly([(x - 78, 298), (x + 78, 298), (x + 70, 288), (x - 70, 288)], fill=(244, 246, 250), outline=OUT, w=2)
    for x, s in ((120, 150), (470, 110), (1450, 110), (1810, 150)): pen.poly([(x - s * .6, 690), (x - s * .6, 690 - s * .4), (x + s * .6, 690 - s * .4), (x + s * .6, 690)], fill=(176, 136, 94), outline=OUT, w=4); pen.poly([(x - s * .76, 690 - s * .34), (x, 690 - s), (x + s * .76, 690 - s * .34)], fill=(190, 160, 104), outline=OUT, w=4); pen.poly([(x - s * .50, 690 - s * .56), (x, 690 - s * 1.02), (x + s * .50, 690 - s * .56), (x + s * .2, 690 - s * .66), (x - s * .1, 690 - s * .58)], fill=(246, 248, 252), outline=OUT, w=2.4)
    nieve(pen, r, 580, H, 70); return finish(pen)
def p_cerco_out():
    """outside the rampart in the snow: the ditch, the bank with the palisade, the field where the Nervii press"""
    pen = Pen(); hz = 400; reg("fuera21", hz, .82); hills(pen, hz, 2371, ((-70, 120, (178, 188, 198)), (-24, 80, (158, 170, 174)))); r = random.Random(28); [oak(pen, x, 414, r.uniform(26, 54), (122, 118, 114)) for x in range(-10, W + 30, 44)]; land(pen, 430, H + 20, (218, 220, 218), (194, 196, 190), seed=2372, n=90, kind="dirt"); pen.poly([(-40, 520), (100, 440), (W - 100, 440), (W + 40, 520)], fill=(158, 132, 98), outline=OUT, w=4); nieve(pen, r, 450, 512, 22); empal(pen, 448, 84, 90, W - 90, dx=26)
    for x in (330, 960, 1590): [pen.line([(x + a, 470), (x + a * .9, 270)], OUT, 18) for a in (-56, 56)]; [pen.line([(x + a, 470), (x + a * .9, 270)], (140, 98, 62), 12) for a in (-56, 56)]; [pen.line([(x - 54, y), (x + 54, y - 46)], (120, 84, 54), 7) for y in (440, 380, 330)]; pen.poly([(x - 70, 276), (x - 70, 238), (x + 70, 238), (x + 70, 276)], fill=(164, 118, 76), outline=OUT, w=4); pen.poly([(x - 72, 240), (x + 72, 240), (x + 64, 230), (x - 64, 230)], fill=(244, 246, 250), outline=OUT, w=2)
    pen.poly([(-40, 520), (W + 40, 520), (W + 40, 566), (-40, 566)], fill=(96, 82, 70), outline=OUT, w=4); nieve(pen, r, 580, H, 70); [tuft(pen, r.uniform(0, W), y, 1.0) for y in [r.uniform(600, H) for _ in range(40)]]; return finish(pen)
def p_vercelas():
    """the bare plain of the Raudine Fields, 101 BC: dust of July, stubble, the wall of the Alps"""
    pen = Pen(); hz = 440; reg("vercelas21", hz, .82); peaks(pen, hz - 4, 2381, 230, (166, 178, 196), (240, 244, 248), 12); hills(pen, hz, 2382, ((-6, 26, (176, 180, 140)),)); land(pen, hz + 2, H + 20, (222, 200, 128), (196, 168, 98), seed=2383, n=520); r = random.Random(29); [poplar(pen, x + r.uniform(-10, 10), 470, r.uniform(34, 60), (124, 146, 84)) for x in list(range(0, 420, 40)) + list(range(1500, W + 20, 42))]; return finish(pen)
def p_tumbas():
    """an Iberian cemetery: low stepped tombs, a stone bull, olive trees, the pit of a new grave"""
    pen = Pen(); hz = 420; reg("tumbas21", hz, .82); hills(pen, hz, 2391, ((-50, 110, (186, 176, 160)), (-10, 60, (182, 160, 108)))); land(pen, hz + 4, H + 20, (206, 178, 118), (178, 148, 92), seed=2392, n=220, kind="dirt"); C_ = (220, 200, 160)
    for x, y, s in ((250, 600, 90), (560, 530, 56), (1330, 530, 56), (1660, 610, 96)): [pen.poly([(x - s * (1 - .24 * k), y - s * .28 * k), (x - s * (1 - .24 * k), y - s * .28 * (k + 1)), (x + s * (1 - .24 * k), y - s * .28 * (k + 1)), (x + s * (1 - .24 * k), y - s * .28 * k)], fill=sh(C_, .92 + .05 * k), outline=OUT, w=3.4) for k in range(3)]
    x, y, s = 250, 524, 60; pen.poly([(x - s, y), (x - s, y - s * .7), (x - s * .5, y - s * .9), (x + s * .3, y - s * .9), (x + s * .6, y - s * 1.35), (x + s * 1.05, y - s * 1.2), (x + s * 1.1, y - s * .8), (x + s * .8, y - s * .6), (x + s * .8, y), (x + s * .5, y), (x + s * .4, y - s * .35), (x - s * .5, y - s * .35), (x - s * .6, y)], fill=sh(C_, .95), outline=OUT, w=3.4); [olivo(pen, a, b, c) for a, b, c in ((900, 480, 40), (1080, 476, 38), (60, 560, 60), (1870, 560, 64))]; stones(pen, 640, H, 40, 2394, (206, 184, 142)); return finish(pen)
def p_excava():
    """the camps before Numantia today: thin grass, foundations of stone, an open square, the Moncayo"""
    pen = Pen(); hz = 430; reg("excava21", hz, .82); moncayo(pen, 1480, hz + 6, 460, 180); hills(pen, hz, 2401, ((-12, 46, (180, 174, 140)),)); land(pen, hz + 4, H + 20, (198, 186, 128), (170, 156, 100), seed=2402, n=420); r = random.Random(30); [muro_seco(pen, a, b, y, h_, i, (190, 176, 146)) for i, (a, b, y, h_) in enumerate(((180, 560, 540, 24), (1280, 1700, 540, 24), (100, 420, 620, 32), (1470, 1840, 626, 32)))]; zanja(pen, 520, 1400, 680, 960, (182, 146, 98), 2404); return finish(pen)
def p_patio():
    """behind a smith's workshop today: a yard, a shed, grass, a fence, trees"""
    pen = Pen(); hz = 430; reg("patio21", hz, .82); hills(pen, hz, 2411, ((-24, 80, (146, 170, 140)),)); r = random.Random(31); [oak(pen, x + r.uniform(-10, 10), 446, r.uniform(40, 74), (92, 130, 76)) for x in range(-10, W + 40, 86)]; land(pen, 460, H + 20, (150, 172, 96), (122, 148, 74), seed=2412, n=460); [pen.line([(x, 500), (x, 436)], OUT, 12) for x in range(20, W, 118)]; [pen.line([(x, 500), (x, 436)], (176, 134, 88), 7) for x in range(20, W, 118)]; [(pen.line([(-20, y), (W + 20, y)], OUT, 11), pen.line([(-20, y), (W + 20, y)], (190, 148, 100), 6)) for y in (452, 482)]
    pen.poly([(60, 560), (60, 330), (420, 330), (420, 560)], fill=(176, 120, 88), outline=OUT, w=4); [pen.line([(60 + (j % 2) * 14 + i * 28, 344 + j * 18), (60 + (j % 2) * 14 + i * 28, 362 + j * 18)], (140, 90, 64), 2) for i in range(13) for j in range(12)]; [pen.line([(60, 344 + j * 18), (420, 344 + j * 18)], (140, 90, 64), 2) for j in range(12)]; pen.poly([(30, 336), (240, 240), (450, 336)], fill=(110, 104, 112), outline=OUT, w=4); pen.poly([(180, 560), (180, 400), (300, 400), (300, 560)], fill=(70, 52, 46), outline=OUT, w=4); pen.poly([(196, 560), (210, 500), (270, 500), (284, 560)], fill=(240, 130, 60), outline=None, w=0); return finish(pen)
def f_fragua(S, pen):
    """a smith's workshop today: gas hearth, anvil tools on the wall, a bench with new pila"""
    z = 9.2; hogar(S, -2.9, 8.2, 1.2); S.poly([(-3.7, 2.2, z), (-2.1, 2.2, z), (-2.4, 4.6, z), (-3.4, 4.6, z)], (92, 92, 102), 1.4, lit=1, bias=-2); S.poly([(.4, 1.9, z), (4.0, 1.9, z), (4.0, 3.7, z), (.4, 3.7, z)], (176, 140, 98), 1.2, lit=1, bias=-1)
    for i in range(6): x = .8 + i * .58; S.poly([(x - .05, 2.1, z), (x + .05, 2.1, z), (x + .05, 3.1, z), (x - .05, 3.1, z)], (134, 92, 58), .9, lit=1, bias=-2); S.poly([(x - .17, 3.05, z), (x + .17, 3.05, z), (x + .17, 3.35, z), (x - .17, 3.35, z)], (110, 114, 126), .9, lit=1, bias=-3)
    S.box(V(2.4, 0, 8.4), X_, Z_, 1.9, 1.0, .5, (150, 108, 70)); [S.poly([(.8, 1.06 + .0 * i, 8.0 + i * .2), (4.0, 1.06, 8.0 + i * .2), (4.0, 1.12, 8.0 + i * .2), (.8, 1.12, 8.0 + i * .2)], (120, 124, 134), .7, lit=1, bias=-4) for i in range(3)]; S.poly([(-5.2, 2.2, 6.0), (-5.2, 2.2, 7.6), (-5.2, 3.8, 7.6), (-5.2, 3.8, 6.0)], (176, 212, 226), 1.2, lit=1, bias=-2)
IND = {"fragua21": room("fragua21", hall("fragua21", (206, 196, 180), ((150, 146, 140), (138, 134, 130)), w=10.6, h=5.0, d=17, ceil=(176, 170, 160), seed=2421, deco="none", dais=False, win=False), f_fragua)}
def p_estudio21():
    """the study: the map of Gaul and Hispania behind the presenter, a pilum hanging under it"""
    import pilum21 as P21
    pen = Pen(); im = W12.p_estudio().copy(); reg("estudio21", 470, .98); im.paste(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps", "occ21.png")).convert("RGB").resize((792, 446), Image.LANCZOS), (564, 96)); q = Image.new("RGB", im.size); pen.img.paste(im.resize(pen.img.size, Image.LANCZOS).convert(pen.img.mode)); P21.pilum2(pen, 1080, 580, 3.7); return finish(pen)
def table(): return {"ladera21": p_ladera, "valle21": p_valle, "lacio21": p_lacio, "sagunto21": p_sagunto, "brecha21": p_brecha, "matorral21": p_matorral, "cerco21": p_cerco_in, "fuera21": p_cerco_out, "vercelas21": p_vercelas, "tumbas21": p_tumbas, "excava21": p_excava, "patio21": p_patio}


def register(BG, plate, over_sky):
    import json
    cd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plates")
    def keep(fn, n):
        def f(): r = fn(); json.dump(CAM12[n], open(os.path.join(cd, "cam_" + n + ".json"), "w")); return r
        return f
    for n, f in table().items(): BG[n] = over_sky("day", n + "_A", keep(f, n))
    for n, f in dict(IND, estudio21=p_estudio21).items(): BG[n] = (lambda n, f: (lambda t: plate(n, f)))(n, keep(f, n))
