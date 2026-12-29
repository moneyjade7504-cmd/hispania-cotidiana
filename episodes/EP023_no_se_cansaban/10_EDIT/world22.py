# -*- coding: utf-8 -*-
"""v22 places of EP022 «Los rezagados»: the road between two woods (forward and back), Galilee (AD 67), a camp that burns behind the column, a barracks gate of the Severan age, the lazy camp before Numantia (134 BC),
Palantia on its low hill over the corn plain and the stubble of the retreat (136 BC), the back gate of Atuatuca and the corn fields before it (53 BC), Carrhae's walls and beehive houses, the bare mountains of Antony's retreat (36 BC), the study"""
import math, os, random
import numpy as np
from PIL import Image
from ink import Pen, W, H, lerp, mix
from civil import OUT
import world12 as W12
from world12 import sh, sea, land, finish, reg, hall, bush, cypress, CAM12, HAZE
from world13 import poplar, oak, room
from world17 import crag, stones, tuft, peaks
from world18 import olivo, berrocal, choza, muro_seco, hills, FAR
from world19 import aliso, agua, orilla, juncos
from world20 import tienda, casa_ctb, moncayo
from world21 import empal, torre, carro
from rig3 import V


def abeto(pen, x, y, s, c=(74, 104, 74)):
    """a fir"""
    pen.poly([(x - s * .05, y), (x - s * .05, y - s * .2), (x + s * .05, y - s * .2), (x + s * .05, y)], fill=(96, 68, 48), outline=OUT, w=1.6 + s * .006)
    for i in range(4): a = y - s * (.14 + .22 * i); w = s * (.34 - .07 * i); pen.poly([(x - w, a), (x, a - s * .34), (x + w, a)], fill=sh(c, .88 + .07 * i), outline=OUT, w=1.6 + s * .008)
def arbolon(pen, x, y, s, c, seed=1):
    """a big beech at the edge of the wood"""
    r = random.Random(seed); pen.poly([(x - s * .07, y), (x - s * .045, y - s * .6), (x + s * .045, y - s * .6), (x + s * .08, y)], fill=(112, 82, 58), outline=OUT, w=2 + s * .008); [pen.ellipse(x + a * s, y - s * b, s * q, s * q * .82, fill=sh(c, .84 + .06 * i), outline=OUT, w=2 + s * .007) for i, (a, b, q) in enumerate(((-.22, .66, .22), (.24, .64, .22), (0, .80, .28), (-.10, .62, .20), (.12, .68, .20)))]
def senda(pen, pts, c=(206, 180, 128)):
    """a road: pts = [(y, x centre, half width)]"""
    L = [(x - w, y) for y, x, w in pts]; R = [(x + w, y) for y, x, w in pts][::-1]; pen.poly(L + R, fill=c, outline=OUT, w=3); r = random.Random(4)
    for s in (-.45, .45): pen.line([(x + s * w, y) for y, x, w in pts], sh(c, .84), 5)
    for _ in range(150): i = r.uniform(0, len(pts) - 1.01); k = int(i); u = i - k; y = lerp(pts[k][0], pts[k + 1][0], u); x = lerp(pts[k][1], pts[k + 1][1], u); w = lerp(pts[k][2], pts[k + 1][2], u); a = x + r.uniform(-.9, .9) * w; q = 2 + (y - 430) * .012; pen.line([(a, y), (a + q * 5, y + r.uniform(-1, 1))], sh(c, r.choice([.8, 1.1])), max(1, q * .5))
def bosque(pen, lado, seed, hz, y1=1000, n=3, c=((74, 104, 74), (96, 126, 70), (84, 114, 66)), x0=250):
    """a wall of trees along one side of the road, from the horizon to us"""
    r = random.Random(seed); T = []
    for i in range(34): v = (i / 33) ** 1.7; y = lerp(hz + 12, y1, v); s = lerp(46, 640, v); x = 960 + lado * (lerp(110, x0 + 1000, v) + r.uniform(0, 40 + 380 * v)); T.append((y, x, s, i))
    for y, x, s, i in T: (abeto(pen, x, y, s * 1.05, c[0]) if i % 3 == 0 else arbolon(pen, x, y, s * .92, c[1 + i % 2], i))
CAM_ = [(470, 960, 14), (500, 966, 32), (560, 950, 78), (660, 940, 168), (800, 950, 300), (960, 960, 450), (1120, 966, 610)]
def p_camino():
    """the road goes away between two woods"""
    pen = Pen(); hz = 450; reg("camino22", hz, .82); hills(pen, hz, 2501, ((-40, 90, (150, 172, 170)), (-8, 50, (122, 148, 110)))); land(pen, hz + 4, H + 20, (150, 164, 96), (122, 138, 74), seed=2502, n=260); senda(pen, CAM_); bosque(pen, -1, 5, hz); bosque(pen, 1, 6, hz); return finish(pen)
def p_atras():
    """the same road looking back: it bends and disappears in the wood; nobody"""
    pen = Pen(); hz = 440; reg("atras22", hz, .82); hills(pen, hz, 2511, ((-30, 80, (140, 160, 160)),)); r = random.Random(7); [abeto(pen, x, hz + 30, r.uniform(70, 130), (64, 92, 68)) for x in range(-20, W + 40, 38)]; land(pen, hz + 24, H + 20, (140, 154, 92), (112, 128, 70), seed=2512, n=240)
    senda(pen, [(478, 1180, 14), (510, 1130, 30), (570, 1020, 72), (670, 930, 156), (800, 930, 280), (960, 960, 430), (1120, 976, 590)], (196, 172, 124)); bosque(pen, -1, 15, hz + 10, x0=300); bosque(pen, 1, 16, hz + 10, x0=330); return finish(pen)
def p_galilea():
    """Galilee, AD 67: round dry hills with olives and terraces, the lake far below, the road"""
    pen = Pen(); hz = 420; reg("galilea22", hz, .82); hills(pen, hz, 2521, ((-70, 120, (190, 176, 164)), (-34, 90, (196, 176, 132)))); sea(pen, hz - 6, hz + 30, (110, 172, 190), (84, 150, 174), seed=2522, n=30); hills(pen, hz + 40, 2523, ((-4, 46, (190, 172, 116)),)); land(pen, hz + 44, H + 20, (208, 186, 126), (182, 156, 98), seed=2524, n=300); senda(pen, [(470, 1010, 14), (500, 990, 32), (560, 960, 78), (660, 945, 168), (800, 950, 300), (960, 960, 450), (1120, 966, 610)], (226, 204, 156))
    for x, y, s in ((170, 560, 60), (320, 520, 44), (90, 660, 84), (1600, 520, 44), (1760, 566, 62), (1850, 680, 90), (1480, 496, 32), (460, 494, 32)): olivo(pen, x, y, s)
    [muro_seco(pen, a, b, y, h_, i, (206, 188, 150)) for i, (a, b, y, h_) in enumerate(((60, 460, 604, 22), (1500, 1880, 610, 22), (-20, 300, 730, 30), (1640, 1960, 750, 30)))]; stones(pen, 640, H, 44, 2526, (214, 196, 158)); return finish(pen)
def p_cuartel():
    """the gate of a fort, about AD 220: two towers of stone, an arch, the paved road, the wall"""
    pen = Pen(); hz = 440; reg("cuartel22", hz, .82); C_ = (206, 190, 160); hills(pen, hz, 2531, ((-40, 90, (156, 172, 164)),)); land(pen, hz + 30, H + 20, (168, 172, 110), (144, 148, 88), seed=2532, n=200); pen.poly([(-40, 560), (-40, 330), (W + 40, 330), (W + 40, 560)], fill=C_, outline=OUT, w=4); [pen.line([(x + (j % 2) * 34, 346 + j * 24), (x + 62 + (j % 2) * 34, 346 + j * 24)], sh(C_, .8), 2) for j in range(9) for x in range(-40, W, 68)]; [pen.poly([(x, 332), (x, 306), (x + 34, 306), (x + 34, 332)], fill=C_, outline=OUT, w=3) for x in range(-30, W, 62)]
    for x in (700, 1220): pen.poly([(x - 110, 572), (x - 106, 200), (x + 106, 200), (x + 110, 572)], fill=sh(C_, 1.03), outline=OUT, w=5); [pen.line([(x - 104, 224 + j * 26), (x + 104, 224 + j * 26)], sh(C_, .82), 2) for j in range(13)]; pen.poly([(x - 134, 206), (x, 120), (x + 134, 206)], fill=(186, 98, 68), outline=OUT, w=5); [pen.poly([(x + a - 15, 300), (x + a - 15, 262), (x + a, 246), (x + a + 15, 262), (x + a + 15, 300)], fill=(74, 58, 50), outline=OUT, w=3) for a in (-50, 50)]
    pen.poly([(806, 572), (806, 270), (1114, 270), (1114, 572)], fill=C_, outline=OUT, w=5); pen.poly([(866, 572), (866, 430)] + [(960 + 94 * math.cos(a), 430 - 94 * math.sin(a)) for a in np.linspace(math.pi, 0, 16)] + [(1054, 430), (1054, 572)], fill=(120, 140, 130), outline=OUT, w=5); pen.poly([(866, 572), (866, 500), (1054, 500), (1054, 572)], fill=(206, 190, 150), outline=None, w=0); pen.poly([(886, 318), (886, 284), (1034, 284), (1034, 318)], fill=(226, 214, 186), outline=OUT, w=3); [pen.line([(896 + i * 14, 292), (896 + i * 14 + 8, 292)], (130, 60, 50), 4) for i in range(10)]; [pen.line([(900 + i * 14, 306), (900 + i * 14 + 8, 306)], (130, 60, 50), 4) for i in range(9)]
    senda(pen, [(568, 960, 92), (640, 960, 150), (760, 960, 260), (900, 960, 400), (1120, 960, 620)], (190, 180, 160)); r = random.Random(9); [pen.poly([(x - s, y), (x - s * .8, y - s * .5), (x + s * .7, y - s * .5), (x + s, y)], fill=sh((190, 180, 160), r.uniform(.9, 1.08)), outline=(120, 108, 92), w=2) for y in range(600, 1080, 34) for s in [14 + (y - 570) * .07] for x in [960 + a * (y - 480) * .16 + r.uniform(-8, 8) for a in range(-6, 7)]]; return finish(pen)
def toldo(pen, x, y, s, c, seed=0):
    """a stall with an awning, cloths and jars"""
    [pen.line([(x + a * s, y), (x + a * s, y - s * 1.1)], OUT, 6 + s * .02) for a in (-.8, .8)]; [pen.line([(x + a * s, y), (x + a * s, y - s * 1.1)], (150, 106, 64), 3 + s * .012) for a in (-.8, .8)]; pen.poly([(x - s, y - s * 1.02), (x - s * .7, y - s * 1.36), (x + s * .7, y - s * 1.36), (x + s, y - s * 1.02)], fill=c, outline=OUT, w=3); [pen.poly([(x + (a - .5) * s * .4 + s * .1, y - s * 1.02), (x + a * s * .4 * .7 - s * .05, y - s * 1.36), (x + a * s * .4 * .7 + s * .09, y - s * 1.36), (x + (a - .5) * s * .4 + s * .3, y - s * 1.02)], fill=(238, 224, 190), outline=None, w=0) for a in (-1.5, -.5, .5, 1.5)]
    pen.poly([(x - s * .7, y - s * .3), (x + s * .7, y - s * .3), (x + s * .7, y), (x - s * .7, y)], fill=(166, 120, 76), outline=OUT, w=3); [pen.ellipse(x + (i - 2) * s * .26, y - s * .42, s * .10, s * .14, fill=((196, 120, 78), (120, 150, 140), (206, 160, 84))[i % 3], outline=OUT, w=2.4) for i in range(5)]
def p_flojo():
    """the lazy camp before Numantia, 134 BC: tents among stalls, carts, smoke; the besieged town on its hill"""
    pen = Pen(); hz = 440; reg("flojo22", hz, .82); moncayo(pen, 1500, hz + 6, 420, 150); hills(pen, hz, 2541, ((-14, 60, (176, 174, 150)),)); land(pen, hz + 4, H + 20, (198, 180, 126), (172, 150, 98), seed=2542, n=260, kind="dirt"); M = lambda x: 452 - 130 * math.exp(-((x - 420) / 250) ** 4); pen.poly([(x, M(x)) for x in range(80, 800, 20)] + [(800, 470), (80, 470)], fill=(186, 172, 118), outline=OUT, w=3); [casa_ctb(pen, 290 + i * 44, M(290 + i * 44) + 6, 34, i) for i in range(7)]; r = random.Random(10)
    [tienda(pen, x, y, s, ((222, 206, 170), (206, 180, 136))[i % 2], i) for i, (x, y, s) in enumerate(((900, 500, 46), (980, 506, 48), (1070, 500, 46), (1160, 508, 50), (1250, 502, 46), (820, 560, 70), (1330, 562, 72), (1800, 600, 90), (120, 610, 92)))]; [toldo(pen, x, y, s, c, i) for i, (x, y, s, c) in enumerate(((340, 640, 92, (176, 60, 56)), (1560, 636, 92, (70, 110, 130)), (640, 580, 60, (196, 140, 60)), (1450, 560, 54, (120, 60, 100))))]; carro(pen, 1130, 590, 54); carro(pen, 540, 700, 80, toldo=None); carro(pen, 1740, 760, 100); return finish(pen)
def p_palantia():
    """Palantia of the Vaccaei, 136 BC: walls of sun-dried brick on a low hill, thatched houses, the river with poplars, corn; the Roman ditch in front"""
    pen = Pen(); hz = 440; reg("palantia22", hz, .82); hills(pen, hz, 2551, ((-10, 40, (188, 178, 144)),)); land(pen, hz + 4, 620, (214, 190, 116), (200, 174, 102), seed=2552, n=160); M = lambda x: 560 - 150 * math.exp(-((x - 1000) / 480) ** 4); xs = range(200, 1800, 20); pen.poly([(x, M(x)) for x in xs] + [(1800, 620), (200, 620)], fill=(206, 182, 122), outline=OUT, w=4); C_ = (206, 164, 116)
    for k in range(2): [casa_ctb(pen, x, M(x) + 4 + k * 26 - 30 * (k == 0) * 0, 46 + 6 * k, i + k) for i, x in enumerate(range(660 + 28 * k, 1360, 66))]
    for x in range(560, 1450, 44): y = M(x) + 52 + 40 * abs((x - 1000) / 450) ** 3; pen.poly([(x, y + 4), (x, y - 44), (x + 45, y - 44), (x + 45, y + 4)], fill=C_, outline=OUT, w=2.4); [pen.line([(x, y - j * 14), (x + 44, y - j * 14)], sh(C_, .84), 2) for j in (1, 2)]
    for x in (560, 860, 1140, 1440): torre(pen, x, M(x) + 60 + 40 * abs((x - 1000) / 450) ** 3, 26, 84, C_)
    r = random.Random(11); [poplar(pen, x + r.uniform(-8, 8), 610, r.uniform(60, 100), (134, 152, 84)) for x in list(range(-10, 330, 40)) + list(range(1620, W + 30, 42))]; agua(pen, 604, 640, 2553, (130, 178, 190), (90, 150, 170), 30, refl=None) if False else None; land(pen, 616, H + 20, (206, 180, 106), (178, 150, 84), seed=2554, n=300)
    pen.poly([(-40, 676), (W + 40, 676), (W + 40, 716), (-40, 716)], fill=(122, 92, 66), outline=OUT, w=4); empal(pen, 760, 50, -20, W + 20, dx=30); return finish(pen)
def p_rastrojo():
    """the stubble plain of the retreat: flat, a few poplars, low table hills"""
    pen = Pen(); hz = 450; reg("rastrojo22", hz, .82); [pen.poly([(a, hz + 6), (a + 60, hz - h_), (b - 60, hz - h_), (b, hz + 6)], fill=(190, 176, 150), outline=mix(OUT, HAZE, .5), w=2.4) for a, b, h_ in ((60, 620, 60), (1240, 1960, 74))]; hills(pen, hz, 2561, ((0, 24, (204, 184, 130)),)); land(pen, hz + 4, H + 20, (220, 194, 118), (188, 158, 88), seed=2562, n=200); r = random.Random(12)
    for i in range(30): v = (i / 29) ** 1.6; y = lerp(hz + 20, H, v); pen.line([(x, y + 3 * math.sin(x * .01 + i)) for x in range(-20, W + 40, 60)], (200, 170, 98), 1.5 + 3 * v)
    for _ in range(420): y = hz + 30 + (H - hz) * r.random() ** .8; x = r.uniform(0, W); s = 3 + (y - hz) * .028; pen.line([(x, y), (x + r.uniform(-2, 2), y - s)], (236, 212, 140), 1.2 + (y - hz) * .004)
    [poplar(pen, x, hz + 20, s, (140, 156, 90)) for x, s in ((300, 70), (340, 84), (1500, 74), (1550, 60), (1590, 80))]; return finish(pen)
def p_puerta():
    """the back gate of the camp at Atuatuca seen from inside, 53 BC: earth rampart, palisade, two towers, the open gate and the wood outside"""
    pen = Pen(); hz = 440; reg("puerta22", hz, .82); r = random.Random(13); hills(pen, hz, 2571, ((-60, 80, (140, 164, 150)),)); [abeto(pen, x + r.uniform(-9, 9), 500, r.uniform(120, 190), (70, 102, 72)) if i % 2 else arbolon(pen, x, 500, r.uniform(110, 160), (92, 124, 70), i) for i, x in enumerate(range(0, W + 40, 44))]; land(pen, 480, H + 20, (176, 164, 112), (150, 134, 88), seed=2572, n=200, kind="dirt")
    for a, b in ((-40, 640), (1280, W + 40)): pen.poly([(a, 640), (a, 512), (b, 512), (b, 640)], fill=(150, 120, 84), outline=OUT, w=4); [pen.line([(r.uniform(a, b), y), (r.uniform(a, b), y + 2)], (126, 98, 68), 2) for y in range(530, 636, 16)]; empal(pen, 516, 86, a, b, dx=28)
    for x in (640, 1280): [pen.line([(x + q, 660), (x + q * .92, 260)], OUT, 26) for q in (-74, 74)]; [pen.line([(x + q, 660), (x + q * .92, 260)], (140, 98, 62), 18) for q in (-74, 74)]; [pen.line([(x - 70, y), (x + 70, y - 70)], (120, 84, 54), 8) for y in (640, 540, 440)]; pen.poly([(x - 96, 270), (x - 96, 214), (x + 96, 214), (x + 96, 270)], fill=(164, 118, 76), outline=OUT, w=5); pen.poly([(x - 110, 216), (x, 150), (x + 110, 216)], fill=(150, 112, 70), outline=OUT, w=5)
    pen.line([(700, 330), (1220, 330)], OUT, 30); pen.line([(700, 330), (1220, 330)], (150, 106, 66), 20); pen.poly([(714, 660), (714, 420), (770, 450), (770, 690)], fill=(166, 122, 78), outline=OUT, w=5); pen.poly([(1206, 660), (1206, 420), (1150, 450), (1150, 690)], fill=(166, 122, 78), outline=OUT, w=5); [tienda(pen, x, y, s, (206, 180, 136), i) for i, (x, y, s) in enumerate(((140, 760, 150), (1790, 760, 150)))]; return finish(pen)
def p_trigal():
    """the corn fields before the camp: ripe corn, one hill between, the camp's rampart beyond, woods at the sides"""
    pen = Pen(); hz = 430; reg("trigal22", hz, .82); hills(pen, hz, 2581, ((-50, 90, (146, 170, 160)),)); r = random.Random(14); [abeto(pen, x, 446, r.uniform(50, 90), (76, 108, 78)) for x in list(range(-10, 520, 32)) + list(range(1500, W + 20, 34))]; land(pen, hz + 8, H + 20, (196, 186, 104), (168, 156, 82), seed=2582, n=200); pen.poly([(760, 470), (780, 440), (1240, 440), (1260, 470)], fill=(150, 120, 84), outline=OUT, w=3); empal(pen, 444, 30, 780, 1240, dx=14); [pen.poly([(x - 16, 440), (x - 14, 384), (x + 14, 384), (x + 16, 440)], fill=(164, 118, 76), outline=OUT, w=3) for x in (790, 960, 1060, 1230)]
    pen.poly([(120, 600)] + [(x, 600 - 110 * math.exp(-((x - 470) / 240) ** 2)) for x in range(120, 860, 20)] + [(860, 600)], fill=(170, 172, 96), outline=OUT, w=4)
    for j in range(16): v = (j / 15) ** 1.5; y = lerp(604, H + 10, v); s = lerp(16, 70, v); [pen.line([(x + r.uniform(-4, 4), y), (x + r.uniform(-6, 6), y - s)], (222, 186, 84) if i % 3 else (196, 156, 66), 2 + 3 * v) for i, x in enumerate(np.arange(-10, W + 20, 9 + 13 * v)) if abs(x - 960) > 170 + 420 * v or j < 2]
    return finish(pen)
def p_carrhae():
    """Carrhae: walls and towers of mud brick on the burnt plain, the beehive houses, the temple of the Moon"""
    pen = Pen(); hz = 450; reg("carrhae22", hz, .82); C_ = (214, 180, 132); hills(pen, hz, 2591, ((-4, 24, (206, 186, 150)),)); land(pen, hz + 2, H + 20, (226, 196, 136), (198, 164, 104), seed=2592, n=260, kind="dirt"); r = random.Random(15)
    for i, x in enumerate(range(470, 1480, 46)): s = r.uniform(34, 52); pen.poly([(x - s * .5, 470)] + [(x + s * .5 * math.cos(a) * (1 - .1 * math.sin(a)), 470 - s * 1.5 * math.sin(a)) for a in np.linspace(math.pi, 0, 12)] + [(x + s * .5, 470)], fill=sh((226, 200, 156), r.uniform(.92, 1.05)), outline=OUT, w=2.4)
    pen.poly([(880, 470), (884, 330), (1036, 330), (1040, 470)], fill=(230, 206, 160), outline=OUT, w=4); pen.poly([(900, 334), (904, 270), (1016, 270), (1020, 334)], fill=(222, 196, 150), outline=OUT, w=4); pen.ellipse(960, 246, 24, 24, fill=(240, 226, 190), outline=OUT, w=3); pen.ellipse(970, 240, 20, 20, fill=(180, 206, 214), outline=None, w=0)
    pen.poly([(380, 560), (380, 470), (1560, 470), (1560, 560)], fill=C_, outline=OUT, w=4); [pen.line([(380, 486 + j * 16), (1560, 486 + j * 16)], sh(C_, .86), 2) for j in range(5)]; [pen.poly([(x, 472), (x + 9, 452), (x + 18, 472)], fill=C_, outline=OUT, w=2) for x in range(384, 1550, 22)]; [torre(pen, x, 564, 38, 140, C_) for x in (390, 640, 860, 1060, 1290, 1550)]; pen.poly([(916, 566), (916, 508), (960, 480), (1004, 508), (1004, 566)], fill=(96, 70, 54), outline=OUT, w=4); return finish(pen)
def p_media():
    """the bare mountains of Media Atropatene: stony track, snow on the ridges, thorn bushes"""
    pen = Pen(); hz = 430; reg("media22", hz, .82); peaks(pen, hz - 6, 2601, 270, (170, 156, 146), (238, 238, 240), 9); hills(pen, hz, 2602, ((-34, 100, (186, 158, 130)), (-4, 50, (190, 162, 122)))); land(pen, hz + 6, H + 20, (206, 178, 132), (174, 144, 102), seed=2603, n=240, kind="dirt"); senda(pen, [(456, 1110, 10), (490, 1060, 26), (560, 980, 70), (670, 940, 160), (810, 950, 300), (960, 960, 450), (1120, 966, 610)], (222, 200, 156)); stones(pen, 480, H, 90, 2604, (190, 172, 146)); r = random.Random(16); [bush(pen, r.choice([r.uniform(0, 480), r.uniform(1440, W)]), y, 10 + (y - hz) * .05, (150, 144, 90), i) for i, y in enumerate(sorted([r.uniform(500, 900) for _ in range(22)]))]; berrocal(pen, 130, 640, 84, 21); berrocal(pen, 1800, 620, 80, 22); return finish(pen)
def p_estudio22():
    im = W12.p_estudio().copy(); reg("estudio22", 470, .98); im.paste(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps", "mun22.png")).convert("RGB").resize((792, 446), Image.LANCZOS), (564, 96)); return im
def table(): return {"camino22": p_camino, "atras22": p_atras, "galilea22": p_galilea, "cuartel22": p_cuartel, "flojo22": p_flojo, "palantia22": p_palantia, "rastrojo22": p_rastrojo, "puerta22": p_puerta, "trigal22": p_trigal, "carrhae22": p_carrhae, "media22": p_media}


def register(BG, plate, over_sky):
    import json
    cd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plates")
    def keep(fn, n):
        def f(): r = fn(); json.dump(CAM12[n], open(os.path.join(cd, "cam_" + n + ".json"), "w")); return r
        return f
    for n, f in table().items(): BG[n] = over_sky("day", n + "_A", keep(f, n))
    BG["estudio22"] = lambda t: plate("estudio22", keep(p_estudio22, "estudio22"))
