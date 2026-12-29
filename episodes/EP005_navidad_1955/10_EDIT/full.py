# -*- coding: utf-8 -*-
"""EP005 «La Navidad de 1955» — full episode (opening SH01–SH14 + lines 10–129), all code-drawn.
    CHAR=A python full.py stills [ids|part]     -> qc/full_*.png
    CHAR=A python full.py render [--jobs N] [--only ids]
"""
import os, sys, json, math, random, subprocess, wave
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault("CHAR", "C")
import opening as OP
from opening import (cam, paper, plaster, text_box, blink, glow, run_pose, walk_pose, thought_cloud, family_photo, cache, W, H, FPS)
from navidad import *
from people import draw_people
from places2 import *

EP = os.path.dirname(HERE)
TL = {d["line"]: d for d in json.load(open(os.path.join(EP, "02_VOICEOVER", "timings.json"), encoding="utf-8"))["lines"]}


def person(pen, who, P, x, g, h, light=None): return draw_people(pen, who, P, x, g, h, os.environ.get("CHAR", "C"), light)

def wt(n, word, occ=1):
    """absolute time of a word in line n (character-proportional inside the spoken span)"""
    d = TL[n]; txt = d["text"]; i = -1
    for _ in range(occ): i = txt.find(word, i + 1)
    if i < 0: raise KeyError((n, word))
    return d["voStart"] + (d["voEnd"] - d["voStart"]) * i / max(1, len(txt))

def L0(n): return TL[n]["start"]
def L1(n): return TL[n]["end"]

def idle(t, seed=0.0, **k):
    p = pose(eyes="closed" if blink(t, seed) else "open", tilt=math.sin(t * 0.9 + seed) * 1.6, bob=abs(math.sin(t * 1.1 + seed)) * 1.5, t=t)
    p.update(k); return p

def talk(t, seed=0.0, **k):
    k.setdefault("mouth", "talk"); return idle(t, seed, **k)

def cut_x(img, D, t): return img


# ---------------------------------------------------------------- shot registry
SHOTS = []  # (id, start, end, fn)
_last = [OP.CUTS[13]]  # opening SH14 starts at 48.0; we end it at line 10 start

def shot(end, sid=None):
    def deco(fn):
        a = _last[0]; b = end
        assert b > a + 0.3, (fn.__name__, a, b)
        SHOTS.append((sid or fn.__name__, a, b, fn)); _last[0] = b
        return fn
    return deco


def patio(t, mode="day", decor=True, actors=(), extra=None, zoom=(1.0, 1.0), fx=(0.5, 0.5), fy=0.55, D=1.0, light=None):
    img = Image.new("RGB", (W, H)); pen = Pen(); place = vecindad(pen, t + 7, mode, decor=decor)
    outs = {}
    for a in sorted(actors, key=lambda a: -a[2]):
        who, X, z, h, pf = a[:5]
        gx, gy, hh = place(X, z, h)
        outs[a[5] if len(a) > 5 else who] = person(pen, who, pf(t), gx, gy, hh, light)
    if extra: extra(pen, place, outs)
    img = composite(img, pen.result())
    u = ease_io(t / D) if D else 0
    return cam(img, lerp(zoom[0], zoom[1], u), lerp(fx[0], fx[1], u), fy)


# ================================================================ PART 1 — opening (reuse SH01–SH13, SH14 shortened)
for sid in OP.IDS[:13]:
    i = OP.IDS.index(sid)
    SHOTS.append((sid, OP.CUTS[i], OP.CUTS[i + 1], (lambda f: (lambda t, D: f(t, D)))(OP.FUN[sid])))

@shot(L0(10), "SH14")
def SH14(t, D):  # year counter, no fade (the story continues)
    img = OP.SH14(min(t, D), D + 0.6)
    return img


# ================================================================ PART 2 — la vecindad (lines 10–18)
@shot(wt(10, "y un lavadero"))
def V01(t, D):  # wide establishing: long patio, rooms on both sides
    def ex(pen, place, o):
        u1 = prog(t, wt(10, "un patio") - _t0("V01"), wt(10, "un patio") - _t0("V01") + 0.4)
        u2 = prog(t, wt(10, "con cuartos") - _t0("V01"), wt(10, "con cuartos") - _t0("V01") + 0.4)
        if u1 > 0: text_box(pen, (960, 980), "un patio largo", 46, int(255 * u1), "palab.ttf")
        if u2 > 0:
            text_box(pen, (960, 760), "cuartos a los dos lados", 40, int(255 * u2), "palab.ttf")
    return patio(t, "day", False, [("abuela", 1.5, 14, 1.45, lambda t: idle(t, 1, turn=-0.5))], ex, (1.0, 1.06), (0.5, 0.5), 0.5, D)

@shot(L1(10))
def V02(t, D):  # the shared lavadero, two women washing
    sc = lambda t, s: (60 + math.sin(t * 7 + s) * 14, 40, "fist")
    def ex(pen, place, o): text_box(pen, (960, 120), "el lavadero de todos", 46, int(255 * prog(t, 0.3, 0.7)), "palab.ttf")
    return patio(t, "day", False, [("mama", -0.85, 4.6, 1.6, lambda t: idle(t, 0.3, lean=12, armL=sc(t, 0), armR=sc(t, 1.5), turn=0.6)),
                                   ("vecina", 0.85, 4.4, 1.6, lambda t: idle(t, 1.1, lean=12, armL=sc(t, 2), armR=sc(t, 3), turn=-0.6))],
                 ex, (1.0, 1.05), (0.5, 0.5), 0.6, D)

@shot(L1(11))
def V03(t, D):  # wash, chat, argue, make up
    T0 = _t0("V03")
    tw = [wt(11, w) - T0 for w in ("lavaba", "platicaba", "peleaba", "paces")]
    def st(t):
        if t < tw[1]: return "wash"
        if t < tw[2]: return "chat"
        if t < tw[3]: return "fight"
        return "peace"
    def mama(t):
        s = st(t)
        if s == "wash": return idle(t, 0, lean=12, armL=(60 + math.sin(t * 7) * 14, 40, "fist"), armR=(60 - math.sin(t * 7) * 14, 40, "fist"), turn=0.6)
        if s == "chat": return talk(t, 0, turn=0.7, armR=(40, 60, "open"), mouth="talk")
        if s == "fight": return idle(t, 0, turn=0.7, brow_shape="angry", brows=0.6, mouth="talk", armR=(70, 30, "point"), lean=6)
        return idle(t, 0, turn=0.7, eyes="happy", mouth="laugh", armR={"target": (1010, 640), "hand": "open"})
    def vec(t):
        s = st(t)
        if s == "wash": return idle(t, 1, lean=12, armL=(60 + math.sin(t * 7 + 2) * 14, 40, "fist"), armR=(60 - math.sin(t * 7 + 2) * 14, 40, "fist"), turn=-0.6)
        if s == "chat": return idle(t, 1, turn=-0.7, eyes="happy", mouth="laugh")
        if s == "fight": return idle(t, 1, turn=-0.7, brow_shape="angry", brows=0.6, mouth="talk", armL=(40, 80, "fist"), armR=(40, 80, "fist"))
        return idle(t, 1, turn=-0.7, eyes="happy", mouth="laugh", armL={"target": (900, 640), "hand": "open"})
    img = paper().copy(); pen = Pen()
    table(pen, 620, 1300, 900, 200, (170, 164, 150))
    pen.poly([(660, 880), (1260, 880), (1240, 860), (680, 860)], fill=(120, 140, 150), outline=INK, w=3)
    x0, x1 = (720, 1200) if st(t) != "peace" else (840, 1080)
    person(pen, "mama", mama(t), x0, 1000, 640); person(pen, "vecina", vec(t), x1, 1000, 640)
    table(pen, 620, 1300, 900, 200, (170, 164, 150))
    s = st(t)
    if s == "fight":
        for k_ in range(3): ink_stroke(pen, (900 + k_ * 40, 260), (940 + k_ * 40, 330), 1.0, 14, ACCENT)
    if s == "peace": pen.text((960, 230), "♥", font("seguisym.ttf", 90), fill=ACCENT)
    labels = ["se lavaba", "se platicaba", "se peleaba", "se hacían las paces"]
    k2 = ["wash", "chat", "fight", "peace"].index(s)
    text_box(pen, (960, 110), labels[k2], 46, 255, "palab.ttf")
    return composite(img, pen.result())

@shot(L1(12))
def V04(t, D):  # everybody knew everybody's life: heads peek out of doors
    def ex(pen, place, o):
        for i, (X, z, who, at) in enumerate(((-2.7, 4, "abuela", 0.2), (2.7, 4.6, "vecino", 0.6), (-2.7, 8, "vecina", 0.9), (2.7, 9, "abuelo", 1.2))):
            u = ease_out(prog(t, at, at + 0.4))
            if u <= 0: continue
            gx, gy, hh = place(X + (-0.4 if X > 0 else 0.4) * u, z, 1.55)
            person(pen, who, idle(t, i, gaze=(1 if X < 0 else -1, 0), turn=0.6 if X < 0 else -0.6, brows=0.8, mouth="O" if i % 2 else "X"), gx, gy, hh)
    return patio(t, "day", False, [("nina", 0.2, 5, 1.15, lambda t: idle(t, 2, eyes="wide", mouth="O"))], ex, (1.0, 1.05), (0.5, 0.5), 0.55, D)

@shot(L1(13))
def V05(t, D):  # December changes the face of the vecindad
    a = patio(t, "day", False, [], None, (1.04, 1.04), (0.5, 0.5), 0.5, D)
    b = patio(t, "dusk", True, [("nino", -0.5, 5, 1.2, lambda t: idle(t, 0, eyes="happy", mouth="laugh", armL=(150, -20, "open"), armR=(150, -20, "open")))], None, (1.04, 1.08), (0.5, 0.5), 0.5, D)
    u = ease_io(prog(t, wt(13, "cambiaba") - _t0("V05") - 0.6, wt(13, "cambiaba") - _t0("V05") + 0.6))
    return Image.blend(a, b, u)

@shot(L1(14))
def V06(t, D):  # the señoras organise (late November)
    def ex(pen, place, o): pass
    img = plaster().copy(); pen = Pen()
    wall_calendar(pen, 1500, 120, 11, 1955, 0.8, circle=([28], prog(t, 0.6, 1.4)))
    for i, (who, x) in enumerate((("mama", 420), ("vecina", 760), ("abuela", 1080))):
        person(pen, who, talk(t, i * 0.7, mouth="talk" if int(t * 1.2 + i) % 3 == 0 else "X", turn=0.5 if x < 700 else -0.4, armR=(40 + 20 * math.sin(t + i), 70, "open")), x, 1020, 600 if who != "abuela" else 540)
    text_box(pen, (700, 110), "finales de noviembre", 44, int(255 * prog(t, 0.4, 0.8)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(15))
def V07(t, D):  # the notebook: who gives each posada, piñata, ponche, sweets
    T0 = _t0("V07")
    rows = ["la posada", "la piñata", "el ponche", "los dulces"]
    times = [wt(15, "posada") - T0, wt(15, "piñata") - T0, wt(15, "ponche") - T0, wt(15, "dulces") - T0]
    img = Image.new("RGB", (W, H), (120, 84, 56)); pen = Pen()
    for i in range(9): pen.line([(0, i * 130), (W, i * 130 + 40)], (104, 70, 46), 3)
    notebook(pen, 900, 560, 1100, 900, rows, t, times, "¿Quién pone…?")
    for i, at in enumerate(times):
        if t > at: pen.text((1020, 560 - 450 + 150 + i * 112), ["Doña Lupe", "Don Chuy", "Doña Toña", "todos"][i], font("palai.ttf", 46), fill=(140, 50, 50), anchor="lm")
    pen.line([(1500, 900), (1600, 700)], (230, 190, 80), 18); pen.line([(1500, 900), (1600, 700)], INK, 2)
    return composite(img, pen.result())

@shot(L1(16))
def V08(t, D):  # little money, but together: coins into a sombrero
    img = paper().copy(); pen = Pen()
    T0 = _t0("V08"); at = wt(16, "pero") - T0
    hx, hy = 960, 760
    pen.ellipse(hx, hy + 40, 300, 60, fill=(214, 190, 130), outline=INK, w=5)
    pen.poly(smooth([(hx - 150, hy + 40), (hx - 130, hy - 120), (hx, hy - 170), (hx + 130, hy - 120), (hx + 150, hy + 40)], 4), fill=(214, 190, 130), outline=INK, w=5)
    pen.ellipse(hx, hy + 30, 150, 34, fill=(90, 70, 50), outline=INK, w=3)
    hands = [(300, 300), (1620, 300), (260, 700), (1660, 700), (960, 140)]
    n = 0
    for i, (sx, sy) in enumerate(hands):
        a0 = at + i * 0.45
        u = prog(t, a0, a0 + 0.6)
        if u <= 0: continue
        px, py = lerp(sx, hx + (i - 2) * 30, ease_out(min(1, u * 1.6))), lerp(sy, hy - 100, ease_out(min(1, u * 1.6)))
        sl = [(176, 110, 96), (96, 104, 92), (90, 120, 150), (120, 96, 70), (150, 70, 60)][i]
        pen.poly(limb_pts([(sx - (sx - hx) * 0.1, sy - 60), (px, py)], [42, 34]), fill=sl, outline=INK, w=4)
        pen.ellipse(px, py, 36, 32, fill=(196, 150, 110), outline=INK, w=4)
        if u > 0.6:
            cy = lerp(py, hy + 20, ease_in(prog(t, a0 + 0.35, a0 + 0.6))); pen.ellipse(hx + (i - 2) * 30, cy, 22, 22, fill=(200, 200, 196), outline=INK, w=3)
            n += 1
    if t < at:
        text_box(pen, (960, 980), "nadie tenía mucho dinero", 44, int(255 * prog(t, 0.2, 0.6)), "palab.ttf")
    else:
        text_box(pen, (960, 980), "entre todos se juntaba", 44, 255, "palab.ttf")
    return composite(img, pen.result())

@shot(L1(17))
def V09(t, D):  # children count the days
    img = plaster().copy(); pen = Pen()
    wall_calendar(pen, 760, 80, 12, 1955, 1.15)
    for d in range(1, 1 + int(clamp(t / (D * 0.9)) * 14)):
        idx = 3 + d - 1; r_, c_ = divmod(idx, 7)
        cx = 760 - 520 * 1.15 / 2 + 44 * 1.15 + (520 * 1.15 - 88 * 1.15) / 7 * (c_ + 0.5); cy = 80 + 10 * 1.15 + 392 * 1.15 + 44 * 1.15 + r_ * 44 * 1.15
        ink_cross(pen, cx, cy, 16, 1.0, ACCENT, 6)
    person(pen, "nino", idle(t, 0, armR=(150, -30, "fist"), gaze=(-1, -1), turn=-0.6, smile=0.6), 1360, 1040, 560)
    o = None
    return composite(img, pen.result())

@shot(wt(18, "comer"))
def V10(t, D):  # awake until late: kids at the window at night
    img = Image.new("RGB", (W, H)); pen = Pen()
    night_window(pen, t, shoe=False, letter=False)
    for who, x, ph in (("nino", 760, 0), ("nina", 1160, 1.3)):
        person(pen, who, idle(t, ph, eyes="open", gaze=(0, -1), smile=0.6, armL=(30, 80, "fist"), armR=(30, 80, "fist")), x, 1180, 640, light=((60, 70, 120), 0.3))
    clock(pen, 300, 300, 120, 23, 15 + t * 3)
    return composite(img, pen.result())

@shot(wt(18, "y jugar"))
def V11(t, D):  # sweets without scolding
    img = paper().copy(); pen = Pen()
    dish(pen, 960, 900, 2.2, "dulces")
    for who, x, ph in (("nino", 640, 0), ("nina", 1280, 1.4)):
        chew = "laugh" if int(t * 4 + ph) % 2 else "grin"
        person(pen, who, idle(t, ph, eyes="happy", mouth=chew, armR=(110, 40, "fist")), x, 1000, 600)
    for i in range(5):
        ph = (t * 0.7 + i / 5) % 1; pen.text((300 + i * 330, 260 - ph * 120), "♪", font("seguisym.ttf", 60), fill=PICADO[i] + (int(255 * math.sin(ph * math.pi)),))
    return composite(img, pen.result())

@shot(L1(18))
def V12(t, D):  # playing in the patio at night
    actors = [("nino", lerp(-2.0, 2.0, (t * 0.35) % 1), 4.2, 1.2, lambda t: run_pose(t, 10, 0)),
              ("nina", lerp(-2.4, 1.6, (t * 0.35 + 0.15) % 1), 3.6, 1.12, lambda t: run_pose(t, 10, 1.6))]
    return patio(t, "night", True, actors, None, (1.0, 1.04), (0.5, 0.5), 0.56, D, light=((60, 70, 120), 0.3))


# ================================================================ PART 3 — mañanas, calles, ausencias (19–27)
@shot(L1(19))
def M01(t, D):
    return patio(t, "dawn" if False else "day", False, [("mama", lerp(-1.2, 0.4, t / D), 3.4, 1.6, lambda t: walk_pose(t, 5, 0, cold=1, shoulders_up=1, mouth="brr", armL=(30, -110, "fist"), armR=(30, -110, "fist")))],
                 lambda pen, place, o: breath(pen, o["mama"]["mouth"][0] + 8, o["mama"]["mouth"][1], t, 1.4, 1, 1.6), (1.04, 1.08), (0.45, 0.5), 0.55, D, light=((150, 170, 220), 0.25))

@shot(wt(20, "así que"))
def M02(t, D):  # no heater
    img = Image.new("RGB", (W, H)); pen = Pen(); room(pen, t, "dawn", window=True, bed=True)
    pen.poly([(1000, 560), (1160, 560), (1160, 720), (1000, 720)], fill=(150, 150, 150), outline=INK, w=4)
    for i in range(5): pen.line([(1020 + i * 30, 580), (1020 + i * 30, 700)], (100, 100, 100), 6)
    ink_cross(pen, 1080, 640, 110, prog(t, 0.6, 1.0), ACCENT, 22)
    text_box(pen, (1080, 820), "sin calentador", 42, int(255 * prog(t, 0.6, 1.0)), "palab.ttf")
    person(pen, "nina", idle(t, 0, cold=1, mouth="brr", shoulders_up=1, armL=(28, -118, "fist"), armR=(28, -118, "fist")), 420, 900, 380, light=((150, 170, 220), 0.25))
    return composite(img, pen.result())

@shot(L1(20))
def M03(t, D):  # mamá fans the anafre, café de olla
    img = Image.new("RGB", (W, H)); pen = Pen(); room(pen, t, "dawn", window=True, bed=False)
    fan = 0.5 + 0.5 * math.sin(t * 9)
    anafre_small(pen, 1060, 1000, 1.25, t, "olla", fan)
    o = person(pen, "mama", idle(t, 0, lean=16, turn=0.6, armR={"target": (930, 860 + fan * 30), "hand": "fist"}, armL=(20, 30, "open")), 760, 1020, 640)
    hx, hy = o["handR"]
    pen.poly(smooth([(hx, hy), (hx + 40, hy - 60 - fan * 10), (hx + 100, hy - 40 - fan * 10), (hx + 70, hy + 10)], 3), fill=(200, 170, 100), outline=INK, w=3)
    text_box(pen, (1300, 160), "café de olla", 46, int(255 * prog(t, wt(20, "café") - _t0("M03"), wt(20, "café") - _t0("M03") + 0.4)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(21))
def M04(t, D):  # off to school
    actors = [("nino", lerp(-1.8, 1.2, t / D), 3.4, 1.2, lambda t: walk_pose(t, 6, 0, cold=1, armL=(14, 10, "fist"), armR=(14, 10, "fist"), shoulders_up=0.6)),
              ("nina", lerp(-2.4, 0.6, t / D), 3.9, 1.12, lambda t: walk_pose(t, 6, 1.2, cold=1, shoulders_up=0.6))]
    def ex(pen, place, o):
        for k_ in ("nino", "nina"): breath(pen, o[k_]["mouth"][0] + 8, o[k_]["mouth"][1], t + (k_ == "nina"), 1.5, 1, 1.1)
        T0 = _t0("M04")
        for i, (w_, x) in enumerate((("suéter", 380), ("bufanda", 960), ("orejas rojas", 1540))):
            u = prog(t, wt(21, w_.split()[0]) - T0, wt(21, w_.split()[0]) - T0 + 0.35)
            if u > 0: text_box(pen, (x, 110), w_, 42, int(255 * u), "palab.ttf")
    return patio(t, "day", True, actors, ex, (1.0, 1.0), (0.5, 0.5), 0.55, D, light=((150, 170, 220), 0.2))

@shot(L1(22))
def M05(t, D):  # street vendors shouting
    T0 = _t0("M05")
    img = Image.new("RGB", (W, H)); pen = Pen(); street(pen, t, "day", cars=False)
    vendor_cart(pen, 420, 930, 1.0, t, "tamales"); vendor_cart(pen, 1500, 930, 1.0, t, "camotes"); vendor_cart(pen, 960, 980, 0.9, t, "elotes")
    person(pen, "tamalero", talk(t, 0, turn=0.5, armR=(130, -40, "open")), 620, 1000, 520)
    for i, (w_, x, y) in enumerate((("¡Tamales!", 360, 260), ("¡Atole!", 760, 360), ("¡Camotes!", 1420, 260), ("¡Elotes!", 1080, 420))):
        shout(pen, x, y, w_, prog(t, wt(22, w_.strip("¡!").lower()) - T0, wt(22, w_.strip("¡!").lower()) - T0 + 0.3), 50)
    return composite(img, pen.result())

@shot(L1(23))
def M06(t, D):  # first decorations in the windows
    T0 = _t0("M06")
    img = Image.new("RGB", (W, H)); pen = Pen(); street(pen, t, "day", cars=False)
    a1, a2, a3 = (wt(23, w) - T0 for w in ("papel picado", "faroles", "estrella"))
    if t > a1: papel_picado(pen, (120, 300 - 80 * (1 - ease_out(prog(t, a1, a1 + 0.5)))), (900, 300), t, n=7, size=86, sag=30, seed=1)
    if t > a2: farol(pen, 1180, 260, 2.6 * ease_out(prog(t, a2, a2 + 0.5)) + 0.01, t, ROSA, False)
    if t > a3: star_7(pen, 1620, 420, 150 * back_out(prog(t, a3, a3 + 0.5)), rot_deg=math.sin(t) * 5, w=4, body=False)
    return cam(composite(img, pen.result()), 1.15, 0.5, 0.35)

@shot(L1(24))
def M07(t, D):  # someone missing at the table
    img = Image.new("RGB", (W, H)); pen = Pen(); room(pen, t, "night", window=True, bed=False, saint=True)
    for who, x, h, ph in (("abuela", 420, 520, 0), ("nina", 700, 420, 1), ("mama", 1500, 600, 2)):
        person(pen, who, idle(t, ph, mouth="sad", brow_shape="concerned", brows=0.5, turn=0.4 if x < 960 else -0.4), x, 1000, h, light=((70, 80, 130), 0.3))
    pen.poly([(980, 720), (1200, 720), (1200, 1000), (980, 1000)], fill=None, outline=None)
    pen.line([(1000, 600), (1000, 1000)], WOOD_D, 14); pen.line([(1180, 600), (1180, 1000)], WOOD_D, 14)  # empty chair back
    pen.poly([(990, 600), (1190, 600), (1190, 640), (990, 640)], fill=WOOD, outline=INK, w=3)
    table(pen, 300, 1660, 820, 200, WOOD, cloth=(214, 200, 170))
    glow(pen, 1090, 700, 170, int(50 * (0.6 + 0.4 * math.sin(t * 2))), (255, 220, 150))
    candle(pen, 960, 810, 1.4, t)
    return composite(img, pen.result())

@shot(wt(25, "a veces"))
def M08(t, D):  # papá works far away (map)
    img = cache("namap", na_map).copy(); pen = Pen(); map_overlay(pen, 1.0)
    a, b = MM(*CITY["CDMX"]), MM(*CITY["California"])
    map_pin(pen, *a, 1.0); label(pen, (a[0], a[1] + 40), "Ciudad de México", 34)
    route = smooth([a, (a[0] - 120, a[1] - 140), (b[0] + 160, b[1] + 160), b], 10)
    draw_route(pen, route, ease_io(prog(t, 0.6, D - 0.2)), ACCENT, 7, (18, 10), True)
    return composite(img, pen.result())

@shot(L1(25))
def M09(t, D):  # the fields of the United States
    img = Image.new("RGB", (W, H)); pen = Pen(); fields(pen, t)
    bend = 0.5 + 0.5 * math.sin(t * 1.6)
    person(pen, "papa", idle(t, 0, lean=18 + 14 * bend, turn=0.6, armR=(30 + 30 * bend, 30, "fist"), armL=(20 + 20 * bend, 20, "fist"), brow_shape="concerned", mouth="X", smile=0.0), 820, 1040, 620)
    text_box(pen, (960, 110), "los campos de Estados Unidos", 46, int(255 * prog(t, 0.3, 0.7)), "palab.ttf")
    return composite(img, pen.result())

@shot(wt(26, "o, con suerte"))
def M10(t, D):  # a letter and a money order
    img = Image.new("RGB", (W, H), (120, 84, 56)); pen = Pen()
    for i in range(9): pen.line([(0, i * 130), (W, i * 130 + 40)], (104, 70, 46), 3)
    T0 = _t0("M10")
    u = ease_out(prog(t, 0.2, 0.8))
    ex, ey = 760, 560 + 300 * (1 - u)
    pen.poly([(ex - 330, ey - 210), (ex + 330, ey - 210), (ex + 330, ey + 210), (ex - 330, ey + 210)], fill=(246, 242, 230), outline=INK, w=4)
    for i in range(22):
        c = (190, 50, 50) if i % 2 else (60, 90, 160)
        pen.poly([(ex - 330 + i * 30, ey - 210), (ex - 312 + i * 30, ey - 210), (ex - 330 + i * 30 + 6, ey - 196), (ex - 348 + i * 30 + 6, ey - 196)], fill=c, outline=None)
    for j in range(5): pen.line([(ex - 260, ey - 100 + j * 50), (ex + 160 - (j % 2) * 80, ey - 100 + j * 50)], (90, 90, 150), 4)
    pen.poly([(ex + 200, ey - 180), (ex + 300, ey - 180), (ex + 300, ey - 60), (ex + 200, ey - 60)], fill=(214, 190, 140), outline=INK, w=3)
    label(pen, (ex, ey - 250), "Correo Aéreo", 40, int(255 * u), "palai.ttf", INK, 3)
    ag = wt(26, "un giro") - T0
    ug = ease_out(prog(t, ag, ag + 0.5))
    if ug > 0:
        gx, gy = 1320, 640 + 400 * (1 - ug)
        pen.poly([(gx - 260, gy - 130), (gx + 260, gy - 130), (gx + 260, gy + 130), (gx - 260, gy + 130)], fill=(206, 226, 200), outline=INK, w=4)
        label(pen, (gx, gy - 60), "GIRO POSTAL", 46, 255, "georgiab.ttf", (40, 90, 60), 0)
        label(pen, (gx, gy + 30), "$ ____", 54, 255, "georgiab.ttf", (40, 90, 60), 0)
    if t > wt(26, "una carta") - T0: text_box(pen, (760, 980), "una carta", 42, 255, "palab.ttf")
    return composite(img, pen.result())

@shot(L1(26))
def M11(t, D):  # papá comes home for the holidays
    actors = [("papa", lerp(-2.2, -0.6, ease_out(prog(t, 0, 2.0))), 4.2, 1.7, lambda t: (walk_pose(t, 5, 0, armR=(14, 10, "fist")) if t < 2.0 else idle(t, 0, eyes="happy", mouth="laugh", armL=(80, 30, "open"), armR=(14, 10, "fist")))),
              ("nino", lerp(2.2, 0.0, ease_out(prog(t, 0.6, 2.2))), 3.6, 1.2, lambda t: (run_pose(t, 10, 0, turn=-0.6) if t < 2.2 else idle(t, 1, eyes="happy", mouth="laugh", turn=-0.6, armL=(150, -20, "open"), armR=(150, -20, "open")))),
              ("nina", lerp(2.6, 0.5, ease_out(prog(t, 0.9, 2.5))), 3.4, 1.12, lambda t: (run_pose(t, 10, 1, turn=-0.6) if t < 2.5 else idle(t, 2, eyes="happy", mouth="laugh", turn=-0.6, armL=(150, -20, "open"))))]
    def ex(pen, place, o):
        hx, hy = o["papa"]["handR"]
        pen.poly([(hx - 60, hy), (hx + 60, hy), (hx + 60, hy + 90), (hx - 60, hy + 90)], fill=(170, 130, 90), outline=INK, w=3)
        pen.line([(hx - 60, hy + 45), (hx + 60, hy + 45)], (90, 70, 50), 3)
    return patio(t, "dusk", True, actors, ex, (1.05, 1.05), (0.45, 0.45), 0.58, D)

@shot(wt(27, "crecieron"))
def M12(t, D):  # Los Ángeles, Chicago, Houston, San Antonio
    T0 = _t0("M12")
    img = cache("namap", na_map).copy(); pen = Pen(); map_overlay(pen, 1.0)
    for name, key, off in (("Los Ángeles", "LA", (0, 46)), ("Chicago", "Chicago", (0, 46)), ("Houston", "Houston", (70, 40)), ("San Antonio", "San Antonio", (-60, 44))):
        a = wt(27, name.split()[0] if name != "San Antonio" else "San Antonio") - T0
        u = back_out(prog(t, a, a + 0.35))
        if u <= 0: continue
        p = MM(*CITY[key]); map_pin(pen, *p, u, ACCENT); label(pen, (p[0] + off[0], p[1] + off[1]), name, 36, 255)
        pen.ellipse(p[0], p[1], 30 + 20 * ((t - a) % 1.2), 30 + 20 * ((t - a) % 1.2), fill=None, outline=ACCENT + (int(200 * (1 - ((t - a) % 1.2) / 1.2)),), w=3)
    return cam(composite(img, pen.result()), lerp(1.0, 1.06, t / D), 0.6, 0.45)

@shot(L1(27))
def M13(t, D):  # grew up exactly like this, before crossing north
    ph = family_photo().resize((1100, 620), Image.LANCZOS)
    img = plaster().copy(); pen = Pen(); photo_frame(pen, 960, 520, 1100, 620, (110, 74, 46)); img = composite(img, pen.result())
    img.paste(sepia(ph, 0.85), (960 - 550, 520 - 310))
    pen = Pen(); draw_route(pen, [(960, 900), (1500, 900)], ease_out(prog(t, 0.3, D - 0.2)), ACCENT, 10, None, True)
    label(pen, (1500, 960), "al norte", 40, int(255 * prog(t, 0.6, 1.0)), "palab.ttf", INK, 3)
    return cam(composite(img, pen.result()), lerp(1.0, 1.05, t / D))


# ================================================================ PART 4 — los mercados (28–38)
@shot(L1(28))
def K01(t, D):
    img = Image.new("RGB", (W, H)); pen = Pen(); market(pen, t)
    for i, (who, x0, x1, h, ph) in enumerate((("mama", -200, 1400, 600, 0), ("vecina", 2100, 400, 600, 1), ("nino", -400, 1100, 420, 2), ("abuela", 2300, 900, 540, 3))):
        x = lerp(x0, x1, t / D)
        person(pen, who, walk_pose(t, 5, ph, turn=0.5 if x1 > x0 else -0.5), x, 1040 + (i % 2) * 20, h)
    text_box(pen, (960, 110), "mediados de diciembre", 44, int(255 * prog(t, 0.2, 0.6)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(29))
def K02(t, D):  # heno + musgo
    T0 = _t0("K02")
    img = Image.new("RGB", (W, H)); pen = Pen(); market(pen, t)
    img = cam(composite(img, pen.result()), 2.4, 0.1, 0.42)
    pen = Pen()
    u1 = prog(t, wt(29, "heno") - T0, wt(29, "heno") - T0 + 0.4); u2 = prog(t, wt(29, "musgo verde") - T0, wt(29, "musgo verde") - T0 + 0.4)
    if u1 > 0: text_box(pen, (560, 140), "heno", 56, int(255 * u1), "palab.ttf")
    if u2 > 0: text_box(pen, (1260, 900), "musgo", 56, int(255 * u2), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(30))
def K03(t, D):  # with that, the nacimiento
    img = paper().copy(); pen = Pen()
    nacimiento(pen, t, 200, 1720, 900, stage=lerp(1.0, 2.2, ease_io(t / D)))
    text_box(pen, (960, 110), "el nacimiento", 50, int(255 * prog(t, 0.3, 0.7)), "palab.ttf")
    return composite(img, pen.result())

FIGS = [("la Virgen", "virgen"), ("San José", "jose"), ("los pastores", "pastor"), ("las ovejas", "oveja"), ("el burro", "burro"), ("el buey", "buey")]

@shot(wt(31, "y, por supuesto"))
def K04(t, D):  # clay figurines, named one by one
    T0 = _t0("K04")
    img = Image.new("RGB", (W, H), (150, 110, 80)); pen = Pen()
    pen.poly([(0, 640), (W, 640), (W, H), (0, H)], fill=(196, 176, 150), outline=INK, w=4)
    for i in range(12): pen.line([(i * 170, 640), (i * 170 - 60, H)], (176, 156, 130), 2)
    for i, (name, kind) in enumerate(FIGS):
        a = wt(31, name.split()[-1]) - T0
        u = back_out(prog(t, a, a + 0.35)); x = 230 + i * 290
        if u <= 0: continue
        clay_figure(pen, x, 860, 3.0 * u, kind, t, glow_u=1 - prog(t, a + 0.4, a + 1.4))
        label(pen, (x, 940), name, 42, 255, "palab.ttf", INK, 3)
    text_box(pen, (960, 110), "figuritas de barro", 46, int(255 * prog(t, 0.2, 0.6)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(31))
def K05(t, D):  # the Niño Dios, not in the manger until the 24th
    img = Image.new("RGB", (W, H), (150, 110, 80)); pen = Pen()
    pen.poly([(0, 640), (W, 640), (W, H), (0, H)], fill=(196, 176, 150), outline=INK, w=4)
    clay_figure(pen, 640, 860, 5.0, "nino", t, glow_u=0.8)
    clay_figure(pen, 1280, 880, 5.0, "pesebre", t)
    label(pen, (640, 940), "el Niño Dios", 44, 255, "palab.ttf", INK, 3)
    u = prog(t, 1.2, 1.6)
    if u > 0:
        text_box(pen, (1280, 600), "vacío hasta la noche del 24", 40, int(255 * u), "palab.ttf")
        draw_route(pen, [(1280, 650), (1280, 760)], u, ACCENT, 6, None, True)
    return composite(img, pen.result())

@shot(L1(32))
def K06(t, D):  # piñata stalls
    img = Image.new("RGB", (W, H)); pen = Pen(); market(pen, t)
    return cam(composite(img, pen.result()), lerp(2.0, 2.2, t / D), 0.6, 0.38)

@shot(L1(33))
def K07(t, D):  # how they were made: clay pot -> newspaper -> tissue paper
    T0 = _t0("K07")
    img = paper().copy(); pen = Pen()
    a1, a2, a3 = (wt(33, w) - T0 for w in ("olla", "periódico", "papel de china"))
    x, y = 960, 560
    if t > a1:
        s = back_out(prog(t, a1, a1 + 0.4))
        pen.poly(smooth([(x - 150 * s, y + 30), (x - 190 * s, y - 60), (x - 120 * s, y - 170 * s), (x + 120 * s, y - 170 * s), (x + 190 * s, y - 60), (x + 150 * s, y + 30)], 5), fill=CLAY, outline=INK, w=5)
        pen.ellipse(x, y - 172 * s, 120 * s, 26 * s, fill=CLAY_D, outline=INK, w=4)
        label(pen, (x, y + 120), "olla de barro", 44, 255, "palab.ttf", INK, 3) if t < a2 else None
    if t > a2:
        u = prog(t, a2, a2 + 0.8); rnd = random.Random(3)
        for i in range(int(14 * u)):
            px = x - 160 + rnd.random() * 320; py = y - 150 + rnd.random() * 160
            pen.poly([(px, py), (px + 70, py + 8), (px + 64, py + 50), (px - 4, py + 44)], fill=(226, 222, 210), outline=(120, 116, 110), w=1.5)
            for j in range(3): pen.line([(px + 8, py + 14 + j * 10), (px + 56, py + 18 + j * 10)], (150, 146, 140), 1.5)
        if t < a3: label(pen, (x, y + 120), "papel periódico", 44, 255, "palab.ttf", INK, 3)
    if t > a3:
        u = prog(t, a3, a3 + 1.0)
        star_7(pen, x, y - 70, 260 * ease_out(u), rot_deg=math.sin(t) * 4, w=4, body=False)
        pen.ellipse(x, y - 70, 120, 110, fill=CLAY, outline=INK, w=4)
        for j in range(3): pen.line([(x - 100, y - 100 + j * 30), (x + 100, y - 100 + j * 30)], PICADO[j], 6)
        label(pen, (x, y + 260), "papel de china", 44, 255, "palab.ttf", INK, 3)
    return composite(img, pen.result())

@shot(L1(34))
def K08(t, D):  # the 7-point star
    img = paper().copy(); pen = Pen()
    star_7(pen, 960, 520, 330, rot_deg=t * 8, w=5)
    for i in range(7):
        a = math.radians(t * 8 + i * 360 / 7 - 90); u = prog(t, 0.8 + i * 0.22, 1.0 + i * 0.22)
        if u > 0: label(pen, (960 + math.cos(a) * 400, 520 + math.sin(a) * 400), str(i + 1), int(54 * back_out(u)), 255, "palab.ttf", ACCENT, 4)
    text_box(pen, (960, 980), "la estrella de siete picos", 46, int(255 * prog(t, 0.2, 0.6)), "palab.ttf")
    return composite(img, pen.result())

FRUITS = [("tejocotes", "tejocote"), ("cañas", "cana"), ("guayabas", "guayaba"), ("mandarinas", "mandarina"), ("cacahuates", "cacahuate"), ("jícamas", "jicama")]

@shot(L1(35))
def K09(t, D):
    T0 = _t0("K09")
    img = paper().copy(); pen = Pen()
    for i, (name, kind) in enumerate(FRUITS):
        a = wt(35, name) - T0; u = back_out(prog(t, a, a + 0.35)); x = 230 + i * 292
        if u <= 0: continue
        basket(pen, x, 660, 1.3 * u, [kind], t)
        label(pen, (x, 830), name, 42, 255, "palab.ttf", INK, 3)
    text_box(pen, (960, 120), "frutas de temporada", 46, int(255 * prog(t, 0.2, 0.6)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(36))
def K10(t, D):  # into the piñata and into the ponche
    img = paper().copy(); pen = Pen()
    star_7(pen, 560, 480, 240, rot_deg=math.sin(t * 2) * 6, w=4)
    anafre_ponche(pen, 1380, 1000, t, 0.75)
    rnd = random.Random(5)
    for i in range(14):
        ph = ((t * 0.9) + i / 14) % 1.0; tgt = (560, 480) if i % 2 else (1380, 560)
        sx, sy = 960 + rnd.uniform(-80, 80), 1100
        x = lerp(sx, tgt[0], ph); y = lerp(sy, tgt[1], ph) - math.sin(ph * math.pi) * 360
        if ph < 0.92: fruit(pen, x, y, 1.3, FRUITS[i % 6][1], ph * 360)
    label(pen, (560, 820), "la piñata", 42, 255, "palab.ttf", INK, 3); label(pen, (1380, 1040), "el ponche", 42, 255, "palab.ttf", INK, 3)
    return composite(img, pen.result())

@shot(L1(37))
def K11(t, D):  # mamás come home with full bags
    def mp(t):
        p = walk_pose(t, 3.5, 0, lean=8, brow_shape="concerned", brows=0.4, mouth="X", smile=0, armL=(8, 4, "fist"), armR=(8, 4, "fist")); return p
    actors = [("mama", lerp(-1.4, 0.6, t / D), 3.0, 1.6, mp), ("vecina", lerp(-2.2, -0.2, t / D), 3.8, 1.6, lambda t: walk_pose(t, 3.5, 1, lean=6, armL=(8, 4, "fist"), armR=(8, 4, "fist")))]
    def ex(pen, place, o):
        for k_ in ("mama", "vecina"):
            for hk in ("handL", "handR"):
                hx, hy = o[k_][hk]
                pen.poly(smooth([(hx - 40, hy), (hx + 40, hy), (hx + 50, hy + 110), (hx - 50, hy + 110)], 3), fill=(200, 170, 110), outline=INK, w=3)
                for j in range(3): fruit(pen, hx - 24 + j * 24, hy - 4, 1.0, ["tejocote", "guayaba", "mandarina"][j])
                pen.poly([(hx - 6, hy - 80), (hx + 6, hy - 80), (hx + 3, hy), (hx - 3, hy)], fill=(80, 130, 70), outline=INK, w=1.5) if hk == "handR" else None
    return patio(t, "day", True, actors, ex, (1.0, 1.0), (0.5, 0.5), 0.55, D)

@shot(L1(38))
def K12(t, D):  # the smell already announced Christmas
    def ex(pen, place, o):
        for i in range(4):
            ph = (t * 0.4 + i * 0.25) % 1; x0 = 700 + i * 60
            pts = [(x0 + math.sin(ph * 6 + j * 0.8) * 30 + j * 40, 900 - ph * 300 - j * 40) for j in range(8)]
            pen.line(pts, (200, 140, 80, int(220 * math.sin(ph * math.pi))), 6)
    actors = [("mama", -0.6, 3.6, 1.6, lambda t: idle(t, 0, eyes="happy", smile=0.6, armL=(8, 4, "fist"), armR=(8, 4, "fist"))),
              ("nina", 0.7, 3.2, 1.12, lambda t: idle(t, 1, eyes="closed", mouth="O", tilt=6, gaze=(0, -1))),
              ("nino", 1.4, 3.5, 1.2, lambda t: idle(t, 2, eyes="happy", mouth="laugh"))]
    return patio(t, "dusk", True, actors, ex, (1.05, 1.1), (0.5, 0.5), 0.6, D)


# ================================================================ PART 5 — el nacimiento (39–50)
@shot(L1(39))
def N01(t, D):  # not the tree, the nacimiento
    img = paper().copy(); pen = Pen()
    a = wt(39, "era el nacimiento") - _t0("N01")
    u = ease_io(prog(t, a - 0.6, a + 0.4))
    xmas_tree(pen, lerp(560, 300, u), 960, lerp(0.7, 0.45, u), t)
    if u > 0:
        pen2 = Pen((W, H)); nacimiento(pen2, t, 760, 1760, 900, stage=5.0)
        lay = pen2.result(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * u)))
        pen.img.alpha_composite(lay.resize((W * SS, H * SS)))
    return composite(img, pen.result())

@shot(L1(40))
def N02(t, D):  # on a table in the corner of the room
    img = Image.new("RGB", (W, H)); pen = Pen(); room(pen, t, "day", window=True, bed=True, saint=False)
    nacimiento(pen, t, 760, 1300, 820, stage=5.0)
    return cam(composite(img, pen.result()), lerp(1.0, 1.12, ease_io(t / D)), 0.55, 0.55)

@shot(L1(41))
def N03(t, D):
    img = paper().copy(); pen = Pen(); nacimiento(pen, t, 200, 1720, 940, stage=lerp(0.0, 1.0, ease_out(prog(t, 0.3, D - 0.3))))
    text_box(pen, (960, 110), "papel de estraza = montañas", 44, int(255 * prog(t, 0.3, 0.7)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(42))
def N04(t, D):
    img = paper().copy(); pen = Pen(); nacimiento(pen, t, 200, 1720, 940, stage=lerp(1.0, 2.0, ease_out(prog(t, 0.2, D - 0.2))))
    text_box(pen, (960, 110), "musgo = pasto", 44, int(255 * prog(t, 0.2, 0.6)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(43))
def N05(t, D):
    T0 = _t0("N05"); a = wt(43, "aluminio") - T0
    img = paper().copy(); pen = Pen(); nacimiento(pen, t, 200, 1720, 940, stage=2.0 + ease_out(prog(t, 0.3, a)) + ease_out(prog(t, a, D - 0.1)))
    text_box(pen, (960, 110), "espejo = lago" if t < a else "papel aluminio = río", 44, 255, "palab.ttf")
    return composite(img, pen.result())

@shot(L1(44))
def N06(t, D):  # every figure had its story
    img = paper().copy(); pen = Pen()
    glow(pen, 960, 640, 380, 60, (255, 220, 150))
    clay_figure(pen, 960, 820, 4.0, "oveja", t)
    text_box(pen, (960, 120), "cada figura tenía su historia", 44, int(255 * prog(t, 0.2, 0.6)), "palab.ttf")
    return cam(composite(img, pen.result()), lerp(1.0, 1.08, t / D))

@shot(L1(45))
def N07(t, D):  # passed from grandma to mamá to the children
    T0 = _t0("N07"); a1, a2 = wt(45, "a la mamá") - T0, wt(45, "a los hijos") - T0
    img = paper().copy(); pen = Pen()
    xs = [460, 960, 1440]
    u1 = ease_io(prog(t, a1 - 0.5, a1 + 0.3)); u2 = ease_io(prog(t, a2 - 0.5, a2 + 0.3))
    fx = lerp(lerp(xs[0] + 110, xs[1] - 110, u1), xs[2] - 110, u2); fy = 640 - 40 * math.sin(math.pi * (u1 if u2 == 0 else u2))
    for i, (who, h) in enumerate((("abuela", 560), ("mama", 620), ("nina", 440))):
        holding = (i == 0 and u1 < 0.5) or (i == 1 and u1 >= 0.5 and u2 < 0.5) or (i == 2 and u2 >= 0.5)
        tgt = (fx - 10, fy + 30)
        arm = {"target": tgt, "hand": "open"} if holding else (12, 8, "open")
        person(pen, who, idle(t, i, turn=0.5, armR=arm, eyes="happy" if holding else "open", smile=0.6), xs[i], 1000, h)
    clay_figure(pen, fx, fy + 30, 1.4, "oveja", t)
    for i, lab in enumerate(("la abuela", "la mamá", "los hijos")): label(pen, (xs[i], 1050), lab, 36, 255, "palab.ttf", INK, 3)
    return composite(img, pen.result())

@shot(L1(46))
def N08(t, D):  # the sheep with a broken leg, glued back
    img = paper().copy(); pen = Pen()
    T0 = _t0("N08"); a = wt(46, "se pegaba") - T0
    clay_figure(pen, 960, 760, 5.0, "oveja", t)
    lx, ly = 960 + 22 * 5, 760 - 8 * 5
    if t < a + 0.6:
        off = 60 * (1 - ease_io(prog(t, a, a + 0.6)))
        pen.poly([(lx - 6, ly), (lx + 10, ly), (lx + 10 + off, ly + 40 + off), (lx - 6 + off, ly + 40 + off)], fill=(246, 244, 236), outline=INK, w=3)
        pen.line([(lx - 30, ly + 4), (lx + 30, ly - 4)], ACCENT, 4) if t < a else None
    if a < t < a + 1.2:
        pen.ellipse(lx + 2, ly + 2, 18, 12, fill=(250, 250, 240), outline=INK, w=2)
    text_box(pen, (960, 130), "la pata rota" if t < a else "se pegaba con cuidado", 46, 255, "palab.ttf")
    return composite(img, pen.result())

@shot(L1(47))
def N09(t, D):  # kids compete to place the figures
    img = Image.new("RGB", (W, H)); pen = Pen(); room(pen, t, "day", window=True, bed=False, saint=False)
    nacimiento(pen, t, 560, 1360, 880, stage=4.5)
    for who, x, ph, sign in (("nino", 420, 0, 1), ("nina", 1500, 1.3, -1)):
        reach = 0.5 + 0.5 * math.sin(t * 3 + ph)
        person(pen, who, idle(t, ph, turn=0.6 * sign, lean=10 * sign * reach, armR={"target": (960 + sign * -80 + sign * 0, 800 - reach * 30), "hand": "fist"} if sign > 0 else (12, 8, "open"),
                             armL={"target": (980, 790 - reach * 30), "hand": "fist"} if sign < 0 else (12, 8, "open"), mouth="grin", brows=0.6, brow_shape="angry"), x, 1040, 480)
    clay_figure(pen, 960 + math.sin(t * 3) * 40, 760, 1.2, "pastor", t)
    return composite(img, pen.result())

@shot(wt(48, "aunque"))
def N10(t, D):  # the kid who wants the kings in front from day one
    img = paper().copy(); pen = Pen()
    nacimiento(pen, t, 200, 1720, 900, stage=5.0, kings=ease_io(prog(t, 0.8, 2.2)))
    person(pen, "nino", idle(t, 0, turn=-0.4, mouth="grin", eyes="happy"), 1780, 1060, 420)
    return composite(img, pen.result())

@shot(L1(48))
def N11(t, D):  # tradition: the kings advance little by little until 6 January
    img = paper().copy(); pen = Pen()
    days = ["24 dic", "28 dic", "1 ene", "3 ene", "6 ene"]
    u = clamp(t / (D * 0.9))
    nacimiento(pen, t, 200, 1720, 900, stage=5.0, kings=u, baby=True)
    k = min(4, int(u * 5))
    text_box(pen, (960, 110), days[k], 50, 255, "palab.ttf")
    return composite(img, pen.result())

@shot(L1(49))
def N12(t, D):  # the tree in middle-class homes
    img = Image.new("RGB", (W, H)); pen = Pen(); room(pen, t, "night", window=True, bed=False, saint=False)
    xmas_tree(pen, 760, 1000, 1.15, t)
    for i in range(3): gift_box(pen, 520 + i * 260, 1000, 0.6, PICADO[i])
    text_box(pen, (1400, 110), "foquitos y esferas", 44, int(255 * prog(t, 0.6, 1.0)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(50))
def N13(t, D):  # for most working families, the heart was the nacimiento
    img = Image.new("RGB", (W, H)); pen = Pen(); room(pen, t, "night", window=True, bed=True, saint=True)
    glow(pen, 1100, 700, 420, 70)
    nacimiento(pen, t, 760, 1460, 860, stage=5.0)
    for who, x, h, ph in (("abuela", 420, 520, 0), ("nina", 600, 400, 1), ("mama", 1640, 600, 2)):
        person(pen, who, idle(t, ph, eyes="happy", smile=0.6, turn=0.4 if x < 960 else -0.4), x, 1060, h, light=((90, 80, 120), 0.25))
    return cam(composite(img, pen.result()), lerp(1.0, 1.07, t / D), 0.6, 0.6)


# ================================================================ PART 6 — las posadas (51–76)
@shot(L1(51))
def P01(t, D):  # 16 to 24 December: nine candles
    img = paper().copy(); pen = Pen()
    for i in range(9):
        x = 260 + i * 175; u = prog(t, 0.6 + i * 0.32, 0.9 + i * 0.32)
        label(pen, (x, 820), str(16 + i), 52, 255, "palab.ttf", INK, 3)
        candle(pen, x, 760, 2.4, t, i, lit=u > 0.5)
    text_box(pen, (960, 180), "del 16 al 24 de diciembre", 50, int(255 * prog(t, 0.2, 0.6)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(52))
def P02(t, D):  # at dusk the neighbours gather
    actors = [(w, lerp(x0, x1, ease_out(prog(t, d, d + 2.4))), z, h, (lambda ph, x0, x1: (lambda t: walk_pose(t, 5, ph, turn=0.5 if x1 > x0 else -0.5)))(ph, x0, x1))
              for (w, x0, x1, z, h, d, ph) in (("vecino", -3.4, -1.6, 4.6, 1.7, 0, 0), ("mama", 3.4, 1.4, 4.4, 1.6, 0.3, 1), ("abuela", -3.6, -0.6, 5.4, 1.45, 0.6, 2), ("nina", 3.6, 0.4, 3.8, 1.12, 0.5, 3))]
    return patio(t, "night", True, actors, None, (1.0, 1.04), (0.5, 0.5), 0.58, D, light=((70, 80, 130), 0.3))

@shot(L1(53))
def P03(t, D):  # candles and sparklers
    def ex(pen, place, o):
        for k_ in ("nino", "nina"):
            hx, hy = o[k_]["handR"]
            pen.line([(hx, hy), (hx + 10, hy - 90)], (90, 90, 90), 4)
            rnd = random.Random(int(t * 24) + (k_ == "nina"))
            for i in range(26):
                a = rnd.random() * 6.28; r = rnd.random() * 70
                pen.line([(hx + 10, hy - 90), (hx + 10 + math.cos(a) * r, hy - 90 + math.sin(a) * r)], (255, 230, 150, 220), 2)
    wave = lambda t, ph: (150, -40 + math.sin(t * 8 + ph) * 40, "fist")
    actors = [("nino", -0.7, 2.6, 1.2, lambda t: idle(t, 0, eyes="happy", mouth="laugh", armR=wave(t, 0))), ("nina", 0.7, 2.5, 1.12, lambda t: idle(t, 1, eyes="happy", mouth="laugh", armR=wave(t, 2)))]
    return patio(t, "night", True, actors, ex, (1.0, 1.0), (0.5, 0.5), 0.6, D, light=((70, 80, 130), 0.3))

def peregrinos(pen, x, y, s, t):
    pen.poly([(x - 120 * s, y), (x + 120 * s, y), (x + 120 * s, y + 24 * s), (x - 120 * s, y + 24 * s)], fill=WOOD, outline=INK, w=3)
    clay_figure(pen, x - 40 * s, y, 1.1 * s, "burro", t); clay_figure(pen, x - 30 * s, y - 50 * s, 0.7 * s, "virgen", t); clay_figure(pen, x + 70 * s, y, 1.0 * s, "jose", t)

@shot(L1(54))
def P04(t, D):  # two kids carry Mary and Joseph
    def ex(pen, place, o):
        a = o["nino"]["handR"]; b = o["nina"]["handL"]
        peregrinos(pen, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 4, 1.5, t)
        text_box(pen, (960, 120), "los peregrinos", 46, int(255 * prog(t, 0.8, 1.2)), "palab.ttf")
    x = lerp(-0.8, 0.4, t / D)
    actors = [("nino", x - 0.45, 3.0, 1.2, lambda t: walk_pose(t, 4, 0, turn=0.5, armR={"target": (930 + (x) * 200, 700), "hand": "fist"})),
              ("nina", x + 0.45, 3.0, 1.12, lambda t: walk_pose(t, 4, 1.5, turn=0.5, armL={"target": (990 + (x) * 200, 700), "hand": "fist"}))]
    return patio(t, "night", True, actors, ex, (1.0, 1.0), (0.5, 0.5), 0.6, D, light=((70, 80, 130), 0.3))

def singers(t, praying=False, sing=False, offset=0.0):
    out = []
    for i, (who, X, z) in enumerate(OP.SINGERS):
        def pf(t, i=i):
            m = ("sing" if int(t * 3.2 + i) % 2 else "sing2") if sing else "X"
            return idle(t, i, eyes="closed" if praying or (sing and i % 2 == 0) else "open", mouth=m, tilt=(8 if praying else 0) + math.sin(t + i), armR={"target": None}, smile=0.3)
        out.append((who, X + offset, z, 1.62 if who not in ("nina", "abuela") else (1.2 if who == "nina" else 1.5), pf, f"s{i}"))
    return out

def with_candles(t):
    def ex(pen, place, o):
        for k_, v in o.items():
            if k_.startswith("s"):
                hx, hy = v["handR"]; candle(pen, hx, hy + 6, 1.25, t, int(k_[1]))
    return ex

def _candle_actors(t, praying=False, sing=False):
    acts = []
    for (who, X, z, h, pf, key) in singers(t, praying, sing):
        def pf2(t, pf=pf, X=X, z=z, h=h):
            p = pf(t); gx, gy, hh = P3(X, 0, z)[0], P3(X, 0, z)[1], h * FOC / z
            p["armR"] = {"target": (gx + hh * 0.07, gy - hh * 0.40), "hand": "fist"}; return p
        acts.append((who, X, z, h, pf2, key))
    return acts

@shot(L1(55))
def P05(t, D):  # the litany
    def ex(pen, place, o):
        with_candles(t)(pen, place, o)
        text_box(pen, (960, 120), "la letanía", 46, int(255 * prog(t, 0.3, 0.7)), "palai.ttf", (250, 236, 200), (30, 26, 40))
    return patio(t, "night", True, _candle_actors(t, praying=True), ex, (1.05, 1.08), (0.5, 0.5), 0.62, D, light=((70, 80, 130), 0.3))

def door_groups(pen, t, open_u, out_mode="X", in_mode="X", out_talk=False, in_talk=False, walk_in=0.0):
    # outside group (left), inside group (right, partly hidden by the door frame)
    for i, (who, x, h) in enumerate((("vecino", 200, 560), ("abuela", 380, 500), ("nino", 540, 420), ("nina", 680, 400), ("mama", 820, 560))):
        xx = x + walk_in * (700 + i * 40)
        if walk_in > 0 and xx > 900: continue
        m = (("sing" if int(t * 3 + i) % 2 else "sing2") if out_talk else out_mode)
        o = person(pen, who, idle(t, i, turn=0.6, mouth=m, eyes="happy" if walk_in > 0 else "open", armR={"target": (xx + h * 0.14, 1000 - h * 0.42), "hand": "fist"}), xx, 1000, h, light=((60, 70, 120), 0.35))
        candle(pen, o["handR"][0], o["handR"][1] + 6, 1.4, t, i)
    if open_u > 0.3:
        for i, (who, x, h) in enumerate((("vecina", 1060, 540), ("abuelo", 1180, 560))):
            m = (("sing" if int(t * 3 + i) % 2 else "sing2") if in_talk else in_mode)
            person(pen, who, idle(t, i + 5, turn=-0.6, mouth=m, eyes="happy" if walk_in > 0 else "open"), x, 980, h * 0.9, light=((255, 200, 120), 0.2))

@shot(L1(56))
def P06(t, D):  # the procession splits: pilgrims outside, innkeepers inside
    img = Image.new("RGB", (W, H)); pen = Pen(); door_scene(pen, t, 0.0)
    door_groups(pen, t, 0.0)
    T0 = _t0("P06"); a1, a2 = wt(56, "peregrinos") - T0, wt(56, "posaderos") - T0
    if t > a1: text_box(pen, (500, 200), "afuera: peregrinos", 42, int(255 * prog(t, a1, a1 + 0.3)), "palab.ttf")
    if t > a2: text_box(pen, (1500, 300), "adentro: posaderos", 42, int(255 * prog(t, a2, a2 + 0.3)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(57))
def P07(t, D):  # the song begins
    img = Image.new("RGB", (W, H)); pen = Pen(); door_scene(pen, t, 0.0)
    door_groups(pen, t, 0.0, out_talk=True)
    notes(pen, 500, 560, t, 6, 600, (250, 236, 200)); notes(pen, 1400, 500, t + 0.5, 4, 300, (250, 236, 200), 2)
    return composite(img, pen.result())

@shot(L1(58))
def P08(t, D):  # outside they ask for a place
    img = Image.new("RGB", (W, H)); pen = Pen(); door_scene(pen, t, 0.0)
    door_groups(pen, t, 0.0, out_talk=True)
    shout(pen, 520, 260, "¿Posada?", prog(t, 0.4, 0.7), 50)
    return composite(img, pen.result())

@shot(L1(59))
def P09(t, D):  # inside they answer no
    img = Image.new("RGB", (W, H)); pen = Pen(); door_scene(pen, t, 0.25)
    door_groups(pen, t, 0.25)
    for i, (who, x) in enumerate((("vecina", 1350), ("abuelo", 1560))):
        sh = math.sin(t * 9) * 0.4
        person(pen, who, idle(t, i, turn=-0.6 + sh, mouth="talk", brows=0.4, brow_shape="angry"), x, 1000, 560, light=((255, 200, 120), 0.15))
    shout(pen, 1450, 300, "¡No!", prog(t, 0.3, 0.6), 60, tail=(1, 1))
    return composite(img, pen.result())

@shot(wt(60, "y abrían"))
def P10(t, D):  # verse after verse, back and forth
    img = Image.new("RGB", (W, H)); pen = Pen(); door_scene(pen, t, 0.0)
    door_groups(pen, t, 0.0, out_talk=True)
    k = int(t / 0.9)
    if k % 2 == 0: shout(pen, 520, 260, "¡Posada!", 1.0, 46)
    else: shout(pen, 1450, 300, "¡No hay!", 1.0, 46, tail=(1, 1))
    return composite(img, pen.result())

@shot(L1(60))
def P11(t, D):  # ...and they opened the door
    img = Image.new("RGB", (W, H)); pen = Pen(); u = ease_io(prog(t, 0.1, 1.2)); door_scene(pen, t, u)
    door_groups(pen, t, u, out_mode="O", in_mode="laugh")
    return composite(img, pen.result())

@shot(L1(61))
def P12(t, D):  # «Entren, santos peregrinos…» — everyone goes in laughing
    img = Image.new("RGB", (W, H)); pen = Pen(); door_scene(pen, t, 1.0)
    door_groups(pen, t, 1.0, in_talk=True, walk_in=ease_in(prog(t, 1.0, D - 0.3)) * 0.9)
    text_box(pen, (960, 110), "«Entren, santos peregrinos…»", 50, int(255 * prog(t, 0.2, 0.6)), "palai.ttf", (250, 236, 200), (30, 26, 40))
    return composite(img, pen.result())

@shot(L1(62))
def P13(t, D):  # then the party began
    def ex(pen, place, o):
        rnd = random.Random(int(t * 12))
        for i in range(40):
            ph = ((t * 0.5) + i / 40) % 1
            x = (i * 97) % W; y = -20 + ph * 1100
            pen.poly([(x, y), (x + 14, y + 4), (x + 10, y + 16), (x - 4, y + 12)], fill=PICADO[i % 6], outline=None)
    actors = [(w, X, z, h, (lambda ph: (lambda t: idle(t, ph, eyes="happy", mouth="laugh", bob=abs(math.sin(t * 5 + ph)) * 10, armL=(150, -20, "open"), armR=(150, -20, "open"))))(i))
              for i, (w, X, z, h) in enumerate((("vecino", -1.6, 4.4, 1.7), ("mama", -0.4, 4.0, 1.6), ("nino", 0.7, 3.4, 1.2), ("nina", 1.5, 3.6, 1.12), ("abuela", 2.0, 5.2, 1.45)))]
    return patio(t, "night", True, actors, ex, (1.0, 1.04), (0.5, 0.5), 0.6, D, light=((70, 80, 130), 0.25))

def pinata_scene(pen, place, t, y_off=0.0, swing=0.0, broken=0.0, blind=None, hit=False):
    a, b = place(-3.1, 3.0, 1.0)[:2], place(3.1, 3.0, 1.0)[:2]
    a = (a[0], 120); b = (b[0], 120)
    mid = ((a[0] + b[0]) / 2 + swing, 190 + y_off)
    pen.line([a, mid, b], (150, 120, 80), 6); pen.line([a, mid, b], INK, 1.5)
    if broken <= 0:
        pen.line([mid, (mid[0], mid[1] + 40)], INK, 3)
        star_7(pen, mid[0], mid[1] + 150, 150, rot_deg=swing * 0.3, w=4)
    return mid

@shot(L1(63))
def P14(t, D):  # piñata hung on a rope across the patio
    def ex(pen, place, o): pinata_scene(pen, place, t, 0, math.sin(t * 1.6) * 40)
    actors = [("vecino", 2.6, 3.4, 1.7, lambda t: idle(t, 0, turn=-0.6, armL={"target": (1640, 380), "hand": "fist"}, armR={"target": (1600, 430), "hand": "fist"}))]
    return patio(t, "night", True, actors, ex, (1.0, 1.0), (0.5, 0.5), 0.55, D, light=((70, 80, 130), 0.25))

@shot(L1(64))
def P15(t, D):  # a man raises and lowers it
    yy = math.sin(t * 2.2) * 120
    def ex(pen, place, o): pinata_scene(pen, place, t, yy, math.sin(t * 1.6) * 30)
    actors = [("vecino", 2.6, 3.4, 1.7, lambda t: idle(t, 0, turn=-0.6, mouth="grin", lean=-4, armL={"target": (1640, 380 - yy * 0.4), "hand": "fist"}, armR={"target": (1600, 440 - yy * 0.4), "hand": "fist"}))]
    return patio(t, "night", True, actors, ex, (1.0, 1.0), (0.5, 0.5), 0.55, D, light=((70, 80, 130), 0.25))

def stick(pen, hand, d, length=220):
    tip = (hand[0] + d[0] * length, hand[1] + d[1] * length)
    pen.line([(hand[0] - d[0] * 30, hand[1] - d[1] * 30), tip], (150, 110, 70), 16); pen.line([(hand[0] - d[0] * 30, hand[1] - d[1] * 30), tip], INK, 2)

@shot(L1(65))
def P16(t, D):  # blindfold, stick, spin
    T0 = _t0("P16"); a = wt(65, "vueltas") - T0
    spin = t > a
    def nino(t):
        tn = math.sin((t - a) * 9) if spin else 0.3
        return idle(t, 0, blindfold=t > wt(65, "vendaban") - T0, mouth="grin", turn=tn, armR=(150, -20, "fist"), tilt=math.sin(t * 9) * 6 if spin else 0)
    def ex(pen, place, o):
        if t > wt(65, "palo") - T0: stick(pen, o["nino"]["handR"], (0.2, -1.0))
        if spin: motion_lines(pen, o["nino"]["head"][0], o["nino"]["head"][1] + 60, 0, 4, 120, 160)
    actors = [("nino", 0, 2.6, 1.2, nino), ("mama", 0.9, 3.1, 1.6, lambda t: idle(t, 1, turn=-0.6, armL={"target": (1010, 640), "hand": "open"}, mouth="laugh"))]
    return patio(t, "night", True, actors, ex, (1.0, 1.0), (0.5, 0.5), 0.6, D, light=((70, 80, 130), 0.25))

@shot(L1(66))
def P17(t, D):  # «¡Más arriba! ¡Más abajo! ¡A la derecha!»
    T0 = _t0("P17")
    sw = math.sin(t * 3.4)
    def ex(pen, place, o):
        pinata_scene(pen, place, t, math.sin(t * 2) * 90, math.sin(t * 1.4) * 60)
        stick(pen, o["nino"]["handR"], (0.6 * sw, -0.8), 240)
        for i, (txt, x, y) in enumerate((("¡Más arriba!", 360, 260), ("¡Más abajo!", 1540, 300), ("¡A la derecha!", 520, 520))):
            a = wt(66, txt.strip("¡!").split()[-1]) - T0
            shout(pen, x, y, txt, prog(t, a, a + 0.3), 44)
    actors = [("nino", 0, 2.7, 1.2, lambda t: idle(t, 0, blindfold=True, mouth="grin", armR=(150 + 30 * sw, -30, "fist"), lean=6 * sw)),
              ("vecina", -2.2, 3.6, 1.6, lambda t: idle(t, 1, turn=0.6, mouth="talk")), ("abuela", 2.3, 3.8, 1.45, lambda t: idle(t, 2, turn=-0.6, mouth="talk"))]
    return patio(t, "night", True, actors, ex, (1.0, 1.0), (0.5, 0.5), 0.6, D, light=((70, 80, 130), 0.25))

@shot(L1(67))
def P18(t, D):  # it breaks, everything falls, the kids dive
    T0 = _t0("P18"); hit = 0.4
    br = t > hit
    def ex(pen, place, o):
        mid = pinata_scene(pen, place, t, 0, 0, 1.0 if br else 0.0)
        if br:
            u = t - hit; rnd = random.Random(11)
            for i in range(40):
                vx = rnd.uniform(-420, 420); vy = rnd.uniform(-500, -100); g = 1400
                x = mid[0] + vx * u; y = mid[1] + 150 + vy * u + 0.5 * g * u * u
                y = min(y, 900 + rnd.uniform(0, 80))
                kind = ["tejocote", "cana", "cacahuate", "dulce", "mandarina"][i % 5]
                fruit(pen, x, y, 1.3, kind, i * 30)
            for i in range(7):  # clay shards + paper cones
                a_ = i / 7 * 6.28; d_ = 300 * min(1, u * 2)
                pen.poly([(mid[0] + math.cos(a_) * d_, mid[1] + 150 + math.sin(a_) * d_ + 400 * u * u), (mid[0] + math.cos(a_) * d_ + 40, mid[1] + 160 + math.sin(a_) * d_ + 400 * u * u),
                          (mid[0] + math.cos(a_) * d_ + 20, mid[1] + 190 + math.sin(a_) * d_ + 400 * u * u)], fill=CLAY if i % 2 else PICADO[i % 6], outline=INK, w=2)
            if u < 0.3: shout(pen, mid[0], mid[1] + 60, "¡CRAC!", 1.0, 70)
    dive = ease_in(prog(t, wt(67, "lanzaban") - T0, wt(67, "lanzaban") - T0 + 0.6))
    acts = []
    for i, (w, X, z, h) in enumerate((("nino", -0.6, 2.8, 1.2), ("nina", 0.6, 2.9, 1.12), ("pastora", -1.6, 3.4, 1.12), ("diablo", 1.6, 3.5, 1.2))):
        acts.append((w, X, z, h, (lambda i: (lambda t: idle(t, i, eyes="happy", mouth="laugh", lean=(-1) ** i * 30 * dive, squash=dive * 2, bob=-80 * dive, armL=(150 - 100 * dive, -20, "open"), armR=(150 - 100 * dive, -20, "open"))))(i)))
    return patio(t, "night", True, acts, ex, (1.0, 1.0), (0.5, 0.5), 0.6, D, light=((70, 80, 130), 0.25))

@shot(L1(68))
def P19(t, D):  # a bump on the head
    img = paper().copy(); pen = Pen()
    o = person(pen, "nino", idle(t, 0, eyes="closed", mouth="sad", brow_shape="concerned", brows=0.8, armR={"target": (1010, 230), "hand": "open"}, turn=0.2), 960, 1060, 900)
    hx, hy = o["top"]
    pen.ellipse(hx + 40, hy + 40, 40 * ease_out(prog(t, 0.3, 1.0)), 30 * ease_out(prog(t, 0.3, 1.0)), fill=(220, 120, 110), outline=INK, w=3)
    for i in range(4):
        a = t * 4 + i * 1.57; star_7(pen, hx + math.cos(a) * 160, hy - 10 + math.sin(a) * 40, 22, col=AMAR, w=2, body=False)
    text_box(pen, (960, 120), "¡un chichón!", 50, int(255 * prog(t, 0.5, 0.9)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(69))
def P20(t, D):  # the aguinaldo bag
    T0 = _t0("P20")
    img = paper().copy(); pen = Pen()
    bx, by = 960, 760
    pen.poly(smooth([(bx - 180, by + 160), (bx - 200, by - 160), (bx - 120, by - 220), (bx + 120, by - 220), (bx + 200, by - 160), (bx + 180, by + 160)], 4), fill=(236, 226, 200), outline=INK, w=5)
    pen.line([(bx - 130, by - 200), (bx + 130, by - 200)], ACCENT, 8)
    items = [("colación", "dulce"), ("galletas", "galleta"), ("cacahuates", "cacahuate"), ("fruta", "mandarina")]
    for i, (name, kind) in enumerate(items):
        a = wt(69, name) - T0; u = prog(t, a, a + 0.6)
        if u <= 0: continue
        x = lerp(300 + i * 440, bx + (i - 1.5) * 60, ease_in(clamp(u))); y = lerp(300, by - 120, ease_in(clamp(u))) - math.sin(u * math.pi) * 120
        if kind == "galleta": pen.ellipse(x, y, 54, 54, fill=(214, 170, 110), outline=INK, w=3)
        else: fruit(pen, x, y, 3.4, kind, i * 40)
        label(pen, (300 + i * 440, 170), name, 46, 255, "palab.ttf", INK, 3)
    text_box(pen, (960, 1000), "el aguinaldo", 48, int(255 * prog(t, 0.2, 0.6)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(70))
def P21(t, D):  # a jarrito of ponche for the adults
    T0 = _t0("P21")
    img = paper().copy(); pen = Pen()
    jarrito(pen, 960, 1000, 8.5, steam_t=t)
    for i, w_ in enumerate(("tejocote", "guayaba", "caña", "piloncillo", "canela")):
        a = wt(70, w_) - T0; u = prog(t, a, a + 0.35)
        if u > 0: text_box(pen, (260 + i * 350, 170 + (i % 2) * 90), w_, 40, int(255 * u), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(71))
def P22(t, D):  # a «piquete» for the cold
    img = Image.new("RGB", (W, H)); pen = Pen(); vecindad(pen, t, "night", decor=True)
    o = person(pen, "vecino", idle(t, 0, turn=0.4, mouth="grin", eyes="closed" if 1.5 < t < 1.9 else "open", armR={"target": (1060, 610), "hand": "fist"}, armL={"target": (1000, 700), "hand": "fist"}), 860, 1060, 820, light=((70, 80, 130), 0.25))
    jarrito(pen, o["handL"][0] + 20, o["handL"][1] + 50, 1.6, steam_t=t)
    hx, hy = o["handR"]; tilt = 0.5 + 0.5 * math.sin(clamp(t - 0.8) * 3)
    pen.poly([rot(p, (hx, hy), -30 - 60 * tilt) for p in [(hx - 16, hy - 50), (hx + 16, hy - 50), (hx + 16, hy + 40), (hx - 16, hy + 40)]], fill=(110, 140, 120), outline=INK, w=3)
    for i, (who, x) in enumerate((("vecina", 300), ("abuelo", 1560))):
        person(pen, who, idle(t, i + 1, eyes="happy", mouth="laugh", turn=0.5 if x < 960 else -0.5), x, 1060, 640, light=((70, 80, 130), 0.25))
    text_box(pen, (960, 110), "un «piquete» para el frío", 46, int(255 * prog(t, 0.4, 0.8)), "palai.ttf")
    return composite(img, pen.result())

@shot(L1(72))
def P23(t, D):  # nine nights in a row
    img = Image.new("RGB", (W, H), (36, 40, 70)); pen = Pen()
    for i in range(9):
        x = 200 + i * 190; candle(pen, x, 700, 2.2, t, i, lit=t > 0.15 * i)
    text_box(pen, (960, 200), "nueve noches seguidas", 52, 255, "palab.ttf", (250, 236, 200), (30, 26, 40))
    return composite(img, pen.result())

@shot(L1(73))
def P24(t, D):  # nine parties
    img = paper().copy(); pen = Pen()
    for i in range(9):
        u = back_out(prog(t, i * 0.12, i * 0.12 + 0.3)); x = 200 + i * 190
        if u > 0: star_7(pen, x, 560 + math.sin(t * 3 + i) * 10, 70 * u, rot_deg=t * 20, w=2)
    text_box(pen, (960, 200), "nueve fiestas", 52, 255, "palab.ttf")
    return composite(img, pen.result())

@shot(L1(74))
def P25(t, D):  # always in a different house: doors light up one by one
    def ex(pen, place, o):
        k = int(t / (D / 9.0))
        for i in range(9):
            side = -1 if i % 2 == 0 else 1; z = 4 + i * 3.6
            if i <= k:
                c = P3(side * 3.15, 1.2, z); r = 0.9 * FOC / z
                pen.ellipse(c[0], c[1], r, r * 1.3, fill=(255, 200, 110, 110 if i == k else 40), outline=None, w=0)
    return patio(t, "night", True, [], ex, (1.0, 1.0), (0.5, 0.5), 0.55, D)

@shot(L1(75))
def P26(t, D):  # what do you remember?
    img = paper().copy(); pen = Pen()
    papel_picado(pen, (-40, 50), (W + 40, 50), t, n=15, size=70, sag=40, seed=2)
    text_box(pen, (960, 300), "¿Qué recuerdas de las posadas de tu barrio?", 54, int(255 * prog(t, 0.2, 0.6)), "palab.ttf")
    for who, x, h, ph in (("abuela", 620, 560, 0), ("nino", 1060, 420, 1), ("nina", 1300, 400, 2)):
        person(pen, who, idle(t, ph, gaze=(0, 0), smile=0.6, mouth="X"), x, 1040, h)
    return composite(img, pen.result())

@shot(L1(76))
def P27(t, D):  # tell us in the comments
    img = paper().copy(); pen = Pen()
    comment_cards(pen, t, 0.2, 380, 280, 3)
    text_box(pen, (960, 980), "Cuéntanos en los comentarios", 50, int(255 * prog(t, 0.2, 0.6)), "palab.ttf")
    return composite(img, pen.result())


# ================================================================ PART 7 — pastorelas (77–82)
def stage_img(t, curtain=1.0):
    img = Image.new("RGB", (W, H)); pen = Pen(); stage_scene(pen, t, curtain); return img, pen

@shot(wt(77, "pequeñas"))
def T01(t, D):  # pastorelas in parishes and schools
    img, pen = stage_img(t, ease_io(prog(t, 0.2, 2.2)))
    text_box(pen, (960, 980), "pastorelas", 56, int(255 * prog(t, 1.0, 1.4)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(77))
def T02(t, D):  # shepherds on their way to Bethlehem, the devil blocks them
    T0 = _t0("T02"); ad = wt(77, "el diablo") - T0
    img, pen = stage_img(t, 1.0)
    for i, (w, h) in enumerate((("pastor", 420), ("pastora", 400))):
        x = lerp(300, 760, ease_out(prog(t, 0, ad))) - i * 180
        person(pen, w, walk_pose(t, 5, i, turn=0.5) if t < ad else idle(t, i, eyes="wide", mouth="O", turn=0.5), x, 830, h)
    if t > ad:
        u = ease_out(prog(t, ad, ad + 0.5))
        person(pen, "diablo", idle(t, 3, turn=-0.5, mouth="grin", brow_shape="angry", brows=0.6, armL=(150, -30, "fist"), armR=(100, -40, "fist")), lerp(2100, 1200, u), 830, 440)
    audience(pen, t)
    return composite(img, pen.result())

@shot(L1(78))
def T03(t, D):  # homemade costumes: blanket cape, old hat, wooden staff
    T0 = _t0("T03")
    img = Image.new("RGB", (W, H)); pen = Pen(); room(pen, t, "day", window=True, bed=False, saint=True)
    st = [wt(78, w) - T0 for w in ("cobija", "sombrero", "bastón")]
    who = "pastor" if t > st[1] else "nino"
    sp_backup = dict(CAST["pastor"])
    if t < st[0] + 0.3: w_ = "nino"
    else: w_ = "pastor"
    if w_ == "pastor" and t < st[1]: CAST["pastor"]["hat"] = None
    o = person(pen, w_, idle(t, 0, eyes="happy", mouth="laugh", armR=(40, 40, "fist")), 960, 1060, 760)
    CAST["pastor"].update(sp_backup)
    if t > st[2]: stick(pen, o["handR"], (0.05, -1.0), 420)
    for i, (lab, a) in enumerate(zip(("una cobija como capa", "un sombrero viejo", "un bastón de madera"), st)):
        if t > a: text_box(pen, (360 + i * 600, 140), lab, 38, int(255 * prog(t, a, a + 0.3)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(79))
def T04(t, D):  # the naughtiest kid always played the devil — and got the most applause
    T0 = _t0("T04"); ap = wt(79, "aplausos") - T0
    img, pen = stage_img(t, 1.0)
    bow = ease_io(prog(t, ap - 0.3, ap + 0.4)) * (1 - ease_io(prog(t, ap + 1.4, ap + 2.0)))
    person(pen, "diablo", idle(t, 0, mouth="grin", eyes="happy", lean=-0 + 0, armL=(150, -20, "fist"), armR=(150, -20, "fist"), tilt=bow * 20, bob=-bow * 10), 960, 830, 520)
    audience(pen, t, clap=1.0 if t > ap else 0.0)
    if t > ap:
        for i in range(5): shout(pen, 300 + i * 330, 300 + (i % 2) * 80, "¡clap!", 1.0 if int(t * 4 + i) % 2 else 0.0, 36)
    return composite(img, pen.result())

@shot(L1(80))
def T05(t, D):  # lazy shepherds, lost shepherdess, old hermit
    T0 = _t0("T05"); a1, a2, a3 = (wt(80, w) - T0 for w in ("pastores", "pastoras", "ermitaño"))
    img, pen = stage_img(t, 1.0)
    chew = "laugh" if int(t * 5) % 2 else "grin"
    o = person(pen, "pastor", idle(t, 0, mouth=chew if t > a1 else "X", eyes="half", lean=-6, armR=(120, 20, "fist")), 480, 830, 420)
    if t > a1: pen.ellipse(o["handR"][0], o["handR"][1] - 10, 34, 16, fill=(230, 200, 140), outline=INK, w=3)
    if t > a2: person(pen, "pastora", idle(t, 1, gaze=(-1, 0) if int(t) % 2 else (1, 0), turn=math.sin(t * 2) * 0.6, mouth="O", brows=0.8, brow_shape="concerned"), 960, 830, 400)
    if t > a3: person(pen, "ermitano", talk(t, 2, armR=(150, -50, "point"), turn=-0.4), 1440, 830, 440)
    audience(pen, t)
    return composite(img, pen.result())

@shot(L1(81))
def T06(t, D):  # someone always forgot a line — laughter
    T0 = _t0("T06"); a = wt(81, "alguien") - T0
    img, pen = stage_img(t, 1.0)
    person(pen, "pastora", idle(t, 1, mouth="O" if t > a else "talk", brows=0.9, brow_shape="concerned", gaze=(0, -1) if t > a else (0, 0)), 960, 830, 420)
    if t > a: question_mark(pen, 1120, 360, back_out(prog(t, a, a + 0.3)) * 0.8)
    audience(pen, t, laugh=1.0 if t > a + 0.6 else 0.0)
    if t > a + 0.6: text_box(pen, (960, 980), "¡ja, ja, ja!", 46, 255, "palab.ttf")
    return composite(img, pen.result())

@shot(L1(82))
def T07(t, D):  # Saint Michael defeats the devil; all adore the Child
    T0 = _t0("T07"); a = wt(82, "y todos") - T0
    img, pen = stage_img(t, 1.0)
    if t < a:
        win = ease_out(prog(t, 0.5, 1.6))
        o = person(pen, "miguel", idle(t, 0, turn=0.5, brow_shape="angry", brows=0.5, armR=(150, -30, "fist")), 780, 830, 480)
        stick(pen, o["handR"], (0.3, -1.0), 200)
        person(pen, "diablo", idle(t, 1, turn=-0.5, eyes="wide", mouth="O", lean=-30 * win, bob=-20 * win, squash=win), lerp(1180, 1500, win), 830, 440)
    else:
        clay_figure(pen, 960, 820, 1.8, "pesebre", t); clay_figure(pen, 960, 800, 1.5, "nino", t, 1.0)
        for i, (w, x) in enumerate((("pastor", 600), ("pastora", 760), ("miguel", 1160), ("diablo", 1320))):
            person(pen, w, idle(t, i, eyes="closed", mouth="X", smile=0.5, lean=8 if x < 960 else -8, turn=0.5 if x < 960 else -0.5), x, 830, 400)
    audience(pen, t, clap=1.0 if t > a + 1.0 else 0.0)
    return composite(img, pen.result())


# ================================================================ PART 8 — la noche del 24: la cocina (83–97)
@shot(L1(83))
def C01(t, D):
    img = plaster().copy(); pen = Pen(); wall_calendar(pen, 960, 80, 12, 1955, 1.2, circle=([24], prog(t, 0.4, 1.4)))
    star_7(pen, 1500, 300, 80 + 10 * math.sin(t * 3), col=AMAR, w=3, body=False)
    return composite(img, pen.result())

def kitchen_women(pen, t, talking=True):
    for i, (who, x, h) in enumerate((("abuela", 520, 540), ("mama", 960, 600), ("vecina", 1400, 600))):
        spread = math.sin(t * 4 + i) * 10
        person(pen, who, idle(t, i, lean=10, mouth="talk" if (talking and int(t * 0.8 + i) % 3 == 0) else "X", eyes="happy" if int(t * 0.5 + i) % 4 == 0 else "open",
                              turn=0.4 if x < 960 else (-0.4 if x > 960 else 0), armL=(50 + spread, 50, "fist"), armR=(50 - spread, 50, "fist")), x, 1000, h)
    table(pen, 300, 1620, 860, 200, WOOD, cloth=(214, 200, 170))
    for i in range(6):
        x = 420 + i * 200
        pen.poly(smooth([(x - 40, 860), (x - 20, 820), (x + 20, 820), (x + 40, 860)], 3), fill=(224, 206, 150), outline=INK, w=2)
    pen.ellipse(960, 846, 110, 30, fill=(240, 220, 170), outline=INK, w=3)

@shot(L1(84))
def C02(t, D):  # the kitchens never stopped
    img = Image.new("RGB", (W, H)); pen = Pen(); kitchen(pen, t)
    anafre_small(pen, 1620, 560, 0.6, t, "tamalera")
    kitchen_women(pen, t)
    return composite(img, pen.result())

@shot(L1(85))
def C03(t, D):
    img = Image.new("RGB", (W, H)); pen = Pen(); kitchen(pen, t); anafre_small(pen, 1620, 560, 0.6, t, "tamalera")
    kitchen_women(pen, t)
    return cam(composite(img, pen.result()), lerp(1.1, 1.2, t / D), 0.5, 0.6)

@shot(L1(86))
def C04(t, D):  # tamales among the women of the family, chatting for hours
    img = Image.new("RGB", (W, H)); pen = Pen(); kitchen(pen, t); anafre_small(pen, 1620, 560, 0.6, t, "tamalera")
    kitchen_women(pen, t)
    clock(pen, 1720, 200, 70, 14 + t * 0.6, (t * 40) % 60)
    text_box(pen, (700, 110), "tamales, platicando durante horas", 42, int(255 * prog(t, 0.4, 0.8)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(87))
def C05(t, D):  # a ritual
    img = paper().copy(); pen = Pen()
    title_ribbon(pen, 960, 300, 900, prog(t, 0.1, 0.6), 140); label(pen, (960, 304), "HACER TAMALES", 72, int(255 * prog(t, 0.5, 0.8)), "palab.ttf", INK, 0)
    for i, s_ in enumerate(("maíz", "molino", "masa", "hojas", "olla")):
        u = back_out(prog(t, 0.6 + i * 0.25, 0.9 + i * 0.25))
        if u > 0:
            pen.ellipse(360 + i * 300, 700, 90 * u, 90 * u, fill=(244, 236, 216), outline=INK, w=4); label(pen, (360 + i * 300, 700), str(i + 1), int(60 * u), 255, "palab.ttf", ACCENT, 0)
            label(pen, (360 + i * 300, 830), s_, 40, 255, "palab.ttf", INK, 3)
    return composite(img, pen.result())

@shot(wt(88, "y en la mañana"))
def C06(t, D):  # corn cooked with lime
    img = Image.new("RGB", (W, H)); pen = Pen(); kitchen(pen, t, radio=False)
    pen.poly([(760, 1000), (1160, 1000), (1200, 640), (720, 640)], fill=(170, 170, 168), outline=INK, w=5)
    pen.ellipse(960, 640, 240, 50, fill=(230, 200, 100), outline=INK, w=4)
    rnd = random.Random(3)
    for i in range(30): pen.ellipse(760 + rnd.random() * 400, 620 + rnd.random() * 40, 12, 9, fill=(240, 210, 110), outline=INK, w=1)
    steam(pen, 960, 600, t, 6, 300, 80, 150, seed=4)
    text_box(pen, (960, 120), "maíz con cal = nixtamal", 46, int(255 * prog(t, 0.6, 1.0)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(88))
def C07(t, D):  # the corner mill, already a line
    img = Image.new("RGB", (W, H)); pen = Pen(); street(pen, t, "day", cars=False)
    pen.poly([(1180, 520), (1680, 520), (1680, 760), (1180, 760)], fill=(90, 70, 60), outline=INK, w=4)
    pen.poly([(1160, 460), (1700, 460), (1700, 520), (1160, 520)], fill=(200, 60, 50), outline=INK, w=4)
    label(pen, (1430, 490), "MOLINO", 40, 255, "georgiab.ttf", (250, 240, 220), 0)
    steam(pen, 1600, 440, t, 4, 200, 30, 120, seed=6)
    for i, who in enumerate(("abuela", "mama", "vecina", "pastora")):
        x = 1060 - i * 220 + math.sin(t + i) * 4
        o = person(pen, who if who != "pastora" else "nina", idle(t, i, turn=0.5), x, 1000, 560 if who != "pastora" else 400)
        pen.poly([(o["handR"][0] - 30, o["handR"][1]), (o["handR"][0] + 30, o["handR"][1]), (o["handR"][0] + 26, o["handR"][1] + 60), (o["handR"][0] - 26, o["handR"][1] + 60)], fill=(150, 150, 150), outline=INK, w=3)
    text_box(pen, (500, 120), "el molino de la esquina", 44, int(255 * prog(t, 0.3, 0.7)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(89))
def C08(t, D):  # beating the masa with lard
    img = Image.new("RGB", (W, H)); pen = Pen(); kitchen(pen, t, radio=False)
    beat = math.sin(t * 9)
    o = person(pen, "mama", idle(t, 0, lean=10, armR={"target": (1060 + beat * 60, 760 + abs(beat) * 20), "hand": "fist"}, armL={"target": (820, 800), "hand": "open"}, mouth="grin"), 960, 1100, 760)
    pen.poly(smooth([(700, 820), (720, 1000), (1200, 1000), (1220, 820)], 4), fill=CLAY, outline=INK, w=5)
    fluff = 0.6 + 0.4 * ease_out(t / D)
    for i in range(7): pen.ellipse(760 + i * 70, 820 - fluff * 30 - (i % 2) * 12, 60 * fluff, 34 * fluff, fill=(246, 236, 206), outline=INK, w=2)
    text_box(pen, (960, 120), "masa con manteca… ¡esponjosa!", 44, int(255 * prog(t, 0.6, 1.0)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(90))
def C09(t, D):  # if a ball of masa floats, it's ready
    T0 = _t0("C09"); a = wt(90, "flotaba") - T0
    img = paper().copy(); pen = Pen()
    gx, gy = 960, 840
    pen.poly([(gx - 160, gy - 420), (gx + 160, gy - 420), (gx + 130, gy), (gx - 130, gy)], fill=(214, 230, 240, 160), outline=INK, w=5)
    pen.poly([(gx - 152, gy - 300), (gx + 152, gy - 300), (gx + 130, gy - 2), (gx - 130, gy - 2)], fill=(150, 190, 220, 170), outline=None)
    if t < a: y = lerp(gy - 520, gy - 300, ease_in(prog(t, a - 1.0, a)))
    else: y = gy - 300 - 4 + math.sin((t - a) * 3) * 6
    pen.ellipse(gx, y, 46, 40, fill=(246, 236, 206), outline=INK, w=3)
    if t > a + 0.4: check_mark(pen, 1260, 500, prog(t, a + 0.4, a + 0.8), 1.4); text_box(pen, (960, 1000), "ya estaba lista", 46, 255, "palab.ttf")
    person(pen, "abuela", idle(t, 0, turn=0.4, mouth="talk" if t < a else "X", armR=(70, 40, "point"), eyes="happy" if t > a else "open"), 360, 1040, 600)
    return composite(img, pen.result())

@shot(L1(91))
def C10(t, D):  # husks, filling, the tamalera for hours
    T0 = _t0("C10"); a = wt(91, "olla") - T0
    img = Image.new("RGB", (W, H)); pen = Pen(); kitchen(pen, t, radio=False)
    if t < a:
        for i in range(4):
            x = 560 + i * 260; f = ease_io(prog(t, i * 0.4, i * 0.4 + 0.8))
            pen.poly(smooth([(x - 80, 820), (x - 60 + 40 * f, 640), (x + 60 - 40 * f, 640), (x + 80, 820)], 3), fill=(224, 206, 150), outline=INK, w=3)
            pen.ellipse(x, 760, 34 * (1 - f * 0.5), 20, fill=(200, 90, 60), outline=INK, w=2)
        text_box(pen, (960, 120), "las hojas y el relleno", 44, 255, "palab.ttf")
    else:
        anafre_small(pen, 960, 1060, 1.6, t, "tamalera")
        clock(pen, 1500, 360, 120, 15 + (t - a) * 3, ((t - a) * 180) % 60)
        text_box(pen, (960, 120), "horas en el fuego", 44, 255, "palab.ttf")
    return composite(img, pen.result())

def dish_card(t, items, T0, line, title=None):
    img = paper().copy(); pen = Pen()
    table(pen, 160, 1760, 760, 300, WOOD, cloth=(236, 226, 206))
    n = len(items)
    for i, (word, kind, lab) in enumerate(items):
        a = wt(line, word) - T0; u = back_out(prog(t, a, a + 0.35))
        if u <= 0: continue
        x = 960 + (i - (n - 1) / 2) * min(520, 1500 / n)
        dish(pen, x, 700, 2.6 * u, kind, t)
        label(pen, (x, 860), lab, 38, 255, "palab.ttf", INK, 3)
    if title: text_box(pen, (960, 140), title, 46, int(255 * prog(t, 0.2, 0.6)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(92))
def C11(t, D): return dish_card(t, [("bacalao", "bacalao", "bacalao a la vizcaína"), ("romeritos", "romeritos", "romeritos en mole")], _t0("C11"), 92)
@shot(L1(93))
def C12(t, D): return dish_card(t, [("pavo", "pavo", "pavo relleno")], _t0("C12"), 93, "con un poco más de dinero")
@shot(L1(94))
def C13(t, D): return dish_card(t, [("ensalada", "ensalada", "ensalada de Nochebuena")], _t0("C13"), 94, "betabel · jícama · naranja · cacahuate")
@shot(L1(95))
def C14(t, D): return dish_card(t, [("buñuelos", "bunuelos", "buñuelos con miel de piloncillo")], _t0("C14"), 95)

@shot(L1(96))
def C15(t, D):  # the radio on, music and Christmas programmes
    img = Image.new("RGB", (W, H)); pen = Pen(); room(pen, t, "night", window=True, bed=False, saint=True)
    pen.poly([(820, 620), (1100, 620), (1100, 660), (820, 660)], fill=WOOD, outline=INK, w=3)
    radio_set(pen, 960, 620, 1.2, t)
    notes(pen, 960, 380, t, 6, 400, (250, 236, 200))
    for i, (who, x, h) in enumerate((("abuelo", 420, 580), ("abuela", 640, 520), ("nino", 1360, 420), ("nina", 1560, 400))):
        person(pen, who, idle(t, i, eyes="happy" if i % 2 else "open", smile=0.6, tilt=math.sin(t * 2 + i) * 5, turn=0.4 if x < 960 else -0.4), x, 1060, h, light=((90, 80, 120), 0.25))
    return composite(img, pen.result())

@shot(L1(97))
def C16(t, D):  # television had barely begun — few families had one
    img = Image.new("RGB", (W, H)); pen = Pen(); street(pen, t, "day", cars=False)
    pen.poly([(700, 420), (1220, 420), (1220, 760), (700, 760)], fill=(190, 210, 220), outline=INK, w=6)
    tv_set(pen, 960, 740, 1.0, t)
    for i, (who, x, h) in enumerate((("vecino", 560, 620), ("nino", 820, 440), ("nina", 1100, 420), ("abuelo", 1360, 620))):
        person(pen, who, idle(t, i, turn=0.6 if x < 960 else -0.6, eyes="wide", mouth="O", gaze=(1 if x < 960 else -1, -0.4)), x, 1060, h)
    text_box(pen, (960, 110), "muy pocas familias tenían televisión", 44, int(255 * prog(t, 0.4, 0.8)), "palab.ttf")
    return composite(img, pen.result())


# ================================================================ PART 9 — Misa de Gallo, arrullo, abrazos (98–104)
@shot(L1(98))
def G01(t, D):
    img = Image.new("RGB", (W, H)); pen = Pen(); church_exterior(pen, t)
    for i, (who, x0, h) in enumerate((("mama", 300, 560), ("nino", 120, 420), ("abuela", 1700, 520), ("vecino", 1900, 600))):
        x = lerp(x0, 960 + (i - 1.5) * 60, ease_in_out_(t / D))
        person(pen, who, walk_pose(t, 4.5, i, turn=0.5 if x0 < 960 else -0.5), x, 1060, h, light=((60, 70, 120), 0.35))
    text_box(pen, (960, 110), "la Misa de Gallo", 50, int(255 * prog(t, 0.3, 0.7)), "palab.ttf", (250, 236, 200), (30, 26, 40))
    return composite(img, pen.result())

def ease_in_out_(x): return ease_io(clamp(x)) * 0.6

@shot(L1(99))
def G02(t, D):
    img = Image.new("RGB", (W, H)); pen = Pen(); church_interior(pen, t)
    return cam(composite(img, pen.result()), lerp(1.0, 1.1, t / D), 0.5, 0.45)

@shot(wt(100, "se arrullaba"))
def G03(t, D):  # twelve o'clock
    img = Image.new("RGB", (W, H), (30, 34, 60)); pen = Pen()
    m = min(60, 56 + t * 3)
    clock(pen, 960, 520, 300, 11 if m < 60 else 12, m % 60, prog(t, 1.3, 2.6))
    text_box(pen, (960, 980), "a las doce en punto", 46, int(255 * prog(t, 0.3, 0.7)), "palab.ttf", (250, 236, 200), (30, 26, 40))
    return composite(img, pen.result())

def arrullo(pen, t, place_u=0.0):
    nacimiento(pen, t, 960, 1840, 760, stage=5.0, baby=place_u >= 1)
    sway = math.sin(t * 2) * 30
    bx, by = lerp(700 + sway, 1360, ease_io(place_u)), lerp(720, 690, ease_io(place_u))
    for i, (who, x, h) in enumerate((("vecina", 520, 640), ("vecino", 860, 680))):
        tgt = (bx - 30 + i * 60, by + 10)
        person(pen, who, idle(t, i, eyes="happy", mouth="sing" if int(t * 2 + i) % 2 else "sing2", turn=0.5, armR={"target": tgt, "hand": "open"}, armL={"target": (tgt[0] - 20, tgt[1] + 10), "hand": "open"}), x, 1060, h, light=((255, 200, 140), 0.12))
    if place_u < 1:
        pen.ellipse(bx, by, 70, 34, fill=(246, 244, 236), outline=INK, w=3); pen.ellipse(bx + 46, by - 4, 18, 18, fill=(222, 186, 150), outline=INK, w=2)
    notes(pen, 700, 400, t, 4, 300, (120, 90, 60))

@shot(L1(100))
def G04(t, D):
    img = Image.new("RGB", (W, H)); pen = Pen(); room(pen, t, "night", window=True, bed=False, saint=True); glow(pen, 900, 600, 600, 60)
    arrullo(pen, t, 0.0)
    text_box(pen, (960, 110), "se arrullaba al Niño Dios", 46, int(255 * prog(t, 0.3, 0.7)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(101))
def G05(t, D):
    T0 = _t0("G05"); a = wt(101, "se colocaba") - T0
    img = Image.new("RGB", (W, H)); pen = Pen(); room(pen, t, "night", window=True, bed=False, saint=True); glow(pen, 1200, 600, 600, 60)
    arrullo(pen, t, prog(t, a - 0.5, a + 1.0))
    return composite(img, pen.result())

def hug(pen, t, a, b, xa, xb, h, light=None, lean=10):
    mid = (xa + xb) / 2
    person(pen, a, idle(t, 0, eyes="closed", mouth="X", smile=0.7, lean=lean, turn=0.6, armR={"target": (mid + 60, 1060 - h * 0.58), "hand": "open"}, armL={"target": (mid + 20, 1060 - h * 0.48), "hand": "open"}), xa, 1060, h, light)
    person(pen, b, idle(t, 1, eyes="closed", mouth="X", smile=0.7, lean=-lean, turn=-0.6, armL={"target": (mid - 60, 1060 - h * 0.56), "hand": "open"}, armR={"target": (mid - 20, 1060 - h * 0.46), "hand": "open"}), xb, 1060, h, light)

@shot(L1(102))
def G06(t, D):  # then the hugs
    img = Image.new("RGB", (W, H)); pen = Pen(); room(pen, t, "night", window=True, bed=False, saint=True); glow(pen, 960, 640, 700, 60)
    hug(pen, t, "papa", "mama", 560, 760, 640)
    hug(pen, t, "nino", "abuela", 1180, 1360, 520)
    for i in range(3):
        ph = (t * 0.5 + i / 3) % 1; pen.text((560 + i * 380, 380 - ph * 120), "♥", font("seguisym.ttf", 60), fill=ACCENT + (int(255 * math.sin(ph * math.pi)),))
    return composite(img, pen.result())

@shot(L1(103))
def G07(t, D):  # long hugs, once a year
    img = paper().copy(); pen = Pen(); glow(pen, 960, 620, 600, 70)
    hug(pen, t, "mama", "abuela", 820, 1080, 900, lean=8)
    return cam(composite(img, pen.result()), lerp(1.0, 1.08, t / D), 0.5, 0.45)

@shot(L1(104))
def G08(t, D):  # dinner at one in the morning
    img = Image.new("RGB", (W, H)); pen = Pen(); room(pen, t, "night", window=True, bed=False, saint=True)
    for i, (who, x, h) in enumerate((("abuelo", 300, 560), ("abuela", 520, 520), ("papa", 760, 620), ("mama", 1160, 600), ("nino", 1400, 420), ("nina", 1600, 400))):
        person(pen, who, idle(t, i, eyes="happy", mouth="laugh" if int(t * 1.5 + i) % 3 == 0 else "grin"), x, 1000, h, light=((90, 80, 120), 0.2))
    table(pen, 200, 1720, 820, 260, WOOD, cloth=(236, 226, 206))
    for i, k_ in enumerate(("tamales", "bacalao", "ensalada", "bunuelos")): dish(pen, 420 + i * 360, 800, 0.9, k_, t)
    clock(pen, 1720, 220, 90, 1, 0)
    return composite(img, pen.result())


# ================================================================ PART 10 — 25 y 28 de diciembre (105–111)
@shot(L1(105))
def D01(t, D):  # the 25th: silent morning
    def ex(pen, place, o):
        for i in range(3):
            ph = (t * 0.6 + i / 3) % 1; c = P3(-3.1 if i % 2 else 3.1, 1.6, 6 + i * 5)
            label(pen, (c[0] + (40 if i % 2 else -40), c[1] - ph * 80), "z", int(50 - i * 10), int(255 * math.sin(ph * math.pi)), "palab.ttf", INK, 3)
    return patio(t, "day", True, [], ex, (1.0, 1.05), (0.5, 0.5), 0.5, D, light=((230, 220, 200), 0.1))

@shot(L1(106))
def D02(t, D):  # adults sleep late; kids compare
    def ex(pen, place, o):
        for i in range(3):
            ph = (t * 0.6 + i / 3) % 1; c = P3(-3.1, 1.6, 9)
            label(pen, (c[0] + 30, c[1] - ph * 90), "z", 46, int(255 * math.sin(ph * math.pi)), "palab.ttf", INK, 3)
    acts = [("nino", -0.5, 2.8, 1.2, lambda t: talk(t, 0, turn=0.5, armR=(120 + 30 * math.sin(t * 3), 40, "open"))),
            ("nina", 0.5, 2.8, 1.12, lambda t: talk(t, 1, turn=-0.5, mouth="talk" if int(t) % 2 else "laugh", armL=(150, -30, "open")))]
    return patio(t, "day", True, acts, ex, (1.0, 1.0), (0.5, 0.5), 0.6, D)

@shot(L1(107))
def D03(t, D):  # midday: the recalentado
    img = Image.new("RGB", (W, H)); pen = Pen(); kitchen(pen, t, radio=False)
    anafre_small(pen, 960, 1060, 1.5, t, "olla")
    clock(pen, 1600, 260, 110, 12, 0, prog(t, 0.2, 1.2))
    text_box(pen, (760, 120), "el recalentado", 52, int(255 * prog(t, wt(107, "recalentado") - _t0("D03"), wt(107, "recalentado") - _t0("D03") + 0.4)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(108))
def D04(t, D):  # tastier than the night before
    img = Image.new("RGB", (W, H)); pen = Pen(); room(pen, t, "day", window=True, bed=False, saint=True)
    for i, (who, x, h) in enumerate((("papa", 520, 620), ("abuela", 800, 520), ("nino", 1160, 420), ("mama", 1420, 600))):
        person(pen, who, idle(t, i, eyes="happy", mouth="laugh" if int(t * 2 + i) % 2 else "grin"), x, 1000, h)
    table(pen, 300, 1620, 840, 240, WOOD, cloth=(236, 226, 206))
    for i, k_ in enumerate(("tamales", "romeritos", "pavo")): dish(pen, 560 + i * 420, 820, 1.0, k_, t)
    shout(pen, 960, 300, "¡Mmm!", prog(t, 0.5, 0.8), 60)
    return composite(img, pen.result())

@shot(L1(109))
def D05(t, D):  # 28 December, Día de los Santos Inocentes
    img = plaster().copy(); pen = Pen(); wall_calendar(pen, 700, 80, 12, 1955, 1.15, circle=([28], prog(t, 0.4, 1.4)))
    text_box(pen, (1420, 520), "Día de los Santos Inocentes", 44, int(255 * prog(t, wt(109, "Día") - _t0("D05"), wt(109, "Día") - _t0("D05") + 0.4)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(110))
def D06(t, D):  # borrow something... «¡Inocente palomita!»
    T0 = _t0("D06"); a_give = wt(110, "se lo dabas") - T0; a_shout = wt(110, "Inocente") - T0
    img = paper().copy(); pen = Pen()
    give = ease_io(prog(t, a_give - 0.4, a_give + 0.4))
    bx = lerp(1220, 860, give)
    o1 = person(pen, "nina", idle(t, 1, turn=-0.5, armL={"target": (bx + 40, 640), "hand": "open"} if give < 0.9 else (12, 8, "open"), mouth="O" if t > a_shout else "X",
                                     brows=0.8 if t > a_shout else 0, brow_shape="concerned"), 1300, 1040, 520)
    o2 = person(pen, "nino", idle(t, 0, turn=0.5, armR={"target": (bx - 40, 640), "hand": "open"} if give > 0.1 else (40, 60, "open"), mouth="laugh" if t > a_shout else "talk", eyes="happy" if t > a_shout else "open"), 640, 1040, 540)
    toy(pen, bx, 660, 0.9, "balero", t)
    if t > a_shout: text_box(pen, (960, 150), "«¡Inocente palomita, que te dejaste engañar!»", 46, int(255 * prog(t, a_shout, a_shout + 0.3)), "palai.ttf")
    return composite(img, pen.result())

@shot(L1(111))
def D07(t, D):  # pranks all morning
    def ex(pen, place, o): shout(pen, 1300, 300, "¡Bu!", prog(t, 1.2, 1.5), 60, tail=(1, 1))
    jump = ease_out(prog(t, 1.2, 1.5)) * (1 - prog(t, 1.6, 2.2))
    acts = [("nina", -0.6, 3.0, 1.12, lambda t: walk_pose(t, 4, 0, turn=0.5) if t < 1.2 else idle(t, 1, eyes="wide", mouth="O", bob=60 * jump, armL=(160, -10, "open"), armR=(160, -10, "open"))),
            ("diablo", 1.0, 3.2, 1.2, lambda t: idle(t, 2, turn=-0.5, mouth="laugh", eyes="happy", armL=(150, -20, "open"), armR=(150, -20, "open")) if t > 1.2 else idle(t, 2, turn=-0.5, lean=-20, mouth="grin"))]
    return patio(t, "day", True, acts, ex, (1.0, 1.0), (0.5, 0.5), 0.6, D)


# ================================================================ PART 11 — los regalos y los Reyes (112–119)
@shot(L1(112))
def R01(t, D):
    img = paper().copy(); pen = Pen(); gift_box(pen, 760, 760, 1.6 * back_out(prog(t, 0.1, 0.5)), ROSA); question_mark(pen, 1260, 620, back_out(prog(t, 0.4, 0.8)) * 1.2)
    return composite(img, pen.result())

@shot(L1(113))
def R02(t, D):  # not at Christmas but on 6 January with the Three Kings
    T0 = _t0("R02"); a = wt(113, "sino") - T0
    img = Image.new("RGB", (W, H)); pen = Pen()
    vgrad(pen, 0, H, (30, 36, 70), (70, 60, 90), 10)
    for i in range(40):
        rnd = random.Random(i); pen.ellipse(rnd.uniform(0, W), rnd.uniform(0, 600), 2, 2, fill=(250, 240, 200), outline=None, w=0)
    star_7(pen, 1600, 200, 60, col=AMAR, w=2, body=False)
    pen.poly([(0, 900), (500, 820), (1100, 880), (1920, 800), (W, H), (0, H)], fill=(120, 100, 80), outline=INK, w=3)
    for i, col in enumerate(((150, 60, 80), (60, 90, 150), (90, 130, 70))):
        king(pen, lerp(-300, 1300, t / D) - i * 280, 900 - i * 10, 0.9, col, t + i)
    if t < a: text_box(pen, (960, 140), "25 de diciembre", 48, 255, "palab.ttf"); ink_cross(pen, 960, 140, 220, prog(t, a - 0.8, a - 0.3), ACCENT, 20)
    else: text_box(pen, (960, 140), "6 de enero · los Reyes Magos", 48, int(255 * prog(t, a, a + 0.3)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(114))
def R03(t, D):  # the shoe by the window with a little letter
    img = Image.new("RGB", (W, H)); pen = Pen(); night_window(pen, t, shoe=True, letter=t > 1.0)
    return cam(composite(img, pen.result()), lerp(1.0, 1.15, ease_io(t / D)), 0.5, 0.75)

@shot(L1(115))
def R04(t, D):  # simple toys
    T0 = _t0("R04")
    img = paper().copy(); pen = Pen()
    for i, (w_, kind) in enumerate((("trompo", "trompo"), ("balero", "balero"), ("yoyó", "yoyo"), ("carrito", "carrito"), ("muñeca", "muneca"))):
        a = wt(115, w_) - T0; u = back_out(prog(t, a, a + 0.35)); x = 230 + i * 365
        if u <= 0: continue
        toy(pen, x, 780, 2.1 * u, kind, t)
        label(pen, (x, 850), {"carrito": "carrito de lata", "muneca": "muñeca de cartón"}.get(kind, w_), 36, 255, "palab.ttf", INK, 3)
    return composite(img, pen.result())

@shot(L1(116))
def R05(t, D):  # Mexican artisans, cared for during years
    img = Image.new("RGB", (W, H)); pen = Pen(); room(pen, t, "day", window=True, bed=False, saint=False)
    o = person(pen, "abuelo", idle(t, 0, lean=10, turn=0.5, armR={"target": (1060 + math.sin(t * 5) * 20, 720), "hand": "fist"}, armL={"target": (980, 760), "hand": "open"}), 760, 1060, 700)
    table(pen, 860, 1500, 800, 260, WOOD)
    toy(pen, 1040, 790, 0.9, "trompo", 0.0); toy(pen, 1220, 790, 0.8, "muneca", 0.0); toy(pen, 1400, 790, 0.8, "balero", t)
    pen.line([o["handR"], (o["handR"][0] + 30, o["handR"][1] - 60)], (150, 110, 70), 6)
    text_box(pen, (960, 120), "hechos por artesanos mexicanos", 44, int(255 * prog(t, 0.3, 0.7)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(117))
def R06(t, D):  # Santa Claus in ads and big stores — a stranger at home
    img = Image.new("RGB", (W, H)); pen = Pen(); street(pen, t, "day", cars=False)
    pen.poly([(560, 360), (1360, 360), (1360, 760), (560, 760)], fill=(214, 230, 236), outline=INK, w=6)
    sx, sy = 1060, 740
    pen.poly(smooth([(sx - 90, sy), (sx - 70, sy - 200), (sx + 70, sy - 200), (sx + 90, sy)], 3), fill=(196, 40, 40), outline=INK, w=4)
    pen.ellipse(sx, sy - 250, 50, 54, fill=(236, 200, 170), outline=INK, w=3)
    pen.poly(smooth([(sx - 54, sy - 250), (sx - 40, sy - 180), (sx, sy - 160), (sx + 40, sy - 180), (sx + 54, sy - 250), (sx, sy - 220)], 3), fill=(246, 246, 246), outline=INK, w=3)
    pen.poly([(sx - 56, sy - 280), (sx + 56, sy - 280), (sx + 70, sy - 330), (sx + 30, sy - 360), (sx - 50, sy - 320)], fill=(196, 40, 40), outline=INK, w=3)
    gift_box(pen, 760, 740, 0.7, AZUL); gift_box(pen, 1260, 740, 0.5, VERDE)
    o = person(pen, "mama", idle(t, 0, turn=0.5, gaze=(1, -0.3)), 400, 1060, 620)
    person(pen, "nino", idle(t, 1, turn=0.5, gaze=(1, -0.5), brows=0.9, brow_shape="concerned", mouth="O"), 620, 1060, 440)
    if t > 1.5: question_mark(pen, 700, 520, back_out(prog(t, 1.5, 1.8)) * 0.6)
    return composite(img, pen.result())

@shot(L1(118))
def R07(t, D):  # the real excitement: the Kings (morning, toys in the shoe)
    img = Image.new("RGB", (W, H)); pen = Pen(); night_window(pen, t, shoe=True, letter=False, toys=prog(t, 0.2, 1.4), morning=True)
    person(pen, "nina", idle(t, 0, eyes="happy", mouth="laugh", armL=(150, -20, "open"), armR=(150, -20, "open"), bob=abs(math.sin(t * 6)) * 12), 300, 1060, 520)
    person(pen, "nino", idle(t, 1, eyes="happy", mouth="laugh", armL=(150, -20, "open"), armR=(150, -20, "open"), bob=abs(math.sin(t * 6 + 1)) * 12), 1640, 1060, 540)
    return composite(img, pen.result())

@shot(L1(119))
def R08(t, D):  # but that's another story...
    img = Image.new("RGB", (W, H)); pen = Pen()
    vgrad(pen, 0, H, (30, 36, 70), (70, 60, 90), 10)
    for i, col in enumerate(((150, 60, 80), (60, 90, 150), (90, 130, 70))): king(pen, 700 + i * 260, 900, 0.8, col, t + i, camel=True)
    text_box(pen, (960, 160), "Próximamente", 56, int(255 * prog(t, 0.6, 1.0)), "palab.ttf", (250, 236, 200), (30, 26, 40))
    return composite(img, pen.result())


# ================================================================ PART 12 — hoy (120–129)
@shot(L1(120))
def E01(t, D):
    u = ease_io(prog(t, 0.3, 1.8)); year = int(round(lerp(1955, 2026, u)))
    img = plaster().copy(); pen = Pen()
    pen.poly([(660, 200), (1260, 200), (1260, 300), (660, 300)], fill=(150, 46, 40), outline=INK, w=5)
    pen.poly([(660, 300), (1260, 300), (1260, 860), (660, 860)], fill=(246, 240, 224), outline=INK, w=5)
    label(pen, (960, 250), "AÑO", 46, 255, "georgiab.ttf", (250, 240, 224), 0); label(pen, (960, 590), str(year), 220, 255, "palab.ttf", INK, 0)
    return composite(img, pen.result())

@shot(wt(121, "las ollas"))
def E02(t, D):  # the vecindades emptied
    def ex(pen, place, o):
        c = P3(-3.15, 1.4, 7); pen.poly([(c[0] + 10, c[1] - 30), (c[0] + 150, c[1] - 40), (c[0] + 150, c[1] + 30), (c[0] + 10, c[1] + 40)], fill=(240, 236, 220), outline=INK, w=3)
        label(pen, (c[0] + 80, c[1]), "SE RENTA", 26, 255, "georgiab.ttf", (160, 40, 40), 0)
    fade = 1 - prog(t, 0.3, 1.8)
    acts = [("abuela", 0.6, 6, 1.45, lambda t: idle(t, 0))] if fade > 0.5 else []
    img = patio(t, "day", False, acts, ex, (1.0, 1.03), (0.5, 0.5), 0.5, D, light=((200, 200, 200), 0.25))
    return Image.blend(img, sepia(img, 0.6), 0.4)

@shot(wt(121, "y los regalos"))
def E03(t, D):  # clay pots -> cardboard piñatas
    img = paper().copy(); pen = Pen()
    u = ease_io(prog(t, 0.4, 1.4))
    star_7(pen, 960, 520, 220, rot_deg=math.sin(t) * 5, w=4, body=u < 0.5)
    if u >= 0.5:
        pen.poly([(880, 440), (1040, 440), (1040, 600), (880, 600)], fill=(190, 150, 100), outline=INK, w=4); label(pen, (960, 520), "cartón", 30, 255, "georgiab.ttf", INK, 0)
    label(pen, (960, 860), "de barro a cartón", 50, 255, "palab.ttf", INK, 3)
    return composite(img, pen.result())

@shot(L1(121))
def E04(t, D):  # gifts bought with a click
    img = paper().copy(); pen = Pen(); phone_hand(pen, 960, 520, 1.3, t, ease_io(prog(t, 0.6, 1.0)) * (1 - prog(t, 1.2, 1.6)))
    return composite(img, pen.result())

@shot(wt(122, "todavía"))
def E05(t, D):  # every December in LA, Texas, Chicago…
    T0 = _t0("E05")
    img = cache("namap", na_map).copy(); pen = Pen(); map_overlay(pen, 1.0)
    for name, key in (("Los Ángeles", "LA"), ("Texas", "Texas"), ("Chicago", "Chicago")):
        a = wt(122, name.split()[0]) - T0; u = back_out(prog(t, a, a + 0.35))
        if u <= 0: continue
        p = MM(*CITY[key]); star_7(pen, p[0], p[1], 40 * u, rot_deg=t * 30, w=2); label(pen, (p[0], p[1] + 60), name, 36, 255)
    return composite(img, pen.result())

@shot(wt(122, "y que esperan"))
def E06(t, D):  # families still ask for posada and break a piñata (modern backyard)
    img = Image.new("RGB", (W, H)); pen = Pen()
    vgrad(pen, 0, 760, (26, 32, 64), (60, 60, 96), 10)
    for x in (260, 1660):
        pen.line([(x, 760), (x + 20, 260)], (90, 70, 50), 22)
        for k in range(7): a = -math.pi / 2 + (k - 3) * 0.45; pen.line([(x + 20, 260), (x + 20 + math.cos(a) * 180, 260 + math.sin(a) * 120 + 60)], (50, 100, 70), 16)
    pen.poly([(500, 760), (1420, 760), (1420, 420), (960, 300), (500, 420)], fill=(200, 196, 186), outline=INK, w=4)
    pen.poly([(0, 760), (W, 760), (W, H), (0, H)], fill=(70, 110, 70), outline=None)
    lights = [(lerp(0, W, i / 30), 200 + math.sin(i / 30 * math.pi) * 120) for i in range(31)]
    pen.line(lights, INK, 2)
    for i, p in enumerate(lights):
        on = (int(t * 3) + i) % 3 != 0; c = PICADO[i % 6]
        if on: pen.ellipse(p[0], p[1] + 12, 18, 18, fill=c + (90,), outline=None, w=0)
        pen.ellipse(p[0], p[1] + 12, 7, 9, fill=c, outline=INK, w=1.5)
    sw = math.sin(t * 2) * 40
    pen.line([(400, 380), (960 + sw, 460), (1520, 380)], INK, 3); star_7(pen, 960 + sw, 590, 120, rot_deg=sw * 0.3, w=3)
    for i, (who, x, h) in enumerate((("hoy_papa", 520, 620), ("hoy_mama", 760, 600), ("hoy_nina", 1000, 420), ("abuela", 1260, 520), ("abuelo", 1460, 560))):
        p = idle(t, i, eyes="happy", mouth="laugh", turn=0.4 if x < 960 else -0.4, bob=abs(math.sin(t * 5 + i)) * 8)
        if who == "hoy_nina": p.update(blindfold=True, armR=(150 + 30 * math.sin(t * 3), -30, "fist"), mouth="grin")
        o = person(pen, who, p, x, 1060, h, light=((60, 70, 120), 0.25))
        if who == "hoy_nina": stick(pen, o["handR"], (0.4 * math.sin(t * 3), -0.9), 220)
    text_box(pen, (960, 100), "hoy", 46, int(255 * prog(t, 0.2, 0.6)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(122))
def E07(t, D):  # and wait for midnight to cradle the Niño Dios
    img = Image.new("RGB", (W, H)); pen = Pen(); room(pen, t, "night", window=True, bed=False, saint=False); glow(pen, 1100, 600, 600, 60)
    arrullo(pen, t, 0.0)
    clock(pen, 1720, 200, 80, 12, 0)
    return composite(img, pen.result())

@shot(L1(123))
def E08(t, D):  # that Christmas did not disappear
    ph = family_photo().resize((1100, 620), Image.LANCZOS)
    img = Image.new("RGB", (W, H), (120, 84, 56)); pen = Pen()
    for i in range(9): pen.line([(0, i * 130), (W, i * 130 + 40)], (104, 70, 46), 3)
    pen.poly([(380, 210), (1560, 210), (1560, 870), (380, 870)], fill=(246, 240, 226), outline=INK, w=4)
    img = composite(img, pen.result()); img.paste(sepia(ph, 0.8 * (1 - prog(t, 0.6, 2.4))), (410, 230))
    return cam(img, lerp(1.0, 1.08, t / D))

@shot(L1(124))
def E09(t, D):  # travelled with our parents and grandparents — still alive
    T0 = _t0("E09"); a = wt(124, "y sigue") - T0
    if t < a:
        img = cache("namap", na_map).copy(); pen = Pen(); map_overlay(pen, 1.0)
        A_ = MM(*CITY["CDMX"])
        for key in ("LA", "Chicago", "Houston"):
            B_ = MM(*CITY[key]); draw_route(pen, smooth([A_, ((A_[0] + B_[0]) / 2, (A_[1] + B_[1]) / 2 - 120), B_], 10), ease_io(prog(t, 0.2, a - 0.2)), ACCENT, 6, (14, 10), True)
        map_pin(pen, *A_, 1.0)
        return composite(img, pen.result())
    img = paper().copy(); pen = Pen(); glow(pen, 960, 600, 600, 60)
    o = person(pen, "hoy_mama", idle(t, 0, eyes="happy", smile=0.7, armR={"target": (1000, 600), "hand": "open"}, armL={"target": (900, 620), "hand": "open"}), 760, 1060, 700)
    person(pen, "hoy_nina", idle(t, 1, eyes="happy", gaze=(-0.6, -0.5), turn=-0.4), 1200, 1060, 480)
    pen.poly([(820, 520), (1080, 520), (1080, 700), (820, 700)], fill=(246, 240, 226), outline=INK, w=3)
    img = composite(img, pen.result()); img.paste(sepia(family_photo().resize((240, 160)), 0.85), (830, 530))
    return img

@shot(L1(125))
def E10(t, D):  # where is your family from?
    img = paper().copy(); pen = Pen()
    papel_picado(pen, (-40, 50), (W + 40, 50), t, n=15, size=70, sag=40, seed=8)
    text_box(pen, (960, 320), "¿De qué pueblo o ciudad es tu familia?", 52, int(255 * prog(t, 0.2, 0.6)), "palab.ttf")
    text_box(pen, (960, 480), "¿Cómo eran las Navidades en tu casa?", 46, int(255 * prog(t, wt(125, "y cómo") - _t0("E10"), wt(125, "y cómo") - _t0("E10") + 0.4)), "palab.ttf")
    for who, x, h, ph in (("abuela", 560, 520, 0), ("hoy_nina", 1360, 420, 1)):
        person(pen, who, idle(t, ph, smile=0.6), x, 1060, h)
    return composite(img, pen.result())

@shot(L1(126))
def E11(t, D):
    img = paper().copy(); pen = Pen(); comment_cards(pen, t, 0.1, 380, 280, 3)
    text_box(pen, (960, 990), "Escríbelo en los comentarios", 50, 255, "palab.ttf")
    return composite(img, pen.result())

@shot(L1(127))
def E12(t, D):  # share + subscribe
    T0 = _t0("E12"); a = wt(127, "suscríbete") - T0
    img = paper().copy(); pen = Pen()
    papel_picado(pen, (-40, 50), (W + 40, 50), t, n=15, size=70, sag=40, seed=5)
    u = back_out(prog(t, 0.4, 0.8))
    if u > 0:  # share arrow icon
        cx, cy = 560, 560; pen.ellipse(cx, cy, 130 * u, 130 * u, fill=(90, 120, 170), outline=INK, w=5)
        draw_route(pen, [(cx - 60 * u, cy + 40 * u), (cx - 10 * u, cy - 20 * u), (cx + 70 * u, cy - 30 * u)], 1.0, (250, 250, 250), 16 * u, None, True)
        label(pen, (cx, cy + 190), "compártelo", 44, 255, "palab.ttf", INK, 3)
    us = back_out(prog(t, a, a + 0.4))
    if us > 0: sub_button(pen, 1280, 560, 1.2 * us, t > a + 1.2)
    return composite(img, pen.result())

@shot(L1(128))
def E13(t, D):  # next video: the markets of the sixties
    img = Image.new("RGB", (W, H)); pen = Pen(); market(pen, t)
    img = sepia(composite(img, pen.result()), 0.5); pen = Pen()
    text_box(pen, (960, 200), "Próximo video", 56, int(255 * prog(t, 0.2, 0.6)), "palab.ttf")
    text_box(pen, (960, 900), "los mercados de México en los años sesenta", 46, int(255 * prog(t, 0.8, 1.2)), "palab.ttf")
    return composite(img, pen.result())

@shot(L1(129) + 1.2)
def E14(t, D):  # ¡Feliz Navidad!
    img = paper().copy(); pen = Pen()
    papel_picado(pen, (-40, 60), (W + 40, 60), t, n=15, size=86, sag=60, seed=3)
    for x0, ph in ((230, 0), (1690, 1.3)):
        a = math.sin(t * 2.2 + ph) * 10; top = (x0, 150); c = rot((x0, 420), top, a)
        pen.line([top, c], INK, 2); star_7(pen, c[0], c[1] + 70, 120, rot_deg=a, w=3)
    title_ribbon(pen, 960, 520, 1000, prog(t, 0.1, 0.7), 170)
    label(pen, (960, 524), "¡FELIZ NAVIDAD!", 104, int(255 * prog(t, 0.6, 0.9)), "palab.ttf", (160, 40, 40), 0)
    for who, x, h, ph in (("abuela", 600, 420, 0), ("nino", 820, 330, 1), ("nina", 1100, 320, 2), ("mama", 1320, 450, 3)):
        person(pen, who, idle(t, ph, eyes="happy", mouth="laugh", armL=(150, -20, "open") if ph % 2 else (12, 8, "open"), armR=(150, -20, "open")), x, 1050, h)
    img = composite(img, pen.result())
    fo = prog(t, D - 1.0, D)
    if fo > 0: img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), ease_io(fo))
    return img


# ---------------------------------------------------------------- tables
START = {sid: a for sid, a, b, fn in SHOTS}
def _t0(sid): return START[sid]

TOTAL = SHOTS[-1][2]
SC = []
for sid, a, b, fn in SHOTS:
    f0, f1 = round(a * FPS), round(b * FPS)
    SC.append(dict(id=sid, f0=f0, f1=f1, start=f0 / FPS, D=(f1 - f0) / FPS, fn=fn))
for x, y in zip(SC, SC[1:]): assert x["f1"] == y["f0"], (x["id"], y["id"])
TOTAL = SC[-1]["f1"] / FPS
FUN = {s["id"]: s["fn"] for s in SC}


# ---------------------------------------------------------------- audio
SR = OP.SR
def festive(total, beat=0.2):
    """original light arpeggio pattern (I-IV-V-I), music-box timbre"""
    n = int(total * SR); out = np.zeros(n, np.float32)
    prog_ = [("C", "E", "G"), ("F", "A", "C'"), ("G", "B", "D'"), ("C", "E", "G")]
    def pluck(f, at, amp, dec=3.0, length=1.6):
        i = int(at * SR); m = min(int(length * SR), n - i)
        if m <= 0: return
        tt = np.arange(m) / SR
        w = np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt) * np.exp(-tt * 8)
        out[i:i + m] += (w * np.exp(-tt * dec) * amp * np.minimum(1, tt * 400)).astype(np.float32)
    at = 0.5; bar = 0
    melody = ["G'", "E'", "C'", "E'", "F'", "A'", "F'", "C'", "D'", "B", "G'", "F'", "E'", "C'", "G", "C'"]
    while at < total:
        ch = prog_[bar % 4]
        for j, nm in enumerate((ch[0], ch[1], ch[2], ch[1], ch[2] + "'" if "'" not in ch[2] else ch[2], ch[1])):
            pluck(OP.note_hz(nm.replace("''", "'")), at + j * beat, 0.12)
        pluck(OP.note_hz(ch[0] + ","), at, 0.16, 1.4, 2.4)
        for j in range(2):
            pluck(OP.note_hz(melody[(bar * 2 + j) % len(melody)]), at + j * 3 * beat, 0.14, 2.0, 2.0)
        at += 6 * beat; bar += 1
    for dl, g in ((0.029, 0.3), (0.061, 0.2), (0.11, 0.14)):
        k = int(dl * SR); out[k:] += out[:-k] * g
    return out / max(1e-6, np.abs(out).max())

def at_(sid, local=0.0): return START[sid] + local
SFX = [(a, n_, g) for (a, n_, g) in OP.SFX if a < START["SH14"] + 4]
def add(sid, local, name, g=0.4): SFX.append((at_(sid, local), name, g))
def addw(n, word, name, g=0.4, off=0.0): SFX.append((wt(n, word) + off, name, g))
for w_ in ("posada", "piñata", "ponche", "dulces"): addw(15, w_, "scratch", 0.3)
for i in range(5): SFX.append((wt(16, "pero") + i * 0.45 + 0.6, "ting", 0.35))
for w_ in ("tamales", "atole", "camotes", "elotes"): addw(22, w_, "pop", 0.35)
for name, _k in FIGS: addw(31, name.split()[-1], "pop", 0.3)
for name, _k in FRUITS: addw(35, name, "pop", 0.3)
for i in range(7): add("K08", 0.8 + i * 0.22, "tick", 0.35)
addw(46, "se pegaba", "squelch", 0.3)
for i in range(9): add("P01", 0.6 + i * 0.32, "tick", 0.35)
SFX.append((at_("P02"), "synth:crickets:%.2f" % (START["P13"] - START["P02"]), 0.18))
SFX.append((at_("P03"), "synth:sizzle:%.2f" % (START["P04"] - START["P03"]), 0.25))
add("P11", 0.1, "creak", 0.45)
add("P18", 0.4, "boom", 0.35); add("P18", 0.42, "thud", 0.5)
for i in range(8): add("P18", 0.7 + i * 0.12, "tick", 0.25)
add("P19", 0.3, "boing", 0.4)
for i in range(9): add("P23", 0.15 * i, "tick", 0.3)
SFX.append((wt(79, "aplausos"), "synth:claps:2.6", 0.4))
for i in range(3): add("G01", 0.4 + i * 1.1, "ding", 0.35)
for i in range(3): add("G03", 1.35 + i * 0.6, "ding", 0.4)
addw(110, "Inocente", "pop", 0.4); add("D07", 1.2, "boing", 0.4); add("R01", 0.1, "pop", 0.35)
for w_ in ("trompo", "balero", "yoyó", "carrito", "muñeca"): addw(115, w_, "pop", 0.3)
add("E04", 0.95, "click", 0.5); SFX.append((wt(127, "suscríbete") + 1.2, "click", 0.5)); SFX.append((wt(127, "suscríbete") + 1.5, "ding", 0.4))

def synth2(kind, dur):
    n = int(dur * SR); t = np.arange(n) / SR; rng = np.random.default_rng(n % 997)
    ma = lambda x, k: np.convolve(x, np.ones(k) / k, mode="same")
    if kind == "crickets":
        y = np.zeros(n, np.float32)
        for k in range(int(dur * 2.2)):
            i0 = int(rng.uniform(0, max(1, n - SR))); m = int(0.25 * SR); tt = np.arange(m) / SR
            y[i0:i0 + m] += (np.sin(2 * np.pi * 4300 * tt) * (np.sin(2 * np.pi * 30 * tt) > 0) * np.exp(-tt * 6)).astype(np.float32)[: n - i0]
        return y * 0.5
    if kind == "sizzle":
        x = rng.standard_normal(n).astype(np.float32); y = (x - ma(x, 3)) * (0.5 + 0.5 * rng.random(n)) * 0.4
        return (y * np.minimum(1, t * 3) * np.minimum(1, (dur - t) * 3)).astype(np.float32)
    if kind == "claps":
        y = np.zeros(n, np.float32)
        for k in range(int(dur * 14)):
            i0 = int(rng.uniform(0, n - 3000)); y[i0:i0 + 3000] += (rng.standard_normal(3000) * np.exp(-np.arange(3000) / 400)).astype(np.float32)
        return y * 0.3
    return OP.synth(kind, dur)

def _movavg(x, k):
    c = np.cumsum(np.concatenate([[0.0], x.astype(np.float64)])); h = k // 2
    i0 = np.clip(np.arange(len(x)) - h, 0, len(x)); i1 = np.clip(np.arange(len(x)) + h, 0, len(x))
    return ((c[i1] - c[i0]) / np.maximum(1, i1 - i0)).astype(np.float32)

def build_audio(out_wav):
    n = int(TOTAL * SR) + SR
    vo = OP.read_audio(OP.VOICE); v = np.zeros(n, np.float32); v[:min(n, len(vo))] = vo[:n]
    fx = np.zeros(n, np.float32)
    for at, name, g in SFX:
        if name.startswith("synth:"):
            _, kind, d = name.split(":"); a = synth2(kind, float(d))
        else: a = OP.sfx_file(name)
        a = a / max(1e-6, np.abs(a).max()) * g
        i = int(at * SR)
        if i >= n: continue
        m = min(len(a), n - i); fx[i:i + m] += a[:m]
    calm = OP.music_box(TOTAL + 1)[:n]; cm = np.zeros(n, np.float32); cm[:len(calm)] = calm
    fest = festive(START["C01"] - START["P01"] + 2.0); fe = np.zeros(n, np.float32)
    i0 = int(START["P01"] * SR); fe[i0:i0 + len(fest)] = fest[: n - i0]
    tt = np.arange(n) / SR
    wf = np.clip((tt - START["P01"]) / 1.5, 0, 1) * np.clip((START["C01"] - tt) / 1.5, 0, 1)
    mus = cm * (1 - wf) + fe * wf * 0.9
    env = _movavg(np.abs(v), int(0.35 * SR)); duck = 1 - 0.5 * np.clip(env / (env.max() * 0.15), 0, 1)
    fade = np.clip(tt / 1.2, 0, 1) * np.clip((TOTAL - tt) / 2.0, 0, 1)
    mix_ = v + fx * 0.5 + mus * 0.16 * duck * fade
    mix_ = mix_[: int(TOTAL * SR)]
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix_, -1, 1) * 32767).astype(np.int16).tobytes())


# ---------------------------------------------------------------- render
BUILD = os.path.join(HERE, "build_full" + ("" if os.environ.get("CHAR", "C") == "A" else "_" + os.environ.get("CHAR", "C")))

def seg_ok(path, n):
    if not os.path.exists(path) or os.path.getsize(path) < 2000: return False
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    try: return int(r.stdout.strip()) == n
    except ValueError: return False

def render_scene(s):
    out = os.path.join(BUILD, f"seg_{s['id']}.mp4")
    if seg_ok(out, s["f1"] - s["f0"]): return s["id"] + " (kept)"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(s["f1"] - s["f0"]):
        img = paper_grain_overlay(FUN[s["id"]](i / FPS, s["D"]), 5, 0.035)
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait(); return s["id"]

def _set_build(b):
    global BUILD
    BUILD = b

def _render_id(sid): return render_scene(next(x for x in SC if x["id"] == sid))

def main():
    os.makedirs(BUILD, exist_ok=True); os.makedirs(os.path.join(HERE, "qc", "full"), exist_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else "stills"
    if mode == "list":
        for s in SC: print(s["id"], f"{s['start']:.2f}", f"{s['D']:.2f}")
        print(len(SC), f"{TOTAL:.2f}s"); return
    if mode == "stills":
        sel = sys.argv[2] if len(sys.argv) > 2 else ""
        ids = [s["id"] for s in SC if (not sel or s["id"].startswith(tuple(sel.split(","))))]
        def sheet(sid):
            s = next(x for x in SC if x["id"] == sid)
            ims = [FUN[sid](u * s["D"], s["D"]).resize((480, 270), Image.LANCZOS) for u in (0.15, 0.55, 0.92)]
            return ims
        rows = []
        import traceback
        for i in ids:
            try: rows.append(sheet(i))
            except Exception as e:
                print("ERR", i, repr(e)); traceback.print_exc(limit=-2); rows.append([Image.new("RGB", (480, 270), (255, 0, 255))] * 3)
        for k in range(0, len(rows), 8):
            chunk = rows[k:k + 8]; m = Image.new("RGB", (1440, 270 * len(chunk)))
            for j, r in enumerate(chunk):
                for c, im in enumerate(r): m.paste(im, (c * 480, j * 270))
                ImageDraw.Draw(m).text((6, j * 270 + 4), ids[k + j], fill=(255, 0, 0))
            m.save(os.path.join(HERE, "qc", "full", f"sheet_{(sel or 'all').replace(',', '_')}_{k // 8:02d}.png"))
        print("stills ok", len(ids)); return
    if mode == "preview":  # python full.py preview FIRST LAST [--jobs N]
        first, last = sys.argv[2], sys.argv[3]
        ids = [s["id"] for s in SC]; sel = ids[ids.index(first): ids.index(last) + 1]
        PREV = os.path.join(HERE, "build_prev"); os.makedirs(PREV, exist_ok=True); globals()["BUILD"] = PREV
        jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 4
        with Pool(jobs, initializer=_set_build, initargs=(PREV,)) as pool:
            for sid in pool.imap_unordered(_render_id, sel): print("done", sid, flush=True)
        lst = os.path.join(PREV, "segs.txt")
        with open(lst, "w") as f:
            for i in sel: f.write(f"file 'seg_{i}.mp4'" + chr(10))
        wav = os.path.join(PREV, "mix_raw.wav"); build_audio(wav)
        a0 = next(s for s in SC if s["id"] == first)["start"]; a1 = next(s for s in SC if s["id"] == last)["start"] + next(s for s in SC if s["id"] == last)["D"]
        out = os.path.join(EP, "11_EXPORT", f"EP005_preview_{first}-{last}.mp4")
        CH = "acompressor=threshold=0.25:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.8:level=false"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-ss", f"{a0:.3f}", "-t", f"{a1 - a0:.3f}", "-i", wav,
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", CH + ",afade=t=in:d=0.4,afade=t=out:st=%.3f:d=0.6" % (a1 - a0 - 0.6),
                        "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-shortest", out], check=True)
        print("PREVIEW", out, f"{a1 - a0:.2f}s"); return
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 7
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    todo = [s["id"] for s in sorted(SC, key=lambda s: -(s["f1"] - s["f0"])) if (not only or s["id"] in only)]
    if "--skip-done" in sys.argv:
        todo = [i for i in todo if not os.path.exists(os.path.join(BUILD, f"seg_{i}.mp4")) or os.path.getsize(os.path.join(BUILD, f"seg_{i}.mp4")) < 1000]
    if todo:
        with Pool(jobs) as pool:
            for sid in pool.imap_unordered(_render_id, todo): print("done", sid, flush=True)
    if only and "--final" not in sys.argv: return
    lst = os.path.join(BUILD, "segs.txt")
    with open(lst, "w") as f:
        for s in SC: f.write(f"file 'seg_{s['id']}.mp4'\n")
    wav = os.path.join(BUILD, "mix_raw.wav"); build_audio(wav)
    out = os.path.join(EP, "11_EXPORT", "EP005_navidad_1955_v01.mp4" if os.environ.get("CHAR", "C") == "A" else "EP005_navidad_1955_v03_estiloC.mp4")
    CH = "acompressor=threshold=0.25:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.8:level=false"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", CH, "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-shortest", out], check=True)
    print("FINAL", out, f"{TOTAL:.2f}s")

if __name__ == "__main__":
    main()
