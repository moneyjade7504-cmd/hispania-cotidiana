"""Illustrated map layers for EP001 (Constantinople / Golden Horn, April 1453).

Schematic geography from MAP_CONST1453_schematic.svg (not to scale), redrawn as an
antique-style illustrated map. Run with the kit venv:
    python make_maps.py            -> base.png, chain.png, fleet_bosphorus.png, fleet_horn.png, note_70.png
"""
import math
from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parent
S = 2; W, H = 1920 * S, 1080 * S
INK = (52, 40, 32); PARCH = (226, 205, 160); PARCH_HI = (238, 222, 184); CITY = (244, 232, 204)
SEA_TOP = (70, 112, 132); SEA_BOT = (44, 78, 102); WAVE = (122, 160, 172); RED = (162, 52, 44)
FONT_B = 'C:/Windows/Fonts/BOOKOSB.TTF'; FONT_I = 'C:/Windows/Fonts/BOOKOSBI.TTF'; FONT_R = 'C:/Windows/Fonts/BOOKOS.TTF'

NORTH = [(0, 0), (1320, 0), (1300, 120), (1260, 260), (1230, 360), (1140, 430), (980, 470), (820, 440), (640, 390), (420, 330), (200, 300), (0, 290)]
ASIA = [(1920, 0), (1920, 760), (1760, 700), (1640, 560), (1560, 360), (1520, 160), (1500, 0)]
CITYP = [(0, 420), (260, 400), (520, 450), (760, 520), (960, 560), (1120, 600), (1200, 680), (1120, 760), (900, 800), (620, 830), (320, 860), (0, 880)]


def chaikin(pts, n=3, closed=True):
    """Smooth a polygon; vertices on the frame edge stay exactly where they are."""
    edge = lambda p: p[0] <= 0 or p[0] >= 1920 or p[1] <= 0 or p[1] >= 1080
    for _ in range(n):
        out = []; m = len(pts)
        for i in range(m if closed else m - 1):
            a, b = pts[i], pts[(i + 1) % m]
            if edge(a):
                out.append(a)
            if not (edge(a) and edge(b)):
                out += [(.75 * a[0] + .25 * b[0], .75 * a[1] + .25 * b[1]), (.25 * a[0] + .75 * b[0], .25 * a[1] + .75 * b[1])]
        pts = out
    return pts


def sc(pts):
    return [(x * S, y * S) for x, y in pts]


def noise(h, w, scale, seed):
    rng = np.random.default_rng(seed)
    small = rng.random((max(2, h // scale), max(2, w // scale))).astype(np.float32)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC)


def font(path, px):
    return ImageFont.truetype(path, round(px * S))


def label(d, xy, text, size, fill, path=FONT_B, halo=None, anchor='mm', spacing=0, angle=0, img=None):
    f = font(path, size)
    if spacing:
        text = (' ' * spacing).join(text)
    if angle:
        tmp = Image.new('RGBA', (int(size * S * len(text)), int(size * S * 2.2)))
        td = ImageDraw.Draw(tmp)
        td.text((tmp.width / 2, tmp.height / 2), text, font=f, fill=fill, anchor='mm',
                stroke_width=round(4 * S) if halo else 0, stroke_fill=halo)
        tmp = tmp.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
        img.alpha_composite(tmp, (round(xy[0] * S - tmp.width / 2), round(xy[1] * S - tmp.height / 2)))
        return
    d.text((xy[0] * S, xy[1] * S), text, font=f, fill=fill, anchor=anchor,
           stroke_width=round(4 * S) if halo else 0, stroke_fill=halo)


def ship(d, x, y, s, flip=False, col=RED):
    """Small lateen-sailed galley icon centred at (x, y) in 1920-space."""
    k = -1 if flip else 1; X = lambda u: (x + k * u * s) * S; Y = lambda v: (y + v * s) * S
    hull = [(X(-1.1), Y(0)), (X(1.15), Y(0)), (X(.8), Y(.42)), (X(-.85), Y(.42))]
    d.polygon(hull, fill=(96, 58, 36), outline=INK, width=round(2.5 * S))
    for i in range(5):
        u = -.7 + i * .35; d.line([(X(u), Y(.42)), (X(u - .25 * k * 0 - .2), Y(.75))], fill=INK, width=round(1.5 * S))
    d.line([(X(.05), Y(0)), (X(.05), Y(-1.5))], fill=INK, width=round(2.5 * S))
    sail = [(X(.05), Y(-1.55)), (X(-1.0), Y(-.2)), (X(.75), Y(-.35))]
    d.polygon(sail, fill=(246, 238, 220), outline=INK, width=round(2.2 * S))
    d.polygon([(X(.05), Y(-1.55)), (X(.4), Y(-1.75)), (X(.1), Y(-1.35))], fill=col, outline=INK, width=round(1.5 * S))


def base():
    img = Image.new('RGBA', (W, H)); arr = np.zeros((H, W, 3), np.float32)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    arr[:] = np.array(SEA_TOP, np.float32) * (1 - yy) + np.array(SEA_BOT, np.float32) * yy
    n = noise(H, W, 90, 1)[..., None]; arr *= .94 + .1 * n
    land = Image.new('L', (W, H)); dl = ImageDraw.Draw(land)
    north, asia, city = sc(chaikin(NORTH)), sc(chaikin(ASIA)), sc(chaikin(CITYP))
    for poly in (north, asia, city):
        dl.polygon(poly, fill=255)
    lm = np.asarray(land) > 0
    # coastal ripple lines in the sea
    dist = cv2.distanceTransform((~lm).astype(np.uint8), cv2.DIST_L2, 5)
    for r, a in ((9, .55), (20, .38), (34, .24), (52, .14)):
        band = np.clip(1 - np.abs(dist - r * S) / (1.4 * S), 0, 1)[..., None]
        arr = arr * (1 - band * a) + np.array(WAVE, np.float32) * band * a
    # parchment land
    p = noise(H, W, 140, 2) * .6 + noise(H, W, 30, 3) * .4
    par = np.array(PARCH, np.float32) * (1 - p[..., None] * .35) + np.array(PARCH_HI, np.float32) * p[..., None] * .35
    cm = np.zeros((H, W), np.uint8); cv2.fillPoly(cm, [np.array(city, np.int32)], 1)
    par = np.where(cm[..., None] > 0, np.array(CITY, np.float32) * (.93 + .1 * noise(H, W, 60, 4)[..., None]), par)
    inner = cv2.distanceTransform(lm.astype(np.uint8), cv2.DIST_L2, 5)
    shade = np.clip(1 - inner / (26 * S), 0, 1)[..., None] * .22  # darker rim inside the coast
    par = par * (1 - shade)
    arr = np.where(lm[..., None], par, arr)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(img)
    # wave glyphs in open water
    rng = np.random.default_rng(7)
    for _ in range(140):
        x, y = rng.uniform(0, 1920), rng.uniform(0, 1080)
        if lm[int(y * S) % H, int(x * S) % W] or dist[int(y * S) % H, int(x * S) % W] < 70 * S:
            continue
        pts = [((x + u) * S, (y + 3 * math.sin(u / 5)) * S) for u in range(0, 22, 2)]
        d.line(pts, fill=WAVE + (150,), width=round(2 * S))
    # hills and trees on the northern and Asian shores
    for _ in range(260):
        x, y = rng.uniform(20, 1900), rng.uniform(20, 1060)
        ix, iy = int(x * S), int(y * S)
        if not lm[iy, ix] or cm[iy, ix] or inner[iy, ix] < 40 * S:
            continue
        if (x - 1080) ** 2 + (y - 400) ** 2 < 140 ** 2 or 330 < x < 1260 and y < 260:
            continue
        if rng.random() < .55:
            w_ = rng.uniform(26, 44)
            d.arc(((x - w_) * S, (y - w_ * .7) * S, (x + w_) * S, (y + w_ * .7) * S), 200, 340, fill=INK + (200,), width=round(2.2 * S))
            d.arc(((x - w_ * .6) * S, (y - w_ * .45) * S, (x + w_ * .2) * S, (y + w_ * .3) * S), 230, 320, fill=INK + (120,), width=round(1.5 * S))
        else:
            for dx in (-9, 0, 9):
                d.ellipse(((x + dx - 7) * S, (y - 14) * S, (x + dx + 7) * S, (y + 2) * S), fill=(96, 118, 72), outline=INK, width=round(1.5 * S))
    # coastlines
    for poly in (north, asia, city):
        d.line(poly + [poly[0]], fill=INK, width=round(4 * S), joint='curve')
    # city sea walls with towers (follow the peninsula coast, inset)
    cw = chaikin(CITYP); path = [q for q in cw if q[0] > 30]
    wall = []
    for (x, y) in path:
        cx, cy = 560, 640; v = (cx - x, cy - y); l = math.hypot(*v) or 1
        wall.append((x + v[0] / l * 14, y + v[1] / l * 14))
    d.line(sc(wall), fill=(120, 96, 72), width=round(6 * S), joint='curve')
    d.line(sc(wall), fill=INK, width=round(1.5 * S), joint='curve')
    for i in range(0, len(wall), 4):
        x, y = wall[i]; d.rectangle(((x - 5) * S, (y - 5) * S, (x + 5) * S, (y + 5) * S), fill=(150, 124, 96), outline=INK, width=round(1.5 * S))
    # Hagia Sophia glyph near the tip of the peninsula
    hx, hy = 960, 690
    d.rectangle(((hx - 26) * S, (hy - 6) * S, (hx + 26) * S, (hy + 16) * S), fill=(214, 160, 120), outline=INK, width=round(2 * S))
    d.chord(((hx - 20) * S, (hy - 26) * S, (hx + 20) * S, (hy + 14) * S), 180, 360, fill=(170, 176, 182), outline=INK, width=round(2 * S))
    # Galata tower
    gx, gy = 1080, 400
    d.rectangle(((gx - 11) * S, (gy - 30) * S, (gx + 11) * S, (gy + 14) * S), fill=(214, 196, 160), outline=INK, width=round(2 * S))
    d.polygon([((gx - 15) * S, (gy - 30) * S), (gx * S, (gy - 56) * S), ((gx + 15) * S, (gy - 30) * S)], fill=(150, 70, 52), outline=INK, width=round(2 * S))
    # compass rose
    cx, cy, r = 170, 975, 58
    d.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), outline=PARCH_HI + (220,), width=round(2 * S))
    for a, ln, col in ((0, 1, (226, 205, 160)), (90, .62, (200, 180, 140)), (180, .62, (200, 180, 140)), (270, .62, (200, 180, 140))):
        t = math.radians(a - 90); tip = (cx + math.cos(t) * r * ln * 1.05, cy + math.sin(t) * r * ln * 1.05)
        l1 = (cx + math.cos(t + 2.6) * 12, cy + math.sin(t + 2.6) * 12); l2 = (cx + math.cos(t - 2.6) * 12, cy + math.sin(t - 2.6) * 12)
        d.polygon(sc([tip, l1, (cx, cy), l2]), fill=col, outline=INK, width=round(1.5 * S))
    label(d, (cx, cy - r - 18), 'N', 26, PARCH_HI, halo=INK)
    # frame
    for k, w_ in ((10, 6), (22, 2)):
        d.rectangle((k * S, k * S, W - k * S, H - k * S), outline=INK, width=round(w_ * S))
    # labels
    label(d, (520, 655), 'CONSTANTINOPLA', 50, INK, halo=CITY + (255,), spacing=0)
    label(d, (560, 425), 'Cuerno de Oro', 34, (246, 236, 214), path=FONT_I, halo=(40, 66, 84))
    label(d, (1080, 470 - 120 + 30), '', 10, INK)
    label(d, (985, 345), 'Pera / Gálata', 32, INK, halo=PARCH_HI + (255,))
    label(d, (1450, 300), 'Bósforo', 36, (246, 236, 214), path=FONT_I, halo=(40, 66, 84), angle=78, img=img)
    label(d, (1450, 900), 'Mar de Mármara', 44, (246, 236, 214), path=FONT_I, halo=(40, 66, 84))
    label(d, (1720, 990), 'Esquema, no a escala', 22, (236, 226, 200), path=FONT_I, halo=(40, 66, 84))
    # title cartouche (top right, on the Asian shore)
    x0, y0, x1, y1 = 1560, 44, 1886, 136
    d.rounded_rectangle((x0 * S, y0 * S, x1 * S, y1 * S), radius=14 * S, fill=PARCH_HI + (255,), outline=INK, width=round(3 * S))
    d.rounded_rectangle(((x0 + 7) * S, (y0 + 7) * S, (x1 - 7) * S, (y1 - 7) * S), radius=10 * S, outline=INK, width=round(1.5 * S))
    label(d, ((x0 + x1) / 2, y0 + 36), 'Constantinopla', 30, INK)
    label(d, ((x0 + x1) / 2, y0 + 68), 'abril de 1453', 22, (110, 70, 50), path=FONT_I)
    return img


def overlay(draw_fn):
    img = Image.new('RGBA', (W, H)); draw_fn(img, ImageDraw.Draw(img)); return img


def chain(img, d):
    a, b = (1120, 604), (1110, 436); n = 15
    for i in range(n + 1):
        u = i / n; x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
        if i % 3 == 0:
            d.rounded_rectangle(((x - 15) * S, (y - 6) * S, (x + 15) * S, (y + 6) * S), radius=4 * S, fill=(150, 104, 62), outline=INK, width=round(2 * S))
        else:
            d.ellipse(((x - 5) * S, (y - 8) * S, (x + 5) * S, (y + 8) * S), outline=(70, 70, 74), width=round(3.5 * S))
    label(d, (1200, 520), 'cadena', 26, (246, 226, 214), path=FONT_I, halo=RED + (255,), anchor='lm')


def fleet(pts, flip=False):
    def f(img, d):
        for x, y, s in pts:
            ship(d, x, y, s, flip)
    return f


def note70(img, d):
    x0, y0, x1, y1 = 500, 205, 840, 261
    d.rounded_rectangle((x0 * S, y0 * S, x1 * S, y1 * S), radius=10 * S, fill=(52, 40, 32, 235))
    label(d, ((x0 + x1) / 2, (y0 + y1) / 2), 'unas 70 naves', 30, (246, 236, 214))


def save(img, name):
    img.resize((1920, 1080), Image.Resampling.LANCZOS).save(OUT / name)


if __name__ == '__main__':
    save(base(), 'base.png')
    save(overlay(chain), 'chain.png')
    save(overlay(fleet([(1360, 520, 18), (1410, 600, 18), (1330, 650, 18), (1450, 690, 15), (1300, 560, 14)], flip=True)), 'fleet_bosphorus.png')
    save(overlay(fleet([(760, 486, 17), (850, 500, 18), (950, 512, 17), (800, 512, 13), (900, 482, 13)])), "fleet_horn.png")
    save(overlay(note70), 'note_70.png')
    print('ok')
