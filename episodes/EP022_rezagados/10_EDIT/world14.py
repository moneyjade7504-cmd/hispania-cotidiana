# -*- coding: utf-8 -*-
"""v14 places of EP014: the Roman camp as one 3D model (ditch, turf rampart, stakes, wooden towers, four gates, streets, the empty belt of 200 feet),
seen by the attacker, by the sentry, from the street and from the sky; winter Gaul, the German marsh and forest, tent, study.
at3(plate, x, y, z) gives the screen place and the height of a man who stands at a point of the model."""
import math, os, random
import numpy as np
from PIL import Image
from ink import Pen, SS, W, H, lerp, mix
from civil import OUT
from castilla import texture, ridge
import world12 as W12, world13 as W13, rig3
from world12 import Scene, sh, sea, land, bush, finish, reg, flatcam, hall, CAM12, HAZE
from world13 import field, poplar, oak, reeds, room, _table
from rig3 import V, unit
from fig3 import WOOD, GOLD, RED, WHITE, BLACK, STEEL

TURF = (132, 128, 82); EARTH = (150, 116, 80); LOG = (150, 108, 68); SKIN_ = (178, 130, 84); STRAW = (204, 174, 108); X_, Z_, U_ = V(1, 0, 0), V(0, 0, 1), V(0, 1, 0)
RH = 2.9          # height of the rampart walk (m)
# name: (camera position, yaw, pitch, fov)
CAMS = {"ext_a": ((0, 3.2, -34), 0, 2.5, 56), "ext_b": ((0, 3.2, -34), 0, 2.5, 56), "foso": ((0, 2.3, -12.4), 0, -2.2, 68), "intv": ((0, 3.4, -17), 0, 1.0, 60), "puerta": ((0, 3.0, -17), 0, 1.5, 60), "puerta_ab": ((0, 3.0, -17), 0, 1.5, 60),
        "pext": ((0, 2.8, -24), 0, 3.0, 58), "pext_c": ((0, 2.8, -24), 0, 3.0, 58), "via": ((0, 3.2, -15), 0, 1.5, 60), "via54": ((0, 3.2, -15), 0, 1.5, 60), "adarve14": ((0, RH + 2.6, -8.4), 0, -3.0, 60), "aldea_it": ((0, 3.2, -15), 0, 1.5, 60),
        "aereo": ((0, 126, -114), 0, -48.5, 52), "aereo0": ((0, 126, -114), 0, -48.5, 52), "aereo1": ((0, 126, -114), 0, -48.5, 52), "aereo2": ((0, 126, -114), 0, -48.5, 52), "aereo54": ((0, 126, -114), 0, -48.5, 52), "mini": ((0, 126, -114), 0, -48.5, 52), "cerco": ((0, 300, -270), 0, -48, 52), "solo14": ((0, 300, -270), 0, -48, 52)}


def cam_of(name): p, y, t, f = CAMS[name.split("@")[0]]; return Scene(p, y, t, f)
_C = {}
def at3(name, x, y, z, man=1.72):
    """screen x, screen y of the feet, height in pixels"""
    n = name.split("@")[0]; S = _C.setdefault(n, cam_of(n)); a, b = S.P((x, y, z)), S.P((x, y + man, z)); return a[0], a[1], abs(a[1] - b[1]) if S.o[1] < 30 else S.f * man / S.cam(V(x, y, z))[2]


# ------------------------------------------------------------------ the parts of a camp
def stakes(S, a, b, y, h=1.2, step=.42, col=LOG, seed=1, gap=None):
    """palisade: sharpened stakes side by side"""
    a, b = V(a[0], y, a[1]), V(b[0], y, b[1]); L = float(np.linalg.norm(b - a)); n = max(2, int(L / step)); d = (b - a) / n; r = random.Random(seed)
    for i in range(n):
        p = a + d * i; hh = h * r.uniform(.90, 1.08)
        if gap and gap[0] < p[0] < gap[1]: continue
        S.poly([p, p + d * .94, p + d * .94 + U_ * hh * .84, p + d * .47 + U_ * hh, p + U_ * hh * .84], sh(col, r.uniform(.84, 1.08)), .75)
    S.poly([a + U_ * h * .45, b + U_ * h * .45, b + U_ * h * .53, a + U_ * h * .53], sh(col, .72), .5, bias=-.3)


def bank(S, a, b, out, w0=4.2, w1=2.6, h=RH, seed=1, n=8, front=True):
    """turf rampart from a to b (x, z); out = unit vector toward the enemy; its axis is the walk"""
    a, b, o = V(a[0], 0, a[1]), V(b[0], 0, b[1]), V(out[0], 0, out[1]); r = random.Random(seed)
    for i in range(n):
        p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; c = sh(TURF, r.uniform(.93, 1.05))
        for s, l0, l1 in ((1, .50, .50), (-1, .95, .50)):
            f = [p + o * s * w0 * l0, q + o * s * w0 * l0, q + o * s * w1 * l1 + U_ * h, p + o * s * w1 * l1 + U_ * h]
            if float(np.dot(np.cross(f[1] - f[0], f[2] - f[0]), S.o - f[0])) * float(np.dot(np.cross(f[1] - f[0], f[2] - f[0]), o * s + U_ * .3)) > 0:
                def sods(pen, hz, f=f, c=c, i=i, s=s):
                    q_ = random.Random(seed * 97 + i * 5 + s)
                    for k in range(1, 5): u = k / 5; A, B = f[0] + (f[3] - f[0]) * u, f[1] + (f[2] - f[1]) * u; _ln(S, pen, A, B, mix(sh(c, .76), HAZE, hz)); m = 4; [_ln(S, pen, A + (B - A) * ((j + .5 * (k % 2)) / m), f[0] + (f[3] - f[0]) * (u - .2) + (f[1] + (f[2] - f[1]) * (u - .2) - f[0] - (f[3] - f[0]) * (u - .2)) * ((j + .5 * (k % 2)) / m), mix(sh(c, .78), HAZE, hz)) for j in range(m)]
                S.poly(f, c if s > 0 else sh(c, 1.04), .9, deco=sods)
        S.poly([p + o * w1 / 2 + U_ * h, q + o * w1 / 2 + U_ * h, q - o * w1 / 2 + U_ * h, p - o * w1 / 2 + U_ * h], (176, 150, 108), .7, bias=-.1)
def _ln(S, pen, p, q, c):
    a, b = S.cam(p), S.cam(q)
    if a[2] > .6 and b[2] > .6: pen.line([S.scr(a), S.scr(b)], c, max(.5, min(2.4, 44 / a[2])))


def ditch(S, a, b, out, w=4.4, d=1.8, bias=8, n=8):
    """V-shaped ditch; its inner lip at a-b, going outward"""
    a, b, o = V(a[0], .02, a[1]), V(b[0], .02, b[1]), V(out[0], 0, out[1])
    for i in range(n):
        p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; m = o * w / 2 - U_ * d; S.poly([p, q, q + m, p + m], (124, 92, 64), .6, bias=bias, lit=.86, flat=True); S.poly([p + o * w, q + o * w, q + m, p + m], (86, 62, 48), .6, bias=bias, lit=.80, flat=True)
        S.poly([p + o * w, q + o * w, q + o * (w + 1.1), p + o * (w + 1.1)], (160, 126, 86), 0, bias=bias + .2, lit=1, flat=True)


def wtower(S, x, z, y=RH, w=1.5, h=3.6, seed=1, base=0.0):
    """wooden tower astride the rampart: posts, braces, boarded parapet"""
    r = random.Random(seed); c = LOG
    for sx in (-1, 1):
        for sz in (-1, 1): S.box(V(x + sx * w, base, z + sz * w), X_, Z_, .14, y + h + 1.1, .14, sh(c, r.uniform(.86, 1.0)))
    for (p, q) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((-1, -1), (-1, 1)), ((-1, 1), (1, 1))):
        A, B = V(x + p[0] * w, y, z + p[1] * w), V(x + q[0] * w, y, z + q[1] * w)
        for u0, u1 in ((.1, h - .2), (h - .2, .1)): a_, b_ = A + U_ * u0, B + U_ * u1; S.poly([a_, a_ + U_ * .18, b_ + U_ * .18, b_], sh(c, .84), .6, bias=-.05)
        for k in range(3): a_, b_ = A + U_ * (h + k * .36), B + U_ * (h + k * .36); S.poly([a_, b_, b_ + U_ * .34, a_ + U_ * .34], sh(c, r.uniform(.92, 1.08)), .8, bias=-.12)
    S.poly([V(x + a * w, y + h, z + b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (170, 132, 90), .6)


def gate(S, z, w=2.2, open_=0.0, out=-1, h=3.0, seed=1):
    """gateway between two towers; leaves swing inward"""
    for s in (-1, 1): wtower(S, s * (w + 1.7), z, w=1.35, h=3.3, seed=seed + s)
    S.box(V(0, h + .25, z), X_, Z_, w + .6, .34, .22, sh(LOG, .9)); S.box(V(0, RH + 1.2, z), X_, Z_, w + .4, .8, .12, LOG); [S.box(V(s * (w + .12), 0, z), X_, Z_, .16, h + .3, .2, sh(LOG, .8)) for s in (-1, 1)]
    a = math.radians(84 * open_)
    for s in (-1, 1):
        p = V(s * w, 0, z); e = V(-s * math.cos(a), 0, -out * math.sin(a)); n = 5
        for i in range(n): u0, u1 = p + e * w * i / n, p + e * w * (i + 1) / n; S.poly([u0, u1, u1 + U_ * h, u0 + U_ * h], sh((136, 94, 58), .9 + .12 * (i % 2)), .9)
        for y in (.5, 1.5, 2.5): S.poly([p + U_ * y, p + e * w + U_ * y, p + e * w + U_ * (y + .24), p + U_ * (y + .24)], (96, 70, 52), .7, bias=-.25)


def ltent(S, x, z, rot=0, l=2.6, w=1.7, h=2.3, col=SKIN_, seed=1, open_=True):
    """leather tent for eight men"""
    a = math.radians(rot); ex, ez = V(math.cos(a), 0, math.sin(a)), V(-math.sin(a), 0, math.cos(a)); c = V(x, 0, z); r = random.Random(seed); col = sh(col, r.uniform(.9, 1.06)); K = lambda i, y, j: c + ex * i * w + ez * j * l + U_ * y
    for s in (-1, 1):
        S.poly([K(s, .5, -1), K(s, .5, 1), K(0, h, 1), K(0, h, -1)], col, .9); S.poly([K(s, 0, -1), K(s, 0, 1), K(s, .5, 1), K(s, .5, -1)], sh(col, .88), .7)
        for j in (-.4, .3): S.poly([K(s, .5, j), K(0, h, j), K(0, h, j + .03), K(s, .5, j + .03)], sh(col, .72), 0, bias=-.2)
    for j in (-1, 1):
        S.poly([K(-1, 0, j), K(1, 0, j), K(1, .5, j), K(0, h, j), K(-1, .5, j)], sh(col, .94), .9, bias=-.05)
        if open_: S.poly([K(-.34, 0, j * 1.01), K(.34, 0, j * 1.01), K(0, h * .80, j * 1.01)], (70, 50, 40), .8, bias=-.4, lit=1)


def hut(S, x, z, rot=0, l=2.8, w=2.3, h=1.7, seed=1):
    """winter cabin: wattle walls, roof of straw (Caesar V 43)"""
    S.house(x, 0, z, w * 2, l * 2, h, rot, col=(170, 134, 92), roof=STRAW, seed=seed, win=False); a = math.radians(rot); ez = V(-math.sin(a), 0, math.cos(a)); ex = V(math.cos(a), 0, math.sin(a)); c = V(x, 0, z)
    for s in (-1, 1): p = c + ex * s * w * 1.02; S.poly([p - ez * .5, p + ez * .5, p + ez * .5 + U_ * 1.6, p - ez * .5 + U_ * 1.6], (74, 52, 42), .9, bias=-1.0, lit=1)
    for s in (-1, 1): p = c + ez * s * l * 1.02; S.poly([p - ex * .5, p + ex * .5, p + ex * .5 + U_ * 1.6, p - ex * .5 + U_ * 1.6], (74, 52, 42), .9, bias=-1.0, lit=1)


def praetorium(S, z, s=1.0, col=(206, 180, 140), flag=True):
    """the general's tent, a white flag before it (Polybius VI 41)"""
    S.house(0, 0, z, 9 * s, 7 * s, 2.6 * s, 0, col=col, roof=sh(col, .92), seed=5, win=False); S.poly([(-1.1 * s, 0, z - 3.55 * s), (1.1 * s, 0, z - 3.55 * s), (1.0 * s, 2.3 * s, z - 3.55 * s), (-1.0 * s, 2.3 * s, z - 3.55 * s)], (92, 52, 44), 1, lit=1, bias=-2)
    for q in (-1, 1): S.box(V(q * 2.2 * s, 0, z - 5 * s), X_, Z_, .07, 3.4 * s, .07, LOG)
    S.poly([(-2.4 * s, 3.2 * s, z - 5 * s), (2.4 * s, 3.2 * s, z - 5 * s), (2.2 * s, 2.8 * s, z - 3.5 * s), (-2.2 * s, 2.8 * s, z - 3.5 * s)], (168, 44, 40), .9, bias=-2.5)
    if flag: S.box(V(5.6 * s, 0, z - 4 * s), X_, Z_, .06, 6.2 * s, .06, LOG); S.poly([(5.7 * s, 6.1 * s, z - 4 * s), (8.0 * s, 5.8 * s, z - 4 * s), (7.8 * s, 4.6 * s, z - 4 * s), (5.7 * s, 4.7 * s, z - 4 * s)], WHITE, 1, lit=1)


def bare(pen, x, y, s, seed=1, col=(96, 78, 66), snow=False):
    """leafless winter tree"""
    r = random.Random(seed)
    def br(x0, y0, a, l, w_, k):
        x1, y1 = x0 + math.cos(a) * l, y0 - math.sin(a) * l; pen.line([(x0, y0), (x1, y1)], col, max(1.2, w_))
        if k: [br(x1, y1, a + d + r.uniform(-.15, .15), l * r.uniform(.6, .78), w_ * .62, k - 1) for d in (-.48, .42)]
    br(x, y, 1.57 + r.uniform(-.06, .06), s * .55, s * .085, 4)


def gloom(pen, hz, seed=7, n=34, x0=-20, x1=W + 20, s=(46, 80), col=(112, 102, 92)):
    r = random.Random(seed); [bare(pen, lerp(x0, x1, (i + r.random() * .6) / n), hz + r.uniform(6, 16), r.uniform(*s), seed + i, mix(col, HAZE, .28)) for i in range(n)]


# ------------------------------------------------------------------ views
WG0, WG1 = (150, 142, 108), (142, 124, 90)      # winter ground
def ground_(pen, hz, g0=WG0, g1=WG1, seed=61, snow=True):
    land(pen, hz - 2, H + 20, g0, g1, seed=seed, n=280); r = random.Random(seed)
    if snow: [pen.ellipse(r.uniform(-50, W + 50), hz + 12 + (H - hz) * r.random() ** 1.3, 60 + 120 * r.random(), 5 + 12 * r.random(), fill=(232, 234, 232, 150), outline=None, w=0) for _ in range(34)]


def front(S, z0=0.0, towers=(), seed=1, L=62, gate_=None, wall_y=RH, dz=2.4, sh_=1.2):
    """the fortified line seen from the enemy's side: ditch, bank, stakes, towers"""
    w = 0 if gate_ is None else 3.6
    for s in (-1, 1):
        a, b = (s * w, z0), (s * L, z0); ditch(S, (a[0], z0 - 1.4), (b[0], z0 - 1.4), (0, -1), n=10); bank(S, (a[0], z0 + dz), (b[0], z0 + dz), (0, -1), h=wall_y, seed=seed + s, n=14); stakes(S, (a[0] if w else 0, z0 + dz - 1.15), (b[0], z0 + dz - 1.15), wall_y, sh_, seed=seed * 3 + s)
    for i, x in enumerate(towers): wtower(S, x, z0 + dz + .4, seed=seed + i, h=4.0)
    if gate_ is not None: S.poly([(-3.4, .03, z0 - 9), (3.4, .03, z0 - 9), (3.0, .03, z0 + 12), (-3.0, .03, z0 + 12)], (172, 138, 96), .4, bias=6, lit=1, flat=True); gate(S, z0 + dz, open_=gate_, out=-1, seed=seed)


def p_ext(name, n):
    def f():
        pen = Pen(); S = cam_of(name); S.foot = 0; S.haze = 420; flatcam(S, name); hz = S.hz; ridge(pen, hz - 26, 46, (170, 170, 160), seed=301, bottom=hz + 20, outline=mix(OUT, HAZE, .6), w=2); gloom(pen, hz, 11); ground_(pen, hz); r = random.Random(4)
        for i in range(13): hut(S, -44 + i * 7.4 + r.uniform(-1, 1), 20 + (i % 3) * 7, r.choice([0, 90]), h=3.4, seed=700 + i)
        T = [-7, 7] if n == 0 else [-46, -38.5, -31, -23.5, -16, -8.6, 8.6, 16, 23.5, 31, 38.5, 46]; front(S, 0, T, gate_=0.0, seed=3)
        if n: [wtower(S, -42 + i * 9.3, 46, w=1.6, h=6.0, seed=i, y=2) for i in range(10)]
        S.paint(pen); return finish(pen)
    return f


def p_foso():
    pen = Pen(); S = cam_of("foso"); S.foot = 0; S.haze = 420; flatcam(S, "foso"); hz = S.hz; gloom(pen, hz - 30, 12, 26); ground_(pen, hz, seed=62); front(S, 0, [-13, 13], seed=5, L=40, dz=2.2, sh_=.95); S.paint(pen); r = random.Random(3)
    for i in range(16): a = S.P((r.uniform(-16, 16), .05, r.uniform(-6.4, -7.6))); pen.ellipse(a[0], a[1], 26, 9, fill=sh(EARTH, r.uniform(.8, 1.1)), outline=OUT, w=2)
    return finish(pen)


def inside(S, z=20.0, towers=(), gate_=None, seed=1, L=70):
    """the line seen from within: the back of the bank, the walk, the stakes beyond"""
    w = 0 if gate_ is None else 3.6
    for s in (-1, 1):
        bank(S, (s * w, z), (s * L, z), (0, 1), seed=seed + s, n=14); stakes(S, (s * w, z + 1.15), (s * L, z + 1.15), RH, seed=seed * 3 + s)
        for k in range(3): x = s * (14 + k * 19); [S.box(V(x, j * RH / 6, z - 4.0 + j * .52), X_, Z_, 1.0, RH / 6, .30, (166, 126, 84)) for j in range(6)]      # steps up to the walk
    for i, x in enumerate(towers): wtower(S, x, z, seed=seed + i, h=3.8)
    if gate_ is not None: S.poly([(-3.0, .03, -14), (3.0, .03, -14), (3.0, .03, z + 30), (-3.0, .03, z + 30)], (184, 152, 108), .3, bias=9, lit=1, flat=True); gate(S, z, open_=gate_, out=1, seed=seed)


def p_intv():
    """the empty belt between tents and rampart"""
    pen = Pen(); S = cam_of("intv"); S.foot = 0; S.haze = 600; flatcam(S, "intv"); hz = S.hz; [ridge(pen, hz - 46 + k * 20, a, c, seed=311 + k, bottom=hz + 20, outline=mix(OUT, HAZE, .6), w=2) for k, (a, c) in enumerate(((70, (166, 178, 170)), (40, (148, 160, 132))))]; land(pen, hz - 2, H + 20, (172, 160, 108), (184, 160, 112), seed=63, n=260); inside(S, 24, (-22, 0, 22), seed=7)
    for s in (-1, 1): ltent(S, s * 9.0, -5.5, 0, seed=s + 5); ltent(S, s * 13.2, -5.5, 0, seed=s + 8)
    S.paint(pen); return finish(pen)


def p_puerta(name, op):
    def f():
        pen = Pen(); S = cam_of(name); S.foot = 0; S.haze = 600; flatcam(S, name); hz = S.hz; [ridge(pen, hz - 40 + k * 20, a, c, seed=321 + k, bottom=hz + 20, outline=mix(OUT, HAZE, .6), w=2) for k, (a, c) in enumerate(((60, (160, 170, 166)), (36, (132, 144, 122))))]; land(pen, hz - 2, H + 20, (158, 148, 106), (168, 146, 104), seed=64, n=240); inside(S, 13, (-19, 19), gate_=op, seed=9, L=50)
        for s in (-1, 1): ltent(S, s * 10.5, -3.0, 0, seed=s + 15); ltent(S, s * 15.0, -3.0, 0, seed=s + 18)
        S.paint(pen); return finish(pen)
    return f


def p_pext(name, op, dz=0):
    def f():
        pen = Pen(); S = cam_of(name); S.foot = 0; S.haze = 420; flatcam(S, name); hz = S.hz; gloom(pen, hz - 10, 13, 30); ground_(pen, hz, seed=65); r = random.Random(8)
        if op > .3: [ltent(S, s * 6.2, 14 + k * 6, 90, seed=k + s) for s in (-1, 1) for k in range(4)]; praetorium(S, 44, 1.2)
        front(S, 0, (-17, 17), gate_=op, seed=11, L=50); S.paint(pen); return finish(pen)
    return f


def p_via(name="via", huts=False):
    """the main street: tents by units on both sides, the general's tent at the end"""
    def f():
        pen = Pen(); S = cam_of(name); S.foot = 0; S.haze = 520; flatcam(S, name); hz = S.hz; [ridge(pen, hz - 50 + k * 22, a, c, seed=331 + k, bottom=hz + 20, outline=mix(OUT, HAZE, .6), w=2) for k, (a, c) in enumerate(((70, (170, 180, 170)), (40, (150, 160, 130))))]
        if huts: gloom(pen, hz, 14); ground_(pen, hz, seed=66)
        else: land(pen, hz - 2, H + 20, (176, 160, 112), (186, 160, 114), seed=66, n=240)
        S.poly([(-5.2, .02, -13), (5.2, .02, -13), (5.2, .02, 40), (-5.2, .02, 40)], (196, 166, 122) if not huts else (162, 134, 98), .3, bias=20, lit=1, flat=True)
        for s in (-1, 1):
            for k in range(7):
                z = -4.5 + k * 5.2
                if huts: hut(S, s * (9.8 + (k % 2) * .3), z, 0, l=2.2, w=2.6, h=2.0, seed=740 + k * 2 + s)
                else: ltent(S, s * 8.6, z, 90, l=2.6, w=1.9, seed=k * 2 + s); ltent(S, s * 14.6, z, 90, l=2.6, w=1.9, seed=k * 3 + s + 40)
            if not huts: S.box(V(s * 5.9, 0, 8), X_, Z_, .06, 3.2, .06, LOG); S.poly([(s * 5.9, 3.1, 8), (s * 5.9 - s * 1.2, 2.9, 8), (s * 5.9 - s * 1.2, 2.2, 8), (s * 5.9, 2.3, 8)], (168, 40, 38), .9, lit=1)
        praetorium(S, 38, 1.1); stakes(S, (-60, 60), (60, 60), 2.6, 2.0, step=.8, seed=3); S.paint(pen); return finish(pen)
    return f


def p_adarve():
    """on the rampart walk, looking out over the stakes: dark fields, the enemy's side"""
    pen = Pen(); S = cam_of("adarve14"); S.foot = 0; S.haze = 420; flatcam(S, "adarve14", RH); hz = S.hz; [ridge(pen, hz - 40 + k * 22, a, c, seed=341 + k, bottom=hz + 20, outline=mix(OUT, HAZE, .6), w=2) for k, (a, c) in enumerate(((70, (160, 168, 160)), (40, (138, 146, 120))))]; gloom(pen, hz + 4, 15, 40, s=(30, 52)); land(pen, hz + 4, 760, WG0, (134, 124, 88), seed=67, n=160)
    S.poly([(-30, RH, -7), (30, RH, -7), (30, RH, 1.3), (-30, RH, 1.3)], (178, 150, 108), .5, bias=3, lit=1, flat=True); stakes(S, (-30, 1.2), (30, 1.2), RH - .3, 1.75, seed=21)
    for s in (-1, 1):
        for sx in (0, 3.2): S.box(V(s * (8.6 + sx), RH, .3), X_, Z_, .16, 5.4, .16, sh(LOG, .9))
        for k in range(3): S.box(V(s * 10.2, RH + 3.2 + k * .40, .2), X_, Z_, 1.8, .37, .08, sh(LOG, .95 + .06 * k))
    r = random.Random(4); S.paint(pen)
    for _ in range(70): x, y = r.uniform(0, W), r.uniform(930, H); pen.ellipse(x, y, 5 + r.random() * 9, 3 + r.random() * 3, fill=sh((178, 150, 108), r.uniform(.8, 1.12)), outline=None, w=0)
    return finish(pen)


# ------------------------------------------------------------------ from the sky: the square of Polybius and Josephus
A_ = 50.0          # half side of the rampart (m, reduced: the empty belt keeps its true share)
def p_aereo(name="aereo", stage=3, huts=False, mini=False):
    def f():
        pen = Pen(); reg(name, -900, .02); land(pen, -10, H + 20, (160, 160, 108) if not huts else WG0, (150, 150, 98) if not huts else WG1, seed=71, n=560); S = cam_of(name); S.foot = 0; S.haze = 9000; a = A_ if not mini else 27.0; r = random.Random(9)
        pen.poly([(-40, 90), (500, 60), (1200, 84), (W + 40, 50), (W + 40, 78), (1200, 112), (500, 92), (-40, 122)], fill=(192, 168, 122), outline=None)
        if stage == 0: [S.rubble(r.uniform(-60, 60), 0, r.uniform(-50, 50), 3, 3, 2, seed=i, col=(140, 136, 92), s0=.8, s1=2.2) for i in range(16)]
        if stage >= 1:
            S.poly([(-a, .01, -a), (a, .01, -a), (a, .01, a), (-a, .01, a)], (188, 166, 118), 0, bias=40, lit=1, flat=True)
            for p, q, o in (((-a, -a), (a, -a), (0, -1)), ((-a, a), (a, a), (0, 1)), ((-a, -a), (-a, a), (-1, 0)), ((a, -a), (a, a), (1, 0))):
                d = ((q[0] - p[0]) / (2 * a), (q[1] - p[1]) / (2 * a))
                for s in (-1, 1):
                    m = (d[0] * 3.4 * s, d[1] * 3.4 * s); e = p if s < 0 else q; u = (e[0] + o[0] * 2.5, e[1] + o[1] * 2.5); ditch(S, (m[0] + o[0] * (a + 2.5), m[1] + o[1] * (a + 2.5)), (u[0] + d[0] * s * 4, u[1] + d[1] * s * 4), o, w=4.5, d=1.6, bias=20, n=5); bank(S, (m[0] + o[0] * a, m[1] + o[1] * a), e, o, seed=3, n=5, w0=5, w1=3); stakes(S, (m[0] + o[0] * (a + 1.3), m[1] + o[1] * (a + 1.3)), (e[0] + o[0] * 1.3, e[1] + o[1] * 1.3), RH, 1.7, step=1.5, seed=3)
                    wtower(S, o[0] * a + d[0] * s * 4.6, o[1] * a + d[1] * s * 4.6, w=1.5, h=3.2, seed=3); (wtower(S, o[0] * a + d[0] * s * a * .52, o[1] * a + d[1] * s * a * .52, w=1.4, h=3.2, seed=5) if not mini else None)
            [wtower(S, sx * a, sz * a, w=1.7, h=3.6, seed=8) for sx in (-1, 1) for sz in (-1, 1)]
        if stage >= 2:
            c = (208, 180, 134); rw = 2.6 if not mini else 1.2; S.poly([(-rw, .02, -a - 14), (rw, .02, -a - 14), (rw, .02, a + 14), (-rw, .02, a + 14)], c, 0, bias=19, lit=1, flat=True); S.poly([(-a - 14, .02, -rw), (a + 14, .02, -rw), (a + 14, .02, rw), (-a - 14, .02, rw)], c, 0, bias=19, lit=1, flat=True); praetorium(S, 9 if not mini else 5, 1.0 if not mini else .7)
        if stage >= 3:
            b = a * .56 if not mini else a * .78; nx = 5 if not mini else 5; sx_, sz_ = (b - 6.5) / (nx - .4), 5.6 if not mini else 5.0
            for qx in (-1, 1):
                for qz in (-1, 1):
                    for i in range(nx):
                        for j in range(5 if not mini else 4):
                            x = qx * (5.4 + i * sx_) if not mini else qx * (3.6 + i * 4.0); z = qz * (5.6 + j * sz_) if not mini else qz * (3.8 + j * 4.6)
                            if abs(x) < 11 and 4 < z < 16 and not mini: continue
                            if abs(x) > b or abs(z) > b or (mini and abs(x) < 7 and 1 < z < 10): continue
                            (hut if huts else ltent)(S, x, z, 0, l=1.9, w=1.5, h=2.1, seed=i * 5 + j)
        S.paint(pen); [oak(pen, x, y, s, seed=i) for i, (x, y, s) in enumerate(((70, 190, 60), (170, 150, 52), (1800, 170, 62), (1700, 120, 50), (70, 1040, 90), (1860, 1030, 90)))] if not huts else [bare(pen, x, y, s, i) for i, (x, y, s) in enumerate(((70, 200, 90), (170, 160, 80), (1800, 180, 90), (1700, 130, 76), (70, 1040, 130), (1860, 1030, 130)))]
        return finish(pen)
    return f


def p_cerco(name="cerco", ring=True):
    """the camp of Cicero inside the ring the Nervii built around it (V 42)"""
    pen = Pen(); reg(name, -900, .01); land(pen, -10, H + 20, WG0, WG1, seed=72, n=600); S = cam_of(name); S.foot = 0; S.haze = 9000; a = A_; r = random.Random(5)
    S.poly([(-a, .01, -a), (a, .01, -a), (a, .01, a), (-a, .01, a)], (182, 160, 116), .6, bias=60, lit=1, flat=True)
    for p, q, o in (((-a, -a), (a, -a), (0, -1)), ((-a, a), (a, a), (0, 1)), ((-a, -a), (-a, a), (-1, 0)), ((a, -a), (a, a), (1, 0))): ditch(S, (p[0] + o[0] * 3, p[1] + o[1] * 3), (q[0] + o[0] * 3, q[1] + o[1] * 3), o, w=5, bias=30); bank(S, p, q, o, w0=6, w1=3, n=6); stakes(S, p, q, RH, 2.2, step=3, seed=2); [wtower(S, p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, w=2, h=5, seed=4) for u in (0, .2, .4, .6, .8)]
    [hut(S, x * 10.5, z * 10.5, 0, l=3, w=3, h=2.4, seed=x * 7 + z) for x in range(-3, 4) for z in range(-3, 4)]; n = 40
    for i in range(n if ring else 0):
        t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; R = lambda t, k=0: (math.cos(t) * (132 + k), math.sin(t) * (128 + k)); p, q = R(t0), R(t1); o = (-math.cos((t0 + t1) / 2), -math.sin((t0 + t1) / 2)); ditch(S, (p[0] + o[0] * 4, p[1] + o[1] * 4), (q[0] + o[0] * 4, q[1] + o[1] * 4), o, w=7, bias=30, n=1); bank(S, p, q, o, w0=8, w1=4, h=3.6, n=1, seed=i); stakes(S, p, q, 3.6, 2.4, step=3.2, seed=i)
    S.paint(pen); [bare(pen, r.uniform(-20, W + 20), r.choice([r.uniform(30, 130), r.uniform(960, 1080)]), r.uniform(50, 90), i) for i in range(26)]; return finish(pen)


# ------------------------------------------------------------------ open country
def p_inv(name="inv_gal", hz=500):
    def f():
        pen = Pen(); reg(name, hz, .80); [ridge(pen, hz - 40 + i * 22, a, c, seed=351 + i, bottom=hz + 40, outline=mix(OUT, HAZE, .6), w=2) for i, (a, c) in enumerate(((90, (176, 178, 174)), (54, (154, 154, 138))))]; gloom(pen, hz + 2, 16, 44); ground_(pen, hz, seed=73); return finish(pen)
    return f


def fir(pen, x, y, s, col=(74, 96, 74)):
    pen.poly([(x - s * .05, y), (x + s * .05, y), (x + s * .05, y - s * .4), (x - s * .05, y - s * .4)], fill=(88, 66, 50), outline=OUT, w=max(1, s * .015))
    for k in range(4): w_, b = s * (.42 - k * .085), y - s * (.22 + k * .36); pen.poly([(x - w_, b), (x + w_, b), (x, b - s * .62)], fill=sh(col, .92 + k * .05), outline=OUT, w=max(1, s * .018))


def p_pantano():
    """the Long Bridges: a causeway of planks through the bog, woods on the slope (Tacitus I 63)"""
    pen = Pen(); hz = 440; reg("pontes", hz, .74); ridge(pen, hz - 50, 60, (146, 156, 146), seed=361, bottom=hz + 40, outline=mix(OUT, HAZE, .6), w=2); r = random.Random(6); [fir(pen, x, hz + 20 + r.uniform(-6, 12), r.uniform(70, 120), mix((74, 96, 74), HAZE, .22)) for x in range(-10, W + 40, 44)]; land(pen, hz + 8, H + 20, (126, 130, 92), (112, 112, 78), seed=74, n=240)
    for x, y, a, b in ((260, 560, 260, 24), (1500, 580, 320, 28), (420, 760, 330, 44), (1560, 820, 360, 56), (240, 980, 360, 60), (900, 540, 180, 14)): pen.ellipse(x, y, a, b, fill=(92, 108, 104), outline=sh((112, 112, 78), .6), w=3); [pen.line([(x + r.uniform(-.7, .6) * a, y + r.uniform(-.5, .5) * b), (x + r.uniform(-.1, .7) * a, y + r.uniform(-.5, .5) * b)], (156, 172, 166), 3) for _ in range(4)]
    P = lambda u, s: (lerp(1010, 900, u) + s * lerp(34, 330, u ** 1.3), lerp(hz + 22, H + 20, u ** 1.3)); n = 26
    for i in range(n): a, b = i / n, (i + .9) / n; pen.poly([P(a, -1), P(a, 1), P(b, 1), P(b, -1)], fill=sh((150, 112, 74), r.uniform(.84, 1.08)), outline=OUT, w=1 + 3 * a)
    reeds(pen, -20, 480, 900, 70, 140, 3); reeds(pen, 1420, W + 20, 930, 60, 150, 4); reeds(pen, 300, 700, 640, 34, 50, 5); reeds(pen, 1250, 1800, 690, 40, 60, 6); return finish(pen)


def p_bosque(name="bosque14", green=False):
    """a hollow way through the wood: trunks on both slopes"""
    def f():
        pen = Pen(); hz = 430; reg(name, hz, .82); c0, c1 = ((134, 136, 92), (126, 116, 78)) if green else ((156, 140, 108), (150, 118, 82)); pen.poly([(-20, 150), (W + 20, 150), (W + 20, hz + 60), (-20, hz + 60)], fill=(122, 140, 120) if green else (176, 172, 164), outline=None); r = random.Random(13)
        for lay in range(4):
            u = lay / 3; y = lerp(hz + 8, hz + 130, u ** 1.5); cc = mix((84, 92, 72) if green else (104, 88, 76), (150, 160, 146) if green else (190, 186, 178), .62 - .52 * u)
            if lay == 0: land(pen, hz, H + 20, c0, c1, seed=75, n=260)
            for k in range(26 - lay * 5):
                x = lerp(-60, W + 60, (k + r.random() * .8) / (26 - lay * 5))
                if abs(x - 960) < 120 + 330 * u: continue
                w_ = lerp(9, 46, u); (fir(pen, x, y + r.uniform(-8, 8), lerp(210, 640, u), mix((74, 100, 76), (150, 160, 146), .55 - .5 * u)) if green and k % 2 else (pen.poly([(x - w_, y), (x + w_, y), (x + w_ * .6, -20), (x - w_ * .6, -20)], fill=cc, outline=OUT, w=1 + 2 * u), [pen.line([(x, y - 260 * (.5 + u) - j * 70), (x + s * w_ * 5, y - 330 * (.5 + u) - j * 80)], cc, max(2, w_ * .34)) for j in range(3) for s in (-1, 1)]))
        for s in (-1, 1): pen.poly([(960 + s * 1000, hz + 40), (960 + s * 420, hz + 96), (960 + s * 620, 800), (960 + s * 1000, H + 20)], fill=sh(c1, .92), outline=OUT, w=3)
        for _ in range(170): y = hz + 20 + (H - hz) * r.random() ** 1.2; pen.ellipse(r.uniform(0, W), y, 4 + 10 * (y - hz) / 640, 2 + 5 * (y - hz) / 640, fill=r.choice([(176, 120, 66), (150, 96, 58), (196, 150, 90)]) if not green else sh(c1, r.uniform(.8, 1.2)), outline=None, w=0)
        if not green: [pen.ellipse(r.uniform(0, W), hz + 60 + 560 * r.random(), 90, 13, fill=(234, 236, 234, 150), outline=None, w=0) for _ in range(16)]
        return finish(pen)
    return f


def p_aldea():
    """an Italic village: stone houses with tiles, a door to come home to"""
    pen = Pen(); S = cam_of("aldea_it"); S.foot = 0; S.haze = 700; flatcam(S, "aldea_it"); hz = S.hz; [ridge(pen, hz - 90 + k * 40, a, c, seed=371 + k, bottom=hz + 20, outline=mix(OUT, HAZE, .6), w=2) for k, (a, c) in enumerate(((110, (176, 184, 172)), (60, (160, 162, 116))))]; W12.cypress(pen, 420, hz + 10, 60); W12.cypress(pen, 1500, hz + 12, 70); W12.cypress(pen, 1590, hz + 12, 56); land(pen, hz - 2, H + 20, (190, 172, 122), (200, 172, 124), seed=76, n=220, kind="dirt")
    for x, z, w, d, h, rot in ((7.2, 6, 10, 8, 4.4, 0), (-11, 4, 8, 9, 4.2, 90), (-6, 22, 9, 8, 4.6, 0), (14, 24, 9, 8, 4.2, 0), (3, 34, 9, 8, 4.2, 0)): S.house(x, 0, z, w, d, h, rot, col=(222, 200, 160), roof=(180, 100, 68), seed=int(x * 3) + 60)
    S.poly([(5.6, 0, 1.95), (7.6, 0, 1.95), (7.6, 2.5, 1.95), (5.6, 2.5, 1.95)], (104, 70, 48), 1.2, lit=1, bias=-3); S.paint(pen); return finish(pen)


# ------------------------------------------------------------------ rooms
def p_tienda_rom():
    """inside a commander's tent: leather, poles, a table with plans"""
    pen = Pen(); reg("tienda_rom", 450, .96); c = (186, 140, 94); pen.poly([(0, 0), (W, 0), (W, H), (0, H)], fill=sh(c, .8), outline=None); n = 18
    for i in range(n): a, b = -420 + i * (W + 840) / n, -420 + (i + 1) * (W + 840) / n; pen.poly([(960 + (a - 960) * .22, -20), (960 + (b - 960) * .22, -20), (b, 380), (a, 380)], fill=sh(c, 1.02 if i % 2 else .95), outline=sh(c, .6), w=2.5); pen.poly([(a, 380), (b, 380), (960 + (b - 960) * .92, 770), (960 + (a - 960) * .92, 770)], fill=sh(c, .86 if i % 2 else .80), outline=sh(c, .55), w=2.5)
    pen.line([(-20, 380), (W + 20, 380)], OUT, 5); pen.poly([(730, 770), (800, 470), (960, 400), (1120, 470), (1190, 770)], fill=(176, 186, 180), outline=OUT, w=5); pen.poly([(748, 690), (1172, 690), (1190, 770), (730, 770)], fill=(160, 146, 106), outline=None); [pen.poly([(x, 690), (x + 50, 620), (x + 100, 690)], fill=SKIN_, outline=OUT, w=3) for x in (790, 900, 1030)]
    for s in (1, -1): pen.poly([(960 + s * 40, 404), (960 + s * 170, 470), (960 + s * 262, 770), (960 + s * 176, 770), (960 + s * 130, 560)], fill=sh(c, .95), outline=OUT, w=4); x = 960 + s * 520; pen.poly([(x - 13, -20), (x + 13, -20), (x + 13, 800), (x - 13, 800)], fill=LOG, outline=OUT, w=4)
    land(pen, 768, H + 20, (166, 134, 94), (150, 116, 80), seed=23, n=60, kind="dirt"); pen.poly([(360, 800), (1560, 800), (1800, H + 20), (120, H + 20)], fill=(134, 44, 42), outline=OUT, w=4); pen.poly([(420, 818), (1500, 818), (1700, H + 20), (220, H + 20)], fill=(150, 56, 50), outline=GOLD, w=5)
    for x, w_ in ((250, 150), (1660, 160)): pen.poly([(x - w_ / 2, 690), (x + w_ / 2, 690), (x + w_ / 2, 800), (x - w_ / 2, 800)], fill=(126, 84, 54), outline=OUT, w=4); [pen.line([(x - w_ / 2, y), (x + w_ / 2, y)], (86, 60, 44), 5) for y in (720, 770)]
    for x in (440, 1480): pen.line([(x, 800), (x, 560)], OUT, 12); pen.line([(x, 800), (x, 560)], (190, 138, 70), 7); pen.poly([(x - 34, 560), (x + 34, 560), (x + 18, 580), (x - 18, 580)], fill=(190, 138, 70), outline=OUT, w=3); pen.poly([(x - 10, 558), (x, 514), (x + 10, 558)], fill=(255, 206, 110), outline=(226, 120, 50), w=3)
    return texture(pen.result().convert("RGB"), seed=24, s=.03)


def f_scrib(S, pen):
    """a Roman writer's room: painted panels, shelves of scrolls"""
    z = 9.4
    for x in (-5.4, -1.8, 1.8, 5.4):
        if abs(x) > 3: S.poly([(x - 1.5, .9, z), (x + 1.5, .9, z), (x + 1.5, 4.1, z), (x - 1.5, 4.1, z)], (70, 60, 60), 1.4, lit=1, bias=4); S.poly([(x - 1.35, 1.05, z - .02), (x + 1.35, 1.05, z - .02), (x + 1.35, 3.95, z - .02), (x - 1.35, 3.95, z - .02)], (150, 52, 44), 1, lit=1, bias=3)
    for x in (-5.0, 5.0):
        S.box(V(x, 0, 7.6), X_, Z_, 1.7, 3.6, .45, (140, 96, 60)); r = random.Random(int(x) + 30)
        for k in range(4):
            S.poly([(x - 1.55, .25 + k * .85, 7.1), (x + 1.55, .25 + k * .85, 7.1), (x + 1.55, .95 + k * .85, 7.1), (x - 1.55, .95 + k * .85, 7.1)], (84, 58, 44), 1, lit=1, bias=-1)
            for j in range(9): a = x - 1.4 + j * .35; b = .30 + k * .85; S.poly([(a + .15 * math.cos(q) + .12, b + .16 + .15 * math.sin(q), 7.05) for q in np.linspace(0, 6.28, 9)[:-1]], sh((232, 214, 170), r.uniform(.85, 1.05)), 1, lit=1, bias=-2); S.poly([(a + .12 + .04 * math.cos(q), b + .16 + .04 * math.sin(q), 7.0) for q in np.linspace(0, 6.28, 6)[:-1]], (110, 70, 50), .4, lit=1, bias=-3)
    S.poly([(-1.5, 1.6, z), (1.5, 1.6, z), (1.5, 4.6, z), (-1.5, 4.6, z)], (186, 210, 214), 1.6, lit=1, bias=3); S.poly([(-1.5, 1.6, z - .02), (1.5, 1.6, z - .02), (1.5, 2.4, z - .02), (-1.5, 2.2, z - .02)], (150, 162, 116), 1, lit=1, bias=2); S.poly([(-.06, 1.6, z - .05), (.06, 1.6, z - .05), (.06, 4.6, z - .05), (-.06, 4.6, z - .05)], (120, 84, 56), 1, lit=1, bias=1)


def p_estudio14():
    im = W12.p_estudio().copy(); reg("estudio14", 470, .98); im.paste(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps", "imperio14.png")).convert("RGB").resize((792, 446), Image.LANCZOS), (564, 96)); return im


IND = {"tienda_rom": p_tienda_rom, "scrib": room("scrib", hall("scrib", (196, 92, 66), ((206, 190, 160), (176, 150, 118)), w=10, h=5.4, d=18, ceil=(120, 84, 58), seed=81, deco="none", dais=False), f_scrib)}


def table():
    return {"ext_a": p_ext("ext_a", 0), "ext_b": p_ext("ext_b", 1), "foso": p_foso, "intv": p_intv, "puerta": p_puerta("puerta", 0.0), "puerta_ab": p_puerta("puerta_ab", 1.0), "pext": p_pext("pext", 1.0), "pext_c": p_pext("pext_c", 0.0), "via": p_via(), "via54": p_via("via54", True), "adarve14": p_adarve,
            "aereo0": p_aereo("aereo0", 0), "aereo1": p_aereo("aereo1", 1), "aereo2": p_aereo("aereo2", 2), "aereo": p_aereo(), "aereo54": p_aereo("aereo54", 3, True), "mini": p_aereo("mini", 3, False, True), "cerco": p_cerco, "solo14": lambda: p_cerco("solo14", False), "inv_gal": p_inv(), "pontes": p_pantano, "bosque14": p_bosque(), "selva": p_bosque("selva", True), "aldea_it": p_aldea,
            "llano14": field("llano14", deco="trees", g0=(160, 160, 104), g1=(176, 158, 106), seed=47), "cerro14": field("cerro14", far=((150, (186, 178, 150)), (90, (176, 160, 110))), g0=(186, 164, 108), g1=(178, 148, 98), seed=49)}


def register(BG, plate, over_sky):
    import json
    cd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plates")
    def keep(fn, n):
        def f(): r = fn(); json.dump(CAM12[n], open(os.path.join(cd, "cam_" + n + ".json"), "w")); return r
        return f
    for n, f in table().items(): BG[n] = over_sky("day", n + "_A", keep(f, n))
    for n, f in dict(IND, estudio14=p_estudio14).items(): BG[n] = (lambda n, f: (lambda t: plate(n, f)))(n, keep(f, n))
