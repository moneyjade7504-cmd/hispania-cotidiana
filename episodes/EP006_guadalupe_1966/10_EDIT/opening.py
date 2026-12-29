# -*- coding: utf-8 -*-
"""EP006 «La Villa, 1966» — opening 0:00–1:25 (script lines 1–15), all code-drawn, style C.
    python opening.py stills [SH01,SH02]   -> qc/op_*.png
    python opening.py render [--jobs N] [--only SH01,...]
"""
import os, sys, json, math, random, subprocess, wave
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from guadalupe import *
from people import draw_people
from places2 import vgrad, clock, notes
import polish as PL

EP = os.path.dirname(HERE)
FPS = 24
SFXDIR = r"D:\claude\episodes\EP001_pilot_constantinopla_1min\audio\sfx"
VOICE = os.path.join(EP, "02_VOICEOVER", "voice.mp3")
TL = {d["line"]: d for d in json.load(open(os.path.join(EP, "02_VOICEOVER", "timings.json"), encoding="utf-8"))["lines"]}

def wt(n, word, occ=1):
    d = TL[n]; txt = d["text"]; i = -1
    for _ in range(occ): i = txt.find(word, i + 1)
    if i < 0: raise KeyError((n, word))
    return d["voStart"] + (d["voEnd"] - d["voStart"]) * i / max(1, len(txt))
def L0(n): return TL[n]["start"]

def person(pen, who, P, x, g, h, light=None): return PL.draw_pro(pen, who, P, x, g, h, light)

CAST["papa_nh"] = dict(CAST["papa"]); CAST["papa_nh"].update(hat=None)
NIGHT_L = ((60, 70, 130), 0.28)

_C = {}
def cache(key, fn):
    if key not in _C: _C[key] = fn()
    return _C[key]

def cam(img, z, fx=0.5, fy=0.5):
    if abs(z - 1) < 1e-4: return img
    w, h = W / z, H / z
    x0 = clamp(fx * W - w / 2, 0, W - w); y0 = clamp(fy * H - h / 2, 0, H - h)
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))

def paper(): return cache("paper", lambda: parchment(seed=41))
def plaster(): return cache("plaster", lambda: Image.blend(parchment(seed=9), Image.new("RGB", (W, H), (200, 182, 156)), 0.45))

def text_box(pen, xy, s, size=50, alpha=255, fname="georgiab.ttf", col=(250, 244, 230), box=(40, 32, 28)):
    if alpha <= 0 or size < 4: return
    f = font(fname, size); bb = pen.d.textbbox((0, 0), s, font=f); tw, th = (bb[2] - bb[0]) / SS, (bb[3] - bb[1]) / SS
    x, y = xy
    bb2 = [(x - tw / 2 - 34) * SS, (y - th / 2 - 22) * SS, (x + tw / 2 + 34) * SS, (y + th / 2 + 26) * SS]
    pen._blend([(bb2[0], bb2[1]), (bb2[2], bb2[3])], lambda d, ox, oy: d.rounded_rectangle([bb2[0] + ox, bb2[1] + oy, bb2[2] + ox, bb2[3] + oy], radius=int(18 * SS), fill=box + (int(alpha * 0.86),)))
    pen.text((x, y + 2), s, f, fill=col, alpha=alpha)

def callout(pen, t, at, anchor, lab, text, size=52, box=(110, 52, 40)):
    u = prog(t, at, at + 0.35)
    if u <= 0: return
    sc = back_out(u)
    pen.line([anchor, (lerp(anchor[0], lab[0], ease_out(u)), lerp(anchor[1], lab[1], ease_out(u)))], INK, 3)
    pen.ellipse(anchor[0], anchor[1], 7, 7, fill=INK, outline=None, w=0)
    text_box(pen, lab, text, int(size * sc), int(255 * clamp(u * 2)), "palab.ttf", (250, 244, 230), box)

def blink(t, offs=0.0, every=3.3): return ((t + offs) % every) < 0.12

def walk_pose(t, speed=5.0, phase=0.0, **k):
    k.pop("eyes", None) if k.get("eyes") == "open" else None
    return PL.walk2(t, speed, phase, **k)

def fade_in(img, t, d=0.35, col=(0, 0, 0)):
    u = prog(t, 0, d)
    return img if u >= 1 else Image.blend(Image.new("RGB", (W, H), col), img, ease_io(u))


# ---------------------------------------------------------------- composite actors
def papa_carry(img, t, x, g, h, light=None, walk=True, kid_pose=None, sing=False, smile=0.5):
    """papá (no hat) with the little Juan Diego sitting on his right shoulder, next to his head. returns (img, outs)"""
    ph = t * 4.2; a = math.sin(ph) if walk else 0
    bob = abs(math.cos(ph)) * 5 if walk else 0
    k = h / 100.0; kh = h * 0.56
    sx, sy = x + 21 * k, g - (100 - 45.5) * k - bob          # the seat: papá's right shoulder
    kg = sy + (100 - 71) * kh / 100
    kp = pose(legL=(-38, -78), legR=(30, 84), noshadow=True, armL={"target": (x + 9 * k, g - 62 * k - bob), "hand": "open"}, armR=(150, 40, "open"),
              smile=0.75, eyes="closed" if blink(t, 0.7) else "open", tilt=math.sin(t * 2.1) * 3 - 4, t=t, turn=-0.15, gaze=(-0.3, 0), sparkle=1.0,
              bob=abs(math.sin(t * 4.2)) * 2,
              mouth=(("sing" if int(t * 3.4) % 2 else "sing2") if sing else "smile_open"))
    if kid_pose: kp.update(kid_pose)
    penK = Pen(); ko = person(penK, "jd", kp, sx + math.sin(ph) * 1.5, kg, kh, light)
    knee = ((ko["footR"][0] + sx) / 2 + 6, (ko["footR"][1] + sy) / 2)
    penP = Pen()
    pp = pose(legL=(16 * a, 8 + 14 * max(0, -a)), legR=(-16 * a, 8 + 14 * max(0, a)), bob=bob, smile=smile, t=t,
              armR={"target": knee, "hand": "fist"}, armL=(14 + 10 * a, 10, "open"),
              eyes="closed" if blink(t, 1.9) else "open", gaze=(0.5, -0.4), tilt=math.cos(ph) * 2 + 3, mouth=(("sing" if int(t * 3.2 + 1) % 2 else "sing2") if sing else "grin"))
    po = person(penP, "papa_nh", pp, x, g, h, light)
    img = composite(img, penP.result()); img = composite(img, penK.result())
    pen2 = Pen(); skin = mix(CAST["papa"]["skin"], light[0], light[1]) if light else CAST["papa"]["skin"]
    hh = po["handR"]; pen2.ellipse(hh[0], hh[1], h * 0.036, h * 0.03, fill=skin, outline=INK, w=3)
    img = composite(img, pen2.result())
    return img, dict(kid=ko, papa=po)


def back_walker(pen, x, by, h, t, kind, phase=0.0, light=None, carry_glow=False):
    """small family members seen from behind, walking away (for wide shots)"""
    k = h / 100; ph = t * 4.5 + phase; a = math.sin(ph); bob = abs(math.cos(ph)) * 1.6 * k
    def tn(c): return mix(c, light[0], light[1]) if light else c
    lw = max(1.5, 2.6 * k / 3)
    y = by - bob
    pen.ellipse(x, by + 1 * k, 16 * k, 3 * k, fill=(10, 10, 20, 70), outline=None, w=0)
    for s in (-1, 1):  # legs
        sw = a * s * 4 * k
        pen.poly(limb([(x + s * 5 * k, y - 32 * k), (x + s * 5 * k + sw * 0.5, y - 16 * k), (x + s * 5 * k + sw, y - 1 * k)], [4.6 * k, 4 * k, 3.4 * k]),
                 fill=tn((60, 54, 52) if kind != "mama" else (110, 40, 46)), outline=INK, w=lw)
    if kind in ("abuela", "mama"):
        sk = tn((44, 40, 46) if kind == "abuela" else (110, 40, 46))
        pen.poly(smooth([(x - 11 * k, y - 62 * k), (x + 11 * k, y - 62 * k), (x + 17 * k, y - 6 * k), (x - 17 * k, y - 6 * k)], 3), fill=sk, outline=INK, w=lw)
    else:
        pen.poly(smooth([(x - 11 * k, y - 62 * k), (x + 11 * k, y - 62 * k), (x + 12 * k, y - 30 * k), (x - 12 * k, y - 30 * k)], 3), fill=tn((60, 54, 52)), outline=INK, w=lw)
    top = {"abuela": (78, 82, 104), "mama": (70, 100, 140), "papa": (238, 232, 216)}[kind]
    pen.poly(smooth([(x - 13 * k, y - 90 * k), (x + 13 * k, y - 90 * k), (x + 15 * k, y - 56 * k), (x - 15 * k, y - 56 * k)], 3), fill=tn(top), outline=INK, w=lw)
    for s in (-1, 1):  # arms
        sw = -a * s * 3 * k
        if kind == "papa": pen.poly(limb([(x + s * 13 * k, y - 88 * k), (x + s * 16 * k, y - 104 * k), (x + s * 10 * k, y - 116 * k)], [3.4 * k, 3 * k, 2.6 * k]), fill=tn(top), outline=INK, w=lw)
        else: pen.poly(limb([(x + s * 13 * k, y - 86 * k), (x + s * 15 * k + sw, y - 72 * k), (x + s * 14 * k + sw, y - 60 * k)], [3.4 * k, 3 * k, 2.6 * k]), fill=tn(top), outline=INK, w=lw)
    hcol = tn((36, 30, 28))
    if kind == "abuela":
        pen.poly(smooth([(x - 15 * k, y - 70 * k), (x - 14 * k, y - 104 * k), (x, y - 118 * k), (x + 14 * k, y - 104 * k), (x + 15 * k, y - 70 * k)], 4), fill=tn((78, 82, 104)), outline=INK, w=lw)
        ramo(pen, x + 16 * k, y - 66 * k, 0.17 * k, t, "mix", 3, sway=False)
    else:
        pen.ellipse(x, y - 104 * k, 13 * k, 14 * k, fill=hcol, outline=INK, w=lw)
    if kind == "mama":
        for s in (-1, 1): pen.line([(x + s * 10 * k, y - 100 * k), (x + s * 11 * k, y - 80 * k)], hcol, 4 * k)
        if carry_glow: warm_glow(pen, x + 12 * k, y - 70 * k, 30 * k, 90)
    if kind == "papa":  # the little Juan Diego on the shoulders
        cy = y - 118 * k
        pen.poly(smooth([(x - 9 * k, cy - 2 * k), (x + 9 * k, cy - 2 * k), (x + 12 * k, cy + 22 * k), (x - 12 * k, cy + 22 * k)], 3), fill=tn(AGAVE), outline=INK, w=lw)
        mini_virgen(pen, x, cy + 10 * k, 0.03 * k)
        pen.ellipse(x, cy - 10 * k, 10 * k, 10 * k, fill=hcol, outline=INK, w=lw)
        pen.poly(ell(x, cy - 16 * k, 17 * k, 3.6 * k), fill=tn((236, 222, 186)), outline=INK, w=lw)
        pen.poly(smooth([(x - 8 * k, cy - 16 * k), (x - 7 * k, cy - 25 * k), (x + 7 * k, cy - 25 * k), (x + 8 * k, cy - 16 * k)], 3), fill=tn((236, 222, 186)), outline=INK, w=lw)


# ---------------------------------------------------------------- shots
def SH01(t, D):  # tear-off calendar: 11 de diciembre de 1966, night
    img = plaster().copy(); pen = Pen()
    vgrad(pen, 0, H, (60, 58, 86), (90, 80, 100), 8)
    warm_glow(pen, 560, 820, 420, 70)
    virgen(pen, 560, 470, 0.66, glow_=0.0)
    pen.poly([(280, 960), (840, 960), (840, 995), (280, 995)], fill=(110, 76, 50), outline=INK, w=4)
    veladora(pen, 440, 960, 1.5, t, seed=1); veladora(pen, 600, 960, 1.5, t, seed=2)
    ramo(pen, 760, 960, 1.0, t, "rosas", 2)
    u = prog(t, 0.3, 0.8)
    tear_calendar(pen, 1340, 500, 11, "diciembre", 1966, 1.15)
    ud = prog(t, 1.4, 1.8)
    if ud > 0: date_stamp(pen, 1340, 960, "CIUDAD DE MÉXICO · 1966", lerp(1.25, 1.0, ease_out(ud)), int(255 * clamp(ud * 3)), 40)
    img = composite(img, pen.result())
    return fade_in(cam(img, lerp(1.0, 1.06, ease_io(t / D)), 0.55, 0.5), t, 0.5)


def SH02(t, D):  # "faltan pocos minutos para las doce"
    img = plaster().copy(); pen = Pen()
    vgrad(pen, 0, H, (54, 52, 80), (84, 76, 96), 8)
    mm = 54 + int(prog(t, 0.4, D) * 3.2)
    clock(pen, 960, 520, 330, 11, mm)
    pen.line([(960, 520 + 350), (960, 1080)], (70, 50, 36), 14)
    sec = (t * 1.0) % 1
    a = math.radians(sec * 360); pen.line([(960, 520), (960 + math.sin(a) * 300, 520 - math.cos(a) * 300)], (170, 40, 40), 3)
    text_box(pen, (960, 110), "11:5" + str(min(9, mm - 50)) + " p.m.", 58, int(255 * prog(t, 0.2, 0.5)), "georgiab.ttf")
    img = composite(img, pen.result())
    return cam(img, lerp(1.0, 1.1, ease_io(t / D)), 0.5, 0.48)


def calzada_bg(t, z=1.0):
    def make():
        img = Image.new("RGB", (W, H)); pen = Pen(); calzada(pen, 0.0, "night"); return composite(img, pen.result())
    return cache("calzada", make).copy()

def SH03(t, D):  # wide: the Calzada de los Misterios, a family walking toward the Villa
    img = calzada_bg(t); pen = Pen()
    night_sky_twinkle(pen, t)
    u = t / (D + 4)
    for i, (kind, X) in enumerate((("abuela", -0.9), ("papa", 0.1), ("mama", 1.0))):
        z = 4.3 + u * 2.4 + (0.6 if kind == "abuela" else 0)
        x, y, kk = cz(X, z)
        back_walker(pen, x, y, kk * 1.25, t, kind, i * 1.3, NIGHT_L, carry_glow=True)
    ul = prog(t, 0.6, 1.0)
    if ul > 0: text_box(pen, (960, 250), "Calzada de los Misterios", int(54 * back_out(ul)), int(255 * clamp(ul * 2)), "palab.ttf", (250, 240, 214), (30, 30, 50))
    img = composite(img, pen.result())
    return cam(img, lerp(1.06, 1.14, ease_io(t / D)), 0.5, 0.56)

def night_sky_twinkle(pen, t):
    rnd = random.Random(7)
    for i in range(14):
        x, y = rnd.uniform(0, W), rnd.uniform(0, 380)
        a = int(200 * max(0, math.sin(t * rnd.uniform(1.5, 3) + i)))
        if a > 20: pen.ellipse(x, y, 2.4, 2.4, fill=(255, 250, 230, a), outline=None, w=0)


def close_bg(t, z=7.0):
    """closer night calzada: a monument and a lamp behind the characters"""
    def make():
        img = Image.new("RGB", (W, H)); pen = Pen(); night_sky(pen, 0, horizon=HOR + 20, moon=(1650, 150))
        pen.poly([(0, HOR + 14), (W, HOR + 14), (W, H), (0, H)], fill=(58, 56, 72), outline=None)
        pen.poly([(-400, H), (W + 400, H), (VPX + 140, HOR + 14), (VPX - 140, HOR + 14)], fill=(84, 80, 92), outline=None)
        for j in range(8):
            yy = HOR + 14 + (H - HOR) * (j / 8) ** 1.7; pen.line([(0, yy), (W, yy)], (74, 70, 84), 2)
        basilica(pen, VPX, HOR + 14, 0.2, "night", 1.0)
        for X, z in ((-9, 40), (9, 30), (-10, 22), (10.5, 16)):
            x_, y_, k_ = cz(X, z); tree(pen, x_, y_, k_ / 170, "night", seed=z)
        rnd = random.Random(9)
        for i in range(10):
            z = rnd.uniform(14, 40); x_, y_, k_ = cz(rnd.uniform(-2.5, 2.5), z); tiny_walker(pen, x_, y_, k_ * 1.6, "night", i)
        papel_picado(pen, (-40, 140), (W + 40, 140), 0.0, n=14, size=70, sag=60, seed=21, light=((40, 46, 90), 0.4))
        monumento(pen, 300, 880, 1.25, "night", "IV", worn=0.7)
        farola(pen, 1600, 860, 1.2, "night")
        return composite(img, pen.result())
    return cache("close_bg", make).copy()


def SH04(t, D):  # la abuela va adelante, con su rebozo y un ramo de flores
    img = close_bg(t); pen = Pen()
    x, g, h = 900, 1040, 640
    o = person(pen, "abuela_g", walk_pose(t, 4.0, eyes="closed" if blink(t, 0.4) else "open", smile=0.45, gaze=(0.2, -0.2),
                                        armL=(14, 10, "open"), armR={"target": (x + 70, g - h * 0.43), "hand": "fist"}), x, g, h, NIGHT_L)
    hx, hy = o["handR"]
    ramo(pen, hx + 6, hy + 110, 1.05, t, "mix", 4)
    pen.ellipse(hx, hy, 18, 15, fill=mix(CAST["abuela"]["skin"], NIGHT_L[0], NIGHT_L[1]), outline=INK, w=3)
    tg = L0(3) + t
    callout(pen, tg, wt(3, "rebozo"), (x - 120, g - h * 0.86), (470, 250), "rebozo")
    callout(pen, tg, wt(3, "ramo"), (hx + 60, hy - 120), (1420, 250), "ramo de flores")
    img = composite(img, pen.result())
    return cam(img, lerp(1.0, 1.06, ease_io(t / D)), 0.5, 0.55)


def SH05(t, D):  # el papá carga en hombros a un niño vestido de Juan Diego … bigote pintado
    tg = L0(4) + t
    img = close_bg(t)
    bu = prog(tg, wt(4, "bigote") - 0.2, wt(4, "bigote") + 0.3)
    img, o = papa_carry(img, t, 960, 1110, 560, NIGHT_L, kid_pose=dict(emote="sparkle", emote_u=bu) if bu > 0 else None)
    pen = Pen()
    k = o["kid"]
    callout(pen, tg, wt(4, "Juan Diego") + 0.1, (k["head"][0] + 150, k["head"][1] - 40), (1480, 200), "Juan Diego")
    callout(pen, tg, wt(4, "ayate"), (k["head"][0] - 150, k["head"][1] + 180), (420, 420), "ayate")
    img = composite(img, pen.result())
    bz = ease_io(prog(tg, wt(4, "bigote") - 0.1, wt(4, "bigote") + 0.6))
    mx, my = k["mouth"]
    img = cam(img, lerp(1.02, 2.6, bz), lerp(0.5, mx / W, bz), lerp(0.5, my / H, bz))
    if bz > 0.6:
        pen2 = Pen(); callout(pen2, tg, wt(4, "bigote") + 0.45, (1010, 560), (1380, 840), "bigote pintado"); img = composite(img, pen2.result())
    return img


def SH06(t, D):  # la mamá cuida una veladora para que el viento no la apague
    tg = L0(5) + t
    img = close_bg(t); pen = Pen()
    x, g, h = 960, 1180, 700
    vx, vy = x + 40, g - h * 0.36
    g_ = prog(tg, wt(5, "viento") - 0.3, wt(5, "viento") + 0.8); worried = 0.05 < g_ < 0.95; relief = g_ >= 0.95
    o = person(pen, "mama", walk_pose(t, 3.2, smile=0.6 if relief else 0.35, gaze=(0.3, 0.6), tilt=-4,
                                    brow_shape="concerned" if worried else "neutral", brows=0.6 if worried else 0.0, mouth="awe" if worried else "X",
                                    sweat=1.0 if worried else 0.0, emote="sparkle" if relief else None, emote_u=prog(tg, wt(5, "viento") + 0.8, wt(5, "viento") + 1.1),
                                    armR={"target": (vx + 6, vy + 10), "hand": "fist"}, armL={"target": (vx - 70, vy - 130), "hand": "open"}), x, g, h, NIGHT_L)
    gust = prog(tg, wt(5, "viento") - 0.3, wt(5, "viento") + 0.8)
    for j in range(4):  # wind lines
        if gust <= 0: break
        yy = 300 + j * 90; xx = lerp(-200, 900, (gust + j * 0.12) % 1.2)
        pen.line(smooth([(xx, yy), (xx + 120, yy - 12), (xx + 240, yy + 6), (xx + 300, yy - 20)], 5), (220, 226, 240, int(180 * (1 - gust))), 5)
    lean = math.sin(gust * math.pi) * 0.6
    veladora(pen, vx, vy + 70, 1.7, t + lean * 0.5, seed=3)
    pen.ellipse(o["handR"][0], o["handR"][1], 20, 17, fill=mix(CAST["mama"]["skin"], NIGHT_L[0], NIGHT_L[1]), outline=INK, w=3)
    callout(pen, tg, wt(5, "veladora"), (vx + 40, vy - 40), (1450, 300), "veladora")
    img = composite(img, pen.result())
    return cam(img, lerp(1.0, 1.08, ease_io(t / D)), 0.52, 0.45)


def atrio_bg(t, crowd_rows=3, lit=1.0):
    img = Image.new("RGB", (W, H)); pen = Pen(); night_sky(pen, t, horizon=900, moon=(1660, 140)); atrio_ground(pen, 840)
    basilica(pen, 960, 840, 0.86, "night", lit, t=t)
    for y_, sd in ((300, 11), (180, 12)):
        papel_picado(pen, (-40, y_), (W + 40, y_), t, n=16, size=60, sag=50, seed=sd, light=((40, 46, 90), 0.4))
    PL.fog(pen, t, 860, alpha=30, seed=4, h=60)
    return img, pen

def SH07(t, D):  # cuando llegan al atrio, ya no cabe nadie
    img, pen = atrio_bg(t)
    crowd_back(pen, t, 880, 15, 0.8, seed=11, light=NIGHT_L, candles=0.35)
    crowd_back(pen, t, 960, 12, 1.0, seed=12, light=NIGHT_L, candles=0.3)
    crowd_back(pen, t, 1060, 9, 1.3, seed=13, light=NIGHT_L, candles=0.25)
    u = ease_out(prog(t, 0.0, 1.6))
    for i, (kind, dx) in enumerate((("abuela", -120), ("papa", 0), ("mama", 120))):
        back_walker(pen, 960 + dx, lerp(1300, 1190, u), 380, t * (1 - u * 0.8), kind, i, NIGHT_L, True)
    img = composite(img, pen.result())
    return cam(img, lerp(1.12, 1.04, ease_io(t / D)), 0.5, 0.6)


def SH08(t, D):  # miles de personas esperan en silencio, mirando la vieja Basílica
    img, pen = atrio_bg(t)
    for r, (y, n, s) in enumerate(((860, 22, 0.45), (900, 19, 0.6), (950, 16, 0.8), (1020, 12, 1.05), (1110, 9, 1.35))):
        crowd_back(pen, t, y, n, s, seed=20 + r, light=NIGHT_L, candles=0.3, sway=0.4)
    img = composite(img, pen.result())
    tg = L0(7) + t
    p2 = Pen(); ul = prog(tg, wt(7, "Basílica") - 0.2, wt(7, "Basílica") + 0.2)
    if ul > 0: text_box(p2, (960, 90), "la Antigua Basílica de Guadalupe", int(50 * back_out(ul)), int(255 * clamp(ul * 2)), "palab.ttf", (250, 240, 214), (30, 30, 50))
    img = composite(img, p2.result())
    return cam(img, lerp(1.0, 1.1, ease_io(t / D)), 0.5, 0.45)


def SH09(t, D):  # the clock strikes midnight
    tg = L0(8) + t
    img = Image.new("RGB", (W, H)); pen = Pen(); night_sky(pen, t, horizon=H, moon=None)
    hit = wt(8, "medianoche")
    mm = 59 if tg < hit - 0.15 else 0
    hh = 11 if mm else 12
    ch = prog(tg, hit, hit + 1.2)
    clock(pen, 960, 540, 340, hh, mm, ch if ch < 1 else 0)
    if mm == 0:
        text_box(pen, (960, 980), "12:00 · 12 de diciembre", int(56 * back_out(prog(tg, hit, hit + 0.35))), 255, "georgiab.ttf", (250, 240, 214), (120, 40, 40))
    img = composite(img, pen.result())
    return cam(img, lerp(1.08, 1.0, ease_out(prog(tg, hit, hit + 0.4))) if mm == 0 else 1.08, 0.5, 0.5)


def SH10(t, D):  # una sola voz: everybody sings las mañanitas
    tg = T0("SH10") + t
    img, pen = atrio_bg(t)
    crowd_back(pen, t, 880, 18, 0.6, seed=31, light=NIGHT_L, candles=0.4, sing=1)
    crowd_back(pen, t, 960, 14, 0.85, seed=32, light=NIGHT_L, candles=0.35, sing=1)
    img = composite(img, pen.result())
    # family in front, facing us, singing
    pen = Pen()
    warm_glow(pen, 960, 900, 600, 50)
    sing = lambda i: ("sing" if int(t * 3.2 + i) % 2 else "sing2")
    o = person(pen, "abuela_g", pose(mouth=sing(0), eyes="open", sparkle=1.0, tears=0.8, brow_shape="sad", gaze=(0.2, -0.6), smile=0.5, bob=abs(math.sin(t * 2)) * 2, armL={"target": (500, 935), "hand": "open"}, armR={"target": (540, 935), "hand": "open"},
                                    tilt=math.sin(t * 1.5) * 2, t=t), 520, 1180, 560, NIGHT_L)
    o2 = person(pen, "mama", pose(mouth=sing(1), eyes="closed" if (t % 3) > 1.2 else "open", smile=0.5, sparkle=0.8, bob=abs(math.sin(t * 2 + 1)) * 2, armR={"target": (1420, 820), "hand": "fist"}, gaze=(0, -0.6),
                                 tilt=math.sin(t * 1.4 + 1) * 2, t=t), 1400, 1200, 600, NIGHT_L)
    veladora(pen, o2["handR"][0], o2["handR"][1] + 50, 1.3, t, seed=5)
    img = composite(img, pen.result())
    img, _ = papa_carry(img, t, 960, 1220, 600, NIGHT_L, walk=False, sing=True, kid_pose=dict(eyes="open", gaze=(0, -0.5)))
    pen = Pen()
    if t > 0.4: notes(pen, 960, 420, t, 7, 760, (250, 240, 214), 2)
    ul = prog(tg, wt(8, "mañanitas") - 0.2, wt(8, "mañanitas") + 0.2)
    if ul > 0: text_box(pen, (960, 110), "¡Las mañanitas a la Virgen!", int(60 * back_out(ul)), int(255 * clamp(ul * 2)), "palab.ttf", (250, 240, 214), (140, 40, 50))
    img = composite(img, pen.result())
    return cam(img, lerp(1.0, 1.06, ease_io(t / D)), 0.5, 0.6)


def picado_row(pen, y, t, sag=50, seed=3, size=80):
    papel_picado(pen, (-40, y), (W + 40, y), t, n=15, size=size, sag=sag, seed=seed)

def SH11(t, D):  # title — la noche más importante del año
    img = paper().copy(); pen = Pen()
    picado_row(pen, 60, t, 60, 4, 86)
    for x0, ph in ((250, 0), (1670, 1.3)):
        rr = ramo(pen, x0, 980 + math.sin(t * 1.5 + ph) * 4, 1.3, t, "rosas", 5 + int(ph))
    title_ribbon(pen, 960, 520, 1100, prog(t, 0.1, 0.75), 170)
    label(pen, (960, 524), "LA VILLA, 1966", 100, int(255 * prog(t, 0.7, 0.95)), "palab.ttf", INK, 0)
    label(pen, (960, 690), "la noche de las mañanitas a la Virgen", 42, int(255 * prog(t, 1.1, 1.4)), "palai.ttf", INK_SOFT, 0)
    img = composite(img, pen.result())
    return cam(img, lerp(1.0, 1.04, ease_io(t / D)))


def SH12(t, D):  # la noche de cumplir promesas y de dar gracias
    img = Image.new("RGB", (W, H)); pen = Pen()
    vgrad(pen, 0, H, (64, 50, 60), (110, 80, 70), 8)
    warm_glow(pen, 960, 520, 700, 70)
    virgen(pen, 960, 430, 0.7, glow_=0.6)
    pen.poly([(380, 830), (1540, 830), (1540, 870), (380, 870)], fill=(120, 80, 54), outline=INK, w=4)
    for i, x in enumerate((520, 640, 1280, 1400)): veladora(pen, x, 830, 1.2, t, seed=i)
    ramo(pen, 760, 830, 0.95, t, "rosas", 7); ramo(pen, 1160, 830, 0.95, t, "nardos", 8)
    o = person(pen, "abuela_g", pose(eyes="closed", smile=0.45, brow_shape="sad", tears=0.5, bob=math.sin(t * 1.5) * 1.5, armL={"target": (680, 1015), "hand": "open"}, armR={"target": (720, 1015), "hand": "open"},
                                    gaze=(0.6, -0.6), tilt=-3, mouth="X", t=t), 700, 1250, 520, ((120, 70, 40), 0.12))
    img = composite(img, pen.result())
    tg = L0(10) + t; p2 = Pen()
    for i, (w_, at, x) in enumerate((("promesas", wt(10, "promesas"), 1360), ("gracias", wt(10, "gracias"), 1560))):
        u = prog(tg, at - 0.1, at + 0.25)
        if u > 0: text_box(p2, (x, 1000 - i * 0), w_, int(50 * back_out(u)), int(255 * clamp(u * 2)), "palai.ttf", (250, 240, 214), (110, 52, 40))
    img = composite(img, p2.result())
    return cam(img, lerp(1.0, 1.08, ease_io(t / D)), 0.5, 0.5)


def SH13(t, D):  # casi nadie sabía … frente a esa misma imagen
    img = Image.new("RGB", (W, H)); pen = Pen()
    vgrad(pen, 0, H, (40, 36, 52), (80, 64, 70), 8)
    warm_glow(pen, 960, 500, 640, 60)
    virgen(pen, 960, 500, 0.9, glow_=0.4)
    crowd_back(pen, t, 1060, 10, 1.3, seed=41, light=NIGHT_L, candles=0.3, sway=0.3)
    img = composite(img, pen.result())
    return cam(img, lerp(1.0, 1.12, ease_io(t / D)), 0.5, 0.42)


def SH14(t, D):  # 45 years earlier: flowers… with a bomb (sepia flashback)
    tg = T0("SH14") + t
    hit = wt(11, "bomba") + 0.05
    img = paper().copy(); pen = Pen()
    vgrad(pen, 0, H, (120, 96, 70), (160, 130, 96), 8)
    pen.poly([(0, 800), (W, 800), (W, H), (0, H)], fill=(130, 100, 72), outline=INK, w=4)
    for j in range(3): pen.poly([(300 + j * 40, 800 - j * 50), (1620 - j * 40, 800 - j * 50), (1620 - j * 40, 760 - j * 50), (300 + j * 40, 760 - j * 50)], fill=(170, 140, 104), outline=INK, w=3)
    virgen(pen, 960, 330, 0.48, glow_=0)
    for x in (560, 1360): pen.line([(x, 650), (x, 520)], (150, 120, 70), 10); candle(pen, x, 520, 1.4, t, seed=int(x))
    reveal = ease_io(prog(tg, hit - 2.4, hit - 1.4))
    ramo(pen, 960, 780, 1.7, t * 0.3, "mix", 9, sway=False)
    if reveal > 0:  # x-ray look into the bouquet
        r = 170 * reveal
        pen.ellipse(960, 560, r, r, fill=(240, 232, 210), outline=INK, w=4)
        if reveal > 0.6: dinamita(pen, 960, 590, 1.0, t, spark=tg > hit - 1.0)
    img = composite(img, pen.result())
    ud = prog(t, 0.2, 0.6)
    if ud > 0:
        p2 = Pen(); date_stamp(p2, 1580, 140, "1921", lerp(1.3, 1.0, ease_out(ud)), int(255 * clamp(ud * 3)), 70); img = composite(img, p2.result())
    img = sepia(img, 0.75)
    fl = prog(tg, hit, hit + 0.12) - prog(tg, hit + 0.25, hit + 0.9)
    if fl > 0: img = Image.blend(img, Image.new("RGB", (W, H), (255, 250, 236)), clamp(fl))
    shake = 14 * max(0, 1 - prog(tg, hit, hit + 0.6)) if tg > hit else 0
    return cam(img, 1.06 + 0.04 * ease_io(t / D), 0.5 + math.sin(t * 70) * shake / W, 0.5 + math.cos(t * 63) * shake / H)


def SH15(t, D):  # esa historia te la vamos a contar más adelante
    img = paper().copy(); pen = Pen()
    ramo(pen, 720, 1010, 2.3, t, "mix", 9)
    question_mark(pen, 1240, 420, 2.4 + 0.06 * math.sin(t * 4), ACCENT)
    u = prog(t, 0.6, 1.0)
    if u > 0:
        title_ribbon(pen, 1260, 800, 640, u, 120)
        label(pen, (1260, 802), "más adelante…", 60, int(255 * prog(t, 0.9, 1.1)), "palai.ttf", INK, 0)
    img = composite(img, pen.result())
    return img


def SH16(t, D):  # si en tu familia también se celebraba el 12 de diciembre
    img = plaster().copy(); pen = Pen()
    tg = L0(13) + t
    f = prog(tg, wt(13, "12 de") - 0.6, wt(13, "12 de") + 0.1)
    picado_row(pen, 40, t, 40, 6, 70)
    tear_calendar(pen, 960, 600, 11, "diciembre", 1966, 1.3, f, nxt=(12, "diciembre", 1966))
    img = composite(img, pen.result())
    return cam(img, lerp(1.0, 1.05, ease_io(t / D)), 0.5, 0.52)


def SH17(t, D):  # si alguna vez te vistieron de Juan Diego o de Marías
    tg = T0("SH17") + t
    img = paper().copy(); pen = Pen()
    picado_row(pen, 40, t, 40, 8, 70)
    u1 = back_out(prog(t, 0.15, 0.55)); u2 = back_out(prog(tg, wt(13, "Marías") - 0.3, wt(13, "Marías") + 0.1))
    if u1 > 0.02:
        person(pen, "jd", PL.alive(t, 0.3, smile=0.6, mouth="smile_open", sparkle=1.0, emote="sparkle", emote_u=prog(t, 0.6, 0.9), armR={"target": (880, 1040 - 620 * u1 * 0.62 + math.sin(t * 9) * 20), "hand": "open"}, tilt=math.sin(t * 2) * 3, t=t), 700, 1040, 620 * u1)
        if u1 > 0.9: text_box(pen, (700, 200), "Juan Diego", 54, 255, "palab.ttf", (250, 244, 230), (110, 52, 40))
    if u2 > 0.02:
        person(pen, "maria", PL.alive(t, 1.1, smile=0.7, mouth="smile_open", sparkle=1.0, emote="heart", emote_u=u2 - 0.6, armL=(14, 10, "open"), armR=(20, 30, "open"), tilt=math.sin(t * 2 + 1) * 3, t=t), 1220, 1040, 600 * u2)
        if u2 > 0.9: text_box(pen, (1220, 200), "María", 54, 255, "palab.ttf", (250, 244, 230), (40, 70, 130))
    img = composite(img, pen.result())
    return img


def SH18(t, D):  # o si tus abuelos caminaban a la Villa cada año
    def make():
        img = Image.new("RGB", (W, H)); pen = Pen(); calzada(pen, 0.0, "day"); return composite(img, pen.result())
    img = cache("calzada_day", make).copy(); pen = Pen()
    for who, x, ph in (("abuela_g", 820, 0.0), ("abuelo", 1100, 1.3)):
        o = person(pen, who, walk_pose(t, 3.6, ph, smile=0.65, gaze=(0.4 if who == "abuela_g" else -0.4, 0)), x, 1080, 560)
    img = composite(img, pen.result())
    return sepia(cam(img, lerp(1.02, 1.08, ease_io(t / D)), 0.5, 0.6), 0.5)


def SH19(t, D):  # suscríbete + campanita
    img = paper().copy(); pen = Pen()
    picado_row(pen, 50, t, 40, 5, 70)
    u = prog(t, 0.1, 0.45); tp = 1.15
    pressed = t > tp
    if u > 0:
        s = back_out(u) * (0.94 if tp - 0.1 < t < tp + 0.1 else 1.0)
        sub_button(pen, 800, 560, 1.45 * s, pressed)
    if 0.6 < t < tp + 0.35:
        v = ease_out(prog(t, 0.6, tp - 0.1)) - ease_in(prog(t, tp + 0.1, tp + 0.35))
        hx, hy = lerp(1200, 900, v), lerp(900, 610, v)
        pen.capsule((hx + 260, hy + 260), (hx + 40, hy + 40), 34, (200, 152, 110), INK, 4)
        pen.ellipse(hx + 40, hy + 40, 44, 40, fill=(200, 152, 110), outline=INK, w=4)
        pen.capsule((hx + 30, hy + 30), (hx, hy), 13, (200, 152, 110), INK, 3.5)
    bt = wt(13, "campanita") - T0("SH19") - 0.25
    ub = prog(t, bt - 0.3, bt)
    if ub > 0:
        ring = math.sin((t - bt) * 22) * 22 * max(0, 1 - prog(t, bt, bt + 1.2)) if t > bt else 0
        bell(pen, 1390, 600, back_out(ub) * 1.3, ring)
        if t > bt and ring != 0:
            for sgn in (-1, 1):
                pen.line([(1390 + sgn * 120, 470), (1390 + sgn * 150, 440)], INK, 5); pen.line([(1390 + sgn * 128, 520), (1390 + sgn * 168, 512)], INK, 5)
    img = composite(img, pen.result())
    return img


def thumbs():
    def make():
        out = []
        for sid, tt in (("SH05", 1.0), ("SH10", 4.0), ("SH17", 4.5)):
            im = FUN[sid](tt, 6.0).resize((480, 270), Image.LANCZOS)
            out.append(sepia(im, 0.55))
        return out
    return cache("thumbs", make)

def SH20(t, D):  # aquí rescatamos cómo vivían nuestras familias
    img = Image.new("RGB", (W, H), (110, 74, 48)); pen = Pen()
    for i in range(9): pen.line([(0, i * 130), (W, i * 130 + 30)], (96, 64, 40), 3)
    pen.poly([(230, 140), (1690, 140), (1720, 960), (200, 960)], fill=(60, 36, 24), outline=INK, w=5)
    for x0, x1 in ((250, 950), (970, 1670)):
        pen.poly([(x0, 160), (x1, 160), (x1 + 10, 940), (x0 - 10, 940)], fill=(236, 226, 200), outline=INK, w=3)
    pen.line([(960, 160), (960, 940)], (120, 100, 80), 6)
    veladora(pen, 1800, 1000, 1.6, t, seed=4)
    img = composite(img, pen.result())
    th = thumbs()
    slots = [((600, 360), -4, 0.35), ((1320, 330), 5, 1.2), ((1000, 720), -2, 2.2)]
    for (pos, ang, at), im in zip(slots, th):
        u = prog(t, at, at + 0.55)
        if u <= 0: continue
        drop = (1 - ease_out(u))
        cx, cy = pos[0] + drop * 120, pos[1] - drop * 160
        card_ = Image.new("RGB", (520, 340), (246, 240, 226)); card_.paste(im, (20, 20))
        spr = card_.convert("RGBA").rotate(ang + drop * 14, resample=Image.BICUBIC, expand=True)
        sh = spr.getchannel("A").point(lambda v: v * 0.35)
        rgba = img.convert("RGBA")
        rgba.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", spr.size, (30, 20, 10)).split(), sh)), (int(cx - spr.width / 2 + 12), int(cy - spr.height / 2 + 14)))
        rgba.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)))
        img = rgba.convert("RGB")
    p2 = Pen(); p2.text((960, 85), "nuestros recuerdos", font("palai.ttf", 54), fill=(246, 236, 214), alpha=int(255 * prog(t, 3.0, 3.4)))
    img = composite(img, p2.result())
    return cam(img, lerp(1.0, 1.06, ease_io(t / D)), 0.5, 0.5)


def SH21(t, D):  # vámonos a la Villa de hace sesenta años: 2026 -> 1966
    img = plaster().copy(); pen = Pen()
    u = ease_io(prog(t, 0.5, 2.6))
    year = int(round(lerp(2026, 1966, u)))
    cx, cy = 960, 560
    pen.poly([(cx - 330, cy - 330), (cx + 330, cy - 330), (cx + 330, cy + 330), (cx - 330, cy + 330)], fill=(60, 40, 30, 50), outline=None)
    pen.poly([(cx - 300, cy - 360), (cx + 300, cy - 360), (cx + 300, cy - 260), (cx - 300, cy - 260)], fill=(150, 46, 40), outline=INK, w=5)
    pen.poly([(cx - 300, cy - 260), (cx + 300, cy - 260), (cx + 300, cy + 300), (cx - 300, cy + 300)], fill=(246, 240, 224), outline=INK, w=5)
    label(pen, (cx, cy - 310), "AÑO", 46, 255, "georgiab.ttf", (250, 240, 224), 0)
    fin = year == 1966
    label(pen, (cx, cy + 30), str(year), int(230 * (1 + 0.12 * (1 - prog(t, 2.6, 2.9)))) if fin else 230, 255, "palab.ttf", (160, 40, 40) if fin else INK, 0)
    if 0.5 < t < 2.65:
        for j in range(3):
            ph = ((t * 6 + j / 3) % 1.0)
            fx = cx + ph * 700 + j * 30; fy = cy - 100 - ph * 500 + ph * ph * 300
            spr = Pen((300, 300)); spr.poly([(40, 40), (260, 40), (260, 260), (40, 260)], fill=(246, 240, 224), outline=INK, w=4)
            pen.paste(spr.img.rotate(ph * 260 + j * 40, resample=Image.BICUBIC), (fx, fy))
    img = composite(img, pen.result())
    img = cam(img, lerp(1.0, 1.12, ease_in(prog(t, 2.4, D))), 0.5, 0.5)
    fo = prog(t, D - 0.45, D)
    if fo > 0: img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), ease_io(fo))
    return img


# ---------------------------------------------------------------- timeline
CUTS = [0, L0(2), wt(2, "y por la") - 0.1, L0(3), L0(4), L0(5), L0(6), L0(7), L0(8), wt(8, "una sola voz") - 0.15, L0(9), L0(10), L0(11),
        wt(11, "cuarenta") - 0.3, L0(12), L0(13), wt(13, "si alguna vez") - 0.15, wt(13, "o si tus abuelos") - 0.1, wt(13, "suscríbete") - 0.15, L0(14), L0(15), L0(16)]
IDS = ["SH%02d" % i for i in range(1, 22)]
LOOK = {  # shot -> (character light, colour grade, atmosphere)
    "SH01": ("candle", "candle", "dust"), "SH02": ("night", "night", None), "SH03": ("night", "night", "fog"), "SH04": ("night", "night", "fog"),
    "SH05": ("night", "night", "fog"), "SH06": ("candle", "night", "fog"), "SH07": ("night", "night", "embers"), "SH08": ("night", "night", "embers"),
    "SH09": ("night", "night", None), "SH10": ("candle", "candle", "embers"), "SH11": ("paper", "paper", None), "SH12": ("candle", "candle", "dust"),
    "SH13": ("candle", "candle", "dust"), "SH14": ("paper", "sepia", None), "SH15": ("paper", "paper", None), "SH16": ("paper", "paper", None),
    "SH17": ("paper", "paper", None), "SH18": ("day", "day", None), "SH19": ("paper", "paper", None), "SH20": ("warm", "warm", "dust"), "SH21": ("paper", "paper", None)}

def _wrap(sid, fn):
    def f(t, D):
        lt, mood, atm = LOOK[sid]; PL.set_light(lt)
        img = fn(t, D)
        if atm:
            pen = Pen()
            if atm == "fog": PL.fog(pen, t, 1000, alpha=26, seed=len(sid)); PL.motes(pen, t, 26, (0, 200, W, 1080), (200, 210, 255), seed=3, alpha=110)
            if atm == "embers": PL.motes(pen, t, 40, (0, 300, W, 1080), (255, 210, 140), seed=5, rise=45)
            if atm == "dust": PL.motes(pen, t, 24, (0, 0, W, 1080), (255, 236, 200), seed=7, rise=12, alpha=110)
            img = composite(img, pen.result())
        return PL.grade(img, mood)
    return f
RAW = {s: globals()[s] for s in IDS}
FUN = {s: _wrap(s, RAW[s]) for s in IDS}
SC = []
for i, sid in enumerate(IDS):
    f0, f1 = round(CUTS[i] * FPS), round(CUTS[i + 1] * FPS)
    SC.append(dict(id=sid, f0=f0, f1=f1, start=f0 / FPS, D=(f1 - f0) / FPS))
TOTAL = SC[-1]["f1"] / FPS
def T0(sid): return SC[IDS.index(sid)]["start"]
VO_END = TL[15]["voEnd"] + 0.05


# ---------------------------------------------------------------- audio
SR = 48000
def read_audio(path, t0=0.0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(t0)] + (["-t", str(dur)] if dur else []) + ["-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()

def note_hz(n):
    names = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    base = names[n[0]] + (1 if "#" in n else 0); octv = 4 + n.count("'") - n.count(",")
    return 440.0 * 2 ** ((base + 12 * octv - 57) / 12)

def ks_pluck(f, dur, amp=0.3, bright=0.5, seed=0):
    """Karplus-Strong nylon-string pluck"""
    n = int(dur * SR); N = max(2, int(SR / f)); rng = np.random.default_rng(seed)
    buf = rng.uniform(-1, 1, N).astype(np.float64)
    for _ in range(2): buf = 0.5 * (buf + np.roll(buf, 1))
    out = np.zeros(n)
    i = 0; d = 0.996 - 0.004 * (1 - bright)
    while i < n:
        m = min(N, n - i); out[i:i + m] = buf[:m]
        buf = d * 0.5 * (buf + np.roll(buf, -1)); i += m
    env = np.minimum(1, np.arange(n) / (0.002 * SR))
    return (out * env * amp).astype(np.float32)

# original gentle waltz (3/4) in G for nylon guitar — I IV V7 I, vi ii V7 I
PROG = [("G", ["G,", "D", "G", "B"]), ("C", ["C", "E", "G", "C'"]), ("D7", ["D,", "D", "F#", "C'"]), ("G", ["G,", "D", "G", "B"]),
        ("Em", ["E,", "E", "G", "B"]), ("Am", ["A,", "E", "A", "C'"]), ("D7", ["D,", "D", "F#", "A"]), ("G", ["G,", "D", "G", "B"])]
MEL = [["B", "A", "G"], ["E'", "D'", "C'"], ["A", "B", "C'"], ["B", None, "D"], ["G", "A", "B"], ["C'", "B", "A"], ["F#", "G", "A"], ["G", None, None]]

def guitar_waltz(total, beat=0.52):
    n = int(total * SR); out = np.zeros(n, np.float32); at = 0.8; bar = 0
    while at < total:
        ch, tones = PROG[bar % len(PROG)]; mel = MEL[bar % len(MEL)]
        for b in range(3):
            tt = at + b * beat
            if tt >= total: break
            notes_ = [tones[0]] if b == 0 else tones[1:]
            for j, nm in enumerate(notes_):
                a = ks_pluck(note_hz(nm), 2.2, 0.20 if b == 0 else 0.11, 0.5, seed=bar * 7 + b * 3 + j)
                i = int((tt + j * 0.012) * SR); m = min(len(a), n - i); out[i:i + m] += a[:m]
            if bar % 16 >= 8 and mel[b]:  # melody on the second pass
                a = ks_pluck(note_hz(mel[b] + "'") if "'" not in mel[b] else note_hz(mel[b] + "'"), 2.0, 0.17, 0.8, seed=bar * 11 + b)
                i = int((tt + 0.02) * SR); m = min(len(a), n - i); out[i:i + m] += a[:m]
        at += 3 * beat; bar += 1
    for dl, g in ((0.029, 0.3), (0.061, 0.22), (0.107, 0.15), (0.167, 0.1)):
        k = int(dl * SR); out[k:] += out[:-k] * g
    return out / max(1e-6, np.abs(out).max())

def church_bell(dur, f=330.0):
    n = int(dur * SR); t = np.arange(n) / SR
    parts = [(0.5, 1.0, 1.2), (1.0, 0.8, 0.9), (1.19, 0.5, 1.6), (1.5, 0.4, 1.4), (2.0, 0.35, 2.2), (2.74, 0.2, 3.0)]
    y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in parts)
    return (y * np.minimum(1, t * 300)).astype(np.float32)

def choir(dur, chord=("G,", "D", "G", "B", "D'")):
    n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
    rng = np.random.default_rng(3)
    for nm in chord:
        f = note_hz(nm)
        for v in range(5):
            df = f * (1 + rng.uniform(-0.006, 0.006)); vib = 1 + 0.004 * np.sin(2 * np.pi * rng.uniform(4.5, 6) * t + rng.uniform(0, 6))
            ph = 2 * np.pi * np.cumsum(df * vib) / SR
            y += np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)
    env = np.minimum(1, t / 1.5) * np.minimum(1, (dur - t) / 1.2)
    return (y * env / np.abs(y).max()).astype(np.float32)

def synth(kind, dur):
    n = int(dur * SR); t = np.arange(n) / SR; rng = np.random.default_rng(n % 991 + len(kind))
    x = rng.standard_normal(n).astype(np.float32)
    if kind == "wind":
        y = _movavg(x, 50) * 3 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * t)); return (y * 0.4 * np.minimum(1, t * 2) * np.minimum(1, (dur - t) * 2)).astype(np.float32)
    if kind == "steps":
        y = np.zeros(n, np.float32)
        for k2 in range(int(dur * 4)):
            i = int((k2 / 4 + rng.uniform(0, 0.03)) * SR)
            if i < n - 2400: y[i:i + 2400] += (rng.standard_normal(2400) * np.exp(-np.arange(2400) / 400)).astype(np.float32)
        return (_movavg(y, 8) * 0.8).astype(np.float32)
    if kind == "murmur":
        y = _movavg(x, 30) - _movavg(x, 400); y = y * (0.7 + 0.3 * np.sin(2 * np.pi * 0.2 * t))
        return (y * 2.5 * np.minimum(1, t) * np.minimum(1, (dur - t))).astype(np.float32)
    if kind == "tick":
        y = np.zeros(n, np.float32)
        for k2 in range(int(dur)):
            i = int(k2 * SR); m = min(600, n - i)
            if m > 0: y[i:i + m] += (np.sin(2 * np.pi * 2400 * np.arange(m) / SR) * np.exp(-np.arange(m) / 90)).astype(np.float32)
        return y
    if kind == "page":
        y = (x - _movavg(x, 8)) * np.exp(-((t - dur * 0.35) / (dur * 0.25)) ** 2); return (y * 0.6).astype(np.float32)
    return np.zeros(n, np.float32)

def _movavg(x, k):
    c = np.cumsum(np.concatenate([[0.0], x.astype(np.float64)])); h = k // 2
    i0 = np.clip(np.arange(len(x)) - h, 0, len(x)); i1 = np.clip(np.arange(len(x)) + h, 0, len(x))
    return ((c[i1] - c[i0]) / np.maximum(1, i1 - i0)).astype(np.float32)

_SF = {}
def sfx_file(name):
    if name not in _SF: _SF[name] = read_audio(os.path.join(SFXDIR, name + ".wav"))
    return _SF[name]

def sfx_list():
    c = dict(zip(IDS, CUTS))
    hit = wt(11, "bomba") + 0.05
    return [  # (time, sound, gain)
        (0.0, "file:crickets", 0.22), (0.5, "synth:page:0.6", 0.5), (c["SH02"], "synth:tick:" + str(round(c["SH03"] - c["SH02"], 2)), 0.3),
        (c["SH03"], "synth:steps:7.5", 0.35), (c["SH03"], "file:crickets", 0.18), (wt(3, "rebozo"), "file:pop", 0.3), (wt(3, "ramo"), "file:pop", 0.3),
        (wt(4, "Juan Diego"), "file:pop", 0.3), (wt(4, "ayate"), "file:pop", 0.3), (wt(4, "bigote"), "file:whoosh_hi", 0.3), (wt(4, "bigote") + 0.5, "file:ting", 0.35),
        (wt(5, "veladora"), "file:pop", 0.3), (wt(5, "viento") - 0.3, "synth:wind:2.0", 0.45),
        (c["SH07"], "synth:murmur:" + str(round(c["SH09"] - c["SH07"], 2)), 0.25),
        (wt(8, "medianoche") - 0.05, "bell", 0.45), (wt(8, "medianoche") + 1.6, "bell", 0.35),
        (c["SH10"], "choir:" + str(round(c["SH11"] - c["SH10"] + 0.8, 2)), 0.30),
        (c["SH11"] + 0.1, "file:sting", 0.28), (c["SH14"] + 0.1, "file:scratch", 0.3), (hit - 1.0, "file:steam", 0.25), (hit, "file:boom", 0.55),
        (c["SH15"] + 0.6, "file:whoosh", 0.3), (c["SH16"] + (wt(13, "12 de") - 0.6 - c["SH16"]), "synth:page:0.6", 0.5),
        (wt(13, "Juan Diego") - 0.3, "file:pop", 0.35), (wt(13, "Marías") - 0.3, "file:pop", 0.35), (c["SH18"], "synth:steps:2.6", 0.3),
        (c["SH19"] + 1.15, "file:click", 0.5), (wt(13, "campanita") - 0.25, "file:ding", 0.45), (wt(13, "campanita"), "file:ding", 0.3),
        (c["SH20"] + 0.35, "synth:page:0.5", 0.4), (c["SH20"] + 1.2, "synth:page:0.5", 0.4), (c["SH20"] + 2.2, "synth:page:0.5", 0.4),
        (c["SH21"] + 0.5, "synth:page:2.2", 0.45), (c["SH21"] + 2.65, "file:thud", 0.45),
    ]

def build_audio(out_wav):
    n = int(TOTAL * SR)
    vo = read_audio(VOICE, 0, VO_END)[:n]; v = np.zeros(n, np.float32); v[:len(vo)] = vo
    fx = np.zeros(n, np.float32)
    for at, name, g in sfx_list():
        kind = name.split(":")
        if kind[0] == "file": a = sfx_file(kind[1])
        elif kind[0] == "bell": a = church_bell(5.0)
        elif kind[0] == "choir": a = choir(float(kind[1]))
        else: a = synth(kind[1], float(kind[2]))
        a = a / max(1e-6, np.abs(a).max()) * g
        i = int(max(0, at) * SR); m = min(len(a), n - i)
        if m > 0: fx[i:i + m] += a[:m]
    mu = guitar_waltz(TOTAL)[:n]
    tt = np.arange(n) / SR
    c = dict(zip(IDS, CUTS))
    # music dips under the midnight bells/choir, and stops for the bomb flash
    dip = 1 - 0.75 * np.clip((tt - (c["SH09"] - 0.5)) / 0.5, 0, 1) * np.clip((c["SH11"] + 0.5 - tt) / 0.5, 0, 1)
    hit = wt(11, "bomba")
    dip *= 1 - 0.9 * np.clip((tt - (c["SH14"])) / 0.4, 0, 1) * np.clip((c["SH15"] + 0.6 - tt) / 0.6, 0, 1)
    env = _movavg(np.abs(v), int(0.35 * SR)); duck = 1 - 0.5 * np.clip(env / (env.max() * 0.15), 0, 1)
    fade = np.clip(tt / 1.5, 0, 1) * np.clip((TOTAL - tt) / 1.2, 0, 1)
    mix_ = v + fx * 0.5 + mu * 0.16 * duck * fade * dip
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix_, -1, 1) * 32767).astype(np.int16).tobytes())


# ---------------------------------------------------------------- render
BUILD = os.path.join(HERE, "build_op")
def seg_ok(path, nframes):
    if not os.path.exists(path): return False
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", path], capture_output=True, text=True)
    try: return int(r.stdout.strip()) == nframes
    except ValueError: return False

def render_scene(s):
    out = os.path.join(BUILD, f"seg_{s['id']}.mp4")
    if "--only" in sys.argv and s["id"] not in sys.argv[sys.argv.index("--only") + 1].split(","): return out
    if seg_ok(out, s["f1"] - s["f0"]) and "--force" not in sys.argv: return out
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(s["f1"] - s["f0"]):
        img = paper_grain_overlay(FUN[s["id"]](i / FPS, s["D"]), 5, 0.035)
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait(); return out

def main():
    os.makedirs(BUILD, exist_ok=True); os.makedirs(os.path.join(HERE, "qc"), exist_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else "stills"
    if mode == "list":
        for s in SC: print(s["id"], round(s["start"], 2), round(s["D"], 2))
        print("total", TOTAL); return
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
    lst = os.path.join(BUILD, "segs.txt")
    with open(lst, "w") as f:
        for s in SC: f.write(f"file 'seg_{s['id']}.mp4'\n")
    wav = os.path.join(BUILD, "mix_raw.wav"); build_audio(wav)
    out = os.path.join(EP, "11_EXPORT", "EP006_apertura_v02.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", "acompressor=threshold=0.25:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.8:level=false", "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-shortest", out], check=True)
    print("done", out, f"{TOTAL:.2f}s")

if __name__ == "__main__":
    main()
