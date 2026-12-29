# -*- coding: utf-8 -*-
"""Scenery detail kit v1 — reusable texture/depth helpers for code-drawn plates (castilla / world / world_n look).

ground(pen, y0, col, seed, kind)     depth bands + grass tufts / pebbles / ruts, denser toward the camera
thatch(pen, roof, col, seed, lw)     straw strands in courses, darker eave band, fringe, ridge line
adobe(pen, x0, y0, x1, y1, col, ...) plaster patches, hairline cracks, eave shadow, soot near the door
stones(pen, x0, y0, x1, y1, col,...) irregular dry-stone blocks (socles, walls)
far_layer(pen, y, col, seed)         extra hazy ridge with tiny tree silhouettes (more depth)
smoke(pen, x, y, s, seed)            soft static smoke plume from a roof
fg_frame(pen, seed, col)             foreground grass + rocks in the lower corners (framing)
DETAIL["on"] = False disables everything (plates fall back to the plain v02 look).
"""
import math, random
from ink import W, H, mix

DETAIL = {"on": True}
OUT = (66, 42, 30)


def _s(c, k): return tuple(max(0, min(255, int(v * k))) for v in c[:3])
def _a(c, a): return tuple(c[:3]) + (int(a),)


def ground(pen, y0, col, seed=1, kind="grass", x0=-50, x1=W + 50, y1=H + 50, ruts=False, density=1.0):
    if not DETAIL["on"]: return
    r = random.Random(seed); span = y1 - y0
    for i in range(6):   # depth bands: lighter/hazier far, darker near
        u = i / 6; ya = y0 + span * u ** 1.6; yb = y0 + span * ((i + 1) / 6) ** 1.6
        pen.poly([(x0, ya), (x1, ya), (x1, yb), (x0, yb)], fill=_a(_s(col, 1.06 - 0.16 * u), 70), outline=None)
    if ruts:   # cart ruts converging to the horizon
        for k in (-1, 1):
            pts = [(W / 2 + k * (60 + 600 * ((y - y0) / span) ** 1.2) + r.uniform(-4, 4), y) for y in range(int(y0) + 10, int(y1), 24)]
            pen.line(pts, _a(_s(col, 0.72), 150), 5); pen.line([(x + 10, y) for x, y in pts], _a(_s(col, 1.15), 90), 2)
    n = int(220 * density * (x1 - x0) / W)
    for _ in range(n):   # tufts / pebbles, size grows toward the camera
        u = r.random() ** 0.7; y = y0 + span * u; x = r.uniform(x0, x1); sz = 3 + 22 * u
        if kind == "snow":
            pen.ellipse(x, y, sz * 0.9, sz * 0.25, fill=_a((255, 255, 255), 120), outline=None, w=0); continue
        if r.random() < 0.72 and kind != "dirt":
            gc = _s(mix(col, (96, 112, 62), 0.55), r.uniform(0.8, 1.05))
            for j in range(3):
                a = -0.6 + j * 0.6 + r.uniform(-0.2, 0.2)
                pen.line([(x + j * sz * 0.18, y), (x + j * sz * 0.18 + math.sin(a) * sz * 0.5, y - sz * (0.7 + 0.3 * r.random()))], _a(gc, 200), max(1.2, sz * 0.12))
        else:
            sc = _s((176, 162, 136), r.uniform(0.8, 1.05))
            pen.ellipse(x, y, sz * 0.45, sz * 0.25, fill=sc, outline=_a(OUT, 160), w=max(0.8, sz * 0.06))
            pen.ellipse(x - sz * 0.12, y - sz * 0.08, sz * 0.18, sz * 0.08, fill=_a(_s(sc, 1.2), 200), outline=None, w=0)


def thatch(pen, roof, col, seed=1, lw=3.0):
    """roof = [eave_left, eave_right, ridge_right, ridge_left] (a quad)"""
    if not DETAIL["on"]: return
    r = random.Random(seed); (ax, ay), (bx, by), (cx, cy), (dx, dy) = roof
    rows = max(3, int(abs(ay - dy) / max(6, lw * 3)))
    for i in range(rows):   # courses of straw
        u = i / rows; v = (i + 1) / rows
        lx = ax + (dx - ax) * u; ly = ay + (dy - ay) * u; rx = bx + (cx - bx) * u; ry = by + (cy - by) * u
        pen.line([(lx, ly), (rx, ry)], _a(_s(col, 0.78), 150), lw * 0.55)
        n = int(abs(rx - lx) / max(4, lw * 2.4))
        for k in range(n):
            t = (k + r.random()) / max(1, n); x = lx + (rx - lx) * t; y = ly + (ry - ly) * t
            ln = abs(ay - dy) / rows * r.uniform(0.6, 1.0)
            pen.line([(x, y), (x + r.uniform(-1, 1) * lw, y - ln)], _a(_s(col, r.uniform(0.7, 1.15)), 170), max(0.8, lw * 0.35))
    pen.line([(ax, ay - lw * 2), (bx, by - lw * 2)], _a(_s(col, 0.55), 170), lw * 2.2)   # dark eave band
    for k in range(int(abs(bx - ax) / max(5, lw * 2.2))):   # fringe
        x = ax + (bx - ax) * k / max(1, int(abs(bx - ax) / max(5, lw * 2.2))); y = ay + (by - ay) * (x - ax) / max(1e-3, bx - ax)
        pen.line([(x, y - lw), (x + r.uniform(-1, 1), y + lw * r.uniform(1.0, 2.6))], _a(_s(col, 0.85), 200), max(0.8, lw * 0.4))
    pen.line([(dx, dy), (cx, cy)], _a(_s(col, 0.6), 200), lw * 1.4)   # ridge


def adobe(pen, x0, y0, x1, y1, col, seed=1, lw=3.0, door=None, eave=True):
    if not DETAIL["on"]: return
    r = random.Random(seed); w = x1 - x0; h = y1 - y0
    for _ in range(int(w * h / 9000) + 2):   # plaster patches
        px = r.uniform(x0, x1); py = r.uniform(y0, y1); pw = r.uniform(0.05, 0.16) * w; ph = r.uniform(0.04, 0.12) * h
        pen.ellipse(px, py, pw, ph, fill=_a(_s(col, r.choice([0.93, 1.06])), 42), outline=None, w=0)
    for _ in range(int(w / 120) + 1):   # hairline cracks
        cx = r.uniform(x0 + w * 0.1, x1 - w * 0.1); cy = r.uniform(y0 + h * 0.2, y1 - h * 0.2); pts = [(cx, cy)]
        for k in range(4): cx += r.uniform(-1, 1) * w * 0.03; cy += h * 0.05; pts.append((cx, cy))
        pen.line(pts, _a(_s(col, 0.62), 150), max(0.8, lw * 0.35))
    if eave: pen.poly([(x0, y0), (x1, y0), (x1, y0 + h * 0.12), (x0, y0 + h * 0.12)], fill=_a((40, 28, 22), 70), outline=None)
    if door is not None:   # soot above the door
        dx, dw = door
        for k in range(5):   # faint soot streak above the door: soft, wide, fading upward
            u = k / 5; pen.ellipse(dx + dw / 2, y0 + h * (0.42 - 0.07 * k), dw * (0.55 + 0.25 * u), h * 0.07, fill=_a((60, 46, 36), int(16 * (1 - u))), outline=None, w=0)


def stones(pen, x0, y0, x1, y1, col, seed=1, lw=3.0, size=None):
    if not DETAIL["on"]: return
    r = random.Random(seed); h = y1 - y0; sz = size or max(10, min(40, h / 2.6))
    y = y0 + sz * 0.5; row = 0
    while y < y1 + sz * 0.2:
        x = x0 + (row % 2) * sz * 0.5 + r.uniform(0, sz * 0.3)
        while x < x1:
            ww = sz * r.uniform(0.7, 1.3); hh = sz * r.uniform(0.55, 0.8)
            if x + ww * 0.5 > x0 and x - ww * 0.5 < x1:
                c = _s(col, r.uniform(0.86, 1.08))
                pen.ellipse(min(x, x1 - ww * 0.45), min(y, y1 - hh * 0.4), ww * 0.48, hh * 0.48, fill=c, outline=_a(OUT, 170), w=max(0.8, lw * 0.4))
                pen.line([(x - ww * 0.25, y - hh * 0.25), (x + ww * 0.1, y - hh * 0.32)], _a(_s(c, 1.2), 150), max(0.8, lw * 0.35))
            x += ww * 0.98
        y += sz * 0.62; row += 1


def far_layer(pen, y, col, seed=1, haze=(214, 222, 228), trees=True):
    if not DETAIL["on"]: return
    r = random.Random(seed); c = mix(col, haze, 0.45); pts = []
    for x in range(-50, W + 90, 40):
        pts.append((x, y - 22 * math.sin(x / 260 + seed) - 12 * math.sin(x / 97 + seed * 2) - r.uniform(0, 6)))
    pen.poly(pts + [(W + 50, y + 80), (-50, y + 80)], fill=_a(c, 200), outline=None)
    if trees:
        for _ in range(40):
            x = r.uniform(0, W); yy = y - 18 * math.sin(x / 260 + seed) - 8; s = r.uniform(4, 9)
            pen.ellipse(x, yy - s, s * 0.8, s, fill=_a(mix(c, (70, 80, 56), 0.35), 200), outline=None, w=0)


def smoke(pen, x, y, s=1.0, seed=1, col=(200, 196, 190)):
    if not DETAIL["on"]: return
    r = random.Random(seed)
    for k in range(7):
        u = k / 7; pen.ellipse(x + math.sin(u * 3 + seed) * 18 * s + u * 40 * s, y - u * 160 * s, (10 + 26 * u) * s, (8 + 18 * u) * s, fill=_a(col, int(110 * (1 - u))), outline=None, w=0)


def fg_frame(pen, seed=1, col=(120, 116, 70), sides=(0, 1)):
    if not DETAIL["on"]: return
    r = random.Random(seed)
    for side in sides:
        bx = 0 if side == 0 else W
        for _ in range(26):   # tall grass blades
            x = bx + (r.uniform(0, 260) if side == 0 else -r.uniform(0, 260)); y = H + 10; ln = r.uniform(60, 190)
            a = r.uniform(-0.35, 0.35) + (0.2 if side == 0 else -0.2)
            pen.line([(x, y), (x + math.sin(a) * ln * 0.5, y - ln * 0.6), (x + math.sin(a) * ln, y - ln)], _s(col, r.uniform(0.6, 0.95)), r.uniform(3, 6))
        rx = bx + (110 if side == 0 else -150)
        pen.ellipse(rx, H - 20, 120, 60, fill=(132, 120, 100), outline=OUT, w=3)
        pen.ellipse(rx - 30, H - 50, 50, 18, fill=(160, 148, 126), outline=None, w=0)
