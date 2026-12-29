# -*- coding: utf-8 -*-
"""EP008 Numancia — shots for P1–P8 (script lines 8–142). Each entry: (end time, fn, (mood, atm), gags).
Times come from the real voice (02_VOICEOVER/timings.json). Gag tuples: see meme8.py.
Serious passages (hunger, the fire, captives, slavery) carry no gags."""
import math, os, random
from PIL import Image
from stage import *
import cast_n, arms
from arms import kit, scutum, caetra, pole_weapon, sword, standard, torch, trumpet, elephant
from b01 import stamp, F, cache

HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(HERE)
import json
TL = {d["line"]: d for d in json.load(open(os.path.join(EP, "02_VOICEOVER", "timings.json"), encoding="utf-8"))["lines"]}
MAPS = r"D:\claude\episodes\EP003_hispania_romana\maps"; GFX3 = r"D:\claude\episodes\EP003_hispania_romana\gfx"
def L0(n): return TL[n]["start"]
def L1(n): return TL[n]["end"]
def wt(n, word, occ=1):
    d = TL[n]; txt = d["text"]; i = -1
    for _ in range(occ): i = txt.find(word, i + 1)
    if i < 0: raise KeyError((n, word))
    return d["voStart"] + (d["voEnd"] - d["voStart"]) * i / max(1, len(txt))

ROM, NM, NF = cast_n.ROMANS * 2, cast_n.NUM_M * 3, cast_n.NUM_F * 4   # cyclic pools
CAST.update({
    "viriato": dict(sex="m", age=40, skin=SKIN[2], hair=(40, 30, 24), head="long", beard="full", dress="tunic", cloth=(110, 96, 78), cloak=(70, 60, 50), torque=True,
                    belt=(90, 60, 40), sleeve="short", hose=(110, 90, 64), shoe=(90, 60, 40), build=1.15),
    "joven_r": dict(sex="m", age=19, skin=SKIN[0], hair=(110, 80, 50), head="short", dress="tunic", cloth=(214, 200, 168), belt=(150, 120, 80), sleeve="short",
                    hose=(232, 190, 150), shoe=(120, 80, 50)),
    "joven_r2": dict(sex="m", age=20, skin=SKIN[2], hair=(40, 30, 24), head="curly", dress="tunic", cloth=(170, 160, 128), belt=(110, 80, 50), sleeve="short",
                     hose=(196, 146, 104), shoe=(120, 80, 50)),
    "apiano": dict(sex="m", age=60, skin=SKIN[1], hair=(190, 186, 178), head="short", beard="white", dress="robe", cloth=(214, 204, 176), toga=True, toga_col=(150, 120, 90),
                   belt=(214, 204, 176), sleeve="long", shoe=(120, 80, 50)),
    "schulten": dict(sex="m", age=35, skin=SKIN[0], hair=(150, 110, 60), head="hat", hat=(214, 196, 150), beard="short", dress="shirt", cloth=(220, 214, 196), belt=(120, 90, 60),
                     sleeve="long", hose=(150, 130, 100), shoe=(80, 60, 44)),
    "cervantes": dict(sex="m", age=56, skin=SKIN[0], hair=(150, 130, 110), head="short", beard="short", dress="tunic", cloth=(40, 36, 40), trim=(240, 236, 226), cloak=(30, 28, 32),
                      belt=(40, 36, 40), sleeve="long", hose=(40, 36, 40), shoe=(30, 26, 24)),
    "trajano": dict(sex="m", age=50, skin=SKIN[1], hair=(120, 110, 100), head="short", dress="tunic", cloth=(120, 40, 100), cuirass=True, cloak=(110, 30, 90), trim=(214, 170, 80),
                    belt=(196, 150, 70), sleeve="short", hose=(214, 168, 126), shoe=(120, 80, 50)),
    "turista": dict(sex="f", age=30, skin=SKIN[1], hair=(70, 44, 30), head="bun", dress="shirt", cloth=(70, 130, 170), belt=(70, 130, 170), sleeve="short", hose=(60, 70, 100), shoe=(230, 230, 226)),
    "turista2": dict(sex="m", age=62, skin=SKIN[0], hair=(200, 196, 188), head="cap", cap=(200, 70, 50), dress="shirt", cloth=(210, 190, 120), belt=(210, 190, 120), sleeve="short", hose=(90, 84, 76), shoe=(60, 50, 44)),
    "nina_hoy": dict(sex="f", age=9, skin=SKIN[1], hair=(90, 60, 36), head="braid", dress="shirt", cloth=(230, 120, 140), belt=(230, 120, 140), sleeve="short", hose=(70, 90, 130), shoe=(230, 230, 226)),
})


# ------------------------------------------------------------------ builders
def R_(who, x, g, h, d=1, act="idle", sh="scutum", wp="pilum", **k): return Hum(who, x, g, h, d, act, post=kit(sh, wp, h, d, ang=k.pop("ang", None)), keep_who=True, **k)
def C_(who, x, g, h, d=1, act="idle", sh="caetra", wp="falcata", **k): return Hum(who, x, g, h, d, act, post=kit(sh, wp, h, d, ang=k.pop("ang", None)), keep_who=True, **k)
def P_(who, x, g, h, d=1, act="idle", **k): return Hum(who, x, g, h, d, act, keep_who=True, **k)


def mapimg(name, *ovs):
    def load():
        im = Image.open(os.path.join(MAPS, name + ".png")).convert("RGBA").resize((W, H), Image.LANCZOS)
        for o in ovs: im.alpha_composite(Image.open(os.path.join(MAPS, o + ".png")).convert("RGBA").resize((W, H), Image.LANCZOS))
        return im.convert("RGB")
    return cache("map:" + name + "+" + "+".join(ovs), load)


class Shot:
    """declarative shot: background + actors + overlays; stamps/tags at absolute voice times"""
    def __init__(self, bg, acts=(), cam_=(1.0, 1.06, 0.5, 0.5), key="day", under=None, over=None, top=None, stamps=(), img_fx=None, name="shot", dark=0.0):
        self.bg, self.acts, self.cam_, self.key, self.under, self.over, self.top, self.stamps, self.img_fx, self.dark = bg, acts, cam_, key, under, over, top, stamps, img_fx, dark
        self.__name__ = name; self.start = 0.0
    def __call__(self, t, D):
        st = self.start
        def top(pen, t, D):
            if self.top: self.top(pen, t, D)
            for s in self.stamps:
                lines, at, x, y = s[:4]; size = s[4] if len(s) > 4 else 56
                stamp(pen, x, y, lines if isinstance(lines, list) else [lines], prog(t, at - st - 0.15, at - st + 0.45), size=size)
        bg = self.bg
        if isinstance(bg, tuple): bg = (lambda nm, ov: (lambda t: mapimg(nm, *ov)))(bg[0], bg[1:])
        return SCN(bg, self.acts, under=self.under, over=self.over, img_fx=self.img_fx, cam_=self.cam_, top=top, key=self.key, dark=self.dark)(t, D)


def flames(n, x0, x1, y, size, seed=0):
    def f(pen, t, D):
        r = random.Random(seed)
        for k in range(n):
            x = r.uniform(x0, x1); yy = y + r.uniform(-30, 30)
            flame(pen, x, yy, size * r.uniform(0.7, 1.3), t, seed=k + seed)
            smoke(pen, x, yy - size, t, seed=k, col=(60, 50, 50), alpha=120, n=7, rise=70, size=size * 0.4)
    return f


def tablet(pen, cx, cy, u, lines=8, w=520, h=360, bronze=True):
    if u <= 0: return
    a = int(255 * clamp(u * 2)); s = 0.85 + 0.15 * back_out(clamp(u * 1.5)); w *= s; h *= s
    col = (180, 136, 70, a) if bronze else (232, 216, 180, a)
    pen.poly([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)], fill=col, outline=OUT + (a,), w=4)
    for k in range(lines):
        y = cy - h / 2 + 40 * s + k * (h - 80 * s) / max(1, lines - 1)
        pen.line([(cx - w / 2 + 40 * s, y), (cx + w / 2 - 40 * s - (k % 3) * 40, y)], (110, 76, 40, a), 4)
    for (x, y) in ((cx - w / 2 + 16, cy - h / 2 + 16), (cx + w / 2 - 16, cy - h / 2 + 16), (cx - w / 2 + 16, cy + h / 2 - 16), (cx + w / 2 - 16, cy + h / 2 - 16)):
        pen.ellipse(x, y, 7, 7, fill=(110, 80, 40, a), outline=None, w=0)


def tessera(pen, cx, cy, u, kind="boar"):
    """Celtiberian bronze hospitality token: a boar, or two clasped hands"""
    if u <= 0: return
    s = (0.7 + 0.3 * back_out(clamp(u * 1.4))) * 1.0; bz = (190, 146, 70)
    if kind == "boar":
        pen.poly([(cx - 160 * s, cy + 40 * s), (cx - 170 * s, cy - 20 * s), (cx - 100 * s, cy - 70 * s), (cx + 60 * s, cy - 76 * s), (cx + 150 * s, cy - 40 * s), (cx + 190 * s, cy - 10 * s),
                  (cx + 160 * s, cy + 20 * s), (cx + 120 * s, cy + 30 * s), (cx + 110 * s, cy + 90 * s), (cx + 70 * s, cy + 90 * s), (cx + 60 * s, cy + 40 * s), (cx - 60 * s, cy + 40 * s),
                  (cx - 70 * s, cy + 90 * s), (cx - 110 * s, cy + 90 * s)], fill=bz, outline=OUT, w=4)
        for k in range(5): pen.line([(cx - 80 * s + k * 40 * s, cy - 40 * s), (cx - 70 * s + k * 40 * s, cy - 10 * s)], (130, 96, 40), 4)
        pen.ellipse(cx + 130 * s, cy - 36 * s, 8 * s, 8 * s, fill=OUT, outline=None, w=0)
    else:
        for sg in (-1, 1):
            pen.poly([(cx + sg * 180 * s, cy - 40 * s), (cx + sg * 30 * s, cy - 50 * s), (cx - sg * 30 * s, cy - 20 * s), (cx - sg * 10 * s, cy + 30 * s), (cx + sg * 180 * s, cy + 40 * s)], fill=bz, outline=OUT, w=4)
        for k in range(4): pen.line([(cx - 40 * s + k * 26 * s, cy - 40 * s), (cx - 30 * s + k * 26 * s, cy + 20 * s)], (130, 96, 40), 4)


def vase(pen, cx, base, s, motif="horse"):
    pts = [(cx - 70 * s, base), (cx + 70 * s, base), (cx + 110 * s, base - 120 * s), (cx + 70 * s, base - 220 * s), (cx + 50 * s, base - 260 * s), (cx - 50 * s, base - 260 * s),
           (cx - 70 * s, base - 220 * s), (cx - 110 * s, base - 120 * s)]
    pen.poly(pts, fill=(222, 186, 140), outline=OUT, w=4)
    for y in (base - 60 * s, base - 200 * s): pen.line([(cx - 96 * s, y), (cx + 96 * s, y)], (150, 60, 40), 6)
    if motif == "horse":
        pen.poly([(cx - 60 * s, base - 100 * s), (cx - 50 * s, base - 140 * s), (cx + 30 * s, base - 140 * s), (cx + 50 * s, base - 170 * s), (cx + 66 * s, base - 160 * s),
                  (cx + 50 * s, base - 130 * s), (cx + 40 * s, base - 100 * s)], fill=(110, 50, 34), outline=None)
        for dx in (-50, -30, 20, 36): pen.line([(cx + dx * s, base - 102 * s), (cx + dx * s, base - 76 * s)], (110, 50, 34), 6)
    else:
        for k in range(3):
            x = cx - 50 * s + k * 50 * s; pen.ellipse(x, base - 150 * s, 10 * s, 10 * s, fill=(110, 50, 34), outline=None, w=0)
            pen.line([(x, base - 140 * s), (x, base - 96 * s)], (110, 50, 34), 6); pen.line([(x - 16 * s, base - 120 * s), (x + 16 * s, base - 120 * s)], (110, 50, 34), 5)


def clock(pen, cx, cy, r, t, u=1.0):
    if u <= 0: return
    pen.ellipse(cx, cy, r, r, fill=(240, 230, 204), outline=OUT, w=5)
    for k in range(12):
        a = k * math.pi / 6; pen.line([(cx + math.cos(a) * r * 0.82, cy + math.sin(a) * r * 0.82), (cx + math.cos(a) * r * 0.94, cy + math.sin(a) * r * 0.94)], OUT, 4)
    a = t * 2.0; pen.line([(cx, cy), (cx + math.sin(a) * r * 0.75, cy - math.cos(a) * r * 0.75)], (160, 40, 34), 6)
    pen.line([(cx, cy), (cx + math.sin(a / 12) * r * 0.5, cy - math.cos(a / 12) * r * 0.5)], OUT, 8)


def coins_hole(pen, t, D):
    pen.ellipse(960, 900, 380, 90, fill=(30, 22, 20), outline=OUT, w=5)
    r = random.Random(4)
    for k in range(26):
        ph = (t * 0.8 + r.random()) % 1.0; x = 960 + r.uniform(-300, 300) * (1 - ph * 0.6); y = 120 + ph * 780
        if ph < 0.96: pen.ellipse(x, y, 22, 10 + 8 * abs(math.sin(t * 6 + k)), fill=(220, 180, 70), outline=OUT, w=2)
    for k in range(8):
        ph = (t * 0.6 + k / 8) % 1.0; x = 700 + k * 70; y = 140 + ph * 740
        if ph < 0.95: pen.poly([(x - 10, y), (x + 10, y), (x + 8, y + 40), (x - 8, y + 40)], fill=(170, 46, 40), outline=OUT, w=2)   # tiny soldiers falling


def laurel(pen, o, t):
    hx, hy = o["head"]
    for sg in (-1, 1):
        for k in range(5):
            a = math.pi * (0.6 + 0.08 * k) * sg; x = hx + sg * 30 - sg * k * 8; y = hy - 30 + k * 6
            pen.ellipse(x, y, 10, 5, fill=(90, 140, 70), outline=OUT, w=1.5)


TEXT = lambda pen, x, y, s, size, u, col=(250, 238, 210): pen.text((x, y), s, F("BOOKOSB.TTF", size * (0.8 + 0.2 * back_out(clamp(u)))), fill=col, alpha=int(255 * clamp(u * 2))) if u > 0 else None


def cartago_bg(t):
    img = sky("dusk", t).convert("RGBA"); pen = Pen()
    ridge(pen, 640, 30, (120, 86, 90), seed=5)
    for k in range(12):
        x = 200 + k * 140; hh = 120 + (k * 53) % 130
        pen.poly([(x, 760), (x + 120, 760), (x + 120, 760 - hh), (x + 60, 760 - hh - 40), (x, 760 - hh)], fill=(52, 34, 40), outline=None)
    pen.poly([(-50, 760), (W + 50, 760), (W + 50, H + 50), (-50, H + 50)], fill=(84, 60, 56), outline=None)
    for k in range(7): flame(pen, 300 + k * 230, 720 - (k % 3) * 60, 160 + (k % 3) * 50, t, seed=k)
    for k in range(5): smoke(pen, 340 + k * 300, 560, t, seed=k, col=(70, 56, 56), alpha=110, n=9, rise=60, size=50)
    img.alpha_composite(pen.result()); return img.convert("RGB")


# =================================================================== the shot list
S = []
def add(end, fn, look=("day", None), gags=()): S.append((end, fn, look, list(gags)))

# ---------------- P1 contexto (8–24)
add(L1(8), Shot(("mediterraneo",), cam_=(1.0, 1.08, 0.42, 0.55), name="ctx_map", stamps=[("Hispania", L0(8) + 0.6, 960, 140)]), ("paper", None))
add(L1(9), Shot("llanura", [R_(ROM[i], 300 + i * 260, 1000 + (i % 2) * 16, 360, 1, "idle", view="front34") for i in range(6)], cam_=(1.1, 1.0, 0.5, 0.7), name="ctx_siglo",
                stamps=[(["siglo II", "antes de Cristo"], L0(9) + 0.3, 960, 150, 60)]), ("day", None))
add(wt(10, "pero el interior") - 0.1, Shot(("iberia_clean", "ov_provincias"), cam_=(1.0, 1.1, 0.6, 0.6), name="ctx_costa"), ("paper", None), [("punch", L0(10) + 0.2, 0.05)])
add(L1(10), Shot(("iberia_clean", "ov_provincias", "ov_libre"), cam_=(1.1, 1.2, 0.45, 0.45), name="ctx_libre"), ("paper", None), [("punch", wt(10, "pueblos libres"), 0.07)])
add(L1(11), Shot(("iberia_clean", "ov_celtiberos_b"), cam_=(1.2, 1.35, 0.55, 0.38), name="ctx_celtib"), ("paper", None))
add(wt(12, "junto al actual") - 0.1, Shot("numancia", [], cam_=(1.0, 1.25, 0.5, 0.45), name="ctx_numancia",
                                      stamps=[(["cerro de la Muela"], wt(12, "cerro"), 960, 140, 54)]), ("day", None))
add(L1(12), Shot(("iberia_clean", "ov_numancia"), cam_=(1.5, 2.0, 0.52, 0.3), name="ctx_garray", stamps=[(["Garray", "a pocos km de Soria"], wt(12, "Garray"), 960, 980, 50)]), ("paper", None))
add(L1(13), Shot("numancia", [], cam_=(1.4, 1.5, 0.85, 0.78), name="ctx_rios", stamps=[("Duero", wt(13, "Duero"), 560, 960, 46), ("Merdancho", wt(13, "Merdancho"), 1500, 700, 46)]), ("day", None))
add(L1(14), Shot("numancia", [C_("guerrero", 960, 1040, 520, 1, view="back34", sh=None, wp="spear")], cam_=(1.0, 1.04, 0.5, 0.5), name="ctx_vista"), ("day", "dust"))
add(L1(15), Shot("llanura", [R_(ROM[0], 560, 1010, 420, 1, "idle", brow="angry"), C_(NM[0], 1360, 1010, 420, -1, "idle", brow="angry", wp="spear")], cam_=(1.05, 1.1, 0.5, 0.7),
                 name="ctx_enfrentaban"), ("day", None), [("s", "anger", 640, 450, L0(15) + 0.5, L1(15)), ("s", "anger", 1300, 450, L0(15) + 0.9, L1(15))])
add(wt(16, "un gobernador") - 0.1, Shot("numancia_dusk", [], cam_=(1.2, 1.1, 0.5, 0.5), name="ctx_179", stamps=[(["179 antes de Cristo"], wt(16, "179"), 960, 160, 64)]), ("warm", None))
add(L1(16), Shot("campamento", [P_("graco_padre", 760, 1010, 440, 1, "talk", view="front34"), P_("anciano_n", 1220, 1010, 420, -1, "listen", view="front34")], cam_=(1.1, 1.15, 0.5, 0.7),
                 name="ctx_graco", stamps=[(["Tiberio Sempronio Graco"], wt(16, "Tiberio"), 760, 150, 50)]), ("day", None))
add(L1(17), Shot("llanura", [P_(NM[1], 400, 1000, 400, 1, "give", item="sack", at=0.5), P_("graco_padre", 1300, 1000, 420, -1, "idle", mouth="smile")] +
                 [C_(NM[5 + i], 160 - i * 140, 1010, 380, 1, "walk", wp="spear", stop=260 + i * 0) for i in range(2)], cam_=(1.05, 1.1, 0.5, 0.7), name="ctx_tributos"), ("day", None),
    [("b", 520, 560, "¿Tributos?\nVale...", wt(17, "pagar"), wt(17, "a cambio"), "l"), ("b", 1260, 560, "Y paz.", wt(17, "a cambio"), L1(17), "r")])
add(wt(18, "las ciudades") - 0.1, Shot("senado", [], cam_=(1.0, 1.0, 0.5, 0.5), name="ctx_clausula_t", top=lambda pen, t, D: tablet(pen, 960, 520, prog(t, 0.1, 0.6))), ("hall", None),
    [("punch", wt(18, "condición"), 0.06)])
add(L1(18), Shot("segeda", [P_("graco_padre", 700, 1010, 430, 1, "point", view="side"), P_(NM[6], 1200, 1010, 420, -1, "idle", view="front34", brow="raised")], cam_=(1.1, 1.15, 0.45, 0.7),
                 name="ctx_murallas"), ("day", None),
    [("b", 760, 520, "¡Nada de murallas\nnuevas!", wt(18, "las ciudades"), wt(18, "murallas") + 0.6, "l"), ("b", 1170, 560, "¿Ni una\npequeñita?", wt(18, "murallas") + 0.6, L1(18) + 0.3, "r")])
add(L1(19), Shot("calle_n", [P_(NM[i], 300 + i * 330, 1000, 380, 1 if i % 2 else -1, ["talk", "laugh", "listen", "talk", "idle"][i], view="front34") for i in range(5)], cam_=(1.05, 1.1, 0.5, 0.7),
                 name="ctx_paz", stamps=[(["25 años de paz"], L0(19) + 0.3, 960, 150)]), ("day", None), [("s", "music", 300, 400, L0(19) + 0.4, L1(19))])
add(L1(20), Shot("muralla_dusk", [], cam_=(1.0, 1.25, 0.5, 0.4), name="ctx_clausula", over=None, dark=0.1), ("warm", None), [("punch", wt(20, "una de las guerras"), 0.08), ("shake", wt(20, "guerras"), 0.4, 10)])
add(L1(21), Shot("parch", [], cam_=(1.0, 1.0, 0.5, 0.5), name="cta_pausa", top=lambda pen, t, D: TEXT(pen, 960, 540, "Antes de seguir...", 90, prog(t, 0.0, 0.4), (80, 50, 36))), ("paper", None))
add(L1(22), Shot("roma", [], cam_=(1.0, 1.08, 0.5, 0.5), name="cta_serie", stamps=[(["Serie: la Hispania romana"], L0(22) + 0.2, 960, 150)]), ("day", None))
def _sub(pen, t, D):
    k = pop(t, 0.3); cx, cy = 960, 560
    if k > 0:
        pen.poly([(cx - 300 * k, cy - 70 * k), (cx + 300 * k, cy - 70 * k), (cx + 300 * k, cy + 70 * k), (cx - 300 * k, cy + 70 * k)], fill=(176, 50, 40), outline=OUT, w=4)
        pen.text((cx, cy), "SUSCRÍBETE", F("BOOKOSB.TTF", 70 * k), fill=(250, 240, 226))
    if t > D * 0.55:
        pen.poly([(cx - 300, cy - 70), (cx + 300, cy - 70), (cx + 300, cy + 70), (cx - 300, cy + 70)], fill=(110, 100, 96), outline=OUT, w=4)
        pen.text((cx, cy), "SUSCRITO", F("BOOKOSB.TTF", 70), fill=(240, 236, 226))
        a = math.sin(t * 16) * 18; r_ = math.radians(a); bx, by = cx, cy + 190
        Rt = lambda px, py: (bx + px * math.cos(r_) - py * math.sin(r_), by + px * math.sin(r_) + py * math.cos(r_))
        pen.poly([Rt(-44, 40), Rt(44, 40), Rt(34, -14), Rt(0, -46), Rt(-34, -14)], fill=(220, 180, 70), outline=OUT, w=4)
add(L1(23), Shot("parch", [], name="cta_sub", top=_sub), ("paper", None),
    [("sun", 960, 560, L0(23) + 0.3, L1(23)), ("punch", L0(23) + 0.3, 0.08), ("punch", L0(23) + (L1(23) - L0(23)) * 0.55, 0.06), ("sfx", L0(23) + (L1(23) - L0(23)) * 0.55, "file:ding", 0.35)])
add(L1(24), Shot("numancia", [C_(NM[7], 700, 1010, 400, 1, "walk", wp="spear", stop=1300, per=1.0), P_(NF[0], 480, 1014, 380, 1, "walk", stop=1080, per=1.0)], cam_=(1.0, 1.2, 0.5, 0.45),
                 name="cta_subamos"), ("day", "dust"))

# ---------------- P2 los numantinos (25–40)
add(L1(25), Shot("calle_n", [P_(n_, 260 + i * 280, 1000 + (i % 2) * 12, 380, 1 if i < 3 else -1, "idle", view="front", brow="raised") for i, n_ in enumerate(NM[8:11] + NF[1:4])],
                 cam_=(1.05, 1.12, 0.5, 0.7), name="num_quienes"), ("day", None), [("s", "?", 960, 300, L0(25) + 0.3, L1(25))])
add(wt(26, "una mezcla") - 0.1, Shot("senado", [P_("senador2", 700, 1000, 440, 1, "talk", view="front34"), P_("senador1", 1200, 1000, 430, -1, "listen", view="front34")], name="num_celtib_rom",
                                    cam_=(1.05, 1.1, 0.5, 0.65)), ("hall", None), [("b", 760, 460, "Celtíberos.", wt(26, "celtíberos") - 0.3, wt(26, "una mezcla"), "l")])
add(L1(26), Shot(("iberia_clean", "celtiberos"), cam_=(1.1, 1.3, 0.5, 0.45), name="num_mezcla",
                 stamps=[("celtas", wt(26, "celta"), 640, 160, 48), ("íberos", wt(26, "íbera"), 1280, 160, 48)]), ("paper", None))
add(L1(27), Shot(("iberia_clean", "ov_celtiberos_b"), cam_=(1.4, 1.6, 0.55, 0.35), name="num_arevacos", stamps=[(["arévacos"], wt(27, "arévacos"), 960, 150, 64)]), ("paper", None))
add(L1(28), Shot("numancia", [], cam_=(1.2, 1.5, 0.5, 0.35), name="num_no_aldea"), ("day", None), [("punch", L0(28) + 0.3, 0.07)])
add(L1(29), Shot("calle_n", [P_(n_, 200 + i * 300, 1000 + (i % 3) * 10, 370, 1 if i % 2 else -1, "walk", stop=None, per=1.1, phase=i * 0.3) for i, n_ in enumerate(NM[11:15] + NF[4:6])],
                 cam_=(1.1, 1.05, 0.5, 0.65), name="num_calles"), ("day", "dust"))
add(L1(30), Shot("corral", [P_(NM[15], 500, 1000, 380, 1, "hoe"), P_(NF[6], 1300, 1004, 360, -1, "milk"), Ani("cabra", 1500, 1010, 1.0, -1), Ani("oveja", 900, 1020, 1.0, 1, head_down=0.4)],
                 cam_=(1.05, 1.1, 0.5, 0.7), name="num_ganado", stamps=[("ganado · cereal · hierro", L0(30) + 0.2, 960, 150, 48)]), ("day", None))
add(wt(31, "sus espadas") - 0.1, Shot("forge", [P_("herrero_n", 900, 1000, 470, 1, "hammer")], cam_=(1.2, 1.3, 0.48, 0.62), name="num_herreros", key="ember"), ("warm", "embers"))
add(L1(31), Shot("campamento", [R_(ROM[2], 800, 1010, 460, 1, "idle", sh=None, wp="falcata", ang=60, view="side", brow="raised"), C_(NM[16], 1250, 1010, 440, -1, "idle", sh=None, wp=None, brow="angry")],
                 cam_=(1.1, 1.15, 0.5, 0.7), name="num_copiar"), ("day", None),
    [("b", 860, 480, "Me la quedo.", wt(31, "copiando") - 0.5, L1(31), "l"), ("s", "anger", 1240, 420, wt(31, "copiando"), L1(31))])
add(L1(32), Shot("casa_celt", [P_("anciano_n", 560 + i * 260, 1010, 400, 1 if i < 2 else -1, "sit" if i != 1 else "talk", view="front34" if i == 1 else "side") for i in range(4)],
                 cam_=(1.05, 1.1, 0.5, 0.65), name="num_consejo", key="ember", stamps=[("consejo de ancianos", wt(32, "consejo"), 960, 140, 48)]), ("candle", "embers"))
add(wt(33, "a veces con forma") - 0.1, Shot("parch", [P_(NM[17], 640, 1000, 440, 1, "give", item="bread", at=0.6), P_(NM[18], 1280, 1000, 440, -1, "idle", mouth="smile")],
                                        cam_=(1.05, 1.05, 0.5, 0.6), name="num_hospit"), ("paper", None), [("s", "spark", 960, 420, wt(33, "pactos"), wt(33, "a veces"))])
add(L1(33), Shot("parch", [], name="num_tesera", top=lambda pen, t, D: (tessera(pen, 640, 540, prog(t, 0.1, 0.6), "boar"), tessera(pen, 1300, 540, prog(t, 1.4, 1.9), "hands")),
                 stamps=[("tésera de hospitalidad", wt(33, "piezas"), 960, 150, 52)]), ("paper", None), [("s", "spark", 1300, 420, wt(33, "manos"), L1(33))])
add(L1(34), Shot("calle_n_dusk", [P_(NM[19], 760, 1000, 420, 1, "idle", view="front34", brow="focused"), P_(NF[7], 1180, 1004, 400, -1, "idle", view="front34", brow="focused")],
                 cam_=(1.15, 1.25, 0.5, 0.55), name="num_palabra", stamps=[("la palabra dada", wt(34, "palabra"), 960, 140, 52)]), ("warm", None))
add(L1(35), Shot("casa_celt", [P_("alfarera", 900, 1000, 440, 1, "knead")], cam_=(1.1, 1.2, 0.6, 0.6), name="num_ceramica", key="interior",
                 under=lambda pen, t, D: vase(pen, 1320, 990, 0.7)), ("warm", None))
add(wt(36, "e incluso trompas") - 0.1, Shot("museo", [], cam_=(1.0, 1.0, 0.5, 0.5), name="num_vasos",
                                         top=lambda pen, t, D: (vase(pen, 640, 900, 1.6 * min(1, 0.6 + t), "horse"), vase(pen, 1280, 900, 1.6 * min(1, 0.4 + t * 0.8), "warriors"))), ("hall", None))
add(L1(36), Shot("muralla", [C_(NM[20 + i], 560 + i * 400, 630, 330, 1, "idle", sh=None, wp="trumpet", view="side") for i in range(3)], cam_=(1.4, 1.5, 0.5, 0.38), name="num_trompas"),
    ("day", None), [("s", "music", 700, 260, wt(36, "trompas"), L1(36)), ("shake", wt(36, "asustar"), 0.4, 8), ("sfx", wt(36, "trompas"), "synth:horn:1.6", 0.35)])
add(L1(37), Shot("llanura_snow", [], cam_=(1.0, 1.15, 0.5, 0.5), name="clima"), ("day", None), [("punch", wt(37, "el clima"), 0.08), ("sfx", L0(37), "synth:wind:4.0", 0.4)])
def snowfx(n=140):
    def f(pen, t, D): snow(pen, t, n, seed=3)
    return f
add(L1(38), Shot("numancia_snow", [], over=snowfx(), cam_=(1.0, 1.1, 0.5, 0.45), name="clima_invierno"), ("day", None), [("sfx", L0(38), "synth:wind:4.0", 0.4)])
add(L1(39), Shot("calle_n_snow", [C_(NM[21], 700, 1000, 420, 1, "idle", view="front34", sh=None, wp="spear", mouth="smile"), P_(NF[8], 1200, 1004, 400, -1, "laugh", view="front34")],
                 over=snowfx(100), cam_=(1.05, 1.1, 0.5, 0.65), name="clima_numantinos"), ("day", None), [("b", 760, 480, "¿Frío?\n¿Qué frío?", L0(39) + 0.2, L1(39), "l")])
add(L1(40), Shot("campamento_snow", [R_(ROM[i], 500 + i * 450, 1010, 420, 1 if i % 2 else -1, "worried", view="front34", sweat=True) for i in range(3)], over=snowfx(160),
                 cam_=(1.05, 1.12, 0.5, 0.65), name="clima_romanos"), ("day", None),
    [("b", 560, 460, "¡Brrr!", wt(40, "no") - 0.3, L1(40) + 0.3, "l"), ("s", "sweat", 980, 420, wt(40, "Italia"), L1(40) + 0.3), ("punch", wt(40, "no"), 0.06)])

# ---------------- P3 Segeda, 1 de enero, elefantes (41–56)
add(L1(41), Shot(("iberia_clean", "ov_segeda"), cam_=(1.5, 1.9, 0.56, 0.34), name="seg_mapa", stamps=[(["Segeda"], wt(41, "Segeda"), 960, 150, 64)]), ("paper", None))
add(L1(42), Shot("segeda", [P_(NM[22 + i], 960 + i * 180, 760 - 0, 220, 1, "hammer", seed=i) for i in range(3)] + [P_(NM[25], 1640, 1000, 360, -1, "carry_still", item="sack")],
                 cam_=(1.0, 1.08, 0.55, 0.55), name="seg_amplia", stamps=[("154 antes de Cristo", L0(42) + 0.4, 960, 140, 50)]), ("day", "dust"), [("sfx", L0(42) + 0.5, "file:clank", 0.2), ("sfx", L0(42) + 1.6, "file:clank", 0.2)])
add(L1(43), Shot("segeda", [R_(ROM[3], 500, 1010, 440, 1, "point", sh="scutum", wp=None), P_(NM[26], 1300, 1010, 420, -1, "idle", view="front34", brow="raised")],
                 cam_=(1.1, 1.15, 0.45, 0.72), name="seg_exige"), ("day", None), [("b", 560, 440, "¡Parad\nlas obras!", wt(43, "exigió"), L1(43), "l")])
add(L1(44), Shot("segeda", [P_(NM[26], 960, 1030, 520, -1, "idle", view="front", brow="focused", mouth="line")], cam_=(1.3, 1.35, 0.5, 0.62), name="seg_no"), ("day", None),
    [("b", 1000, 330, "No.", L0(44) + 0.1, L1(44) + 0.4, "l"), ("punch", L0(44) + 0.1, 0.1), ("sfx", L0(44) + 0.05, "file:scratch", 0.35)])
add(L1(45), Shot("senado", [P_("senador%d" % (1 + i % 3), 400 + i * 380, 1000, 430, 1 if i < 2 else -1, "worried", view="front34", anger=True, brow="angry") for i in range(4)],
                 cam_=(1.0, 1.05, 0.5, 0.65), name="seg_desafio"), ("hall", None), [("shake", L0(45) + 0.4, 0.4, 10), ("b", 440, 420, "¡¿Cómo?!", L0(45) + 0.3, L1(45), "l")])
add(L1(46), Shot("roma", [], cam_=(1.0, 1.15, 0.5, 0.5), name="seg_urgente"), ("day", None), [("s", "!", 960, 300, wt(46, "algo que todavía"), L1(46)), ("punch", wt(46, "algo"), 0.06)])
def cal(month, day_, u):
    def f(pen, t, D):
        k = u(t); pen.poly([(760, 300), (1160, 300), (1160, 760), (760, 760)], fill=(244, 236, 214), outline=OUT, w=5)
        pen.poly([(760, 300), (1160, 300), (1160, 400), (760, 400)], fill=(176, 50, 40), outline=OUT, w=5)
        pen.text((960, 350), month(t), F("BOOKOSB.TTF", 56), fill=(250, 240, 226))
        pen.text((960, 590), day_(t), F("BOOKOSB.TTF", 210), fill=(60, 40, 30))
    return f
add(L1(47), Shot("parch", [], name="ene_primavera", top=cal(lambda t: "MARZO", lambda t: "15", lambda t: 1), stamps=[("los cónsules empezaban en primavera", L0(47) + 0.2, 960, 880, 42)]), ("paper", None))
flip = wt(48, "uno de enero")
add(L1(48), Shot("parch", [], name="ene_flip", top=cal(lambda t: "MARZO" if t < flip - L0(48) else "ENERO", lambda t: "15" if t < flip - L0(48) else "1", lambda t: 1),
                 stamps=[("153 antes de Cristo", wt(48, "153"), 960, 150, 52)]), ("paper", None),
    [("punch", flip, 0.12), ("sun", 960, 520, flip, L1(48)), ("sfx", flip - 0.05, "file:scratch", 0.3)])
add(L1(49), Shot("senado", [P_("senador3", 960, 1010, 460, 1, "talk", view="front34")], cam_=(1.1, 1.2, 0.5, 0.6), name="ene_historiadores"), ("hall", None))
add(L1(50), Shot("calle_n_dusk", [P_("nina_hoy", 760, 1010, 300, 1, "dance"), P_("turista", 1060, 1010, 400, -1, "laugh", view="front34"), P_("turista2", 1360, 1010, 410, -1, "laugh", view="front34")],
                 cam_=(1.05, 1.1, 0.5, 0.65), name="ene_hoy", over=lambda pen, t, D: [sparks(pen, 300 + k * 330, 260, t, 10, seed=k) for k in range(5)]), ("warm", None),
    [("b", 1100, 440, "¡Feliz\nAño Nuevo!", wt(50, "Año Nuevo") - 0.3, L1(50), "l"), ("sun", 960, 300, wt(50, "Año Nuevo"), L1(50)), ("s", "music", 700, 400, L0(50), L1(50))])
add(L1(51), Shot("numancia", [P_(n_, 1700 - i * 170, 1000 + (i % 2) * 14, 360, -1, "walk", per=1.0, phase=i * 0.3) for i, n_ in enumerate(NM[27:30] + NF[9:11])], cam_=(1.05, 1.1, 0.5, 0.65),
                 name="seg_refugio"), ("day", "dust"))
add(wt(52, "e incluso") - 0.1, Shot("llanura", [Hum("nobilior", 1500, 1000, 440, -1, "walk", per=1.1, keep_who=True)] +
                                    [R_(ROM[4 + i], 1700 + i * 160, 1010 + (i % 2) * 14, 400, -1, "walk", per=1.0, phase=i * 0.25) for i in range(6)],
                                    cam_=(1.05, 1.1, 0.5, 0.7), name="ele_nobilior", stamps=[(["Quinto Fulvio Nobilior"], wt(52, "Quinto"), 960, 140, 50)]), ("day", "dust"))
add(L1(52), Shot("llanura", [R_(ROM[10], 1500, 1030, 400, 1, "walk", per=1.0)], under=lambda pen, t, D: elephant(pen, 900 + t * 60, 1020, 0.95, t, 1, True), cam_=(1.0, 1.05, 0.5, 0.65),
                 name="ele_elefantes"), ("day", "dust"), [("s", "!", 1200, 360, wt(52, "elefantes"), L1(52)), ("sfx", wt(52, "elefantes"), "synth:horn:1.2", 0.3)])
add(L1(53), Shot("numancia", [R_(ROM[16 + i], 200 + i * 200, 1040, 360, 1, "idle", view="front34", brow="raised") for i in range(3)],
                 under=None, cam_=(1.0, 1.0, 0.5, 0.5), name="ele_herido",
                 over=lambda pen, t, D: elephant(pen, 1300 - t * 160, 1060, 0.9, t, -1, True, panic=min(1, max(0, (t - 1.0) / 1.5)))), ("day", None),
    [("s", "stars", 1300, 640, wt(53, "herido"), wt(53, "se volvió")), ("shake", wt(53, "se asustó"), 0.8, 14), ("sfx", wt(53, "se asustó"), "synth:horn:1.4", 0.45)])
add(L1(54), Shot("llanura", [R_(ROM[12 + i], 1100 - i * 190, 1010 + (i % 2) * 14, 400, -1, "run", per=0.55, brow="raised", eyes="wide", mouth="scream") for i in range(5)],
                 under=lambda pen, t, D: elephant(pen, 1600 - t * 240, 1030, 0.85, t, -1, True, panic=1.0), cam_=(1.0, 1.05, 0.5, 0.65), name="ele_panico"), ("day", "dust"),
    [("b", 900, 420, "¡¡Corred!!", L0(54) + 0.2, wt(54, "los numantinos"), "l"), ("s", "sweat", 700, 420, L0(54), L1(54)), ("shake", L0(54) + 0.1, 0.6, 10)])
add(L1(55), Shot("llanura_dusk", [R_(ROM[18 + i], 500 + i * 320, 1010, 380, -1, "worried", view="side", brow="sad") for i in range(4)], cam_=(1.1, 1.2, 0.5, 0.65), name="ele_derrota",
                 stamps=[("derrota", L0(55) + 0.3, 960, 150, 64)]), ("warm", None), [("punch", L0(55) + 0.3, 0.08), ("shake", L0(55) + 0.3, 0.35, 8)])
add(L1(56), Shot("numancia_dusk", [], cam_=(1.25, 1.4, 0.5, 0.45), name="ele_principio"), ("warm", None), [("sfx", L0(56), "file:sting", 0.3)])

# ---------------- P4 veinte años de guerra (57–81)
add(L1(57), Shot("campamento", [P_("marcelo", 760, 1010, 450, 1, "talk", view="front34"), P_("anciano_n", 1220, 1010, 420, -1, "listen", view="front34")], cam_=(1.1, 1.15, 0.5, 0.7),
                 name="mar_hablar", stamps=[(["Marco Claudio Marcelo"], wt(57, "Marco"), 760, 140, 50)]), ("day", None), [("b", 820, 440, "Hablemos.", wt(57, "prefirió"), L1(57), "l")])
add(L1(58), Shot("campamento", [P_("marcelo", 860, 1010, 450, 1, "give", item="bread", at=0.5), P_("anciano_n", 1120, 1010, 420, -1, "idle", mouth="smile")], cam_=(1.25, 1.3, 0.5, 0.66),
                 name="mar_paz", stamps=[("paz · casi 10 años", wt(58, "paz"), 960, 150, 52)]), ("day", None), [("s", "spark", 990, 470, wt(58, "paz"), L1(58))])
add(L1(59), Shot("senado", [P_("senador%d" % (1 + i % 3), 380 + i * 390, 1000, 430, 1 if i < 2 else -1, "talk" if i % 2 else "worried", view="front34", brow="angry") for i in range(4)],
                 cam_=(1.0, 1.06, 0.5, 0.65), name="mar_debilidad", stamps=[("143 antes de Cristo", wt(59, "143"), 960, 150, 50)]), ("hall", None),
    [("s", "anger", 460, 360, wt(59, "debilidad"), L1(59)), ("b", 1240, 420, "¡Nada de\nacuerdos!", wt(59, "ya nadie"), L1(59), "r")])
add(L1(60), Shot("llanura", [Hum(n_, 1700 - i * 400, 1000, 430, -1, "walk", per=1.1, keep_who=True) for i, n_ in enumerate(("consul", "pompeyo", "nobilior", "mancino"))],
                 cam_=(1.05, 1.05, 0.5, 0.7), name="gue_generales"), ("day", "dust"))
add(L1(61), Shot("circun", [R_(ROM[i], 300 + i * 260, 1010, 380, 1, "idle", view="front34") for i in range(6)], cam_=(1.0, 1.08, 0.5, 0.6), name="gue_treguas",
                 stamps=[("treguas · asaltos · hambre", L0(61) + 0.3, 960, 150, 46)]), ("day", None))
add(L1(62), Shot("numancia", [], cam_=(1.3, 1.2, 0.5, 0.45), name="gue_ninguno"), ("day", None), [("punch", L0(62) + 0.1, 0.1), ("b", 960, 300, "Ninguno.", L0(62), L1(62) + 0.3, "l")])
add(L1(63), Shot("valle" if False else "llanura", [C_(NM[i], 400 + i * 360, 1010, 380, 1 if i % 2 else -1, "walk", wp="spear", per=0.9, phase=i * 0.3) for i in range(4)],
                 cam_=(1.05, 1.1, 0.5, 0.7), name="gue_barrancos", stamps=[("barrancos · caminos · vados", L0(63) + 0.4, 960, 150, 46)]), ("day", None))
def popup(t, D, x, at):
    k = clamp((t - at) * 4) * clamp((at + 1.2 - t) * 4)
    return k
add(L1(64), Shot("llanura", [R_(ROM[6], 960, 1010, 440, 1, "idle", view="front34", brow="raised")] +
                 [C_(NM[12], 420, 1010, 400, 1, "idle", view="front34", wp="spear", mouth="smile_open")], cam_=(1.1, 1.1, 0.5, 0.68), name="gue_sorpresa"),
    ("day", None), [("b", 480, 440, "¡Bu!", L0(64) + 0.2, L0(64) + 1.2, "l"), ("s", "!", 1000, 330, L0(64) + 0.3, L0(64) + 1.3), ("s", "?", 1000, 330, L0(64) + 1.4, L1(64)),
                    ("punch", L0(64) + 0.2, 0.08)])
add(L1(65), Shot("rio_cerrado" if False else "llanura", [P_("pompeyo", 700, 1010, 450, 1, "point", view="side")] + [R_(ROM[14 + i], 1000 + i * 220, 1010, 380, 1, "hoe", sh=None, wp=None) for i in range(3)],
                 cam_=(1.05, 1.1, 0.5, 0.7), name="pom_rio", stamps=[(["Quinto Pompeyo"], wt(65, "Quinto"), 700, 140, 50)]), ("day", "dust"))
add(L1(66), Shot("llanura", [R_(ROM[14 + i], 700 + i * 260, 1010, 380, 1, "hoe", sh=None, wp=None, sweat=True) for i in range(3)] +
                 [C_(NM[13 + i], 200 + i * 140, 1010, 380, 1, "run", per=0.55, wp="spear") for i in range(2)], cam_=(1.05, 1.1, 0.5, 0.7), name="pom_ataques"), ("day", "dust"),
    [("s", "sweat", 780, 520, L0(66) + 0.2, L1(66)), ("shake", wt(66, "el plan fracasó"), 0.4, 10), ("b", 1300, 460, "Esto no\nfunciona...", wt(66, "el plan"), L1(66), "r")])
add(wt(67, "y luego") - 0.1, Shot("casa_celt", [P_("pompeyo", 760, 1010, 450, 1, "talk", view="front34"), P_("anciano_n", 1200, 1010, 420, -1, "listen", view="front34")], key="ember",
                                  cam_=(1.1, 1.15, 0.5, 0.65), name="pom_secreto"), ("candle", None), [("b", 820, 430, "(en secreto)", wt(67, "en secreto") - 0.3, wt(67, "y luego"), "l")])
add(L1(67), Shot("senado", [P_("pompeyo", 960, 1010, 470, 1, "idle", view="front", sweat=True, eyes="look_l", mouth="pout")] +
                 [P_("senador%d" % (1 + i), 400 + i * 1120, 1000, 430, 1 if i == 0 else -1, "listen", view="front34", brow="raised") for i in range(2)], cam_=(1.1, 1.2, 0.5, 0.6),
                 name="pom_niega"), ("hall", None), [("b", 1000, 360, "¿Paz?\n¿Qué paz?", wt(67, "negó"), L1(67) + 0.2, "l"), ("s", "sweat", 1060, 300, wt(67, "negó"), L1(67))])
add(L1(68), Shot(("iberia_clean", "ov_lusitanos"), cam_=(1.2, 1.4, 0.3, 0.5), name="vir_mapa",
                 top=lambda pen, t, D: None, stamps=[(["Viriato"], wt(68, "Viriato"), 600, 150, 64)]), ("paper", None))
add(L1(69), Shot("parch", [], name="gue_agujero", under=coins_hole), ("paper", None), [("s", "sweat", 1300, 300, L0(69) + 0.5, L1(69))])
add(L1(70), Shot("roma", [P_("joven_r", 760, 1010, 400, 1, "worried", view="front34"), P_("joven_r2", 1180, 1010, 400, -1, "worried", view="front34")],
                 cam_=(1.1, 1.15, 0.5, 0.7), name="fama_mala"), ("day", None), [("b", 800, 450, "¿Hispania?\nMejor no...", wt(70, "Hispania") - 0.2, L1(70), "l")])
add(L1(71), Shot("roma", [P_("joven_r", 760, 1010, 400, 1, "cough", view="front34"), P_("joven_r2", 1180, 1010, 400, -1, "idle", view="front34", sweat=True, mouth="pout")],
                 cam_=(1.1, 1.15, 0.5, 0.7), name="fama_excusas"), ("day", None),
    [("b", 800, 440, "¡Ay, mi\nespalda!", L0(71) + 0.3, wt(71, "lejana"), "l"), ("b", 1140, 440, "Yo... tengo\nque estudiar", wt(71, "lejana"), L1(71), "r")])
add(L1(72), Shot("numancia_dusk", [], cam_=(1.0, 1.1, 0.5, 0.5), name="man_137", stamps=[("137 antes de Cristo", L0(72) + 0.5, 960, 150, 60)]), ("warm", None), [("punch", L0(72) + 0.5, 0.08)])
add(L1(73), Shot("llanura_dusk", [Hum("mancino", 960, 1010, 450, 1, "worried", view="front", keep_who=True, sweat=True)] +
                 [R_(ROM[i], 200 + i * 240 - (0 if i < 3 else -760), 1010 + (i % 2) * 12, 380, 1 if i < 3 else -1, "worried", view="front34") for i in range(6)] +
                 [C_(NM[i], 120 + i * 560, 760, 240, 1 if i == 0 else -1, "idle", wp="spear") for i in range(4)], cam_=(1.0, 1.05, 0.5, 0.6), name="man_atrapado",
                 stamps=[(["Cayo Hostilio Mancino"], wt(73, "Cayo"), 960, 140, 50), ("20.000 hombres", wt(73, "veinte mil"), 960, 980, 50)]), ("warm", None),
    [("s", "sweat", 1010, 330, L0(73) + 0.3, L1(73))])
add(L1(74), Shot("campamento", [Hum("mancino", 760, 1010, 450, 1, "give", item="bread", at=0.4, keep_who=True, brow="sad"), P_("anciano_n", 1200, 1010, 420, -1, "idle")],
                 cam_=(1.2, 1.25, 0.5, 0.66), name="man_paz"), ("day", None))
add(L1(75), Shot("campamento", [P_("tgraco", 900, 1010, 450, 1, "talk", view="front34"), P_("retogenes", 1300, 1010, 440, -1, "listen", view="front34")], cam_=(1.1, 1.18, 0.5, 0.68),
                 name="man_tgraco", stamps=[(["Tiberio Graco"], wt(75, "Tiberio"), 900, 140, 52)]), ("day", None), [("s", "spark", 860, 300, wt(75, "famosos"), L1(75))])
add(L1(76), Shot("senado", [P_("senador%d" % (1 + i % 3), 400 + i * 370, 1000, 430, 1 if i < 2 else -1, "idle", view="front34", brow="angry", anger=True) for i in range(4)],
                 cam_=(1.0, 1.05, 0.5, 0.65), name="man_senado_no"), ("hall", None), [("b", 460, 420, "¡No!", L0(76) + 0.2, L1(76), "l"), ("punch", L0(76) + 0.2, 0.08)])
add(L1(77), Shot("senado", [P_("senador1", 960, 1010, 500, 1, "idle", view="front", brow="angry", anger=True)], cam_=(1.2, 1.3, 0.5, 0.55), name="man_humillacion"), ("hall", None))
add(L1(78), Shot("numancia", [Hum("mancino_atado", 960, 1020, 440, 1, "idle", view="front34", keep_who=True, brow="sad", mouth="frown", pose=dict(handN=(980, 700), handF=(940, 702)))] +
                 [R_(ROM[i], 600 + i * 720, 1010, 400, 1 if i == 0 else -1, "idle") for i in range(2)], cam_=(1.0, 1.1, 0.5, 0.65), name="man_entregado",
                 stamps=[("desarmado y atado", wt(78, "desarmado"), 960, 150, 52)]), ("day", None))
add(L1(79), Shot("muralla", [C_(NM[i], 520 + i * 320, 630, 300, 1, "idle", view="front34", wp="spear") for i in range(4)], cam_=(1.4, 1.5, 0.5, 0.38), name="man_rechazan"),
    ("day", None), [("b", 900, 260, "No, gracias.", wt(79, "lo rechazaron") - 0.2, L1(79) + 0.4, "l"), ("punch", wt(79, "lo rechazaron"), 0.08)])
add(L1(80), Shot("muralla", [C_("retogenes", 900, 640, 420, 1, view="front34", wp="spear", brow="focused")], cam_=(1.5, 1.7, 0.47, 0.34), name="man_palabra",
                 stamps=[("«que Roma cumpla su palabra»", wt(80, "querían que"), 960, 980, 46)]), ("day", None))
add(L1(81), Shot("llanura_dusk", [Hum("mancino_atado", 500, 1010, 420, -1, "walk", per=1.3, stride=0.22, keep_who=True, brow="sad")], cam_=(1.0, 1.05, 0.5, 0.65), name="man_vuelve"),
    ("warm", None), [("sfx", L0(81) + 0.2, "file:sting", 0.2)])

# ---------------- P5 Escipión (82–92)
add(L1(82), Shot("senado", [P_("senador%d" % (1 + i % 3), 400 + i * 370, 1000, 430, 1 if i < 2 else -1, "talk", view="front34", brow="focused") for i in range(4)], cam_=(1.0, 1.06, 0.5, 0.65),
                 name="esc_suficiente"), ("hall", None), [("b", 460, 420, "¡Basta ya!", L0(82) + 0.5, L1(82), "l")])
add(wt(83, "el hombre que") - 0.1, Shot("roma", [P_("escipion", 960, 1020, 540, 1, "idle", view="front", brow="focused")] + [P_("senador%d" % (1 + i), 520 + i * 880, 1010, 430, 1 if i == 0 else -1, "cheer" if False else "idle", view="front34", mouth="smile") for i in range(2)],
                                         cam_=(1.25, 1.1, 0.5, 0.55), name="esc_elegido", stamps=[("134 antes de Cristo", wt(83, "134"), 960, 140, 50), (["Publio Cornelio Escipión Emiliano"], wt(83, "Publio"), 960, 980, 44)]),
    ("day", None), [("sun", 960, 500, wt(83, "Publio"), wt(83, "el hombre")), ("punch", wt(83, "Publio"), 0.08)])
add(L1(83), Shot(cartago_bg, [], cam_=(1.0, 1.1, 0.5, 0.5), name="esc_cartago", stamps=[("Cartago, 146 antes de Cristo", wt(83, "destruido"), 960, 140, 50)]),
    ("warm", "embers"))
add(L1(84), Shot("parch", [P_("escipion", 1180, 1010, 460, -1, "idle", view="front34"), P_("polibio", 660, 1010, 420, 1, "read")], cam_=(1.05, 1.1, 0.5, 0.65), name="esc_culto",
                 stamps=[("nieto adoptivo de Escipión el Africano", wt(84, "nieto"), 960, 140, 42)]), ("paper", None), [("s", "spark", 1220, 300, wt(84, "cultos"), L1(84))])
add(wt(85, "y también dos") - 0.1, Shot("campamento", [P_("polibio", 760, 1010, 430, 1, "read"), P_("escipion", 1200, 1010, 450, -1, "listen", view="front34")], cam_=(1.1, 1.15, 0.5, 0.7),
                                         name="esc_polibio", stamps=[(["Polibio", "historiador griego"], wt(85, "Polibio"), 760, 150, 50)]), ("day", None))
add(wt(85, "y Yugurta") - 0.1, Shot("campamento", [Hum("mario", 960, 1020, 500, 1, "idle", view="front34", post=kit("scutum", "pilum", 500, 1), keep_who=True, brow="focused")],
                                     cam_=(1.2, 1.25, 0.5, 0.6), name="esc_mario", stamps=[(["Cayo Mario", "7 veces cónsul"], wt(85, "Cayo Mario"), 960, 150, 50)]), ("day", None),
    [("s", "spark", 1040, 300, wt(85, "siete"), wt(85, "y Yugurta"))])
add(L1(85), Shot("campamento", [Hum("yugurta", 960, 1020, 500, 1, "idle", view="front34", post=kit(None, "spear", 500, 1), keep_who=True, brow="focused", mouth="smile")],
                 cam_=(1.2, 1.25, 0.5, 0.6), name="esc_yugurta", stamps=[(["Yugurta", "príncipe de Numidia"], wt(85, "Yugurta"), 960, 150, 50)]), ("day", None))
add(L1(86), Shot("campamento", [R_(ROM[i], 200 + i * 230, 1000 + (i % 3) * 14, 380, 1 if i % 2 else -1, ["sleep", "sit", "eat", "laugh", "sit", "talk", "sleep", "idle"][i], sh=None, wp=None, view="front34" if i % 2 else "side")
                                for i in range(8)], cam_=(1.0, 1.05, 0.5, 0.68), name="esc_desorden"), ("day", None),
    [("s", "zzz", 260, 640, L0(86) + 0.3, L1(86)), ("s", "zzz", 1640, 640, L0(86) + 0.8, L1(86))])
add(L1(87), Shot("campamento", [P_("comerciante", 600, 1010, 430, 1, "talk", view="front34"), P_("adivino", 1000, 1010, 440, 1, "point", view="side"),
                                R_(ROM[9], 1400, 1010, 400, -1, "listen", view="front34", sh=None, wp=None)], cam_=(1.05, 1.1, 0.5, 0.68), name="esc_adivinos",
                 stamps=[("comerciantes · adivinos", wt(87, "comerciantes"), 960, 140, 48)]), ("day", None), [("b", 1060, 420, "Veo... ¡victoria!", wt(87, "adivinos"), L1(87), "l")])
add(L1(88), Shot("campamento", [P_("escipion", 1500, 1010, 460, -1, "point"), P_("comerciante", 900, 1010, 420, -1, "run", per=0.55, brow="raised", mouth="scream"),
                                P_("adivino", 600, 1010, 430, -1, "run", per=0.55, brow="raised")], cam_=(1.0, 1.05, 0.5, 0.68), name="esc_echa"), ("day", "dust"),
    [("b", 1440, 420, "¡Fuera!", L0(88) + 0.2, L1(88), "r"), ("b", 640, 420, "¡No lo\nvi venir!", L0(88) + 0.8, L1(88) + 0.3, "l"), ("punch", L0(88) + 0.2, 0.1), ("shake", L0(88) + 0.2, 0.3, 8)])
add(wt(89, "cavar") - 0.1, Shot("llanura", [R_(ROM[i], 1700 - i * 170, 1010 + (i % 2) * 14, 380, -1, "walk", per=0.9, phase=i * 0.3) for i in range(9)], cam_=(1.05, 1.05, 0.5, 0.7),
                                 name="esc_marchar"), ("day", "dust"), [("s", "sweat", 900, 520, L0(89) + 0.4, wt(89, "cavar"))])
add(L1(89), Shot("circun", [R_(ROM[i], 260 + i * 240, 1010, 380, 1, ["hoe", "hammer", "hoe", "carry_still", "hoe", "hammer", "hoe"][i], sh=None, wp=None, item="sack") for i in range(7)],
                 cam_=(1.0, 1.06, 0.5, 0.66), name="esc_cavar"), ("day", "dust"), [("s", "sweat", 520, 520, wt(89, "cavar"), L1(89)), ("sfx", wt(89, "construir"), "file:clank", 0.2)])
add(L1(90), Shot("campamento", [P_("escipion", 960, 1020, 520, 1, "idle", view="front", brow="focused")], cam_=(1.3, 1.4, 0.5, 0.55), name="esc_decision",
                 stamps=[("no atacar de frente", wt(90, "no iba"), 960, 980, 52)]), ("day", None), [("punch", wt(90, "no iba"), 0.07)])
add(L1(91), Shot("numancia_dusk", [], cam_=(1.0, 1.05, 0.5, 0.5), name="esc_derrotas"), ("warm", None))
add(L1(92), Shot("campamento", [P_("escipion", 960, 1020, 520, 1, "idle", view="front34", brow="focused", eyes="look_r", mouth="smile")], cam_=(1.3, 1.45, 0.5, 0.55), name="esc_rodear"),
    ("day", None), [("b", 1000, 330, "Rodearla...\ny esperar.", wt(92, "rodearla"), L1(92) + 0.2, "l"), ("s", "spark", 1060, 240, wt(92, "esperar"), L1(92))])

# ---------------- P6 el cerco (93–113)
add(L1(93), Shot("llanura", [R_(ROM[i % 24], 1900 - (i % 12) * 150, 960 + (i // 12) * 50, 300 + (i // 12) * 40, -1, "walk", per=0.95, phase=i * 0.17) for i in range(24)],
                 cam_=(1.0, 1.0, 0.5, 0.6), name="cer_60000", stamps=[("60.000 hombres", wt(93, "sesenta"), 960, 140, 64)]), ("day", "dust"), [("punch", wt(93, "sesenta"), 0.08)])
add(L1(94), Shot("muralla", [C_(NM[i], 700 + i * 260, 630, 300, 1, "idle", view="front34", wp="spear") for i in range(3)], cam_=(1.45, 1.5, 0.5, 0.38), name="cer_pocos",
                 stamps=[("unos pocos miles", wt(94, "pocos"), 960, 980, 52)]), ("day", None))
add(L1(95), Shot("circun", [], cam_=(1.0, 1.12, 0.5, 0.55), name="cer_muro", stamps=[("9 km · torres · 7 campamentos", wt(95, "nueve"), 960, 140, 50)]), ("day", None), [("punch", wt(95, "nueve"), 0.06)])
add(L1(96), Shot("circun", [R_(ROM[i], 400 + i * 300, 1050, 400, 1, "hoe", sh=None, wp=None) for i in range(4)], cam_=(1.3, 1.35, 0.5, 0.85), name="cer_fosos",
                 stamps=[("fosos", L0(96) + 0.3, 960, 140, 56)]), ("day", "dust"))
add(wt(97, "grandes vigas") - 0.1, Shot("numancia", [P_(NM[20], 600, 1010, 380, 1, "carry_still", item="sack")], cam_=(1.3, 1.5, 0.75, 0.85), name="cer_rio_viveres"), ("day", None))
add(L1(97), Shot("rio_cerrado", [R_(ROM[3], 160, 760, 200, 1, "idle"), R_(ROM[4], 1760, 740, 200, -1, "idle")], cam_=(1.0, 1.08, 0.5, 0.6), name="cer_vigas"), ("day", None),
    [("s", "!", 960, 620, wt(97, "puntas"), L1(97)), ("punch", wt(97, "cuchillas"), 0.06)])
add(L1(98), Shot("circun", [], cam_=(1.2, 1.0, 0.5, 0.45), name="cer_aislada", stamps=[("aislada", L0(98) + 0.4, 960, 140, 64)]), ("day", None))
add(L1(100), Shot("circun_night", [R_(ROM[5], 760, 1040, 380, 1, "idle", view="back34", sh=None)], cam_=(1.0, 1.06, 0.5, 0.6), name="cer_silencio"), ("night", "fog"),
    [("sfx", L0(99), "file:crickets", 0.25)])
add(L1(101), Shot("circun", [], cam_=(1.0, 1.0, 0.5, 0.5), name="cer_reloj", top=lambda pen, t, D: clock(pen, 960, 420, 200, t)), ("day", None),
    [("sfx", L0(101) + k * 0.5, "file:tick", 0.25) for k in range(5)])
add(wt(102, "de noche") - 0.1, Shot("circun", [R_(ROM[6], 760, 640, 200, 1, "wave", sh=None, wp="flag"), R_(ROM[7], 1320, 640, 200, -1, "wave", sh=None, wp="flag")], cam_=(1.4, 1.6, 0.55, 0.38),
                                     name="cer_banderas", stamps=[("de día: banderas rojas", wt(102, "banderas"), 960, 980, 46)]), ("day", None))
add(L1(102), Shot("circun_night", [R_(ROM[6], 760, 640, 200, 1, "idle", sh=None, wp="torch"), R_(ROM[7], 1320, 640, 200, -1, "idle", sh=None, wp="torch")], cam_=(1.4, 1.6, 0.55, 0.38),
                  name="cer_fuego", stamps=[("de noche: fuego", wt(102, "con fuego"), 960, 980, 46)]), ("night", None))
add(L1(103), Shot("circun", [C_(NM[i], 200 + i * 160, 1040, 360, 1, "run", per=0.55, wp="spear") for i in range(3)] + [R_(ROM[10 + i], 1900 - i * 160, 1040, 370, -1, "run", per=0.55) for i in range(4)],
                  cam_=(1.0, 1.05, 0.5, 0.7), name="cer_refuerzos"), ("day", "dust"), [("shake", wt(103, "llegaban"), 0.4, 10), ("s", "!", 400, 520, L0(103) + 0.4, wt(103, "en pocos"))])
add(L1(104), Shot("circun_night", [C_(NM[i], -100 + i * 160, 1040, 360, 1, "run", per=0.55, wp="spear", phase=i * 0.3) for i in range(4)], cam_=(1.0, 1.05, 0.5, 0.7), name="cer_salidas"),
    ("night", None))
add(L1(105), Shot("circun", [C_(NM[i], 1300 - i * 160, 1040, 360, -1, "run", per=0.6, wp="spear", brow="sad") for i in range(4)], cam_=(1.0, 1.05, 0.5, 0.7), name="cer_atras"), ("day", None))
add(L1(106), Shot("circun_snow", [R_(ROM[i], 300 + i * 440, 1040, 400, 1 if i % 2 else -1, "worried", view="front34", sweat=True) for i in range(4)], over=snowfx(200), cam_=(1.0, 1.08, 0.5, 0.65),
                  name="cer_invierno"), ("day", None), [("b", 360, 480, "¡Brrr!", L0(106) + 1.0, wt(106, "vigilando"), "l"), ("sfx", L0(106), "synth:wind:6.0", 0.45)])
add(L1(107), Shot("circun_snow", [R_(ROM[12], 960, 1040, 520, 1, "idle", view="front", sweat=True, brow="sad")], over=snowfx(160), cam_=(1.2, 1.3, 0.5, 0.55), name="cer_dura"), ("day", None))
add(L1(108), Shot("muralla_night", [C_(n_, 520 + i * 320, 630, 300, 1, "idle", view="front34", wp="spear", brow="focused") for i, n_ in enumerate(["retogenes"] + NM[:3])], cam_=(1.4, 1.5, 0.5, 0.38),
                  name="ret_romper"), ("night", None))
add(wt(109, "y recorrió") - 0.1, Shot("circun_night", [C_("retogenes", 300 + 0, 1040, 400, 1, "walk", per=0.8, wp="spear", brow="focused")] +
                                      [C_(NM[i], 120 - i * 160, 1046, 380, 1, "walk", per=0.8, wp="spear", phase=i * 0.3) for i in range(2)], cam_=(1.0, 1.05, 0.5, 0.7), name="ret_cruza",
                                      stamps=[(["Retógenes"], wt(109, "Retógenes"), 960, 140, 56)]), ("night", None))
add(L1(109), Shot(("iberia_clean", "ov_numancia"), cam_=(1.6, 2.0, 0.52, 0.32), name="ret_ciudades", stamps=[("pidiendo ayuda", wt(109, "pidiendo"), 960, 980, 52)]), ("paper", None))
add(L1(110), Shot("calle_n_dusk", [C_("retogenes", 700, 1010, 440, 1, "talk", view="front34"), P_(NM[16], 1150, 1010, 420, -1, "worried", view="front34", eyes="look_l")] , cam_=(1.1, 1.15, 0.5, 0.68),
                  name="ret_miedo"), ("warm", None))
add(L1(111), Shot("casa_celt", [P_(NF[2], 700, 1010, 400, 1, "worried", view="front34"), P_("nina_n", 1000, 1010, 270, 1, "idle", view="front34", brow="sad")], key="ember",
                  under=lambda pen, t, D: [P2_cuenco(pen, 1320, 990) for _ in (0,)], cam_=(1.1, 1.18, 0.5, 0.66), name="ham_comida"), ("candle", None))
add(L1(112), Shot("campamento", [P_("anciano_n", 760, 1010, 420, 1, "talk", view="front34"), R_(ROM[2], 1240, 1010, 420, -1, "listen", view="front34")], cam_=(1.1, 1.15, 0.5, 0.68),
                  name="ham_mensajeros"), ("day", None))
add(L1(113), Shot("campamento", [P_("escipion", 960, 1020, 520, 1, "idle", view="front", brow="angry", mouth="line")], cam_=(1.3, 1.4, 0.5, 0.55), name="ham_total",
                  stamps=[("rendición total", wt(113, "rendición"), 960, 980, 56)]), ("day", None))

# ---------------- P7 el final (114–126) — serious: no gags
add(L1(114), Shot("numancia_dusk", [], cam_=(1.0, 1.1, 0.5, 0.45), name="fin_133", stamps=[("verano · 133 antes de Cristo", wt(114, "verano"), 960, 140, 50)]), ("warm", None))
add(L1(115), Shot("numancia_burnt", [], over=flames(10, 440, 1500, 600, 150, 3), cam_=(1.0, 1.08, 0.5, 0.45), name="fin_fuego"), ("warm", "embers"), [("sfx", L0(115), "synth:fire:9.0", 0.45)])
add(L1(116), Shot("numancia_burnt", [P_(n_, 900 + i * 110, 1000 + (i % 2) * 12, 330, 1, "walk", per=1.6, stride=0.18, brow="sad", eyes="half") for i, n_ in enumerate(NM[20:23] + NF[10:12])],
                  over=flames(4, 600, 1400, 560, 90, 9), cam_=(1.1, 1.15, 0.5, 0.65), name="fin_salen"), ("warm", "embers"))
add(L1(117), Shot("campamento", [P_("escipion", 1400, 1010, 460, -1, "point")] + [P_(n_, 400 + i * 150, 1010, 360, 1, "idle", brow="sad") for i, n_ in enumerate(NM[23:27])],
                  cam_=(1.05, 1.1, 0.5, 0.68), name="fin_cincuenta", stamps=[("50 cautivos para el triunfo", wt(117, "cincuenta"), 960, 140, 48)]), ("day", None))
add(L1(118), Shot("llanura_dusk", [P_(n_, 1700 - i * 180, 1010, 360, -1, "walk", per=1.6, stride=0.18, brow="sad", eyes="half") for i, n_ in enumerate(NM[27:31] + NF[11:13])],
                  cam_=(1.05, 1.05, 0.5, 0.68), name="fin_esclavos"), ("warm", None))
add(L1(119), Shot("numancia_burnt", [], over=lambda pen, t, D: [smoke(pen, 500 + k * 220, 560, t, seed=k, col=(80, 70, 70), alpha=120, n=8, rise=60, size=60) for k in range(5)],
                  cam_=(1.1, 1.0, 0.5, 0.45), name="fin_arrasada"), ("warm", None))
add(L1(120), Shot("parch", [P_("apiano", 760, 1010, 440, 1, "read")], cam_=(1.05, 1.1, 0.5, 0.65), name="fin_apiano", stamps=[(["Apiano"], wt(120, "Apiano"), 760, 140, 56)]), ("paper", None))
add(L1(121), Shot("parch", [], name="fin_sin_version", top=lambda pen, t, D: tablet(pen, 960, 540, prog(t, 0.1, 0.5), lines=0, bronze=False)), ("paper", None))
add(L1(122), Shot("muralla_dusk", [C_("retogenes", 900, 640, 420, 1, view="front34", wp="spear", brow="focused")], cam_=(1.5, 1.6, 0.47, 0.34), name="fin_valor"), ("warm", None))
add(L1(123), Shot("roma", [P_("escipion", 960, 1010, 480, 1, "idle", view="front", post=laurel)], cam_=(1.1, 1.0, 0.5, 0.55), name="fin_roma_gana"), ("day", None))
add(L1(124), Shot("roma", [P_("escipion", 960, 1010, 480, 1, "idle", view="front34", post=laurel)] + [P_("senador%d" % (1 + i), 500 + i * 920, 1010, 430, 1 if i == 0 else -1, "idle", view="front34") for i in range(2)],
                  cam_=(1.15, 1.25, 0.5, 0.55), name="fin_numantino", stamps=[(["«el Numantino»"], wt(124, "el Numantino"), 960, 140, 60)]), ("day", None))
add(L1(125), Shot("numancia_dusk", [], cam_=(1.0, 1.05, 0.5, 0.45), name="fin_coste", stamps=[("20 años · miles de vidas", wt(125, "veinte"), 960, 140, 52)]), ("warm", None))
add(L1(126), Shot("numancia_dusk", [], cam_=(1.05, 1.3, 0.5, 0.42), name="fin_nombre",
                  top=lambda pen, t, D: TEXT(pen, 960, 200, "NUMANCIA", 140, prog(t, 0.6, 1.4))), ("warm", None))

# ---------------- P8 legado (127–142)
add(L1(127), Shot("roma", [], cam_=(1.0, 1.05, 0.5, 0.5), name="leg_romana", stamps=[("Numancia romana", L0(127) + 0.4, 960, 140, 52)]), ("day", None))
add(L1(128), Shot("yacimiento", [P_("turista", 1500, 1010, 380, -1, "walk", per=1.1, stop=1000), P_("nina_hoy", 1650, 1014, 260, -1, "walk", per=1.0, stop=1160)], cam_=(1.0, 1.08, 0.5, 0.6),
                  name="leg_yacimiento", stamps=[("Garray · Soria", wt(128, "Garray"), 960, 140, 52)]), ("day", None), [("b", 1200, 640, "¡Mira, una\ncasa celtíbera!", wt(128, "casas"), L1(128), "r")])
add(L1(129), Shot("museo", [P_("turista2", 1500, 1010, 420, -1, "idle", view="front34", brow="raised")], cam_=(1.05, 1.1, 0.5, 0.55), name="leg_museo",
                  stamps=[("Museo Numantino · Soria", wt(129, "Museo"), 960, 140, 50)]), ("hall", None), [("s", "!", 1520, 420, wt(129, "Museo"), L1(129))])
add(L1(130), Shot("yacimiento", [P_("schulten", 900, 1010, 440, 1, "hoe")], cam_=(1.1, 1.15, 0.5, 0.65), name="leg_schulten",
                  stamps=[(["Adolf Schulten", "principios del siglo XX"], wt(130, "Adolf"), 960, 140, 48)]), ("day", "dust"), [("s", "spark", 1000, 420, wt(130, "encontró"), L1(130))])
add(L1(131), Shot("circun", [], cam_=(1.0, 1.1, 0.5, 0.5), name="leg_detalle"), ("day", None))
add(L1(132), Shot(("iberia_clean", "ov_numancia"), cam_=(1.2, 1.6, 0.52, 0.32), name="leg_europa", stamps=[("de los mejor estudiados de Europa", wt(132, "mejor"), 960, 980, 44)]), ("paper", None))
add(L1(133), Shot("teatro", [], cam_=(1.0, 1.06, 0.5, 0.5), name="leg_literatura"), ("hall", None))
add(L1(134), Shot("teatro", [P_("cervantes", 960, 1000, 480, 1, "talk", view="front34")], cam_=(1.05, 1.12, 0.5, 0.6), name="leg_cervantes",
                  stamps=[(["«El cerco de Numancia»", "Miguel de Cervantes"], wt(134, "«El cerco"), 960, 140, 50)]), ("hall", None), [("s", "spark", 1040, 330, wt(134, "escribió"), L1(134))])
add(L1(135), Shot("calle_n" if False else "yacimiento", [P_("nina_hoy", 700, 1010, 300, 1, "idle", view="front", brow="focused", mouth="pout"), P_("turista", 1150, 1010, 400, -1, "talk", view="front34")],
                  cam_=(1.15, 1.2, 0.5, 0.65), name="leg_expresion", stamps=[("«resistencia numantina»", wt(135, "«resistencia"), 960, 140, 56)]), ("day", None),
    [("b", 1180, 450, "¡A dormir!", L0(135) + 1.5, wt(135, "cuando alguien"), "r"), ("b", 740, 520, "¡Nunca!", wt(135, "cuando alguien"), L1(135), "l"), ("punch", wt(135, "«resistencia"), 0.08)])
add(L1(136), Shot("numancia_dusk", [], cam_=(1.0, 1.3, 0.5, 0.45), name="leg_piensa",
                  stamps=[("más de 2.000 años", wt(136, "dos mil"), 960, 140, 52)]), ("warm", None))
add(L1(139), Shot("parch", [], name="leg_comentarios", top=lambda pen, t, D: [comment(pen, 960, 300 + k * 180, prog(t, 0.4 + k * 0.9, 0.8 + k * 0.9), k) for k in range(3)]), ("paper", None),
    [("s", "?", 1500, 300, L0(137) + 0.3, L1(138))])
add(L1(140), Shot("parch", [], name="leg_sub", top=_sub), ("paper", None), [("sun", 960, 560, L0(140) + 0.1, L1(140)), ("punch", L0(140) + 0.2, 0.08)])
add(TL[142]["end"] + 1.2, Shot("roma", [P_("trajano", 960, 1010, 500, 1, "idle", view="front34", post=laurel, brow="focused", mouth="smile")], cam_=(1.2, 1.1, 0.5, 0.55), name="leg_trajano",
                               stamps=[(["Próximo capítulo:", "Trajano"], wt(141, "Trajano"), 960, 140, 54)]), ("day", None), [("sun", 960, 500, wt(141, "Trajano"), TL[142]["end"] + 1.2)])


def comment(pen, cx, cy, u, k):
    if u <= 0: return
    a = int(255 * clamp(u * 2)); w = 760; h = 120
    pen.poly([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)], fill=(250, 246, 236, a), outline=OUT + (a,), w=4)
    pen.ellipse(cx - w / 2 + 70, cy, 40, 40, fill=[(176, 50, 40), (70, 110, 150), (120, 150, 90)][k] + (a,), outline=OUT + (a,), w=3)
    for j in range(2): pen.line([(cx - w / 2 + 140, cy - 20 + j * 36), (cx + w / 2 - 60 - j * 160, cy - 20 + j * 36)], (150, 130, 110, a), 8)


def P2_cuenco(pen, x, y):
    pen.poly([(x - 60, y - 40), (x + 60, y - 40), (x + 40, y), (x - 40, y)], fill=(176, 110, 70), outline=OUT, w=3)
    pen.ellipse(x, y - 40, 60, 12, fill=(70, 50, 36), outline=OUT, w=2)


SHOTS = S
