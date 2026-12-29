# -*- coding: utf-8 -*-
"""EP006 «La Villa, 1966» — full episode: opening SH01–SH21 + shots B01… for lines 16–105.
    python full.py list | stills [ids-prefix] | preview FIRST LAST | render [--jobs N] [--only ids] [--final]
"""
import os, sys, json, math, random, subprocess, wave
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import opening as OP
from opening import (cam, paper, plaster, text_box, callout, papa_carry, back_walker, calzada_bg, close_bg, atrio_bg, picado_row, NIGHT_L, wt, L0, TL, cache, FPS)
from villa2 import *
from places2 import shout, church_exterior
from castgen import pick, GROUPS
import polish as PL
from PIL import ImageDraw

EP = os.path.dirname(HERE)
def L1(n): return TL[n]["end"]
DAY_L = None; WARM_L = ((255, 190, 120), 0.08); SEPIA_L = ((150, 110, 70), 0.25)

def person(pen, who, P, x, g, h, light=None, view="front"): return PL.draw_pro(pen, who, P, x, g, h, light, view=view)
def act(pen, who, x, g, h, t, seed=0.0, light=None, view="front", **e): return person(pen, who, PL.alive(t, seed, **e), x, g, h, light, view)
def walker(pen, who, x, g, h, t, seed=0.0, light=None, view="front", speed=4.2, **e): return person(pen, who, PL.walk2(t, speed, seed, **e), x, g, h, light, view)
OVER = []   # screen-space overlays (captions, stamps) drawn after the camera move
def caption(pen, tg, at, text, pos=(960, 110), size=52, box=(30, 30, 50), fname="palab.ttf"):
    u = prog(tg, at - 0.15, at + 0.2)
    if u > 0: OVER.append(lambda p: text_box(p, pos, text, int(size * back_out(u)), int(255 * clamp(u * 2)), fname, (250, 242, 220), box))
def stamp(pen, t, at, text, pos=(1560, 150), fs=56):
    u = prog(t, at, at + 0.35)
    if u > 0: OVER.append(lambda p: date_stamp(p, pos[0], pos[1], text, lerp(1.3, 1.0, ease_out(u)), int(255 * clamp(u * 3)), fs))
def bg(key, fn):
    def make():
        img = Image.new("RGB", (W, H)); pen = Pen(); fn(pen); return composite(img, pen.result())
    return cache(key, make).copy()
def fin(img, pen): return composite(img, pen.result())

def year_card(t, D, y0, y1, a=0.4, b=2.0, title="AÑO"):
    img = plaster().copy(); pen = Pen()
    u = ease_io(prog(t, a, b)); year = int(round(lerp(y0, y1, u))); cx, cy = 960, 560
    pen.poly([(cx - 330, cy - 330), (cx + 330, cy - 330), (cx + 330, cy + 330), (cx - 330, cy + 330)], fill=(60, 40, 30, 50), outline=None)
    pen.poly([(cx - 300, cy - 360), (cx + 300, cy - 360), (cx + 300, cy - 260), (cx - 300, cy - 260)], fill=(150, 46, 40), outline=INK, w=5)
    pen.poly([(cx - 300, cy - 260), (cx + 300, cy - 260), (cx + 300, cy + 300), (cx - 300, cy + 300)], fill=(246, 240, 224), outline=INK, w=5)
    label(pen, (cx, cy - 310), title, 46, 255, "georgiab.ttf", (250, 240, 224), 0)
    done = year == y1
    label(pen, (cx, cy + 30), str(year), int(230 * (1 + 0.12 * (1 - prog(t, b, b + 0.3)))) if done else 230, 255, "palab.ttf", (160, 40, 40) if done else INK, 0)
    if a < t < b + 0.05:
        for j in range(3):
            ph = ((t * 6 + j / 3) % 1.0); fx = cx + ph * 700 + j * 30; fy = cy - 100 - ph * 500 + ph * ph * 300
            spr = Pen((300, 300)); spr.poly([(40, 40), (260, 40), (260, 260), (40, 260)], fill=(246, 240, 224), outline=INK, w=4)
            pen.paste(spr.img.rotate(ph * 260 + j * 40, resample=Image.BICUBIC), (fx, fy))
    return cam(fin(img, pen), lerp(1.0, 1.08, ease_io(t / D)))


# ---------------------------------------------------------------- registry
SHOTS = []
_last = [OP.CUTS[-1]]
def shot(end, look=("paper", "paper", None), sid=None):
    def deco(fn):
        a = _last[0]; b = end
        assert b > a + 0.3, (fn.__name__, a, b)
        SHOTS.append((sid or fn.__name__, a, b, fn, look)); _last[0] = b
        return fn
    return deco

JD_ADULT = pick("nahua", 0); OBISPO = "clero_05"; SOLANA = pick("hombre60", 9); BOMBER = pick("anos20", 0)
NIGHT = ("night", "night", "fog"); CANDLE = ("candle", "candle", "dust"); DAY = ("day", "day", None); PAPER = ("paper", "paper", None)
WARM = ("warm", "warm", "dust"); SEP = ("paper", "sepia", None); DAWN = ("warm", "warm", "dust")


# ================================================================ PART 1 — 1531 (lines 16–23)
@shot(wt(16, "hay que"), NIGHT)
def B01(t, D):  # millions arriving every December
    img, pen = atrio_bg(t)
    for r, (y, n, s) in enumerate(((860, 24, 0.42), (900, 20, 0.55), (950, 17, 0.72), (1020, 13, 0.95), (1110, 10, 1.25))):
        crowd_back(pen, t, y, n, s, seed=60 + r, light=NIGHT_L, candles=0.35, sway=0.6)
    caption(pen, L0(16) + t, wt(16, "millones"), "millones de peregrinos cada diciembre", (960, 120))
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.45), "pull", "high", 0.8)

@shot(L1(16), PAPER)
def B02(t, D): return year_card(t, D, 1966, 1531, 0.3, 1.6)

def jd_walk(pen, x, g, h, t, light=None, **e): return walker(pen, JD_ADULT, x, g, h, t, 0.7, light, speed=3.6, **e)

@shot(wt(17, "la Virgen"), DAWN)
def B03(t, D):
    img = bg("tep0", lambda p: tepeyac(p, 0.0, 0.7)); pen = Pen()
    jd_walk(pen, lerp(520, 760, t / D), 1000, 520, t, ((255, 200, 150), 0.1), gaze=(0.6, -0.4), smile=0.3)
    stamp(pen, t, 0.4, "9–12 DE DICIEMBRE DE 1531", (1360, 150), 44)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.6), "drift")

@shot(L1(17), DAWN)
def B04(t, D):
    tg = T0("B04") + t
    img = bg("tep1", lambda p: tepeyac(p, 1.0, 0.7)); pen = Pen()
    apparition(pen, 960, 300, 0.7, ease_io(prog(t, 0.2, 1.4)), t)
    act(pen, JD_ADULT, 700, 1080, 640, t, 1.0, ((255, 210, 150), 0.08), turn=0.4, gaze=(0.6, -1), mouth="awe", sparkle=1.0, brow_shape="raised",
        emote="sparkle", emote_u=prog(t, 1.2, 1.5))
    caption(pen, tg, wt(17, "Juan Diego"), "Juan Diego", (520, 180)); caption(pen, tg, wt(17, "Tepeyac"), "cerro del Tepeyac", (1380, 180))
    return PL.camera(fin(img, pen), t, D, "full", (0.5, 0.52), "push", "low", 0.7)

@shot(wt(18, "fray"), DAWN)
def B05(t, D):  # over the shoulder of Juan Diego toward the light
    img = bg("tep1", lambda p: tepeyac(p, 1.0, 0.7)); pen = Pen()
    apparition(pen, 1100, 330, 0.75, 1.0, t)
    PL.over_shoulder(pen, JD_ADULT, "left", 1500, ((255, 200, 140), 0.12))
    for i in range(3):
        ph = (t * 0.7 + i / 3) % 1; pen.ellipse(1100 - ph * 500, 330 + ph * 260, 10 + ph * 8, 10 + ph * 8, fill=(255, 236, 170, int(200 * (1 - ph))), outline=None, w=0)
    return PL.camera(fin(img, pen), t, D, "wide", (0.55, 0.5), "push", None, 0.5)

def bishop_scene(t, actors, look_kid=0.0):
    img = bg("colonial", lambda p: colonial_room(p, 0)); pen = Pen()
    table(pen, 1150, 1650, 880, 120, (120, 84, 56))
    return img, pen

@shot(L1(18), WARM)
def B06(t, D):
    tg = T0("B06") + t
    img, pen = bishop_scene(t, None)
    act(pen, OBISPO, 1400, 1050, 600, t, 2.0, None, turn=-0.4, mouth="X", smile=0.2, brows=0.3)
    act(pen, JD_ADULT, 640, 1060, 560, t, 1.0, None, turn=0.45, mouth="talk", gaze=(0.8, -0.2), armR=(40, 70, "open"))
    caption(pen, tg, wt(18, "fray"), "fray Juan de Zumárraga", (1400, 160))
    u = prog(tg, wt(18, "templo") - 0.3, wt(18, "templo") + 0.2)
    if u > 0:  # thought bubble: a little temple
        s = back_out(u); bx, by = 820, 330
        pen.ellipse(bx, by, 170 * s, 120 * s, fill=(250, 246, 236), outline=INK, w=4)
        pen.poly([(bx - 70 * s, by + 50 * s), (bx + 70 * s, by + 50 * s), (bx + 70 * s, by - 20 * s), (bx, by - 70 * s), (bx - 70 * s, by - 20 * s)], fill=CANTERA, outline=INK, w=3)
        pen.line([(bx, by - 70 * s), (bx, by - 100 * s)], INK, 4); pen.line([(bx - 12 * s, by - 88 * s), (bx + 12 * s, by - 88 * s)], INK, 4)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.55), "drift")

@shot(L1(19), WARM)
def B07(t, D):
    img, pen = bishop_scene(t, None)
    act(pen, OBISPO, 960, 1180, 760, t, 2.0, None, turn=-0.1, mouth="X", smile=-0.2, brow_shape="raised", brows=0.6, armR=(60, 100, "point"),
        emote="?", emote_u=prog(t, 0.3, 0.6))
    caption(pen, T0("B07") + t, wt(19, "prueba"), "«una prueba»", (960, 120), fname="palai.ttf")
    return PL.camera(fin(img, pen), t, D, "medium_close", (0.5, 0.56), "push", "high", 0.5)

@shot(wt(20, "cortó"), DAWN)
def B08(t, D):
    img = bg("tep_f", lambda p: tepeyac(p, 0.6, True)); pen = Pen()
    jd_walk(pen, lerp(400, 820, t / D), lerp(1040, 900, t / D), 480, t, ((200, 210, 255), 0.12), gaze=(0.5, -0.5))
    stamp(pen, t, 0.2, "12 DE DICIEMBRE DE 1531", (1380, 150), 44)
    return PL.camera(fin(img, pen), t, D, "wide", (0.45, 0.6), "pan_r", None, 0.6)

@shot(wt(20, "las guardó"), DAWN)
def B09(t, D):
    tg = T0("B09") + t
    img = Image.new("RGB", (W, H)); pen = Pen(); tepeyac(pen, 0.8, True, ease_io(prog(t, 0.1, 1.6)))
    act(pen, JD_ADULT, 520, 1080, 620, t, 1.0, None, turn=0.5, gaze=(0.8, 0.2), mouth="awe", sparkle=1, brow_shape="raised")
    caption(pen, tg, wt(20, "rosas"), "rosas… en pleno invierno", (1300, 150))
    for i in range(5):  # frost sparkles
        ph = (t * 0.5 + i / 5) % 1; pen.ellipse(700 + i * 220, 560 + ph * 300, 3, 3, fill=(255, 255, 255, int(200 * (1 - ph))), outline=None, w=0)
    return PL.camera(fin(img, pen), t, D, "full", (0.45, 0.55), "push")

@shot(L1(20), DAWN)
def B10(t, D):  # roses gathered in the tilma, off to the bishop
    img = bg("tep2", lambda p: tepeyac(p, 0.9, True, 0.5)); pen = Pen()
    x = lerp(600, 1500, ease_io(t / D))
    o = jd_walk(pen, x, 1020, 560, t, None, armL={"target": (x - 10, 1020 - 190), "hand": "fist"}, armR={"target": (x + 40, 1020 - 190), "hand": "fist"}, smile=0.6, sparkle=0.8)
    ramo(pen, x + 15, 1020 - 70, 0.7, t, "rosas", 3, sway=False)
    return PL.camera(fin(img, pen), t, D, "wide", (0.55, 0.55), "pan_r", None, 0.8)

@shot(L1(21), CANDLE)
def B11(t, D):  # the tilma opens
    tg = T0("B11") + t
    img, pen = bishop_scene(t, None)
    ou = prog(t, 0.2, 1.4); iu = prog(tg, wt(21, "la imagen") - 0.3, wt(21, "apareció") + 0.3)
    warm_glow(pen, 960, 520, 700, int(80 * iu), (255, 220, 140))
    tilma(pen, 960, 560, 0.95, ou, t, iu, prog(t, 0.3, 1.8))
    act(pen, OBISPO, 1560, 1120, 640, t, 2.0, None, turn=-0.6, mouth="awe" if iu > 0.2 else "X", sparkle=iu, brow_shape="raised", brows=0.8,
        emote="!" if iu > 0.3 else None, emote_u=prog(tg, wt(21, "apareció"), wt(21, "apareció") + 0.3))
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "push", None, 1.2)

@shot(L1(22), CANDLE)
def B12(t, D):
    img = plaster().copy(); pen = Pen(); vgrad(pen, 0, H, (90, 60, 60), (140, 90, 70), 8)
    warm_glow(pen, 960, 520, 800, 70)
    for i in range(14):
        x = 140 + i * 125; veladora(pen, x, 1040 - (i % 2) * 40, 1.1, t, seed=i)
    tear_calendar(pen, 960, 500, 12, "diciembre", "", 1.2, 0, red=True)
    caption(pen, T0("B12") + t, wt(22, "la fecha"), "la fecha más grande de la fe mexicana", (960, 880))
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "push")

@shot(L1(23), DAY)
def B13(t, D):  # everybody wanted to reach the Tepeyac
    img = bg("tep_day", lambda p: (tepeyac(p, 1.0, False), basilica(p, 960, 380, 0.16, "day", 0))); pen = Pen()
    rnd = random.Random(2)
    for i in range(26):
        u = ((t * 0.05 + i / 26) % 1); x = lerp(rnd.uniform(0, W), 960, u); y = lerp(1080, 420, u)
        tiny_walker(pen, x, y, lerp(70, 18, u), "day", seed=i)
    caption(pen, T0("B13") + t, wt(23, "una vez"), "aunque fuera una vez en la vida", (960, 120))
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "tilt_up", None, 0.6)


# ================================================================ PART 2 — la Antigua Basílica (24–29)
@shot(L1(24), DAY)
def B14(t, D):
    img = paper().copy(); pen = Pen()
    basilica_nueva(pen, 960, 900, 0.85, "day", 1.0)
    ink_cross(pen, 960, 560, 480, prog(t, 2.6, 3.4), ACCENT, 40)
    stamp(pen, t, 2.9, "1966: TODAVÍA NO EXISTÍA", (960, 130), 46)
    caption(pen, T0("B14") + t, wt(24, "la redonda"), "la redonda, la moderna", (1500, 940), 40)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "drift")

def basil_day(pen, t, s=0.9, sink=0.0):
    vgrad(pen, 0, 900, (150, 196, 226), (240, 226, 196), 12); atrio_ground(pen, 860, "day")
    basilica(pen, 960, 860, s, "day", 0)

@shot(wt(25, "un templo"), CANDLE)
def B15(t, D):
    img = Image.new("RGB", (W, H)); pen = Pen(); altar_1921(pen, t, 0, 0)
    crowd_back(pen, t, 1060, 10, 1.25, seed=71, light=((120, 80, 50), 0.15), candles=0.3)
    caption(pen, T0("B15") + t, wt(25, "Antigua"), "la Antigua Basílica", (960, 100))
    return PL.camera(fin(img, pen), t, D, "full", (0.5, 0.45), "push")

@shot(L1(25), DAY)
def B16(t, D):
    tg = T0("B16") + t
    img = bg("basday", lambda p: basil_day(p, 0)); pen = Pen()
    stamp(pen, tg - T0("B16"), wt(25, "1709") - T0("B16"), "1709", (1600, 160), 80)
    caption(pen, tg, wt(25, "doscientos"), "más de 250 años", (360, 160))
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.45), "tilt_up", "low", 0.6)

@shot(L1(26), DAY)
def B17(t, D):
    tg = T0("B17") + t
    img = bg("basday", lambda p: basil_day(p, 0)); pen = Pen()
    callout(pen, tg, wt(26, "torres"), (1360, 300), (1650, 200), "torres"); callout(pen, tg, wt(26, "cúpulas"), (960, 220), (560, 160), "cúpulas")
    sq = prog(tg, wt(26, "muy pequeño") - 0.2, wt(26, "muy pequeño") + 0.8)
    if sq > 0:
        for r, (y, n, s) in enumerate(((900, 26, 0.6), (980, 20, 0.85), (1080, 14, 1.15))):
            crowd_back(pen, t, y + (1 - ease_out(sq)) * 300, n, s, seed=80 + r, candles=0, sway=1.5)
        caption(pen, tg, wt(26, "muy pequeño") + 0.4, "¡ya no cabía tanta gente!", (960, 120), box=(120, 40, 40))
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "handheld" if sq > 0 else "drift")

@shot(L1(27), PAPER)
def B18(t, D):  # the soft ground: the temple sinking
    tg = T0("B18") + t
    img = paper().copy(); pen = Pen()
    for j, c in enumerate(((150, 120, 90), (130, 104, 80), (110, 92, 72))):
        y0 = 820 + j * 90; pen.poly(smooth([(-20, y0 + math.sin(t + j) * 6), (500, y0 + 18), (1000, y0 - 10), (1500, y0 + 14), (1940, y0)], 6) + [(1940, H), (-20, H)], fill=c, outline=INK, w=3)
    sink = ease_io(prog(tg, wt(27, "hundiendo") - 0.6, L1(27)))
    sub = Pen(); basilica(sub, 960, 830, 0.72, "day", 0); lay = sub.result().rotate(-3 * sink, center=(960, 830), resample=Image.BICUBIC)
    lay = lay.transform(lay.size, Image.AFFINE, (1, 0, 0, 0, 1, -60 * sink), resample=Image.BICUBIC)
    pen.img.alpha_composite(lay.resize((W * SS, H * SS)))
    cracks(pen, 960, 700 + 60 * sink, 1.4, sink, 2)
    for x in (560, 1360):
        u = prog(tg, wt(27, "blando"), wt(27, "blando") + 0.5); pen.line([(x, 540), (x, 540 + 140 * u)], ACCENT, 10)
        if u > 0.9: pen.poly([(x - 26, 680), (x + 26, 680), (x, 720)], fill=ACCENT, outline=None)
    caption(pen, tg, wt(27, "blando"), "suelo blando", (960, 1000), 46)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "drift")

@shot(L1(28), NIGHT)
def B19(t, D):  # nobody wanted to miss it
    img = close_bg(t); pen = Pen()
    for who, x, h, sd in (("abuela_g", 560, 560, 0), ("mama", 1380, 580, 2)):
        walker(pen, who, x, 1100, h, t, sd, NIGHT_L, smile=0.7, mouth="smile_open", sparkle=0.8)
    img = fin(img, pen)
    img, _ = papa_carry(img, t, 960, 1110, 600, NIGHT_L)
    return PL.camera(img, t, D, "full", (0.5, 0.55), "pull")

@shot(wt(29, "en las escaleras"), NIGHT)
def B20(t, D):
    img, pen = atrio_bg(t)
    for r, (y, n, s) in enumerate(((870, 26, 0.45), (920, 22, 0.6), (990, 17, 0.8), (1080, 12, 1.1))):
        crowd_back(pen, t, y, n, s, seed=90 + r, light=NIGHT_L, candles=0.4, sway=0.5)
    caption(pen, T0("B20") + t, wt(29, "atrio"), "en el atrio", (960, 120))
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.45), "pan_l", "high", 0.6)

def hill_stairs(pen, t):
    night_sky(pen, t, horizon=H, moon=(1700, 140))
    pen.poly(smooth([(-50, 600), (400, 380), (900, 280), (1400, 380), (1980, 640), (1980, 1080), (-50, 1080)], 6), fill=(70, 66, 84), outline=INK, w=4)
    for i in range(14):
        y = 1080 - i * 52; w_ = 520 - i * 22
        pen.poly([(900 - w_ / 2, y), (900 + w_ / 2, y), (900 + w_ / 2 - 8, y - 30), (900 - w_ / 2 + 8, y - 30)], fill=(110, 104, 116), outline=INK, w=3)
    pen.poly([(860, 330), (940, 330), (940, 260), (900, 230), (860, 260)], fill=(140, 130, 140), outline=INK, w=3)

@shot(wt(29, "o en las calles"), NIGHT)
def B21(t, D):
    img = bg("stairs", lambda p: hill_stairs(p, 0)); pen = Pen()
    rnd = random.Random(4)
    for i in range(16):
        k = rnd.randint(0, 12); y = 1080 - k * 52 - 26; x = 900 + rnd.uniform(-200, 200) * (1 - k / 16)
        tiny_walker(pen, x, y, 70 - k * 3, "night", seed=i)
    caption(pen, T0("B21") + t, wt(29, "escaleras"), "en las escaleras del cerro", (960, 120))
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "tilt_up", "low", 0.6)

@shot(L1(29), NIGHT)
def B22(t, D):
    img = bg("street_n", lambda p: street(p, 0, "night", cars=False)); pen = Pen()
    for i, (grp, x, sd) in enumerate((("anciano", 340, 1), ("campesina", 640, 2), ("campesino", 1000, 3), ("mujer60", 1300, 4), ("nino", 1560, 5))):
        who = pick(grp, i + 3)
        act(pen, who, x, 1060, 470 if grp != "nino" else 340, t, sd, NIGHT_L, eyes="closed" if i % 2 else "open", smile=0.5, armR=(30, 90, "fist"))
        candle(pen, x + 60, 1000, 1.3, t, seed=i)
    pen.poly([(240, 1000), (1700, 1000), (1700, 1080), (240, 1080)], fill=(120, 60, 60, 200), outline=INK, w=3)  # blankets on the curb
    caption(pen, T0("B22") + t, wt(29, "con tal de"), "con tal de estar cerca de la Virgen", (960, 120))
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.6), "pan_r", None, 0.5)


# ================================================================ PART 3 — the causeways (30–41)
@shot(L1(30), PAPER)
def B23(t, D):
    img = Image.new("RGB", (W, H)); pen = Pen(); valle_map(pen, 0, prog(t, 0.2, 0.8), t)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.45), "push")

@shot(L1(31), NIGHT)
def B24(t, D):
    img = calzada_bg(t); pen = Pen(); OP.night_sky_twinkle(pen, t)
    caption(pen, T0("B24") + t, wt(31, "Calzada"), "Calzada de los Misterios", (960, 260), 58)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.55), "push", None, 0.6)

@shot(L1(32), PAPER)
def B25(t, D):
    tg = T0("B25") + t
    img = Image.new("RGB", (W, H)); pen = Pen(); valle_map(pen, ease_io(prog(tg, wt(32, "unía"), L1(32) - 0.3)), 1.0, t)
    stamp(pen, t, 0.3, "ANTES DE 1521", (1480, 900), 44)
    return PL.camera(fin(img, pen), t, D, "full", (0.5, 0.5), "tilt_up", None, 0.5)

def monument_row(pen, t, shown=15, crossed=0, mode="day"):
    vgrad(pen, 0, 620, (150, 196, 226) if mode == "day" else (30, 34, 66), (236, 220, 190) if mode == "day" else (70, 70, 110), 10)
    pen.poly([(0, 600), (W, 600), (W, H), (0, H)], fill=(190, 176, 146) if mode == "day" else (60, 58, 74), outline=INK, w=3)
    nums = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV"]
    for i in range(15):
        if i >= shown: break
        x = 80 + i * 126; y = 960 + (i % 2) * 50
        u = clamp(shown - i)
        monumento(pen, x, y, 0.56 * back_out(min(1, u)), mode, nums[i], worn=0.3)
        if i < crossed: ink_cross(pen, x, y - 150, 130, 1.0, ACCENT, 18)

@shot(wt(33, "uno por cada"), DAY)
def B26(t, D):
    img = Image.new("RGB", (W, H)); pen = Pen(); monument_row(pen, t, prog(t, 0.6, D - 0.4) * 15 + 0.01)
    stamp(pen, t, 0.2, "1675", (960, 220), 90)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.6), "drift")

def rosary(pen, hand, t, s=1.0):
    for i in range(12):
        a = i / 12 * 2 * math.pi; pen.ellipse(hand[0] + math.cos(a) * 30 * s, hand[1] + 40 * s + math.sin(a) * 40 * s, 4 * s, 4 * s, fill=(90, 60, 40), outline=None, w=0)
    pen.line([(hand[0], hand[1] + 80 * s), (hand[0], hand[1] + 110 * s)], (90, 60, 40), 3 * s); pen.line([(hand[0] - 9 * s, hand[1] + 92 * s), (hand[0] + 9 * s, hand[1] + 92 * s)], (90, 60, 40), 3 * s)

@shot(L1(33), DAY)
def B27(t, D):  # pilgrims praying as they walk past a monument
    img = bg("calz_day_c", lambda p: (vgrad(p, 0, 640, (150, 196, 226), (236, 220, 190)), p.poly([(0, 620), (W, 620), (W, H), (0, H)], fill=(196, 180, 150), outline=None),
                                      monumento(p, 1500, 960, 1.3, "day", "III", worn=0.4))); pen = Pen()
    for i, (grp, k, x) in enumerate((("campesina", 4, 420), ("anciano", 1, 780), ("campesino", 7, 1100))):
        o = walker(pen, pick(grp, k), x + t * 30, 1060, 560, t, i, None, speed=3.2, eyes="closed", mouth="talk", armR={"target": (x + t * 30 + 40, 1060 - 300), "hand": "fist"})
        rosary(pen, o["handR"], t)
    caption(pen, T0("B27") + t, wt(33, "rezando"), "rezando mientras caminaban", (760, 140))
    return PL.camera(fin(img, pen), t, D, "full", (0.5, 0.55), "pan_r", None, 0.3)

@shot(L1(34), DAY)
def B28(t, D):  # the 19th-century railway damages the monuments
    tg = T0("B28") + t
    img = bg("calz_rail", lambda p: (vgrad(p, 0, 640, (150, 196, 226), (236, 220, 190)), p.poly([(0, 620), (W, 620), (W, H), (0, H)], fill=(196, 180, 150), outline=None))); pen = Pen()
    dmg = prog(tg, wt(34, "dañados") - 0.4, wt(34, "dañados") + 0.6)
    for i, x in enumerate((300, 900, 1500)): monumento(pen, x, 740, 0.7, "day", None, worn=1.0 + 3 * dmg)
    if dmg > 0: cracks(pen, 900, 600, 0.9, dmg, 9)
    tren(pen, lerp(-600, 2500, prog(t, 0.0, D)), 960, 1.1, t)
    stamp(pen, t, 0.3, "SIGLO XIX", (1600, 140), 50)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "handheld")

@shot(wt(35, "algunos ya"), DAY)
def B29(t, D):
    img = Image.new("RGB", (W, H)); pen = Pen(); monument_row(pen, t, 15, int(prog(t, 0.3, D - 0.6) * 7 + 0.001))
    caption(pen, T0("B29") + t, wt(35, "ocho"), "quedaban 8 de los 15", (960, 150), 56, (120, 40, 40))
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.55), "drift")

@shot(L1(35), NIGHT)
def B30(t, D):
    img = close_bg(t); pen = Pen()
    walker(pen, pick("campesino", 2), 640, 1120, 640, t, 1, NIGHT_L, speed=3.4, gaze=(-0.6, -0.4), smile=0.4)
    walker(pen, pick("campesina", 5), 1180, 1110, 600, t, 2, NIGHT_L, speed=3.4, gaze=(-0.8, -0.4), smile=0.4)
    return PL.camera(fin(img, pen), t, D, "full", (0.4, 0.5), "orbit")

def avenue(pen, t, mode="day"):
    vgrad(pen, 0, 560, (150, 196, 226), (236, 220, 190), 10)
    pen.poly([(0, 560), (W, 560), (W, H), (0, H)], fill=(170, 160, 140), outline=None)
    pen.poly([(VPX - 400, 560), (VPX + 400, 560), (W + 900, H), (-900, H)], fill=(130, 126, 120), outline=None)
    for j in range(10): pen.line([(VPX, 560), (VPX + (j - 4.5) * 400, H)], (150, 146, 140), 2)
    basilica(pen, VPX, 570, 0.22, "day", 0)
    for z, X in ((40, -12), (28, 12), (18, -13), (12, 13), (8, -14)):
        x, y, k = cz(X, z); tree(pen, x, y + (560 - HOR - 14) * 0, k / 160, "day", seed=z)

@shot(L1(36), DAY)
def B31(t, D):
    img = bg("avenue", lambda p: avenue(p, 0)); pen = Pen()
    caption(pen, T0("B31") + t, wt(36, "Calzada de Guadalupe"), "Calzada de Guadalupe", (960, 200), 58)
    stamp(pen, t, 1.6, "FINALES DEL SIGLO XVIII", (1500, 900), 40)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "push", None, 0.6)

@shot(L1(37), DAY)
def B32(t, D):
    tg = T0("B32") + t
    img = bg("street_d", lambda p: street(p, 0, "day", cars=False)); pen = Pen()
    if tg < wt(37, "las familias") + 0.6: camion(pen, lerp(-400, 2300, prog(tg, L0(37), wt(37, "las familias") + 0.6)), 1000, 1.1, (70, 110, 150), t)
    fu = prog(tg, wt(37, "las familias"), wt(37, "las familias") + 0.4)
    if fu > 0:
        for i, (grp, k, x) in enumerate((("mujer60", 3, 520), ("hombre60", 5, 820), ("nina", 7, 1060))):
            o = walker(pen, pick(grp, k), x + 30 * t, 1060, 520 if grp != "nina" else 380, t, i, None, smile=0.6)
            if i == 0: basket_ = o["handR"]; pen.poly(ell(basket_[0], basket_[1] + 40, 70, 40), fill=(190, 140, 80), outline=INK, w=3)
    bu = prog(tg, wt(37, "estandartes") - 0.3, wt(37, "estandartes"))
    if bu > 0:
        for i, x in enumerate((1300, 1500, 1700)): estandarte(pen, x, 1060, 0.9 * back_out(bu), t + i, ["PUEBLA", "TLAXCALA", "HIDALGO"][i])
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.55), "pan_r", None, 0.5)

@shot(L1(38), PAPER)
def B33(t, D):
    img = Image.new("RGB", (W, H)); pen = Pen(); centro_map(pen, 0.0, t)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "pull")

@shot(L1(39), PAPER)
def B34(t, D):
    img = Image.new("RGB", (W, H)); pen = Pen(); centro_map(pen, prog(t, 0.0, D - 0.2), t)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "drift")

@shot(L1(40), DAY)
def B35(t, D):  # walking for days: blankets, pots, the village Virgin carried in front
    tg = T0("B35") + t
    def bgf(p):
        vgrad(p, 0, 700, (236, 196, 150), (240, 226, 196)); p.poly(smooth([(-50, 700), (400, 600), (900, 660), (1500, 580), (1980, 680), (1980, 1080), (-50, 1080)], 6), fill=(190, 170, 120), outline=INK, w=3)
        for x, s in ((300, 0.8), (1600, 1.0)): nopal(p, x, 760, s)
    img = bg("camino", bgf); pen = Pen()
    off = t * 60
    estandarte(pen, 1500 + off * 0.2, 1060, 1.1, t, "SAN JUAN")
    for i, (grp, k, x) in enumerate((("campesino", 9, 1250), ("campesina", 8, 1000), ("anciano", 4, 760), ("campesino", 12, 520), ("campesina", 14, 300))):
        o = walker(pen, pick(grp, k), x + off * 0.2, 1070, 520, t, i, None, speed=3.0, smile=0.4, mouth="X")
        if i == 1: olla(pen, o["handR"][0], o["handR"][1] + 50, 1.0)
        if i == 3: pen.poly(ell(o["handL"][0], o["handL"][1] + 20, 60, 30, 20), fill=(120, 60, 60), outline=INK, w=3)
    caption(pen, tg, wt(40, "cobijas"), "cobijas, ollas…", (520, 150), 46); caption(pen, tg, wt(40, "la imagen"), "…y la Virgen de su pueblo", (1380, 150), 46)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.55), "pan_r", None, 0.4)

@shot(wt(41, "y algunos"), DAY)
def B36(t, D):  # pilgrim cyclists
    img = bg("street_d", lambda p: street(p, 0, "day", cars=False)); pen = Pen()
    for i in range(3):
        x = lerp(-300, 2200, (t / D + i * 0.18) % 1.2); bicicleta(pen, x, 1060, 1.1, t + i)
        walker(pen, pick("hombre60", 12 + i), x, 1000, 380, t * 2, i, None, armL=(70, 60, "fist"), armR=(70, 60, "fist"), smile=0.6, noshadow=True)
        estandarte(pen, x - 60, 860, 0.45, t + i, None)
    caption(pen, T0("B36") + t, wt(41, "bicicleta"), "en bicicleta", (960, 140))
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.6), "handheld")

@shot(L1(41), NIGHT)
def B37(t, D):  # the last stretch on her knees — a promise (manda)
    tg = T0("B37") + t
    img, pen = atrio_bg(t, 0)
    crowd_back(pen, t, 880, 20, 0.6, seed=110, light=NIGHT_L, candles=0.4)
    who = pick("campesina", 3)
    x = lerp(1300, 1100, t / D)
    o = person(pen, who, PL.alive(t, 1, legL=(80, 150), legR=(80, 150), eyes="closed", tears=0.7, brow_shape="sad", mouth="X", armR={"target": (x + 40, 1080 - 330), "hand": "fist"},
                                     armL={"target": (x - 10, 1080 - 330), "hand": "fist"}, turn=-0.4), x, 1150, 640, NIGHT_L)
    veladora(pen, o["handR"][0] + 10, o["handR"][1] + 60, 1.1, t, seed=3)
    caption(pen, tg, wt(41, "manda"), "para cumplir una manda", (760, 160))
    return PL.camera(fin(img, pen), t, D, "full", (0.55, 0.6), "push", "low", 0.5)


# ================================================================ PART 4 — Juan Diegos y Marías (42–50)
def home(pen, t, mode="day"): room(pen, t, mode, window=True, bed=False, saint=True, floor_y=820)

@shot(L1(42), WARM)
def B38(t, D):
    img = bg("home", lambda p: home(p, 0)); pen = Pen()
    o = act(pen, "mama", 760, 1080, 600, t, 1, None, turn=0.3, gaze=(0.6, 0.6), mouth="X", smile=0.6, armR=(60, 70, "fist"), armL=(50, 80, "fist"))
    pen.line([(o["handR"][0], o["handR"][1]), (o["handL"][0], o["handL"][1])], (40, 30, 30), 2)
    pen.poly([(1150, 420), (1450, 420), (1450, 840), (1150, 840)], fill=AGAVE, outline=INK, w=4)  # the little ayate hanging
    mini_virgen(pen, 1300, 620, 0.5); pen.line([(1300, 300), (1150, 420)], INK, 3); pen.line([(1300, 300), (1450, 420)], INK, 3)
    return PL.camera(fin(img, pen), t, D, "full", (0.5, 0.55), "drift")

@shot(L1(43), WARM)
def B39(t, D):
    tg = T0("B39") + t
    img = bg("home", lambda p: home(p, 0)); pen = Pen()
    u1 = back_out(prog(t, 0.15, 0.55)); u2 = back_out(prog(tg, min(wt(43, "Marías"), T0("B39") + 1.5) - 0.3, min(wt(43, "Marías"), T0("B39") + 1.5)))
    if u1 > 0.02: act(pen, "jd", 760, 1060, 560 * u1, t, 0.3, None, mouth="smile_open", sparkle=1, emote="sparkle", emote_u=u1 - 0.5)
    if u2 > 0.02: act(pen, "maria", 1160, 1060, 540 * u2, t, 1.1, None, mouth="smile_open", sparkle=1, emote="heart", emote_u=u2 - 0.5)
    return PL.camera(fin(img, pen), t, D, "full", (0.5, 0.6), "push")

COSTUME = [("calzón", "calzón"), ("camisa", "camisa de manta"), ("huaraches", "huaraches"), ("sombrerito", "sombrerito de palma"), ("ayate", "ayate con la Virgen")]
@shot(L1(44), PAPER)
def B40(t, D):  # the costume, piece by piece
    tg = T0("B40") + t
    img = paper().copy(); pen = Pen()
    picado_row(pen, 40, t, 40, 8, 64)
    act(pen, "jd", 960, 1040, 620, t, 0.3, None, mouth="smile_open", sparkle=0.8)
    pos = [(470, 760), (470, 470), (1450, 900), (1450, 280), (1450, 600)]
    anchors = [(960, 880), (930, 700), (930, 1020), (960, 440), (1050, 680)]
    for (w_, text), p, a in zip(COSTUME, pos, anchors):
        callout(pen, tg, wt(44, w_), a, p, text, 44)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "drift")

@shot(L1(45), WARM)
def B41(t, D):  # mamá paints the little moustache
    img = bg("home", lambda p: home(p, 0)); pen = Pen()
    o = act(pen, "jd", 1060, 1250, 760, t, 0.3, None, mouth="smile_open" if t > D * 0.5 else "X", eyes="happy" if t > D * 0.5 else "open", turn=-0.3,
            emote="sparkle", emote_u=prog(t, D * 0.5, D * 0.5 + 0.3), sweat=0.0)
    m = o["mouth"]
    act(pen, "mama", 560, 1250, 820, t, 1, None, turn=0.5, gaze=(1, 0), smile=0.6, armR={"target": (m[0] - 30, m[1] - 20), "hand": "fist"})
    pen.line([(m[0] - 34, m[1] - 18), (m[0] - 90, m[1] + 60)], (40, 30, 30), 7)
    return PL.camera(fin(img, pen), t, D, "close", (m[0] / W, m[1] / H), "crash_zoom", None, 0.4)

@shot(L1(46), PAPER)
def B42(t, D):
    tg = T0("B42") + t
    img = paper().copy(); pen = Pen(); picado_row(pen, 40, t, 40, 5, 64)
    act(pen, "maria", 960, 1040, 620, t, 1.1, None, mouth="smile_open", sparkle=1)
    for w_, text, a, p in (("falda", "falda larga", (960, 980), (470, 900)), ("blusa", "blusa bordada", (960, 640), (470, 560)),
                           ("trenzas", "trenzas con listones", (1060, 520), (1470, 380)), ("rebozo", "rebozo", (870, 620), (1470, 760))):
        callout(pen, tg, wt(46, w_), a, p, text, 44, (40, 70, 130))
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "drift")

@shot(L1(47), WARM)
def B43(t, D):
    img = bg("home", lambda p: home(p, 0)); pen = Pen()
    act(pen, "jd", 880, 1080, 540, t, 0.3, None, mouth="X", smile=0.5, gaze=(0.6, -0.6))
    act(pen, "mama", 1160, 1080, 640, t, 1, None, turn=-0.4, gaze=(-0.6, 0.3), smile=0.7, eyes="happy", armL={"target": (980, 700), "hand": "open"})
    return PL.camera(fin(img, pen), t, D, "medium", (0.53, 0.45), "push")

@shot(L1(48), CANDLE)
def B44(t, D):
    img = Image.new("RGB", (W, H)); pen = Pen(); vgrad(pen, 0, H, (50, 36, 40), (90, 60, 50), 8)
    warm_glow(pen, 960, 640, 600, 80); veladora(pen, 960, 820, 3.2, t, seed=4)
    for sg in (-1, 1): pen.poly(smooth([(960 + sg * 120, 900), (960 + sg * 90, 700), (960 + sg * 60, 640), (960 + sg * 40, 720), (960 + sg * 70, 900)], 4), fill=(190, 140, 100), outline=INK, w=4)
    caption(pen, T0("B44") + t, wt(48, "promesa") - 0.2, "una promesa", (960, 200), 70, (110, 52, 40), "palai.ttf")
    return PL.camera(fin(img, pen), t, D, "full", (0.5, 0.5), "push", None, 0.6)

def baby(pen, x, y, s, t, sick=0.0):
    pen.poly(smooth([(x - 140 * s, y), (x + 140 * s, y), (x + 160 * s, y - 80 * s), (x - 160 * s, y - 80 * s)], 4), fill=(170, 120, 80), outline=INK, w=4)
    pen.poly(ell(x, y - 90 * s, 120 * s, 50 * s), fill=(236, 230, 214), outline=INK, w=4)
    face = mix((210, 160, 120), (200, 200, 170), sick)
    pen.ellipse(x - 60 * s, y - 110 * s, 46 * s, 42 * s, fill=face, outline=INK, w=4)
    for sg in (-1, 1): pen.line([(x - 60 * s + sg * 16 * s - 8 * s, y - 112 * s), (x - 60 * s + sg * 16 * s + 8 * s, y - 112 * s + 3 * s * (1 - 2 * (sick < 0.5)))], INK, 4 * s)
    pen.line(smooth([(x - 70 * s, y - 92 * s), (x - 60 * s, y - 88 * s + (6 if sick < 0.5 else -4) * s), (x - 50 * s, y - 92 * s)], 3), INK, 3 * s)
    if sick > 0.5:
        for i in range(3): pen.line([(x - 100 * s + i * 20 * s, y - 170 * s - math.sin(t * 4 + i) * 6), (x - 90 * s + i * 20 * s, y - 190 * s)], (120, 140, 200), 3 * s)

@shot(wt(49, "los papás"), CANDLE)
def B45(t, D):
    tg = T0("B45") + t
    img = bg("home_n", lambda p: home(p, 0, "night")); pen = Pen()
    sick = 1 - ease_io(prog(tg, wt(49, "se aliviaba"), wt(49, "se aliviaba") + 1.2))
    baby(pen, 1200, 1000, 1.6, t, sick)
    act(pen, "mama", 640, 1100, 640, t, 1, ((255, 190, 120), 0.1), turn=0.4, eyes="closed" if sick > 0.5 else "happy", tears=0.6 if sick > 0.5 else 0.3, brow_shape="sad" if sick > 0.5 else "neutral",
        armL={"target": (640, 760), "hand": "open"}, armR={"target": (670, 760), "hand": "open"}, emote="heart" if sick < 0.3 else None, emote_u=1 - sick)
    veladora(pen, 980, 900, 1.2, t)
    return PL.camera(fin(img, pen), t, D, "full", (0.5, 0.55), "push")

@shot(L1(49), PAPER)
def B46(t, D):  # seven years, growing up in the costume
    tg = T0("B46") + t
    img = paper().copy(); pen = Pen()
    n = int(prog(t, 0.2, D * 0.75) * 7 + 0.999)
    for i in range(min(7, max(1, n))):
        x = 200 + i * 255; h = 300 + i * 40
        person(pen, "jd", PL.alive(t, i, smile=0.6, mouth="smile_open" if i == n - 1 else "X"), x, 1000, h)
        label(pen, (x, 1040), f"{i + 1} año" + ("s" if i else ""), 34, 255, "palab.ttf", INK, 3)
    caption(pen, tg, wt(49, "para dar gracias"), "para dar gracias", (960, 130), 52, (110, 52, 40))
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "drift")

@shot(L1(50), NIGHT)
def B47(t, D):  # tired, crying, asleep — the promise is kept
    tg = T0("B47") + t
    img = close_bg(t); pen = Pen()
    st = 0 if tg < wt(50, "llorara") else (1 if tg < wt(50, "se durmiera") else 2)
    kp = [dict(eyes="half", mouth="X", sweat=1.0, smile=-0.2), dict(mouth="cry", tears=1.0, brow_shape="sad", eyes="open"),
          dict(eyes="closed", mouth="X", emote="zzz", tilt=-14, smile=0.2)][st]
    img = fin(img, pen)
    img, o = papa_carry(img, t, 960, 1110, 620, NIGHT_L, walk=True, kid_pose=kp, smile=0.4)
    p2 = Pen(); caption(p2, tg, wt(50, "la promesa"), "la promesa se cumplía", (960, 130))
    return PL.camera(fin(img, p2), t, D, "medium", (0.52, 0.42), "drift")


# ================================================================ PART 5 — the TV (51–61)
def tv_frame():
    return cache("tvimg", lambda: OP.FUN["SH10"](3.0, 7.0))

@shot(L1(51), NIGHT)
def B48(t, D):  # split: walking / at home
    left = OP.FUN["SH03"](t + 1, 4.0).crop((480, 0, 1440, 1080))
    img = Image.new("RGB", (W, H)); pen = Pen(); tv_room(pen, t, tv_frame())
    act(pen, "abuela_g", 760, 1080, 520, t, 1, ((150, 170, 255), 0.15), turn=0.5, gaze=(1, -0.3))
    right = fin(img, pen).crop((480, 0, 1440, 1080))
    out = Image.new("RGB", (W, H)); out.paste(left.resize((960, 1080)), (0, 0)); out.paste(right.resize((960, 1080)), (960, 0))
    d = ImageDraw.Draw(out); d.line([(960, 0), (960, H)], fill=INK, width=10)
    return out

@shot(L1(52), CANDLE)
def B49(t, D):  # one TV for the whole vecindad
    tg = T0("B49") + t
    img = Image.new("RGB", (W, H)); pen = Pen(); tv_room(pen, t, tv_frame())
    seats = [(pick("anciano", 2), 260, 1080, 520), (pick("mujer60", 8), 470, 1080, 560), (pick("hombre60", 4), 680, 1080, 600), ("abuela_g", 880, 1080, 520),
             (pick("nino", 4), 520, 1160, 360), (pick("nina", 5), 760, 1170, 350), ("jd", 980, 1170, 360)]
    u = prog(tg, wt(52, "los vecinos"), wt(52, "los vecinos") + 1.2)
    for i, (who, x, g, h) in enumerate(seats):
        if i > 3 + u * 4: continue
        act(pen, who, x, g, h, t, i, ((150, 170, 255), 0.15), turn=0.5, gaze=(1, -0.4), smile=0.6, sparkle=0.6 if g > 1100 else 0)
    caption(pen, tg, wt(52, "un solo aparato"), "un solo aparato", (960, 120))
    return PL.camera(fin(img, pen), t, D, "wide", (0.45, 0.55), "pull")

@shot(L1(53), CANDLE)
def B50(t, D):
    tg = T0("B50") + t
    img = Image.new("RGB", (W, H)); pen = Pen(); tv_room(pen, t, tv_frame())
    caption(pen, tg, wt(53, "las Mañanitas"), "«Las Mañanitas a la Virgen»", (1200, 160))
    return PL.camera(fin(img, pen), t, D, "close", (1210 / W, 590 / H), "push", None, 0.6)

def flicker(img, t, k=0.08):
    rnd = random.Random(int(t * 24)); f = 1 + rnd.uniform(-k, k)
    img = img.point(lambda v: int(clamp(v * f / 255) * 255))
    pen = Pen()
    for i in range(3):
        x = rnd.uniform(0, W); pen.line([(x, 0), (x + rnd.uniform(-10, 10), H)], (40, 30, 20, 90), 2)
    for i in range(12): pen.ellipse(rnd.uniform(0, W), rnd.uniform(0, H), 2, 2, fill=(40, 30, 20, 160), outline=None, w=0)
    return fin(img, pen)

@shot(L1(54), SEP)
def B51(t, D):
    img = paper().copy(); pen = Pen()
    label(pen, (960, 480), "a mediados de los años 50…", 72, int(255 * prog(t, 0.2, 0.6)), "palai.ttf", INK, 0)
    return flicker(sepia(fin(img, pen), 0.8), t)

def broadcast(pen, t):
    vgrad(pen, 0, 900, (30, 30, 60), (70, 70, 110)); atrio_ground(pen, 840)
    basilica(pen, 1300, 840, 0.6, "night", 1.0)
    # TV camera on a tripod + cables
    x, y = 700, 1060
    for dx in (-80, 0, 80): pen.line([(x, y - 280), (x + dx * 1.5, y)], (60, 60, 64), 8)
    pen.poly([(x - 140, y - 420), (x + 120, y - 420), (x + 120, y - 280), (x - 140, y - 280)], fill=(70, 70, 76), outline=INK, w=4)
    pen.poly([(x - 220, y - 390), (x - 140, y - 400), (x - 140, y - 300), (x - 220, y - 310)], fill=(40, 40, 44), outline=INK, w=4)
    pen.ellipse(x - 230, y - 350, 34, 44, fill=(110, 140, 170), outline=INK, w=4)
    pen.line(smooth([(x + 100, y - 290), (x + 300, y - 40), (x + 700, y - 10), (x + 1100, y - 60)], 5), INK, 6)

@shot(wt(55, "el escritor"), NIGHT)
def B52(t, D):
    img = bg("bcast", lambda p: broadcast(p, 0)); pen = Pen()
    stamp(pen, t, 0.2, "TRANSMISIÓN DESDE LA VILLA", (960, 140), 46)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.55), "drift")

def mic(pen, x, y, s=1.0):
    pen.line([(x, y), (x, y - 420 * s)], (60, 60, 64), 10 * s); pen.poly(ell(x, y, 80 * s, 20 * s), fill=(60, 60, 64), outline=INK, w=3)
    pen.poly(smooth([(x - 40 * s, y - 420 * s), (x + 40 * s, y - 420 * s), (x + 46 * s, y - 520 * s), (x, y - 550 * s), (x - 46 * s, y - 520 * s)], 4), fill=(180, 180, 186), outline=INK, w=4)
    for j in range(5): pen.line([(x - 38 * s, y - 440 * s - j * 20 * s), (x + 38 * s, y - 440 * s - j * 20 * s)], (120, 120, 126), 2 * s)

@shot(wt(55, "anunció"), NIGHT)
def B53(t, D):
    tg = T0("B53") + t
    img = bg("bcast2", lambda p: (broadcast(p, 0))); pen = Pen()
    act(pen, SOLANA, 1000, 1180, 760, t, 3, NIGHT_L, mouth="talk", turn=-0.2, smile=0.5, armR=(60, 100, "open"), brows=0.3, sparkle=0.6)
    mic(pen, 1240, 1080, 1.0)
    caption(pen, tg, wt(55, "Rafael Solana"), "Rafael Solana, escritor", (1450, 180))
    caption(pen, tg, wt(55, "improvisó"), "¡en vivo!", (560, 300), 56, (140, 40, 50))
    return PL.camera(fin(img, pen), t, D, "medium", (0.55, 0.4), "push")

@shot(L1(55), NIGHT)
def B54(t, D):
    tg = T0("B54") + t
    img = bg("bcast2", lambda p: broadcast(p, 0)); pen = Pen()
    act(pen, SOLANA, 1000, 1220, 900, t, 3, NIGHT_L, mouth="smile_open" if int(t * 6) % 2 else "talk", turn=-0.1, smile=0.7, armR=(100, 10, "open"),
        armL=(100, 10, "open"), brows=0.6, sparkle=1, emote="!", emote_u=prog(t, 0.3, 0.6))
    mic(pen, 1240, 1080, 1.1)
    u = prog(t, 0.6, 1.0)
    if u > 0: text_box(pen, (960, 160), "«¡A la medianoche, todo México le cantará las mañanitas!»", int(42 * back_out(u)), int(255 * clamp(u * 2)), "palai.ttf", (250, 242, 220), (30, 30, 50))
    return PL.camera(fin(img, pen), t, D, "medium", (0.53, 0.5), "handheld")

@shot(L1(56), NIGHT)
def B55(t, D):
    img = OP.FUN["SH09"](min(t + 1.2, 2.5), 2.54)
    return PL.camera(img, t, D, "wide", (0.5, 0.5), "crash_zoom", None, 0.15)

def windows_grid(pen, t, sing=True):
    full_rect(pen, (40, 40, 66))
    rnd = random.Random(12)
    for r in range(3):
        for c in range(5):
            x0, y0 = 80 + c * 360, 70 + r * 330; pen.poly([(x0, y0), (x0 + 320, y0), (x0 + 320, y0 + 290), (x0, y0 + 290)], fill=(255, 214, 140), outline=INK, w=5)
            pen.line([(x0 + 160, y0), (x0 + 160, y0 + 290)], INK, 4); pen.line([(x0, y0 + 145), (x0 + 320, y0 + 145)], INK, 4)

@shot(L1(57), CANDLE)
def B56(t, D):  # millions sing at midnight from their homes
    img = bg("wins", lambda p: windows_grid(p, 0)); pen = Pen()
    rnd = random.Random(5); groups = ["mujer60", "hombre60", "anciano", "nino", "nina", "campesina"]
    for r in range(3):
        for c in range(5):
            if (r * 5 + c) % 2 == 1 and not (r == 1 and c == 2): continue
            x0, y0 = 80 + c * 360, 70 + r * 330
            for j in range(2):
                who = pick(rnd.choice(groups), rnd.randint(0, 20))
                act(pen, who, x0 + 100 + j * 120, y0 + 380, 280, t, r * 5 + c + j, ((255, 190, 120), 0.05), mouth="sing" if int(t * 3 + j + c) % 2 else "sing2", eyes="closed" if j else "open")
    notes(pen, 960, 400, t, 9, 900, (250, 240, 214), 4)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "pull")

@shot(L1(58), CANDLE)
def B57(t, D):  # black-and-white, blurry, but the same emotion
    tg = T0("B57") + t
    img = Image.new("RGB", (W, H)); pen = Pen(); tv_room(pen, t, tv_frame())
    act(pen, "abuela_g", 560, 1120, 640, t, 1, ((150, 170, 255), 0.15), turn=0.4, gaze=(1, -0.3), mouth="sing", tears=0.9, sparkle=1, brow_shape="sad")
    act(pen, "mama", 860, 1120, 640, t, 2, ((150, 170, 255), 0.15), turn=0.4, gaze=(1, -0.3), mouth="sing2", sparkle=0.8)
    caption(pen, tg, wt(58, "blanco y negro"), "en blanco y negro…", (520, 130), 46); caption(pen, tg, wt(58, "la misma emoción"), "…con la misma emoción", (1380, 130), 46)
    return PL.camera(fin(img, pen), t, D, "full", (0.45, 0.5), "push")

@shot(L1(61), PAPER)
def B58(t, D):  # comments CTA
    tg = T0("B58") + t
    img = paper().copy(); pen = Pen(); picado_row(pen, 40, t, 40, 6, 64)
    act(pen, "abuela_g", 360, 1060, 560, t, 1, None, turn=0.4, mouth="smile_open", gaze=(1, -0.3), armR=(150, 30, "open"))
    comment_cards(pen, t, wt(59, "recuerdas") - T0("B58"), 640, 260, 3)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "drift")


# ================================================================ PART 6 — la fiesta del 12 (62–71)
def atrio_day(pen, t, dawn=0.0):
    vgrad(pen, 0, 900, mix((150, 196, 226), (240, 170, 130), dawn), mix((240, 226, 196), (250, 210, 170), dawn), 12)
    if dawn > 0: sun_disc(pen, 1600, 760 - 300 * (1 - dawn) * 0, 60)
    atrio_ground(pen, 840, "day"); basilica(pen, 960, 840, 0.86, "day", 0)
    for y_, sd in ((300, 11), (180, 12)): papel_picado(pen, (-40, y_), (W + 40, y_), t, n=16, size=60, sag=50, seed=sd)

@shot(L1(62), DAWN)
def B59(t, D):
    img = bg("atrio_dawn", lambda p: atrio_day(p, 0, 1.0)); pen = Pen()
    crowd_back(pen, t, 960, 16, 0.85, seed=120, candles=0.1, sway=1.0); crowd_back(pen, t, 1080, 11, 1.2, seed=121, candles=0, sway=1.0)
    PL.god_rays(pen, (1600, 700), t, 8, 1500, 70, alpha=18, base=200)
    caption(pen, T0("B59") + t, wt(62, "fiesta"), "¡la Villa era una fiesta!", (960, 120), 58, (140, 40, 50))
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.45), "pull")

def danzantes(pen, t, xs, g=1080, h=500, light=None):
    for i, x in enumerate(xs): person(pen, pick("danzante", i), dance_pose(t, i), x, g, h, light)

@shot(L1(63), DAY)
def B60(t, D):
    tg = T0("B60") + t
    img = bg("atrio_day", lambda p: atrio_day(p, 0)); pen = Pen()
    beat = (t * 2.2) % 1
    huehuetl(pen, 300, 1060, 1.2, t, beat if beat < 0.5 else 0)
    act(pen, pick("danzante", 6), 300, 1100, 460, t, 4, None, armL=(60, 60, "fist"), armR=(60, 60, "fist"), mouth="X")
    danzantes(pen, t, (620, 900, 1180, 1460), 1080, 520)
    o = act(pen, pick("danzante", 9), 1720, 1080, 480, t, 5, None, armR={"target": (1790, 800), "hand": "fist"}, mouth="awe", eyes="closed")
    concha(pen, 1810, 790, 0.8)
    for w_, text, a, p in (("tambores", "tambores", (300, 860), (300, 300)), ("caracoles", "caracoles", (1700, 720), (1660, 380)),
                           ("penachos", "penachos de plumas", (900, 560), (900, 220)), ("cascabeles", "cascabeles", (1180, 1060), (1300, 900))):
        callout(pen, tg, wt(63, w_), a, p, text, 44)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "handheld")

@shot(L1(64), DAY)
def B61(t, D):
    img = bg("atrio_day", lambda p: atrio_day(p, 0)); pen = Pen()
    danzantes(pen, t, (480, 800, 1120, 1440), 1080, 640)
    caption(pen, T0("B61") + t, wt(64, "oración"), "como una forma de oración", (960, 120))
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "orbit", "low", 0.8)

def stalls(pen, t):
    vgrad(pen, 0, 700, (150, 196, 226), (240, 226, 196)); atrio_ground(pen, 700, "day")
    basilica(pen, 960, 700, 0.42, "day", 0)
    for i, k in enumerate(("atole", "tamales", "bunuelos", "gorditas")): puesto(pen, 240 + i * 480, 1000, 1.05, k, 0)

@shot(L1(65), DAY)
def B62(t, D):
    img = bg("stalls", lambda p: stalls(p, 0)); pen = Pen()
    for i in range(6):
        x = (t * 80 + i * 360) % 2200 - 140; walker(pen, pick(["mujer60", "hombre60", "campesina", "nino"][i % 4], i + 10), x, 1120, 420 if i % 4 != 3 else 300, t, i, None, smile=0.5)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.55), "pan_r", None, 0.5)

@shot(L1(66), DAY)
def B63(t, D):
    tg = T0("B63") + t
    img = bg("stalls", lambda p: stalls(p, 0)); pen = Pen()
    for i, (k, w_) in enumerate((("atole", "atole"), ("tamales", "tamales"), ("bunuelos", "buñuelos"), ("gorditas", "gorditas"))):
        steam(pen, 240 + i * 480, 700, t, 2, 120, 30) if i < 2 else None
    img = fin(img, pen)
    words = [wt(66, "atole"), wt(66, "tamales"), wt(66, "buñuelos"), wt(66, "gorditas")]
    idx = sum(1 for w_ in words if tg >= w_ - 0.2) - 1; idx = max(0, idx)
    fx = (240 + idx * 480) / W
    out = PL.camera(img, t, D, "medium", (fx, 0.62), None)
    if idx == 3:
        p2 = Pen(); caption(p2, tg, wt(66, "papel de china"), "envueltas en papel de china", (960, 120), 46); out = fin(out, p2)
    return out

@shot(L1(67), DAY)
def B64(t, D):
    img = bg("atrio_day", lambda p: atrio_day(p, 0)); pen = Pen()
    o = act(pen, "jd", 800, 1100, 560, t, 0.3, None, mouth="smile_open", sparkle=1, emote="heart", armR={"target": (950, 760), "hand": "fist"})
    gordita_bag(pen, o["handR"][0], o["handR"][1] + 120, 1.3, t)
    act(pen, "maria", 1180, 1100, 540, t, 1.1, None, mouth="smile_open", sparkle=1, emote="sparkle", gaze=(-0.8, 0.4))
    return PL.camera(fin(img, pen), t, D, "full", (0.5, 0.55), "push")

def studio(pen, t):
    atrio_day(pen, 0); telon(pen, 900, 1040, 1300, 820, 0)

@shot(L1(68), DAY)
def B65(t, D):
    img = bg("studio", lambda p: studio(p, 0)); pen = Pen()
    camara_cajon(pen, 1650, 1080, 1.1, t, prog(t, 0.6, 1.1) if t < 1.1 else 0)
    caption(pen, T0("B65") + t, wt(68, "la foto"), "la foto", (960, 140), 70, (140, 40, 50))
    img = fin(img, pen)
    fl = prog(t, 0.6, 0.7) - prog(t, 0.8, 1.2)
    if fl > 0: img = Image.blend(img, Image.new("RGB", (W, H), (255, 252, 240)), clamp(fl) * 0.8)
    return PL.camera(img, t, D, "wide", (0.5, 0.5), "push")

@shot(L1(69), DAY)
def B66(t, D):
    tg = T0("B66") + t
    img = bg("studio", lambda p: studio(p, 0)); pen = Pen()
    cu = prog(tg, wt(69, "caballito") - 0.3, wt(69, "caballito"))
    if cu > 0: caballito(pen, 820, 1080, 0.95 * back_out(cu), t)
    camara_cajon(pen, 1650, 1080, 1.1, t)
    act(pen, pick("hombre60", 2), 1650, 1120, 600, t, 2, None, turn=-0.4, mouth="talk", smile=0.6)
    caption(pen, tg, wt(69, "telones"), "telones pintados", (520, 140))
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "pan_l", None, 0.4)

@shot(L1(70), DAY)
def B67(t, D):
    tg = T0("B67") + t
    img = bg("studio", lambda p: studio(p, 0)); pen = Pen()
    caballito(pen, 820, 1080, 0.95, t)
    kid = person(pen, "jd", PL.alive(t, 0.3, legL=(-40, -80), legR=(40, 80), noshadow=True, mouth="smile_open" if tg < wt(70, "quietecito") else "X",
                                     smile=0.8, sparkle=1, eyes="open" if tg < wt(70, "quietecito") else "wide", brow_shape="raised" if tg > wt(70, "quietecito") else "neutral"), 800, 930, 420)
    mx, my = kid["mouth"]
    act(pen, "mama", 460, 1100, 600, t, 1, None, turn=0.5, gaze=(1, -0.3), smile=0.6, armR={"target": (mx - 40, my), "hand": "fist"})
    camara_cajon(pen, 1650, 1080, 1.1, t, prog(tg, L1(70) - 0.8, L1(70) - 0.4))
    qu = prog(tg, wt(70, "quietecito") - 0.2, wt(70, "quietecito") + 0.2)
    if qu > 0: shout(pen, 1450, 380, "«¡quietecito!»", qu, 48, (1, 1))
    return PL.camera(fin(img, pen), t, D, "full", (0.5, 0.55), "push")

@shot(L1(71), PAPER)
def B68(t, D):  # the photos kept in albums on both sides of the border
    tg = T0("B68") + t
    m = cache("namap", na_map).copy(); pen = Pen(); map_overlay(pen, 1.0)
    ph = sepia(OP.FUN["SH05"](4.0, 5.7), 0.8)
    for city, at, ang in (("CDMX", 0.3, -5), ("LA", wt(71, "frontera") - T0("B68") - 0.4, 6)):
        u = prog(t, at, at + 0.4)
        if u > 0:
            x, y = MM(*CITY[city]); card_ = Image.new("RGB", (330, 220), (246, 240, 226)); card_.paste(ph.resize((300, 170)), (15, 15))
            spr = card_.convert("RGBA").rotate(ang, expand=True, resample=Image.BICUBIC); spr = spr.resize((int(spr.width * back_out(u)), int(spr.height * back_out(u))))
            pen.paste(spr.resize((spr.width * SS, spr.height * SS)), (x, y - 140))
            map_pin(pen, x, y, 1.0)
    return PL.camera(fin(m, pen), t, D, "wide", (0.5, 0.5), "push", None, 0.5)


# ================================================================ PART 7 — 1921 (72–84)
@shot(L1(72), SEP)
def B69(t, D):
    img = paper().copy(); pen = Pen()
    title_ribbon(pen, 960, 520, 1000, prog(t, 0.1, 0.7), 150)
    label(pen, (960, 524), "14 de noviembre de 1921", 70, int(255 * prog(t, 0.6, 0.9)), "palab.ttf", INK, 0)
    return flicker(sepia(fin(img, pen), 0.8), t)

def altar_img(t, damage=0.0, smoke=0.0):
    img = Image.new("RGB", (W, H)); pen = Pen(); altar_1921(pen, t, damage, smoke); return img, pen

@shot(L1(73), SEP)
def B70(t, D):
    img, pen = altar_img(t)
    x = lerp(300, 820, ease_io(t / D))
    o = walker(pen, BOMBER, x, 1080, 600, t, 2, SEPIA_L, speed=3.0, turn=0.4, armR={"target": (x + 90, 1080 - 330), "hand": "fist"}, smile=0.0, mouth="X")
    ramo(pen, o["handR"][0] + 10, o["handR"][1] + 140, 0.9, t, "mix", 9)
    return flicker(sepia(PL.camera(fin(img, pen), t, D, "wide", (0.45, 0.55), "pan_r", None, 0.3), 0.7), t)

@shot(L1(74), SEP)
def B71(t, D):
    img, pen = altar_img(t)
    ramo(pen, 960, 800, 1.1, t, "mix", 9, sway=False)
    walker(pen, BOMBER, lerp(800, 200, ease_in(t / D)), 1100, 620, t, 2, SEPIA_L, view="back", speed=4.0)
    return flicker(sepia(PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.55), None), 0.7), t)

@shot(L1(75), SEP)
def B72(t, D):  # inside the flowers: dynamite
    img, pen = altar_img(t)
    ramo(pen, 960, 920, 2.2, t * 0.2, "mix", 9, sway=False)
    r = 260 * ease_out(prog(t, 0.3, 1.0)); pen.ellipse(960, 620, r, r, fill=(240, 232, 210), outline=INK, w=6)
    if r > 200: dinamita(pen, 960, 660, 1.6, t, spark=True)
    return flicker(sepia(PL.camera(fin(img, pen), t, D, "medium", (0.5, 0.55), "push", "dutch", 1.0), 0.6), t)

@shot(L1(76), SEP)
def B73(t, D):
    tg = T0("B73") + t
    hit = wt(76, "explotó")
    if tg < hit - 0.15:
        img = paper().copy(); pen = Pen(); clock(pen, 960, 540, 320, 10, 30); stamp(pen, t, 0.3, "10:30 A.M.", (960, 950), 60)
        return flicker(sepia(fin(img, pen), 0.7), t)
    img, pen = altar_img(t, 0.0, 0.0)
    boom(pen, 960, 760, prog(tg, hit - 0.15, hit + 0.9), 1.0)
    img = fin(img, pen)
    fl = 1 - prog(tg, hit - 0.15, hit + 0.6)
    img = Image.blend(img, Image.new("RGB", (W, H), (255, 250, 236)), clamp(fl))
    sh = 20 * max(0, 1 - prog(tg, hit, hit + 1.0))
    return flicker(sepia(PL.camera(img, t, D, 1.08, (0.5 + math.sin(t * 70) * sh / W, 0.5 + math.cos(t * 61) * sh / H)), 0.6), t)

@shot(L1(77), SEP)
def B74(t, D):
    tg = T0("B74") + t
    img, pen = altar_img(t, ease_out(prog(t, 0, 1.2)), 1 - prog(t, 0.0, D) * 0.7)
    callout(pen, tg, wt(77, "gradas"), (960, 760), (520, 300), "gradas del altar", 40); callout(pen, tg, wt(77, "candeleros"), (1440, 740), (1500, 300), "candeleros", 40)
    return sepia(PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.55), "handheld"), 0.6)

@shot(L1(78), SEP)
def B75(t, D):
    img, pen = altar_img(t, 1.0, 0.3)
    warm_glow(pen, 960, 430, 500, int(90 * prog(t, 0.2, 1.0)), (255, 230, 160))
    caption(pen, T0("B75") + t, wt(78, "intacta"), "intacta", (960, 980), 70, (40, 90, 60))
    return sepia(PL.camera(fin(img, pen), t, D, "medium", (0.5, 0.4), "push", None, 1.0), 0.45)

@shot(L1(79), SEP)
def B76(t, D):
    img, pen = altar_img(t, 1.0, 0.1)
    g = prog(t, 0.3, 1.2)
    pen.line([(760, 200 + g * 400), (900, 100 + g * 400)], (255, 255, 255, 200), 14)
    check_mark(pen, 1500, 300, prog(t, 1.0, 1.5), 1.6)
    caption(pen, T0("B76") + t, wt(79, "cristal"), "ni el cristal se estrelló", (960, 980), 52)
    return sepia(PL.camera(fin(img, pen), t, D, "close", (0.5, 0.38), "drift"), 0.4)

@shot(L1(80), SEP)
def B77(t, D):
    tg = T0("B77") + t
    img, pen = altar_img(t, 0, 0)
    hit = wt(80, "recibió") + 0.3
    tw = ease_out(prog(tg, hit, hit + 0.5))
    crucifijo(pen, 960, 1000, 1.2, tw, t)
    if prog(tg, hit - 0.2, hit + 0.4) > 0:
        u = prog(tg, hit - 0.2, hit + 0.4); pen.ellipse(960, 760, 300 * u + 10, 200 * u + 10, fill=None, outline=(250, 236, 200), w=max(1, 14 * (1 - u)))
    caption(pen, tg, wt(80, "crucifijo"), "un crucifijo de metal", (960, 120))
    return sepia(PL.camera(fin(img, pen), t, D, "full", (0.5, 0.6), "push", "low", 0.6), 0.55)

@shot(L1(81), SEP)
def B78(t, D):
    img = paper().copy(); pen = Pen(); warm_glow(pen, 960, 640, 500, 50)
    crucifijo(pen, 960, 980, 2.0, 1.0, t)
    caption(pen, T0("B78") + t, wt(81, "retorcido"), "doblado, retorcido", (960, 120), 56)
    return sepia(PL.camera(fin(img, pen), t, D, "full", (0.5, 0.5), "orbit", "dutch", 0.6), 0.5)

@shot(L1(82), SEP)
def B79(t, D):
    tg = T0("B79") + t
    img, pen = altar_img(t, 0.6, 0)
    crucifijo(pen, 960, 820, 0.8, 1.0, t)
    for i, (grp, x) in enumerate((("anos20", 300), ("campesina", 560), ("anciano", 1360), ("anos20", 1620))):
        act(pen, pick(grp, i + 2), x, 1100, 520, t, i, SEPIA_L, view="back" if i % 2 == 0 else "front", eyes="closed", tears=0.5 if i == 1 else 0, turn=0.4 if x < 960 else -0.4)
    title_ribbon(pen, 960, 150, 1100, prog(tg, wt(82, "Santo Cristo") - 0.3, wt(82, "Santo Cristo") + 0.3), 110)
    label(pen, (960, 152), "Santo Cristo del Atentado", 56, int(255 * prog(tg, wt(82, "Santo Cristo"), wt(82, "Santo Cristo") + 0.3)), "palab.ttf", INK, 0)
    return sepia(PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "drift"), 0.55)

@shot(L1(83), NIGHT)
def B80(t, D):
    img, pen = atrio_bg(t)
    for i in range(5):
        walker(pen, pick(["campesino", "mujer60", "hombre60", "campesina", "anciano"][i], i + 15), 300 + i * 330, 1090, 520, t, i, NIGHT_L, smile=0.6, view="front",
               emote="?" if i == 2 else None, emote_u=prog(t, 1.0, 1.3))
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.55), "pan_r", None, 0.4)

@shot(L1(84), DAY)
def B81(t, D):  # kept today in the Basílica — anyone can see it
    img = Image.new("RGB", (W, H)); pen = Pen(); vgrad(pen, 0, H, (200, 196, 190), (236, 232, 224), 8)
    pen.poly([(0, 860), (W, 860), (W, H), (0, H)], fill=(170, 166, 160), outline=INK, w=3)
    crucifijo(pen, 960, 780, 1.0, 1.0, t); vitrina(pen, 960, 800, 460, 560)
    for i, (grp, x) in enumerate((("la1930", 380), ("nina", 600), ("mujer60", 1360), ("hombre60", 1580))):
        act(pen, pick(grp, i + 1), x, 1080, 500 if grp != "nina" else 360, t, i, None, turn=0.4 if x < 960 else -0.4, gaze=(1 if x < 960 else -1, -0.3), mouth="awe", sparkle=0.6)
    caption(pen, T0("B81") + t, wt(84, "hasta hoy"), "hasta hoy, en la Basílica", (960, 110))
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "push")


# ================================================================ PART 8 — the new Basílica (85–93)
@shot(L1(85), PAPER)
def B82(t, D): return year_card(t, D, 1966, 1974, 0.4, 2.6)

@shot(L1(86), DAY)
def B83(t, D):
    tg = T0("B83") + t
    img = paper().copy(); pen = Pen()
    sub = Pen(); basilica(sub, 700, 900, 0.6, "day", 0); lay = sub.result().rotate(-2.5, center=(700, 900), resample=Image.BICUBIC)
    pen.img.alpha_composite(lay.resize((W * SS, H * SS))); cracks(pen, 700, 760, 1.0, 1.0, 4)
    u = prog(tg, wt(86, "templo nuevo") - 0.4, wt(86, "templo nuevo") + 0.6)
    if u > 0:  # blueprint
        pen.poly([(1150, 260), (1800, 260), (1800, 820), (1150, 820)], fill=(60, 100, 160, int(230 * u)), outline=INK, w=4)
        pen.ellipse(1475, 560, 220 * u, 190 * u, fill=None, outline=(230, 240, 255), w=5); pen.ellipse(1475, 560, 120 * u, 100 * u, fill=None, outline=(230, 240, 255), w=3)
        for a in range(8): pen.line([(1475, 560), (1475 + math.cos(a * 0.785) * 220 * u, 560 + math.sin(a * 0.785) * 190 * u)], (200, 220, 255), 2)
    caption(pen, tg, wt(86, "ya no cabía"), "se hundía… y ya no cabía la gente", (700, 140), 44)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "drift")

@shot(wt(87, "y el 12 de octubre"), DAY)
def B84(t, D):
    img = Image.new("RGB", (W, H)); pen = Pen(); vgrad(pen, 0, 900, (150, 196, 226), (240, 226, 196)); atrio_ground(pen, 900, "day")
    basilica_nueva(pen, 960, 900, 0.8, "day", 0.15 + 0.6 * prog(t, 0.3, D))
    stamp(pen, t, 0.3, "12 DE DICIEMBRE DE 1974", (500, 150), 44)
    caption(pen, T0("B84") + t, wt(87, "primera piedra"), "la primera piedra", (1400, 150))
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.55), "tilt_up", "low", 0.5)

def fireworks(pen, t, n=5, seed=2):
    rnd = random.Random(seed)
    for i in range(n):
        ph = (t * 0.6 + i / n) % 1; x = rnd.uniform(200, 1700); y = rnd.uniform(120, 400); col = rnd.choice([(255, 200, 80), (255, 120, 150), (140, 220, 255), (200, 255, 140)])
        for k in range(14):
            a = k / 14 * 2 * math.pi; r = 140 * ease_out(ph)
            pen.ellipse(x + math.cos(a) * r, y + math.sin(a) * r + ph * 30, 5, 5, fill=col + (int(255 * (1 - ph)),), outline=None, w=0)

@shot(L1(87), DAY)
def B85(t, D):
    img = Image.new("RGB", (W, H)); pen = Pen(); vgrad(pen, 0, 900, (150, 196, 226), (240, 226, 196)); atrio_ground(pen, 900, "day")
    basilica_nueva(pen, 960, 900, 0.8, "day", 1.0); fireworks(pen, t)
    crowd_back(pen, t, 980, 18, 0.8, seed=130, candles=0, sway=1.2); crowd_back(pen, t, 1080, 12, 1.15, seed=131, candles=0, sway=1.2)
    stamp(pen, t, 0.2, "12 DE OCTUBRE DE 1976", (960, 140), 50)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "pull")

@shot(L1(88), DAY)
def B86(t, D):  # the image carried to the new sanctuary
    img = Image.new("RGB", (W, H)); pen = Pen(); vgrad(pen, 0, 900, (150, 196, 226), (240, 226, 196)); atrio_ground(pen, 860, "day")
    basilica(pen, 260, 860, 0.36, "day", 0); basilica_nueva(pen, 1600, 860, 0.36, "day", 1.0)
    x = lerp(500, 1300, ease_io(t / D))
    for i, dx in enumerate((-160, -50, 60, 170)):
        walker(pen, pick(["clero", "hombre60", "hombre60", "clero"][i], [2, 6, 7, 3][i]), x + dx, 1080, 470, t, i, None, speed=3.0, eyes="closed" if i % 2 else "open",
               armL={"target": (x + dx - 20, 1080 - 250), "hand": "fist"}, armR={"target": (x + dx + 20, 1080 - 250), "hand": "fist"})
    pen.poly([(x - 230, 1080 - 260), (x + 230, 1080 - 260), (x + 230, 1080 - 240), (x - 230, 1080 - 240)], fill=(110, 80, 50), outline=INK, w=3)
    pen.line([(x, 1080 - 260), (x, 1080 - 560)], (110, 80, 50), 12)
    virgen(pen, x, 1080 - 720, 0.36, frame=True, glow_=0.5)
    PL.god_rays(pen, (x, 1080 - 720), t, 8, 600, 360, alpha=14, base=0)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.55), "pan_r", None, 0.4)

@shot(L1(89), DAY)
def B87(t, D):
    img = bg("basday", lambda p: basil_day(p, 0)); pen = Pen()
    for i in range(9): pen.line([(440 + i * 130, 860), (440 + i * 130, 260)], (150, 120, 70), 8)
    for j in range(6): pen.line([(440, 860 - j * 110), (1480, 860 - j * 110)], (150, 120, 70), 7)
    pen.poly([(760, 720), (1160, 720), (1160, 820), (760, 820)], fill=(240, 236, 220), outline=INK, w=4)
    label(pen, (960, 772), "CERRADO · EN REPARACIÓN", 30, 255, "georgiab.ttf", (150, 40, 40), 0)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "drift")

@shot(L1(90), DAY)
def B88(t, D):
    tg = T0("B88") + t
    img = bg("basday", lambda p: basil_day(p, 0)); pen = Pen()
    stamp(pen, t, 0.3, "2009", (1640, 160), 80)
    caption(pen, tg, wt(90, "Templo Expiatorio"), "Templo Expiatorio a Cristo Rey", (800, 150), 52)
    for i in range(4): walker(pen, pick(["la1930", "mujer60", "nino", "hombre60"][i], i + 20), 300 + i * 420, 1090, 440 if i != 2 else 320, t, i, None, smile=0.5)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "push", "low", 0.5)

@shot(L1(91), PAPER)
def B89(t, D):  # a world that no longer exists: three old photos
    tg = T0("B89") + t
    img = Image.new("RGB", (W, H), (110, 74, 48)); pen = Pen()
    for i in range(9): pen.line([(0, i * 130), (W, i * 130 + 30)], (96, 64, 40), 3)
    img = fin(img, pen)
    src = [("SH08", 3.0, 5.4, T0("B89") + 0.6), ("B57", 2.0, 9.6, wt(91, "las mañanitas")), ("B67", 3.0, 7.4, wt(91, "los niños"))]
    slots = [((480, 420), -5), ((1440, 400), 4), ((960, 760), -2)]
    for (sid, tt, dd, at), (pos, ang) in zip(src, slots):
        u = prog(tg, at - 0.3, at + 0.3)
        if u <= 0: continue
        im = cache("ph_" + sid, lambda sid=sid, tt=tt, dd=dd: sepia(FUN[sid](tt, dd).resize((560, 315), Image.LANCZOS), 0.85 if sid != "B57" else 1.0))
        if sid == "B57": im = im.convert("L").convert("RGB")
        card_ = Image.new("RGB", (600, 355), (246, 240, 226)); card_.paste(im, (20, 20))
        spr = card_.convert("RGBA").rotate(ang + (1 - ease_out(u)) * 12, expand=True, resample=Image.BICUBIC)
        rgba = img.convert("RGBA"); d = 1 - ease_out(u)
        rgba.alpha_composite(spr, (int(pos[0] - spr.width / 2 + d * 100), int(pos[1] - spr.height / 2 - d * 150))); img = rgba.convert("RGB")
    p2 = Pen(); caption(p2, tg, T0("B89") + 1.2, "una época que ya no existe", (960, 90), 48); img = fin(img, p2)
    return PL.camera(img, t, D, "wide", (0.5, 0.5), "push", None, 0.5)

@shot(L1(92), PAPER)
def B90(t, D):
    m = cache("namap", na_map).copy(); pen = Pen(); map_overlay(pen, 1.0)
    x, y = MM(*CITY["CDMX"]); warm_glow(pen, x, y, 160, int(120 * prog(t, 0.2, 1.0)), (255, 210, 140)); map_pin(pen, x, y, 1.2)
    return PL.camera(fin(m, pen), t, D, "full", (x / W, y / H), "pull")

@shot(L1(93), PAPER)
def B91(t, D):
    m = cache("namap", na_map).copy(); pen = Pen(); map_overlay(pen, 1.0)
    a = MM(*CITY["CDMX"]); b = MM(*CITY["LA"]); u = prog(t, 0.0, D - 0.2)
    draw_route(pen, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 80), b], u, (150, 46, 40), 7, (14, 8), True)
    for i in range(4):
        q = path_point(smooth([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 80), b], 10), clamp(u - i * 0.06))[0]
        tiny_walker(pen, q[0], q[1], 46, "day", seed=i)
    return PL.camera(fin(m, pen), t, D, "full", (0.36, 0.45), "pan_l", None, 0.4)


# ================================================================ PART 9 — Los Ángeles (94–97)
@shot(wt(94, "organizó"), SEP)
def B92(t, D):
    img = bg("eastla", lambda p: east_la(p, 0)); pen = Pen()
    for i, x in enumerate((420, 700, 980, 1260)):
        walker(pen, pick("la1930", i + 2), x + t * 40, 1080, 520 if i != 3 else 360, t, i, None, smile=0.3, brow_shape="concerned" if i == 0 else "neutral",
               armR=(20, 20, "fist"))
    pen.poly(ell(700 + t * 40 + 60, 900, 60, 40), fill=(110, 80, 56), outline=INK, w=3)  # suitcase
    stamp(pen, t, 0.3, "1931", (1600, 150), 80)
    caption(pen, T0("B92") + t, wt(94, "persecución"), "huyendo de la persecución religiosa", (760, 140), 44)
    return flicker(sepia(PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.55), "pan_r", None, 0.3), 0.75), t, 0.05)

def procession(pen, t, x0, n=6, light=None, dancers=False):
    carro_alegorico(pen, x0 + 700, 1080, 0.9, t)
    for i in range(n):
        grp = "danzante" if dancers and i < 3 else ["la1930", "mujer60", "campesina", "hombre60", "nina", "anciano"][i % 6]
        P = dance_pose(t, i) if grp == "danzante" else PL.walk2(t, 3.0, i, eyes="closed" if i % 3 == 0 else "open", mouth="sing" if i % 2 else "X")
        person(pen, pick(grp, i + 5), P, x0 + 300 - i * 170, 1090, 460 if grp != "nina" else 340, light)

@shot(L1(94), SEP)
def B93(t, D):
    tg = T0("B93") + t
    img = bg("eastla", lambda p: east_la(p, 0)); pen = Pen()
    procession(pen, t, 400 + t * 40, 6)
    caption(pen, tg, wt(94, "este de Los Ángeles"), "este de Los Ángeles", (960, 120))
    return flicker(sepia(PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.55), "pan_r", None, 0.3), 0.7), t, 0.05)

@shot(L1(95), DAY)
def B94(t, D):
    tg = T0("B94") + t
    img = bg("eastla", lambda p: east_la(p, 0)); pen = Pen()
    procession(pen, t, 500 + t * 40, 7)
    crowd_back(pen, t, 1130, 12, 1.1, seed=140, candles=0)
    caption(pen, tg, wt(95, "más antigua"), "la procesión religiosa más antigua de la ciudad", (960, 120), 44)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "drift")

@shot(L1(96), DAY)
def B95(t, D):
    img = bg("eastla", lambda p: east_la(p, 0)); pen = Pen()
    procession(pen, t, 600 + t * 30, 7, None, True)
    caption(pen, T0("B95") + t, wt(96, "igual que"), "igual que en la Villa", (960, 120))
    return PL.camera(fin(img, pen), t, D, "full", (0.45, 0.55), "orbit", "low", 0.6)

@shot(wt(97, "cada 12"), PAPER)
def B96(t, D):
    tg = T0("B96") + t
    m = cache("namap", na_map).copy(); pen = Pen(); map_overlay(pen, 1.0)
    for city, w_ in (("California", "California"), ("Texas", "Texas"), ("Chicago", "Illinois")):
        u = prog(tg, wt(97, w_) - 0.2, wt(97, w_) + 0.2)
        if u > 0:
            x, y = MM(*CITY[city]); map_pin(pen, x, y, back_out(u)); label(pen, (x, y + 50), w_, 36, int(255 * u), "palab.ttf", INK, 4)
    rnd = random.Random(3)
    for i in range(14):
        u = prog(tg, wt(97, "tantos") + i * 0.12, wt(97, "tantos") + i * 0.12 + 0.2)
        if u > 0: map_pin(pen, *MM(rnd.uniform(-122, -75), rnd.uniform(28, 46)), 0.6 * back_out(u))
    return PL.camera(fin(m, pen), t, D, "wide", (0.5, 0.45), "push", None, 0.4)

@shot(L1(97), CANDLE)
def B97(t, D):  # a parish in the US at midnight
    img = Image.new("RGB", (W, H)); pen = Pen(); church_exterior(pen, t)
    crowd_back(pen, t, 960, 16, 0.8, seed=150, light=NIGHT_L, candles=0.5, sing=1); crowd_back(pen, t, 1080, 11, 1.15, seed=151, light=NIGHT_L, candles=0.4, sing=1)
    notes(pen, 960, 420, t, 8, 800, (250, 240, 214), 3)
    clock(pen, 1700, 220, 110, 12, 0)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "push")


# ================================================================ PART 10 — ending (98–105)
@shot(L1(98), PAPER)
def B98(t, D): return year_card(t, D, 1966, 2026, 0.3, 1.9)

@shot(wt(99, "el niño"), CANDLE)
def B99(t, D):
    img = Image.new("RGB", (W, H)); pen = Pen(); vgrad(pen, 0, H, (64, 50, 60), (110, 80, 70), 8)
    warm_glow(pen, 960, 520, 700, 70); virgen(pen, 1200, 420, 0.55, glow_=0.5)
    for i, x in enumerate((1000, 1400)): veladora(pen, x, 860, 1.2, t, seed=i)
    act(pen, "abuela_g", 640, 1180, 720, t, 1, ((255, 190, 120), 0.08), turn=0.4, eyes="closed", tears=0.4, smile=0.5, brow_shape="sad",
        armL={"target": (640, 820), "hand": "open"}, armR={"target": (670, 820), "hand": "open"})
    caption(pen, T0("B99") + t, wt(99, "la abuela"), "la abuela que reza", (960, 120))
    return PL.camera(fin(img, pen), t, D, "full", (0.45, 0.5), "push")

@shot(wt(99, "y una familia"), WARM)
def B100(t, D):
    img = bg("home", lambda p: home(p, 0)); pen = Pen()
    act(pen, pick("nino", 0), 960, 1260, 860, t, 0.4, None, mouth="smile_open", sparkle=1, emote="sparkle", turn=0.1)
    caption(pen, T0("B100") + t, wt(99, "bigotito"), "el niño con su bigotito pintado", (960, 120))
    return PL.camera(fin(img, pen), t, D, "medium_close", (0.5, 0.58), "push")

def la_kitchen(pen, t):
    room(pen, t, "night", window=True, bed=False, saint=False, floor_y=820)
    table(pen, 700, 1300, 900, 150, (150, 100, 70), cloth=(230, 220, 200))

@shot(L1(99), CANDLE)
def B101(t, D):  # a family far away still remembers the Villa
    tg = T0("B101") + t
    img = bg("lak", lambda p: la_kitchen(p, 0)); pen = Pen()
    ph = sepia(cache("ph_kid", lambda: OP.FUN["SH17"](3.0, 3.3).resize((360, 202))), 0.8)
    act(pen, pick("mujer60", 11), 560, 1100, 620, t, 1, ((255, 190, 120), 0.06), turn=0.45, gaze=(0.8, 0.7), smile=0.6, tears=0.5, sparkle=1, armR={"target": (840, 880), "hand": "fist"})
    act(pen, pick("hombre60", 14), 1380, 1100, 640, t, 2, ((255, 190, 120), 0.06), turn=-0.45, gaze=(-0.8, 0.7), smile=0.7, armL={"target": (1100, 890), "hand": "fist"})
    act(pen, pick("nina", 9), 1640, 1150, 420, t, 3, ((255, 190, 120), 0.06), turn=-0.5, gaze=(-1, 0.3), mouth="awe", sparkle=1)
    card_ = Image.new("RGB", (390, 232), (246, 240, 226)); card_.paste(ph, (15, 15))
    pen.paste(card_.convert("RGBA").rotate(-4, expand=True).resize((410 * SS, 260 * SS)), (970, 860))
    caption(pen, tg, wt(99, "todavía se acuerda"), "todavía se acuerda de la Villa", (960, 110))
    return PL.camera(fin(img, pen), t, D, "full", (0.5, 0.55), "push")

@shot(L1(102), PAPER)
def B102(t, D):
    img = paper().copy(); pen = Pen(); picado_row(pen, 40, t, 40, 7, 64)
    act(pen, "jd", 360, 1060, 520, t, 0.3, None, mouth="smile_open", armR=(150, 30, "open"), sparkle=1)
    comment_cards(pen, t, wt(100, "de dónde") - T0("B102"), 640, 260, 3)
    return PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "drift")

@shot(L1(103), PAPER)
def B103(t, D):
    tg = T0("B103") + t
    img = paper().copy(); pen = Pen(); picado_row(pen, 50, t, 40, 5, 70)
    tp = wt(103, "suscríbete") - T0("B103") + 0.4
    u = prog(t, 0.1, 0.45)
    if u > 0: sub_button(pen, 800, 560, 1.45 * back_out(u) * (0.94 if tp - 0.1 < t < tp + 0.1 else 1), t > tp)
    if 0.6 < t < tp + 0.35:
        v = ease_out(prog(t, 0.6, tp - 0.1)) - ease_in(prog(t, tp + 0.1, tp + 0.35)); hx, hy = lerp(1200, 900, v), lerp(900, 610, v)
        pen.capsule((hx + 260, hy + 260), (hx + 40, hy + 40), 34, (200, 152, 110), INK, 4); pen.ellipse(hx + 40, hy + 40, 44, 40, fill=(200, 152, 110), outline=INK, w=4)
        pen.capsule((hx + 30, hy + 30), (hx, hy), 13, (200, 152, 110), INK, 3.5)
    ub = prog(t, tp + 0.4, tp + 0.7)
    if ub > 0: bell(pen, 1390, 600, back_out(ub) * 1.3, math.sin((t - tp) * 22) * 22 * max(0, 1 - prog(t, tp + 0.7, tp + 1.8)))
    caption(pen, tg, wt(103, "compártelo"), "compártelo con tu familia", (960, 900), 46)
    return img if False else fin(img, pen)

def pueblo_la(pen, t):
    vgrad(pen, 0, 700, (236, 200, 150), (246, 226, 190)); pen.poly([(0, 700), (W, 700), (W, H), (0, H)], fill=(196, 170, 120), outline=INK, w=3)
    pen.poly(smooth([(-50, 700), (400, 540), (800, 600), (1300, 520), (1980, 640), (1980, 720), (-50, 720)], 6), fill=(170, 150, 110), outline=INK, w=3)
    for x, w_, h_ in ((180, 320, 200), (560, 280, 170), (1380, 340, 190), (1740, 260, 160)):
        pen.poly([(x - w_ / 2, 820), (x + w_ / 2, 820), (x + w_ / 2, 820 - h_), (x - w_ / 2, 820 - h_)], fill=(214, 180, 140), outline=INK, w=4)
        pen.poly([(x - w_ / 2 - 10, 820 - h_), (x + w_ / 2 + 10, 820 - h_), (x + w_ / 2, 820 - h_ - 20), (x - w_ / 2, 820 - h_ - 20)], fill=(150, 110, 80), outline=INK, w=3)
        pen.poly([(x - 30, 820), (x + 30, 820), (x + 30, 740), (x - 30, 740)], fill=(110, 80, 56), outline=INK, w=3)
    pen.poly([(860, 820), (1060, 820), (1060, 520), (960, 440), (860, 520)], fill=(232, 214, 186), outline=INK, w=4)   # plaza church
    pen.poly([(920, 520), (1000, 520), (1000, 420), (960, 380), (920, 420)], fill=(232, 214, 186), outline=INK, w=3)
    pen.line([(960, 380), (960, 330)], INK, 5); pen.line([(944, 348), (976, 348)], INK, 5); bell(pen, 960, 470, 0.35, 0)

@shot(L1(104), SEP)
def B104(t, D):
    tg = T0("B104") + t
    img = bg("pueblo", lambda p: pueblo_la(p, 0)); pen = Pen()
    for i, (grp, x) in enumerate((("campesino", 300), ("campesina", 520), ("espanol", 1520))): walker(pen, pick(grp, i + 6), x + t * 30, 1060, 440, t, i, None, smile=0.5)
    u = prog(tg, wt(104, "próximo") - 0.2, wt(104, "próximo") + 0.3)
    if u > 0: title_ribbon(pen, 960, 150, 900, u, 110); label(pen, (960, 152), "PRÓXIMO VIDEO", 54, int(255 * u), "palab.ttf", INK, 0)
    caption(pen, tg, wt(104, "pueblo mexicano"), "Los Ángeles, cuando era un pueblo mexicano", (960, 980), 44)
    return sepia(PL.camera(fin(img, pen), t, D, "wide", (0.5, 0.5), "push"), 0.6)

@shot(L1(105) + 1.6, NIGHT)
def B105(t, D):  # ¡Hasta la próxima!
    img, pen = atrio_bg(t)
    crowd_back(pen, t, 900, 18, 0.62, seed=160, light=NIGHT_L, candles=0.4)
    for who, x, h, sd in (("abuela_g", 560, 560, 0), ("mama", 1380, 580, 2)):
        act(pen, who, x, 1110, h, t, sd, NIGHT_L, mouth="smile_open", sparkle=0.8, armR=(150 + math.sin(t * 8) * 14, 30, "open"))
    img = fin(img, pen)
    img, _ = papa_carry(img, t, 960, 1120, 600, NIGHT_L, walk=False, kid_pose=dict(armR=(160 + math.sin(t * 9) * 16, 30, "open")))
    p2 = Pen(); u = prog(t, 0.2, 0.7)
    if u > 0: title_ribbon(p2, 960, 150, 900, u, 120); label(p2, (960, 152), "¡Hasta la próxima!", 64, int(255 * u), "palab.ttf", INK, 0)
    img = PL.camera(fin(img, p2), t, D, "wide", (0.5, 0.5), "pull")
    fo = prog(t, D - 1.0, D)
    return Image.blend(img, Image.new("RGB", (W, H)), ease_io(fo)) if fo > 0 else img


# ---------------------------------------------------------------- assemble
for i, sid in enumerate(OP.IDS): pass
SC = []
for s in OP.SC: SC.append(dict(s))
for sid, a, b, fn, look in SHOTS:
    f0, f1 = round(a * FPS), round(b * FPS); SC.append(dict(id=sid, f0=f0, f1=f1, start=f0 / FPS, D=(f1 - f0) / FPS))
START = {s["id"]: s["start"] for s in SC}
def T0(sid): return START[sid]
TOTAL = SC[-1]["f1"] / FPS

def _wrap(sid, fn, look):
    lt, mood, atm = look
    def f(t, D):
        PL.set_light(lt); OVER.clear()
        img = fn(t, D)
        if OVER:
            pen = Pen()
            for o in OVER: o(pen)
            OVER.clear(); img = composite(img, pen.result())
        if atm:
            pen = Pen()
            if atm == "fog": PL.motes(pen, t, 22, (0, 200, W, 1080), (200, 210, 255), seed=3, alpha=100)
            if atm == "dust": PL.motes(pen, t, 22, (0, 0, W, 1080), (255, 236, 200), seed=7, rise=12, alpha=100)
            img = composite(img, pen.result())
        return PL.grade(img, mood)
    return f
FUN = dict(OP.FUN)
for sid, a, b, fn, look in SHOTS: FUN[sid] = _wrap(sid, fn, look)


# ---------------------------------------------------------------- audio
SR = OP.SR
def drum_loop(dur, bpm=112):
    n = int(dur * SR); out = np.zeros(n, np.float32); beat = 60 / bpm; t_ = 0.0; k = 0
    while t_ < dur:
        i = int(t_ * SR); m = min(int(0.5 * SR), n - i)
        if m > 0:
            tt = np.arange(m) / SR; f = 70 if k % 4 in (0, 2) else 110
            out[i:i + m] += (np.sin(2 * np.pi * f * tt * (1 - tt * 0.6)) * np.exp(-tt * 9) * (1.0 if k % 4 == 0 else 0.6)).astype(np.float32)
            rng = np.random.default_rng(k); r = min(int(0.08 * SR), n - i)
            out[i:i + r] += (rng.standard_normal(r) * np.exp(-np.arange(r) / 300) * 0.25).astype(np.float32)  # ankle rattles
        t_ += beat / 2; k += 1
    return out / max(1e-6, np.abs(out).max())

def drone(dur, f=73.4):
    n = int(dur * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) * 0.6 + np.sin(2 * np.pi * f * 1.5 * t) * 0.25 + np.sin(2 * np.pi * f * 2.01 * t) * 0.15
    y *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.2 * t)
    return (y * np.minimum(1, t / 2) * np.minimum(1, (dur - t) / 2)).astype(np.float32)

def sfx_list():
    S = [s for s in OP.sfx_list() if s[0] < START["B01"]]
    def add(sid, local, name, g): S.append((START[sid] + local, name, g))
    def addw(n, word, name, g, off=0.0): S.append((wt(n, word) + off, name, g))
    add("B01", 0, "synth:murmur:%.2f" % (START["B02"] - START["B01"]), 0.25); add("B02", 0.3, "synth:page:1.6", 0.45); add("B02", 1.6, "file:thud", 0.4)
    add("B04", 0.3, "choir:3.5", 0.25); add("B05", 0, "choir:%.2f" % (START["B06"] - START["B05"] + 0.5), 0.18)
    add("B07", 0.3, "file:boing", 0.25); addw(20, "rosas", "file:ting", 0.35); add("B11", 0.3, "synth:page:1.2", 0.4); addw(21, "la imagen", "choir:4", 0.3)
    addw(24, "todavía", "file:scratch", 0.35); addw(25, "1709", "file:thud", 0.35); addw(26, "muy pequeño", "synth:murmur:2.5", 0.4)
    addw(27, "hundiendo", "file:creak", 0.45); add("B20", 0, "synth:murmur:%.2f" % (START["B23"] - START["B20"]), 0.25)
    add("B26", 0.6, "file:pop", 0.3)
    for i in range(14): add("B26", 0.6 + (START["B27"] - START["B26"] - 1.0) * i / 15, "file:pop", 0.22)
    add("B27", 0, "synth:steps:%.2f" % (START["B28"] - START["B27"]), 0.3); add("B28", 0, "synth:train:%.2f" % (START["B29"] - START["B28"]), 0.5)
    for i in range(7): add("B29", 0.3 + (START["B30"] - START["B29"] - 0.9) * i / 7, "file:scratch", 0.18)
    add("B32", 0.1, "synth:bus:2.5", 0.4); addw(37, "estandartes", "file:whoosh", 0.3)
    for w_ in ("Puebla", "Hidalgo", "Estado", "Michoacán", "Querétaro"): addw(39, w_, "file:pop", 0.3)
    add("B35", 0, "synth:steps:%.2f" % (START["B36"] - START["B35"]), 0.3); add("B36", 0.2, "file:ding", 0.3)
    for w_ in ("calzón", "camisa", "huaraches", "sombrerito", "ayate"): addw(44, w_, "file:pop", 0.3)
    add("B41", 0.0, "file:whoosh_hi", 0.3); add("B41", START["B42"] - START["B41"] - 1.2, "file:ting", 0.35)
    for w_ in ("falda", "blusa", "trenzas", "rebozo"): addw(46, w_, "file:pop", 0.3)
    add("B44", 0.2, "file:ting", 0.3)
    add("B46", 0, "synth:page:0.5", 0.3); addw(50, "llorara", "synth:cry:1.2", 0.25)
    add("B49", 0, "synth:tvhiss:%.2f" % (START["B51"] - START["B49"]), 0.08); add("B51", 0, "synth:projector:%.2f" % (START["B52"] - START["B51"]), 0.25)
    add("B55", 0.0, "bell", 0.4); add("B56", 0, "choir:%.2f" % (START["B57"] - START["B56"] + 0.5), 0.28); add("B57", 0, "choir:%.2f" % (START["B58"] - START["B57"]), 0.18)
    for w_ in ("recuerdas", "te tocó", "Cuéntanos"): addw({"recuerdas": 59, "te tocó": 60, "Cuéntanos": 61}[w_], w_, "file:pop", 0.35)
    add("B59", 0, "synth:murmur:%.2f" % (START["B60"] - START["B59"]), 0.3)
    add("B60", 0, "drums:%.2f" % (START["B62"] - START["B60"] + 0.5), 0.42); addw(63, "caracoles", "conch", 0.35)
    for w_ in ("atole", "tamales", "buñuelos", "gorditas"): addw(66, w_, "file:pop", 0.3)
    add("B65", 0.6, "file:click", 0.5); add("B65", 0.62, "file:ting", 0.3); addw(70, "quietecito", "file:boing", 0.25); add("B67", START["B68"] - START["B67"] - 0.8, "file:click", 0.5)
    add("B69", 0, "synth:projector:%.2f" % (START["B73"] - START["B69"]), 0.2); add("B69", 0.1, "file:sting", 0.3)
    add("B72", 0.3, "file:steam", 0.3); add("B73", 0, "synth:tick:1.6", 0.4); addw(76, "explotó", "file:boom", 0.6, -0.15)
    add("B74", 0.1, "synth:debris:2.0", 0.4); addw(78, "intacta", "choir:3", 0.3); addw(79, "cristal", "file:ting", 0.4); addw(80, "recibió", "file:clank", 0.5, 0.3)
    add("B82", 0.4, "synth:page:2.2", 0.45); add("B82", 2.6, "file:thud", 0.4); addw(86, "hundiendo", "file:creak", 0.4)
    add("B84", 0.2, "synth:construction:%.2f" % (START["B85"] - START["B84"]), 0.3); add("B85", 0.2, "synth:fireworks:%.2f" % (START["B86"] - START["B85"]), 0.35)
    add("B85", 0, "bell", 0.3); add("B86", 0, "choir:%.2f" % (START["B87"] - START["B86"] + 0.4), 0.22); add("B88", 0.3, "file:thud", 0.35)
    for sid_ in ("B89",):
        for i, w_ in enumerate(("la vieja Basílica", "las mañanitas", "los niños")): addw(91, w_, "synth:page:0.5", 0.4)
    add("B92", 0, "synth:projector:%.2f" % (START["B94"] - START["B92"]), 0.18); add("B93", 0, "synth:steps:%.2f" % (START["B94"] - START["B93"]), 0.25)
    add("B95", 0, "drums:%.2f" % (START["B96"] - START["B95"]), 0.3)
    for w_ in ("California", "Texas", "Illinois"): addw(97, w_, "file:pop", 0.35)
    add("B97", 0, "choir:%.2f" % (START["B98"] - START["B97"]), 0.28); add("B97", 0.1, "bell", 0.3)
    add("B98", 0.3, "synth:page:1.6", 0.45); add("B98", 1.9, "file:thud", 0.4)
    for w_ in ("de dónde", "Todavía", "Escríbelo"): addw({"de dónde": 100, "Todavía": 101, "Escríbelo": 102}[w_], w_, "file:pop", 0.35)
    addw(103, "suscríbete", "file:click", 0.5, 0.4); addw(103, "suscríbete", "file:ding", 0.45, 0.8)
    add("B105", 0.2, "file:sting", 0.3)
    return S

def synth2(kind, dur):
    n = int(dur * SR); t = np.arange(n) / SR; rng = np.random.default_rng(n % 997 + len(kind)); x = rng.standard_normal(n).astype(np.float32)
    env = (np.minimum(1, t * 3) * np.minimum(1, (dur - t) * 3)).astype(np.float32)
    mv = OP._movavg
    if kind == "train":
        ch = np.sign(np.sin(2 * np.pi * 3.2 * t)) * 0.5 + 0.5; y = mv(x, 20) * 4 * (0.4 + 0.6 * ch); y += 0.3 * np.sin(2 * np.pi * 440 * t) * (t < 0.8)
        return (y * env * np.minimum(1, np.sin(np.pi * t / dur) * 2)).astype(np.float32)
    if kind == "bus": return (mv(x, 60) * 5 * (0.7 + 0.3 * np.sin(2 * np.pi * 30 * t)) * env).astype(np.float32)
    if kind == "tvhiss": return ((x - mv(x, 3)) * 0.3 * env).astype(np.float32)
    if kind == "projector": return ((mv(x, 8) * 0.6 * (np.sin(2 * np.pi * 18 * t) > 0.6) + (x - mv(x, 4)) * 0.05) * env).astype(np.float32)
    if kind == "debris":
        y = np.zeros(n, np.float32)
        for k in range(int(dur * 14)):
            i = int(rng.uniform(0, n - 3000)); y[i:i + 3000] += (rng.standard_normal(3000) * np.exp(-np.arange(3000) / rng.uniform(200, 900))).astype(np.float32) * np.exp(-i / n * 2)
        return y * 0.5
    if kind == "construction":
        y = mv(x, 80) * 3 * env
        for k in range(int(dur * 1.5)):
            i = int(rng.uniform(0, n - 4000)); y[i:i + 4000] += (np.sin(2 * np.pi * 900 * np.arange(4000) / SR) * np.exp(-np.arange(4000) / 500)).astype(np.float32)
        return y.astype(np.float32)
    if kind == "fireworks":
        y = np.zeros(n, np.float32)
        for k in range(int(dur * 1.3)):
            i = int(rng.uniform(0, n - 20000)); y[i:i + 20000] += (rng.standard_normal(20000) * np.exp(-np.arange(20000) / 2500)).astype(np.float32)
        return y * 0.5
    if kind == "cry":
        return (np.sin(2 * np.pi * (480 + 80 * np.sin(2 * np.pi * 3 * t)) * t) * env * 0.4).astype(np.float32)
    return OP.synth(kind, dur)

def conch(dur=2.0):
    n = int(dur * SR); t = np.arange(n) / SR; f = 233 * (1 + 0.02 * np.minimum(1, t))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(f) / SR) + 0.2 * np.random.default_rng(1).standard_normal(n) * 0.05
    return (y * np.minimum(1, t * 4) * np.minimum(1, (dur - t) * 2)).astype(np.float32)

def build_audio(out_wav):
    n = int(TOTAL * SR) + SR
    vo = OP.read_audio(OP.VOICE); v = np.zeros(n, np.float32); v[:min(n, len(vo))] = vo[:n]
    fx = np.zeros(n, np.float32)
    for at, name, g in sfx_list():
        k = name.split(":")
        if k[0] == "file": a = OP.sfx_file(k[1])
        elif k[0] == "bell": a = OP.church_bell(5.0)
        elif k[0] == "choir": a = OP.choir(float(k[1]))
        elif k[0] == "drums": a = drum_loop(float(k[1]))
        elif k[0] == "conch": a = conch(2.0)
        else: a = synth2(k[1], float(k[2]))
        a = a / max(1e-6, np.abs(a).max()) * g
        i = int(max(0, at) * SR)
        if i >= n: continue
        m = min(len(a), n - i); fx[i:i + m] += a[:m]
    tt = np.arange(n) / SR
    mu = OP.guitar_waltz(TOTAL + 1)[:n]; mus = np.zeros(n, np.float32); mus[:len(mu)] = mu
    def win(a, b, f=1.0): return np.clip((tt - a) / f, 0, 1) * np.clip((b - tt) / f, 0, 1)
    dip = 1 - 0.75 * win(OP.CUTS[8] - 0.5, OP.CUTS[10] + 0.5, 0.5)            # midnight in the opening
    dip *= 1 - 0.9 * win(OP.CUTS[13], OP.CUTS[14] + 0.6, 0.4)                 # 1921 teaser
    dip *= 1 - 0.85 * win(START["B69"], START["B82"], 1.0)                    # the 1921 story: drone instead
    dip *= 1 - 0.6 * win(START["B60"], START["B62"], 0.8)                     # concheros drums
    dr = drone(START["B82"] - START["B69"] + 1.0); dd = np.zeros(n, np.float32); i0 = int(START["B69"] * SR); dd[i0:i0 + len(dr)] = dr[: n - i0]
    env = OP._movavg(np.abs(v), int(0.35 * SR)); duck = 1 - 0.5 * np.clip(env / (env.max() * 0.15), 0, 1)
    fade = np.clip(tt / 1.5, 0, 1) * np.clip((TOTAL - tt) / 2.5, 0, 1)
    mix_ = v + fx * 0.5 + mus * 0.16 * duck * fade * dip + dd * 0.10 * duck
    mix_ = mix_[: int(TOTAL * SR)]
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix_, -1, 1) * 32767).astype(np.int16).tobytes())


# ---------------------------------------------------------------- render
BUILD = os.path.join(HERE, "build_full")
OUT = os.path.join(EP, "11_EXPORT", "EP006_la_villa_1966_v01.mp4")
CH = "acompressor=threshold=0.25:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.8:level=false"

def seg_ok(path, n):
    if not os.path.exists(path) or os.path.getsize(path) < 2000: return False
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", path], capture_output=True, text=True)
    try: return int(r.stdout.strip()) == n
    except ValueError: return False

def render_scene(s):
    out = os.path.join(BUILD, f"seg_{s['id']}.mp4")
    if seg_ok(out, s["f1"] - s["f0"]): return s["id"] + " (kept)"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(s["f1"] - s["f0"]):
        p.stdin.write(paper_grain_overlay(FUN[s["id"]](i / FPS, s["D"]), 5, 0.035).tobytes())
    p.stdin.close(); p.wait(); return s["id"]

def _render_id(sid): return render_scene(next(x for x in SC if x["id"] == sid))

def main():
    os.makedirs(BUILD, exist_ok=True); os.makedirs(os.path.join(HERE, "qc", "full"), exist_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else "list"
    if mode == "list":
        for s in SC: print(s["id"], f"{s['start']:.2f}", f"{s['D']:.2f}")
        print(len(SC), f"{TOTAL:.2f}s"); return
    if mode == "stills":
        sel = sys.argv[2] if len(sys.argv) > 2 else "B"
        ids = [s["id"] for s in SC if s["id"].startswith(tuple(sel.split(",")))]
        import traceback
        rows = []
        for i in ids:
            s = next(x for x in SC if x["id"] == i)
            try: rows.append([FUN[i](u * s["D"], s["D"]).resize((480, 270), Image.LANCZOS) for u in (0.15, 0.55, 0.92)])
            except Exception as e:
                print("ERR", i, repr(e)); traceback.print_exc(limit=-3); rows.append([Image.new("RGB", (480, 270), (255, 0, 255))] * 3)
        for k in range(0, len(rows), 8):
            chunk = rows[k:k + 8]; m = Image.new("RGB", (1440, 270 * len(chunk)))
            for j, r in enumerate(chunk):
                for c, im in enumerate(r): m.paste(im, (c * 480, j * 270))
                ImageDraw.Draw(m).text((6, j * 270 + 4), ids[k + j], fill=(255, 0, 0))
            m.save(os.path.join(HERE, "qc", "full", f"sheet_{sel.replace(',', '_')}_{k // 8:02d}.png"))
        print("stills ok", len(ids)); return
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 8
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    todo = [s["id"] for s in sorted(SC, key=lambda s: -(s["f1"] - s["f0"])) if (not only or s["id"] in only)]
    with Pool(jobs) as pool:
        for sid in pool.imap_unordered(_render_id, todo): print("done", sid, flush=True)
    if only and "--final" not in sys.argv: return
    lst = os.path.join(BUILD, "segs.txt")
    with open(lst, "w") as f:
        for s in SC: f.write(f"file 'seg_{s['id']}.mp4'\n")
    wav = os.path.join(BUILD, "mix_raw.wav"); build_audio(wav)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", CH, "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-shortest", OUT], check=True)
    print("FINAL", OUT, f"{TOTAL:.2f}s")

if __name__ == "__main__":
    main()
