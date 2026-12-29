# -*- coding: utf-8 -*-
"""EP009 «Pavía 1525» — shot table, QC stills, render and mux (v5 system: 1525 wardrobe + armour (ren), warhorses and
riders (horse), gunpowder acts (actions3: arquebus cycle, pikes, sappers, cannon), Pavía/Mirabello/Madrid/Bidasoa plates
(world25), real-geography maps (geomap), chapter cards and name tags).
    python ep9.py list
    python ep9.py stills P0 | all            -> qc/ep9_<part>.jpg (3 frames per shot)
    python ep9.py render [--jobs N] [--part P0] [--force]
    python ep9.py mux                        -> 11_EXPORT/EP009_pavia_1525_v01.mp4
"""
import os, sys, json, math, random, subprocess
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image
from stage import *
from ink import paper_grain_overlay, Pen, W, H, lerp, clamp, ease_io, ease_out, prog, back_out
from b01 import stamp, F, cache
import scenery, meme8, arms, outfits
import polish as PL
import cast25, ren, horse, actions3
from horse import Rider
from acts import Hum
from world import coin_stack
from civil import CAST, SKIN, OUT, shade

EP = os.path.dirname(HERE); FPS = 24
_T = json.load(open(os.path.join(EP, "02_VOICEOVER", "timings.json"), encoding="utf-8"))
TL = {d["line"]: d for d in _T["lines"]}; TOTAL_VO = _T["total"]
PARTS = json.load(open(os.path.join(EP, "02_VOICEOVER", "parts.json"), encoding="utf-8"))
MAPS = os.path.join(HERE, "maps"); BUILD = os.path.join(HERE, "build"); os.makedirs(BUILD, exist_ok=True)
INKC = (64, 42, 30); RED = (176, 40, 36); GOLD = (214, 172, 70); BLUE = (44, 72, 150)


def L0(n): return TL[n]["start"]
def L1(n): return TL[n]["end"]
def wt(n, word, occ=1):
    d = TL[n]; txt = d["text"]; i = -1
    for _ in range(occ): i = txt.find(word, i + 1)
    if i < 0: raise KeyError((n, word))
    return d["voStart"] + (d["voEnd"] - d["voStart"]) * i / max(1, len(txt))


CAST.update({
    "turista": dict(sex="f", age=30, skin=SKIN[1], hair=(70, 44, 30), head="bun", dress="shirt", cloth=(70, 130, 170), belt=(70, 130, 170), sleeve="short", hose=(60, 70, 100), shoe=(230, 230, 226)),
    "turista2": dict(sex="m", age=62, skin=SKIN[0], hair=(200, 196, 188), head="cap", cap=(200, 70, 50), dress="shirt", cloth=(210, 190, 120), belt=(210, 190, 120), sleeve="short", hose=(90, 84, 76), shoe=(60, 50, 44)),
    "mensajero": dict(sex="m", age=24, skin=SKIN[1], hair=(60, 44, 30), head="bonnet", cap=(110, 40, 36), dress="tunic", cloth=(176, 40, 36), cross="borgona", belt=(90, 60, 40), sleeve="long", hose=(110, 90, 60), shoe=(60, 44, 34)),
    "noble_fr": dict(sex="m", age=40, skin=SKIN[0], hair=(90, 70, 50), head="armet", plume=(214, 172, 70), dress="tunic", cloth=BLUE, armor="plate", surcoat=(150, 40, 40), cross="blanca", sleeve="long"),
    "noble_fr2": dict(sex="m", age=36, skin=SKIN[0], hair=(90, 70, 50), head="armet", plume=(246, 244, 236), dress="tunic", cloth=BLUE, armor="plate", surcoat=(240, 236, 226), fleur=GOLD, sleeve="long"),
    "guardia": dict(sex="m", age=34, skin=SKIN[1], hair=(40, 30, 24), head="morion", beard="short", dress="tunic", cloth=(90, 80, 70), armor="breast", cross="borgona", sleeve="long", hose=(80, 70, 60), shoe=(60, 44, 34)),
})


# ------------------------------------------------------------------ actor helpers
def A(who, x, g, h, d=1, act="idle", wp=None, **k):
    """human actor; troop weapons come from outfits.KIT unless the act draws its own"""
    if act in ("strike", "thrust", "charge", "block", "guard", "shout", "throw"):   # actions2 draws the weapon itself
        sh, w_ = outfits.KIT.get(who, (None, None)); w_ = wp if wp is not None else w_
        if act == "charge" and w_ in ("arquebus", None): w_ = "estoque" if act != "charge" else "spear"
        k.setdefault("weapon", {"estoque": "gladius", "montante": "gladius", "pike": "spear", "halberd": "spear", "lance": "spear", "arquebus": "gladius"}.get(w_, w_ or "gladius"))
        k.setdefault("shield", "none")
    elif act not in actions3.ACTS and "post" not in k:
        sh, w_ = outfits.KIT.get(who, (None, None))
        w_ = wp if wp is not None else w_
        if w_ and w_ not in ("rammer", "pick"): k["post"] = arms.kit(None, w_, h, d, ang=k.pop("ang", None))
    elif act in ("kneel_surrender",) and wp: k["weapon"] = wp
    return Hum(who, x, g, h, d, act, **k)


def troop(kind, n, x0, dx, g, h, d=1, act="idle", start=0, dg=24, **k):
    out = []
    for i in range(n):
        who = cast25.make(kind, start + i)
        kk = dict(k); kk.setdefault("seed", i * 0.53); kk.setdefault("off", i * 0.37)
        if act == "go" and "route" in k:
            r0 = k["route"]; kk["route"] = [(p[0] + i * dx, p[1] + (i % 2) * dg) for p in r0]; kk["t0"] = k.get("t0", 0) + i * 0.07
        out.append(A(who, x0 + i * dx, g + (i % 2) * dg, h * (1 - 0.04 * (i % 2)), d, act, **kk))
    return out


def mapimg(name, *ovs):
    def load():
        im = Image.open(os.path.join(MAPS, name + ".png")).convert("RGBA").resize((W, H), Image.LANCZOS)
        for o in ovs: im.alpha_composite(Image.open(os.path.join(MAPS, o + ".png")).convert("RGBA").resize((W, H), Image.LANCZOS))
        return im.convert("RGB")
    return cache("map9:" + name + "+" + "+".join(ovs), load)


# ------------------------------------------------------------------ overlays
def name_tag(pen, name, sub, u, x=90, y=900):
    """lower-third: parchment ribbon with a red seal"""
    if u <= 0: return
    a = int(255 * clamp(u * 2.5)); e = ease_out(clamp(u * 1.6)); w_ = max(len(name) * 30, len(sub) * 19) + 120
    x1 = x + w_ * e
    pen.poly([(x, y - 54), (x1, y - 54), (x1 + 26, y), (x1, y + 54), (x, y + 54)], fill=(238, 226, 196, int(a * 0.95)), outline=INKC + (a,), w=4)
    pen.ellipse(x + 2, y, 30, 30, fill=RED + (a,), outline=INKC + (a,), w=3)
    if e > 0.6:
        pen.text((x + 52, y - 16), name, F("BOOKOSB.TTF", 46), fill=(70, 40, 28), anchor="lm", alpha=a * (e - 0.6) / 0.4)
        pen.text((x + 54, y + 28), sub, F("BOOKOSI.TTF", 30), fill=(120, 70, 50), anchor="lm", alpha=a * (e - 0.6) / 0.4)


def chapter(title, sub=None):
    def top(pen, t, D):
        u = prog(t, 0.05, 0.6); a = int(255 * clamp(u * 2))
        pen.line([(560, 420), (560 + 800 * ease_out(u), 420)], (150, 60, 44, a), 4)
        pen.line([(1360 - 800 * ease_out(u), 660), (1360, 660)], (150, 60, 44, a), 4)
        words = title.split(" "); l1, l2 = title, None
        if len(title) > 30:
            mid = len(words) // 2; l1, l2 = " ".join(words[:mid]), " ".join(words[mid:])
        y = 540 if not l2 else 505
        pen.text((960, y), l1, F("BOOKOSB.TTF", 96 * (0.92 + 0.08 * back_out(u))), fill=(70, 40, 28), alpha=a)
        if l2: pen.text((960, y + 110), l2, F("BOOKOSB.TTF", 96 * (0.92 + 0.08 * back_out(u))), fill=(70, 40, 28), alpha=a)
        ren.saltire(pen, (960, 360), 26 * ease_out(u) + 0.1, (176, 40, 36), 3)
        if sub: pen.text((960, 720), sub, F("BOOKOSI.TTF", 40), fill=(120, 70, 50), alpha=a)
    return top


def big_text(lines, at, size=80, y=540, col=(70, 40, 28), box=True):
    def top(pen, t, D):
        u = prog(t, at, at + 0.5)
        if u <= 0: return
        a = int(255 * clamp(u * 2)); s = 0.9 + 0.1 * back_out(u)
        if box:
            w_ = max(len(l) for l in lines) * size * 0.5 + 120; h_ = len(lines) * size * 1.2 + 60
            pen.poly([(960 - w_ / 2, y - h_ / 2), (960 + w_ / 2, y - h_ / 2), (960 + w_ / 2, y + h_ / 2), (960 - w_ / 2, y + h_ / 2)], fill=(238, 226, 196, int(a * 0.9)), outline=INKC + (a,), w=4)
        for i, l in enumerate(lines):
            pen.text((960, y - (len(lines) - 1) * size * 0.6 + i * size * 1.2), l, F("BOOKOSB.TTF", size * s), fill=col, alpha=a)
    return top


def route(pts, t0, t1, col=(176, 40, 36), w=7, head=True):
    """animated dashed arrow along pixel points between local times t0..t1"""
    L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    def at(v):
        for i in range(len(L) - 1):
            if L[i] <= v <= L[i + 1]:
                k = (v - L[i]) / max(1e-6, L[i + 1] - L[i]); return (lerp(pts[i][0], pts[i + 1][0], k), lerp(pts[i][1], pts[i + 1][1], k))
        return pts[-1]
    def f(pen, t, D):
        u = ease_io(prog(t, t0, t1)); tot = L[-1] * u; s = 0.0
        if u <= 0: return
        while s < tot:
            e = min(tot, s + 22); pen.line([at(s), at((s + e) / 2), at(e)], (240, 228, 196), w + 5); pen.line([at(s), at((s + e) / 2), at(e)], col, w); s += 36
        if head:
            p = at(tot); q = at(max(0, tot - 20)); ang = math.atan2(p[1] - q[1], p[0] - q[0])
            pen.poly([(p[0] + math.cos(ang) * 24, p[1] + math.sin(ang) * 24), (p[0] + math.cos(ang + 2.5) * 20, p[1] + math.sin(ang + 2.5) * 20),
                      (p[0] + math.cos(ang - 2.5) * 20, p[1] + math.sin(ang - 2.5) * 20)], fill=col, outline=INKC, w=3)
    return f


def pulse(x, y, at, col=(176, 40, 36), r=26):
    def f(pen, t, D):
        if t < at: return
        u = ((t - at) % 1.4) / 1.4
        pen.ellipse(x, y, r * (1 + u * 1.6), r * (1 + u * 1.6), fill=None, outline=col + (int(230 * (1 - u)),), w=5)
        pen.ellipse(x, y, r * 0.45, r * 0.45, fill=col, outline=INKC, w=3)
    return f


def mlabel(x, y, s, at, size=46):
    def f(pen, t, D):
        u = prog(t, at, at + 0.4)
        if u > 0: pen.text((x, y), s, F("BOOKOSB.TTF", size * (0.85 + 0.15 * back_out(u))), fill=(60, 40, 28), alpha=255 * clamp(u * 2), stroke=4, stroke_fill=(240, 228, 196))
    return f


def fog(dens=0.5, seed=1):
    def f(pen, t, D):
        r = random.Random(seed)
        for i in range(9):
            y = r.uniform(560, 1060); w_ = r.uniform(500, 1100); sp = r.uniform(12, 30)
            x = (r.uniform(0, W + w_) + t * sp) % (W + w_ * 2) - w_
            pen.ellipse(x, y, w_, r.uniform(40, 90), fill=(226, 230, 232, int(r.uniform(40, 90) * dens)), outline=None, w=0)
    return f


def torches(pts, t_off=0.0):
    def f(pen, t, D):
        for i, (x, y) in enumerate(pts):
            fl = 1 + 0.12 * math.sin(t * 13 + i * 2.1) + 0.06 * math.sin(t * 29 + i)
            pen.ellipse(x, y, 110 * fl, 90 * fl, fill=(255, 180, 90, 40), outline=None, w=0)
            pen.ellipse(x, y, 50 * fl, 42 * fl, fill=(255, 200, 120, 60), outline=None, w=0)
            pen.line([(x - 8, y + 60), (x - 4, 1000)], OUT, 11); pen.line([(x - 8, y + 60), (x - 4, 1000)], (110, 80, 54), 6)   # stake
            arms.torch(pen, (x - 6, y + 70), 380, t + i)
    return f


def smoke_field(n=6, y=700, seed=3, alpha=110):
    def f(pen, t, D):
        r = random.Random(seed)
        for i in range(n):
            x = (r.uniform(0, W) + t * r.uniform(8, 20)) % (W + 400) - 200; yy = y + r.uniform(-80, 80); s = r.uniform(120, 260)
            pen.ellipse(x, yy, s, s * 0.5, fill=(222, 218, 210, alpha), outline=None, w=0)
    return f


def cannons(specs):
    """[(x, g, s, d, fire_at_local or None, per)]"""
    def f(pen, t, D):
        for (x, g, s, d, fa, per) in specs: actions3.cannon(pen, x, g, s, t, d, fire_at=fa, per=per)
    return f


def coins(x, y, n0, n1, t0, t1, s=2.0):
    def f(pen, t, D):
        n = int(round(lerp(n0, n1, ease_io(prog(t, t0, t1))))); coin_stack(pen, x, y, n, s)
    return f


def gift(x, y, at):
    def f(pen, t, D):
        u = prog(t, at, at + 0.8)
        if u <= 0: return
        s = 120 * back_out(clamp(u * 1.5)); lid = ease_out(prog(t, at + 0.9, at + 1.5))
        pen.poly([(x - s, y), (x + s, y), (x + s, y - s * 1.2), (x - s, y - s * 1.2)], fill=(176, 40, 36), outline=OUT, w=4)
        pen.line([(x, y), (x, y - s * 1.2)], GOLD, 10)
        ly = y - s * 1.2 - lid * s * 1.2
        pen.poly([(x - s * 1.1, ly), (x + s * 1.1, ly), (x + s * 1.1, ly - s * 0.3), (x - s * 1.1, ly - s * 0.3)], fill=(196, 50, 44), outline=OUT, w=4)
        if lid > 0.3: ren.fleur(pen, x, y - s * 1.5 - lid * s * 0.4, s * 0.55 * lid, BLUE)
    return f


def letter_card(lines, at):
    def f(pen, t, D):
        u = prog(t, at, at + 0.6)
        if u <= 0: return
        a = int(255 * clamp(u * 2)); cx, cy = 960, 520
        pen.poly([(cx - 520, cy - 300), (cx + 520, cy - 310), (cx + 530, cy + 300), (cx - 510, cy + 310)], fill=(242, 232, 206, a), outline=INKC + (a,), w=5)
        for i, l in enumerate(lines):
            pen.text((cx, cy - 90 + i * 110), l, F("BOOKOSBI.TTF", 70), fill=(80, 46, 30), alpha=a * clamp((t - at - 0.4 - i * 0.5) * 2))
        pen.ellipse(cx + 380, cy + 220, 50, 50, fill=RED + (a,), outline=INKC + (a,), w=3)
        ren.fleur(pen, cx + 380, cy + 214, 28, (240, 200, 120))
    return f


def calendar(day, month, at, year=None):
    def f(pen, t, D):
        u = prog(t, at, at + 0.5)
        if u <= 0: return
        s = 0.8 + 0.2 * back_out(u); cx, cy = 960, 540; w_, h_ = 360 * s, 420 * s; a = int(255 * clamp(u * 2))
        pen.poly([(cx - w_ / 2, cy - h_ / 2), (cx + w_ / 2, cy - h_ / 2), (cx + w_ / 2, cy + h_ / 2), (cx - w_ / 2, cy + h_ / 2)], fill=(246, 240, 226, a), outline=INKC + (a,), w=5)
        pen.poly([(cx - w_ / 2, cy - h_ / 2), (cx + w_ / 2, cy - h_ / 2), (cx + w_ / 2, cy - h_ / 2 + 90 * s), (cx - w_ / 2, cy - h_ / 2 + 90 * s)], fill=RED + (a,), outline=INKC + (a,), w=5)
        pen.text((cx, cy - h_ / 2 + 46 * s), month, F("BOOKOSB.TTF", 50 * s), fill=(250, 240, 226), alpha=a)
        pen.text((cx, cy + 40 * s), str(day), F("BOOKOSB.TTF", 200 * s), fill=(70, 40, 28), alpha=a)
        if year: pen.text((cx, cy + 170 * s), year, F("BOOKOSI.TTF", 44 * s), fill=(120, 70, 50), alpha=a)
    return f


def comment(pen, cx, cy, u, k):
    if u <= 0: return
    a = int(255 * clamp(u * 2)); w = 760; h = 120
    pen.poly([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)], fill=(250, 246, 236, a), outline=OUT + (a,), w=4)
    pen.ellipse(cx - w / 2 + 70, cy, 40, 40, fill=[(176, 50, 40), (70, 110, 150), (120, 150, 90)][k] + (a,), outline=OUT + (a,), w=3)
    for j in range(2): pen.line([(cx - w / 2 + 140, cy - 20 + j * 36), (cx + w / 2 - 60 - j * 160, cy - 20 + j * 36)], (150, 130, 110, a), 8)


def sub_card(pen, t, D):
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


# ------------------------------------------------------------------ the declarative shot
class Shot:
    """bg: plate name | ('map', name, *overlays) | callable(t). cam=(size, move, angle, (fx, fy)).
    stamps: (lines, abs_time, x, y[, size]); tags: (name, sub, abs_t0[, abs_t1]); top/over/under: fn or list of fns."""
    def __init__(self, bg, acts=(), cam=("wide", "push", None, (0.5, 0.5)), key="day", under=None, over=None, top=None, stamps=(), tags=(), name="shot", dark=0.0, amount=1.0):
        self.bg, self.acts, self.cam, self.key, self.stamps, self.tags, self.dark, self.amount = bg, acts, cam, key, stamps, tags, dark, amount
        L = lambda v: [] if v is None else (v if isinstance(v, list) else [v])
        self.under, self.over, self.top = L(under), L(over), L(top)
        self.__name__ = name; self.start = 0.0
    def __call__(self, t, D):
        st = self.start
        def top(pen, t, D):
            for f in self.top: f(pen, t, D)
            for s in self.stamps:
                lines, at, x, y = s[:4]; size = s[4] if len(s) > 4 else 56
                stamp(pen, x, y, lines if isinstance(lines, list) else [lines], prog(t, at - st - 0.15, at - st + 0.45), size=size)
            for tg in self.tags:
                n_, sub, a0 = tg[:3]; a1 = tg[3] if len(tg) > 3 else 1e9
                u = prog(t, a0 - st, a0 - st + 0.6) * (1 - prog(t, a1 - st - 0.3, a1 - st))
                name_tag(pen, n_, sub, u)
        bg = self.bg
        if isinstance(bg, tuple) and bg[0] == "map": bg = (lambda nm, ov: (lambda t: mapimg(nm, *ov)))(bg[1], bg[2:])
        c_ = list(self.cam) + [None] * 4; size, move, angle, focus = c_[0], c_[1], c_[2], (c_[3] or (0.5, 0.5))
        fx = lambda img, t, D: PL.camera(img, t, D, size=size, focus=focus, move=move, angle=angle, amount=self.amount, seed=int(st))
        und = (lambda pen, t, D: [f(pen, t, D) for f in self.under]) if self.under else None
        ov = (lambda pen, t, D: [f(pen, t, D) for f in self.over]) if self.over else None
        key = self.key
        if key == "day" and isinstance(self.bg, str) and "@" in self.bg:   # actors take the plate's time-of-day light
            import civil; m_ = self.bg.split("@")[1]; key = m_ if m_ in civil.LIGHTS else "day"
        return SCN(bg, self.acts, under=und, over=ov, img_fx=fx, top=top, key=key, dark=self.dark)(t, D)


S = []
def add(end, fn, look=("day", None), gags=()): S.append((end, fn, look, list(gags)))
def cut(n, word, occ=1): return wt(n, word, occ) - 0.1


# =================================================================== P0 — gancho (1–8)
add(L1(1), Shot("parque@fog", troop("lansquenete", 5, 300, 260, 800, 230, 1, "go", route=[(-300, 800), (2300, 800)], per=1.1) +
                troop("arcabucero", 3, 200, 300, 860, 260, 1, "go", route=[(-500, 860), (2200, 860)], start=10),
                cam=("extreme_wide", "push", None, (0.5, 0.5)), over=fog(0.9), name="h_amanece",
                stamps=[(["24 de febrero de 1525"], L0(1) + 0.6, 960, 150, 60), (["norte de Italia"], wt(1, "norte"), 960, 260, 44)]), ("day", None),
    [("sfx", L0(1), "synth:wind:5.0", 0.25)])
add(L1(2), Shot("parque@fog", [Rider("francisco_helm", 300, 960, 430, 1, "gallop", bard=BLUE, fleur=GOLD, hcol="white", weapon="estoque", fall_at=1.6, speed=420, thrown=True)],
                cam=("full", "handheld", None, (0.5, 0.55)), over=fog(0.7), name="h_cae"), ("day", None),
    [("shake", L0(2) + 1.9, 0.5, 14), ("sfx", L0(2) + 0.1, "synth:steps:1.6", 0.3)])
add(L1(3), Shot("parque@fog", [A("francisco_helm", 960, 960, 520, 1, "kneel_up", per=2.6)], cam=("medium", "push", None, (0.5, 0.52)), over=fog(0.5), name="h_jinete",
                top=[]), ("day", None), [("sun", 960, 420, wt(3, "lirios"), L1(3))])
add(L1(4), Shot("parque@fog", [A("francisco_helm", 960, 980, 440, 1, "kneel_up", per=3.0)] +
                [A("urbieta", 520, 1000, 440, 1, "pike"), A("davila", 1420, 1000, 440, -1, "strike", wp="estoque", per=1.6), A("pita", 1180, 920, 400, -1, "pike", push=0.2),
                 A(cast25.make("arcabucero", 20), 700, 920, 400, 1, "aim")],
                cam=("wide", "push", "low", (0.5, 0.6)), over=fog(0.4), name="h_rodean"), ("day", None))
add(L1(5), Shot("parque@fog", [A("francisco_helm", 960, 990, 450, 1, "kneel_up", per=3.4), A("urbieta", 560, 1000, 450, 1, "idle", view="front34", brow="raised", wp="pike"),
                               A("pita", 1360, 1000, 440, -1, "idle", view="front34", brow="raised", wp="pike")],
                cam=("full", "drift", None, (0.5, 0.58)), over=fog(0.4), name="h_quien"), ("day", None), [("s", "?", 600, 330, L0(5) + 0.6, L1(5)), ("s", "?", 1320, 330, L0(5) + 1.1, L1(5))])
add(L1(6), Shot("campo_fr@golden", [A("francisco", 960, 1010, 560, 1, "idle", view="front34", brow="focused", mouth="smile", wp="banner_fleur")],
                cam=("medium", "push", "low", (0.5, 0.5)), name="h_francisco", tags=[("Francisco I", "rey de Francia", wt(6, "Francisco"), L1(6))]), ("warm", "dust"),
    [("punch", wt(6, "Francisco"), 0.06)])
add(L1(7), Shot("parque@overcast", [A("francisco_helm", 960, 990, 450, 1, "kneel_surrender"), A("urbieta", 560, 1000, 450, 1, "pike"), A("davila", 1360, 1000, 450, -1, "idle", wp="estoque", ang=-40),
                                    A("pita", 1160, 930, 400, -1, "pike")],
                cam=("wide", "pull", "high", (0.5, 0.6)), name="h_prisionero", over=fog(0.25)), ("day", None))
add(cut(8, "el día en que"), Shot("pavia@dawn", [], cam=("extreme_wide", "push", None, (0.5, 0.45)), name="h_titulo",
                                 top=big_text(["LA BATALLA DE PAVÍA"], 0.5, 96, 300)), ("warm", None), [("punch", L0(8) + 1.2, 0.06)])
add(L1(8), Shot("land_meseta_2@golden", troop("piquero_es", 6, -200, 240, 960, 400, 1, "go", route=[(-200, 960), (2300, 960)], per=1.05) +
                [A("guardia", -500, 990, 420, 1, "go", route=[(-500, 990), (2400, 990)], wp="banner_borgona")],
                cam=("wide", "pan_r", "low", (0.5, 0.55)), name="h_infanteria"), ("warm", "dust"))

# =================================================================== P1 — dos reyes (9–22)
add(L1(9), Shot("parch", [], cam=("wide", None), name="c1", top=chapter("Dos reyes jóvenes y un solo premio: Italia")), ("paper", None), [("sfx", L0(9), "file:sting", 0.25)])
add(L1(10), Shot("sala", [A("carlos", 640, 1000, 500, 1, "idle", view="front34"), A("francisco", 1280, 1000, 520, -1, "idle", view="front34", brow="focused")],
                 cam=("full", "push", None, (0.5, 0.55)), name="dos_reyes", key="interior"), ("warm", None))
add(cut(11, "rey de Castilla"), Shot("sala", [A("carlos", 900, 1010, 560, 1, "idle", view="front34", mouth="line")], cam=("medium", "push", None, (0.47, 0.5)), key="interior",
                                     name="carlos_retrato", tags=[("Carlos I de España", "y V de Alemania", L0(11) + 0.4, cut(11, "rey de Castilla"))]), ("warm", None))
add(L1(11), Shot(("map", "europa", "europa_ov_carlos"), [], cam=("wide", "push", None, (0.45, 0.5)), name="carlos_mapa",
                 top=[pulse(612, 815, wt(11, "Castilla") - cut(11, "rey de Castilla")), mlabel(760, 200, "Países Bajos", wt(11, "Países") - cut(11, "rey de Castilla"), 40),
                      mlabel(1200, 140, "Sacro Imperio", wt(11, "emperador") - cut(11, "rey de Castilla"), 44)]), ("paper", None))
add(cut(12, "amante"), Shot("campo_fr", [A("francisco", 900, 1010, 560, 1, "idle", view="front34", mouth="smile", brow="raised")], cam=("medium", "push", None, (0.47, 0.5)),
                            name="fran_retrato", tags=[("Francisco I", "rey de Francia", L0(12) + 0.3, cut(12, "amante"))]), ("day", None))
add(L1(12), Shot("sala", [A("francisco", 760, 1010, 520, 1, "strike", wp="estoque", per=1.8), A("cronista", 1300, 1010, 480, -1, "read", view="front34")],
                 cam=("full", "drift", None, (0.5, 0.55)), key="interior", name="fran_arte"), ("warm", None))
add(cut(13, "y desde entonces"), Shot(("map", "italia"), [], cam=("medium", "push", None, (0.4, 0.3)), name="marignano",
                                      top=[pulse(792, 268, 0.6), mlabel(860, 210, "Marignano · 1515", 1.0, 44)]), ("paper", None))
add(L1(13), Shot("land_meseta_1@golden", [Rider("francisco_helm", 960, 980, 460, 1, "rear", bard=BLUE, fleur=GOLD, weapon="estoque", speed=0, brow="focused")],
                 cam=("full", "push", "low", (0.5, 0.5)), name="rey_guerrero"), ("warm", "dust"), [("sun", 960, 400, wt(13, "invencible") - 0.4, L1(13))])
add(L1(14), Shot("sala", [A("carlos", 520, 1000, 480, 1, "idle", view="side", brow="focused"), A("francisco", 1400, 1000, 500, -1, "idle", view="side", brow="focused")],
                 cam=("wide", "push", None, (0.5, 0.5)), key="interior", name="ambos", top=big_text(["ITALIA"], wt(14, "Italia") - L0(14), 90, 300)), ("warm", None),
    [("punch", wt(14, "Italia"), 0.07)])
add(L1(15), Shot(("map", "italia"), [], cam=("wide", "push", None, (0.5, 0.45)), name="estados",
                 top=[pulse(775, 252, wt(15, "Milán") - L0(15)), pulse(745, 424, wt(15, "Génova") - L0(15)), pulse(1376, 1006, wt(15, "Nápoles") - L0(15))]), ("paper", None))
add(L1(16), Shot("market", troop("lansquenete", 0, 0, 0, 0, 0) + [A(outfits.make("mercader", 3), 640, 1000, 430, 1, "talk", view="front34"),
                                                                    A(outfits.make("mercader", 5), 1100, 1000, 430, -1, "listen", view="front34"),
                                                                    A(outfits.make("mujer", 4), 1480, 1004, 400, -1, "go", route=[(1700, 1004), (300, 1004)])],
                 cam=("full", "drift", None, (0.5, 0.55)), name="comercio", under=coins(860, 930, 2, 14, 0.4, 3.0)), ("day", None))
add(L1(17), Shot("land_olivar_2@overcast", troop("lansquenete", 4, 300, 150, 980, 400, 1, "pike", start=30) + troop("suizo", 4, 1640, -150, 980, 400, -1, "pike", start=40),
                 cam=("wide", "handheld", None, (0.5, 0.55)), name="guerras_italia", over=smoke_field(5, 760),
                 stamps=[(["Guerras de Italia"], wt(17, "Guerras"), 960, 150, 60)]), ("day", "dust"), [("sfx", L0(17), "synth:steps:5.0", 0.25)])
add(L1(18), Shot("campo_fr@golden", [Rider("francisco", 960, 1000, 460, 1, "stand", bard=BLUE, fleur=GOLD, weapon="estoque", speed=0)] + troop("gendarme", 3, 300, 160, 940, 360, 1, "idle"),
                 cam=("full", "push", None, (0.5, 0.5)), name="golpe", stamps=[(["otoño de 1524"], L0(18) + 0.3, 960, 150, 60)]), ("warm", None))
add(cut(19, "entró en Milán"), Shot("land_sierra_2@overcast", troop("gendarme", 3, -100, 260, 950, 300, 1, "go", route=[(-100, 950), (2200, 900)], per=1.2) +
                                    troop("suizo", 5, -400, 200, 1000, 330, 1, "go", route=[(-400, 1000), (2100, 1000)], start=50),
                                    cam=("wide", "pan_r", None, (0.5, 0.55)), name="alpes", over=PL_snow if False else None,
                                    stamps=[(["los Alpes"], L0(19) + 0.3, 960, 150, 56)]), ("day", None), [("sfx", L0(19), "synth:wind:4.0", 0.3)])
add(L1(19), Shot(("map", "italia"), [], cam=("medium", "push", None, (0.42, 0.32)), name="ruta_milan",
                 top=[route([(365, 296), (522, 304), (775, 252)], 0.2, 1.6, BLUE), pulse(775, 252, 1.6, BLUE), route([(775, 252), (772, 297)], wt(19, "Pavía") - cut(19, "entró en Milán"),
                                                                                                         wt(19, "Pavía") - cut(19, "entró en Milán") + 0.8, BLUE),
                      mlabel(700, 330, "Pavía", wt(19, "Pavía") - cut(19, "entró en Milán") + 0.4, 46)]), ("paper", None))
add(L1(20), Shot("land_meseta_3@golden", troop("piquero_es", 5, -300, 260, 960, 400, 1, "go", route=[(-300, 960), (2300, 960)], per=1.05, start=60) +
                 troop("arcabucero", 3, -200, 320, 1010, 420, 1, "go", route=[(-800, 1010), (2300, 1010)], start=70),
                 cam=("wide", "pan_r", "low", (0.5, 0.55)), name="serie", stamps=[(["Serie: los Tercios"], wt(20, "Tercios") - 0.6, 960, 150, 60)]), ("warm", "dust"))
add(L1(21), Shot("parch", [], name="cta_sub", top=sub_card), ("paper", None), [("sun", 960, 560, L0(21) + 0.3, L1(21)), ("punch", L0(21) + 0.3, 0.06), ("sfx", L0(21) + (L1(21) - L0(21)) * 0.55, "file:ding", 0.3)])
add(L1(22), Shot("pavia", [], cam=("extreme_wide", "push", None, (0.5, 0.5)), name="vamos_pavia"), ("day", None), [("punch", L0(22) + 0.4, 0.05)])

# =================================================================== P2 — la ciudad que no se rinde (23–35)
add(L1(23), Shot("parch", [], name="c2", top=chapter("Una ciudad que no se rinde")), ("paper", None), [("sfx", L0(23), "file:sting", 0.25)])
add(cut(24, "a unos treinta"), Shot("pavia", [A(outfits.make("campesino", 8), 600, 960, 300, 1, "go", route=[(200, 960), (1700, 960)])], cam=("wide", "pan_r", None, (0.5, 0.5)), name="pavia_ciudad",
                                   stamps=[(["Pavía"], L0(24) + 0.3, 960, 150, 60), (["río Tesino"], wt(24, "Tesino"), 1400, 640, 44)]), ("day", None))
add(L1(24), Shot(("map", "pavia"), [], cam=("wide", "push", None, (0.5, 0.5)), name="pavia_mapa",
                 top=[route([(1007, 270), (972, 734)], 0.2, 1.4, (60, 60, 60), w=5), mlabel(1160, 500, "≈ 30 km", 0.8, 50), pulse(972, 734, 0.3)]), ("paper", None))
add(L1(25), Shot("murallas_pv", troop("arcabucero", 3, 300, 220, 1000, 420, 1, "idle", start=80, view="front34") + troop("lansquenete", 3, 1100, 230, 1000, 420, -1, "idle", start=90, view="front34"),
                 cam=("wide", "push", None, (0.5, 0.55)), name="guarnicion", stamps=[(["≈ 6.000 hombres"], wt(25, "unos seis"), 960, 150, 60)]), ("day", None))
add(L1(26), Shot("murallas_pv", [A("leyva", 960, 1010, 560, 1, "idle", view="front34", brow="focused")], cam=("medium", "push", None, (0.5, 0.5)), name="leyva",
                 tags=[("Antonio de Leyva", "jefe de la guarnición", wt(26, "Antonio"), L1(26))]), ("day", None))
add(L1(27), Shot("sala", [A("leyva", 760, 1010, 520, 1, "worried" if False else "idle", brow="sad", mouth="frown")], cam=("full", "push", None, (0.5, 0.55)), key="interior", name="dinero",
                 under=coins(1180, 900, 12, 1, 0.3, 2.6)), ("warm", None), [("s", "sweat", 820, 420, wt(27, "dinero"), L1(27))])
add(L1(28), Shot("murallas_pv", [A("leyva", 560, 1010, 480, 1, "talk", view="front34")] + troop("lansquenete", 3, 1060, 240, 1010, 460, -1, "argue", start=100),
                 cam=("full", "drift", None, (0.55, 0.55)), name="mercenarios", stamps=[(["sin paga, no hay lucha"], wt(28, "un mercenario"), 960, 150, 52)]), ("day", None))
add(L1(29), Shot("forge", [A(outfits.make("herrero", 2), 760, 1000, 470, 1, "hammer"), A("leyva", 1300, 1010, 470, -1, "idle", view="front34", brow="focused")],
                 cam=("full", "push", None, (0.5, 0.58)), key="ember", name="fundir", under=coins(1000, 930, 0, 16, 1.5, 6.0, 2.4),
                 stamps=[(["plata de las iglesias"], wt(29, "plata"), 960, 150, 50)]), ("warm", "embers"), [("sfx", L0(29), "synth:fire:6.0", 0.3)])
add(L1(30), Shot("murallas_pv", [A("leyva", 900, 1000, 470, 1, "gout_sit")] + troop("arcabucero", 2, 1300, 220, 1010, 440, -1, "idle", start=110, view="front34"),
                 cam=("full", "push", None, (0.55, 0.55)), name="gota", stamps=[(["gota"], wt(30, "gota"), 900, 150, 56)],
                 under=lambda pen, t, D: pen.poly([(820, 1000), (1000, 1000), (990, 880), (830, 880)], fill=(120, 80, 50), outline=OUT, w=4)), ("day", None))
add(cut(31, "intentaron asaltos"), Shot("pavia_asedio", [], cam=("wide", "handheld", None, (0.6, 0.5)), name="bombardeo",
                                        over=cannons([(300, 1000, 70, 1, 0.4, None), (640, 1020, 74, 1, 1.4, None), (1000, 1010, 70, 1, 2.6, None)]),
                                        stamps=[(["otoño e invierno"], L0(31) + 1.2, 960, 150, 52)]), ("day", "dust"),
    [("shake", L0(31) + 0.5, 0.4, 10), ("shake", L0(31) + 1.5, 0.4, 10), ("shake", L0(31) + 2.7, 0.4, 10)])
add(cut(31, "y hasta trataron"), Shot("pavia_asedio@overcast", troop("suizo", 3, 1300, 90, 1000, 330, 1, "climb", start=120, dur=4.0, rise=230) +
                                      troop("gendarme", 3, 900, -200, 1010, 360, 1, "charge", start=130, route=[(200, 1010), (1300, 1010)]),
                                      cam=("wide", "push", None, (0.6, 0.5)), name="asaltos"), ("day", "dust"))
add(L1(31), Shot("pavia@overcast", troop("artillero_fr", 4, 300, 300, 1000, 380, 1, "dig", start=140), cam=("wide", "push", None, (0.4, 0.62)), name="desviar_rio",
                 stamps=[(["desviar el río"], wt(31, "desviar"), 960, 150, 52)]), ("day", None))
add(L1(32), Shot("pavia@sunset", [], cam=("extreme_wide", "push", None, (0.5, 0.5)), name="aguanta", over=lambda pen, t, D: snow(pen, t, 90, seed=5),
                 stamps=[(["mes tras mes"], wt(32, "mes"), 960, 150, 60)]), ("warm", None))
add(L1(33), Shot("campo_fr", [A("francisco", 860, 1010, 520, 1, "idle", view="front34", mouth="smile"), A("noble_fr", 1300, 1000, 470, -1, "listen", view="front34")],
                 cam=("full", "push", None, (0.5, 0.55)), name="hambre"), ("day", None))
add(cut(34, "el parque"), Shot(("map", "pavia"), [], cam=("medium", "push", None, (0.5, 0.6)), name="alrededor",
                               top=[pulse(972, 734, 0.3, BLUE, 40)]), ("paper", None))
add(L1(34), Shot("mirabello", troop("gendarme", 2, 300, 900, 960, 360, 1, "go", route=[(-200, 960), (2200, 960)], per=1.3, start=150), cam=("wide", "pan_r", None, (0.5, 0.5)), name="mirabello",
                 stamps=[(["parque de Mirabello"], wt(34, "parque"), 960, 150, 60), (["un muro de varios km"], wt(34, "un muro"), 960, 260, 44)]), ("day", None))
add(L1(35), Shot("campo_fr", [A("francisco", 760, 1010, 520, 1, "laugh", view="front34"), A("noble_fr2", 1100, 1000, 480, -1, "drink"), A("noble_fr", 1420, 1000, 470, -1, "laugh", view="front34")],
                 cam=("full", "drift", None, (0.5, 0.55)), name="seguro"), ("day", None))

# =================================================================== P3 — socorro (36–45)
add(L1(36), Shot("parch", [], name="c3", top=chapter("Llega el ejército de socorro")), ("paper", None), [("sfx", L0(36), "file:sting", 0.25)])
add(L1(37), Shot("sala", [A("carlos", 960, 1010, 540, 1, "read_letter", view="front34", brow="focused")], cam=("medium", "push", None, (0.5, 0.5)), key="interior", name="carlos_lejos",
                 stamps=[(["Carlos, en España"], L0(37) + 0.4, 960, 150, 52)]), ("warm", None))
add(L1(38), Shot("campo_imp", troop("lansquenete", 4, -100, 250, 980, 380, 1, "go", route=[(-100, 980), (2200, 980)], start=160) +
                 troop("arcabucero", 3, -400, 280, 1020, 400, 1, "go", route=[(-500, 1020), (2200, 1020)], start=170),
                 cam=("wide", "pan_r", None, (0.5, 0.55)), name="socorro"), ("day", "dust"))
add(cut(39, "un noble francés"), Shot("campo_imp", [A("lannoy", 960, 1010, 540, 1, "idle", view="front34", brow="focused")], cam=("medium", "push", None, (0.5, 0.5)), name="lannoy",
                                      tags=[("Carlos de Lannoy", "virrey de Nápoles", wt(39, "Carlos"), cut(39, "un noble francés"))]), ("day", None))
add(cut(39, "y, sobre todo"), Shot("campo_imp", [A("borbon", 960, 1010, 540, 1, "idle", view="front34", brow="raised")], cam=("medium", "push", None, (0.5, 0.5)), name="borbon",
                                   tags=[("Carlos, duque de Borbón", "noble francés pasado al emperador", wt(39, "el duque"), cut(39, "y, sobre todo"))]), ("day", None))
add(L1(39), Shot("campo_imp", [A("pescara", 960, 1010, 560, 1, "idle", view="front34", brow="focused")] + troop("arcabucero", 2, 400, 1100, 1020, 420, 1, "idle", start=180),
                 cam=("medium", "push", "low", (0.5, 0.5)), name="pescara",
                 tags=[("Fernando de Ávalos", "marqués de Pescara", wt(39, "Fernando"), L1(39))]), ("day", None), [("punch", wt(39, "sobre todo"), 0.05)])
add(cut(40, "al mando de"), Shot("land_meseta_1", troop("lansquenete", 7, -300, 230, 960, 400, 1, "go", route=[(-300, 960), (2300, 960)], start=190, act_kw=None) if False else
                                 [A(cast25.make("lansquenete", 200 + i), -300 + i * 230, 960 + (i % 2) * 24, 400, 1, "go", route=[(-300 + i * 230, 960 + (i % 2) * 24), (2300 + i * 230, 960 + (i % 2) * 24)],
                                    post=(lambda h_: (lambda pen, o, t: ren.pike(pen, o["handN"], 4, h_)))(400)) for i in range(7)],
                                 cam=("wide", "pan_r", "low", (0.5, 0.55)), name="lansquenetes", stamps=[(["lansquenetes"], wt(40, "lansquenetes"), 960, 150, 60)]), ("day", "dust"),
    [("sfx", L0(40), "synth:steps:6.0", 0.3)])
add(cut(40, "y la infantería"), Shot("campo_imp", [A("frundsberg", 960, 1010, 580, 1, "idle", view="front34", wp="montante", brow="focused")], cam=("medium", "push", None, (0.5, 0.5)),
                                     name="frundsberg", tags=[("Georg von Frundsberg", "«el padre de los lansquenetes»", wt(40, "Georg"), cut(40, "y la infantería"))]), ("day", None))
add(cut(40, "un arma de fuego"), Shot("land_meseta_2", troop("arcabucero", 6, -200, 260, 980, 400, 1, "go", route=[(-200, 980), (2300, 980)], start=210),
                                      cam=("wide", "pan_r", None, (0.5, 0.55)), name="infanteria_es", stamps=[(["el arcabuz"], wt(40, "el arcabuz"), 960, 150, 64)]), ("day", "dust"))
add(L1(40), Shot("campo_imp", [A(cast25.make("arcabucero", 220), 560, 1010, 520, 1, "aim", fire_at=1.4),
                               A("francisco_helm" if False else "noble_fr2", 1500, 1010, 0, 1, "idle")][:1],
                 cam=("medium", "push", None, (0.45, 0.55)), name="arcabuz_demo",
                 under=lambda pen, t, D: (pen.line([(1500, 1010), (1500, 640)], (110, 80, 54), 14), ren.torso_side.__name__,
                                          _armor_target(pen, 1500, 800, t, 1.45))), ("day", None), [("shake", L0(40) + 0.0, 0.0, 0), ("punch", cut(40, "un arma de fuego") + 1.5, 0.08)])


def _armor_target(pen, x, y, t, hit):
    """a breastplate on a post: the ball punches a hole at `hit` (local s)"""
    st = ren.STEEL
    pen.poly([(x - 90, y - 120), (x + 90, y - 120), (x + 100, y + 60), (x, y + 110), (x - 100, y + 60)], fill=st, outline=OUT, w=5)
    pen.line([(x, y - 110), (x, y + 100)], ren.STEEL_H, 5)
    if t >= hit:
        pen.ellipse(x - 10, y - 20, 16, 16, fill=(30, 26, 26), outline=(90, 90, 96), w=3)
        k = clamp((t - hit) / 0.4)
        for i in range(8):
            a = i * math.pi / 4; pen.line([(x - 10 + math.cos(a) * 18, y - 20 + math.sin(a) * 18), (x - 10 + math.cos(a) * (18 + 30 * k), y - 20 + math.sin(a) * (18 + 30 * k))], (255, 220, 150, int(220 * (1 - k))), 3)


add(L1(41), Shot(("map", "pavia"), [], cam=("wide", "push", None, (0.55, 0.55)), name="llegan",
                 top=[route([(1700, 300), (1400, 560), (1060, 700)], 0.3, 2.6, RED), pulse(972, 734, 0.3, BLUE)],
                 stamps=[(["finales de enero de 1525"], L0(41) + 0.3, 960, 980, 50)]), ("paper", None))
add(L1(42), Shot("campo_imp@overcast", [A("pescara", 600, 1010, 480, 1, "look_far"), A(cast25.make("lansquenete", 230), 900, 1000, 440, 1, "look_far")] +
                 troop("arcabucero", 2, 1250, 260, 1010, 420, 1, "idle", start=231), cam=("wide", "drift", None, (0.5, 0.55)), name="se_observan",
                 stamps=[(["semanas"], wt(42, "semanas"), 960, 150, 56)]), ("day", None))
add(L1(43), Shot("tienda", [A("pescara", 760, 1000, 520, 1, "idle", brow="sad"), A("lannoy", 1300, 1000, 520, -1, "idle", brow="sad", view="front34")], key="candle" if "candle" in __import__("civil").LIGHTS else "interior",
                 cam=("full", "push", None, (0.5, 0.6)), name="sin_dinero", under=coins(1020, 790, 10, 1, 0.3, 3.0)), ("candle", None))
add(L1(44), Shot("campo_imp@overcast", troop("lansquenete", 3, 500, 260, 1000, 440, 1, "argue", start=240) +
                 [A(cast25.make("lansquenete", 250), 1300, 1000, 420, 1, "go", route=[(1300, 1000), (2300, 1000)])], cam=("wide", "push", None, (0.5, 0.55)), name="se_desharia"), ("day", None))
add(L1(45), Shot("tienda", [A("pescara", 960, 1000, 560, 1, "point", view="front34", brow="angry")], cam=("medium_close", "crash_zoom", None, (0.5, 0.42)), key="interior", name="hacerlo_ya"),
    ("candle", None), [("punch", wt(45, "hacerlo ya"), 0.09)])

# =================================================================== P4 — la noche (46–56)
add(L1(46), Shot("parch", [], name="c4", top=chapter("La noche del 23 al 24 de febrero")), ("paper", None), [("sfx", L0(46), "file:sting", 0.25)])
add(cut(47, "a través del muro"), Shot("tienda", [A("pescara", 700, 1000, 500, 1, "point"), A("lannoy", 1280, 1000, 500, -1, "listen", view="front34"),
                                                  A("frundsberg", 1560, 1000, 520, -1, "idle", view="front34")], key="interior", cam=("full", "push", None, (0.5, 0.55)), name="decision"), ("candle", None))
add(L1(47), Shot(("map", "pavia"), [], cam=("medium", "push", None, (0.5, 0.58)), name="por_el_muro",
                 top=[route([(1400, 560), (1100, 640), (980, 670)], 0.1, 1.6, RED), pulse(960, 667, 1.6)]), ("paper", None))
add(L1(48), Shot("mirabello@bluehour", troop("zapador", 5, -100, 220, 980, 400, 1, "go", route=[(-100, 980), (1500, 960)], start=260, per=1.3),
                 cam=("wide", "push", None, (0.5, 0.55)), name="zapadores", over=torches([(260, 760), (900, 780)]),
                 stamps=[(["23 de febrero · noche"], L0(48) + 0.3, 960, 150, 50)]), ("night", None), [("sfx", L0(48), "file:crickets", 0.2)])
add(L1(49), Shot("mirabello_brecha@bluehour", troop("zapador", 4, 880, 140, 960, 420, 1, "dig", start=270), cam=("full", "push", None, (0.55, 0.55)), name="brechas",
                 over=torches([(700, 760), (1500, 770)])), ("night", None), [("sfx", L0(49), "file:clank", 0.15), ("sfx", L0(49) + 1.4, "file:clank", 0.15)])
add(L1(50), Shot("campo_imp@bluehour", troop("arcabucero", 4, 400, 300, 1000, 420, 1, "arcabuz", start=280, per=2.4), cam=("wide", "handheld", None, (0.5, 0.55)), name="engano",
                 over=torches([(300, 780), (1500, 780)])), ("night", None))
add(L1(51), Shot("parch", [], name="curioso", top=calendar(24, "FEBRERO", 0.2)), ("paper", None), [("sfx", L0(51) + 0.2, "file:ting", 0.25)])
add(L1(52), Shot("sala", [A("carlos", 960, 1010, 560, 1, "idle", view="front34", mouth="smile")], cam=("medium", "push", None, (0.5, 0.5)), key="interior", name="cumple",
                 stamps=[(["24 de febrero de 1500"], wt(52, "cumpleaños"), 960, 150, 50)]), ("warm", None))
add(L1(53), Shot("sala", [A("carlos", 760, 1010, 540, 1, "idle", view="front34", mouth="smile")], cam=("full", "push", None, (0.5, 0.55)), key="interior", name="25",
                 top=big_text(["25 años"], 0.2, 110, 420)), ("warm", None), [("punch", L0(53) + 0.3, 0.07)])
add(L1(54), Shot("sala", [A("carlos", 600, 1010, 520, 1, "idle", view="front34", brow="raised")], cam=("full", "drift", None, (0.5, 0.55)), key="interior", name="regalo",
                 under=gift(1200, 980, wt(54, "regalo") - L0(54) - 0.6)), ("warm", None), [("sun", 1200, 760, wt(54, "regalo"), L1(54))])
add(L1(55), Shot("mirabello_brecha@fog", troop("lansquenete", 5, 900, 120, 980, 360, 1, "go", route=[(1100, 880), (1200, 1040), (2300, 1040)], start=290, per=1.0) +
                 troop("arcabucero", 4, 800, 140, 1000, 380, 1, "go", route=[(1100, 880), (1000, 1050), (-400, 1050)], start=300, per=1.0),
                 cam=("wide", "push", None, (0.55, 0.55)), name="entran", over=fog(1.0, 7), stamps=[(["antes del amanecer"], L0(55) + 0.4, 960, 150, 50)]), ("day", None))
add(L1(56), Shot("campo_fr@fog", [A(cast25.make("suizo", 310), 760, 1000, 440, 1, "idle", view="front34", eyes="half", mouth="o"),
                                  A(cast25.make("artillero_fr", 311), 1180, 1000, 430, -1, "look_far")],
                 cam=("full", "push", None, (0.5, 0.55)), over=fog(0.8, 9), name="tardaron"), ("day", None), [("s", "?", 1200, 360, wt(56, "darse cuenta"), L1(56))])

# =================================================================== P5 — la batalla (57–70)
add(L1(57), Shot("parch", [], name="c5", top=chapter("La batalla: la carga del rey y los arcabuces")), ("paper", None), [("sfx", L0(57), "file:sting", 0.25)])
add(L1(58), Shot("parque_abierto@morning", troop("artillero_fr", 2, 260, 380, 1010, 380, 1, "idle", start=320, view="side") +
                 troop("lansquenete", 4, 1300, 140, 900, 260, -1, "collapse", start=330, t0=2.0),
                 over=[cannons([(420, 1040, 78, 1, 0.5, 2.6), (820, 1050, 82, 1, 1.6, 2.6)]), smoke_field(4, 760, 4, 90)], cam=("wide", "handheld", None, (0.5, 0.55)), name="artilleria"),
    ("day", "dust"), [("shake", L0(58) + 0.5, 0.4, 12), ("shake", L0(58) + 1.6, 0.4, 12), ("shake", L0(58) + 3.1, 0.4, 12), ("shake", L0(58) + 4.2, 0.4, 12)])
add(L1(59), Shot("parque_abierto@morning", troop("gendarme", 3, 500, 360, 1000, 420, 1, "cheer", start=340), cam=("full", "push", None, (0.5, 0.55)), name="victoria_fr"), ("day", None))
add(cut(60, "los famosos"), Shot("parque_abierto@morning", [Rider("francisco_helm", 960, 1000, 470, 1, "rear", bard=BLUE, fleur=GOLD, weapon="estoque", speed=0)],
                                 cam=("full", "push", "low", (0.5, 0.48)), name="rey_caballero"), ("warm", "dust"), [("sun", 960, 380, L0(60) + 0.4, cut(60, "los famosos"))])
add(cut(60, "y cargó"), Shot("parque_abierto@morning", [Rider(cast25.make("gendarme", 350 + i), 300 + i * 420, 980 + (i % 2) * 30, 400, 1, "walk", bard=[BLUE, (150, 40, 40), (240, 236, 226)][i % 3],
                                                              fleur=GOLD if i % 3 == 0 else None, weapon="lance", hcol=["white", "bay", "grey", "black"][i % 4], speed=40) for i in range(4)],
                             cam=("wide", "pan_r", None, (0.5, 0.55)), name="gendarmes", stamps=[(["los gendarmes"], wt(60, "gendarmes"), 960, 150, 56)]), ("day", None))
add(L1(60), Shot("parque_abierto@morning", [Rider("francisco_helm", -100, 990, 440, 1, "gallop", bard=BLUE, fleur=GOLD, weapon="lance", speed=520)] +
                 [Rider(cast25.make("gendarme", 360 + i), -500 - i * 380, 960 + (i % 2) * 40, 400, 1, "gallop", bard=[(150, 40, 40), (240, 236, 226), BLUE][i % 3],
                        weapon="lance", hcol=["bay", "grey", "black"][i % 3], speed=520, t0=0.0) for i in range(4)],
                 cam=("wide", "handheld", None, (0.5, 0.55)), name="carga"), ("day", "dust"), [("sfx", cut(60, "y cargó"), "synth:steps:3.0", 0.4), ("shake", cut(60, "y cargó") + 0.3, 1.2, 8)])
add(L1(61), Shot("parque_abierto@morning", [Rider(cast25.make("gendarme", 370 + i), 200 + i * 300, 980 + (i % 2) * 40, 400, 1, "gallop", bard=[(150, 40, 40), BLUE][i % 2], weapon="lance", speed=380) for i in range(3)] +
                 troop("lansquenete", 3, 1300, 200, 1000, 400, -1, "collapse", start=380, t0=1.2),
                 cam=("wide", "handheld", "dutch", (0.55, 0.55)), name="rompe"), ("day", "dust"), [("shake", L0(61) + 1.0, 0.6, 12)])
add(L1(62), Shot("parque_abierto@morning", troop("artillero_fr", 3, 300, 280, 1010, 400, 1, "surrender", start=390) +
                 [Rider(cast25.make("gendarme", 395 + i), 600 + i * 420, 900, 300, 1, "gallop", bard=BLUE, weapon="lance", speed=300) for i in range(3)],
                 over=cannons([(220, 1040, 70, 1, None, None), (560, 1050, 74, 1, None, None)]), cam=("wide", "push", None, (0.45, 0.55)), name="canones_callan",
                 stamps=[(["los cañones, en silencio"], wt(62, "cañones"), 960, 150, 50)]), ("day", None))
add(L1(63), Shot("parque", troop("arcabucero", 4, 400, 340, 990, 440, 1, "aim", start=400), cam=("wide", "push", None, (0.5, 0.55)), name="arcabuceros",
                 stamps=[(["los arcabuceros"], wt(63, "arcabuceros"), 960, 150, 56)]), ("day", None), [("punch", wt(63, "arcabuceros"), 0.06)])
add(L1(64), Shot("parque", [A("pescara", 520, 1000, 480, 1, "point")] + troop("arcabucero", 3, 900, 160, 840, 300, 1, "idle", start=410) +
                 troop("arcabucero", 3, 1400, 150, 860, 300, 1, "idle", start=420), cam=("wide", "drift", None, (0.5, 0.55)), name="grupos",
                 stamps=[(["entre árboles y setos"], wt(64, "entre"), 960, 150, 50)]), ("day", None))
add(L1(65), Shot("parque", [A(cast25.make("arcabucero", 430 + i), 420 + i * 300, 990 + (i % 2) * 20, 440, 1, "arcabuz", per=4.2, off=i * 1.05) for i in range(4)],
                 cam=("wide", "handheld", None, (0.5, 0.55)), name="ciclo", over=smoke_field(3, 660, 6, 70),
                 stamps=[(["disparar"], wt(65, "disparaban"), 380, 150, 44), (["retirarse"], wt(65, "retiraban"), 760, 150, 44), (["recargar"], wt(65, "recargaban"), 1140, 150, 44),
                         (["¡otra vez!"], wt(65, "volvían"), 1520, 150, 44)]), ("day", "dust"))
add(L1(66), Shot("parque", [Rider(cast25.make("gendarme", 440 + i), 300 + i * 500, 980 + (i % 2) * 30, 420, 1, "walk", bard=[BLUE, (150, 40, 40), (240, 236, 226)][i], weapon="lance", speed=25,
                                  hcol=["white", "bay", "grey"][i]) for i in range(3)],
                 cam=("wide", "push", "dutch", (0.5, 0.6)), name="barro", under=lambda pen, t, D: None,
                 stamps=[(["barro"], wt(66, "barro"), 960, 150, 56)]), ("day", None))
add(L1(67), Shot("parque_abierto@overcast", [Rider(cast25.make("gendarme", 450 + i), 200 + i * 520, 980 + (i % 2) * 30, 400, 1, "gallop", bard=[BLUE, (150, 40, 40), (240, 236, 226)][i],
                                                   weapon="lance", speed=260, fall_at=0.4 + i * 0.9, hcol=["grey", "white", "bay"][i]) for i in range(3)] +
                 troop("arcabucero", 2, 1700, -200, 1020, 400, -1, "arcabuz", start=460, per=2.0), cam=("wide", "handheld", None, (0.5, 0.55)), name="caen"),
    ("day", "dust"), [("shake", L0(67) + 0.6, 0.3, 10), ("shake", L0(67) + 1.5, 0.3, 10), ("shake", L0(67) + 2.4, 0.3, 10)])
add(L1(68), Shot("parque", [A("noble_fr", 960, 1000, 520, 1, "kneel_up", per=3.2)], cam=("medium", "push", "high", (0.5, 0.55)), name="armadura",
                 stamps=[(["+ 20 kg de armadura"], wt(68, "veinte"), 960, 150, 56)]), ("day", None), [("s", "sweat", 1020, 420, wt(68, "apenas"), L1(68))])
add(cut(69, "y la guarnición"), Shot("parque_abierto@overcast", troop("lansquenete", 4, 600, 140, 1000, 400, 1, "pike", start=470, push=0.9) +
                                     troop("suizo", 4, 1260, 140, 1000, 380, -1, "block", start=480), over=smoke_field(4, 700, 8, 80),
                                     cam=("wide", "handheld", None, (0.5, 0.55)), name="lansquenetes_vencen"), ("day", "dust"))
add(L1(69), Shot("pavia", troop("arcabucero", 3, 700, -200, 1000, 380, 1, "charge", start=490, route=[(700, 1000), (2200, 1000)]) +
                 troop("lansquenete", 3, 500, -200, 1040, 400, 1, "charge", start=495, route=[(400, 1040), (2200, 1040)]),
                 cam=("wide", "pan_r", None, (0.5, 0.6)), name="leyva_sale", stamps=[(["¡Leyva sale de Pavía!"], wt(69, "la guarnición"), 960, 150, 50)]), ("day", "dust"))
add(L1(70), Shot("parque_abierto@overcast", [Rider(cast25.make("gendarme", 500), 300, 1000, 380, 1, "walk", hcol="grey", speed=60, thrown=False) if False else
                                             A("guardia", 1300, 1000, 420, -1, "idle", wp="banner_borgona", view="front34")],
                 cam=("wide", "pull", None, (0.5, 0.5)), over=smoke_field(6, 720, 11, 100), name="hundido",
                 under=lambda pen, t, D: horse.horse(pen, 500 + t * 40, 1010, 300, t, 1, "walk", "grey"),
                 stamps=[(["en unas cuatro horas"], wt(70, "cuatro"), 960, 150, 52)]), ("day", None))

# =================================================================== P6 — la captura (71–83)
add(L1(71), Shot("parch", [], name="c6", top=chapter("La captura del rey")), ("paper", None), [("sfx", L0(71), "file:sting", 0.25)])
add(L1(72), Shot("parque_abierto@overcast", [Rider("francisco_helm", 900, 990, 450, 1, "stand", bard=BLUE, fleur=GOLD, weapon="estoque", swing=0.9, speed=0),
                                             A("noble_fr", 500, 1010, 420, 1, "strike", wp="estoque"), A("noble_fr2", 1400, 1010, 420, -1, "block")] +
                 troop("lansquenete", 2, 1700, 140, 1000, 400, -1, "pike", start=520), cam=("wide", "handheld", None, (0.5, 0.55)), name="sigue_luchando"), ("day", "dust"))
add(L1(73), Shot("parque_abierto@overcast", [A("noble_fr2", 900, 1000, 420, 1, "collapse"), A("noble_fr", 1300, 1010, 420, -1, "mourn")],
                 cam=("full", "pull", "high", (0.5, 0.55)), over=smoke_field(4, 700, 13, 90), name="senores",
                 under=lambda pen, t, D: ren.banner(pen, (560, 980), 380, 0.0, "fleur", 1)), ("day", None))
add(L1(74), Shot("parque_abierto@overcast", [Rider("francisco_helm", 200, 990, 460, 1, "gallop", bard=BLUE, fleur=GOLD, weapon="estoque", speed=330, fall_at=1.0)],
                 cam=("full", "handheld", None, (0.5, 0.55)), name="cae_rey"), ("day", "dust"), [("shake", L0(74) + 1.3, 0.5, 14)])
add(L1(75), Shot("parque_abierto@overcast", [A("francisco_helm", 960, 1000, 440, 1, "kneel_up")] +
                 [A(n_, x_, 1010, 430, d_, "charge", route=[(x_, 1010), (x_ + d_ * 360, 1010)], stop_act="idle") for n_, x_, d_ in (("urbieta", 200, 1), ("davila", 1700, -1), ("pita", 400, 1))],
                 cam=("wide", "push", None, (0.5, 0.6)), name="se_lanzan"), ("day", "dust"))
add(cut(76, "un granadino"), Shot("parque_abierto@overcast", [A("urbieta", 960, 1010, 560, 1, "idle", view="front34", wp="pike")], cam=("medium", "push", None, (0.5, 0.5)), name="urbieta",
                                  tags=[("Juan de Urbieta", "vasco de Hernani", wt(76, "un vasco"), cut(76, "un granadino"))]), ("day", None))
add(cut(76, "y un gallego"), Shot("parque_abierto@overcast", [A("davila", 960, 1010, 560, 1, "idle", view="front34", wp="estoque")], cam=("medium", "push", None, (0.5, 0.5)), name="davila",
                                  tags=[("Diego Dávila", "de Granada", wt(76, "un granadino"), cut(76, "y un gallego"))]), ("day", None))
add(L1(76), Shot("parque_abierto@overcast", [A("pita", 960, 1010, 560, 1, "idle", view="front34", wp="pike")], cam=("medium", "push", None, (0.5, 0.5)), name="pita",
                 tags=[("Alonso Pita da Veiga", "de Galicia", wt(76, "y un gallego"), L1(76))]), ("day", None))
add(L1(77), Shot("parque_abierto@overcast", [A("francisco_helm", 1260, 1000, 480, -1, "kneel_up"), A("urbieta", 380, 1010, 440, 1, "idle", wp="pike"),
                                             A("davila", 620, 1020, 440, 1, "idle", wp="estoque"), A("pita", 860, 1010, 440, 1, "idle", wp="pike")],
                 cam=("wide", "push", "low", (0.5, 0.55)), name="frente_al_rey"), ("day", None))
add(L1(78), Shot("parque_abierto@overcast", [A("urbieta", 600, 1010, 460, 1, "idle", view="front34", brow="raised", wp="pike"), A("davila", 1320, 1010, 460, -1, "idle", view="front34", brow="raised")],
                 cam=("full", "drift", None, (0.5, 0.55)), name="no_sabian"), ("day", None), [("s", "?", 640, 340, L0(78) + 0.3, L1(78)), ("s", "?", 1280, 340, L0(78) + 0.8, L1(78))])
add(L1(79), Shot("parque_abierto@overcast", [A("francisco_helm", 960, 1000, 620, 1, "kneel_up", per=4.0)], cam=("medium_close", "push", None, (0.5, 0.62)), name="lo_delataban"),
    ("day", None), [("sun", 960, 620, wt(79, "lirios"), L1(79))])
add(L1(80), Shot("parque_abierto@overcast", [A("francisco_helm", 1100, 1000, 480, -1, "kneel_surrender", wp="estoque"), A("davila", 640, 1010, 480, 1, "point")],
                 cam=("full", "push", None, (0.5, 0.58)), name="manopla", stamps=[(["la manopla y el estoque"], wt(80, "manopla"), 960, 150, 50)]), ("day", None))
add(L1(81), Shot("parque_abierto@overcast", [A("francisco_helm", 1100, 1000, 480, -1, "kneel_surrender", wp="estoque"), A("lannoy", 640, 1010, 500, 1, "idle", view="side", brow="focused")] +
                 troop("lansquenete", 2, 300, 140, 980, 380, 1, "pike_up", start=530),
                 cam=("full", "push", None, (0.5, 0.58)), name="rendicion", tags=[("Carlos de Lannoy", "virrey de Nápoles", wt(81, "virrey"), L1(81))]), ("day", None))
add(L1(82), Shot("tienda", [A("francisco_preso", 960, 1000, 520, 1, "quill")], cam=("full", "push", None, (0.5, 0.6)), key="interior", name="carta", under=lambda pen, t, D: (pen.poly([(860, 880), (1000, 880), (1000, 900), (860, 900)], fill=(120, 80, 50), outline=OUT, w=4),
                                                           [pen.line([(x_, 900), (x_, 1000)], (110, 74, 48), 9) for x_ in (875, 985)]),
                 stamps=[(["esa misma noche"], L0(82) + 0.3, 960, 150, 50)]), ("candle", None))
add(cut(83, "«Todo"), Shot("sala", [A("luisa", 960, 1010, 540, 1, "read_letter", view="front34")], cam=("medium", "push", None, (0.5, 0.5)), key="interior", name="madre",
                           tags=[("Luisa de Saboya", "madre del rey", L0(83) + 0.3, cut(83, "«Todo"))]), ("warm", None))
add(L1(83), Shot("parch", [], name="honor", top=letter_card(["«Todo se ha perdido,", "menos el honor»"], 0.1)), ("paper", None), [("sfx", wt(83, "«Todo"), "file:sting", 0.2)])

# =================================================================== P7 — prisionero en Madrid (84–99)
add(L1(84), Shot("parch", [], name="c7", top=chapter("Prisionero en Madrid")), ("paper", None), [("sfx", L0(84), "file:sting", 0.25)])
add(L1(85), Shot("land_meseta_3", [Rider("mensajero", -200, 990, 420, 1, "gallop", hcol="bay", speed=600)], cam=("wide", "pan_r", None, (0.5, 0.55)), name="noticia"), ("day", "dust"),
    [("sfx", L0(85), "synth:steps:2.8", 0.3)])
add(L1(86), Shot("sala", [A("carlos", 760, 1010, 520, 1, "read_letter", view="front34"), A("mensajero", 1300, 1010, 480, -1, "bow")], cam=("full", "push", None, (0.5, 0.55)), key="interior",
                 name="se_entera", stamps=[(["Madrid"], wt(86, "Madrid"), 960, 150, 52)]), ("warm", None))
add(L1(87), Shot("church_int", [A("carlos", 960, 1000, 520, 1, "kneel_pray")], cam=("full", "push", None, (0.5, 0.55)), key="interior", name="rezar"), ("candle", None))
add(cut(88, "y llegó"), Shot("mar", [], cam=("wide", "drift", None, (0.5, 0.5)), name="por_mar"), ("day", None), [("sfx", L0(88), "synth:wind:3.0", 0.25)])
add(L1(88), Shot(("map", "espana"), [], cam=("wide", "push", None, (0.5, 0.5)), name="ruta_madrid",
                 top=[route([(1591, 254), (1300, 430), (906, 739)], 0.0, 1.2, BLUE), route([(906, 739), (662, 646)], 1.3, 2.2, BLUE), pulse(662, 646, 2.2, BLUE)],
                 stamps=[(["agosto de 1525"], wt(88, "agosto"), 960, 980, 50)]), ("paper", None))
add(cut(89, "aunque muchos"), Shot("lujanes", [A("guardia", 700, 1000, 420, 1, "idle", view="front34", wp="halberd"), A(cast25.make("arcabucero", 540), 1220, 1000, 420, -1, "idle")],
                                   cam=("wide", "push", None, (0.5, 0.45)), name="lujanes", stamps=[(["Torre de los Lujanes"], wt(89, "torre"), 960, 150, 52)]), ("day", None))
add(L1(89), Shot("prision", [A("francisco_preso", 1150, 1000, 520, 1, "look_far")], cam=("full", "push", None, (0.55, 0.55)), key="interior", name="alcazar",
                 stamps=[(["¿el antiguo alcázar?"], wt(89, "alcázar") - 0.4, 960, 150, 50)]), ("warm", None))
add(L1(90), Shot("prision", [A("francisco_preso", 960, 1000, 500, 1, "weak")], cam=("full", "drift", None, (0.5, 0.55)), key="interior", name="cautiverio",
                 top=big_text(["más de un año"], 0.5, 80, 220)), ("warm", None))
add(L1(91), Shot("prision", [A("francisco_preso", 560, 1000, 460, 1, "sit", hip=0.6, eyes="half", brow="sad"), A("margarita", 1700, 1004, 480, -1, "walk", stop=1000)],
                 cam=("full", "push", None, (0.5, 0.55)), key="interior", name="margarita",
                 tags=[("Margarita", "hermana del rey", wt(91, "Margarita"), L1(91))]), ("warm", None))
add(L1(92), Shot("sala", [A("francisco_preso", 700, 1000, 500, 1, "idle", brow="sad"), A("carlos", 1240, 1000, 500, -1, "idle", view="front34")], cam=("full", "push", None, (0.5, 0.6)),
                 key="interior", name="tratado", stamps=[(["Tratado de Madrid · enero de 1526"], L0(92) + 0.4, 960, 150, 48)]), ("warm", None))
add(L1(93), Shot(("map", "europa", "europa_ov_francia"), [], cam=("wide", "push", None, (0.6, 0.5)), name="borgona",
                 top=[mlabel(1300, 640, "Italia ✗", wt(93, "Italia") - L0(93), 46), pulse(1000, 450, wt(93, "Borgoña") - L0(93)), mlabel(1000, 380, "Borgoña", wt(93, "Borgoña") - L0(93) + 0.2, 46)]),
    ("paper", None))
add(L1(94), Shot("sala", [A("principe1", 820, 1000, 330, 1, "idle", view="front34", brow="sad"), A("principe2", 1020, 1004, 310, 1, "idle", view="front34", brow="sad"),
                          A("guardia", 1400, 1000, 440, -1, "idle", wp="halberd")], cam=("full", "push", None, (0.5, 0.62)), key="interior", name="rehenes",
                 stamps=[(["rehenes"], wt(94, "rehenes"), 960, 150, 56)]), ("warm", None))
add(L1(95), Shot("bidasoa", [A("francisco", 960, 800, 200, -1, "walk", per=1.3, stop=840), A("principe1", 990, 800, 130, 1, "walk", per=1.1, stop=1070),
                             A("principe2", 1020, 802, 124, 1, "walk", per=1.0, stop=1100)],
                 cam=("wide", "push", None, (0.5, 0.55)), name="intercambio", stamps=[(["río Bidasoa · 1526"], wt(95, "Bidasoa"), 960, 150, 52)]), ("day", None))
add(L1(96), Shot("campo_fr", [A("francisco", 900, 1010, 540, 1, "shout"), A("noble_fr", 1360, 1000, 470, -1, "cheer")], cam=("full", "push", "low", (0.5, 0.5)), name="no_cumple"),
    ("day", None), [("punch", wt(96, "no pensaba"), 0.07)])
add(L1(97), Shot("land_valle_2@overcast", troop("lansquenete", 3, 500, 160, 1000, 400, 1, "pike", start=560) + troop("gendarme", 3, 1400, -160, 1000, 400, -1, "strike", start=570, wp="estoque"),
                 cam=("wide", "handheld", None, (0.5, 0.55)), over=smoke_field(5, 720, 17, 90), name="guerra_sigue"), ("day", "dust"))
add(L1(98), Shot("prision", [A("principe1", 800, 1000, 340, 1, "weak"), A("principe2", 1060, 1004, 320, -1, "mourn")], cam=("full", "push", "high", (0.5, 0.62)), key="interior", name="hijos"),
    ("warm", None))
add(cut(99, "hasta que"), Shot("prision", [A("principe1", 700, 1000, 340, 1, "sit", hip=0.6), A("principe2", 1000, 1004, 320, 1, "sit", hip=0.6)], cam=("full", "drift", None, (0.5, 0.6)),
                               key="interior", name="cuatro_anos", stamps=[(["8 y 7 años"], wt(99, "ocho"), 600, 150, 50), (["≈ 4 años en España"], wt(99, "cuatro"), 1320, 150, 50)]), ("warm", None))
add(cut(99, "permitió"), Shot("sala", [A("carlos", 760, 1000, 500, 1, "idle", view="front34"), A("luisa", 1200, 1000, 480, -1, "talk", view="front34")], cam=("full", "push", None, (0.5, 0.6)),
                              key="interior", name="paz_1529", stamps=[(["Paz de 1529"], wt(99, "1529"), 960, 150, 56)]), ("warm", None))
add(L1(99), Shot("bidasoa", [A("principe1", 1080, 800, 130, -1, "walk", stop=860, per=1.1), A("principe2", 1110, 802, 124, -1, "walk", stop=900, per=1.0)],
                 cam=("wide", "push", None, (0.5, 0.65)), name="regreso", under=coins(1400, 1010, 4, 16, 0.2, 2.5, 2.0),
                 stamps=[(["un enorme rescate"], wt(99, "rescate"), 960, 150, 52)]), ("day", None))

# =================================================================== P8 — la leyenda (100–115)
add(L1(100), Shot("parch", [], name="c8", top=chapter("El nacimiento de una leyenda")), ("paper", None), [("sfx", L0(100), "file:sting", 0.25)])
add(L1(101), Shot("pavia@golden", [], cam=("extreme_wide", "push", None, (0.5, 0.45)), name="por_que", top=big_text(["¿Por qué?"], 0.3, 100, 300)), ("warm", None))
add(L1(102), Shot("parque_abierto", troop("arcabucero", 3, 400, 300, 1000, 420, 1, "cheer", start=580) + troop("lansquenete", 2, 1400, 220, 1000, 420, -1, "cheer", start=590),
                  cam=("wide", "push", None, (0.5, 0.55)), name="mas_que"), ("day", None))
add(cut(103, "la caballería"), Shot("parque_abierto@morning", troop("arcabucero", 3, 500, 400, 1000, 420, 1, "idle", start=600, view="front34"),
                                    cam=("wide", "push", None, (0.5, 0.55)), name="algo_nuevo"), ("day", None))
add(cut(103, "había sido"), Shot("land_meseta_1@golden", [Rider(cast25.make("gendarme", 610 + i), -300 - i * 420, 980 + (i % 2) * 30, 400, 1, "gallop", bard=[BLUE, (150, 40, 40), (240, 236, 226)][i % 3],
                                                                weapon="lance", speed=480, hcol=["white", "bay", "grey"][i % 3]) for i in range(4)],
                                 cam=("wide", "pan_r", None, (0.5, 0.55)), name="siglos", stamps=[(["siglos de caballería"], wt(103, "siglos") - 0.5, 960, 150, 50)]), ("warm", "dust"))
add(L1(103), Shot("parque_abierto@morning", troop("arcabucero", 3, 300, 220, 1000, 420, 1, "aim", start=620, fire_at=0.6) +
                  [Rider(cast25.make("gendarme", 630 + i), 1500 + i * 200, 980 + i * 20, 380, -1, "gallop", bard=BLUE, weapon="lance", speed=200, fall_at=0.8 + i * 0.4) for i in range(2)],
                  cam=("wide", "handheld", None, (0.5, 0.55)), name="a_pie"), ("day", "dust"), [("shake", wt(103, "había sido") + 0.6, 0.3, 10)])
add(L1(104), Shot("land_meseta_2@golden", [A(cast25.make("piquero_es", 640 + i), 560 + (i % 4) * 110 + (i // 4) * 40, 900 + (i // 4) * 50, 300 + (i // 4) * 30, 1, "pike_up") for i in range(12)] +
                  [A(cast25.make("arcabucero", 660 + i), 200 + (i % 2) * 120, 930 + (i // 2) * 60, 320 + (i // 2) * 30, 1, "arcabuz", per=3.0, off=i * 0.7) for i in range(4)] +
                  [A(cast25.make("arcabucero", 670 + i), 1260 + (i % 2) * 120, 930 + (i // 2) * 60, 320 + (i // 2) * 30, 1, "arcabuz", per=3.0, off=i * 0.9) for i in range(4)],
                  cam=("wide", "push", None, (0.5, 0.55)), name="picas_arcabuces", stamps=[(["picas + arcabuces"], wt(104, "picas"), 960, 150, 56)]), ("warm", "dust"))
add(L1(105), Shot("land_meseta_3", troop("piquero_es", 5, -200, 260, 980, 400, 1, "go", route=[(-200, 980), (2200, 980)], start=680), cam=("wide", "pan_r", None, (0.5, 0.55)), name="coronelias",
                  stamps=[(["coronelías"], wt(105, "coronelías"), 960, 150, 60)]), ("day", None))
add(cut(106, "los Tercios"), Shot("land_meseta_1", troop("piquero_es", 6, 300, 240, 980, 400, 1, "pike_up", start=690), cam=("wide", "push", None, (0.5, 0.55)), name="decada",
                                  stamps=[(["década de 1530"], wt(106, "década"), 960, 150, 56)]), ("day", None))
add(L1(106), Shot("land_meseta_1@golden", [A("guardia", 960, 1010, 600, 1, "idle", view="front34", wp="banner_borgona", brow="focused")] +
                  troop("piquero_es", 4, 300, 440, 990, 420, 1, "pike_up", start=700), cam=("full", "push", "low", (0.5, 0.45)), name="tercios",
                  top=big_text(["LOS TERCIOS"], wt(106, "los Tercios") - cut(106, "los Tercios"), 110, 200)), ("warm", "dust"),
    [("punch", wt(106, "los Tercios"), 0.09), ("sun", 960, 500, wt(106, "los Tercios"), L1(106))])
add(L1(107), Shot("parque@golden", [A(cast25.make("arcabucero", 710 + i), 400 + i * 340, 1000, 440, 1, "arcabuz", per=3.4, off=i * 0.8) for i in range(4)],
                  cam=("wide", "push", None, (0.5, 0.55)), name="bautismo", over=smoke_field(4, 680, 19, 80), stamps=[(["bautismo de fuego"], wt(107, "bautismo"), 960, 150, 56)]), ("warm", "dust"))
add(L1(108), Shot("mirabello_hoy", [A("turista", 600, 1000, 400, 1, "walk", per=1.1, stop=1100), A("turista2", 300, 1010, 420, 1, "walk", per=1.15, stop=860)],
                  cam=("wide", "push", None, (0.5, 0.5)), name="mirabello_hoy", stamps=[(["parque de Mirabello, hoy"], L0(108) + 0.5, 960, 150, 52)]), ("day", None))
add(L1(109), Shot("lujanes_hoy", [A("turista", 600, 1000, 400, 1, "point"), A("turista2", 1300, 1010, 420, -1, "look_far")], cam=("wide", "push", None, (0.5, 0.45)), name="lujanes_hoy",
                  stamps=[(["Torre de los Lujanes · Madrid"], wt(109, "torre"), 960, 150, 48)]), ("day", None))
add(L1(112), Shot("parch", [], name="comentarios", top=[lambda pen, t, D: [comment(pen, 960, 300 + k * 180, prog(t, 0.4 + k * 1.2, 0.8 + k * 1.2), k) for k in range(3)],
                                                        big_text(["Cuéntanos"], 0.1, 70, 120, box=False)]), ("paper", None))
add(L1(113), Shot("parch", [], name="sub_final", top=sub_card), ("paper", None), [("sun", 960, 560, L0(113) + 0.1, L1(113)), ("punch", L0(113) + 0.2, 0.06)])
add(L1(114), Shot("land_meseta_2@overcast", [A(cast25.make("piquero_es", 720 + i), 420 + (i % 5) * 120 + (i // 5) * 50, 900 + (i // 5) * 60, 300 + (i // 5) * 40, 1, "pike_up") for i in range(15)] +
                  [A("guardia", 1500, 1010, 480, -1, "idle", wp="banner_borgona")], cam=("wide", "push", None, (0.5, 0.5)), name="rocroi",
                  stamps=[(["Próximo capítulo:", "Rocroi, 1643"], wt(114, "Rocroi"), 960, 150, 54)]), ("day", None))
add(TOTAL_VO + 1.5, Shot("pavia@sunset", [], cam=("extreme_wide", "pull", None, (0.5, 0.5)), name="fin", top=big_text(["Hispania Cotidiana"], 0.2, 80, 540)), ("warm", None))
SHOTS = S


# ------------------------------------------------------------------ assembly
def _wrap(fn, look, seed, gags=(), start=0.0):
    mood, atm = look
    def f(t, D):
        img = fn(t, D)
        if mood in ("day", "warm", "night", "candle"):
            img = scenery.enhance(img, t, mood, atm, seed)
        if atm:
            pen = Pen()
            if atm == "embers": PL.motes(pen, t, 30, (300, 300, W, 1080), (255, 200, 130), seed=5, rise=55)
            if atm == "dust": PL.motes(pen, t, 22, (0, 0, W, 1080), (255, 236, 200), seed=7, rise=10, alpha=90)
            img = comp(img, pen)
        img = PL.grade(img, {"day": "day", "warm": "warm", "paper": "paper", "night": "night", "candle": "candle", "hall": "day"}.get(mood, "day"))
        return meme8.apply(img, gags, t, start) if gags else img
    return f


SC = []; t0 = 0.0
for i, (end, fn, look, gags) in enumerate(SHOTS):
    f0, f1 = round(t0 * FPS), round(end * FPS)
    part = next((p["id"] for p in PARTS if p["start"] - 0.05 <= t0 < p["end"] - 0.05), PARTS[-1]["id"])
    if hasattr(fn, "start"): fn.start = f0 / FPS
    SC.append(dict(id="S%03d" % (i + 1), f0=f0, f1=f1, start=f0 / FPS, D=(f1 - f0) / FPS, part=part, fn=_wrap(fn, look, i + 3, gags, f0 / FPS), name=fn.__name__, look=look, gags=gags))
    t0 = end
TOTAL = SC[-1]["start"] + SC[-1]["D"]


def frame(s, t): return s["fn"](t, s["D"])


def render_scene(sid):
    s = next(x for x in SC if x["id"] == sid); out = os.path.join(BUILD, f"{sid}.mp4"); n = s["f1"] - s["f0"]
    import b01
    if b01.seg_ok(out, n) and "--force" not in sys.argv: return out
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", out],
                         stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(paper_grain_overlay(frame(s, i / FPS), 5, 0.03).tobytes())
    p.stdin.close(); p.wait(); return out


def stills(part):
    rows = []
    for s in [x for x in SC if part in ("all", x["part"])]:
        try:
            ims = [frame(s, u * s["D"]).resize((480, 270), Image.LANCZOS) for u in (0.12, 0.5, 0.88)]
        except Exception as e:
            import traceback; traceback.print_exc(); print("ERR", s["id"], s["name"], e, flush=True); continue
        row = Image.new("RGB", (1440, 270)); [row.paste(im, (i * 480, 0)) for i, im in enumerate(ims)]; rows.append(row)
        print("still", s["id"], s["name"], round(s["start"], 1), round(s["D"], 2), flush=True)
    sheet = Image.new("RGB", (1440, 270 * max(1, len(rows))))
    for k, r in enumerate(rows): sheet.paste(r, (0, k * 270))
    sheet.save(os.path.join(HERE, "qc", f"ep9_{part}.jpg"), quality=86)


def mux():
    import audio9
    lst = os.path.join(BUILD, "segs_all.txt")
    with open(lst, "w") as f:
        for s in SC: f.write(f"file '{s['id']}.mp4'\n")
    wav = os.path.join(BUILD, "mix_all.wav"); audio9.build(wav, SC, TOTAL)
    out = os.path.join(EP, "11_EXPORT", "EP009_pavia_1525_v01.mp4"); tmp = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", "acompressor=threshold=0.25:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.8:level=false",
                    "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-shortest", tmp], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-c", "copy", "-movflags", "+faststart", out], check=True)
    os.remove(tmp); print("done", out, round(TOTAL, 2))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "list"
    if mode == "list":
        for s in SC: print(s["id"], s["part"], s["name"], round(s["start"], 2), round(s["D"], 2))
    elif mode == "stills":
        stills(sys.argv[2] if len(sys.argv) > 2 else "P0")
    elif mode == "render":
        part = sys.argv[sys.argv.index("--part") + 1] if "--part" in sys.argv else "all"
        jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 10
        ids = [s["id"] for s in sorted(SC, key=lambda s: -(s["f1"] - s["f0"])) if part in ("all", s["part"])]
        with Pool(jobs) as pool: pool.map(render_scene, ids, chunksize=1)
    elif mode == "mux":
        mux()
