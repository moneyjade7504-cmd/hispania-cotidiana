# -*- coding: utf-8 -*-
"""EP002 test — 1-minute cut (S001–S014) in Historical Ink Cartoon V1 style.
usage:  python render_test.py stills          -> qc/stills_*.png contact frames
        python render_test.py render [--jobs N]  -> EP002_test_1min.mp4
"""
import os, sys, json, math, random, subprocess, wave
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ink import *

ROOT = os.path.dirname(os.path.abspath(__file__))
FPS = 24
SFXDIR = r"D:\claude\episodes\EP001_pilot_constantinopla_1min\audio\sfx"
MUSIC = r"D:\claude\episodes\EP001_pilot_constantinopla_1min\audio\music_vidiq.mp3"
LINE_DUR = [3.396, 2.926, 2.586, 2.194, 2.769, 5.642, 5.329, 3.318, 3.971, 6.269, 4.284, 10.919, 4.441, 4.519]
PAD = [0.16, 0.26, 0.16, 0.56, 0.70, 0.26, 0.30, 0.92, 1.02, 0.26, 0.46, 0.62, 0.36, 1.42]
LEAD = 0.08
TEXT = [l.split(". ", 1)[1] for l in open(os.path.join(ROOT, "..", "scene_text.txt"), encoding="utf-8").read().splitlines()[:14]]

# frame-exact scene table
SC = []; acc = 0.0; f0 = 0
for i, (d, p) in enumerate(zip(LINE_DUR, PAD)):
    acc += d + p; f1 = round(acc * FPS)
    SC.append(dict(id=f"S{i + 1:03d}", f0=f0, f1=f1, start=f0 / FPS, D=(f1 - f0) / FPS, vo=f"vo/L{i + 1:02d}.mp3"))
    f0 = f1
TOTAL = SC[-1]["f1"] / FPS

def load_cues(n):
    p = os.path.join(ROOT, "vo", f"L{n:02d}.mouth.json")
    return json.load(open(p))["mouthCues"] if os.path.exists(p) else []
CUES = {4: load_cues(4), 6: load_cues(6), 13: load_cues(13)}

def mouth_at(n, tv):
    for c in CUES.get(n, []):
        if c["start"] <= tv < c["end"]:
            return c["value"]
    return "X"

def blink(t, offs=0.0, every=3.1):
    ph = (t + offs) % every
    return ph < 0.11

# ---------------------------------------------------------------- caches
_C = {}
def bg(name):
    if name not in _C:
        if name == "paper": _C[name] = parchment(seed=21)
        elif name == "map": _C[name] = map_base()
        else: _C[name] = Image.open(os.path.join(ROOT, "img", name)).convert("RGB").resize((W, H), Image.LANCZOS)
    return _C[name]

def rose_sprite(size):
    k = ("rose", size)
    if k not in _C: _C[k] = compass_rose(size, color=(150, 120, 90))
    return _C[k]

def cam(img, z, fx=0.5, fy=0.5):
    if abs(z - 1) < 1e-4: return img
    w, h = W / z, H / z
    x0 = clamp(fx * W - w / 2, 0, W - w); y0 = clamp(fy * H - h / 2, 0, H - h)
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))

def wipe(prev, cur, u, dark=False, seed=1):
    if u >= 1: return cur
    edge = lerp(-80, W + 80, ease_io(u))
    m = torn_mask(W, H, edge, seed=seed, amp=34)
    out = Image.composite(cur, prev, m)
    if dark:
        band = torn_mask(W, H, edge + 40, seed=seed + 1, amp=34)
        inv = Image.fromarray(np.asarray(band) - np.asarray(m))
        out = Image.composite(Image.new("RGB", (W, H), INK), out, inv)
    return out

def MP(lon, lat): return M(lon, lat)

# ---------------------------------------------------------------- scenes
def S001(t, D):
    img = bg("deck_dawn.jpg").copy(); pen = Pen()
    cx, cy, size = 800, 560, 470
    if t < 0.35:
        ang = -8 * ease_out(prog(t, 0.12, 0.35)); spr = hourglass_sprite(0.0, 1.0, False, size)
    elif t < 1.05:
        ang = lerp(-8, 180, ease_io(prog(t, 0.35, 1.05))); spr = hourglass_sprite(0.0, 1.0, False, size)
    else:
        u = (t - 1.05) / 40.0
        settle = math.sin(prog(t, 1.05, 1.4) * math.pi * 2) * 4 * (1 - prog(t, 1.05, 1.4))
        ang = settle; spr = hourglass_sprite(1.0 - u, u * 1.4, True, size)
    spr = spr.rotate(-ang, resample=Image.BICUBIC, expand=True)
    # deck shadow
    pen.ellipse(cx + 10, cy + size * 0.52, size * 0.32, 18, fill=(60, 40, 25, 70), outline=None, w=0)
    pen.paste(spr, (cx, cy))
    # sleeve + hand gripping the waist (rotation centre -> contact never slips)
    hx, hy = cx - 6, cy + 4
    sl = [(-80, hy - 150), (hx - 60, hy - 62), (hx - 48, hy + 40), (-80, hy + 120)]
    pen.poly(sl, fill=(40, 36, 38), outline=INK, w=4)
    pen.line([(-40, hy - 60), (hx - 120, hy - 20)], (78, 72, 74), 3); pen.line([(-40, hy + 40), (hx - 140, hy + 20)], (78, 72, 74), 3)
    pen.poly([(hx - 75, hy - 66), (hx - 22, hy - 40), (hx - 22, hy + 30), (hx - 62, hy + 44)], fill=(28, 25, 27), outline=INK, w=3)  # cuff
    pen.ellipse(hx, hy, 50, 44, fill=(201, 162, 126), outline=INK, w=4.5)
    for i in range(4):
        pen.line([(hx + 14, hy - 30 + i * 19), (hx + 44, hy - 28 + i * 19)], INK_SOFT, 2.6)
    pen.ellipse(hx - 26, hy - 14, 17, 22, fill=(196, 156, 120), outline=INK, w=3.5)  # thumb
    # log book
    logbook(pen, 1290, 880, 430, closed=t >= 2.75)
    puff(pen, 1290, 880, prog(t, 2.75, 3.3), 1.4)
    # date stamp
    if t >= 0.89:
        u = prog(t, 0.89, 1.15); date_stamp(pen, 1440, 175, "CEBÚ · 1 DE JUNIO DE 1565", lerp(1.3, 1.0, ease_out(u)), int(255 * clamp(u * 3)))
    img = composite(img, pen.result())
    return cam(img, lerp(1.0, 1.07, ease_io(t / D)), 0.48, 0.58)


def S002(t, D):
    img = bg("cebu_bay.jpg").copy(); pen = Pen()
    rnd = random.Random(4)
    for i in range(9):  # sun glints on water
        x = 1560 + rnd.uniform(-180, 180); y = 700 + rnd.uniform(0, 260); ph = rnd.uniform(0, 6)
        a = (math.sin(t * 5 + ph) + 1) / 2
        if a > 0.6:
            s = 10 * (a - 0.6) / 0.4
            pen.line([(x - s, y), (x + s, y)], (255, 250, 220, 220), 2.5); pen.line([(x, y - s), (x, y + s)], (255, 250, 220, 220), 2.5)
    wa = -25 * math.sin(t * 9)
    draw_char(pen, "sailor_a", default_pose(armR=(150, -20 + wa, "open"), mouth="grin", turn=0.4, gaze=(1, -0.5), bob=abs(math.sin(t * 4.5)) * 4,
                                            eyes="closed" if blink(t, 1.3) else "open"), 330, 1050, 430)
    flew = t >= 1.75
    surpr = prog(t, 1.75, 2.0)
    wb = -25 * math.sin(t * 8 + 1)
    if not flew:
        pb = default_pose(armR=(140, -15 + wb, "open"), mouth="grin", turn=0.3, gaze=(1, -0.5), bob=abs(math.sin(t * 4 + 1)) * 4)
    else:
        pb = default_pose(armR=(150, -30, "open"), armL={"target": None}, mouth="O", eyes="wide", brows=1.0, turn=-0.2, gaze=(-1, -1),
                          bob=12 * math.sin(math.pi * surpr), cap=False)
    info = None
    if flew:
        # left hand goes to the bald head -> "my cap!"
        hp = (600 - 30, 1060 - 345)
        pb["armL"] = {"target": hp, "hand": "open", "bend": -1}
    info = draw_char(pen, "sailor_b", pb, 600, 1060, 370)
    if flew:
        u = prog(t, 1.75, 2.75); cx, cy = info["head"]
        draw_cap(pen, (cx - 620 * u, cy - 70 - 700 * u + 420 * u * u), 0, 370 / 336 * 1.34, (189, 78, 64), 4, angle_extra=-720 * u)
        if u < 0.4: motion_lines(pen, cx - 620 * u + 60, cy - 70 - 700 * u + 420 * u * u + 30, -45, 3, 70, int(200 * (1 - u / 0.4)))
    img = composite(img, pen.result())
    return cam(img, 1.07, lerp(0.44, 0.52, ease_io(t / D)), 0.58)


R1 = [(127.5, 1.5), (133, 10), (140, 22), (148, 33), (157, 40.5), (163, 42), (166, 39), (160, 35.5)]
R2 = [(127.5, 1.5), (140, 6), (155, 9), (168, 10), (176, 11), (178, 8), (172, 5.5)]
R3 = [(129, -1), (140, -2.5), (148, -4.5), (156, -6), (162, -8), (164, -5), (158, -3)]

def mpts(route, n=10): return smooth([M(*q) for q in route], n)

def map_notes(pen, alpha=255):
    label(pen, (1705, 1050), "Esquema, no a escala", 26, alpha, "georgiai.ttf", INK_SOFT, 3)

def S003(t, D):
    img = bg("map").copy(); pen = Pen()
    for i, r in enumerate((R1, R2, R3)):
        draw_route(pen, mpts(r), ease_out(prog(t, 0.05 + 0.1 * i, 0.95 + 0.1 * i)), INK_SOFT, 5, (16, 11), True)
    for i, (r, tt) in enumerate(((R1, 0.95), (R2, 1.3), (R3, 1.65))):
        far = M(*r[-3]); ink_cross(pen, far[0], far[1], 34, prog(t, tt, tt + 0.28), ACCENT, 20)
    map_pin(pen, *M(127.4, 0.8), 0.8, GOLD); label(pen, (M(127.4, 0.8)[0], M(127.4, 0.8)[1] + 34), "Molucas", 30)
    label(pen, (1705, 1015), "Rutas aproximadas", 26, 255, "georgiai.ttf", INK_SOFT, 3); map_notes(pen)
    img = composite(img, pen.result())
    return cam(img, lerp(1.02, 1.06, t / D), 0.42, 0.42)


def narrator_pose(n, tv, **k):
    p = default_pose(mouth=mouth_at(n, tv), eyes="closed" if blink(tv, 0.7) else "open"); p.update(k); return p

def S004(t, D):
    img = bg("paper").copy(); pen = Pen(); tv = t - LEAD
    br = ease_out(prog(t, 0.2, 0.55))
    g = ease_io(prog(t, 0.7, 1.4))
    p = narrator_pose(4, tv, brows=br, brow_shape="skeptical", tilt=6 * ease_io(prog(t, 0.3, 0.8)), turn=0.5, gaze=(1, 0), lean=3 * br,
                      armR=(lerp(12, 62, g), lerp(8, 58, g), "palm_up"), smile=0.1)
    if tv > LINE_DUR[3]: p["mouth"] = "X"
    draw_char(pen, "narrator", p, 560, 1025, 690)
    # tiny ship tries to sail right, bonks back
    bx = 60 * ease_out(prog(t, 0.6, 0.95)) * (1 - back_out(prog(t, 0.95, 1.35), 2.2) if t > 0.95 else 1)
    if t > 0.95: bx = 60 * (1 - back_out(prog(t, 0.95, 1.35), 2.2))
    wob = math.sin(prog(t, 0.95, 1.6) * math.pi * 4) * 8 * (1 - prog(t, 0.95, 1.6))
    pen.ellipse(1360 + bx, 760, 140, 16, fill=(102, 119, 131, 90), outline=None, w=0)
    ship(pen, 1360 + bx, 750, 190, wob)
    if 0.92 < t < 1.25: pen.line([(1470, 650), (1500, 620)], INK, 4); pen.line([(1480, 700), (1520, 700)], INK, 4)
    question_mark(pen, 1360, 400, back_out(prog(t, 1.5, 1.9)))
    img = composite(img, pen.result())
    return cam(img, lerp(1.0, 1.05, ease_io(t / D)), 0.55, 0.55)


def S005(t, D):
    img = bg("paper").copy(); pen = Pen()
    r = rose_sprite(760).resize((760, 760), Image.LANCZOS).rotate(-t * 9, resample=Image.BICUBIC)
    a = r.getchannel("A").point(lambda v: v * 0.22); r.putalpha(a)
    img.paste(r.convert("RGB"), (960 - 380, 540 - 380), r)
    title_ribbon(pen, 960, 470, 1080, prog(t, 0.3, 1.0))
    label(pen, (960, 474), "EL TORNAVIAJE", 112, int(255 * prog(t, 1.0, 1.25)), "palab.ttf", INK, 0)
    if t > 1.6:
        u = prog(t, 1.6, 1.85); date_stamp(pen, 960, 660, "1565", lerp(1.35, 1.0, ease_out(u)), int(255 * clamp(u * 3)), 48)
    img = composite(img, pen.result())
    img = cam(img, lerp(1.0, 1.04, ease_io(t / D)))
    if t < 0.45:
        img = wipe(frame("S004", SC[3]["D"] - 1 / FPS), img, t / 0.45, seed=5)
    return img


PH = (123.9, 10.3); NAV = (Wlon(104.7), 19.2)

def S006(t, D):
    tv = t - LEAD
    img = bg("map").copy(); pen = Pen()
    map_pin(pen, *M(*PH), back_out(prog(t, 0.6, 0.9)))
    map_pin(pen, *M(*NAV), back_out(prog(t, 0.85, 1.15)))
    label(pen, M(108, 41), "ASIA", 46, int(255 * prog(t, 0.75, 0.95)))
    label(pen, (M(*NAV)[0] - 10, M(*NAV)[1] - 75), "NUEVA ESPAÑA", 38, int(255 * prog(t, 0.95, 1.15)))
    label(pen, M(186, 22), "OCÉANO PACÍFICO", 62, int(255 * prog(tv, 2.9, 3.2)), "palab.ttf", INK_SOFT, 4)
    st = ease_out(prog(tv, 3.4, 3.9)) * (1 - ease_io(prog(tv, 4.7, 5.3)))
    shake = math.sin(t * 60) * 1.6 * (st if 3.9 < tv < 4.7 else 0)
    p = narrator_pose(6, tv, armL=(lerp(12, 94, st), lerp(8, -4, st), "open"), armR=(lerp(12, 94, st), lerp(8, -4, st), "open"),
                      tilt=shake * 2, brows=0.6 * st, brow_shape="concerned" if tv > 4.7 else "neutral", eyes="closed" if 3.9 < tv < 4.7 else None,
                      knees=0.3 if tv > 4.8 else 0)
    if p["eyes"] is None: p["eyes"] = "closed" if blink(tv, 0.7) else "open"
    if tv > LINE_DUR[5]: p["mouth"] = "sad"
    pen.ellipse(960, 1046, 70, 10, fill=(60, 40, 25, 60), outline=None, w=0)
    draw_char(pen, "narrator", p, 960 + shake, 1045, 320)
    map_notes(pen)
    mp = composite(img, pen.result())
    fade = prog(t, 0.0, 0.45)
    if fade < 1:
        mp = Image.blend(bg("paper"), mp, ease_io(fade))
    return cam(mp, lerp(1.08, 1.0, ease_out(t / D)), 0.5, 0.48)


def S007(t, D):
    img = bg("map").copy(); pen = Pen()
    eq = [M(96, 0), M(284, 0)]
    u = prog(t, 0.0, 1.0)
    draw_route(pen, [eq[0], (lerp(eq[0][0], eq[1][0], 1), eq[1][1])], u, ACCENT, 3.5, (6, 10), False)
    label(pen, (M(206, -3.5)[0], M(206, -3.5)[1]), "ECUADOR", 34, int(255 * prog(t, 0.8, 1.0)), "georgiab.ttf", ACCENT)
    puffv = ease_out(prog(t, 1.2, 2.0)) * (1 - 0.8 * ease_out(prog(t, 2.0, 2.4)))
    blow = prog(t, 2.0, 2.3)
    wx, wy = M(252, 12)
    ap = prog(t, 1.8, 2.3)
    if ap > 0:
        for li, lat in enumerate((19, 12, 5)):
            y = M(150, lat)[1]
            for j in range(6):
                x = ((1500 + j * 390 + li * 130) - 300 * (t - 1.8)) % (1950) - 120
                if x < wx - 40:
                    edge = clamp(min(x / 200, (wx - 40 - x) / 200))
                    wind_arrow(pen, x, y, 150, int(230 * ap * edge), 7, SLATE)
    wind_face(pen, wx, wy, 70, puffv, blow)
    la = int(255 * prog(t, 2.6, 2.9))
    if la > 0:
        lx, ly = M(192, 25); label(pen, (lx + 40, ly), "ALISIOS", 46, la, "palab.ttf", SLATE)
        pen.line([(lx - 150, ly), (lx - 70, ly)], SLATE + (la,), 7); pen.poly([(lx - 172, ly), (lx - 140, ly - 16), (lx - 140, ly + 16)], fill=SLATE + (la,), outline=None)
    map_notes(pen)
    img = composite(img, pen.result())
    return cam(img, lerp(1.0, 1.035, ease_io(t / D)), 0.55, 0.48)


HA, HB = (160, 930), (1790, 330)
def hill_pts():
    k = "hill"
    if k not in _C:
        pts = smooth([HA, (lerp(HA[0], HB[0], 0.3), lerp(HA[1], HB[1], 0.22) + 30), (lerp(HA[0], HB[0], 0.7), lerp(HA[1], HB[1], 0.8) - 10), HB], 16)
        _C[k] = pts
    return _C[k]

def hill_scene(pen, t):
    hill(pen, HA, HB)
    label(pen, (1640, 520), "AMÉRICA", 46, 255, "palab.ttf")
    label(pen, (300, 1010), "ASIA", 46, 255, "palab.ttf")

def S008(t, D):
    img = bg("paper").copy(); pen = Pen(); hill_scene(pen, t)
    pts = hill_pts()
    if t < 0.9:
        u = 0.93 + 0.01 * math.sin(prog(t, 0.55, 0.9) * math.pi * 3) * prog(t, 0.55, 0.9)
    else:
        u = lerp(0.93, 0.06, ease_in(prog(t, 0.9, 2.2)))
    p, ang = path_point(pts, u)
    bounce = 0
    if t > 2.2:
        v = prog(t, 2.2, 2.7); bounce = abs(math.sin(v * math.pi * 2)) * 22 * (1 - v)
    if 0.95 < t < 2.25:
        motion_lines(pen, p[0] + 140, p[1] - 70, ang, 4, 120, 200)
    T = ship(pen, p[0], p[1] - 4 - bounce, 210, ang + (0 if t < 2.2 else -ang * prog(t, 2.2, 2.5)), flip=True)
    deck = T(0, -14)
    cheer = t > 2.45
    jump = abs(math.sin((t - 2.45) * 9)) * 10 if cheer else 0
    sp = default_pose(armL=(165, 0, "open"), armR=(165, 0, "open"), mouth="grin" if cheer else "O", eyes="closed" if cheer else "wide",
                      turn=-0.3, bob=jump)
    draw_char(pen, "sailor_a", sp, deck[0] + 10, deck[1] + 2, 120)
    img = composite(img, pen.result())
    return img


def S009(t, D):
    tv = t - LEAD
    img = bg("paper").copy(); pen = Pen(); hill_scene(pen, t)
    pts = hill_pts()
    push = ease_out(prog(t, 0.2, 1.4)); back = ease_in(prog(tv, 2.55, 3.15))
    u = 0.09 + 0.08 * push - 0.08 * back
    effort = math.sin(t * 40) * 1.5 if t < 1.5 else 0
    p, ang = path_point(pts, u)
    T = ship(pen, p[0], p[1] - 4, 210, ang + effort * 0.5)
    stern = T(-58, -12)
    pb, angb = path_point(pts, u - 0.075)
    tired = tv > 3.3
    rec = 2.5 < tv < 3.3
    pose = default_pose(lean=(20 + effort * 2) if not (rec or tired) else (-8 if rec else 6), turn=0.6, gaze=(1, 0),
                        armL={"target": (stern[0] - 6, stern[1] + 6), "hand": "open"}, armR={"target": (stern[0] + 2, stern[1] - 14), "hand": "open"},
                        eyes="closed" if t < 1.5 else ("wide" if rec else ("half" if tired else "open")),
                        mouth="grin" if t < 1.5 else ("O" if rec else ("sad" if tired else "X")),
                        brows=0.8 if rec else 0, brow_shape="concerned" if tired else "neutral", knees=0.6 if tired else 0.25, sweat=tired)
    draw_char(pen, "sailor_b", pose, pb[0], pb[1] + 2, 190)
    # the wind
    wx, wy = 1600, 190
    puffv = ease_out(prog(tv, 1.4, 2.3)) * (1 - 0.8 * ease_out(prog(tv, 2.39, 2.8)))
    blow = prog(tv, 2.39, 2.6) * (1 - prog(tv, 3.4, 3.9))
    if blow > 0:
        for j in range(7):
            y = 260 + j * 80 + (j % 2) * 30
            x = ((wx - 100) - 900 * ((tv - 2.39) % 1.2) - j * 90)
            wind_arrow(pen, x, y, 180, int(220 * blow), 8, SLATE)
    wind_face(pen, wx, wy, 85, puffv, blow)
    img = composite(img, pen.result())
    if 2.39 < tv < 2.75:  # tiny screen shake on the gust
        j = int(8 * math.sin(tv * 90)); img = img.transform(img.size, Image.AFFINE, (1, 0, j, 0, 1, 0))
    return img


def timeline_bar(pen, y, x0, x1, u):
    if u <= 0: return
    pen.line([(x0, y), (lerp(x0, x1, ease_out(u)), y)], INK, 8)


def S010(t, D):
    img = bg("map").copy(); pen = Pen()
    pen.d.rounded_rectangle([200 * SS, 950 * SS, 1720 * SS, 1030 * SS], radius=20 * SS, fill=(236, 226, 200, int(200 * prog(t, 0, 0.3))))
    timeline_bar(pen, 990, 260, 1660, prog(t, 0.0, 0.5))
    if t > 0.6:
        u = prog(t, 0.6, 0.85); pen.line([(420, 975), (420, 1005)], INK, 6)
        date_stamp(pen, 420, 930 - 6, "1522", lerp(1.3, 1, ease_out(u)), int(255 * clamp(u * 3)), 34)
    pts = mpts(R1[:6])
    ur = ease_io(prog(t, 2.4, 4.8))
    draw_route(pen, pts, ur, INK_SOFT, 5, (16, 11), False)
    if t < 1.4:
        pos, ang = pts[0], 0
        ox = -1
    else:
        pos, ang = path_point(pts, max(ur, 0.0001)) if ur > 0 else (pts[0], 0)
    slide = ease_out(prog(t, 1.4, 1.9))
    if slide > 0:
        x = lerp(-120, pos[0], slide) if t < 2.4 else pos[0]; y = pos[1]
        ship(pen, x, y, 110, (ang * 0.15 if ur > 0 else 0) + math.sin(t * 3) * 2, patched=True)
        label(pen, (x, y + 40), "NAVE TRINIDAD", 30, int(255 * prog(t, 1.6, 1.85)))
    label(pen, (1500, 120), "Ruta aproximada", 28, int(255 * prog(t, 2.6, 3.0)), "georgiai.ttf", INK_SOFT, 3)
    map_notes(pen)
    img = composite(img, pen.result())
    return cam(img, lerp(1.0, 1.08, ease_io(t / D)), 0.33, 0.42)


RAIN = [(random.Random(i).uniform(-200, W + 200), random.Random(i + 99).uniform(0, H), random.Random(i + 7).uniform(0.8, 1.3)) for i in range(160)]

def S011(t, D):
    tv = t - LEAD
    base = bg("storm_deck.jpg").copy(); pen = Pen()
    # lifeline rope across the deck (mast -> rail post); catenary sag
    a, b = (250, 800), (1640, 760)
    rope = [(lerp(a[0], b[0], u), lerp(a[1], b[1], u) + math.sin(u * math.pi) * 50) for u in [i / 40 for i in range(41)]]
    def rope_y(x):
        u = (x - a[0]) / (b[0] - a[0]); return lerp(a[1], b[1], u) + math.sin(u * math.pi) * 50
    # sailor B slumped, tips an empty dipper
    tip = ease_io(prog(t, 1.3, 1.8))
    hand = (722, 830)
    pB = default_pose(lean=9, knees=0.5, pale=0.35, eyes="half", mouth="sad", brow_shape="concerned", brows=0.4, turn=0.4,
                      armR={"target": hand, "hand": "fist"}, armL=(8, 6, "open"), gaze=(0.3, 0.6) if t < 2.3 else (0, 0))
    draw_char(pen, "sailor_b", pB, 640, 1045, 420)
    cup_ang = -150 * tip
    C_ = [(6, -6), (60, -14), (64, -64), (120, -64), (118, 8), (64, 8), (60, 6), (6, 8)]
    cup = [rot((hand[0] + px, hand[1] + py), hand, cup_ang) for px, py in C_]
    pen.poly(cup, fill=(150, 104, 62), outline=INK, w=3.5)
    if 1.75 < t < 2.3:
        lip = rot((hand[0] + 120, hand[1] - 64), hand, cup_ang)
        v = prog(t, 1.75, 2.15); y = lerp(lip[1], 1052, ease_in(v))
        if v < 1: pen.ellipse(lip[0], y, 6, 9, fill=(170, 200, 215), outline=INK, w=2)
        else: pen.ellipse(lip[0], 1052, 16 * prog(t, 2.15, 2.3), 4, fill=(170, 200, 215, 200), outline=None, w=0)
    # sailor A clings to the lifeline with both hands (IK -> grip stays on rope)
    buck = ease_io(prog(t, 2.5, 3.2))
    xA, gA = 1080, 1035 + 18 * buck
    hl, hr = (xA - 50, rope_y(xA - 50)), (xA + 45, rope_y(xA + 45))
    pA = default_pose(pale=0.3, eyes="wide" if t < 2.5 else "half", mouth="grin" if t < 2.5 else "sad", brows=0.9, brow_shape="concerned",
                      armL={"target": hl, "hand": "fist", "bend": -1}, armR={"target": hr, "hand": "fist", "bend": -1}, knees=0.2 + 0.8 * buck, cap=True)
    draw_char(pen, "sailor_a", pA, xA, gA, 470)
    pen.line(rope, INK, 16); pen.line(rope, (150, 112, 70), 11)
    for i in range(0, 41, 2): pen.line([rope[i], (rope[i][0] + 8, rope[i][1] + 5)], (100, 72, 44), 2)
    for hp in (hl, hr):  # fists wrap the rope
        pen.ellipse(hp[0], hp[1] - 2, 19, 17, fill=mix(SPECS["sailor_a"]["skin"], (170, 178, 150), 0.3), outline=INK, w=4)
        pen.line([(hp[0] - 10, hp[1] + 6), (hp[0] + 10, hp[1] + 6)], INK_SOFT, 2)
    lay = pen.result()
    img = composite(base, lay)
    ang = 2.2 * math.sin(t / 2.4 * 2 * math.pi)
    img = img.rotate(ang, resample=Image.BICUBIC, center=(W / 2, H / 2))
    img = cam(img, 1.17, 0.5, 0.54)
    # rain (world space) + U-turn arrow
    pen2 = Pen()
    for (x0, y0, sp) in RAIN:
        y = (y0 + t * 1400 * sp) % (H + 100) - 50; x = x0 - (y - y0) * 0.25
        pen2.line([(x, y), (x - 10, y + 38)], (230, 235, 235, 110), 2)
    uu = prog(tv, 3.1, 4.0)
    arrow = smooth([(560, 340), (900, 170), (1280, 230), (1380, 380), (1180, 470), (900, 430)], 12)
    draw_route(pen2, arrow, ease_out(uu), ACCENT, 15, None, True)
    img = composite(img, pen2.result())
    if t < 0.42:
        img = wipe(frame("S010", SC[9]["D"] - 1 / FPS), img, t / 0.42, dark=True, seed=9)
    return img


YEARS = [("1522", 300, None), ("1528", 620, 1.73), ("1529", 900, 3.43), ("1543", 1180, 5.17), ("1545", 1460, 7.15)]

def S012(t, D):
    tv = t - LEAD
    img = bg("paper").copy(); pen = Pen()
    label(pen, (960, 120), "INTENTOS DE VOLVER", 46, int(255 * prog(t, 0.1, 0.4)), "palab.ttf", INK_SOFT, 0)
    timeline_bar(pen, 620, 160, 1760, prog(t, 0.0, 0.5))
    for i, (yr, x, ty) in enumerate(YEARS):
        if ty is None:
            pen.line([(x, 600), (x, 640)], INK, 6); date_stamp(pen, x, 700, yr, 1.0, 255, 36)
            ship(pen, x, 545, 100, 14, patched=True); ink_cross(pen, x, 500, 30, 1.0, ACCENT, 14)
            continue
        if tv < ty: continue
        u = prog(tv, ty, ty + 0.25)
        pen.line([(x, 600), (x, 640)], INK, 6); date_stamp(pen, x, 700, yr, lerp(1.35, 1.0, ease_out(u)), int(255 * clamp(u * 3)), 36)
        pop = back_out(prog(tv, ty + 0.1, ty + 0.4))
        bx = 38 * ease_out(prog(tv, ty + 0.45, 0.7 + ty)) * (1 - back_out(prog(tv, ty + 0.7, ty + 1.05), 2.2) if tv > ty + 0.7 else 1)
        sink = 14 * ease_io(prog(tv, ty + 1.1, ty + 1.5))
        if pop > 0:
            ship(pen, x + bx, 545 + sink, 100 * pop, 14 * prog(tv, ty + 1.1, ty + 1.5))
        if tv > ty + 1.1:
            ink_cross(pen, x, 500, 30, prog(tv, ty + 1.15, ty + 1.4), ACCENT, 14)
    ink_cross(pen, 960, 560, 330, prog(tv, 9.43, 9.95), ACCENT, 44)
    s = back_out(prog(tv, 9.95, 10.3))
    if s > 0: label(pen, (960, 290), "0 de 5", 130 * s, 255, "palab.ttf", ACCENT, 5)
    img = composite(img, pen.result())
    return cam(img, 1.04, lerp(0.47, 0.53, ease_io(t / D)), 0.5)


def S013(t, D):
    tv = t - LEAD
    img = bg("paper").copy(); pen = Pen()
    label(pen, (240, 445), "ASIA", 50, 255, "palab.ttf"); label(pen, (1010, 445), "AMÉRICA", 50, 255, "palab.ttf")
    label(pen, (630, 270), "IDA", 34, int(255 * prog(tv, 0.4, 0.7)), "georgiab.ttf", INK_SOFT)
    draw_route(pen, [(930, 340), (330, 340)], ease_out(prog(tv, 0.4, 1.2)), OLIVE, 12, None, True)
    check_mark(pen, 640, 205, prog(tv, 1.2, 1.5), 1.2)
    label(pen, (630, 630), "VUELTA", 34, int(255 * prog(tv, 2.43, 2.7)), "georgiab.ttf", INK_SOFT)
    stop = 0.45
    ub = ease_out(prog(tv, 2.43, 2.9)) * stop
    if tv < 3.0:
        draw_route(pen, [(330, 560), (930, 560)], ub, ACCENT, 12, None, ub < stop * 0.98)
    else:
        draw_route(pen, [(330, 560), (930, 560)], stop, ACCENT, 12, None, False, alpha=int(255 * (1 - 0.6 * prog(tv, 3.0, 3.4))))
    puff(pen, 600, 560, prog(tv, 2.9, 3.5), 1.1)
    question_mark(pen, 700, 560, back_out(prog(tv, 3.0, 3.3)) * 0.8)
    pt = 1 - ease_io(prog(tv, 1.7, 2.2)); sh = ease_out(prog(tv, 3.4, 3.8))
    p = narrator_pose(13, tv, turn=-0.6, gaze=(-1, 0), armL=(lerp(lerp(12, 100, ease_out(prog(tv, 0, 0.4))), 30, sh) if pt > 0 or sh > 0 else 12,
                                                        lerp(lerp(8, -10, ease_out(prog(tv, 0, 0.4))), 75, sh), "point" if sh == 0 and pt > 0.5 else "palm_up"),
                      armR=(lerp(12, 30, sh), lerp(8, 75, sh), "palm_up"), shoulders_up=sh, brows=0.9 * sh, brow_shape="concerned",
                      tilt=-6 * sh, smile=0.25 - 0.25 * sh)
    if pt <= 0 and sh <= 0: p["armL"] = (12, 8, "open")
    if tv > LINE_DUR[12]: p["mouth"] = "sad"
    draw_char(pen, "narrator", p, 1420, 1025, 680)
    img = composite(img, pen.result())
    return img


CARDS = [("COMERCIO", 420, 2.1), ("REFUERZOS", 960, 2.95), ("NOTICIAS", 1500, 3.8)]

def S014(t, D):
    tv = t - LEAD
    img = bg("paper").copy(); pen = Pen()
    for i, (name, x, ty) in enumerate(CARDS):
        u = prog(tv, ty - 0.1, ty + 0.25)
        if u <= 0: continue
        card(pen, x, 520, 380, 440, u)
        if u > 0.6:
            if i == 0: silk_bolt(pen, x + 20, 470, 1.15)
            elif i == 1: ship(pen, x, 530, 170)
            else: letter_icon(pen, x, 470, 1.2)
            label(pen, (x, 670), name, 44, 255, "palab.ttf", INK, 0)
        ink_cross(pen, x, 500, 120, prog(tv, ty + 0.45, ty + 0.8), ACCENT, 30)
    img = composite(img, pen.result())
    fo = prog(t, D - 0.9, D)
    if fo > 0: img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), ease_io(fo))
    return img


FUN = {f"S{i:03d}": globals()[f"S{i:03d}"] for i in range(1, 15)}

def frame(sid, t):
    s = next(x for x in SC if x["id"] == sid)
    img = FUN[sid](t, s["D"])
    return img


# ---------------------------------------------------------------- audio
SR = 48000
def read_audio(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def synth(kind, dur):
    n = int(dur * SR); t = np.arange(n) / SR; rng = np.random.default_rng(len(kind) * 7 + n % 97)
    def lp(x, a):  # one-pole lowpass
        y = np.empty_like(x); acc = 0.0
        for i in range(0, len(x)):  # small arrays only
            acc += a * (x[i] - acc); y[i] = acc
        return y
    def lp_fast(x, k):  # moving average lowpass
        return np.convolve(x, np.ones(k) / k, mode="same")
    if kind == "slide_down":
        f = np.geomspace(1400, 300, n); ph = np.cumsum(f) / SR * 2 * np.pi
        vib = 1 + 0.02 * np.sin(2 * np.pi * 6 * t)
        return (np.sin(ph * vib) * 0.35 * np.minimum(1, t * 20) * np.minimum(1, (dur - t) * 10)).astype(np.float32)
    if kind == "sad_trombone":
        out = np.zeros(n, np.float32); notes = [(392, 0.32), (370, 0.32), (349, 0.32), (330, 0.9)]; pos = 0
        for f, d in notes:
            m = int(d * SR); tt = np.arange(m) / SR; ff = f * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * tt) * (tt > 0.2))
            ph = np.cumsum(ff) / SR * 2 * np.pi
            w = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * np.minimum(1, tt * 30) * np.minimum(1, (d - tt) * 12)
            out[pos:pos + m] += (w * 0.22)[: max(0, min(m, n - pos))] if pos < n else 0; pos += m
        return out
    if kind in ("wind", "storm", "sea", "sand", "rain"):
        x = rng.standard_normal(n).astype(np.float32)
        if kind == "wind":
            y = lp_fast(x, 60) * 3; env = 0.5 + 0.5 * np.sin(2 * np.pi * 0.4 * t + 1); y *= env * np.minimum(1, t * 3) * np.minimum(1, (dur - t) * 3)
            return (y * 0.5).astype(np.float32)
        if kind == "sea":
            y = lp_fast(x, 120) * 4; env = 0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * t); return (y * env * 0.35 * np.minimum(1, t * 2) * np.minimum(1, (dur - t) * 2)).astype(np.float32)
        if kind == "storm":
            y = lp_fast(x, 40) * 2.5 + (x - lp_fast(x, 4)) * 0.25; env = 0.7 + 0.3 * np.sin(2 * np.pi * 0.42 * t)
            return (y * env * 0.45 * np.minimum(1, t * 4) * np.minimum(1, (dur - t) * 4)).astype(np.float32)
        if kind == "sand":
            y = (x - lp_fast(x, 6)) * 0.08; return (y * np.minimum(1, t * 4) * np.minimum(1, (dur - t) * 4)).astype(np.float32)
    if kind == "drip":
        f = np.geomspace(1800, 700, n); ph = np.cumsum(f) / SR * 2 * np.pi
        return (np.sin(ph) * np.exp(-t * 30) * 0.4).astype(np.float32)
    return np.zeros(n, np.float32)

def sfx_file(name):
    k = ("sfx", name)
    if k not in _C: _C[k] = read_audio(os.path.join(SFXDIR, name + ".wav"))
    return _C[k]

# (scene, local time, sound, gain)  — sounds: library names or synth:<kind>:<dur>
SFX = [
 ("S001", 0.35, "creak", 0.5), ("S001", 0.89, "thud", 0.6), ("S001", 1.05, "synth:sand:2.4", 0.6), ("S001", 2.75, "thud", 0.45),
 ("S002", 0.0, "synth:sea:3.2", 0.55), ("S002", 1.75, "pop", 0.6), ("S002", 1.8, "whoosh_hi", 0.35),
 ("S003", 0.0, "scratch", 0.35), ("S003", 0.95, "whoosh_hi", 0.4), ("S003", 1.3, "whoosh_hi", 0.4), ("S003", 1.65, "whoosh_hi", 0.4),
 ("S004", 0.95, "boing", 0.55), ("S004", 1.5, "pop", 0.55),
 ("S005", 0.0, "whoosh", 0.4), ("S005", 1.0, "sting", 0.45), ("S005", 1.6, "thud", 0.55),
 ("S006", 0.6, "tick", 0.5), ("S006", 0.85, "tick", 0.5), ("S006", 4.85, "synth:slide_down:0.7", 0.35),
 ("S007", 1.8, "synth:wind:3.8", 0.5), ("S007", 2.0, "whoosh", 0.35),
 ("S008", 0.9, "synth:slide_down:1.3", 0.5), ("S008", 2.2, "thud", 0.6), ("S008", 2.5, "ting", 0.4),
 ("S009", 2.47, "whoosh", 0.55), ("S009", 2.47, "synth:wind:1.6", 0.6), ("S009", 2.62, "synth:slide_down:0.6", 0.35), ("S009", 3.45, "synth:sad_trombone:1.9", 0.55),
 ("S010", 0.0, "scratch", 0.3), ("S010", 0.6, "thud", 0.5), ("S010", 1.4, "creak", 0.4),
 ("S011", 0.0, "synth:storm:4.7", 0.6), ("S011", 0.3, "boom", 0.25), ("S011", 2.15, "synth:drip:0.4", 0.7), ("S011", 3.2, "whoosh", 0.4),
 ("S012", 1.81, "thud", 0.45), ("S012", 2.6, "boing", 0.35), ("S012", 3.51, "thud", 0.45), ("S012", 4.3, "boing", 0.35),
 ("S012", 5.25, "thud", 0.45), ("S012", 6.05, "boing", 0.35), ("S012", 7.23, "thud", 0.45), ("S012", 8.03, "boing", 0.35), ("S012", 9.51, "whoosh_hi", 0.55),
 ("S012", 10.03, "ting", 0.4),
 ("S013", 0.48, "scratch", 0.3), ("S013", 1.28, "ding", 0.45), ("S013", 2.98, "steam", 0.3), ("S013", 3.08, "pop", 0.45),
 ("S014", 2.08, "click", 0.5), ("S014", 2.63, "whoosh_hi", 0.4), ("S014", 2.93, "click", 0.5), ("S014", 3.48, "whoosh_hi", 0.4),
 ("S014", 3.78, "click", 0.5), ("S014", 4.33, "whoosh_hi", 0.4),
]

def build_audio(out_wav):
    n = int(TOTAL * SR) + SR; vo = np.zeros(n, np.float32); fx = np.zeros(n, np.float32)
    for s in SC:
        a = read_audio(os.path.join(ROOT, s["vo"])); i = int((s["start"] + LEAD) * SR); vo[i:i + len(a)] += a[: n - i]
    for sid, tl, name, g in SFX:
        s = next(x for x in SC if x["id"] == sid)
        if name.startswith("synth:"):
            _, kind, d = name.split(":"); a = synth(kind, float(d))
        else:
            a = sfx_file(name)
        a = a / max(1e-6, np.abs(a).max()) * g
        i = int((s["start"] + tl) * SR); m = min(len(a), n - i); fx[i:i + m] += a[:m]
    mus = read_audio(MUSIC)[:n]; mu = np.zeros(n, np.float32); mu[:len(mus)] = mus
    mu = mu / max(1e-6, np.abs(mu).max())
    env = np.abs(vo); k = int(0.3 * SR); env = np.convolve(env, np.ones(k) / k, mode="same"); duck = 1 - 0.55 * np.clip(env / (env.max() * 0.15), 0, 1)
    tt = np.arange(n) / SR; fade = np.clip(tt / 1.5, 0, 1) * np.clip((TOTAL - tt) / 1.5, 0, 1)
    mix = vo * 1.0 + fx * 0.55 + mu * 0.16 * duck * fade
    mix = mix[: int(TOTAL * SR)]
    mix = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(mix.tobytes())


# ---------------------------------------------------------------- render
def render_scene(s):
    out = os.path.join(ROOT, "build", f"seg_{s['id']}.mp4")
    if "--only" in sys.argv and s["id"] not in sys.argv[sys.argv.index("--only") + 1].split(","): return out
    n = s["f1"] - s["f0"]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(n):
        img = FUN[s["id"]](i / FPS, s["D"])
        img = paper_grain_overlay(img, 5, 0.035) if s["id"] not in ("S001", "S002", "S011") else img
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait()
    return out

def main():
    os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else "stills"
    if mode == "stills":
        os.makedirs(os.path.join(ROOT, "qc"), exist_ok=True)
        only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
        for s in SC:
            if only and s["id"] not in only: continue
            ims = [FUN[s["id"]](u * s["D"], s["D"]).resize((640, 360), Image.LANCZOS) for u in (0.15, 0.45, 0.8)]
            sheet = Image.new("RGB", (1920, 360)); [sheet.paste(im, (i * 640, 0)) for i, im in enumerate(ims)]
            sheet.save(os.path.join(ROOT, "qc", f"stills_{s['id']}.png"))
        print("stills ok")
        return
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 6
    with Pool(jobs) as pool:
        segs = pool.map(render_scene, sorted(SC, key=lambda s: -(s["f1"] - s["f0"])))
    lst = os.path.join(ROOT, "build", "segs.txt")
    with open(lst, "w") as f:
        for s in SC: f.write(f"file 'seg_{s['id']}.mp4'\n")
    wav = os.path.join(ROOT, "build", "mix_raw.wav"); build_audio(wav)
    out = os.path.join(ROOT, "EP002_test_1min_tornaviaje.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    # SRT + timing record
    def ts(x): h = int(x // 3600); m = int(x % 3600 // 60); s_ = x % 60; return f"{h:02d}:{m:02d}:{int(s_):02d},{int(round((s_ % 1) * 1000)):03d}".replace(",1000", ",999")
    with open(os.path.join(ROOT, "EP002_test_1min_tornaviaje.srt"), "w", encoding="utf-8") as f:
        for i, (s, d) in enumerate(zip(SC, LINE_DUR), 1):
            a = s["start"] + LEAD; f.write(f"{i}\n{ts(a)} --> {ts(a + d)}\n{TEXT[i - 1]}\n\n")
    json.dump([{k: s[k] for k in ("id", "start", "D")} | {"text": TEXT[i]} for i, s in enumerate(SC)],
              open(os.path.join(ROOT, "timing_actual.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("done", out, f"{TOTAL:.2f}s")

if __name__ == "__main__":
    main()
