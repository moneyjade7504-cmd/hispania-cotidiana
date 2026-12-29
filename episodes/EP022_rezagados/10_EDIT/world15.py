# -*- coding: utf-8 -*-
"""v15 places of EP015: the fortress of the Seventh at León, its drill field, a northern farm and its furrows, the road, the river, barracks,
the forum of the levy, an arena, a besieged town, practice camps seen from the air, León today"""
import math, os, random
import numpy as np
from PIL import Image
from ink import Pen, SS, W, H, lerp, mix
from civil import OUT
from castilla import texture, ridge
import world12 as W12, world13 as W13, world14 as W14
from world12 import Scene, sh, sea, land, finish, reg, flatcam, hall, CAM12, HAZE, STONE, STONE2
from world13 import poplar, oak, reeds, room
from world14 import inside, X_, Z_, STRAW, cam_of
from rig3 import V
from fig3 import GOLD
G0, G1 = (140, 162, 98), (150, 160, 92); TILE = (186, 98, 66); LIME = (232, 222, 198)
W14.CAMS.update({"leon": ((0, 3.2, -34), 0, 3.0, 56), "leon_in": ((0, 3.2, -15), 0, 1.5, 60), "campus": ((0, 3.2, -16), 0, 1.0, 60), "foro": ((0, 2.8, -20), 0, 4.0, 60), "arena": ((0, 4.6, -22), 0, 2.0, 62), "ciudad": ((0, 2.6, -26), 0, 7.0, 60), "practica": ((0, 230, -190), 0, -49, 52), "leon_hoy": ((0, 3.2, -24), 0, 7.0, 60)})


def sierra(pen, hz, seed=1, snow=True, k=1.0):
    """the Cantabrian range behind León"""
    for j, (a, c) in enumerate(((190, (168, 184, 194)), (120, (146, 168, 168)), (64, (134, 158, 126)))): ridge(pen, hz - 30 + j * 12, a * k, c, seed=seed + j * 7, bottom=hz + 30, outline=mix(OUT, HAZE, .62 - .12 * j), w=2)


def roman_house(S, x, z, w, d, h, rot, seed, win=True): S.house(x, 0, z, w, d, h, rot, col=LIME, roof=TILE, seed=seed, win=win)


def p_leon():
    pen = Pen(); S = cam_of("leon"); S.foot = 0; S.haze = 520; flatcam(S, "leon"); hz = S.hz; sierra(pen, hz, 401); land(pen, hz - 2, H + 20, G0, G1, seed=81, n=330); r = random.Random(4)
    [poplar(pen, x, hz + 8, r.uniform(44, 66), (104, 134, 82)) for x in list(range(10, 380, 46)) + list(range(1560, W, 46))]; [roman_house(S, -44 + i * 11, 22 + (i % 3) * 9, 9.6, 8, 4.6, 0, 800 + i) for i in range(9)]
    W14.front(S, 0, [-40, -27, -14, 14, 27, 40], gate_=0.0, seed=31, sh_=1.3); S.paint(pen); return finish(pen)


def p_leon_in():
    """via praetoria: whitewashed barracks with tiled porches, headquarters at the end"""
    pen = Pen(); S = cam_of("leon_in"); S.foot = 0; S.haze = 560; flatcam(S, "leon_in"); hz = S.hz; sierra(pen, hz, 411, k=.9); land(pen, hz - 2, H + 20, (190, 176, 138), (196, 172, 130), seed=82, n=160, kind="dirt")
    S.poly([(-4.6, .02, -13), (4.6, .02, -13), (4.6, .02, 44), (-4.6, .02, 44)], (206, 188, 152), .4, bias=20, lit=1, flat=True)
    for i in range(22): z = -12 + i * 2.5; S.poly([(-4.6, .03, z), (4.6, .03, z), (4.6, .03, z + .05), (-4.6, .03, z + .05)], (170, 150, 118), 0, bias=19, lit=1, flat=True)
    for s in (-1, 1):
        for k in range(4):
            z = -3 + k * 12; roman_house(S, s * 11.4, z, 10.4, 8, 3.6, 90, 820 + k * 2 + s); a, b, xi, xo = z - 5.2, z + 5.2, s * 7.4, s * 5.4
            S.poly([(xi, 3.3, a), (xi, 3.3, b), (xo, 2.6, b), (xo, 2.6, a)], TILE, 1, bias=-.6); [S.box(V(xo, 0, a + .4 + j * 2.4), X_, Z_, .13, 2.6, .13, (170, 60, 48)) for j in range(5)]
    roman_house(S, 0, 46, 20, 12, 5.6, 0, 840, False); [S.box(V(-7.5 + i * 2.5, 0, 38.6), X_, Z_, .34, 5.0, .34, (236, 228, 208)) for i in range(7)]
    S.poly([(-8.6, 5.0, 38.2), (8.6, 5.0, 38.2), (0, 8.2, 38.2)], (216, 196, 160), 1.2, lit=1, bias=-2); S.poly([(-1.5, 0, 39.8), (1.5, 0, 39.8), (1.5, 3.8, 39.8), (-1.5, 3.8, 39.8)], (104, 66, 46), 1, lit=1, bias=-1); S.paint(pen); return finish(pen)


def p_campus():
    """the drill field: rows of posts, the rampart and the mountains"""
    pen = Pen(); S = cam_of("campus"); S.foot = 0; S.haze = 560; flatcam(S, "campus"); hz = S.hz; sierra(pen, hz, 421); land(pen, hz - 2, H + 20, (164, 160, 104), (186, 162, 112), seed=83, n=300)
    [roman_house(S, -40 + i * 13, 62, 11, 8, 4.4, 0, 850 + i) for i in range(7)]; inside(S, 42, (-34, -12, 12, 34), seed=33, L=90)
    for j in range(3):
        for i in range(9): S.box(V(-26 + i * 6.5 + (j % 2) * 3.2, 0, 14 + j * 8), X_, Z_, .11, 1.8, .11, (150, 108, 68))
    S.paint(pen); return finish(pen)


def p_aldea_n():
    """a farm in the north: round stone cabins with thatch, oaks, a dry wall"""
    pen = Pen(); hz = 470; reg("aldea_n", hz, .80); sierra(pen, hz, 431, k=.95); land(pen, hz, H + 20, G0, (164, 168, 96), seed=84, n=320); S = Scene((0, 5.0, -24), 0, 0, 56, haze=700); S.foot = 0
    r = random.Random(3); [pen.ellipse(-20 + i * 34, 600 + 8 * math.sin(i * .6), 22, 13, fill=sh((176, 168, 150), r.uniform(.85, 1.1)), outline=OUT, w=2) for i in range(60)]
    for x, z, rr in ((-13, 9, 3.2), (-21, 16, 2.8), (15, 12, 3.4)):
        S.tower(x, 0, z, rr, 2.5, col=STONE2, cren=False, taper=1.0, seed=int(x) + 60); R = rr * 1.25
        for i, a in enumerate(np.arange(0, 6.28, .4)): S.poly([(x + math.cos(a) * R, 2.3, z + math.sin(a) * R), (x + math.cos(a + .4) * R, 2.3, z + math.sin(a + .4) * R), (x, 5.6, z)], sh(STRAW, .86 + .12 * (i % 2)), .9, bias=-.6)
        S.poly([(x - .7, 0, z - rr - .05), (x + .7, 0, z - rr - .05), (x + .7, 1.9, z - rr - .05), (x - .7, 1.9, z - rr - .05)], (84, 58, 44), 1.2, lit=1, bias=-2)
    S.paint(pen); [oak(pen, x, y, s, (104, 134, 72), i) for i, (x, y, s) in enumerate(((820, 560, 70), (1010, 548, 56), (1800, 640, 110), (90, 600, 84)))]; r = random.Random(3)
    return finish(pen)


def p_surcos():
    """ploughed land running to the hills"""
    pen = Pen(); hz = 430; reg("surcos", hz, .76); sierra(pen, hz, 441, k=.9); land(pen, hz, 560, G0, G1, seed=85, n=90); pen.poly([(-40, 545), (W + 40, 530), (W + 40, H + 20), (-40, H + 20)], fill=(150, 108, 74), outline=OUT, w=3)
    for i in range(-26, 27): a, b, c, d = (960 + i * 44, 538), (960 + i * 190, H + 20), (976 + i * 44, 538), (1044 + i * 190, H + 20); pen.poly([a, c, d, b], fill=(126, 88, 62), outline=None, w=0); pen.line([a, b], (96, 66, 50), 2.4)
    r = random.Random(2); [poplar(pen, x, 545, r.uniform(40, 62), (110, 138, 80)) for x in range(20, W, 120)]; return finish(pen)


def p_camino():
    """a Roman road over the high plain, milestone, hills"""
    pen = Pen(); hz = 440; reg("camino", hz, .78); sierra(pen, hz, 451); land(pen, hz, H + 20, (176, 172, 108), (190, 170, 108), seed=86, n=300); r = random.Random(5); P = lambda u, s: (lerp(1120, 900, u ** .8) + s * lerp(16, 520, u ** 1.5), lerp(hz + 6, H + 30, u ** 1.5))
    for k, c, o in ((1.12, (150, 138, 110), None), (1.0, (206, 192, 160), OUT)): pen.poly([P(u / 20, -k) for u in range(21)] + [P(u / 20, k) for u in range(20, -1, -1)], fill=c, outline=o, w=3 if o else 0)
    for _ in range(260): u, s = r.random() ** .7, r.uniform(-.95, .95); x, y = P(u, s); z = 2 + 22 * u; pen.ellipse(x, y, z * 1.5, z * .7, fill=sh((206, 192, 160), r.uniform(.84, 1.08)), outline=sh((206, 192, 160), .66), w=1 + u)
    pen.poly([(1588, 600), (1640, 600), (1640, 470), (1634, 452), (1594, 452), (1588, 470)], fill=(216, 206, 184), outline=OUT, w=4); [pen.line([(1598, 490 + i * 22), (1630, 490 + i * 22)], (130, 116, 96), 4) for i in range(4)]
    [oak(pen, x, y, s, (112, 130, 74), i) for i, (x, y, s) in enumerate(((240, 540, 90), (470, 500, 56), (1800, 560, 84), (1420, 486, 44)))]; return finish(pen)


def p_rio():
    """the river below the camp in summer"""
    pen = Pen(); hz = 400; reg("rio15", hz, .78); sierra(pen, hz, 461, k=.9); r = random.Random(6); land(pen, hz, 470, G0, G1, seed=87, n=60); [poplar(pen, 20 + i * 74 + r.uniform(-20, 20), hz + 40, r.uniform(54, 84), (104, 140, 84)) for i in range(27)]; sea(pen, 462, 960, c0=(140, 186, 190), c1=(70, 130, 142), seed=88, n=330)
    pts = [(x, 950 + 14 * math.sin(x * .006) + 5 * math.sin(x * .03)) for x in range(-40, W + 80, 40)]; pen.poly(pts + [(W + 60, H + 40), (-40, H + 40)], fill=(176, 168, 120), outline=OUT, w=4); reeds(pen, -20, 260, 985, 36, 140, 7); reeds(pen, 1680, W + 20, 985, 36, 150, 8)
    [pen.ellipse(r.uniform(0, W), r.uniform(985, H), r.uniform(8, 22), r.uniform(5, 9), fill=sh((206, 198, 176), r.uniform(.8, 1.1)), outline=OUT, w=2) for _ in range(26)]; return finish(pen)


def p_zanja():
    """a ditch across the meadow to be leapt"""
    pen = Pen(); hz = 470; reg("zanja", hz, .82); sierra(pen, hz, 471); land(pen, hz, H + 20, G0, G1, seed=89, n=300); pen.poly([(-40, 838), (W + 40, 826), (W + 40, 930), (-40, 946)], fill=(112, 80, 58), outline=OUT, w=4); pen.poly([(-40, 890), (W + 40, 880), (W + 40, 930), (-40, 946)], fill=(82, 58, 46), outline=None, w=0); r = random.Random(3)
    [pen.ellipse(r.uniform(0, W), 828 + r.uniform(-8, 6), 26, 8, fill=sh((150, 116, 80), r.uniform(.85, 1.1)), outline=OUT, w=2) for _ in range(40)]; return finish(pen)


def p_foro():
    """the Republic: a temple over its steps, the open square of the levy"""
    pen = Pen(); S = cam_of("foro"); S.foot = 0; S.haze = 620; flatcam(S, "foro"); hz = S.hz; [ridge(pen, hz - 30 + k * 12, a, c, seed=481 + k, bottom=hz + 30, outline=mix(OUT, HAZE, .6), w=2) for k, (a, c) in enumerate(((70, (190, 186, 160)), (44, (170, 170, 124))))]; land(pen, hz - 2, H + 20, (214, 196, 154), (206, 182, 136), seed=90, n=140, kind="dirt"); T = (222, 204, 164)
    for s in (-1, 1): [S.house(s * 24, 0, 4 + k * 13, 11, 11, 6 + (k % 2) * 2, 90, col=((222, 188, 144), (206, 160, 118))[k % 2], roof=TILE, seed=860 + k * 2 + s) for k in range(3)]
    for i in range(7): S.box(V(0, i * .42, 23 + i * .8), X_, Z_, 10.6 - i * .3, .42, 6, sh(T, 1 - i * .01))
    for i in range(6): x = -8 + i * 3.2; S.tower(x, 2.94, 29.4, .62, 8, col=(236, 222, 190), cren=False, taper=.86, n=12, seed=i); S.box(V(x, 10.9, 29.4), X_, Z_, .85, .4, .85, (236, 222, 190))
    S.box(V(0, 2.94, 36), X_, Z_, 8.4, 8, 3.6, (206, 170, 126)); S.poly([(-1.6, 2.94, 32.3), (1.6, 2.94, 32.3), (1.6, 8, 32.3), (-1.6, 8, 32.3)], (104, 66, 46), 1, lit=1, bias=-1); S.box(V(0, 11.3, 31), X_, Z_, 9.8, 1.2, 4.2, T)
    S.poly([(-10.2, 12.5, 26.8), (10.2, 12.5, 26.8), (0, 16.2, 26.8)], (196, 90, 66), 1.4, lit=1, bias=-3); S.poly([(-8, 12.8, 26.7), (8, 12.8, 26.7), (0, 15.5, 26.7)], (232, 212, 170), 1, lit=1, bias=-4); S.paint(pen); return finish(pen)


def p_arena():
    """sand and stands full of people"""
    pen = Pen(); S = cam_of("arena"); S.foot = 0; S.haze = 900; flatcam(S, "arena"); hz = S.hz; n = 40; r = random.Random(7); C = [(190, 70, 56), (226, 206, 160), (96, 120, 140), (206, 160, 80), (236, 228, 208), (120, 84, 110), (110, 130, 84)]; p = lambda R, t_, yy: (math.cos(t_) * R * 1.15, yy, math.sin(t_) * R)
    for tier in range(7):
        R0, R1, y, dy = 26 + tier * 2.6, 28.6 + tier * 2.6, 3.4 + tier * 1.5, 1.5 if tier else 3.4
        for i in range(n):
            a, b = math.pi * i / n, math.pi * (i + 1) / n; S.poly([p(R0, a, y - dy), p(R0, b, y - dy), p(R0, b, y), p(R0, a, y)], (206, 180, 138) if tier else (186, 92, 66), .6); S.poly([p(R0, a, y), p(R0, b, y), p(R1, b, y), p(R1, a, y)], (220, 198, 156), .4)
            for j in range(3):
                if r.random() > .86: continue
                q = p(R0 + 1.2, a + (b - a) * (j + .5) / 3, y); S.poly([(q[0] - .42, y, q[2]), (q[0] + .42, y, q[2]), (q[0] + .34, y + .95, q[2]), (q[0] - .34, y + .95, q[2])], r.choice(C), .5, lit=1, bias=-.6); S.poly([(q[0] + .25 * math.cos(u), y + 1.18 + .27 * math.sin(u), q[2]) for u in np.linspace(0, 6.28, 8)[:-1]], (222, 176, 136), .5, lit=1, bias=-.7)
    land(pen, hz - 2, H + 20, (226, 200, 146), (216, 184, 126), seed=91, n=160, kind="dirt"); S.paint(pen); return finish(pen)


def p_ciudad():
    """wall of an enemy town"""
    pen = Pen(); S = cam_of("ciudad"); S.foot = 0; S.haze = 520; flatcam(S, "ciudad"); hz = S.hz; ridge(pen, hz - 20, 60, (186, 180, 150), seed=491, bottom=hz + 20); land(pen, hz - 2, H + 20, (186, 168, 112), (176, 150, 102), seed=92, n=260); S.wall((-46, 0, 4), (46, 0, 4), 7.4, col=(206, 176, 130), seed=3, step=6, joints=14)
    [S.tower(x, 0, 3.4, 3.4, 10.5, col=(196, 164, 118), seed=int(x) + 50) for x in (-19, 19)]; [S.house(x, 5, 18, 9, 8, 5, 0, col=(222, 196, 150), roof=TILE, seed=int(x) + 90) for x in (-30, -10, 8, 28)]; S.paint(pen); return finish(pen)


def p_practica():
    """from a plane: the grass keeps the outline of one practice camp over another, rounded like playing cards"""
    pen = Pen(); reg("practica", -900, .01); land(pen, -10, H + 20, (166, 170, 104), (150, 154, 92), seed=93, n=520); S = cam_of("practica"); S.foot = 0; S.haze = 9000; r = random.Random(8)
    for cx, cz, w, d, rot in ((-70, 10, 44, 34, 8), (-52, -26, 30, 24, -14), (20, 34, 56, 40, 20), (46, 14, 38, 30, 4), (64, -34, 34, 26, -22), (-8, -48, 28, 22, 10), (-96, 62, 36, 28, -8), (96, 66, 34, 26, 12)):
        a = math.radians(rot); c = 9; pts = []
        for sx, sz, t0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)): pts += [(sx * (w - c) + c * math.cos(math.radians(t0 + q)), sz * (d - c) + c * math.sin(math.radians(t0 + q))) for q in (0, 22, 45, 67, 90)]
        L = [S.P((cx + x * math.cos(a) - z * math.sin(a), .02, cz + x * math.sin(a) + z * math.cos(a))) for x, z in pts + pts[:1]]
        for i, (p, q) in enumerate(zip(L, L[1:])):
            m = lambda k: (lerp(p[0], q[0], k), lerp(p[1], q[1], k))
            for u, v in ([(p, m(.44)), (m(.56), q)] if i % 5 == 4 else [(p, q)]): pen.line([u, v], (118, 130, 74), 15); pen.line([(u[0] + 3, u[1] - 5), (v[0] + 3, v[1] - 5)], (190, 190, 122), 5)
    road = [(-20, 900), (700, 760), (1300, 800), (W + 20, 690)]; pen.line(road, (206, 196, 170), 26); pen.line(road, (226, 218, 196), 18); [oak(pen, r.uniform(0, W), r.choice([r.uniform(20, 120), r.uniform(960, 1060)]), r.uniform(30, 48), seed=i) for i in range(22)]; return finish(pen)


def p_leon_hoy():
    """León today: the Roman wall with its round towers, the cathedral behind"""
    pen = Pen(); S = cam_of("leon_hoy"); S.foot = 0; S.haze = 700; flatcam(S, "leon_hoy"); hz = S.hz; sierra(pen, hz, 501, k=.6); land(pen, hz - 2, H + 20, (186, 184, 174), (176, 172, 162), seed=94, n=12, kind="dirt"); L_ = (226, 206, 160); ci = lambda R, n, z: [(math.cos(a) * R, 17 + math.sin(a) * R, z) for a in np.linspace(0, 6.283, n + 1)[:-1]]
    S.box(V(0, 0, 60), X_, Z_, 11, 22, 8, L_); S.poly([(-11, 22, 51.8), (11, 22, 51.8), (0, 31, 51.8)], L_, 1.4, lit=1, bias=-2); S.poly(ci(4.4, 20, 51.7), (96, 110, 150), 1.6, lit=1, bias=-3); P = ci(4.2, 24, 51.6); [S.poly([P[i], P[i + 1], (0, 17, 51.6)], (236, 220, 180), .4, lit=1, bias=-4) for i in range(0, 24, 2)]
    for s, h in ((-1, 33), (1, 36)):
        x = s * 16; S.box(V(x, 0, 54), X_, Z_, 4.2, h, 4.2, sh(L_, .97))
        for a in (-1.6, 1.6):
            for y in (14, 24): S.poly([(x + a - .8, y, 49.7), (x + a + .8, y, 49.7), (x + a + .8, y + 4.6, 49.7), (x + a, y + 5.8, 49.7), (x + a - .8, y + 4.6, 49.7)], (84, 80, 90), 1, lit=1, bias=-3)
        for a, b, c, d in ((-4.2, -4.2, 4.2, -4.2), (4.2, -4.2, 4.2, 4.2), (-4.2, 4.2, -4.2, -4.2)): S.poly([(x + a, h, 54 + b), (x + c, h, 54 + d), (x, h + 15, 54)], sh(L_, .9), 1.1, bias=-1)
    [S.house(x, 0, 40, 12, 10, 8 + (k % 2) * 3, 0, col=((222, 180, 130), (206, 140, 100), (232, 216, 180))[k % 3], roof=TILE, seed=870 + k) for k, x in enumerate((-50, -36, 36, 50))]; S.wall((-60, 0, 14), (60, 0, 14), 7.5, col=(196, 176, 138), seed=5, step=7, joints=16)
    [S.tower(x, 0, 12.6, 3.4, 8.6, col=(206, 184, 144), seed=int(x) + 80, cren=True) for x in (-44, -28, -12, 12, 28, 44)]; S.paint(pen); return finish(pen)


def f_barraca(S, pen):
    """room of eight: bunks, shields on the wall"""
    for x, c in ((-5.0, (134, 84, 62)), (5.0, (110, 96, 70))):
        for z in (3.2, 7.4):
            for y in (.35, 1.75): S.box(V(x, y, z), X_, Z_, 1.0, .12, 1.9, (140, 98, 62)); S.box(V(x, y + .12, z), X_, Z_, .92, .14, 1.8, (226, 206, 160)); S.box(V(x, y + .2, z - .5), X_, Z_, .95, .12, 1.2, c)
            [S.box(V(x + a, 0, z + b), X_, Z_, .07, 2.5, .07, (124, 86, 56)) for a in (-1, 1) for b in (-1.9, 1.9)]
    for x in (-2.0, 2.0):
        for w, h0, h1, c, b in ((.42, 1.1, 2.5, (170, 38, 34), -1), (.12, 1.68, 1.92, GOLD, -2)): S.poly([(x - w, h0, 10.4), (x + w, h0, 10.4), (x + w, h1, 10.4), (x - w, h1, 10.4)], c, 1.4, lit=1, bias=b)
    S.poly([(-.8, 0, 10.4), (.8, 0, 10.4), (.8, 2.5, 10.4), (-.8, 2.5, 10.4)], (104, 70, 48), 1.4, lit=1, bias=-1)


def p_estudio15(): im = W12.p_estudio().copy(); reg("estudio15", 470, .98); im.paste(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps", "hispania15.png")).convert("RGB").resize((792, 446), Image.LANCZOS), (564, 96)); return im


IND = {"barraca": room("barraca", hall("barraca", (222, 200, 160), ((176, 140, 100), (164, 128, 92)), w=9.4, h=4.4, d=19, ceil=(110, 78, 54), seed=95, deco="none", dais=False), f_barraca),
       "aula": room("aula", hall("aula", (222, 204, 176), ((214, 196, 168), (150, 92, 84)), w=11, h=7, d=20, ceil=(130, 92, 62), seed=96, deco="tapestry", c1=(112, 44, 92), c2=GOLD), lambda S, pen: None)}
def table(): return {"leon": p_leon, "leon_in": p_leon_in, "campus": p_campus, "aldea_n": p_aldea_n, "surcos": p_surcos, "camino": p_camino, "rio15": p_rio, "zanja": p_zanja, "foro": p_foro, "arena": p_arena, "ciudad": p_ciudad, "practica": p_practica, "leon_hoy": p_leon_hoy}


def register(BG, plate, over_sky):
    import json
    cd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plates")
    def keep(fn, n):
        def f(): r = fn(); json.dump(CAM12[n], open(os.path.join(cd, "cam_" + n + ".json"), "w")); return r
        return f
    for n, f in table().items(): BG[n] = over_sky("day", n + "_A", keep(f, n))
    for n, f in dict(IND, estudio15=p_estudio15).items(): BG[n] = (lambda n, f: (lambda t: plate(n, f)))(n, keep(f, n))
