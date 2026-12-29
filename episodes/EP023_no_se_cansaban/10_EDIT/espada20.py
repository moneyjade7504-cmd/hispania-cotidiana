# -*- coding: utf-8 -*-
"""v20: swords drawn large on paper, at one true scale (px per cm): blade with fuller and light, hilt of its time, scabbards. ang 0 = point to the right."""
import math
import numpy as np
from civil import OUT
def mx(a, b, u): return tuple(int(p + (q - p) * u) for p, q in zip(a[:3], b[:3]))
WHITE, BLACK = (255, 255, 255), (20, 16, 16); STEEL, IRON, BRONZE, GOLD = (196, 202, 212), (140, 144, 154), (190, 138, 70), (222, 176, 84)
CM = {"hispana": 65, "xifos": 45, "gala": 82, "lacio": 72, "falcata": 50, "imperial": 48, "punal": 20, "roja": 60, "barra": 40}
HW = {"hispana": [(0, 2.5), (.16, 2.3), (.42, 2.25), (.62, 2.5), (.76, 1.9), (.90, .85), (1, 0)], "xifos": [(0, 2.0), (.25, 1.9), (.50, 2.6), (.66, 3.2), (.82, 2.2), (1, 0)], "gala": [(0, 2.4), (.5, 2.4), (.88, 2.2), (.97, 1.5), (1, .3)], "lacio": [(0, 2.4), (.5, 2.4), (.84, 2.0), (.95, 1.1), (1, 0)],
      "imperial": [(0, 3.0), (.5, 2.9), (.78, 3.0), (1, 0)], "punal": [(0, 2.4), (.3, 1.9), (.65, 2.1), (1, 0)], "roja": [(0, 2.2), (.7, 2.2), (1, .2)]}
def espada2(pen, x, y, e, kind="hispana", ang=0.0, bend=0.0, k=1.0, sombra=True, gris=0.0, hot=0.0):
    """hilt cross at (x, y); e = px per cm; k = share of the blade already seen"""
    a0 = math.radians(ang); T = lambda u, v: (x + e * (u * math.cos(a0) - v * math.sin(a0)), y + e * (u * math.sin(a0) + v * math.cos(a0))); L = CM[kind]; sm = pen.poly; col = mx(STEEL, (120, 116, 112), gris) if not hot else mx(STEEL, (255, 150, 60), hot); w1 = max(2.5, e * .30)
    if kind == "falcata":
        up = [(0, -1.9), (10, -1.7), (20, -2.1), (30, -3.0), (38, -3.0), (45, -1.4), (50, 2.2)]; dn = [(44, 4.4), (36, 4.8), (28, 3.0), (18, 1.6), (8, 1.9), (0, 2.2)]; P = up + dn
    else:
        U = np.linspace(0, 1, 40); hw = np.interp(U, [q[0] for q in HW[kind]], [q[1] for q in HW[kind]]); C, N = [], []; cx, cy, u0 = 0.0, 0.0, 0.0
        for u in U: a = bend * max(0, u - .35) / .65 * 1.5; cx += (u - u0) * L * math.cos(a); cy += (u - u0) * L * math.sin(a); u0 = u; C.append((cx, cy)); N.append((-math.sin(a), math.cos(a)))
        m = max(2, int(len(U) * k)); C, N, hw = C[:m], N[:m], hw[:m]; up = [(c[0] - n[0] * h, c[1] - n[1] * h) for c, n, h in zip(C, N, hw)]; dn = [(c[0] + n[0] * h, c[1] + n[1] * h) for c, n, h in zip(C, N, hw)][::-1]; P = up + dn
    if sombra: sm([(px + e * .9, py + e * 1.3) for px, py in [T(*p) for p in P]], fill=(60, 44, 34, 70), outline=None, w=0)
    sm([T(*p) for p in P], fill=col, outline=OUT, w=w1)
    if kind == "falcata": sm([T(*p) for p in [(2, -1.0), (20, -1.3), (32, -2.0), (44, -1.0), (47, 1.0), (38, .2), (22, -.2), (2, .2)]], fill=mx(col, BLACK, .16), outline=None, w=0); pen.line([T(*p) for p in [(2, 1.5), (18, .9), (28, 2.2), (36, 4.0), (44, 3.7)]], mx(col, WHITE, .6), e * .5)
    else:
        sm([T(c[0] + n[0] * h * .10, c[1] + n[1] * h * .10) for c, n, h in zip(C, N, hw)] + [T(*p) for p in dn], fill=mx(col, BLACK, .15), outline=None, w=0); pen.line([T(*p) for p in C[1:int(len(C) * .93)]], mx(col, BLACK, .34), max(1.5, e * .22)); pen.line([T(c[0] - n[0] * h * .70, c[1] - n[1] * h * .70) for c, n, h in list(zip(C, N, hw))[1:-2]], mx(col, WHITE, .65), max(1.5, e * .34)); pen.line([T(*p) for p in P + P[:1]], OUT, w1)
        if hot: [sm([T(c[0] + n[0] * h * s * z, c[1] + n[1] * h * s * z) for s, seq in ((1, 1), (-1, -1)) for c, n, h in list(zip(C, N, hw))[8:-1][::seq]], fill=(*q, int(255 * hot)), outline=None, w=0) for z, q in ((.86, (255, 176, 70)), (.5, (255, 232, 150)))]
    def grip(l, h, c, n=0):
        sm([T(-l, -h), T(0, -h * 1.05), T(0, h * 1.05), T(-l, h)], fill=c, outline=OUT, w=w1); [pen.line([T(-l * (i + 1) / (n + 1), -h), T(-l * (i + 1) / (n + 1), h)], mx(c, BLACK, .4), max(1.5, e * .28)) for i in range(n)]
    def ball(u, v, r, c): px, py = T(u, v); pen.ellipse(px, py, r * e, r * e, fill=c, outline=OUT, w=w1); pen.ellipse(px - r * e * .3, py - r * e * .3, r * e * .3, r * e * .28, fill=mx(c, WHITE, .6), outline=None, w=0)
    if kind in ("hispana", "roja"):
        if kind == "hispana": grip(10, 1.5, (124, 84, 54), 4); sm([T(-1.2, -3.6), T(1.2, -3.2), T(1.2, 3.2), T(-1.2, 3.6)], fill=IRON, outline=OUT, w=w1); [ball(-11.2, v, 1.25, IRON) for v in (-2.0, 2.0, 0)]
        else: sm([T(-9, -.6), T(0, -1.2), T(0, 1.2), T(-9, .6)], fill=IRON, outline=OUT, w=w1)
    elif kind == "xifos": grip(9.5, 1.5, (228, 208, 172), 3); sm([T(-1.6, -5.0), T(.8, -4.4), T(.8, 4.4), T(-1.6, 5.0)], fill=BRONZE, outline=OUT, w=w1); sm([T(-11.6, -2.4), T(-9.4, -1.8), T(-9.4, 1.8), T(-11.6, 2.4)], fill=BRONZE, outline=OUT, w=w1)
    elif kind in ("gala", "lacio"): grip(11, 1.5, (112, 74, 50), 2); pen.line([T(-1.4, -4.2), T(1.0, 0), T(-1.4, 4.2)], OUT, e * 1.9); pen.line([T(-1.4, -4.2), T(1.0, 0), T(-1.4, 4.2)], IRON, e * 1.2); [ball(-12.4, v, 1.5, BRONZE) for v in (-2.2, 2.2)]
    elif kind == "imperial": grip(9, 1.6, (232, 220, 194), 4); sm([T(-2.6, -4.4), T(0, -4.4), T(0, 4.4), T(-2.6, 4.4)], fill=(196, 160, 110), outline=OUT, w=w1); ball(-11.6, 0, 2.9, (196, 160, 110))
    elif kind == "punal": sm([T(-9.5, -1.0), T(0, -1.0), T(0, 1.0), T(-9.5, 1.0)], fill=IRON, outline=OUT, w=w1); sm([T(-.8, -3.2), T(1, -2.8), T(1, 2.8), T(-.8, 3.2)], fill=IRON, outline=OUT, w=w1); [ball(u, 0, 2.5, IRON) for u in (-4.6, -10.4)]
    elif kind == "falcata": sm([T(0, -2.0), T(-7, -1.7), T(-10.5, -2.6), T(-12.5, -.4), T(-11.6, 2.4), T(-8.6, 4.4), T(-5.6, 5.0), T(-6.6, 3.0), T(-7.2, 1.4), T(0, 2.3)], fill=(132, 88, 56), outline=OUT, w=w1); [ball(u, v, .7, GOLD) for u, v in ((-10.6, -.2), (-3, 0), (-6, 0))]; px, py = T(-10.6, 0)
    return T
def vaina2(pen, x, y, e, ang=0.0, L=63, partes=(1, 1, 1)):
    """the scabbard: leather between two metal gutters, cross straps, rings; partes = (frame, rings, baldric) seen 0..1"""
    a0 = math.radians(ang); T = lambda u, v: (x + e * (u * math.cos(a0) - v * math.sin(a0)), y + e * (u * math.sin(a0) + v * math.cos(a0))); w1 = max(2.5, e * .3); f, r, b = partes
    if b > 0:
        for u, d in ((11, -9), (24, 11)): Q = [T(u, -5), T(u + d * b, -5 - 34 * b)]; pen.line(Q, OUT, e * 3.0); pen.line(Q, (150, 96, 58), e * 2.2)
    pen.poly([T(0, -3.2), T(L * .86, -2.7), T(L, 0), T(L * .86, 2.7), T(0, 3.2)], fill=(124, 78, 50), outline=OUT, w=w1); pen.line([T(3, -.4), T(L * .88, -.4)], (160, 108, 72), e * .5)
    if f > 0:
        for s in (-1, 1): n = max(2, int(14 * f)); Q = [T(L * .86 * i / 13, s * (3.2 - .5 * i / 13)) for i in range(n)] + ([T(L, 0)] if f > .95 else []); pen.line(Q, OUT, e * 2.0); pen.line(Q, IRON, e * 1.25)
        [(pen.line([T(u, -3.4), T(u, 3.4)], OUT, e * 2.6), pen.line([T(u, -3.2), T(u, 3.2)], IRON, e * 1.8)) for u in (1, 11, 24, 42) if u < L * f]
    if r > 0:
        for u, v in ((11, -5.0), (24, -5.0), (11, 5.0), (24, 5.0))[:max(1, int(4 * r + .01))]: px, py = T(u, v); pen.ellipse(px, py, e * 1.9, e * 1.9, fill=None, outline=OUT, w=e * 1.2); pen.ellipse(px, py, e * 1.9, e * 1.9, fill=None, outline=GOLD, w=e * .7)
    return T
