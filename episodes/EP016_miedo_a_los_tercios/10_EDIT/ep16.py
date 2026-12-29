# -*- coding: utf-8 -*-
"""EP016 «¿Por qué toda Europa temía a los tercios?» — shot table, QC stills, render and mux (v5 system: 1525 wardrobe + armour (ren), warhorses and
riders (horse), gunpowder acts (actions3: arquebus cycle, pikes, sappers, cannon), Pavía/Mirabello/Madrid/Bidasoa plates
(world25), real-geography maps (geomap), chapter cards and name tags).
    python ep16.py list
    python ep16.py stills P0 | all            -> qc/ep9_<part>.jpg (3 frames per shot)
    python ep16.py render [--jobs N] [--part P0] [--force]
    python ep16.py mux                        -> 11_EXPORT/EP016_miedo_a_los_tercios_v01.mp4
"""
import os, sys, json, math, random, subprocess
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image, ImageFilter
from stage import *
from ink import paper_grain_overlay, Pen, W, H, lerp, clamp, ease_io, ease_out, prog, back_out
from b01 import stamp, F, cache
import scenery, meme8, arms, outfits
import polish as PL
import cast25, cast43, ren, horse, actions3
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
            w_ = max(len(l) for l in lines) * size * 0.64 + 120; h_ = len(lines) * size * 1.2 + 60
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
            fs = min(70, 1500 / max(1, len(l)))   # long lines shrink so they stay inside the sheet
            pen.text((cx, cy - 90 + i * 110), l, F("BOOKOSBI.TTF", fs), fill=(80, 46, 30), alpha=a * clamp((t - at - 0.4 - i * 0.5) * 2))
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
        pen.text((cx, cy + 40 * s), str(day), F("BOOKOSB.TTF", (200 if len(str(day)) <= 2 else 110) * s), fill=(70, 40, 28), alpha=a)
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
        on_map = isinstance(self.bg, tuple) and self.bg[0] == "map"
        if on_map and self.top and not getattr(self, "_moved", False):   # v7 fix: map graphics live in map space, not screen space
            self.over = self.over + self.top; self.top = []; self._moved = True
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


# =================================================================== v7 helpers (EP010)
import cast43, formation as FM
ES = (176, 40, 36); FR = (44, 72, 150)


def T(kind, n, x0, dx, g, h, d=1, act="idle", start=0, dg=24, **k):
    """troop of 1643 soldiers (cast43 kinds)"""
    out = []
    for i in range(n):
        who = cast43.make(kind, start + i)
        kk = dict(k); kk.setdefault("seed", i * 0.53); kk.setdefault("off", i * 0.41)
        if act in ("go", "charge") and "route" in k:
            kk["route"] = [(p[0] + i * dx, p[1] + (i % 2) * dg) for p in k["route"]]; kk["t0"] = k.get("t0", 0) + i * 0.07
        out.append(A(who, x0 + i * dx, g + (i % 2) * dg, h * (1 - 0.04 * (i % 2)), d, act, **kk))
    return out


def RD(kind, n, x0, dx, g, h, d, gait, speed=None, start=0, dg=30, **kw):
    out = []
    for i in range(n):
        kk = dict(kw); kk.setdefault("off", i * 0.6)
        if speed is not None: kk["speed"] = speed
        if "fall_at" in kw and isinstance(kw["fall_at"], (list, tuple)): kk["fall_at"] = kw["fall_at"][i] if i < len(kw["fall_at"]) else None
        out.append(Rider(cast43.make(kind, start + i), x0 + i * dx, g + (i % 2) * dg, h, d, gait, hcol=["bay", "black", "grey", "chestnut", "white"][(i + start) % 5], **kk))
    return out


def sq(gaps=0.0, cx=960, cy=800, w=1250, depth=320, h=190, fire=True, hold=True, side="es", key="day", fontaine=False):
    def f(pen, t, D):
        gp = gaps(t) if callable(gaps) else gaps
        FM.square(pen, t, cx, cy, w, depth, h, gaps=gp, fire=fire, hold=hold, side=side, key=key, banners=True)
        if fontaine:
            actions3.sedan_chair(pen, cx, cy + 10, h * 1.2, 1, poles=True)
            Hum("fontaine", cx, cy + 10, h * 1.2, 1, "gout_sit").draw(pen, t, D, key)
    return f


def DG(units, arrows=(), labels=(), title=None):
    return lambda t: FM.diagram(units, t, arrows, labels, title)


def face(who, bg, act="address", size="close", key="day", x=960, g=1050, h=600, **kw):
    return Shot(bg, [A(who, x, g, h, 1, act, view="front", **kw)], cam=(size, "push", None, PL.face_focus(x, g, h, size)), key=key, name="face_" + act)


def blocks(*specs):
    """[(t0, x, y, cols, rows, h, kind, d, view, march, pikes)] drawn with FM.block"""
    def f(pen, t, D):
        for sp in specs:
            x, y, c, r, h, kind, d = sp[:7]; view = sp[7] if len(sp) > 7 else "side"; march = sp[8] if len(sp) > 8 else False; pk = sp[9] if len(sp) > 9 else "up"
            dx = (t * 60 * d) if march else 0
            FM.block(pen, t, x + dx, y, c, r, h, kind, d, view, march=march, pikes=pk)
    return f


# battlefield diagram units (north = Rocroi at the top)
U_TER = dict(side="es", kind="inf", keys=[(0, 960, 430)], w=300, h=80, label="Tercios", lab_r=True)
U_IT = dict(side="es", kind="inf", keys=[(0, 960, 335)], w=260, h=60, label="italianos", lab_r=True)
U_AV = dict(side="es", kind="inf", keys=[(0, 960, 255)], w=260, h=60, label="alemanes y valones", lab_r=True)
U_ISE = dict(side="es", kind="cav", keys=[(0, 560, 420)], label="Isenburg")
U_ALB = dict(side="es", kind="cav", keys=[(0, 1360, 420)], label="Alburquerque")
U_FINF = dict(side="fr", kind="inf", keys=[(0, 960, 760)], w=300, h=80, label="infantería francesa")
U_FER = dict(side="fr", kind="cav", keys=[(0, 560, 760)], label="La Ferté")
U_ENG = dict(side="fr", kind="cav", keys=[(0, 1360, 760)], label="Enghien y Gassion")
BASE_UNITS = [U_TER, U_IT, U_AV, U_ISE, U_ALB, U_FINF, U_FER, U_ENG]
def with_(base, **over):
    u = dict(base); u.update(over); return u



# =================================================================== v8 combat helpers
def melee(n=3, x0=330, dx=520, g=1000, h=440, es="piquero43", fr="piquero_fr", start=0, hits=(), brawl=(), per=1.5, dg=26, rev=False):
    """n fighting pairs: Spanish (facing right) vs enemy (facing left), lunge/parry in counter-time; hits=(pair indices) gives
    a victim who goes down at `at`; brawl=(pair indices) uses the musket butt instead of the rapier"""
    out = []; sp = h * 0.78
    for i in range(n):
        x = x0 + i * dx; gg = g + (i % 2) * dg; hh = h * (1 - 0.05 * (i % 2))
        a_ = cast43.make(es, start + i * 2); b_ = cast43.make(fr, start + i * 2 + 1)
        da, db = (1, -1) if not rev else (-1, 1)
        xa, xb = (x, x + sp) if not rev else (x + sp, x)
        if i in brawl:
            out += [A(a_, xa, gg, hh, da, "brawl", weapon="musket", off=i * 0.3), A(b_, xb, gg, hh, db, "duel", off=0.6 + i * 0.2, per=1.2)]
        elif i in hits:
            out += [A(a_, xa, gg, hh, da, "duel", off=0.0, per=per), A(b_, xb, gg, hh, db, "hit", at=0.5 + i * 0.6, weapon="rapier")]
        else:
            out += [A(a_, xa, gg, hh, da, "duel", off=i * 0.21, per=per), A(b_, xb, gg, hh, db, "duel", off=per / 2 + i * 0.21, per=per)]
    return out


def push_of_pike(x_es=760, x_fr=1160, g=1000, h=420, ranks=2, start=0):
    """two pike blocks pressing into each other: levelled pikes crossing, front men shoving"""
    out = []
    for r_ in range(ranks):
        for c in range(4):
            gg = g - r_ * 40 + c * 8; hh = h * (1 - 0.1 * r_)
            out.append(A(cast43.make("piquero43", start + r_ * 4 + c), x_es - c * 150 - r_ * 60, gg, hh, 1, "pike", push=0.9, per=1.3, off=c * 0.17, shout=(c == 0)))
            out.append(A(cast43.make("piquero_fr", start + 20 + r_ * 4 + c), x_fr + c * 150 + r_ * 60, gg, hh, -1, "pike", push=0.9, per=1.3, off=0.65 + c * 0.17, shout=(c == 0)))
    return out


def volley(n=5, x0=300, dx=260, g=1000, h=440, d=1, fire_at=0.9, start=0, kind="mosquetero"):
    return [A(cast43.make(kind, start + i), x0 + i * dx, g + (i % 2) * 18, h, d, "volley", fire_at=fire_at + 0.04 * i) for i in range(n)]


def smoke_wall(fire_at, y=700, x0=200, x1=1700, d=1):
    """the cloud a volley leaves hanging in front of the rank"""
    def f(pen, t, D):
        k = t - fire_at
        if k < 0: return
        u = min(1.0, k / 0.8); fade = max(0.0, 1 - max(0.0, k - 2.5) / 3.0)
        for i in range(14):
            x = x0 + (x1 - x0) * i / 13 + d * 160 * u + math.sin(i * 1.7 + t) * 20; r_ = 70 + 70 * u + (i % 3) * 20
            pen.ellipse(x, y - 60 - (i % 2) * 50 - 50 * u, r_ * 0.9, r_ * 0.55, fill=(232, 228, 220, int(105 * fade)), outline=None, w=0)
    return f


def bfx(seed=1, n=8, area=(0, 560, 1920, 1080)):
    return lambda pen, t, D: actions3.battle_fx(pen, t, seed=seed, n=n, area=area)

# =================================================================== v9 DSL: every time below is a WORD of the voice
# (spliced into ep11.py by build11.py, after the ep10 helpers)
import cast11, wordtime
from world11 import RAMP
YEARS = []; CUR = 0.0
PAPER = (70, 40, 28); HOT = (206, 92, 30); RED_ = (176, 40, 36)


class Ab(float):
    """an absolute time of the voice; becomes shot-local when the shot starts"""


def wt(n, word, occ=1): return wordtime.t_of(n, word, occ)
def w(n, word, occ=1, dt=0.0): return Ab(wordtime.t_of(n, word, occ) + dt)
def a0(n, dt=0.0): return Ab(TL[n]["voStart"] + dt)
def lo(v): return float(v) - CUR if isinstance(v, Ab) else v
def cut(n, word, occ=1): return wt(n, word, occ) - 0.06


def _loc(v, st):
    if isinstance(v, Ab): return float(v) - st
    if isinstance(v, (list, tuple)): return type(v)(_loc(x, st) for x in v)
    if isinstance(v, dict): return {k: _loc(x, st) for k, x in v.items()}
    return v


class Sh(Shot):
    """Shot with a year: costumes are validated against it; Ab times in actor kwargs turn shot-local on first use"""
    def __init__(self, yr, bg, acts=(), **k):
        self.extra = list(k.pop("kinds", ())); super().__init__(bg, list(acts), **k); self.yr = yr; self._ready = False
    def __call__(self, t, D):
        global CUR
        CUR = self.start
        if not self._ready:
            for a in self.acts: a.kw = {k: _loc(v, self.start) for k, v in a.kw.items()}
            self._ready = True
        return super().__call__(t, D)


N_ = [0]
def S_(end, yr, bg, acts=(), look=("day", None), gags=(), **k):
    N_[0] += 1; k.setdefault("name", "s%03d" % N_[0]); sh = Sh(yr, bg, acts, **k)
    YEARS.append((sh.__name__, yr, [a.who for a in sh.acts if hasattr(a, "who")] + sh.extra)); add(end, sh, look, gags)


def gun(*ts, g=0.30): return [("sfx", float(t), "gun:%d" % i, g) for i, t in enumerate(ts)]
def C(size="wide", move="push", angle=None, f=(0.5, 0.55)): return (size, move, angle, f)
def K(kind, i=1): return cast11.make(kind, i)
def nopost(pen, o, t): return None


def rod(h, d):
    """sword and round shield (espada y rodela)"""
    def post(pen, o, t):
        ren.estoque(pen, o["handN"], 30 * d, h); c = o["handF"]; r = h * 0.13; x, y = c[0] + d * h * 0.04, c[1]
        pen.ellipse(x, y, r, r, fill=(150, 120, 84), outline=OUT, w=4); pen.ellipse(x, y, r * 0.72, r * 0.72, fill=None, outline=ren.STEEL, w=5); pen.ellipse(x, y, r * 0.2, r * 0.2, fill=ren.STEEL, outline=OUT, w=3)
    return post


def _deal(v, i): return v["each"][i % len(v["each"])] if isinstance(v, dict) and "each" in v else v


# v10b: a formation has ONE direction. Men who fight, march or shoot together face the same way (toward the enemy) with parallel weapons;
# the direction changes from shot to shot. Only men standing at ease look around one by one, and never with their backs to the line.
DRILL = {"calar", "bote", "guardia", "recibe", "descarga", "bayoneta", "go", "charge"}
EASE = {"cheer": ("front34", "front", "front34"), "argue": ("front34", "side"), "mourn": ("front34", "side"), "look_far": ("front34", "side"), "dig": ("front34", "side"), "idle": ("front34", "front", "front34"), "hit": ("side", "front34")}


def look_around(i, d=1, h0=45):
    """standing men turn now and then: [(t, heading)]; from profile to facing the camera"""
    r = random.Random(i * 7 + 3); t, hd, out = 0.0, h0 + r.choice((0, 0, 45, -45)), []; out.append((0.0, hd))
    for _ in range(3): t += r.uniform(1.8, 3.4); n = h0 + r.choice((0, 45, -45)); out += [(t, hd), (t + 0.5, n)]; t += 0.5; hd = n
    return [(a, b if d > 0 else 180 - b) for a, b in out]


def face_to(act, i, start, kk, d):
    if "view" in kk or "turn" in kk: return
    if act in DRILL: kk["view"] = "front34" if (start // 4) % 3 == 1 else "side"
    elif act == "alto":
        if i % 2 == 0 and not kk.get("path"): kk["turn"] = look_around(i + start, d)
        else: kk["view"] = "front34" if i % 4 == 1 or kk.get("path") else "side"
    elif act in EASE: kk["view"] = EASE[act][i % len(EASE[act])]


def G(kind, n, x0, dx, g, h, d=1, act="alto", start=0, dg=22, **k):
    """group of one kind; a kw given as {'each': [...]} is dealt out man by man"""
    out = []
    for i in range(n):
        kk = {a: _deal(v, i) for a, v in k.items()}; kk.setdefault("seed", i * 0.53); hh = h * (1 - 0.04 * (i % 2))
        if act in ("go", "charge") and "route" in k: kk["route"] = [(p[0] + i * dx, p[1] + (i % 2) * dg) for p in k["route"]]; kk["t0"] = i * 0.06
        if kind == "rodelero95" and act in ("idle", "go"): kk.setdefault("post", rod(hh, d))
        face_to(act, i, start, kk, d); one = act in DRILL and kk.get("view") != "side"; gg = g + ((i if dx * d > 0 else n - 1 - i) * 9 if one else (i % 2) * dg)      # diagonal group: each man a step nearer than the one behind
        out.append((0 if one else i % 2, i * dx * d, A(K(kind, start + i), x0 + i * dx, gg, hh if not one else h, d, act, **kk)))
    if act in DRILL: out.sort(key=lambda q: q[:2])      # far file first; in each file rear to front: a pike passes behind the next man, never across his body
    return [q[2] for q in out]


def R_(kind, n, x0, dx, g, h, d, gait, speed=None, start=0, **kw):
    out = []; coats = ("bay", "black", "grey", "chestnut", "white")
    for i in range(n):
        kk = {a: _deal(v, i) for a, v in kw.items()}
        if speed is not None: kk["speed"] = speed
        if kind in ("gendarme", "caballero_med") and i % 2 == 0: kk.setdefault("bard", [(44, 72, 150), (150, 44, 40), (196, 160, 80)][(i + start) % 3])
        out.append(Rider(K(kind, start + i), x0 + i * dx, g + (i % 2) * 26, h, d, gait, hcol=coats[(i + start) % 5], **kk))
    return out


def N(who, x, g, h, d=1, act="idle", **k):
    if act in ("alto", "descarga", "recibe", "go", "argue", "reload", "look_far", "bow", "read_letter") and "view" not in k and "turn" not in k: k["view"] = "front34"
    return A(who, x, g, h, d, act, **k)


def FA(end, yr, who, bg, act="address", size="close", look=("day", None), gags=(), key="day", x=960, g=1050, h=600, tags=(), stamps=(), top=None, name=None, **k):
    """one person square to the camera"""
    S_(end, yr, bg, [A(who, x, g, h, 1, act, view="front", **k)], look, gags, cam=(size, "push", None, PL.face_focus(x, g, h, size)), key=key, tags=tags, stamps=stamps, top=top, **({"name": name} if name else {}))


def host(end, act="address", size="medium_close", **k): FA(end, 2026, "host", "estudio", act, size, ("hall", None), key="interior", **k)


def bview(rr, c): return "front34"


def _pikes(pen, t, x, y, cols, rows, h, kind, d, pk, view=bview, ln=1.95):
    import pica
    e = pk if isinstance(pk, float) else (ease_io(prog(t, lo(pk[0]), lo(pk[0]) + 0.8)) if isinstance(pk, tuple) else (1.0 if pk == "level" else 0.0))
    for rr in range(rows):
        for c in range(cols):
            hh = h * (1.0 - (rows - 1 - rr) * 0.04); xx = x + c * h * 0.30 * d + rr * h * 0.075 * d; gg = y + rr * h * 0.12; v = view(rr, c) if callable(view) else view
            a = math.radians(lerp(87 + math.sin(t + c) * 0.8, 3 + rr * 1.5, e)); S = pica.space(xx, gg, hh, d, v, 0.10); pica.shaft3(pen, S, (0.06, pica.LAT[v] * 2, 0.52), (math.cos(a), 0.0, math.sin(a)), hh, ln, 0.40)


def blk(x, y, cols, rows, h, kind, d=1, march=False, pk="up", view=bview):
    if view is bview and pk != "up": view = lambda rr, c: "side"      # levelled pikes: one direction for the whole block
    """a pike block; pk = 'up' | 'level' | 0..1 | (Ab,) -> the pikes come down at that word"""
    def f(pen, t, D):
        xx = x + (t * 46 * d if march else 0)
        FM.block(pen, t, xx, y, cols, rows, h, kind, d, view, march=march, pikes=False); _pikes(pen, t, xx, y, cols, rows, h, kind, d, pk, view)
    return f


def sq11(cx=960, cy=800, w_=1250, depth=320, h=190, fire=False, hold=False, gaps=0.0, erizo=None):
    """the 16th-century squadron: coseletes inside, arquebusier sleeves at the corners"""
    ez = (lambda t: ease_io(prog(t, lo(erizo), lo(erizo) + 1.3))) if erizo is not None else None
    return lambda pen, t, D: FM.square(pen, t, cx, cy, w_, depth, h, gaps=gaps, fire=fire, hold=hold or ez is not None, pike_kind="coselete", shot_kind="arcabucero36", erizo=ez)


# ------------------------------------------------------------------ lettering on the word
def lab(x, y, s, at, size=44, col=PAPER, box=False):
    """label; box=True puts it on a small card, for places where pikes or racks pass behind the word"""
    def f(pen, t, D):
        u = prog(t, lo(at), lo(at) + 0.3)
        if box and u > 0:
            w_ = F("BOOKOSB.TTF", size).getlength(s) / 4 + size * 0.55; h_ = size * 0.72; k = int(255 * clamp(u * 2))
            pen.poly([(x - w_, y - h_), (x + w_, y - h_), (x + w_, y + h_), (x - w_, y + h_)], fill=(244, 234, 208, k), outline=INKC + (k,), w=3)
        if u > 0: pen.text((x, y), s, F("BOOKOSB.TTF", size * (0.85 + 0.15 * back_out(u))), fill=col, alpha=255 * clamp(u * 2), stroke=4, stroke_fill=(244, 234, 206))
    return f


def call(x, y, tx, ty, s, at, size=42):
    """callout: a line from the thing to its name, at the word that names it"""
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + 0.35))
        if u <= 0: return
        pen.line([(x, y), (lerp(x, tx, u), lerp(y, ty, u))], HOT, 5); pen.ellipse(x, y, 12, 12, fill=HOT, outline=OUT, w=3)
        if u > 0.9: lab(tx, ty - 30, s, at, size)(pen, t, D)
    return f


def bt(lines, at, size=80, y=200, box=True):
    g_ = big_text(lines, 0.0, size, y, box=box); return lambda pen, t, D: g_(pen, t - lo(at), D) if t >= lo(at) else None
def crossed(x, y, r, at): return lambda pen, t, D: cross_out(pen, x, y, r, prog(t, lo(at), lo(at) + 0.4))
def pls(x, y, at, col=RED_, r=26): return lambda pen, t, D: pulse(x, y, 0.0, col, r)(pen, t - lo(at), D) if t >= lo(at) else None
def rt(pts, at, dur=1.2, col=RED_): return lambda pen, t, D: route(pts, 0.0, dur, col)(pen, t - lo(at), D) if t >= lo(at) else None
def grow(x0, x1, y, at, dur=1.0): return lambda pen, t, D: pen.line([(x0, y), (lerp(x0, x1, ease_out(prog(t, lo(at), lo(at) + dur))), y)], HOT, 8) if t > lo(at) else None


# ------------------------------------------------------------------ objects and graphics
def pole(x0, y0, x1, y1, at=None, dur=0.8, lw=9, ticks=0, t_ticks=None, d_ticks=1.5):
    """the pike as an object: grows from butt to point; ticks = palms counted along it"""
    def f(pen, t, D):
        u = 1.0 if at is None else ease_io(prog(t, lo(at), lo(at) + dur))
        if u <= 0: return
        L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; e = (lerp(x0, x1, u), lerp(y0, y1, u)); pen.line([(x0, y0), e], OUT, lw * 1.9); pen.line([(x0, y0), e], ren.WOOD, lw)
        if u > 0.98: n = (-uy, ux); s = lw * 1.5; pen.poly([(e[0] + ux * s * 5, e[1] + uy * s * 5), (e[0] + ux * s + n[0] * s, e[1] + uy * s + n[1] * s), (e[0] - ux * s, e[1] - uy * s), (e[0] + ux * s - n[0] * s, e[1] + uy * s - n[1] * s)], fill=ren.STEEL, outline=OUT, w=3)
        if ticks:
            k = int(ticks * prog(t, lo(t_ticks), lo(t_ticks) + d_ticks))
            for i in range(k + 1): q = (x0 + ux * L * i / ticks, y0 + uy * L * i / ticks); pen.line([(q[0], q[1] + 22), (q[0], q[1] + 50)], HOT, 5)
            if k > 0: pen.text((x0 + ux * L * k / ticks, y0 + uy * L * k / ticks + 92), str(k), F("BOOKOSB.TTF", 50), fill=HOT)
    return f


def book(title, rows, x=960, y=560, w_=1240, h_=680):
    """open dictionary: the headword + the lines of the definition, each written at its own word"""
    def f(pen, t, D):
        for sg in (-1, 1): pen.poly([(x, y - h_ / 2 + 20), (x + sg * w_ / 2, y - h_ / 2), (x + sg * w_ / 2, y + h_ / 2 - 20), (x, y + h_ / 2)], fill=(246, 238, 216), outline=OUT, w=5)
        pen.line([(x, y - h_ / 2 + 20), (x, y + h_ / 2)], (170, 150, 120), 5); pen.text((x - w_ / 4, y - h_ / 2 + 100), title, F("BOOKOSB.TTF", 74), fill=(150, 40, 34))
        for i in range(9): pen.line([(x - w_ / 2 + 50, y - 120 + i * 42), (x - 50 - (i % 3) * 60, y - 116 + i * 42)], (196, 180, 150), 5)
        for i, (s, at) in enumerate(rows):
            u = prog(t, lo(at), lo(at) + 0.5)
            if u > 0: pen.text((x + w_ / 4, y - h_ / 2 + 120 + i * 84), s, F("BOOKOSBI.TTF", min(48, 900 / max(8, len(s)))), fill=PAPER, alpha=255 * u)
    return f


def car(pen, x, g, s, col):
    P = lambda *q: [(x + s * a, g - s * b) for a, b in q]
    pen.poly(P((0, .22), (.05, .40), (.26, .44), (.38, .66), (.74, .66), (.88, .42), (1, .38), (1, .16), (0, .16)), fill=col, outline=OUT, w=5)
    for q in (P((.33, .43), (.42, .61), (.56, .61), (.56, .43)), P((.60, .43), (.60, .61), (.71, .61), (.81, .43))): pen.poly(q, fill=(206, 226, 232), outline=OUT, w=4)
    for k in (0.22, 0.78): pen.ellipse(x + s * k, g - s * 0.12, s * 0.12, s * 0.12, fill=(50, 46, 46), outline=OUT, w=4); pen.ellipse(x + s * k, g - s * 0.12, s * 0.055, s * 0.055, fill=(196, 196, 196), outline=None, w=0)


def cars(pen, t, D): car(pen, 330, 900, 620, (176, 70, 56)); car(pen, 980, 900, 620, (70, 110, 130))


def icons(stages, n=15, y=640):
    """a company of n men; stages = [(time, shooters)]: pikes turn into guns as the years pass"""
    def f(pen, t, D):
        cur = 0.0
        for at, k in stages: cur = lerp(cur, k, ease_io(prog(t, lo(at), lo(at) + 0.7)))
        blue = (70, 92, 130)
        for i in range(n):
            x = 960 + (i - (n - 1) / 2) * 112; s = i < round(cur); col = blue if s else RED_
            pen.ellipse(x, y - 100, 26, 26, fill=col, outline=OUT, w=4); pen.poly([(x - 34, y + 60), (x + 34, y + 60), (x + 24, y - 66), (x - 24, y - 66)], fill=col, outline=OUT, w=4)
            a, b, c = ((x - 30, y + 20), (x + 52, y - 60), (150, 154, 162)) if s else ((x + 34, y + 70), (x + 34, y - 330), ren.WOOD); pen.line([a, b], OUT, 12); pen.line([a, b], c, 6)
        for xx, c, s in ((620, RED_, "picas"), (1080, blue, "tiradores")): pen.ellipse(xx, 850, 18, 18, fill=c, outline=OUT, w=3); pen.text((xx + 30, 850), s, F("BOOKOSB.TTF", 40), fill=PAPER, anchor="lm")
    return f


def fallen(n=6, seed=1, x0=200, x1=1000, g=1000):
    """pikes left on the ground (no bodies)"""
    def f(pen, t, D):
        r = random.Random(seed)
        for _ in range(n): x, y, a = r.uniform(x0, x1), r.uniform(g - 60, g + 50), r.uniform(-0.12, 0.12); L = r.uniform(420, 700); q = (x + math.cos(a) * L, y + math.sin(a) * L); pen.line([(x, y), q], OUT, 9); pen.line([(x, y), q], ren.WOOD, 5)
    return f


def puffs(fires, x, y, d=-1):
    """powder cloud of each rank, born at its shot"""
    def f(pen, t, D):
        for at in fires:
            k = t - lo(at)
            if 0 <= k < 3.4:
                for i in range(5): r = 34 + 60 * min(1, k / 1.2) + i * 7; pen.ellipse(x + d * (60 + 130 * min(1, k) + i * 34), y - 20 * k - (i % 2) * 30 - i * 6, r, r * 0.6, fill=(232, 228, 220, int(110 * (1 - k / 3.4))), outline=None, w=0)
    return f


def ranks(fires=None, x0=1200, dx=92, h=292, start=0, view="side"):
    """La Bicoca: four ranks of arquebusiers on the earthwork; each rank fires at its time, then kneels to reload"""
    return [A(K("arcabucero22", start + r_ * 2 + j), x0 + r_ * dx + j * 22, RAMP - 4 + j * 34, h, -1, "descarga", fires=fires[r_] if fires else [], seed=r_ * 0.4 + j, view=view) for j in range(2) for r_ in (3, 2, 1, 0)]


def wall(n=5, x0=1580, dx=64, h=300, act="alto", start=0, **k): return [A(K(("piquero22", "lansquenete22")[i % 2], start + i), x0 + i * dx, RAMP + (i % 2) * 26, h, -1, act, seed=i * 0.3, **{"view": ("front34", "side", "front34", "front", "front34", "side")[i % 6], **k}) for i in range(n)]
def swiss(n=6, x0=120, dx=110, h=318, start=20, act="calar", **k): return G("suizo22", n, x0, dx, 996, h, 1, act, start, dg=26, **k)


def _crown(pen, x, y, r):
    if r < 2: return
    pen.poly([(x - r, y + r * 0.5), (x - r, y - r * 0.4), (x - r * 0.5, y), (x, y - r * 0.7), (x + r * 0.5, y), (x + r, y - r * 0.4), (x + r, y + r * 0.5)], fill=GOLD, outline=OUT, w=5)
    for k in (-1, 0, 1): pen.ellipse(x + k * r * 0.55, y + r * 0.28, r * 0.09, r * 0.09, fill=RED_, outline=OUT, w=2)


def crown_drop(at):
    def f(pen, t, D):
        u = prog(t, lo(at) - 0.2, lo(at) + 0.3)
        if u > 0: _crown(pen, 960, 225 - 120 * (1 - back_out(u)), 80)
    return f


def crown_pass(a, b, n_at, e_at, show, r=46):
    """the crown of the battlefield leaves one arm and settles on another"""
    def f(pen, t, D):
        if t > lo(show): u = ease_io(prog(t, lo(n_at), lo(e_at) + 0.4)); _crown(pen, lerp(a[0], b[0], u), lerp(a[1], b[1], u) - 110 * math.sin(math.pi * u), r)
    return f


def clock11(x, y, r):
    def f(pen, t, D):
        pen.ellipse(x, y, r, r, fill=(246, 238, 216), outline=OUT, w=8); a = t * 2.6
        for k in range(12): b = k * math.pi / 6; pen.line([(x + math.cos(b) * r * 0.82, y + math.sin(b) * r * 0.82), (x + math.cos(b) * r * 0.93, y + math.sin(b) * r * 0.93)], OUT, 5)
        pen.line([(x, y), (x + math.sin(a) * r * 0.75, y - math.cos(a) * r * 0.75)], RED_, 8); pen.line([(x, y), (x + math.sin(a / 12) * r * 0.5, y - math.cos(a / 12) * r * 0.5)], OUT, 10)
    return f


def castle(at, at2):
    """the squadron seen as a walking castle: curtain wall at `at`, corner towers at `at2`"""
    def f(pen, t, D):
        u, v = ease_io(prog(t, lo(at) - 0.2, lo(at) + 0.9)), ease_io(prog(t, lo(at2) - 0.2, lo(at2) + 0.6))
        if u <= 0: return
        a = int(235 * u); ln = (150, 60, 44, a); c = (240, 228, 196, int(110 * u)); x0, x1, y0, y1 = 400, 1520, 560, 1010
        pen.poly([(x0, y1), (x0, y0 + 60), (x1, y0 + 60), (x1, y1)], fill=c, outline=ln, w=7)
        for k in range(12): xx = x0 + 60 + k * 88; pen.poly([(xx, y0 + 60), (xx, y0 + 20), (xx + 44, y0 + 20), (xx + 44, y0 + 60)], fill=c, outline=ln, w=5)
        if v > 0:
            top_ = y0 - 120 * v
            for x in (x0 - 70, x1 - 70):
                pen.poly([(x, y1 + 20), (x, top_), (x + 140, top_), (x + 140, y1 + 20)], fill=(226, 170, 120, int(130 * v)), outline=ln, w=8)
                for j in range(3): pen.poly([(x + j * 54, top_), (x + j * 54, top_ - 40), (x + j * 54 + 30, top_ - 40), (x + j * 54 + 30, top_)], fill=(226, 170, 120, int(200 * v)), outline=ln, w=5)
            if v > 0.8: [pen.text((x, y0 - 200), "torre", F("BOOKOSB.TTF", 44), fill=PAPER, stroke=4, stroke_fill=(244, 234, 206)) for x in (x0, x1)]
    return f


def weight_kg(x, y, at, at2):
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at) - 0.3, lo(at2) + 0.3))
        if u <= 0: return
        r = 130 * (0.7 + 0.3 * u); pen.ellipse(x, y - r * 0.62, r * 0.28, r * 0.28, fill=None, outline=OUT, w=14); pen.poly([(x - r, y + r), (x - r * 0.7, y - r * 0.4), (x + r * 0.7, y - r * 0.4), (x + r, y + r)], fill=(90, 92, 100), outline=OUT, w=7)
        pen.text((x, y + r * 0.35), f"{int(round(18 * u))} kg", F("BOOKOSB.TTF", 72), fill=(240, 232, 210))
    return f


def tip_of(i, h=430):   # point of the pike of rank i in the four-rank drawing
    a = math.radians(0.4 + i * 1.5); return (900 - i * 210 - 0.13 * h + math.cos(a) * 2.17 * h, 1020 - 0.69 * h - math.sin(a) * 2.17 * h)


def tip_ring(i, at): return lambda pen, t, D: pen.ellipse(*tip_of(i), 28 + 5 * math.sin(t * 8), 28 + 5 * math.sin(t * 8), fill=None, outline=HOT, w=7) if t > lo(at) else None


def bayonet_gfx(slide=None):
    """close drawing: the plug bayonet goes into the muzzle between two words"""
    def f(pen, t, D):
        u = 0.0 if slide is None else ease_io(prog(t, lo(slide[0]), lo(slide[1]) + 0.3))
        g_ = ren.arquebus(pen, (560, 620), 2, 1900, 1, False); m = g_["muzzle"]; o = (1 - u) * 300; a = (m[0] + o, m[1] - o * 0.035)
        pen.poly([(a[0] + 40, a[1] - 15), (a[0] + 330, a[1] - 12), (a[0] + 40, a[1] + 15)], fill=ren.STEEL_H, outline=OUT, w=5); pen.poly([(a[0] - 60, a[1] - 17), (a[0] + 44, a[1] - 19), (a[0] + 44, a[1] + 19), (a[0] - 60, a[1] + 17)], fill=ren.DARKWOOD, outline=OUT, w=5)
    return f


def heart(x, y, r, at):
    def f(pen, t, D):
        u = prog(t, lo(at), lo(at) + 0.4)
        if u > 0: s = r * back_out(u); pen.poly([(x + s * math.sin(a) ** 3, y - s * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16) for a in [i * math.pi / 20 for i in range(40)]], fill=(200, 50, 50), outline=OUT, w=5)
    return f


def canvas(pen, t, D):
    """the painting on the museum wall: raised pikes against a burning sky (our own composition), perfectly still"""
    for i in range(12): y0 = 128 + i * 51; pen.poly([(428, y0), (1492, y0), (1492, y0 + 52), (428, y0 + 52)], fill=mix((206, 120, 80), (236, 206, 150), i / 11) if i < 8 else (140, 112, 70), outline=None)
    FM.block(pen, 0.0, 560, 600, 13, 5, 170, "coselete", 1, "side", pikes=False); _pikes(pen, 0.0, 560, 600, 13, 5, 170, "coselete", 1, 0.0)
    for y0, y1 in ((96, 124), (746, 774)): pen.poly([(396, y0), (1524, y0), (1524, y1), (396, y1)], fill=(196, 150, 70), outline=OUT, w=4)


# ------------------------------------------------------------------ real sources on screen (every text here was checked: 00_RESEARCH/fuentes.md)
def src(a, b, at, x1=1836, y=985):
    """source strip, bottom right: a = author and work, b = date / edition"""
    def f(pen, t, D):
        u = prog(t, lo(at), lo(at) + 0.35)
        if u <= 0: return
        fa, fb = F("BOOKOSBI.TTF", 29), F("BOOKOSI.TTF", 26); w_ = max(fa.getlength(a), fb.getlength(b)) / 2 + 130; k = int(240 * u); x0 = x1 - w_ + (1 - ease_out(u)) * 60
        pen.poly([(x0, y - 48), (x1, y - 48), (x1, y + 48), (x0, y + 48)], fill=(244, 234, 208, k), outline=INKC + (k,), w=3); pen.poly([(x0, y - 48), (x0 + 12, y - 48), (x0 + 12, y + 48), (x0, y + 48)], fill=(176, 40, 36, k), outline=None)
        for sg in (-1, 1): pen.poly([(x0 + 52, y - 16), (x0 + 52 + sg * 26, y - 22), (x0 + 52 + sg * 26, y + 14), (x0 + 52, y + 20)], fill=(252, 248, 232, k), outline=INKC + (k,), w=3)
        pen.text((x0 + 96, y - 19), a, fa, fill=PAPER, alpha=k, anchor="lm"); pen.text((x0 + 96, y + 20), b, fb, fill=(130, 70, 50), alpha=k, anchor="lm")
    return f


def cite(rows, size=62, y=470):
    """verbatim quotation: rows = [(line, word time)], each line inked when the voice reaches it"""
    def f(pen, t, D):
        if t < lo(rows[0][1]) - 0.35: return
        fnt = F("BOOKOSBI.TTF", size); w_ = max(fnt.getlength(r_[0]) for r_ in rows) / 4 + 100; h_ = len(rows) * size * 0.78 + 70
        pen.poly([(960 - w_, y - h_), (960 + w_, y - h_ - 8), (960 + w_ + 8, y + h_), (960 - w_ + 6, y + h_ + 8)], fill=(246, 238, 216), outline=OUT, w=5); pen.line([(960 - w_ + 34, y - h_ + 34), (960 - w_ + 34, y + h_ - 30)], RED_, 7)
        for i, (s, at) in enumerate(rows):
            u = prog(t, lo(at) - 0.1, lo(at) + 0.45)
            if u > 0: pen.text((960 + 12, y + (i - (len(rows) - 1) / 2) * size * 1.5), s, fnt, fill=PAPER, alpha=255 * u)
    return f


def cover(x, y, title, author, year, at, tilt=0.0, s=1.0):
    """an old title page in the style of the channel (a drawing, not a facsimile)"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + 0.45))
        if u <= 0.02: return
        hw, hh = 215 * s, 300 * s; yy = y + (1 - u) * 200; c, n = math.cos(tilt), math.sin(tilt); P = lambda a, b: (x + a * c - b * n, yy + a * n + b * c)
        pen.poly([P(-hw + 14, -hh + 14), P(hw + 14, -hh + 14), P(hw + 14, hh + 14), P(-hw + 14, hh + 14)], fill=(110, 74, 48), outline=OUT, w=5); pen.poly([P(-hw, -hh), P(hw, -hh), P(hw, hh), P(-hw, hh)], fill=(246, 236, 208), outline=OUT, w=5)
        pen.line([P(-hw + 18, -hh + 18), P(hw - 18, -hh + 18), P(hw - 18, hh - 18), P(-hw + 18, hh - 18), P(-hw + 18, -hh + 18)], (150, 110, 70), 3)
        for i, l in enumerate(title): pen.text(P(0, -hh + 74 * s + i * 46 * s), l, F("BOOKOSB.TTF", (38 if i == 0 else 30) * s), fill=(150, 40, 34) if i == 0 else PAPER)
        ox, oy = P(0, 62 * s); r = 44 * s; pen.poly([(ox, oy - r), (ox + r * 1.5, oy), (ox, oy + r), (ox - r * 1.5, oy)], fill=(214, 176, 104), outline=OUT, w=3); pen.ellipse(ox, oy, r * 0.42, r * 0.42, fill=(150, 40, 34), outline=OUT, w=3); pen.text(P(0, hh - 108 * s), author, F("BOOKOSBI.TTF", 27 * s), fill=PAPER); pen.text(P(0, hh - 60 * s), year, F("BOOKOSB.TTF", 36 * s), fill=PAPER)
    return f


# =================================================================== v12 DSL: volumetric actors, real perspective, cinematic close-ups
# (spliced after dsl11 by build12.py). Rule of this episode: nobody walks or looks sideways unless the sentence needs it.
import cast12, world12, act3, things3, rig3, fig3
from act3 import Fig, crowd, along, keyed as _keyed
from things3 import Rider3, Galley, Cannon, Prop3, tent3, gabion, star
from cast12 import K12
from fig3 import STEEL as ST_, BRONZE as BR_, WOOD as WD_, WHITE as WH_
from rig3 import V as V3
PAP = ("paper", None); GOLDEN = ("warm", "dust"); DUSTY = ("day", "dust"); EMB = ("night", "embers"); PLAIN = ("plain", None); PDUST = ("plain", "dust"); PEMB = ("plain", "embers")
SPFLAG = ("flag", ((240, 236, 226), "aspa", (176, 40, 36))); TRFLAG = ("flag", ((176, 40, 36), "moon", (240, 236, 226))); IMP = ("flag", ((226, 184, 70), "eagle", (40, 34, 36)))
def H12(plate, g, k=None): hz, kk = world12.CAM12[plate.split("@")[0]]; return (g - hz) * (k or kk)


class Sh12(Sh):
    """Ab times may also sit in psi / fires / fire_at … of the new actors"""
    def __call__(self, t, D):
        global CUR
        CUR = self.start
        if not self._ready:
            for a in self.acts:
                for q in ("psi", "fires", "fire_at", "t_in", "sink_at"):
                    if hasattr(a, q): setattr(a, q, _loc(getattr(a, q), self.start))
        return super().__call__(t, D)


_dof = {}
def soft(bg, focus=(.5, .45), z=1.7, blur=7):
    """background of a close-up: the same place, nearer and out of focus"""
    def f(t):
        im = BG[bg](t).convert("RGB"); w_, h_ = W / z, H / z; x0 = min(max(0, focus[0] * W - w_ / 2 + 10 * math.sin(t * .3)), W - w_); y0 = min(max(0, focus[1] * H - h_ / 2), H - h_)
        return im.crop((int(x0), int(y0), int(x0 + w_), int(y0 + h_))).resize((W // 2, H // 2), Image.BILINEAR).filter(ImageFilter.GaussianBlur(blur)).resize((W, H), Image.BILINEAR)
    f.kind = bg; return f


def X(end, yr, bg, acts=(), look=None, gags=(), key=None, **k):
    """one shot. key (light) follows the plate's @mode"""
    N_[0] += 1; k.setdefault("name", "s%03d" % N_[0]); nm = bg if isinstance(bg, str) else getattr(bg, "kind", ""); mode = nm.split("@")[1] if "@" in nm else None
    if look is None: look = PAP if bg == "parch" or isinstance(bg, tuple) else {"golden": ("plain", "dust"), "sunset": ("plain", "dust"), "dawn": ("plain", None)}.get(mode, ("plain", None))
    d_ = end - (S[-1][0] if S else 0.0)
    for a in acts:      # runners and walkers keep moving until the cut: cadence and length of the path follow the shot
        if isinstance(a, Fig) and a.kw.get("route") and not a.kw.get("end_act") and "pace" not in a.kw:
            r_ = a.kw["route"]; run = a.kw.get("run", False); per = a.kw.get("per", .60 if run else 1.0); v = a.kw.get("stride", .56 if run else .36) / ((.60 if not run else .42) * per); t0_ = a.kw.get("t0", 0.0); left = max(.5, d_ - (0 if isinstance(t0_, Ab) else t0_)); hz = a.kw.get("hz", 520)
            along(r_, a.h, v, hz, 0, a.g); T_ = act3._PATH[(tuple(r_), round(a.h), round(v, 3), hz, a.g)][-1][0]; pc = min(1.45, max(.72, T_ / left)); a.kw["pace"] = pc
            if T_ / pc < left: f_ = min(2.4, left * pc / max(.1, T_)) * 1.05; (x0, g0), (x1, g1) = r_[-2], r_[-1]; a.kw["route"] = list(r_[:-1]) + [(x0 + (x1 - x0) * f_, g0 + (g1 - g0) * f_)]
    for a in acts:      # horses too: never arrive and freeze before the cut
        if isinstance(a, Rider3) and a.kw.get("route") and not k["name"].startswith("g_"):
            sp_ = {"walk": .42 / (.55 * 1.1), "trot": .55 / (.55 * .66), "gallop": .95 / (.55 * .50)}[a.gait] * .90; r_ = a.kw["route"]; along(r_, a.h, sp_, a.kw.get("hz", 520), 0, a.g); a.kw["pace"] = min(a.kw.get("pace", 1.0), act3._PATH[(tuple(r_), round(a.h), round(sp_, 3), a.kw.get("hz", 520), a.g)][-1][0] / (d_ + .15))
    k.setdefault("cam", C("wide", "push")); sh = Sh12(yr, bg, list(acts), key=key or mode or ("interior" if nm in world12.IND else "day"), **k); YEARS.append((sh.__name__, yr, [a.who for a in sh.acts if getattr(a, "who", None)] + sh.extra)); add(end, sh, look, gags); return sh


def CU(end, yr, who, bg, psi=75, act="idle", size=1.0, x=960, focus=(.5, .45), mood=None, over=None, acts=(), cam=None, zoom=1.7, **k):
    """cinematic close-up: big figure, soft background. size 1 = head and chest, 1.5 = face, .7 = to the waist"""
    sh = {q: k.pop(q) for q in ("stamps", "tags", "top", "gags", "name", "key", "kinds", "under") if q in k}; h = 1500 * size; g = .40 * H + .905 * h; k.setdefault("look", "cam"); k.setdefault("pitch", 4)
    return X(end, yr, soft(bg, focus, zoom), list(acts) + [Fig(who, x, g, h, psi, act, **k)], look=mood, over=over, cam=cam or ("extreme_wide", "push", None, (x / W, .42)), **sh)


def two(end, yr, bg, a, b, xa=640, xb=1280, size=.62, focus=(.5, .45), acts=(), **k):
    """conversation: two people turned to each other, both readable (three-quarter), soft background; a, b = (who, act, kw)"""
    h = 1500 * size; g = .34 * H + .905 * h; A_ = Fig(a[0], xa, g, h, 48, a[1], **dict(dict(look=62, pitch=4), **a[2])); B_ = Fig(b[0], xb, g, h, 132, b[1], **dict(dict(look=118, pitch=4), **b[2])); return X(end, yr, soft(bg, focus), list(acts) + [A_, B_], cam=k.pop("cam", ("extreme_wide", "push")), **k)


def ots(end, yr, bg, near, far, side=-1, size=.62, focus=(.5, .45), **k):
    """over the shoulder: near = (who, kw) seen from behind in the corner, far = (who, act, kw) facing us"""
    h = 1500 * size; nx = 960 + side * 560; return X(end, yr, soft(bg, focus), [Fig(far[0], 960 - side * 190, .36 * H + .905 * h, h, 90 - side * 14, far[1], **dict(dict(look="cam", pitch=4), **far[2])), Fig(near[0], nx, 2050, 1750, 270 - side * 28, "idle", **dict(dict(pitch=3, wp=None), **near[1]))], cam=k.pop("cam", ("extreme_wide", "push")), **k)


def hostx(end, act="talk", size=.80, psi=84, **k): return CU(end, 2026, "host", "estudio12", psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))


# ------------------------------------------------------------------ troops
def grp(kind, pts, bg, psi, act="idle", start=0, k=.95, **kw):
    """hand-drawn group: pts = [(x, g)]; psi number or per man list; kw values {'each': [...]} are dealt"""
    out = []
    for i, (x, g) in enumerate(pts): kk = {a: _deal(v, i) for a, v in kw.items()}; kk.setdefault("seed", (i * .37) % 1); h = kk.pop("h", None) or H12(bg, g, k); out.append(Fig(K12(kind, start + i) if kind in cast12.KERA else kind, x, g, h, psi[i % len(psi)] if isinstance(psi, list) else psi, act, **kk))
    return out


def rush(kind, n, bg, x0, x1, g0, g1, gx=960, start=0, spread=.55, t0=0.0, k=.95, seed=3, hmax=560, **kw):
    """men run from the depth toward the camera (or away when g1 < g0); each keeps his lane"""
    r = random.Random(seed); out = []
    for i in range(n): u = (i + .5) / n; x = lerp(x0, x1, u) + r.uniform(-30, 30); xe = gx + (x - gx) * (1 + spread * (1 if g1 > g0 else -.6)); g = g0 + r.uniform(-12, 12); out.append(Fig(K12(kind, start + i), x, g, min(hmax, H12(bg, g, k)), 90, "idle", route=[(x, g), (xe, g1 + r.uniform(-20, 20))], run=kw.get("run", True), t0=t0 + r.uniform(0, .5), hz=world12.CAM12[bg.split("@")[0]][0], seed=r.random(), **{a: _deal(b, i) for a, b in kw.items() if a != "run"}))
    return out


def mass(kind, cols, rows, bg, x0, x1, g0, g1, psi=70, act="idle", key=None, start=0, k=None, vel=0.0, jit=.35, seed=5, nvar=7, rate=1.0, hk=None, t_in=None, **kw):
    """hundreds of men as stamped sprites; vel = screen px/s along the heading at the front rank"""
    r = random.Random(seed); P = []
    for j in range(rows):
        v = (j / max(1, rows - 1)) ** 1.25; g = lerp(g0, g1, v)
        for i in range(cols): u = (i + (.5 if j % 2 else 0)) / cols; P.append((lerp(x0, x1, u) + r.uniform(-jit, jit) * (x1 - x0) / cols, g + r.uniform(-jit, jit) * (g1 - g0) / rows, r.randrange(nvar), r.uniform(-6, 6)))
    md = key or (bg.split("@")[1] if "@" in bg else "day"); hz, kk = world12.CAM12[bg.split("@")[0]]; kk = k or kk; a = math.radians(psi)
    def f(pen, t, D):
        if t_in is not None and t < lo(t_in): return
        tt = t if t_in is None else t - lo(t_in); men = []
        for x, g, n, dp in P: s = max(.1, (g - hz) / max(1, g1 - hz)); men.append((K12(kind, start + n), x + vel * tt * s * math.cos(a), g + vel * tt * s * math.sin(a) * .30, (g - hz) * kk, psi + (dp if act == "idle" and not kw.get("march") else 0), act, kw))
        crowd(pen, tt, men, md, rate=rate)
    return f


def fight(bg, pairs, k=.95, start=0, es="piq", tr="jan", wes="estoque"):
    """duels: pairs = [(x, g, psi of the Spaniard, who wins 0/1/None, t of the fall)]; the axis of each duel is different"""
    out = []
    for i, (x, g, ps, win, tf) in enumerate(pairs):
        h = H12(bg, g, k); dx, dg = math.cos(math.radians(ps)) * h * .46, math.sin(math.radians(ps)) * h * .20; per = 1.25 + .1 * (i % 3); of = i * .4; ka = dict(per=per, off=of, wp=wes); kb = dict(per=per, off=of + per * .5, wp="kilij")
        if win == 0: kb["fall_at"] = tf
        if win == 1: ka["fall_at"] = tf
        ea, eb = ("slash" if i % 2 else "thrust"), ("parry" if win != 1 else "slash"); out += [Fig(K12(es, start + i), x - dx, g - dg, h, ps, ea, **ka), Fig(K12(tr, start + i * 2), x + dx, g + dg, h, ps + 180, eb if win is not None else ("slash" if i % 2 == 0 else "parry"), **kb)]
    return out


# ------------------------------------------------------------------ effects
def smoke(specs, alpha=120, col=(206, 200, 194), t0=None):
    """columns rising from burning or battered places: [(x, y, size)]"""
    def f(pen, t, D):
        gk = 1.0 if t0 is None else min(1.0, max(0.0, (t - lo(t0)) * 2.5))
        if gk <= 0: return
        for k, (x, y, s) in enumerate(specs):
            r = random.Random(k + 5)
            for i in range(11): u = ((t * .10 + i / 11 + k * .13) % 1); pen.ellipse(x + s * (.9 * u + .12 * math.sin(i * 2 + t * .6)) * 1.3, y - s * 3.1 * u, s * (.18 + .62 * u), s * (.15 + .48 * u), fill=mix(col, (236, 232, 226), u) + (int(alpha * gk * (1 - u) ** .8 * min(1, u * 6)),), outline=None, w=0)
    return f


def fire(specs):
    def f(pen, t, D):
        for k, (x, y, s) in enumerate(specs):
            pen.ellipse(x, y - s * .5, s * 1.7, s * 1.3, fill=(255, 150, 60, 34), outline=None, w=0)
            for i in range(5):
                q = (i - 2) * s * .26; hh = s * (1.0 - abs(i - 2) * .2) * (1 + .22 * math.sin(t * 11 + i * 2.1 + k)); b = math.sin(t * 7 + i + k) * s * .10
                for m, c in ((1, (226, 96, 40)), (.62, (255, 186, 74)), (.3, (255, 240, 180))): pen.poly([(x + q - s * .17 * m, y), (x + q - s * .13 * m, y - hh * .5 * m), (x + q + b * m, y - hh * 1.25 * m), (x + q + s * .13 * m, y - hh * .5 * m), (x + q + s * .17 * m, y)], fill=c, outline=None, w=0)
    return f


def balls(shots):
    """cannon balls: [(t0, x0, y0, x1, y1, flight, r)] -> impact with dust and flying stone"""
    def f(pen, t, D):
        for k, (t0, x0, y0, x1, y1, fl, r_) in enumerate(shots):
            u = (t - lo(t0)) / fl
            if 0 <= u < 1:
                x, y = lerp(x0, x1, u), lerp(y0, y1, u) - math.sin(math.pi * u) * abs(x1 - x0) * .16; pen.line([(x - (x1 - x0) * .05, y - (y1 - y0) * .05 + 4), (x, y)], (90, 84, 80, 110), r_ * 1.1); pen.ellipse(x, y, r_, r_, fill=(50, 46, 48), outline=OUT, w=2)
            s = t - lo(t0) - fl
            if 0 <= s < 2.4:
                rd = random.Random(k + 11)
                if s < .14: star(pen, x1, y1, r_ * 6, None, k)
                for i in range(7): q = min(1, s / .5); R = r_ * (2.2 + 5 * q + 2 * s) * rd.uniform(.6, 1.1); pen.ellipse(x1 + rd.uniform(-1, 1) * r_ * 6 * q, y1 - rd.uniform(0, 1) * r_ * 6 * q - s * 8, R, R * .75, fill=(206, 190, 160, int(170 * (1 - s / 2.4))), outline=None, w=0)
                for i in range(12): vx, vy = rd.uniform(-1, 1) * r_ * 34, -rd.uniform(.5, 1.3) * r_ * 40; px, py = x1 + vx * s, y1 + vy * s + 620 * s * s * (r_ / 12); z = r_ * rd.uniform(.3, .9); pen.poly([(px - z, py), (px, py - z), (px + z, py + z * .2), (px, py + z * .8)], fill=(184, 164, 130), outline=OUT, w=2)
    return f


def sparks(pts, per=1.25):
    def f(pen, t, D):
        for k, (x, y) in enumerate(pts):
            u = ((t + k * .41) % per) / per
            if .46 < u < .58:
                for i in range(7): a = i * .9 + k; L_ = 16 + 34 * (u - .46) / .12; pen.line([(x + math.cos(a) * 8, y + math.sin(a) * 8), (x + math.cos(a) * L_, y + math.sin(a) * L_)], (255, 236, 170), 4)
    return f


def waves(y0=600, n=40, seed=2, x0=0, x1=W):
    def f(pen, t, D):
        r = random.Random(seed)
        for i in range(n): v = r.random() ** 1.4; y = y0 + (H - y0) * v; L_ = 20 + 90 * v; x = x0 + (r.uniform(0, x1 - x0) + t * (12 + 20 * v)) % (x1 - x0); a = int(150 * (0.5 + 0.5 * math.sin(t * 1.8 + i))); pen.line([(x, y), (x + L_ * .5, y - 3 - 4 * v), (x + L_, y)], (232, 244, 242, a), 2 + 2 * v)
    return f


def rainfx(n=180, seed=4):
    def f(pen, t, D):
        r = random.Random(seed)
        for i in range(n): x = (r.uniform(0, W + 200) - t * 260) % (W + 200) - 60; y = (r.uniform(0, H) + t * r.uniform(1200, 1700)) % (H + 80) - 40; pen.line([(x, y), (x - 14, y + 52)], (214, 226, 238, 130), 2.2)
        for i in range(26): x, y = r.uniform(0, W), r.uniform(820, H); u = (t * 2.2 + r.random()) % 1; pen.ellipse(x, y, 14 * u, 4 * u, fill=None, outline=(214, 226, 238, int(150 * (1 - u))), w=2)
    return f


def moonlight(x=1500, y=170, r=54):
    def f(pen, t, D): [pen.ellipse(x, y, r * k, r * k, fill=(236, 236, 214, a), outline=None, w=0) for k, a in ((4.6, 16), (2.9, 26), (1.9, 40))]; pen.ellipse(x, y, r, r, fill=(246, 242, 222), outline=None, w=0); [pen.ellipse(x + a * r, y + b * r, c_ * r, c_ * r * .8, fill=(226, 220, 196), outline=None, w=0) for a, b, c_ in ((-.3, -.2, .2), (.25, .3, .16), (.1, -.45, .11))]
    return f


def ring(x, y, rx, ry, at, col=RED_, w_=9): return lambda pen, t, D: pen.ellipse(x, y, rx * (1 + .04 * math.sin(t * 7)), ry * (1 + .04 * math.sin(t * 7)), fill=None, outline=col, w=w_) if t > lo(at) else None


def counter(x, y, a, b, t0, t1, size=110, pre="", suf="", col=PAPER, sep=True, box=False):
    """a figure that counts up while the voice says it"""
    def f(pen, t, D):
        if t < lo(t0) - .05: return
        v = int(round(lerp(a, b, ease_out(prog(t, lo(t0), lo(t1)))))); s = f"{v:,}".replace(",", ".") if sep else str(v); st_ = pre + s + suf; fin = pre + f"{b:,}".replace(",", ".") + suf; w_ = F("BOOKOSB.TTF", size).getlength(fin) / 4 + size * .4
        if box: pen.poly([(x - w_, y - size * .66), (x + w_, y - size * .66), (x + w_, y + size * .66), (x - w_, y + size * .66)], fill=(244, 234, 208, 236), outline=INKC, w=3)
        pen.text((x, y), st_, F("BOOKOSB.TTF", size), fill=col, stroke=0 if box else 5, stroke_fill=(244, 234, 206))
    return f


def dots(cx, cy, n, cols, r_, gap, col, at, dur=1.0, hi=0, hicol=GOLD):
    """one dot = a number of men"""
    def f(pen, t, D):
        k = int(n * ease_io(prog(t, lo(at), lo(at) + dur))); rows = math.ceil(n / cols)
        for i in range(k): x = cx + (i % cols - (cols - 1) / 2) * gap; y = cy + (i // cols - (rows - 1) / 2) * gap; pen.ellipse(x, y, r_, r_, fill=hicol if i < hi else col, outline=OUT, w=max(1, r_ * .2))
    return f


def bars12(rows, x=560, y=330, w_=980, gap=118, vmax=25000):
    """estimates side by side: rows = [(label, v0, v1, at, colour)]"""
    def f(pen, t, D):
        for i, (lb_, v0, v1, at, c) in enumerate(rows):
            u = ease_out(prog(t, lo(at), lo(at) + .7)); yy = y + i * gap
            if u <= 0: continue
            pen.text((x - 24, yy), lb_, F("BOOKOSB.TTF", 38), fill=PAPER, anchor="rm", alpha=255 * min(1, u * 2)); pen.poly([(x, yy - 32), (x + w_ * v1 / vmax * u, yy - 32), (x + w_ * v1 / vmax * u, yy + 32), (x, yy + 32)], fill=mix(c, (244, 234, 206), .45 if v0 != v1 else 0), outline=OUT, w=4)
            if v0 != v1: pen.poly([(x, yy - 32), (x + w_ * v0 / vmax * u, yy - 32), (x + w_ * v0 / vmax * u, yy + 32), (x, yy + 32)], fill=c, outline=OUT, w=4)
            if u > .8: s = f"{v0:,}".replace(",", ".") + ("" if v0 == v1 else " – " + f"{v1:,}".replace(",", ".")); pen.text((x + w_ * v1 / vmax * u + 20, yy), s, F("BOOKOSB.TTF", 40), fill=PAPER, anchor="lm")
    return f


def ladder3(x, g, h_, psi=270, lean=18, n=9):
    """scaling ladder against a wall"""
    def fn(rig, t):
        G = rig3.ground(psi); a = math.radians(lean); P = lambda u, s: G(math.sin(a) * u, s * .10, math.cos(a) * u)
        for s in (1, -1): rig.rod(P(0, s), P(1.0, s), .014, WD_, parts=4)
        for i in range(n): u = (i + .7) / n; rig.rod(P(u, 1), P(u, -1), .010, WD_, bias=.004)
    return Prop3(x, g, h_, fn)


def rope3(x, y0, x1, y1, sway=10):
    """a rope let down from the battlements"""
    def f(pen, t, D): P = [(lerp(x, x1, u) + math.sin(t * 1.6 + u * 3) * sway * u, lerp(y0, y1, u)) for u in np_lin(0, 1, 14)]; pen.line(P, OUT, 15); pen.line(P, (206, 176, 120), 9); [pen.line([(a[0] - 4, a[1]), (a[0] + 4, a[1] + 8)], (150, 118, 74), 2) for a in P]
    return f
def np_lin(a, b, n): return [a + (b - a) * i / (n - 1) for i in range(n)]


def stone_frame(seed=3, col=(150, 134, 108)):
    """looking out through a breach: dark broken masonry around the picture"""
    def f(pen, t, D):
        r = random.Random(seed); P = []; n = 34
        for i in range(n): a = 2 * math.pi * i / n; P.append((960 + math.cos(a) * 760 * r.uniform(.94, 1.10), 520 + math.sin(a) * 430 * r.uniform(.92, 1.12)))
        out_ = [(960 + math.cos(2 * math.pi * i / n) * 1900, 520 + math.sin(2 * math.pi * i / n) * 1500) for i in range(n)]
        for i in range(n): j = (i + 1) % n; pen.poly([P[i], P[j], out_[j], out_[i]], fill=mix(col, (60, 50, 46), r.uniform(.25, .5)), outline=OUT, w=4)
    return f


# ------------------------------------------------------------------ direction meter: how many people are seen in profile
def headings(sh_, t):
    out = []
    for a in sh_.acts:
        if isinstance(a, (Fig, Rider3)):
            k = a.kw; psi = _keyed(_loc(a.psi, sh_.start), t)
            if k.get("route"): rt_ = k["route"]; d = 1 if not k.get("run") else 2; (x0, g0), (x1, g1) = rt_[0], rt_[1]; psi = math.degrees(math.atan2((g1 - g0) * 2.2, x1 - x0))
            out.append(psi % 360)
    return out
def meter():
    n = side = walk = wside = 0; bad = []
    for s in SC:
        sh_ = s["fn"].__closure__ and next((c.cell_contents for c in s["fn"].__closure__ if isinstance(c.cell_contents, Sh)), None)
        if sh_ is None: continue
        hs = headings(sh_, s["D"] / 2); f = [h for h in hs if min(abs((h - q + 180) % 360 - 180) for q in (0, 180)) < 24]; n += len(hs); side += len(f)
        for a in sh_.acts:
            if isinstance(a, (Fig, Rider3)) and a.kw.get("route"): walk += 1; (x0, g0), (x1, g1) = a.kw["route"][:2]; wside += abs(g1 - g0) * 2.2 < abs(x1 - x0) * .45
        if hs and len(f) > len(hs) / 2: bad.append(s["name"])
    print(f"people drawn: {n}; in profile: {side} ({100 * side / max(1, n):.0f} %); moving: {walk}, straight sideways: {wside}; shots mostly in profile: {bad}")


# =================================================================== v13 DSL additions (spliced after dsl12 by build13.py)
import cast13, world13
from cast13 import K12
world12.IND.update(world13.IND); world12.IND["estudio13"] = None
def hostx(end, act="talk", size=.80, psi=84, **k): return CU(end, 2026, "host", "estudio13", psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))


def fogbank(n=9, seed=3, a=70, y0=430, y1=1000, t0=None, thin=None):
    """banks of fog drifting over the river; thin=(t0, t1): they open between two words"""
    def f(pen, t, D):
        r = random.Random(seed); k = 1.0 if thin is None else 1 - .75 * ease_io(prog(t, lo(thin[0]), lo(thin[1])))
        for i in range(n):
            y = lerp(y0, y1, (i + .5) / n); w_ = r.uniform(420, 820); x = (r.uniform(0, W + 900) + t * r.uniform(14, 34)) % (W + 1400) - 700
            for q in (1.0, .72, .45): pen.ellipse(x, y, w_ * q, r.uniform(36, 60) * q, fill=(232, 236, 236, int(a * k * .55)), outline=None, w=0)
    return f


def swimmers(kinds, n, plate, x0, x1, g0, g1, seed=4, start=0, hs=.95, bite=True, pace=.35, psi=90, look=None):
    """heads, arms and swords coming through the water toward the camera"""
    out = []; r = random.Random(seed)
    for i in range(n): u = (i + .5) / n; x = lerp(x0, x1, u) + r.uniform(-40, 40); g = g0 + r.uniform(-26, 26); k = kinds[i % len(kinds)]; out.append(Swim(K12(k, start + i), x, g, H12(plate, g, hs), psi, plate, g1, bite, seed=r.random(), look=look))
    return out


class Swim(Fig):
    """a swimmer that slowly nears the bank: position and size follow the water plane"""
    def __init__(self, who, x, g, h, psi, plate, g1, bite, **k): super().__init__(who, x, g, h, psi, "swim", dip=.60, bite=bite, **k); self.p0, self.hz, self.g1, self.x0 = (g, h), world12.CAM12[plate.split("@")[0]][0], g1, x
    def draw(self, pen, t, D, key=None):
        u = t / max(D, .1); g = lerp(self.p0[0], self.g1, u * .85); s = (g - self.hz) / max(1, self.p0[0] - self.hz); self.g = g; self.h = self.p0[1] * s; self.x = 960 + (self.x0 - 960) * (1 + .22 * (s - 1)); Fig.draw(self, pen, t, D, key); self.g = self.p0[0]; self.h = self.p0[1]


# ------------------------------------------------------------------ the pyramid of command
PY = [(330, 1), (470, 1), (615, 3), (765, 4), (915, 6), (1070, 9)]
def pyramid(hi=None, at=None):
    def f(pen, t, D):
        for i, (g, n) in enumerate(PY[::-1]):
            lv = 5 - i; hw = 150 + lv * 150; y = g; on = hi is not None and lv in hi and (at is None or t >= lo(at)); c = (222, 186, 110) if on else (214, 198, 164); pen.poly([(960 - hw, y), (960 + hw, y), (960 + hw, y + 150), (960 - hw, y + 150)], fill=shade(c, .86), outline=OUT, w=4); pen.poly([(960 - hw + 34, y - 20), (960 + hw - 34, y - 20), (960 + hw, y), (960 - hw, y)], fill=shade(c, 1.06), outline=OUT, w=3)
            r = random.Random(lv); [pen.line([(x, y + 12 + r.random() * 110), (x + r.uniform(26, 60), y + 12 + r.random() * 0 + 60)], shade(c, .78), 0.1) for x in ()]
            for k in range(int(hw / 60)): x = 960 - hw + 40 + k * 120 + (lv % 2) * 40; pen.line([(x, y + 8), (x, y + 72)], shade(c, .74), 3) if x < 960 + hw - 10 else None
    return f
def pyr_men(levels=range(6), who=None, at=None, look="cam"):
    W_ = who or {0: ["maestre"], 1: ["smayor"], 2: ["capitan", "capitan", "capitan"], 3: ["alferez", "sargento", "tambor", "pifano"], 4: [K12("ar", 60 + i) for i in range(6)], 5: [K12(("pa", "ps", "ar", "mq")[i % 4], 70 + i) for i in range(9)]}; out = []
    for lv in levels:
        g, n = PY[lv]; L_ = W_[lv]; sp = {0: 0, 1: 0, 2: 190, 3: 190, 4: 180, 5: 172}[lv]
        for i, q in enumerate(L_): act = {"tambor": "drum", "pifano": "fife", "maestre": "proud", "smayor": "staff"}.get(q, "idle"); kw = dict(wp=SPFLAG) if q == "alferez" else {}; out.append(Fig(q, 960 + (i - (len(L_) - 1) / 2) * sp, g - 6, 132, 90 + (i - (len(L_) - 1) / 2) * 5, act, look=look, seed=(i * .31 + lv * .17) % 1, **kw, **({"t_in": at[lv]} if at and lv in at else {})))
    return out


def stairs13(n=5, x0=250, g0=1000, dx=360, dy=165, at=None):
    def f(pen, t, D):
        for i in range(n):
            x, y = x0 + i * dx, g0 - i * dy; c = (214, 198, 164); pen.poly([(x - dx / 2, y), (x + dx / 2, y), (x + dx / 2, H + 30), (x - dx / 2, H + 30)], fill=shade(c, .84 + .04 * (i % 2)), outline=OUT, w=4); pen.poly([(x - dx / 2 + 22, y - 18), (x + dx / 2 + 22, y - 18), (x + dx / 2, y), (x - dx / 2, y)], fill=shade(c, 1.07), outline=OUT, w=3)
    return f


# ------------------------------------------------------------------ the squadron seen from a hill
def squadron(cx=960, cy=560, cols=15, rows=8, dx=48, dy=38, pitch=34, psi=90, form=None, march=0.0, shot=True, pk="ps", seed=7, act="idle", key="day", scale=1.0, kp=("pa", "ps"), ks=("ar", "mq"), lead=True, level=False):
    """pikes in the middle (armoured men in the outer ranks), sleeves of shot at the corners and on the flanks.
    form=(t0, t1): the men walk from their companies to their places between the two words"""
    r = random.Random(seed); P = []; w_, d_ = (cols - 1) * dx, (rows - 1) * dy
    for j in range(rows):
        for i in range(cols): edge = j >= rows - 2 or j == 0 or i in (0, cols - 1); P.append((kp[0 if edge else 1], (j * cols + i) % 6, (i - (cols - 1) / 2) * dx, (j - (rows - 1) / 2) * dy, (i * 5 // cols) % 5))
    if shot:
        for sx in (-1, 1):
            for sy in (-1, 1):
                for a in range(4):
                    for b in range(3): P.append((ks[(a + b) % 2] if sy > 0 else ks[0], (a * 3 + b) % 6, sx * (w_ / 2 + 70 + a * dx * .85), sy * (d_ / 2 + 10) + (b - 1) * dy, 5 if sx < 0 else 6))
            for b in range(3): P.append((ks[b % 2], b, sx * (w_ / 2 + 66), (b - 1) * dy * 1.1, 5 if sx < 0 else 6))
    G0 = [(cx - 620 + (c % 4) * 410, cy - 190 + (c // 4) * 430) for c in range(7)]
    def f(pen, t, D):
        u = 1.0 if form is None else prog(t, lo(form[0]), lo(form[1])); men = []; cnt = {}
        for q, (kd, n_, x, y, c) in enumerate(P):
            m = cnt.get(c, 0); cnt[c] = m + 1; tx, ty = cx + x * scale, cy + y * scale + march * t; sx, sy = G0[c][0] + (m % 6 - 2.5) * 44, G0[c][1] + (m // 6 - 1) * 40; v = ease_io(min(1, max(0, u * 1.35 - .35 * ((q * 37 % 100) / 100)))); xx, yy = lerp(sx, tx, v), lerp(sy, ty, v); mv = 0 < v < 1 or march; hh = H12("campo_alto", yy) * scale; hd = psi if v >= 1 or v <= 0 else math.degrees(math.atan2((ty - sy) * 1.6, tx - sx)); kw = dict(pitch=pitch)
            if mv: kw["march"] = "walk"
            men.append((K12(kd, n_), xx, yy, hh, hd, act if not mv else "idle", kw))
        crowd(pen, t, men, key)
    return f


def ghost_castle(cx, cy, w_, d_, at, at2):
    """the squadron compared to a castle: a wall around the pikes, round towers over the sleeves"""
    def f(pen, t, D):
        u, v = ease_io(prog(t, lo(at), lo(at) + .7)), ease_io(prog(t, lo(at2), lo(at2) + .7)); ln = (110, 78, 54)
        if u > 0:
            a = int(150 * u); P = [(cx - w_ / 2, cy - d_ / 2), (cx + w_ / 2, cy - d_ / 2), (cx + w_ / 2, cy + d_ / 2), (cx - w_ / 2, cy + d_ / 2)]
            for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]): pen.line([(x0, y0), (x1, y1)], ln + (a + 60,), 34); pen.line([(x0, y0), (x1, y1)], (222, 204, 166, a + 60), 24)
        for sx in (-1, 1):
            for sy in (-1, 1):
                if v > 0:
                    x, y = cx + sx * (w_ / 2 + 110), cy + sy * (d_ / 2 + 6); R = 128; a = int(130 * v); hh = 120 * v; pen.poly([(x - R, y + 20), (x - R, y + 20 - hh)] + [(x - R * math.cos(q), y + 20 - hh - R * .42 * math.sin(q) * 0) for q in ()] + [(x + R, y + 20 - hh), (x + R, y + 20)], fill=(206, 186, 148, a), outline=ln, w=4); pen.ellipse(x, y + 20, R, R * .40, fill=None, outline=ln, w=4); pen.ellipse(x, y + 20 - hh, R, R * .40, fill=(228, 212, 176, a), outline=ln, w=5)
                    for q in range(10): b = q * math.pi / 5; px, py = x + R * math.cos(b), y + 20 - hh + R * .40 * math.sin(b); pen.poly([(px - 13, py), (px + 13, py), (px + 13, py - 26), (px - 13, py - 26)], fill=(222, 204, 166, min(255, a + 90)), outline=ln, w=3)
    return f


def grid13(cx, cy, cols, rows, gap, gapy, at, dur=1.2, col=RED_, r_=9):
    def f(pen, t, D):
        k = ease_io(prog(t, lo(at), lo(at) + dur)); n = int(cols * rows * k)
        for i in range(n): pen.ellipse(cx + (i % cols - (cols - 1) / 2) * gap, cy + (i // cols - (rows - 1) / 2) * gapy, r_, r_, fill=col, outline=OUT, w=2)
    return f
def dim(x0, y0, x1, y1, s, at, size=38):
    """dimension line with its legend"""
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .5))
        if u <= 0: return
        pen.line([(x0, y0), (lerp(x0, x1, u), lerp(y0, y1, u))], HOT, 6); n = (0, 14) if y0 == y1 else (14, 0); [pen.line([(x - n[0], y - n[1]), (x + n[0], y + n[1])], HOT, 6) for x, y in ((x0, y0), (lerp(x0, x1, u), lerp(y0, y1, u)))]; pen.text(((x0 + x1) / 2 + (0 if y0 == y1 else -22), (y0 + y1) / 2 + (40 if y0 == y1 else 0)), s, F("BOOKOSB.TTF", size), fill=PAPER, alpha=255 * u, anchor="mm" if y0 == y1 else "rm")
    return f


def timeline(y, a, b, marks, at0, at1):
    """marks = [(year, label, word time, up?)]"""
    X_ = lambda yr: 260 + 1400 * (yr - a) / (b - a)
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at0), lo(at1))); pen.line([(260, y), (260 + 1400 * u, y)], OUT, 16); pen.line([(260, y), (260 + 1400 * u, y)], (190, 60, 50), 9)
        for yr, s, at, up in marks:
            k = back_out(prog(t, lo(at), lo(at) + .4))
            if k <= 0: continue
            x = X_(yr); d = -1 if up else 1; pen.ellipse(x, y, 20 * k, 20 * k, fill=GOLD, outline=OUT, w=4); pen.line([(x, y + d * 24), (x, y + d * 80)], OUT, 4); pen.text((x, y + d * 116), str(yr), F("BOOKOSB.TTF", 62), fill=PAPER); pen.text((x, y + d * 178), s, F("BOOKOSI.TTF", 38), fill=(120, 70, 50))
    return f


def tank13(rig, t, psi=60.0, roll=True):
    """a main battle tank of today in the same ink"""
    G = rig3.ground(psi); g_, dk = (104, 110, 82), (72, 78, 58); P = lambda f, l, u: G(f, l, u)
    def blk_(f0, f1, w0, w1, u0, u1, c, sl=0.0, d=None):
        q = [P(f0, -w0, u0), P(f1, -w1, u0), P(f1, w1, u0), P(f0, w0, u0)]; k = [P(f0 + sl, -w0, u1), P(f1 - sl * 1.6, -w1, u1), P(f1 - sl * 1.6, w1, u1), P(f0 + sl, w0, u1)]
        for i in range(4): j = (i + 1) % 4; n = rig3.unit(np_cross(q[j] - q[i], k[i] - q[i])); m = (q[i] + q[j] + k[i] + k[j]) / 4 - (sum(q) + sum(k)) / 8; n = n if float((n * m).sum()) > 0 else -n; (rig.plate([q[i], q[j], k[j], k[i]], c, nrm=n, depth=d) if float((n * rig.view).sum()) > 0 else None)
        rig.plate(k, c, nrm=G.u, depth=None if d is None else d + .001)
    for s in (1, -1):
        side = s * float((G.l * rig.view).sum()) > 0
        if side: rig.plate([P(-1.05, s * .50, .10), P(-.85, s * .50, .0), P(.85, s * .50, .0), P(1.08, s * .50, .16), P(1.05, s * .50, .36), P(-1.05, s * .50, .36)], (52, 50, 46), nrm=G.l * s, depth=.3); rig.begin(.31); [(rig.op_ell(P(-.78 + i * .26, s * .52, .13), rig.h * .085, rig.h * .10, dk, OUT, rig.lw), rig.op_ell(P(-.78 + i * .26, s * .53, .13), rig.h * .03, rig.h * .035, g_, OUT, rig.lw * .7)) for i in range(7)]
    blk_(-1.08, 1.12, .52, .52, .30, .50, g_, .10, .35); blk_(-.62, .52, .40, .34, .50, .76, g_, .06, .45); rig.rod(P(.46, 0, .62), P(1.75, 0, .66), .032, dk, parts=2, bias=.5); rig.rod(P(1.0, 0, .64), P(1.15, 0, .645), .045, g_, bias=.51); [rig.plate([P(a, -.2, .77), P(a + .2, -.2, .77), P(a + .2, .0, .77), P(a, .0, .77)], (84, 70, 52), nrm=G.u, depth=.47) for a in (-.45, .05)]
def np_cross(a, b): import numpy as np_; return np_.cross(a, b)


def coinbag(x, y, s, at, n=1):
    def f(pen, t, D):
        for i in range(n):
            u = back_out(prog(t, lo(at) + i * .18, lo(at) + i * .18 + .4)); xx = x + i * s * 1.5; r_ = s * max(0, u)
            if r_ > 2: pen.poly([(xx - r_ * .62, y), (xx - r_ * .72, y - r_ * .5), (xx - r_ * .28, y - r_ * 1.05), (xx + r_ * .28, y - r_ * 1.05), (xx + r_ * .72, y - r_ * .5), (xx + r_ * .62, y)], fill=(170, 126, 76), outline=OUT, w=5); pen.poly([(xx - r_ * .34, y - r_ * 1.32), (xx + r_ * .34, y - r_ * 1.32), (xx + r_ * .24, y - r_ * 1.05), (xx - r_ * .24, y - r_ * 1.05)], fill=(150, 108, 64), outline=OUT, w=4); pen.line([(xx - r_ * .28, y - r_ * 1.05), (xx + r_ * .28, y - r_ * 1.05)], GOLD, 7)
    return f


def powderhorn(x, y, s):
    def f(pen, t, D): P = [(x - s, y - s * .35), (x - s * .3, y + s * .10), (x + s * .5, y + s * .05), (x + s * 1.1, y - s * .55)]; pen.line(P, OUT, s * .42); pen.line(P, (206, 180, 130), s * .34); pen.ellipse(x - s, y - s * .35, s * .20, s * .24, fill=GOLD, outline=OUT, w=4); pen.line([(x + s * 1.06, y - s * .5), (x + s * 1.25, y - s * .72)], OUT, s * .16)
    return f


def bed13(x, g, h, who, psi=0, blanket=(150, 90, 80), **k):
    """a patient in bed: the frame, the man lying down, the blanket over him"""
    Bd = Prop3(x, g, h, lambda rig, t: (act3.slab(rig, V3(0, 0, 0), 1.16, .26, .46, (124, 86, 56)), act3.slab(rig, V3(0, .26, 0), 1.10, .07, .42, (242, 238, 228)), act3.slab(rig, V3(.47, .33, 0), .20, .05, .34, (250, 248, 240)))); Fg = Fig(who, x - h * .50, g + 1, h, 0, "idle", fall_at=-9, fall_back=False, rise=.30, wp=None, **k); Cv = Prop3(x, g + 2, h, lambda rig, t: act3.slab(rig, V3(-.18, .33, 0), .74, .13, .44, blanket)); return [Bd, Fg, Cv]


def confused(at0, at1, n=26):
    """muzzle flashes and bodies of smoke rolling along a firing line"""
    def f(pen, t, D):
        u = prog(t, lo(at0), lo(at1)); r = random.Random(4)
        for i in range(n): x = r.uniform(-60, W + 60); y = r.uniform(620, 820); s = r.uniform(90, 190); k = min(1, max(0, u * 1.6 - r.random() * .6)); pen.ellipse(x + t * 14, y - t * 8, s * (.5 + .8 * k), s * (.35 + .5 * k), fill=(226, 222, 214, int(150 * k)), outline=None, w=0)
    return f


# =================================================================== v14 DSL additions (spliced after dsl13 by build14.py)
import cast14, world14, roma3
from cast14 import K12
from world14 import at3, RH
fig = Fig
world12.IND.update(world14.IND); world12.IND["estudio14"] = None
def hostx(end, act="talk", size=.80, psi=84, **k): return CU(end, 2026, "host", "estudio14", psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))


class Clip(Fig):
    """a figure cut off below a screen line: behind the stakes of the rampart, inside the ditch, behind the parapet of a tower"""
    def __init__(self, who, x, g, h, psi, act, cy, **k): k.setdefault("nocast", True); super().__init__(who, x, g, h, psi, act, **k); self.cy = cy
    def draw(self, pen, t, D, key=None):
        p2 = Pen(); super().draw(p2, t, D, key); im = p2.img; y = int(max(0, min(im.height, self.cy * SS_))); im.paste((0, 0, 0, 0), (0, y, im.width, im.height)); pen.img.alpha_composite(im)
from ink import SS as SS_


_WL = {"ext_a": 2.4, "ext_b": 2.4, "pext": 2.4, "pext_c": 2.4, "foso": 2.2}
def wall(bg, xs, kind, psi=90, act="idle", start=0, big=1.0, **kw):
    """men on the rampart walk behind the stakes, seen from outside"""
    n = bg.split("@")[0]; dz = _WL[n]; out = []
    for i, x in enumerate(xs): sx, sy, h = at3(n, x, RH, dz - .2); cy = at3(n, x, RH + (.82 if n == "foso" else 1.05), dz - 1.15)[1]; kk = {a: _deal(v, i) for a, v in kw.items()}; kk.setdefault("seed", (i * .37) % 1); out.append(Clip(K12(kind, start + i) if kind in cast12.KERA else kind, sx, sy, h * big, psi[i % len(psi)] if isinstance(psi, list) else psi, act, cy, **kk))
    return out
def walk(bg, xs, kind, psi=270, act="idle", start=0, **kw):
    """men on the walk seen from inside the camp (backs to us)"""
    n = bg.split("@")[0]; z = {"intv": 24, "puerta": 13, "puerta_ab": 13}[n]; out = []
    for i, x in enumerate(xs): sx, sy, h = at3(n, x, RH, z - .3); kk = {a: _deal(v, i) for a, v in kw.items()}; kk.setdefault("seed", (i * .37) % 1); out.append(Fig(K12(kind, start + i), sx, sy, h, psi[i % len(psi)] if isinstance(psi, list) else psi, act, **kk))
    return out
def inditch(xs, kind, act="dump", start=0, psi=270, y=-1.0, z=-3.6, **kw):
    """attackers down in the ditch of the plate foso"""
    out = []
    for i, x in enumerate(xs): sx, sy, h = at3("foso", x, y, z); kk = {a: _deal(v, i) for a, v in kw.items()}; kk.setdefault("seed", (i * .37) % 1); out.append(Clip(K12(kind, start + i), sx, sy, h, psi[i % len(psi)] if isinstance(psi, list) else psi, act[i % len(act)] if isinstance(act, list) else act, at3("foso", x, 0, -5.7)[1] if y < 0 else 2000, **kk))
    return out


def sleeper(x, g, h, who, psi=0, blanket=(130, 84, 62), **k):
    """a man asleep on the ground under his cloak"""
    Fg = Fig(who, x + h * .50 * (1 if psi == 0 else -1), g, h, psi, "idle", fall_at=-9, fall_back=True, rise=.02, **dict(dict(eyes="closed", mouth="line", brow="neutral", dirt=False, wp=None), **k)); Cv = Prop3(x, g + 3, h, lambda rig, t: rig.loft([(V3((.14 if psi == 0 else -.14) + u * (1 if psi == 0 else -1), .035, 0), V3(0, r_ * (1 + .05 * math.sin(t * 1.6 + x)), 0), V3(0, 0, r_ * 1.5)) for u, r_ in ((-.36, .07), (-.30, .105), (-.12, .115), (.08, .098), (.26, .085), (.36, .05))], blanket, n=20, k=3)); return [Fg, Cv]


# ------------------------------------------------------------------ things that fly
def volley14(shots):
    """[(t0, x0, y0, x1, y1, flight, kind)] kind: flecha | antorcha | barro | pilum | piedra; they stick or burn where they land"""
    def f(pen, t, D):
        for k, (t0, x0, y0, x1, y1, fl, kd) in enumerate(shots):
            u = (t - lo(t0)) / fl
            if u < 0: continue
            arc = abs(x1 - x0) * .10 + 190 * fl; pos = lambda q: (lerp(x0, x1, q), lerp(y0, y1, q) - math.sin(math.pi * q) * arc); q = min(1, u); x, y = pos(q); a, b = pos(max(0, q - .03)), pos(min(1, q + .001)); L = max(1, math.hypot(b[0] - a[0], b[1] - a[1])); dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; s = .55 + .45 * (y1 / H)
            if kd in ("flecha", "pilum"):
                ln = (64 if kd == "flecha" else 150) * s; pen.line([(x - dx * ln, y - dy * ln), (x, y)], OUT, 7 * s); pen.line([(x - dx * ln, y - dy * ln), (x, y)], (190, 150, 96), 3.4 * s)
                if kd == "flecha": [pen.line([(x - dx * ln * v_, y - dy * ln * v_), (x - dx * ln * (v_ + .16) + c_ * dy * 7 * s, y - dy * ln * (v_ + .16) - c_ * dx * 7 * s)], (236, 230, 214), 3) for c_ in (1, -1) for v_ in (.76, .88)]
            elif kd == "piedra": pen.ellipse(x, y, 11 * s, 10 * s, fill=(160, 152, 142), outline=OUT, w=3)
            elif kd in ("antorcha", "barro"):
                if u < 1: [pen.ellipse(*pos(max(0, q - j * .022)), (22 - j * 3.4) * s, (22 - j * 3.4) * s, fill=(255, 160 - j * 16, 60, 120 - j * 18), outline=None, w=0) for j in range(1, 6)]
                if kd == "antorcha": pen.line([(x - dx * 44 * s, y - dy * 44 * s), (x, y)], OUT, 10 * s); pen.line([(x - dx * 44 * s, y - dy * 44 * s), (x, y)], (134, 94, 58), 6 * s)
                r_ = (13 + 2 * math.sin(t * 13 + k)) * s; pen.ellipse(x, y, r_ * 2.6, r_ * 2.2, fill=(255, 150, 60, 50), outline=None, w=0); pen.ellipse(x, y, r_, r_, fill=(255, 120, 44), outline=(150, 44, 26) if kd == "barro" else None, w=2 if kd == "barro" else 0); pen.ellipse(x, y, r_ * .5, r_ * .5, fill=(255, 226, 140), outline=None, w=0)
    return f
def rain14(n, t0, t1, box, kinds=("flecha", "flecha", "antorcha"), seed=3, x0=(-100, 500), y0=(120, 320), fl=1.1):
    """n missiles between two word times, landing inside box = (x0, x1, y0, y1)"""
    r = random.Random(seed); return volley14([(Ab(lerp(float(t0), float(t1), (i + r.random()) / n)) if isinstance(t0, Ab) else lerp(t0, t1, (i + r.random()) / n), r.uniform(*x0), r.uniform(*y0), r.uniform(box[0], box[1]), r.uniform(box[2], box[3]), fl * r.uniform(.85, 1.15), kinds[i % len(kinds)]) for i in range(n)])


def torches(pts):
    """torches and fires far away: [(x, y, size)]"""
    def f(pen, t, D):
        for k, (x, y, s) in enumerate(pts): q = 1 + .16 * math.sin(t * 12 + k * 1.7); pen.ellipse(x, y, s * 3.4 * q, s * 2.8 * q, fill=(255, 150, 60, 36), outline=None, w=0); pen.poly([(x - s * .5, y + s * .6), (x - s * .4 * q, y - s * .2), (x + math.sin(t * 9 + k) * s * .2, y - s * 1.3 * q), (x + s * .4 * q, y - s * .2), (x + s * .5, y + s * .6)], fill=(255, 150, 60), outline=None, w=0); pen.ellipse(x, y + s * .1, s * .26, s * .4, fill=(255, 236, 170), outline=None, w=0)
    return f
def farfires(n=30, seed=2, y0=500, y1=600, x0=0, x1=W, s=(3, 7)): r = random.Random(seed); return torches([(r.uniform(x0, x1), (y := r.uniform(y0, y1)), lerp(s[0], s[1], (y - y0) / max(1, y1 - y0))) for _ in range(n)])
def ringfires(name="solo14", R=110, n=40, seed=4): r = random.Random(seed); return torches([(*at3(name, math.cos(a) * R * r.uniform(.96, 1.16), 0, math.sin(a) * R * r.uniform(.96, 1.1))[:2], 7) for a in [2 * math.pi * i / n for i in range(n)]])
def snowfx(n=110, seed=3):
    def f(pen, t, D):
        r = random.Random(seed)
        for _ in range(n): s = r.uniform(2, 6); x = (r.uniform(0, W) + t * 40 * s / 4 + 18 * math.sin(t + s)) % W; y = (r.uniform(0, H) + t * 70 * s / 4) % H; pen.ellipse(x, y, s, s, fill=(246, 248, 250, 210), outline=None, w=0)
    return f
def glow(x, y, r, a=60, col=(255, 160, 70)): return lambda pen, t, D: [pen.ellipse(x, y, r * k * (1 + .03 * math.sin(t * 9)), r * k * .8, fill=col + (int(a * q),), outline=None, w=0) for k, q in [(1 - j * .085, .13) for j in range(11)]]


# ------------------------------------------------------------------ the camp from above
def belt(at, name="aereo", a=.58, b=.97, col=(226, 120, 50)):
    """colours the empty belt between tents and rampart"""
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at) + .6))
        if u <= 0: return
        A = world14.A_; P = lambda k: [at3(name, sx * A * k, 0, sz * A * k)[:2] for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o, i = P(b), P(a); k = int((110 + 26 * math.sin(t * 4)) * u)
        for j in range(4): m = (j + 1) % 4; pen.poly([o[j], o[m], i[m], i[j]], fill=col + (k,), outline=None, w=0)
        for q in (o, i): pen.line(q + [q[0]], (176, 60, 36, int(230 * u)), 6)
    return f
def path14(pts, at, dur=1.0, name="aereo", col=RED_, w_=11):
    """a way through the streets: points on the ground of the model"""
    P = [at3(name, x, 0, z)[:2] for x, z in pts]; return lambda pen, t, D: route(P, 0.0, dur, col, w=w_)(pen, t - lo(at), D) if t >= lo(at) else None
def spots(pts, name="aereo", r=15, col=(255, 206, 96), at=None, step=0.0):
    P = [at3(name, x, y, z)[:2] for x, y, z in pts]
    def f(pen, t, D):
        for i, (x, y) in enumerate(P):
            u = 1.0 if at is None else back_out(prog(t, lo(at) + i * step, lo(at) + i * step + .3))
            if u > .05: q = r * u * (1 + .08 * math.sin(t * 6 + i)); pen.ellipse(x, y, q * 2, q * 2, fill=col + (60,), outline=None, w=0); pen.ellipse(x, y, q, q, fill=col, outline=OUT, w=3)
    return f
def moving(pts, t0, dur, name="aereo", n=1, gap=.08, r=13, col=(255, 206, 96)):
    """dots that travel along a path of the plan (rounds, tablets, men running to their posts)"""
    P = [at3(name, x, 0, z)[:2] for x, z in pts]; L = [0.0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + math.dist(a, b))
    def pos(u):
        s = max(0, min(1, u)) * L[-1]
        for i in range(len(P) - 1):
            if s <= L[i + 1] or i == len(P) - 2: q = (s - L[i]) / max(1e-6, L[i + 1] - L[i]); return lerp(P[i][0], P[i + 1][0], q), lerp(P[i][1], P[i + 1][1], q)
    def f(pen, t, D):
        for j in range(n):
            u = (t - lo(t0)) / dur - j * gap
            if u > 0: x, y = pos(u); pen.ellipse(x, y, r * 2, r * 2, fill=col + (70,), outline=None, w=0); pen.ellipse(x, y, r, r, fill=col, outline=OUT, w=3)
    return f
def atag(x, z, dx, dy, s, at, name="aereo", size=44): p = at3(name, x, 0, z); return call(p[0], p[1], p[0] + dx, p[1] + dy, s, at, size)


# ------------------------------------------------------------------ drawings on parchment
def profile14(dig=None, wall_=None, stakes_=None):
    """section through ditch and rampart, 1 m = 150 px"""
    m = 150; g = 690; X0 = 640
    def f(pen, t, D):
        d = 1.0 if dig is None else ease_io(prog(t, lo(dig), lo(dig) + .9)); w_ = 1.0 if wall_ is None else ease_io(prog(t, lo(wall_), lo(wall_) + .9)); s = 1.0 if stakes_ is None else prog(t, lo(stakes_), lo(stakes_) + .9); E = (176, 138, 94); top = g - 2.0 * m * w_
        pen.poly([(-20, g), (X0, g), (X0 + .9 * m, g + 1.8 * m * d), (X0 + 1.8 * m, g), (W + 20, g), (W + 20, H + 20), (-20, H + 20)], fill=E, outline=OUT, w=6); r = random.Random(3); [pen.ellipse(r.uniform(0, W), r.uniform(g + 300, H), 12, 6, fill=shade(E, r.uniform(.82, .95)), outline=None, w=0) for _ in range(50)]
        if w_ > .02:
            a, b = X0 + 2.2 * m, X0 + 5.6 * m; pen.poly([(a, g), (a + .8 * m, top), (b - 1.2 * m, top), (b, g)], fill=(138, 136, 86), outline=OUT, w=6)
            for k in range(1, 6): y = g - (g - top) * k / 6; q = k / 6; pen.line([(a + .8 * m * q, y), (b - 1.2 * m * q, y)], (108, 106, 66), 3)
        for k in range(int(6 * s)): x = X0 + 3.1 * m + k * 26; pen.poly([(x, top), (x + 22, top), (x + 22, top - 190), (x + 11, top - 222), (x, top - 190)], fill=(150, 108, 68), outline=OUT, w=4)
    return f


def nightdial(at, turn=None, hi=None, hi_at=None):
    """the night cut in four watches"""
    def f(pen, t, D):
        cx, cy, R = 960, 780, 470; u = ease_io(prog(t, lo(at), lo(at) + .9)); cs = [(52, 60, 104), (36, 42, 84), (28, 34, 74), (66, 70, 118)]
        for i in range(4):
            if u * 4 <= i: continue
            v = min(1, u * 4 - i); a0_, a1 = math.pi * (1 - i / 4), math.pi * (1 - (i + v) / 4); P = [(cx, cy)] + [(cx + R * math.cos(lerp(a0_, a1, q / 12)), cy - R * math.sin(lerp(a0_, a1, q / 12))) for q in range(13)]; on = hi is not None and i == hi and t >= lo(hi_at if hi_at is not None else at); pen.poly(P, fill=(206, 130, 60) if on else cs[i], outline=OUT, w=6); a = math.pi * (1 - (i + .5) / 4)
            if v > .8: pen.text((cx + R * .66 * math.cos(a), cy - R * .66 * math.sin(a)), ("I", "II", "III", "IV")[i], F("BOOKOSB.TTF", 92), fill=(246, 234, 200))
        r = random.Random(5); [pen.ellipse(cx + R * q * math.cos(a), cy - R * q * math.sin(a), 4, 4, fill=(250, 240, 200), outline=None, w=0) for q, a in ((r.uniform(.2, .95), r.uniform(.05, 3.09)) for _ in range(40)) if u > .95]
        if turn: v = prog(t, lo(turn[0]), lo(turn[1])); a = math.pi * (1 - v); x, y = cx + (R + 66) * math.cos(a), cy - (R + 66) * math.sin(a); pen.ellipse(x, y, 46, 46, fill=(246, 238, 206), outline=OUT, w=5); pen.ellipse(x + 16, y - 6, 34, 36, fill=(244, 234, 206), outline=None, w=0)
        pen.text((cx - R, cy + 46), "ocaso", F("BOOKOSBI.TTF", 40), fill=PAPER); pen.text((cx + R, cy + 46), "alba", F("BOOKOSBI.TTF", 40), fill=PAPER)
    return f


def tabla14(x, y, s, rows, at, tilt=-.05):
    """the tessera: a wooden tablet with writing"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .4))
        if u < .05: return
        c, n = math.cos(tilt), math.sin(tilt); P = lambda a, b: (x + (a * c - b * n) * s * u, y + (a * n + b * c) * s * u); pen.poly([P(-1, -.72), P(1, -.72), P(1, .72), P(-1, .72)], fill=(196, 150, 96), outline=OUT, w=7); pen.poly([P(-.88, -.60), P(.88, -.60), P(.88, .60), P(-.88, .60)], fill=(222, 182, 124), outline=(140, 98, 60), w=4); [pen.line([P(-.8, v), P(.8, v + .03)], (200, 158, 104), 3) for v in (-.4, -.1, .2, .45)]
        for i, r_ in enumerate(rows): pen.text(P(0, (i - (len(rows) - 1) / 2) * .42), r_, F("BOOKOSB.TTF", s * .30), fill=(80, 46, 34))
    return f


def fichas(n, x, y, gap, at, step=.12, miss=None, miss_at=None, label=True):
    """the tokens laid on the table; one may be missing"""
    def f(pen, t, D):
        for i in range(n):
            u = back_out(prog(t, lo(at) + i * step, lo(at) + i * step + .25)); xx = x + (i - (n - 1) / 2) * gap
            if miss is not None and i == miss and t >= lo(miss_at): q = 1 + .06 * math.sin(t * 7); pen.ellipse(xx, y, 58 * q, 66 * q, fill=None, outline=RED_, w=8); pen.text((xx, y), "?", F("BOOKOSB.TTF", 86), fill=RED_); continue
            if miss is not None and i == miss: continue
            if u > .05: pen.poly([(xx - 44 * u, y - 60 * u), (xx + 44 * u, y - 60 * u), (xx + 44 * u, y + 60 * u), (xx - 44 * u, y + 60 * u)], fill=(206, 162, 106), outline=OUT, w=5); (pen.text((xx, y), ("I", "II", "III", "IV", "V", "VI", "VII", "VIII")[i], F("BOOKOSB.TTF", 44 * u), fill=(80, 46, 34)) if label and u > .3 else None)
    return f


def clepsidra(x, y, s):
    """water clock: an upper jar that empties into a lower one"""
    def f(pen, t, D):
        u = (t / max(D, 1)) * .8 + .1
        for k, (yy, lv) in enumerate(((y - s * 1.1, 1 - u), (y + s * .75, u))):
            pen.poly([(x - s * .6, yy - s * .6), (x + s * .6, yy - s * .6), (x + s * .42, yy + s * .55), (x - s * .42, yy + s * .55)], fill=(206, 150, 100), outline=OUT, w=6); h_ = s * 1.0 * lv; pen.poly([(x - s * .36, yy + s * .45), (x + s * .36, yy + s * .45), (x + s * (.36 + .1 * lv), yy + s * .45 - h_ * .85), (x - s * (.36 + .1 * lv), yy + s * .45 - h_ * .85)], fill=(120, 168, 186), outline=(60, 100, 120), w=3)
        pen.line([(x, y - s * .5), (x, y + s * .6)], (120, 168, 186), 6); [pen.ellipse(x, y - s * .45 + ((t * 1.7 + i / 3) % 1) * s * 1.0, 8, 11, fill=(150, 196, 210), outline=None, w=0) for i in range(3)]
    return f


def carta14(x, y, s, rows, at, font="pala.ttf", tilt=.03):
    """a strip of papyrus with writing"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .45))
        if u < .05: return
        c, n = math.cos(tilt), math.sin(tilt); P = lambda a, b: (x + (a * c - b * n) * s * u, y + (a * n + b * c) * s * u); pen.poly([P(-1.2, -.6), P(1.2, -.6), P(1.2, .6), P(-1.2, .6)], fill=(232, 210, 158), outline=OUT, w=6); [pen.line([P(-1.15, v), P(1.15, v)], (214, 188, 132), 2) for v in [k * .1 - .5 for k in range(11)]]; [pen.line([P(q, -.62), P(q, .62)], (176, 140, 90), 22) for q in (-1.2, 1.2)]
        for i, r_ in enumerate(rows): pen.text(P(0, (i - (len(rows) - 1) / 2) * .40), r_, F(font, s * .27), fill=(70, 42, 34))
    return f


# ------------------------------------------------------------------ engines and frames
def siege14(rig, t, psi=270.0):
    """tower on wheels with hides in front"""
    G = rig3.ground(psi); r = random.Random(3)
    def lev(u0, u1, w0, w1, c):
        q = lambda f, l, u, w_: G(f * w_, l * w_, u)
        for (a, b, n) in (((1, -1), (1, 1), G.f), ((-1, -1), (-1, 1), -G.f), ((-1, 1), (1, 1), G.l), ((-1, -1), (1, -1), -G.l)):
            if float((n * rig.view).sum()) > 0: rig.plate([q(a[0], a[1], u0, w0), q(b[0], b[1], u0, w0), q(b[0], b[1], u1, w1), q(a[0], a[1], u1, w1)], c, nrm=n); [rig.op_line([q(a[0], a[1], lerp(u0, u1, k), lerp(w0, w1, k)), q(b[0], b[1], lerp(u0, u1, k), lerp(w0, w1, k))], (92, 66, 48), rig.lw) for k in (.2, .4, .6, .8)]
        if float((G.u * rig.view).sum()) > 0: rig.plate([q(a, b, u1, w1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (166, 124, 80), nrm=G.u)
    lev(.10, .42, .24, .22, (150, 108, 68)); lev(.42, .72, .21, .19, (162, 118, 74)); lev(.72, .95, .18, .17, (150, 108, 68))
    for s in (1, -1):
        for f_ in (-.16, .16): c = G(f_, s * .25, .07); rig.begin(rig.depth(c) + .02); rig.op_ell(c, rig.h * .07, rig.h * .07, (120, 84, 54), OUT, rig.lw * 1.4); rig.op_ell(c, rig.h * .02, rig.h * .02, (90, 64, 44), OUT, rig.lw)


def gateframe(pen, t, D):
    """looking into the camp from under the gate: posts and lintel in front"""
    c = (126, 88, 56)
    for s in (-1, 1): x = 960 + s * 830; pen.poly([(x - 70, -10), (x + 70, -10), (x + 70, H + 10), (x - 70, H + 10)], fill=c, outline=OUT, w=7); [pen.line([(x + k, 0), (x + k + 6, H)], shade(c, .8), 4) for k in (-34, 4, 38)]
    pen.poly([(-10, -10), (W + 10, -10), (W + 10, 74), (-10, 74)], fill=shade(c, .9), outline=OUT, w=7)


def stuck(x, y, s, at, letter=True):
    """a spear nailed in a beam with a letter tied to its strap"""
    def f(pen, t, D):
        u = prog(t, lo(at) - .25, lo(at));
        if u <= 0: return
        q = math.exp(-max(0, t - lo(at)) * 5) * math.sin((t - lo(at)) * 40) * .05 if t > lo(at) else 0; a = -.50 + q; dx, dy = math.cos(a), math.sin(a); ox, oy = (1 - u) * -900, (1 - u) * 520; p = (x + ox, y + oy); e = (p[0] - dx * s * 3.2, p[1] - dy * s * 3.2); pen.line([e, p], OUT, s * .13); pen.line([e, p], (176, 130, 80), s * .08); m = (p[0] - dx * s * .9, p[1] - dy * s * .9)
        if letter: pen.poly([(m[0] - s * .34, m[1] - s * .05), (m[0] + s * .30, m[1] - s * .16), (m[0] + s * .36, m[1] + s * .16), (m[0] - s * .28, m[1] + s * .26)], fill=(236, 216, 166), outline=OUT, w=5); pen.line([(m[0] - s * .02, m[1] - s * .14), (m[0] + s * .05, m[1] + s * .24)], RED_, s * .05)
    return f


def stepper(items, at, dt=.5):
    """words that appear one after another: [(text, x, y, word time)]"""
    return [lab(x, y, s, w_, 50, box=True) for s, x, y, w_ in items]


def dim14(pen, a=70): pen.poly([(0, 0), (W, 0), (W, H), (0, H)], fill=(16, 20, 44, a), outline=None, w=0)
def dark(a=70): return lambda pen, t, D: dim14(pen, a)


_X13 = X; _mass12 = mass; _fight12 = fight
class mass:
    """as before, but the crowd takes the light of the shot it stands in"""
    def __init__(self, *a, **k): self.a, self.k, self.mode, self.f = list(a), k, None, None
    def __call__(self, pen, t, D):
        if self.f is None:
            if self.mode and "@" not in self.a[3] and not self.k.get("key"): self.a[3] += "@" + self.mode
            self.f = _mass12(*self.a, **self.k)
        return self.f(pen, t, D)
def fight(bg, pairs, k=.95, start=0, es="piq", tr="jan", wes="estoque", wtr=None):
    out = _fight12(bg, pairs, k, start, es, tr, wes)
    for a in out[1::2]: a.kw["wp"] = wtr or wes
    return out
def X(end, yr, bg, acts=(), look=None, gags=(), key=None, **k):
    """actors given in `under` (men on the wall) join the cast in front of nobody: drawn first, with their word times"""
    u = k.get("under") or []; u = list(u) if isinstance(u, (list, tuple)) else [u]; men = [a for a in u if hasattr(a, "draw")]; fn = [a for a in u if not hasattr(a, "draw")]; k["under"] = fn or None; md = bg.split("@")[1] if isinstance(bg, str) and "@" in bg else None
    for q in fn + (list(k["over"]) if isinstance(k.get("over"), (list, tuple)) else []):
        if isinstance(q, mass): q.mode = md
    return _X13(end, yr, bg, men + list(acts), look, gags, key, **k)


# =================================================================== v15 DSL additions (spliced after dsl14 by build15.py)
import cast15, world15, gym15, light15
from cast15 import K12
from act3 import CASTX as CASTX_
from gym15 import pack, post15, horse15, oxen15, goat15
world12.IND.update(world15.IND); world12.IND["estudio15"] = None
def hostx(end, act="talk", size=.80, psi=84, **k): return CU(end, 2026, "host", "estudio15", psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))
def fc(who, x, g, h, psi, act="idle", **k): return Fig(who, x, g, h, psi, act, **dict(dict(look="cam"), **k))


# ------------------------------------------------------------------ depth: a blurred thing near the lens, birds in the sky; dealt out by the shot itself
_NS = {}
def nearp(kind, seed, key="day"):
    def mk():
        f = light15._near(kind, seed); dk = {"night": .42, "bluehour": .52, "storm": .62, "sunset": .74, "dawn": .74, "overcast": .84}.get(key, 1.0); f = f.resize((f.width * SS_, f.height * SS_), Image.BILINEAR)
        if dk < 1: b = f.split(); f = Image.merge("RGBA", [c.point(lambda v: int(v * dk)) for c in b[:3]] + [b[3]])
        bb = f.getbbox(); return f.crop((0, bb[1], f.width, bb[3])), bb[1]
    def d(pen, t, D):
        k = (kind, seed, key)
        if k not in _NS: _NS[k] = mk()
        f, y = _NS[k]; u = t / max(D, .1); x = int((f.width - pen.img.width) * (.2 + .6 * (u if seed % 2 else 1 - u))); pen.img.alpha_composite(f.crop((x, 0, x + pen.img.width, f.height)), (0, y))
    return d
OPEN = {"leon": ("hierba", "lanzas"), "campus": ("hierba", "estacas"), "aldea_n": ("hierba", "rama"), "surcos": ("hierba", "rama"), "camino": ("hierba", "rama"), "rio15": ("rama", "hierba"), "zanja": ("hierba",), "llano14": ("hierba", "rama"), "cerro14": ("hierba",), "leon_in": (), "foro": (), "via": ("lona",), "tienda_rom": (), "inv_gal": ("lanzas",)}
_X14 = X; _n15 = [0]
def X(end, yr, bg, acts=(), look=None, gags=(), key=None, near=True, **k):
    nm = bg if isinstance(bg, str) else ""; base, _, md = nm.partition("@"); wide = (k.get("cam") or ("wide",))[0] in ("wide",); ov = k.get("over") or []; ov = list(ov) if isinstance(ov, (list, tuple)) else [ov]
    hud = [q for q in ov if getattr(q, "hud", False)]; ov = [q for q in ov if not getattr(q, "hud", False)]
    if hud: tp = k.get("top") or []; k["top"] = (list(tp) if isinstance(tp, (list, tuple)) else [tp]) + hud
    if base.startswith("aereo") or base in ("practica", "mini"): k.setdefault("amount", .4)
    if base in OPEN or base in ("ciudad", "leon_hoy", "practica"):
        _n15[0] += 1; n = _n15[0]; L_ = OPEN.get(base, ())
        if near is True and wide and L_ and n % 2 == 0: ov.append(nearp(L_[(n // 2) % len(L_)], n % 5 + 1, md or "day"))
        elif isinstance(near, str): ov.append(nearp(near, n % 5 + 1, md or "day"))
        if near and md in ("morning", "day", "noon", "golden") and n % 3 == 0 and base != "practica": u = k.get("under") or []; k["under"] = (list(u) if isinstance(u, (list, tuple)) else [u]) + [light15.birds(4 + n % 3, n, 120 + (n * 37) % 90)]
    k["over"] = ov or None; return _X14(end, yr, bg, acts, look, gags, key, **k)


class Vault(Fig):
    """runs to the wooden horse, hands on its back, up and astride, then down on the other side. x = horse, side = +1/-1 where he starts"""
    def __init__(self, who, x, g, h, side=1, t0=0.0, per=3.4, seat=.31, **k): super().__init__(who, x, g, h, 180 if side > 0 else 0, "idle", **k); self.hx, self.sd, self.t0, self.per, self.st = x, side, t0, per, seat
    def draw(self, pen, t, D, key=None):
        u = max(0, t - lo(self.t0)) % self.per; sd = self.sd * (1 if int(max(0, t - lo(self.t0)) / self.per) % 2 == 0 else -1); h = self.h; k = self.kw; a, b = seg_(u, 0, .9), seg_(u, .9, 1.5); d = seg_(u, 2.3, 2.9); base = dict(k)
        if u < .9: self.kw = dict(base, R=(.10 + .12 * math.sin(u * 15), -.14, .60), L=(.10 - .12 * math.sin(u * 15), .14, .60), fR=(.16 * math.sin(u * 15), -.05, max(0, .08 * math.cos(u * 15))), fL=(-.16 * math.sin(u * 15), .05, max(0, -.08 * math.cos(u * 15))), lean=14); x = self.hx + sd * h * lerp(1.15, .34, a); lift = 0
        elif u < 1.5: e = ease_io(b); self.kw = dict(base, R=(.24, -.10, .56 - .12 * e), L=(.24, .10, .56 - .12 * e), fist=True, lean=26 - 18 * e, fR=(-.05, -.10 - .10 * e, .10 + .16 * e), fL=(.10 * e, .10 + .10 * e, .10 + .16 * e)); x = self.hx + sd * h * lerp(.34, 0, e); lift = self.st * e + .20 * math.sin(math.pi * e)
        elif u < 2.3: self.kw = dict(base, R=(.16, -.12, .58), L=(.16, .12, .58), fR=(.10, -.22, .10), fL=(.10, .22, .10), lean=2, mouth="smile"); x = self.hx; lift = self.st
        else: e = ease_io(d); self.kw = dict(base, R=(.10, -.22, .70), L=(.10, .22, .70), lean=8, fR=(0, -.10, .10 * (1 - e)), fL=(.04, .10, .10 * (1 - e))); x = self.hx - sd * h * .36 * e; lift = self.st * (1 - e) + .10 * math.sin(math.pi * e)
        self.kw["lift"] = lift; self.x = x; self.psi = 90 if 1.5 <= u < 2.3 else (150 if sd > 0 else 30); Fig.draw(self, pen, t, D, key); self.kw = base
def seg_(t, a, b): return min(1.0, max(0.0, (t - a) / max(1e-6, b - a)))


def posts(pts, hits=None):
    """oak posts as props: [(x, g, h)]"""
    return [Prop3(x, g, h, lambda rig, t, i=i: post15(rig, t, hits)) for i, (x, g, h) in enumerate(pts)]
def drill(pairs, start=0, kind="recp", per=.95, who=None, act="palo", **k):
    """recruits against posts: [(x of the post, g, h, side)]; side +1 = the man stands on the right. Heading three-quarter, never flat profile"""
    out = []
    for i, (x, g, h, sd) in enumerate(pairs): out += [Prop3(x, g - 8, h, lambda rig, t: post15(rig, t))]; w_ = (who or {}).get(i, K12(kind, start + i)); out.append(Fig(w_, x + sd * h * .50, g + 10, h, 146 if sd > 0 else 34, act, **dict(dict(off=i * .31, per=per * (1 + .05 * (i % 3)), wp="madera", sh="mimbre"), **k)))
    return out
def leaps(kind, xs, g0, g1, hz, h, t0s, start=0, who=None, hop=.34, at=.45, dur=.62, **k):
    """men run toward the lens and leap the ditch"""
    out = []
    for i, (x, t_) in enumerate(zip(xs, t0s)): w_ = (who or {}).get(i, K12(kind, start + i)); rt_ = [(x, g0), (960 + (x - 960) * 1.25, g1)]; pc = k.get("pace", 1.0); v_ = .56 / (.42 * .60 / pc); hh = h * CASTX_[w_]["tall"]; tm = lambda g_: next((q * .02 for q in range(600) if along(rt_, hh, v_, hz, q * .02, g0)[1] >= g_), 9.0); T, T1 = t_ + tm(786), t_ + tm(968); out.append(Fig(w_, x, g0, h, 90, "idle", route=rt_, hz=hz, run=True, t0=t_, lift=[(0, 0), (T, 0), (T + (T1 - T) * .42, hop), (T + (T1 - T) * .58, hop), (T1, 0)], **k))
    return out


_vol14 = volley14
def volley14(shots):
    """adds the heavy training javelin: kind "pesada", thick and slow, it stays in the post"""
    hv = [q for q in shots if q[6] == "pesada"]; g_ = _vol14([q for q in shots if q[6] != "pesada"])
    def f(pen, t, D):
        g_(pen, t, D)
        for t0, x0, y0, x1, y1, fl, _ in hv:
            u = (t - lo(t0)) / fl
            if u < 0: continue
            q = min(1, u); pos = lambda v: (lerp(x0, x1, v), lerp(y0, y1, v) - math.sin(math.pi * v) * 90); x, y = pos(q); a, b = pos(max(0, q - .04)); L = max(1, math.hypot(x - a, y - b)); dx, dy = (x - a) / L, (y - b) / L; w_ = math.sin((t - lo(t0) - fl) * 38) * math.exp(-(t - lo(t0) - fl) * 5) * 16 if u > 1 else 0; e = (x - dx * 330, y - dy * 330 + w_); pen.line([e, (x, y)], OUT, 22); pen.line([e, (x, y)], (176, 130, 80), 13)
    return f


# ------------------------------------------------------------------ the thread of the story: four months
def mes(n, x=150, y=92):
    """small calendar, top left: months done, month running"""
    def f(pen, t, D):
        w_, gp = 58, 66
        pen.text((x - 70 + 8, y), "MES", F("BOOKOSB.TTF", 30), fill=PAPER, anchor="lm", stroke=4, stroke_fill=(244, 234, 206))
        for i in range(4):
            xx = x + 46 + i * gp; on = i + 1 == n; dn = i + 1 < n; c = (206, 92, 30) if on else (150, 160, 104) if dn else (244, 234, 208); s = 1 + (.06 * math.sin(t * 4) if on else 0); r_ = w_ / 2 * s; pen.poly([(xx - r_, y - r_), (xx + r_, y - r_), (xx + r_, y + r_), (xx - r_, y + r_)], fill=c, outline=OUT, w=4); pen.text((xx, y + 1), str(i + 1), F("BOOKOSB.TTF", 34), fill=(250, 244, 226) if on or dn else PAPER)
    f.hud = True; return f


# ------------------------------------------------------------------ drawings on parchment
def forearm(at, n=9, dur=2.0):
    """the mark pricked in the skin, dot by dot"""
    D_ = [(-60, -40), (-42, -10), (-24, 20), (-6, -10), (12, -40), (52, -40), (52, -15), (52, 10), (52, 34), (88, -40), (88, -15), (88, 10), (88, 34)]
    def f(pen, t, D):
        sk, dk = (226, 178, 134), (186, 136, 98); pen.poly([(-40, 690), (500, 560), (1060, 470), (1400, 440), (1430, 600), (1080, 690), (520, 800), (-40, 960)], fill=sk, outline=OUT, w=8); pen.poly([(-40, 850), (520, 735), (1080, 640), (1425, 570), (1430, 600), (1080, 690), (520, 800), (-40, 960)], fill=dk, outline=None, w=0)
        pen.poly([(1395, 436), (1560, 400), (1700, 430), (1740, 500), (1690, 590), (1560, 640), (1428, 606)], fill=sk, outline=OUT, w=8); [pen.line([(1660 + i * 8, 440 + i * 46), (1560, 452 + i * 44)], (150, 100, 76), 6) for i in range(4)]
        u = prog(t, lo(at), lo(at) + dur); k = int(len(D_) * u + .001); ox, oy = 820, 620
        for i, (a, b) in enumerate(D_[:k]): x, y = ox + a * 2.1 - b * .25, oy + b * 2.1 - a * .30; pen.ellipse(x, y, 15, 15, fill=(196, 104, 88), outline=None, w=0); pen.ellipse(x, y, 8, 8, fill=(44, 54, 80), outline=None, w=0)
        if 0 < u < 1: a, b = D_[min(k, len(D_) - 1)]; x, y = ox + a * 2.1 - b * .25, oy + b * 2.1 - a * .30 - 10 * abs(math.sin(t * 22)); pen.line([(x + 190, y - 330), (x, y)], OUT, 22); pen.line([(x + 190, y - 330), (x + 60, y - 104)], (150, 108, 66), 15); pen.line([(x + 60, y - 104), (x, y)], (176, 182, 192), 9)
    return f


def hands15(at):
    """two open hands seen from above, hard skin"""
    def hand(pen, x, sd, s):
        sk, dk = (214, 160, 116), (176, 122, 86); P = lambda a, b: (x + sd * a * s, 560 + b * s); pen.poly([P(-70, 420), P(-60, 170), P(-96, 60), P(-84, -70), P(80, -80), P(96, 60), P(60, 180), P(66, 420)], fill=sk, outline=OUT, w=8)
        for i, (a, l_) in enumerate(((-66, 190), (-24, 230), (20, 216), (62, 170))): pen.line([P(a, -60), P(a * 1.18, -60 - l_)], OUT, 48 * s); pen.line([P(a, -50), P(a * 1.18, -60 - l_)], sk, 36 * s); pen.ellipse(*P(a * 1.02, -62), 17 * s, 13 * s, fill=(232, 190, 140), outline=dk, w=4); pen.line([P(a * 1.1 - 12, -60 - l_ * .5), P(a * 1.1 + 12, -60 - l_ * .5)], dk, 4)
        pen.line([P(-80, 60), P(-190, -60)], OUT, 56 * s); pen.line([P(-74, 66), P(-188, -56)], sk, 44 * s); [pen.line([P(a, b), P(c, d)], dk, 6) for a, b, c, d in ((-60, 10, 76, -8), (-56, 60, 70, 40), (-30, -30, -44, 130))]; [pen.ellipse(*P(a, b), 9 * s, 6 * s, fill=(150, 100, 70), outline=None, w=0) for a, b in ((-10, 90), (34, 70), (10, 130))]
    def f(pen, t, D): e = ease_out(prog(t, lo(at) - .25, lo(at) + .35)); hand(pen, 960 - 270, -1, 1.15 * (.7 + .3 * e)); hand(pen, 960 + 270, 1, 1.15 * (.7 + .3 * e))
    return f


def bones(x, g, h, at, s="≈ 168 cm"):
    """an adult skeleton standing beside the measure"""
    def f(pen, t, D):
        c, u = (240, 232, 210), ease_out(prog(t, 0, .6)); P = lambda a, b: (x + a * h, g - b * h * (.9 + .1 * u)); L = lambda a, b, w_: (pen.line([P(*a), P(*b)], OUT, w_ * h + 7), pen.line([P(*a), P(*b)], c, w_ * h))
        for sg in (-1, 1): L((sg * .055, .50), (sg * .060, .27), .022); L((sg * .060, .26), (sg * .055, .04), .018); L((sg * .05, .025), (sg * .10, .02), .016); L((sg * .115, .80), (sg * .15, .62), .016); L((sg * .15, .61), (sg * .145, .45), .013); L((sg * .145, .44), (sg * .15, .39), .02); L((0, .815), (sg * .115, .805), .014)
        L((0, .84), (0, .52), .020); [L((-.075 + abs(i) * .004, .775 - i * .032), (.075 - abs(i) * .004, .775 - i * .032), .009) for i in range(6)]; pen.poly([P(-.085, .55), P(.085, .55), P(.06, .48), (P(0, .50)), P(-.06, .48)], fill=c, outline=OUT, w=4); pen.ellipse(*P(0, .925), .055 * h, .068 * h, fill=c, outline=OUT, w=5); [pen.ellipse(*P(sg * .021, .93), .014 * h, .017 * h, fill=(70, 56, 50), outline=None, w=0) for sg in (-1, 1)]; pen.line([P(-.02, .877), P(.02, .877)], OUT, 4)
    d = dim(x + h * .30, g, x + h * .30, g - h, "", at); return lambda pen, t, D: (f(pen, t, D), d(pen, t, D), lab(x + h * .30 + 210, g - h * .5, s, at, 66, RED_, box=True)(pen, t, D))


def dayhours(at, at2):
    """twelve hours from dawn to dusk: longer in summer"""
    def arc(pen, cx, cy, R, u, title, mins, hot):
        n = 12
        for i in range(n):
            if u * n <= i: break
            a0_, a1 = math.pi * (1 - i / n), math.pi * (1 - (i + 1) / n); pen.poly([(cx, cy)] + [(cx + R * math.cos(lerp(a0_, a1, q / 4)), cy - R * math.sin(lerp(a0_, a1, q / 4))) for q in range(5)], fill=((244, 206, 110), (234, 184, 84))[i % 2] if hot else ((206, 216, 222), (180, 196, 208))[i % 2], outline=OUT, w=4)
        a = math.pi * (1 - u); pen.ellipse(cx + (R + 44) * math.cos(a), cy - (R + 44) * math.sin(a), 30, 30, fill=(250, 214, 110), outline=OUT, w=4); pen.text((cx, cy + 46), title, F("BOOKOSB.TTF", 46), fill=PAPER); pen.text((cx, cy + 104), mins, F("BOOKOSBI.TTF", 40), fill=RED_ if hot else (80, 90, 110))
    def f(pen, t, D):
        arc(pen, 590, 690, 400, ease_io(prog(t, lo(at), lo(at) + 1.6)), "verano", "1 hora ≈ 75 min", True); u = ease_io(prog(t, lo(at2), lo(at2) + 1.0))
        if u > 0: arc(pen, 1420, 690, 260, u, "invierno", "1 hora ≈ 45 min", False)
    return f


def milla(rows, x0=300, x1=1620, y=400, gap=250, vmax=24):
    """marches as bars: [(miles, km, label, word time)]"""
    def f(pen, t, D):
        for i, (mi, km, s, at) in enumerate(rows):
            u = ease_io(prog(t, lo(at), lo(at) + 1.0)); yy = y + i * gap; X1 = lerp(x0, x0 + (x1 - x0) * mi / vmax, u)
            if u <= 0: continue
            pen.line([(x0, yy), (X1, yy)], OUT, 46); pen.line([(x0, yy), (X1, yy)], (206, 186, 140), 34); [pen.line([(x0 + (x1 - x0) * k / vmax, yy - 24), (x0 + (x1 - x0) * k / vmax, yy + 24)], (120, 90, 60), 4) for k in range(1, int(mi * u) + 1)]; pen.text((x0, yy - 66), s, F("BOOKOSB.TTF", 46), fill=PAPER, anchor="lm"); pen.text((x0, yy + 70), f"{int(round(mi * u))} millas en 5 horas  ≈  {km * u:.0f} km", F("BOOKOSBI.TTF", 46), fill=RED_, anchor="lm")
    return f


def icon(pen, kind, x, y, s):
    W_, ST, LE = (150, 108, 66), (176, 182, 192), (134, 86, 56); P = lambda *q: [(x + a * s, y + b * s) for a, b in q]; st = lambda a, b, w_, c: (pen.line(P(a, b), OUT, w_ * s + 8), pen.line(P(a, b), c, w_ * s))
    if kind == "sierra": st((-.9, .35), (-.5, -.35), .13, W_); st((.9, .35), (.5, -.35), .13, W_); st((-.5, -.35), (.5, -.35), .06, LE); pen.poly(P((-.86, .22), (.86, .22)) + P(*[(.86 - i * .1075, .42 if i % 2 == 0 else .32) for i in range(17)]), fill=ST, outline=OUT, w=4)
    elif kind == "cesta": pen.poly(P((-.7, -.2), (.7, -.2), (.5, .6), (-.5, .6)), fill=(206, 168, 104), outline=OUT, w=6); [pen.line(P((-.66 + k * .05, -.2 + k * .2), (.66 - k * .05, -.2 + k * .2)), (150, 106, 60), 5) for k in range(1, 4)]; [pen.line(P((a, -.2), (a * .72, .6)), (150, 106, 60), 5) for a in (-.45, -.15, .15, .45)]; pen.line(P((-.6, -.2), (-.4, -.75), (.4, -.75), (.6, -.2)), OUT, .12 * s); pen.line(P((-.6, -.2), (-.4, -.75), (.4, -.75), (.6, -.2)), (176, 130, 80), .07 * s)
    elif kind == "pico": st((-.1, .85), (.1, -.5), .12, W_); pen.poly(P((-.85, -.15), (-.5, -.55), (0, -.68), (.55, -.60), (.80, -.35), (.5, -.42), (0, -.46), (-.45, -.36)), fill=ST, outline=OUT, w=5)
    elif kind == "hacha": st((-.1, .85), (.05, -.6), .12, W_); pen.poly(P((.0, -.62), (.55, -.80), (.70, -.35), (.50, -.05), (.06, -.30)), fill=ST, outline=OUT, w=5)
    elif kind == "correa": pts = P(*[(math.cos(a) * (.2 + a * .085), math.sin(a) * (.2 + a * .085)) for a in [i * .35 for i in range(22)]]); pen.line(pts, OUT, .17 * s); pen.line(pts, LE, .11 * s)
    elif kind == "gancho": pts = P((0, -.8), (0, .1), (.06, .42), (.34, .50), (.52, .28), (.50, .02)); pen.line(pts, OUT, .18 * s); pen.line(pts, ST, .12 * s); pen.ellipse(x, y - .84 * s, .14 * s, .14 * s, fill=None, outline=OUT, w=8)
    elif kind == "comida": pen.poly(P((-.6, .6), (-.7, 0), (-.28, -.42), (.1, -.42), (.46, 0), (.40, .6)), fill=(196, 164, 110), outline=OUT, w=6); pen.line(P((-.30, -.40), (.12, -.40)), LE, .10 * s); pen.ellipse(x + .52 * s, y + .42 * s, .34 * s, .22 * s, fill=(214, 156, 86), outline=OUT, w=5); pen.line(P((.36, .36), (.50, .50)), (150, 100, 60), 5); pen.line(P((.52, .32), (.66, .46)), (150, 100, 60), 5)
    elif kind == "lanza": st((-.75, .75), (.45, -.45), .07, W_); pen.poly(P((.85, -.85), (.40, -.60), (.60, -.40)), fill=ST, outline=OUT, w=5)
    elif kind == "corona":   # Roman mural crown: a gold band with battlements
        G_ = (222, 176, 62); top = []
        for i in range(7): a = -.86 + i * .262; top += [(a, -.06), (a, -.42), (a + .15, -.42), (a + .15, -.06)]
        pen.poly(P((-.86, .42), *top, (.86, -.06), (.80, .42), (-.80, .42)), fill=G_, outline=OUT, w=6); pen.line(P((-.84, .06), (.84, .06)), (150, 108, 34), 5); pen.line(P((-.81, .30), (.81, .30)), (150, 108, 34), 5); [pen.poly(P((a - .07, .28), (a - .07, .16), (a, .10), (a + .07, .16), (a + .07, .28)), fill=(150, 108, 34), outline=None, w=0) for a in (-.5, 0, .5)]
    elif kind == "espada": st((-.1, .1), (.8, -.8), .16, ST); st((-.35, .0), (.0, .35), .12, (206, 186, 150)); st((-.22, .22), (-.6, .6), .12, W_)
    elif kind == "tunica": pen.poly(P((-.35, -.6), (.35, -.6), (.85, -.25), (.62, .08), (.42, -.08), (.5, .75), (-.5, .75), (-.42, -.08), (-.62, .08), (-.85, -.25)), fill=(206, 188, 150), outline=OUT, w=6)
    elif kind == "pan": pen.ellipse(x, y, .7 * s, .5 * s, fill=(214, 156, 86), outline=OUT, w=6); [pen.line(P((0, 0), (math.cos(a) * .62, math.sin(a) * .44)), (160, 106, 60), 6) for a in [i * math.pi / 4 for i in range(8)]]
def icons15(rows, size=110):
    """things that appear at their word: [(kind, x, y, label, word time)]"""
    def f(pen, t, D):
        for kd, x, y, s, at in rows:
            u = back_out(prog(t, lo(at) - .1, lo(at) + .28))
            if u > .05: (pen.ellipse(x, y + size * .95, size * .8 * u, size * .13 * u, fill=(120, 94, 66, 70), outline=None, w=0) if s else None); icon(pen, kd, x, y - 10 * (1 - u), size * u); (pen.text((x, y + size * 1.38), s, F("BOOKOSB.TTF", 40), fill=PAPER, alpha=255 * min(1, u)) if s else None)
    return f


def stab_cm(at, at2):
    """the point goes two inches into a stuffed leather target"""
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at) + .35)); x = 1000; pen.poly([(x, 170), (x + 560, 170), (x + 560, 900), (x, 900)], fill=(176, 126, 78), outline=OUT, w=8); pen.poly([(x, 170), (x + 46, 170), (x + 46, 900), (x, 900)], fill=(134, 86, 56), outline=OUT, w=6); r = random.Random(4); [pen.line([(a := x + r.uniform(70, 540), b := r.uniform(190, 880)), (a + r.uniform(-30, 30), b + r.uniform(-24, 24))], (222, 186, 112), 5) for _ in range(90)]
        tip = lerp(x - 190, x + 190, u); pen.poly([(tip - 800, 462), (tip - 170, 462), (tip, 530), (tip - 170, 598), (tip - 800, 598)], fill=(186, 192, 202), outline=OUT, w=7); pen.line([(tip - 790, 530), (tip - 60, 530)], (140, 146, 158), 6); pen.poly([(x, 440), (x + 46, 440), (x + 46, 478), (x, 478)], fill=(134, 86, 56), outline=None, w=0)
        dim(x, 360, x + 190, 360, "", at2)(pen, t, D); lab(x + 95, 286, "5 cm", at2, 78, RED_, box=True)(pen, t, D)
    return f


def lots(n, hi, at, at2, cx=960, cy=480, cols=10, gap=120):
    """decimation: men in a row, the lot falls on one of every ten"""
    def f(pen, t, D):
        for i in range(n):
            u = back_out(prog(t, lo(at) + i * .03, lo(at) + i * .03 + .25)); x, y = cx + (i % cols - (cols - 1) / 2) * gap, cy + (i // cols - (math.ceil(n / cols) - 1) / 2) * gap * 1.5; on = i in hi and t >= lo(at2); c = RED_ if on else (150, 130, 100); r_ = 24 * u
            if u > .05: pen.ellipse(x, y - 52, r_, r_, fill=c, outline=OUT, w=4); pen.poly([(x - 34 * u, y + 60), (x + 34 * u, y + 60), (x + 24 * u, y - 24), (x - 24 * u, y - 24)], fill=c, outline=OUT, w=4)
            if on: q = 1 + .05 * math.sin(t * 7); pen.ellipse(x, y, 62 * q, 92 * q, fill=None, outline=RED_, w=8)
    return f


def coins(x, y, n, at, r_=40, step=.15, label=None, off=None, gapx=1.35):
    """obols on the table; off = [(index, word time)] the ones deducted"""
    def f(pen, t, D):
        for i in range(n):
            u = back_out(prog(t, lo(at) + i * step, lo(at) + i * step + .25)); g_ = next((prog(t, lo(a), lo(a) + .4) for j, a in (off or []) if j == i), 0)
            if u * (1 - g_) > .05: xx, yy = x + i * r_ * 2 * gapx, y - 160 * g_; q = r_ * u * (1 - g_); pen.ellipse(xx + 4, yy + 6, q, q, fill=(90, 70, 50), outline=None, w=0); pen.ellipse(xx, yy, q, q, fill=(206, 208, 214), outline=OUT, w=5); pen.ellipse(xx, yy, q * .72, q * .72, fill=None, outline=(140, 144, 154), w=4); pen.text((xx, yy), "O", F("BOOKOSB.TTF", max(8, q * .8)), fill=(110, 114, 126))
    return f


def meses15(at, step=.32, x=960, y=500, s=1.0):
    """four calendar leaves"""
    def f(pen, t, D):
        for i in range(4):
            u = back_out(prog(t, lo(at) + i * step, lo(at) + i * step + .3)); xx = x + (i - 1.5) * 330 * s; w_, h_ = 136 * s * u, 160 * s * u
            if u > .05: pen.poly([(xx - w_ + 10, y - h_ + 12), (xx + w_ + 10, y - h_ + 12), (xx + w_ + 10, y + h_ + 12), (xx - w_ + 10, y + h_ + 12)], fill=(170, 146, 108), outline=None, w=0); pen.poly([(xx - w_, y - h_), (xx + w_, y - h_), (xx + w_, y + h_), (xx - w_, y + h_)], fill=(250, 242, 220), outline=OUT, w=6); pen.poly([(xx - w_, y - h_), (xx + w_, y - h_), (xx + w_, y - h_ * .55), (xx - w_, y - h_ * .55)], fill=(176, 44, 40), outline=OUT, w=5); pen.text((xx, y - h_ * .77), "MES", F("BOOKOSB.TTF", max(6, 40 * s * u)), fill=(250, 240, 216)); pen.text((xx, y + h_ * .18), str(i + 1), F("BOOKOSB.TTF", max(6, 150 * s * u)), fill=PAPER)
    return f


def chirho(x, y, s):
    """the Christian emperor's sign"""
    def f(pen, t, D):
        for c, w_ in ((OUT, .20), ((226, 184, 84), .13)): pen.line([(x - s * .62, y - s * .62), (x + s * .62, y + s * .62)], c, s * w_); pen.line([(x + s * .62, y - s * .62), (x - s * .62, y + s * .62)], c, s * w_); pen.line([(x, y - s), (x, y + s)], c, s * w_); pen.line([(x + s * .30 * math.sin(a) + (0 if a < 3.2 else 0), y - s * .72 - s * .28 * math.cos(a)) for a in [i * math.pi / 8 for i in range(9)]], c, s * w_)
        pen.ellipse(x, y, s * 1.22, s * 1.22, fill=None, outline=OUT, w=s * .12); pen.ellipse(x, y, s * 1.22, s * 1.22, fill=None, outline=(226, 184, 84), w=s * .06)
    return f


def growring(x, y, at, dur=1.6, R=900, col=(176, 40, 36)): return lambda pen, t, D: [pen.ellipse(x, y, R * u, R * .62 * u, fill=None, outline=col + (int(200 * (1 - u)),), w=8) for u in [((t - lo(at)) / dur + k / 3) % 1 for k in range(3)] if t > lo(at) and u > .02]


# =================================================================== v16 DSL additions (spliced after dsl15 by build16.py)
import cast16, world16, gym16, humo16
from cast16 import K12
from gym16 import Barco, cross16, press16, stall16
from act3 import slab
world12.IND.update(world16.IND); world12.IND["estudio16"] = None
DUTCH = ("flag", ((240, 236, 226), "tri", None)); ESP = SPFLAG
def hostx(end, act="talk", size=.80, psi=84, **k): return CU(end, 2026, "host", "estudio16", psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))
OPEN.update({"jemgum": ("hierba", "lanzas"), "mook": ("hierba", "rama"), "llano": ("hierba", "rama"), "llano_it": ("hierba", "rama"), "llano_fl": ("hierba", "lanzas"), "rocroi13": ("hierba", "lanzas"), "dunas16": ("hierba",), "pueblo": ("rama",), "campamento13": ("hierba", "lona"), "elba": ("hierba",), "orilla": ("hierba",), "amberes": (), "empel": (), "parque16": ()})
MIR = {"hielo": (.60, (186, 206, 224)), "empel_h": (.18, (200, 214, 226))}
_X15 = X
def X(end, yr, bg, acts=(), look=None, gags=(), key=None, near=True, **k):
    """reflections on the ice; every shot sets them or switches them off"""
    nm = (bg if isinstance(bg, str) else getattr(bg, "kind", "")).split("@")[0]; m = MIR.get(nm); u = k.get("under") or []; u = list(u) if isinstance(u, (list, tuple)) else [u]
    def on(pen, t, D): rig3.MIRROR[0] = m
    if isinstance(bg, tuple): ov = k.get("over") or []; k["over"] = [q for q in (ov if isinstance(ov, (list, tuple)) else [ov]) if not getattr(q, "hud", False)] or None      # no seals on maps: they zoom with them
    if nm == "campo_alto" and (k.get("cam") or ("", 1))[1] is None: k["cam"] = C("wide", "push", None, (.5, .5)); k["amount"] = .45      # seen from the air nothing may stand still
    k["under"] = [on] + u; sh = _X15(end, yr, bg, acts, look, gags, key, near=near, **k)
    if isinstance(bg, tuple) and sh is not None: sh._moved = True      # cards and dates of a map stand still on the screen; what belongs to a place goes in `over`
    return sh


# ------------------------------------------------------------------ smoke, mist, light
def smoke(specs, alpha=120, col=(206, 200, 194), t0=None):
    """columns rising from burning or battered places: [(x, y, size)]"""
    def f(pen, t, D):
        gk = 1.0 if t0 is None else min(1.0, max(0.0, (t - lo(t0)) * 1.5))
        if gk <= 0: return
        for k, (x, y, s) in enumerate(specs):
            for i in range(9): u = ((t * .085 + i / 9 + k * .13) % 1); humo16.puff(pen, x + s * (1.0 * u + .16 * math.sin(i * 2 + t * .5)) * 1.2, y - s * 3.2 * u, s * (.26 + .78 * u), min(245, alpha * 1.7) * gk * (1 - u) ** .8 * min(1, u * 6), col=col, i=i + k * 3, dark=.62)
    return f
def humo(t0=0.0, n=16, y=(560, 860), a=150, col=(222, 220, 214), seed=4, v=22, R=(110, 230), dur=.8):
    """powder smoke lying over a field; grows from t0"""
    def f(pen, t, D):
        g_ = min(1.0, max(0.0, (t - lo(t0)) / dur)) if t0 else 1.0; r = random.Random(seed)
        if g_ <= 0: return
        for i in range(n): x = (r.uniform(-200, W + 200) + t * v * r.uniform(.6, 1.4)) % (W + 500) - 250; yy = r.uniform(*y); humo16.puff(pen, x, yy - 10 * t, r.uniform(*R) * (.6 + .4 * g_), a * g_ * r.uniform(.6, 1), col=col, i=i, squash=.55)
    return f
def niebla(n=12, y=(430, 1000), a=120, seed=3, thin=None, col=(234, 238, 238)):
    """mist in soft banks; thin = (t0, t1) it opens"""
    def f(pen, t, D):
        k = 1.0 if thin is None else 1 - .8 * ease_io(prog(t, lo(thin[0]), lo(thin[1]))); r = random.Random(seed)
        for i in range(n): u = (i + .5) / n; x = (r.uniform(0, W + 900) + t * r.uniform(12, 30)) % (W + 1300) - 650; humo16.puff(pen, x, lerp(y[0], y[1], u), r.uniform(330, 560), a * k * r.uniform(.6, 1), col=col, i=i, squash=.26, dark=.94)
    return f
def incendio(specs, t0=None):
    """fire with light on the walls: [(x, y, size)]"""
    fl = fire(specs)
    def f(pen, t, D):
        if t0 is not None and t < lo(t0): return
        for k, (x, y, s) in enumerate(specs): humo16.glow(pen, x, y - s * .5, s * (3.4 + .3 * math.sin(t * 9 + k)), 150, (255, 140, 56))
        fl(pen, t, D); smoke([(x, y - s, s * 1.15) for x, y, s in specs], 130, (96, 84, 84))(pen, t, D)
        r = random.Random(5)
        for i in range(24): x, y, s = specs[i % len(specs)]; u = (t * r.uniform(.25, .5) + r.random()) % 1; pen.ellipse(x + r.uniform(-1, 1) * s * 1.4 + 40 * u * math.sin(t + i), y - s * 4 * u, 3.4 * (1 - u) + 1, 3.4 * (1 - u) + 1, fill=(255, 190, 90, int(230 * (1 - u))), outline=None, w=0)
    return f
def aliento(pts):
    """breath in the frost: [(x, y of the mouth, size)]"""
    def f(pen, t, D):
        for i, (x, y, s) in enumerate(pts):
            u = ((t + i * .7) % 2.3) / 1.5
            if u < 1: humo16.puff(pen, x + s * .9 * u, y - s * .3 * u, s * (.25 + .7 * u), 130 * (1 - u), col=(240, 244, 248), i=i, dark=.95)
    return f
def fundido(name, at, dur=1.6):
    """the place changes into another one under the actors (water into ice)"""
    c = []
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at) + dur))
        if u <= 0: return
        im = BG[name](t).convert("RGB").resize(pen.img.size, Image.BILINEAR).convert("RGBA"); im.putalpha(int(255 * u)); pen.img.alpha_composite(im)
    return f


# ------------------------------------------------------------------ the thread of the story: six reasons
ICO = {1: "contrato", 2: "armas", 3: "laurel", 4: "honor", 5: "motin", 6: "europa"}
def rico(pen, kind, x, y, s, c=(52, 36, 30)):
    P = lambda *q: [(x + a * s, y + b * s) for a, b in q]; L = lambda q, w_: pen.line(P(*q), c, max(2, w_ * s))
    if kind == "contrato": pen.poly(P((-.5, -.6), (.42, -.6), (.42, .55), (-.5, .55)), fill=(246, 238, 214), outline=c, w=max(2, .07 * s)); [L(((-.36, b), (.26, b)), .06) for b in (-.38, -.18, .02)]; pen.ellipse(x + .22 * s, y + .34 * s, .17 * s, .17 * s, fill=(176, 40, 36), outline=c, w=max(1.5, .05 * s))
    elif kind == "armas": L(((-.62, .62), (.56, -.56)), .10); pen.poly(P((.78, -.78), (.50, -.62), (.62, -.50)), fill=(176, 182, 192), outline=c, w=max(1.5, .05 * s)); L(((.62, .62), (.10, .10)), .20); L(((.10, .10), (-.62, -.62)), .11)
    elif kind == "laurel":
        for sg in (-1, 1): pts = [(sg * .55 * math.sin(a), .58 * math.cos(a) * 1.0) for a in [i * .30 + .15 for i in range(9)]]; L(pts, .06); [pen.ellipse(x + a * s * 1.10, y + b * s * 1.05, .15 * s, .085 * s, fill=(110, 130, 66), outline=c, w=max(1, .035 * s)) for a, b in pts]
    elif kind == "honor": pen.poly(P((-.5, -.6), (.5, -.6), (.5, .1), (0, .7), (-.5, .1)), fill=(240, 234, 220), outline=c, w=max(2, .07 * s)); [pen.line(P(*q), (176, 40, 36), .16 * s) for q in (((-.32, -.42), (.30, .24)), ((.32, -.42), (-.30, .24)))]
    elif kind == "motin": pen.ellipse(x - .1 * s, y + .14 * s, .46 * s, .46 * s, fill=(222, 180, 80), outline=c, w=max(2, .07 * s)); pen.text((x - .1 * s, y + .15 * s), "E", F("BOOKOSB.TTF", max(8, .55 * s)), fill=c); pen.poly(P((.20, -.10), (.12, -.40), (.34, -.78), (.40, -.48), (.58, -.62), (.62, -.28), (.46, -.06)), fill=(226, 96, 40), outline=c, w=max(1.5, .05 * s))
    elif kind == "europa": pen.ellipse(x, y, .62 * s, .62 * s, fill=(110, 150, 168), outline=c, w=max(2, .07 * s)); pen.poly(P((-.42, -.1), (-.2, -.44), (.12, -.40), (.36, -.16), (.16, .06), (.30, .34), (.02, .24), (-.10, .46), (-.24, .14)), fill=(222, 202, 150), outline=c, w=max(1.5, .04 * s)); [pen.ellipse(x + a * s, y + b * s, .06 * s, .06 * s, fill=(176, 40, 36), outline=None, w=0) for a, b in ((-.24, -.16), (.06, -.22), (.10, .20), (-.08, .02))]
def razon(n, x=96, y=92):
    """six small seals, top left: reasons told, reason running"""
    def f(pen, t, D):
        for i in range(6):
            on, dn = i + 1 == n, i + 1 < n; xx = x + i * 66 + (6 if i + 1 > n else 0); r_ = 27 * (1.18 + .05 * math.sin(t * 4) if on else 1); pen.ellipse(xx + 2, y + 4, r_, r_, fill=(40, 30, 26, 90), outline=None, w=0); pen.ellipse(xx, y, r_, r_, fill=(176, 40, 36) if on else (214, 176, 90) if dn else (244, 234, 208), outline=OUT, w=4); pen.text((xx, y + 1), str(i + 1), F("BOOKOSB.TTF", 34 if on else 28), fill=(252, 244, 226) if on else PAPER)
    f.hud = True; return f
def carta(n, title, at, out=2.6, y=890):
    """the reason is announced: a sealed ribbon unrolls over the picture"""
    fnt = F("BOOKOSB.TTF", 78)
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at) - .15, lo(at) + .45)); v = ease_io(prog(t, lo(at) + out, lo(at) + out + .4)) if out else 0; u *= 1 - v
        if u <= .02: return
        w_ = (fnt.getlength(title) / 2 + 170) * u; x0 = 960 - w_ + 40; pen.poly([(960 - w_ - 50, y + 24), (960 - w_ + 60, y + 24), (960 - w_ + 60, y + 92), (960 - w_ - 50, y + 92), (960 - w_ - 18, y + 58)], fill=(150, 34, 32), outline=OUT, w=5); pen.poly([(960 + w_ + 50, y + 24), (960 + w_ - 60, y + 24), (960 + w_ - 60, y + 92), (960 + w_ + 50, y + 92), (960 + w_ + 18, y + 58)], fill=(150, 34, 32), outline=OUT, w=5)
        pen.poly([(960 - w_, y - 66), (960 + w_, y - 66), (960 + w_, y + 66), (960 - w_, y + 66)], fill=(246, 238, 214), outline=OUT, w=6); pen.line([(960 - w_ + 12, y - 54), (960 + w_ - 12, y - 54)], (190, 150, 90), 4); pen.line([(960 - w_ + 12, y + 54), (960 + w_ - 12, y + 54)], (190, 150, 90), 4); k = max(0, (u - .7) / .3)
        if k > 0: pen.text((960 + 62, y + 2), title, fnt, fill=PAPER, alpha=255 * k); pen.ellipse(960 - w_ + 74, y, 78 * k, 78 * k, fill=(176, 40, 36), outline=OUT, w=6); pen.ellipse(960 - w_ + 74, y, 64 * k, 64 * k, fill=(196, 60, 50), outline=(140, 28, 28), w=4); pen.text((960 - w_ + 74, y + 2), str(n), F("BOOKOSB.TTF", max(8, 86 * k)), fill=(252, 240, 214))
    return f
def rasgado(dur=.55):
    """a sheet of parchment is torn away from the picture"""
    def f(pen, t, D):
        u = ease_io(prog(t, 0, dur))
        if u >= 1: return
        r = random.Random(7); x0 = lerp(-120, W + 160, u); P = [(x0 + 60 * math.sin(i * .9) + r.uniform(-36, 36), -20 + i * 58) for i in range(21)]; pen.poly([(a - 26, b) for a, b in P] + [(W + 300, H + 30), (W + 300, -30)], fill=(150, 122, 84), outline=None, w=0); pen.poly(P + [(W + 300, H + 30), (W + 300, -30)], fill=(236, 222, 186), outline=OUT, w=5)
    return f
def seis(hits, cx=960, cy=560, dx=300, dy=330, size=112, labels=True):
    """the six reasons as big seals; hits = [word time or None]"""
    T_ = ["profesionales", "pica y fuego", "victorias", "honor", "miedo", "media Europa"]
    def f(pen, t, D):
        for i, at in enumerate(hits):
            x, y = cx + (i % 3 - 1) * dx * 1.75, cy + (i // 3 - .5) * dy; u = back_out(prog(t, lo(at), lo(at) + .4)) if at is not None else 0; pen.ellipse(x, y, size, size, fill=(222, 206, 170), outline=(170, 146, 108), w=5)
            if u > .05: pen.ellipse(x + 5, y + 8, size * u, size * u, fill=(90, 66, 46, 110), outline=None, w=0); pen.ellipse(x, y, size * u, size * u, fill=(246, 236, 208), outline=OUT, w=7); pen.ellipse(x, y, size * .88 * u, size * .88 * u, fill=None, outline=(176, 40, 36), w=5); rico(pen, ICO[i + 1], x, y, size * .60 * u); (pen.text((x, y + size + 42), T_[i], F("BOOKOSB.TTF", 44), fill=PAPER, alpha=255 * min(1, u)) if labels else None)
            else: pen.text((x, y + 2), str(i + 1), F("BOOKOSB.TTF", 90), fill=(176, 152, 114))
    return f


# ------------------------------------------------------------------ explaining drawings
def mermas(at, hits, cols=30, rows=12, gap=50, cx=960, cy=560, lost=.58):
    """a tercio on paper: its men disappear, a wave at each word"""
    n = cols * rows; o = list(range(n)); random.Random(5).shuffle(o); rank = {q: i for i, q in enumerate(o)}
    def f(pen, t, D):
        k = ease_io(prog(t, lo(at), lo(at) + .7)); g_ = sum(ease_io(prog(t, lo(a), lo(a) + .8)) for a in hits) / len(hits) * lost * n
        for i in range(int(n * k)): x, y = cx + (i % cols - (cols - 1) / 2) * gap, cy + (i // cols - (rows - 1) / 2) * gap; gone = rank[i] < g_; pen.ellipse(x, y, 15, 15, fill=(228, 212, 174) if gone else (170, 60, 50), outline=(196, 176, 140) if gone else OUT, w=2)
    return f
def hombres(kind, pts, bg, psi, act="idle", start=0, k=1.0, h=None, **kw):
    """grp with men only (even variants), at a chosen height"""
    out = []
    for i, (x, g) in enumerate(pts): kk = {a: _deal(v, i) for a, v in kw.items()}; out.append(Fig(K12(kind, start + 2 * i), x, g, h or H12(bg, g, k), psi[i % len(psi)] if isinstance(psi, list) else psi, act, **kk))
    return out
def escudos(x, y, n, at, r_=52, step=.16, label=None, gap=1.25, per=6):
    """gold coins of the soldier's pay"""
    def f(pen, t, D):
        for i in range(n):
            u = back_out(prog(t, lo(at) + i * step, lo(at) + i * step + .25)); xx, yy = x + (i % per - (min(n, per) - 1) / 2) * r_ * 2 * gap, y + (i // per) * r_ * 2.3; q = r_ * u
            if u > .05: pen.ellipse(xx + 5, yy + 7, q, q, fill=(90, 70, 50, 130), outline=None, w=0); pen.ellipse(xx, yy, q, q, fill=(226, 182, 78), outline=OUT, w=5); pen.ellipse(xx, yy, q * .76, q * .76, fill=(238, 202, 108), outline=(160, 116, 44), w=4); pen.poly([(xx - q * .30, yy - q * .36), (xx + q * .30, yy - q * .36), (xx + q * .30, yy + q * .05), (xx, yy + q * .42), (xx - q * .30, yy + q * .05)], fill=(206, 154, 58), outline=(130, 90, 36), w=3)
        if label and t > lo(at): lab(x, y + r_ * 2.0 + (n - 1) // per * r_ * 2.3, label, at, 48, box=True)(pen, t, D)
    return f
def inunda(at, at2, at3=None):
    """the island between two rivers seen from above: the dikes are cut, the water comes in, a mound is left"""
    A_ = [(330, 300), (640, 220), (980, 250), (1320, 210), (1610, 330), (1560, 560), (1420, 760), (1080, 850), (700, 830), (400, 720), (280, 520)]
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at2), lo(at2) + 2.2)); wtr = (112, 146, 156); pen.poly([(120, 90), (1800, 90), (1800, 990), (120, 990)], fill=(206, 202, 150), outline=OUT, w=6)
        for rv in ([(120, 170), (420, 190), (700, 130), (1040, 160), (1400, 120), (1800, 240)], [(120, 860), (420, 840), (720, 930), (1100, 950), (1500, 860), (1800, 640)]): pen.line(rv, (70, 100, 110), 92); pen.line(rv, wtr, 82)
        pen.poly(A_, fill=(150, 164, 104), outline=(110, 90, 60), w=20); pen.poly(A_, fill=None, outline=(176, 146, 96), w=11); r = random.Random(3); [pen.line([(x, y), (x + 60, y - 6)], (126, 142, 86), 4) for x, y in [(r.uniform(420, 1450), r.uniform(330, 740)) for _ in range(60)]]
        for i, (x, y, a) in enumerate(((690, 224, 0), (1150, 232, 0), (900, 846, 1), (1460, 700, 1))):
            k = prog(t, lo(at) + i * .18, lo(at) + i * .18 + .4)
            if k > 0: pen.ellipse(x, y, 46 * k, 26 * k, fill=wtr, outline=None, w=0); [pen.line([(x + q * 16, y + (30 if not a else -30) * k), (x + q * 26, y + (100 if not a else -100) * k)], (236, 244, 246), 7) for q in (-1, 0, 1)]; (crossed(x, y, 40, at)(pen, t, D))
        if u > 0:
            BL = []
            for x, y, a in ((690, 224, 0), (1150, 232, 0), (900, 846, 1), (1460, 700, 1)):
                R = 620 * u
                P = [(x + math.cos(q) * R * (1.1 + .12 * math.sin(q * 5 + a)), y + math.sin(q) * R * .72 * (1 + .1 * math.sin(q * 7))) for q in [i * .21 for i in range(30)]]; BL.append(P)
        if u > 0:
            from PIL import ImageChops, ImageDraw
            z = 4; sz = (pen.img.width // z, pen.img.height // z); q_ = SS_ / z; m1, m2 = Image.new("L", sz, 0), Image.new("L", sz, 0); ImageDraw.Draw(m1).polygon([(a * q_, b * q_) for a, b in A_], fill=255); [ImageDraw.Draw(m2).polygon([(a * q_, b * q_) for a, b in P], fill=225) for P in BL]; la = Image.new("RGBA", pen.img.size, wtr + (0,)); la.putalpha(ImageChops.multiply(m1, m2.filter(ImageFilter.GaussianBlur(5))).resize(pen.img.size, Image.BILINEAR)); pen.img.alpha_composite(la); [pen.line([(x, y), (x + 70, y - 4)], (176, 200, 206), 4) for x, y in [(random.Random(i).uniform(430, 1420), random.Random(i + 90).uniform(340, 730)) for i in range(int(34 * u))]]
        m = ease_out(prog(t, lo(at2) + 1.0, lo(at2) + 1.6)); (pen.ellipse(1010, 560, 120 * m, 58 * m, fill=(166, 140, 92), outline=OUT, w=5), pen.poly([(990, 548), (1030, 548), (1030, 516), (1010, 492), (990, 516)], fill=(186, 110, 84), outline=OUT, w=4)) if m > .1 else None
        pen.text((560, 172), "río Waal", F("BOOKOSBI.TTF", 40), fill=(40, 66, 80)); pen.text((520, 878), "río Mosa", F("BOOKOSBI.TTF", 40), fill=(40, 66, 80)); (lab(1010, 660, "Empel", at3, 50, box=True)(pen, t, D) if at3 is not None else None)
    return f
def cruzado(at, pts=((520, 420), (1400, 420), (960, 760)), n=10):
    """cross fire between squadrons drawn from above"""
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at) + .9)); tr = ((640, 1010), (1280, 1010))
        if u <= 0: return
        for i, (x, y) in enumerate(pts):
            for j, (tx, ty) in enumerate(tr):
                for q in (-1, 0, 1): xx, yy = x + q * 60, y + 90; ex, ey = lerp(xx, tx + q * 90, u), lerp(yy, ty, u); pen.line([(xx, yy), (ex, ey)], (206, 92, 30, 150), 5); ph = (t * 1.6 + i * .3 + j * .2 + q * .1) % 1; pen.ellipse(lerp(xx, ex, ph), lerp(yy, ey, ph), 7, 7, fill=(255, 220, 130), outline=(120, 50, 20), w=2)
    return f
def proporcion(rows, x0=560, dx=56, y=300, dy=250):
    """pikes against firearms, period by period: [(label, pikes, guns, word time)]"""
    def f(pen, t, D):
        for j, (s, p, g_, at) in enumerate(rows):
            yy = y + j * dy
            for i in range(p + g_):
                u = back_out(prog(t, lo(at) + i * .035, lo(at) + i * .035 + .25)); x = x0 + i * dx
                if u < .05: continue
                if i < p: pen.line([(x, yy + 86), (x, yy + 86 - 172 * u)], OUT, 13); pen.line([(x, yy + 86), (x, yy + 86 - 172 * u)], (150, 108, 66), 7); pen.poly([(x - 10, yy - 78 * u), (x, yy - 112 * u), (x + 10, yy - 78 * u)], fill=(186, 192, 202), outline=OUT, w=3)
                else: pen.line([(x - 8, yy + 80), (x, yy + 20)], OUT, 26); pen.line([(x - 8, yy + 78), (x, yy + 22)], (134, 90, 54), 17); pen.line([(x, yy + 30), (x + 6, yy + 30 - 104 * u)], OUT, 15); pen.line([(x, yy + 30), (x + 6, yy + 30 - 100 * u)], (112, 118, 130), 9)
            if t > lo(at): pen.text((x0 - 60, yy), s, F("BOOKOSB.TTF", 46), fill=PAPER, anchor="rm")
    return f
def unidades(at, at2, n=47, hi=7, cx=960, cy=500, cols=12, gap=118):
    """47 colours of the army of 1621, seven of them Spanish"""
    def f(pen, t, D):
        k = int(n * ease_io(prog(t, lo(at), lo(at) + 1.1))); on = t >= lo(at2)
        for i in range(k):
            x, y = cx + (i % cols - (cols - 1) / 2) * gap, cy + (i // cols - 1.5) * 150; h_ = i < hi; c = (240, 236, 226) if h_ and on else ((214, 200, 168) if on else (240, 236, 226)); wv = 5 * math.sin(t * 4 + i); s = 1.12 if h_ and on else 1.0; pen.line([(x - 34 * s, y + 58 * s), (x - 34 * s, y - 56 * s)], OUT, 8); P = [(x - 30 * s, y - 52 * s), (x + 8 * s, y - 52 * s + wv), (x + 44 * s, y - 52 * s), (x + 44 * s, y + 6 * s), (x + 8 * s, y + 6 * s + wv), (x - 30 * s, y + 6 * s)]; pen.poly(P, fill=c, outline=OUT, w=4); cc = (176, 40, 36) if (h_ or not on) else (176, 150, 120); [pen.line([(x + a * s, y + b * s), (x + c_ * s, y + d * s)], cc, 7) for a, b, c_, d in ((-24, -46, 38, 0), (-24, 0, 38, -46))]
    return f
def lineas(at, at2):
    """a deep Spanish square and the thin Dutch lines, seen from above"""
    def f(pen, t, D):
        u, v = ease_out(prog(t, lo(at), lo(at) + .7)), ease_out(prog(t, lo(at2), lo(at2) + .9))
        for i in range(int(100 * u)): x, y = 470 + (i % 10 - 4.5) * 44, 540 + (i // 10 - 4.5) * 44; pen.ellipse(x, y, 15, 15, fill=(176, 50, 44), outline=OUT, w=3)
        for j in range(3):
            for i in range(int(20 * v)): x, y = 1330 + (i - 9.5) * 40, 380 + j * 160 + (i % 2) * 6; pen.ellipse(x, y, 13, 13, fill=(232, 140, 54), outline=OUT, w=3)
            if v >= 1 and (t * 1.4 + j * .33) % 1 < .30: [humo16.puff(pen, 1330 + (i - 9.5) * 40, 380 + j * 160 + 46, 34, 190, i=i) for i in range(0, 20, 2)]
    return f
def tumbas(n=9, bg="llano_fl", seed=3):
    r = random.Random(seed); return [Prop3(x, g, H12(bg, g, .8), cross16) for x, g in sorted(((lerp(120, 1800, (i + .5) / n) + r.uniform(-60, 60), r.choice([690, 760, 850, 960]) + r.uniform(-20, 20)) for i in range(n)), key=lambda q: q[1])]
def flota(specs, **k): return [Barco(x, g, L, p, v=v, **k) for x, g, L, p, v in specs]
def _w16(s, size): return F("BOOKOSB.TTF", size).getlength(s) / 4 + 40
def panta(x, y, s, at, txt="PAZ"): return lab(x, y, txt, at, s, box=True)
def tick16(x, y, at):
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .3))
        if u > 0: P = [(x, y), (x + 34, y + 36), (x + 104, y - 48)]; n = [P[0], (lerp(P[0][0], P[1][0], min(1, u * 2)), lerp(P[0][1], P[1][1], min(1, u * 2)))] + ([(lerp(P[1][0], P[2][0], u * 2 - 1), lerp(P[1][1], P[2][1], u * 2 - 1))] if u > .5 else []); pen.line(n, OUT, 28); pen.line(n, (84, 142, 78), 17)
    return f
def poster16(x, y, a, b, at, k=0):
    """a picture of the other video of the channel: pikes on a red sky"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .4))
        if u < .05: return
        w_, h_ = 430 * u, 250 * u; pen.poly([(x - w_ + 12, y - h_ + 14), (x + w_ + 12, y - h_ + 14), (x + w_ + 12, y + h_ + 14), (x - w_ + 12, y + h_ + 14)], fill=(90, 66, 46, 120), outline=None, w=0); pen.poly([(x - w_, y - h_), (x + w_, y - h_), (x + w_, y + h_), (x - w_, y + h_)], fill=(190, 92, 66), outline=OUT, w=8); pen.poly([(x - w_ + 4, y + h_ * .25), (x + w_ - 4, y + h_ * .20), (x + w_ - 4, y + h_ - 4), (x - w_ + 4, y + h_ - 4)], fill=(96, 70, 56), outline=None, w=0)
        for i in range(34): xx = x + (i / 33 - .5) * w_ * 1.7; pen.line([(xx, y + h_ * .7), (xx + 6, y - h_ * (.35 + .12 * (i % 4)))], (52, 36, 30), 7); pen.ellipse(xx, y + h_ * .32, 17 * u, 19 * u, fill=(70, 50, 44), outline=None, w=0)
        pen.text((x, y - h_ * .66), a, F("BOOKOSB.TTF", max(8, 84 * u)), fill=(252, 240, 214), stroke=5, stroke_fill=(70, 30, 26)); pen.text((x, y + h_ * .80), b, F("BOOKOSB.TTF", max(8, 60 * u)), fill=(252, 240, 214))
    return f
fig = Fig
def tbl(x, g, h, w_=.8, c=(140, 98, 62)): return Prop3(x, g, h, lambda rig, t: (act3.slab(rig, V3(0, .40, 0), w_, .04, .42, c, bias=.3), [rig.rod(V3(a * w_ * .42, 0, b), V3(a * w_ * .42, .4, b), .02, (110, 74, 48)) for a in (1, -1) for b in (-.14, .14)]))
def marching(kind, bg, hz, cols=3, rows=3, g0=600, g1=1040, x0=800, x1=1120, start=0, hmul=1.0, who=None, pace=None, **kw):
    """a column in step coming down to the camera: one seed for all"""
    out = []
    for r_ in range(rows):
        for c in range(cols):
            x = lerp(x0, x1, c / max(1, cols - 1)); g = g0 + r_ * (g1 - g0) * .16; i = r_ * cols + c; w_ = (who or {}).get(i, K12(kind, start + i)); out.append(Fig(w_, x + (x - 960) * r_ * .16, g, (g - hz) * hmul, 90, "idle", route=[(x + (x - 960) * r_ * .16, g), (960 + (x - 960) * (1.9 + r_ * .5), g1 + r_ * 70)], hz=hz, seed=.0, **({"pace": pace} if pace else {}), **{a: _deal(b, i) for a, b in kw.items()}))
    return out

def sub_card(pen, t, D):
    k = back_out(prog(t, .15, .5)); cx, cy = 960, 500; on = t > D * .52
    if k <= .02: return
    c = (112, 102, 98) if on else (184, 44, 38); pen.poly([(cx - 340 * k + 8, cy - 84 * k + 12), (cx + 340 * k + 8, cy - 84 * k + 12), (cx + 340 * k + 8, cy + 84 * k + 12), (cx - 340 * k + 8, cy + 84 * k + 12)], fill=(90, 66, 46, 110), outline=None, w=0); pen.poly([(cx - 340 * k, cy - 84 * k), (cx + 340 * k, cy - 84 * k), (cx + 340 * k, cy + 84 * k), (cx - 340 * k, cy + 84 * k)], fill=c, outline=OUT, w=6); pen.text((cx, cy), "SUSCRITO" if on else "SUSCRÍBETE", F("BOOKOSB.TTF", max(8, 84 * k)), fill=(252, 244, 228))
    u = back_out(prog(t, D * .52, D * .52 + .35))
    if u > .05:
        a = .28 * math.sin(t * 16) * math.exp(-max(0, t - D * .52 - .3) * 1.6); bx, by = cx, 740; R = lambda x, y: (bx + (x * math.cos(a) - y * math.sin(a)) * u, by - 90 * u + (x * math.sin(a) + y * math.cos(a)) * u); body = [R(-20, 0), R(-46, 22), R(-62, 70), R(-70, 124), R(-94, 156), R(94, 156), R(70, 124), R(62, 70), R(46, 22), R(20, 0)]; q = R(0, 172); pen.ellipse(q[0], q[1], 22 * u, 22 * u, fill=(176, 130, 44), outline=OUT, w=5); pen.poly(body, fill=(228, 180, 66), outline=OUT, w=7); pen.line([R(-34, 40), R(-46, 120)], (250, 222, 140), 10); pen.line([R(-86, 146), R(86, 146)], (176, 130, 44), 7); p_ = R(0, -8); pen.ellipse(p_[0], p_[1], 13 * u, 13 * u, fill=(228, 180, 66), outline=OUT, w=5)
        for sg in (-1, 1): [pen.line([(bx + sg * (120 + j * 34) * u, by - 30 * u), (bx + sg * (134 + j * 34) * u, by + 16 * u), (bx + sg * (120 + j * 34) * u, by + 62 * u)], (176, 40, 36), 7) for j in (0, 1)]


# =================================================================== EP016 «¿Por qué toda Europa temía a los tercios?» — every cut on a word of the voice
S.clear(); YEARS.clear()
NOW = 2026; JE = 1568; MK = 1574; MB = 1547; PV = 1525; EM = 1585; AM = 1576; NW = 1600; RC = 1570; TR = 1621
BB = {"fl16": (-0.674, 49.6, 11.674, 53.9), "eu16": (-20.15, 35.8, 30.85, 55.8), "es16": (-12.656, 35.7, 7.056, 44.2)}
def mp(m, lon, lat): b = BB[m]; return ((lon - b[0]) / (b[2] - b[0]) * W, (b[3] - lat) / (b[3] - b[1]) * H)
VAZ = ("Alonso Vázquez, «Los sucesos de Flandes y Francia»", "tiempo de Alejandro Farnese · ed. 1879"); STR = ("Famiano Strada, «Guerra de Flandes»", "segunda década · siglo XVII")
GAS = ("George Gascoigne, «The Spoyle of Antwerpe»", "Londres, 1576"); LON = ("Sancho de Londoño, «Discurso sobre la disciplina militar»", "escrito en 1568"); ORD = ("Ordenanza de Génova, dada por Carlos V", "15 de noviembre de 1536")
OFF = {"each": [0, .4, .8, 1.2, .2, .6]}
def snd(n, word, what, v=.4, occ=1, dt=0.0): return ("sfx", wt(n, word, occ) + dt, what, v)
def dead(kind, pts, bg, start=0, k=.95): return [Fig(K12(kind, start + i), x, g, H12(bg, g, k), 20 + (i * 67) % 320, "idle", fall_at=-9, fall_back=i % 2 == 0, wp=None) for i, (x, g) in enumerate(pts)]
def T(s, at, y=130, size=56, x=960, col=PAPER): return lab(max(x, 486 + _w16(s, size)) if y < 200 and x == 960 else x, y, s, at, size, col, box=True)

# ------------------------------------------------------------------ 1–20  Jemmingen: eight dead
X(L1(1), JE, "jemgum@dawn", grp("hol", [(360, 1000), (640, 1030), (1290, 1030), (1580, 1000)], "jemgum", [70, 80, 100, 110], "idle", 0, k=1.0, look="cam") + [fc(K12("hol", 6), 960, 1040, 500, 90, "idle", wp=DUTCH, brow="worried")], under=[mass("hol", 16, 3, "jemgum", 60, 1860, 640, 820, 90, "idle", start=8, k=.82)], over=[niebla(9, (460, 760), 95)], stamps=[(["21 de julio de 1568"], a0(1, .1), 960, 130, 66)], cam=C("wide", "push"), gags=[("sfx", .2, "drums:2.4", .45)], name="j_fecha")
JM = mp("fl16", 7.39, 53.27); FR_ = [mp("fl16", *q) for q in ((7.18, 53.22), (7.20, 53.0), (7.06, 52.65), (6.72, 52.58), (7.04, 52.28), (6.76, 51.96), (6.05, 51.82))]
X(cut(2, "muy cerca"), JE, ("map", "fl16"), over=[pls(*JM, a0(2, .1))], cam=C("wide", "push", None, (.62, .22)), name="j_mapa")
X(L1(2), JE, ("map", "fl16"), over=[pls(*JM, a0(2, -9)), lambda pen, t, D: [pen.line([(lerp(a[0], b[0], u), lerp(a[1], b[1], u)), (lerp(a[0], b[0], u + .12), lerp(a[1], b[1], u + .12))], (176, 40, 36), 7) for a, b in zip(FR_, FR_[1:]) for u in (.05, .30, .55, .80)]], cam=C("medium", "push", None, (.62, .24)), name="j_frontera")
X(cut(3, "espera a"), JE, "jemgum@morning", grp("hol", [(420, 1010), (800, 1035), (1180, 1035), (1540, 1010)], "jemgum", [66, 82, 96, 112], "idle", 10, k=1.0, look="cam"), under=[mass("hol", 22, 6, "jemgum", 20, 1900, 590, 860, 90, "idle", k=.8)], top=[counter(960, 130, 0, 10000, w(3, "diez mil", dt=-.5), w(3, "diez mil", dt=.4), 90, pre="+", suf=" hombres", box=True)], cam=C("wide", "pull"), name="j_diez_mil")
X(cut(3, "con la espalda"), JE, "jemgum@morning", [fc("nassau", 900, 1030, 560, 72, "look_far", wp=None), fc(K12("hol", 3), 1330, 1020, 520, 112, "idle"), fc(K12("holc", 1), 540, 1015, 510, 64, "idle", wp="estoque")], cam=C("full", "push"), name="j_espera")
X(L1(3), JE, "jemgum@overcast", under=[mass("hol", 26, 7, "jemgum", 160, 1760, 566, 720, 270, "idle", k=.8)], top=[T("el río Ems, a su espalda", w(3, "río", dt=-.3), 900)], cam=C("wide", "push", None, (.5, .42)), name="j_espalda")
X(cut(4, "ese ejército"), JE, "jemgum@golden", [fc("alba68", 1000, 1030, 560, 86, "proud", wp=None)] + grp("ar", [(480, 1000), (1540, 1005)], "jemgum", [62, 116], "idle", 2, k=1.02, look="cam"), over=[humo(0, 9, (560, 800), 90)], cam=C("full", "push"), name="j_horas_despues")
X(L1(4), JE, "jemgum@sunset", dead("hol", [(300, 760), (560, 900), (900, 800), (1240, 940), (1500, 780), (760, 1010), (1700, 980)], "jemgum") + [fc(K12("hol", 6), 1040, 1000, 440, 200, "idle", fall_at=-9, wp=None)], over=[humo(0, 14, (560, 900), 130, (206, 180, 170)), smoke([(420, 620, 70), (1500, 600, 80)], 120)], cam=C("wide", "pull"), gags=[("sfx", L0(4) + 2, "file:sting", .3)], name="j_dejado_existir")
X(cut(5, "o se han"), JE, "jemgum@overcast", fight("jemgum", [(560, 960, 30, 0, Ab(L0(5) + 1.5)), (1120, 1000, 60, 0, Ab(L0(5) + 2.1)), (1580, 930, 120, 0, Ab(L0(5) + 1.0))], es="ar", tr="hol", k=1.0), under=[mass("hol", 12, 2, "jemgum", 200, 1800, 640, 720, 270, "idle", march="run", vel=30, k=.8)], over=[humo(0, 12, (600, 880), 130)], cam=C("wide", "handheld"), gags=[("sfx", L0(5) + .3, "clash:2", .4)], name="j_campo")
X(L1(5), JE, "ems@overcast", [Swim(K12("hol", 4 + i), x, g, H12("ems", g, 1.1), 80 + i * 4, "ems", g + dg, False, seed=i * .23, look="cam", brow="fear", eyes="wide", mouth="shout" if i % 2 else "o") for i, (x, g, dg) in enumerate(((520, 540, 30), (1130, 560, 40), (820, 630, 50), (1500, 660, 60), (360, 730, 70), (1200, 800, 80), (700, 870, 90)))], over=[waves(430, 60)], top=[T("río Ems", w(5, "Ems", dt=-.2), 900)], cam=C("wide", "handheld", "low"), gags=[snd(5, "ahogado", "splash:1", .5), snd(5, "cruzar", "splash:2", .5)], name="j_ahogados")
CU(cut(6, "solo se"), JE, "nassau", "jemgum@overcast", 78, "idle", .86, brow="worried", look=[(0, 40), (.6, "cam")], wp=None, tags=[("Luis de Nassau", "comandante rebelde", wt(6, "Luis"))], name="j_nassau")
X(cut(6, "y cruzando"), JE, "jemgum@overcast", [fc("nassau_d", 960, 1030, 560, 82, "frio", look=[(0, 30), (.5, 150), (1.1, "cam")], brow="fear"), fig(K12("ar", 7), 340, 800, 300, 40, "look_far", wp=None)], top=[T("disfrazado", w(6, "disfrazándose", dt=-.1), 130)], cam=C("full", "push"), name="j_disfraz")
X(L1(6), JE, "ems@overcast", [Swim("nassau_n", 960, 830, H12("ems", 830, 1.35), 90, "ems", 960, False, look="cam", brow="fear", mouth="o")], over=[waves(430, 60)], cam=C("full", "handheld", "low"), gags=[snd(6, "nado", "splash:3", .5, dt=-.4)], name="j_a_nado")
X(L1(7), JE, "jemgum@golden", [Rider3("alba68", 1080, 1010, 500, 76, "stand", coat="black", cloth=(120, 30, 34), look="cam", wp=None)] + grp("pa", [(360, 1000), (640, 1025), (1540, 1000)], "jemgum", [66, 78, 112], "idle", 3, k=1.0, look="cam"), under=[mass("pa", 14, 3, "jemgum", 80, 1840, 640, 800, 90, "idle", k=.82)], top=[T("¿y los españoles?", w(7, "españoles", dt=-.3), 940, 60)], cam=C("wide", "push"), name="j_cuantos")
X(L1(8), JE, "parch", [fc(K12(("pa", "ar", "ps", "ar")[i % 4], 40 + i), 330 + i * 180, 880, 330, 90 + (i - 3.5) * 3, "mourn", wp=None, t_in=w(8, "ocho", dt=-.35 + i * .06)) for i in range(8)], top=[lambda pen, t, D: pen.text((960, 500), "?", F("BOOKOSB.TTF", 420), fill=(206, 186, 146)) if t < lo(w(8, "ocho", dt=-.3)) else None, counter(960, 230, 0, 8, w(8, "ocho", dt=-.25), w(8, "ocho", dt=.15), 230, col=RED_), lab(960, 985, "según las cifras que se suelen dar", a0(8, .1), 46, box=True)], key="paper", cam=C("wide", None), gags=[snd(8, "ocho", "drums:1", .5)], name="j_ocho")
X(L1(9), JE, "campamento13@golden", [fc(K12("enf", 0), 520, 1010, 470, 70, "hurt"), fc(K12("ar", 12), 960, 1030, 510, 88, "hurt", wp=None, bandage=True), fc(K12("enf", 4), 1390, 1010, 480, 104, "idle", bandage=True), fc("medico", 760, 1000, 470, 50, "nurse", look=None)], top=[counter(960, 130, 0, 220, w(9, "doscientos", dt=-.4), w(9, "heridos", dt=-.1), 90, pre="≈ ", suf=" heridos", box=True)], cam=C("wide", "push"), name="j_heridos")
X(L1(10), JE, "llano@sunset", marching("pa", "llano", 500, 4, 3, 660, 1050, 640, 1280, 20) , over=[humo(0, 6, (640, 760), 60, (226, 190, 170))], cam=C("wide", "push", "low"), gags=[("sfx", L0(10), "march:2.9", .5)], name="j_reputacion")
EU = {"Italia": (9.16, 45.19), "Alemania": (13.22, 51.43), "Flandes": (4.6, 51.0), "Francia": (3.29, 49.0)}
X(cut(11, "había un"), RC, ("map", "eu16"), over=[pls(*mp("eu16", *EU[q]), w(11, q)) for q in EU], top=[T("más de un siglo", w(11, "siglo", dt=-.2), 930)], cam=C("wide", "push", None, (.55, .38)), name="j_europa")
X(cut(11, "los tercios"), RC, "llano@overcast", grp("fr57", [(420, 1010), (760, 1035), (1130, 1035), (1500, 1010)], "llano", [250, 262, 278, 290], "idle", 0, k=1.0, look={"each": [40, 130, 50, 140]}, brow="worried"), under=[mass("pa", 20, 4, "llano", 120, 1800, 566, 660, 90, "idle", k=.8), mass("fr57", 10, 2, "llano", 100, 1820, 800, 880, 270, "idle", start=6, k=.9)], cam=C("wide", "push"), name="j_dos_veces")
X(L1(11), RC, "campo_alto@golden", under=[squadron(960, 580, 17, 9, act="idle")], cam=C("wide", "pull"), top=[bt(["LOS TERCIOS ESPAÑOLES"], w(11, "los tercios", dt=.05), 96, 960)], gags=[snd(11, "los tercios", "drums:3", .55)], name="j_tercios")
X(cut(12, "los dibujaron"), RC, "despacho", [tbl(960, 1030, 600, .95), fc("grabador", 960, 1000, 590, 86, "write", look=None)], top=[T("crónicas", w(12, "crónicas", dt=-.2))], cam=C("full", "push"), name="j_cronicas")
X(cut(12, "los temieron"), RC, "imprenta", [Prop3(1260, 1010, 560, press16), fc("tallador", 720, 1020, 540, 62, "lleva", item="plancha", look=[(0, 60), (.8, "cam")])], top=[T("grabados", w(12, "grabados", dt=-.2))], cam=C("full", "push"), name="j_grabados")
CU(cut(12, "intentaron"), RC, K12("hol", 5), "llano@storm", 84, "idle", .95, brow="fear", eyes="wide", wp=None, name="j_temieron")
X(L1(12), NW, "llano_fl@morning", grp("h00", [(360, 1000), (680, 1030), (1000, 1035), (1320, 1030), (1620, 1000)], "llano_fl", 62, "guard", 0, k=1.0, wp="pike", off=OFF) + [fc("mauricio", 1700, 960, 420, 130, "baton", wp=None)], cam=C("wide", "push"), top=[T("intentaron copiarlos", w(12, "copiarlos", dt=-.3))], name="j_copiar")
X(cut(13, "todavía se"), NOW, "museo16", [fig("abuelo", 700, 1010, 520, 262, "idle", look=230), fig("nieto", 940, 1015, 560, 274, "idle", look=250), fc("guia", 1290, 1000, 510, 118, "talk")], cam=C("full", "push"), key="interior", name="j_museo")
X(cut(13, "orgullo"), NOW, "pueblo@noon", grp("rec", [(420, 1010), (760, 1030), (1130, 1030), (1480, 1010)], "pueblo", [76, 84, 96, 104], "idle", 0, k=1.0, look="cam", mouth="smile"), under=[mass("tur", 14, 2, "pueblo", 360, 1560, 700, 740, 90, "cheer", k=.9)], cam=C("wide", "push"), top=[T("España, hoy", w(13, "todavía", dt=.1))], name="j_recreacion")
CU(L1(13), NOW, "abuelo", "museo16", 84, "idle", .92, mouth="smile", eyes="sad", brow="sad", key="interior", name="j_nostalgia")
hostx(L1(14), "shrug", .92, 84, name="host_por_que")
X(L1(15), RC, "campo_alto@overcast", under=[squadron(960, 640, 13, 7)], top=[T("¿qué tenían ellos?", w(15, "tenían", dt=-.2), 140, 62)], cam=C("full", "push"), name="j_que_tenian")
X(L1(16), RC, "parch", top=[lambda pen, t, D: [rico(pen, k_, x, 470, 150 * back_out(prog(t, lo(a), lo(a) + .35))) for k_, x, a in (("armas", 420, w(16, "armas", dt=-.15)), ("laurel", 960, w(16, "generales", dt=-.15))) if t > lo(a)] and None, lab(420, 720, "¿armas?", w(16, "armas"), 56, box=True), lab(960, 720, "¿generales?", w(16, "generales"), 56, box=True), lambda pen, t, D: pen.text((1500, 480), "?", F("BOOKOSB.TTF", 330), fill=RED_, alpha=255 * prog(t, lo(w(16, "algo")), lo(w(16, "algo", dt=.3)))), lab(1500, 720, "¿algo más difícil?", w(16, "difícil"), 56, box=True)], key="paper", cam=C("wide", "push"), name="j_armas_generales")
CU(L1(17), AM, K12("fla", 1), "amberes@bluehour", 82, "idle", .95, brow="fear", eyes="wide", look=[(0, 20), (.5, 150), (1.1, "cam")], focus=(.55, .55), name="j_a_quien")
X(L1(18), AM, "amberes@sunset", grp("fla", [(360, 1030), (640, 1045), (930, 1050), (1240, 1045), (1560, 1030)], "amberes", [250, 262, 272, 282, 290], "idle", 0, h=440, look={"each": [40, 60, 90, 120, 140]}, brow="fear"), under=[mass("mot", 13, 2, "amberes", 420, 1500, 850, 890, 90, "exige", k=1.5)], cam=C("wide", "push"), name="j_no_solo")
X(L1(19), NOW, "parch", top=[seis([w(19, "Hoy", dt=.3 + i * .32) for i in range(6)])], key="paper", cam=C("wide", "push"), gags=[("sfx", wt(19, "Hoy") + .3 + i * .32, "file:pop", .25) for i in range(6)], name="j_seis")
X(L1(20), NOW, "parch", top=[seis([a0(20, -9)] * 6), ring(960 + 525, 560 + 165, 165, 165, w(20, "última", dt=-.1), w_=14)], key="paper", cam=C("wide", None), name="j_la_ultima")

# ------------------------------------------------------------------ 21–44  razón 1: profesionales
X(cut(21, "hay que"), RC, "campamento13@morning", [fc("sargento", 700, 1025, 540, 74, "idle"), fc(K12("pa", 2), 1100, 1030, 530, 98, "idle"), fc(K12("mq", 3), 1480, 1010, 500, 112, "idle")], under=[mass("pa", 8, 3, "campamento13", 620, 1340, 640, 780, 90, "idle", k=.85)], top=[rasgado()], cam=C("full", "push"), name="p_entender")
CU(L1(21), RC, "romero", "campamento13@morning", 80, "idle", .84, wp=None, over=None, top=[carta(1, "Profesionales", w(21, "profesionales", dt=-.35), None)], gags=[snd(21, "profesionales", "file:ting", .3)], name="p_profesionales")
X(L1(22), NOW, "base@noon", grp("hoy", [(420, 1010), (720, 1030), (1010, 1035), (1300, 1030), (1580, 1010)], "base", [78, 84, 90, 96, 102], "salute", 0, k=.98, look="cam"), under=[mass("hoy", 12, 4, "base", 220, 1700, 700, 860, 90, "idle", k=.85)], over=[razon(1)], cam=C("wide", "push"), top=[T("soldados de carrera", w(22, "carrera", dt=-.3))], name="p_hoy")
hostx(L1(23), "refuse", .84, 84, mouth="talk", brow="raised", name="host_no_lo_era")
X(cut(24, "y se"), 1520, "pueblo@morning", [fig(K12("vil", i * 2), x, 800, 320, 90, "idle", route=[(x, 800), (x2, 1020)], hz=595, wp="spear", look="cam") for i, (x, x2) in enumerate(((760, 480), (900, 830), (1040, 1130), (1180, 1450)))], under=[mass("vil", 9, 2, "pueblo", 420, 1500, 690, 720, 90, "idle", k=.9)], over=[razon(1)], cam=C("wide", "push"), gags=[("sfx", L0(24), "drums:2", .35)], name="p_se_formaban")
X(L1(24), 1520, "pueblo@sunset", [fig(K12("vil", i * 2), x, 1000, 440, 270, "idle", route=[(x, 1000), (x2, 760)], hz=595, wp=None) for i, (x, x2) in enumerate(((520, 760), (860, 900), (1140, 1060), (1440, 1190)))], over=[razon(1)], cam=C("wide", "pull"), name="p_se_disolvian")
X(cut(25, "milicias"), 1520, "surcos@morning", hombres("vil", [(420, 1000), (760, 1030), (1120, 1030), (1480, 1000)], "surcos", [70, 82, 98, 110], "idle", 8, k=.92, look="cam", wp={"each": ["spear", None, "spear", None]}, brow="worried"), top=[T("campesinos", w(25, "campesinos", dt=-.2))], cam=C("full", "push"), name="p_levas")
X(cut(25, "mercenarios"), 1560, "malinas@morning", hombres("fla", [(560, 1010), (960, 1030), (1360, 1010)], "malinas", [74, 90, 106], "idle", 4, h=470, look="cam", wp={"each": ["halberd", "halberd", "halberd"]}), top=[T("milicias", w(25, "milicias", dt=-.1))], cam=C("full", "push"), name="p_milicias")
two(L1(25), 1545, "llano@golden", ("banquero", "muestra", dict(item="bolsa")), (K12("lan", 0), "manos", dict(wp=None, at=wt(25, "mejor") - wt(25, "mercenarios"), mouth="smirk")), size=.60, focus=(.4, .55), top=[T("al mejor postor", w(25, "mejor", dt=-.2))], gags=[snd(25, "postor", "monedas:5", .4)], name="p_postor")
X(L1(26), RC, "llano@morning", [fc("maestre", 960, 1035, 560, 88, "proud")] + grp("pa", [(420, 1005), (680, 1020), (1240, 1020), (1500, 1005)], "llano", [70, 80, 100, 110], "idle", 24, k=1.0, look="cam"), over=[razon(1)], cam=C("full", "push", "low"), name="p_otra_cosa")
X(L1(27), RC, "pueblo@morning", [tbl(1010, 1030, 540, .9), fc("capitan", 1010, 1000, 540, 96, "write", wp=None, look=None), fig("mozo", 600, 1030, 510, 60, "jura", look=[(0, 60), (.9, "cam")]), fc(K12("vil", 2), 330, 1010, 470, 56, "idle", look=50)], over=[razon(1)], cam=C("full", "push"), top=[T("voluntario y permanente", w(27, "voluntario", dt=-.1))], name="p_voluntario")
X(cut(28, "cobraba"), RC, "pueblo@golden", [fc("mozo_b", 760, 1030, 540, 72, "salute", at=.4), fc("alferez", 1180, 1020, 540, 108, "idle", wp=ESP)], cam=C("full", "push"), over=[razon(1)], name="p_alistaba")
CU(cut(28, "y podía"), RC, "mozo_b", "pueblo@golden", 84, "manos", .72, look="cam", mouth="smile", brow="raised", top=[escudos(960, 170, 4, w(28, "adelanto", dt=-.3), 46)], gags=[snd(28, "adelanto", "monedas:4", .4)], name="p_adelanto")
X(L1(28), RC, "parch", [fc("mozo_b", 330, 900, 470, 80, "idle", wp="pike"), fc("cabo", 760, 900, 480, 86, "idle", t_in=w(28, "diez", dt=-.15)), fc("sargento", 1180, 900, 490, 94, "idle", t_in=w(28, "veinte", dt=-.15)), fc("londono13", 1590, 900, 480, 100, "idle", wp=None, t_in=w(28, "treinta", dt=-.15))], top=[lab(x, 985, s_, w(28, q_), 48, box=True) for x, s_, q_ in ((760, "10 años", "diez"), (1180, "20 años", "veinte"), (1590, "30 años", "treinta"))], key="paper", cam=C("wide", None), name="p_treinta_anos")
X(L1(29), RC, "llano_fl@overcast", tumbas(8) + [fig(K12("ar", 9), 960, 1030, 480, 268, "idle", wp=None, hp=20)], over=[niebla(6, (520, 700), 90)], cam=C("wide", "push"), name="p_morian")
X(L1(30), RC, "campamento13@golden", [fc("romero", 900, 1020, 550, 78, "talk", wp=None, look=[(0, 60), (1.2, "cam")])] + grp("ps", [(420, 1005), (1330, 1010), (1600, 990)], "campamento13", [48, 128, 136], "idle", 6, k=1.0, wp=None, look={"each": [50, 130, 140]}), over=[razon(1)], cam=C("full", "push"), top=[T("los que más sabían de la guerra", w(30, "sabiendo", dt=-.1), size=50)], name="p_veteranos")
X(cut(31, "en la llamada"), 1536, "palacio", [tbl(960, 1016, 560, .9), fc("carlos36c", 960, 985, 580, 90, "write", look=None), fc("gallego", 1430, 1005, 560, 128, "idle", look=140), fc(K12("al", 2), 480, 1000, 560, 62, "idle")], over=[razon(1)], stamps=[(["1536"], wt(31, "1536"), 960, 130, 84)], cam=C("full", "push"), name="p_1536")
X(L1(31), 1536, "parch", top=[cite([("Ordenanza de Génova", w(31, "Ordenanza", dt=-.1)), ("«…el tercio de…»", w(31, "Génova", dt=.1))], 74, 440), src(*ORD, w(31, "firmada"))], key="paper", cam=C("wide", "push"), name="p_ordenanza")
X(L1(32), 1536, ("map", "eu16"), over=[pls(*mp("eu16", 9.19, 45.46), w(32, "Lombardía")), call(*mp("eu16", 9.19, 45.46), 1420, 800, "tercio de Lombardía", w(32, "Lombardía", dt=.1), 44)], stamps=[(["1534"], wt(32, "1534") - .1, 620, 170, 84)], cam=C("full", "push", None, (.58, .52)), name="p_lombardia")
X(cut(33, "de las"), 1536, "llano_it@morning", grp("lomb", [(420, 1010), (760, 1030), (1140, 1030), (1500, 1010)], "llano_it", [72, 84, 96, 108], "idle", 0, k=1.0, look="cam"), cam=C("wide", "push"), over=[razon(1)], name="p_mas_atras")
X(cut(33, "había hecho"), 1503, "llano_it@golden", [Rider3("granc", 960, 1010, 500, 76, "stand", coat="white", cloth=(120, 30, 36), look="cam", wp="estoque", arm="down")] + grp("es03", [(420, 1010), (640, 985), (1330, 985), (1540, 1010)], "llano_it", [70, 78, 102, 110], "idle", 0, k=1.0, look="cam"), tags=[("El Gran Capitán", "Gonzalo Fernández de Córdoba", wt(33, "Gran Capitán"))], cam=C("full", "push"), name="p_gran_capitan")
X(L1(33), 1503, "llano_it@sunset", grp("es03", [(420, 1010), (720, 1030), (1010, 1030)], "llano_it", 42, "thrust", 4, k=1.0, wp="pike", off=OFF) + [Rider3(K12("fr03", 0), 1500, 1000, 480, 222, "stand", coat="black", cloth=(44, 72, 150), rear_at=.7, rear_for=3.4)], over=[humo(0, 8, (620, 820), 90, (216, 186, 170))], cam=C("wide", "handheld"), gags=[("sfx", wt(33, "había hecho") + .7, "clash:2", .3)], name="p_reformas")
X(cut(34, "repartidos"), RC, "campo_alto@morning", under=[squadron(960, 600, 17, 9)], over=[razon(1)], top=[counter(960, 130, 0, 3000, w(34, "tres mil", dt=-.5), w(34, "tres mil", dt=.4), 100, pre="≈ ", suf=" hombres", box=True)], cam=C("wide", "pull"), name="p_tres_mil")
X(L1(34), RC, "campo_alto@morning", under=[squadron(960, 560, 15, 8, form=(Ab(9999.0), Ab(9999.9)), shot=False)], over=[razon(1)], top=[T("compañías de 250 a 300", w(34, "doscientos", dt=-.3), 970)], cam=C("wide", None), name="p_companias")
CU(cut(35, "con un"), RC, "maestre", "llano@morning", 82, "proud", .82, tags=[("El maestre de campo", "nombrado por el rey", wt(35, "maestre") - .2)], name="p_maestre")
X(L1(35), RC, "llano@morning", [fc("maestre", 700, 1020, 540, 66, "idle", look=70), fc("smayor", 1150, 1025, 550, 100, "staff")], tags=[("El sargento mayor", "su segundo", wt(35, "sargento"))], over=[razon(1)], cam=C("full", "push"), name="p_sargento_mayor")
X(L1(36), RC, "llano@golden", [fc("capitan", 960, 1035, 540, 88, "proud"), fc("alferez", 1330, 1015, 510, 104, "idle", wp=ESP), fc("tambor", 610, 1015, 480, 72, "drum")], under=[mass("pa", 14, 4, "llano", 160, 1760, 620, 820, 90, "idle", k=.85)], over=[razon(1)], cam=C("wide", "push"), gags=[("sfx", L0(36), "drums:1.8", .35)], name="p_capitan")
X(cut(37, "antiguamente"), JE, "despacho", [tbl(960, 1030, 600, .9), fc("londono13", 960, 1000, 600, 88, "write", look=None)], tags=[("Sancho de Londoño", "maestre de campo", wt(37, "Sancho"))], over=[razon(1)], cam=C("full", "push"), name="p_londono")
SQ3 = [squadron(400 + i * 560, 420, 9, 7, 46, 38, shot=False) for i in range(3)]
X(L1(37), JE, "campo_alto", under=[lambda pen, t, D: [_sq(pen, t, D) for i, _sq in enumerate(SQ3) if t > i * .3]], top=[cite([("«…eran tres mil soldados,", w(37, "tres mil", dt=-.3)), ("por lo cual se llamaban tercios»", w(37, "llamaban", dt=-.3))], 58, 830), src(*LON, w(37, "llamaban"), y=1024)], cam=C("wide", None), name="p_tres_mil_cita")
X(L1(38), NOW, "estudio16", [fc("host", 620, 1030, 590, 74, "shrug"), fig("guia", 1130, 1030, 560, 118, "talk", look=140), fig("abuelo", 1480, 1035, 560, 134, "think", look=60)], cam=C("full", "push"), key="interior", name="host_discuten")
X(L1(39), RC, "parch", top=[mermas(a0(39, -.6), [w(39, "casi"), w(39, "nunca", dt=.2), w(39, "completos", dt=-.1)]), T("casi nunca completos", w(39, "nunca", dt=-.2), 130)], key="paper", cam=C("wide", "push"), name="p_incompletos")
X(cut(40, "las deserciones"), RC, "hospital", bed13(620, 1010, 470, K12("enf", 1), 0) + bed13(1380, 1010, 470, K12("enf", 3), 0, blanket=(90, 110, 130)) + [fc("monja", 1000, 1000, 520, 84, "nurse", look=None)], cam=C("full", "push"), name="p_enfermedades")
X(cut(40, "y las batallas"), RC, "campamento13@night", [fig(K12("ps", 11), 900, 860, 330, 270, "idle", route=[(900, 880), (1010, 700)], hz=470, carry="sack", look=[(0, 90), (.6, 250)], wp=None), fc(K12("pa", 14), 460, 1010, 470, 60, "doze", wp="pike")], cam=C("wide", "push"), name="p_deserciones")
X(L1(40), RC, "llano_fl@storm", dead("ar", [(380, 880), (760, 960), (1220, 900), (1560, 990)], "llano_fl", 20) + [fc(K12("pa", 15), 960, 1010, 440, 80, "kneel", wp=None)], over=[humo(0, 10, (600, 880), 120)], cam=C("wide", "push"), name="p_batallas")
X(L1(41), RC, "llano@golden", grp("pa", [(420, 1005), (700, 1030), (1210, 1030), (1500, 1005)], "llano", [70, 80, 100, 110], "idle", 30, k=1.02, look="cam", scar=None) + [fc("romero", 955, 1042, 560, 90, "proud", wp=None)], over=[razon(1)], cam=C("full", "push", "low"), top=[T("un núcleo de veteranos", w(41, "núcleo", dt=-.1))], name="p_nucleo")
X(L1(42), RC, "campamento13@golden", [fc(K12("ar", 14), 800, 1025, 530, 80, "comrade", wp=None, sd=1), fc(K12("pa", 16), 1080, 1025, 530, 98, "comrade", wp=None, sd=-1)], over=[razon(1)], cam=C("full", "push"), name="p_no_solos")
X(cut(43, "que compartían"), RC, "campamento13@golden", [fc(K12(k_, 17 + i), x, g, h, p_, a_, wp=None, mouth="smile") for i, (k_, x, g, h, p_, a_) in enumerate((("ar", 400, 1000, 470, 62, "idle"), ("pa", 660, 1030, 510, 74, "tale"), ("mq", 960, 1040, 520, 90, "idle"), ("ps", 1260, 1030, 510, 104, "comrade"), ("ar", 1530, 1000, 470, 116, "idle")))], over=[razon(1)], cam=C("wide", "push"), top=[T("la camarada: 5 o 6 amigos", w(43, "camaradas", dt=-.1))], name="p_camaradas")
X(cut(43, "el alojamiento"), RC, "campamento13@bluehour", [fc(K12("ar", 14), 560, 1010, 480, 60, "eat", wp=None), fc(K12("mq", 19), 960, 1030, 500, 90, "drink", wp=None), fc(K12("pa", 16), 1370, 1010, 480, 120, "eat", wp=None)], over=[fire([(760, 930, 60), (1160, 930, 56)]), smoke([(760, 860, 50)], 80)], under=[lambda pen, t, D: humo16.glow(pen, 960, 960, 760, 120)], cam=C("full", "push"), name="p_comida")
X(cut(43, "y la campaña"), RC, "cuarto", bed13(560, 1000, 430, K12("ar", 14), 0) + bed13(1300, 1000, 430, K12("pa", 16), 0, blanket=(90, 110, 90)), key="candle", cam=C("full", "push"), name="p_alojamiento")
X(L1(43), RC, "llano@morning", marching("ar", "llano", 500, 3, 2, 700, 1050, 760, 1160, 14), cam=C("wide", "push"), over=[razon(1)], gags=[("sfx", wt(43, "y la campaña"), "march:1.6", .4)], name="p_campana")
X(cut(44, "porque sabían"), RC, "campamento13@golden", [fc("capitan", 1180, 1020, 540, 116, "proud", look=130), fc(K12("ar", 14), 620, 1000, 470, 70, "comrade", wp=None, sd=1), fc(K12("pa", 16), 850, 1000, 470, 84, "comrade", wp=None, sd=-1)], over=[razon(1)], cam=C("full", "push"), name="p_mandos")
X(L1(44), RC, "llano_fl@storm", [fc(K12("ar", 14), 860, 1025, 530, 74, "comrade", wp=None, sd=1, brow="focused", eyes="open", mouth="grit"), fc(K12("pa", 16), 1100, 1030, 520, 96, "hurt", wp=None, bandage=True)], under=[mass("fr57", 10, 2, "llano_fl", 260, 1660, 600, 660, 90, "idle", k=.8)], over=[humo(0, 10, (600, 860), 120)], cam=C("full", "handheld"), top=[T("no abandonar a un amigo", w(44, "abandonar", dt=-.2), 960)], name="p_amigos")


# ------------------------------------------------------------------ 45–72  razón 2: la pica y el fuego
X(L1(45), RC, "llano@morning", [fc(K12("pa", 20), 660, 1035, 540, 74, "idle"), fc(K12("mq", 5), 1260, 1035, 540, 106, "idle")], top=[rasgado(), carta(2, "La pica y el fuego", w(45, "táctica", dt=-.9), None)], cam=C("full", "push"), gags=[snd(45, "táctica", "file:ting", .3)], name="t_tactica")
X(cut(46, "la pica"), RC, "llano@morning", grp("pa", [(330, 1005), (560, 1025), (790, 1035)], "llano", [70, 76, 82], "idle", 20, k=1.0, look="cam") + grp("mq", [(1130, 1035), (1360, 1025), (1590, 1005)], "llano", [98, 104, 110], "idle", 6, k=1.0, look="cam"), over=[razon(2)], cam=C("wide", "push"), name="t_combinar")
X(L1(46), RC, "parch", [fc(K12("pa", 20), 560, 960, 560, 80, "idle", wp="pike"), fc(K12("ar", 22), 1360, 960, 560, 100, "idle", wp="arquebus", t_in=w(46, "el arma", dt=-.15))], top=[lab(560, 1012, "la pica", w(46, "la pica", dt=-.05), 54, box=True), lab(1360, 1012, "el arma de fuego", w(46, "el arma"), 54, box=True)], key="paper", cam=C("wide", "push"), name="t_dos_armas")
X(L1(47), RC, "parch", top=[pole(330, 600, 1590, 600, w(47, "lanza", dt=-.3), 1.0, 20, ticks=5, t_ticks=w(47, "varios", dt=-.3)), T("de 4 a 5 metros", w(47, "varios", dt=-.1), 830, 66), T("la pica", a0(47, .1), 230, 66)], key="paper", cam=C("wide", "push"), name="t_varios_metros")
X(cut(48, "creaban un"), RC, "llano@overcast", under=[mass("pa", 24, 8, "llano", 200, 1720, 590, 900, 90, "idle", k=.86)], over=[razon(2)], top=[T("un bloque compacto", w(48, "bloque", dt=-.2))], cam=C("wide", "push"), name="t_bloque")
X(cut(48, "contra el"), RC, "llano@overcast", grp("pa", [(300, 1000), (560, 1020), (830, 1035), (1100, 1035), (1370, 1020), (1630, 1000)], "llano", [76, 82, 87, 93, 98, 104], "guard", 20, k=1.05, look="cam", ang=8), under=[mass("pa", 18, 4, "llano", 160, 1760, 700, 880, 90, "idle", k=.86)], over=[razon(2)], cam=C("full", "push", "low"), gags=[("sfx", wt(48, "muro"), "clash:1", .3)], name="t_muro")
X(L1(48), RC, "llano@overcast", [Rider3(K12("fr57", 0), 1500, 980, 440, 214, "stand", coat="bay", cloth=(54, 82, 150), wp="estoque", arm="up", rear_at=1.3, rear_for=2.6), Rider3(K12("fr57", 5), 1180, 900, 380, 220, "stand", coat="grey", cloth=(54, 82, 150), wp="estoque", rear_at=.6, rear_for=3.0)] + grp("pa", [(330, 985), (560, 1010), (800, 1030)], "llano", [36, 38, 40], "guard", 26, k=1.05, ang=16), over=[humo(0, 7, (640, 820), 80), razon(2)], cam=C("wide", "handheld"), gags=[("sfx", wt(48, "caballería"), "gallop:2", .4)], name="t_caballeria")
X(L1(49), RC, "llano@golden", [Rider3(K12("fr57", 3), 900, 1010, 480, 56, "stand", coat="black", cloth=(54, 82, 150), wp="estoque", arm="down", look="cam", rear_at=w(49, "cargan", dt=-.2), rear_for=1.6, brow="fear"), Fig(K12("pa", 24), 1500, 1050, 600, 232, "guard", ang=14), Fig(K12("pa", 25), 330, 1050, 600, 308, "guard", ang=14)], over=[razon(2)], cam=C("full", "push"), name="t_no_cargan")
hostx(L1(50), "refuse", .84, 84, mouth="talk", name="host_no_iguales")
X(cut(51, "que formaba"), RC, "llano@morning", [fc(K12("pa", 3), 960, 1050, 640, 80, "idle", wp="pike")], over=[call(985, 640, 1310, 430, "peto y espaldar", w(51, "armadura"), 44), call(930, 500, 590, 430, "morrión", w(51, "más"), 44), call(1010, 830, 1330, 740, "escarcelas", w(51, "completa"), 44), razon(2)], cam=C("full", "push"), tags=[("El coselete", "4 escudos al mes", wt(51, "coselete"))], name="t_coselete")
X(L1(51), RC, "campo_alto@morning", under=[squadron(960, 540, 15, 8, shot=False)], top=[T("las primeras filas", w(51, "primeras", dt=-.1), 870)], over=[lambda pen, t, D: pen.line([(560, 545), (1360, 545), (1360, 668), (560, 668), (560, 545)], RED_, 9 + 2 * math.sin(t * 7)) if t > lo(w(51, "primeras")) else None, razon(2)], cam=C("wide", None), name="t_primeras_filas")
X(L1(52), RC, "llano@morning", [fc("cabo", 960, 1050, 640, 82, "idle", wp="pike")], over=[call(920, 500, 590, 430, "casco", w(52, "casco"), 44), call(960, 590, 1310, 430, "gola", w(52, "cuello"), 44), call(990, 690, 1300, 650, "a veces, un peto", w(52, "peto", dt=-.3), 44), razon(2)], cam=C("full", "push"), tags=[("La pica seca", "3 escudos al mes", wt(52, "pica seca"))], name="t_pica_seca")
X(L1(53), RC, "parch", [fc(K12("pa", 3), 560, 930, 450, 78, "manos", wp=None, mouth="smile", at=.1), fc("cabo", 1360, 930, 440, 102, "manos", wp=None, at=.1, brow="sad")], top=[escudos(560, 210, 4, w(53, "supuesto"), 46, .12), escudos(1360, 210, 3, w(53, "coselete", dt=-.1), 46, .12)], key="paper", cam=C("wide", "push"), gags=[snd(53, "coselete", "monedas:4", .4)], name="t_cobraba_mas")
X(L1(54), RC, "llano@overcast", grp("pa", [(360, 1000), (660, 1025), (960, 1035), (1270, 1025), (1570, 1000)], "llano", [74, 82, 90, 98, 106], "idle", 40, k=1.0, look="cam", brow="worried") + [fig(K12("ps", 9), 1130, 960, 430, 96, "idle", fall_at=w(54, "disparos", dt=-.1), wp=None)], under=[mass("pa", 18, 3, "llano", 200, 1720, 660, 820, 90, "idle", k=.86)], over=[lambda pen, t, D: [pen.line([(1900 - 2600 * u, 300 + i * 90), (1980 - 2600 * u, 292 + i * 90)], (90, 70, 60, 170), 5) for i in range(6) for u in [((t * 1.1 + i * .17) % 1)] if t > lo(w(54, "vulnerable"))], razon(2)], cam=C("wide", "handheld"), gags=[("sfx", wt(54, "disparos") - .2, "gun:2", .35)], name="t_vulnerable")
X(L1(55), RC, "llano@morning", [fc(K12("ar", 24 + i), x, g, H12("llano", g, 1.0), 90, "idle", route=[(x, g), (x2, 1040)], hz=500, run=True) for i, (x, x2, g) in enumerate(((820, 480, 760), (960, 960, 740), (1100, 1440, 760)))], under=[mass("pa", 18, 3, "llano", 200, 1720, 600, 700, 90, "idle", k=.86)], over=[razon(2)], cam=C("wide", "push"), top=[T("los arcabuceros", w(55, "arcabuceros", dt=-.2))], name="t_arcabuceros")
MGA = [ring(x, y, 145, 118, w(56, "mangas", dt=-.1)) for x in (520, 1400) for y in (345, 640)]
X(L1(56), RC, "campo_alto@morning", under=[squadron(960, 560, 13, 8)], top=[T("mangas", w(56, "mangas", dt=-.1), 130, 66), T("en las esquinas", w(56, "esquinas", dt=-.2), 960)], over=[*MGA, razon(2)], cam=C("wide", None), name="t_mangas")
X(cut(57, "se refugiaban"), RC, "llano@overcast", [fig(K12("ar", 30 + i), x, g, H12("llano", g, 1.05), p_, "aim", fires=[f_]) for i, (x, g, p_, f_) in enumerate(((420, 990, 62, .25), (780, 1025, 72, .75), (1160, 1025, 108, .45), (1520, 990, 118, 1.05)))], under=[mass("fr57", 12, 2, "llano", 260, 1660, 590, 640, 90, "idle", start=3, k=.8), mass("pa", 9, 2, "llano", 560, 1360, 720, 780, 90, "idle", k=.86)], over=[humo(1.4, 9, (620, 820), 110), razon(2)], cam=C("full", "push"), gags=gun(L0(57) + .25, L0(57) + .45, L0(57) + .75, L0(57) + 1.05), name="t_disparaban")
X(L1(57), RC, "llano@overcast", grp("pa", [(330, 1035), (640, 1045), (1290, 1045), (1590, 1035)], "llano", [78, 84, 96, 102], "guard", 44, k=1.08, look="cam", ang=10) + [fc(K12("ar", 31), 850, 960, 440, 70, "aim", fires=[-.2]), fc(K12("ar", 33), 1080, 960, 440, 110, "aim", fires=[-.6])], over=[humo(0, 8, (600, 780), 100), razon(2)], cam=C("full", "push"), top=[T("detrás de las picas, a recargar", w(57, "recargar", dt=-.6), size=50)], name="t_recargar")
X(L1(58), RC, "campo_alto@golden", under=[squadron(960, 520, 13, 8, march=26)], over=[ghost_castle(960, 540, 700, 330, w(58, "fortaleza", dt=-.3), w(58, "fortaleza", dt=.15)), razon(2)], cam=C("wide", None), top=[T("una fortaleza que camina", w(58, "caminaba", dt=-.2), 975)], gags=[("sfx", L0(58), "march:2.6", .4)], name="t_fortaleza")
X(L1(59), RC, "llano@morning", [fc(K12("pa", 50), 480, 1040, 560, 72, "guard", ang=12), fc(K12("pa", 51), 1440, 1040, 560, 108, "guard", ang=12), fc(K12("ar", 32), 960, 1000, 490, 90, "aim", fires=[-.4])], over=[razon(2)], cam=C("full", "push"), name="t_protegian")
X(L1(60), RC, "llano@overcast", [fig(K12("mq", 4 + i), x, g, H12("llano", g, 1.08), p_, "musket", fires=[f_]) for i, (x, g, p_, f_) in enumerate(((420, 1010, 36, .35), (700, 1035, 38, .8)))] + [fig(K12("fr57", 8 + i), x, g, H12("llano", g, 1.0), 220, "idle", fall_at=f_) for i, (x, g, f_) in enumerate(((1280, 800, .6), (1480, 860, 1.05), (1680, 790, 1.35)))], under=[mass("fr57", 8, 2, "llano", 1100, 1850, 640, 700, 200, "idle", start=2, k=.82)], over=[humo(.9, 8, (640, 820), 100), razon(2)], cam=C("wide", "handheld"), gags=gun(L0(60) + .35, L0(60) + .8), name="t_destrozaban")
SQE = [squadron(520, 330, 9, 5, 42, 34, scale=.86), squadron(1400, 330, 9, 5, 42, 34, scale=.86, seed=9), squadron(960, 640, 9, 5, 42, 34, scale=.92, seed=11)]
X(L1(61), RC, "campo_alto@morning", under=[*SQE], over=[cruzado(w(61, "fuego", dt=-.7)), razon(2)], cam=C("wide", None), top=[T("fuego cruzado", w(61, "fuego", dt=-.2), 960, 62)], gags=gun(wt(61, "fuego") - .4, wt(61, "fuego") - .1, wt(61, "cruzado")), name="t_escalonados")
X(L1(63), RC, "parch", top=[proporcion([("hacia 1536", 16, 6, a0(62, .1)), ("hacia 1570", 12, 10, w(63, "Cada")), ("siglo XVII", 7, 15, w(63, "menos", dt=-.5))])], key="paper", cam=C("wide", "push"), name="t_proporcion")
X(cut(64, "empezó"), 1567, "malinas@morning", [Rider3("alba68", 960, 1010, 470, 80, "stand", coat="black", cloth=(120, 30, 34), look="cam", wp=None)] + grp("mq", [(420, 1010), (1500, 1010)], "malinas", [70, 110], "idle", 10, k=1.0, look="cam"), over=[razon(2)], stamps=[(["1567"], wt(64, "1567"), 1560, 160, 84)], tags=[("El duque de Alba", "en Flandes", wt(64, "duque"))], cam=C("full", "push"), name="t_1567")
X(cut(64, "capaz de"), 1567, "llano_fl@morning", [fc(K12("mq", 2), 700, 1040, 560, 58, "musket", fires=[3.4]), fc(K12("ar", 20), 1340, 1030, 520, 100, "idle")], over=[call(770, 600, 930, 380, "mosquete y horquilla", w(64, "mosquete"), 44), call(1390, 560, 1480, 380, "arcabuz", w(64, "arcabuz", dt=-.1), 44), razon(2)], cam=C("full", "push"), name="t_mosquete")
def breast(at):
    """a breastplate and the ball that goes through it"""
    def f(pen, t, D):
        x, y = 1150, 540; pen.poly([(x - 190, y - 250), (x - 90, y - 300), (x + 90, y - 300), (x + 190, y - 250), (x + 230, y - 90), (x + 200, y + 190), (x, y + 290), (x - 200, y + 190), (x - 230, y - 90)], fill=(168, 174, 186), outline=OUT, w=9); pen.poly([(x + 20, y - 290), (x + 90, y - 300), (x + 190, y - 250), (x + 230, y - 90), (x + 200, y + 190), (x + 40, y + 270)], fill=(136, 142, 156), outline=None, w=0); pen.line([(x, y - 294), (x, y + 280)], (106, 112, 126), 6); u = (t - lo(at)) / .22
        if 0 <= u < 1: bx = lerp(200, x - 60, u); pen.line([(bx - 160, y - 40), (bx, y - 40)], (120, 100, 90, 140), 16); pen.ellipse(bx, y - 40, 20, 20, fill=(70, 66, 70), outline=OUT, w=4)
        if u >= 1:
            q = min(1, (u - 1) / .6); humo16.puff(pen, x - 60, y - 40, 90 + 90 * q, 180 * (1 - q)); pen.poly([(x - 60 + math.cos(a) * r_, y - 40 + math.sin(a) * r_) for a, r_ in [(i * math.pi / 8, 58 if i % 2 else 30) for i in range(16)]], fill=(40, 34, 36), outline=OUT, w=6); [pen.line([(x - 60 + math.cos(a) * 60, y - 40 + math.sin(a) * 60), (x - 60 + math.cos(a + .1) * 120, y - 40 + math.sin(a + .1) * 120)], (90, 94, 106), 6) for a in (.4, 1.7, 2.9, 4.1, 5.4)]
    return f
X(L1(64), 1567, "parch", top=[breast(w(64, "atravesar", dt=.1)), T("atraviesa armaduras", w(64, "atravesar", dt=.2), 960, 60)], key="paper", cam=C("wide", "push"), gags=gun(wt(64, "atravesar") + .05), name="t_atraviesa")
X(cut(65, "llegó"), PV, "parque16@fog", grp("lomb", [(420, 1005), (760, 1030), (1160, 1030), (1500, 1005)], "parque16", [66, 80, 100, 114], "aim", 10, k=1.05, wp="arquebus", look="cam"), over=[niebla(8, (440, 760), 100), razon(2)], cam=C("full", "push"), name="t_demostracion")
X(L1(65), PV, "parch", top=[timeline(540, 1520, 1540, [(1525, "Pavía", w(65, "antes", dt=-.1), True), (1536, "los tercios", w(65, "oficialmente", dt=-.2), True)], w(65, "llegó", dt=-.3), w(65, "antes", dt=.3))], key="paper", cam=C("wide", "push"), name="t_antes")
PA = mp("eu16", 9.16, 45.19)
X(cut(66, "el rey de"), PV, ("map", "eu16"), over=[pls(*PA, w(66, "Pavía")), lab(PA[0], PA[1] - 62, "Pavía", w(66, "Pavía"), 44, box=True)], stamps=[(["24 de febrero de 1525"], a0(66, .2), 700, 960, 66)], cam=C("full", "push", None, (.58, .5)), name="t_pavia_mapa")
X(cut(66, "cargó"), PV, "parque16@morning", [Rider3("francisco13", 960, 1015, 520, 80, "stand", coat="white", cloth=(44, 72, 150), look="cam", wp="lance", couch=False)] + [Rider3(K12("fr03", i), x, 970, 440, p_, "stand", coat=c_, cloth=(44, 72, 150), wp="lance", couch=False) for i, (x, p_, c_) in enumerate(((430, 66, "bay"), (1500, 112, "black")))], tags=[("Francisco I", "rey de Francia", wt(66, "Francisco"))], over=[razon(2)], cam=C("full", "push"), name="t_francisco")
X(L1(66), PV, "parque16@morning", [Rider3(K12("fr03", 2 + i), x, 700, 230, 90, "gallop", route=[(x, 640), (x2, 1040)], hz=450, coat=c_, cloth=(44, 72, 150), wp="lance") for i, (x, x2, c_) in enumerate(((700, 260, "bay"), (860, 700, "black"), (1040, 1220, "grey"), (1200, 1640, "bay")))], over=[humo(0, 7, (900, 1040), 70, (196, 176, 146)), razon(2)], cam=C("wide", "handheld", "low"), gags=[("sfx", wt(66, "cargó"), "gallop:4", .6)], top=[T("la caballería más prestigiosa de Europa", w(66, "prestigiosa", dt=-.3), size=50)], name="t_carga")
X(cut(67, "rodeados"), PV, "parque16@fog", [Rider3(K12("fr03", 2), 760, 900, 400, 60, "stand", coat="bay", cloth=(44, 72, 150), wp="lance", couch=False, rear_at=.5, rear_for=1.4), Rider3(K12("fr03", 4), 1200, 960, 440, 130, "stand", coat="grey", cloth=(44, 72, 150), wp="estoque")], over=[niebla(7, (450, 720), 90), razon(2)], cam=C("full", "handheld"), name="t_atrapados")
X(L1(67), PV, "parque16@fog", [Rider3(K12("fr03", 2), 960, 860, 360, 84, "stand", coat="bay", cloth=(44, 72, 150), wp="estoque", rear_at=.8, rear_for=2.0), fig(K12("lomb", 20), 330, 1030, 520, 30, "guard", wp="pike"), fig(K12("lomb", 21), 560, 1040, 530, 34, "guard", wp="pike"), fig(K12("lomb", 22), 1600, 1030, 520, 150, "aim", wp="arquebus", fires=[w(67, "arcabuceros")]), fig(K12("lomb", 23), 1380, 1045, 530, 146, "aim", wp="arquebus", fires=[w(67, "arcabuceros", dt=.35)])], over=[niebla(6, (450, 700), 80), razon(2)], cam=C("full", "push"), gags=gun(wt(67, "arcabuceros"), wt(67, "arcabuceros") + .35), name="t_rodeados")
X(L1(68), PV, "parque16@fog", [Rider3(K12("fr03", 2 + i), x, g, H12("parque16", g, .92), p_, "stand", coat=c_, cloth=(44, 72, 150), wp=None, fall_at=f_) for i, (x, g, p_, c_, f_) in enumerate(((560, 880, 60, "bay", .2), (1000, 960, 90, "black", .7), (1440, 890, 120, "grey", 1.15)))], over=[humo(0, 8, (640, 860), 110), razon(2)], cam=C("full", "handheld"), gags=gun(L0(68) + .2, L0(68) + .7, L0(68) + 1.1), name="t_cayendo")
X(cut(69, "herido"), PV, "parque16@overcast", [Rider3(None, 600, 960, 460, 30, "stand", coat="white", cloth=(44, 72, 150), fall_at=-9), fc("francisco13", 1080, 1030, 530, 92, "kneel", wp=None, brow="sad")], over=[humo(0, 7, (620, 820), 90), razon(2)], cam=C("full", "push"), name="t_rey_suelo")
X(L1(69), PV, "parque16@overcast", [fc("francisco13", 960, 1030, 560, 88, "hurt", wp=None), fig(K12("lomb", 20), 560, 1010, 510, 54, "guard", wp="estoque", look=44), fig(K12("lomb", 24), 1370, 1010, 510, 126, "guard", wp="estoque", look=136)], over=[razon(2)], cam=C("full", "push"), top=[T("herido y prisionero", w(69, "prisionero", dt=-.4))], name="t_prisionero")
X(cut(70, "que lo había"), PV, "cuarto", [tbl(960, 1030, 580, .9), fc("francisco13", 960, 1000, 580, 88, "write", wp=None, look=None)], key="candle", cam=C("full", "push"), name="t_cautiverio")
X(L1(70), PV, "parch", top=[cite([("«De todo no me ha quedado", w(70, "perdido", dt=-.4)), ("más que el honor y la vida»", w(70, "salvo", dt=-.1))], 66, 470), src("Carta de Francisco I a su madre, Luisa de Saboya", "1525 · traducida del francés", w(70, "honor"))], key="paper", cam=C("wide", "push"), name="t_carta")
X(L1(71), PV, "parque16@golden", [fc("francisco13", 960, 1035, 540, 88, "chained", wp=None)] + grp("lomb", [(400, 1005), (660, 1025), (1260, 1025), (1520, 1005)], "parque16", [68, 78, 102, 112], "idle", 26, k=1.02, look="cam", mouth="smirk"), over=[razon(2)], cam=C("full", "push"), name="t_soldados_a_pie")
X(L1(72), PV, ("map", "eu16"), over=[growring(*PA, a0(72, -.3))], cam=C("wide", "push", None, (.55, .45)), gags=[snd(72, "nota", "file:sting", .3)], name="t_tomo_nota")

# ------------------------------------------------------------------ 73–93  razón 3: ganaban
X(L1(73), RC, "llano@golden", grp("pa", [(420, 1010), (700, 1030), (1220, 1030), (1500, 1010)], "llano", [70, 80, 100, 110], "cheer", 60, k=1.0, wp=None) + [fc("alferez", 960, 1040, 540, 90, "idle", wp=ESP, mouth="laugh")], top=[rasgado(), carta(3, "Ganaban", w(73, "ganaban", dt=-.7), None)], cam=C("wide", "push"), gags=[snd(73, "ganaban", "file:ting", .3)], name="v_ganaban")
X(L1(74), RC, "llano@sunset", [fc("capitan", 960, 1035, 550, 86, "point", el=.80, side=.5, say=True, wp=None)] + grp("ar", [(480, 1005), (1440, 1005)], "llano", [70, 110], "idle", 40, k=1.0, look="cam"), over=[humo(0, 8, (620, 820), 80, (226, 186, 164)), razon(3)], cam=C("full", "push"), name="v_imposible")
X(cut(75, "un ejército"), JE, ("map", "fl16"), over=[pls(*JM, w(75, "Jemmingen"))], stamps=[(["Jemmingen, 1568"], wt(75, "Jemmingen"), 560, 235, 62)], cam=C("full", "push", None, (.6, .3)), name="v_jemmingen")
X(L1(75), JE, "parch", top=[dots(620, 560, 600, 30, 9, 28, (206, 120, 50), w(75, "un ejército", dt=-.1), .9), dots(1440, 560, 8, 4, 20, 80, (176, 40, 36), w(75, "ocho", dt=-.2), .4), lab(620, 930, "≈ 6.000 rebeldes", w(75, "aniquilado", dt=-.2), 50, box=True), lab(1440, 930, "8 españoles", w(75, "ocho"), 50, box=True), T("bajas en Jemmingen", w(75, "un ejército", dt=-.1), 130)], key="paper", cam=C("wide", "push"), name="v_ocho")
MO = mp("fl16", 5.88, 51.75)
X(cut(76, "unos cinco"), MK, ("map", "fl16"), over=[pls(*MO, w(76, "Mookerheyde"))], stamps=[(["Mookerheyde, 1574"], wt(76, "1574"), 1000, 950, 62)], cam=C("full", "push", None, (.52, .5)), name="v_mook_mapa")
X(cut(76, "y ochocientos"), MK, "mook@morning", grp("pa", [(380, 1005), (700, 1030), (1240, 1030), (1560, 1005)], "mook", [70, 80, 100, 110], "idle", 64, k=1.0, look="cam") + [fc("alferez", 965, 1040, 520, 90, "idle", wp=ESP)], under=[mass("pa", 20, 4, "mook", 80, 1840, 600, 800, 90, "idle", k=.82)], over=[razon(3)], top=[counter(960, 130, 0, 5000, w(76, "cinco"), w(76, "infantes", dt=.2), 84, pre="≈ ", suf=" infantes", box=True)], cam=C("wide", "push"), name="v_cinco_mil")
X(cut(76, "se enfrentaron"), MK, "mook@morning", [Rider3(K12("her", i), x, 720, 250, 90, "trot", route=[(x, 660), (x2, 1030)], hz=460, coat=c_, cloth=(150, 44, 40), wp="lance", couch=False) for i, (x, x2, c_) in enumerate(((760, 420, "bay"), (960, 960, "black"), (1160, 1500, "grey")))], over=[razon(3)], top=[counter(960, 130, 0, 800, w(76, "ochocientos", dt=-.1), w(76, "jinetes"), 84, suf=" jinetes", box=True)], cam=C("wide", "push"), gags=[("sfx", wt(76, "ochocientos"), "gallop:1.6", .45)], name="v_jinetes")
X(L1(76), MK, "mook@overcast", fight("mook", [(520, 960, 30, 0, w(76, "rebelde", dt=-.4)), (1010, 1010, 60, None, 9), (1500, 950, 140, 0, w(76, "algo"))], es="pa", tr="hol", k=1.02), under=[mass("pa", 10, 3, "mook", 40, 760, 600, 720, 20, "guard", k=.8), mass("hol", 12, 3, "mook", 1160, 1900, 600, 720, 160, "guard", k=.8)], over=[humo(0, 11, (580, 840), 120), razon(3)], cam=C("wide", "handheld"), gags=[("sfx", wt(76, "enfrentaron"), "clash:3", .5)], name="v_mook")
X(cut(77, "y sus dos"), MK, "mook@storm", dead("hol", [(300, 820), (560, 960), (880, 860), (1250, 980), (1560, 850), (1760, 960)], "mook", 30) + [fig(K12("holc", 5), 1040, 780, 300, 250, "idle", wp=None, hp=20)], over=[humo(0, 9, (580, 820), 110), razon(3)], top=[counter(1080, 130, 0, 3000, w(77, "tres mil", dt=-.4), w(77, "bajas"), 84, pre="≈ ", suf=" bajas rebeldes", box=True)], cam=C("wide", "push"), name="v_tres_mil")
X(L1(77), MK, "mook@storm", [Rider3("nassau", 700, 1000, 470, 66, "stand", coat="black", cloth=(60, 50, 56), look="cam", wp="estoque", arm="up"), Rider3("enrique_n", 1240, 1000, 460, 112, "stand", coat="bay", cloth=(60, 72, 100), look="cam", wp="estoque", arm="up", fall_at=w(77, "murieron"))], tags=[("Luis y Enrique de Nassau", "los dos comandantes", wt(77, "Luis"))], over=[humo(0, 8, (620, 840), 110), razon(3)], cam=C("full", "handheld"), name="v_nassau")
X(L1(78), MK, "mook@fog", [fig(K12("hol", 14), 720, 1010, 470, 250, "look_far", wp=None), fig(K12("hol", 16), 1230, 960, 420, 290, "mira", wp=None)], over=[niebla(11, (480, 940), 130), razon(3)], cam=C("wide", "push"), top=[T("nunca se encontraron", w(78, "nunca", dt=-.1))], name="v_nunca")
X(L1(79), MK, "parch", top=[dots(620, 540, 300, 25, 11, 33, (206, 120, 50), a0(79, -.2), .6), dots(1440, 540, 15, 5, 17, 62, (176, 40, 36), w(79, "ciento", dt=-.2), .4), lab(620, 850, "3.000", a0(79, .1), 60, box=True), lab(1440, 850, "150", w(79, "ciento"), 60, box=True), lab(960, 950, "un punto = 10 hombres", a0(79, .3), 38)], key="paper", cam=C("wide", "push"), name="v_ciento_cincuenta")
MU = mp("eu16", 13.22, 51.43)
X(cut(80, "el emperador"), MB, ("map", "eu16"), over=[pls(*MU, w(80, "Mühlberg")), lab(MU[0], MU[1] - 66, "Mühlberg", w(80, "Mühlberg"), 44, box=True)], stamps=[(["1547"], wt(80, "1547"), 620, 170, 84)], cam=C("full", "push", None, (.64, .32)), name="v_muhlberg")
X(cut(80, "se enfrentaba"), MB, "elba@morning", [Rider3("carlos47", 960, 1000, 470, 76, "stand", coat="black", cloth=(150, 34, 36), look="cam", wp="lance", couch=False)], tags=[("Carlos V", "emperador", wt(80, "Carlos"))], over=[razon(3)], cam=C("full", "push"), name="v_carlos")
X(L1(80), MB, "llano@morning", grp("saj", [(460, 1010), (1450, 1010)], "llano", [70, 110], "idle", 0, k=1.0, look="cam") + [fc("juanfed", 960, 1040, 540, 88, "proud"), fc(K12("saj", 3), 1220, 1010, 500, 100, "idle", wp=("flag", ((230, 200, 90), "stripe", (44, 42, 48))))], under=[mass("saj", 16, 3, "llano", 100, 1820, 620, 780, 90, "idle", k=.82)], over=[razon(3)], cam=C("full", "push"), top=[T("los príncipes protestantes", w(80, "príncipes", dt=-.1))], name="v_protestantes")
X(L1(81), MB, "elba@morning", [fig(K12("lomb", 1), 480, 1010, 460, 290, "look_far", wp=None), fig("alba47", 1420, 1020, 480, 250, "idle", wp=None)], over=[waves(560, 40), razon(3)], cam=C("wide", "push"), top=[T("el río Elba", w(81, "Elba", dt=-.3))], name="v_elba")
X(cut(82, "cruzaron"), MB, "elba@fog", [fig(K12(("lomb", "it", "lomb")[i], 2 + i), x, g, H12("elba", g, 1.2), 280 - i * 8, "idle", wp=None, look=250) for i, (x, g) in enumerate(((560, 1000), (900, 1020), (1290, 1000)))], over=[niebla(11, (440, 900), 130), razon(3)], cam=C("wide", "push"), top=[T("al amanecer, bajo la niebla", a0(82, .2), 950)], name="v_niebla")
X(cut(82, "y acabaron"), MB, "orilla@fog", swimmers(("lomb", "it"), 5, "orilla", 460, 1460, 690, 880, 6, 5, 1.15), over=[niebla(9, (420, 720), 110), waves(560, 40), razon(3)], cam=C("full", "handheld", "low"), gags=[snd(82, "cruzaron", "splash:1", .5), snd(82, "nado", "splash:2", .4)], name="v_nadan")
X(L1(82), MB, "llano@fog", [fig(K12("lomb", 5), 760, 1030, 520, 30, "thrust", wp="estoque"), fig(K12("saj", 6), 1080, 1020, 500, 210, "idle", wp=None, fall_at=w(82, "centinelas", dt=-.1)), fig(K12("it", 7), 1500, 960, 430, 150, "slash", wp="estoque"), fig(K12("saj", 7), 1300, 950, 430, 330, "parry", wp="estoque")], over=[niebla(8, (520, 960), 110), razon(3)], cam=C("full", "handheld"), gags=[snd(82, "acabaron", "clash:1", .4)], name="v_centinelas")
two(L1(83), MB, "elba@fog", ("campesino", "point", dict(say=True, el=.70, side=-.7)), ("alba47", "idle", dict(brow="focused", wp=None)), size=.60, focus=(.3, .6), top=[T("un vado", w(83, "vado", dt=-.1), size=60)], name="v_vado")
X(cut(84, "y la batalla"), MB, "orilla@morning", [Rider3(K12("her", i), x, 760, 330, 90, "walk", route=[(x, 740), (x + (x - 960) * .25, 960)], hz=400, coat=c_, wp="estoque", arm="up", pace=.9) for i, (x, c_) in enumerate(((560, "bay"), (960, "black"), (1380, "grey")))], over=[waves(470, 50), razon(3)], cam=C("full", "push"), gags=[("sfx", L0(84) + .2, "splash:2", .4)], name="v_paso")
X(L1(84), MB, "llano@sunset", [fc("juanfed_h", 960, 1035, 560, 86, "hurt", wp=None), fig(K12("lomb", 10), 560, 1010, 510, 58, "guard", wp="estoque", look=44), fig(K12("her", 4), 1370, 1010, 510, 124, "guard", wp="estoque", look=136)], tags=[("Juan Federico", "príncipe elector de Sajonia", wt(84, "elector"))], over=[razon(3)], cam=C("full", "push"), top=[T("herido en la cara y prisionero", w(84, "herido", dt=-.1), size=50)], name="v_elector")
X(L1(85), MB, "llano@sunset", grp("lomb", [(420, 1010), (1500, 1010)], "llano", [66, 114], "cheer", 4, k=1.0, wp=None) + [fc("alba47", 960, 1035, 540, 88, "proud", wp=None)] + grp("it", [(700, 1000), (1230, 1000)], "llano", [78, 102], "cheer", 12, k=1.0, wp=None), over=[razon(3)], top=[T("unas pocas decenas de bajas", w(85, "pocas", dt=-.1))], cam=C("wide", "push"), name="v_pocas_decenas")
hostx(cut(86, "y los historiadores"), "talk", .82, 82, brow="skeptic", top=[T("cifras del bando vencedor", w(86, "vencedor", dt=-.6))], name="host_honestidad")
X(L1(86), NOW, "estudio16", [fig("guia", 620, 1010, 560, 60, "talk", look=30), fig("abuelo", 1330, 1010, 560, 122, "think", look=60), tbl(960, 1035, 560, 1.2)], cam=C("full", "push"), key="interior", name="v_discuten")
X(L1(87), NOW, "parch", top=[bars12([("Jemmingen", 6000, 6000, a0(87, .1), (206, 120, 50)), ("españoles", 8, 8, a0(87, .4), (176, 40, 36)), ("Mook", 3000, 3000, a0(87, .9), (206, 120, 50)), ("españoles ", 150, 150, a0(87, 1.2), (176, 40, 36))], 620, 330, 900, 130, 6500), T("el patrón es claro", w(87, "patrón", dt=-.1), 130, 60)], key="paper", cam=C("wide", "push"), name="v_patron")
X(L1(88), RC, "llano@overcast", [fig(K12("fr57", 20 + i), x, 620, 104, 90, "idle", route=[(x, 620), (x2, 1100)], hz=500, run=True, wp=None, brow="fear", eyes="wide") for i, (x, x2) in enumerate(((780, 300), (900, 760), (1020, 1200), (1140, 1640)))], under=[mass("pa", 22, 3, "llano", 60, 1860, 580, 660, 90, "idle", march="walk", vel=14, k=.82)], over=[humo(0, 8, (600, 760), 100), razon(3)], cam=C("wide", "handheld"), gags=[("sfx", L0(88), "march:3", .45)], name="v_aplastante")
X(L1(89), RC, ("map", "eu16"), over=[growring(*mp("eu16", 4.6, 51), a0(89)), growring(*mp("eu16", 9.2, 45.4), a0(89, .5))], cam=C("wide", "push"), top=[T("la fama corría", w(89, "corría", dt=-.2), 900)], name="v_fama")
X(L1(90), 1545, "campamento13@golden", [fc(K12("lan", i), x, g, H12("campamento13", g, 1.05), p_, a_, wp=w_) for i, (x, g, p_, a_, w_) in enumerate(((380, 1005, 66, "idle", "pike"), (690, 1030, 76, "idle", "halberd"), (1010, 1040, 90, "toast", None), (1310, 1030, 102, "drink", None), (1600, 1005, 114, "idle", "pike")))], over=[razon(3)], cam=C("wide", "push"), top=[T("los lansquenetes alemanes", w(90, "lansquenetes", dt=-.2))], name="v_lansquenetes")
X(cut(91, "pero ni"), 1545, "campamento13@golden", [fc(K12("lan", 2), 960, 1030, 520, 88, "pray", wp=None)] + grp("lan", [(520, 1010), (1420, 1010)], "campamento13", [70, 112], "pray", 5, k=1.05, wp=None), over=[razon(3)], cam=C("full", "push"), top=[T("«cien años de guerra…", w(91, "cien", dt=-.1), size=62)], name="v_cien_anos")
CU(L1(91), 1545, K12("lan", 2), "campamento13@golden", 86, "refuse", .84, wp=None, brow="fear", top=[T("…y ni un día de batalla»", w(91, "ni", dt=-.05), size=62)], name="v_ni_un_dia")
X(L1(92), 1545, "campamento13@golden", [fc(K12("lan", 2), 760, 1030, 540, 76, "manos", wp=None, at=.1, mouth="smile"), fc(K12("lan", 7), 1180, 1030, 530, 100, "shrug", wp=None)], over=[razon(3)], top=[escudos(760, 200, 5, w(92, "cobrar", dt=-.1), 44, .1)], cam=C("full", "push"), gags=[snd(92, "cobrar", "monedas:5", .4)], name="v_cobrar")
X(L1(93), RC, "llano@storm", grp("pa", [(300, 1005), (560, 1025), (830, 1040), (1100, 1040), (1370, 1025), (1630, 1005)], "llano", [76, 82, 87, 93, 98, 104], "guard", 70, k=1.08, look="cam", ang=6, brow="angry"), under=[mass("pa", 20, 4, "llano", 100, 1820, 660, 860, 90, "idle", k=.86)], over=[razon(3)], cam=C("full", "push", "low"), gags=[snd(93, "tercios", "drums:2", .5)], name="v_de_verdad")

# ------------------------------------------------------------------ 94–98  el canal
hostx(L1(94), "talk", .82, 80, mouth="smile", name="host_una_cosa")
X(L1(95), NOW, "estudio16", [fc("host", 720, 1030, 600, 78, "wave"), fc("guia", 1250, 1030, 560, 106, "wave", mouth="smile")], cam=C("full", "push"), key="interior", name="host_bienvenido")
X(cut(96, "y si has"), NOW, "parch", top=[cover(420, 520, ["LOS SUCESOS", "de Flandes", "y Francia"], "Alonso Vázquez", "s. XVI", a0(96, .2), -.05), cover(960, 500, ["GUERRA", "DE FLANDES"], "Famiano Strada", "s. XVII", w(96, "fuentes", dt=-.4), .02), cover(1500, 520, ["DISCURSO", "sobre la", "disciplina militar"], "Sancho de Londoño", "1568", w(96, "mapas", dt=-.2), .05)], key="paper", cam=C("wide", "push"), name="c_fuentes")
hostx(L1(96), "talk", .84, 86, mouth="smile", name="host_para_ti")
X(cut(97, "porque subimos"), NOW, "parch", top=[sub_card], key="paper", gags=[snd(97, "suscríbete", "file:pop", .4), snd(97, "campanita", "file:ting", .4)], name="c_suscribete")
X(L1(97), NOW, "estudio16", [fc("host", 640, 1030, 600, 76, "thumbs"), fc("guia", 1080, 1030, 560, 94, "cheer"), fc("abuelo", 1450, 1035, 570, 108, "thumbs")], cam=C("full", "push"), key="interior", name="host_creciendo")
X(L1(98), EM, "llano_fl@sunset", [fc("bobadilla", 960, 1040, 560, 88, "salute", wp=None, at=w(98, "honor", dt=-.2))] + grp("sit", [(520, 1010), (1420, 1010)], "llano_fl", [72, 108], "idle", 0, k=1.0, look="cam"), top=[rasgado(), carta(4, "El honor", w(98, "honor", dt=-.9), None)], cam=C("full", "push"), gags=[snd(98, "honor", "file:ting", .3)], name="h_honor")


# ------------------------------------------------------------------ 99–121  razón 4: el honor
def ships(sp, **k): return [Barco(x, g, (g - 430) * 3.6, p, v=v, **k) for x, g, p, v in sp]
FL = [(240, 520, 20, 5), (760, 500, 160, -4), (1240, 512, 24, 5), (1640, 530, 158, -5)]
ST16 = [(420, 1000), (760, 1025), (1160, 1025), (1500, 1000)]
CU(L1(99), EM, "bobadilla", "llano_fl@golden", 82, "idle", .86, wp=None, brow="focused", over=[razon(4)], name="h_no_bonita")
X(L1(100), RC, "llano@golden", [fc(K12("ar", 18), 960, 1040, 580, 88, "jura", at=.1)], over=[razon(4)], cam=C("full", "push"), top=[T("una obsesión", w(100, "obsesión", dt=-.2), size=64)], name="h_obsesion")
two(L1(101), RC, "campamento13@golden", (K12("mq", 8), "exige", {"wp": None}), (K12("ps", 13), "refuse", {"wp": None, "brow": "angry"}), size=.60, focus=(.45, .5), top=[T("la ofensa", w(101, "ofensa", dt=-.2))], name="h_ofensa")
X(cut(102, "antes que"), RC, "campamento13@overcast", [fig(K12("ps", 13), 700, 1030, 540, 30, "thrust", wp="estoque"), fig("cabo", 1220, 1030, 540, 206, "parry", wp="estoque")], over=[razon(4)], cam=C("full", "handheld"), top=[T("castigados con las armas", w(102, "armas", dt=-.7))], gags=[snd(102, "castigados", "clash:2", .4)], name="h_con_armas")
X(cut(102, "que consideraban"), RC, "campamento13@overcast", [fig("sargento", 640, 1030, 550, 40, "baton", wp=None, brow="angry"), fc(K12("ps", 13), 1180, 1030, 530, 110, "refuse", wp=None, brow="angry")], over=[crossed(960, 640, 210, w(102, "vara", dt=-.1)), razon(4)], cam=C("full", "push"), top=[T("nunca con la mano o la vara", w(102, "mano", dt=-.3))], name="h_vara")
CU(L1(102), RC, K12("ps", 13), "campamento13@overcast", 86, "idle", .95, wp=None, brow="sad", eyes="sad", hp=8, top=[T("humillación", w(102, "humillación", dt=-.2), size=62)], name="h_humillacion")
X(cut(103, "se esperaba"), 1550, "llano@morning", [fc(K12("saj", 9), 420, 1005, 480, 70, "idle"), fc(K12("it", 9), 720, 1030, 510, 80, "idle"), fc(K12("pa", 80), 1010, 1040, 530, 90, "idle"), fc(K12("lan", 9), 1310, 1030, 510, 100, "idle"), fc(K12("it", 12), 1580, 1005, 480, 110, "idle")], over=[razon(4)], cam=C("wide", "push"), top=[T("tropas de varias naciones", w(103, "naciones", dt=-.5))], name="h_naciones")
X(L1(103), RC, "llano@overcast", grp("pa", [(420, 1010), (760, 1035), (1130, 1035), (1480, 1010)], "llano", [74, 84, 96, 106], "guard", 82, k=1.08, look="cam", ang=8, brow="angry"), under=[mass("it", 12, 2, "llano", 260, 1660, 640, 700, 90, "idle", k=.84)], over=[humo(0, 8, (620, 780), 100), lambda pen, t, D: [pen.line([(1960 - 2700 * u, 330 + i * 80), (2040 - 2700 * u, 322 + i * 80)], (90, 70, 60, 170), 5) for i in range(6) for u in [((t * 1.0 + i * .19) % 1)]], razon(4)], cam=C("full", "handheld", "low"), top=[T("el puesto más peligroso", w(103, "peligrosos", dt=-.4))], gags=[snd(103, "ocuparan", "gun:3", .3)], name="h_peligrosos")
hostx(L1(104), "talk", .84, 84, brow="raised", over=[razon(4)], name="host_extremos")
EMP = mp("fl16", 5.33, 51.74)
X(L1(105), EM, ("map", "fl16"), over=[pls(*EMP, w(105, "isla")), lab(EMP[0] + 200, EMP[1] + 70, "isla de Bommel", w(105, "Bommel", dt=-.2), 44, box=True)], stamps=[(["diciembre de 1585"], wt(105, "diciembre"), 1100, 950, 62)], cam=C("full", "push", None, (.5, .52)), name="h_bommel")
X(cut(106, "quedaron"), EM, "llano_fl@overcast", [fc("bobadilla", 960, 1040, 560, 88, "proud", wp=None)] + grp("sit", [(420, 1005), (680, 1025), (1240, 1025), (1500, 1005)], "llano_fl", [70, 80, 100, 110], "idle", 4, k=1.02, look="cam"), under=[mass("sit", 18, 4, "llano_fl", 100, 1820, 610, 800, 90, "idle", k=.82)], tags=[("Francisco Arias de Bobadilla", "maestre de campo", wt(106, "Francisco"))], over=[razon(4)], top=[counter(960, 130, 0, 5000, w(106, "cinco"), w(106, "soldados"), 80, pre="≈ ", suf=" soldados", box=True)], cam=C("full", "push"), name="h_bobadilla")
X(L1(106), EM, "empel@overcast", [fig(K12("sit", 9 + i), x, g, H12("empel", g, 1.05), p_, "look_far", wp=None) for i, (x, g, p_) in enumerate(((560, 1000, 284), (980, 1030, 268), (1400, 1000, 252)))], over=[razon(4)], cam=C("wide", "push"), top=[T("atrapados", w(106, "atrapados", dt=-.1))], name="h_atrapados")
X(cut(107, "rompieron"), EM, "empel@morning", ships([(300, 560, 22, 12), (1700, 550, 156, -10)]) + [fc("hohenlohe", 960, 1045, 540, 86, "point", el=.72, side=.7, say=True, wp=None), fc(K12("hol", 40), 560, 1010, 480, 70, "idle", wp=DUTCH)], tags=[("El conde de Hohenlohe", "almirante rebelde", wt(107, "Hohenlohe") - .5)], over=[razon(4)], cam=C("full", "push"), name="h_hohenlohe")
X(L1(107), EM, "parch", top=[inunda(w(107, "rompieron", dt=.1), w(107, "isla", dt=-.3))], key="paper", cam=C("wide", None), gags=[snd(107, "diques", "splash:1", .5), snd(107, "inundó", "splash:2", .5, dt=-.3)], name="h_diques")
X(cut(108, "sin comida"), EM, "empel@storm", [fig(K12("sit", 12 + i), x, 1050, 470, 270, "idle", route=[(x, 1050), (x2, 900)], hz=430, wp=None, carry="wade") for i, (x, x2) in enumerate(((520, 760), (900, 930), (1320, 1140)))] + [fc("bobadilla", 1600, 1010, 480, 120, "baton", wp=None)], over=[rainfx(120), razon(4)], cam=C("wide", "push"), top=[T("el dique de Empel", w(108, "Empel", dt=-.3))], name="h_monticulo")
X(cut(108, "rodeados"), EM, "empel@overcast", [fc(K12("sit", 20), 560, 1015, 490, 72, "frio", wp=None), fc(K12("sit", 21), 960, 1035, 510, 90, "sentado", wp=None, brow="sad"), fc(K12("sit", 22), 1360, 1015, 490, 108, "frio", wp=None)], over=[aliento([(600, 640, 60), (1000, 760, 60), (1330, 640, 60)]), razon(4)], cam=C("full", "push"), top=[T("sin comida, sin ropa seca", w(108, "comida", dt=-.2))], name="h_sin_comida")
X(L1(108), EM, "empel@overcast", ships([(150, 500, 18, 4), (470, 492, 162, -3), (800, 505, 24, 4), (1120, 495, 158, -4), (1460, 508, 20, 4), (1780, 500, 160, -4), (320, 600, 20, 7), (980, 620, 160, -6), (1600, 600, 22, 6)]) + [fig(K12("sit", 24), 700, 1010, 470, 280, "look_far", wp=None), fig(K12("sit", 26), 1180, 1020, 480, 262, "idle")], over=[razon(4)], top=[counter(960, 130, 0, 100, w(108, "cien", dt=-.4), w(108, "barcos"), 90, pre="+", suf=" barcos", box=True)], cam=C("wide", "push"), name="h_cien_barcos")
X(L1(109), EM, "empel@overcast", [fc("emisario", 760, 1030, 520, 66, "give", look=[(0, 40), (.8, "cam")], at=.3), fig("bobadilla", 1260, 1035, 540, 126, "idle", wp=None, look=150)] + ships([(260, 600, 20, 4)]), over=[razon(4)], cam=C("full", "push"), top=[T("la oferta: rendirse", w(109, "rendirse", dt=-.3))], name="h_oferta")
X(L1(110), EM, "parch", top=[cite([("«…habían de perecer", a0(110, .3)), ("de hambre y frío»", w(110, "hambre", dt=-.1))], 74, 440), src(*STR, w(110, "hambre"))], key="paper", cam=C("wide", "push"), name="h_hambre_frio")
CU(cut(111, "que los infantes"), EM, "bobadilla", "empel@overcast", 84, "talk", .86, wp=None, brow="focused", over=[razon(4)], name="h_respondio")
X(cut(111, "y que ya"), EM, "empel@golden", [fc("bobadilla", 960, 1045, 640, 88, "refuse", wp=None, brow="angry", mouth="talk")] + grp("sit", [(400, 1000), (660, 1020), (1270, 1020), (1530, 1000)], "empel", [70, 80, 100, 110], "idle", 28, k=1.05, look="cam", brow="focused"), over=[razon(4)], cam=C("full", "push", "low"), top=[T("«…prefieren la muerte a la deshonra»", w(111, "preferían", dt=-.1), size=58)], gags=[snd(111, "muerte", "drums:2", .4)], name="h_deshonra")
CU(L1(111), EM, "bobadilla", "empel@golden", 84, "talk", 1.0, wp=None, brow="focused", top=[T("«Ya hablaremos… después de muertos»", w(111, "hablarían", dt=-.1), size=58)], gags=[snd(111, "después", "file:sting", .3)], name="h_despues_muertos")
hostx(L1(112), "talk", .82, 82, brow="raised", over=[razon(4)], top=[T("la leyenda", w(112, "leyenda", dt=-.2))], name="host_leyenda")
X(cut(113, "encontró"), EM, "empel@bluehour", [fc("hallador", 960, 1035, 560, 84, "dig", look=None), fc(K12("sit", 30), 480, 1005, 470, 66, "dig", look=None), fc(K12("sit", 31), 1460, 1005, 470, 114, "idle", wp=None)], under=[torches([(300, 900, 40), (1650, 900, 40)])], over=[razon(4)], cam=C("full", "push"), top=[T("según las crónicas", w(113, "Según"), 960, 48)], name="h_trinchera")
X(cut(113, "con una imagen"), EM, "empel@bluehour", [fc("hallador", 960, 960, 640, 86, "halla", at=.25)], under=[lambda pen, t, D: humo16.glow(pen, 960, 720, 520 * min(1, t * 1.4), 150, (255, 214, 130))], over=[razon(4)], cam=C("wide", "push"), gags=[snd(113, "tabla", "file:sting", .3)], name="h_tabla")
X(L1(113), EM, "empel@bluehour", [fc("fraile", 960, 1030, 540, 88, "lleva", item="tabla16")] + grp("sit", [(420, 1010), (680, 1035), (1240, 1035), (1500, 1010)], "empel", [50, 62, 118, 130], "pray", 32, k=1.05, wp=None, look=None), under=[torches([(300, 900, 40), (1650, 900, 40)]), lambda pen, t, D: humo16.glow(pen, 960, 700, 560, 130, (255, 214, 130))], over=[razon(4)], cam=C("full", "push"), top=[T("la Inmaculada Concepción", w(113, "Inmaculada", dt=-.2))], name="h_inmaculada")
X(L1(114), EM, "empel@night", ships([(330, 520, 20, 3), (1160, 512, 160, -3)]) + [fig(K12("sit", 34), 760, 1010, 470, 276, "frio", wp=None), fig(K12("sit", 35), 1240, 1010, 470, 262, "look_far", wp=None)], under=[fundido("empel_h@night", w(114, "fuerte", dt=-.4), 1.7)], over=[snowfx(90), razon(4)], cam=C("wide", "push"), top=[T("esa noche, la helada", w(114, "helada", dt=-.2))], name="h_helada")
X(cut(115, "y los españoles"), EM, "hielo@morning", [Barco(520, 600, 640, 24, ice=True), Barco(1340, 560, 480, 156, ice=True)] + [fig(K12("hol", 44 + i), x, 760, H12("hielo", 760, 1.0), 200 + i * 20, "rope", wp=None) for i, x in enumerate((860, 1010))], over=[snowfx(50), razon(4)], cam=C("wide", "push"), top=[T("la flota se retira", w(115, "retirarse", dt=-.3))], name="h_barcos_hielo")
X(cut(115, "y escapar"), EM, "hielo@morning", [fig(K12("sit", 40 + i), x, 640, H12("hielo", 640, 1.0), 90, "idle", route=[(x, 640), (x2, 1050)], hz=420, run=True, wp=w_) for i, (x, x2, w_) in enumerate(((700, 360, "estoque"), (880, 740, "estoque"), (1040, 1140, "estoque"), (1220, 1560, "estoque")))] + [Barco(1560, 540, 380, 160, ice=True)], over=[snowfx(50), aliento([(500, 600, 50), (1200, 600, 50)]), razon(4)], cam=C("wide", "handheld", "low"), gags=[snd(115, "atacar", "clash:2", .4)], top=[T("al ataque", w(115, "atacar", dt=-.2))], name="h_atacar")
X(L1(115), EM, "hielo@golden", marching("sit", "hielo", 420, 4, 3, 610, 1040, 700, 1220, 50), over=[snowfx(40), razon(4)], cam=C("wide", "push"), top=[T("caminando sobre el agua helada", w(115, "caminando", dt=-.1), size=52)], gags=[("sfx", wt(115, "escapar"), "march:2.6", .35)], name="h_escapar")
X(L1(116), EM, "hielo@morning", [fc(K12("hol", 46), 660, 1010, 480, 74, "shout", wp=None, eyes="wide", brow="fear"), fc(K12("hol", 47), 1240, 1010, 480, 106, "cheer", wp=None, eyes="wide", brow="fear", mouth="shout")], over=[razon(4)], cam=C("full", "push"), top=[cite([("«…no era posible sino", w(116, "gritar", dt=-.6)), ("que Dios era español»", w(116, "Dios", dt=-.1))], 60, 250), src(*VAZ, w(116, "Dios"))], name="h_dios_espanol")
hostx(L1(117), "manos", .78, 84, at=.2, over=[razon(4)], top=[lab(560, 180, "hechos", w(117, "hechos", dt=-.1), 60, box=True), lab(1360, 180, "tradición", w(117, "tradición", dt=-.2), 60, box=True)], name="host_separar")
X(L1(118), NOW, "parch", top= [lab(980, 240 + i * 180, s_, w(118, q_, dt=-.1), 62, box=True) for i, (s_, q_) in enumerate((("un asedio", "asedio"), ("una propuesta de rendición", "propuesta"), ("una helada", "helada"), ("una retirada española", "retirada")))] + [tick16(330, 240 + i * 180, w(118, q_, dt=.05)) for i, q_ in enumerate(("asedio", "propuesta", "helada", "retirada"))], key="paper", cam=C("wide", "push"), name="h_documentado")
X(cut(119, "y la mayoría"), EM, "empel_h@golden", [fc("fraile", 960, 1035, 550, 88, "lleva", item="tabla16")] + grp("sit", [(520, 1015), (1400, 1015)], "empel_h", [56, 124], "pray", 36, k=1.05, wp=None, look=None), over=[snowfx(40), razon(4)], cam=C("full", "push"), top=[T("una cuestión de fe", w(119, "fe", dt=-.4))], name="h_fe")
X(L1(119), 1630, "despacho", [fc("fraile", 960, 1000, 590, 88, "write", look=None), tbl(960, 1030, 600, .95)], over=[razon(4)], cam=C("full", "push"), top=[T("cronistas de siglos posteriores", w(119, "cronistas", dt=-.2), size=50)], name="h_cronistas")
X(cut(120, "la Inmaculada"), 1892, "llano@morning", grp("inf92", [(400, 1005), (690, 1030), (980, 1040), (1270, 1030), (1550, 1005)], "llano", [70, 80, 90, 100, 110], "idle", 0, k=1.0, look="cam"), under=[mass("inf92", 16, 4, "llano", 100, 1820, 620, 820, 90, "idle", k=.84)], over=[razon(4)], stamps=[(["1892"], wt(120, "1892"), 960, 130, 84)], cam=C("wide", "push"), name="h_1892")
X(L1(120), 1892, "salon18", [fc("regente", 860, 1010, 540, 78, "write", look=None), tbl(860, 1035, 560, .7), fc("general92", 1360, 1015, 560, 114, "salute", at=1.2), fc("obispo92", 440, 1010, 540, 64, "bless")], tags=[("Reina regente María Cristina", "Real Orden de 12 de noviembre", wt(120, "oficialmente") - .5)], over=[razon(4)], cam=C("full", "push"), name="h_patrona")
X(L1(121), NOW, "base@morning", grp("hoy", [(480, 1010), (960, 1035), (1440, 1010)], "base", [74, 90, 106], "salute", 8, k=1.0, look="cam"), over=[razon(4)], cam=C("full", "push"), name="h_hoy")

# ------------------------------------------------------------------ 122–148  razón 5: el miedo de las ciudades
X(L1(122), AM, "amberes@storm", [], under=[mass("mot", 13, 3, "amberes", 360, 1560, 860, 960, 90, "idle", k=1.5)], top=[rasgado(), carta(5, "El miedo", a0(122, .3), None)], cam=C("wide", "push"), gags=[("sfx", L0(122) + .3, "file:sting", .35)], name="m_incomoda")
X(L1(123), RC, "llano@sunset", grp("fr57", [(420, 1000), (760, 1030), (1160, 1030), (1500, 1000)], "llano", [70, 82, 98, 110], "idle", 30, k=1.0, look="cam", brow="fear", wp=None), over=[humo(0, 8, (620, 800), 90, (220, 186, 166)), razon(5)], cam=C("full", "push"), name="m_enemigos")
X(L1(124), AM, "amberes@sunset", grp("fla", [(360, 1030), (660, 1045), (960, 1050), (1260, 1045), (1560, 1030)], "amberes", [66, 78, 90, 102, 114], "idle", 6, h=450, look="cam", brow="fear", eyes="wide"), over=[razon(5)], cam=C("full", "push"), top=[T("las ciudades", w(124, "ciudades", dt=-.2), size=62)], name="m_ciudades")
two(L1(125), AM, "escorial", ("felipe2", "idle", dict(brow="sad")), ("banquero", "talk", dict(brow="worried")), size=.60, focus=(.5, .5), key="interior", top=[T("ciudades de su propio rey", w(125, "propio", dt=-.4), size=50)], name="m_su_propio_rey")
X(L1(126), AM, "parch", top=[escudos(960, 480, 6, a0(126, -.1), 90, .08), crossed(960, 480, 260, w(126, "dinero", dt=.1)), T("el dinero", w(126, "dinero", dt=-.2), 850, 70)], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(126), "monedas:6", .4)], name="m_dinero")
X(cut(127, "y muchas"), AM, ("map", "eu16"), over=[pls(*mp("eu16", *q), w(127, "guerras", dt=i * .28)) for i, q in enumerate(((4.6, 51.6), (9.2, 45.3), (14.3, 40.9), (10.2, 36.8), (16.5, 39.0), (-3.6, 37.2)))] + [razon(5)], cam=C("wide", "push"), top=[T("guerras abiertas en medio mundo", w(127, "guerras", dt=-.1), 930, 50)], name="m_guerras")
X(L1(127), AM, "escorial", [fc("felipe2_c", 900, 1000, 580, 84, "read", look=None, brow="worried"), tbl(900, 1030, 580, .95), fc("banquero", 1450, 1010, 560, 122, "shrug", look=60)], tags=[("Felipe II", "rey de España", wt(127, "podía"))], over=[razon(5)], cam=C("full", "push"), name="m_no_podia_pagar")
X(L1(128), AM, "campamento13@overcast", [fc(K12("mot", 1), 700, 1030, 520, 78, "manos", wp=None, brow="sad", at=.1), fc(K12("mot", 3), 1200, 1030, 520, 102, "idle", wp=None, brow="angry")], over=[razon(5)], top=[counter(1090, 140, 1, 24, w(128, "meses", dt=-.2), w(128, "cobrar"), 84, suf=" meses sin cobrar", box=True)], cam=C("full", "push"), name="m_meses")
X(L1(129), AM, "parch", [fc(K12("mot", 5), 420, 940, 560, 72, "manos", wp=None, brow="worried", at=.1)], top=[icons15([("pan", 880, 480, "la comida", w(129, "comida", dt=-.1)), ("tunica", 1240, 480, "la ropa", w(129, "ropa", dt=-.1)), ("espada", 1600, 480, "las armas", w(129, "armas", dt=-.1))], 140), T("de su bolsillo", w(129, "bolsillo", dt=-.1), 170, 60, 1240)], key="paper", cam=C("wide", "push"), name="m_de_su_bolsillo")
X(L1(130), AM, "parch", [fc(K12("mot", 7), 560, 940, 540, 80, "idle", wp="pike")], top=[escudos(1260, 480, 3, w(130, "tres", dt=-.2), 84, .16), T("3 escudos al mes", w(130, "mes", dt=-.4), 720, 60, 1260), T("pica seca", w(130, "pica seca", dt=-.1), 250, 54, 1260)], key="paper", cam=C("wide", "push"), gags=[snd(130, "tres", "monedas:3", .4)], name="m_tres_escudos")
X(L1(131), AM, "parch", [fc(K12("mq", 11), 560, 940, 540, 80, "idle", wp="musket")], top=[escudos(1260, 440, 6, w(131, "seis", dt=-.25), 72, .06, per=3), T("6 escudos al mes", w(131, "seis", dt=.1), 800, 60, 1260), T("mosquetero", w(131, "mosquetero", dt=-.1), 250, 54, 1260)], key="paper", cam=C("wide", "push"), gags=[snd(131, "seis", "monedas:6", .4)], name="m_seis_escudos")
CU(L1(132), AM, K12("mot", 9), "campamento13@overcast", 86, "shrug", .88, wp=None, name="m_no_fortuna")
X(L1(133), AM, "campamento13@sunset", [fc(K12("mot", 11 + i), x, g, H12("campamento13", g, 1.06), p_, "exige" if i % 2 == 0 else "idle", wp=None, brow="angry") for i, (x, g, p_) in enumerate(((380, 1005, 66), (670, 1030, 78), (970, 1040, 90), (1270, 1030, 102), (1560, 1005, 114)))], over=[razon(5)], cam=C("full", "push"), name="m_paciencia")
X(L1(134), AM, "campamento13@sunset", [fc(K12("mot", 16), 960, 1040, 560, 90, "exige", wp=None)], under=[mass("mot", 14, 3, "campamento13", 420, 1500, 640, 780, 90, "exige", k=.9)], over=[razon(5)], cam=C("full", "handheld"), top=[bt(["EL MOTÍN"], w(134, "motín", dt=-.15), 110, 150)], gags=[snd(134, "motín", "drums:2", .5)], name="m_motin")
hostx(L1(135), "talk", .82, 82, brow="raised", over=[razon(5)], top=[T("después de las batallas, no antes", w(135, "después", dt=-.1), size=52)], name="host_despues")
X(L1(136), AM, "llano_fl@overcast", grp("mot", [(420, 1010), (760, 1035), (1130, 1035), (1480, 1010)], "llano_fl", [40, 44, 48, 52], "guard", 20, k=1.05, wp="pike", ang=4), over=[humo(0, 8, (640, 840), 100), razon(5)], cam=C("wide", "handheld"), gags=[("sfx", L0(136), "clash:1", .35)], name="m_primero_cumplian")
X(L1(137), AM, "campamento13@golden", [fc(K12("mot", 22), 640, 1030, 530, 70, "exige", wp=None), fc(K12("mot", 24), 960, 1040, 540, 84, "exige", wp=None), fig("capitan", 1420, 1020, 540, 136, "shrug", wp=None, look=150)], over=[razon(5)], cam=C("full", "push"), top=[T("«¡la paga!»", w(137, "exigían", dt=-.05), size=66)], name="m_exigian")
AMB = mp("fl16", 4.40, 51.22)
X(cut(138, "en Amberes"), AM, ("map", "fl16"), over=[pls(*AMB, w(138, "Amberes", dt=-.6)), razon(5)], stamps=[(["noviembre de 1576"], wt(138, "noviembre"), 540, 240, 62)], cam=C("full", "push", None, (.42, .58)), name="m_amberes_mapa")
X(L1(138), AM, "amberes@morning", [Prop3(420, 930, 430, stall16), Prop3(1500, 930, 430, stall16)] + grp("fla", [(690, 1030), (950, 1050), (1210, 1035)], "amberes", [60, 90, 120], "idle", 12, h=430, look={"each": [40, "cam", 140]}, mouth="smile"), under=[mass("fla", 12, 2, "amberes", 480, 1440, 850, 890, 90, "idle", k=1.5)], over=[razon(5)], cam=C("wide", "push"), top=[T("una de las ciudades más ricas de Europa", w(138, "ricas", dt=-.5), size=48)], name="m_rica")
X(L1(139), AM, "escorial", [fc("felipe2_c", 960, 1000, 590, 86, "write", look=None, brow="sad"), tbl(960, 1030, 600, .95)], over=[razon(5)], cam=C("full", "push"), top=[T("la bancarrota", w(139, "bancarrota", dt=-.2), size=62)], gags=[snd(139, "bancarrota", "file:sting", .3)], name="m_bancarrota")
X(L1(140), AM, "campamento13@storm", [fc(K12("mot", 26), 960, 1040, 560, 88, "shout", wp="estoque", brow="angry")] + grp("mot", [(420, 1005), (680, 1025), (1250, 1025), (1510, 1005)], "campamento13", [70, 80, 100, 110], "idle", 28, k=1.05, look="cam", brow="angry"), over=[razon(5)], cam=C("full", "push"), top=[T("cobrarse por su cuenta", w(140, "cobrarse", dt=-.1))], name="m_cobrarse")
X(cut(141, "y la saquearon"), AM, "amberes@storm", [fig(K12("mot", 34 + i), x, 800, 76, 90, "idle", route=[(x, 800), (x2, 1070)], hz=world12.CAM12["amberes"][0], run=True, wp=w_) for i, (x, x2, w_) in enumerate(((760, 380, "estoque"), (900, 760, "halberd"), (1040, 1160, "estoque"), (1180, 1540, "estoque")))], over=[smoke([(300, 560, 90), (1500, 520, 100)], 120), razon(5)], stamps=[(["4 de noviembre"], wt(141, "4"), 960, 130, 66)], cam=C("wide", "handheld", "low"), gags=[snd(141, "entraron", "clash:3", .5)], name="m_entraron")
FUE = [(150, 520, 74), (790, 520, 56), (1010, 330, 66), (1290, 505, 58), (1800, 500, 78)]
X(L1(141), AM, "amberes@sunset", [fig(K12("mot", 40), 560, 1010, 480, 60, "lleva", item="arcon", wp=None, look=70), fig(K12("mot", 41), 1340, 1015, 490, 120, "lleva", item="rollo", wp=None, look=100), fig(K12("mot", 43), 960, 860, 190, 90, "idle", route=[(930, 860), (980, 1060)], hz=756, carry="sack", wp=None, run=True, look="cam")], over=[incendio(FUE), razon(5)], cam=C("wide", "push"), top=[T("tres días de saqueo", w(141, "tres", dt=-.2))], name="m_saqueo")
X(L1(142), AM, "amberes@night", dead("fla", [(420, 930), (760, 1020), (1290, 960), (1600, 1030)], "amberes", 20, k=2.3) + [fc(K12("fla", 7), 1000, 1040, 460, 88, "kneel", wp=None, brow="sad")], over=[incendio(FUE), razon(5)], top=[counter(960, 130, 0, 7000, w(142, "siete", dt=-.5), w(142, "mil"), 96, pre="≥ ", suf=" muertos", box=True)], cam=C("wide", "push"), name="m_siete_mil")
X(cut(143, "llegó"), AM, "amberes@storm", [fc("gascoigne", 960, 1035, 560, 86, "read", look=[(0, 90)], brow="worried")], tags=[("George Gascoigne", "escritor inglés, testigo", wt(143, "George"))], over=[smoke([(360, 560, 80), (1540, 540, 90)], 110), razon(5)], cam=C("full", "push"), name="m_gascoigne")
X(L1(143), AM, "parch", top=[cite([("«it was esteemed at 17,000", w(143, "calcular", dt=-.5)), ("men, women, and children»", w(143, "diecisiete", dt=-.1))], 58, 400), T("17.000 hombres, mujeres y niños", w(143, "diecisiete"), 720, 54), src(*GAS, w(143, "calcular"))], key="paper", cam=C("wide", "push"), name="m_diecisiete_mil")
X(cut(144, "y Amberes"), AM, "amberes@overcast", [Prop3(480, 940, 430, stall16)] + [fc(K12("fla", 14), 960, 1030, 500, 90, "mourn", wp=None, look=None), fc(K12("fla", 15), 1330, 1015, 480, 110, "idle", brow="sad", wp=None)], over=[smoke([(500, 760, 70), (1500, 560, 90)], 130), razon(5)], cam=C("full", "push"), top=[T("el gran mercado de paños", w(144, "paños", dt=-.5))], name="m_panos")
X(cut(144, "en beneficio"), 1585, ("map", "fl16"), over=[pls(*AMB, a0(144, 2)), rt([AMB, (AMB[0] + 60, AMB[1] - 120), mp("fl16", 4.90, 52.37)], w(144, "comercial", dt=-.2), 1.4), razon(5)], cam=C("full", "push", None, (.44, .45)), name="m_pierde")
X(L1(144), 1590, "amsterdam@morning", [Barco(1300, 800, 620, 160, v=-8)] + grp("fla", [(420, 1010), (760, 1035), (1080, 1030)], "amsterdam", [66, 84, 100], "idle", 16, k=1.02, look="cam", mouth="smile"), over=[razon(5)], cam=C("wide", "push"), top=[T("Ámsterdam", w(144, "Ámsterdam", dt=-.2), size=64)], name="m_amsterdam")
X(L1(145), AM, "amberes@night", [fig(K12("mot", 44), 960, 1030, 520, 268, "idle", wp="halberd")], over=[incendio(FUE), razon(5)], cam=C("full", "push"), top=[bt(["LA FURIA ESPAÑOLA"], w(145, "Furia", dt=-.1), 96, 960)], gags=[snd(145, "Furia", "drums:2", .5)], name="m_furia")
X(L1(146), 1580, "imprenta", [Prop3(1240, 1010, 560, press16), fc("grabador", 660, 1020, 540, 64, "read", look=None), fc("tallador", 940, 1000, 510, 84, "lleva", item="plancha")], over=[razon(5)], cam=C("full", "push"), top=[T("la leyenda negra", w(146, "leyenda", dt=-.1), size=62)], name="m_leyenda_negra")
X(cut(147, "las provincias"), AM, "parch", top=[lambda pen, t, D: [(pen.poly([(x - 90, 380), (x + 90, 380), (x + 90, 620), (x - 90, 620)], fill=(250, 242, 220), outline=OUT, w=6), pen.poly([(x - 90, 380), (x + 90, 380), (x + 90, 440), (x - 90, 440)], fill=(176, 44, 40), outline=OUT, w=5), pen.text((x, 412), "NOV", F("BOOKOSB.TTF", 34), fill=(250, 240, 216)), pen.text((x, 535), str(d_), F("BOOKOSB.TTF", 110), fill=RED_ if d_ in (4, 8) else PAPER)) for x, d_ in ((420 + i * 270, 4 + i) for i in range(5)) if t > lo(a0(147, .1) if d_ == 4 else w(147, "cuatro", dt=-.4 + (d_ - 4) * .16))] and None, T("una consecuencia inmediata", w(147, "consecuencia", dt=-.1), 230, 56), T("cuatro días después", w(147, "cuatro", dt=.2), 780, 58)], key="paper", cam=C("wide", "push"), name="m_cuatro_dias")
X(cut(147, "firmaron"), AM, "gante", hombres("fla", [(420, 1005), (700, 1020), (1220, 1020), (1500, 1005)], "gante", [60, 72, 108, 120], "idle", 22, h=530, look={"each": [80, "cam", "cam", 100]}) + [fc(K12("fla", 40), 960, 1025, 550, 88, "talk", wp=None)], over=[razon(5)], cam=C("full", "push"), key="interior", top=[T("también las provincias fieles", w(147, "fieles", dt=-.3), size=50)], name="m_provincias")
X(cut(147, "y exigieron"), AM, "gante", [fc(K12("fla", 26), 960, 1000, 580, 86, "write", look=None), tbl(960, 1030, 600, 1.0), fc(K12("fla", 28), 520, 1010, 550, 60, "idle", look=70), fc(K12("fla", 30), 1400, 1010, 550, 120, "idle", look=110)], over=[razon(5)], cam=C("full", "push"), key="interior", top=[T("Pacificación de Gante · 8 de noviembre", w(147, "Pacificación", dt=-.1), size=52)], name="m_gante")
X(L1(147), 1577, "llano_fl@overcast", [fig(K12("mot", 46 + i), x, 1010, 460, 270, "idle", route=[(x, 1010), (x2, 720)], hz=500, wp=w_) for i, (x, x2, w_) in enumerate(((620, 820, "pike"), (860, 910, "pike"), (1100, 1010, "halberd"), (1340, 1100, "pike")))], over=[niebla(6, (520, 700), 80), razon(5)], cam=C("wide", "push"), top=[T("la salida de las tropas", w(147, "salida", dt=-.1))], gags=[("sfx", wt(147, "salida"), "march:2", .35)], name="m_salida")
X(L1(148), AM, "escorial", [fc("felipe2", 960, 1020, 590, 86, "think", brow="worried")], over=[razon(5)], cam=C("full", "push"), top=[T("contra la propia monarquía", w(148, "propia", dt=-.4))], name="m_se_volvio")


# ------------------------------------------------------------------ 149–167  razón 6: media Europa bajo una disciplina
ESF = ("flag", ((240, 236, 226), "aspa", (176, 40, 36)))
X(L1(149), TR, "llano@morning", [fc(K12("es43", 1), 960, 1040, 540, 88, "idle", wp=ESF)] + [fc(K12(k_, 1), x, g, H12("llano", g, 1.0), p_, "idle") for k_, x, g, p_ in (("ita", 400, 1000, 68), ("val", 680, 1025, 78), ("ale", 1240, 1025, 102), ("irl", 1520, 1000, 112))], top=[rasgado(), carta(6, "Media Europa", a0(149, .4), None)], cam=C("full", "push"), gags=[("sfx", L0(149) + .4, "file:ting", .3)], name="e_sexta")
X(L1(150), TR, "llano@golden", grp("es43", [(360, 1005), (640, 1030), (940, 1040), (1240, 1030), (1540, 1005)], "llano", [70, 80, 90, 100, 110], "idle", 4, k=1.0, look="cam"), under=[mass("es43", 18, 4, "llano", 80, 1840, 610, 810, 90, "idle", k=.82)], over=[razon(6)], cam=C("wide", "push"), top=[T("¿solo españoles?", w(150, "solo", dt=-.1), size=62)], name="e_solo_espanoles")
hostx(L1(151), "refuse", .88, 84, mouth="talk", brow="raised", name="host_no_es_asi")
X(L1(152), 1540, ("map", "es16"), [fc(K12("lomb", i), x, 1010, 420, p_, "idle", t_in=w(152, "españoles", dt=-.5 + i * .18)) for i, (x, p_) in enumerate(((520, 74), (800, 84), (1080, 96), (1360, 106)))], over=[razon(6)], cam=C("wide", None), name="e_peninsula")
X(L1(153), TR, "llano@morning", [fig(K12(k_, 2), x, 780, 300, 90, "idle", route=[(x, 780), (x2, 1020)], hz=500, look="cam") for k_, x, x2 in (("ita", 700, 400), ("ale", 960, 960), ("irl", 1220, 1520))], over=[razon(6)], cam=C("wide", "push"), gags=[("sfx", L0(153), "march:1.7", .35)], name="e_otros")
NAT = [("ita", "italianos", 330, "italianos"), ("val", "valones", 640, "valones"), ("ale", "alemanes", 960, "alemanes"), ("bor", "borgoñones", 1275, "borgoñones"), ("irl", "irlandeses", 1590, "irlandeses")]
X(L1(154), TR, "parch", [fc(K12(k_, 3), x, 880, 500, 90 + (i - 2) * 6, "idle", t_in=w(154, q_, dt=-.15)) for i, (k_, s_, x, q_) in enumerate(NAT)], top=[lab(x, 965, s_, w(154, q_, dt=-.05), 40, box=True) for k_, s_, x, q_ in NAT], key="paper", cam=C("wide", None), name="e_naciones")
X(L1(155), TR, "parch", top=[unidades(w(155, "cuarenta", dt=-.4), w(155, "siete", 2, dt=-.2)), T("1621", w(155, "1621", dt=-.1), 130, 84), lab(560, 930, "47 unidades", w(155, "unidades", dt=-.2), 56, box=True), lab(1360, 930, "solo 7 españolas", w(155, "siete", 2), 56, RED_, box=True)], key="paper", cam=C("wide", "push"), name="e_47")
NT = {"Países": (4.6, 51.2), "Italia": (11.0, 43.8), "Alemania": (10.4, 50.6), "Borgoña": (5.6, 47.2), "Irlanda": (-8.0, 53.2)}
X(L1(156), TR, ("map", "eu16"), over=[pls(*mp("eu16", *q), w(156, k_)) for k_, q in NT.items()] + [rt([mp("eu16", *q), mp("eu16", 4.4, 50.6)], w(156, k_, dt=.15), .8) for k_, q in list(NT.items())[1:]] + [razon(6)], cam=C("wide", "push", None, (.5, .42)), name="e_de_donde")
hostx(L1(157), "shrug", .84, 82, over=[razon(6)], name="host_ni_siquiera")
X(cut(158, "algo muy"), 1590, "pueblo@overcast", [fig(K12("del", i), x, 960, 420, p_, "chained", wp=None) for i, (x, p_) in enumerate(((560, 74), (860, 84), (1160, 96)))] + [fc("sargento", 1560, 1010, 500, 116, "idle", wp="halberd")], over=[razon(6)], cam=C("full", "push"), top=[T("delincuentes catalanes", w(158, "delincuentes", dt=-.1))], name="e_delincuentes")
X(L1(158), RC, "pueblo@golden", [fc("mozo", 960, 1035, 560, 88, "jura", at=.2)], over=[razon(6)], cam=C("full", "push"), top=[T("el ideal: el voluntario", w(158, "ideal", dt=-.1))], name="e_ideal")
X(cut(159, "cada vez"), 1640, "llano_fl@storm", grp("agot", [(420, 1005), (760, 1030), (1130, 1030), (1470, 1005)], "llano_fl", [72, 82, 98, 108], "idle", 0, k=1.0, look="cam", brow="sad", eyes="half"), over=[rainfx(110), razon(6)], cam=C("full", "push"), top=[T("una monarquía agotada", w(159, "agotada", dt=-.2))], name="e_agotada")
X(L1(159), 1640, "pueblo@overcast", [fc(K12("es43", 9), 760, 1025, 520, 76, "talk", wp=None), fc(K12("es43", 11), 1080, 1020, 490, 96, "drum", wp=None), fc(K12("vil", 4), 1540, 990, 450, 118, "refuse", wp=None)], over=[razon(6)], cam=C("full", "push"), top=[T("cuesta llenar las filas", w(159, "llenar", dt=-.2))], name="e_filas")
X(L1(160), 1636, "parch", top=[grid13(960, 540, 20, 10, 62, 52, a0(160, .4), .8, (170, 60, 50), 17), T("1636", w(160, "1636", dt=-.1), 130, 84), T("compañías de 200 hombres", w(160, "doscientos", dt=-.2), 930, 56)], key="paper", cam=C("wide", "push"), name="e_1636")
X(L1(161), 1690, "parch", top=[grid13(960, 540, 20, 10, 62, 52, -9, .1, (224, 206, 166), 17), grid13(960, 410, 20, 5, 62, 52, -9, .1, (170, 60, 50), 17), T("menos de 100", w(161, "cien", dt=-.4), 930, 60)], key="paper", cam=C("wide", "push"), name="e_menos_de_cien")
X(L1(162), TR, "llano@golden", grp("es43", [(420, 1005), (690, 1030), (1240, 1030), (1510, 1005)], "llano", [70, 80, 100, 110], "idle", 12, k=1.02, look="cam", brow="focused") + [fc(K12("es43", 1), 965, 1042, 550, 90, "idle", wp=ESF)], over=[razon(6)], cam=C("full", "push", "low"), top=[T("el núcleo, la élite", w(162, "núcleo", dt=-.1), 950)], name="e_elite")
X(L1(163), TR, "llano@golden", [fc(K12("es43", 1), 960, 1030, 500, 90, "idle", wp=ESF)], over=[razon(6)], cam=C("wide", "pull"), name="e_no_solo")
X(L1(164), TR, "llano@morning", [fc(K12(k_, 4), x, g, H12("llano", g, 1.0), p_, "idle") for k_, x, g, p_ in (("ita", 340, 1000, 66), ("es43", 640, 1025, 78), ("bor", 1260, 1025, 102), ("irl", 1560, 1000, 114))] + [fc(K12("es43", 3), 950, 1042, 550, 90, "proud", wp=None)], under=[mass("val", 9, 4, "llano", 60, 900, 610, 800, 90, "idle", k=.82), mass("ale", 9, 4, "llano", 1000, 1860, 610, 800, 90, "idle", k=.82)], over=[razon(6)], cam=C("wide", "push"), top=[T("una misma disciplina", w(164, "disciplina", dt=-.4))], name="e_disciplina")
CU(L1(165), 1630, K12("fr43", 2), "rocroi13@overcast", 84, "idle", .92, wp=None, brow="fear", eyes="wide", look=[(0, 40), (.8, "cam")], over=[razon(6)], name="e_lo_que_mas_miedo")
X(L1(166), TR, "llano@storm", grp("es43", [(560, 1010), (960, 1040), (1360, 1010)], "llano", [76, 90, 104], "guard", 20, k=1.08, look="cam", wp="pike", ang=8), over=[crossed(960, 640, 260, w(166, "invencibles", dt=-.1)), razon(6)], cam=C("full", "push"), top=[T("no «españoles invencibles»", w(166, "invencibles", dt=-.3))], name="e_no_invencibles")
X(cut(167, "reclutar"), TR, "campo_alto@golden", under=[lambda pen, t, D, L_=[squadron(400, 340, 9, 5, 40, 32, scale=.84, shot=False, kp=("es43", "es43"), ks=("es43", "es43")), squadron(960, 340, 9, 5, 40, 32, scale=.84, shot=False, seed=8, kp=("val", "val"), ks=("ita", "ita")), squadron(1520, 340, 9, 5, 40, 32, scale=.84, shot=False, seed=9, kp=("ale", "ale"), ks=("bor", "bor")), squadron(680, 700, 9, 5, 40, 32, scale=.9, shot=False, seed=10, kp=("ita", "ita"), ks=("irl", "irl")), squadron(1240, 700, 9, 5, 40, 32, scale=.9, shot=False, seed=12, kp=("bor", "bor"), ks=("val", "val"))]: [q(pen, t, D) for q in L_] and None], over=[razon(6)], cam=C("wide", "pull"), top=[T("un sistema", w(167, "sistema", dt=-.2), 130, 66)], name="e_sistema")
X(cut(167, "mover"), TR, "pueblo@morning", [fc(K12("es43", 15), 1000, 1000, 540, 96, "write", wp=None, look=None), tbl(1000, 1030, 540, .9), fig("mozo", 600, 1030, 510, 60, "jura", look=[(0, 60), (.5, "cam")])], over=[razon(6)], cam=C("full", "push"), top=[T("reclutar · entrenar", w(167, "reclutar", dt=-.1))], name="e_reclutar")
X(cut(167, "a decenas"), TR, "llano_fl@golden", marching("ita", "llano_fl", 500, 4, 3, 660, 1050, 640, 1280, 10), over=[razon(6)], cam=C("wide", "push"), top=[T("mover · mantener", w(167, "mover", dt=-.1))], gags=[("sfx", wt(167, "mover"), "march:3", .45)], name="e_mover")
X(L1(167), TR, "parch", [fc(K12(k_, 5), x, 900, 470, 90 + (i - 2.5) * 5, "idle") for i, (k_, x) in enumerate((("es43", 310), ("ita", 570), ("val", 830), ("ale", 1090), ("bor", 1350), ("irl", 1610)))], top=[T("muchos países · durante generaciones", w(167, "países", dt=-.2), 150, 58)], key="paper", cam=C("wide", None), name="e_generaciones")

# ------------------------------------------------------------------ 168–178  el final
X(L1(168), NW, "dunas16@sunset", [fig(K12("h00", 3), 960, 1030, 480, 268, "idle", wp="pike")], cam=C("wide", "push"), top=[rasgado()], name="f_no_dura")
X(cut(169, "empezó"), NW, "llano_fl@morning", [fc("mauricio", 960, 1040, 560, 86, "proud", wp=None)] + grp("h00", [(480, 1010), (1440, 1010)], "llano_fl", [70, 110], "idle", 6, k=1.0, look="cam"), tags=[("Mauricio de Nassau", "líder rebelde", wt(169, "Mauricio"))], cam=C("full", "push"), name="f_mauricio")
X(L1(169), NW, "campo_alto", over=[lineas(w(169, "empezó", dt=.1), w(169, "delgadas", dt=-.5)), lab(470, 860, "cuadro", w(169, "empezó", dt=.3), 52, box=True), lab(1330, 860, "líneas delgadas", w(169, "delgadas", dt=-.2), 52, box=True)], top=[T("más tiradores, más disparos", w(169, "tiradores", dt=-.2), 130)], cam=C("wide", None), gags=gun(wt(169, "disparo") - .6, wt(169, "disparo") - .2, wt(169, "disparo")), name="f_lineas")
X(cut(170, "ese nuevo"), NW, ("map", "fl16"), over=[pls(*mp("fl16", 2.75, 51.13), w(170, "Nieuwpoort"))], stamps=[(["Nieuwpoort, 1600"], wt(170, "Nieuwpoort"), 560, 300, 62)], cam=C("full", "push", None, (.34, .6)), name="f_nieuwpoort_mapa")
X(cut(170, "aunque los"), NW, "dunas16@morning", [fig(K12("h00", 10 + i), x, g, H12("dunas16", g, 1.05), p_, "aim", wp="arquebus", fires=[f_]) for i, (x, g, p_, f_) in enumerate(((420, 1000, 34, .3), (680, 1030, 38, .7), (940, 1040, 42, 1.1)))] + [fig(K12("pa", 90 + i), x, g, H12("dunas16", g, 1.0), 220, "idle", wp="pike", fall_at=f_) for i, (x, g, f_) in enumerate(((1330, 800, .6), (1540, 870, 1.2), (1740, 800, 1.7)))], over=[humo(.8, 10, (620, 860), 130)], cam=C("wide", "handheld"), gags=gun(L0(170) + 2.6, wt(170, "nuevo") + .4, wt(170, "nuevo") + .9), name="f_mucho_dano")
X(L1(170), NW, "dunas16@golden", fight("dunas16", [(520, 960, 30, 0, 1.4), (1040, 1010, 60, None, 9), (1540, 950, 140, 0, 2.2)], es="pa", tr="h00", k=1.02), over=[humo(0, 9, (600, 840), 110)], cam=C("wide", "handheld"), top=[T("cerca de ganar", w(170, "cerca", dt=-.1))], gags=[snd(170, "cerca", "clash:2", .4)], name="f_cerca")
X(cut(171, "acabó"), 1643, "rocroi13@overcast", grp("es43", [(360, 1005), (640, 1030), (940, 1040), (1240, 1030), (1540, 1005)], "rocroi13", [74, 82, 90, 98, 106], "guard", 24, k=1.02, look="cam", wp="pike", ang=8), under=[mass("es43", 18, 4, "rocroi13", 200, 1720, 640, 830, 90, "idle", k=.84)], over=[humo(0, 11, (620, 840), 130)], stamps=[(["Rocroi, 1643"], wt(171, "Rocroi"), 960, 130, 66)], cam=C("wide", "push"), name="f_rocroi")
X(L1(171), 1643, "rocroi13@sunset", [fc(K12("es43", 30), 960, 1035, 520, 88, "kneel", wp=None, brow="sad")] + dead("es43", [(420, 860), (1500, 880), (1250, 980)], "rocroi13", 40), over=[humo(0, 9, (620, 840), 110, (216, 186, 170))], cam=C("full", "push"), name="f_leyenda")
X(L1(172), NOW, "estudio16", [fc("host", 720, 1030, 600, 78, "point", el=.74, side=.6, say=True), fc("guia", 1300, 1030, 560, 108, "idle", mouth="smile")], cam=C("full", "push"), key="interior", top=[T("vídeo: la batalla de Rocroi", w(172, "vídeo", dt=-.1), size=50)], name="host_rocroi")
X(cut(173, "y por qué"), 1643, "rocroi13@morning", [Rider3("enghien13", 1500, 1000, 470, 118, "stand", coat="white", cloth=(60, 80, 130), look="cam", wp="estoque", arm="up")] + [Rider3(K12("es43", 50 + i), x, 760, 280, 90, "gallop", route=[(x, 740), (x2, 1060)], hz=500, coat=c_, cloth=(150, 44, 40), wp=None, brow="fear") for i, (x, x2, c_) in enumerate(((620, 260, "bay"), (820, 640, "black"), (1000, 1020, "grey")))], over=[humo(0, 9, (640, 860), 120)], cam=C("wide", "handheld"), top=[T("se hunde la caballería", w(173, "hundimiento", dt=-.1))], gags=[("sfx", wt(173, "hundimiento"), "gallop:3", .5)], name="f_caballeria")
X(cut(173, "que siguieron"), 1650, "parch", top=[timeline(520, 1630, 1710, [(1643, "Rocroi", w(173, "golpe", dt=-.2), True), (1704, "el final real", w(173, "final", dt=-.1), True)], w(173, "golpe", dt=-.5), w(173, "golpe", dt=.6)), T("un golpe a la reputación", w(173, "reputación", dt=-.3), 850, 56)], key="paper", cam=C("wide", "push"), name="f_golpe")
X(L1(173), 1655, "llano_fl@golden", grp("es43", [(420, 1010), (700, 1030), (1220, 1030), (1500, 1010)], "llano_fl", [70, 80, 100, 110], "cheer", 60, k=1.0, wp=None) + [fc(K12("es43", 1), 960, 1042, 530, 90, "idle", wp=ESF, mouth="laugh")], cam=C("wide", "push"), name="f_siguieron")
X(L1(174), 1704, "salon18", [fc("felipe5", 960, 1000, 580, 88, "proud")], cam=C("full", "push"), key="interior", top=[T("un cambio de dinastía", w(174, "cambio", dt=-.1))], name="f_dinastia")
X(cut(175, "reorganizó"), 1704, "salon18", [fc("felipe5", 960, 1005, 600, 86, "talk"), fc("coronel04", 1430, 1015, 560, 116, "salute", at=2.0, look=110)], tags=[("Felipe V", "primer Borbón español", wt(175, "Felipe"))], stamps=[(["1704"], wt(175, "1704"), 960, 130, 84)], cam=C("full", "push"), key="interior", name="f_felipe5")
X(L1(175), 1704, "llano@morning", grp("reg", [(360, 1005), (640, 1030), (940, 1040), (1240, 1030), (1540, 1005)], "llano", [70, 80, 90, 100, 110], "idle", 0, k=1.0, look="cam"), under=[mass("reg", 18, 4, "llano", 80, 1840, 610, 810, 90, "idle", k=.82)], cam=C("wide", "push"), top=[T("el modelo francés", w(175, "modelo", dt=-.1))], name="f_modelo_frances")
X(L1(176), 1704, "parch", [fc("maestre00", 520, 900, 500, 80, "idle", wp="pike"), fc(K12("reg", 3), 1400, 900, 500, 100, "idle", t_in=w(176, "regimientos", dt=-.25))], top=[lab(520, 985, "tercio", a0(176, .1), 52, box=True), lab(1400, 985, "regimiento", w(176, "regimientos", dt=-.1), 52, box=True), rt([(760, 620), (960, 560), (1160, 620)], w(176, "convirtieron", dt=-.1), .7)], key="paper", cam=C("wide", "push"), name="f_regimientos")
X(L1(177), 1704, "parch", [fc("maestre00", 520, 900, 520, 80, "proud"), fc("coronel04", 1400, 900, 520, 100, "proud", t_in=w(177, "coroneles", dt=-.3))], top=[lab(520, 985, "maestre de campo", w(177, "maestres", dt=-.1), 52, box=True), lab(1400, 985, "coronel", w(177, "coroneles", dt=-.1), 52, box=True), rt([(760, 620), (960, 560), (1160, 620)], w(177, "pasaron", dt=-.1), .7)], key="paper", cam=C("wide", "push"), name="f_coroneles")
X(L1(178), 1704, "llano@sunset", [fig("maestre00", 960, 1035, 540, 88, "mourn", wp=None, look=None), Prop3(1420, 890, 470, lambda rig, t: [rig.rod(V3(-.9, .03 + i * .03, i * .04), V3(1.0, .06 + i * .03, -.05 + i * .05), .012, (140, 100, 62), parts=5) for i in range(4)] and None), Prop3(500, 890, 470, lambda rig, t: [rig.rod(V3(-1.0, .03 + i * .03, i * .04), V3(.9, .06 + i * .03, -.05 + i * .05), .012, (140, 100, 62), parts=5) for i in range(4)] and None)], cam=C("full", "push"), top=[T("adiós a la pica", w(178, "pica", dt=-.2), size=62)], name="f_adios_pica")

# ------------------------------------------------------------------ 179–195  el balance
hostx(L1(179), "talk", .84, 84, brow="raised", name="host_entonces")
H6 = [a0(179 + i, .15) for i in range(1, 7)]
def recap(n, *a, **k): return X(L1(179 + n), *a, over=[razon(n)], **k)
recap(1, RC, "llano@golden", grp("pa", [(420, 1005), (690, 1030), (1240, 1030), (1510, 1005)], "llano", [70, 80, 100, 110], "idle", 90, k=1.02, look="cam") + [fc("romero", 965, 1042, 550, 90, "proud", wp=None)], cam=C("full", "push", "low"), top=[T("1 · profesionales", w(180, "profesionales", dt=-.2), 960, 62)], name="r_profesionales")
recap(2, RC, "llano@overcast", [fig(K12("ar", 50 + i), x, 1010, 500, p_, "aim", fires=[f_], look=None) for i, (x, p_, f_) in enumerate(((520, 62, .9), (1400, 118, 1.3)))] + [fc(K12("pa", 95), 960, 1045, 560, 90, "guard", ang=10)], cam=C("full", "push"), gags=gun(L0(181) + .9, L0(181) + 1.3), top=[T("2 · la pica y el fuego", w(181, "pica", dt=-.2), 960, 62)], name="r_pica_fuego")
recap(3, RC, "llano@golden", grp("pa", [(420, 1010), (760, 1035), (1160, 1035), (1500, 1010)], "llano", [70, 82, 98, 110], "cheer", 98, k=1.0, wp=None), cam=C("wide", "push"), top=[T("3 · ganaban", w(182, "ganaban", dt=-.2), 960, 62)], name="r_ganaban")
recap(4, EM, "hielo@golden", [fc("bobadilla", 960, 1040, 560, 88, "salute", wp=None, at=.2)] + grp("sit", [(480, 1005), (1440, 1005)], "hielo", [70, 110], "idle", 60, k=1.02, look="cam"), cam=C("full", "push"), top=[T("4 · el honor", w(183, "honor", dt=-.2), 960, 62)], name="r_honor")
recap(5, AM, "amberes@night", [], cam=C("wide", "push"), under=[mass("mot", 12, 2, "amberes", 460, 1460, 880, 960, 90, "exige", k=1.5), incendio(FUE)], top=[T("5 · el miedo", w(184, "arrasar", dt=-.2), 960, 62)], name="r_miedo")
recap(6, TR, "llano@morning", [fc(K12(k_, 6), x, g, H12("llano", g, 1.0), p_, "idle") for k_, x, g, p_ in (("ita", 340, 1000, 66), ("val", 640, 1025, 78), ("ale", 1260, 1025, 102), ("irl", 1560, 1000, 114))] + [fc(K12("es43", 1), 955, 1042, 550, 90, "idle", wp=ESF)], cam=C("wide", "push"), top=[T("6 · media Europa, una bandera", w(185, "media", dt=-.2), 960, 58)], name="r_media_europa")
X(cut(186, "España mi"), NOW, "parch", top=[seis([a0(186, -9)] * 6)], key="paper", cam=C("wide", "push"), name="r_seis")
X(cut(186, "Italia mi"), RC, "pueblo@golden", [fig("mozo", 960, 1020, 480, 270, "idle", route=[(900, 1020), (1010, 820)], hz=595, carry="sack", wp=None), fig(K12("vil", 1), 460, 1000, 450, 40, "wave", look=60)], cam=C("wide", "push"), top=[T("España, mi natura", w(186, "España", dt=-.05), 930, 66)], name="l_espana")
X(cut(186, "Flandes mi"), RC, "llano_it@morning", [fc("mozo_b", 960, 1035, 540, 86, "proud", wp=None, mouth="smile")] + grp("ps", [(520, 1010), (1400, 1010)], "llano_it", [72, 108], "idle", 60, k=1.0, look="cam"), cam=C("full", "push"), top=[T("Italia, mi ventura", w(186, "Italia", dt=-.05), 930, 66)], name="l_italia")
X(L1(186), RC, "llano_fl@storm", tumbas(9), over=[niebla(7, (520, 760), 100)], cam=C("wide", "push"), top=[T("Flandes, mi sepultura", w(186, "Flandes", dt=-.05), 930, 66)], gags=[snd(186, "sepultura", "drums:1", .4)], name="l_flandes")
hostx(L1(187), "shrug", .84, 82, name="host_no_sabemos")
X(L1(188), RC, "llano@golden", marching("ps", "llano", 500, 5, 3, 640, 1040, 600, 1320, 30), cam=C("wide", "push"), gags=[("sfx", L0(188), "march:2.6", .4)], name="l_miles")
X(cut(189, "buscaron"), RC, ("map", "es16"), [fc(K12("vil", i * 2 + 20), x, g, 330, p_, "idle", t_in=w(189, q_, dt=-.15), wp=None, carry=None) for i, (x, g, p_, q_) in enumerate(((1010, 560, 90, "Castilla"), (860, 1000, 84, "Andalucía"), (520, 420, 96, "Galicia")))], over=[pls(*mp("es16", *q), w(189, k_)) for k_, q in (("Castilla", (-3.7, 41.2)), ("Andalucía", (-5.2, 37.4)), ("Galicia", (-7.9, 42.9)))], cam=C("wide", None), name="l_salieron")
X(cut(189, "y acabaron"), RC, "mesina@morning", [fc("mozo_b", 760, 1030, 520, 78, "look_far", wp=None, mouth="smile"), fc(K12("ps", 66), 1120, 1025, 500, 98, "idle", wp="pike")], cam=C("full", "push"), top=[T("fortuna en Italia", w(189, "fortuna", dt=-.1))], name="l_fortuna")
X(cut(189, "sin que"), RC, "llano_fl@overcast", tumbas(7, seed=5) + [fig("cabo", 980, 1030, 480, 268, "idle", wp=None, hp=22)], over=[niebla(6, (520, 720), 90)], cam=C("wide", "push"), name="l_enterrados")
X(L1(189), RC, "llano_fl@sunset", [Prop3(960, 940, 640, cross16)], over=[light15.leaves(14, 5)], cam=C("full", "push"), name="l_sin_nombre")
X(L1(190), NOW, "museo16", [fig("nieto", 820, 1015, 600, 264, "idle", look=[(0, 264), (1.0, "cam")]), fig("abuelo", 1120, 1010, 540, 276, "idle", look=250)], cam=C("full", "push"), key="interior", name="l_recordamos")
X(cut(191, "cuál"), NOW, "parch", top=[seis([w(191, "seis", dt=-.5 + i * .1) for i in range(6)])], key="paper", cam=C("wide", "push"), name="z_seis")
hostx(L1(191), "talk", .86, 86, brow="raised", top=[T("¿cuál fue la más importante?", w(191, "cuál", dt=-.05), size=54)], name="host_pregunta")
hostx(L1(192), "wave", .84, 84, name="host_comentarios")
X(cut(193, "y el del"), NOW, "parch", top=[lambda pen, t, D: heart(420, 560, 110, w(193, "gustado", dt=-.2))(pen, t, D), poster16(1240, 540, "ROCROI", "1643", w(193, "gustado", dt=.2), 0)], key="paper", cam=C("wide", "push"), name="z_rocroi")
X(L1(193), RC, ("map", "eu16"), over=[rt([mp("eu16", 9.0, 45.4), mp("eu16", 7.3, 45.9), mp("eu16", 6.0, 47.2), mp("eu16", 6.2, 49.2), mp("eu16", 4.5, 50.8)], w(193, "Camino", dt=.2), 3.2), pls(*mp("eu16", 9.0, 45.4), w(193, "Italia", dt=-.2)), pls(*mp("eu16", 4.5, 50.8), w(193, "Flandes", dt=-.2))], cam=C("full", "push", None, (.54, .42)), top=[T("vídeo: el Camino Español", w(193, "Camino", dt=-.1), 930)], gags=[("sfx", wt(193, "Camino"), "march:3", .3)], name="z_camino")
X(L1(194), NOW, "estudio16", [fc("host", 640, 1030, 600, 78, "wave"), fc("guia", 1080, 1030, 560, 94, "wave", mouth="smile"), fc("abuelo", 1460, 1035, 570, 108, "wave")], cam=C("full", "push"), key="interior", name="host_proximo")
X(TOTAL_VO + 1.6, NOW, "campo_alto@sunset", under=[squadron(960, 600, 15, 8, march=-10)], cam=C("wide", "pull"), top=[bt(["HISPANIA COTIDIANA"], a0(195, -.1), 92, 960)], name="z_fin")
SHOTS = S



# ------------------------------------------------------------------ assembly
def _wrap(fn, look, seed, gags=(), start=0.0):
    mood, atm = look
    def f(t, D):
        img = fn(t, D)
        if mood in ("day", "warm", "night", "candle"):
            img = scenery.enhance(img, t, ("warmin" if getattr(fn, "key", "") == "interior" else "warmout") if mood == "warm" else mood, atm, seed)
        if mood == "plain": img = scenery._corners(img, 0.22)      # v12: clean air, no cut-out grass
        if atm:
            pen = Pen()
            if atm == "embers": PL.motes(pen, t, 30, (300, 300, W, 1080), (255, 200, 130), seed=5, rise=55)
            if atm == "dust": PL.motes(pen, t, 22, (0, 0, W, 1080), (255, 236, 200), seed=7, rise=10, alpha=90)
            img = comp(img, pen)
        if mood == "paper":   # v9: no dead stills: slow push on every paper shot
            z = 1 + 0.045 * min(1.0, t / max(D, 0.1)); img = img.transform((W, H), Image.AFFINE, (1 / z, 0, W / 2 * (1 - 1 / z), 0, 1 / z, H / 2 * (1 - 1 / z)), Image.BICUBIC)
        if mood == "plain": img = light15.wash(img, getattr(fn, "key", "day"), t)      # v15: the sun of the shot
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
    sheet.save(os.path.join(HERE, "qc", f"ep16_{part}.jpg"), quality=86)


def mux():
    import audio16
    lst = os.path.join(BUILD, "segs_all.txt")
    with open(lst, "w") as f:
        for s in SC: f.write(f"file '{s['id']}.mp4'\n")
    wav = os.path.join(BUILD, "mix_all.wav"); audio16.build(wav, SC, TOTAL)
    out = os.path.join(EP, "11_EXPORT", "EP016_miedo_a_los_tercios_v01.mp4"); tmp = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", "acompressor=threshold=0.25:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.8:level=false",
                    "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-shortest", tmp], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-c", "copy", "-movflags", "+faststart", out], check=True)
    os.remove(tmp); print("done", out, round(TOTAL, 2))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "list"
    bad = cast11.check(YEARS)
    if bad: print("COSTUME ERRORS:"); [print("  ", b) for b in bad]
    if mode == "check": print(len(SC), "shots;", "costume errors:", len(bad), "; shots under 0.7 s:", [(s["name"], round(s["D"], 2)) for s in SC if s["D"] < 0.7]); meter()
    elif mode == "list":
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
