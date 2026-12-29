# -*- coding: utf-8 -*-
"""EP007 «Un día en un pueblo de Castilla, año 1200» — BATCH_01 (SC0001–SC0020, script lines 1–18).
HISTORY CIVILIAN MASTER V6.2: angular-profile civilians (civil.py), code-drawn plates (castilla.py).
    python b01.py list
    python b01.py stills [SC0001,SC0005]      -> qc/b01_SC*.png (frames at 12/50/88 %)
    python b01.py render [--jobs N] [--only SC0001,...] [--force]
"""
import os, sys, json, math, random, subprocess, wave
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\claude\unfolded-history-studio-v2")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from ink import Pen, SS, W, H, lerp, clamp, mix, ease_io, ease_out, ease_in, prog, back_out, paper_grain_overlay
from civil import civ, pose, walk_pose, walk_speed, blink, breathe, CAST, OUT, shade, draw_head, LIGHTS
from castilla import *
import polish as PL

EP = os.path.dirname(HERE)
FPS = 30
SFXDIR = r"D:\claude\episodes\EP001_pilot_constantinopla_1min\audio\sfx"
VOICE = os.path.join(EP, "02_VOICEOVER", "voice.mp3")
TL = {d["line"]: d for d in json.load(open(os.path.join(EP, "02_VOICEOVER", "timings.json"), encoding="utf-8"))["lines"]}
PLATES = os.path.join(HERE, "plates"); os.makedirs(PLATES, exist_ok=True)

def wt(n, word, occ=1):
    d = TL[n]; txt = d["text"]; i = -1
    for _ in range(occ): i = txt.find(word, i + 1)
    if i < 0: return d["voStart"]   # EP008: tolerant (b01 batch-1 cut table belongs to EP007)
    return d["voStart"] + (d["voEnd"] - d["voStart"]) * i / max(1, len(txt))
def L0(n): return TL[n]["start"]

_C = {}
def cache(key, fn):
    if key not in _C: _C[key] = fn()
    return _C[key]

def plate(name, fn):
    """background plates are drawn once and stored as PNG (reused by every worker / later batches)"""
    def load():
        p = os.path.join(PLATES, name + ".png")
        if not os.path.exists(p) or "--replate" in sys.argv:
            im = fn(); im.save(p)
        return Image.open(p).convert("RGBA" if name.endswith("_A") else "RGB")
    return cache("plate:" + name, load)

def cam(img, z, fx=0.5, fy=0.5):
    if abs(z - 1) < 1e-4: return img
    w, h = W / z, H / z
    x0 = clamp(fx * W - w / 2, 0, W - w); y0 = clamp(fy * H - h / 2, 0, H - h)
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))

def F(name, size): return ImageFont.truetype("C:/Windows/Fonts/" + name, max(1, int(size * SS)))

def stamp(pen, cx, cy, lines, u, size=64):
    """small wooden plaque / ink stamp with Spanish text (dates, places)"""
    if u <= 0: return
    a = int(255 * clamp(u * 2)); s = 0.9 + 0.1 * back_out(clamp(u * 1.6))
    w_ = max(len(l) for l in lines) * size * 0.52 * s + 60; h_ = len(lines) * size * 1.15 * s + 34
    pen.poly([(cx - w_ / 2, cy - h_ / 2), (cx + w_ / 2, cy - h_ / 2), (cx + w_ / 2, cy + h_ / 2), (cx - w_ / 2, cy + h_ / 2)], fill=(236, 222, 190, int(a * 0.92)), outline=OUT + (a,), w=3)
    pen.poly([(cx - w_ / 2 + 8, cy - h_ / 2 + 8), (cx + w_ / 2 - 8, cy - h_ / 2 + 8), (cx + w_ / 2 - 8, cy + h_ / 2 - 8), (cx - w_ / 2 + 8, cy + h_ / 2 - 8)], fill=None, outline=(150, 60, 44, a), w=2)
    for i, l in enumerate(lines):
        y = cy - (len(lines) - 1) * size * 0.58 * s + i * size * 1.15 * s
        pen.text((cx, y), l, F("BOOKOSB.TTF" if i == 0 else "BOOKOSBI.TTF", size * s * (1 if i == 0 else 0.62)), fill=(66, 42, 30), alpha=a)


# =================================================================== plates
def village_plate(mode):
    """extreme wide: the village on the meseta (sky drawn per frame -> RGBA plate)"""
    pal = PAL[mode]; pen = Pen()
    ridge(pen, 600, 50, pal["far"], seed=3)               # sierra
    ridge(pen, 680, 26, mix(pal["far"], pal["mid"], 0.5), seed=5)
    ridge(pen, 760, 14, pal["mid"], seed=8)
    pen.poly([(-50, 770), (W + 50, 760), (W + 50, H + 50), (-50, H + 50)], fill=pal["ground"], outline=None)
    field_rows(pen, 790, 1080, -50, W + 50, shade(pal["ground"], 0.9), n=12)
    # houses around the church
    r = random.Random(11)
    spots = [(260, 820, 150, 92, "paja"), (430, 834, 170, 100, "teja"), (1260, 830, 160, 96, "teja"), (1440, 822, 150, 90, "paja"),
             (1620, 840, 180, 104, "teja"), (120, 860, 170, 104, "teja"), (560, 880, 180, 112, "paja"), (1120, 880, 190, 112, "teja"),
             (1780, 880, 160, 100, "paja"), (330, 930, 200, 120, "teja"), (1350, 936, 210, 124, "paja")]
    church(pen, 690, 850, 0.78, pal, lw=3)
    tops = []
    for i, (x, b, w_, h_, rf) in enumerate(spots):
        hs = house(pen, x, b, w_, h_, pal, roof=rf, door=0.3 + r.random() * 0.4, win=0.75 if i % 3 == 0 else None, glow=0.0, seed=i, lw=2.6)
        tops.append(hs["peak"])
    for x in (60, 1880, 980, 1580):
        tree(pen, x, 900 + (x % 7) * 6, 0.9, col=shade(pal["mid"], 0.75), trunk=shade(pal["shadow"], 1.1), seed=x)
    img = pen.result()
    return img

def sky_img(mode, t=0.0, sun_u=None):
    pal = PAL[mode]
    img = vgrad(W, H, pal["sky0"], pal["sky1"], 1.3)
    pen = Pen()
    if mode == "night":
        stars(pen, t, 180, seed=4, area=(0, 0, W, 560)); moon(pen, 1500, 190, 46)
    return comp(img, pen)

def lane_plate():
    pal = PAL["night"]; pen = Pen()
    # a lane between houses, one-point-ish perspective toward the church
    pen.poly([(0, 1080), (W, 1080), (1160, 620), (800, 620)], fill=pal["ground"], outline=None)
    for k in range(9):
        y = lerp(640, 1080, (k / 8) ** 1.6)
        pen.line([(lerp(800, 0, (y - 620) / 460) + 20, y), (lerp(1160, W, (y - 620) / 460) - 20, y + 3)], shade(pal["ground"], 0.86), 2)
    church(pen, 760, 620, 0.42, pal, lw=2.2)
    # left houses (receding)
    for i, (x, b, w_, h_) in enumerate(((560, 650, 160, 120), (300, 720, 240, 190), (-60, 840, 330, 300))):
        house(pen, x, b, w_, h_, pal, roof="teja" if i != 1 else "paja", door=0.6, win=0.25, glow=0.0, side=0.12, seed=i + 20, lw=3)
    for i, (x, b, w_, h_) in enumerate(((1160, 650, 150, 116), (1350, 730, 240, 200), (1620, 860, 340, 300))):
        house(pen, x, b, w_, h_, pal, roof="paja" if i != 1 else "teja", door=0.35, win=0.8, glow=0.0, side=0.0, seed=i + 40, lw=3)
    return pen.result()

def interior_plate():
    """one-room peasant house: earth floor, central hearth, beams, straw pallets, animal stall behind wattle"""
    wall = (122, 96, 74); pen = Pen()
    img = vgrad(W, H, (70, 52, 42), (96, 72, 56), 1.0)
    pen.poly([(0, 690), (W, 690), (W, H), (0, H)], fill=(104, 82, 62), outline=None)        # floor
    for k in range(40):
        r = random.Random(k); x = r.uniform(0, W); y = r.uniform(720, 1070)
        pen.ellipse(x, y, r.uniform(6, 20), r.uniform(2, 5), fill=(88, 68, 52), outline=None, w=0)
    # back wall stones + adobe
    pen.poly([(0, 0), (W, 0), (W, 690), (0, 690)], fill=wall, outline=None)
    r = random.Random(3)
    for row in range(14):
        y = 690 - row * 52
        for k in range(22):
            x = (k + (row % 2) * 0.5) * 96 + r.uniform(-8, 8)
            pen.poly([(x, y), (x + 88, y + r.uniform(-3, 3)), (x + 86, y - 46), (x + 2, y - 48)], fill=shade(wall, r.uniform(0.86, 1.06)), outline=shade(wall, 0.7), w=1.6)
    # beams
    for x in (380, 1100, 1700):
        pen.poly([(x - 20, 0), (x + 20, 0), (x + 20, 700), (x - 20, 700)], fill=(76, 54, 38), outline=OUT, w=3)
    pen.poly([(0, 60), (W, 40), (W, 90), (0, 110)], fill=(70, 50, 36), outline=OUT, w=3)
    # shelf with jars + hanging herbs, a sickle on the wall
    pen.poly([(1180, 330), (1560, 330), (1560, 350), (1180, 350)], fill=(110, 80, 54), outline=OUT, w=2.5)
    for k, c in enumerate(((176, 104, 66), (150, 120, 90), (190, 130, 80))):
        jar(pen, 1240 + k * 110, 330, 1.2, col=c)
    for k in range(4):
        x = 520 + k * 60
        pen.line([(x, 110), (x, 200)], (150, 130, 100), 2)
        for j in range(5):
            pen.ellipse(x + (j % 2 - 0.5) * 14, 200 + j * 14, 10, 7, fill=(110, 120, 70), outline=OUT, w=1.5)
    # wattle partition + mule (stall at the right)
    pen.poly([(1620, 520), (W, 520), (W, 760), (1620, 760)], fill=(120, 96, 64), outline=OUT, w=3)
    for k in range(8):
        y = 540 + k * 28
        pen.line([(1620, y), (W, y + 4)], (92, 70, 46), 4)
    for x in range(1630, W, 60):
        pen.line([(x, 515), (x, 765)], (84, 62, 40), 7)
    # mule head over the partition
    mx, my = 1760, 470
    pen.poly([(mx - 70, my + 60), (mx - 40, my - 10), (mx + 40, my - 30), (mx + 90, my + 20), (mx + 70, my + 60)], fill=(110, 92, 80), outline=OUT, w=3)
    pen.poly([(mx + 40, my - 30), (mx + 150, my + 30), (mx + 160, my + 70), (mx + 120, my + 80), (mx + 70, my + 40)], fill=(110, 92, 80), outline=OUT, w=3)
    for e in (-1, 1):
        pen.poly([(mx + 10 + e * 14, my - 20), (mx - 10 + e * 30, my - 120), (mx + 20 + e * 14, my - 30)], fill=(100, 84, 74), outline=OUT, w=3)
    pen.ellipse(mx + 70, my + 10, 6, 6, fill=(20, 16, 14), outline=None, w=0)
    pen.ellipse(mx + 148, my + 58, 14, 10, fill=(70, 60, 56), outline=OUT, w=2)
    # straw pallets on the floor (left)
    for (x, y, w_) in ((120, 850, 560), (180, 960, 520)):
        pen.poly([(x, y), (x + w_, y - 10), (x + w_ + 30, y + 50), (x - 20, y + 60)], fill=(196, 168, 106), outline=OUT, w=3)
        for k in range(16):
            xx = x + k * w_ / 16
            pen.line([(xx, y + 4), (xx + 24, y + 50)], (170, 140, 80), 2)
    # chickens roosting on a pole
    pen.line([(900, 520), (1180, 520)], (90, 64, 44), 8)
    for k in range(3):
        cx_ = 950 + k * 90
        pen.ellipse(cx_, 495, 30, 22, fill=(206, 190, 160), outline=OUT, w=2.2)
        pen.ellipse(cx_ + 22, 474, 12, 11, fill=(206, 190, 160), outline=OUT, w=2)
        pen.ellipse(cx_ + 26, 462, 5, 6, fill=(190, 60, 46), outline=None, w=0)
    img = comp(img, pen)
    return texture(img, seed=5, s=0.06)

def neighbor_plate():
    pal = PAL["night"]; pen = Pen()
    pen.poly([(0, 860), (W, 840), (W, H), (0, H)], fill=pal["ground"], outline=None)
    for k in range(6):
        y = 870 + k * 36
        pen.line([(0, y), (W, y - 12)], shade(pal["ground"], 0.88), 2)
    house(pen, 620, 760, 420, 240, pal, roof="teja", door=None, win=0.5, glow=0.0, side=0.1, seed=9, lw=2.6)
    tree(pen, 1120, 820, 1.2, col=shade(pal["mid"], 0.9), trunk=pal["shadow"], seed=3)
    h1 = house(pen, -120, 880, 620, 380, pal, roof="paja", door=0.72, win=0.3, glow=0.0, side=0.0, seed=2, lw=3.4)
    h2 = house(pen, 1260, 870, 640, 390, pal, roof="teja", door=0.28, win=0.75, glow=0.0, side=0.0, seed=7, lw=3.4)
    return pen.result()

def street_plate(mode="dawn"):
    """village street in early morning (reference composition): church behind, houses, cart, jars"""
    pal = PAL[mode]; pen = Pen()
    ridge(pen, 560, 40, pal["far"], seed=12)
    ridge(pen, 640, 20, pal["mid"], seed=14)
    church(pen, 520, 760, 0.95, pal, lw=3.2)
    house(pen, -40, 770, 420, 300, pal, roof="teja", door=0.5, win=0.8, side=0.1, seed=31, lw=3)
    house(pen, 1300, 770, 520, 300, pal, roof="paja", door=0.4, win=0.8, side=0.0, seed=32, lw=3)
    pen.poly([(-50, 760), (W + 50, 760), (W + 50, H + 50), (-50, H + 50)], fill=pal["ground"], outline=None)
    for k in range(14):
        r = random.Random(k)
        pen.ellipse(r.uniform(0, W), r.uniform(800, 1060), r.uniform(8, 18), r.uniform(4, 8), fill=shade(pal["ground"], 0.88), outline=OUT, w=1.5)
    # props at the edges
    tree(pen, 1830, 800, 1.5, col=(108, 120, 76) if mode != "night" else (50, 60, 60), seed=4)
    return pen.result()

def hill_plate(mode="day"):
    """village from the hill: church, houses, eras, fields, vineyard, monte, river with mill (RGBA)"""
    pal = PAL[mode]; pen = Pen()
    ridge(pen, 470, 46, pal["far"], seed=21)
    ridge(pen, 540, 24, mix(pal["far"], pal["mid"], 0.5), seed=22)
    pen.poly([(-50, 560), (W + 50, 550), (W + 50, H + 50), (-50, H + 50)], fill=pal["mid"], outline=None)
    # fields (cereal strips), vineyard rows, monte
    r = random.Random(4)
    for i in range(9):
        x0 = -40 + i * 230; c = [(214, 186, 110), (196, 170, 104), (160, 150, 96), (186, 150, 90)][i % 4]
        pen.poly([(x0, 580), (x0 + 220, 576), (x0 + 260, 700), (x0 - 10, 706)], fill=c, outline=OUT, w=2)
        for k in range(6):
            pen.line([(x0 + 10 + k * 36, 584), (x0 + 6 + k * 44, 700)], shade(c, 0.86), 1.5)
    for k in range(9):   # vineyard
        y = 720 + k * 14
        for j in range(18):
            pen.ellipse(1300 + j * 34 + (k % 2) * 17, y, 8, 5, fill=(96, 120, 64), outline=None, w=0)
    for k in range(16):  # monte (oaks)
        tree(pen, 40 + k * 46 + r.uniform(-10, 10), 760 + (k % 3) * 18, 0.55, col=(92, 108, 64), trunk=(84, 64, 44), seed=k)
    # river + mill
    pts = [(1250, 560), (1320, 640), (1500, 700), (1700, 820), (2000, 900)]
    pen.line(pts, (120, 150, 160), 26); pen.line(pts, (150, 180, 186), 12)
    house(pen, 1600, 770, 120, 80, pal, roof="teja", door=0.3, side=0.2, seed=50, lw=2)
    pen.ellipse(1740, 760, 34, 34, fill=None, outline=(96, 70, 46), w=6)
    # village
    church(pen, 820, 830, 0.62, pal, lw=2.6)
    for i, (x, b, w_, h_, rf) in enumerate(((560, 840, 130, 80, "teja"), (700, 880, 140, 86, "paja"), (430, 880, 140, 84, "teja"),
                                            (1300, 850, 130, 80, "paja"), (1450, 880, 150, 90, "teja"), (1150, 890, 150, 88, "teja"),
                                            (300, 930, 170, 100, "paja"), (980, 940, 170, 100, "teja"), (1260, 960, 180, 104, "paja"))):
        house(pen, x, b, w_, h_, pal, roof=rf, door=0.4, seed=60 + i, lw=2.2)
    # eras (threshing floors): round flat circles
    for x, y in ((240, 1010), (1600, 1000)):
        pen.ellipse(x, y, 110, 26, fill=(222, 204, 160), outline=OUT, w=2)
    return pen.result()

def church_close_plate(modern=False):
    pal = dict(PAL["day"]); pen = Pen()
    img = vgrad(W, H, (160, 196, 210), (236, 228, 204), 1.2)
    ridge(pen, 640, 30, pal["far"], seed=31)
    church(pen, 420, 860, 1.25, pal, lw=3.6)
    house(pen, -80, 870, 380, 280, pal, roof="teja", door=0.6, win=0.2, side=0.0, seed=71, lw=3)
    house(pen, 1550, 880, 420, 300, pal, roof="teja" if modern else "paja", door=0.3, win=0.8, side=0.0, seed=72, lw=3)
    if modern:
        # asphalt, kerb, lamp post, parked car, cables, a bench: same church, today
        pen.poly([(-50, 900), (W + 50, 900), (W + 50, H + 50), (-50, H + 50)], fill=(98, 98, 104), outline=None)
        pen.poly([(-50, 870), (W + 50, 870), (W + 50, 905), (-50, 905)], fill=(190, 186, 176), outline=OUT, w=2)
        for k in range(8):
            pen.poly([(k * 280, 990), (k * 280 + 150, 990), (k * 280 + 150, 1002), (k * 280, 1002)], fill=(236, 232, 220), outline=None)
        pen.line([(1480, 870), (1480, 520)], (60, 64, 70), 9)
        pen.line([(1480, 524), (1420, 500)], (60, 64, 70), 7)
        pen.poly([(1380, 488), (1440, 488), (1432, 512), (1388, 512)], fill=(230, 220, 170), outline=OUT, w=2)
        pen.line([(0, 330), (700, 380), (1480, 360), (W, 400)], (40, 40, 44), 2)
        cx, cy = 640, 960   # small car
        pen.poly([(cx - 160, cy), (cx + 170, cy), (cx + 176, cy - 50), (cx + 110, cy - 60), (cx + 60, cy - 110), (cx - 90, cy - 110), (cx - 140, cy - 60), (cx - 170, cy - 50)], fill=(150, 46, 40), outline=OUT, w=3)
        pen.poly([(cx - 80, cy - 100), (cx - 10, cy - 100), (cx - 10, cy - 64), (cx - 122, cy - 64)], fill=(170, 200, 214), outline=OUT, w=2)
        pen.poly([(cx + 4, cy - 100), (cx + 54, cy - 100), (cx + 96, cy - 64), (cx + 4, cy - 64)], fill=(170, 200, 214), outline=OUT, w=2)
        for wx in (cx - 96, cx + 104):
            pen.ellipse(wx, cy, 34, 34, fill=(40, 40, 44), outline=OUT, w=2); pen.ellipse(wx, cy, 14, 14, fill=(180, 180, 186), outline=None, w=0)
        pen.poly([(1000, 880), (1160, 880), (1160, 846), (1000, 846)], fill=(120, 84, 56), outline=OUT, w=2)
        for x in (1010, 1150):
            pen.line([(x, 880), (x, 900)], (50, 50, 54), 5)
    else:
        pen.poly([(-50, 870), (W + 50, 870), (W + 50, H + 50), (-50, H + 50)], fill=pal["ground"], outline=None)
        for k in range(12):
            r = random.Random(k + 5)
            pen.ellipse(r.uniform(0, W), r.uniform(900, 1060), r.uniform(10, 20), r.uniform(4, 8), fill=shade(pal["ground"], 0.86), outline=OUT, w=1.5)
        fence(pen, 1250, 1500, 900, 80)
    img = comp(img, pen)
    return texture(img, seed=8, s=0.05)

MAP_SPEC = {"bbox": [-10.2, 35.6, 4.4, 44.3], "size": [1920, 1080], "relief": 0.9,
            "rivers": ["Duero", "Tajo", "Ebro", "Guadiana", "Guadalquivir", "Miño"], "compass": True, "seed": 7}
KINGDOMS = [  # approximate borders c. 1200 (verified only roughly: label as approximate)
    ("Portugal", "#6f8a5a", [[-9.8, 42.2], [-8.2, 42.15], [-6.9, 41.95], [-6.6, 41.2], [-6.95, 40.2], [-7.0, 39.0], [-7.6, 38.45], [-8.9, 38.3], [-9.9, 38.5]], (-8.1, 40.4)),
    ("León", "#9a5a6a", [[-9.6, 43.9], [-4.6, 43.6], [-4.7, 42.5], [-5.2, 41.6], [-5.5, 40.6], [-6.0, 39.8], [-6.95, 39.6], [-6.95, 40.2], [-6.6, 41.2], [-6.9, 41.95], [-8.2, 42.15], [-9.8, 42.2]], (-6.0, 42.3)),
    ("Castilla", "#b3864a", [[-4.6, 43.6], [-1.75, 43.45], [-2.45, 42.65], [-1.9, 42.0], [-1.75, 41.0], [-1.6, 40.25], [-1.95, 39.3], [-2.6, 38.95], [-3.6, 39.15], [-4.7, 39.45], [-5.5, 39.9], [-5.5, 40.6], [-5.2, 41.6], [-4.7, 42.5]], (-3.5, 41.0)),
    ("Navarra", "#a8604a", [[-1.75, 43.45], [-1.2, 43.15], [-0.75, 42.85], [-1.2, 42.3], [-1.9, 42.0], [-2.45, 42.65]], (-1.55, 42.7)),
    ("Aragón", "#c9a24a", [[-0.75, 42.85], [3.3, 42.5], [3.3, 41.7], [1.0, 41.0], [0.4, 40.7], [-0.6, 40.25], [-1.6, 40.25], [-1.75, 41.0], [-1.9, 42.0], [-1.2, 42.3]], (0.4, 41.8)),
]
ANDALUS = ("Al-Ándalus", "#5f8a7a", [[-9.9, 38.5], [-8.9, 38.3], [-7.6, 38.45], [-7.0, 39.0], [-6.95, 39.6], [-6.0, 39.8], [-5.5, 39.9], [-4.7, 39.45], [-3.6, 39.15], [-2.6, 38.95],
                                     [-1.95, 39.3], [-1.6, 40.25], [-0.6, 40.25], [0.4, 40.7], [1.2, 40.6], [1.0, 38.0], [-2.0, 36.4], [-6.0, 35.8], [-9.8, 36.6]], (-4.5, 37.6))

def map_base():
    from engine import geomap
    return geomap.render(MAP_SPEC).convert("RGB")

def map_region(name):
    from engine import geomap
    rg = [k for k in KINGDOMS + [ANDALUS] if k[0] == name][0]
    spec = dict(MAP_SPEC); spec["compass"] = False; spec["rivers"] = []
    spec["regions"] = [{"name": rg[0], "poly": rg[2], "color": rg[1], "alpha": 0.42, "smooth": 0}]
    return geomap.overlay(spec)

def MP(lon, lat):
    from engine import geomap
    fx, fy = geomap.project(MAP_SPEC, lon, lat)
    return (fx * W, fy * H)


# =================================================================== shots
def SC0001(t, D):   # "Es el año 1200." — the village at night, extreme wide
    img = sky_img("night", t)
    pl = plate("village_night_A", lambda: village_plate("night"))
    img = img.convert("RGBA"); img.alpha_composite(pl); img = img.convert("RGB")
    pen = Pen()
    for i, (x, y) in enumerate(((505, 724), (1338, 730), (1700, 742), (420, 816))):
        smoke(pen, x, y, t + i, seed=i, col=(150, 156, 180), alpha=40, n=6)
    img = comp(img, pen)
    # one window lights up: someone is already awake
    k = ease_out(prog(t, 1.0, 1.6))
    if k > 0: img = glow(img, 160 + 170 * 0.75 + 6, 860 - 104 * 0.62 - 8, 60, a=0.7 * k)
    img = cam(img, lerp(1.42, 1.5, ease_io(t / D)), 0.42, 0.66)
    pen = Pen(); stamp(pen, 960, 130, ["Castilla, año 1200"], prog(t, 0.25, 0.9), size=58)
    return comp(img, pen)

def SC0002(t, D):   # "Todavía es de noche en un pequeño pueblo de Castilla" — lane, push in
    img = sky_img("night", t + 3)
    img = img.convert("RGBA"); img.alpha_composite(plate("lane_night_A", lane_plate)); img = img.convert("RGB")
    pen = Pen()
    smoke(pen, 1440, 470, t, seed=2, col=(150, 156, 180), alpha=50)
    smoke(pen, 420, 470, t + 2, seed=5, col=(150, 156, 180), alpha=40)
    # a cat trots across the lane, facing the way it walks (d = -1: right to left), feet planted while in contact
    x0c, x1c = 1500, 520; d = -1 if x1c < x0c else 1
    v = abs(x1c - x0c) / D; cx = lerp(x0c, x1c, t / D); cy = 930
    S = 34.0; per = S / (0.6 * v)            # stride: stance foot moves back exactly as fast as the body moves forward
    X = lambda u: cx + u * d                 # +u = towards the head
    col = (40, 40, 52)
    def foot(q):
        q %= 1.0
        if q < 0.6: return (S / 2 - q / 0.6 * S, 0.0)
        u = (q - 0.6) / 0.4; return (-S / 2 + ease_io(u) * S, math.sin(math.pi * u) * 9)
    q = t / per; bob = abs(math.sin(math.pi * q * 2)) * 2
    legs = [(-28, 0.5), (32, 0.0), (-22, 0.0), (38, 0.5)]   # (hip x, phase): far legs first, then near legs
    for i, (hx, ph) in enumerate(legs):
        fx, fy = foot(q + ph); far = i < 2
        c = shade(col, 0.75) if far else col
        pen.line([(X(hx), cy - 20 - bob), (X(hx + fx * 0.5), cy - 8 - fy * 0.5), (X(hx + fx), cy - fy)], c, 6)
    pen.poly([(X(-44), cy - 30 - bob), (X(30), cy - 34 - bob), (X(44), cy - 50 - bob), (X(58), cy - 34 - bob), (X(42), cy - 18 - bob), (X(-40), cy - 16 - bob)], fill=col, outline=OUT, w=2)
    pen.line([(X(-42), cy - 26 - bob), (X(-66), cy - 46 - bob), (X(-74), cy - 66 - bob + math.sin(t * 5) * 5)], col, 6)
    for e in (40, 52):
        pen.poly([(X(e - 4), cy - 46 - bob), (X(e), cy - 62 - bob), (X(e + 4), cy - 46 - bob)], fill=col, outline=None)
    pen.ellipse(X(50), cy - 40 - bob, 3, 2, fill=(230, 220, 120), outline=None, w=0)
    img = comp(img, pen)
    img = glow(img, 1530, 640, 60, a=0.25)
    return cam(img, lerp(1.0, 1.16, ease_io(t / D)), 0.5, 0.58)

def _interior(t, heat=0.0, dark=0.72):
    img = plate("interior", interior_plate)
    return img

def _family_sleeping(pen, t, key, sit=0.0):
    # Pedro, Mingo and Sancha asleep on straw pallets, wool blanket up to the chin (head on the left, face up)
    from civil import LIGHTS as LL
    tn = lambda c: mix(c[:3], LL["night"]["tint"][0], LL["night"]["tint"][1])
    for who, x, g, h, ph in (("pedro", 200, 868, 420, 0.0), ("mingo", 250, 975, 300, 1.3), ("sancha", 520, 980, 250, 2.1)):
        br = math.sin(t * 1.4 + ph); sp_ = CAST[who]; hh = h * (0.175 if sp_["age"] < 13 else 0.145)
        draw_head(pen, sp_, pose(eyes="closed", mouth="line"), (x, g - hh * 0.42), hh, 1, -88, tn, max(1.5, h * 0.0065), sp_["age"] < 13)
        L_ = h * 0.82
        pen.poly([(x + hh * 0.35, g - hh * 0.55 - br * 2), (x + L_ * 0.45, g - hh * 0.75 - br * 3), (x + L_, g - hh * 0.45),
                  (x + L_ + 10, g + 8), (x + hh * 0.25, g + 10)], fill=tn((128, 98, 72)), outline=OUT, w=3)
        pen.line([(x + hh * 0.45, g - hh * 0.40), (x + L_ * 0.9, g - hh * 0.34)], tn((104, 80, 60)), 2.4)

def SC0003(t, D):   # "y alguien ya está despierto" — Elvira wakes and sits up
    img = _interior(t)
    pen = Pen(); key = "night"
    _family_sleeping(pen, t, key)
    u = ease_io(prog(t, 0.5, 1.8))
    eyes = "closed" if t < 0.45 else ("half" if t < 0.6 else blink(t))
    pen.poly([(820, 880), (1320, 868), (1350, 930), (800, 940)], fill=(196, 168, 106), outline=OUT, w=3)   # her pallet
    for k in range(14): pen.line([(830 + k * 36, 884), (850 + k * 36, 928)], (170, 140, 80), 2)
    civ(pen, "elvira", pose(lean=lerp(-82, -8, u), eyes=eyes, brow="neutral", hip=(0.0, 0.93), legs=((0.40, 0.02), (0.38, 0.0)),
                            armN=(lerp(-60, 25, u), lerp(10, 30, u)), armF=(lerp(-70, -10, u), 20), gaze=0.4 if u > 0.9 else 0.0, mouth="line"), 900, 905, 420, 1, key=key, shadow=False)
    bl = lerp(0, 1, u)
    pen.poly([(lerp(880, 930, bl), lerp(870, 880, bl)), (lerp(1060, 1080, bl), lerp(842, 850, bl)), (1290, 862), (1320, 910), (900, 918)], fill=mix((128, 98, 72), (60, 70, 120), 0.3), outline=OUT, w=3)
    # cold hearth: only a faint red glint
    embers(pen, 1400, 930, 90, t, heat=0.25)
    img = comp(img, pen)
    img = darken(img, 0.48)
    img = glow(img, 1400, 930, 260, col=(255, 120, 60), a=0.26)
    img = glow(img, 700, 880, 700, col=(120, 140, 220), a=0.16)   # moonlight from the smoke hole over the pallets   # moonlight from the smoke hole
    return cam(img, lerp(1.55, 1.62, ease_io(t / D)), 0.47, 0.78)

def shadow_figure(pen, kind, x, base, s, a):
    c = (26, 18, 16, int(170 * a))
    if a <= 0: return
    def P(pts): pen.poly([(x + px * s, base - py * s) for px, py in pts], fill=c, outline=None)
    if kind == "rey":       # king: crown, long robe, sceptre
        P([(-60, 0), (60, 0), (40, 260), (28, 300), (-28, 300), (-40, 260)])
        pen.ellipse(x, base - 340 * s, 40 * s, 46 * s, fill=c, outline=None, w=0)
        P([(-42, 372), (-42, 400), (-24, 386), (0, 410), (24, 386), (42, 400), (42, 372)])
        pen.line([(x + 50 * s, base - 120 * s), (x + 90 * s, base - 380 * s)], c, 9 * s)
        pen.ellipse(x + 92 * s, base - 390 * s, 16 * s, 16 * s, fill=c, outline=None, w=0)
    elif kind == "caballero":   # knight: helm, shield, sword raised
        P([(-40, 0), (-20, 0), (-10, 120), (10, 120), (20, 0), (40, 0), (44, 180), (34, 300), (-34, 300), (-44, 180)])
        P([(-32, 300), (32, 300), (36, 360), (24, 390), (-24, 390), (-36, 360)])
        P([(-110, 270), (-40, 280), (-40, 160), (-75, 110), (-110, 160)])
        pen.line([(x + 40 * s, base - 260 * s), (x + 120 * s, base - 470 * s)], c, 10 * s)
        pen.line([(x + 20 * s, base - 300 * s), (x + 70 * s, base - 280 * s)], c, 9 * s)
    else:                   # santo: halo, hands joined, robe
        P([(-55, 0), (55, 0), (36, 290), (-36, 290)])
        pen.ellipse(x, base - 334 * s, 36 * s, 42 * s, fill=c, outline=None, w=0)
        pen.ellipse(x, base - 344 * s, 70 * s, 70 * s, fill=None, outline=c, w=10 * s)
        P([(26, 220), (60, 250), (52, 270), (20, 240)])

def SC0004(t, D):   # "No es un rey, ni un caballero, ni un santo." — shadows on the wall that blow away
    img = plate("interior", interior_plate)
    img = cam(img, 1.7, 0.35, 0.28)
    img = darken(img, 0.45)
    fl = 0.85 + 0.15 * math.sin(t * 9) * math.sin(t * 5.3)
    img = glow(img, 960, 980, 1100, col=(255, 150, 80), a=0.30 * fl)
    pen = Pen()
    beats = [("rey", wt(3, "rey") - L0(3) - 0.25), ("caballero", wt(3, "caballero") - L0(3) - 0.25), ("santo", wt(3, "santo") - L0(3) - 0.25)]
    for i, (k, t0) in enumerate(beats):
        t1 = beats[i + 1][1] if i < 2 else D - 0.2
        a = ease_out(prog(t, t0, t0 + 0.25)) * (1 - ease_in(prog(t, t1 - 0.2, t1 + 0.15)))
        wob = math.sin(t * 7 + i) * 6
        shadow_figure(pen, k, 960 + wob + (i - 1) * 40, 1000, 1.65 + 0.04 * math.sin(t * 6), a)
        # dissolving: shadow smoke
        if prog(t, t1 - 0.2, t1 + 0.15) > 0:
            smoke(pen, 960, 640, t * 2, seed=i + 9, col=(30, 22, 20), alpha=int(80 * (1 - prog(t, t1, t1 + 0.6))), n=8, spread=120, size=60)
    img = comp(img, pen)
    return img

def SC0005(t, D):   # "Es una mujer que sopla las brasas del hogar…" — kneeling, blowing (close)
    img = plate("interior", interior_plate)
    img = cam(img, lerp(1.45, 1.55, ease_io(t / D)), 0.55, 0.72)
    t_fire = D - 1.6                      # the flame catches: she stops blowing, sits back, smiles, warms her hands
    relief = ease_io(prog(t, t_fire + 0.15, t_fire + 0.75))
    cyc = 1.35; ph = (t % cyc) / cyc; blowing = 0.25 < ph < 0.8 and t < t_fire
    breath_in = ph < 0.25
    heat = clamp(0.25 + 0.75 * ease_io(prog(t, 0.3, D - 0.8)))
    puff = 1.0 if blowing else 0.0
    pen = Pen(); key = dict(LIGHTS["ember"])
    hx = 1180; hy = 1000
    fl = 0.8 + 0.2 * math.sin(t * 11) * math.sin(t * 6.1)
    P = pose(lean=lerp(lerp(22, 30, puff) - (5 if breath_in and t < t_fire else 0), 8, relief), tilt=lerp(26, 8, relief), hip=(0.0, 0.62),
             legs=((-0.16, 0.0), (-0.22, 0.0)),
             eyes=("half" if blowing else blink(t, 0.4)) if relief < 0.5 else ("happy" if t < t_fire + 1.0 else blink(t, 0.4)),
             brow="focused" if relief < 0.5 else "raised", mouth="o" if blowing else ("smile" if relief > 0.4 else "line"), cheek=blowing,
             handN=(lerp(1010, 1050, relief), lerp(940, 860, relief)), handF=(lerp(980, 1020, relief), lerp(960, 880, relief)))
    o = civ(pen, "elvira", P, 700, 1060, 1100, 1, key=key, shadow=False)
    embers(pen, hx, hy, 150, t, heat=heat * fl)
    flame(pen, hx, hy - 6, 170, t, k=ease_out(prog(t, D - 1.6, D - 0.4)) * fl, seed=1)
    sparks(pen, hx, hy - 20, t, n=int(6 + 20 * heat), seed=2, spread=70, rise=260)
    if blowing:   # breath stream
        m = o["mouth"]
        for k in range(5):
            u = ((t * 2.2 + k / 5) % 1.0)
            pen.ellipse(lerp(m[0] + 20, hx - 40, u), lerp(m[1], hy - 30, u), 8 + u * 14, 5 + u * 8, fill=(255, 230, 200, int(60 * (1 - u))), outline=None, w=0)
    img = darken(img, lerp(0.55, 0.38, relief))
    img = comp(img, pen)
    img = glow(img, hx, hy - 40, 700 + 300 * relief, col=(255, 140, 60), a=(0.25 + 0.4 * heat + 0.15 * relief) * fl)
    return img

def SC0006(t, D):   # "…habrá que ir a pedírselo a la vecina." — walk to the neighbour
    img = sky_img("night", t + 9)
    img = img.convert("RGBA"); img.alpha_composite(plate("neighbor_night_A", neighbor_plate)); img = img.convert("RGB")
    pen = Pen(); key = "night"
    door_open = ease_out(prog(t, 1.0, 1.8))
    h = 320; per = 1.0; sp = walk_speed(h, per)
    x0 = 300; x = x0 + sp * t
    arrive = 1260 + 640 * 0.28 - 140
    stop_t = (arrive - x0) / sp
    if t < stop_t:
        P = walk_pose(t, h, per, carry=True, eyes=blink(t), brow="sad", mouth="line")
        P.update(handN=None, armN=(46, 78))
    else:
        x = arrive; P = pose(eyes=blink(t), armN=(52, 70), armF=(4, 14), mouth="smile", lean=6)
    # Urraca opens her door with a few embers in a little pot
    dx_ = 1260 + 640 * 0.28; dw_ = 128; dh_ = 390 * 0.74
    pen.poly([(dx_ - dw_ / 2, 870), (dx_ + dw_ / 2, 870), (dx_ + dw_ / 2, 870 - dh_), (dx_ - dw_ / 2, 870 - dh_)], fill=mix((40, 28, 24), (255, 170, 90), 0.55 * door_open), outline=OUT, w=3)
    oU = civ(pen, "urraca", pose(eyes=blink(t, 2.0), mouth="smile" if t > stop_t else "line", armN=(70, 40), armF=(30, 30), lean=4), dx_ + 10, 872, 290, -1, key="ember", shadow=True)
    o = civ(pen, "elvira", P, x, 880, h, 1, key=key)
    clay_pot(pen, o["handN"][0] + 8, o["handN"][1] + 20, 0.9)
    clay_pot(pen, oU["handN"][0] - 6, oU["handN"][1] + 18, 0.8, embers_=1.0, t=t)
    img = comp(img, pen)
    img = glow(img, 1260 + 640 * 0.28, 760, 300, col=(255, 160, 80), a=0.5 * door_open)
    return cam(img, 1.12, 0.55, 0.64)

# ---- codex (illuminated manuscript): battles, kings, crowns
def miniature(pen, kind, x, y, w_, h_, u):
    if u <= 0: return
    a = int(255 * clamp(u * 1.5))
    pen.poly([(x, y), (x + w_, y), (x + w_, y + h_), (x, y + h_)], fill=(40, 60, 120, a), outline=(160, 120, 40, a), w=5)
    pen.poly([(x + 10, y + 10), (x + w_ - 10, y + 10), (x + w_ - 10, y + h_ - 10), (x + 10, y + h_ - 10)], fill=(176, 60, 50, a), outline=(220, 190, 90, a), w=3)
    cx, base = x + w_ / 2, y + h_ - 24
    gold = (220, 186, 80, a); ink = (40, 26, 20, a); skin = (236, 210, 180, a)
    if kind == "batalla":   # two riders with lances charging
        for s_, xx, col in ((1, cx - 90, (230, 220, 200, a)), (-1, cx + 90, (90, 110, 160, a))):
            pen.poly([(xx - 60, base - 60), (xx + 60, base - 60), (xx + 70, base - 100), (xx - 50, base - 110)], fill=col, outline=ink, w=3)
            for lx in (-40, -10, 30, 55):
                pen.line([(xx + lx * s_, base - 60), (xx + lx * s_ + 6, base)], ink, 5)
            pen.poly([(xx + 40 * s_, base - 100), (xx + 80 * s_, base - 150), (xx + 96 * s_, base - 130), (xx + 60 * s_, base - 90)], fill=col, outline=ink, w=3)
            pen.poly([(xx - 18, base - 110), (xx + 18, base - 110), (xx + 14, base - 170), (xx - 14, base - 170)], fill=(180, 180, 190, a), outline=ink, w=3)
            pen.ellipse(xx, base - 186, 16, 18, fill=(170, 170, 180, a), outline=ink, w=3)
            pen.line([(xx, base - 150), (xx + 150 * s_, base - 190)], (130, 100, 60, a), 6)
    elif kind == "rey":
        pen.poly([(cx - 70, base), (cx + 70, base), (cx + 60, base - 150), (cx - 60, base - 150)], fill=(150, 110, 70, a), outline=ink, w=3)
        pen.poly([(cx - 40, base), (cx + 40, base), (cx + 30, base - 140), (cx - 30, base - 140)], fill=(60, 80, 150, a), outline=ink, w=3)
        pen.ellipse(cx, base - 170, 24, 28, fill=skin, outline=ink, w=3)
        pen.poly([(cx - 26, base - 196), (cx - 26, base - 226), (cx - 10, base - 210), (cx, base - 232), (cx + 10, base - 210), (cx + 26, base - 226), (cx + 26, base - 196)], fill=gold, outline=ink, w=3)
        pen.line([(cx + 40, base - 60), (cx + 60, base - 190)], gold, 6)
    else:   # corona
        pen.poly([(cx - 90, base - 30), (cx + 90, base - 30), (cx + 90, base - 90), (cx + 60, base - 60), (cx + 30, base - 130), (cx, base - 70), (cx - 30, base - 130), (cx - 60, base - 60), (cx - 90, base - 90)], fill=gold, outline=ink, w=4)
        for k in (-60, 0, 60):
            pen.ellipse(cx + k, base - 44, 10, 10, fill=(180, 40, 50, a), outline=ink, w=2)

def SC0007(t, D):   # "En los libros de historia leemos sobre batallas, reyes y coronas."
    img = vgrad(W, H, (60, 44, 34), (90, 66, 48), 1.0)
    pen = Pen()
    # open codex on a table, candle at the right
    pen.poly([(140, 1080), (1780, 1080), (1700, 760), (220, 760)], fill=(110, 76, 50), outline=OUT, w=4)
    pen.poly([(300, 940), (960, 980), (960, 200), (330, 170)], fill=(238, 224, 190), outline=OUT, w=4)
    pen.poly([(960, 980), (1620, 940), (1590, 170), (960, 200)], fill=(240, 228, 196), outline=OUT, w=4)
    pen.line([(960, 200), (960, 980)], (150, 120, 90), 4)
    for k in range(10):     # text lines (illegible strokes, no fake words)
        y = 640 + k * 30
        pen.line([(380, y), (900, y + 3)], (120, 90, 70), 3)
        if k < 9: pen.line([(1020, y), (1540, y - 3)], (120, 90, 70), 3)
    pen.poly([(380, 260), (440, 260), (440, 320), (380, 320)], fill=(176, 60, 50), outline=(220, 186, 80), w=3)
    beats = [wt(6, "batallas") - L0(6), wt(6, "reyes") - L0(6), wt(6, "coronas") - L0(6)]
    miniature(pen, "batalla", 380, 280, 520, 330, prog(t, beats[0] - 0.3, beats[0] + 0.1))
    miniature(pen, "rey", 1030, 250, 250, 340, prog(t, beats[1] - 0.3, beats[1] + 0.1))
    miniature(pen, "corona", 1300, 250, 240, 340, prog(t, beats[2] - 0.3, beats[2] + 0.1))
    # candle
    pen.poly([(1760, 860), (1800, 860), (1800, 640), (1760, 640)], fill=(236, 226, 196), outline=OUT, w=3)
    flame(pen, 1780, 640, 70, t, k=1.0, seed=4)
    img = comp(img, pen)
    img = glow(img, 1780, 600, 600, col=(255, 170, 90), a=0.30)
    return cam(img, lerp(1.04, 1.14, ease_io(t / D)), 0.52, 0.5)

def SC0008(t, D):   # "¿qué hacía realmente la gente corriente…?" — ordinary people in the street
    img = vgrad(W, H, PAL["day"]["sky0"], PAL["dawn"]["sky1"], 1.2)
    pen0 = Pen(); cloud(pen0, 300 + t * 8, 200, 70); cloud(pen0, 1400 + t * 6, 140, 60); img = comp(img, pen0)
    img = img.convert("RGBA"); img.alpha_composite(plate("street_day_A", lambda: street_plate("day"))); img = img.convert("RGB")
    pen = Pen(); key = "dawn"
    crowd = [  # who, x0, h, phase, extra   (same ground speed v; each gait period follows from height)
        ("viejo", -80, 330, 0.6, "cane"), ("aldeano1", 200, 360, 0.0, "sack"), ("aldeana1", 500, 340, 0.3, "greens"),
        ("aldeana2", 800, 345, 0.15, "distaff"), ("aldeano2", 1110, 370, 0.45, "hoe"), ("mingo", 1420, 240, 0.7, "jar")]
    v = 120.0
    for i, (who, x0, h, ph, ex) in enumerate(crowd):
        stride = 0.22 if ex == "cane" else (0.36 if who == "mingo" else 0.30)
        per = stride * h / (0.6 * v); sp = v
        x = x0 + sp * t
        P = walk_pose(t, h, per, phase=ph, stride=stride, eyes=blink(t, i), mouth="smile" if i % 2 else "line")
        g = 960 + (i % 2) * 16
        if ex in ("sack", "greens", "jar"): P.update(armN=(50, 64) if ex != "sack" else (-150, 150))
        if ex == "distaff": P.update(armN=(40, 50), armF=(10, 120))
        if ex == "hoe": P.update(armN=(-150, 150))
        if ex == "cane": P.update(armN=(30, 10), lean=12)
        if ex == "distaff":   # distaff under the far arm, wool bundle above the shoulder (drawn behind her)
            sh_ = (x + 0.0 * h, g - 0.80 * h)
            pen.line([(x - 0.02 * h, g - 0.55 * h), (x + 0.02 * h, g - 0.98 * h)], (140, 100, 60), 5)
            pen.ellipse(x + 0.025 * h, g - 0.98 * h, 0.035 * h, 0.06 * h, fill=(236, 228, 210), outline=OUT, w=2)
        o = civ(pen, who, P, x, g, h, 1, key=key)
        hn = o["handN"]
        if ex == "greens": basket(pen, hn[0] + 10, hn[1] + 14, 0.75, "greens")
        if ex == "jar": jar(pen, hn[0] + 6, hn[1] + 26, 0.8)
        if ex == "sack": sack(pen, o["back"][0] - 10, o["back"][1] + 40, 0.8)
        if ex == "hoe": hoe(pen, (hn[0] - 60, hn[1] + 30), (hn[0] + 90, hn[1] - 110), 0.8)
        if ex == "cane": cane(pen, hn, (hn[0] + 30, g))
        if ex == "distaff":
            spindle(pen, hn, t, 0.8)
    img = comp(img, pen)
    return cam(img, 1.04, 0.5 + 0.03 * ease_io(t / D), 0.55)

def SC0009(t, D):   # "¿A qué hora se levantaba? ¿Qué comía?" — rooster at sunrise, whip to the bread
    tw = wt(9, "Qué") - L0(8) - 0.15
    if t < tw:
        img = vgrad(W, H, (110, 120, 160), (250, 190, 140), 1.3)
        pen = Pen()
        su = ease_out(prog(t, 0, tw))
        sun(pen, 1300, lerp(760, 640, su), 70, col=(255, 220, 150))
        ridge(pen, 720, 30, (140, 120, 130), seed=40)
        pen.poly([(-50, 760), (W + 50, 750), (W + 50, H + 50), (-50, H + 50)], fill=(170, 150, 110), outline=None)
        field_rows(pen, 780, 1080, -50, W + 50, (150, 130, 96), 12)
        fence(pen, 200, 1500, 900, 120, col=(120, 86, 58))
        crow = ease_out(prog(t, 0.3, 0.7)) * (1 - prog(t, tw - 0.4, tw))
        beak = rooster(pen, 760, 786, 2.4, t, crow=crow)
        if crow > 0.3:
            for k in range(3):
                u = ((t * 1.6 + k / 3) % 1.0)
                pen.ellipse(beak[0] + 40 + u * 220, beak[1] - 10, 20 + u * 90, 20 + u * 90, fill=None, outline=(255, 250, 230, int(160 * (1 - u))), w=4)
        img = comp(img, pen)
        img = glow(img, 1300, 680, 700, col=(255, 200, 140), a=0.25)
        if t > tw - 0.15:
            k = prog(t, tw - 0.15, tw)
            img = img.transform(img.size, Image.AFFINE, (1, 0, k * 600, 0, 1, 0)).filter(ImageFilter.BoxBlur(k * 18))
        return img
    tt = t - tw
    img = plate("interior", interior_plate); img = cam(img, 2.2, 0.62, 0.86)
    pen = Pen()
    pen.poly([(200, 1080), (1720, 1080), (1640, 640), (280, 640)], fill=(120, 86, 58), outline=OUT, w=4)
    for k in range(5): pen.line([(300 + k * 300, 640), (260 + k * 330, 1080)], (100, 70, 46), 3)
    items = [("bread", 620, 800), ("onion", 900, 760), ("olla", 1310, 840), ("cheese", 760, 960), ("wine", 1080, 960)]
    for i, (k, x, y) in enumerate(items):
        u = back_out(prog(tt, i * 0.12, i * 0.12 + 0.35))
        if u <= 0: continue
        yy = y - (1 - u) * 80
        if k == "bread": bread(pen, x, yy, 3.4 * u, col=(120, 80, 50))
        if k == "onion": onion(pen, x, yy, 3.0 * u)
        if k == "olla": olla(pen, x, yy, 2.8 * u, steam=1.0, t=tt)
        if k == "cheese":
            pen.poly([(x - 110 * u, yy), (x + 110 * u, yy), (x + 76 * u, yy - 86 * u), (x - 90 * u, yy - 70 * u)], fill=(236, 214, 150), outline=OUT, w=3)
        if k == "wine": jar(pen, x, yy, 3.0 * u, col=(150, 90, 70))
    img = comp(img, pen)
    img = glow(img, 1000, 700, 900, col=(255, 200, 140), a=0.25)
    if tt < 0.15:
        k = 1 - prog(tt, 0, 0.15)
        img = img.transform(img.size, Image.AFFINE, (1, 0, -k * 600, 0, 1, 0)).filter(ImageFilter.BoxBlur(k * 18))
    return img

def SC0010(t, D):   # "¿Qué temía cuando caía la noche?" — wolves' eyes, the boy is called inside
    img = sky_img("night", t + 20)
    pen = Pen(); pal = PAL["night"]
    ridge(pen, 700, 30, (30, 36, 56), seed=60)
    pen.poly([(-50, 840), (W + 50, 830), (W + 50, H + 50), (-50, H + 50)], fill=pal["ground"], outline=None)
    for k in range(14):   # dark forest at the right
        tree(pen, 900 + k * 80, 820 + (k % 3) * 10, 1.4 + (k % 2) * 0.3, col=(28, 34, 40), trunk=(24, 26, 30), seed=k, lw=2)
    house(pen, -200, 880, 640, 420, pal, roof="paja", door=0.78, win=None, side=0.0, seed=81, lw=3.4)
    img = comp(img, pen)
    door_x = -200 + 640 * 0.78
    img = glow(img, door_x, 700, 260, col=(255, 160, 80), a=0.4)
    pen = Pen()
    dw = 640 * 0.2; dh = 420 * 0.74
    pen.poly([(door_x - dw / 2, 880), (door_x + dw / 2, 880), (door_x + dw / 2, 880 - dh), (door_x - dw / 2, 880 - dh)], fill=(150, 92, 56), outline=OUT, w=3)
    for i, (x, y) in enumerate(((1020, 800), (1160, 770), (1260, 810))):
        wolf_eyes(pen, x, y, 1.4, t, seed=i * 0.7, on=ease_out(prog(t, 0.3 + i * 0.35, 0.6 + i * 0.35)))
    hM = 250; perM = 0.5; vM = walk_speed(hM, perM); t_turn = 1.45; xs = door_x + 140
    if t < t_turn:      # frozen, staring at the eyes in the forest
        civ(pen, "mingo", pose(eyes="wide", brow="sad", mouth="open", mouth_open=0.4, lean=-4, armN=(20, 30), armF=(-10, 20)), xs, 884, hM, 1, key="night")
    else:               # turns round and hurries home, facing where he walks
        x = max(door_x - 10, xs - vM * (t - t_turn))
        P = walk_pose(t - t_turn, hM, perM, eyes="wide", brow="sad", mouth="open", mouth_open=0.3) if x > door_x - 10 else pose(eyes="wide", brow="sad")
        civ(pen, "mingo", P, x, 884, hM, -1, key="night")
    # door swings shut at the end
    sh = ease_in(prog(t, 2.3, D - 0.1))
    if sh > 0:
        pen.poly([(door_x - dw / 2, 880), (door_x - dw / 2 + dw * sh, 880), (door_x - dw / 2 + dw * sh, 880 - dh), (door_x - dw / 2, 880 - dh)], fill=(90, 62, 42), outline=OUT, w=3)
    img = comp(img, pen)
    return cam(img, lerp(1.4, 1.5, ease_io(t / D)), 0.32, 0.72)

def SC0011(t, D):   # "Hoy vamos a pasar un día entero…" — the sun crosses the sky over the village
    u = ease_io(t / D)
    # sky: dawn -> day -> dusk
    if u < 0.5: c0 = mix(PAL["dawn"]["sky0"], PAL["day"]["sky0"], u * 2); c1 = mix(PAL["dawn"]["sky1"], PAL["day"]["sky1"], u * 2)
    else: c0 = mix(PAL["day"]["sky0"], PAL["dusk"]["sky0"], (u - 0.5) * 2); c1 = mix(PAL["day"]["sky1"], PAL["dusk"]["sky1"], (u - 0.5) * 2)
    img = vgrad(W, H, c0, c1, 1.2)
    pen = Pen()
    a = math.pi * (1 - u)
    sun(pen, 960 + math.cos(a) * 860, 470 - math.sin(a) * 380, 56, col=mix((255, 230, 170), (255, 170, 110), abs(u - 0.5) * 2))
    cloud(pen, (200 + t * 120) % 2200 - 100, 160, 60); cloud(pen, (1200 + t * 90) % 2200 - 100, 110, 50)
    img = comp(img, pen)
    pl = cam(plate("hill_day_A", lambda: hill_plate("day")), lerp(1.22, 1.3, u), 0.48, 0.66)
    img = img.convert("RGBA"); img.alpha_composite(pl); img = img.convert("RGB")
    tint = abs(u - 0.5) * 2
    img = Image.blend(img, Image.new("RGB", img.size, (230, 150, 100)), 0.12 * tint)
    # tiny villagers moving on the paths (time-lapse dots)
    pen = Pen()
    for k in range(12):
        r = random.Random(k)
        x = (r.uniform(0, W) + t * r.uniform(-260, 260)) % W; y = r.uniform(880, 1060)
        pen.ellipse(x, y, 4, 9, fill=(70, 50, 40), outline=None, w=0)
    img = comp(img, pen)
    return img

def SC0012(t, D):   # "…algunas de sus costumbres siguen vivas en tu propio pueblo." — 1200 -> today
    a = plate("church_1200", lambda: church_close_plate(False))
    b = plate("church_today", lambda: church_close_plate(True))
    u = ease_io(prog(t, 1.4, 3.0))
    x = int(u * (W + 200)) - 100
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle([0, 0, max(0, x), H], fill=255); m = m.filter(ImageFilter.GaussianBlur(40))
    img = Image.composite(b, a, m)
    pen = Pen()
    # same custom on both sides: villagers carry a saint's image in procession (fiesta) -> fades in at the end
    k = ease_out(prog(t, 3.0, 3.6))
    if k > 0:
        for i, (who, h_) in enumerate((("moderna", 290), ("moderno", 300))):
            civ(pen, who, walk_pose(t, h_, 1.1, phase=i * 0.4, eyes=blink(t, i), mouth="smile"), 1560 - i * 190 - (t - 3) * walk_speed(h_, 1.1), 888, h_, -1, key="day")
    img = comp(img, pen) if k > 0 else img
    if 0 < x < W:
        pen = Pen(); pen.line([(x, 0), (x, H)], (255, 246, 220, 120), 6); img = comp(img, pen)
    stamp_pen = Pen()
    stamp(stamp_pen, 360, 120, ["Año 1200"], 1 - u, size=46)
    stamp(stamp_pen, 1560, 120, ["Hoy"], u, size=46)
    img = comp(img, stamp_pen)
    return cam(img, lerp(1.06, 1.0, ease_io(t / D)), 0.5, 0.55)

def _map(t, z=1.0, fx=0.5, fy=0.5):
    img = plate("map_iberia", map_base)
    return img

def unroll(img, u):
    """parchment unrolling from the centre"""
    if u >= 1: return img
    w = int(W * clamp(u))
    bg = vgrad(W, H, (70, 50, 38), (96, 70, 50), 1.0)
    if w <= 2: return bg
    x0 = (W - w) // 2
    bg.paste(img.crop((x0, 0, x0 + w, H)), (x0, 0))
    pen = Pen()
    for x in (x0, x0 + w):
        pen.poly([(x - 26, -10), (x + 26, -10), (x + 26, H + 10), (x - 26, H + 10)], fill=(214, 196, 150), outline=OUT, w=4)
        pen.line([(x - 10, 0), (x - 10, H)], (190, 168, 120), 4)
    return comp(bg, pen)

def SC0013(t, D):   # "Primero, situémonos. En el año 1200…" — the map unrolls
    img = _map(t)
    u = ease_out(prog(t, 0.1, 1.4))
    img = unroll(img, u)
    pen = Pen()
    stamp(pen, 960, 980, ["Año 1200"], prog(t, 1.4, 2.0), size=48)
    img = comp(img, pen)
    return cam(img, lerp(1.0, 1.06, ease_io(t / D)), 0.5, 0.5)

SPAIN_BORDER = [[-8.9, 41.87], [-8.2, 42.1], [-7.2, 41.95], [-6.6, 41.95], [-6.2, 41.6], [-6.9, 41.0], [-6.8, 40.3], [-7.0, 39.7], [-7.5, 39.6],
                [-7.0, 38.9], [-7.3, 38.4], [-7.0, 38.0], [-7.5, 37.5], [-7.4, 37.2]]
PYRENEES = [[-1.8, 43.38], [-1.4, 43.05], [-0.7, 42.85], [0.7, 42.85], [1.4, 42.6], [2.2, 42.45], [3.17, 42.43]]

def dashed(pen, pts, u, col, w=5, dash=18, gap=12):
    P = [MP(*p) for p in pts]
    L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    tot = L[-1] * clamp(u); s = 0.0
    while s < tot:
        e = min(tot, s + dash)
        seg = [p for p, l in zip(P, L) if s <= l <= e]
        def at(v):
            for i in range(len(L) - 1):
                if L[i] <= v <= L[i + 1]:
                    k = (v - L[i]) / max(1e-6, L[i + 1] - L[i]); return (lerp(P[i][0], P[i + 1][0], k), lerp(P[i][1], P[i + 1][1], k))
            return P[-1]
        pen.line([at(s)] + seg + [at(e)], col, w)
        s += dash + gap

def SC0014(t, D):   # "…no existe España tal como la conocemos." — today's border appears, then is struck out
    img = _map(t)
    img = cam(img, 1.25, 0.47, 0.46)
    pen = Pen(); a = 1 - ease_in(prog(t, D - 0.9, D - 0.2))
    col = (176, 50, 40, int(230 * a))
    dashed(pen, SPAIN_BORDER, ease_out(prog(t, 0.0, 1.2)), col, 6)
    dashed(pen, PYRENEES, ease_out(prog(t, 0.3, 1.4)), col, 6)
    lay = pen.result()
    lay = cam(lay.convert("RGBA"), 1.25, 0.47, 0.46) if False else lay
    out = img.convert("RGBA")
    # border drawn in map coords -> apply the same camera
    full = Image.new("RGBA", (W, H)); full.alpha_composite(lay)
    full = full.resize((W, H))
    zz = 1.25; w_, h_ = W / zz, H / zz; x0 = clamp(0.47 * W - w_ / 2, 0, W - w_); y0 = clamp(0.46 * H - h_ / 2, 0, H - h_)
    full = full.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w_, y0 + h_))
    out.alpha_composite(full)
    pen = Pen()
    k = prog(t, 1.4, 1.9)
    if k > 0:   # big ink cross over the modern outline
        cx, cy = 930, 560
        for s_ in (-1, 1):
            pen.line([(cx - 120, cy - 120 * s_), (lerp(cx - 120, cx + 120, ease_out(k)), lerp(cy - 120 * s_, cy + 120 * s_, ease_out(k)))], (150, 40, 34, int(220 * a)), 16)
    out.alpha_composite(pen.result())
    return out.convert("RGB")

def _kingdom_layers():
    return {k[0]: plate("reg_" + k[0].replace("ó", "o").replace("Á", "A") + "_A", (lambda n=k[0]: map_region(n))) for k in KINGDOMS + [ANDALUS]}

def label(pen, xy, s, size, u, col=(60, 40, 28)):
    if u <= 0: return
    sc = 0.85 + 0.15 * back_out(clamp(u * 1.4))
    pen.text(xy, s, F("BOOKOSB.TTF", size * sc), fill=col, alpha=255 * clamp(u * 2), stroke=3, stroke_fill=(240, 228, 196))

def SC0015(t, D):   # "La península está dividida en varios reinos cristianos"
    img = _map(t).convert("RGBA"); L = _kingdom_layers()
    for i, k in enumerate(KINGDOMS):
        u = ease_out(prog(t, 0.2 + i * 0.35, 0.7 + i * 0.35))
        if u > 0:
            lay = L[k[0]].copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * u))); img.alpha_composite(lay)
    img = img.convert("RGB")
    return cam(img, lerp(1.12, 1.18, ease_io(t / D)), 0.45, 0.38)

def SC0016(t, D):   # "—Castilla, León, Navarra, Aragón y Portugal—"
    img = _map(t).convert("RGBA"); L = _kingdom_layers()
    for k in KINGDOMS: img.alpha_composite(L[k[0]])
    pen = Pen()
    t0 = L0(15) + (SC_START["SC0016"] - L0(15))
    for i, k in enumerate(KINGDOMS):
        at = wt(15, k[0]) - SC_START["SC0016"] - 0.1
        hi = ease_out(prog(t, at - 0.1, at + 0.25)) * (1 - 0.6 * prog(t, at + 0.6, at + 1.0))
        x, y = MP(*k[3])
        label(pen, (x, y), k[0].upper(), 46 if k[0] != "Navarra" else 30, prog(t, at - 0.1, at + 0.3))
        if hi > 0:   # little castle/tower pin
            pen.poly([(x - 18, y + 52), (x + 18, y + 52), (x + 18, y + 22), (x + 10, y + 22), (x + 10, y + 14), (x + 2, y + 14), (x + 2, y + 22), (x - 2, y + 22), (x - 2, y + 14), (x - 10, y + 14), (x - 10, y + 22), (x - 18, y + 22)],
                     fill=(200, 170, 110, int(255 * hi)), outline=OUT + (int(255 * hi),), w=2.5)
    img.alpha_composite(pen.result())
    return cam(img.convert("RGB"), 1.18, 0.45, 0.38)

def giralda(pen, x, base, s, a=255):
    c = (214, 170, 120, a); ink = OUT + (a,)
    pen.poly([(x - 30 * s, base), (x + 30 * s, base), (x + 30 * s, base - 260 * s), (x - 30 * s, base - 260 * s)], fill=c, outline=ink, w=3)
    for k in range(4):
        y = base - (60 + k * 50) * s
        pen.poly([(x - 8 * s, y), (x + 8 * s, y), (x + 8 * s, y - 24 * s), (x, y - 32 * s), (x - 8 * s, y - 24 * s)], fill=(90, 60, 40, a), outline=ink, w=2)
    pen.poly([(x - 18 * s, base - 260 * s), (x + 18 * s, base - 260 * s), (x + 18 * s, base - 310 * s), (x - 18 * s, base - 310 * s)], fill=c, outline=ink, w=3)
    for k in range(3):
        pen.ellipse(x, base - (322 + k * 18) * s, (9 - k * 2) * s, (9 - k * 2) * s, fill=(220, 190, 90, a), outline=ink, w=2)

def SC0017(t, D):   # "…y, al sur, en Al-Ándalus, gobiernan los almohades."
    img = _map(t).convert("RGBA"); L = _kingdom_layers()
    for k in KINGDOMS:
        lay = L[k[0]].copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.55))); img.alpha_composite(lay)
    u = ease_out(prog(t, 0.0, 0.8))
    lay = L["Al-Ándalus"].copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * u))); img.alpha_composite(lay)
    pen = Pen()
    x, y = MP(-3.0, 38.05)
    label(pen, (x, y - 20), "AL-ÁNDALUS", 56, prog(t, 0.3, 0.8))
    label(pen, (x, y + 44), "almohades", 34, prog(t, wt(15, "almohades") - SC_START["SC0017"] - 0.2, wt(15, "almohades") - SC_START["SC0017"] + 0.2), col=(70, 90, 70))
    sx, sy = MP(-5.99, 37.39)   # Sevilla: the Almohad minaret (finished 1198)
    giralda(pen, sx, sy + 10, 0.42, int(255 * ease_out(prog(t, 0.9, 1.4))))
    img.alpha_composite(pen.result())
    return cam(img.convert("RGB"), lerp(1.12, 1.3, ease_io(t / D)), 0.42, 0.72)

def SC0018(t, D):   # "Antes de seguir, una cosa. En Hispania Cotidiana…" — Mingo at the village sign
    img = vgrad(W, H, PAL["day"]["sky0"], PAL["day"]["sky1"], 1.2)
    pen = Pen(); pal = PAL["day"]
    cloud(pen, 400 + t * 10, 200, 70); cloud(pen, 1500 + t * 8, 260, 50)
    ridge(pen, 640, 40, pal["far"], seed=90); ridge(pen, 720, 20, pal["mid"], seed=91)
    pen.poly([(-50, 820), (W + 50, 800), (W + 50, H + 50), (-50, H + 50)], fill=pal["ground"], outline=None)
    field_rows(pen, 830, 1080, -50, W + 50, shade(pal["ground"], 0.9), 10)
    church(pen, 1260, 800, 0.4, pal, lw=2)
    for x in (1120, 1500, 1640):
        house(pen, x, 810 + (x % 5) * 4, 110, 70, pal, roof="teja", door=0.4, seed=x, lw=2)
    # wooden sign at the entrance of the village
    sx, sy = 820, 560
    pen.poly([(sx - 12, 940), (sx + 12, 940), (sx + 12, sy), (sx - 12, sy)], fill=(120, 86, 56), outline=OUT, w=3)
    sw_ = math.sin(t * 2) * 1.2
    pen.poly([(sx - 300, sy - 60 + sw_), (sx + 300, sy - 60 - sw_), (sx + 330, sy + 40), (sx + 300, sy + 120 - sw_), (sx - 300, sy + 120 + sw_)], fill=(176, 132, 84), outline=OUT, w=4)
    for k in range(3): pen.line([(sx - 290, sy - 20 + k * 50), (sx + 300, sy - 20 + k * 50)], (150, 108, 66), 2)
    u = prog(t, wt(17, "Hispania") - SC_START["SC0018"] - 0.3, wt(17, "Hispania") - SC_START["SC0018"] + 0.4)
    if u > 0:
        pen.text((sx + 10, sy + 30), "Hispania Cotidiana", F("BOOKOSB.TTF", 58), fill=(60, 34, 24), alpha=255 * clamp(u * 1.5))
    # Mingo runs in and points at the sign
    h = 260; vR = walk_speed(h, 0.62, 0.4)
    x = min(360, -120 + vR * t); arrived = x >= 360
    P = walk_pose(t, h, 0.62, stride=0.4, eyes=blink(t), mouth="smile") if not arrived else pose(eyes=blink(t), mouth="open" if (t % 0.5) < 0.25 else "smile", armN=(140, -10), armF=(10, 10), brow="raised")
    civ(pen, "mingo", P, x, 960, h, 1, key="day")
    img = comp(img, pen)
    return cam(img, lerp(1.3, 1.36, ease_io(t / D)), 0.36, 0.62)

def SC0019(t, D):   # "…viajamos cada semana a un rincón distinto de nuestra historia."
    img = _map(t)
    img = Image.blend(img, Image.new("RGB", img.size, (226, 208, 166)), 0.15)
    pen = Pen()
    spots = [(-8.4, 43.37, "faro"), (-4.12, 40.95, "acueducto"), (-2.47, 41.77, "iglesia"), (-0.88, 41.65, "castillo"), (-3.7, 39.86, "molino"), (-5.98, 37.39, "barco")]
    route = [MP(lo, la) for lo, la, _ in spots]
    for i, (lo, la, kind) in enumerate(spots):
        t0 = 0.2 + i * 0.55
        u = back_out(prog(t, t0, t0 + 0.4))
        x, y = MP(lo, la)
        if i > 0 and prog(t, t0 - 0.45, t0) > 0:
            a, b = route[i - 1], route[i]; k = ease_io(prog(t, t0 - 0.45, t0))
            mx, my = (a[0] + b[0]) / 2, min(a[1], b[1]) - 120
            pts = [(lerp(lerp(a[0], mx, s), lerp(mx, b[0], s), s), lerp(lerp(a[1], my, s), lerp(my, b[1], s), s)) for s in np.linspace(0, k, 16)]
            pen.line(pts, (150, 50, 40, 200), 4)
        if u <= 0: continue
        r = 46 * u
        pen.ellipse(x, y - r, r, r, fill=(240, 228, 196), outline=OUT, w=3)
        pen.poly([(x - r * 0.5, y - r * 0.4), (x + r * 0.5, y - r * 0.4), (x, y + 4)], fill=(240, 228, 196), outline=None)
        s = u * 0.9; cy = y - r
        if kind == "acueducto":
            for k in range(3):
                pen.poly([(x - 30 * s + k * 20 * s, cy + 22 * s), (x - 24 * s + k * 20 * s, cy + 22 * s), (x - 24 * s + k * 20 * s, cy - 10 * s), (x - 30 * s + k * 20 * s, cy - 10 * s)], fill=(190, 160, 120), outline=OUT, w=2)
            pen.poly([(x - 34 * s, cy - 10 * s), (x + 34 * s, cy - 10 * s), (x + 34 * s, cy - 20 * s), (x - 34 * s, cy - 20 * s)], fill=(190, 160, 120), outline=OUT, w=2)
        elif kind == "iglesia":
            pen.poly([(x - 26 * s, cy + 22 * s), (x + 26 * s, cy + 22 * s), (x + 26 * s, cy - 4 * s), (x - 26 * s, cy - 4 * s)], fill=(200, 180, 140), outline=OUT, w=2)
            pen.poly([(x - 30 * s, cy - 4 * s), (x + 30 * s, cy - 4 * s), (x, cy - 24 * s)], fill=(170, 96, 64), outline=OUT, w=2)
        elif kind == "barco":
            pen.poly([(x - 30 * s, cy + 8 * s), (x + 30 * s, cy + 8 * s), (x + 20 * s, cy + 22 * s), (x - 20 * s, cy + 22 * s)], fill=(130, 90, 60), outline=OUT, w=2)
            pen.poly([(x, cy + 8 * s), (x, cy - 28 * s), (x + 24 * s, cy + 4 * s)], fill=(240, 232, 210), outline=OUT, w=2)
        elif kind == "castillo":
            pen.poly([(x - 26 * s, cy + 22 * s), (x + 26 * s, cy + 22 * s), (x + 26 * s, cy - 14 * s), (x + 16 * s, cy - 14 * s), (x + 16 * s, cy - 6 * s), (x - 16 * s, cy - 6 * s), (x - 16 * s, cy - 14 * s), (x - 26 * s, cy - 14 * s)], fill=(200, 176, 130), outline=OUT, w=2)
        elif kind == "molino":
            pen.poly([(x - 14 * s, cy + 22 * s), (x + 14 * s, cy + 22 * s), (x + 10 * s, cy - 10 * s), (x - 10 * s, cy - 10 * s)], fill=(230, 220, 200), outline=OUT, w=2)
            for k in range(4):
                a_ = t * 2 + k * math.pi / 2
                pen.line([(x, cy - 10 * s), (x + math.cos(a_) * 30 * s, cy - 10 * s + math.sin(a_) * 30 * s)], (110, 80, 50), 4 * s)
        else:
            pen.poly([(x - 10 * s, cy + 22 * s), (x + 10 * s, cy + 22 * s), (x + 6 * s, cy - 20 * s), (x - 6 * s, cy - 20 * s)], fill=(230, 220, 200), outline=OUT, w=2)
            pen.ellipse(x, cy - 24 * s, 8 * s, 6 * s, fill=(255, 220, 120), outline=OUT, w=2)
    img = comp(img, pen)
    return cam(img, lerp(1.08, 1.02, ease_io(t / D)), 0.45, 0.5)

def SC0020(t, D):   # "Si te gusta descubrir cómo vivían nuestros antepasados," — the family in front of their house
    img = vgrad(W, H, PAL["day"]["sky0"], PAL["day"]["sky1"], 1.2)
    pen = Pen(); pal = PAL["day"]
    cloud(pen, 300 + t * 10, 160, 70); cloud(pen, 1500 + t * 7, 220, 56)
    ridge(pen, 600, 36, pal["far"], seed=93)
    house(pen, 380, 900, 1100, 520, pal, roof="teja", door=0.5, win=0.15, side=0.0, seed=95, lw=4)
    pen.poly([(-50, 900), (W + 50, 900), (W + 50, H + 50), (-50, H + 50)], fill=pal["ground"], outline=None)
    tree(pen, 200, 920, 2.0, seed=6); fence(pen, 1500, 1900, 930, 90)
    basket(pen, 1420, 960, 1.4, "greens")
    img = comp(img, pen)
    pen = Pen(); key = "day"; g = 990
    fam = [("urraca", 560, 330, -0.0), ("pedro", 760, 380, 0.4), ("mingo", 880, 260, 0.9), ("elvira", 1080, 360, 1.3), ("sancha", 1200, 220, 1.8)]
    for i, (who, x, h, sd) in enumerate(fam):
        P = pose(eyes=blink(t, sd), mouth="smile", bob=breathe(t, h, sd), tilt=math.sin(t * 0.8 + sd) * 2, gaze=0.2)
        if who == "urraca": P.update(armN=(30, 10), lean=6)
        if who == "pedro": P.update(handN=(902, g - 0.80 * 260 + 6))
        if who == "elvira": P.update(handN=(1170, g - 0.42 * 220))
        if who == "sancha":
            w_ = ease_out(prog(t, 0.6, 1.0))
            P.update(armN=(lerp(10, 160, w_), 20 + 25 * math.sin(t * 9) * w_), armF=(-8, 12), mouth="open" if w_ > 0.5 else "smile", mouth_open=0.4)
        if who == "mingo": P.update(armN=(14, 14))
        o = civ(pen, who, P, x, g, h, 1, key=key)
        if who == "urraca": cane(pen, o["handN"], (o["handN"][0] + 30, g))
    img = comp(img, pen)
    return cam(img, lerp(1.55, 1.65, ease_io(t / D)), 0.46, 0.78)


# =================================================================== timeline
IDS = ["SC%04d" % i for i in range(1, 21)]
CUTS = [0.0, L0(2), wt(2, "y alguien") - 0.12, L0(3), L0(4), L0(5), L0(6), L0(7), L0(8), L0(10), L0(11), L0(12), L0(13),
        wt(14, "no existe") - 0.15, L0(15), wt(15, "Castilla") - 0.35, wt(15, "y, al sur") - 0.1, L0(16), wt(17, "viajamos") - 0.15, L0(18),
        wt(18, "suscríbete") - 0.15]
SC_START = dict(zip(IDS, CUTS))
LOOK = {  # shot -> (grade, atmosphere)
    "SC0001": ("night", "fog"), "SC0002": ("night", None), "SC0003": ("candle", "dust"), "SC0004": ("candle", None), "SC0005": ("candle", "embers"),
    "SC0006": ("night", "fog"), "SC0007": ("candle", "dust"), "SC0008": ("day", "dust"), "SC0009": ("warm", None), "SC0010": ("night", "fog"),
    "SC0011": ("day", None), "SC0012": ("day", None), "SC0013": ("paper", None), "SC0014": ("paper", None), "SC0015": ("paper", None),
    "SC0016": ("paper", None), "SC0017": ("paper", None), "SC0018": ("day", None), "SC0019": ("paper", None), "SC0020": ("day", "dust")}

def _wrap(sid, fn):
    def f(t, D):
        mood, atm = LOOK[sid]
        img = fn(t, D)
        if atm:
            pen = Pen()
            if atm == "fog": PL.motes(pen, t, 20, (0, 300, W, 1080), (200, 210, 255), seed=3, alpha=80)
            if atm == "embers": PL.motes(pen, t, 30, (500, 300, W, 1080), (255, 200, 130), seed=5, rise=55)
            if atm == "dust": PL.motes(pen, t, 22, (0, 0, W, 1080), (255, 236, 200), seed=7, rise=10, alpha=90)
            img = comp(img, pen)
        img = PL.grade(img, mood)
        if sid == "SC0001": img = fade_in(img, t, 0.5)
        return img
    return f

def fade_in(img, t, d):
    k = 1 - prog(t, 0, d)
    return Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), k) if k > 0 else img

FUN = {s: _wrap(s, globals()[s]) for s in IDS}
SC = []
for i, sid in enumerate(IDS):
    f0, f1 = round(CUTS[i] * FPS), round(CUTS[i + 1] * FPS)
    SC.append(dict(id=sid, f0=f0, f1=f1, start=f0 / FPS, D=(f1 - f0) / FPS))
TOTAL = SC[-1]["f1"] / FPS


# =================================================================== audio (voice + original music + light SFX)
SR = 48000
def read_audio(path, t0=0.0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(t0)] + (["-t", str(dur)] if dur else []) + ["-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()

def note_hz(n):
    names = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    base = names[n[0]] + (1 if "#" in n else 0) - (1 if "b" in n[1:] else 0); octv = 4 + n.count("'") - n.count(",")
    return 440.0 * 2 ** ((base + 12 * octv - 57) / 12)

def ks_pluck(f, dur, amp=0.3, bright=0.5, seed=0):
    n = int(dur * SR); N = max(2, int(SR / f)); rng = np.random.default_rng(seed)
    buf = rng.uniform(-1, 1, N).astype(np.float64)
    for _ in range(2): buf = 0.5 * (buf + np.roll(buf, 1))
    out = np.zeros(n); i = 0; d = 0.996 - 0.004 * (1 - bright)
    while i < n:
        m = min(N, n - i); out[i:i + m] = buf[:m]; buf = d * 0.5 * (buf + np.roll(buf, -1)); i += m
    return (out * np.minimum(1, np.arange(n) / (0.002 * SR)) * amp).astype(np.float32)

# original modal tune (D dorian) for a plucked psaltery over a drone: medieval colour, not a copied melody
TUNE = ["D", "F", "G", "A", None, "G", "F", "E", "D", None, "C", "D", "E", "F", "G", None, "A", "C'", "A", "G", "F", "E", "D", None]
def music(total, beat=0.42):
    n = int(total * SR); out = np.zeros(n, np.float32); tt = np.arange(n) / SR
    for f, a in ((note_hz("D,"), 0.10), (note_hz("A,"), 0.06), (note_hz("D"), 0.04)):   # drone (hurdy-gurdy-like)
        out += (a * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt) + 0.15 * np.sin(6 * np.pi * f * tt)) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.13 * tt))).astype(np.float32)
    at = 1.0; i = 0
    while at < total:
        nm = TUNE[i % len(TUNE)]
        if nm:
            a = ks_pluck(note_hz(nm + "'") if "'" not in nm else note_hz(nm + "'"), 1.8, 0.22, 0.7, seed=i)
            k = int(at * SR); m = min(len(a), n - k); out[k:k + m] += a[:m]
        if i % 4 == 0:   # soft frame drum
            k = int(at * SR); m = min(int(0.3 * SR), n - k)
            if m > 0: out[k:k + m] += (0.18 * np.sin(2 * np.pi * 70 * np.arange(m) / SR) * np.exp(-np.arange(m) / (0.06 * SR))).astype(np.float32)
        at += beat * (2 if i % 8 == 7 else 1); i += 1
    for dl, g in ((0.031, 0.3), (0.067, 0.2), (0.113, 0.12)):
        k = int(dl * SR); out[k:] += out[:-k] * g
    return out / max(1e-6, np.abs(out).max())

def _movavg(x, k):
    c = np.cumsum(np.concatenate([[0.0], x.astype(np.float64)])); h = k // 2
    i0 = np.clip(np.arange(len(x)) - h, 0, len(x)); i1 = np.clip(np.arange(len(x)) + h, 0, len(x))
    return ((c[i1] - c[i0]) / np.maximum(1, i1 - i0)).astype(np.float32)

def synth(kind, dur):
    n = int(dur * SR); t = np.arange(n) / SR; rng = np.random.default_rng(n % 991 + len(kind)); x = rng.standard_normal(n).astype(np.float32)
    if kind == "fire":
        y = _movavg(x, 6) * 0.5
        for k in range(int(dur * 9)):
            i = int(rng.uniform(0, max(1, n - 800)))
            y[i:i + 800] += (rng.standard_normal(800) * np.exp(-np.arange(800) / 60)).astype(np.float32) * rng.uniform(0.3, 1)
        return y * 0.5
    if kind == "blow":
        env = np.zeros(n)
        for k in range(int(dur / 1.35) + 1):
            c = k * 1.35 + 0.6; env += np.exp(-((t - c) / 0.22) ** 2)
        return (_movavg(x, 3) * env * 0.8).astype(np.float32)
    if kind == "wind":
        return (_movavg(x, 50) * 3 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * t)) * 0.4 * np.minimum(1, t * 2) * np.minimum(1, (dur - t) * 2)).astype(np.float32)
    if kind == "steps":
        y = np.zeros(n, np.float32)
        for k in range(int(dur * 2)):
            i = int((k / 2 + rng.uniform(0, 0.03)) * SR)
            if i < n - 2400: y[i:i + 2400] += (rng.standard_normal(2400) * np.exp(-np.arange(2400) / 300)).astype(np.float32)
        return _movavg(y, 10)
    if kind == "rooster":
        f = 500 + 300 * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.5
        ph = 2 * np.pi * np.cumsum(f) / SR
        return ((np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * np.sin(np.pi * np.clip(t / dur, 0, 1)) * 0.6).astype(np.float32)
    if kind == "howl":
        f = 380 + 160 * np.sin(np.pi * np.clip(t / dur, 0, 1))
        ph = 2 * np.pi * np.cumsum(f) / SR
        return (np.sin(ph) * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2 * 0.5).astype(np.float32)
    if kind == "page":
        return ((x - _movavg(x, 8)) * np.exp(-((t - dur * 0.35) / (dur * 0.25)) ** 2) * 0.6).astype(np.float32)
    if kind == "unroll":
        return ((x - _movavg(x, 20)) * np.minimum(1, t * 3) * np.exp(-t * 0.8) * 0.5).astype(np.float32)
    return np.zeros(n, np.float32)

def bell(dur, f=392.0):
    n = int(dur * SR); t = np.arange(n) / SR
    parts = [(0.5, 1.0, 1.2), (1.0, 0.8, 0.9), (1.19, 0.5, 1.6), (1.5, 0.4, 1.4), (2.0, 0.35, 2.2), (2.74, 0.2, 3.0)]
    return (sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in parts) * np.minimum(1, t * 300)).astype(np.float32)

_SF = {}
def sfx_file(name):
    if name not in _SF: _SF[name] = read_audio(os.path.join(SFXDIR, name + ".wav"))
    return _SF[name]

def sfx_list():
    c = SC_START
    return [
        (0.0, "file:crickets", 0.2), (c["SC0001"] + 1.2, "file:creak", 0.2), (c["SC0002"], "file:crickets", 0.16),
        (c["SC0003"], "synth:fire:3.0", 0.12), (c["SC0004"], "synth:fire:4.0", 0.18), (wt(3, "rey") - 0.2, "file:whoosh", 0.18),
        (wt(3, "caballero") - 0.2, "file:whoosh", 0.18), (wt(3, "santo") - 0.2, "file:whoosh", 0.18),
        (c["SC0005"], "synth:blow:" + str(round(c["SC0006"] - c["SC0005"], 2)), 0.35), (c["SC0005"], "synth:fire:" + str(round(c["SC0006"] - c["SC0005"], 2)), 0.35),
        (c["SC0006"], "synth:steps:3.0", 0.3), (c["SC0006"] + 1.0, "file:creak", 0.3), (c["SC0006"], "file:crickets", 0.14),
        (c["SC0007"] + 0.2, "synth:page:0.6", 0.5), (wt(6, "batallas") - 0.3, "file:pop", 0.3), (wt(6, "reyes") - 0.3, "file:pop", 0.3), (wt(6, "coronas") - 0.3, "file:ting", 0.3),
        (c["SC0008"], "synth:steps:4.4", 0.25), (c["SC0009"] + 0.3, "synth:rooster:1.2", 0.4), (wt(9, "Qué") - 0.2, "file:whoosh_hi", 0.3),
        (c["SC0010"] + 0.4, "synth:howl:1.8", 0.22), (c["SC0010"] + 2.4, "file:thud", 0.35),
        (c["SC0011"], "file:whoosh", 0.15), (c["SC0012"] + 1.4, "file:whoosh", 0.2), (c["SC0013"] + 0.05, "synth:unroll:1.4", 0.5),
        (c["SC0014"] + 1.4, "file:scratch", 0.25), (c["SC0016"], "file:pop", 0.2), (wt(15, "León") - 0.1, "file:pop", 0.2), (wt(15, "Navarra") - 0.1, "file:pop", 0.2),
        (wt(15, "Aragón") - 0.1, "file:pop", 0.2), (wt(15, "Portugal") - 0.1, "file:pop", 0.2), (c["SC0017"] + 0.9, "file:ting", 0.25),
        (c["SC0018"], "synth:steps:1.0", 0.3), (wt(17, "Hispania") - 0.1, "file:ding", 0.3),
        (c["SC0019"] + 0.2, "file:pop", 0.25), (c["SC0019"] + 0.75, "file:pop", 0.25), (c["SC0019"] + 1.3, "file:pop", 0.25), (c["SC0019"] + 1.85, "file:pop", 0.25),
        (c["SC0020"], "synth:steps:3.0", 0.25),
    ]

def build_audio(out_wav, t_end):
    n = int(t_end * SR)
    vo = read_audio(VOICE, 0, t_end)[:n]; v = np.zeros(n, np.float32); v[:len(vo)] = vo
    fx = np.zeros(n, np.float32)
    for at, name, g in sfx_list():
        if at >= t_end: continue
        kind = name.split(":")
        a = sfx_file(kind[1]) if kind[0] == "file" else synth(kind[1], float(kind[2]))
        a = a / max(1e-6, np.abs(a).max()) * g
        i = int(max(0, at) * SR); m = min(len(a), n - i)
        if m > 0: fx[i:i + m] += a[:m]
    mu = music(t_end)[:n]; tt = np.arange(n) / SR
    env = _movavg(np.abs(v), int(0.35 * SR)); duck = 1 - 0.5 * np.clip(env / (env.max() * 0.15), 0, 1)
    fade = np.clip(tt / 2.0, 0, 1) * np.clip((t_end - tt) / 1.0, 0, 1)
    mix_ = v + fx * 0.5 + mu * 0.13 * duck * fade
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix_, -1, 1) * 32767).astype(np.int16).tobytes())


# =================================================================== render
BUILD = os.path.join(HERE, "build_b01")
def seg_ok(path, nframes):
    if not os.path.exists(path): return False
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", path], capture_output=True, text=True)
    try: return int(r.stdout.strip()) == nframes
    except ValueError: return False

def render_scene(s):
    out = os.path.join(BUILD, f"{s['id']}.mp4")
    if "--only" in sys.argv and s["id"] not in sys.argv[sys.argv.index("--only") + 1].split(","): return out
    if seg_ok(out, s["f1"] - s["f0"]) and "--force" not in sys.argv: return out
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                          "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", out], stdin=subprocess.PIPE)
    for i in range(s["f1"] - s["f0"]):
        img = paper_grain_overlay(FUN[s["id"]](i / FPS, s["D"]), 5, 0.03)
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait(); return out

def warm_plates():
    for s in IDS:   # touch every plate once in the parent so workers only read PNGs
        try: FUN[s](0.0, 1.0)
        except Exception as e: print("plate warm-up", s, e)

def main():
    os.makedirs(BUILD, exist_ok=True); os.makedirs(os.path.join(HERE, "qc"), exist_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else "list"
    if mode == "list":
        for s in SC: print(s["id"], round(s["start"], 2), round(s["D"], 2))
        print("total", TOTAL); return
    if mode == "stills":
        only = sys.argv[2].split(",") if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else None
        for s in SC:
            if only and s["id"] not in only: continue
            ims = [FUN[s["id"]](u * s["D"], s["D"]).resize((640, 360), Image.LANCZOS) for u in (0.12, 0.5, 0.88)]
            sheet = Image.new("RGB", (1920, 360)); [sheet.paste(im, (i * 640, 0)) for i, im in enumerate(ims)]
            sheet.save(os.path.join(HERE, "qc", f"b01_{s['id']}.png"))
            print("still", s["id"])
        return
    warm_plates()
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 7
    with Pool(jobs) as pool:
        pool.map(render_scene, sorted(SC, key=lambda s: -(s["f1"] - s["f0"])))
    lst = os.path.join(BUILD, "segs.txt")
    with open(lst, "w") as f:
        for s in SC: f.write(f"file '{s['id']}.mp4'\n")
    wav = os.path.join(BUILD, "mix_raw.wav"); build_audio(wav, TOTAL)
    out = os.path.join(EP, "11_EXPORT", "EP007_batch01_SC0001-SC0020_v03.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", "acompressor=threshold=0.25:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.8:level=false",
                    "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-shortest", out], check=True)
    print("done", out, f"{TOTAL:.2f}s")

if __name__ == "__main__":
    main()
