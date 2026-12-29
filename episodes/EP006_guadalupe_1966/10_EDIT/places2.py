# -*- coding: utf-8 -*-
"""EP005 — more code-drawn places and props for the full episode."""
import math, random
from navidad import *

WOOD = (126, 86, 56); WOOD_D = (96, 64, 42); WALL_IN = (222, 204, 170); WALL_IN2 = (206, 186, 150)


def full_rect(pen, col):
    pen.poly([(0, 0), (W, 0), (W, H), (0, H)], fill=col, outline=None)


def vgrad(pen, y0, y1, c0, c1, n=16, x0=0, x1=W):
    for i in range(n):
        a = y0 + (y1 - y0) * i / n; b = y0 + (y1 - y0) * (i + 1) / n + 1
        pen.poly([(x0, a), (x1, a), (x1, b), (x0, b)], fill=mix(c0, c1, i / max(1, n - 1)), outline=None)


# ---------------------------------------------------------------- interior of a one-room home
def room(pen, t, mode="day", window=True, bed=True, saint=True, floor_y=820):
    night = mode == "night"; dawn = mode == "dawn"
    C = (lambda c: mix(c, (40, 46, 80), 0.55)) if night else ((lambda c: mix(c, (150, 170, 210), 0.25)) if dawn else (lambda c: c))
    full_rect(pen, C(WALL_IN))
    vgrad(pen, 0, floor_y, C(WALL_IN2), C(WALL_IN), 10)
    pen.poly([(0, floor_y - 70), (W, floor_y - 70), (W, floor_y), (0, floor_y)], fill=C((170, 120, 90)), outline=INK, w=3)  # painted dado
    pen.poly([(0, floor_y), (W, floor_y), (W, H), (0, H)], fill=C((150, 110, 80)), outline=INK, w=3)
    for i in range(8):
        y = floor_y + 18 + i * (H - floor_y) / 8 * (1 + i * 0.08)
        pen.line([(0, y), (W, y)], C((130, 94, 68)), 2)
    if window:
        wx0, wy0, wx1, wy1 = 1240, 170, 1620, 560
        sky = (40, 50, 90) if night else ((170, 190, 220) if dawn else (196, 214, 226))
        pen.poly([(wx0, wy0), (wx1, wy0), (wx1, wy1), (wx0, wy1)], fill=sky, outline=INK, w=6)
        if night:
            pen.ellipse(wx0 + 260, wy0 + 100, 40, 40, fill=(244, 236, 200), outline=None, w=0)
            for j in range(6): pen.ellipse(wx0 + 40 + j * 55, wy0 + 40 + (j % 3) * 70, 3, 3, fill=(250, 240, 200), outline=None, w=0)
        else:
            pen.poly([(wx0, wy1 - 120), (wx0 + 120, wy1 - 170), (wx0 + 240, wy1 - 140), (wx1, wy1 - 190), (wx1, wy1), (wx0, wy1)], fill=C((180, 160, 150)), outline=None)
        pen.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], INK, 6); pen.line([(wx0, (wy0 + wy1) / 2), (wx1, (wy0 + wy1) / 2)], INK, 6)
        pen.poly([(wx0 - 30, wy1), (wx1 + 30, wy1), (wx1 + 30, wy1 + 26), (wx0 - 30, wy1 + 26)], fill=C(WOOD), outline=INK, w=3)
        for sgn, xx in ((-1, wx0), (1, wx1)):
            sw = math.sin(t * 1.1) * 4
            pen.poly(smooth([(xx, wy0 - 20), (xx - sgn * 70, wy0 - 20), (xx - sgn * 60 + sw, (wy0 + wy1) / 2), (xx - sgn * 80 + sw, wy1 + 10), (xx, wy1 - 30)], 4), fill=C((180, 80, 70)), outline=INK, w=3)
        pen.line([(wx0 - 90, wy0 - 20), (wx1 + 90, wy0 - 20)], INK, 5)
        if not night:
            pen.poly([(wx0, wy1 + 26), (wx1, wy1 + 26), (wx1 + 220, floor_y + 140), (wx0 - 60, floor_y + 140)], fill=(255, 245, 210, 40), outline=None)
    if saint:  # framed saint picture + calendar (no readable text)
        pen.poly([(300, 170), (470, 170), (470, 400), (300, 400)], fill=C((150, 110, 60)), outline=INK, w=4)
        pen.poly([(320, 190), (450, 190), (450, 380), (320, 380)], fill=C((70, 90, 130)), outline=INK, w=2)
        pen.ellipse(385, 250, 26, 30, fill=C((220, 190, 150)), outline=INK, w=2)
        pen.poly([(345, 380), (425, 380), (410, 280), (360, 280)], fill=C((90, 120, 160)), outline=INK, w=2)
        pen.ellipse(385, 240, 44, 44, fill=None, outline=C(GOLD), w=3)
    if bed:
        pen.poly([(80, floor_y + 40), (620, floor_y + 40), (620, floor_y - 90), (80, floor_y - 90)], fill=C((120, 130, 150)), outline=INK, w=4)
        pen.poly([(80, floor_y - 90), (620, floor_y - 90), (600, floor_y - 130), (100, floor_y - 130)], fill=C((150, 160, 176)), outline=INK, w=3)
        for i in range(5): pen.line([(100 + i * 110, floor_y - 120), (90 + i * 110, floor_y + 30)], C((96, 104, 124)), 3)
        pen.line([(70, floor_y + 80), (70, floor_y - 220)], C((60, 60, 64)), 10); pen.line([(630, floor_y + 80), (630, floor_y - 150)], C((60, 60, 64)), 10)
        pen.line([(70, floor_y - 200), (250, floor_y - 200)], C((60, 60, 64)), 8)
        for j in range(3): pen.ellipse(110 + j * 60, floor_y - 200, 16, 16, fill=None, outline=C((60, 60, 64)), w=5)
    return C


def anafre_small(pen, x, y, s, t, pot="olla", fan=0.0):
    pen.poly([(x - 120 * s, y - 120 * s), (x + 120 * s, y - 120 * s), (x + 95 * s, y), (x - 95 * s, y)], fill=CLAY_D, outline=INK, w=4)
    pen.poly([(x - 60 * s, y - 80 * s), (x + 60 * s, y - 80 * s), (x + 50 * s, y - 30 * s), (x - 50 * s, y - 30 * s)], fill=(60, 30, 20), outline=INK, w=3)
    for i in range(4):
        gl = 0.5 + 0.5 * math.sin(t * 5 + i * 1.9) + fan * 0.5
        pen.ellipse(x - 36 * s + i * 24 * s, y - 52 * s, 13 * s, 9 * s, fill=mix((120, 40, 20), (255, 160, 60), min(1, gl)), outline=INK, w=1.5)
    pen.ellipse(x, y - 60 * s, 130 * s, 60 * s, fill=(255, 140, 60, int(30 + 40 * fan)), outline=None, w=0)
    if pot == "olla":
        o = [(x - 100 * s, y - 120 * s), (x - 125 * s, y - 200 * s), (x - 90 * s, y - 270 * s), (x + 90 * s, y - 270 * s), (x + 125 * s, y - 200 * s), (x + 100 * s, y - 120 * s)]
        pen.poly(smooth(o, 5), fill=CLAY, outline=INK, w=4)
        pen.ellipse(x, y - 272 * s, 92 * s, 20 * s, fill=(70, 40, 30), outline=INK, w=3)
        pen.line([(x - 120 * s, y - 210 * s), (x + 120 * s, y - 210 * s)], (238, 220, 180), 4 * s)
        steam(pen, x, y - 290 * s, t, 5, 260 * s, 50 * s, 140, seed=int(x))
    elif pot == "tamalera":
        pen.poly([(x - 120 * s, y - 120 * s), (x + 120 * s, y - 120 * s), (x + 125 * s, y - 380 * s), (x - 125 * s, y - 380 * s)], fill=(170, 170, 168), outline=INK, w=4)
        for yy in (-180, -300): pen.line([(x - 122 * s, y + yy * s), (x + 122 * s, y + yy * s)], (130, 130, 128), 3)
        pen.ellipse(x, y - 380 * s, 125 * s, 24 * s, fill=(150, 150, 148), outline=INK, w=3)
        pen.ellipse(x, y - 398 * s, 30 * s, 12 * s, fill=(110, 110, 108), outline=INK, w=3)
        steam(pen, x, y - 400 * s, t, 6, 300 * s, 60 * s, 150, seed=int(x) + 3)


def table(pen, x0, x1, y, h=170, col=WOOD, cloth=None):
    if cloth:
        pen.poly([(x0 - 20, y), (x1 + 20, y), (x1 + 10, y + h * 0.55), (x0 - 10, y + h * 0.55)], fill=cloth, outline=INK, w=4)
        for i in range(int((x1 - x0) / 60)):
            pen.ellipse(x0 + 30 + i * 60, y + h * 0.4, 8, 8, fill=shade(cloth, 0.75), outline=None, w=0)
    else:
        pen.poly([(x0, y), (x1, y), (x1, y + 26), (x0, y + 26)], fill=col, outline=INK, w=4)
    for xx in (x0 + 30, x1 - 30):
        pen.poly([(xx - 14, y + 20), (xx + 14, y + 20), (xx + 14, y + h), (xx - 14, y + h)], fill=shade(col, 0.85), outline=INK, w=3)
    pen.poly([(x0 - 10, y - 14), (x1 + 10, y - 14), (x1, y + 4), (x0, y + 4)], fill=shade(col, 1.12), outline=INK, w=4)


# ---------------------------------------------------------------- the street
def street(pen, t, mode="day", cars=True):
    dawn = mode == "dawn"
    vgrad(pen, 0, 520, (200, 214, 226) if not dawn else (180, 196, 220), (232, 226, 210), 12)
    # facades (one-point-ish frontal row)
    xs = [-40, 300, 620, 980, 1290, 1640]; cols = [(214, 170, 140), (196, 190, 160), (220, 196, 150), (190, 160, 150), (206, 184, 150), (180, 170, 160)]
    for i, (x0, col) in enumerate(zip(xs, cols)):
        x1 = (xs[i + 1] if i + 1 < len(xs) else W + 40)
        top = 150 + (i % 3) * 50
        pen.poly([(x0, top), (x1, top), (x1, 760), (x0, 760)], fill=col, outline=INK, w=4)
        pen.poly([(x0 - 8, top - 20), (x1 + 8, top - 20), (x1 + 8, top), (x0 - 8, top)], fill=shade(col, 0.82), outline=INK, w=3)
        for j in range(2):
            wx = x0 + 60 + j * 150
            if wx + 90 > x1: break
            pen.poly([(wx, top + 70), (wx + 90, top + 70), (wx + 90, top + 220), (wx, top + 220)], fill=(76, 84, 100), outline=INK, w=3)
            pen.poly([(wx - 20, top + 220), (wx + 110, top + 220), (wx + 110, top + 236), (wx - 20, top + 236)], fill=(60, 56, 56), outline=INK, w=2)
            for b in range(5): pen.line([(wx - 14 + b * 30, top + 236), (wx - 14 + b * 30, top + 290)], (60, 56, 56), 3)
            pen.line([(wx - 20, top + 290), (wx + 110, top + 290)], (60, 56, 56), 4)
        dx = x0 + (x1 - x0) * 0.5
        pen.poly([(dx - 60, 560), (dx + 60, 560), (dx + 60, 760), (dx - 60, 760)], fill=(110, 76, 52), outline=INK, w=3)
        pen.ellipse(dx, 560, 60, 30, fill=(110, 76, 52), outline=INK, w=3)
    pen.poly([(0, 760), (W, 760), (W, 800), (0, 800)], fill=(170, 164, 150), outline=INK, w=3)  # sidewalk
    pen.poly([(0, 800), (W, 800), (W, H), (0, H)], fill=(120, 116, 112), outline=None)
    for i in range(12): pen.line([(i * 170 - 40, 800), (i * 170 - 140, H)], (106, 102, 98), 2)
    if cars:  # parked 1950s car
        car(pen, 1500, 905, 1.0, (120, 60, 56))


def car(pen, x, y, s, col):
    body = [(x - 230 * s, y), (x - 240 * s, y - 60 * s), (x - 150 * s, y - 80 * s), (x - 100 * s, y - 150 * s), (x + 90 * s, y - 150 * s), (x + 150 * s, y - 85 * s),
            (x + 240 * s, y - 70 * s), (x + 250 * s, y)]
    pen.poly(smooth(body, 4), fill=col, outline=INK, w=4)
    pen.poly(smooth([(x - 85 * s, y - 140 * s), (x - 5 * s, y - 140 * s), (x - 5 * s, y - 90 * s), (x - 130 * s, y - 88 * s)], 3), fill=(170, 196, 210), outline=INK, w=3)
    pen.poly(smooth([(x + 10 * s, y - 140 * s), (x + 80 * s, y - 140 * s), (x + 130 * s, y - 90 * s), (x + 10 * s, y - 90 * s)], 3), fill=(170, 196, 210), outline=INK, w=3)
    pen.line([(x - 240 * s, y - 30 * s), (x + 250 * s, y - 30 * s)], (220, 220, 220), 5 * s)
    for wx in (-140, 150):
        pen.ellipse(x + wx * s, y, 48 * s, 48 * s, fill=(40, 36, 36), outline=INK, w=3); pen.ellipse(x + wx * s, y, 20 * s, 20 * s, fill=(190, 190, 190), outline=INK, w=2)


def vendor_cart(pen, x, y, s, t, kind="tamales"):
    """tricycle / pushcart with steam. kind: tamales | camotes | elotes"""
    if kind == "tamales":
        pen.ellipse(x - 100 * s, y, 44 * s, 44 * s, fill=None, outline=INK, w=6 * s); pen.ellipse(x + 100 * s, y, 44 * s, 44 * s, fill=None, outline=INK, w=6 * s)
        pen.poly([(x - 150 * s, y - 50 * s), (x + 150 * s, y - 50 * s), (x + 140 * s, y - 120 * s), (x - 140 * s, y - 120 * s)], fill=(60, 90, 110), outline=INK, w=4)
        pen.poly([(x - 90 * s, y - 120 * s), (x + 90 * s, y - 120 * s), (x + 95 * s, y - 330 * s), (x - 95 * s, y - 330 * s)], fill=(180, 180, 176), outline=INK, w=4)
        pen.ellipse(x, y - 330 * s, 95 * s, 18 * s, fill=(160, 160, 156), outline=INK, w=3)
        pen.poly([(x - 90 * s, y - 220 * s), (x + 90 * s, y - 220 * s), (x + 90 * s, y - 200 * s), (x - 90 * s, y - 200 * s)], fill=(220, 220, 216), outline=None)
        steam(pen, x, y - 350 * s, t, 5, 260 * s, 50 * s, 150, seed=7)
    elif kind == "camotes":
        pen.ellipse(x - 80 * s, y, 50 * s, 50 * s, fill=None, outline=INK, w=6 * s); pen.ellipse(x + 80 * s, y, 50 * s, 50 * s, fill=None, outline=INK, w=6 * s)
        pen.poly([(x - 150 * s, y - 40 * s), (x + 150 * s, y - 40 * s), (x + 150 * s, y - 220 * s), (x - 150 * s, y - 220 * s)], fill=(90, 86, 80), outline=INK, w=4)
        pen.poly([(x - 150 * s, y - 220 * s), (x + 150 * s, y - 220 * s), (x + 110 * s, y - 280 * s), (x - 110 * s, y - 280 * s)], fill=(70, 66, 62), outline=INK, w=4)
        pen.line([(x + 100 * s, y - 280 * s), (x + 100 * s, y - 380 * s)], (60, 60, 60), 14 * s)
        whistle = (math.sin(t * 1.3) > 0.2)
        if whistle: steam(pen, x + 100 * s, y - 390 * s, t * 2, 5, 200 * s, 20 * s, 200, seed=9)
        for i in range(3): pen.ellipse(x - 80 * s + i * 60 * s, y - 120 * s, 26 * s, 14 * s, fill=(150, 70, 60), outline=INK, w=2)
    else:  # elotes
        pen.poly([(x - 110 * s, y - 40 * s), (x + 110 * s, y - 40 * s), (x + 100 * s, y - 150 * s), (x - 100 * s, y - 150 * s)], fill=(140, 110, 70), outline=INK, w=4)
        pen.ellipse(x - 60 * s, y, 38 * s, 38 * s, fill=None, outline=INK, w=6 * s); pen.ellipse(x + 60 * s, y, 38 * s, 38 * s, fill=None, outline=INK, w=6 * s)
        for i in range(5):
            cx = x - 80 * s + i * 40 * s
            pen.poly(smooth([(cx - 12 * s, y - 150 * s), (cx, y - 230 * s), (cx + 12 * s, y - 150 * s)], 3), fill=(232, 196, 90), outline=INK, w=2)
            pen.poly([(cx - 14 * s, y - 150 * s), (cx - 24 * s, y - 200 * s), (cx - 2 * s, y - 160 * s)], fill=(140, 170, 90), outline=INK, w=2)
        steam(pen, x, y - 240 * s, t, 3, 160 * s, 30 * s, 110, seed=11)


def shout(pen, x, y, text, u, size=46, tail=(-1, 1)):
    if u <= 0: return
    s = back_out(u)
    f = font("palab.ttf", size * s); bb = pen.d.textbbox((0, 0), text, font=f); tw, th = (bb[2] - bb[0]) / SS, (bb[3] - bb[1]) / SS
    pts = []
    for i in range(18):
        a = i / 18 * 2 * math.pi; r = 1 + (0.12 if i % 2 else 0)
        pts.append((x + math.cos(a) * (tw / 2 + 34) * r, y + math.sin(a) * (th / 2 + 30) * r))
    pen.poly([(x + tail[0] * 20, y + th / 2 + 10), (x + tail[0] * 70, y + th / 2 + 70), (x + tail[0] * 50, y + th / 2 + 6)], fill=(252, 248, 236), outline=INK, w=3)
    pen.poly(pts, fill=(252, 248, 236), outline=INK, w=3.5)
    pen.text((x, y + 2), text, f, fill=INK)


# ---------------------------------------------------------------- USA fields + map
def fields(pen, t):
    vgrad(pen, 0, 470, (196, 210, 222), (236, 228, 206), 12)
    pen.ellipse(1600, 160, 70, 70, fill=(250, 236, 190), outline=None, w=0)
    pen.poly([(0, 470), (W, 470), (W, H), (0, H)], fill=(186, 170, 120), outline=None)
    for i in range(-14, 15):
        pen.line([(960 + i * 30, 470), (960 + i * 260, H)], (120, 140, 80), 10)
    pen.poly([(1320, 470), (1480, 470), (1480, 360), (1400, 310), (1320, 360)], fill=(150, 90, 70), outline=INK, w=3)
    pen.line([(1600, 470), (1600, 300)], INK, 5); pen.line([(1680, 470), (1680, 300)], INK, 5)
    pen.poly([(1570, 300), (1710, 300), (1700, 220), (1580, 220)], fill=(170, 170, 170), outline=INK, w=3)
    for j in range(5):  # distant workers bending
        x = 300 + j * 240; y = 520 + (j % 2) * 30; s = 0.5
        pen.ellipse(x, y - 30, 26, 8, fill=(214, 190, 130), outline=INK, w=2)
        pen.poly([(x - 10, y - 26), (x + 14, y - 4), (x + 4, y + 20), (x - 16, y + 2)], fill=(84, 104, 136), outline=INK, w=2)
        pen.line([(x + 4, y + 20), (x + 2, y + 50)], INK, 3); pen.line([(x - 8, y + 18), (x - 14, y + 50)], INK, 3)


MAP_LON0, MAP_LON1, MAP_LAT0, MAP_LAT1 = -127.0, -64.0, 51.0, 12.5
def MM(lon, lat): return ((lon - MAP_LON0) / (MAP_LON1 - MAP_LON0) * W, (MAP_LAT0 - lat) / (MAP_LAT0 - MAP_LAT1) * H)

def _na_land():
    pac = [(-(360 - w) if w > 0 else w, la) for w, la in []]
    # pacific coast (lon west negative), from ink.NA (stored as 360-W)
    pts = [(lon - 360, la) for lon, la in NA[1:-1]]
    pts = [p for p in pts if 12.0 <= p[1] <= 51.5]
    east = [(-83.4, 12.6), (-83.5, 14.0), (-83.2, 15.0), (-85.0, 15.9), (-88.0, 15.8), (-88.3, 17.5), (-87.5, 20.0), (-86.8, 21.2), (-87.5, 21.5), (-90.3, 21.2),
            (-90.5, 19.6), (-91.8, 18.6), (-94.5, 18.2), (-96.0, 19.2), (-97.4, 21.5), (-97.7, 24.0), (-97.2, 27.5), (-96.2, 28.5), (-94.8, 29.4), (-93.3, 29.8),
            (-91.3, 29.3), (-89.4, 29.0), (-89.6, 30.2), (-88.0, 30.4), (-86.0, 30.3), (-84.3, 30.0), (-83.0, 29.0), (-82.7, 27.7), (-81.8, 26.1), (-80.4, 25.2),
            (-80.0, 26.7), (-80.5, 28.4), (-81.3, 30.4), (-81.0, 31.9), (-79.2, 33.2), (-77.9, 34.0), (-75.5, 35.2), (-76.0, 36.9), (-75.9, 38.3), (-74.2, 39.4),
            (-74.0, 40.6), (-72.0, 41.0), (-70.5, 41.6), (-70.0, 41.9), (-70.6, 42.6), (-70.2, 43.7), (-67.0, 44.8), (-64.0, 45.4), (-64.0, 51.5)]
    return [(-127.5, 51.5)] + pts + [(-87.4, 12.0), (-83.6, 12.0)] + east

CUBA = [(-84.9, 21.9), (-83.0, 22.9), (-80.5, 23.1), (-77.5, 21.8), (-75.5, 20.7), (-74.2, 20.2), (-77.5, 19.9), (-80.0, 21.7), (-82.5, 22.4)]
MICHIGAN = [(-87.5, 41.6), (-86.6, 42.2), (-86.2, 43.7), (-86.5, 45.0), (-85.5, 45.8), (-87.0, 46.0), (-88.0, 44.5), (-87.8, 43.0)]
BORDER = [(-117.1, 32.5), (-114.7, 32.7), (-111.0, 31.3), (-108.2, 31.3), (-108.2, 31.8), (-106.5, 31.8), (-104.5, 29.6), (-103.0, 29.0), (-102.4, 29.8),
          (-101.4, 29.8), (-99.5, 27.5), (-97.2, 25.9)]
CITY = {"CDMX": (-99.13, 19.43), "LA": (-118.24, 34.05), "Chicago": (-87.63, 41.88), "Houston": (-95.37, 29.76), "San Antonio": (-98.49, 29.42),
        "California": (-120.2, 36.6), "Texas": (-99.3, 31.6)}

def na_map():
    img = parchment(seed=17)
    img = composite(img, Image.new("RGBA", (W, H), (84, 120, 168, 46)))
    pen = Pen()
    for lon in range(-125, -64, 10):
        x, _ = MM(lon, 0); pen.line([(x, 0), (x, H)], (110, 81, 64, 40), 1.2, round_=False)
    for lat in range(15, 51, 10):
        _, y = MM(-100, lat); pen.line([(0, y), (W, y)], (110, 81, 64, 40), 1.2, round_=False)
    for poly in (_na_land(), CUBA):
        P = [MM(*q) for q in poly]; pen.poly(P, fill=(228, 212, 172), outline=None); hatch_layer(pen, P, spacing=11)
        pen.line(P + [P[0]], INK, 3.2)
    P = [MM(*q) for q in MICHIGAN]; pen.poly(P, fill=(196, 206, 206), outline=INK, w=2.5)
    img = composite(img, pen.result())
    return img


def map_overlay(pen, show_border=1.0):
    if show_border > 0:
        draw_route(pen, [MM(*q) for q in BORDER], show_border, (160, 50, 44), 4, (10, 8), False)
    label(pen, MM(-104, 24.5), "MÉXICO", 54, 255, "palab.ttf", INK_SOFT, 4)
    label(pen, MM(-98, 39), "ESTADOS UNIDOS", 54, 255, "palab.ttf", INK_SOFT, 4)
    label(pen, (1700, 1050), "Esquema, no a escala", 24, 255, "georgiai.ttf", INK_SOFT, 3)


# ---------------------------------------------------------------- market
def market(pen, t, wide=True):
    full_rect(pen, (150, 120, 96))
    vgrad(pen, 0, 400, (210, 200, 180), (236, 226, 206), 8)
    pen.poly([(0, 330), (W, 330), (W, 640), (0, 640)], fill=(176, 146, 112), outline=None)
    for i in range(0, W, 120): pen.line([(i, 330), (i, 640)], (160, 130, 100), 3)
    full = [(0, 400), (W, 400), (W, H), (0, H)]
    pen.poly([(0, 640), (W, 640), (W, H), (0, H)], fill=(170, 150, 120), outline=None)
    for i in range(10): pen.line([(0, 660 + i * 45), (W, 660 + i * 45)], (156, 136, 108), 2)
    awn = [(184, 80, 70), (90, 120, 150), (200, 160, 70), (110, 140, 90), (160, 90, 130)]
    for i in range(5):
        x0 = -60 + i * 410; x1 = x0 + 380; col = awn[i]
        pen.line([(x0 + 20, 640), (x0 + 20, 250)], WOOD_D, 10); pen.line([(x1 - 20, 640), (x1 - 20, 250)], WOOD_D, 10)
        pen.poly([(x0, 250), (x1, 250), (x1 + 20, 330), (x0 - 20, 330)], fill=col, outline=INK, w=4)
        for j in range(7):
            xx = x0 + j * 58; pen.poly([(xx, 250), (xx + 29, 250), (xx + 29 + 3, 330), (xx + 3, 330)], fill=shade(col, 1.2) if j % 2 else col, outline=None)
        for j in range(8):
            cx = x0 - 10 + j * 50; pen.ellipse(cx + 25, 330, 25, 12, fill=col, outline=INK, w=2)
        pen.poly([(x0 + 10, 520), (x1 - 10, 520), (x1 - 10, 560), (x0 + 10, 560)], fill=WOOD, outline=INK, w=3)
        pen.poly([(x0 + 20, 560), (x1 - 20, 560), (x1 - 20, 640), (x0 + 20, 640)], fill=WOOD_D, outline=INK, w=3)
        kind = i % 4
        if kind == 0:  # heno
            for j in range(9):
                xx = x0 + 40 + j * 36; sw = math.sin(t * 1.3 + j) * 4
                pen.poly(smooth([(xx - 10, 335), (xx + 10, 335), (xx + 6 + sw, 470), (xx - 2 + sw, 500), (xx - 8 + sw, 460)], 3), fill=(176, 178, 170), outline=(120, 120, 116), w=1.5)
            for j in range(4): pen.ellipse(x0 + 70 + j * 80, 505, 36, 18, fill=(96, 140, 80), outline=INK, w=2)
        elif kind == 1:  # figurines
            rnd = random.Random(i)
            for j in range(10):
                cx = x0 + 50 + (j % 5) * 62; cy = 500 + (j // 5) * 12
                c = [(200, 170, 140), (90, 120, 170), (150, 100, 70), (240, 240, 236)][j % 4]
                pen.ellipse(cx, cy - 18, 14, 22, fill=c, outline=INK, w=2); pen.ellipse(cx, cy - 46, 9, 9, fill=(220, 186, 150), outline=INK, w=2)
        elif kind == 2:  # piñatas hanging
            for j in range(3):
                sw = math.sin(t * 1.5 + j) * 6
                pen.line([(x0 + 80 + j * 110, 330), (x0 + 80 + j * 110 + sw, 380)], INK, 2)
                star_7(pen, x0 + 80 + j * 110 + sw, 430, 52, rot_deg=sw, w=2)
        else:  # fruit
            for j in range(4):
                cx = x0 + 70 + j * 80
                pen.poly([(cx - 34, 520), (cx + 34, 520), (cx + 26, 480), (cx - 26, 480)], fill=(170, 130, 80), outline=INK, w=2)
                for q in range(5): pen.ellipse(cx - 20 + q * 10, 478 - (q % 2) * 8, 10, 10, fill=[(226, 140, 60), (214, 200, 110), (236, 150, 60), (200, 90, 70)][j], outline=INK, w=1.5)


def clay_figure(pen, x, y, s, kind, t=0.0, glow_u=0.0):
    """small painted clay nativity figure, base at (x, y)"""
    if glow_u > 0: pen.ellipse(x, y - 60 * s, 90 * s, 90 * s, fill=(255, 230, 150, int(80 * glow_u)), outline=None, w=0)
    skin = (222, 186, 150)
    if kind in ("virgen", "jose", "pastor", "rey"):
        robe = {"virgen": (240, 236, 228), "jose": (150, 104, 70), "pastor": (170, 140, 100), "rey": (150, 60, 80)}[kind]
        mantle = {"virgen": (70, 110, 170), "jose": (120, 140, 90), "pastor": (120, 96, 70), "rey": (200, 160, 60)}[kind]
        pen.poly(smooth([(x - 30 * s, y), (x - 24 * s, y - 70 * s), (x - 14 * s, y - 100 * s), (x + 14 * s, y - 100 * s), (x + 24 * s, y - 70 * s), (x + 30 * s, y)], 3), fill=robe, outline=INK, w=2.5)
        pen.poly(smooth([(x - 32 * s, y - 4 * s), (x - 22 * s, y - 96 * s), (x, y - 124 * s), (x + 22 * s, y - 96 * s), (x + 10 * s, y - 50 * s), (x + 32 * s, y - 4 * s), (x + 6 * s, y - 20 * s)], 3), fill=mantle, outline=INK, w=2.5)
        pen.ellipse(x, y - 108 * s, 13 * s, 15 * s, fill=skin, outline=INK, w=2)
        if kind == "jose": pen.poly([(x - 10 * s, y - 100 * s), (x + 10 * s, y - 100 * s), (x, y - 86 * s)], fill=(90, 60, 40), outline=None); pen.line([(x + 28 * s, y), (x + 34 * s, y - 120 * s)], (120, 80, 50), 4 * s)
        if kind == "rey": star_crown = [(x - 12 * s, y - 120 * s), (x - 8 * s, y - 134 * s), (x - 2 * s, y - 124 * s), (x + 4 * s, y - 136 * s), (x + 10 * s, y - 122 * s)]; pen.poly(star_crown + [(x + 12 * s, y - 118 * s), (x - 12 * s, y - 118 * s)], fill=GOLD, outline=INK, w=2)
        if kind == "pastor": pen.line([(x - 28 * s, y), (x - 36 * s, y - 130 * s)], (120, 80, 50), 4 * s)
        if kind == "virgen": pen.ellipse(x, y - 110 * s, 22 * s, 22 * s, fill=None, outline=GOLD, w=2)
    elif kind == "oveja":
        pen.ellipse(x, y - 26 * s, 34 * s, 22 * s, fill=(246, 244, 236), outline=INK, w=2.5)
        for q in range(5): pen.ellipse(x - 24 * s + q * 12 * s, y - 44 * s + (q % 2) * 4 * s, 10 * s, 9 * s, fill=(246, 244, 236), outline=INK, w=1.5)
        pen.ellipse(x + 34 * s, y - 34 * s, 11 * s, 9 * s, fill=(70, 66, 60), outline=INK, w=2)
        for lx in (-18, -6, 10, 22): pen.line([(x + lx * s, y - 8 * s), (x + lx * s, y)], INK, 3 * s)
    elif kind in ("burro", "buey"):
        col = (150, 146, 140) if kind == "burro" else (160, 110, 70)
        pen.ellipse(x, y - 40 * s, 46 * s, 26 * s, fill=col, outline=INK, w=2.5)
        pen.ellipse(x + 50 * s, y - 58 * s, 18 * s, 14 * s, fill=col, outline=INK, w=2.5)
        if kind == "burro":
            for e in (-6, 6): pen.poly([(x + (46 + e) * s, y - 68 * s), (x + (42 + e) * s, y - 96 * s), (x + (52 + e) * s, y - 70 * s)], fill=col, outline=INK, w=2)
        else:
            for e in (-1, 1): pen.line([(x + 50 * s + e * 10 * s, y - 70 * s), (x + 50 * s + e * 22 * s, y - 82 * s)], (236, 230, 210), 4 * s)
        for lx in (-30, -14, 14, 30): pen.line([(x + lx * s, y - 20 * s), (x + lx * s, y)], INK, 4 * s)
    elif kind == "nino":
        pen.poly(smooth([(x - 30 * s, y), (x - 30 * s, y - 20 * s), (x + 30 * s, y - 20 * s), (x + 30 * s, y)], 2), fill=(200, 170, 120), outline=INK, w=2)
        pen.ellipse(x, y - 28 * s, 28 * s, 12 * s, fill=(246, 244, 236), outline=INK, w=2)
        pen.ellipse(x + 20 * s, y - 32 * s, 10 * s, 10 * s, fill=skin, outline=INK, w=2)
    elif kind == "pesebre":
        pen.poly([(x - 40 * s, y), (x + 40 * s, y), (x + 50 * s, y - 30 * s), (x - 50 * s, y - 30 * s)], fill=(170, 130, 80), outline=INK, w=2.5)
        for q in range(6): pen.line([(x - 44 * s + q * 17 * s, y - 30 * s), (x - 40 * s + q * 17 * s, y - 40 * s)], (220, 200, 120), 2.5 * s)


def nacimiento(pen, t, x0=200, x1=1720, ybase=900, stage=5.0, kings=0.0, baby=False, show=("virgen", "jose", "pastor", "oveja", "burro", "buey")):
    """homemade nativity on a table. stage: 0 empty table, 1 paper mountains, 2 moss, 3 mirror lake, 4 foil river, 5 figures"""
    table(pen, x0, x1, ybase, 200, WOOD, cloth=None)
    w = x1 - x0
    if stage > 0:
        u = clamp(stage)
        for i, (cx, hh, col) in enumerate(((0.18, 360, (176, 140, 100)), (0.42, 430, (160, 124, 90)), (0.7, 390, (184, 150, 108)), (0.9, 300, (170, 134, 96)))):
            h_ = hh * ease_out(clamp(u * 1.4 - i * 0.12))
            if h_ < 2: continue
            x = x0 + w * cx
            pts = [(x - 260, ybase - 14), (x - 180, ybase - h_ * 0.6), (x - 90, ybase - h_ * 0.85), (x - 20, ybase - h_), (x + 70, ybase - h_ * 0.8), (x + 170, ybase - h_ * 0.5), (x + 260, ybase - 14)]
            pen.poly(pts, fill=col, outline=INK, w=3)
            for j in range(4): pen.line([pts[1 + j], (pts[1 + j][0] + 30, pts[1 + j][1] + 60)], shade(col, 0.75), 2)
        if u >= 1 and stage >= 1:
            for (cx, yy) in ((0.42, -430), (0.7, -390)):
                pen.poly([(x0 + w * cx - 50, ybase + yy * 0.86), (x0 + w * cx - 20, ybase + yy), (x0 + w * cx + 40, ybase + yy * 0.88)], fill=(240, 240, 236), outline=None)
    if stage > 1:
        u = clamp(stage - 1)
        n = int(26 * u)
        rnd = random.Random(2)
        for i in range(n):
            px = x0 + 40 + rnd.random() * (w - 80); py = ybase - 20 - rnd.random() * 60
            pen.ellipse(px, py, 38 + rnd.random() * 20, 16 + rnd.random() * 8, fill=(96, 146, 84), outline=(60, 100, 60), w=1.5)
    if stage > 2:
        u = ease_out(clamp(stage - 2)); cx, cy = x0 + w * 0.26, ybase - 40
        pen.ellipse(cx, cy, 130 * u, 34 * u, fill=(190, 214, 230), outline=INK, w=3)
        sh = (math.sin(t * 2) + 1) / 2
        pen.line([(cx - 60 * u + sh * 60, cy - 6), (cx - 20 * u + sh * 60, cy - 10)], (255, 255, 255), 3)
    if stage > 3:
        u = clamp(stage - 3); riv = [(x0 + w * 0.36, ybase - 30), (x0 + w * 0.48, ybase - 60), (x0 + w * 0.56, ybase - 30), (x0 + w * 0.66, ybase - 70), (x0 + w * 0.8, ybase - 40)]
        pts = smooth(riv, 8); m = max(2, int(len(pts) * u))
        pen.line(pts[:m], (200, 204, 210), 22); pen.line(pts[:m], (236, 238, 242), 10)
        for j in range(0, m, 6):
            if (j + int(t * 8)) % 3 == 0: pen.ellipse(pts[j][0], pts[j][1], 4, 4, fill=(255, 255, 255), outline=None, w=0)
    if stage > 4:  # stable + figures
        sx = x0 + w * 0.55; sy = ybase - 60
        pen.poly([(sx - 150, sy), (sx + 150, sy), (sx + 150, sy - 190), (sx - 150, sy - 190)], fill=(120, 84, 56), outline=INK, w=3)
        pen.poly([(sx - 190, sy - 180), (sx, sy - 280), (sx + 190, sy - 180)], fill=(170, 140, 80), outline=INK, w=3)
        pen.poly([(sx - 120, sy), (sx + 120, sy), (sx + 120, sy - 160), (sx - 120, sy - 160)], fill=(70, 50, 36), outline=INK, w=2)
        star_glow = 0.5 + 0.5 * math.sin(t * 3)
        pen.ellipse(sx, sy - 330, 40 + 10 * star_glow, 40 + 10 * star_glow, fill=(255, 230, 140, 90), outline=None, w=0)
        star_7(pen, sx, sy - 330, 26, col=AMAR, w=2, body=False)
        u = clamp(stage - 4)
        figs = {"virgen": (sx - 70, sy - 4, 0.95), "jose": (sx + 70, sy - 4, 1.0), "pesebre": (sx, sy - 4, 1.0), "burro": (sx - 220, sy + 10, 0.8), "buey": (sx + 260, sy + 10, 0.8),
                "pastor": (x0 + w * 0.2, ybase - 70, 0.9), "oveja": (x0 + w * 0.3, ybase - 40, 0.9)}
        for k_, (fx, fy, fs) in figs.items():
            if k_ != "pesebre" and k_ not in show: continue
            clay_figure(pen, fx, fy, fs * ease_out(u), k_ if k_ != "pesebre" else "pesebre", t)
        if baby: clay_figure(pen, sx, sy - 34, 0.9, "nino", t, 1.0)
        if kings > 0:
            p0 = x0 + w * 0.92; p1 = sx + 190
            for k2 in range(3):
                kx = lerp(p0, p1, kings) + k2 * 46
                clay_figure(pen, kx, ybase - 60 - k2 * 6, 0.8, "rey", t)


def xmas_tree(pen, x, y, s, t):
    pen.poly([(x - 30 * s, y), (x + 30 * s, y), (x + 30 * s, y - 60 * s), (x - 30 * s, y - 60 * s)], fill=WOOD_D, outline=INK, w=3)
    pen.poly([(x - 70 * s, y), (x + 70 * s, y), (x + 60 * s, y - 50 * s), (x - 60 * s, y - 50 * s)], fill=(170, 70, 60), outline=INK, w=3)
    for i, (w_, top) in enumerate(((300, 360), (240, 520), (170, 660))):
        yb = y - 50 * s - i * 150 * s
        pen.poly([(x - w_ * s, yb), (x + w_ * s, yb), (x, yb - (top - (i * 150)) * s)], fill=(60, 110, 76), outline=INK, w=4)
    rnd = random.Random(5)
    for i in range(22):
        lvl = rnd.random(); yy = y - 70 * s - lvl * 560 * s; half = (1 - lvl) * 280 * s
        xx = x + rnd.uniform(-half * 0.85, half * 0.85)
        on = (int(t * 3) + i) % 3 != 0
        col = PICADO[i % len(PICADO)]
        if i % 2:
            pen.ellipse(xx, yy, 14 * s, 14 * s, fill=col, outline=INK, w=2); pen.ellipse(xx - 4 * s, yy - 4 * s, 4 * s, 4 * s, fill=(255, 255, 255), outline=None, w=0)
        else:
            if on: pen.ellipse(xx, yy, 22 * s, 22 * s, fill=col + (90,), outline=None, w=0)
            pen.ellipse(xx, yy, 6 * s, 8 * s, fill=col if on else shade(col, 0.5), outline=INK, w=1.5)
    star_7(pen, x, y - 720 * s, 46 * s, col=AMAR, w=2, body=False)


# ---------------------------------------------------------------- doors, stage, kitchen, church
def door_scene(pen, t, open_u=0.0, night=True):
    full_rect(pen, (40, 46, 74))
    vgrad(pen, 0, 300, (30, 36, 64), (50, 56, 86), 6)
    wall = (110, 104, 120)
    pen.poly([(700, 120), (W, 120), (W, 880), (700, 880)], fill=wall, outline=INK, w=4)
    pen.poly([(0, 880), (W, 880), (W, H), (0, H)], fill=(70, 70, 90), outline=None)
    dx0, dx1, dy0, dy1 = 900, 1180, 380, 880
    inside = (250, 200, 120)
    pen.poly([(dx0, dy0), (dx1, dy0), (dx1, dy1), (dx0, dy1)], fill=inside if open_u > 0 else (60, 40, 30), outline=INK, w=5)
    if open_u > 0:
        pen.poly([(dx0, dy1), (dx1, dy1), (dx1 + 300 * open_u, H), (dx0 - 200 * open_u, H)], fill=(255, 210, 130, int(110 * open_u)), outline=None)
    # door leaf rotating about the left hinge
    wd = (dx1 - dx0) * (1 - 0.85 * ease_io(open_u)); col = (120, 76, 50)
    pen.poly([(dx0, dy0), (dx0 + wd, dy0 + 12 * open_u), (dx0 + wd, dy1 - 12 * open_u), (dx0, dy1)], fill=col, outline=INK, w=4)
    if wd > 60:
        pen.line([(dx0 + wd * 0.5, dy0 + 40), (dx0 + wd * 0.5, dy1 - 40)], shade(col, 0.8), 3)
        pen.ellipse(dx0 + wd - 24, (dy0 + dy1) / 2, 8, 8, fill=GOLD, outline=INK, w=2)
    papel_picado(pen, (680, 150), (W + 40, 140), t, n=9, size=60, sag=30, seed=6, light=((40, 40, 70), 0.4))


def stage_scene(pen, t, curtain=1.0):
    full_rect(pen, (70, 52, 50))
    pen.poly([(200, 180), (1720, 180), (1720, 760), (200, 760)], fill=(170, 196, 214), outline=INK, w=5)  # painted backdrop
    pen.poly([(200, 600), (500, 430), (760, 560), (1050, 400), (1360, 560), (1720, 470), (1720, 760), (200, 760)], fill=(140, 160, 110), outline=INK, w=3)
    pen.ellipse(1500, 300, 40, 40, fill=(250, 236, 190), outline=INK, w=2)
    star_7(pen, 960, 250, 40, col=AMAR, w=2, body=False)
    pen.poly([(140, 760), (1780, 760), (1840, 860), (80, 860)], fill=(140, 96, 64), outline=INK, w=5)
    for i in range(10): pen.line([(140 + i * 165, 760), (110 + i * 175, 860)], (110, 74, 50), 3)
    pen.poly([(0, 860), (W, 860), (W, H), (0, H)], fill=(60, 44, 40), outline=None)
    c = (150, 40, 44)
    for side in (-1, 1):
        x_edge = 960 + side * (760 * ease_io(curtain) + 0)
        if side < 0: pts = [(140, 120), (x_edge, 120), (x_edge - 40, 760), (140, 760)]
        else: pts = [(x_edge, 120), (1780, 120), (1780, 760), (x_edge + 40, 760)]
        pen.poly(pts, fill=c, outline=INK, w=4)
        for j in range(5):
            xx = lerp(pts[0][0], pts[1][0], (j + 0.5) / 5); pen.line([(xx, 130), (xx + side * 10, 750)], shade(c, 0.7), 3)
    pen.poly([(100, 80), (1820, 80), (1820, 150), (100, 150)], fill=shade(c, 0.85), outline=INK, w=4)
    for j in range(16): pen.ellipse(130 + j * 112, 150, 56, 22, fill=shade(c, 0.85), outline=INK, w=3)


def audience(pen, t, y=1080, n=9, clap=0.0, laugh=0.0):
    for i in range(n):
        x = 80 + i * 225 + (i % 2) * 40; bob = abs(math.sin(t * 6 + i)) * 8 * laugh
        col = [(60, 50, 60), (50, 56, 70), (64, 54, 48)][i % 3]
        pen.ellipse(x, y - 160 - bob, 70, 80, fill=col, outline=None, w=0)
        pen.poly(smooth([(x - 120, y), (x - 110, y - 90 - bob), (x, y - 120 - bob), (x + 110, y - 90 - bob), (x + 120, y)], 4), fill=col, outline=None)
        if clap > 0 and (int(t * 8) + i) % 2 == 0:
            pen.ellipse(x + 30, y - 120 - bob, 26, 18, fill=(150, 120, 100), outline=None, w=0)


def church_interior(pen, t):
    full_rect(pen, (54, 46, 50))
    for i in range(5):  # arches receding
        s = 1 - i * 0.16; cx = 960; w = 900 * s; top = 120 + i * 60; base = 900 - i * 40
        pen.poly(smooth([(cx - w / 2, base), (cx - w / 2, top + 200 * s), (cx, top), (cx + w / 2, top + 200 * s), (cx + w / 2, base)], 6) + [(cx + w / 2 + 50 * s, base), (cx + w / 2 + 50 * s, 0), (cx - w / 2 - 50 * s, 0), (cx - w / 2 - 50 * s, base)],
                 fill=mix((150, 130, 116), (90, 76, 76), i / 5), outline=INK, w=3)
    pen.poly([(760, 600), (1160, 600), (1160, 700), (760, 700)], fill=(220, 200, 160), outline=INK, w=3)  # altar
    pen.poly([(780, 560), (1140, 560), (1140, 600), (780, 600)], fill=(240, 236, 226), outline=INK, w=2)
    pen.ellipse(960, 400, 160, 160, fill=(255, 200, 120, 60), outline=None, w=0)
    for i in range(9):
        x = 790 + i * 42; candle(pen, x, 562, 0.9, t, i, glow=True)
    for side in (-1, 1):
        for j in range(3):
            x = 960 + side * (300 + j * 40); pen.ellipse(x, 690 + j * 10, 40, 22, fill=(190, 40, 40), outline=INK, w=2)
    pen.poly([(0, 700), (W, 700), (W, H), (0, H)], fill=(80, 64, 56), outline=None)
    for r in range(4):  # pews with people from behind
        y = 760 + r * 90
        for side in (-1, 1):
            x0 = 960 + side * 110; x1 = 960 + side * 900
            pen.poly([(x0, y), (x1, y), (x1, y + 40), (x0, y + 40)], fill=WOOD_D, outline=INK, w=3)
            for j in range(4):
                hx = lerp(x0, x1, 0.15 + j * 0.24); col = [(60, 50, 60), (80, 66, 56), (50, 56, 70), (90, 80, 70)][(j + r) % 4]
                pen.ellipse(hx, y - 40, 30, 34, fill=col, outline=INK, w=2)
                if (j + r) % 2 == 0: pen.poly([(hx - 32, y - 50), (hx + 32, y - 50), (hx + 26, y - 10), (hx - 26, y - 10)], fill=(240, 236, 226, 200), outline=None)
                pen.poly([(hx - 46, y), (hx - 40, y - 20), (hx + 40, y - 20), (hx + 46, y)], fill=col, outline=INK, w=2)


def church_exterior(pen, t):
    full_rect(pen, (60, 64, 100))
    vgrad(pen, 0, 700, (24, 30, 60), (60, 64, 100), 10)
    pen.poly([(0, 700), (W, 700), (W, 900), (0, 900)], fill=(70, 70, 100), outline=None)
    for i in range(30):
        rnd = random.Random(i); pen.ellipse(rnd.uniform(0, W), rnd.uniform(0, 400), 2, 2, fill=(250, 240, 200, 200), outline=None, w=0)
    cx = 960
    pen.poly([(cx - 380, 900), (cx + 380, 900), (cx + 380, 420), (cx - 380, 420)], fill=(170, 150, 140), outline=INK, w=5)
    pen.poly([(cx - 380, 420), (cx, 300), (cx + 380, 420)], fill=(160, 140, 130), outline=INK, w=5)
    for side in (-1, 1):
        tx = cx + side * 500
        pen.poly([(tx - 110, 900), (tx + 110, 900), (tx + 110, 260), (tx - 110, 260)], fill=(176, 156, 144), outline=INK, w=5)
        pen.poly([(tx - 80, 260), (tx + 80, 260), (tx + 80, 140), (tx - 80, 140)], fill=(186, 166, 150), outline=INK, w=4)
        pen.poly(smooth([(tx - 50, 140), (tx - 40, 90), (tx, 70), (tx + 40, 90), (tx + 50, 140)], 4), fill=(214, 186, 120), outline=INK, w=4)
        pen.line([(tx, 70), (tx, 30)], INK, 4); pen.line([(tx - 12, 46), (tx + 12, 46)], INK, 4)
        sw = math.sin(t * 4) * 10
        pen.poly(smooth([(tx - 45, 240), (tx - 45, 180), (tx, 160), (tx + 45, 180), (tx + 45, 240)], 4), fill=(40, 30, 30), outline=INK, w=3)
        pen.poly([(tx - 22 + sw, 230), (tx + 22 + sw, 230), (tx + 16 + sw, 190), (tx - 16 + sw, 190)], fill=GOLD, outline=INK, w=2)
    pen.poly(smooth([(cx - 120, 900), (cx - 120, 650), (cx, 560), (cx + 120, 650), (cx + 120, 900)], 6), fill=(255, 200, 120), outline=INK, w=5)
    pen.ellipse(cx, 700, 300, 260, fill=(255, 190, 110, 50), outline=None, w=0)
    pen.ellipse(cx, 470, 70, 70, fill=(240, 180, 110), outline=INK, w=4)
    for a in range(8): pen.line([(cx, 470), (cx + math.cos(a * math.pi / 4) * 66, 470 + math.sin(a * math.pi / 4) * 66)], INK, 2)
    pen.poly([(0, 900), (W, 900), (W, H), (0, H)], fill=(80, 76, 90), outline=None)


def kitchen(pen, t, radio=True):
    full_rect(pen, (226, 210, 180))
    pen.poly([(0, 0), (W, 0), (W, 380), (0, 380)], fill=(214, 196, 166), outline=None)
    for i in range(14):  # tiles band (talavera)
        x = i * 140
        pen.poly([(x, 380), (x + 140, 380), (x + 140, 520), (x, 520)], fill=(240, 236, 226), outline=INK, w=2)
        pen.ellipse(x + 70, 450, 34, 34, fill=None, outline=(60, 90, 150), w=6); pen.ellipse(x + 70, 450, 10, 10, fill=(214, 150, 60), outline=None, w=0)
    pen.poly([(1300, 520), (1900, 520), (1900, 820), (1300, 820)], fill=(150, 150, 150), outline=INK, w=5)  # stove
    for bx in (1420, 1620, 1800): pen.ellipse(bx, 540, 70, 16, fill=(60, 60, 60), outline=INK, w=3)
    pen.poly([(0, 820), (W, 820), (W, H), (0, H)], fill=(160, 110, 80), outline=None)
    for i in range(8): pen.line([(i * 280, 820), (i * 280 - 120, H)], (140, 96, 70), 3)
    pen.line([(80, 150), (700, 150)], WOOD_D, 14)  # shelf
    for j, col in enumerate([CLAY, (220, 220, 210), CLAY_D, (90, 120, 150)]):
        x = 140 + j * 120; pen.poly([(x - 36, 144), (x + 36, 144), (x + 28, 70), (x - 28, 70)], fill=col, outline=INK, w=3)
    if radio: radio_set(pen, 560, 144, 0.8, t)
    for j in range(5): pen.line([(900 + j * 70, 60), (900 + j * 70, 220)], INK, 2); clay_pot_hanging(pen, 900 + j * 70, 220, j)


def clay_pot_hanging(pen, x, y, j):
    r = 30 + (j % 3) * 8
    pen.ellipse(x, y + r, r, r * 0.9, fill=CLAY if j % 2 else CLAY_D, outline=INK, w=3)


def radio_set(pen, x, y, s, t, glow_on=True):
    """1950s tabletop tube radio, base centre (x, y)"""
    w, h = 300 * s, 200 * s
    pen.poly(smooth([(x - w / 2, y), (x - w / 2, y - h * 0.7), (x - w * 0.4, y - h), (x + w * 0.4, y - h), (x + w / 2, y - h * 0.7), (x + w / 2, y)], 4), fill=(130, 80, 48), outline=INK, w=4)
    pen.poly([(x - w * 0.42, y - h * 0.15), (x + w * 0.05, y - h * 0.15), (x + w * 0.05, y - h * 0.8), (x - w * 0.42, y - h * 0.8)], fill=(214, 190, 150), outline=INK, w=3)
    for i in range(6): pen.line([(x - w * 0.4, y - h * (0.22 + i * 0.1)), (x + w * 0.03, y - h * (0.22 + i * 0.1))], (150, 110, 80), 2)
    pen.ellipse(x + w * 0.25, y - h * 0.55, w * 0.15, w * 0.15, fill=(250, 220, 140) if glow_on else (200, 180, 140), outline=INK, w=3)
    if glow_on: pen.ellipse(x + w * 0.25, y - h * 0.55, w * 0.3, w * 0.3, fill=(255, 210, 120, 50), outline=None, w=0)
    pen.line([(x + w * 0.25, y - h * 0.55), (x + w * 0.25 + math.cos(t) * w * 0.1, y - h * 0.55 - math.sin(t) * w * 0.1)], INK, 3)
    for kx in (0.17, 0.33): pen.ellipse(x + w * kx, y - h * 0.18, w * 0.04, w * 0.04, fill=(60, 40, 30), outline=INK, w=2)


def notes(pen, x, y, t, n=4, spread=200, col=INK, seed=0):
    rnd = random.Random(seed)
    for i in range(n):
        ph = (t * 0.5 + i / n) % 1.0
        nx = x + math.sin(ph * 6 + i) * spread * 0.4 + (rnd.random() - 0.5) * spread; ny = y - ph * 260
        a = int(255 * math.sin(ph * math.pi))
        pen.ellipse(nx, ny, 12, 9, fill=col + (a,), outline=None, w=0)
        pen.line([(nx + 10, ny), (nx + 10, ny - 44)], col + (a,), 3)
        if i % 2: pen.line([(nx + 10, ny - 44), (nx + 30, ny - 34)], col + (a,), 4)


def tv_set(pen, x, y, s, t):
    pen.poly([(x - 160 * s, y), (x + 160 * s, y), (x + 160 * s, y - 260 * s), (x - 160 * s, y - 260 * s)], fill=(120, 80, 50), outline=INK, w=4)
    pen.poly(smooth([(x - 130 * s, y - 40 * s), (x + 60 * s, y - 40 * s), (x + 70 * s, y - 220 * s), (x - 140 * s, y - 220 * s)], 2), fill=(170, 180, 180), outline=INK, w=4)
    for i in range(10):
        yy = y - 50 * s - i * 17 * s; jitter = math.sin(t * 30 + i) * 4
        pen.line([(x - 120 * s + jitter, yy), (x + 50 * s + jitter, yy)], (200, 210, 210, 120), 2)
    for kx in (0.65, 0.65):
        pen.ellipse(x + 115 * s, y - 180 * s, 18 * s, 18 * s, fill=(60, 40, 30), outline=INK, w=2); pen.ellipse(x + 115 * s, y - 110 * s, 18 * s, 18 * s, fill=(60, 40, 30), outline=INK, w=2)
    pen.line([(x - 20 * s, y - 260 * s), (x - 90 * s, y - 380 * s)], INK, 3); pen.line([(x + 20 * s, y - 260 * s), (x + 90 * s, y - 380 * s)], INK, 3)


def clock(pen, x, y, r, hh, mm, chime=0.0):
    pen.ellipse(x, y, r + 16, r + 16, fill=WOOD, outline=INK, w=5)
    pen.ellipse(x, y, r, r, fill=(246, 240, 224), outline=INK, w=4)
    for i in range(12):
        a = i / 12 * 2 * math.pi; pen.line([(x + math.sin(a) * r * 0.82, y - math.cos(a) * r * 0.82), (x + math.sin(a) * r * 0.94, y - math.cos(a) * r * 0.94)], INK, 4)
    ah = (hh % 12 + mm / 60) / 12 * 2 * math.pi; am = mm / 60 * 2 * math.pi
    pen.line([(x, y), (x + math.sin(ah) * r * 0.5, y - math.cos(ah) * r * 0.5)], INK, 9)
    pen.line([(x, y), (x + math.sin(am) * r * 0.78, y - math.cos(am) * r * 0.78)], INK, 6)
    pen.ellipse(x, y, 10, 10, fill=INK, outline=None, w=0)
    if chime > 0:
        for k in range(3):
            rr = r + 30 + k * 30 + chime * 40; pen.ellipse(x, y, rr, rr, fill=None, outline=INK + (int(150 * (1 - chime)),), w=3)


# ---------------------------------------------------------------- food
def dish(pen, x, y, s, kind, t=0.0):
    pen.ellipse(x, y + 8 * s, 120 * s, 40 * s, fill=(60, 40, 30, 50), outline=None, w=0)
    pen.ellipse(x, y, 120 * s, 40 * s, fill=(240, 236, 226), outline=INK, w=3)
    pen.ellipse(x, y - 4 * s, 96 * s, 28 * s, fill=(250, 248, 240), outline=(200, 190, 170), w=2)
    rnd = random.Random(hash(kind) % 100)
    if kind == "bacalao":
        pen.ellipse(x, y - 10 * s, 80 * s, 22 * s, fill=(200, 70, 50), outline=INK, w=2)
        for i in range(6): pen.ellipse(x - 50 * s + i * 20 * s, y - 14 * s + (i % 2) * 6 * s, 8 * s, 6 * s, fill=(120, 150, 70), outline=None, w=0)
        for i in range(4): pen.ellipse(x - 40 * s + i * 26 * s, y - 20 * s, 12 * s, 7 * s, fill=(246, 240, 220), outline=INK, w=1.5)
    elif kind == "romeritos":
        pen.ellipse(x, y - 10 * s, 82 * s, 24 * s, fill=(90, 50, 40), outline=INK, w=2)
        for i in range(14): pen.line([(x - 60 * s + rnd.random() * 120 * s, y - 20 * s + rnd.random() * 16 * s)] * 1 + [(x - 50 * s + rnd.random() * 110 * s, y - 14 * s)], (80, 120, 60), 3)
        for i in range(3): pen.ellipse(x - 40 * s + i * 40 * s, y - 16 * s, 16 * s, 10 * s, fill=(214, 150, 80), outline=INK, w=1.5)
    elif kind == "ensalada":
        for i in range(16):
            c = [(150, 40, 70), (240, 236, 220), (236, 150, 50), (200, 150, 90)][i % 4]
            pen.ellipse(x - 70 * s + rnd.random() * 140 * s, y - 20 * s + rnd.random() * 20 * s, 11 * s, 8 * s, fill=c, outline=INK, w=1)
    elif kind == "bunuelos":
        for i in range(3):
            cx = x - 40 * s + i * 40 * s; pen.ellipse(cx, y - 14 * s - i * 6 * s, 50 * s, 20 * s, fill=(226, 180, 110), outline=INK, w=2)
            for b in range(5): pen.ellipse(cx - 30 * s + b * 15 * s, y - 16 * s - i * 6 * s, 4 * s, 3 * s, fill=(190, 130, 70), outline=None, w=0)
        drip = (t * 0.6) % 1
        pen.line([(x + 30 * s, y - 40 * s), (x + 30 * s, y - 40 * s + drip * 40 * s)], (170, 90, 40), 6 * s)
    elif kind == "pavo":
        pen.ellipse(x, y - 30 * s, 90 * s, 50 * s, fill=(186, 110, 60), outline=INK, w=3)
        pen.ellipse(x - 20 * s, y - 50 * s, 30 * s, 14 * s, fill=(220, 150, 90, 160), outline=None, w=0)
        for sx in (-1, 1): pen.line([(x + sx * 70 * s, y - 40 * s), (x + sx * 110 * s, y - 70 * s)], (160, 96, 56), 18 * s); pen.ellipse(x + sx * 112 * s, y - 72 * s, 10 * s, 10 * s, fill=(246, 240, 230), outline=INK, w=2)
    elif kind == "tamales":
        for i in range(5):
            cx = x - 60 * s + i * 30 * s
            pen.poly(smooth([(cx - 16 * s, y - 6 * s), (cx - 10 * s, y - 50 * s), (cx + 10 * s, y - 50 * s), (cx + 16 * s, y - 6 * s)], 3), fill=(224, 206, 150), outline=INK, w=2)
            pen.line([(cx - 12 * s, y - 26 * s), (cx + 12 * s, y - 26 * s)], (170, 150, 100), 2)
    elif kind == "dulces":
        for i in range(10):
            c = PICADO[i % len(PICADO)]; pen.ellipse(x - 60 * s + rnd.random() * 120 * s, y - 12 * s + rnd.random() * 10 * s, 10 * s, 7 * s, fill=c, outline=INK, w=1)


def fruit(pen, x, y, s, kind, rot_deg=0.0):
    if kind == "tejocote":
        pen.ellipse(x, y, 16 * s, 15 * s, fill=(236, 150, 50), outline=INK, w=2); pen.ellipse(x - 5 * s, y - 5 * s, 4 * s, 4 * s, fill=(255, 220, 160), outline=None, w=0)
    elif kind == "guayaba":
        pen.ellipse(x, y, 24 * s, 20 * s, fill=(210, 206, 110), outline=INK, w=2); pen.ellipse(x + 18 * s, y - 2 * s, 5 * s, 4 * s, fill=(110, 90, 50), outline=None, w=0)
    elif kind == "mandarina":
        pen.ellipse(x, y, 22 * s, 20 * s, fill=(240, 140, 40), outline=INK, w=2); pen.ellipse(x, y - 18 * s, 6 * s, 3 * s, fill=(90, 130, 60), outline=None, w=0)
    elif kind == "cacahuate":
        pen.poly(ell_pts(x - 8 * s, y, 12 * s, 9 * s, rot_deg) , fill=(214, 186, 140), outline=INK, w=1.5); pen.poly(ell_pts(x + 8 * s, y, 12 * s, 9 * s, rot_deg), fill=(214, 186, 140), outline=INK, w=1.5)
    elif kind == "jicama":
        pen.ellipse(x, y, 30 * s, 26 * s, fill=(196, 160, 110), outline=INK, w=2); pen.line([(x, y - 26 * s), (x + 4 * s, y - 38 * s)], (110, 90, 60), 3 * s)
    elif kind == "cana":
        a = math.radians(rot_deg + 70); dx, dy = math.cos(a) * 60 * s, math.sin(a) * 60 * s
        pen.line([(x - dx, y - dy), (x + dx, y + dy)], (150, 110, 70), 14 * s); pen.line([(x - dx, y - dy), (x + dx, y + dy)], INK, 1.2)
        for j in (-0.4, 0.2): pen.line([(x + dx * j - 6 * s, y + dy * j), (x + dx * j + 6 * s, y + dy * j)], INK, 2)
    elif kind == "dulce":
        pen.ellipse(x, y, 12 * s, 8 * s, fill=PICADO[int(abs(rot_deg)) % 6], outline=INK, w=1.5)
        pen.poly([(x - 12 * s, y), (x - 22 * s, y - 8 * s), (x - 22 * s, y + 8 * s)], fill=(240, 236, 226), outline=INK, w=1); pen.poly([(x + 12 * s, y), (x + 22 * s, y - 8 * s), (x + 22 * s, y + 8 * s)], fill=(240, 236, 226), outline=INK, w=1)


def ell_pts(cx, cy, rx, ry, ang=0.0, n=20):
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    return [(cx + rx * math.cos(tt) * ca - ry * math.sin(tt) * sa, cy + rx * math.cos(tt) * sa + ry * math.sin(tt) * ca) for tt in [i / n * 2 * math.pi for i in range(n)]]


def basket(pen, x, y, s, items, t=0.0, u=1.0):
    pen.poly([(x - 110 * s, y), (x + 110 * s, y), (x + 90 * s, y + 90 * s), (x - 90 * s, y + 90 * s)], fill=(176, 136, 84), outline=INK, w=3)
    for i in range(4): pen.line([(x - 104 * s + i * 4, y + 20 * s * i), (x + 104 * s - i * 4, y + 20 * s * i)], (140, 100, 60), 2)
    rnd = random.Random(len(items))
    n = int(12 * u)
    for i in range(n):
        fruit(pen, x - 80 * s + rnd.random() * 160 * s, y - 6 * s - rnd.random() * 26 * s, s, items[i % len(items)], rnd.random() * 90)


# ---------------------------------------------------------------- toys, kings, window, phone
def toy(pen, x, y, s, kind, t=0.0):
    if kind == "trompo":
        a = math.sin(t * 20) * 6
        pts = [rot(p, (x, y), a) for p in [(x, y), (x - 50 * s, y - 70 * s), (x - 40 * s, y - 100 * s), (x + 40 * s, y - 100 * s), (x + 50 * s, y - 70 * s)]]
        pen.poly(pts, fill=(200, 70, 60), outline=INK, w=3)
        for j in range(3): pen.line([rot((x - 46 * s, y - 75 * s + j * 8 * s), (x, y), a), rot((x + 46 * s, y - 75 * s + j * 8 * s), (x, y), a)], [AMAR, VERDE, AZUL][j], 4)
        pen.line([rot((x, y - 100 * s), (x, y), a), rot((x, y - 120 * s), (x, y), a)], WOOD_D, 8 * s)
        for k in range(3): pen.line([(x - 60 * s - k * 10, y - 40 * s), (x - 80 * s - k * 10, y - 50 * s)], INK, 2)
    elif kind == "balero":
        sw = math.sin(t * 3) * 20
        pen.line([(x, y - 140 * s), (x, y - 40 * s)], WOOD, 12 * s); pen.poly([(x - 30 * s, y - 140 * s), (x + 30 * s, y - 140 * s), (x + 20 * s, y - 180 * s), (x - 20 * s, y - 180 * s)], fill=WOOD, outline=INK, w=3)
        bx, by = x + 60 * s + sw, y - 60 * s
        pen.line([(x, y - 100 * s), (bx, by)], INK, 2)
        pen.ellipse(bx, by, 34 * s, 30 * s, fill=(190, 60, 60), outline=INK, w=3); pen.ellipse(bx, by - 30 * s, 10 * s, 5 * s, fill=(60, 30, 30), outline=None, w=0)
    elif kind == "yoyo":
        dy = (math.sin(t * 4) + 1) / 2 * 120 * s
        pen.line([(x, y - 220 * s), (x, y - 200 * s + dy)], INK, 2)
        pen.ellipse(x, y - 180 * s + dy, 40 * s, 40 * s, fill=(70, 120, 180), outline=INK, w=3); pen.ellipse(x, y - 180 * s + dy, 14 * s, 14 * s, fill=AMAR, outline=INK, w=2)
    elif kind == "carrito":
        dx = math.sin(t * 1.5) * 30
        car(pen, x + dx, y, 0.42 * s, (190, 60, 50))
        pen.line([(x + dx - 90 * s, y - 40 * s), (x + dx + 90 * s, y - 40 * s)], (240, 230, 200), 3)
    elif kind == "muneca":
        pen.poly(smooth([(x - 40 * s, y), (x - 30 * s, y - 100 * s), (x + 30 * s, y - 100 * s), (x + 40 * s, y)], 3), fill=(220, 90, 110), outline=INK, w=3)
        pen.ellipse(x, y - 130 * s, 30 * s, 32 * s, fill=(236, 210, 180), outline=INK, w=3)
        pen.ellipse(x - 10 * s, y - 134 * s, 4 * s, 4 * s, fill=INK, outline=None, w=0); pen.ellipse(x + 10 * s, y - 134 * s, 4 * s, 4 * s, fill=INK, outline=None, w=0)
        pen.ellipse(x - 14 * s, y - 120 * s, 6 * s, 4 * s, fill=(230, 120, 120), outline=None, w=0); pen.ellipse(x + 14 * s, y - 120 * s, 6 * s, 4 * s, fill=(230, 120, 120), outline=None, w=0)
        pen.poly([(x - 32 * s, y - 150 * s), (x + 32 * s, y - 150 * s), (x + 36 * s, y - 120 * s), (x + 26 * s, y - 160 * s), (x - 26 * s, y - 160 * s), (x - 36 * s, y - 120 * s)], fill=(60, 40, 30), outline=INK, w=2)
        for sx in (-1, 1): pen.line([(x + sx * 30 * s, y - 80 * s), (x + sx * 56 * s, y - 40 * s)], (236, 210, 180), 10 * s)


def king(pen, x, y, s, col, t=0.0, camel=True):
    bob = abs(math.sin(t * 2.5)) * 6 * s
    if camel:
        cc = (190, 150, 100)
        pen.ellipse(x, y - 120 * s - bob, 90 * s, 45 * s, fill=cc, outline=INK, w=3)
        pen.ellipse(x - 10 * s, y - 165 * s - bob, 36 * s, 30 * s, fill=cc, outline=INK, w=3)
        pen.line([(x + 80 * s, y - 130 * s - bob), (x + 120 * s, y - 210 * s - bob)], cc, 26 * s); pen.ellipse(x + 132 * s, y - 220 * s - bob, 26 * s, 16 * s, fill=cc, outline=INK, w=3)
        for lx, ph in ((-60, 0), (-30, 1.5), (40, 3), (70, 4.5)):
            sw = math.sin(t * 5 + ph) * 12 * s
            pen.line([(x + lx * s, y - 90 * s - bob), (x + lx * s + sw, y)], cc, 12 * s)
        yk = y - 190 * s - bob
    else:
        yk = y
    pen.poly(smooth([(x - 40 * s, yk), (x - 30 * s, yk - 90 * s), (x + 30 * s, yk - 90 * s), (x + 40 * s, yk)], 3), fill=col, outline=INK, w=3)
    pen.ellipse(x, yk - 110 * s, 22 * s, 24 * s, fill=(200, 160, 120), outline=INK, w=3)
    pen.poly([(x - 22 * s, yk - 128 * s), (x - 18 * s, yk - 154 * s), (x - 6 * s, yk - 138 * s), (x + 4 * s, yk - 158 * s), (x + 12 * s, yk - 138 * s), (x + 22 * s, yk - 154 * s), (x + 22 * s, yk - 128 * s)], fill=GOLD, outline=INK, w=2)


def night_window(pen, t, shoe=True, letter=True, toys=0.0, morning=False):
    full_rect(pen, (60, 60, 90) if not morning else (214, 200, 170))
    wx0, wy0, wx1, wy1 = 560, 120, 1360, 760
    sky = (34, 40, 76) if not morning else (200, 220, 236)
    pen.poly([(wx0, wy0), (wx1, wy0), (wx1, wy1), (wx0, wy1)], fill=sky, outline=INK, w=8)
    if not morning:
        pen.ellipse(1180, 260, 60, 60, fill=(246, 238, 206), outline=None, w=0); pen.ellipse(1200, 250, 52, 52, fill=sky, outline=None, w=0)
        for j in range(12):
            rnd = random.Random(j); tw = 0.5 + 0.5 * math.sin(t * 3 + j)
            pen.ellipse(rnd.uniform(wx0 + 30, wx1 - 30), rnd.uniform(wy0 + 30, wy0 + 400), 3 + tw * 2, 3 + tw * 2, fill=(250, 240, 200), outline=None, w=0)
    pen.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], INK, 8); pen.line([(wx0, (wy0 + wy1) / 2), (wx1, (wy0 + wy1) / 2)], INK, 8)
    pen.poly([(wx0 - 80, wy1), (wx1 + 80, wy1), (wx1 + 60, wy1 + 60), (wx0 - 60, wy1 + 60)], fill=WOOD, outline=INK, w=5)
    pen.poly([(0, wy1 + 60), (W, wy1 + 60), (W, H), (0, H)], fill=(120, 90, 66) if not morning else (170, 130, 96), outline=None)
    if not morning:
        pen.poly([(wx0, wy1 + 60), (wx1, wy1 + 60), (wx1 + 200, H), (wx0 - 100, H)], fill=(200, 210, 240, 40), outline=None)
    if shoe:
        sx, sy = 960, wy1 + 50
        pen.poly(smooth([(sx - 150, sy), (sx - 160, sy - 60), (sx - 90, sy - 90), (sx - 20, sy - 80), (sx + 60, sy - 50), (sx + 150, sy - 40), (sx + 160, sy)], 4), fill=(90, 56, 40), outline=INK, w=5)
        pen.ellipse(sx - 80, sy - 80, 60, 18, fill=(50, 30, 22), outline=INK, w=3)
        if letter:
            pen.poly([(sx - 120, sy - 90), (sx - 40, sy - 130), (sx - 10, sy - 80), (sx - 90, sy - 50)], fill=(246, 240, 224), outline=INK, w=3)
            for j in range(3): pen.line([(sx - 100 + j * 6, sy - 90 + j * 10), (sx - 40 + j * 6, sy - 118 + j * 10)], (110, 90, 140), 2)
    if toys > 0:
        for i, (k_, dx) in enumerate((("trompo", -420), ("balero", -260), ("carrito", 280), ("muneca", 440))):
            u = ease_out(clamp(toys * 1.6 - i * 0.2))
            if u > 0: toy(pen, 960 + dx, wy1 + 50, 0.9 * u, k_, t)


def phone_hand(pen, x, y, s, t, tap=0.0):
    pen.poly(smooth([(x - 130 * s, y + 300 * s), (x - 140 * s, y + 40 * s), (x + 140 * s, y + 40 * s), (x + 130 * s, y + 300 * s)], 3), fill=(200, 152, 110), outline=INK, w=4)
    pen.d.rounded_rectangle([(x - 110 * s) * SS, (y - 260 * s) * SS, (x + 110 * s) * SS, (y + 200 * s) * SS], radius=int(28 * s * SS), fill=(40, 40, 46, 255), outline=INK + (255,), width=int(4 * SS))
    pen.d.rounded_rectangle([(x - 95 * s) * SS, (y - 235 * s) * SS, (x + 95 * s) * SS, (y + 170 * s) * SS], radius=int(18 * s * SS), fill=(240, 240, 236, 255))
    gift_box(pen, x - 20 * s, y - 40 * s, 0.6 * s, ROSA)
    pen.d.rounded_rectangle([(x - 70 * s) * SS, (y + 60 * s) * SS, (x + 70 * s) * SS, (y + 120 * s) * SS], radius=int(20 * s * SS), fill=((60, 140, 90) if tap < 0.5 else (40, 100, 60)) + (255,))
    label(pen, (x, y + 90 * s), "COMPRAR", int(30 * s), 255, "georgiab.ttf", (250, 250, 250), 0)
    fx = x + 40 * s * (1 - tap); fy = y + 100 * s + 140 * s * (1 - tap)
    pen.poly(limb_pts([(fx + 120 * s, fy + 220 * s), (fx, fy)], [26 * s, 18 * s]), fill=(200, 152, 110), outline=INK, w=3.5)


def limb_pts(pts, ws):
    from people import limb
    return limb(pts, ws)


def comment_cards(pen, t, at, x0=420, y0=260, n=3):
    for i in range(n):
        u = prog(t, at + i * 0.45, at + i * 0.45 + 0.35)
        if u <= 0: continue
        s = back_out(u); x = x0 + i * 60; y = y0 + i * 220
        pen.d.rounded_rectangle([(x) * SS, (y - 80 * s) * SS, (x + 1080 * s) * SS, (y + 80 * s) * SS], radius=int(30 * SS), fill=(250, 248, 240, 255), outline=INK + (255,), width=int(4 * SS))
        pen.ellipse(x + 80 * s, y, 46 * s, 46 * s, fill=PICADO[i], outline=INK, w=3)
        pen.ellipse(x + 80 * s, y - 12 * s, 16 * s, 16 * s, fill=(250, 240, 220), outline=None, w=0)
        pen.ellipse(x + 80 * s, y + 26 * s, 28 * s, 14 * s, fill=(250, 240, 220), outline=None, w=0)
        for j, L in enumerate((0.75, 0.55)):
            pen.line([(x + 160 * s, y - 20 * s + j * 40 * s), (x + 160 * s + 820 * L * s, y - 20 * s + j * 40 * s)], (170, 160, 150), 14 * s)


def notebook(pen, x, y, w, h, rows, t, times, title=None):
    pen.poly([(x - w / 2 + 14, y - h / 2 + 18), (x + w / 2 + 14, y - h / 2 + 18), (x + w / 2 + 14, y + h / 2 + 18), (x - w / 2 + 14, y + h / 2 + 18)], fill=(60, 40, 30, 60), outline=None)
    pen.poly([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], fill=(248, 244, 230), outline=INK, w=4)
    for i in range(12): pen.line([(x - w / 2 + 10, y - h / 2 + 110 + i * 56), (x + w / 2 - 10, y - h / 2 + 110 + i * 56)], (150, 170, 200), 2)
    pen.line([(x - w / 2 + 110, y - h / 2), (x - w / 2 + 110, y + h / 2)], (220, 120, 120), 3)
    for i in range(8): pen.ellipse(x - w / 2 + 36, y - h / 2 + 60 + i * 90, 12, 12, fill=(214, 204, 186), outline=INK, w=2)
    if title: pen.text((x, y - h / 2 + 62), title, font("palab.ttf", 50), fill=(60, 60, 110))
    for i, (txt, at) in enumerate(zip(rows, times)):
        u = prog(t, at, at + 0.5)
        if u <= 0: continue
        yy = y - h / 2 + 150 + i * 112
        n = max(1, int(len(txt) * u))
        pen.text((x - w / 2 + 140, yy), txt[:n], font("palai.ttf", 50), fill=(50, 50, 100), anchor="lm")
        if u >= 1: check_mark(pen, x + w / 2 - 70, yy, prog(t, at + 0.5, at + 0.8), 0.9)
