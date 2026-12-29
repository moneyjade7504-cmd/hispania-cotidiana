# -*- coding: utf-8 -*-
"""v21: javelins drawn large on paper at one true scale (px per cm). Origin (x, y) = where the iron leaves the wood; ang 0 = point to the right."""
import math
import numpy as np
from civil import OUT
from espada20 import mx, STEEL, IRON, BRONZE, GOLD, WHITE, BLACK
MAD, MAD2 = (176, 128, 80), (146, 102, 62); HAFT, EXP = 133, 66


def _T(x, y, e, ang): a = math.radians(ang); return lambda u, v: (x + e * (u * math.cos(a) - v * math.sin(a)), y + e * (u * math.sin(a) + v * math.cos(a)))
def eje(L, bend=0.0, desde=.74, n=44):
    """axis of the shank in cm, bent close to the point"""
    P, c, q = [], (0.0, 0.0), 0.0
    for i in range(n + 1): u = i / n; a = bend * min(1, max(0, (u - desde) / (1 - desde) * 1.25)); P.append((c[0], c[1], a)); c = (c[0] + L / n * math.cos(a), c[1] + L / n * math.sin(a))
    return P
def punta2(pen, T, u, v, a, s=1.0, w=2.5, barbas=False):
    """the small pyramid, wider than what comes behind it"""
    M = lambda p, q: T(u + s * (p * math.cos(a) - q * math.sin(a)), v + s * (p * math.sin(a) + q * math.cos(a)))
    if barbas: [pen.poly([M(1, z * .4), M(-4.2, z * 2.6), M(-1.4, z * .7)], fill=IRON, outline=OUT, w=w) for z in (-1, 1)]
    pen.poly([M(-.8, 0), M(.8, -1.35), M(5.2, 0), M(.8, 1.35)], fill=STEEL, outline=OUT, w=w); pen.poly([M(-.8, 0), M(.8, 1.35), M(5.2, 0)], fill=mx(STEEL, BLACK, .22), outline=None, w=0); pen.line([M(-.6, 0), M(5.0, 0)], mx(STEEL, WHITE, .7), max(1.5, w * .6))
def pilum2(pen, x, y, e, ang=0.0, haft=1.0, iron=1.0, bend=0.0, ghost=0.0, rem=("h", "h"), barbas=False, sombra=True, colgado=0.0, tow=0.0, fuego=None, corto=None, punta=1.0, L=EXP, H_=HAFT, quiebre=.74, pez=0.0):
    """haft / iron = share already seen; ghost = the iron hidden inside the wood shows through; rem = rivets h iron, m wood, - none; colgado = the shaft hangs from one rivet (deg)"""
    T = _T(x, y, e, ang); w = max(2.2, e * .26); ax = eje(L * iron, bend, quiebre); T2 = _T(*T(-13, 0), e, ang + colgado) if colgado else T; H0 = H_ * haft; q = (lambda u, v: T2(u + 13, v)) if colgado else T
    if sombra and haft > .02: pen.poly([(a + e * 1.2, b + e * 1.8) for a, b in (q(-H0, -1.5), q(0, -1.7), q(0, 1.7), q(-H0, 1.5))], fill=(60, 44, 34, 60), outline=None, w=0)
    if iron > .02:
        up, dn = [T(u - .62 * math.sin(a) * -1 * 0 + .55 * math.sin(a), v - .55 * math.cos(a)) for u, v, a in ax], [T(u - .55 * math.sin(a), v + .55 * math.cos(a)) for u, v, a in ax]; pen.poly(up + dn[::-1], fill=IRON, outline=OUT, w=w); pen.line([T(u, v) for u, v, a in ax], mx(IRON, WHITE, .5), max(1.5, e * .28))
    if colgado: pen.line([T(-15, 0), T(1, 0)], OUT, e * 1.2 + w * 1.6); pen.line([T(-15, 0), T(1, 0)], IRON, e * 1.1)
    if haft > .02:
        pen.poly([q(-H0, -1.35), q(-20, -1.5), q(-20, 1.5), q(-H0, 1.35)], fill=MAD, outline=OUT, w=w); [pen.line([q(-H0 + 4 + i * 23 * haft, .5 - .5 * (i % 2)), q(-H0 + 18 * haft + i * 23 * haft, .4 - .5 * (i % 2))], MAD2, max(1.5, e * .16)) for i in range(5)]
        pen.poly([q(-22, -1.5), q(-18, -2.7), q(0, -2.4), q(0, 2.4), q(-18, 2.7), q(-22, 1.5)], fill=mx(MAD, BLACK, .10), outline=OUT, w=w); pen.line([q(-19, -1.2), q(-1, -1.0)], mx(MAD, WHITE, .3), max(1.5, e * .22))
        if ghost > .02: g = 66 * ghost; pen.poly([q(0, -.9), q(-g, -.9), q(-g, .9), q(0, .9)], fill=(*IRON, 210), outline=(*OUT, 200), w=w * .8)
        for u, k in zip((-5, -13), rem):
            if k != "-": px, py = q(u, 0); pen.ellipse(px, py, e * .85, e * .85, fill=(212, 216, 224) if k == "h" else (222, 176, 112), outline=OUT, w=w); (pen.line([q(u - .5, -.4), q(u + .5, .4)], (150, 100, 60), max(1.5, e * .2)) if k == "m" else None)
    if tow > .02:
        for i in range(int(9 * tow) + 1): c = mx((214, 194, 152) if fuego is None else (84, 60, 46), (52, 40, 38), min(1, max(0, pez * 10 - i))); pen.poly([T(1 + i * 2.7, -2.6), T(4.4 + i * 2.7, -2.2), T(3.4 + i * 2.7, 2.6), T(0 + i * 2.7, 2.3)], fill=c if i % 2 else mx(c, BLACK, .12), outline=OUT, w=w * .7)
    if punta > .02 and iron > .97: u, v, a = ax[-1]; punta2(pen, T, u, v, a, punta, w, barbas)
    if fuego is not None: X_, Y_ = T(13, 0); llama2(pen, X_, Y_, e * 15, fuego)
    return T
def llama2(pen, x, y, s, t):
    for c, z in (((255, 120, 40, 80), 1.5), ((255, 128, 44, 235), 1.1), ((255, 184, 72, 240), .74), ((255, 240, 182, 245), .42)):
        for i in range(5): a = (i - 2) * .40; f = s * z * (1.0 + .25 * math.sin(t * 12 + i * 2.1) - .16 * abs(i - 2)); q = x + a * s * .9; w = s * .34 * z; pen.poly([(q - w, y + s * .18), (q - w * .8, y - f * .5), (q + w * .5 * math.sin(t * 8 + i), y - f * 1.35), (q + w * .8, y - f * .5), (q + w, y + s * .18)], fill=c, outline=None, w=0)
def ocho(L=195.0, u=0.0, n=150):
    """axis of the soliferreum: straight (u = 0) or folded into an eight (u = 1), centred"""
    S = np.linspace(-L / 2, L / 2, n); a = np.linspace(.22, 6.06, n); A = np.stack([S, S * 0], 1); B = np.stack([-47 * np.sin(a), 26 * np.sin(2 * a)], 1); k = 1 - .35 * math.sin(math.pi * u) * 0; return A * (1 - u) + B * u * k
def sol2(pen, x, y, e, ang=0.0, u=0.0, barbas=True, seen=1.0, gris=0.0):
    T = _T(x, y, e, ang); P = ocho(195, u); P = P[:max(3, int(len(P) * seen))]; w = max(2.2, e * .26); c = mx(IRON, (150, 118, 92), gris); Q = [T(*p) for p in P]; pen.line([(a + e * 1.2, b + e * 1.8) for a, b in Q], (60, 44, 34, 60), e * 2.0); pen.line(Q, OUT, e * 1.55 + w * 1.6); pen.line(Q, c, e * 1.55); pen.line([T(p[0] - .2, p[1] - .3) for p in P], mx(c, WHITE, .5), max(1.5, e * .34)); m = len(P) // 2
    if u < .5: [pen.line([T(P[m][0] + i * 2.6 - 5, -1.2), T(P[m][0] + i * 2.6 - 5, 1.2)], OUT, max(2, e * .4)) for i in range(5)]
    if seen > .98: d = P[-1] - P[-4]; a = math.atan2(d[1], d[0]); punta2(pen, T, P[-1][0], P[-1][1], a, 1.5, w, barbas)
    return T
def tabla2(pen, x, y0, y1, g, hueco=None, h=20, c=(196, 154, 100), aprieta=0.0):
    """a shield seen in section: three layers of wood and the hide outside; hueco = height of the hole, h = its half width"""
    for a, b in ([(y0, y1)] if hueco is None else [(y0, hueco - h + aprieta), (hueco + h - aprieta, y1)]):
        pen.poly([(x - g, a), (x + g, a), (x + g, b), (x - g, b)], fill=c, outline=OUT, w=5); [pen.poly([(x - g + 2 * g * i / 3, a), (x - g + 2 * g * (i + 1) / 3, a), (x - g + 2 * g * (i + 1) / 3, b), (x - g + 2 * g * i / 3, b)], fill=mx(c, BLACK, .12 * (i % 2)), outline=None, w=0) for i in range(3)]; [pen.line([(x - g + 2 * g * i / 3, a), (x - g + 2 * g * i / 3, b)], (140, 100, 62), 3) for i in (1, 2)]; pen.poly([(x - g - 9, a), (x - g, a), (x - g, b), (x - g - 9, b)], fill=(150, 44, 38), outline=OUT, w=3)
        [pen.line([(x + g * (-.8 + .35 * (j % 5)), a + 14 + j * 34), (x + g * (-.8 + .35 * (j % 5)) + 5, a + 34 + j * 34)], (150, 108, 66), 2) for j in range(int((b - a - 40) / 34))]
    if hueco is not None: [pen.line([(x + s * g * q, hueco + z * (h - aprieta)), (x + s * (g * q + 12), hueco + z * (h + 13 - aprieta))], OUT, 4) for s in (-1, 1) for z in (-1, 1) for q in (.9,)]
