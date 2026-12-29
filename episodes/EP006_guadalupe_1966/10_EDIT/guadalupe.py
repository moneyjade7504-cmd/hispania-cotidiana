# -*- coding: utf-8 -*-
"""EP006 «La Villa, 1966» — cast additions, places and props (code-drawn, style C)."""
import math, random
from navidad import *
from navidad import CAST, pose
from places2 import full_rect, vgrad, clock, notes, tv_set
from people import ell, limb

GOLD = (222, 176, 64); GOLD_D = (170, 124, 40); MANTO = (44, 112, 112); ROSE_D = (214, 132, 120); CANTERA = (196, 174, 146)
TEZONTLE = (150, 74, 62); AGAVE = (206, 178, 126)

# ---------------------------------------------------------------- cast
CAST["jd"] = dict(CAST["nino"]); CAST["jd"].update(
    body="shirt", top=MANTA, bottom=MANTA, legs_col=MANTA, poncho=None, scarf=None, scarf_cold=None, hat="palma", facial="painted",
    shoe=(150, 98, 58), huarache=True, ayate=AGAVE, socks=None, shorts=False)
CAST["maria"] = dict(CAST["nina"]); CAST["maria"].update(
    bottom=(40, 70, 130), long_skirt=True, skirt_bands=[(236, 226, 200), (200, 50, 60), (230, 180, 60)], embroidery=(200, 50, 70), bow=(214, 60, 120),
    shawl=(150, 50, 60), stripes=[(150, 50, 60), (230, 180, 60), (60, 120, 90), (150, 50, 60)], earrings=(214, 170, 60))
CAST["abuela_g"] = dict(CAST["abuela"]); CAST["abuela_g"].update(hat="rebozo", shawl=(78, 82, 104), headband=None, stripes=None)
CAST["peregrino"] = dict(CAST["vecino"]); CAST["peregrino"].update(sarape=[(110, 80, 60), (220, 200, 160), (60, 90, 120), (110, 80, 60)])
CAST["senora"] = dict(CAST["vecina"]); CAST["senora"].update(hat="rebozo", shawl=(110, 60, 70), flower=None)
CAST["fotografo"] = dict(CAST["vecino"]); CAST["fotografo"].update(body="jacket", top=(90, 84, 80), bottom=(60, 58, 60), legs_col=(60, 58, 60), hat="fedora", sarape=None)


# ---------------------------------------------------------------- sky + glows
def night_sky(pen, t, top=(18, 22, 46), bot=(58, 60, 96), horizon=H, seed=3, moon=(1560, 170)):
    vgrad(pen, 0, horizon, top, bot, 18)
    rnd = random.Random(seed)
    for i in range(70):
        x, y = rnd.uniform(0, W), rnd.uniform(0, horizon * 0.7); r = rnd.choice((1.2, 1.6, 2.2))
        a = int(140 + 110 * (0.5 + 0.5 * math.sin(t * rnd.uniform(1, 3) + i)))
        pen.ellipse(x, y, r, r, fill=(255, 250, 230, a), outline=None, w=0)
    if moon:
        mx, my = moon
        for rr, al in ((110, 20), (80, 30)): pen.ellipse(mx, my, rr, rr, fill=(255, 246, 210, al), outline=None, w=0)
        pen.ellipse(mx, my, 54, 54, fill=(250, 240, 206), outline=INK, w=3)
        pen.ellipse(mx + 22, my - 12, 50, 50, fill=top, outline=None, w=0)

def warm_glow(pen, x, y, r, a=70, col=WARM):
    for f, al in ((1.0, a // 3), (0.62, a // 2), (0.32, a)):
        pen.ellipse(x, y, r * f, r * f, fill=col + (al,), outline=None, w=0)


# ---------------------------------------------------------------- props
def veladora(pen, x, y, s=1.0, t=0.0, lit=True, seed=0, glow_=True):
    """tall glass votive with the Virgin's label; (x, y) = bottom centre"""
    w, h = 26 * s, 92 * s
    if lit and glow_: warm_glow(pen, x, y - h * 0.8, 150 * s, 80)
    pen.poly([(x - w, y), (x + w, y), (x + w, y - h), (x - w, y - h)], fill=(250, 240, 220), outline=INK, w=3 * max(0.6, s ** 0.5))
    pen.poly([(x - w, y - h * 0.18), (x + w, y - h * 0.18), (x + w, y - h * 0.74), (x - w, y - h * 0.74)], fill=(240, 228, 196), outline=INK, w=2 * max(0.6, s ** 0.5))
    mini_virgen(pen, x, y - h * 0.46, 0.17 * s)
    pen.poly([(x - w * 0.8, y - h * 0.98), (x - w * 0.55, y - h * 0.98), (x - w * 0.55, y - h * 0.08), (x - w * 0.8, y - h * 0.08)], fill=(255, 255, 255, 90), outline=None)
    if lit:
        rnd = random.Random(seed); fl = 1 + 0.18 * math.sin(t * 13 + seed) + 0.08 * math.sin(t * 29 + rnd.random() * 5)
        fx, fy = x + math.sin(t * 7 + seed) * 2 * s, y - h - 2 * s
        pen.poly(smooth([(fx - 7 * s, fy), (fx, fy - 30 * s * fl), (fx + 7 * s, fy), (fx, fy + 4 * s)], 4), fill=(255, 196, 80), outline=INK, w=2 * max(0.6, s ** 0.5))
        pen.poly(smooth([(fx - 3 * s, fy), (fx, fy - 14 * s * fl), (fx + 3 * s, fy)], 3), fill=(255, 246, 200), outline=None)


def mini_virgen(pen, x, y, s=1.0):
    """tiny silhouette of the image: gold mandorla, teal mantle, rose dress (for labels, banners, ayates)"""
    pen.poly(ell(x, y, 120 * s, 210 * s), fill=GOLD, outline=None)
    for i in range(16):
        a = i / 16 * 2 * math.pi
        pen.line([(x + math.cos(a) * 110 * s, y + math.sin(a) * 196 * s), (x + math.cos(a) * 140 * s, y + math.sin(a) * 240 * s)], GOLD_D, max(1, 10 * s))
    pen.poly(smooth([(x, y - 160 * s), (x + 70 * s, y - 100 * s), (x + 80 * s, y + 120 * s), (x + 40 * s, y + 170 * s), (x - 40 * s, y + 170 * s),
                     (x - 80 * s, y + 120 * s), (x - 70 * s, y - 100 * s)], 4), fill=MANTO, outline=None)
    pen.poly(smooth([(x - 26 * s, y - 70 * s), (x + 26 * s, y - 70 * s), (x + 34 * s, y + 150 * s), (x - 34 * s, y + 150 * s)], 3), fill=ROSE_D, outline=None)
    pen.ellipse(x, y - 110 * s, 26 * s, 30 * s, fill=(186, 140, 104), outline=None, w=0)
    pen.poly(smooth([(x - 60 * s, y + 170 * s), (x, y + 200 * s), (x + 60 * s, y + 170 * s), (x, y + 186 * s)], 3), fill=(40, 36, 40), outline=None)


def little_star(pen, x, y, r, col):
    pen.poly([(x + math.cos(a) * (r if q % 2 == 0 else r * 0.4), y + math.sin(a) * (r if q % 2 == 0 else r * 0.4))
              for q, a in enumerate([i / 10 * 2 * math.pi - math.pi / 2 for i in range(10)])], fill=col, outline=None)


def virgen(pen, cx, cy, s=1.0, frame=True, glow_=0.0, crack=0.0):
    """the image of Guadalupe, simplified and respectful: rays, mandorla, mantle with stars, joined hands, moon, angel.
    (cx, cy) = centre; full height ~ 760*s"""
    if glow_ > 0: warm_glow(pen, cx, cy, 520 * s, int(90 * glow_), (255, 220, 140))
    if frame:
        fw, fh = 300 * s, 400 * s
        pen.poly([(cx - fw - 30 * s, cy - fh - 30 * s), (cx + fw + 30 * s, cy - fh - 30 * s), (cx + fw + 30 * s, cy + fh + 30 * s), (cx - fw - 30 * s, cy + fh + 30 * s)], fill=GOLD, outline=INK, w=5 * s ** 0.5)
        pen.poly([(cx - fw, cy - fh), (cx + fw, cy - fh), (cx + fw, cy + fh), (cx - fw, cy + fh)], fill=(234, 222, 190), outline=INK, w=4 * s ** 0.5)
        for j in range(12):
            for (px, py) in ((cx - fw - 15 * s + (2 * fw + 30 * s) * j / 11, cy - fh - 15 * s), (cx - fw - 15 * s + (2 * fw + 30 * s) * j / 11, cy + fh + 15 * s)):
                pen.ellipse(px, py, 5 * s, 5 * s, fill=GOLD_D, outline=None, w=0)
    lw = max(1.5, 3.2 * s ** 0.5)
    # rays
    for i in range(40):
        a = i / 40 * 2 * math.pi; r0x, r0y = 170 * s, 330 * s; r1x, r1y = 250 * s, 390 * s
        p0 = (cx + math.cos(a) * r0x, cy + math.sin(a) * r0y); p1 = (cx + math.cos(a) * r1x, cy + math.sin(a) * r1y)
        if i % 2: pen.line([p0, p1], GOLD_D, 6 * s)
        else:
            mid = [(lerp(p0[0], p1[0], u) + math.sin(u * 9) * 5 * s * -math.sin(a), lerp(p0[1], p1[1], u) + math.sin(u * 9) * 5 * s * math.cos(a)) for u in (0, .25, .5, .75, 1)]
            pen.line(mid, GOLD, 5 * s)
    pen.poly(ell(cx, cy, 178 * s, 336 * s), fill=(246, 214, 120), outline=GOLD_D, w=lw)
    # mantle (behind), dress, mantle front edges
    top = cy - 250 * s
    pen.poly(smooth([(cx - 10 * s, top - 30 * s), (cx + 60 * s, top), (cx + 112 * s, top + 120 * s), (cx + 120 * s, cy + 150 * s), (cx + 80 * s, cy + 250 * s),
                     (cx - 80 * s, cy + 250 * s), (cx - 120 * s, cy + 150 * s), (cx - 104 * s, top + 120 * s), (cx - 60 * s, top)], 4), fill=MANTO, outline=INK, w=lw)
    pen.poly(smooth([(cx - 44 * s, top + 90 * s), (cx + 44 * s, top + 90 * s), (cx + 66 * s, cy + 238 * s), (cx - 66 * s, cy + 238 * s)], 3), fill=ROSE_D, outline=INK, w=lw)
    for j in range(7):  # gold flowers on the dress
        fx_ = cx + ((j % 3) - 1) * 30 * s; fy_ = top + 140 * s + j * 44 * s
        pen.ellipse(fx_, fy_, 7 * s, 7 * s, fill=GOLD, outline=None, w=0)
    pen.poly([(cx - 40 * s, cy - 20 * s), (cx + 40 * s, cy - 20 * s), (cx + 40 * s, cy - 6 * s), (cx - 40 * s, cy - 6 * s)], fill=(40, 36, 40), outline=None)
    for sg in (-1, 1):  # mantle front edges with gold border + stars
        edge = smooth([(cx + sg * 30 * s, top + 30 * s), (cx + sg * 70 * s, top + 120 * s), (cx + sg * 80 * s, cy + 140 * s), (cx + sg * 70 * s, cy + 246 * s),
                       (cx + sg * 118 * s, cy + 150 * s), (cx + sg * 106 * s, top + 120 * s), (cx + sg * 60 * s, top)], 4)
        pen.poly(edge, fill=MANTO, outline=INK, w=lw)
        pen.line([(cx + sg * 30 * s, top + 30 * s), (cx + sg * 70 * s, top + 120 * s), (cx + sg * 80 * s, cy + 140 * s), (cx + sg * 70 * s, cy + 246 * s)], GOLD, 5 * s)
        for j in range(5):
            sx = cx + sg * 96 * s; sy = top + 110 * s + j * 64 * s
            little_star(pen, sx, sy, 10 * s, GOLD)
    # head, veil and joined hands
    hx, hy = cx + 8 * s, top + 34 * s
    pen.poly(ell(hx, hy, 34 * s, 40 * s, -12), fill=(186, 140, 104), outline=INK, w=lw)
    pen.poly(smooth([(hx - 40 * s, hy + 6 * s), (hx - 34 * s, hy - 34 * s), (hx, hy - 48 * s), (hx + 36 * s, hy - 30 * s), (hx + 42 * s, hy + 10 * s), (hx + 30 * s, hy - 14 * s),
                     (hx, hy - 30 * s), (hx - 28 * s, hy - 14 * s)], 3), fill=(40, 30, 28), outline=None)
    for sg in (-1, 1): pen.line([(hx + sg * 12 * s - 4 * s, hy + 2 * s), (hx + sg * 12 * s + 4 * s, hy + 4 * s)], INK, 3 * s)
    pen.line([(hx - 6 * s, hy + 20 * s), (hx + 4 * s, hy + 21 * s)], (150, 70, 60), 3 * s)
    for sg in (-1, 1):
        pen.poly(smooth([(cx + 8 * s, top + 108 * s), (cx + 8 * s + sg * 13 * s, top + 128 * s), (cx + 8 * s + sg * 12 * s, top + 166 * s), (cx + 8 * s, top + 172 * s)], 3),
                 fill=(196, 150, 112), outline=INK, w=lw * 0.7)
    # crown-less: small cross brooch
    pen.ellipse(cx + 2 * s, top + 92 * s, 6 * s, 6 * s, fill=GOLD, outline=INK, w=1.5 * s)
    # moon + angel
    my = cy + 260 * s
    pen.poly(smooth([(cx - 110 * s, my - 14 * s), (cx, my + 34 * s), (cx + 110 * s, my - 14 * s), (cx + 90 * s, my + 10 * s), (cx, my + 54 * s), (cx - 90 * s, my + 10 * s)], 4), fill=(40, 36, 44), outline=INK, w=lw)
    ax, ay = cx, my + 70 * s
    for sg, cols in ((-1, [(60, 130, 80), (240, 236, 226), (190, 50, 50)]), (1, [(190, 50, 50), (240, 236, 226), (60, 130, 80)])):
        for j, c in enumerate(cols):
            pen.poly(smooth([(ax + sg * 20 * s, ay - 4 * s + j * 6 * s), (ax + sg * (110 - j * 16) * s, ay - (40 - j * 8) * s), (ax + sg * (100 - j * 20) * s, ay + (4 + j * 6) * s)], 3), fill=c, outline=INK, w=lw * 0.7)
    pen.ellipse(ax, ay, 22 * s, 22 * s, fill=(196, 150, 112), outline=INK, w=lw * 0.8)
    pen.poly(smooth([(ax - 22 * s, ay - 2 * s), (ax - 18 * s, ay - 18 * s), (ax, ay - 24 * s), (ax + 18 * s, ay - 18 * s), (ax + 22 * s, ay - 2 * s), (ax, ay - 12 * s)], 3), fill=(40, 30, 28), outline=None)
    if frame:  # glass
        fw, fh = 300 * s, 400 * s
        pen.poly([(cx - fw + 30 * s, cy - fh), (cx - fw + 150 * s, cy - fh), (cx - fw + 30 * s, cy - fh + 260 * s)], fill=(255, 255, 255, 40), outline=None)


def ramo(pen, x, y, s=1.0, t=0.0, kind="rosas", seed=1, sway=True):
    """bouquet in a paper cone; (x, y) = bottom tip of the cone. returns flower centre"""
    rnd = random.Random(seed); sw = math.sin(t * 2.4 + seed) * 4 * s if sway else 0
    c = (x + sw, y - 170 * s)
    for i in range(9):  # leaves
        a = math.radians(-90 + rnd.uniform(-70, 70)); L = rnd.uniform(70, 110) * s
        p = (c[0] + math.cos(a) * L, c[1] + math.sin(a) * L * 0.8)
        pen.poly(smooth([c, (lerp(c[0], p[0], 0.5) + 12 * s, lerp(c[1], p[1], 0.5)), p, (lerp(c[0], p[0], 0.5) - 12 * s, lerp(c[1], p[1], 0.5))], 3), fill=(78, 128, 70), outline=INK, w=2.2 * s ** 0.5)
    cols = {"rosas": [(200, 40, 56), (214, 70, 90), (236, 226, 214)], "nardos": [(246, 242, 232), (236, 230, 214)], "mix": [(200, 40, 56), (246, 220, 120), (236, 236, 226), (214, 90, 140)]}[kind]
    for i in range(11):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0, 62) * s
        fx, fy = c[0] + math.cos(a) * r, c[1] + math.sin(a) * r * 0.75 - 20 * s
        col = rnd.choice(cols); rr = rnd.uniform(20, 27) * s
        pen.ellipse(fx, fy, rr, rr, fill=col, outline=INK, w=2.2 * s ** 0.5)
        pen.line(smooth([(fx - rr * 0.5, fy), (fx, fy - rr * 0.45), (fx + rr * 0.45, fy + rr * 0.1), (fx, fy + rr * 0.35)], 4), shade(col, 0.7), 2 * s)
    pen.poly([(x - 70 * s + sw * 0.5, y - 190 * s), (x + 70 * s + sw * 0.5, y - 190 * s), (x + 8 * s, y), (x - 8 * s, y)], fill=(240, 232, 214), outline=INK, w=3 * s ** 0.5)
    pen.line([(x - 40 * s + sw * 0.4, y - 150 * s), (x + 4 * s, y - 20 * s)], (210, 200, 180), 2 * s)
    return c


def dinamita(pen, x, y, s=1.0, t=0.0, spark=True):
    for j in (-1, 0, 1):
        cx = x + j * 30 * s
        pen.poly([(cx - 14 * s, y - 90 * s), (cx + 14 * s, y - 90 * s), (cx + 14 * s, y + 60 * s), (cx - 14 * s, y + 60 * s)], fill=(186, 50, 44), outline=INK, w=3 * s ** 0.5)
        pen.ellipse(cx, y - 90 * s, 14 * s, 5 * s, fill=(150, 36, 34), outline=INK, w=2 * s ** 0.5)
    pen.poly([(x - 48 * s, y - 10 * s), (x + 48 * s, y - 10 * s), (x + 48 * s, y + 10 * s), (x - 48 * s, y + 10 * s)], fill=(60, 50, 40), outline=INK, w=2 * s ** 0.5)
    fz = smooth([(x, y - 92 * s), (x + 14 * s, y - 130 * s), (x - 6 * s, y - 160 * s), (x + 20 * s, y - 190 * s)], 6)
    pen.line(fz, (60, 50, 40), 4 * s)
    if spark:
        e = fz[-1]
        for i in range(8):
            a = i / 8 * 2 * math.pi + t * 9; L = (18 + 10 * math.sin(t * 30 + i)) * s
            pen.line([e, (e[0] + math.cos(a) * L, e[1] + math.sin(a) * L)], (255, 200, 60), 3 * s)
        pen.ellipse(e[0], e[1], 7 * s, 7 * s, fill=(255, 240, 180), outline=None, w=0)


def tear_calendar(pen, cx, cy, day, month, year, s=1.0, flip=0.0, nxt=None, red=False):
    """tear-off day calendar"""
    w, h = 230 * s, 300 * s
    pen.poly([(cx - w - 10 * s, cy - h - 10 * s), (cx + w + 10 * s, cy - h - 10 * s), (cx + w + 10 * s, cy + h + 14 * s), (cx - w - 10 * s, cy + h + 14 * s)], fill=(60, 40, 30, 60), outline=None)
    def page(d, m, y, col):
        pen.poly([(cx - w, cy - h + 70 * s), (cx + w, cy - h + 70 * s), (cx + w, cy + h), (cx - w, cy + h)], fill=(248, 242, 228), outline=INK, w=4)
        label(pen, (cx, cy - h + 130 * s), m.upper(), int(46 * s), 255, "georgiab.ttf", col, 0)
        label(pen, (cx, cy + 30 * s), str(d), int(230 * s), 255, "palab.ttf", col, 0)
        label(pen, (cx, cy + h - 50 * s), str(y), int(44 * s), 255, "georgiab.ttf", INK_SOFT, 0)
    if nxt and flip > 0: page(*nxt, (170, 40, 40))
    if flip < 1:
        pen_ = pen
        if flip <= 0: page(day, month, year, (170, 40, 40) if red else INK)
        else:  # page lifting up
            lift = ease_in(flip); yy = cy - h + 70 * s
            bot = lerp(cy + h, yy - 260 * s, lift)
            pen.poly([(cx - w, yy), (cx + w, yy), (cx + w + 40 * s * lift, bot), (cx - w + 20 * s * lift, bot)], fill=(236, 230, 214), outline=INK, w=4)
    pen.poly([(cx - w, cy - h), (cx + w, cy - h), (cx + w, cy - h + 70 * s), (cx - w, cy - h + 70 * s)], fill=(150, 46, 40), outline=INK, w=4)
    for j in range(6): pen.ellipse(cx - w + 40 * s + j * (2 * w - 80 * s) / 5, cy - h + 35 * s, 9 * s, 9 * s, fill=(40, 30, 26), outline=None, w=0)


# ---------------------------------------------------------------- the old Basílica (1709), simplified
def _tower(pen, x, by, s, col, dark, lit, h0=420, tw=130):
    """baroque corner tower: square base, octagonal belfry, little tiled dome + lantern + cross"""
    pen.poly([(x - tw / 2 * s, by), (x + tw / 2 * s, by), (x + tw / 2 * s, by - h0 * s), (x - tw / 2 * s, by - h0 * s)], fill=col, outline=INK, w=4)
    y1 = by - h0 * s
    pen.poly([(x - tw / 2 * s - 8 * s, y1), (x + tw / 2 * s + 8 * s, y1), (x + tw / 2 * s + 8 * s, y1 - 16 * s), (x - tw / 2 * s - 8 * s, y1 - 16 * s)], fill=shade(col, 1.08), outline=INK, w=3)
    bw = tw * 0.42; y2 = y1 - 16 * s; y3 = y2 - 140 * s
    pen.poly([(x - bw * s, y2), (x + bw * s, y2), (x + bw * s, y3), (x - bw * s, y3)], fill=col, outline=INK, w=3.5)
    pen.poly([(x - bw * 0.5 * s, y2), (x - bw * s, y2), (x - bw * s, y3), (x - bw * 0.5 * s, y3)], fill=shade(col, 0.86), outline=None)
    pen.poly(smooth([(x - 18 * s, y2 - 18 * s), (x - 18 * s, y3 + 60 * s), (x, y3 + 34 * s), (x + 18 * s, y3 + 60 * s), (x + 18 * s, y2 - 18 * s)], 3),
             fill=(255, 210, 120) if lit else dark, outline=INK, w=2.5)
    if lit: pen.ellipse(x, y3 + 70 * s, 6 * s, 9 * s, fill=(120, 80, 40), outline=INK, w=1.5)  # bell
    pen.poly([(x - bw * s - 6 * s, y3), (x + bw * s + 6 * s, y3), (x + bw * s + 6 * s, y3 - 12 * s), (x - bw * s - 6 * s, y3 - 12 * s)], fill=shade(col, 1.08), outline=INK, w=3)
    dt = y3 - 12 * s
    dome = smooth([(x - bw * s, dt), (x - bw * 0.9 * s, dt - 50 * s), (x, dt - 80 * s), (x + bw * 0.9 * s, dt - 50 * s), (x + bw * s, dt)], 5)
    pen.poly(dome, fill=(214, 176, 70), outline=INK, w=3)
    for j in (-0.5, 0, 0.5): pen.line([(x + j * bw * s, dt), (x + j * bw * 0.5 * s, dt - 74 * s)], (60, 110, 120), 2.5 * s)
    pen.poly([(x - 9 * s, dt - 78 * s), (x + 9 * s, dt - 78 * s), (x + 9 * s, dt - 108 * s), (x - 9 * s, dt - 108 * s)], fill=col, outline=INK, w=2.5)
    pen.line([(x, dt - 108 * s), (x, dt - 150 * s)], INK, 4 * s); pen.line([(x - 12 * s, dt - 136 * s), (x + 12 * s, dt - 136 * s)], INK, 4 * s)
    return dt - 150 * s


def basilica(pen, cx, by, s=1.0, mode="night", lit=1.0, sink=0.0, t=0.0):
    """Antigua Basílica de Guadalupe. (cx, by) = base centre; ~1100*s wide, ~900*s tall.
    sink: tilts it a little (the soft ground)."""
    night = mode == "night"
    tn = (40, 46, 84)
    col = mix(CANTERA, tn, 0.42) if night else CANTERA
    tez = mix(TEZONTLE, tn, 0.42) if night else TEZONTLE
    dark = (30, 30, 50)
    # rear towers + dome (behind)
    for sg in (-1, 1): _tower(pen, cx + sg * 300 * s, by - 40 * s, s * 0.86, shade(col, 0.84), dark, False)
    # central dome on a drum
    dy = by - 470 * s
    pen.poly([(cx - 150 * s, dy + 60 * s), (cx + 150 * s, dy + 60 * s), (cx + 150 * s, dy - 90 * s), (cx - 150 * s, dy - 90 * s)], fill=shade(col, 0.92), outline=INK, w=4)
    for j in range(-2, 3):
        wx = cx + j * 56 * s
        pen.poly(smooth([(wx - 14 * s, dy + 30 * s), (wx - 14 * s, dy - 40 * s), (wx, dy - 58 * s), (wx + 14 * s, dy - 40 * s), (wx + 14 * s, dy + 30 * s)], 3),
                 fill=(255, 206, 120) if (night and lit > 0.5) else dark, outline=INK, w=2.5)
    dt = dy - 90 * s
    dome = smooth([(cx - 160 * s, dt), (cx - 150 * s, dt - 100 * s), (cx - 80 * s, dt - 170 * s), (cx, dt - 188 * s), (cx + 80 * s, dt - 170 * s), (cx + 150 * s, dt - 100 * s), (cx + 160 * s, dt)], 6)
    tile = mix((222, 178, 70), tn, 0.35) if night else (222, 178, 70)
    pen.poly(dome, fill=tile, outline=INK, w=4)
    for j in range(-3, 4):
        pen.line(smooth([(cx + j * 44 * s, dt), (cx + j * 34 * s, dt - 100 * s), (cx + j * 12 * s, dt - 180 * s)], 4), mix((50, 110, 130), tn, 0.3), 4 * s)
    for k_ in (0.35, 0.65):
        yy = dt - 188 * s * k_
        pen.line(smooth([(cx - 160 * s * (1 - k_ * 0.6), yy), (cx, yy - 10 * s), (cx + 160 * s * (1 - k_ * 0.6), yy)], 4), mix((50, 110, 130), tn, 0.3), 3 * s)
    lt = dt - 186 * s
    pen.poly([(cx - 26 * s, lt), (cx + 26 * s, lt), (cx + 26 * s, lt - 60 * s), (cx - 26 * s, lt - 60 * s)], fill=col, outline=INK, w=3)
    pen.poly(smooth([(cx - 30 * s, lt - 60 * s), (cx, lt - 96 * s), (cx + 30 * s, lt - 60 * s)], 3), fill=tile, outline=INK, w=3)
    pen.line([(cx, lt - 96 * s), (cx, lt - 160 * s)], INK, 5 * s); pen.line([(cx - 18 * s, lt - 138 * s), (cx + 18 * s, lt - 138 * s)], INK, 5 * s)
    # main facade
    fw, fh = 340 * s, 430 * s
    pen.poly([(cx - fw, by), (cx + fw, by), (cx + fw, by - fh), (cx - fw, by - fh)], fill=tez, outline=INK, w=5)
    for sg in (-1, 1):  # cantera bands framing the tezontle
        for x0 in (fw - 30 * s, 150 * s):
            pen.poly([(cx + sg * x0, by), (cx + sg * (x0 + 30 * s), by), (cx + sg * (x0 + 30 * s), by - fh), (cx + sg * x0, by - fh)], fill=col, outline=INK, w=2.5)
    # central body (portal) in cantera, rises above the cornice with a curved pediment
    pw = 150 * s; ptop = by - fh - 120 * s
    pen.poly(smooth([(cx - pw, by), (cx - pw, by - fh), (cx - pw, ptop + 50 * s), (cx - pw * 0.7, ptop + 10 * s), (cx, ptop - 30 * s), (cx + pw * 0.7, ptop + 10 * s),
                     (cx + pw, ptop + 50 * s), (cx + pw, by - fh), (cx + pw, by)], 3), fill=col, outline=INK, w=5)
    for sg in (-1, 1):  # estípite-ish pilasters
        for x0 in (pw - 22 * s, 64 * s):
            px = cx + sg * x0
            pen.poly([(px - 9 * s, by), (px + 9 * s, by), (px + 12 * s, by - 200 * s), (px - 12 * s, by - 200 * s)], fill=shade(col, 1.08), outline=INK, w=2.5)
            pen.poly([(px - 12 * s, by - 210 * s), (px + 12 * s, by - 210 * s), (px + 8 * s, by - fh + 10 * s), (px - 8 * s, by - fh + 10 * s)], fill=shade(col, 1.08), outline=INK, w=2.5)
            pen.poly(ell(px, by - 206 * s, 16 * s, 10 * s), fill=shade(col, 0.9), outline=INK, w=2)
    # door + upper window + relief
    door_col = (255, 214, 130) if (night and lit > 0) else (80, 56, 40)
    pen.poly(smooth([(cx - 46 * s, by), (cx - 46 * s, by - 160 * s), (cx - 30 * s, by - 196 * s), (cx, by - 208 * s), (cx + 30 * s, by - 196 * s), (cx + 46 * s, by - 160 * s), (cx + 46 * s, by)], 4),
             fill=door_col, outline=INK, w=4)
    if night and lit > 0: warm_glow(pen, cx, by - 90 * s, 170 * s, int(80 * lit))
    pen.poly(smooth([(cx - 46 * s, by - 280 * s), (cx + 46 * s, by - 280 * s), (cx + 46 * s, by - 370 * s), (cx, by - 400 * s), (cx - 46 * s, by - 370 * s)], 3), fill=shade(col, 0.9), outline=INK, w=3)
    mini_virgen(pen, cx, by - 336 * s, 0.17 * s)
    pen.poly(ell(cx, ptop + 30 * s, 30 * s, 34 * s), fill=(255, 210, 120) if night else (90, 80, 90), outline=INK, w=3)
    pen.line([(cx, ptop - 30 * s), (cx, ptop - 80 * s)], INK, 4 * s); pen.line([(cx - 14 * s, ptop - 64 * s), (cx + 14 * s, ptop - 64 * s)], INK, 4 * s)
    # cornice
    pen.poly([(cx - fw - 10 * s, by - fh), (cx - pw, by - fh), (cx - pw, by - fh - 18 * s), (cx - fw - 10 * s, by - fh - 18 * s)], fill=shade(col, 1.06), outline=INK, w=3)
    pen.poly([(cx + pw, by - fh), (cx + fw + 10 * s, by - fh), (cx + fw + 10 * s, by - fh - 18 * s), (cx + pw, by - fh - 18 * s)], fill=shade(col, 1.06), outline=INK, w=3)
    # side doors + windows
    for sg in (-1, 1):
        sx = cx + sg * 240 * s
        pen.poly(smooth([(sx - 30 * s, by), (sx - 30 * s, by - 120 * s), (sx, by - 146 * s), (sx + 30 * s, by - 120 * s), (sx + 30 * s, by)], 3), fill=door_col if lit > 0.5 else (80, 56, 40), outline=INK, w=3)
        pen.poly(smooth([(sx - 22 * s, by - 230 * s), (sx - 22 * s, by - 300 * s), (sx, by - 318 * s), (sx + 22 * s, by - 300 * s), (sx + 22 * s, by - 230 * s)], 3),
                 fill=(255, 206, 120) if (night and lit > 0.5) else dark, outline=INK, w=2.5)
    # front corner towers
    tops = [_tower(pen, cx + sg * (fw + 50 * s), by, s, col, dark, night and lit > 0.5, 470, 150) for sg in (-1, 1)]
    # steps
    for j in range(3):
        pen.poly([(cx - (fw + 140 - j * 30) * s, by + (j * 0 + 0) * s + (2 - j) * 16 * s + 0), (cx + (fw + 140 - j * 30) * s, by + (2 - j) * 16 * s),
                  (cx + (fw + 140 - j * 30) * s, by + (3 - j) * 16 * s), (cx - (fw + 140 - j * 30) * s, by + (3 - j) * 16 * s)], fill=shade(col, 0.95 - j * 0.04), outline=INK, w=2.5)
    return dict(door=(cx, by - 100 * s), top=(cx, lt - 160 * s), towers=tops)


def atrio_ground(pen, y0, mode="night"):
    c0 = (70, 66, 84) if mode == "night" else (196, 180, 150)
    c1 = (96, 88, 100) if mode == "night" else (214, 198, 166)
    vgrad(pen, y0, H, c0, c1, 8)
    for j in range(7):
        yy = y0 + (H - y0) * (j / 7) ** 1.6
        pen.line([(0, yy), (W, yy)], shade(c0, 0.85), 2)


# ---------------------------------------------------------------- crowds
HEADW = [(34, 28, 26), (40, 34, 32), (60, 44, 36), (34, 28, 26), (52, 40, 34), (150, 146, 140)]
def crowd_back(pen, t, y, n=14, scale=1.0, seed=1, x0=-40, x1=W + 40, light=None, candles=0.25, sway=1.0, sing=0.0):
    """one row of people seen from behind (head + shoulders). returns list of candle tips"""
    rnd = random.Random(seed); tips = []
    def tn(c): return mix(c, light[0], light[1]) if light else c
    for i in range(n):
        x = lerp(x0, x1, (i + rnd.uniform(0.2, 0.8)) / n); s = scale * rnd.uniform(0.86, 1.12)
        yy = y + rnd.uniform(-10, 10) * scale + math.sin(t * 1.4 + i) * 2 * sway - (abs(math.sin(t * 6 + i)) * 4 * scale if sing else 0)
        kind = rnd.choice(["rebozo", "hat", "hair", "hair", "palma", "rebozo"])
        body = tn(rnd.choice([(84, 70, 64), (110, 60, 56), (70, 80, 110), (96, 92, 84), (130, 110, 80), (60, 70, 60)]))
        pen.poly(smooth([(x - 70 * s, yy + 120 * s), (x - 62 * s, yy + 20 * s), (x - 30 * s, yy - 6 * s), (x + 30 * s, yy - 6 * s), (x + 62 * s, yy + 20 * s), (x + 70 * s, yy + 120 * s)], 4),
                 fill=body, outline=INK, w=3 * s)
        hr = tn(rnd.choice(HEADW))
        if kind == "rebozo":
            rb = tn(rnd.choice([(70, 76, 100), (110, 60, 70), (60, 60, 64), (120, 100, 80)]))
            pen.poly(smooth([(x - 46 * s, yy + 40 * s), (x - 44 * s, yy - 50 * s), (x, yy - 84 * s), (x + 44 * s, yy - 50 * s), (x + 46 * s, yy + 40 * s)], 4), fill=rb, outline=INK, w=3 * s)
            for j in (-1, 0, 1): pen.line([(x + j * 18 * s, yy - 60 * s), (x + j * 24 * s, yy + 30 * s)], shade(rb, 0.8), 2 * s)
        else:
            pen.ellipse(x, yy - 34 * s, 38 * s, 42 * s, fill=hr, outline=INK, w=3 * s)
            if kind == "hat":
                hc = tn((110, 90, 70)); pen.poly(ell(x, yy - 58 * s, 54 * s, 12 * s), fill=hc, outline=INK, w=3 * s)
                pen.poly(smooth([(x - 30 * s, yy - 58 * s), (x - 28 * s, yy - 92 * s), (x + 28 * s, yy - 92 * s), (x + 30 * s, yy - 58 * s)], 3), fill=hc, outline=INK, w=3 * s)
            if kind == "palma":
                hc = tn((230, 214, 170)); pen.poly(ell(x, yy - 56 * s, 70 * s, 14 * s), fill=hc, outline=INK, w=3 * s)
                pen.poly(smooth([(x - 30 * s, yy - 56 * s), (x - 26 * s, yy - 100 * s), (x + 26 * s, yy - 100 * s), (x + 30 * s, yy - 56 * s)], 3), fill=hc, outline=INK, w=3 * s)
                pen.line([(x - 28 * s, yy - 70 * s), (x + 28 * s, yy - 70 * s)], tn((70, 56, 48)), 4 * s)
        if rnd.random() < candles:
            hx = x + rnd.choice((-1, 1)) * 52 * s; hy = yy - 40 * s - abs(math.sin(t + i)) * 4
            pen.line([(hx, yy + 40 * s), (hx, hy + 10 * s)], body, 18 * s)
            candle(pen, hx, hy, 0.9 * s, t, seed=i); tips.append((hx, hy))
    return tips


# ---------------------------------------------------------------- Calzada de los Misterios (perspective)
VPX, HOR = 960, 520
def cz(X, z, camh=1.7, f=900):
    """ground point at lateral X (m), depth z (m) -> (x, y, px_per_m)"""
    k = f / z; return VPX + X * k, HOR + camh * k, k

def monumento(pen, x, by, s=1.0, mode="night", num=None, worn=0.0):
    """one of the fifteen 'misterios' (1675): plinth, body with a relief niche, cornice, small dome with a cross"""
    tn = (40, 46, 84); col = mix((186, 168, 140), tn, 0.4) if mode == "night" else (186, 168, 140)
    lw = max(1.5, 3.4 * s ** 0.5)
    pen.poly([(x - 90 * s, by), (x + 90 * s, by), (x + 90 * s, by - 60 * s), (x - 90 * s, by - 60 * s)], fill=shade(col, 0.9), outline=INK, w=lw)
    pen.poly([(x - 70 * s, by - 60 * s), (x + 70 * s, by - 60 * s), (x + 70 * s, by - 300 * s), (x - 70 * s, by - 300 * s)], fill=col, outline=INK, w=lw)
    pen.poly([(x + 30 * s, by - 60 * s), (x + 70 * s, by - 60 * s), (x + 70 * s, by - 300 * s), (x + 30 * s, by - 300 * s)], fill=shade(col, 0.86), outline=None)
    pen.poly(smooth([(x - 40 * s, by - 90 * s), (x - 40 * s, by - 220 * s), (x, by - 260 * s), (x + 40 * s, by - 220 * s), (x + 40 * s, by - 90 * s)], 3), fill=shade(col, 0.7), outline=INK, w=lw * 0.8)
    for j, (dx, dy) in enumerate(((-14, -150), (14, -150), (0, -190))):  # tiny relief figures
        pen.ellipse(x + dx * s, by + dy * s, 9 * s, 9 * s, fill=shade(col, 1.1), outline=INK, w=lw * 0.5)
        pen.poly([(x + dx * s - 12 * s, by + (dy + 10) * s), (x + dx * s + 12 * s, by + (dy + 10) * s), (x + dx * s + 14 * s, by + (dy + 56) * s), (x + dx * s - 14 * s, by + (dy + 56) * s)],
                 fill=shade(col, 1.1), outline=INK, w=lw * 0.5)
    pen.poly([(x - 84 * s, by - 300 * s), (x + 84 * s, by - 300 * s), (x + 84 * s, by - 324 * s), (x - 84 * s, by - 324 * s)], fill=shade(col, 1.08), outline=INK, w=lw)
    pen.poly(smooth([(x - 60 * s, by - 324 * s), (x - 56 * s, by - 370 * s), (x, by - 400 * s), (x + 56 * s, by - 370 * s), (x + 60 * s, by - 324 * s)], 4), fill=col, outline=INK, w=lw)
    pen.line([(x, by - 400 * s), (x, by - 460 * s)], INK, 5 * s); pen.line([(x - 16 * s, by - 440 * s), (x + 16 * s, by - 440 * s)], INK, 5 * s)
    if worn > 0:
        rnd = random.Random(int(x))
        for i in range(int(6 * worn)):
            cx_, cy_ = x + rnd.uniform(-60, 60) * s, by - rnd.uniform(70, 300) * s
            pen.line([(cx_, cy_), (cx_ + rnd.uniform(-20, 20) * s, cy_ + rnd.uniform(10, 30) * s), (cx_ + rnd.uniform(-20, 20) * s, cy_ + rnd.uniform(30, 50) * s)], shade(col, 0.6), 2 * s)
    if num:
        pen.poly([(x - 28 * s, by - 40 * s), (x + 28 * s, by - 40 * s), (x + 28 * s, by - 16 * s), (x - 28 * s, by - 16 * s)], fill=shade(col, 1.15), outline=INK, w=lw * 0.6)
        label(pen, (x, by - 28 * s), num, max(8, int(20 * s)), 255, "georgiab.ttf", INK, 0)


def tree(pen, x, by, s=1.0, mode="night", seed=1):
    rnd = random.Random(seed)
    col = (34, 44, 52) if mode == "night" else (88, 120, 76); tr = (40, 34, 40) if mode == "night" else (110, 86, 64)
    pen.poly([(x - 10 * s, by), (x + 10 * s, by), (x + 6 * s, by - 160 * s), (x - 6 * s, by - 160 * s)], fill=tr, outline=INK, w=max(1, 2.5 * s ** 0.5))
    for i in range(7):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(40, 80) * s
        pen.ellipse(x + math.cos(a) * 50 * s, by - 230 * s + math.sin(a) * 50 * s, r, r * 0.9, fill=shade(col, rnd.uniform(0.9, 1.15)), outline=INK, w=max(1, 2.5 * s ** 0.5))


def tiny_walker(pen, x, by, h, mode="night", seed=0):
    rnd = random.Random(seed); c = rnd.choice([(70, 76, 104), (110, 60, 60), (200, 196, 180), (90, 80, 70), (60, 90, 80)])
    if mode == "night": c = mix(c, (40, 46, 84), 0.45)
    w = h * 0.16
    pen.poly([(x - w, by), (x + w, by), (x + w * 0.8, by - h * 0.7), (x - w * 0.8, by - h * 0.7)], fill=c, outline=INK, w=max(1, h / 40))
    pen.ellipse(x, by - h * 0.8, w * 0.75, w * 0.8, fill=(40, 34, 32), outline=INK, w=max(1, h / 40))
    if rnd.random() < 0.4 and mode == "night": warm_glow(pen, x + w, by - h * 0.55, h * 0.25, 80)


def flower_arch(pen, cx, by, w, h, t=0.0, mode="night"):
    """portada floral: an arch of flowers and greenery over the atrio entrance"""
    rnd = random.Random(4)
    pts = [(cx - w / 2 + w * u, by - h * math.sin(math.pi * u) - (h * 0.25 if 0.1 < u < 0.9 else 0) * 0) for u in [i / 40 for i in range(41)]]
    for sg in (-1, 1): pen.poly([(cx + sg * w / 2 - 14, by), (cx + sg * w / 2 + 14, by), (cx + sg * w / 2 + 10, by - h * 0.05), (cx + sg * w / 2 - 10, by - h * 0.05)], fill=(90, 70, 50), outline=INK, w=3)
    tn_ = (40, 46, 90)
    for i, (x, y) in enumerate(pts):
        g = (70, 120, 70) if mode != "night" else mix((70, 120, 70), tn_, 0.35)
        pen.ellipse(x, y, 30, 26, fill=g, outline=INK, w=2.5)
    for i, (x, y) in enumerate(pts[::2]):
        col = rnd.choice([(200, 40, 56), (240, 236, 226), (230, 180, 60), (214, 90, 140)])
        if mode == "night": col = mix(col, tn_, 0.25)
        pen.ellipse(x + rnd.uniform(-8, 8), y + rnd.uniform(-8, 8), 17, 17, fill=col, outline=INK, w=2)
    mini_virgen(pen, cx, by - h - 10, 0.35)


def farola(pen, x, by, s=1.0, mode="night"):
    pen.line([(x, by), (x, by - 300 * s)], (40, 40, 46), 8 * s)
    pen.line([(x, by - 300 * s), (x + 40 * s, by - 316 * s)], (40, 40, 46), 6 * s)
    if mode == "night": warm_glow(pen, x + 40 * s, by - 300 * s, 120 * s, 80)
    pen.poly([(x + 26 * s, by - 316 * s), (x + 54 * s, by - 316 * s), (x + 48 * s, by - 290 * s), (x + 32 * s, by - 290 * s)], fill=(255, 220, 140), outline=INK, w=2.5 * s ** 0.5)


def calzada(pen, t, mode="night", basil=True, monuments=True):
    if mode == "night": night_sky(pen, t, horizon=HOR + 20, moon=(1620, 150))
    else: vgrad(pen, 0, HOR + 20, (150, 190, 220), (236, 220, 190))
    if basil:  # the Basílica far away at the end of the road, with the Tepeyac hill behind
        hc = (46, 50, 76) if mode == "night" else (150, 150, 120)
        pen.poly(smooth([(VPX - 520, HOR + 10), (VPX - 300, HOR - 120), (VPX - 120, HOR - 170), (VPX + 80, HOR - 110), (VPX + 300, HOR - 40), (VPX + 420, HOR + 10)], 6), fill=hc, outline=INK, w=3)
        basilica(pen, VPX, HOR + 14, 0.24, mode, 1.0)
    # ground
    g = (58, 56, 72) if mode == "night" else (190, 176, 146)
    pen.poly([(0, HOR + 14), (W, HOR + 14), (W, H), (0, H)], fill=g, outline=None)
    road = (84, 80, 92) if mode == "night" else (206, 192, 160)
    a = cz(-3.2, 60); b = cz(3.2, 60); c = cz(3.2, 1.2); d = cz(-3.2, 1.2)
    pen.poly([(a[0], a[1]), (b[0], b[1]), (c[0], c[1]), (d[0], d[1])], fill=road, outline=None)
    for z in (3, 4, 5.5, 7.5, 10, 14, 20, 30, 45):  # paving joints
        p, q = cz(-3.2, z), cz(3.2, z); pen.line([(p[0], p[1]), (q[0], q[1])], shade(road, 0.85), max(1, 3 * 3 / z))
    for X in (-3.2, 3.2):
        p, q = cz(X, 60), cz(X, 1.2); pen.line([(p[0], p[1]), (q[0], q[1])], INK, 3)
    # atmospheric haze toward the horizon
    hz = (70, 76, 120) if mode == "night" else (236, 222, 196)
    for j in range(6):
        yy = HOR + 14 + j * 14; pen.poly([(0, HOR - 60 + j * 8), (W, HOR - 60 + j * 8), (W, yy), (0, yy)], fill=hz + (16,), outline=None)
    for z, X in ((58, -9), (46, 8.5), (36, -9.5), (28, 9), (20, -10), (15, 10), (10.5, -10.5)):  # fresnos along the road
        x, y, k = cz(X, z); tree(pen, x, y, k / 170, mode, seed=int(z))
    rnd = random.Random(5)
    for i in range(16):  # distant pilgrims
        z = rnd.uniform(16, 50); X = rnd.uniform(-2.6, 2.6); x, y, k = cz(X, z)
        tiny_walker(pen, x, y, k * 1.6, mode, seed=i)
    out = []
    if monuments:
        for z, num in ((52, None), (34, None), (22, "VII"), (13, "VI"), (7.5, "V")):
            x, y, k = cz(-5.0, z); monumento(pen, x, y, k / 250, mode, num, worn=0.6); out.append((x, y, k))
        lamps = []
        for z in (44, 24, 12, 6.5):
            x, y, k = cz(4.6, z); farola(pen, x, y, k / 240, mode); lamps.append((x, y, k))
    return out


# ---------------------------------------------------------------- back view of the little Juan Diego (the ayate with the image)
def jd_back(pen, x, ground, h, t=0.0, look=0.0):
    k = h / 100.0; lw = max(1.6, 3.4 * h / 520) * 1.32
    sk = CAST["jd"]["skin"]; hair = CAST["jd"]["hair"]
    def F(u, v): return (x + u * k, ground - (100 - v) * k)
    pen.ellipse(x, ground + 1.6 * k, 15 * k, 2.8 * k, fill=(20, 16, 20, 60), outline=None, w=0)
    for s in (-1, 1):
        pen.poly(limb([F(s * 5, 70), F(s * 5.5, 85), F(s * 5.8, 97)], [4.4 * k, 3.8 * k, 3.2 * k]), fill=MANTA, outline=INK, w=lw)
        pen.poly(ell(F(s * 6, 98.5)[0], F(s * 6, 98.5)[1], 3.6 * k, 2.0 * k), fill=(150, 98, 58), outline=INK, w=lw)
    for s in (-1, 1):  # arms
        pen.poly(limb([F(s * 10, 52), F(s * 13, 62), F(s * 13.5, 70)], [3.6 * k, 3.1 * k, 2.8 * k]), fill=MANTA, outline=INK, w=lw)
        pen.ellipse(F(s * 13.6, 72)[0], F(s * 13.6, 72)[1], 3.1 * k, 3.1 * k, fill=sk, outline=INK, w=lw * 0.8)
    sw_ = math.sin(t * 2.3) * 0.8
    ay = smooth([F(-12.5, 49), F(12.5, 49), F(16 + sw_, 86), F(0, 88), F(-16 + sw_, 86)], 4)
    pen.poly(ay, fill=AGAVE, outline=INK, w=lw)
    for j in range(-4, 5): pen.line([F(j * 2.8, 51), F(j * 3.8 + sw_ * 0.5, 85)], shade(AGAVE, 0.9), lw * 0.35)
    mini_virgen(pen, F(0, 69)[0], F(0, 69)[1], 0.055 * k)
    for s in (-1, 1): pen.poly(smooth([F(s * 1, 48), F(s * 5, 46.5), F(s * 8, 50)], 2), fill=AGAVE, outline=INK, w=lw * 0.6)
    # head from behind + hat
    hc = F(look * 3, 24)
    pen.poly(ell(hc[0], hc[1], 21.5 * k, 22.5 * k), fill=hair, outline=INK, w=lw)
    for s in (-1, 1): pen.poly(ell(hc[0] + s * 21 * k, hc[1] + 2 * k, 3.4 * k, 5 * k), fill=sk, outline=INK, w=lw * 0.8)
    hcol = (236, 222, 186); dark = (60, 50, 44)
    c = (hc[0], hc[1] - 15 * k)
    pen.poly(ell(c[0], c[1], 36 * k, 7.5 * k), fill=hcol, outline=INK, w=lw)
    pen.poly(smooth([(c[0] - 16 * k, c[1]), (c[0] - 15 * k, c[1] - 12 * k), (c[0] - 7 * k, c[1] - 19 * k), (c[0] + 7 * k, c[1] - 19 * k), (c[0] + 15 * k, c[1] - 12 * k), (c[0] + 16 * k, c[1])], 3),
             fill=hcol, outline=INK, w=lw)
    for j in range(3): pen.line([(c[0] - 15.5 * k, c[1] - 3 * k - j * 5 * k), (c[0] + 15.5 * k, c[1] - 3 * k - j * 5 * k)], dark, lw * 1.1)
