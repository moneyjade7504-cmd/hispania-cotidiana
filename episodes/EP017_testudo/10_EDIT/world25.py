# -*- coding: utf-8 -*-
"""v5 environments for EP009 «Pavía 1525» (same warm ink look). Exterior plates are RGBA over stage.over_sky
(so every one also gets the 11 time-of-day versions, e.g. 'parque@fog', 'pavia@night'); interiors are RGB.
Walkable ground for actors: exteriors ~860-1040."""
import math, random
from PIL import Image
from ink import Pen, W, H, lerp, mix
from civil import OUT, shade
from castilla import PAL, ridge, tree, cloud
import detail as DT

BRICK = (178, 104, 74); BRICK_D = (140, 78, 56); STONE = (196, 184, 160); ROOF = (168, 84, 60); GRASS = (150, 150, 96); MUD = (120, 96, 68)


def _r(s): return random.Random(s)


def bricks(pen, x0, y0, x1, y1, col, seed=1, lw=2, bw=34, bh=14):
    r = _r(seed); row = 0; y = y0
    while y < y1:
        x = x0 - (bw / 2 if row % 2 else 0)
        while x < x1:
            if r.random() < 0.35:
                pen.poly([(max(x0, x), y), (min(x1, x + bw - 2), y), (min(x1, x + bw - 2), min(y1, y + bh - 2)), (max(x0, x), min(y1, y + bh - 2))],
                         fill=shade(col, r.uniform(0.86, 1.08)) + (150,), outline=None)
            x += bw
        pen.line([(x0, y), (x1, y)], shade(col, 0.78) + (120,), lw * 0.5); y += bh; row += 1


def tower(pen, x, base, w, h, col=BRICK, seed=0, lw=3, haze=0.0, roof=False, merlons=True):
    hz = lambda c: mix(c, (214, 222, 228), haze) if haze else c
    pen.poly([(x, base), (x + w, base), (x + w, base - h), (x, base - h)], fill=hz(col), outline=OUT, w=lw)
    pen.poly([(x + w, base), (x + w + w * 0.18, base - w * 0.06), (x + w + w * 0.18, base - h - w * 0.06), (x + w, base - h)], fill=hz(shade(col, 0.78)), outline=OUT, w=lw)
    if w > 30 and haze < 0.4: bricks(pen, x + lw, base - h + lw, x + w - lw, base - lw, hz(col), seed=seed, lw=lw, bw=max(14, w / 4), bh=max(7, w / 9))
    r = _r(seed)
    for k in range(int(h / (w * 1.4))):   # slit windows / putlog holes
        yy = base - h + w * 0.7 + k * w * 1.4
        if yy < base - w * 0.5: pen.poly([(x + w * 0.44, yy), (x + w * 0.56, yy), (x + w * 0.56, yy + w * 0.34), (x + w * 0.44, yy + w * 0.34)], fill=hz((60, 40, 34)), outline=None)
    if merlons:
        for k in range(4):
            mx = x + k * w / 3.4
            pen.poly([(mx, base - h), (mx + w * 0.18, base - h), (mx + w * 0.18, base - h - w * 0.22), (mx, base - h - w * 0.22)], fill=hz(col), outline=OUT, w=lw * 0.8)
    if roof:
        pen.poly([(x - w * 0.08, base - h), (x + w * 1.26, base - h - w * 0.06), (x + w * 0.56, base - h - w * 0.9)], fill=hz(ROOF), outline=OUT, w=lw)


def city_wall(pen, x0, x1, base, h, col=BRICK, seed=1, lw=3, haze=0.0, breach=None, gate=None):
    hz = lambda c: mix(c, (214, 222, 228), haze) if haze else c
    pen.poly([(x0, base), (x1, base), (x1, base - h), (x0, base - h)], fill=hz(col), outline=OUT, w=lw)
    pen.poly([(x0, base), (x1, base), (x1 + 10, base + h * 0.18), (x0 - 10, base + h * 0.18)], fill=hz(shade(col, 0.82)), outline=OUT, w=lw)   # talus
    if haze < 0.4: bricks(pen, x0 + lw, base - h + lw, x1 - lw, base - lw, hz(col), seed=seed, lw=lw, bw=max(14, h / 5), bh=max(6, h / 12))
    n = int((x1 - x0) / (h * 0.32))
    for k in range(n):
        mx = x0 + k * (x1 - x0) / n
        pen.poly([(mx, base - h), (mx + h * 0.16, base - h), (mx + h * 0.16, base - h - h * 0.14), (mx, base - h - h * 0.14)], fill=hz(col), outline=OUT, w=lw * 0.7)
    if gate:
        gx, gw = gate
        pen.poly([(gx - gw / 2, base), (gx - gw / 2, base - h * 0.5), (gx, base - h * 0.72), (gx + gw / 2, base - h * 0.5), (gx + gw / 2, base)], fill=hz((60, 44, 36)), outline=OUT, w=lw)
    if breach:
        bx, bw = breach; r = _r(seed + 9)
        pts = [(bx - bw / 2, base - h - h * 0.15)] + [(bx - bw / 2 + bw * u + r.uniform(-8, 8), base - h * (0.15 + 0.5 * math.sin(math.pi * u)) + r.uniform(-10, 10)) for u in (0.15, 0.35, 0.5, 0.65, 0.85)] + [(bx + bw / 2, base - h - h * 0.15)]
        pen.poly(pts, fill=(0, 0, 0, 0), outline=None)
        return pts
    return None


def _cut(img_pen, pts):
    """punch a transparent hole (sky shows through) — used for breaches in walls"""
    from PIL import ImageDraw
    from ink import SS
    m = Image.new("L", img_pen.img.size, 0); ImageDraw.Draw(m).polygon([(p[0] * SS, p[1] * SS) for p in pts], fill=255)
    a = img_pen.img.getchannel("A"); a.paste(0, mask=m); img_pen.img.putalpha(a)


def bare_tree(pen, x, base, s, seed=0, col=(96, 74, 56), lw=3, haze=0.0):
    r = _r(seed); c = mix(col, (214, 222, 228), haze) if haze else col
    def br(p, a, ln, w, d):
        q = (p[0] + math.sin(a) * ln, p[1] - math.cos(a) * ln)
        pen.line([p, q], c, w)
        if d > 0:
            for da in (-0.45, 0.35):
                br(q, a + da + r.uniform(-0.15, 0.15), ln * r.uniform(0.6, 0.78), w * 0.66, d - 1)
    br((x, base), r.uniform(-0.08, 0.08), s * 0.45, s * 0.07, 4)


def hedge(pen, x0, x1, base, h, seed=1, col=(92, 104, 64), lw=3):
    r = _r(seed); x = x0
    while x < x1:
        w_ = r.uniform(40, 80)
        pen.ellipse(x + w_ / 2, base - h * r.uniform(0.45, 0.6), w_ * 0.7, h * 0.55, fill=shade(col, r.uniform(0.85, 1.1)), outline=OUT, w=lw * 0.8)
        x += w_ * 0.7
    pen.poly([(x0, base - h * 0.4), (x1, base - h * 0.4), (x1, base), (x0, base)], fill=col, outline=None)
    for _ in range(int((x1 - x0) / 25)):
        xx = r.uniform(x0, x1); yy = base - r.uniform(0.1, 0.9) * h
        pen.line([(xx, yy), (xx + r.uniform(-12, 12), yy - 10)], shade(col, 0.7), 2)


def mud(pen, y0, seed=1, n=14):
    r = _r(seed)
    for _ in range(n):
        x = r.uniform(0, W); y = r.uniform(y0 + 20, H - 20); s = 20 + (y - y0) * 0.25
        pen.ellipse(x, y, s * 2.2, s * 0.32, fill=(96, 78, 58, 170), outline=None, w=0)
        pen.ellipse(x - s * 0.5, y - s * 0.06, s * 0.8, s * 0.08, fill=(190, 200, 210, 120), outline=None, w=0)   # puddle sheen


def pavilion(pen, x, base, s, col=(44, 72, 150), trim=(214, 172, 70), flag="fleur", lw=3, t=0.0, seed=0):
    """round campaign tent with a scalloped valance and a pennon"""
    pen.poly([(x - s, base), (x - s * 0.9, base - s * 0.9), (x, base - s * 1.6), (x + s * 0.9, base - s * 0.9), (x + s, base)], fill=(236, 230, 214), outline=OUT, w=lw)
    for k in range(6):   # stripes
        if k % 2: pen.poly([(x - s + k * s / 3, base), (x - s * 0.9 + k * s * 0.3, base - s * 0.9), (x, base - s * 1.6), (x - s * 0.9 + (k + 1) * s * 0.3, base - s * 0.9), (x - s + (k + 1) * s / 3, base)], fill=col, outline=None)
    pen.line([(x - s * 0.9, base - s * 0.9), (x, base - s * 1.6), (x + s * 0.9, base - s * 0.9)], OUT, lw)
    for k in range(9):
        xx = x - s * 0.9 + k * s * 0.2
        pen.ellipse(xx + s * 0.1, base - s * 0.9, s * 0.1, s * 0.08, fill=trim, outline=OUT, w=lw * 0.5)
    pen.poly([(x - s * 0.18, base), (x, base - s * 0.62), (x + s * 0.18, base)], fill=(60, 44, 36), outline=OUT, w=lw * 0.8)
    pen.line([(x, base - s * 1.6), (x, base - s * 2.1)], OUT, lw * 1.2)
    if flag == "fleur":
        pen.poly([(x, base - s * 2.1), (x + s * 0.5, base - s * 2.0), (x, base - s * 1.88)], fill=(44, 72, 150), outline=OUT, w=lw * 0.6)
    elif flag == "borgona":
        pen.poly([(x, base - s * 2.1), (x + s * 0.5, base - s * 2.0), (x, base - s * 1.88)], fill=(240, 234, 220), outline=OUT, w=lw * 0.6)
        pen.line([(x + s * 0.06, base - s * 2.08), (x + s * 0.3, base - s * 1.94)], (196, 36, 30), lw * 1.2)


def ridge_tent(pen, x, base, s, col=(214, 200, 170), lw=3):
    pen.poly([(x - s, base), (x - s * 0.7, base - s * 0.9), (x + s * 0.7, base - s * 0.9), (x + s, base)], fill=col, outline=OUT, w=lw)
    pen.poly([(x - s * 0.7, base - s * 0.9), (x - s * 0.5, base), (x - s, base)], fill=shade(col, 0.8), outline=OUT, w=lw)
    pen.line([(x - s * 0.7, base - s * 0.9), (x + s * 0.7, base - s * 0.9)], OUT, lw)


def gabion(pen, x, base, s, lw=2.5):
    pen.poly([(x - s * 0.5, base), (x - s * 0.55, base - s * 1.1), (x + s * 0.55, base - s * 1.1), (x + s * 0.5, base)], fill=(150, 120, 80), outline=OUT, w=lw)
    for k in range(5): pen.line([(x - s * 0.5, base - s * 0.2 * k), (x + s * 0.5, base - s * 0.2 * k - s * 0.05)], (110, 84, 56), lw * 0.7)
    pen.ellipse(x, base - s * 1.1, s * 0.55, s * 0.14, fill=(120, 96, 64), outline=OUT, w=lw)


# ------------------------------------------------------------------ plates
def pavia_plate(siege=False, city="pavia", today=False):
    """the walled city on the far bank of the Ticino: brick towers, churches, the covered bridge"""
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 600, 30, pal["far"], seed=901)
    DT.far_layer(pen, 640, pal["far"], seed=902)
    r = _r(903 if city == "pavia" else 913)
    # skyline: many tall square towers (Pavía 'città dalle cento torri') + domes
    for k in range(14 if city == "pavia" else 8):
        x = 260 + k * 105 + r.uniform(-30, 30); h = r.uniform(180, 330) if city == "pavia" else r.uniform(120, 200)
        tower(pen, x, 660, r.uniform(34, 46), h, col=mix(BRICK, (214, 222, 228), 0.2), seed=910 + k, lw=2.5, haze=0.25, merlons=r.random() < 0.6, roof=r.random() < 0.3)
    if city == "pavia":   # cathedral dome + church
        pen.ellipse(1240, 520, 90, 80, fill=mix((200, 190, 170), (214, 222, 228), 0.2), outline=OUT, w=3)
        pen.poly([(1150, 520), (1330, 520), (1330, 660), (1150, 660)], fill=mix(BRICK, (214, 222, 228), 0.2), outline=OUT, w=3)
        pen.line([(1240, 440), (1240, 410)], OUT, 4); pen.line([(1228, 422), (1252, 422)], OUT, 4)
    else:   # Milan: the white Duomo with spires under construction
        pen.poly([(820, 660), (1100, 660), (1100, 520), (960, 460), (820, 520)], fill=(232, 226, 214), outline=OUT, w=3)
        for k in range(9): pen.poly([(830 + k * 32, 530 - (k % 3) * 8), (838 + k * 32, 470 - (k % 3) * 14), (846 + k * 32, 530 - (k % 3) * 8)], fill=(236, 232, 222), outline=OUT, w=2)
    # houses roofs between towers
    for k in range(26):
        x = 200 + k * 62; pen.poly([(x, 660), (x + 70, 660), (x + 60, 640 - (k % 3) * 8), (x + 10, 640 - (k % 3) * 8)], fill=mix(ROOF, (214, 222, 228), 0.25), outline=OUT, w=2)
    brk = city_wall(pen, 120, 1800, 720, 90, col=BRICK, seed=920, lw=3, breach=(1460, 160) if siege else None, gate=(900, 70))
    for x in (120, 520, 1080, 1500, 1800): tower(pen, x - 30, 730, 70, 150, seed=930 + x, lw=3)
    if brk:   # breach: dark gap with rubble showing the city behind
        pen.poly(brk, fill=(96, 70, 56), outline=OUT, w=3)
        for k in range(12):
            rr = _r(960 + k); x = 1460 + rr.uniform(-90, 90); y = 720 + rr.uniform(-10, 20)
            pen.poly([(x - 16, y), (x - 8, y - 14), (x + 12, y - 12), (x + 18, y + 4)], fill=shade(BRICK, rr.uniform(0.8, 1.05)), outline=OUT, w=2)
    # the river Ticino + the covered bridge (Ponte Coperto)
    pen.poly([(-50, 740), (W + 50, 730), (W + 50, 820), (-50, 830)], fill=(110, 140, 150), outline=OUT, w=3)
    for k in range(18):
        rr = _r(940 + k); y = rr.uniform(750, 815); x = rr.uniform(0, W)
        pen.line([(x, y), (x + rr.uniform(40, 120), y)], (176, 200, 206), 2)
    if city == "pavia":
        bx0, bx1 = 180, 760
        pen.poly([(bx0, 760), (bx1, 750), (bx1, 730), (bx0, 740)], fill=(196, 184, 160), outline=OUT, w=3)
        for k in range(5):
            ax = bx0 + 40 + k * (bx1 - bx0 - 80) / 4
            pen.ellipse(ax, 790, 44, 30, fill=(90, 120, 130), outline=OUT, w=3)
            pen.poly([(ax - 14, 760), (ax + 14, 760), (ax + 16, 830), (ax - 16, 830)], fill=(196, 184, 160), outline=OUT, w=2.5)
        pen.poly([(bx0 - 10, 740), (bx1 + 10, 728), (bx1 + 10, 700), (bx0 - 10, 712)], fill=(176, 160, 136), outline=OUT, w=2.5)   # gallery
        pen.poly([(bx0 - 20, 714), (bx1 + 20, 702), (bx1, 686), (bx0, 698)], fill=ROOF, outline=OUT, w=2.5)
    # near bank: meadow (+ French siege works)
    pen.poly([(-50, 826), (W + 50, 816), (W + 50, H + 50), (-50, H + 50)], fill=GRASS, outline=None)
    DT.ground(pen, 830, GRASS, seed=950, kind="grass", density=0.7)
    if siege:
        for k in range(10): gabion(pen, 300 + k * 140, 900, 40, lw=2.5)
        pen.poly([(200, 900), (1700, 900), (1700, 920), (200, 920)], fill=(120, 96, 68), outline=OUT, w=2.5)
        for x in (1300, 1500, 1640): DT.smoke(pen, x, 690, s=1.4, seed=x)
    if today:
        pen.poly([(-50, 1000), (W + 50, 990), (W + 50, 1010), (-50, 1020)], fill=(170, 160, 140), outline=OUT, w=2)
    return pen.result()


def murallas_in_plate():
    """on top of Pavía's walls: parapet in the foreground, the French siege camp spread on the plain below"""
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 560, 30, pal["far"], seed=961); DT.far_layer(pen, 600, pal["far"], seed=962)
    pen.poly([(-50, 620), (W + 50, 610), (W + 50, 780), (-50, 790)], fill=mix(GRASS, (214, 222, 228), 0.25), outline=None)
    r = _r(963)
    for k in range(22):
        x = r.uniform(60, W - 60); y = r.uniform(640, 740); s = 12 + (y - 620) * 0.18
        pavilion(pen, x, y, s, col=r.choice([(44, 72, 150), (150, 40, 40), (214, 172, 70)]), lw=1.5)
    for k in range(4): DT.smoke(pen, 300 + k * 420, 680, s=1.0, seed=964 + k)
    # wall walk + parapet with merlons in the foreground
    pen.poly([(-50, 780), (W + 50, 780), (W + 50, H + 50), (-50, H + 50)], fill=(160, 140, 112), outline=OUT, w=3)
    bricks(pen, -50, 780, W + 50, 880, BRICK, seed=965, lw=3, bw=60, bh=24)
    pen.poly([(-50, 780), (W + 50, 780), (W + 50, 800), (-50, 800)], fill=BRICK_D, outline=OUT, w=3)
    for k in range(7):
        mx = -40 + k * 300
        pen.poly([(mx, 800), (mx + 170, 800), (mx + 170, 640), (mx, 640)], fill=BRICK, outline=OUT, w=4)
        bricks(pen, mx + 3, 643, mx + 167, 797, BRICK, seed=966 + k, lw=3, bw=48, bh=20)
    pen.poly([(-50, 980), (W + 50, 980), (W + 50, H + 50), (-50, H + 50)], fill=(150, 130, 102), outline=OUT, w=3)
    for k in range(30): pen.line([(k * 70, 982), (k * 70 + 10, H)], (120, 100, 78), 2)
    return pen.result()


def mirabello_wall_plate(breach=False, ruin=False, night=False):
    """the long brick wall of the Mirabello hunting park, woods behind (breach: gaps opened by the sappers)"""
    pal = PAL["day"]; pen = Pen()
    DT.far_layer(pen, 600, pal["far"], seed=971)
    r = _r(972)
    for k in range(16): tree(pen, r.uniform(0, W), 700, r.uniform(0.9, 1.4), col=(96, 108, 74), seed=973 + k)
    for k in range(8): bare_tree(pen, r.uniform(0, W), 720, r.uniform(260, 380), seed=980 + k)
    pts = city_wall(pen, -60, W + 60, 840, 220 if not ruin else 120, col=BRICK, seed=974, lw=4, breach=(1100, 230) if breach else None)
    if breach:   # the gap shows the park woods beyond
        pen.poly(pts, fill=(118, 128, 92), outline=OUT, w=4)
        pen.poly([(p[0], max(p[1], 700)) for p in pts], fill=(140, 142, 96), outline=None)
        for k in range(5): bare_tree(pen, 1000 + k * 50, 760, 160, seed=995 + k, lw=2)
        for k in range(16):   # rubble heap at the breach
            rr = _r(990 + k); x = 1100 + rr.uniform(-150, 150); y = 840 + rr.uniform(-20, 40)
            pen.poly([(x - 20, y), (x - 10, y - 18), (x + 16, y - 14), (x + 22, y + 4)], fill=shade(BRICK, rr.uniform(0.8, 1.05)), outline=OUT, w=2)
    if ruin:   # broken top line, ivy
        for k in range(30):
            rr = _r(1000 + k); x = rr.uniform(0, W)
            pen.ellipse(x, 720 + rr.uniform(0, 40), rr.uniform(20, 50), rr.uniform(14, 30), fill=(96, 118, 70), outline=OUT, w=2)
    g = MUD if not ruin else GRASS
    pen.poly([(-50, 840), (W + 50, 840), (W + 50, H + 50), (-50, H + 50)], fill=mix(g, GRASS, 0.5), outline=None)
    DT.ground(pen, 842, mix(g, GRASS, 0.5), seed=975, kind="grass", density=0.6)
    if ruin:
        pen.poly([(700, H + 50), (860, 850), (960, 850), (1250, H + 50)], fill=(196, 180, 150), outline=None)   # footpath
    return pen.result()


def parque_plate(dense=True):
    """inside the park: woods, rows of hedges (setos), boggy meadow — where the arquebusiers hid"""
    pal = PAL["day"]; pen = Pen()
    DT.far_layer(pen, 620, pal["far"], seed=1011)
    # Mirabello lodge far away
    tower(pen, 1500, 640, 60, 120, col=mix(BRICK, (214, 222, 228), 0.35), seed=1012, lw=2, haze=0.35)
    pen.poly([(1360, 640), (1500, 640), (1500, 570), (1360, 570)], fill=mix(BRICK, (214, 222, 228), 0.35), outline=OUT, w=2)
    r = _r(1013)
    for k in range(18): tree(pen, r.uniform(-40, W + 40), 680 + r.uniform(0, 30), r.uniform(0.8, 1.2), col=(100, 112, 80), seed=1014 + k)
    pen.poly([(-50, 690), (W + 50, 680), (W + 50, H + 50), (-50, H + 50)], fill=(138, 140, 92), outline=None)
    DT.ground(pen, 690, (138, 140, 92), seed=1015, kind="grass", density=0.8)
    hedge(pen, -40, 820, 790, 70, seed=1016); hedge(pen, 1080, W + 40, 780, 74, seed=1017)
    for k in range(6): bare_tree(pen, r.uniform(0, W), 820 + r.uniform(0, 40), r.uniform(300, 440), seed=1018 + k)
    mud(pen, 860, seed=1019, n=16)
    if dense: hedge(pen, -60, 380, H + 20, 150, seed=1020, col=(80, 92, 56)); hedge(pen, 1560, W + 60, H + 20, 160, seed=1021, col=(80, 92, 56))
    return pen.result()


def campo_plate(side="fr"):
    """siege camp: pavilions with pennons (French fleurs / Imperial Burgundy cross), gabions, cannon line"""
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 580, 40, pal["far"], seed=1031); DT.far_layer(pen, 620, pal["far"], seed=1032)
    g = (160, 150, 100)
    pen.poly([(-50, 640), (W + 50, 630), (W + 50, H + 50), (-50, H + 50)], fill=g, outline=None)
    DT.ground(pen, 640, g, seed=1033, kind="grass", density=0.6, ruts=True)
    r = _r(1034 if side == "fr" else 1044)
    for row in range(3):
        y = 680 + row * 60; s = 34 + row * 16
        for k in range(8 - row * 2):
            x = 120 + k * (1700 / (8 - row * 2)) + r.uniform(-30, 30)
            if side == "fr": pavilion(pen, x, y, s, col=r.choice([(44, 72, 150), (150, 40, 40), (214, 172, 70)]), flag="fleur", lw=2 + row * 0.5)
            else:
                (pavilion(pen, x, y, s, col=(176, 40, 36), trim=(240, 234, 220), flag="borgona", lw=2 + row * 0.5) if k % 3 == 0 else ridge_tent(pen, x, y, s * 0.8, lw=2 + row * 0.5))
    if side == "imp":
        for k in range(12): gabion(pen, 80 + k * 160, 860, 46)
        pen.poly([(-50, 870), (W + 50, 870), (W + 50, 900), (-50, 900)], fill=(110, 88, 62), outline=OUT, w=3)   # trench
    for k in range(3): DT.smoke(pen, 400 + k * 600, 650, s=1.0, seed=1035 + k)
    return pen.result()


def lujanes_plate(today=False):
    """Plaza de la Villa, Madrid: the Torre de los Lujanes (15th c.) with its horseshoe Mudéjar door"""
    pal = PAL["day"]; pen = Pen()
    for k in range(5):   # neighbouring houses
        x = -40 + k * 420 + (0 if k < 2 else 380)
        if 640 < x < 1300: continue
        pen.poly([(x, 860), (x + 380, 860), (x + 380, 480 + (k % 2) * 40), (x, 480 + (k % 2) * 40)], fill=(214, 196, 160), outline=OUT, w=3)
        pen.poly([(x - 10, 480 + (k % 2) * 40), (x + 390, 480 + (k % 2) * 40), (x + 360, 440 + (k % 2) * 40), (x + 20, 440 + (k % 2) * 40)], fill=ROOF, outline=OUT, w=3)
        for j in range(3):
            wx = x + 60 + j * 110; pen.poly([(wx, 600), (wx + 50, 600), (wx + 50, 680), (wx, 680)], fill=(70, 56, 48), outline=OUT, w=2.5)
            if today: pen.poly([(wx - 6, 680), (wx + 56, 680), (wx + 56, 690), (wx - 6, 690)], fill=(40, 40, 40), outline=None)
    # the tower: brick and flint, square, battlemented
    x0, x1, top = 780, 1140, 260
    pen.poly([(x0, 860), (x1, 860), (x1, top), (x0, top)], fill=(186, 140, 104), outline=OUT, w=4)
    bricks(pen, x0 + 4, top + 4, x1 - 4, 856, (186, 140, 104), seed=1051, lw=3, bw=44, bh=18)
    pen.poly([(x1, 860), (x1 + 70, 840), (x1 + 70, top - 20), (x1, top)], fill=(150, 112, 84), outline=OUT, w=4)
    for k in range(6):
        mx = x0 + k * 64; pen.poly([(mx, top), (mx + 34, top), (mx + 34, top - 40), (mx, top - 40)], fill=(186, 140, 104), outline=OUT, w=3)
    # horseshoe arch door with alfiz
    cx = 960
    pen.poly([(cx - 110, 860), (cx - 110, 600), (cx + 110, 600), (cx + 110, 860)], fill=(200, 160, 120), outline=OUT, w=3)
    pen.poly([(cx - 70, 860), (cx - 70, 720)] + [(cx + math.cos(a) * 80, 700 - math.sin(a) * 80) for a in [math.pi * (1.1 - i * 0.12) for i in range(11)]] + [(cx + 70, 720), (cx + 70, 860)], fill=(60, 40, 32), outline=OUT, w=3)
    for k in range(3):   # small Gothic windows
        wy = 420 + k * 0
        pen.poly([(860 + k * 100, 470), (890 + k * 100, 470), (890 + k * 100, 400), (875 + k * 100, 380), (860 + k * 100, 400)], fill=(60, 44, 36), outline=OUT, w=2.5)
    pen.poly([(-50, 860), (W + 50, 860), (W + 50, H + 50), (-50, H + 50)], fill=(176, 162, 136), outline=None)
    for k in range(60):
        rr = _r(1060 + k); pen.ellipse(rr.uniform(0, W), rr.uniform(880, H), rr.uniform(18, 34), rr.uniform(6, 12), fill=(156, 142, 118), outline=OUT, w=1.2)
    if today:
        for lx in (420, 1500):
            pen.line([(lx, 1000), (lx, 700)], (40, 40, 44), 7); pen.poly([(lx - 24, 700), (lx + 24, 700), (lx + 14, 660), (lx - 14, 660)], fill=(60, 60, 64), outline=OUT, w=2)
    return pen.result()


def bidasoa_plate():
    """the Bidasoa at the frontier: a pontoon anchored mid-river, the Pyrenees, one bank for each kingdom"""
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 520, 90, mix(pal["far"], (150, 170, 190), 0.3), seed=1071)
    ridge(pen, 600, 60, mix(pal["far"], (120, 140, 120), 0.3), seed=1072)
    pen.poly([(-50, 660), (W + 50, 650), (W + 50, 740), (-50, 750)], fill=(140, 150, 100), outline=OUT, w=2)   # far bank (France)
    r = _r(1073)
    for k in range(12): tree(pen, r.uniform(0, W), 690, r.uniform(0.6, 0.9), col=(96, 110, 74), seed=1074 + k)
    pen.poly([(-50, 740), (W + 50, 730), (W + 50, 900), (-50, 910)], fill=(104, 136, 150), outline=OUT, w=3)
    for k in range(30):
        rr = _r(1080 + k); y = rr.uniform(745, 895); x = rr.uniform(0, W)
        pen.line([(x, y), (x + rr.uniform(40, 140), y)], (170, 196, 206), 2)
    # pontoon (barge moored in mid-stream) — the exchange point
    pen.poly([(780, 800), (1140, 800), (1110, 840), (810, 840)], fill=(120, 84, 56), outline=OUT, w=3)
    pen.poly([(800, 800), (1120, 800), (1120, 700), (800, 700)], fill=(214, 196, 160), outline=OUT, w=3)
    pen.poly([(790, 700), (1130, 700), (960, 640)], fill=(150, 40, 40), outline=OUT, w=3)
    pen.line([(960, 640), (960, 600)], OUT, 4); pen.poly([(960, 600), (1010, 610), (960, 622)], fill=(240, 234, 220), outline=OUT, w=2)
    pen.poly([(-50, 900), (W + 50, 890), (W + 50, H + 50), (-50, H + 50)], fill=(150, 146, 96), outline=None)   # near bank (Spain)
    DT.ground(pen, 905, (150, 146, 96), seed=1090, kind="grass", density=0.5)
    return pen.result()


def mar_plate():
    """open sea with a war galley under oars (the king carried to Spain)"""
    pen = Pen()
    pen.poly([(-50, 640), (W + 50, 640), (W + 50, H + 50), (-50, H + 50)], fill=(80, 118, 140), outline=None)
    for k in range(70):
        rr = _r(1100 + k); y = rr.uniform(650, H); x = rr.uniform(0, W); s = 10 + (y - 640) * 0.12
        pen.line([(x, y), (x + s, y - s * 0.3), (x + s * 2, y)], (170, 200, 210), 2 + (y - 640) * 0.006)
    # galley (side): long low hull, lateen sails, oars
    x0, x1, wl = 420, 1500, 800
    pen.poly([(x0 - 80, wl - 60), (x0, wl), (x1, wl), (x1 + 70, wl - 50), (x1 + 160, wl - 70), (x1 + 40, wl - 70), (x0 - 40, wl - 80)], fill=(110, 70, 44), outline=OUT, w=4)
    pen.poly([(x0, wl - 70), (x1, wl - 70), (x1, wl - 90), (x0, wl - 90)], fill=(176, 40, 36), outline=OUT, w=3)
    for k in range(22):
        ox = x0 + 30 + k * (x1 - x0 - 60) / 21; pen.line([(ox, wl - 50), (ox - 40, wl + 60)], (140, 100, 64), 5)
    for mx, hgt in ((800, 380), (1180, 300)):
        pen.line([(mx, wl - 90), (mx, wl - 90 - hgt)], OUT, 8)
        pen.poly([(mx - hgt * 0.6, wl - 110), (mx + hgt * 0.5, wl - 90 - hgt * 1.05), (mx + hgt * 0.2, wl - 140)], fill=(236, 228, 206), outline=OUT, w=3)
        pen.line([(mx - hgt * 0.6, wl - 110), (mx + hgt * 0.5, wl - 90 - hgt * 1.05)], (120, 84, 56), 5)
    pen.poly([(x0 - 70, wl - 80), (x0 + 120, wl - 80), (x0 + 120, wl - 150), (x0 - 50, wl - 150)], fill=(150, 104, 64), outline=OUT, w=3)   # stern castle
    pen.poly([(x0 - 60, wl - 150), (x0 + 130, wl - 150), (x0 + 30, wl - 200)], fill=(214, 172, 70), outline=OUT, w=3)
    return pen.result()


def prision_plate():
    """room in the old alcázar of Madrid: thick walls, barred window with a shaft of light, canopy bed, table"""
    pen = Pen(); im = Image.new("RGB", (W, H), (120, 100, 84)); pen.img.paste(im.resize(pen.img.size))
    pen.poly([(-50, -50), (W + 50, -50), (W + 50, 800), (-50, 800)], fill=(150, 128, 106), outline=None)
    r = _r(1120)
    for k in range(40):   # big ashlar blocks
        x = (k % 8) * 260 - (130 if (k // 8) % 2 else 0); y = (k // 8) * 160
        pen.poly([(x + 4, y + 4), (x + 254, y + 4), (x + 254, y + 154), (x + 4, y + 154)], fill=shade((150, 128, 106), r.uniform(0.9, 1.06)), outline=shade((150, 128, 106), 0.75), w=3)
    pen.poly([(-50, 800), (W + 50, 800), (W + 50, H + 50), (-50, H + 50)], fill=(110, 84, 62), outline=OUT, w=3)
    for k in range(12): pen.line([(k * 180, 800), (k * 180 - 120, H)], (90, 68, 50), 3)
    wx, wy = 1300, 240
    pen.poly([(wx, wy), (wx + 220, wy), (wx + 220, wy + 300), (wx, wy + 300)], fill=(210, 226, 236), outline=OUT, w=5)
    for k in range(1, 5): pen.line([(wx + k * 44, wy), (wx + k * 44, wy + 300)], (50, 46, 46), 8)
    for k in range(1, 4): pen.line([(wx, wy + k * 75), (wx + 220, wy + k * 75)], (50, 46, 46), 6)
    pen.poly([(wx, wy + 300), (wx + 220, wy + 300), (wx - 260, 1000), (wx - 700, 1000)], fill=(255, 240, 200, 50), outline=None)   # light shaft
    # canopy bed
    pen.poly([(140, 800), (720, 800), (720, 700), (140, 700)], fill=(110, 40, 50), outline=OUT, w=4)
    pen.poly([(120, 700), (740, 700), (740, 660), (120, 660)], fill=(236, 228, 210), outline=OUT, w=3)
    for px in (130, 730): pen.line([(px, 820), (px, 300)], (96, 64, 42), 10)
    pen.poly([(110, 300), (750, 300), (750, 360), (110, 360)], fill=(110, 40, 50), outline=OUT, w=4)
    pen.poly([(110, 360), (190, 360), (170, 660), (130, 660)], fill=(130, 50, 60), outline=OUT, w=3)
    # small table + candle
    pen.poly([(980, 740), (1240, 740), (1240, 760), (980, 760)], fill=(120, 80, 50), outline=OUT, w=3)
    for lx in (1000, 1220): pen.line([(lx, 760), (lx, 900)], (110, 74, 48), 8)
    pen.poly([(1100, 740), (1116, 740), (1116, 690), (1100, 690)], fill=(240, 232, 210), outline=OUT, w=2)
    pen.ellipse(1108, 680, 7, 12, fill=(255, 210, 120), outline=None, w=0)
    return pen.result()


def tienda_plate():
    """inside a tent at night: canvas walls, a field table with candle, ink and paper (the king's letter)"""
    pen = Pen(); im = Image.new("RGB", (W, H), (70, 56, 50)); pen.img.paste(im.resize(pen.img.size))
    pen.poly([(-50, 900), (W / 2, 80), (W + 50, 900)], fill=(156, 128, 100), outline=OUT, w=4)
    for k in range(9): pen.line([(W / 2, 80), (k * 240 - 20, 900)], (130, 104, 80), 3)
    pen.line([(W / 2, 80), (W / 2, 900)], (96, 70, 48), 14)
    pen.poly([(-50, 860), (W + 50, 860), (W + 50, H + 50), (-50, H + 50)], fill=(90, 74, 56), outline=OUT, w=3)
    pen.poly([(700, 800), (1240, 800), (1240, 830), (700, 830)], fill=(120, 80, 50), outline=OUT, w=3)
    for lx in (720, 1220): pen.line([(lx, 830), (lx, 990)], (110, 74, 48), 9)
    pen.poly([(900, 790), (1060, 786), (1064, 800), (896, 804)], fill=(244, 238, 222), outline=OUT, w=2)
    pen.ellipse(1150, 790, 18, 10, fill=(40, 34, 34), outline=OUT, w=2)
    pen.poly([(1180, 800), (1196, 800), (1196, 740), (1180, 740)], fill=(240, 232, 210), outline=OUT, w=2)
    pen.ellipse(1188, 728, 8, 14, fill=(255, 210, 120), outline=None, w=0)
    return pen.result()


def sala_plate():
    """royal hall: tapestries, a long table with a document — Treaty of Madrid / the emperor's room"""
    pen = Pen(); im = Image.new("RGB", (W, H), (150, 120, 92)); pen.img.paste(im.resize(pen.img.size))
    pen.poly([(-50, -50), (W + 50, -50), (W + 50, 780), (-50, 780)], fill=(176, 150, 118), outline=None)
    for k in range(3):   # tapestries
        x = 160 + k * 600
        pen.poly([(x, 140), (x + 420, 140), (x + 420, 600), (x, 600)], fill=[(110, 40, 50), (60, 70, 110), (90, 100, 60)][k], outline=OUT, w=4)
        pen.poly([(x + 30, 170), (x + 390, 170), (x + 390, 570), (x + 30, 570)], fill=None, outline=(214, 172, 70), w=4)
        pen.ellipse(x + 210, 370, 90, 110, fill=None, outline=(214, 172, 70), w=3)
    pen.poly([(-50, 780), (W + 50, 780), (W + 50, H + 50), (-50, H + 50)], fill=(120, 90, 64), outline=OUT, w=3)
    for k in range(14): pen.line([(k * 150, 780), (k * 150 - 200, H)], (100, 74, 52), 3)
    pen.poly([(520, 820), (1400, 820), (1400, 860), (520, 860)], fill=(110, 30, 40), outline=OUT, w=3)
    pen.poly([(520, 860), (1400, 860), (1380, 980), (540, 980)], fill=(130, 40, 50), outline=OUT, w=3)
    pen.poly([(880, 806), (1040, 800), (1046, 820), (884, 826)], fill=(244, 238, 222), outline=OUT, w=2)
    pen.ellipse(1000, 822, 12, 8, fill=(176, 36, 30), outline=OUT, w=1.5)   # seal
    return pen.result()


def register(BG, plate, over_sky):
    BG["pavia"] = over_sky("day", "pavia_A", pavia_plate)
    BG["pavia_asedio"] = over_sky("day", "pavia_asedio_A", lambda: pavia_plate(siege=True))
    BG["milan"] = over_sky("day", "milan_A", lambda: pavia_plate(city="milan"))
    BG["pavia_hoy"] = over_sky("day", "pavia_hoy_A", lambda: pavia_plate(today=True))
    BG["murallas_pv"] = over_sky("day", "murallas_pv_A", murallas_in_plate)
    BG["mirabello"] = over_sky("day", "mirabello_A", mirabello_wall_plate)
    BG["mirabello_brecha"] = over_sky("day", "mirabello_brecha_A", lambda: mirabello_wall_plate(breach=True))
    BG["mirabello_hoy"] = over_sky("day", "mirabello_hoy_A", lambda: mirabello_wall_plate(ruin=True))
    BG["parque"] = over_sky("day", "parque_A", parque_plate)
    BG["parque_abierto"] = over_sky("day", "parque_abierto_A", lambda: parque_plate(dense=False))
    BG["campo_fr"] = over_sky("day", "campo_fr_A", lambda: campo_plate("fr"))
    BG["campo_imp"] = over_sky("day", "campo_imp_A", lambda: campo_plate("imp"))
    BG["lujanes"] = over_sky("day", "lujanes_A", lujanes_plate)
    BG["lujanes_hoy"] = over_sky("day", "lujanes_hoy_A", lambda: lujanes_plate(today=True))
    BG["bidasoa"] = over_sky("day", "bidasoa_A", bidasoa_plate)
    BG["mar"] = over_sky("day", "mar_A", mar_plate)
    BG["prision"] = lambda t: plate("prision", prision_plate)
    BG["tienda"] = lambda t: plate("tienda", tienda_plate)
    BG["sala"] = lambda t: plate("sala", sala_plate)
