# -*- coding: utf-8 -*-
"""EP007 full episode — extra environments, animals and props (same V6.2 look as castilla.py)."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ink import Pen, SS, W, H, lerp, clamp, mix, ease_io, ease_out, prog, back_out
from civil import OUT, shade
from castilla import *

# =================================================================== animals (side view, planted-foot gait)
ANIMALS = {   # body length, height of back, leg length, colours, head kind
    "buey":  dict(L=230, B=118, leg=70, col=(176, 140, 104), dark=(120, 92, 66), head="ox"),
    "mula":  dict(L=190, B=120, leg=78, col=(112, 92, 80), dark=(80, 64, 56), head="mule"),
    "caballo": dict(L=200, B=128, leg=84, col=(96, 70, 52), dark=(60, 44, 34), head="horse"),
    "cerdo": dict(L=140, B=62, leg=26, col=(196, 150, 140), dark=(150, 110, 100), head="pig"),
    "oveja": dict(L=110, B=66, leg=34, col=(232, 226, 210), dark=(90, 80, 74), head="sheep"),
    "cabra": dict(L=104, B=70, leg=40, col=(150, 120, 96), dark=(96, 74, 58), head="goat"),
    "lobo":  dict(L=130, B=70, leg=40, col=(110, 108, 110), dark=(70, 68, 72), head="wolf"),
    "perro": dict(L=100, B=56, leg=32, col=(176, 140, 96), dark=(120, 90, 60), head="dog"),
}

def quad_speed(kind, s, per):
    a = ANIMALS[kind]; return a["L"] * 0.32 * s / (0.6 * per)

def quad(pen, kind, x, g, s, t, d=1, walking=True, per=1.0, phase=0.0, head_down=0.0, lw=2.5, tint=None):
    """generic quadruped; feet stay planted while in contact (same rule as the human gait)"""
    a = ANIMALS[kind]; col = a["col"]; dk = a["dark"]
    if tint: col = mix(col, tint[0], tint[1]); dk = mix(dk, tint[0], tint[1])
    L, Bh, leg = a["L"] * s, a["B"] * s, a["leg"] * s
    S = L * 0.32
    X = lambda u: x + u * d
    def foot(q):
        if not walking: return (0.0, 0.0)
        q %= 1.0
        if q < 0.6: return (S / 2 - q / 0.6 * S, 0.0)
        u = (q - 0.6) / 0.4; return (-S / 2 + ease_io(u) * S, math.sin(math.pi * u) * leg * 0.22)
    q = t / per + phase
    bob = (abs(math.sin(2 * math.pi * q)) * 3 * s) if walking else math.sin(t * 2) * 1.2 * s
    top = g - Bh - bob
    pen.ellipse(x, g + 3, L * 0.55, 9 * s, fill=(24, 18, 16, 60), outline=None, w=0)
    hips = [(-L * 0.36, 0.5), (L * 0.34, 0.0), (-L * 0.30, 0.0), (L * 0.40, 0.5)]   # far hind, far fore, near hind, near fore
    def draw_leg(hx, ph, far):
        fx, fy = foot(q + ph)
        c = shade(col, 0.78) if far else col
        knee = (X(hx + fx * 0.4), top + Bh * 0.55 + leg * 0.35 - fy * 0.5)
        pen.line([(X(hx), top + Bh * 0.45), knee, (X(hx + fx), g - fy)], c, 12 * s if kind in ("buey", "mula", "caballo") else 8 * s)
        pen.line([(X(hx + fx) - 6 * s, g - fy), (X(hx + fx) + 6 * s, g - fy)], dk, 6 * s)
    for hx, ph in hips[:2]: draw_leg(hx, ph, True)
    # body
    if kind == "oveja":
        for k in range(7):
            pen.ellipse(X(-L * 0.4 + k * L * 0.13), top + Bh * 0.3 + (k % 2) * 6 * s, L * 0.13, Bh * 0.32, fill=col, outline=OUT, w=lw)
        pen.ellipse(X(0), top + Bh * 0.35, L * 0.46, Bh * 0.33, fill=col, outline=None, w=0)
    else:
        pts = [(X(-L * 0.5), top + Bh * 0.15), (X(-L * 0.2), top), (X(L * 0.3), top + 2), (X(L * 0.48), top + Bh * 0.1),
               (X(L * 0.45), top + Bh * 0.62), (X(-L * 0.45), top + Bh * 0.64)]
        if kind == "cerdo": pts = [(X(-L * 0.5), top + Bh * 0.3), (X(-L * 0.3), top), (X(L * 0.35), top), (X(L * 0.5), top + Bh * 0.3), (X(L * 0.45), top + Bh * 0.9), (X(-L * 0.45), top + Bh * 0.9)]
        pen.poly(pts, fill=col, outline=OUT, w=lw)
        if kind == "buey": pen.poly([(X(L * 0.28), top + 4), (X(L * 0.38), top - 10 * s), (X(L * 0.46), top + 6)], fill=col, outline=OUT, w=lw)
    # tail
    tx = X(-L * 0.5); ty = top + Bh * 0.2
    sw = math.sin(t * 3 + phase * 6) * 8 * s
    if kind == "cerdo":
        pen.line([(tx, ty), (tx - 10 * s * d, ty - 6 * s), (tx - 6 * s * d, ty - 14 * s)], dk, 3 * s)
    elif kind == "oveja" or kind == "cabra":
        pen.line([(tx, ty), (tx - 10 * s * d, ty + 8 * s)], dk, 5 * s)
    else:
        pen.line([(tx, ty), (tx - 14 * s * d + sw * d, ty + Bh * 0.45), (tx - 10 * s * d + sw * d, ty + Bh * 0.7)], dk, 5 * s)
    # head
    hb = head_down + (math.sin(2 * math.pi * q) * 0.08 if walking else 0)
    nx, ny = X(L * 0.48), top + Bh * 0.12
    hd = a["head"]
    if hd in ("ox", "mule", "horse", "goat", "dog", "wolf"):
        dy = (0.25 + hb) * Bh
        hx2, hy2 = nx + (L * 0.2 if hd in ("mule", "horse") else L * 0.18) * d, ny - (Bh * 0.35 if hd in ("mule", "horse") else Bh * 0.05) + dy
        pen.poly([(nx - 10 * s * d, ny), (nx + 10 * s * d, ny - 12 * s), (hx2 + 8 * s * d, hy2 - 10 * s), (hx2, hy2 + 14 * s), (nx, ny + Bh * 0.4)], fill=col, outline=OUT, w=lw)
        sn = (hx2 + (36 if hd != "dog" else 24) * s * d, hy2 + 10 * s)
        pen.poly([(hx2 - 8 * s * d, hy2 - 14 * s), (hx2 + 18 * s * d, hy2 - 10 * s), (sn[0], sn[1] - 4 * s), (sn[0], sn[1] + 10 * s), (hx2 - 4 * s * d, hy2 + 18 * s)], fill=col, outline=OUT, w=lw)
        pen.ellipse(sn[0] - 2 * s * d, sn[1] + 3 * s, 5 * s, 4 * s, fill=dk, outline=None, w=0)
        pen.ellipse(hx2 + 6 * s * d, hy2 - 4 * s, 3 * s, 3 * s, fill=(20, 14, 12), outline=None, w=0)
        if hd == "ox":
            pen.line([(hx2 - 2 * s * d, hy2 - 14 * s), (hx2 - 18 * s * d, hy2 - 30 * s), (hx2 - 8 * s * d, hy2 - 40 * s)], (230, 220, 196), 5 * s)
        if hd in ("mule",):
            pen.poly([(hx2 - 6 * s * d, hy2 - 12 * s), (hx2 - 14 * s * d, hy2 - 48 * s), (hx2 + 2 * s * d, hy2 - 14 * s)], fill=col, outline=OUT, w=lw)
        if hd in ("horse", "dog", "wolf", "goat"):
            pen.poly([(hx2 - 6 * s * d, hy2 - 12 * s), (hx2 - 8 * s * d, hy2 - 30 * s), (hx2 + 4 * s * d, hy2 - 14 * s)], fill=col, outline=OUT, w=lw)
        if hd == "goat":
            pen.line([(hx2, hy2 - 14 * s), (hx2 - 14 * s * d, hy2 - 30 * s)], (200, 190, 170), 4 * s)
            pen.line([(sn[0] - 6 * s * d, sn[1] + 10 * s), (sn[0] - 8 * s * d, sn[1] + 24 * s)], dk, 4 * s)
        if hd == "horse":
            pen.line([(nx - 6 * s * d, ny - 8 * s), (hx2 - 8 * s * d, hy2 - 16 * s)], dk, 8 * s)
    elif hd == "pig":
        hx2, hy2 = nx + 14 * s * d, top + Bh * (0.45 + hb * 0.4)
        pen.ellipse(hx2, hy2, 26 * s, 22 * s, fill=col, outline=OUT, w=lw)
        pen.poly([(hx2 + 14 * s * d, hy2 - 8 * s), (hx2 + 34 * s * d, hy2 - 4 * s), (hx2 + 34 * s * d, hy2 + 12 * s), (hx2 + 14 * s * d, hy2 + 12 * s)], fill=col, outline=OUT, w=lw)
        pen.poly([(hx2 - 4 * s * d, hy2 - 18 * s), (hx2 + 8 * s * d, hy2 - 30 * s), (hx2 + 10 * s * d, hy2 - 14 * s)], fill=col, outline=OUT, w=lw)
        pen.ellipse(hx2 + 6 * s * d, hy2 - 4 * s, 3 * s, 3 * s, fill=(20, 14, 12), outline=None, w=0)
    else:   # sheep
        hx2, hy2 = nx + 6 * s * d, top + Bh * (0.2 + hb * 0.5)
        pen.poly([(hx2 - 8 * s * d, hy2 - 12 * s), (hx2 + 26 * s * d, hy2 - 2 * s), (hx2 + 22 * s * d, hy2 + 16 * s), (hx2 - 6 * s * d, hy2 + 14 * s)], fill=dk, outline=OUT, w=lw)
        pen.ellipse(hx2 + 2 * s * d, hy2 - 10 * s, 12 * s, 9 * s, fill=col, outline=OUT, w=lw * 0.8)
        pen.ellipse(hx2 + 12 * s * d, hy2 + 0 * s, 2.5 * s, 2.5 * s, fill=(240, 230, 200), outline=None, w=0)
    for hx, ph in hips[2:]: draw_leg(hx, ph, False)
    return dict(nose=(X(L * 0.8), top + Bh * 0.3), back=(X(0), top), front=(X(L * 0.48), top + Bh * 0.2), rear=(X(-L * 0.5), top + Bh * 0.4), top=top)

def hen(pen, x, g, s, t, seed=0, d=1, lw=2):
    r = random.Random(seed); peck = max(0, math.sin(t * 3 + seed * 2)) ** 6
    X = lambda u: x + u * s * d
    pen.ellipse(X(0), g - 22 * s, 22 * s, 16 * s, fill=(196, 150, 96) if seed % 2 else (230, 220, 200), outline=OUT, w=lw)
    pen.poly([(X(-18), g - 28 * s), (X(-32), g - 44 * s), (X(-24), g - 20 * s)], fill=shade((196, 150, 96), 0.8), outline=OUT, w=lw)
    hx, hy = X(18 + peck * 10), g - (36 - peck * 26) * s
    pen.ellipse(hx, hy, 9 * s, 9 * s, fill=(196, 150, 96) if seed % 2 else (230, 220, 200), outline=OUT, w=lw)
    pen.ellipse(hx, hy - 9 * s, 4 * s, 4 * s, fill=(196, 50, 40), outline=None, w=0)
    pen.poly([(hx + 7 * s * d, hy - 2 * s), (hx + 15 * s * d, hy + 1 * s), (hx + 7 * s * d, hy + 4 * s)], fill=(230, 180, 60), outline=None)
    for k in (-5, 5): pen.line([(X(k), g - 8 * s), (X(k), g)], (220, 170, 60), 2.5 * s)

def bird(pen, x, y, s, t, seed=0):
    f = math.sin(t * 14 + seed) * 10 * s
    pen.line([(x - 14 * s, y - f), (x, y), (x + 14 * s, y - f)], (40, 34, 30), 3 * s)


# =================================================================== more props
def sickle(pen, hand, ang, s=1.0):
    x, y = hand; a = math.radians(ang)
    pen.line([(x, y), (x + math.cos(a) * 26 * s, y + math.sin(a) * 26 * s)], (130, 96, 60), 6 * s)
    cx, cy = x + math.cos(a) * 26 * s, y + math.sin(a) * 26 * s
    pts = [(cx + math.cos(a + b) * 40 * s * math.sin(b * 1.4 + 0.3), cy + math.sin(a + b) * 40 * s * math.sin(b * 1.4 + 0.3)) for b in np.linspace(0, 2.2, 10)]
    pen.line(pts, (170, 170, 176), 5 * s)

def pitchfork(pen, a, b, s=1.0):
    pen.line([a, b], (140, 104, 64), 6 * s)
    v = ((b[0] - a[0]), (b[1] - a[1])); l = math.hypot(*v) or 1; v = (v[0] / l, v[1] / l); n = (-v[1], v[0])
    for k in (-1, 0, 1):
        pen.line([(b[0] + n[0] * k * 10 * s, b[1] + n[1] * k * 10 * s), (b[0] + n[0] * k * 12 * s + v[0] * 34 * s, b[1] + n[1] * k * 12 * s + v[1] * 34 * s)], (140, 104, 64), 4 * s)

def axe(pen, a, b, s=1.0):
    pen.line([a, b], (140, 104, 64), 7 * s)
    v = ((b[0] - a[0]), (b[1] - a[1])); l = math.hypot(*v) or 1; v = (v[0] / l, v[1] / l); n = (-v[1], v[0])
    pen.poly([b, (b[0] + n[0] * 26 * s, b[1] + n[1] * 26 * s), (b[0] + n[0] * 30 * s - v[0] * 26 * s, b[1] + n[1] * 30 * s - v[1] * 26 * s), (b[0] - v[0] * 18 * s, b[1] - v[1] * 18 * s)], fill=(140, 140, 146), outline=OUT, w=2)

def hammer(pen, a, b, s=1.0):
    pen.line([a, b], (140, 104, 64), 6 * s)
    v = ((b[0] - a[0]), (b[1] - a[1])); l = math.hypot(*v) or 1; v = (v[0] / l, v[1] / l); n = (-v[1], v[0])
    pen.poly([(b[0] + n[0] * 16 * s, b[1] + n[1] * 16 * s), (b[0] - n[0] * 16 * s, b[1] - n[1] * 16 * s), (b[0] - n[0] * 16 * s + v[0] * 14 * s, b[1] - n[1] * 16 * s + v[1] * 14 * s), (b[0] + n[0] * 16 * s + v[0] * 14 * s, b[1] + n[1] * 16 * s + v[1] * 14 * s)], fill=(90, 90, 96), outline=OUT, w=2)

def book(pen, x, y, s=1.0, open_=True):
    if open_:
        pen.poly([(x - 40 * s, y), (x, y + 6 * s), (x, y - 26 * s), (x - 40 * s, y - 32 * s)], fill=(238, 226, 196), outline=OUT, w=2)
        pen.poly([(x, y + 6 * s), (x + 40 * s, y), (x + 40 * s, y - 32 * s), (x, y - 26 * s)], fill=(238, 226, 196), outline=OUT, w=2)
        for k in range(3):
            pen.line([(x - 34 * s, y - 24 * s + k * 7 * s), (x - 6 * s, y - 20 * s + k * 7 * s)], (120, 90, 70), 1.5)
    else:
        pen.poly([(x - 30 * s, y), (x + 30 * s, y), (x + 30 * s, y - 40 * s), (x - 30 * s, y - 40 * s)], fill=(110, 50, 40), outline=OUT, w=2)

def candle(pen, x, y, t, s=1.0, sebo=True):
    pen.poly([(x - 8 * s, y), (x + 8 * s, y), (x + 8 * s, y - 50 * s), (x - 8 * s, y - 50 * s)], fill=(226, 214, 176) if sebo else (240, 232, 210), outline=OUT, w=2)
    flame(pen, x, y - 50 * s, 30 * s, t, 1.0, seed=int(x) % 7)

def candil(pen, x, y, t, s=1.0):
    pen.poly([(x - 30 * s, y), (x + 20 * s, y), (x + 34 * s, y - 14 * s), (x - 24 * s, y - 16 * s)], fill=(160, 100, 60), outline=OUT, w=2)
    pen.line([(x - 26 * s, y - 14 * s), (x - 40 * s, y - 50 * s)], (90, 70, 50), 3 * s)
    flame(pen, x + 30 * s, y - 16 * s, 26 * s, t, 1.0, seed=3)

def sheaf(pen, x, g, s=1.0, col=(214, 176, 90)):
    for k in range(9):
        a = math.radians(-20 + k * 5)
        pen.line([(x, g), (x + math.sin(a) * 90 * s, g - math.cos(a) * 90 * s)], shade(col, 0.9 + (k % 3) * 0.06), 4 * s)
        pen.ellipse(x + math.sin(a) * 92 * s, g - math.cos(a) * 92 * s, 5 * s, 10 * s, fill=col, outline=OUT, w=1.5)
    pen.poly([(x - 12 * s, g - 46 * s), (x + 12 * s, g - 46 * s), (x + 12 * s, g - 38 * s), (x - 12 * s, g - 38 * s)], fill=(160, 120, 60), outline=OUT, w=1.5)

def wheat_row(pen, x0, x1, g, h, t, col=(214, 180, 96), cut_to=None, seed=0, dens=9, wind=1.0):
    """standing cereal; stalks left of cut_to are cut (stubble)"""
    r = random.Random(seed)
    x = x0
    while x < x1:
        hh = h * r.uniform(0.85, 1.1)
        cut = cut_to is not None and x < cut_to
        sway = math.sin(t * 1.6 + x * 0.02) * 6 * wind
        if cut:
            pen.line([(x, g), (x, g - hh * 0.18)], shade(col, 0.85), 2.5)
        else:
            pen.line([(x, g), (x + sway, g - hh)], shade(col, 0.88), 2.5)
            pen.ellipse(x + sway, g - hh - 6, 3.5, 9, fill=col, outline=OUT, w=1)
        x += dens * r.uniform(0.7, 1.3)

def coin_stack(pen, x, y, n, s=1.0):
    for k in range(n):
        pen.ellipse(x, y - k * 6 * s, 16 * s, 5 * s, fill=(200, 170, 90), outline=OUT, w=1.5)

def plow(pen, a, s, d=1):
    """arado romano: pole (to the yoke), beam, share digging into the ground, handle (esteva)"""
    x, g = a
    pen.line([(x, g - 8 * s), (x + 300 * s * d, g - 70 * s)], (130, 96, 60), 8 * s)          # pole to the yoke
    pen.poly([(x - 6 * s * d, g + 4 * s), (x + 40 * s * d, g - 4 * s), (x + 30 * s * d, g - 16 * s), (x - 10 * s * d, g - 12 * s)], fill=(150, 150, 156), outline=OUT, w=2)  # iron share
    pen.line([(x - 4 * s * d, g - 6 * s), (x - 60 * s * d, g - 90 * s)], (130, 96, 60), 7 * s)  # handle
    return (x - 60 * s * d, g - 90 * s)

def yoke(pen, x, y, s, d=1):
    pen.poly([(x - 60 * s, y - 6 * s), (x + 60 * s, y - 6 * s), (x + 60 * s, y + 6 * s), (x - 60 * s, y + 6 * s)], fill=(140, 100, 60), outline=OUT, w=2)


# =================================================================== environments (plates)
def fields_plate(season="summer", village=True):
    pal = PAL["day"] if season != "autumn" else PAL["dusk"]
    pen = Pen()
    ridge(pen, 560, 34, pal["far"], seed=101)
    if village:
        church(pen, 1380, 640, 0.28, PAL["day"], lw=1.6)
        for k, x in enumerate((1300, 1500, 1560, 1240)):
            house(pen, x, 646 + k * 3, 70, 44, PAL["day"], roof="teja", door=0.4, seed=k + 300, lw=1.4)
    gcol = {"summer": (220, 186, 104), "autumn": (150, 112, 82), "spring": (140, 166, 92), "fallow": (184, 160, 120)}[season]
    pen.poly([(-50, 650), (W + 50, 640), (W + 50, H + 50), (-50, H + 50)], fill=gcol, outline=None)
    for i in range(14):
        y = lerp(660, 1080, (i / 13) ** 1.5)
        c = shade(gcol, 0.86 if i % 2 else 0.94)
        pen.line([(-50, y), (W + 50, y - 6)], c, 2 + i * 0.6)
    # strip boundaries (año y vez parcels)
    for k in range(5):
        pen.line([(200 + k * 380, 655), (lerp(200 + k * 380, -400 + k * 640, 1), 1080)], shade(gcol, 0.78), 2)
    tree(pen, 160, 690, 0.8, col=(108, 120, 76), seed=5)
    tree(pen, 1820, 700, 1.0, col=(108, 120, 76), seed=6)
    img = pen.result()
    return img

def era_plate():
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 540, 30, pal["far"], seed=111)
    church(pen, 1240, 640, 0.42, pal, lw=2)
    for k, x in enumerate((1050, 1600, 1700)):
        house(pen, x, 652, 120, 76, pal, roof="paja" if k else "teja", door=0.4, seed=k + 320, lw=1.8)
    pen.poly([(-50, 650), (W + 50, 640), (W + 50, H + 50), (-50, H + 50)], fill=(206, 182, 128), outline=None)
    pen.ellipse(960, 880, 760, 170, fill=(226, 206, 160), outline=OUT, w=3)      # the era (stone-paved threshing floor)
    for k in range(40):
        r = random.Random(k)
        a = r.uniform(0, 6.28); rr = r.uniform(0.2, 0.95)
        pen.ellipse(960 + math.cos(a) * 760 * rr, 880 + math.sin(a) * 170 * rr, 18, 6, fill=(212, 190, 140), outline=None, w=0)
    for x in (120, 260, 1700, 1820):   # haystacks / sheaves
        pen.poly([(x - 70, 700), (x + 70, 700), (x + 50, 600), (x, 570), (x - 50, 600)], fill=(222, 190, 110), outline=OUT, w=2.5)
    return pen.result()

def huerto_plate():
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 520, 30, pal["far"], seed=121)
    house(pen, 1100, 640, 520, 300, pal, roof="teja", door=0.3, win=0.75, side=0.0, seed=330, lw=3)
    fence(pen, -20, 1940, 700, 80)
    pen.poly([(-50, 700), (W + 50, 700), (W + 50, H + 50), (-50, H + 50)], fill=(150, 116, 80), outline=None)
    r = random.Random(4)
    for row in range(4):
        y = 760 + row * 80
        pen.poly([(40, y), (1880, y), (1880, y + 40), (40, y + 40)], fill=(120, 90, 64), outline=OUT, w=2)
        for k in range(26):
            x = 80 + k * 70 + r.uniform(-6, 6)
            kind = row % 4
            if kind == 0:   # cabbages
                pen.ellipse(x, y + 10, 26, 20, fill=(120, 160, 100), outline=OUT, w=2); pen.ellipse(x, y + 8, 12, 9, fill=(160, 190, 120), outline=None, w=0)
            elif kind == 1: # garlic / onion / leek tops
                for j in (-6, 0, 6): pen.line([(x + j, y + 20), (x + j * 2, y - 26)], (110, 150, 80), 4)
            elif kind == 2: # habas (bean plants)
                pen.line([(x, y + 20), (x, y - 40)], (90, 130, 70), 4)
                for j in range(3): pen.ellipse(x + (j % 2 * 2 - 1) * 10, y - 10 - j * 12, 9, 6, fill=(110, 150, 80), outline=None, w=0)
            else:
                pen.ellipse(x, y + 10, 18, 14, fill=(130, 150, 90), outline=OUT, w=1.5)
    return pen.result()

def vina_plate():
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 520, 40, pal["far"], seed=131)
    pen.poly([(-50, 560), (W + 50, 550), (W + 50, H + 50), (-50, H + 50)], fill=(190, 160, 110), outline=None)
    for row in range(7):
        y = lerp(600, 1060, (row / 6) ** 1.3); s = lerp(0.4, 1.4, row / 6)
        for k in range(int(26 / s)):
            x = (k + (row % 2) * 0.5) * 80 * s + 20
            pen.line([(x, y), (x + 4 * s, y - 40 * s)], (110, 80, 54), 5 * s)
            pen.ellipse(x + 4 * s, y - 52 * s, 30 * s, 20 * s, fill=(98, 128, 66), outline=OUT, w=1.5)
            if k % 3 == 0: pen.ellipse(x + 10 * s, y - 40 * s, 6 * s, 9 * s, fill=(90, 50, 80), outline=None, w=0)
    return pen.result()

def monte_plate(mode="day"):
    pal = PAL[mode]; pen = Pen()
    ridge(pen, 500, 50, pal["far"], seed=141)
    pen.poly([(-50, 640), (W + 50, 630), (W + 50, H + 50), (-50, H + 50)], fill=(150, 150, 96) if mode == "day" else (60, 64, 70), outline=None)
    r = random.Random(9)
    for k in range(22):   # holm oaks (encinas) on pasture: monte comunal
        x = r.uniform(-60, W + 60); g = r.uniform(640, 760)
        tree(pen, x, g, r.uniform(0.6, 1.0), col=(84, 104, 62) if mode == "day" else (36, 44, 44), trunk=(80, 60, 42), seed=k)
    for k in range(5):
        x = 200 + k * 380
        tree(pen, x, 1040 - (k % 2) * 40, 2.0, col=(78, 98, 58) if mode == "day" else (30, 38, 40), trunk=(80, 60, 42), seed=k + 40)
    return pen.result()

def rio_plate():
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 500, 40, pal["far"], seed=151)
    pen.poly([(-50, 600), (W + 50, 590), (W + 50, H + 50), (-50, H + 50)], fill=(160, 160, 100), outline=None)
    pen.poly([(-50, 920), (W + 50, 900), (W + 50, 1060), (-50, 1080)], fill=(110, 146, 160), outline=OUT, w=3)
    for k in range(10):
        y = 950 + (k % 4) * 26; x = k * 200
        pen.line([(x, y), (x + 80, y - 4)], (170, 200, 206), 3)
    for x in (100, 300, 1700):
        tree(pen, x, 880, 1.1, kind="poplar", col=(110, 140, 80), seed=x)
    # watermill (aceña): stone house on the bank, wheel drawn per frame
    house(pen, 860, 900, 420, 260, pal, roof="teja", door=0.25, win=0.7, side=0.15, seed=350, lw=3)
    return pen.result()

def mill_wheel(pen, x, y, r, t, lw=3):
    a0 = t * 1.2
    pen.ellipse(x, y, r, r, fill=None, outline=(96, 70, 46), w=10)
    for k in range(10):
        a = a0 + k * math.pi / 5
        pen.line([(x, y), (x + math.cos(a) * r, y + math.sin(a) * r)], (110, 80, 52), 6)
        pen.poly([(x + math.cos(a) * r, y + math.sin(a) * r), (x + math.cos(a) * (r + 26), y + math.sin(a) * (r + 26)),
                  (x + math.cos(a + 0.15) * (r + 26), y + math.sin(a + 0.15) * (r + 26)), (x + math.cos(a + 0.15) * r, y + math.sin(a + 0.15) * r)], fill=(120, 88, 58), outline=OUT, w=1.5)
    pen.ellipse(x, y, 14, 14, fill=(80, 60, 40), outline=OUT, w=2)
    for k in range(6):   # splash
        u = (t * 1.5 + k / 6) % 1
        pen.ellipse(x - r * 0.6 + k * 20, y + r * 0.9 - u * 30, 6, 4, fill=(230, 240, 245, int(200 * (1 - u))), outline=None, w=0)

def fuente_plate(mode="day"):
    pal = PAL[mode]; pen = Pen()
    house(pen, -60, 760, 560, 360, pal, roof="teja", door=0.6, win=0.2, side=0.0, seed=360, lw=3)
    house(pen, 1380, 760, 600, 360, pal, roof="paja", door=0.3, win=0.8, side=0.0, seed=361, lw=3)
    ridge(pen, 520, 26, pal["far"], seed=161, bottom=760)
    pen.poly([(-50, 760), (W + 50, 760), (W + 50, H + 50), (-50, H + 50)], fill=pal["ground"], outline=None)
    # stone fountain with a spout and trough
    st = pal["stone"]
    pen.poly([(760, 880), (1160, 880), (1160, 800), (760, 800)], fill=st, outline=OUT, w=3)
    pen.poly([(900, 800), (1020, 800), (1020, 560), (960, 520), (900, 560)], fill=shade(st, 0.92), outline=OUT, w=3)
    pen.poly([(770, 810), (1150, 810), (1150, 826), (770, 826)], fill=(120, 160, 176), outline=OUT, w=2)
    pen.line([(960, 640), (990, 650)], (110, 110, 116), 8)
    return pen.result()

def horno_plate():
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 520, 30, pal["far"], seed=171)
    house(pen, 1300, 760, 560, 340, pal, roof="teja", door=0.5, side=0.0, seed=370, lw=3)
    pen.poly([(-50, 760), (W + 50, 760), (W + 50, H + 50), (-50, H + 50)], fill=pal["ground"], outline=None)
    # domed communal oven (horno de pan cocer)
    pen.poly([(260, 860), (1060, 860), (1060, 640), (260, 640)], fill=(196, 170, 136), outline=OUT, w=3)
    pts = [(260 + 800 * u, 640 - math.sin(math.pi * u) * 220) for u in np.linspace(0, 1, 24)]
    pen.poly(pts + [(1060, 640)], fill=(206, 176, 140), outline=OUT, w=3)
    mouth = [(560 + 200 * u, 860 - 40 - math.sin(math.pi * u) * 120) for u in np.linspace(0, 1, 14)]
    pen.poly([(560, 860)] + mouth + [(760, 860)], fill=(40, 24, 20), outline=OUT, w=3)
    for k in range(6):
        pen.line([(300 + k * 130, 720), (330 + k * 130, 850)], (176, 150, 116), 2)
    return pen.result()

def forge_plate():
    pen = Pen()
    img = vgrad(W, H, (60, 46, 40), (86, 64, 52), 1.0)
    pen.poly([(0, 760), (W, 760), (W, H), (0, H)], fill=(80, 64, 52), outline=None)
    for row in range(12):
        y = 760 - row * 64
        for k in range(14):
            pen.poly([(k * 140 + (row % 2) * 70, y), (k * 140 + (row % 2) * 70 + 132, y), (k * 140 + (row % 2) * 70 + 130, y - 58), (k * 140 + (row % 2) * 70 + 2, y - 60)], fill=(96, 80, 70), outline=(70, 56, 48), w=2)
    # hearth (fragua) with hood, anvil on a stump, tools on the wall
    pen.poly([(1180, 760), (1620, 760), (1620, 600), (1180, 600)], fill=(110, 96, 86), outline=OUT, w=3)
    pen.poly([(1160, 380), (1640, 380), (1560, 200), (1240, 200)], fill=(90, 76, 66), outline=OUT, w=3)
    for k, (x, y) in enumerate(((200, 300), (300, 280), (400, 300), (500, 290))):
        pen.line([(x, y - 60), (x, y + 60)], (140, 104, 64), 6)
        pen.poly([(x - 20, y + 60), (x + 20, y + 60), (x + 14, y + 80), (x - 14, y + 80)], fill=(110, 110, 116), outline=OUT, w=2)
    for k in range(4):   # horseshoes
        pen.ellipse(700 + k * 70, 300, 22, 26, fill=None, outline=(110, 110, 116), w=6)
    pen.poly([(700, 900), (860, 900), (850, 760), (710, 760)], fill=(110, 80, 56), outline=OUT, w=3)
    pen.poly([(640, 760), (920, 760), (900, 720), (740, 700), (640, 720)], fill=(70, 70, 78), outline=OUT, w=3)
    return comp(img, pen)

def church_int_plate():
    pen = Pen()
    img = vgrad(W, H, (90, 80, 72), (120, 104, 90), 1.0)
    st = (170, 156, 136)
    # nave seen along its axis: round arches receding to the apse
    for k in range(5):
        s = 1 - k * 0.17; cx = 960; w_ = 900 * s; base = 1000 - k * 60; hh = 700 * s
        pts = [(cx - w_ / 2, base)] + [(cx - w_ / 2 * math.cos(a), base - hh + 200 * s - w_ / 2 * 0.6 * math.sin(a)) for a in np.linspace(0, math.pi, 20)] + [(cx + w_ / 2, base)]
        pen.line(pts, shade(st, 0.9 - k * 0.05), 40 * s)
        pen.line(pts, OUT, 3)
    pen.poly([(820, 720), (1100, 720), (1100, 640), (820, 640)], fill=(200, 186, 160), outline=OUT, w=3)   # altar
    pen.poly([(830, 640), (1090, 640), (1090, 630), (830, 630)], fill=(236, 230, 214), outline=OUT, w=2)
    pen.line([(960, 630), (960, 520)], (190, 160, 80), 6); pen.line([(930, 560), (990, 560)], (190, 160, 80), 6)
    pen.poly([(0, 1000), (W, 1000), (W, H), (0, H)], fill=(130, 116, 100), outline=None)
    for k in range(6): pen.line([(0, 1010 + k * 14), (W, 1010 + k * 14)], (116, 102, 88), 2)
    return comp(img, pen)

def portico_plate():
    pal = PAL["day"]; pen = Pen()
    img = vgrad(W, H, pal["sky0"], pal["sky1"], 1.2)
    st = pal["stone"]
    pen.poly([(0, 220), (W, 220), (W, 820), (0, 820)], fill=shade(st, 0.88), outline=OUT, w=3)
    for row in range(12):
        y = 820 - row * 50
        pen.line([(0, y), (W, y)], shade(st, 0.8), 2)
    # arcade of round arches on paired columns (atrio porticado)
    for k in range(5):
        cx = 200 + k * 380
        pts = [(cx - 150, 820)] + [(cx - 150 * math.cos(a), 520 - 150 * math.sin(a)) for a in np.linspace(0, math.pi, 18)] + [(cx + 150, 820)]
        pen.poly(pts, fill=(80, 70, 62), outline=OUT, w=3)
    for k in range(6):
        cx = 10 + k * 380
        for j in (-14, 14):
            pen.poly([(cx + j - 10, 830), (cx + j + 10, 830), (cx + j + 8, 520), (cx + j - 8, 520)], fill=st, outline=OUT, w=2.5)
        pen.poly([(cx - 34, 520), (cx + 34, 520), (cx + 26, 490), (cx - 26, 490)], fill=shade(st, 1.05), outline=OUT, w=2.5)
    pen.poly([(0, 220), (W, 220), (W, 160), (0, 160)], fill=pal["roof"], outline=OUT, w=3)
    pen.poly([(0, 830), (W, 830), (W, H), (0, H)], fill=(200, 184, 150), outline=None)
    for k in range(8): pen.line([(k * 260, 830), (k * 300 - 200, H)], (180, 164, 130), 2)
    return comp(img, pen)

def market_plate():
    pal = PAL["day"]; pen = Pen()
    img = vgrad(W, H, pal["sky0"], pal["sky1"], 1.2)
    # town walls with a gate + houses of the villa
    pen.poly([(0, 520), (W, 520), (W, 760), (0, 760)], fill=pal["stone"], outline=OUT, w=3)
    for k in range(24):
        pen.poly([(k * 84, 520), (k * 84 + 46, 520), (k * 84 + 46, 490), (k * 84, 490)], fill=pal["stone"], outline=OUT, w=2)
    for x in (300, 1500):
        pen.poly([(x - 90, 760), (x + 90, 760), (x + 90, 400), (x - 90, 400)], fill=shade(pal["stone"], 0.95), outline=OUT, w=3)
        for k in range(4): pen.poly([(x - 90 + k * 48, 400), (x - 60 + k * 48, 400), (x - 60 + k * 48, 370), (x - 90 + k * 48, 370)], fill=shade(pal["stone"], 0.95), outline=OUT, w=2)
    pts = [(860, 760)] + [(960 - 100 * math.cos(a), 640 - 100 * math.sin(a)) for a in np.linspace(0, math.pi, 16)] + [(1060, 760)]
    pen.poly(pts, fill=(60, 50, 44), outline=OUT, w=3)
    pen.poly([(-50, 760), (W + 50, 760), (W + 50, H + 50), (-50, H + 50)], fill=pal["ground"], outline=None)
    # stalls with awnings
    for k, (x, c) in enumerate(((120, (170, 70, 60)), (620, (90, 110, 150)), (1180, (200, 160, 80)), (1640, (110, 130, 90)))):
        pen.poly([(x, 900), (x + 300, 900), (x + 300, 830), (x, 830)], fill=(150, 110, 70), outline=OUT, w=2.5)
        for j in (0, 300): pen.line([(x + j, 900), (x + j, 700)], (120, 86, 56), 8)
        pen.poly([(x - 20, 700), (x + 320, 700), (x + 300, 750), (x, 750)], fill=c, outline=OUT, w=2.5)
        for j in range(5): pen.line([(x + j * 64, 700), (x + j * 64 + 6, 750)], shade(c, 0.8), 3)
    return comp(img, pen)

def ermita_plate():
    pal = PAL["day"]; pen = Pen()
    img = vgrad(W, H, pal["sky0"], pal["sky1"], 1.2)
    ridge(pen, 600, 40, pal["far"], seed=181)
    pts = [(-50, 1080), (-50, 700), (600, 640), (1100, 420), (1500, 460), (W + 50, 620), (W + 50, 1080)]
    pen.poly(pts, fill=(170, 160, 100), outline=OUT, w=2)
    # hermitage on the hilltop
    church(pen, 1060, 470, 0.32, pal, lw=1.8)
    path = [(-40, 1040), (400, 900), (800, 700), (1080, 480)]
    pen.line(path, (214, 196, 150), 40); pen.line(path, (196, 176, 130), 4)
    for x, y in ((300, 760), (1600, 560), (1400, 700)):
        tree(pen, x, y, 0.9, seed=x)
    return comp(img, pen)

def frontier_plate():
    pal = PAL["dusk"]; pen = Pen()
    img = vgrad(W, H, pal["sky0"], pal["sky1"], 1.3)
    sun(pen, 1500, 560, 60, col=(255, 190, 120))
    ridge(pen, 620, 40, shade(pal["far"], 0.8), seed=191)
    pts = [(-50, 1080), (-50, 760), (500, 700), (900, 560), (1200, 600), (W + 50, 760), (W + 50, 1080)]
    pen.poly(pts, fill=shade(pal["mid"], 0.85), outline=OUT, w=2)
    # watchtower / small castle on the hill
    st = shade(pal["stone"], 0.9)
    pen.poly([(860, 580), (980, 580), (980, 380), (860, 380)], fill=st, outline=OUT, w=3)
    for k in range(4): pen.poly([(860 + k * 34, 380), (880 + k * 34, 380), (880 + k * 34, 356), (860 + k * 34, 356)], fill=st, outline=OUT, w=2)
    pen.poly([(760, 600), (1080, 600), (1080, 520), (760, 520)], fill=shade(st, 0.95), outline=OUT, w=3)
    return comp(img, pen)

def night_room_plate():
    pen = Pen()
    img = vgrad(W, H, (40, 30, 28), (60, 44, 36), 1.0)
    pen.poly([(0, 760), (W, 760), (W, H), (0, H)], fill=(70, 54, 42), outline=None)
    for row in range(14):
        y = 760 - row * 56
        for k in range(20):
            pen.poly([(k * 100 + (row % 2) * 50, y), (k * 100 + (row % 2) * 50 + 94, y), (k * 100 + (row % 2) * 50 + 92, y - 50), (k * 100 + (row % 2) * 50 + 2, y - 52)], fill=(74, 58, 48), outline=(56, 44, 36), w=1.6)
    pen.poly([(300, 800), (1500, 800), (1480, 860), (320, 860)], fill=(110, 80, 54), outline=OUT, w=3)   # table
    for x in (360, 1440): pen.line([(x, 860), (x, 1000)], (96, 70, 48), 14)
    return comp(img, pen)

def parchment_bg(seed=3):
    img = vgrad(W, H, (232, 216, 180), (214, 194, 152), 1.0)
    return texture(img, seed=seed, s=0.08)
