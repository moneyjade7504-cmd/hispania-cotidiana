# -*- coding: utf-8 -*-
"""v19 places of EP019 «El río del Olvido»: the Limia from the southern bank and from the water, a misty road of the north, Rome in 138 BC (levy, prison), Morón over the Tagus, Olisipo being
fortified, the valleys of the Duero and the Miño, a castro of the Callaeci, the river Lethe under the earth, an Italian farm, Plato's garden, the edge of the ocean, Talábriga, the temple of Mars,
tombs in December; Ponte de Lima and Xinzo de Limia in our time, an office of scholars, the study"""
import math, os, random
import numpy as np
from PIL import Image
from ink import Pen, SS, W, H, lerp, mix
from civil import OUT
from castilla import texture, ridge
import world12 as W12, world13 as W13, world14 as W14, world18 as W18
from world12 import Scene, sh, sea, land, finish, reg, flatcam, hall, bush, cypress, CAM12, HAZE
from world13 import poplar, oak, room
from world14 import X_, Z_, cam_of
from world17 import crag, stones, tuft, peaks, facade
from world18 import olivo, alcornoque, berrocal, choza, muro_seco, hills, FAR
from rig3 import V
from fig3 import GOLD, WHITE, RED
W14.CAMS.update({"foro19": ((0, 3.2, -20), 0, 4.5, 60), "templo19": ((0, 2.8, -20), 0, 5.4, 60), "olisipo19": ((0, 4.0, -20), 0, 3.0, 60), "xinzo19": ((0, 2.8, -17), 0, 5.4, 62)})
GA, GB = (138, 158, 88), (116, 138, 72); AG0, AG1 = (126, 164, 164), (78, 122, 128)


def aliso(pen, x, y, s, seed=1, c=(92, 122, 70)):
    """alder of the river bank: straight trunk, egg-shaped crown in clumps"""
    r = random.Random(seed); pen.poly([(x - s * .035, y), (x - s * .02, y - s * .5), (x + s * .02, y - s * .5), (x + s * .035, y)], fill=(104, 86, 74), outline=OUT, w=1.6 + s * .005); P = [(r.uniform(-.17, .17) * (1.25 - abs(v - .62)), v, r.uniform(.10, .15)) for v in np.linspace(.30, .98, 12)]
    for a, v, q in P: pen.ellipse(x + a * s, y - v * s, q * s, q * s * .82, fill=sh(c, .74), outline=OUT, w=1.6 + s * .004)
    for a, v, q in P: pen.ellipse(x + a * s - q * s * .10, y - v * s - q * s * .12, q * s * .80, q * s * .58, fill=sh(c, r.uniform(.95, 1.16)), outline=None, w=0)
    for _ in range(int(s * .12)): v = r.uniform(.32, 1.0); a = r.uniform(-.24, .24); pen.line([(x + a * s, y - v * s), (x + a * s + 5, y - v * s + 3)], sh(c, 1.3), 1.6)
def agua(pen, y0, y1, seed=1, c0=AG0, c1=AG1, n=170, refl=None):
    """a river seen across: bands, the dark reflection of the far bank, long ripples"""
    sea(pen, y0, y1, c0, c1, seed=seed, n=n); r = random.Random(seed + 3)
    if refl:
        for _ in range(90): x = r.uniform(-20, W); v = r.random() ** 1.8; y = y0 + 4 + (y1 - y0) * .42 * v; L = r.uniform(30, 120); pen.line([(x, y), (x + L, y)], mix(mix(c0, c1, v), refl, .55 * (1 - v)), 3 + 5 * v)
def orilla(pen, f, y1, c, seed=1, w=4, x0=-40, x1=W + 40):
    """a bank whose edge is the curve f(x): wet sand line and grass"""
    xs = list(range(x0, x1 + 40, 40)); pen.poly([(x, f(x)) for x in xs] + [(x1 + 40, y1), (x0, y1)], fill=c, outline=OUT, w=w); pen.line([(x, f(x) + 5) for x in xs], (214, 194, 146), 7); pen.line([(x, f(x) - 5) for x in xs], (214, 232, 230), 3)
def juncos(pen, x, y, s, seed=1): r = random.Random(seed); [(pen.line([(x + a * s * .5, y), (x + a * s * .62 + r.uniform(-4, 4), y - s * b)], (104, 124, 66) if i % 2 else (134, 150, 80), 2.6 + s * .012), (pen.ellipse(x + a * s * .62, y - s * b, 3.4 + s * .015, 9 + s * .05, fill=(120, 78, 50), outline=OUT, w=1.4) if i % 4 == 0 else None)) for i, (a, b) in enumerate([(r.uniform(-1, 1), r.uniform(.5, 1.05)) for _ in range(18)])]
VERDE = ((-40, 150, (158, 176, 178)), (-22, 100, (138, 162, 142)), (-4, 56, (118, 146, 100)))


def p_limia():
    """the Limia from the southern bank: alders on the other side, low green mountains, slow water"""
    pen = Pen(); hz = 430; reg("limia19", hz, .82); hills(pen, hz, 1901, VERDE); land(pen, hz + 2, 580, GA, GB, seed=1902, n=120); r = random.Random(1); [aliso(pen, x + r.uniform(-16, 16), 556 + r.uniform(-6, 6), r.uniform(120, 190), int(x) + 9) for x in list(range(-10, 700, 74)) + list(range(1230, W + 60, 74))]; [oak(pen, x, 520, r.uniform(24, 40), (108, 132, 78)) for x in range(720, 1230, 66)]
    agua(pen, 572, 880, 1903, refl=(74, 104, 74)); orilla(pen, lambda x: 566 + 7 * math.sin(x * .008) + 4 * math.sin(x * .021), 578, (128, 148, 82), w=0) if False else pen.line([(x, 572 + 4 * math.sin(x * .02)) for x in range(-40, W + 60, 40)], (206, 190, 140), 7)
    f = lambda x: 838 + 16 * math.sin(x * .004 + 1) + 5 * math.sin(x * .017); orilla(pen, f, H + 40, (146, 156, 92)); land(pen, 872, H + 20, (148, 158, 92), (124, 136, 74), seed=1904, n=240); stones(pen, 850, 940, 30, 1905, (164, 160, 148)); [juncos(pen, x, f(x) + 14, s, int(x)) for x, s in ((70, 130), (190, 90), (1760, 120), (1870, 150), (1660, 80))]; return finish(pen)
def p_limian():
    """the same river from the water: the southern bank in front of us, open and full of light; the water at our feet"""
    pen = Pen(); hz = 380; reg("limian19", hz, .84); hills(pen, hz, 1911, ((-30, 110, (166, 176, 172)), (-14, 66, (150, 162, 132)), (0, 34, (144, 154, 98)))); land(pen, hz + 4, 720, (158, 160, 98), (140, 146, 82), seed=1912, n=300); pen.poly([(920, hz + 6), (990, hz + 6), (1180, 700), (760, 700)], fill=(188, 164, 114), outline=None, w=0); r = random.Random(2); [aliso(pen, x, 470 + abs(x - 960) * .06, s, int(x) + 40) for x, s in ((60, 260), (210, 200), (360, 160), (1560, 160), (1710, 210), (1870, 270))]
    agua(pen, 716, H + 30, 1913, (120, 158, 158), (66, 108, 116), 150, refl=(110, 124, 80)); f = lambda x: 716 + 8 * math.sin(x * .006) + 4 * math.sin(x * .02); xs = range(-40, W + 60, 40); pen.poly([(x, f(x) - 20) for x in xs] + [(x, f(x) + 4) for x in list(xs)[::-1]], fill=(186, 160, 112), outline=OUT, w=3); pen.line([(x, f(x) + 7) for x in xs], (222, 236, 232), 4); [juncos(pen, x, 730, s, int(x)) for x, s in ((40, 120), (150, 90), (1800, 100), (1890, 130))]; stones(pen, 690, 720, 24, 1914, (164, 156, 140)); return finish(pen)
def p_camino():
    """the road to the north: wet green land, oaks, ferns, mist in the valleys"""
    pen = Pen(); hz = 440; reg("camino19", hz, .82); hills(pen, hz, 1921, ((-60, 170, (166, 180, 184)), (-30, 120, (142, 164, 152)), (-6, 70, (120, 146, 106)))); land(pen, hz + 4, H + 20, (142, 160, 92), (112, 132, 68), seed=1922, n=420); pen.poly([(1010, hz + 8), (1050, hz + 8), (1040, 560), (1180, 700), (1420, H + 20), (520, H + 20), (840, 700), (960, 560)], fill=(180, 156, 112), outline=OUT, w=2.4); r = random.Random(3)
    [oak(pen, x, y, s, (96, 126, 72)) for x, y, s in ((140, 620, 170), (420, 540, 90), (1500, 560, 110), (1780, 640, 190), (650, 500, 50), (1290, 510, 56))]; berrocal(pen, 1660, 720, 80, 4); berrocal(pen, 300, 760, 70, 6)
    for x, y in sorted([(r.choice((r.uniform(-20, 560), r.uniform(1400, W + 20))), r.uniform(640, H)) for _ in range(60)], key=lambda q: q[1]): s = 16 + (y - hz) * .11; [pen.line([(x, y), (x + k * s * .6, y - s * (1 - .1 * abs(k))), (x + k * s * 1.1, y - s * (.7 - .1 * abs(k)))], (92 + 8 * abs(k), 126, 60), 2.8) for k in (-2, -1, 1, 2)]
    return finish(pen)
def columnas(S, x0, x1, z, y, h, n, r=.42, col=(226, 212, 182)): [S.tower(lerp(x0, x1, i / (n - 1)), y, z, r, h, col=col, cren=False, n=12, taper=.88, seed=i) for i in range(n)]
def templo(S, x, z, w, y=1.4, h=6.4, n=6, col=(226, 212, 182), tej=(190, 104, 70), steps=5):
    for k in range(steps): S.box(V(x, k * y / steps, z - 1.2 + k * .34), X_, Z_, w + 1.0 - k * .16, y / steps, 3.2, sh(col, .90 + .03 * k))
    S.box(V(x, y, z + 3.2), X_, Z_, w * .80, h, .4, sh(col, .80)); S.box(V(x, y, z + 2.7), X_, Z_, .95, h * .66, .1, (120, 76, 50)); columnas(S, x - w * .92, x + w * .92, z, y, h, n, col=col); S.box(V(x, y + h, z), X_, Z_, w * 1.08, .8, .7, sh(col, 1.03)); S.poly([(x - w * 1.14, y + h + .8, z - .8), (x + w * 1.14, y + h + .8, z - .8), (x, y + h + 3.0, z - .8)], sh(col, 1.04), 1.4, lit=1, bias=-2); S.poly([(x - w * .84, y + h + .98, z - .84), (x + w * .84, y + h + .98, z - .84), (x, y + h + 2.56, z - .84)], (150, 60, 50), 1, lit=1, bias=-3)
    S.poly([(x - w * 1.18, y + h + .8, z - .9), (x, y + h + 3.05, z - .9), (x, y + h + 3.4, z - .9), (x - w * 1.26, y + h + .92, z - .9)], tej, 1, lit=1, bias=-4); S.poly([(x + w * 1.18, y + h + .8, z - .9), (x, y + h + 3.05, z - .9), (x, y + h + 3.4, z - .9), (x + w * 1.26, y + h + .92, z - .9)], sh(tej, .9), 1, lit=1, bias=-4)
def p_foro():
    """Rome, 138 BC: tufa and stucco, a tiled temple, brick-red houses, the wooden tribunal of the levy. No marble yet"""
    pen = Pen(); S = cam_of("foro19"); S.foot = 0; S.haze = 420; flatcam(S, "foro19"); hz = S.hz; hills(pen, hz, 1931, ((-14, 60, (180, 176, 156)),)); land(pen, hz - 2, H + 20, (206, 184, 142), (190, 164, 122), seed=1932, n=60, kind="dirt"); r = random.Random(4)
    for i in range(16): S.house(-44 + i * 5.9, 0 + (i % 3) * .6, 44 + (i % 3) * 5, 5.6, 5, 6 + (i * 7 % 5), 0, col=((226, 196, 150), (206, 150, 110), (236, 216, 178), (196, 168, 130))[i % 4], roof=(190, 104, 70), seed=1930 + i)
    templo(S, -11, 28, 5.6, 1.8, 6.6, 6, (222, 202, 164)); templo(S, 13.5, 32, 4.6, 1.4, 5.6, 4, (214, 190, 150)); columnas(S, 3, 8, 26, 0, 4.0, 3, .28, (206, 180, 140)) if False else None
    for s in (-1, 1): [S.house(s * (17 + k * .4), 0, 6 + k * 7, 6, 6.6, 6 + k % 2, 0, col=((214, 170, 126), (230, 206, 166), (200, 146, 106))[k % 3], roof=(182, 98, 66), seed=60 + k + s) for k in range(3)]
    S.box(V(0, 0, 16), X_, Z_, 4.2, 1.1, 1.8, (168, 122, 80)); [S.box(V(x, 0, 14.1), X_, Z_, .06, 1.1, .05, (120, 84, 56)) for x in np.linspace(-4, 4, 12)]; S.paint(pen); return finish(pen)
def p_templo():
    """the temple of Mars of Brutus by the Circus Flaminius: new, white, with Greek hands in it"""
    pen = Pen(); S = cam_of("templo19"); S.foot = 0; S.haze = 420; flatcam(S, "templo19"); hz = S.hz; hills(pen, hz, 1941, ((-14, 60, (176, 178, 160)),)); land(pen, hz - 2, H + 20, (214, 198, 160), (196, 176, 136), seed=1942, n=50, kind="dirt"); [cypress(pen, x, hz + 30, 110, (74, 98, 66)) for x in (210, 300, 1620, 1710)]
    for i in range(12): S.house(-40 + i * 7.2, 0, 52, 6, 5, 5 + i % 3, 0, col=((226, 200, 156), (210, 160, 120))[i % 2], roof=(190, 104, 70), seed=1940 + i)
    templo(S, 0, 22, 9.4, 2.4, 8.4, 8, (240, 236, 226), (206, 196, 180), 7); S.poly([(-.9, 12.2, 21.0), (.9, 12.2, 21.0), (.6, 13.0, 21.0), (0, 13.5, 21.0), (-.6, 13.0, 21.0)], GOLD, 1, lit=1, bias=-6); S.paint(pen); return finish(pen)
def p_moron():
    """Morón, on its hill over the great river Tagus, with barges"""
    pen = Pen(); hz = 440; reg("moron19", hz, .82); hills(pen, hz, 1951, FAR); land(pen, hz + 4, 640, (176, 164, 106), (160, 146, 90), seed=1952, n=140); M = lambda x: 560 - 270 * math.exp(-((x - 1330) / 330) ** 2); xs = range(-40, W + 60, 30); pen.poly([(x, M(x)) for x in xs if x > 700] + [(W + 40, 640), (700, 640)], fill=(180, 160, 108), outline=OUT, w=4); r = random.Random(5)
    for i in range(16): x = 1130 + (i % 8) * 56 + r.uniform(-8, 8); y = M(x) + 26 + (i // 8) * 40; s = 40; pen.poly([(x - s * .5, y), (x - s * .5, y - s * .66), (x + s * .5, y - s * .66), (x + s * .5, y)], fill=((230, 208, 168), (212, 182, 140))[i % 2], outline=OUT, w=2.6); pen.poly([(x - s * .62, y - s * .62), (x, y - s * 1.12), (x + s * .62, y - s * .62)], fill=(190, 120, 78), outline=OUT, w=2.6)
    muro_seco(pen, 1040, 1620, 432, 44, 7, (190, 170, 134)); agua(pen, 610, 850, 1953, (134, 166, 172), (84, 130, 146), 170, refl=(140, 130, 84)); orilla(pen, lambda x: 838 + 12 * math.sin(x * .005), H + 40, (186, 170, 112)); land(pen, 866, H + 20, (186, 170, 112), (166, 146, 92), seed=1954, n=170); [olivo(pen, x, y, s, int(x)) for x, y, s in ((80, 900, 170), (1850, 910, 190))]; return finish(pen)
def p_olisipo():
    """Olisipo at the mouth of the Tagus: houses on a hill, the new wall half built with its scaffolds, the wide estuary"""
    pen = Pen(); S = cam_of("olisipo19"); S.foot = 0; S.haze = 420; flatcam(S, "olisipo19"); hz = S.hz; hills(pen, hz, 1961, ((-10, 50, (172, 176, 160)),)); sea(pen, hz + 2, hz + 210, (120, 170, 182), (74, 134, 154), seed=1962, n=170, x0=-40, x1=1100); M = lambda x: hz + 60 - 260 * math.exp(-((x - 1560) / 400) ** 2); xs = range(960, W + 60, 30); pen.poly([(x, M(x)) for x in xs] + [(W + 40, hz + 220), (960, hz + 220)], fill=(178, 166, 112), outline=OUT, w=4); r = random.Random(6)
    for i in range(24): x = 1290 + (i % 8) * 74 + r.uniform(-10, 10); y = M(x) + 34 + (i // 8) * 52; s = 52; pen.poly([(x - s * .5, y), (x - s * .5, y - s * .66), (x + s * .5, y - s * .66), (x + s * .5, y)], fill=((238, 222, 190), (222, 194, 150), (230, 206, 170))[i % 3], outline=OUT, w=2.8); pen.poly([(x - s * .62, y - s * .62), (x - s * .4, y - s * .98), (x + s * .4, y - s * .98), (x + s * .62, y - s * .62)], fill=(192, 112, 74), outline=OUT, w=2.8)
    S.poly([(-60, 0, 16), (60, 0, 16), (60, 0, -24), (-60, 0, -24)], (200, 184, 138), 1, lit=1, flat=True, bias=30); S.wall((-26, 0, 17), (4, 0, 17), 2.6, col=(200, 182, 146), seed=71, step=6, joints=12, cren=False); S.wall((4, 0, 17), (30, 0, 17), 4.6, col=(206, 188, 152), seed=72, step=6, joints=14); S.tower(4, 0, 17, 1.9, 6.4, col=(206, 186, 150), seed=73); S.tower(-13, 0, 17, 1.7, 3.6, col=(200, 180, 144), seed=74, cren=False)
    for x in np.arange(-24, 2, 3.2): S.box(V(x, 0, 15.2), X_, Z_, .08, 4.6, .08, (150, 108, 68))
    [S.box(V(-11, y, 15.2), X_, Z_, 13, .08, .5, (170, 124, 80)) for y in (1.7, 3.3)]; S.paint(pen); [pen.poly([(x - 34, y), (x - 34, y - 22), (x + 34, y - 22), (x + 34, y)], fill=sh((200, 182, 146), .9 + .1 * (k % 3)), outline=OUT, w=3) for k, (x, y) in enumerate(((150, 860), (222, 862), (186, 838), (1700, 870), (1774, 872)))]; return finish(pen)
def p_duero():
    """the deep valley of the Duero: schist walls, dark water"""
    pen = Pen(); hz = 380; reg("duero19", hz, .84); hills(pen, hz, 1971, ((-40, 130, (170, 170, 168)), (-16, 80, (166, 158, 130)))); land(pen, hz + 20, 620, (164, 156, 118), (150, 140, 104), seed=1972, n=60); crag(pen, [(-40, 120), (200, 160), (420, 250), (600, 330), (760, 420)], [(-40, 620), (200, 610), (420, 600), (600, 590), (760, 580)], (160, 138, 110), 41, cols=20); crag(pen, [(1140, 420), (1320, 330), (1520, 230), (1740, 150), (1960, 100)], [(1140, 580), (1320, 590), (1520, 600), (1740, 612), (1960, 626)], (150, 128, 102), 42, cols=20); r = random.Random(7); [bush(pen, x, y, s, (112, 130, 76), int(x)) for x, y, s in [(q, 600 - abs(q - 960) * .02, r.uniform(16, 30)) for q in list(range(20, 740, 66)) + list(range(1180, W, 66))]]
    [bush(pen, r.uniform(-20, 560), r.uniform(320, 560), r.uniform(12, 22), (122, 134, 80), i) for i in range(16)]; [bush(pen, r.uniform(1380, W), r.uniform(320, 560), r.uniform(12, 22), (122, 134, 80), i + 50) for i in range(16)]; pen.poly([(740, 576), (1160, 576), (W + 40, 640), (W + 40, 660), (-40, 660), (-40, 640)], fill=(124, 152, 148), outline=None, w=0); agua(pen, 600, 850, 1973, (120, 150, 148), (64, 104, 114), 170, refl=(110, 96, 78)); orilla(pen, lambda x: 838 + 14 * math.sin(x * .006 + 2), H + 40, (176, 158, 116)); land(pen, 868, H + 20, (176, 158, 116), (152, 132, 94), seed=1974, n=130, kind="dirt"); stones(pen, 850, H, 60, 1975, (150, 136, 118)); return finish(pen)
def p_mino():
    """the Miño: a broad green river between wooded hills"""
    pen = Pen(); hz = 420; reg("mino19", hz, .82); hills(pen, hz, 1981, ((-50, 180, (152, 172, 176)), (-26, 130, (124, 152, 128)), (-4, 84, (98, 130, 86)))); r = random.Random(8); land(pen, hz + 10, 580, (112, 142, 84), (96, 126, 72), seed=1982, n=100); [aliso(pen, x + r.uniform(-14, 14), 566, r.uniform(90, 150), int(x) + 70, (80, 114, 64)) for x in range(-10, W + 60, 58)]; agua(pen, 560, 868, 1983, (126, 168, 158), (66, 116, 116), 220, refl=(64, 96, 64)); orilla(pen, lambda x: 846 + 14 * math.sin(x * .005 + .6), H + 40, (138, 152, 86)); land(pen, 876, H + 20, (138, 152, 86), (112, 130, 68), seed=1984, n=240); [juncos(pen, x, 872, s, int(x)) for x, s in ((60, 130), (1840, 140), (1720, 90))]; berrocal(pen, 260, 900, 70, 9); return finish(pen)
def p_castro():
    """a castro of the Callaeci: rings of stone wall on a green hill, houses round and oval with straw roofs, paved lane"""
    pen = Pen(); hz = 430; reg("castro19", hz, .82); hills(pen, hz, 1991, VERDE); land(pen, hz + 4, 640, (140, 156, 92), (136, 150, 88), seed=1993, n=60); M = lambda x: 560 - 220 * math.exp(-((x - 980) / 560) ** 2); xs = range(-40, W + 60, 30); pen.poly([(x, M(x)) for x in xs] + [(W + 40, 700), (-40, 700)], fill=(140, 156, 90), outline=OUT, w=4); r = random.Random(9)
    [choza(pen, x + r.uniform(-8, 8), M(x) + 26, 74, int(x)) for x in range(640, 1340, 84)]; muro_seco(pen, 560, 1400, 420, 26, 5, (172, 166, 152)); [choza(pen, x + r.uniform(-8, 8), 520, 116, int(x) + 3) for x in (400, 560, 730, 1200, 1370, 1540)]; muro_seco(pen, -40, W + 40, 590, 44, 6, (172, 166, 152), gap=(870, 1060)); land(pen, 588, H + 20, (150, 158, 96), (128, 136, 78), seed=1992, n=260); pen.poly([(880, 592), (1050, 592), (1300, H + 20), (600, H + 20)], fill=(178, 170, 150), outline=OUT, w=2.4)
    for _ in range(110): v = r.random(); y = 604 + (H - 604) * v; w_ = lerp(80, 340, v); x = 960 + r.uniform(-1, 1) * w_; s = 10 + 26 * v; pen.ellipse(x, y, s, s * .42, fill=sh((178, 170, 152), r.uniform(.88, 1.10)), outline=(130, 120, 106), w=1.6)
    choza(pen, 210, 760, 300, 81); choza(pen, 1720, 764, 310, 82); return finish(pen)
def p_talabriga():
    """Talábriga: the walled town behind, the open field in front"""
    pen = Pen(); hz = 440; reg("talabriga19", hz, .82); hills(pen, hz, 2001, FAR); land(pen, hz + 4, 560, (166, 160, 104), (164, 160, 100), seed=2003, n=60); M = lambda x: 500 - 200 * math.exp(-((x - 960) / 520) ** 4); xs = range(-40, W + 60, 30); pen.poly([(x, M(x)) for x in xs] + [(W + 40, 600), (-40, 600)], fill=(162, 160, 100), outline=OUT, w=4); r = random.Random(10); [choza(pen, 560 + i * 90 + r.uniform(-10, 10), 330 + (i % 2) * 14, 70, i + 100) for i in range(9)]; [choza(pen, 520 + i * 98 + r.uniform(-10, 10), 400 + (i % 2) * 10, 88, i + 120) for i in range(9)]; muro_seco(pen, 440, 1480, 452, 64, 8, (182, 170, 144)); [(pen.poly([(x - 36, 456), (x - 32, 356), (x + 32, 356), (x + 36, 456)], fill=(180, 166, 140), outline=OUT, w=3.4)) for x in (440, 870, 1050, 1480)]; pen.poly([(910, 454), (910, 398), (1010, 398), (1010, 454)], fill=(84, 60, 46), outline=OUT, w=3)
    land(pen, 520, H + 20, (166, 162, 100), (146, 142, 82), seed=2002, n=340); pen.poly([(920, 460), (1000, 460), (1240, H + 20), (680, H + 20)], fill=(188, 166, 118), outline=None, w=0); [oak(pen, x, y, s, (104, 126, 76)) for x, y, s in ((110, 590, 80), (1810, 594, 84))]; return finish(pen)
def p_casa():
    """a farm in Italy: vines on poles, olive trees, cypresses, the white road that leads home"""
    pen = Pen(); hz = 440; reg("casa19", hz, .82); hills(pen, hz, 2011, ((-30, 110, (180, 184, 170)), (-10, 60, (170, 172, 120)))); land(pen, hz + 4, H + 20, (196, 178, 112), (178, 156, 94), seed=2012, n=260); pen.poly([(700, hz + 6), (728, hz + 6), (880, 560), (1090, 640), (1400, H + 20), (560, H + 20), (860, 700), (760, 580)], fill=(232, 212, 164), outline=OUT, w=2.4); [cypress(pen, x, y, s, (76, 102, 66)) for x, y, s in ((560, 540, 120), (630, 530, 110), (1650, 620, 210), (1760, 640, 230))]
    x, y = 1300, 620; pen.poly([(x - 230, y), (x - 230, y - 150), (x + 230, y - 150), (x + 230, y)], fill=(238, 216, 172), outline=OUT, w=4); pen.poly([(x - 260, y - 144), (x - 190, y - 230), (x + 190, y - 230), (x + 260, y - 144)], fill=(200, 112, 74), outline=OUT, w=4); [pen.line([(x - 190 + i * 38, y - 228), (x - 254 + i * 50, y - 148)], (160, 82, 54), 2.4) for i in range(11)]; pen.poly([(x - 34, y), (x - 34, y - 104), (x + 34, y - 104), (x + 34, y)], fill=(120, 78, 50), outline=OUT, w=4); [pen.poly([(x + a - 22, y - 60), (x + a - 22, y - 104), (x + a + 22, y - 104), (x + a + 22, y - 60)], fill=(84, 64, 54), outline=OUT, w=3) for a in (-140, 140)]
    for j in range(5):
        for i in range(8): a, b = 40 + i * 74 - j * 18, 600 + j * 62; s = 26 + j * 8; pen.line([(a, b), (a, b - s * 1.6)], (130, 94, 62), 4); pen.ellipse(a, b - s * 1.3, s * .66, s * .46, fill=(116, 142, 70), outline=OUT, w=2); [pen.ellipse(a + q * s * .3, b - s * 1.1, s * .10, s * .13, fill=(110, 50, 96), outline=None, w=0) for q in (-1, 0, 1)]
    olivo(pen, 1840, 860, 260, 5); return finish(pen)
def p_academia():
    """a garden near Athens: olive trees, a stoa, the Acropolis far away"""
    pen = Pen(); hz = 440; reg("academia19", hz, .82); hills(pen, hz, 2021, ((-26, 100, (180, 184, 180)), (-8, 50, (178, 172, 130)))); crag(pen, [(1240, 330), (1330, 300), (1520, 300), (1610, 340)], [(1200, 446), (1330, 446), (1520, 446), (1660, 446)], (190, 166, 132), 51, cols=10); [pen.poly([(1360 + i * 16, 300), (1360 + i * 16, 262), (1368 + i * 16, 262), (1368 + i * 16, 300)], fill=(240, 232, 212), outline=OUT, w=1.2) for i in range(8)]; pen.poly([(1350, 262), (1420, 240), (1492, 262)], fill=(240, 232, 212), outline=OUT, w=2); land(pen, hz + 4, H + 20, (190, 176, 118), (172, 152, 98), seed=2022, n=260)
    pen.poly([(-40, 600), (-40, 250), (560, 330), (560, 560)], fill=(226, 206, 166), outline=OUT, w=4); pen.poly([(-40, 250), (-40, 190), (600, 300), (570, 334)], fill=(196, 108, 72), outline=OUT, w=4); [pen.poly([(x - s * .1, y), (x - s * .08, y - s), (x + s * .08, y - s), (x + s * .1, y)], fill=(242, 232, 208), outline=OUT, w=3) for x, y, s in ((40, 640, 370), (190, 622, 330), (320, 606, 296), (430, 594, 266), (520, 584, 244))]; pen.poly([(-40, 640), (560, 572), (600, 590), (-40, 676)], fill=(230, 218, 190), outline=OUT, w=3); [olivo(pen, x, y, s, int(x)) for x, y, s in ((760, 560, 110), (1080, 540, 90), (1500, 640, 200), (1800, 730, 270))]; return finish(pen)
def p_ocaso():
    """the western end of the world: black headlands, nothing but the ocean"""
    pen = Pen(); hz = 500; reg("ocaso19", hz, .82); sea(pen, hz, 900, (112, 160, 172), (54, 104, 126), seed=2031, n=260); crag(pen, [(-40, 330), (120, 350), (260, 430), (380, 500)], [(-40, 640), (120, 632), (260, 610), (380, 580)], (142, 128, 114), 61, cols=12); crag(pen, [(1560, 510), (1690, 440), (1830, 380), (1960, 350)], [(1560, 590), (1690, 620), (1830, 640), (1960, 654)], (136, 122, 110), 62, cols=12); pen.poly([(-40, 760), (300, 790), (700, 830), (1200, 826), (1620, 790), (W + 40, 750), (W + 40, H + 20), (-40, H + 20)], fill=(158, 146, 122), outline=OUT, w=4); land(pen, 880, H + 20, (150, 148, 104), (126, 122, 84), seed=2032, n=200); stones(pen, 800, 1000, 60, 2033, (156, 146, 130)); return finish(pen)
def p_tumbas():
    """tombs along the road in December: bare trees, cold light"""
    pen = Pen(); hz = 440; reg("tumbas19", hz, .82); hills(pen, hz, 2041, ((-20, 80, (178, 182, 186)), (-4, 44, (164, 164, 146)))); land(pen, hz + 4, H + 20, (170, 162, 128), (150, 140, 108), seed=2042, n=200); pen.poly([(920, hz + 6), (980, hz + 6), (1420, H + 20), (500, H + 20)], fill=(186, 178, 162), outline=OUT, w=2.4); r = random.Random(12)
    for _ in range(80): v = r.random(); y = hz + 30 + (H - hz - 30) * v; w_ = lerp(26, 420, v); s = 6 + 30 * v; pen.ellipse(960 + r.uniform(-1, 1) * w_, y, s, s * .44, fill=sh((184, 178, 166), r.uniform(.88, 1.08)), outline=(134, 126, 114), w=1.4)
    for x, y, s in ((760, 540, 70), (640, 590, 110), (450, 660, 170), (160, 780, 270), (1130, 540, 70), (1260, 590, 110), (1450, 660, 170), (1750, 780, 270)):
        c = sh((206, 194, 170), r.uniform(.9, 1.06)); pen.poly([(x - s * .42, y), (x - s * .42, y - s * .84), (x + s * .42, y - s * .84), (x + s * .42, y)], fill=c, outline=OUT, w=3); pen.poly([(x - s * .5, y - s * .84), (x + s * .5, y - s * .84), (x, y - s * 1.16)], fill=sh(c, .9), outline=OUT, w=3); pen.poly([(x - s * .24, y - s * .26), (x - s * .24, y - s * .66), (x + s * .24, y - s * .66), (x + s * .24, y - s * .26)], fill=sh(c, .74), outline=OUT, w=2); [pen.line([(x - s * .17, y - s * q), (x + s * .17, y - s * q)], (110, 100, 90), 2) for q in (.56, .47, .38)]
    [W14.bare(pen, x, y, s, int(x), (104, 90, 80)) for x, y, s in ((330, 620, 200), (1610, 620, 210), (850, 490, 60), (1070, 490, 60))]; return finish(pen)
def p_puente():
    """Ponte de Lima today: the long medieval bridge, the white church, the avenue of planes, sandbanks"""
    pen = Pen(); hz = 420; reg("puente19", hz, .82); hills(pen, hz, 2051, VERDE); land(pen, hz + 2, 590, (150, 168, 100), (136, 152, 84), seed=2052, n=80); r = random.Random(13)
    for i in range(18): x = 1010 + i * 54; h_ = r.uniform(56, 92); c = ((244, 238, 226), (236, 214, 176), (228, 196, 160), (248, 244, 236))[i % 4]; pen.poly([(x, 488), (x, 488 - h_), (x + 52, 488 - h_), (x + 52, 488)], fill=c, outline=OUT, w=2.6); pen.poly([(x - 4, 488 - h_), (x + 8, 488 - h_ - 20), (x + 44, 488 - h_ - 20), (x + 56, 488 - h_)], fill=(200, 104, 70), outline=OUT, w=2.6); [pen.poly([(x + q, 474 - v * 30), (x + q, 456 - v * 30), (x + q + 9, 456 - v * 30), (x + q + 9, 474 - v * 30)], fill=(90, 100, 116), outline=None, w=0) for q in (8, 22, 36) for v in range(int(h_ // 34))]
    pen.poly([(1500, 480), (1500, 300), (1560, 300), (1560, 480)], fill=(248, 244, 234), outline=OUT, w=3); pen.poly([(1494, 300), (1530, 236), (1566, 300)], fill=(170, 160, 150), outline=OUT, w=3); [aliso(pen, x, 492, 150, x, (106, 140, 76)) for x in range(20, 420, 56)]
    agua(pen, 566, 872, 2053, (150, 190, 196), (88, 146, 158), 200, refl=(120, 140, 110)); c = (196, 184, 162); T = lambda x: 516 - 26 * math.sin((x + 40) / (W + 80) * math.pi); n = 9; sp = (W + 80) / n; xs = np.linspace(-40, W + 40, 60); pen.poly([(x, T(x) - 26) for x in xs] + [(W + 40, 640), (-40, 640)], fill=c, outline=OUT, w=4)
    for i in range(n): x = -40 + sp * (i + .5); a = sp * .37; pen.poly([(x - a, 642), (x - a, 586)] + [(x + a * math.cos(q), 586 - a * .82 * math.sin(q)) for q in np.linspace(3.1416, 0, 16)] + [(x + a, 642)], fill=(124, 164, 168), outline=OUT, w=3.4); pen.line([(x + a * 1.08 * math.cos(q), 586 - a * .92 * math.sin(q)) for q in np.linspace(3.1, .04, 16)], sh(c, .8), 4)
    pen.line([(x, T(x) - 2) for x in xs], sh(c, .74), 4); sea(pen, 632, 872, (124, 166, 172), (88, 146, 158), seed=2055, n=120); orilla(pen, lambda x: 844 + 12 * math.sin(x * .005), H + 40, (214, 196, 148)); land(pen, 872, H + 20, (150, 166, 96), (130, 148, 80), seed=2054, n=200); return finish(pen)
def p_xinzo():
    """Xinzo de Limia in August: granite houses with glazed galleries, bunting, awnings, a stage of the Roman camp"""
    pen = Pen(); S = cam_of("xinzo19"); S.foot = 0; S.haze = 480; flatcam(S, "xinzo19"); hz = S.hz; land(pen, hz - 2, H + 20, (204, 198, 186), (188, 180, 166), seed=2061, n=20, kind="dirt"); W18.W15_p(S); facade(S, -30, -10, 24, 9, (206, 200, 190), fl=3, n=6); facade(S, -10, 9, 27, 10.5, (232, 222, 200), fl=3, n=6); facade(S, 9, 30, 24, 9.5, (196, 188, 176), fl=3, n=6); S.box(V(3.4, 0, 40), X_, Z_, 2.4, 15, 2.4, (190, 182, 168)); S.poly([(1.0, 15, 37.6), (5.8, 15, 37.6), (3.4, 18.4, 37.6)], (170, 160, 146), 1.2, lit=1, bias=-1)
    for x in (-13, -6.4, 7, 13.6): S.box(V(x, 0, 16), X_, Z_, 2.2, 2.2, 1.2, (150, 106, 70)); S.poly([(x - 2.6, 3.4, 14.4), (x + 2.6, 3.4, 14.4), (x + 2.4, 4.4, 17), (x - 2.4, 4.4, 17)], (186, 50, 46) if int(x) % 2 else (232, 214, 170), 1.2, lit=1, bias=-2); [S.box(V(x + s * 2.5, 0, 14.5), X_, Z_, .06, 3.4, .06, (120, 84, 56)) for s in (-1, 1)]
    S.paint(pen)
    for k, (y0, y1) in enumerate(((120, 190), (60, 150), (200, 236))):
        P = [(x, lerp(y0, y1, .5) + 60 * math.sin((x + 40) / (W + 80) * math.pi) * (1 if k != 1 else .7)) for x in range(-40, W + 60, 40)]; pen.line(P, (70, 60, 56), 3); [pen.poly([(x, y), (x + 34, y + 2), (x + 17, y + 44)], fill=((196, 44, 40), (236, 196, 80), (60, 120, 150), (240, 234, 220))[i % 4], outline=OUT, w=2) for i, (x, y) in enumerate(P)]
    return finish(pen)


# ------------------------------------------------------------------ below the earth
def p_hades():
    """the river Lethe: a cavern without sky, pale poplars, still water that shines by itself"""
    pen = Pen(); hz = 420; reg("hades19", hz, .84); im = pen.img; g = np.linspace(0, 1, im.height)[:, None]; a = np.array([20, 24, 40]) * (1 - g[..., None]) + np.array([52, 74, 92]) * g[..., None]; a = np.repeat(a, im.width, 1).astype(np.uint8); pen.img.paste(Image.fromarray(a).convert(im.mode), (0, 0)); r = random.Random(14)
    [pen.poly([(x - s * .5, -20), (x - s * .1, s * 1.5), (x, s * 2.2), (x + s * .12, s * 1.4), (x + s * .5, -20)], fill=(34 + int(16 * q), 38 + int(16 * q), 56 + int(18 * q)), outline=(16, 18, 30), w=3) for x, s, q in [(r.uniform(-20, W), r.uniform(50, 130), r.random()) for _ in range(34)]]; ridge(pen, hz + 20, 60, (40, 50, 68), seed=2071, outline=(18, 22, 36), w=3); ridge(pen, hz + 50, 30, (52, 66, 82), seed=2072, outline=(18, 22, 36), w=3)
    for x in range(40, W, 150): s = 210 + (x * 7 % 60); pen.line([(x, 560), (x + 6, 560 - s)], (120, 134, 146), 7); [pen.line([(x + 3, 560 - s * v), (x + d * s * .16, 560 - s * (v + .22))], (120, 134, 146), 3.4) for v, d in ((.34, 1), (.42, -1), (.52, 1), (.62, -1), (.72, 1))]; [pen.ellipse(x + r.uniform(-30, 30), 560 - s * r.uniform(.5, 1.06), 13, 9, fill=(150, 170, 178, 150), outline=None, w=0) for _ in range(14)]
    sea(pen, 556, 880, (138, 186, 200), (52, 92, 120), seed=2073, n=220); f = lambda x: 846 + 12 * math.sin(x * .006); xs = range(-40, W + 60, 40); pen.poly([(x, f(x)) for x in xs] + [(W + 40, H + 40), (-40, H + 40)], fill=(66, 74, 86), outline=(18, 22, 36), w=4); pen.line([(x, f(x) - 4) for x in xs], (206, 236, 240), 4); stones(pen, 870, H, 60, 2074, (92, 100, 112)); [(pen.line([(x, y), (x + 4, y - 40)], (150, 170, 150), 2.6), [pen.ellipse(x + 4 + q * 7, y - 42 - abs(q) * -3, 5, 8, fill=(226, 230, 236), outline=(90, 100, 116), w=1.2) for q in (-1, 0, 1)]) for x, y in [(r.uniform(0, W), r.uniform(890, H - 10)) for _ in range(26)]]; return finish(pen)
def f_carcel(S, pen):
    """the prison at the foot of the Capitol: blocks of tufa, a grating, chains, straw"""
    z = 8.8
    for j in range(7):
        for i in range(9): x = -4.6 + i * 1.1 + (j % 2) * .5; S.poly([(x, j * .66, z), (x + 1.02, j * .66, z), (x + 1.02, j * .66 + .6, z), (x, j * .66 + .6, z)], sh((150, 138, 122), .88 + .05 * ((i * 3 + j * 5) % 5)), .8, lit=1, bias=-1)
    S.poly([(-1.1, 2.5, z), (1.1, 2.5, z), (1.1, 3.7, z), (-1.1, 3.7, z)], (196, 214, 220), 1.4, lit=1, bias=-2); [S.box(V(x, 2.5, z - .1), X_, Z_, .06, 1.2, .05, (70, 66, 70)) for x in (-.8, -.4, 0, .4, .8)]
    for s in (-1, 1): [S.poly([(s * 3.2 + .09 * math.cos(q), 2.4 - k * .16 + .09 * math.sin(q), z - .05) for q in np.linspace(0, 6.28, 9)[:-1]], (96, 92, 98), .8, lit=1, bias=-3) for k in range(6)]
    r = random.Random(3); [S.poly([(x, .02, q), (x + .5, .02, q + r.uniform(-.2, .2)), (x + .5, .02, q + .06), (x, .02, q + .06)], (206, 180, 110), .3, lit=1, bias=5, flat=True) for x, q in [(r.uniform(-4, 3.6), r.uniform(1, 8)) for _ in range(60)]]
def f_univ(S, pen):
    """a scholar's office today: shelves, a map of Galicia and the north of Portugal, a window on a cloister"""
    z = 9.2; [S.box(V(s * 3.5, 0, 8.7), X_, Z_, 1.35, 4.0, .35, (134, 92, 60)) for s in (-1, 1)]; [S.box(V(s * 3.5 - 1.15 + i * .21, .3 + j * .76, 8.3), X_, Z_, .085, .42 + .05 * (i % 3), .1, ((150, 60, 50), (70, 96, 116), (196, 156, 84), (90, 110, 84), (226, 214, 190))[(i * 2 + j) % 5], line=.6) for s in (-1, 1) for i in range(12) for j in range(5)]
    S.poly([(-1.7, 1.4, z), (1.7, 1.4, z), (1.7, 3.8, z), (-1.7, 3.8, z)], (226, 214, 180), 1.4, lit=1, bias=-1); S.poly([(-1.5, 1.6, z), (-.9, 1.6, z), (-1.0, 2.4, z), (-1.2, 3.0, z), (-.8, 3.6, z), (-1.5, 3.6, z)], (150, 190, 204), .6, lit=1, bias=-2); [S.poly([(a0, b0, z), (a1, b1, z), (a1, b1 + .05, z), (a0, b0 + .05, z)], (70, 130, 160), 0, lit=1, bias=-3) for a0, b0, a1, b1 in ((-1.05, 2.2, -.3, 2.4), (-.3, 2.4, .5, 2.8), (-1.15, 2.8, 0, 3.1), (0, 3.1, .9, 3.3))]
IND = {"carcel19": room("carcel19", hall("carcel19", (156, 144, 126), ((128, 116, 104), (112, 102, 92)), w=9.0, h=4.6, d=16, ceil=(96, 86, 78), seed=2081, deco="none", dais=False, win=False), f_carcel),
       "univ19": room("univ19", hall("univ19", (236, 228, 210), ((176, 130, 88), (160, 116, 78)), w=10.0, h=5.0, d=17, ceil=(238, 234, 224), seed=2082, deco="none", dais=False, win=False), f_univ)}
def p_estudio19(): im = W12.p_estudio().copy(); reg("estudio19", 470, .98); im.paste(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps", "norte19.png")).convert("RGB").resize((792, 446), Image.LANCZOS), (564, 96)); return im
def table(): return {"limia19": p_limia, "limian19": p_limian, "camino19": p_camino, "foro19": p_foro, "templo19": p_templo, "moron19": p_moron, "olisipo19": p_olisipo, "duero19": p_duero, "mino19": p_mino, "castro19": p_castro, "talabriga19": p_talabriga, "casa19": p_casa, "academia19": p_academia, "ocaso19": p_ocaso, "tumbas19": p_tumbas, "puente19": p_puente, "xinzo19": p_xinzo}
FIX = {"hades19": p_hades}


def register(BG, plate, over_sky):
    import json
    cd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plates")
    def keep(fn, n):
        def f(): r = fn(); json.dump(CAM12[n], open(os.path.join(cd, "cam_" + n + ".json"), "w")); return r
        return f
    for n, f in table().items(): BG[n] = over_sky("day", n + "_A", keep(f, n))
    for n, f in dict(IND, estudio19=p_estudio19, **FIX).items(): BG[n] = (lambda n, f: (lambda t: plate(n, f)))(n, keep(f, n))
