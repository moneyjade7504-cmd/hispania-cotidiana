# -*- coding: utf-8 -*-
"""EP005 opening 0:00–0:52 (script lines 1–9), all code-drawn.
    python opening.py stills [SH01,SH02]   -> qc/op_*.png
    python opening.py render [--jobs N] [--only SH01,...]
"""
import os, sys, json, math, random, subprocess, wave
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from navidad import *
from people import draw_people
CHAR_STYLE = os.environ.get("CHAR", "C")
if CHAR_STYLE in ("A", "B", "C"):
    def draw_person(pen, who, P, x, ground, height, light=None):
        return draw_people(pen, who, P, x, ground, height, CHAR_STYLE, light)

EP = os.path.dirname(HERE)
FPS = 24
SFXDIR = r"D:\claude\episodes\EP001_pilot_constantinopla_1min\audio\sfx"
VOICE = os.path.join(EP, "02_VOICEOVER", "voice.mp3")
CUTS = [0, 2.68, 5.0, 8.2, 11.0, 13.48, 20.05, 23.04, 29.65, 32.1, 36.86, 39.33, 42.67, 48.0, 52.2]
IDS = ["SH01", "SH02", "SH03", "SH04", "SH05", "SH06", "SH07", "SH08", "SH09", "SH10", "SH11", "SH12", "SH13", "SH14"]
VO_END = 51.85
SC = []
for i, sid in enumerate(IDS):
    f0, f1 = round(CUTS[i] * FPS), round(CUTS[i + 1] * FPS)
    SC.append(dict(id=sid, f0=f0, f1=f1, start=f0 / FPS, D=(f1 - f0) / FPS))
TOTAL = SC[-1]["f1"] / FPS

_C = {}
def cache(key, fn):
    if key not in _C: _C[key] = fn()
    return _C[key]

def cam(img, z, fx=0.5, fy=0.5):
    if abs(z - 1) < 1e-4: return img
    w, h = W / z, H / z
    x0 = clamp(fx * W - w / 2, 0, W - w); y0 = clamp(fy * H - h / 2, 0, H - h)
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))

def paper(): return cache("paper", lambda: parchment(seed=31))
def plaster(): return cache("plaster", lambda: Image.blend(parchment(seed=8), Image.new("RGB", (W, H), (206, 186, 156)), 0.45))

def text_box(pen, xy, s, size=50, alpha=255, fname="georgiab.ttf", col=(250, 244, 230), box=(40, 32, 28)):
    if alpha <= 0: return
    f = font(fname, size); bb = pen.d.textbbox((0, 0), s, font=f); tw, th = (bb[2] - bb[0]) / SS, (bb[3] - bb[1]) / SS
    x, y = xy
    bb2 = [(x - tw / 2 - 34) * SS, (y - th / 2 - 22) * SS, (x + tw / 2 + 34) * SS, (y + th / 2 + 26) * SS]
    pen._blend([(bb2[0], bb2[1]), (bb2[2], bb2[3])], lambda d, ox, oy: d.rounded_rectangle([bb2[0] + ox, bb2[1] + oy, bb2[2] + ox, bb2[3] + oy], radius=int(18 * SS), fill=box + (int(alpha * 0.86),)))
    pen.text((x, y + 2), s, f, fill=col, alpha=alpha)

def blink(t, offs=0.0, every=3.3): return ((t + offs) % every) < 0.12

def run_pose(t_, speed=9.0, phase=0.0, **k):
    ph = t_ * speed + phase; a = math.sin(ph)
    p = pose(legL=(32 * a, 15 + 45 * max(0, -a) + 15 * max(0, a)), legR=(-32 * a, 15 + 45 * max(0, a) + 15 * max(0, -a)),
             armL=(18 + 22 * a, 70, "fist"), armR=(18 - 22 * a, 70, "fist"), bob=abs(math.cos(ph)) * 10, lean=4, eyes="happy", mouth="laugh", turn=0.6)
    p.update(k); return p

def walk_pose(t, speed=5.0, phase=0.0, **k):
    ph = t * speed + phase; a = math.sin(ph)
    p = pose(legL=(16 * a, 8 + 14 * max(0, -a)), legR=(-16 * a, 8 + 14 * max(0, a)), bob=abs(math.cos(ph)) * 4, turn=0.5)
    p.update(k); return p

def glow(pen, x, y, r, a=60, col=WARM):
    pen.ellipse(x, y, r, r, fill=col + (a // 2,), outline=None, w=0); pen.ellipse(x, y, r * 0.55, r * 0.55, fill=col + (a,), outline=None, w=0)


# ---------------------------------------------------------------- shots
def SH01(t, D):  # calendar flips to December 1955
    img = plaster().copy(); pen = Pen()
    for (a, b) in (((300, 120), (360, 260)), ((1500, 820), (1580, 900)), ((1620, 300), (1660, 380))):
        pen.line([a, (a[0] + 20, (a[1] + b[1]) / 2), b], (150, 126, 100, 160), 2)
    star_7(pen, 1500, 300, 110, rot_deg=math.sin(t * 1.5) * 6, w=3, body=True)
    pen.line([(1500, 0), (1500, 190)], INK, 2)
    f = prog(t, 0.35, 1.15)
    wall_calendar(pen, 820, 110, 11, 1955, 1.25, flip=f, nxt=(12, 1955))
    img = composite(img, pen.result())
    return cam(img, lerp(1.0, 1.07, ease_io(t / D)), 0.44, 0.5)


def SH02(t, D):  # rooftops of Mexico City at dusk
    img = Image.new("RGB", (W, H)); pen = Pen(); skyline(pen, t + 3)
    u = prog(t, 0.35, 0.7); date_stamp(pen, 470, 150, "CIUDAD DE MÉXICO · 1955", lerp(1.25, 1.0, ease_out(u)), int(255 * clamp(u * 3)), 40) if t > 0.35 else None
    img = composite(img, pen.result())
    return cam(img, 1.08, lerp(0.42, 0.56, ease_io(t / D)), 0.55)


def SH03(t, D):  # cold dusk in the patio: Beto shivers, mamá washes far away
    img = Image.new("RGB", (W, H)); pen = Pen(); place = vecindad(pen, t + 5, "dusk", decor=True)
    gx, gy, hh = place(0.55, 12.5, 1.62)
    scrub = math.sin(t * 7) * 18
    draw_person(pen, "mama", pose(lean=14, armL=(60 + scrub * 0.6, 40, "fist"), armR=(55 - scrub * 0.6, 40, "fist"), turn=-0.5, eyes="closed" if blink(t, 1) else "open"),
                gx, gy, hh)
    gx, gy, hh = place(-0.85, 2.25, 1.22)
    jit = math.sin(t * 60) * 2.2
    o = draw_person(pen, "nino", pose(cold=1.0, mouth="brr", armL=(28, -118, "fist"), armR=(28, -118, "fist"), shoulders_up=1.0, brows=0.8,
                                     brow_shape="concerned", eyes="closed" if blink(t, 0.4) else "open", gaze=(0.6, 0), turn=0.25, t=t), gx + jit, gy, hh)
    breath(pen, o["mouth"][0] + 10, o["mouth"][1], t + 0.3, 1.5, 1, 1.4)
    img = composite(img, pen.result())
    return cam(img, lerp(1.0, 1.06, ease_io(t / D)), 0.35, 0.55)


def SH04(t, D):  # the pot of ponche
    img = plaster().copy(); pen = Pen()
    pen.poly([(0, 900), (W, 900), (W, H), (0, H)], fill=(120, 84, 56), outline=INK, w=4)
    for i in range(6): pen.line([(0, 930 + i * 30), (W, 930 + i * 30)], (100, 68, 44), 2)
    glow(pen, 960, 980, 420, 50, (255, 140, 60))
    x, y, s = 960, 1110, 1.05
    anafre_ponche(pen, x, y, t + 8, s)
    for name, tt, anchor, lab in (("ponche", 0.25, (x + 250 * s, y - 420 * s), (x + 560, 380)),
                                  ("canela", 1.35, (x + 90 * s, y - 600 * s), (x + 520, 230)),
                                  ("guayaba", 1.95, (x - 100 * s, y - 592 * s), (x - 520, 250))):
        u = prog(t, tt, tt + 0.35)
        if u <= 0: continue
        sc = back_out(u)
        pen.line([anchor, (lerp(anchor[0], lab[0], ease_out(u)), lerp(anchor[1], lab[1] + 30, ease_out(u)))], INK, 3)
        text_box(pen, lab, name, int(56 * sc), int(255 * clamp(u * 2)), "palab.ttf", (250, 244, 230), (110, 52, 40))
    img = composite(img, pen.result())
    return cam(img, lerp(1.0, 1.08, ease_io(t / D)), 0.5, 0.45)


def SH05(t, D):  # children run between the lavaderos
    img = Image.new("RGB", (W, H)); pen = Pen(); place = vecindad(pen, t + 11, "dusk", decor=True)
    gx, gy, hh = place(-0.6, 13.5, 1.62)
    draw_person(pen, "vecina", pose(lean=12, armL=(60 + math.sin(t * 7) * 12, 40, "fist"), armR=(55 - math.sin(t * 7) * 12, 40, "fist"), turn=0.4), gx, gy, hh)
    for who, X0, X1, z, ph, delay in (("nino", -2.4, 2.6, 3.9, 0, 0.0), ("nina", -2.7, 2.0, 3.3, 1.7, 0.35)):
        u = clamp((t - delay) / (D - delay + 0.6))
        gx, gy, hh = place(lerp(X0, X1, u), z, 1.22)
        draw_person(pen, who, run_pose(t, 10, ph, t=t), gx, gy, hh)
    img = composite(img, pen.result())
    return cam(img, 1.04, 0.5, 0.56)


SINGERS = [("vecino", -1.75, 3.3), ("abuela", -0.85, 3.05), ("mama", 0.05, 3.15), ("nina", 0.95, 2.75), ("vecina", 1.8, 3.25)]

def SH06(t, D):  # night: neighbours sing «En el nombre del cielo…» with candles
    tg = CUTS[5] + t
    img = Image.new("RGB", (W, H)); pen = Pen(); place = vecindad(pen, t + 14, "night", decor=True)
    singing = tg > 15.3
    order = sorted(SINGERS, key=lambda s: -s[2])
    for i, (who, X, z) in enumerate(order):
        gx, gy, hh = place(X, z, 1.62 if who not in ("nina", "abuela") else (1.2 if who == "nina" else 1.5))
        sway = math.sin(t * 1.6 + i) * 1.5
        k = hh / 336
        hand_t = (gx + hh * 0.07, gy - hh * 0.40)
        m = ("sing" if int(t * 3.2 + i) % 2 else "sing2") if singing else "X"
        P_ = pose(armR={"target": hand_t, "hand": "fist"}, mouth=m, eyes="closed" if (singing and i % 2 == 0) or blink(t, i) else "open",
                  tilt=sway, smile=0.4, turn=0.1 * (1 if X < 0 else -1), gaze=(0, -0.3))
        o = draw_person(pen, who, P_, gx, gy, hh, light=((70, 80, 130), 0.30))
        hx, hy = o["handR"]
        candle(pen, hx, hy + 6 * k, 1.5 * k / 1.2 + 0.2, t, seed=i)
    a = int(255 * prog(tg, 16.72, 17.1))
    text_box(pen, (960, 120), "«En el nombre del cielo, os pido posada…»", 52, a, "palai.ttf", (250, 236, 200), (30, 26, 40))
    img = composite(img, pen.result())
    return cam(img, lerp(1.0, 1.07, ease_io(t / D)), 0.5, 0.6)


def SH07(t, D):  # no malls, no expensive gifts
    img = paper().copy(); pen = Pen()
    u1 = back_out(prog(t, 0.1, 0.45)); u2 = back_out(prog(t, 1.45, 1.8))
    if u1 > 0.02: store_front(pen, 560, 800, 1.4 * u1)
    if u2 > 0.02: gift_box(pen, 1300, 780, 1.9 * u2)
    ink_cross(pen, 560, 560, 250, prog(t, 0.95, 1.35), ACCENT, 36)
    ink_cross(pen, 1350, 590, 220, prog(t, 2.25, 2.65), ACCENT, 36)
    img = composite(img, pen.result())
    return img


def family_photo():
    def make():
        img = Image.new("RGB", (W, H)); pen = Pen(); place = vecindad(pen, 2.0, "day", decor=True)
        row = [("abuelo", -1.55, 3.5, 1.58), ("abuela", -0.75, 3.4, 1.46), ("papa", 0.25, 3.6, 1.7), ("mama", 1.1, 3.5, 1.6)]
        kids = [("nino", -0.45, 2.55, 1.2), ("nina", 0.45, 2.5, 1.12)]
        for who, X, z, h in row + kids:
            gx, gy, hh = place(X, z, h)
            draw_person(pen, who, pose(smile=0.55, eyes="open", armL=(14, 10, "open"), armR=(14, 10, "open")), gx, gy, hh)
        im = composite(img, pen.result())
        return cam(im, 1.25, 0.5, 0.62)
    return cache("photo", make)

def SH08(t, D):  # the old family photo warms into colour
    img = plaster().copy(); pen = Pen()
    fw, fh = 1120, 630; cx, cy = 960, 540
    pen.poly([(cx - fw / 2 - 20, cy - fh / 2 - 10), (cx + fw / 2 + 60, cy - fh / 2 - 10), (cx + fw / 2 + 60, cy + fh / 2 + 70), (cx - fw / 2 - 20, cy + fh / 2 + 70)], fill=(40, 30, 20, 60), outline=None)
    photo_frame(pen, cx, cy, fw, fh, (110, 74, 46))
    pen.line([(cx, 60), (cx - 200, cy - fh / 2 - 34)], INK, 2); pen.line([(cx, 60), (cx + 200, cy - fh / 2 - 34)], INK, 2)
    pen.ellipse(cx, 56, 9, 9, fill=(90, 90, 90), outline=INK, w=2)
    img = composite(img, pen.result())
    ph = family_photo().resize((fw, fh), Image.LANCZOS)
    k = 1 - ease_io(prog(t, 4.4, 5.8)) * 0.85
    img.paste(sepia(ph, k), (cx - fw // 2, cy - fh // 2))
    pen2 = Pen()  # glass reflection
    pen2.poly([(cx - fw / 2 + 60, cy - fh / 2), (cx - fw / 2 + 260, cy - fh / 2), (cx - fw / 2 + 60, cy + fh / 2 - 120)], fill=(255, 255, 255, 26), outline=None)
    img = composite(img, pen2.result())
    return cam(img, lerp(1.0, 1.12, ease_io(t / D)), 0.5, 0.5)


def SH09(t, D):  # title
    img = paper().copy(); pen = Pen()
    papel_picado(pen, (-40, 60), (W + 40, 60), t, n=15, size=86, sag=60, seed=3)
    for x0, ph in ((230, 0), (1690, 1.3)):
        a = math.sin(t * 2.2 + ph) * 10
        top = (x0, 150); c = rot((x0, 420), top, a)
        pen.line([top, c], INK, 2); star_7(pen, c[0], c[1] + 70, 120, rot_deg=a, w=3)
    title_ribbon(pen, 960, 520, 1100, prog(t, 0.1, 0.75), 170)
    label(pen, (960, 524), "LA NAVIDAD DE 1955", 96, int(255 * prog(t, 0.7, 0.95)), "palab.ttf", INK, 0)
    label(pen, (960, 690), "un viaje a las Navidades de nuestros abuelos", 40, int(255 * prog(t, 1.1, 1.4)), "palai.ttf", INK_SOFT, 0)
    img = composite(img, pen.result())
    return cam(img, lerp(1.0, 1.04, ease_io(t / D)))


def thought_cloud(pen, cx, cy, w, h, u):
    if u <= 0: return
    s = back_out(u, 1.3)
    rnd = random.Random(4)
    for i in range(12):
        a = i / 12 * 2 * math.pi; r = rnd.uniform(0.18, 0.26)
        pen.ellipse(cx + math.cos(a) * w * 0.42 * s, cy + math.sin(a) * h * 0.38 * s, w * r * s, h * r * 1.2 * s, fill=(250, 246, 236), outline=INK, w=4)
    pen.ellipse(cx, cy, w * 0.44 * s, h * 0.40 * s, fill=(250, 246, 236), outline=None, w=0)
    for j, r in enumerate((26, 18, 12)):
        pen.ellipse(cx - w * 0.42 - j * 46, cy + h * 0.46 + j * 40, r * s, r * s, fill=(250, 246, 236), outline=INK, w=3)

def SH10(t, D):  # "si tú también creciste con posadas, piñatas y ponche"
    tg = CUTS[9] + t
    img = paper().copy(); pen = Pen()
    draw_person(pen, "nino", pose(gaze=(0.8, -1), eyes="closed" if blink(t, 0.5) else "open", smile=0.5, armR=(30, 80, "fist"), tilt=-4, t=t), 380, 1020, 560)
    thought_cloud(pen, 1230, 430, 1000, 600, prog(t, 0.3, 0.8))
    items = [("posadas", 34.7, 960), ("piñatas", 35.35, 1240), ("ponche", 35.95, 1520)]
    for name, at, x in items:
        u = prog(tg, at, at + 0.35)
        if u <= 0: continue
        s = back_out(u)
        if name == "posadas": candle(pen, x, 520, 3.2 * s, t, 1)
        elif name == "piñatas": star_7(pen, x, 430, 120 * s, rot_deg=math.sin(t * 2) * 8, w=3)
        else: jarrito(pen, x, 560, 3.4 * s, steam_t=t)
        label(pen, (x, 640), name, int(46 * s), 255, "palab.ttf", INK, 3)
    img = composite(img, pen.result())
    return img


def SH11(t, D):  # "o si tus papás te contaban estas historias" — grandma tells stories
    img = paper().copy(); pen = Pen()
    glow(pen, 960, 640, 520, 46)
    talk = t < 2.3
    gest = ease_io(prog(t, 0.3, 0.9))
    draw_person(pen, "abuela", pose(mouth="talk" if talk else "X", t=t, armR=(lerp(10, 70, gest), lerp(6, 60, gest), "open"),
                                    armL=(12, 8, "open"), turn=0.5, gaze=(1, 0.4), tilt=math.sin(t * 2) * 2, eyes="closed" if blink(t, 0.2) else "open"), 640, 1010, 600)
    for who, x, h, ph in (("nino", 1180, 440, 0), ("nina", 1420, 410, 1.1)):
        draw_person(pen, who, pose(turn=-0.5, gaze=(-1, -0.6), smile=0.6, eyes="closed" if blink(t, ph) else "open", bob=abs(math.sin(t * 2 + ph)) * 3,
                                   armL=(14, 70, "fist"), armR=(14, 70, "fist")), x, 1010, h)
    u = prog(t, 0.5, 0.9)
    if u > 0:  # little story bubble: a piñata
        s = back_out(u); bx, by = 960, 300
        pen.ellipse(bx, by, 170 * s, 120 * s, fill=(250, 246, 236), outline=INK, w=4)
        pen.poly([(bx - 80 * s, by + 90 * s), (bx - 150 * s, by + 190 * s), (bx - 20 * s, by + 110 * s)], fill=(250, 246, 236), outline=INK, w=4)
        pen.ellipse(bx, by, 166 * s, 116 * s, fill=(250, 246, 236), outline=None, w=0)
        star_7(pen, bx, by, 80 * s, rot_deg=math.sin(t * 3) * 10, w=2.5)
    img = composite(img, pen.result())
    return img


def SH12(t, D):  # subscribe + bell
    img = paper().copy(); pen = Pen()
    papel_picado(pen, (-40, 50), (W + 40, 50), t, n=15, size=70, sag=40, seed=5)
    u = prog(t, 0.15, 0.5); pressed = t > 1.25
    if u > 0:
        s = back_out(u) * (0.94 if 1.15 < t < 1.35 else 1.0)
        sub_button(pen, 800, 560, 1.45 * s, pressed)
    if 0.7 < t < 1.6:  # pointing hand comes in and taps
        v = ease_out(prog(t, 0.7, 1.15)) - ease_in(prog(t, 1.35, 1.6))
        hx, hy = lerp(1200, 900, v), lerp(900, 610, v)
        pen.capsule((hx + 260, hy + 260), (hx + 40, hy + 40), 34, (200, 152, 110), INK, 4)
        pen.ellipse(hx + 40, hy + 40, 44, 40, fill=(200, 152, 110), outline=INK, w=4)
        pen.capsule((hx + 30, hy + 30), (hx, hy), 13, (200, 152, 110), INK, 3.5)
    ub = prog(t, 1.75, 2.05)
    if ub > 0:
        ring = math.sin((t - 2.0) * 22) * 22 * max(0, 1 - prog(t, 2.0, 3.2)) if t > 2.0 else 0
        bell(pen, 1390, 600, back_out(ub) * 1.3, ring)
        if t > 2.0 and ring != 0:
            for sgn in (-1, 1):
                pen.line([(1390 + sgn * 120, 470), (1390 + sgn * 150, 440)], INK, 5); pen.line([(1390 + sgn * 128, 520), (1390 + sgn * 168, 512)], INK, 5)
    img = composite(img, pen.result())
    return img


def thumbs():
    def make():
        out = []
        for sid, tt in (("SH05", 1.2), ("SH06", 4.0), ("SH04", 2.6)):
            im = FUN[sid](tt, 3.0).resize((480, 270), Image.LANCZOS)
            out.append(sepia(im, 0.55))
        return out
    return cache("thumbs", make)

def SH13(t, D):  # the memory album
    img = Image.new("RGB", (W, H), (110, 74, 48)); pen = Pen()
    for i in range(9): pen.line([(0, i * 130), (W, i * 130 + 30)], (96, 64, 40), 3)
    pen.poly([(230, 140), (1690, 140), (1720, 960), (200, 960)], fill=(60, 36, 24), outline=INK, w=5)
    for x0, x1 in ((250, 950), (970, 1670)):
        pen.poly([(x0, 160), (x1, 160), (x1 + 10, 940), (x0 - 10, 940)], fill=(236, 226, 200), outline=INK, w=3)
    pen.line([(960, 160), (960, 940)], (120, 100, 80), 6)
    candle(pen, 1790, 960, 2.4, t, 2)
    img = composite(img, pen.result())
    th = thumbs()
    slots = [((600, 360), -4, 0.35), ((1320, 330), 5, 1.2), ((1000, 720), -2, 2.2)]
    pen2 = Pen()
    for (pos, ang, at), im in zip(slots, th):
        u = prog(t, at, at + 0.55)
        if u <= 0: continue
        drop = (1 - ease_out(u))
        cx, cy = pos[0] + drop * 120, pos[1] - drop * 160
        card_ = Image.new("RGB", (520, 340), (246, 240, 226)); card_.paste(im, (20, 20))
        spr = card_.convert("RGBA").rotate(ang + drop * 14, resample=Image.BICUBIC, expand=True)
        sh = Image.new("RGBA", spr.size, (0, 0, 0, 0)); sh.putalpha(spr.getchannel("A").point(lambda v: v * 0.35))
        img_rgba = img.convert("RGBA")
        img_rgba.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", spr.size, (30, 20, 10)).split(), sh.getchannel("A"))), (int(cx - spr.width / 2 + 12), int(cy - spr.height / 2 + 14)))
        img_rgba.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)))
        img = img_rgba.convert("RGB")
    a = int(255 * prog(t, 3.2, 3.6))
    pen2.text((960, 85), "nuestros recuerdos", font("palai.ttf", 54), fill=(246, 236, 214), alpha=a)
    img = composite(img, pen2.result())
    return cam(img, lerp(1.0, 1.06, ease_io(t / D)), 0.5, 0.5)


def SH14(t, D):  # tear-off calendar runs back 2026 -> 1955
    img = plaster().copy(); pen = Pen()
    u = ease_io(prog(t, 0.75, 3.0))
    year = int(round(lerp(2026, 1955, u)))
    cx, cy = 960, 560
    pen.poly([(cx - 330, cy - 330), (cx + 330, cy - 330), (cx + 330, cy + 330), (cx - 330, cy + 330)], fill=(60, 40, 30, 50), outline=None)
    pen.poly([(cx - 300, cy - 360), (cx + 300, cy - 360), (cx + 300, cy - 260), (cx - 300, cy - 260)], fill=(150, 46, 40), outline=INK, w=5)
    pen.poly([(cx - 300, cy - 260), (cx + 300, cy - 260), (cx + 300, cy + 300), (cx - 300, cy + 300)], fill=(246, 240, 224), outline=INK, w=5)
    label(pen, (cx, cy - 310), "AÑO", 46, 255, "georgiab.ttf", (250, 240, 224), 0)
    label(pen, (cx, cy + 30), str(year), 230 if year != 1955 else int(230 * (1 + 0.12 * (1 - prog(t, 3.0, 3.3)))), 255, "palab.ttf",
          INK if year != 1955 else (160, 40, 40), 0)
    # sheets flying off while counting
    if 0.75 < t < 3.05:
        for j in range(3):
            ph = ((t * 6 + j / 3) % 1.0)
            fx = cx + ph * 700 + j * 30; fy = cy - 100 - ph * 500 + ph * ph * 300
            spr = Pen((300, 300)); spr.poly([(40, 40), (260, 40), (260, 260), (40, 260)], fill=(246, 240, 224), outline=INK, w=4)
            im = spr.img.rotate(ph * 260 + j * 40, resample=Image.BICUBIC)
            pen.paste(im, (fx, fy))
    img = composite(img, pen.result())
    img = cam(img, lerp(1.0, 1.12, ease_in(prog(t, 2.6, 4.2))), 0.5, 0.5)
    fo = prog(t, D - 0.45, D)
    if fo > 0: img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), ease_io(fo))
    return img


FUN = {s: globals()[s] for s in IDS}


# ---------------------------------------------------------------- audio
SR = 48000
def read_audio(path, t0=0.0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(t0)] + (["-t", str(dur)] if dur else []) + ["-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()

def note_hz(n):
    names = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    base = names[n[0]]; octv = 5 + n.count("'") - n.count(",")
    return 440.0 * 2 ** ((base + 12 * octv - 57) / 12)

SILENT_NIGHT = [("G", 3), ("A", 1), ("G", 2), ("E", 6), ("G", 3), ("A", 1), ("G", 2), ("E", 6), ("D'", 4), ("D'", 2), ("B", 6), ("C'", 4), ("C'", 2), ("G", 6),
                ("A", 4), ("A", 2), ("C'", 3), ("B", 1), ("A", 2), ("G", 3), ("A", 1), ("G", 2), ("E", 6), ("A", 4), ("A", 2), ("C'", 3), ("B", 1), ("A", 2),
                ("G", 3), ("A", 1), ("G", 2), ("E", 6), ("D'", 4), ("D'", 2), ("F'", 3), ("D'", 1), ("B", 2), ("C'", 6), ("E'", 6), ("C'", 3), ("G", 1), ("E", 2),
                ("G", 3), ("F", 1), ("D", 2), ("C", 12)]
BASS = {0: "C,", 12: "C,", 24: "G,,", 36: "C,", 48: "F,", 60: "C,", 72: "F,", 84: "C,", 96: "G,,", 108: "C,", 120: "C,", 132: "C,"}

def music_box(total, eighth=0.30):
    n = int(total * SR); out = np.zeros(n, np.float32); t0 = 1.0
    def pluck(f, at, amp, dec=2.2, length=3.0):
        i = int(at * SR); m = min(int(length * SR), n - i)
        if m <= 0: return
        tt = np.arange(m) / SR
        w = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 6) + 0.12 * np.sin(2 * np.pi * 3.01 * f * tt) * np.exp(-tt * 9))
        out[i:i + m] += (w * np.exp(-tt * dec) * amp * np.minimum(1, tt * 400)).astype(np.float32)
    pos = 0; at = t0
    while at < total:
        for nm, d in SILENT_NIGHT:
            pluck(note_hz(nm), at, 0.22)
            if pos in BASS: pluck(note_hz(BASS[pos]), at, 0.16, 1.2, 4.0)
            pos += d; at += d * eighth
            if at > total: break
        at += 8 * eighth; pos = 0
    # tiny room reverb
    for dl, g in ((0.031, 0.35), (0.067, 0.25), (0.113, 0.18), (0.171, 0.12)):
        k = int(dl * SR); out[k:] += out[:-k] * g
    return out / max(1e-6, np.abs(out).max())

def synth(kind, dur):
    n = int(dur * SR); t = np.arange(n) / SR; rng = np.random.default_rng(n % 991 + len(kind))
    ma = lambda x, k: np.convolve(x, np.ones(k) / k, mode="same")
    x = rng.standard_normal(n).astype(np.float32)
    if kind == "page":
        y = (x - ma(x, 8)) * np.exp(-((t - dur * 0.35) / (dur * 0.25)) ** 2) * (0.6 + 0.4 * np.sin(2 * np.pi * 37 * t))
        return (y * 0.6).astype(np.float32)
    if kind == "wind":
        y = ma(x, 50) * 3 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * t)); return (y * 0.4 * np.minimum(1, t * 2) * np.minimum(1, (dur - t) * 2)).astype(np.float32)
    if kind == "crackle":
        y = np.zeros(n, np.float32); idx = rng.integers(0, n, int(dur * 18)); y[idx] = rng.uniform(-1, 1, len(idx)); y = y - ma(y, 3)
        y += ma(x, 200) * 0.6; return (y * 0.5 * np.minimum(1, t * 3) * np.minimum(1, (dur - t) * 3)).astype(np.float32)
    if kind == "steps":
        y = np.zeros(n, np.float32)
        for k2 in range(int(dur * 9)):
            i = int((k2 / 9 + rng.uniform(0, 0.02)) * SR)
            if i < n - 2000: y[i:i + 2000] += (rng.standard_normal(2000) * np.exp(-np.arange(2000) / 300)).astype(np.float32)
        return (ma(y, 6) * 0.7).astype(np.float32)
    if kind == "flutter":
        y = (x - ma(x, 5)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 26 * t))) * 0.35; return (y * np.minimum(1, (dur - t) * 3)).astype(np.float32)
    return np.zeros(n, np.float32)

def sfx_file(name):
    k = ("sfx", name)
    if k not in _C: _C[k] = read_audio(os.path.join(SFXDIR, name + ".wav"))
    return _C[k]

SFX = [  # (absolute time, sound, gain)
    (0.40, "synth:page:0.6", 0.55), (3.0, "synth:wind:2.0", 0.25), (5.0, "synth:wind:3.2", 0.35), (8.2, "synth:crackle:2.8", 0.45),
    (8.45, "pop", 0.35), (9.55, "pop", 0.35), (10.15, "pop", 0.35), (11.0, "synth:steps:2.4", 0.4), (21.0, "whoosh_hi", 0.35),
    (22.3, "whoosh_hi", 0.35), (20.15, "pop", 0.3), (21.5, "pop", 0.3), (29.75, "sting", 0.3), (32.45, "pop", 0.25), (34.85, "pop", 0.35),
    (35.55, "pop", 0.35), (36.25, "pop", 0.35), (39.5, "pop", 0.35), (40.5, "click", 0.5), (41.1, "ding", 0.45), (41.4, "ding", 0.3),
    (43.5, "synth:flutter:0.4", 0.4), (44.35, "synth:flutter:0.4", 0.4), (45.35, "synth:flutter:0.4", 0.4), (48.75, "synth:page:2.4", 0.45),
    (51.05, "thud", 0.45),
]

def _movavg(x, k):
    c = np.cumsum(np.concatenate([[0.0], x.astype(np.float64)])); h = k // 2
    i0 = np.clip(np.arange(len(x)) - h, 0, len(x)); i1 = np.clip(np.arange(len(x)) + h, 0, len(x))
    return ((c[i1] - c[i0]) / np.maximum(1, i1 - i0)).astype(np.float32)

def build_audio(out_wav):
    n = int(TOTAL * SR)
    vo = read_audio(VOICE, 0, VO_END)[:n]; v = np.zeros(n, np.float32); v[:len(vo)] = vo
    fe = int(0.06 * SR); i0 = int(VO_END * SR) - fe
    if 0 < i0 < n: v[i0:i0 + fe] *= np.linspace(1, 0, fe)[: n - i0]; v[i0 + fe:] = 0
    fx = np.zeros(n, np.float32)
    for at, name, g in SFX:
        a = synth(*name.split(":")[1:2], float(name.split(":")[2])) if name.startswith("synth:") else sfx_file(name)
        a = a / max(1e-6, np.abs(a).max()) * g
        i = int(at * SR); m = min(len(a), n - i); fx[i:i + m] += a[:m]
    mu = music_box(TOTAL)[:n]
    env = _movavg(np.abs(v), int(0.35 * SR)); duck = 1 - 0.5 * np.clip(env / (env.max() * 0.15), 0, 1)
    tt = np.arange(n) / SR; fade = np.clip(tt / 1.2, 0, 1) * np.clip((TOTAL - tt) / 1.2, 0, 1)
    mix_ = v + fx * 0.5 + mu * 0.17 * duck * fade
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix_, -1, 1) * 32767).astype(np.int16).tobytes())


# ---------------------------------------------------------------- render
def render_scene(s):
    out = os.path.join(HERE, "build_op", f"seg_{s['id']}.mp4")
    if "--only" in sys.argv and s["id"] not in sys.argv[sys.argv.index("--only") + 1].split(","): return out
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(s["f1"] - s["f0"]):
        img = paper_grain_overlay(FUN[s["id"]](i / FPS, s["D"]), 5, 0.035)
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait(); return out

def main():
    os.makedirs(os.path.join(HERE, "build_op"), exist_ok=True); os.makedirs(os.path.join(HERE, "qc"), exist_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else "stills"
    if mode == "stills":
        only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
        for s in SC:
            if only and s["id"] not in only: continue
            ims = [FUN[s["id"]](u * s["D"], s["D"]).resize((640, 360), Image.LANCZOS) for u in (0.12, 0.5, 0.88)]
            sheet = Image.new("RGB", (1920, 360)); [sheet.paste(im, (i * 640, 0)) for i, im in enumerate(ims)]
            sheet.save(os.path.join(HERE, "qc", f"op_{s['id']}.png"))
        print("stills ok"); return
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 6
    with Pool(jobs) as pool:
        pool.map(render_scene, sorted(SC, key=lambda s: -(s["f1"] - s["f0"])))
    lst = os.path.join(HERE, "build_op", "segs.txt")
    with open(lst, "w") as f:
        for s in SC: f.write(f"file 'seg_{s['id']}.mp4'\n")
    wav = os.path.join(HERE, "build_op", "mix_raw.wav"); build_audio(wav)
    out = os.path.join(EP, "11_EXPORT", "EP005_apertura_v02.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", "acompressor=threshold=0.25:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.8:level=false", "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-shortest", out], check=True)
    print("done", out, f"{TOTAL:.2f}s")

if __name__ == "__main__":
    main()
