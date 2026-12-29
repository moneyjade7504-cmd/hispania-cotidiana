# -*- coding: utf-8 -*-
"""Landscape generator v1 — open-country plates for variety (Iberian settings, any period without buildings,
or with a distant hillfort / village). RGBA exteriors drawn over a sky, so tod.py gives each one 11 lights.

KINDS: meseta, sierra, valle, bosque, olivar, trigal, costa, barranco, pinar, castro
    landscape(kind, seed)   -> RGBA plate (ground line ~770 so actor placements carry over)
    register(BG, over_sky)  -> BG["land_<kind>_<n>"] for n = 1..3 (and, via tod, "land_<kind>_<n>@sunset" ...)
"""
import math, random
from ink import Pen, W, H, mix
from civil import OUT, shade
from castilla import PAL, ridge, tree
import detail as DT

GRASS = (184, 168, 112); DRY = (204, 184, 126); GREEN = (150, 160, 96); ROCK = (164, 150, 130); WATER = (110, 146, 160)


def _snowcaps(pen, pts, col=(240, 240, 238)):
    for i in range(1, len(pts) - 1):
        x, y = pts[i]
        if y < pts[i - 1][1] and y < pts[i + 1][1]:
            pen.poly([(x - 34, y + 26), (x, y), (x + 34, y + 26), (x + 14, y + 20), (x, y + 30), (x - 14, y + 20)], fill=col, outline=None)


def pine(pen, x, base, s, col=(84, 104, 70), seed=0):
    pen.poly([(x - 5 * s, base), (x + 5 * s, base), (x + 4 * s, base - 120 * s), (x - 4 * s, base - 120 * s)], fill=(100, 72, 50), outline=OUT, w=2)
    pen.ellipse(x, base - 140 * s, 62 * s, 30 * s, fill=col, outline=OUT, w=2)     # umbrella pine crown
    pen.ellipse(x - 20 * s, base - 150 * s, 30 * s, 14 * s, fill=shade(col, 1.12), outline=None, w=0)


def fir(pen, x, base, s, col=(70, 96, 72)):
    pen.line([(x, base), (x, base - 30 * s)], (96, 70, 48), 6 * s)
    for k in range(4):
        y = base - 20 * s - k * 34 * s; w_ = (52 - k * 11) * s
        pen.poly([(x - w_, y), (x + w_, y), (x, y - 56 * s)], fill=shade(col, 1 + 0.05 * k), outline=OUT, w=2)


def olive(pen, x, base, s, col=(130, 140, 96), seed=0):
    r = random.Random(seed)
    pen.poly([(x - 9 * s, base), (x + 9 * s, base), (x + 14 * s, base - 50 * s), (x - 4 * s, base - 60 * s), (x - 14 * s, base - 40 * s)], fill=(110, 90, 70), outline=OUT, w=2)
    for k in range(5):
        pen.ellipse(x + r.uniform(-40, 40) * s, base - 80 * s + r.uniform(-18, 14) * s, 40 * s, 26 * s, fill=shade(col, r.uniform(0.9, 1.08)), outline=OUT, w=1.8)


def bush(pen, x, base, s, col=(120, 128, 82)):
    for dx in (-18, 0, 18): pen.ellipse(x + dx * s, base - 16 * s, 22 * s, 18 * s, fill=col, outline=OUT, w=1.8)


def landscape(kind, seed=1):
    r = random.Random(seed * 101 + len(kind)); pal = PAL["day"]; pen = Pen(); far = pal["far"]
    g0 = 770 + r.randint(-20, 20)
    if kind in ("sierra", "barranco", "pinar", "castro"):
        pts = ridge(pen, 440 + r.randint(-30, 30), 120, mix(far, (150, 156, 170), 0.4), seed=seed + 1)
        if kind == "sierra": _snowcaps(pen, pts)
    DT.far_layer(pen, 560 + r.randint(-20, 20), far, seed=seed + 2)
    ridge(pen, 640, 40 + r.randint(0, 30), mix(far, pal["mid"], 0.45), seed=seed + 3)
    gcol = {"trigal": DRY, "olivar": (192, 170, 120), "bosque": GREEN, "valle": GREEN, "costa": (206, 192, 150), "pinar": (176, 164, 112)}.get(kind, GRASS)
    if kind == "costa":   # sea on the left, cliffs, beach
        pen.poly([(-50, 640), (W * 0.62, 640), (W * 0.5, H + 50), (-50, H + 50)], fill=WATER, outline=None)
        for k in range(12): pen.line([(r.uniform(0, W * 0.5), 660 + k * 34), (r.uniform(0, W * 0.5) + 80, 662 + k * 34)], (170, 196, 206), 3)
        pen.poly([(W * 0.55, 600), (W + 50, 560), (W + 50, H + 50), (W * 0.42, H + 50)], fill=gcol, outline=OUT, w=3)
        pen.poly([(W * 0.55, 600), (W * 0.62, 660), (W * 0.58, 820), (W * 0.48, H + 50), (W * 0.42, H + 50)], fill=ROCK, outline=OUT, w=3)
        DT.ground(pen, 620, gcol, seed=seed + 4, x0=W * 0.58, density=0.4)
        return pen.result()
    pen.poly([(-50, g0 - 120), (W + 50, g0 - 130), (W + 50, H + 50), (-50, H + 50)], fill=gcol, outline=None)
    if kind == "valle":   # river winding toward the camera, poplars along it
        pts = [(W * (0.53 + 0.08 * math.sin(u * 5.2 + seed)) * (0.7 + 0.3 * u) + W * 0.15 * u, g0 - 120 + (H + 160 - g0) * u) for u in [i / 24 for i in range(25)]]
        wid = lambda u: 14 + 70 * u
        for i in range(len(pts) - 1):   # widens toward the camera (perspective)
            u = i / (len(pts) - 1); pen.line([pts[i], pts[i + 1]], shade(WATER, 0.8), wid(u) + 10)
        for i in range(len(pts) - 1):
            u = i / (len(pts) - 1); pen.line([pts[i], pts[i + 1]], WATER, wid(u)); pen.line([pts[i], pts[i + 1]], (170, 196, 206), max(2, wid(u) * 0.14))
        for k in range(7): tree(pen, W * 0.3 + k * 50 + r.uniform(-10, 10), g0 - 110 + k * 4, 0.35, col=(110, 124, 76), kind="poplar", seed=k)
    if kind == "barranco":   # rocky gorge walls
        for side in (-1, 1):   # jagged cliff walls with strata and shadowed faces
            edge = [(W / 2 + side * (W * 0.2 + 60 * math.sin(k * 1.7 + seed) + 24 * r.random()), 300 + k * 52) for k in range(0, 10)]
            outer = W + 60 if side > 0 else -60
            poly = [(outer, 260)] + edge + [(edge[-1][0], H + 50), (outer, H + 50)]
            pen.poly(poly, fill=shade(ROCK, 0.92 if side < 0 else 1.04), outline=OUT, w=3)
            for k in range(12):   # strata
                y = 300 + k * 44; xa = edge[min(9, int(k * 44 / 52))][0]
                pen.line([(xa, y), (outer, y + side * 30 + r.uniform(-10, 10))], shade(ROCK, 0.78), 2.5)
            for k in range(9):   # shadow faces along the edge
                (x0, y0), (x1, y1) = edge[k], edge[k + 1]
                pen.poly([(x0, y0), (x1, y1), (x1 + side * 60, y1), (x0 + side * 60, y0)], fill=(70, 60, 54, 60), outline=None)
            for k in range(5): bush(pen, edge[2 + k][0] + side * 30, edge[2 + k][1] + 10, 0.7, col=(110, 120, 80))
        DT.stones(pen, W * 0.3, g0 - 20, W * 0.7, g0 + 60, ROCK, seed=seed + 5, lw=2.5, size=30)
    if kind == "trigal":
        for i in range(14): pen.line([(-50, g0 - 110 + i * i * 2.4), (W + 50, g0 - 116 + i * i * 2.4)], shade(DRY, 0.88), 2 + i * 0.3)
    if kind == "olivar":
        for row in range(5):
            y = g0 - 100 + row * 60; s = 0.35 + row * 0.12
            for k in range(9): olive(pen, -40 + k * 240 + (row % 2) * 120 + r.uniform(-20, 20), y, s, seed=row * 9 + k)
    if kind == "bosque":
        for k in range(26): tree(pen, r.uniform(-40, W + 40), g0 - 120 + r.uniform(0, 40), r.uniform(0.5, 0.8), col=shade((98, 112, 70), r.uniform(0.85, 1.1)), seed=k)
    if kind == "pinar":
        for k in range(14): pine(pen, r.uniform(0, W), g0 - 110 + r.uniform(0, 50), r.uniform(0.6, 1.0), seed=k)
        for k in range(6): fir(pen, r.uniform(0, W), g0 - 120, r.uniform(0.5, 0.8))
    if kind == "castro":   # a walled hillfort far away on a ridge
        hx = W * r.uniform(0.55, 0.75); hy = 560
        pen.poly([(hx - 260, hy + 70), (hx - 160, hy), (hx + 170, hy - 6), (hx + 280, hy + 70)], fill=mix(GRASS, far, 0.4), outline=OUT, w=2)
        pen.poly([(hx - 150, hy), (hx + 160, hy - 6), (hx + 160, hy - 26), (hx - 150, hy - 20)], fill=mix(ROCK, far, 0.3), outline=OUT, w=1.5)
        for k in range(8): pen.poly([(hx - 130 + k * 36, hy - 20), (hx - 104 + k * 36, hy - 20), (hx - 117 + k * 36, hy - 42)], fill=mix((176, 146, 86), far, 0.35), outline=OUT, w=1)
    if kind in ("meseta", "sierra", "castro"):
        for k in range(r.randint(2, 4)): tree(pen, r.uniform(0, W), g0 - 110 + r.uniform(0, 30), r.uniform(0.4, 0.7), col=(110, 116, 80), seed=k + seed)
        for k in range(6): bush(pen, r.uniform(0, W), g0 + r.uniform(-60, 200), r.uniform(0.8, 1.6))
    DT.ground(pen, g0 - 110, gcol, seed=seed + 6, kind="dirt" if kind == "barranco" else "grass", ruts=(kind == "meseta"), density=0.8)
    return pen.result()


KINDS = ["meseta", "sierra", "valle", "bosque", "olivar", "trigal", "costa", "barranco", "pinar", "castro"]


def register(BG, over_sky, n=3):
    for kind in KINDS:
        for i in range(1, n + 1):
            BG[f"land_{kind}_{i}"] = over_sky("day", f"land_{kind}_{i}_A", (lambda k_, s_: (lambda: landscape(k_, s_)))(kind, i))
