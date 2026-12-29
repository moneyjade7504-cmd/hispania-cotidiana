# -*- coding: utf-8 -*-
"""EP006 part 2 assets: 1531 Tepeyac, bishop, tilma, valley map, railway, buses, banners, central-Mexico map,
modern Basílica, TV room, concheros, food stalls, photographer, 1921 bomb, crucifix, construction, LA 1931."""
import math, random
from guadalupe import *
from places2 import full_rect, vgrad, room, tv_set, clock, notes, street, car, na_map, map_overlay, MM, CITY, comment_cards, table
from people import ell, limb, stripe_fill
import polish as PL

ROSE = (200, 40, 56)

def sun_disc(pen, x, y, r, col=(255, 220, 150)):
    for f, a in ((3.0, 20), (2.0, 34), (1.4, 60)): pen.ellipse(x, y, r * f, r * f, fill=col + (a,), outline=None, w=0)
    pen.ellipse(x, y, r, r, fill=(255, 240, 200), outline=None, w=0)


# ---------------------------------------------------------------- 1531
def tepeyac(pen, t, dawn=1.0, frost=True, roses=0.0, seed=4):
    """the rocky Tepeyac hill at a December dawn: dry scrub, nopales, frost; roses bloom with `roses` 0..1"""
    vgrad(pen, 0, 620, mix((40, 50, 90), (236, 180, 140), dawn), mix((90, 90, 120), (250, 220, 170), dawn), 14)
    sun_disc(pen, 1500, 560, 60 * dawn + 1)
    pen.poly(smooth([(-50, 700), (300, 520), (700, 380), (960, 330), (1300, 400), (1700, 560), (1980, 640), (1980, 1080), (-50, 1080)], 8), fill=(170, 140, 100), outline=INK, w=4)
    pen.poly(smooth([(-50, 860), (400, 760), (900, 800), (1400, 740), (1980, 820), (1980, 1080), (-50, 1080)], 6), fill=(150, 124, 88), outline=INK, w=3)
    rnd = random.Random(seed)
    for i in range(26):  # rocks + dry grass
        x = rnd.uniform(0, W); y = rnd.uniform(560, 1060)
        if y < 330 + abs(x - 960) * 0.4: continue
        if rnd.random() < 0.5: pen.poly(ell(x, y, rnd.uniform(14, 30), rnd.uniform(8, 16)), fill=(128, 110, 90), outline=INK, w=2.5)
        else:
            for j in range(4): pen.line([(x + j * 4, y), (x + j * 6 - 6, y - rnd.uniform(18, 34))], (120, 100, 60), 2.5)
    for x, y, s in ((240, 760, 1.0), (1650, 800, 1.2), (560, 610, 0.7)): nopal(pen, x, y, s)
    if frost:
        for i in range(40):
            x = rnd.uniform(0, W); y = rnd.uniform(600, 1060); pen.ellipse(x, y, 3, 2, fill=(240, 246, 255, 160), outline=None, w=0)
    if roses > 0:
        for i in range(18):
            a = rnd.uniform(0, 1); x = 780 + i * 22 + rnd.uniform(-20, 20); y = 470 + rnd.uniform(-30, 60) + abs(x - 960) * 0.3
            u = clamp(roses * 1.6 - a * 0.6)
            if u <= 0: continue
            pen.line([(x, y + 40), (x, y)], (70, 110, 60), 3); pen.poly(ell(x + 10, y + 20, 10, 5, 30), fill=(70, 120, 70), outline=INK, w=1.5)
            pen.ellipse(x, y, 13 * u, 13 * u, fill=ROSE, outline=INK, w=2.5)
            pen.line(smooth([(x - 6 * u, y), (x, y - 5 * u), (x + 5 * u, y + 1), (x, y + 4 * u)], 3), (150, 30, 40), 2)

def nopal(pen, x, y, s=1.0):
    for (dx, dy, r, a) in ((0, 0, 40, 0), (-34, -50, 30, -25), (30, -56, 32, 20), (0, -96, 26, 0)):
        pen.poly(ell(x + dx * s, y + dy * s, r * 0.7 * s, r * s, a), fill=(96, 140, 80), outline=INK, w=3)
        for j in range(3): pen.ellipse(x + dx * s + (j - 1) * 8 * s, y + dy * s + (j % 2) * 10 * s, 2, 2, fill=INK, outline=None, w=0)

def apparition(pen, x, y, s, u, t):
    """a soft golden light on the hill with the silhouette of the Virgin (no face detail)"""
    if u <= 0: return
    a = int(255 * u)
    for i in range(24):
        ang = i / 24 * 2 * math.pi + t * 0.15; L = (260 + 40 * math.sin(t * 2 + i)) * s
        pen.line([(x, y), (x + math.cos(ang) * L, y + math.sin(ang) * L * 1.3)], (255, 230, 150, int(70 * u)), 10 * s)
    for f, al in ((2.4, 30), (1.6, 50), (1.1, 90)): pen.ellipse(x, y, 120 * s * f, 210 * s * f, fill=(255, 226, 140, int(al * u)), outline=None, w=0)
    sub = Pen(); mini_virgen(sub, x, y, 0.8 * s); lay = sub.result()
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * u)))
    pen.img.alpha_composite(lay.resize((lay.width * SS, lay.height * SS)))

def colonial_room(pen, t, night=False):
    C = (lambda c: mix(c, (40, 44, 80), 0.5)) if night else (lambda c: c)
    full_rect(pen, C((214, 196, 166)))
    for x in (200, 960, 1720):  # arches
        pen.poly(smooth([(x - 260, 900), (x - 260, 330), (x - 180, 200), (x, 160), (x + 180, 200), (x + 260, 330), (x + 260, 900)], 5), fill=C((196, 176, 146)), outline=INK, w=4)
    pen.poly([(0, 900), (W, 900), (W, H), (0, H)], fill=C((150, 96, 70)), outline=INK, w=4)
    for i in range(12): pen.line([(i * 170, 900), (i * 170 - 120, H)], C((130, 84, 60)), 3)
    pen.poly([(1360, 260), (1580, 260), (1580, 560), (1360, 560)], fill=C((150, 190, 220)), outline=INK, w=5)
    pen.line([(1470, 260), (1470, 560)], INK, 4); pen.line([(1360, 410), (1580, 410)], INK, 4)
    pen.line([(960, 230), (960, 360)], (90, 60, 40), 10); pen.line([(920, 270), (1000, 270)], (90, 60, 40), 10)

def tilma(pen, cx, cy, s, open_u, t, image_u=0.0, roses_out=0.0):
    """the cloak held open: roses fall out, the image appears"""
    w, h = 300 * s, 420 * s
    o = ease_io(open_u)
    pen.poly([(cx - w * (0.3 + 0.7 * o), cy - h), (cx + w * (0.3 + 0.7 * o), cy - h), (cx + w * (0.35 + 0.75 * o), cy + h), (cx - w * (0.35 + 0.75 * o), cy + h)], fill=AGAVE, outline=INK, w=5)
    for j in range(-6, 7): pen.line([(cx + j * w * 0.15 * (0.3 + 0.7 * o), cy - h + 6), (cx + j * w * 0.16 * (0.35 + 0.75 * o), cy + h - 6)], shade(AGAVE, 0.9), 2)
    if image_u > 0:
        sub = Pen(); virgen(sub, cx, cy, 0.95 * s, frame=False); lay = sub.result(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * image_u)))
        pen.img.alpha_composite(lay.resize((lay.width * SS, lay.height * SS)))
    if roses_out > 0:
        rnd = random.Random(2)
        for i in range(22):
            ph = clamp(roses_out * 1.4 - rnd.uniform(0, 0.4))
            x = cx + rnd.uniform(-w, w) * 0.8 + math.sin(i + t * 3) * 10; y = cy + h * 0.2 + ph * rnd.uniform(300, 520) * s
            if ph > 0: pen.ellipse(x, y, 16 * s, 16 * s, fill=rnd.choice([ROSE, (214, 70, 90), (236, 226, 214)]), outline=INK, w=2.5)


# ---------------------------------------------------------------- maps
LAKE = [(150, 380), (420, 230), (720, 260), (900, 420), (1060, 360), (1350, 300), (1640, 420), (1760, 700), (1600, 900), (1200, 960), (800, 940), (420, 860), (200, 680)]
def valle_map(pen, route=0.0, labels=1.0, t=0.0):
    """schematic Valley of Mexico: Lake Texcoco, Tenochtitlan island, the Tepeyac to the north, the causeway"""
    full_rect(pen, (226, 210, 172))
    pen.poly(smooth(LAKE + [LAKE[0]], 6), fill=(140, 176, 196), outline=INK, w=4)
    for i in range(10):
        y = 330 + i * 60; pen.line(smooth([(300 + i * 10, y), (600, y + 8), (900, y - 4), (1400 - i * 20, y + 6)], 4), (120, 160, 184), 2)
    isl = smooth([(780, 640), (900, 600), (1010, 640), (1030, 740), (940, 800), (820, 780), (770, 710), (780, 640)], 5)
    pen.poly(isl, fill=(214, 196, 150), outline=INK, w=4)
    for i in range(6): pen.poly([(830 + i * 30, 700), (846 + i * 30, 700), (846 + i * 30, 680), (838 + i * 30, 670), (830 + i * 30, 680)], fill=(196, 160, 120), outline=INK, w=1.5)
    pen.poly(smooth([(720, 200), (840, 120), (960, 100), (1060, 130), (1140, 210), (1000, 230), (860, 230)], 5), fill=(176, 150, 106), outline=INK, w=4)  # Tepeyac
    pen.poly([(950, 160), (980, 160), (980, 130), (965, 110), (950, 130)], fill=(196, 170, 140), outline=INK, w=2)
    if route > 0: draw_route(pen, [(900, 610), (905, 450), (920, 330), (950, 230)], route, (150, 46, 40), 7, (14, 8), True)
    if labels > 0:
        a = int(255 * labels)
        label(pen, (900, 830), "Tenochtitlan", 40, a, "palab.ttf", INK, 4); label(pen, (960, 80), "Tepeyac", 40, a, "palab.ttf", INK, 4)
        label(pen, (1400, 560), "Lago de Texcoco", 34, a, "palai.ttf", (40, 70, 100), 3)
    label(pen, (1700, 1050), "Esquema, no a escala", 24, 255, "georgiai.ttf", INK_SOFT, 3)

STATES = {"Puebla": (1370, 760), "Hidalgo": (1120, 280), "Estado de México": (640, 640), "Michoacán": (260, 620), "Querétaro": (720, 210)}
VILLA = (1000, 560)
def centro_map(pen, u, t=0.0):
    """central Mexico: pilgrim routes converging on the Villa"""
    full_rect(pen, (226, 210, 172))
    rnd = random.Random(3)
    for name, (x, y) in STATES.items():
        pts = [(x + math.cos(a) * rnd.uniform(140, 210), y + math.sin(a) * rnd.uniform(100, 150)) for a in [i / 9 * 2 * math.pi for i in range(9)]]
        pen.poly(smooth(pts + [pts[0]], 5), fill=rnd.choice([(214, 196, 150), (206, 186, 140), (222, 204, 160)]), outline=INK_SOFT, w=3)
    for i, (name, (x, y)) in enumerate(STATES.items()):
        uu = clamp(u * 5 - i * 0.8)
        if uu > 0:
            label(pen, (x, y - 40), name, 34, int(255 * min(1, uu * 2)), "palab.ttf", INK, 4)
            draw_route(pen, [(x, y), ((x + VILLA[0]) / 2 + 40, (y + VILLA[1]) / 2 - 30), VILLA], clamp(uu), (150, 46, 40), 6, (12, 8), True)
    pen.ellipse(VILLA[0], VILLA[1], 22, 22, fill=(214, 170, 60), outline=INK, w=4); label(pen, (VILLA[0] + 10, VILLA[1] + 50), "La Villa", 40, 255, "palab.ttf", (150, 46, 40), 4)


# ---------------------------------------------------------------- vehicles & banners
def tren(pen, x, y, s, t, smoke=True):
    pen.line([(x - 900 * s, y + 6 * s), (x + 900 * s, y + 6 * s)], (70, 60, 56), 6 * s)
    for i in range(-20, 21): pen.line([(x + i * 44 * s, y + 2 * s), (x + i * 44 * s + 20 * s, y + 14 * s)], (110, 80, 60), 5 * s)
    body = (40, 40, 46)
    pen.poly([(x - 220 * s, y - 20 * s), (x + 120 * s, y - 20 * s), (x + 120 * s, y - 150 * s), (x - 220 * s, y - 150 * s)], fill=body, outline=INK, w=4)
    pen.poly([(x + 120 * s, y - 20 * s), (x + 260 * s, y - 20 * s), (x + 260 * s, y - 230 * s), (x + 120 * s, y - 230 * s)], fill=(140, 40, 40), outline=INK, w=4)
    pen.poly([(x + 150 * s, y - 200 * s), (x + 230 * s, y - 200 * s), (x + 230 * s, y - 140 * s), (x + 150 * s, y - 140 * s)], fill=(250, 220, 150), outline=INK, w=3)
    pen.poly([(x - 170 * s, y - 150 * s), (x - 120 * s, y - 150 * s), (x - 110 * s, y - 250 * s), (x - 180 * s, y - 250 * s)], fill=body, outline=INK, w=4)
    pen.poly([(x - 260 * s, y - 20 * s), (x - 220 * s, y - 60 * s), (x - 220 * s, y - 20 * s)], fill=(150, 150, 150), outline=INK, w=3)
    for i, wx in enumerate((-150, -40, 70, 190)):
        pen.ellipse(x + wx * s, y - 12 * s, 34 * s, 34 * s, fill=(120, 40, 40), outline=INK, w=4)
        a = t * 8; pen.line([(x + wx * s, y - 12 * s), (x + wx * s + math.cos(a) * 30 * s, y - 12 * s + math.sin(a) * 30 * s)], INK, 4)
    if smoke:
        for i in range(6):
            ph = (t * 0.8 + i / 6) % 1
            pen.ellipse(x - 145 * s + ph * 260 * s, y - 270 * s - ph * 200 * s, (26 + ph * 60) * s, (22 + ph * 50) * s, fill=(220, 220, 220, int(200 * (1 - ph))), outline=None, w=0)

def camion(pen, x, y, s, col=(60, 110, 150), t=0.0):
    """1960s bus (rounded nose), side view"""
    bob = math.sin(t * 9) * 2 * s
    body = smooth([(x - 300 * s, y - 40 * s), (x - 300 * s, y - 230 * s + bob), (x + 220 * s, y - 230 * s + bob), (x + 290 * s, y - 180 * s + bob), (x + 300 * s, y - 40 * s)], 4)
    pen.poly(body, fill=col, outline=INK, w=4)
    pen.poly([(x - 300 * s, y - 120 * s), (x + 300 * s, y - 120 * s), (x + 300 * s, y - 100 * s), (x - 300 * s, y - 100 * s)], fill=(240, 236, 226), outline=None)
    for i in range(7):
        wx = x - 270 * s + i * 72 * s; pen.poly([(wx, y - 210 * s + bob), (wx + 56 * s, y - 210 * s + bob), (wx + 56 * s, y - 140 * s + bob), (wx, y - 140 * s + bob)], fill=(200, 220, 236), outline=INK, w=3)
        pen.ellipse(wx + 28 * s, y - 165 * s + bob, 10 * s, 11 * s, fill=(40, 34, 32), outline=None, w=0)
    for wx in (-190, 190):
        pen.ellipse(x + wx * s, y - 30 * s, 40 * s, 40 * s, fill=(40, 40, 44), outline=INK, w=4); pen.ellipse(x + wx * s, y - 30 * s, 16 * s, 16 * s, fill=(180, 180, 180), outline=INK, w=2)
    pen.poly([(x - 120 * s, y - 250 * s + bob), (x + 140 * s, y - 250 * s + bob), (x + 140 * s, y - 232 * s + bob), (x - 120 * s, y - 232 * s + bob)], fill=(120, 90, 60), outline=INK, w=2)  # roof rack
    for i in range(4): pen.poly(ell(x - 80 * s + i * 60 * s, y - 262 * s + bob, 24 * s, 14 * s), fill=random.Random(i).choice([(200, 60, 50), (70, 100, 140), (220, 180, 70), (100, 140, 90)]), outline=INK, w=2)

def bicicleta(pen, x, y, s, t, rider_col=(110, 60, 60)):
    for wx in (-70, 70):
        pen.ellipse(x + wx * s, y - 50 * s, 50 * s, 50 * s, fill=None, outline=INK, w=5 * s)
        a = t * 10
        for k in range(3): pen.line([(x + wx * s, y - 50 * s), (x + wx * s + math.cos(a + k * 2.1) * 48 * s, y - 50 * s + math.sin(a + k * 2.1) * 48 * s)], INK, 2 * s)
    pen.line([(x - 70 * s, y - 50 * s), (x - 10 * s, y - 120 * s), (x + 50 * s, y - 120 * s), (x + 70 * s, y - 50 * s)], (150, 40, 40), 6 * s)
    pen.line([(x - 10 * s, y - 120 * s), (x + 5 * s, y - 50 * s), (x - 70 * s, y - 50 * s)], (150, 40, 40), 6 * s)
    pen.line([(x + 50 * s, y - 120 * s), (x + 55 * s, y - 150 * s), (x + 75 * s, y - 150 * s)], INK, 5 * s)

def estandarte(pen, x, y, s, t, text=None, col=(150, 40, 60)):
    sw = math.sin(t * 2.2 + x) * 6 * s
    pen.line([(x, y), (x, y - 420 * s)], (110, 80, 50), 7 * s); pen.line([(x - 90 * s, y - 400 * s), (x + 90 * s, y - 400 * s)], (110, 80, 50), 6 * s)
    pts = [(x - 85 * s, y - 400 * s), (x + 85 * s, y - 400 * s), (x + 85 * s + sw, y - 150 * s), (x + sw, y - 110 * s), (x - 85 * s + sw, y - 150 * s)]
    pen.poly(pts, fill=col, outline=INK, w=3.5)
    pen.line([(x - 80 * s, y - 390 * s), (x + 80 * s, y - 390 * s)], (214, 170, 60), 4 * s)
    mini_virgen(pen, x + sw * 0.6, y - 270 * s, 0.3 * s)
    if text: label(pen, (x + sw * 0.6, y - 165 * s), text, max(8, int(20 * s)), 255, "georgiab.ttf", (240, 220, 160), 0)
    for i in range(7): pen.line([(x - 80 * s + i * 27 * s + sw, y - 150 * s), (x - 80 * s + i * 27 * s + sw, y - 130 * s)], (214, 170, 60), 3 * s)

def olla(pen, x, y, s): pen.poly(smooth([(x - 40 * s, y - 60 * s), (x + 40 * s, y - 60 * s), (x + 55 * s, y - 20 * s), (x + 30 * s, y), (x - 30 * s, y), (x - 55 * s, y - 20 * s)], 3), fill=CLAY, outline=INK, w=3)


# ---------------------------------------------------------------- the modern Basílica (1976), simplified
def basilica_nueva(pen, cx, by, s=1.0, mode="day", build=1.0):
    """round plan with a great sweeping tent-like roof; build 0..1 for construction"""
    tn = (40, 46, 84); C = (lambda c: mix(c, tn, 0.4)) if mode == "night" else (lambda c: c)
    roof = C((70, 140, 130))
    if build < 1:  # scaffolding + crane
        pen.line([(cx + 520 * s, by), (cx + 520 * s, by - 820 * s)], (200, 160, 40), 12 * s); pen.line([(cx + 200 * s, by - 800 * s), (cx + 760 * s, by - 800 * s)], (200, 160, 40), 10 * s)
        for i in range(14): pen.line([(cx + 512 * s, by - i * 58 * s), (cx + 528 * s, by - (i + 1) * 58 * s)], (170, 130, 30), 4 * s)
        pen.line([(cx + 300 * s, by - 800 * s), (cx + 300 * s, by - 600 * s + build * 100 * s)], INK, 3 * s)
    hgt = 520 * s * clamp(build * 1.2)
    pen.poly([(cx - 620 * s, by), (cx + 620 * s, by), (cx + 600 * s, by - 120 * s), (cx - 600 * s, by - 120 * s)], fill=C((200, 196, 186)), outline=INK, w=4)
    for i in range(14): pen.poly([(cx - 560 * s + i * 82 * s, by - 20 * s), (cx - 500 * s + i * 82 * s, by - 20 * s), (cx - 500 * s + i * 82 * s, by - 100 * s), (cx - 560 * s + i * 82 * s, by - 100 * s)], fill=C((150, 190, 210)), outline=INK, w=2)
    if build > 0.2:
        pen.poly(smooth([(cx - 660 * s, by - 110 * s), (cx - 420 * s, by - 160 * s - hgt * 0.25), (cx - 120 * s, by - 160 * s - hgt * 0.8), (cx, by - 160 * s - hgt),
                         (cx + 120 * s, by - 160 * s - hgt * 0.8), (cx + 420 * s, by - 160 * s - hgt * 0.25), (cx + 660 * s, by - 110 * s)], 6), fill=roof, outline=INK, w=5)
        for j in range(-5, 6): pen.line([(cx + j * 110 * s, by - 120 * s), (cx + j * 18 * s, by - 150 * s - hgt * 0.95)], shade(roof, 0.82), 3 * s)
    if build >= 1:
        pen.line([(cx, by - 160 * s - hgt), (cx, by - 300 * s - hgt)], C((200, 200, 200)), 10 * s); pen.line([(cx - 40 * s, by - 260 * s - hgt), (cx + 40 * s, by - 260 * s - hgt)], C((200, 200, 200)), 10 * s)
        pen.poly([(cx - 150 * s, by - 120 * s), (cx + 150 * s, by - 120 * s), (cx + 150 * s, by - 330 * s), (cx - 150 * s, by - 330 * s)], fill=C((236, 232, 222)), outline=INK, w=4)
        label(pen, (cx, by - 230 * s), "M", int(120 * s), 255, "palab.ttf", C((40, 70, 120)), 0)
        pen.line([(cx + 760 * s, by), (cx + 760 * s, by - 640 * s)], C((200, 196, 186)), 26 * s)   # bell tower (simplified)
        for j in range(5): pen.ellipse(cx + 760 * s, by - 600 * s + j * 60 * s, 16 * s, 16 * s, fill=C((214, 170, 60)), outline=INK, w=2)


def cracks(pen, x, y, s, u, seed=1):
    rnd = random.Random(seed)
    for i in range(int(5 * u) + 1):
        px, py = x + rnd.uniform(-200, 200) * s, y + rnd.uniform(-200, 0) * s; pts = [(px, py)]
        for j in range(5): px += rnd.uniform(-30, 30) * s; py += rnd.uniform(15, 45) * s; pts.append((px, py))
        pen.line(pts[: 2 + int(4 * u)], INK, 3 * s)


# ---------------------------------------------------------------- the 1960s TV room
def tv_room(pen, t, img_tv=None, night=True):
    room(pen, t, "night" if night else "day", window=True, bed=False, saint=True, floor_y=820)
    x, y, s = 1260, 760, 1.6
    table(pen, x - 230, x + 230, y + 4, 140)
    tv_set(pen, x, y, s, t)
    if img_tv is not None:
        sx0, sy0, sx1, sy1 = int(x - 128 * s), int(y - 216 * s), int(x + 64 * s), int(y - 44 * s)
        im = img_tv.resize((sx1 - sx0, sy1 - sy0)).convert("L").point(lambda v: int(40 + v * 0.75))
        from PIL import ImageFilter as IF
        im = im.filter(IF.GaussianBlur(1.6)).convert("RGBA")
        sp_ = Pen((sx1 - sx0 + 2, sy1 - sy0 + 2)); sp_.img.paste(im.resize((im.width * SS, im.height * SS)), (SS, SS))
        rnd = random.Random(int(t * 12))
        for i in range(40):  # snow / scanlines
            yy = rnd.uniform(0, sy1 - sy0); sp_.line([(0, yy), (sx1 - sx0, yy)], (255, 255, 255, 30), 1)
        pen.paste(sp_.img, ((sx0 + sx1) / 2, (sy0 + sy1) / 2))
    warm_glow(pen, x - 32 * s, y - 130 * s, 380, 60, (190, 210, 255))


# ---------------------------------------------------------------- fiesta: concheros, stalls, photographer
def huehuetl(pen, x, y, s, t, hit=0.0):
    pen.poly([(x - 60 * s, y), (x + 60 * s, y), (x + 50 * s, y - 220 * s), (x - 50 * s, y - 220 * s)], fill=(150, 96, 60), outline=INK, w=4)
    for i in range(4): pen.line([(x - 50 * s, y - 60 * s - i * 40 * s), (x + 50 * s, y - 60 * s - i * 40 * s)], (110, 70, 40), 3 * s)
    pen.poly(ell(x, y - 220 * s, 50 * s, 14 * s), fill=(230, 214, 180), outline=INK, w=3)
    if hit > 0:
        for k in range(3): pen.poly(ell(x, y - 220 * s, (60 + k * 30 + hit * 40) * s, (18 + k * 9) * s), fill=None, outline=INK + (int(160 * (1 - hit)),), w=2)

def concha(pen, x, y, s):
    pen.poly(smooth([(x - 60 * s, y), (x + 40 * s, y - 30 * s), (x + 80 * s, y), (x + 40 * s, y + 30 * s)], 4), fill=(240, 220, 200), outline=INK, w=3)
    for j in range(3): pen.line([(x + 10 * s + j * 18 * s, y - 20 * s), (x + 10 * s + j * 18 * s, y + 20 * s)], (220, 160, 150), 2 * s)

def dance_pose(t, i=0):
    ph = t * 5.5 + i * 1.3; a = math.sin(ph); jump = max(0, math.sin(ph * 2)) * 10
    return PL.alive(t, i, legL=(26 * a, 20 + 30 * max(0, a)), legR=(-26 * a, 20 + 30 * max(0, -a)), bob=-jump + 6,
                    armL=(60 + 40 * a, 40, "fist"), armR=(60 - 40 * a, 40, "fist"), tilt=a * 6, mouth="X", smile=0.6, lean=a * 4)

STALL = {"atole": ((150, 60, 60), "ATOLE"), "tamales": ((60, 110, 70), "TAMALES"), "bunuelos": ((200, 140, 40), "BUÑUELOS"), "gorditas": ((180, 60, 120), "GORDITAS DE LA VILLA")}
def puesto(pen, x, by, s, kind, t):
    col, name = STALL[kind]
    pen.poly([(x - 220 * s, by), (x + 220 * s, by), (x + 220 * s, by - 160 * s), (x - 220 * s, by - 160 * s)], fill=(160, 120, 80), outline=INK, w=4)
    pen.poly([(x - 210 * s, by - 160 * s), (x + 210 * s, by - 160 * s), (x + 210 * s, by - 172 * s), (x - 210 * s, by - 172 * s)], fill=(236, 230, 214), outline=INK, w=3)
    for sx in (-200, 200): pen.line([(x + sx * s, by - 160 * s), (x + sx * s, by - 420 * s)], (110, 80, 50), 7 * s)
    aw = [(x - 250 * s, by - 380 * s), (x + 250 * s, by - 380 * s), (x + 230 * s, by - 460 * s), (x - 230 * s, by - 460 * s)]
    pen.poly(aw, fill=col, outline=None); stripe_fill(pen, aw, [col, (240, 236, 226)], 40 * s, 90); pen.poly(aw, fill=None, outline=INK, w=4)
    for i in range(9): pen.poly(smooth([(x - 250 * s + i * 55 * s, by - 380 * s), (x - 222 * s + i * 55 * s, by - 350 * s), (x - 195 * s + i * 55 * s, by - 380 * s)], 3), fill=col if i % 2 else (240, 236, 226), outline=INK, w=2)
    pen.poly([(x - 190 * s, by - 110 * s), (x + 190 * s, by - 110 * s), (x + 190 * s, by - 50 * s), (x - 190 * s, by - 50 * s)], fill=(246, 240, 224), outline=INK, w=3)
    label(pen, (x, by - 80 * s), name, max(8, int((30 if len(name) < 12 else 19) * s)), 255, "georgiab.ttf", col, 0)
    ty = by - 172 * s
    if kind == "atole":
        for dx in (-90, 70):
            olla(pen, x + dx * s, ty, 1.5 * s); steam(pen, x + dx * s, ty - 90 * s, t, 3, 140 * s, 30 * s)
        for i in range(4): pen.poly([(x + (-150 + i * 30) * s, ty), (x + (-130 + i * 30) * s, ty), (x + (-128 + i * 30) * s, ty - 26 * s), (x + (-152 + i * 30) * s, ty - 26 * s)], fill=(236, 226, 206), outline=INK, w=2)
    elif kind == "tamales":
        pen.poly([(x - 70 * s, ty), (x + 70 * s, ty), (x + 70 * s, ty - 140 * s), (x - 70 * s, ty - 140 * s)], fill=(180, 180, 186), outline=INK, w=4)
        steam(pen, x, ty - 150 * s, t, 4, 160 * s, 40 * s)
        for i in range(5): pen.poly(ell(x + 120 * s + (i % 3) * 30 * s, ty - 14 * s - (i // 3) * 20 * s, 22 * s, 12 * s, 20), fill=(220, 200, 140), outline=INK, w=2)
    elif kind == "bunuelos":
        for i in range(4):
            bx = x + (-130 + i * 85) * s; pen.ellipse(bx, ty - 22 * s, 38 * s, 18 * s, fill=(222, 170, 80), outline=INK, w=2.5)
            pen.line(smooth([(bx - 20 * s, ty - 30 * s), (bx, ty - 20 * s), (bx + 20 * s, ty - 28 * s)], 3), (170, 90, 30), 3 * s)
        pen.poly([(x + 150 * s, ty), (x + 200 * s, ty), (x + 196 * s, ty - 60 * s), (x + 154 * s, ty - 60 * s)], fill=(200, 140, 50), outline=INK, w=2.5)
    else:
        rnd = random.Random(5)
        for i in range(14):
            gx = x + (-170 + (i % 7) * 56) * s; gy = ty - 16 * s - (i // 7) * 34 * s
            pen.poly(ell(gx, gy, 24 * s, 14 * s, rnd.uniform(-10, 10)), fill=rnd.choice([(230, 80, 120), (90, 170, 220), (250, 200, 60), (140, 200, 100), (240, 140, 60), (190, 120, 220)]), outline=INK, w=2)
            pen.line([(gx - 22 * s, gy), (gx - 32 * s, gy - 8 * s)], (250, 250, 250), 2 * s)

def gordita_bag(pen, x, y, s, t):
    rnd = random.Random(8)
    pen.poly([(x - 60 * s, y), (x + 60 * s, y), (x + 50 * s, y - 110 * s), (x - 50 * s, y - 110 * s)], fill=(240, 236, 226, 200), outline=INK, w=3)
    for i in range(6): pen.poly(ell(x + rnd.uniform(-35, 35) * s, y - rnd.uniform(20, 90) * s, 22 * s, 13 * s), fill=rnd.choice([(230, 80, 120), (90, 170, 220), (250, 200, 60), (140, 200, 100)]), outline=INK, w=2)

def telon(pen, x, y, w, h, t):
    """the photographer's painted backdrop: the Virgin over the Tepeyac with Juan Diego and roses"""
    pen.poly([(x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2, y), (x - w / 2, y)], fill=(170, 200, 214), outline=INK, w=5)
    pen.poly(smooth([(x - w / 2, y - h * 0.25), (x - w * 0.2, y - h * 0.45), (x + w * 0.1, y - h * 0.38), (x + w / 2, y - h * 0.3), (x + w / 2, y), (x - w / 2, y)], 6), fill=(150, 170, 110), outline=INK, w=3)
    for i in range(12): pen.ellipse(x - w * 0.45 + i * w * 0.08, y - h * 0.15 + math.sin(i) * 20, 14, 14, fill=ROSE, outline=INK, w=2)
    virgen(pen, x + w * 0.12, y - h * 0.62, h / 1100, frame=False)
    jx, jy = x - w * 0.28, y - h * 0.25   # painted Juan Diego, kneeling silhouette
    pen.poly(smooth([(jx - 50, jy), (jx + 50, jy), (jx + 40, jy - 120), (jx + 10, jy - 170), (jx - 30, jy - 140)], 4), fill=AGAVE, outline=INK, w=3)
    pen.ellipse(jx + 10, jy - 190, 26, 28, fill=(170, 120, 86), outline=INK, w=3)
    for k in range(3): pen.line([(x - w / 2, y - h + 4 + k * 3), (x + w / 2, y - h + 4 + k * 3)], (110, 80, 50), 3)

def caballito(pen, x, y, s, t=0.0):
    rock = math.sin(t * 2) * 4
    pen.poly(ell(x, y - 160 * s, 130 * s, 60 * s, rock), fill=(190, 130, 80), outline=INK, w=4)
    pen.poly([(x + 90 * s, y - 190 * s), (x + 160 * s, y - 300 * s), (x + 210 * s, y - 280 * s), (x + 150 * s, y - 170 * s)], fill=(190, 130, 80), outline=INK, w=4)
    pen.poly(ell(x + 195 * s, y - 290 * s, 46 * s, 26 * s, -20), fill=(190, 130, 80), outline=INK, w=4)
    pen.ellipse(x + 200 * s, y - 300 * s, 6 * s, 6 * s, fill=INK, outline=None, w=0)
    for i in range(5): pen.line([(x + 150 * s - i * 10 * s, y - 300 * s + i * 22 * s), (x + 120 * s - i * 10 * s, y - 290 * s + i * 22 * s)], (60, 40, 30), 7 * s)
    for lx in (-90, -40, 40, 90): pen.line([(x + lx * s, y - 120 * s), (x + lx * s * 1.1, y - 20 * s)], (170, 110, 70), 14 * s)
    pen.poly(smooth([(x - 220 * s, y - 10 * s), (x, y + 10 * s), (x + 220 * s, y - 10 * s)], 4) + [(x + 220 * s, y), (x - 220 * s, y)], fill=(150, 100, 60), outline=INK, w=4)
    pen.poly(ell(x - 20 * s, y - 210 * s, 60 * s, 20 * s), fill=(170, 40, 40), outline=INK, w=3)

def camara_cajon(pen, x, y, s, t, flash=0.0):
    for dx in (-60, 0, 60): pen.line([(x, y - 300 * s), (x + dx * s * 1.6, y)], (110, 80, 50), 7 * s)
    pen.poly([(x - 90 * s, y - 300 * s), (x + 90 * s, y - 300 * s), (x + 90 * s, y - 440 * s), (x - 90 * s, y - 440 * s)], fill=(120, 80, 50), outline=INK, w=4)
    pen.ellipse(x - 100 * s, y - 370 * s, 30 * s, 30 * s, fill=(40, 40, 44), outline=INK, w=3); pen.ellipse(x - 100 * s, y - 370 * s, 14 * s, 14 * s, fill=(120, 150, 180), outline=None, w=0)
    pen.poly([(x - 40 * s, y - 440 * s), (x + 120 * s, y - 450 * s), (x + 150 * s, y - 300 * s), (x + 60 * s, y - 280 * s)], fill=(30, 30, 34), outline=INK, w=3)
    if flash > 0:
        for i in range(10):
            a = i / 10 * 2 * math.pi; pen.line([(x - 100 * s, y - 370 * s), (x - 100 * s + math.cos(a) * 120 * s * flash, y - 370 * s + math.sin(a) * 120 * s * flash)], (255, 250, 200, int(220 * (1 - flash * 0.5))), 6 * s)


# ---------------------------------------------------------------- 1921
def altar_1921(pen, t, damage=0.0, smoke=0.0):
    full_rect(pen, (150, 120, 90)); vgrad(pen, 0, 800, (120, 96, 70), (170, 140, 104), 8)
    for x in (360, 1560): pen.poly([(x - 60, 800), (x + 60, 800), (x + 50, 120), (x - 50, 120)], fill=(196, 166, 110), outline=INK, w=4)
    pen.poly([(560, 120), (1360, 120), (1360, 760), (560, 760)], fill=(214, 176, 90), outline=INK, w=5)
    for j in range(8): pen.line([(580 + j * 100, 140), (580 + j * 100, 740)], (180, 140, 60), 3)
    virgen(pen, 960, 430, 0.6, glow_=0.2)
    pen.poly([(0, 800), (W, 800), (W, H), (0, H)], fill=(130, 100, 72), outline=INK, w=4)
    for j in range(3):
        pts = [(420 + j * 40, 800 - j * 46), (1500 - j * 40, 800 - j * 46), (1500 - j * 40, 760 - j * 46), (420 + j * 40, 760 - j * 46)]
        pen.poly(pts, fill=(180, 150, 110), outline=INK, w=3)
    if damage > 0:
        cracks(pen, 960, 800, 1.6, damage, 3)
        rnd = random.Random(1)
        for i in range(int(16 * damage)): pen.poly(ell(rnd.uniform(500, 1420), rnd.uniform(780, 1000), rnd.uniform(10, 26), rnd.uniform(6, 14), rnd.uniform(0, 90)), fill=(160, 130, 96), outline=INK, w=2)
    for x in (520, 1400):  # candlesticks
        if damage > 0.5:
            pen.line([(x, 760), (x + 60, 720), (x + 140, 740)], (190, 160, 80), 12)
        else:
            pen.line([(x, 760), (x, 600)], (190, 160, 80), 12); pen.ellipse(x, 760, 40, 12, fill=(190, 160, 80), outline=INK, w=3); candle(pen, x, 600, 1.4, t, int(x))
    if smoke > 0:
        rnd = random.Random(5)
        for i in range(16):
            r = rnd.uniform(80, 200) * (0.6 + smoke); pen.ellipse(960 + rnd.uniform(-400, 400) * smoke, 720 - rnd.uniform(0, 400) * smoke, r, r * 0.8, fill=(200, 196, 190, int(150 * (1 - smoke * 0.6))), outline=None, w=0)

def boom(pen, x, y, u, s=1.0):
    if u <= 0 or u >= 1: return
    r = (200 + 700 * ease_out(u)) * s; rnd = random.Random(7)
    pts = []
    for i in range(24):
        a = i / 24 * 2 * math.pi; rr = r * (1.0 if i % 2 == 0 else 0.6 + rnd.uniform(-0.05, 0.1)); pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr * 0.8))
    pen.poly(pts, fill=(255, 220, 90, int(255 * (1 - u))), outline=None)
    pen.poly([(x + (p[0] - x) * 0.6, y + (p[1] - y) * 0.6) for p in pts], fill=(255, 250, 220, int(255 * (1 - u))), outline=None)

def crucifijo(pen, x, y, s, twist=0.0, t=0.0, glint=True):
    """metal crucifix; twist 0..1 bends it like the 'Santo Cristo del Atentado'"""
    col = (176, 160, 130); tw = twist
    v = [(x, y), (x + 30 * s * tw, y - 120 * s), (x - 20 * s * tw, y - 240 * s), (x + 60 * s * tw, y - 360 * s)]
    pen.line(smooth(v, 6), INK, 26 * s); pen.line(smooth(v, 6), col, 18 * s)
    hz = [(x - 120 * s, y - 270 * s + 60 * s * tw), (x - 40 * s, y - 280 * s + 10 * s * tw), (x + 20 * s * tw, y - 280 * s), (x + 100 * s, y - 300 * s - 80 * s * tw), (x + 120 * s - 40 * s * tw, y - 250 * s - 140 * s * tw)]
    pen.line(smooth(hz, 6), INK, 24 * s); pen.line(smooth(hz, 6), col, 16 * s)
    pen.poly([(x - 60 * s, y), (x + 60 * s, y), (x + 40 * s, y + 30 * s), (x - 40 * s, y + 30 * s)], fill=shade(col, 0.8), outline=INK, w=3)
    if glint:
        g = (math.sin(t * 2) + 1) / 2; gx, gy = x + 10 * s, y - 280 * s
        pen.poly([(gx, gy - 30 * s * g), (gx + 6 * s, gy), (gx, gy + 30 * s * g), (gx - 6 * s, gy)], fill=(255, 255, 255, 220), outline=None)

def vitrina(pen, x, y, w, h):
    pen.poly([(x - w / 2, y), (x + w / 2, y), (x + w / 2, y - h), (x - w / 2, y - h)], fill=(200, 220, 230, 60), outline=INK, w=5)
    pen.poly([(x - w / 2 - 20, y), (x + w / 2 + 20, y), (x + w / 2 + 20, y + 60), (x - w / 2 - 20, y + 60)], fill=(110, 80, 56), outline=INK, w=4)
    pen.poly([(x - w / 2 + 20, y - h + 10), (x - w / 2 + 80, y - h + 10), (x - w / 2 + 20, y - h + 200)], fill=(255, 255, 255, 50), outline=None)


# ---------------------------------------------------------------- Los Ángeles 1931
def east_la(pen, t, night=False):
    sky = ((40, 50, 90), (90, 90, 130)) if night else ((150, 200, 230), (240, 226, 196))
    vgrad(pen, 0, 760, sky[0], sky[1], 14)
    rnd = random.Random(31)
    for i in range(6):  # palm trees
        x = 100 + i * 340 + rnd.uniform(-40, 40); pen.line(smooth([(x, 760), (x + 10, 500), (x + 30, 260)], 4), (110, 86, 64), 14)
        for a in range(8):
            ang = math.radians(-160 + a * 22); pen.line(smooth([(x + 30, 260), (x + 30 + math.cos(ang) * 70, 250 + math.sin(ang) * 50), (x + 30 + math.cos(ang) * 130, 280 + math.sin(ang) * 40)], 4),
                                                       (70, 120, 70) if not night else (40, 60, 60), 10)
    for i, (x, w_, h_, c) in enumerate(((0, 420, 330, (236, 222, 196)), (430, 380, 280, (230, 200, 170)), (820, 460, 360, (240, 230, 210)), (1290, 360, 300, (226, 206, 180)), (1660, 300, 260, (236, 220, 190)))):
        if night: c = mix(c, (40, 46, 84), 0.45)
        pen.poly([(x, 760), (x + w_, 760), (x + w_, 760 - h_), (x, 760 - h_)], fill=c, outline=INK, w=4)
        pen.poly([(x - 10, 760 - h_), (x + w_ + 10, 760 - h_), (x + w_ + 10, 760 - h_ - 30), (x - 10, 760 - h_ - 30)], fill=(180, 90, 60), outline=INK, w=3)  # tile roof
        for j in range(max(1, w_ // 120)):
            wx = x + 40 + j * 120; pen.poly(smooth([(wx, 700), (wx, 620), (wx + 30, 590), (wx + 60, 620), (wx + 60, 700)], 3), fill=(255, 210, 130) if night else (90, 110, 130), outline=INK, w=3)
    pen.poly([(0, 760), (W, 760), (W, H), (0, H)], fill=(120, 116, 110) if not night else (60, 60, 70), outline=INK, w=4)
    pen.poly([(0, 760), (W, 760), (W, 800), (0, 800)], fill=(170, 166, 156) if not night else (80, 80, 90), outline=INK, w=3)

def carro_alegorico(pen, x, y, s, t, night=False):
    """procession float carrying the image of the Virgin, decorated with flowers"""
    pen.poly([(x - 260 * s, y - 60 * s), (x + 260 * s, y - 60 * s), (x + 240 * s, y - 180 * s), (x - 240 * s, y - 180 * s)], fill=(240, 236, 226), outline=INK, w=4)
    rnd = random.Random(4)
    for i in range(26): pen.ellipse(x + rnd.uniform(-240, 240) * s, y - rnd.uniform(70, 175) * s, 16 * s, 16 * s, fill=rnd.choice([ROSE, (240, 236, 226), (230, 180, 60), (214, 90, 140)]), outline=INK, w=2)
    for wx in (-170, 170): pen.ellipse(x + wx * s, y - 40 * s, 42 * s, 42 * s, fill=(60, 50, 46), outline=INK, w=4)
    pen.poly(smooth([(x - 140 * s, y - 180 * s), (x - 120 * s, y - 520 * s), (x, y - 600 * s), (x + 120 * s, y - 520 * s), (x + 140 * s, y - 180 * s)], 5), fill=(240, 232, 214), outline=INK, w=4)
    virgen(pen, x, y - 380 * s, 0.26 * s, frame=False, glow_=0.5 if night else 0.0)
    papel_picado(pen, (x - 260 * s, y - 190 * s), (x + 260 * s, y - 190 * s), t, n=8, size=int(40 * s), sag=20 * s, seed=3)
