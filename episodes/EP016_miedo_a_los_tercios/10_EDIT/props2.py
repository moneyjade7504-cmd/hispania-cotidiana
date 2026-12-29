# -*- coding: utf-8 -*-
"""EP007 v02 — extra props for Castilla c.1200 (same warm-brown ink look). All take (pen, x, y_base, s)
with s = scale (1.0 ~ 100 px reference), drawn standing on y_base. Animated ones take t."""
import math
from civil import OUT, shade

def _lw(s): return max(1.5, 2.6 * s)


def cantaro(pen, x, y, s=1.0, col=(198, 120, 70), t=0.0):
    """clay water jug with a handle and painted band"""
    lw = _lw(s)
    body = [(x - 26 * s, y), (x - 40 * s, y - 40 * s), (x - 34 * s, y - 74 * s), (x - 14 * s, y - 88 * s), (x - 12 * s, y - 104 * s),
            (x + 12 * s, y - 104 * s), (x + 14 * s, y - 88 * s), (x + 34 * s, y - 74 * s), (x + 40 * s, y - 40 * s), (x + 26 * s, y)]
    pen.poly(body, fill=col, outline=OUT, w=lw)
    pen.line([(x - 38 * s, y - 52 * s), (x + 38 * s, y - 52 * s)], shade(col, 0.7), lw * 1.6)
    pen.line([(x + 14 * s, y - 96 * s), (x + 46 * s, y - 86 * s), (x + 38 * s, y - 60 * s)], OUT, lw * 2.2)
    pen.line([(x - 20 * s, y - 80 * s), (x - 26 * s, y - 30 * s)], (255, 236, 210, 110), lw * 2)


def odre(pen, x, y, s=1.0, col=(120, 78, 46)):
    """leather wineskin"""
    lw = _lw(s)
    pen.poly([(x - 44 * s, y - 4 * s), (x - 50 * s, y - 34 * s), (x - 20 * s, y - 56 * s), (x + 30 * s, y - 50 * s), (x + 48 * s, y - 30 * s),
              (x + 40 * s, y - 2 * s)], fill=col, outline=OUT, w=lw)
    pen.poly([(x + 30 * s, y - 50 * s), (x + 44 * s, y - 70 * s), (x + 52 * s, y - 66 * s), (x + 42 * s, y - 44 * s)], fill=shade(col, 0.85), outline=OUT, w=lw)
    pen.line([(x - 30 * s, y - 40 * s), (x + 20 * s, y - 38 * s)], shade(col, 0.75), lw)


def queso(pen, x, y, s=1.0, col=(232, 206, 140)):
    lw = _lw(s)
    pen.poly([(x - 40 * s, y), (x - 40 * s, y - 30 * s), (x + 40 * s, y - 30 * s), (x + 40 * s, y)], fill=col, outline=OUT, w=lw)
    pen.ellipse(x, y - 30 * s, 40 * s, 12 * s, fill=shade(col, 1.05), outline=OUT, w=lw)
    pen.poly([(x + 10 * s, y - 30 * s), (x + 40 * s, y - 34 * s), (x + 40 * s, y - 4 * s), (x + 10 * s, y)], fill=shade(col, 0.9), outline=OUT, w=lw * 0.8)
    for (a, b) in ((-20, -14), (0, -20), (24, -12)):
        pen.ellipse(x + a * s, y + b * s, 3 * s, 2.4 * s, fill=shade(col, 0.75), outline=None, w=0)


def banco(pen, x, y, s=1.0, w=160, col=(140, 98, 62)):
    lw = _lw(s)
    pen.poly([(x - w / 2 * s, y - 44 * s), (x + w / 2 * s, y - 44 * s), (x + w / 2 * s, y - 32 * s), (x - w / 2 * s, y - 32 * s)], fill=col, outline=OUT, w=lw)
    for dx in (-w / 2 + 14, w / 2 - 22):
        pen.poly([(x + dx * s, y - 32 * s), (x + (dx + 9) * s, y - 32 * s), (x + (dx + 11) * s, y), (x + (dx - 2) * s, y)], fill=shade(col, 0.8), outline=OUT, w=lw)


def mesa(pen, x, y, s=1.0, w=260, col=(130, 92, 58), items=("cuenco", "pan", "cantaro")):
    lw = _lw(s)
    top = y - 78 * s
    pen.poly([(x - w / 2 * s, top), (x + w / 2 * s, top), (x + w / 2 * s, top + 12 * s), (x - w / 2 * s, top + 12 * s)], fill=col, outline=OUT, w=lw)
    for dx in (-w / 2 + 16, w / 2 - 28):
        pen.poly([(x + dx * s, top + 12 * s), (x + (dx + 12) * s, top + 12 * s), (x + (dx + 12) * s, y), (x + dx * s, y)], fill=shade(col, 0.78), outline=OUT, w=lw)
    for i, it in enumerate(items):
        ix = x + (-w / 2 + 50 + i * (w - 100) / max(1, len(items) - 1)) * s
        if it == "cuenco": cuenco(pen, ix, top, s * 0.8)
        elif it == "pan":
            pen.ellipse(ix, top - 12 * s, 26 * s, 13 * s, fill=(170, 116, 64), outline=OUT, w=lw)
            pen.line([(ix - 12 * s, top - 16 * s), (ix + 10 * s, top - 18 * s)], (130, 84, 44), lw)
        elif it == "cantaro": cantaro(pen, ix, top, s * 0.45)
        elif it == "queso": queso(pen, ix, top, s * 0.5)


def cuenco(pen, x, y, s=1.0, col=(176, 110, 70), steam=0.0, t=0.0):
    lw = _lw(s)
    pen.poly([(x - 30 * s, y - 22 * s), (x + 30 * s, y - 22 * s), (x + 20 * s, y - 2 * s), (x - 20 * s, y - 2 * s)], fill=col, outline=OUT, w=lw)
    pen.ellipse(x, y - 22 * s, 30 * s, 7 * s, fill=(120, 80, 50), outline=OUT, w=lw * 0.8)
    if steam > 0:
        for k in range(3):
            ph = t * 1.4 + k * 1.1
            pts = [(x - 10 * s + k * 10 * s + math.sin(ph + j * 0.8) * 6 * s, y - 30 * s - j * 14 * s) for j in range(5)]
            pen.line(pts, (240, 236, 226, int(90 * steam)), lw * 1.6)


def escoba(pen, x, y, s=1.0, ang=-10):
    lw = _lw(s); a = math.radians(ang)
    tip = (x + math.sin(a) * 150 * s, y - math.cos(a) * 150 * s)
    pen.line([(x, y - 30 * s), tip], (130, 96, 60), lw * 2.4)
    pen.poly([(x - 22 * s, y), (x + 22 * s, y), (x + 10 * s, y - 34 * s), (x - 10 * s, y - 34 * s)], fill=(206, 176, 104), outline=OUT, w=lw)
    for k in range(-2, 3):
        pen.line([(x + k * 7 * s, y - 2 * s), (x + k * 3 * s, y - 30 * s)], (170, 140, 80), lw * 0.7)


def caldero(pen, x, y, s=1.0, t=0.0, fire=True):
    """cauldron on an iron tripod (trébede) over the hearth"""
    lw = _lw(s)
    for dx in (-50, 0, 50):
        pen.line([(x + dx * s, y), (x + dx * 0.3 * s, y - 70 * s)], (60, 56, 54), lw * 1.8)
    if fire:
        for k in range(5):
            fx = x + (k - 2) * 12 * s; hh = (30 + 14 * math.sin(t * 9 + k * 1.7)) * s
            pen.poly([(fx - 9 * s, y), (fx, y - hh), (fx + 9 * s, y)], fill=(255, 170 - k * 10, 60, 230), outline=None)
    pen.poly([(x - 44 * s, y - 92 * s), (x + 44 * s, y - 92 * s), (x + 38 * s, y - 56 * s), (x + 20 * s, y - 44 * s), (x - 20 * s, y - 44 * s), (x - 38 * s, y - 56 * s)],
             fill=(52, 50, 52), outline=OUT, w=lw)
    pen.ellipse(x, y - 92 * s, 44 * s, 9 * s, fill=(120, 140, 90), outline=OUT, w=lw)
    pen.line([(x - 46 * s, y - 92 * s), (x, y - 140 * s), (x + 46 * s, y - 92 * s)], (60, 56, 54), lw * 1.2)
    for k in range(3):
        ph = t * 1.2 + k * 1.3
        pts = [(x - 16 * s + k * 16 * s + math.sin(ph + j) * 8 * s, y - 104 * s - j * 18 * s) for j in range(5)]
        pen.line(pts, (236, 232, 224, 80), lw * 2)


def arca(pen, x, y, s=1.0, col=(120, 82, 50)):
    """wooden chest with iron bands"""
    lw = _lw(s)
    pen.poly([(x - 60 * s, y), (x - 60 * s, y - 56 * s), (x + 60 * s, y - 56 * s), (x + 60 * s, y)], fill=col, outline=OUT, w=lw)
    pen.poly([(x - 62 * s, y - 56 * s), (x - 56 * s, y - 76 * s), (x + 56 * s, y - 76 * s), (x + 62 * s, y - 56 * s)], fill=shade(col, 1.1), outline=OUT, w=lw)
    for dx in (-40, 40):
        pen.line([(x + dx * s, y - 76 * s), (x + dx * s, y)], (70, 66, 64), lw * 2)
    pen.poly([(x - 8 * s, y - 60 * s), (x + 8 * s, y - 60 * s), (x + 8 * s, y - 44 * s), (x - 8 * s, y - 44 * s)], fill=(196, 170, 110), outline=OUT, w=lw * 0.8)


def telar(pen, x, y, s=1.0, t=0.0, col=(130, 92, 58), cloth=(170, 70, 56)):
    """upright warp-weighted loom with a growing cloth"""
    lw = _lw(s)
    for dx in (-80, 80):
        pen.poly([(x + dx * s - 6 * s, y), (x + dx * s + 6 * s, y), (x + dx * s + 2 * s, y - 220 * s), (x + dx * s - 10 * s, y - 220 * s)], fill=col, outline=OUT, w=lw)
    pen.poly([(x - 92 * s, y - 226 * s), (x + 92 * s, y - 226 * s), (x + 92 * s, y - 212 * s), (x - 92 * s, y - 212 * s)], fill=shade(col, 0.9), outline=OUT, w=lw)
    pen.poly([(x - 70 * s, y - 212 * s), (x + 70 * s, y - 212 * s), (x + 70 * s, y - 150 * s), (x - 70 * s, y - 150 * s)], fill=cloth, outline=OUT, w=lw)
    for k in range(4):
        pen.line([(x - 70 * s, y - 200 * s + k * 14 * s), (x + 70 * s, y - 200 * s + k * 14 * s)], shade(cloth, 0.8), lw * 0.7)
    for k in range(13):
        xx = x - 66 * s + k * 11 * s
        pen.line([(xx, y - 150 * s), (xx + math.sin(t * 2 + k) * 1.5 * s, y - 60 * s)], (226, 214, 186), lw * 0.6)
        pen.ellipse(xx, y - 54 * s, 5 * s, 7 * s, fill=(150, 130, 110), outline=OUT, w=lw * 0.5)


def rastrillo(pen, a, b, s=1.0):
    """wooden rake from a (grip) to b (head)"""
    lw = _lw(s); pen.line([a, b], (150, 112, 70), lw * 2)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); n = (-math.sin(ang), math.cos(ang))
    h0 = (b[0] - n[0] * 30 * s, b[1] - n[1] * 30 * s); h1 = (b[0] + n[0] * 30 * s, b[1] + n[1] * 30 * s)
    pen.line([h0, h1], (130, 96, 60), lw * 2.2)
    for k in range(6):
        p = (h0[0] + (h1[0] - h0[0]) * k / 5, h0[1] + (h1[1] - h0[1]) * k / 5)
        pen.line([p, (p[0] + math.cos(ang) * 14 * s, p[1] + math.sin(ang) * 14 * s)], (130, 96, 60), lw)


def pala_horno(pen, a, b, s=1.0, loaf=True):
    """baker's peel, optionally with a loaf on it"""
    lw = _lw(s); pen.line([a, b], (160, 120, 76), lw * 2)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    def P(u, v): return (b[0] + math.cos(ang) * u * s - math.sin(ang) * v * s, b[1] + math.sin(ang) * u * s + math.cos(ang) * v * s)
    pen.poly([P(0, -20), P(60, -26), P(66, 0), P(60, 26), P(0, 20)], fill=(176, 136, 90), outline=OUT, w=lw)
    if loaf:
        c = P(34, 0); pen.ellipse(c[0], c[1] - 10 * s, 22 * s, 12 * s, fill=(170, 112, 60), outline=OUT, w=lw)


def gallinero_huevos(pen, x, y, s=1.0, n=5):
    lw = _lw(s)
    pen.poly([(x - 50 * s, y - 30 * s), (x + 50 * s, y - 30 * s), (x + 40 * s, y), (x - 40 * s, y)], fill=(178, 140, 84), outline=OUT, w=lw)
    for k in range(n):
        pen.ellipse(x + (k - (n - 1) / 2) * 16 * s, y - 34 * s - (k % 2) * 6 * s, 8 * s, 10 * s, fill=(244, 232, 210), outline=OUT, w=lw * 0.7)


PROPS2 = ["cantaro", "odre", "queso", "banco", "mesa", "cuenco", "escoba", "caldero", "arca", "telar", "rastrillo", "pala_horno", "gallinero_huevos"]
