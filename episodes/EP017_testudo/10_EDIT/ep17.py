# -*- coding: utf-8 -*-
"""EP017 «La tortuga romana (testudo)» — shot table, QC stills, render and mux (v5 system: 1525 wardrobe + armour (ren), warhorses and
riders (horse), gunpowder acts (actions3: arquebus cycle, pikes, sappers, cannon), Pavía/Mirabello/Madrid/Bidasoa plates
(world25), real-geography maps (geomap), chapter cards and name tags).
    python ep17.py list
    python ep17.py stills P0 | all            -> qc/ep9_<part>.jpg (3 frames per shot)
    python ep17.py render [--jobs N] [--part P0] [--force]
    python ep17.py mux                        -> 11_EXPORT/EP017_la_tortuga_romana_v01.mp4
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


# =================================================================== v17 DSL additions (spliced after dsl16 by build17.py)
import cast17, world17, gym17
from cast17 import K12
from gym17 import Testudo, camel17, ballista17, carro17, mula17
world12.IND.update(world17.IND); world12.IND["estudio17"] = None
def hostx(end, act="talk", size=.80, psi=84, **k): return CU(end, 2026, "host", "estudio17", psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))
OPEN.update({"sierra36": ("hierba", "lanzas"), "paso36": ("hierba",), "carras": ("hierba", "lanzas"), "colina17": (), "estepa17": ("hierba",), "sentino": ("hierba", "rama"), "cremona": ("hierba", "lanzas"), "barna801": ("hierba", "lanzas"), "aquilonia": ("hierba",), "heraclea": ("hierba", "rama"), "dura17": (), "kiev14": ()})
COATS = ("bay", "white", "chestnut", "grey", "black"); CLO = ((60, 96, 120), (150, 60, 52), (84, 110, 78), (176, 130, 62)); TWI = {215: 90, 325: -120, 300: -90, 240: 90, 205: 100, 335: -110}
def _hz(bg): return world12.CAM12[bg.split("@")[0]][0]
def tes(bg, x, g, k=1.0, **kw): return Testudo(x, g, H12(bg, g, k), **kw)
def jin(i, bg, x, g, x1=None, g1=None, psi=None, arco=True, k=.92, **kw):
    """a Parthian horse archer who rides from (x, g) to (x1, g1), shooting; faces turned to us"""
    rt_ = None if x1 is None else [(x, g), (x1, g1)]; q = dict(wp=None, look="cam", coat=COATS[i % 5], cloth=CLO[i % 4], hz=_hz(bg), route=rt_, seed=i * .23 % 1); gait = kw.pop("gait", "gallop" if rt_ else "stand"); away = rt_ and g1 < g
    if arco: q.update(ract="arco", per=1.7, off=i * .43)
    if away and arco: q["twist"] = 90 if x1 < x else -110
    q.update(kw); return Rider3(kw.pop("who", None) or K12("par", i), x, g, H12(bg, g, k), psi if psi is not None else 60, gait, **{a: b for a, b in q.items() if a != "who"})
def cata(i, bg, x, g, x1=None, g1=None, psi=70, k=.95, **kw): return Rider3(K12("cata", i), x, g, H12(bg, g, k), psi, kw.pop("gait", "gallop" if x1 is not None else "stand"), **dict(dict(wp="kontos", bard=((186, 148, 86), (150, 154, 166))[i % 2], coat=COATS[(i * 3) % 5], look="cam", hz=_hz(bg), route=None if x1 is None else [(x, g), (x1, g1)], seed=i * .31 % 1), **kw))
def horda(bg, n, x0, x1, g, dx=0, dg=120, start=0, **kw): return [jin(start + i, bg, lerp(x0, x1, i / max(1, n - 1)), g + (i * 37 % 5) * 5, lerp(x0, x1, i / max(1, n - 1)) * (1 + .0) + dx + (lerp(x0, x1, i / max(1, n - 1)) - 960) * .7, g + dg + (i * 53 % 7) * 9, **kw) for i in range(n)]
def fila(kind, bg, g, n, dx, x=960, psi=88, k=1.0, start=0, **kw): return [fc(K12(kind, start + i), x + (i - (n - 1) / 2) * dx, g, H12(bg, g, k), psi + (i - (n - 1) / 2) * -1.5, "tortuga", seed=.1 * i, **{a: _deal(b, i) for a, b in kw.items()}) for i in range(n)]
def muro(bg, g, kind="l36", n=7, k=1.0, low=0, up=1, rows=3, cols=None, psi=88, start=0, dx=None, back=34, **kw):
    """front rank with the shield before the body, ranks behind with the shield overhead: (under, acts)"""
    h = H12(bg, g, k); dx = dx or h * .37; w_ = dx * n; cols = cols or int(n * 1.05); return [mass(kind, cols, rows, bg, 960 - w_ * .5, 960 + w_ * .5, g - back * rows, g - back * .8, psi, "tortuga", start=start + 2, k=world12.CAM12[bg.split("@")[0]][1] * k * 1.06, jit=.05, low=low * .8, up=up)], fila(kind, bg, g, n, dx, psi=psi, k=k, start=start, low=low, up=0, **kw)


# ------------------------------------------------------------------ arrows
def _arrow(pen, x, y, dx, dy, ln, w_=3.4):
    pen.line([(x - dx * ln, y - dy * ln), (x, y)], OUT, w_ * 2); pen.line([(x - dx * ln, y - dy * ln), (x, y)], (200, 162, 104), w_)
    for c_ in (1, -1): pen.poly([(x - dx * ln, y - dy * ln), (x - dx * ln * .78, y - dy * ln * .78), (x - dx * ln * .84 + c_ * dy * ln * .10, y - dy * ln * .84 - c_ * dx * ln * .10), (x - dx * ln * 1.04 + c_ * dy * ln * .10, y - dy * ln * 1.04 - c_ * dx * ln * .10)], fill=(238, 230, 212), outline=OUT, w=1.4)
def lluvia(te, n, t0, t1, bounce=.35, seed=5, side=-1, fl=.42):
    """arrows falling on a testudo: some glance off and tumble away, the rest strike home (the stuck ones are drawn by the testudo itself)"""
    r = random.Random(seed); L = [((i + r.random()) / n, r.uniform(-.2, (te.rows - 1) * te.DF), r.uniform(-.5, .5) * te.cols * te.DL, r.random() < bounce, r.uniform(.8, 1.2), r.choice((-1, 1))) for i in range(n)]
    def f(pen, t, D):
        a, b = lo(t0), lo(t1)
        for u0, ff, l, bn, q, sg in L:
            tt = t - lerp(a, b, u0)
            if tt < -fl or tt > (.8 if bn else .05): continue
            x, y, m = te.at(ff, l, 0, t); ln = m * .34
            if tt <= 0: u = -tt / fl; X0, Y0 = x + side * 620 * q * u, y - 640 * u * q; d = math.hypot(side * 620, -640); _arrow(pen, X0, Y0, -side * 620 / d, 640 / d, ln)
            elif bn: a_ = tt * 11 * sg + .7; _arrow(pen, x + sg * 320 * tt * q, y - 340 * tt + 620 * tt * tt, math.cos(a_), math.sin(a_), ln * .9); (star(pen, x, y, m * .10, None, 4) if tt < .12 else None)
    return f
def nube(t0, t1, n=170, seed=3, y=(20, 330), dir=1, size=46, x=(-500, 1500), dy=120):
    """a cloud of arrows crossing the sky"""
    r = random.Random(seed); L = [(r.random(), r.uniform(*y), r.uniform(*x), r.uniform(.8, 1.25)) for _ in range(n)]
    def f(pen, t, D):
        a, b = lo(t0), lo(t1)
        for u0, yy, xx, q in L:
            u = (t - lerp(a, b, u0)) / 1.5
            if not 0 < u < 1: continue
            x_ = xx + 1900 * u * q; x_ = x_ if dir > 0 else W - x_; sl = (u - .5) * .9; d = math.hypot(1, sl); y_ = yy + dy * (2 * u - 1) ** 2; s = size * q; dx_ = dir / d; pen.line([(x_ - dx_ * s, y_ - sl / d * s), (x_, y_)], (44, 32, 30), 5 * q); pen.line([(x_ - dx_ * s, y_ - sl / d * s), (x_ - dx_ * s * .7, y_ - sl / d * s * .7)], (232, 224, 206), 6 * q)
    return f
def oscurece(t0, dur=1.0, a=110): return lambda pen, t, D: dim14(pen, int(a * ease_io(prog(t, lo(t0), lo(t0) + dur))))
def polvo(specs, col=(214, 190, 146), a=150): return smoke(specs, a, col)
def bandada(t0, t1, box, n=18, seed=4, x0=(-200, 700), y0=(60, 240), fl=.9): return rain14(n, t0, t1, box, ("flecha",), seed, x0=x0, y0=y0, fl=fl)
def clavadas(pts):
    """arrows standing in the ground"""
    def f(pen, t, D):
        for i, (x, y, s) in enumerate(pts): a = 1.2 + .5 * math.sin(i * 2.3); _arrow(pen, x, y, -math.cos(a) * (1 if i % 2 else -1), math.sin(a), s)
    return f
def suelo(n, x=(60, 1860), g=(700, 1040), seed=2, s=(40, 90)): r = random.Random(seed); return clavadas(sorted([(r.uniform(*x), r.uniform(*g), r.uniform(*s)) for _ in range(n)], key=lambda q: q[1]))


# ------------------------------------------------------------------ shields as things
def Esc(name, x, y, H_, at=None, psi=90, tilt=0.0, turn=0.0, up=0.0):
    """one big shield, H_ = its height in pixels; it grows in at `at`"""
    k = R3_.SHIELDS[name]["h"]; h = H_ / k
    def fn(rig, t):
        n = ground17(psi + turn * math.sin(t * .8)); R3_.scutum(rig, V3(0, 1.0, 0), V3(n[0], .06, n[1]), V3(math.sin(tilt), math.cos(tilt), 0), name)
    p = Prop3(x, y + h * 1.0, h, fn, pitch=2, persp=.05); d0 = p.draw
    def d(pen, t, D, key=None):
        if at is None or t >= lo(at): d0(pen, t, D, key)
    p.draw = d; p.shadow = False; return p
import roma3 as R3_
from rig3 import V as V3
def ground17(psi): a = math.radians(psi); return math.cos(a), math.sin(a)
def capas(ats, cloth=None, hide=None, x=960, y=930, wx=620, dz=150, press=None):
    """the plywood of Dura: strips side by side, three layers crossed, then cloth and leather; drawn as sheets floating one over the other"""
    P = lambda a, b, z: (x + (a - b) * wx * .5, y - 210 - z + (a + b - 1) * 175)
    def sheet(pen, z, col, u, dirn=None, n=9, a_=255):
        up = (1 - u) * 260; T_ = 14; q = [P(0, 0, z + up), P(1, 0, z + up), P(1, 1, z + up), P(0, 1, z + up)]; al = int(a_ * min(1, u * 2)); pen.poly([q[3], q[2], (q[2][0], q[2][1] + T_), (q[3][0], q[3][1] + T_)], fill=sh17(col, .72) + (al,), outline=OUT + (al,), w=3); pen.poly([q[2], q[1], (q[1][0], q[1][1] + T_), (q[2][0], q[2][1] + T_)], fill=sh17(col, .60) + (al,), outline=OUT + (al,), w=3)
        if dirn is None: pen.poly(q, fill=col + (al,), outline=OUT + (al,), w=4)
        else:
            for i in range(n): c = sh17(col, 1 + .10 * math.sin(i * 2.4)); a, b = i / n, (i + 1) / n; pen.poly([P(a, 0, z + up), P(b, 0, z + up), P(b, 1, z + up), P(a, 1, z + up)] if dirn else [P(0, a, z + up), P(1, a, z + up), P(1, b, z + up), P(0, b, z + up)], fill=c + (al,), outline=OUT + (al,), w=3)
    def f(pen, t, D):
        k = 1 - (.86 * ease_io(prog(t, lo(press), lo(press) + .9)) if press is not None else 0)
        for i, at in enumerate(ats):
            u = ease_out(prog(t, lo(at), lo(at) + .5))
            if u > 0: sheet(pen, i * dz * k, ((224, 188, 132), (206, 164, 108), (232, 200, 146))[i], u, i % 2 == 0)
        for j, (at, c) in enumerate(((cloth, (240, 234, 216)), (hide, (176, 60, 50)))):
            u = ease_out(prog(t, lo(at), lo(at) + .5)) if at is not None else 0
            if u > 0: sheet(pen, (len(ats) + j) * dz * k, c, u)
    return f
def sh17(c, k): return tuple(max(0, min(255, int(v * k))) for v in c[:3])
def corte(at, hits, x=960, y=760, R=560):
    """section of the curved shield; hits = [(time, angle in degrees from the top, glance?)]"""
    P = lambda a, r: (x + math.sin(math.radians(a)) * r, y + 230 - math.cos(math.radians(a)) * r)
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .4))
        if u <= 0: return
        am = 56 * u
        for r0, r1, c in ((R - 46, R - 26, (206, 164, 108)), (R - 26, R - 8, (226, 190, 132)), (R - 8, R + 12, (206, 164, 108)), (R + 12, R + 20, (240, 234, 216)), (R + 20, R + 34, (176, 44, 38))): pen.poly([P(a, r1) for a in np_lin(-am, am, 30)] + [P(a, r0) for a in np_lin(am, -am, 30)], fill=c, outline=OUT, w=3)
        for i, (ht, a, gl) in enumerate(hits):
            tt = t - lo(ht)
            if tt < -.35: continue
            px, py = P(a, R + 34); sg = 1 if a > 0 else -1; d = (-.0, 1.0) if not gl else (sg * .72, .69); L_ = 260
            if tt < 0: k = -tt / .35; _arrow(pen, px - d[0] * 900 * k, py - d[1] * 900 * k, d[0], d[1], L_, 9)
            elif gl: q = tt * 3.0 * sg; e = (sg * math.cos(.1), -.35); _arrow(pen, px + sg * 900 * tt + e[0] * 80, py - 260 * tt + 300 * tt * tt, math.cos(q * .6) * sg, -.25 + math.sin(tt * 3), L_, 9); (star(pen, px, py, 60, None, 5) if tt < .14 else None)
            else: w_ = 5 * math.sin(tt * 40) * math.exp(-tt * 7); _arrow(pen, px + 0, py + 48, w_ / 60, 1, L_, 9); (star(pen, px, py, 40, None, 4) if tt < .12 else None)
    return f
def tejas(at, x=960, y=560, cols=9, rows=5, s=120, hole=None):
    """roof tiles that slide into place"""
    def f(pen, t, D):
        for j in range(rows - 1, -1, -1):
            for i in range(cols):
                u = ease_out(prog(t, lo(at) + (rows - 1 - j) * .10 + i * .02, lo(at) + (rows - 1 - j) * .10 + i * .02 + .3))
                if u <= 0: continue
                a = x + (i - (cols - 1) / 2 + (.5 if j % 2 else 0)) * s; b = y + (rows / 2 - j) * s * .66 - (1 - u) * 200; c = sh17((196, 98, 66), 1 + .10 * math.sin(i * 1.7 + j * 2.9)); pen.poly([(a - s * .5, b - s * .55), (a + s * .5, b - s * .55), (a + s * .5, b + s * .18)] + [(a + s * .5 * math.cos(q), b + s * .18 + s * .34 * math.sin(q)) for q in np_lin(0, 3.1416, 10)] + [(a - s * .5, b + s * .18)], fill=c, outline=OUT, w=4); pen.line([(a - s * .3, b - s * .4), (a - s * .3, b + s * .2)], sh17(c, 1.2), 5)
    return f


# ------------------------------------------------------------------ the formation from above
def plano17(shell, core, roof=None, cx=960, cy=560, cols=16, rows=9, g=74, mul=None, lig=None, cab=None, names=True):
    """Dio's rectangle: shell = the curved shields all round, core = what is inside, roof = the shields that close it"""
    def f(pen, t, D):
        w2, h2 = cols * g / 2, rows * g / 2; n = 0; per_ = []
        for i in range(cols): per_ += [(cx - w2 + (i + .5) * g, cy - h2, 0), (cx - w2 + (i + .5) * g, cy + h2, 0)]
        for j in range(rows): per_ += [(cx - w2 - g * .1, cy - h2 + (j + .5) * g, 1), (cx + w2 + g * .1, cy - h2 + (j + .5) * g, 1)]
        for at, s, box_, kind in ((mul or core, "animales de carga", (cx - w2 * .62, cx + w2 * .62, cy + g * 1.5), "m"), (lig or core, "tropas ligeras", (cx - w2 * .72, cx + w2 * .72, cy), "l"), (cab or core, "caballería", (cx - w2 * .62, cx + w2 * .62, cy - g * 1.5), "c")):
            for i in range(9 if kind == "l" else 6):
                k = 9 if kind == "l" else 6; u = back_out(prog(t, lo(at) + i * .04, lo(at) + i * .04 + .3)); x = lerp(box_[0], box_[1], i / (k - 1)); y = box_[2]
                if u < .05: continue
                if kind == "l": pen.ellipse(x, y, 17 * u, 17 * u, fill=(214, 186, 130), outline=OUT, w=3); pen.ellipse(x, y, 7 * u, 7 * u, fill=(96, 70, 54), outline=None, w=0)
                else: c = (150, 122, 96) if kind == "m" else (120, 76, 50); u *= 1.35; pen.ellipse(x, y, 36 * u, 14 * u, fill=c, outline=OUT, w=3); pen.ellipse(x + 38 * u, y, 14 * u, 8 * u, fill=c, outline=OUT, w=3); (([pen.ellipse(x - 4, y + q * 13 * u, 14 * u, 8 * u, fill=(206, 176, 116), outline=OUT, w=2) for q in (-1, 1)]) if kind == "m" else (pen.ellipse(x - 2, y, 12 * u, 14 * u, fill=(176, 50, 44), outline=OUT, w=2), pen.ellipse(x - 2, y, 6 * u, 6 * u, fill=(196, 200, 208), outline=None, w=0)))
        for i, (x, y, v) in enumerate(per_):
            u = back_out(prog(t, lo(shell) + i * .012, lo(shell) + i * .012 + .3))
            if u < .05: continue
            a, b = (12, g * .52) if v else (g * .52, 12); pen.poly([(x - a * u, y - b * u), (x + a * u, y - b * u), (x + a * u, y + b * u), (x - a * u, y + b * u)], fill=(176, 40, 36), outline=OUT, w=4); pen.ellipse(x, y, 7, 7, fill=(214, 220, 228), outline=OUT, w=2)
        if roof is not None:
            for j in range(rows):
                for i in range(cols):
                    u = back_out(prog(t, lo(roof) + (i + j) * .03, lo(roof) + (i + j) * .03 + .25))
                    if u > .05: x, y = cx - w2 + (i + .5) * g, cy - h2 + (j + .5) * g; q = g * .54 * u; pen.poly([(x - q, y - q), (x + q, y - q), (x + q, y + q), (x - q, y + q)], fill=sh17((176, 48, 42), 1 + .1 * math.sin(i * 3 + j * 5)), outline=OUT, w=3); pen.ellipse(x, y, 8 * u, 8 * u, fill=(214, 220, 228), outline=OUT, w=2)
    return f
def dilema(a1, a2, b1, b2):
    """the trap of Carrhae: closed → crushed by lances; open → shot down. Two boards side by side"""
    def f(pen, t, D):
        for k, (x, s, at, bt_, closed) in enumerate(((530, "CERRADOS", a1, a2, True), (1390, "ABIERTOS", b1, b2, False))):
            u = ease_out(prog(t, lo(at), lo(at) + .5))
            if u <= 0: continue
            pen.poly([(x - 390, 190), (x + 390, 190), (x + 390, 940), (x - 390, 940)], fill=(246, 236, 208), outline=OUT, w=6); pen.text((x, 250), s, F("BOOKOSB.TTF", 64), fill=PAPER); gp = 48 if closed else 96; n = 7 if closed else 5; sh_ = ease_io(prog(t, lo(bt_), lo(bt_) + .8)); r = random.Random(3)
            for j in range(5 if closed else 4):
                for i in range(n):
                    px, py = x + (i - (n - 1) / 2) * gp, 640 + (j - 2) * gp * (1 if closed else .8); hit = r.random()
                    if closed: d = max(0, 1 - abs(i - n // 2) / 3) * sh_; px += (i - n // 2 + .3) * 40 * sh_ * (1 if j < 4 else .5); py += 60 * d; dead = d > .55
                    else: dead = hit < .5 * sh_
                    pen.ellipse(px, py, 19, 19, fill=(150, 130, 116) if dead else (176, 48, 42), outline=OUT, w=3); (pen.line([(px - 9, py - 9), (px + 9, py + 9)], (60, 40, 36), 5) if dead else None)
            if closed:
                for i in (-1, 0, 1): yy = lerp(330, 560, sh_) + abs(i) * 26; xx = x + i * 84; pen.poly([(xx, yy + 78), (xx - 30, yy - 24), (xx + 30, yy - 24)], fill=(150, 154, 166), outline=OUT, w=4); pen.line([(xx, yy + 60), (xx, yy + 128)], (110, 76, 50), 7)
            else:
                for i in range(16): v = (t * 1.3 + i * .377) % 1; xx, yy = x - 340 + (i * 251 % 680), lerp(320, 830, v); (_arrow(pen, xx, yy, 0, 1, 60) if sh_ > .1 else None)
            if sh_ > .9: pen.text((x, 890), "arrollados" if closed else "acribillados", F("BOOKOSBI.TTF", 56), fill=(176, 40, 36))
    return f
def balanza(x, y, at, at2, s="10 kg"):
    """a steelyard with a shield on its hook"""
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at2))); a = -.16 + .16 * u + .02 * math.sin(t * 5) * (1 - u); P = lambda d, e=0: (x + d * math.cos(a) - e * math.sin(a), y + d * math.sin(a) + e * math.cos(a)); pen.line([(x, y - 190), (x, y)], OUT, 12); pen.line([P(-150), P(470)], OUT, 26); pen.line([P(-148), P(468)], (150, 130, 96), 16); [pen.line([P(60 + i * 40, -8), P(60 + i * 40, 10)], OUT, 3) for i in range(10)]; w_ = P(60 + 340 * u); pen.line([w_, (w_[0], w_[1] + 70)], OUT, 6); pen.ellipse(w_[0], w_[1] + 104, 40, 46, fill=(120, 124, 134), outline=OUT, w=5); h_ = P(-140); pen.line([h_, (h_[0], h_[1] + 60)], OUT, 8)
        if t >= lo(at2): pen.text((w_[0] + 10, w_[1] + 210), s, F("BOOKOSB.TTF", 96), fill=(176, 40, 36))
    return f
def cartel17(x, y, a, b, at, w_=640, h_=370):
    """frame of the other video, figures are set in it by the shot"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .4))
        if u < .05: return
        W_, H_ = w_ * u, h_ * u; pen.poly([(x - W_ + 14, y - H_ + 16), (x + W_ + 14, y - H_ + 16), (x + W_ + 14, y + H_ + 16), (x - W_ + 14, y + H_ + 16)], fill=(90, 66, 46, 120), outline=None, w=0); pen.poly([(x - W_, y - H_), (x + W_, y - H_), (x + W_, y + H_), (x - W_, y + H_)], fill=(150, 176, 170), outline=OUT, w=9); pen.poly([(x - W_ + 5, y + H_ * .30), (x + W_ - 5, y + H_ * .30), (x + W_ - 5, y + H_ - 5), (x - W_ + 5, y + H_ - 5)], fill=(196, 172, 116), outline=None, w=0); pen.text((x, y - H_ * .76), a, F("BOOKOSB.TTF", max(8, 78 * u)), fill=(252, 240, 214), stroke=6, stroke_fill=(70, 30, 26)); pen.text((x, y + H_ + 66), b, F("BOOKOSB.TTF", max(8, 52 * u)), fill=PAPER)
    return f
def rayos(n=5, seed=2, a=46):
    """light between the shields, seen from inside"""
    r = random.Random(seed); L = [(r.uniform(200, 1700), r.uniform(20, 60), r.uniform(-.5, .5)) for _ in range(n)]
    return lambda pen, t, D: [pen.poly([(x, -10), (x + w_, -10), (x + w_ * 3 + sl * 900, H), (x - w_ * 2 + sl * 900, H)], fill=(255, 236, 180, int(a * (.8 + .2 * math.sin(t * 1.3 + x)))), outline=None, w=0) for x, w_, sl in L]
def tapa(at=None, y=250, seed=4, name="s36", n=11):
    """the underside of the roof, close to the lens: the top of the picture is closed with shields"""
    def f(pen, t, D):
        r = random.Random(seed)
        for j in range(2):
            for i in range(n): x = (i + (.5 if j else 0)) / (n - 1) * (W + 200) - 100; yy = y - 150 + j * 90 + r.uniform(-14, 14) + 4 * math.sin(t * 2 + i); w_, h_ = 128, 84; pen.ellipse(x, yy - 60, w_, h_ + 40, fill=sh17((112, 80, 54), .86 + .10 * j + .05 * math.sin(i * 2)), outline=OUT, w=5); pen.line([(x - w_ * .8, yy - 34), (x + w_ * .8, yy - 34)], (76, 54, 38), 10)
        pen.poly([(-10, -10), (W + 10, -10), (W + 10, y - 210), (-10, y - 210)], fill=(56, 40, 34), outline=None, w=0)
    return f
def sobre(f, te): f.zs = te.g + 1; return f      # stands on the roof: painted after the shields
def encima(te, who, f, l0, l1, psi, act="idle", k=.98, **kw):
    """a man who stands or walks on the roof: placed from the testudo itself"""
    a = te.at(f, l0); b = te.at(f, l1); mv = dict(look="cam", route=[(a[0], a[1]), (b[0], b[1])], hz=-9000) if l1 != l0 else dict(look="cam"); return sobre(fig(who, a[0], a[1], a[2] * k, psi, act, **dict(mv, **kw)), te)
def rocas(L):
    """boulders let go from the wall: [(time, x0, y0, x1, y1, radius)]"""
    def f(pen, t, D):
        for i, (at, x0, y0, x1, y1, R) in enumerate(L):
            q = t - lo(at); fl = .55
            if q < 0: continue
            u = min(1, q / fl); b = max(0, q - fl); x = lerp(x0, x1, u) + 60 * b * (1 if i % 2 else -1); y = lerp(y0, y1, u * u) + min(26, 60 * b); r = random.Random(i); a0_ = q * 3 if b == 0 else fl * 3; P_ = [(x + math.cos(a0_ + k * .785) * R * (.84 + .3 * r.random()), y + math.sin(a0_ + k * .785) * R * (.74 + .24 * r.random())) for k in range(8)]; pen.poly(P_, fill=(158, 150, 140), outline=OUT, w=5); pen.poly([P_[k] for k in (5, 6, 7)] + [(x, y)], fill=(188, 180, 168), outline=None, w=0); (star(pen, x1, y1, R * 1.9, None, 6) if 0 < b < .13 else None)
    return f
def cae17(t0, x0, y0, x1, y1, h, planks=9):
    """the engine tips over the edge and takes the parapet with it"""
    p = Prop3(x0, y0, h, lambda rig, t: ballista17(rig, t, 60, p.roll)); p.roll = 0; p.shadow = False; r = random.Random(4); PL_ = [(r.uniform(-170, 170), r.uniform(-1.2, 1.2), r.uniform(.8, 1.2), r.uniform(2, 6)) for _ in range(planks)]
    def f(pen, t, D):
        q = t - lo(t0); push = clamp17(q / .7); u = clamp17((q - .7) / .75); p.x = lerp(x0, x1, push * .25 + u * .75); p.g = y0 + (y1 - y0) * u * u; p.roll = -26 * push - 120 * u
        for dx, va, m, om in PL_:
            v = max(0, q - .75); yy = min(y1 + 10, y0 + 40 + 1050 * v * v * m); a = 1.5 + (om * v if yy < y1 else om * .55); x = x0 + dx + va * 190 * min(v, .75); c, s_ = math.cos(a), math.sin(a); (pen.poly([(x + c * 62 + s_ * 11, yy + s_ * 62 - c * 11), (x + c * 62 - s_ * 11, yy + s_ * 62 + c * 11), (x - c * 62 - s_ * 11, yy - s_ * 62 + c * 11), (x - c * 62 + s_ * 11, yy - s_ * 62 - c * 11)], fill=(140, 94, 56), outline=OUT, w=4) if v > 0 else None)
        p.draw(pen, t, D, "day"); (star(pen, x1, y1 - 30, 190, None, 6) if 1.45 < q < 1.62 else None)
    return f
def clamp17(v): return max(0.0, min(1.0, v))
def sube(te, who, l, f0, f1, t0, **kw):
    """runs up over the shields toward the wall"""
    a, b = te.at(f0, l), te.at(f1, l * .9); return sobre(fig(who, a[0], a[1], a[2] * .98, 270, "idle", look=None, route=[(a[0], a[1]), (b[0], b[1])], hz=-9000, run=True, t0=t0, end_act="climb", **kw), te)
DIO = ("Casio Dion, «Historia romana»", "libro 49, 29–31"); DIO40 = ("Casio Dion, «Historia romana»", "libro 40, 21–24"); PLA = ("Plutarco, «Vida de Antonio»", "45 y 50"); PLC = ("Plutarco, «Vida de Craso»", "23–31"); LIV44 = ("Tito Livio, «Historia de Roma»", "libro 44, 9"); LIV10 = ("Tito Livio, «Historia de Roma»", "libro 10, 41"); LIVS = ("Tito Livio, «Historia de Roma»", "libro 10, 29"); TAC = ("Tácito, «Historias»", "libro 3, 27–29"); POL = ("Polibio, «Historias»", "libro 6, 23")
WALL17 = {"heraclea": (4.6, 5.6, 4.6 + .75, 5.0), "cremona": (3.6, 4.5, 3.6 + 1.0, 3.7), "cremona_r": (3.6, 4.5, 3.6 + 1.0, 3.7), "aquilonia": (5.3, 8.2, 6.0, 7.2), "aquilonia_ab": (5.3, 8.2, 6.0, 7.2), "barna801": (8.6, 5.8, 8.6 + .8, 5.2)}
_wall14 = wall
def wall(bg, xs, kind, psi=90, act="idle", start=0, big=1.55, **kw):
    """defenders on the walls of EP017: (height of the walk, its z, top edge of the parapet, z of the edge)"""
    n = bg.split("@")[0]
    if n not in WALL17: return _wall14(bg, xs, kind, psi, act, start, big, **kw)
    y, z, yc, zc = WALL17[n]; out = []
    for i, x in enumerate(xs): sx, sy, h = at3(n, x, y, z); cy = at3(n, x, yc, zc)[1]; kk = {a: _deal(v, i) for a, v in kw.items()}; kk.setdefault("seed", (i * .37) % 1); kk.setdefault("look", "cam"); out.append(Clip(K12(kind, start + i) if kind in cast12.KERA else kind, sx, sy, h * big, psi[i % len(psi)] if isinstance(psi, list) else psi, act, cy, **kk))
    return out
def snd(n, word, what, v=.4, occ=1, dt=0.0): return ("sfx", wt(n, word, occ) + dt, what, v)
def dead(kind, pts, bg, start=0, k=.95): return [Fig(K12(kind, start + i), x, g, H12(bg, g, k), 20 + (i * 67) % 320, "idle", fall_at=-9, fall_back=i % 2 == 0, wp=None) for i, (x, g) in enumerate(pts)]
def T(s, at, y=130, size=56, x=960, col=PAPER): return lab(max(x, 486 + _w16(s, size)) if y < 200 and x == 960 else x, y, s, at, size, col, box=True)


# =================================================================== EP017 «La tortuga romana (testudo)» — 1–50
S.clear(); YEARS.clear()
BB = {"or17": (27.969, 30.6, 57.431, 43.8), "it17": (4.235, 39.7, 21.565, 46.8), "mac17": (16.879, 36.6, 30.121, 42.35), "ca17": (-5.557, 39.7, 8.957, 45.7)}
def mp(m, lon, lat): b = BB[m]; return ((lon - b[0]) / (b[2] - b[0]) * W, (b[3] - lat) / (b[3] - b[1]) * H)
NOW, AN, CR = 2026, -36, -53
SR = "sierra36"; PS = "paso36"
# ------------------------------------------------------------------ 1–21 la lluvia de flechas
X(L1(1), AN, "paso36@overcast", marching("l36m", "paso36", 440, 3, 3, 620, 1010, 800, 1120, 0, hmul=.86), under=[niebla(8, (420, 620), 90)], over=[humo(0, 6, (900, 1050), 60, (206, 190, 160))], cam=C("wide", "push"), top=[bt(["36 a. C."], w(1, "36", dt=-.15), 120, 180)], gags=[("sfx", 0.1, "march:3", .5), ("sfx", 0.0, "wind:8", .35)], name="i_36")
X(cut(2, "un ejército"), AN, ("map", "or17"), over=[ring(*mp("or17", 45.6, 38.6), 260, 150, w(2, "Armenia", dt=-.1)), pls(*mp("or17", 46.4, 37.8), w(2, "Irán"))], cam=C("wide", "push", None, (.60, .45)), name="i_mapa")
X(L1(2), AN, "sierra36@overcast", grp("l36m", [(430, 1000), (800, 1030), (1180, 1025), (1520, 1000)], SR, [70, 84, 98, 110], "hurt", 2, k=1.0, sh=None) + [fc(K12("sg36", 0), 960, 900, H12(SR, 900, 1.0), 88, "idle", brow="sad")], under=[mass("l36m", 16, 5, SR, 380, 1560, 560, 780, 90, "idle", k=.80, march="sad")], cam=C("wide", "push"), gags=[snd(2, "ejército", "march:3", .4)], name="i_retirada")
CU(cut(3, "el mismo"), AN, "antonio_h", "sierra36@overcast", 84, "look_far", .82, brow="worried", tags=[("Marco Antonio", "triunviro, unos 47 años", wt(3, "Marco"))], name="i_antonio")
X(L1(3), -31, "alejandria", [fc("antonio_e", 740, 1030, 590, 74, "talk"), fc("cleopatra", 1190, 1030, 560, 104, "proud", mouth="smirk")], cam=C("full", "push"), tags=[("Cleopatra", "reina de Egipto", wt(3, "Cleopatra") - .2)], name="i_cleopatra")
X(L1(4), AN, "sierra36@overcast", grp("l36m", [(360, 1010), (760, 1035), (1180, 1035), (1560, 1010)], SR, [76, 86, 96, 106], "cielo", 1, k=1.02, sh=None), under=[mass("l36m", 16, 4, SR, 200, 1720, 560, 760, 90, "idle", k=.8), nube(w(4, "cielo", dt=-.3), w(4, "oscurece", dt=.9), 240, 3, (20, 260))], over=[oscurece(w(4, "cielo"), 1.1, 90)], cam=C("wide", "push", "low"), gags=[snd(4, "oscurece", "thunder:2", .45, dt=-.4), snd(4, "cielo", "arrows:2", .4)], name="i_cielo")
CU(L1(5), AN, "leg_h", "sierra36@storm", 84, "cielo", 1.0, wp=None, sh=None, name="i_no_nubes")
X(L1(6), AN, "sierra36@storm", over=[nube(w(6, "flechas", dt=-.9), w(6, "flechas", dt=.5), 320, 5, (60, 900), size=110, dy=60)], under=[mass("l36m", 20, 3, SR, 100, 1820, 540, 660, 90, "idle", k=.8)], top=[bt(["FLECHAS"], w(6, "flechas", dt=-.05), 170, 840)], cam=C("wide", "handheld", "low"), gags=[snd(6, "flechas", "arrows:4", .6, dt=-.5), snd(6, "flechas", "arrows:7", .5)], name="i_flechas")
X(cut(7, "los arqueros"), AN, "sierra36@golden", horda("sierra36", 6, 420, 1500, 640, 0, 150, 0, psi=None), under=[nube(a0(7), w(7, "lanzadas", dt=.6), 150, 9, (20, 260), dir=-1)], over=[polvo([(380, 760, 90), (1540, 760, 90), (960, 720, 70)])], cam=C("wide", "handheld"), gags=[snd(7, "Miles", "gallop:3", .5), snd(7, "lanzadas", "arrows:1", .5)], name="i_arqueros")
X(cut(7, "los mejores"), AN, "sierra36@golden", [jin(1, SR, 1560, 660, 380, 980, k=1.0), jin(3, SR, 1880, 640, 1160, 1010, k=1.0)], over=[polvo([(1300, 800, 120), (1700, 760, 110)])], cam=C("full", "handheld"), tags=[("Arqueros a caballo", "Imperio parto", wt(7, "arqueros"))], gags=[snd(7, "arqueros", "gallop:3", .55)], name="i_partos")
CU(L1(7), AN, K12("par", 0), "sierra36@golden", 52, "arco", .80, per=2.0, off=.2, look="cam", name="i_mejores")
X(L1(8), AN, "sierra36@storm", grp("l36m", [(480, 1010), (960, 1035), (1440, 1010)], SR, [70, 88, 108], "rguard", 4, k=1.08, wp="gladius", brow="focused"), under=[mass("l36m", 16, 3, SR, 160, 1760, 580, 760, 90, "idle", k=.84)], over=[bandada(a0(8), Ab(L1(8)), (80, 1840, 760, 1040), 12)], cam=C("full", "push"), gags=[snd(8, "extraño", "arrows:3", .4, dt=-.7)], name="i_extrano")
_t = tes(SR, 960, 850, .86, cols=8, rows=6, psi=84, low=[(w(9, "arrodillan", dt=-.35), 0), (w(9, "arrodillan", dt=.25), 1)], pitch=18, seed=5)
X(cut(9, "los levantan"), AN, "sierra36@storm", grp("l36", [(960 + (i - 3) * 190, 1010) for i in range(7)], SR, 88, "tortuga", 0, k=1.06, low=0, up=0, seed=0), under=[mass("l36", 14, 3, SR, 240, 1680, 700, 900, 88, "idle", k=.86, jit=.1)], cam=C("full", "push"), gags=[snd(9, "escudos", "chop:1", .5, dt=-.1)], name="i_juntan")
X(cut(9, "y se arrodillan"), AN, "sierra36@storm", grp("l36", [(960 + (i - 2.5) * 200, 1030) for i in range(6)], SR, 86, "tortuga", 3, k=1.10, low=0, up=[(w(9, "levantan", dt=-.05), 0), (w(9, "levantan", dt=.5), 1)]), under=[mass("l36", 10, 3, SR, 330, 1590, 800, 950, 88, "tortuga", k=.88, jit=.05, low=0, up=1)], over=[bandada(w(9, "levantan"), Ab(L1(9)), (200, 1700, 520, 640), 10)], cam=C("full", "push", "low"), gags=[snd(9, "levantan", "chop:1", .5)], name="i_levantan")
X(L1(9), AN, "sierra36@storm", [_t], over=[lluvia(_t, 26, w(9, "arrodillan", dt=-.6), Ab(L1(9) + .6))], cam=C("wide", "push"), gags=[snd(9, "arrodillan", "arrows:2", .5)], name="i_arrodillan")
_u, _a = muro("sierra36@storm", 1010, "l36", 8, 1.12, low=1, up=1)
X(L1(10), AN, "sierra36@storm", _a, under=_u, over=[bandada(a0(10, -.3), Ab(L1(11)), (100, 1800, 560, 700), 12)], cam=C("full", "push"), gags=[snd(10, "Uno", "arrows:4", .4)], name="i_uno_junto")
_t = tes(SR, 960, 880, .86, cols=9, rows=7, psi=80, low=1, pitch=20, seed=6, arrows=(46, 0, 0))
X(L1(11), AN, "sierra36@overcast", [_t], over=[lluvia(_t, 12, a0(11, -.6), Ab(L1(11)))], cam=C("wide", "push"), gags=[snd(11, "Inmóviles", "drums:1", .45)], name="i_inmoviles")
X(cut(12, "y creen"), AN, "sierra36@overcast", [tes(SR, 640, 700, .8, cols=10, rows=6, psi=62, low=1, pitch=16, arrows=(40, 0, 0)), jin(4, SR, 1330, 1010, None, None, 105, False, 1.0), jin(2, SR, 1700, 960, None, None, 118, False, 1.0)], cam=C("wide", "push"), name="i_ven")
two(cut(12, "agotados"), AN, "sierra36@overcast", ("jefe_p", "talk", dict(mouth="smirk")), (K12("par", 3), "idle", dict(mouth="smirk")), name="i_creen")
X(L1(12), AN, "sierra36@overcast", [_f for _f in fila("l36m", SR, 1010, 6, 210, k=1.05, low=1, up=0, brow="sad", tired=1)], under=[mass("l36m", 11, 3, SR, 330, 1590, 800, 950, 88, "tortuga", k=.88, jit=.06, low=1, up=.85)], over=[suelo(26, (100, 1820), (960, 1060), 3)], cam=C("full", "push"), name="i_agotados")
X(cut(13, "bajan"), AN, "sierra36@day", [fc(K12("par", i), x, 1010, H12(SR, 1010, 1.04), p_, "tira", at=w(13, "arcos", dt=-.35 + i * .12)) for i, (x, p_) in enumerate(((420, 66), (960, 86), (1500, 112)))], under=[jin(5, SR, 700, 800, None, None, 60, False), jin(6, SR, 1240, 800, None, None, 120, False)], cam=C("full", "push"), gags=[snd(13, "arcos", "chop:1", .35)], name="i_tiran")
X(cut(13, "y sacan"), AN, "sierra36@day", [Prop3(700, 960, H12(SR, 960, 1.0), lambda rig, t: things3.horse(rig, (0, 0, 0), 40, t, "stand", (120, 76, 50), (40, 30, 30), (60, 96, 120), .80)), fig(K12("par", 1), 960, 1000, H12(SR, 1000, 1.02), 40, "punal", look="cam", route=[(860, 930), (1120, 1030)], hz=450), Prop3(1420, 900, H12(SR, 900, 1.0), lambda rig, t: things3.horse(rig, (0, 0, 0), 140, t, "stand", (226, 222, 212), (190, 186, 176), (150, 60, 52), .80)), fig(K12("par", 4), 1500, 960, H12(SR, 960, 1.0), 120, "punal", look="cam", route=[(1440, 900), (1240, 1030)], hz=450)], cam=C("full", "push"), name="i_bajan")
X(L1(13), AN, "sierra36@day", grp("par", [(300, 1000), (660, 1030), (1040, 1035), (1420, 1015), (1740, 985)], SR, [66, 78, 90, 104, 116], "punal", 2, k=1.05), under=[mass("par", 12, 3, SR, 100, 1820, 620, 800, 90, "punal", k=.86)], cam=C("full", "push", "low"), gags=[snd(13, "puñales", "swords:2", .4)], name="i_punales")
CU(L1(14), AN, "cent36", "sierra36@golden", 84, "idle", .92, mouth="smirk", brow="focused", wp=None, name="i_esperaban")
X(cut(15, "se levantan"), AN, "sierra36@golden", [fc("cent36", 960, 1030, H12(SR, 1030, 1.05), 86, "shout", wp="vitis")], under=[mass("l36", 13, 3, SR, 300, 1620, 760, 930, 88, "tortuga", k=.88, jit=.05, low=1, up=1)], cam=C("full", "push"), gags=[snd(15, "orden", "tuba:1", .5)], name="i_orden")
X(cut(15, "extienden"), AN, "sierra36@golden", grp("l36", [(960 + (i - 2.5) * 260, 1025) for i in range(6)], SR, 88, "tortuga", 1, k=1.06, wp="gladius", arma=True, low=[(w(15, "levantan", dt=-.15), 1), (w(15, "levantan", dt=.3), 0)], up=0, brow="angry", mouth="shout"), under=[mass("l36", 14, 3, SR, 160, 1760, 740, 920, 88, "rguard", k=.88)], cam=C("full", "handheld", "low"), gags=[snd(15, "levantan", "crowd:3", .6)], name="i_levantan2")
X(cut(15, "y caen"), AN, "sierra36@golden", rush("l36", 9, SR, 420, 1500, 660, 1040, 960, 2, .95, hmax=520, wp="gladius"), over=[polvo([(500, 820, 90), (1400, 820, 90)])], cam=C("wide", "handheld", "low"), gags=[snd(15, "extienden", "march:2", .5)], name="i_linea")
def pelea(bg, t0, start=0, ps=(38, 146, 40), k=1.0, xs=(420, 980, 1500), yrs=None, a="l36", b="par", wb="punal", es="gladius", g=(990, 1030, 985), step=.55):
    """Romans at close quarters: shield forward, thrust; the others go down one after another"""
    out = []
    for i, x in enumerate(xs): h = H12(bg, g[i], k); q = ps[i]; dx = math.cos(math.radians(q)) * h * .44; dg = math.sin(math.radians(q)) * h * .16; out += [fig(K12(a, start + i * 2), x - dx, g[i] - dg, h, q, "rstab", wp=es, look=(q + 90) / 2 + 8, per=1.3, off=i * .4), fig(K12(b, start + i + 1), x + dx, g[i] + dg, h * .98, q + 180, "punal" if wb == "punal" else "slash", wp=None if wb == "punal" else wb, look=118 if q < 90 else 62, brow="fear", mouth="o", fall_at=Ab(float(t0) + i * step))]
    return out
X(cut(15, "que ya no"), AN, "sierra36@golden", pelea(SR, wt(15, "caen") + .5), under=[mass("l36", 12, 2, SR, 100, 1820, 640, 740, 60, "rstab", k=.85)], over=[polvo([(700, 900, 70), (1300, 880, 70)])], cam=C("full", "handheld"), gags=[snd(15, "caen", "swords:3", .6), snd(15, "enemigos", "swords:4", .5)], name="i_caen")
X(L1(15), AN, "sierra36@golden", [fc(K12("par", 0), 700, 1020, H12(SR, 1020, 1.08), 70, "refuse", brow="fear", eyes="wide", mouth="o", wp=None), fc(K12("l36", 2), 1240, 1025, H12(SR, 1025, 1.10), 112, "rguard", wp="gladius", brow="angry")], over=[call(700, 640, 470, 330, "sin armadura", w(15, "armadura", dt=-.2), 54), call(1240, 640, 1330, 330, "con cota de malla", w(15, "arcos", 1, dt=-.1), 54)], cam=C("wide", "push"), name="i_sin_armadura")
X(L1(16), AN, "sierra36@sunset", pelea(SR, wt(16, "matanza"), 4, (142, 40, 144), xs=(420, 960, 1520), step=.4), under=[mass("l36", 14, 3, SR, 60, 1860, 600, 760, 60, "rstab", k=.85)], cam=C("wide", "handheld"), gags=[snd(16, "matanza", "swords:5", .6), snd(16, "matanza", "crowd:2.5", .5, dt=-.5)], name="i_matanza")
hostx(L1(17), "refuse", .86, 84, mouth="talk", brow="raised", name="host_no_leyenda")
X(L1(18), NOW, "parch", [Esc("s36", 960, 560, 420, w(18, "dos", dt=-.1), 74, turn=14)], over=[cover(430, 520, ["Historia", "romana"], "Casio Dion", "siglo III", w(18, "Casio", dt=-.15), -.05), cover(1490, 520, ["Vida de", "Antonio"], "Plutarco", "h. 100", w(18, "Plutarco", dt=-.15), .05)], key="paper", cam=C("wide", "push"), name="i_dos_autores")
_t = tes(PS, 960, 880, .95, cols=7, rows=6, psi=70, low=[(0, 1), (w(19, "tortuga", dt=-.4), 1), (w(19, "tortuga", dt=.2), 0)], pitch=20, seed=8, arrows=(26, 0, 0), adv=0)
X(L1(19), AN, "paso36@golden", [_t], over=[lluvia(_t, 24, a0(19), Ab(L1(19)))], cam=C("wide", "push"), top=[bt(["LA TORTUGA"], w(19, "tortuga", dt=-.1), 130, 170)], gags=[snd(19, "tortuga", "drums:3", .6)], name="i_tortuga")
X(L1(20), AN, "parch", [Testudo(960, 960, 270, 6, 6, 62, pitch=26, seed=9)], top=[bt(["testudo"], w(20, "testudo", dt=-.15), 170, 150, box=False)], key="paper", cam=C("wide", "push"), gags=[snd(20, "testudo", "file:ting", .35)], name="i_testudo")
X(cut(21, "de qué"), NOW, "parch", over=[plano17(a0(21, .3), w(21, "formaba", dt=-.4), w(21, "tortuga", dt=.1))], key="paper", cam=C("wide", "push"), name="i_prog_forma")
X(cut(21, "si de verdad"), NOW, "parch", [Esc("dura", 960, 560, 700, None, 76, turn=26)], key="paper", cam=C("wide", "push"), name="i_prog_escudo")
X(cut(21, "y también"), NOW, "parch", over=[corte(w(21, "verdad", dt=-.4), [(w(21, "flechas", dt=.05), 34, True), (w(21, "rebotaban", dt=.1), -8, False)])], key="paper", cam=C("wide", "push"), gags=[snd(21, "rebotaban", "poste:.5", .4)], name="i_prog_rebote")
X(L1(21), CR, "carras@storm", [cata(0, "carras", 1180, 600, 1560, 1030), cata(1, "carras", 900, 600, 820, 1050), cata(2, "carras", 640, 600, 240, 1030)], over=[polvo([(700, 760, 110), (1200, 760, 110), (300, 800, 90)])], cam=C("wide", "handheld", "low"), gags=[snd(21, "oscuro", "gallop:4", .55), snd(21, "nada", "thunder:2", .4)], name="i_lado_oscuro")

# ------------------------------------------------------------------ 22–50 qué era exactamente
hostx(L1(22), "talk", .84, 84, over=None, name="host_basico")
X(L1(23), NOW, "campus@morning", [tes("campus", 960, 840, .80, cols=8, rows=6, psi=74, sh=("s36",), pitch=18, adv=1)], top=[carta(1, "¿Qué era?", a0(23, .1), None)], cam=C("wide", "push"), gags=[("sfx", L0(23) + .2, "file:ting", .3)], name="q_que_era")
X(cut(24, "la describe"), 225, "scrib", [tbl(960, 1035, 600, .95), fc("dion", 960, 1005, 590, 86, "write")], cam=C("full", "push"), tags=[("Casio Dion", "senador e historiador, siglo III", wt(24, "Casio"))], name="q_dion")
CU(L1(24), 225, "dion", "scrib", 80, "tale", .86, name="q_dion2")
_P = dict(shell=w(26, "Alrededor", dt=.2), core=w(25, "animales", dt=-.1), mul=w(25, "animales", dt=-.1), lig=w(25, "ligeras", dt=-.3), cab=w(25, "caballería", dt=-.3))
X(cut(25, "los animales"), AN, "sierra36@day", [Prop3(640, 1010, H12(SR, 1010, .95), lambda rig, t: mula17(rig, t, 60)), fc(K12("cr", 1), 980, 1020, H12(SR, 1020, 1.0), 84, "idle"), Prop3(1420, 1000, H12(SR, 1000, .95), lambda rig, t: mula17(rig, t, 118))], under=[mass("l36", 16, 2, SR, 100, 1820, 600, 680, 90, "idle", k=.84)], cam=C("full", "push"), name="q_centro")
X(L1(25), AN, "parch", over=[plano17(**_P), lab(960, 960, "animales de carga", w(25, "animales", dt=-.1), 46, box=True), lab(380, 180, "tropas ligeras", w(25, "ligeras", dt=-.3), 46, box=True), lab(1540, 180, "caballería", w(25, "caballería", dt=-.2), 46, box=True)], top=[src(*DIO, w(25, "ligeras"))], key="paper", cam=C("wide", None), gags=[snd(25, "animales", "file:pop", .25), snd(25, "ligeras", "file:pop", .25), snd(25, "caballería", "file:pop", .25)], name="q_plano_centro")
X(cut(26, "se ponían"), AN, "parch", over=[plano17(**_P)], key="paper", cam=C("wide", None), gags=[snd(26, "rectángulo", "march:1", .4)], name="q_plano_borde")
X(L1(26), AN, "sierra36@morning", grp("l36", [(960 + (i - 2.5) * 215, 1025) for i in range(6)], SR, 88, "tortuga", 0, k=1.08, low=0, up=0), under=[mass("l36", 12, 2, SR, 300, 1620, 820, 900, 88, "idle", k=.86, jit=.1)], over=[call(640, 740, 540, 330, "grandes y curvos", w(26, "curvos", dt=-.3), 54)], cam=C("wide", "push"), name="q_legionarios")
X(L1(27), AN, "sierra36@morning", grp("l36", [(960 + (i - 2.5) * 200, 1030) for i in range(6)], SR, 88, "tortuga", 6, k=1.10, low=0, up=[(w(27, "levantaban", dt=-.2), 0), (w(27, "levantaban", dt=.4), 1)]), under=[mass("l36", 10, 3, SR, 330, 1590, 800, 950, 88, "tortuga", k=.90, jit=.05, low=0, up=1)], cam=C("full", "push", "low"), gags=[snd(27, "levantaban", "chop:1.5", .45)], name="q_techo")
_t = tes(SR, 960, 930, 1.05, cols=7, rows=7, psi=66, pitch=24, seed=12)
X(L1(28), AN, "sierra36@day", [_t], cam=C("wide", "push"), top=[bt(["solo escudos"], w(28, "escudos", dt=-.5), 84, 160)], gags=[snd(28, "escudos", "chop:1", .4)], name="q_solo_escudos")
X(L1(29), AN, "sierra36@day", [Testudo(960, 1240, 620, 6, 4, 86, pitch=12, seed=13)], cam=C("wide", "push"), top=[lab(420, 130, "ni una cara", w(29, "cara", dt=-.2), 54, box=True), lab(960, 130, "ni un brazo", w(29, "brazo", dt=-.2), 54, box=True), lab(1500, 130, "ni un hueco", w(29, "hueco", dt=-.2), 54, box=True)], name="q_ni_cara")
_t = tes(SR, 960, 900, 1.0, cols=8, rows=6, psi=80, pitch=20, seed=14, arrows=(30, a0(30), Ab(L1(30))))
X(L1(30), AN, "sierra36@overcast", [_t], over=[lluvia(_t, 34, a0(30, -.3), Ab(L1(30) + .3), .45)], cam=C("wide", "handheld"), gags=[snd(30, "proyectiles", "arrows:5", .5), snd(30, "entrar", "poste:.5", .4)], name="q_no_entran")
X(cut(31, "lo describe"), 100, "scrib", [fc("plutarco", 960, 1025, 610, 82, "tale")], cam=C("full", "push"), tags=[("Plutarco", "h. 46 – 120", wt(31, "Plutarco"))], name="q_plutarco")
CU(L1(31), 100, "plutarco", "scrib", 100, "think", .90, look="cam", name="q_plutarco2")
X(cut(32, "y que los"), AN, "sierra36@golden", grp("l36", [(960 + (i - 2.5) * 210, 1030) for i in range(6)], SR, 86, "tortuga", 2, k=1.12, up=0, low=[(w(32, "hincaban", dt=-.2), 0), (w(32, "hincaban", dt=.5), 1)]), under=[mass("l36", 11, 1, SR, 330, 1590, 940, 942, 88, "idle", k=.86, jit=.05)], over=[lab(960, 130, "primera fila: rodilla en tierra", w(32, "rodilla", dt=-.3), 54, box=True)], cam=C("full", "push"), gags=[snd(32, "rodilla", "chop:1", .4)], name="q_rodilla")
_u, _a = muro("sierra36@golden", 1020, "l36", 7, 1.14, low=.9, up=1, start=3)
X(L1(32), AN, "sierra36@golden", _a, under=_u, over=[lab(960, 130, "los de detrás: escudo arriba", w(32, "detrás", dt=-.2), 54, box=True)], cam=C("full", "push"), top=[src(*PLA, w(32, "levantaban", dt=-.2))], name="q_detras")
X(cut(33, "aquello"), AN, "sierra36@golden", [tes(SR, 960, 900, 1.0, cols=8, rows=7, psi=72, low=.5, pitch=26, seed=15)], cam=C("wide", "push"), name="q_visto_fuera")
X(L1(33), 100, "parch", over=[tejas(w(33, "aquello", dt=0))], top=[bt(["como un tejado"], w(33, "tejado", dt=-.2), 92, 150)], key="paper", cam=C("wide", "push"), gags=[snd(33, "tejado", "chop:1", .4)], name="q_tejado")
_t = tes(PS, 960, 900, 1.0, cols=7, rows=6, psi=96, low=1, pitch=22, seed=16, arrows=(34, a0(34), Ab(L1(34))))
X(L1(34), AN, "paso36@golden", [_t], over=[lluvia(_t, 30, a0(34, -.3), Ab(L1(34)), .5)], cam=C("wide", "push"), top=[lab(960, 130, "«la más segura contra las flechas»", w(34, "segura", dt=-.3), 56, box=True)], gags=[snd(34, "flechas", "arrows:6", .45, dt=-.5)], name="q_segura")
CU(L1(35), 225, "dion", "scrib", 96, "point", .88, say=True, brow="raised", name="q_sorprendente")
_t = tes(SR, 960, 1000, .66, cols=11, rows=6, psi=84, pitch=18, seed=17)
X(L1(36), AN, "sierra36@morning", [_t, encima(_t, K12("cr", 1), 1.4, -1.5, .5, 30), encima(_t, K12("l36", 3), .5, -.5, .9, 40, sh=None)], cam=C("wide", "push"), top=[src(*DIO, w(36, "caminar"))], gags=[snd(36, "caminar", "march:2", .4)], name="q_caminar")
_t = Testudo(960, 985, 366, 7, 4, 88, pitch=9, persp=.04, seed=18)
_y = _t.at(1.0, 0)[1]
X(L1(37), AN, "barranco17@golden", [_t, sobre(Rider3(K12("cv36", 0), 300, 600, 210, 20, "walk", route=[(420, 598), (1640, 604)], hz=-9000, look="cam", coat="chestnut"), _t), sobre(Rider3(K12("cv36", 1), -60, 600, 210, 20, "walk", route=[(60, 598), (1280, 604)], hz=-9000, look="cam", coat="white"), _t)], cam=C("wide", "push"), top=[lab(960, 120, "un puente de escudos", w(37, "barranco", dt=-.1), 58, box=True), src(*DIO, w(37, "caballos"))], gags=[snd(37, "caballos", "gallop:2", .35)], name="q_barranco")
hostx(L1(38), "shrug", .86, 84, brow="raised", name="host_exagerado")
hostx(L1(39), "talk", .92, 96, at=.1, name="host_otro_autor")
X(cut(40, "describe"), -10, "scrib", [tbl(960, 1035, 600, .95), fc("livio", 960, 1005, 590, 92, "write")], cam=C("full", "push"), tags=[("Tito Livio", "59 a. C. – 17 d. C.", wt(40, "Livio"))], name="q_livio")
X(L1(40), -170, "arena@golden", grp("juv", [(420, 990), (780, 1015), (1150, 1015), (1510, 990)], "arena", [70, 84, 96, 110], "cheer", 0, k=1.0), under=[mass("juv", 12, 3, "arena", 260, 1660, 640, 780, 90, "idle", k=.84)], cam=C("wide", "push"), gags=[snd(40, "juegos", "crowd:3", .45)], name="q_juegos")
X(L1(41), -170, "arena@day", [tes("arena", 1040, 930, .72, cols=10, rows=6, psi=80, sh=("juego",), pitch=26, seed=19)], cam=C("wide", "push"), over=[counter(440, 250, 0, 60, w(41, "sesenta", dt=-.4), w(41, "sesenta", dt=.2), 130, "≈ ", box=True)], top=[lab(400, 400, "jóvenes por grupo", w(41, "jóvenes", dt=-.1), 46, box=True), src(*LIV44, w(41, "escudos"))], gags=[snd(41, "escudos", "chop:1.5", .4)], name="q_sesenta")
_ST = [(42, 0.0, "1.ª fila: de pie", "pie"), (43, .28, "2.ª: algo agachada", "agachada"), (44, .55, "3.ª y 4.ª: más todavía", "cuarta"), (45, 1.0, "última: de rodillas", "rodillas")]
def rampa(n): return [fig(K12("juv", i), 500 + i * 230, 960, H12("arena", 960, .98), 32, "tortuga", low=lw_, up=1, look="cam", seed=.2 * i, t_in=None if j < n else w(_ST[j][0], _ST[j][3], dt=-.45)) for i, (j, lw_) in enumerate(((0, 0), (1, .25), (2, .5), (2, .7), (3, 1.0))) if j <= n]
for _n, (_l, _lw, _s, _w) in enumerate(_ST): X(L1(_l), -170, "arena@day", rampa(_n), top=[lab(960, 140, _s, w(_l, _w, dt=-.3), 60, box=True)], cam=C("full", None if _n < 3 else "push"), gags=[snd(_l, _w, "chop:.8", .4)], name="q_fila%d" % (_n + 1))
_t = tes("arena", 1080, 760, 1.0, cols=8, rows=8, psi=292, sh=("juego",), slope=.44, pitch=22, seed=20)
X(L1(46), -170, "arena@golden", [Testudo(900, 960, 330, 8, 7, 118, sh=("juego",), slope=.42, pitch=16, seed=20)], cam=C("wide", "push"), top=[bt(["una tortuga inclinada"], w(46, "inclinada", dt=-.4), 84, 150)], name="q_inclinada")
_t = Testudo(960, 1000, 235, 10, 7, 86, sh=("juego",), slope=.10, pitch=22, seed=21)
X(cut(47, "saltando"), -170, "arena@golden", [_t, encima(_t, "luchador_a", 1.2, -1.0, -1.0, 34, "lucha", 1.02, wp="gladius", look=62, per=1.1), encima(_t, "luchador_b", 1.0, .30, .30, 146, "lucha", 1.02, wp="gladius", look=118, per=1.1, off=.55)], over=[sparks([(900, 560)], 1.1)], cam=C("wide", "push"), gags=[snd(47, "luchar", "swords:6", .55), snd(47, "encima", "crowd:3", .45), snd(47, "escudos", "swords:7", .5)], name="q_lucha")
_t = Testudo(960, 1000, 235, 10, 7, 94, sh=("juego",), slope=.10, pitch=22, seed=22)
X(L1(47), -170, "arena@day", [_t, encima(_t, "luchador_b", .8, -1.1, -.3, 36, "lucha", 1.02, wp="gladius", look=62, per=1.0), encima(_t, "luchador_a", 1.6, .3, .6, 140, "lucha", 1.02, wp="gladius", look=118, per=1.0, off=.5)], cam=C("wide", "handheld"), gags=[snd(47, "saltando", "swords:8", .5), snd(47, "firme", "crowd:2", .5)], name="q_saltan")
X(L1(48), -170, "arena@golden", [fc(K12("civr", i), 330 + i * 250, 1020 - (i % 2) * 20, 470, 72 + i * 7, "cheer") for i in range(6)], cam=C("full", "push"), over=[lab(960, 140, "más espectáculo que ejercicio", w(48, "espectáculo", dt=-.3), 56, box=True)], gags=[snd(48, "espectáculo", "crowd:3", .5)], name="q_espectaculo")
X(cut(49, "los romanos"), -169, ("map", "mac17"), over=[pls(*mp("mac17", 22.6, 40.02), w(49, "Macedonia", dt=0)), ring(*mp("mac17", 22.0, 40.9), 330, 150, w(49, "Macedonia", dt=-.1))], cam=C("wide", "push", None, (.43, .45)), top=[bt(["169 a. C."], w(49, "169", dt=-.1), 92, 930)], name="q_macedonia")
X(L1(49), -169, "heraclea@day", grp("l169", [(330, 1000), (700, 1025), (1220, 1025), (1590, 1000)], "heraclea", [80, 86, 94, 100], "rguard", 0, k=1.0, wp="gladius"), under=wall("heraclea", [-15, -9, -3, 3, 9, 15], "mac", 90, "rspear", 0) + [mass("l169", 14, 2, "heraclea", 100, 1820, 800, 870, 270, "idle", k=.60)], cam=C("wide", "push"), tags=[("Heraclea", "Macedonia, junto al Olimpo", wt(49, "Heraclea") - .1)], gags=[snd(49, "asedio", "crowd:3", .4)], name="q_heraclea")
_t = Testudo(960, 850, 235, 9, 7, 266, sh=("s150",), slope=.42, pitch=24, persp=.08, seed=23)
X(L1(50), -169, "heraclea@golden", [_t] + [sube(_t, K12("l169", 2 + i), l, 2.7, f1, w(50, "rampa", dt=-1.2 + i * .5), wp="gladius", seed=i * .3) for i, (l, f1) in enumerate(((-.9, .2), (.1, .1), (.95, .25)))], under=wall("heraclea", [-13, -8, 8, 13], "mac", 90, "rspear", 4), cam=C("wide", "push"), top=[bt(["una rampa humana"], w(50, "rampa", dt=-.2), 84, 960), lab(960, 110, "Tito Livio, 44, 9", w(50, "murallas", dt=-.4), 40, box=True)], gags=[snd(50, "rampa", "crowd:3", .55), snd(50, "subieran", "march:2", .45)], name="q_rampa")


# ------------------------------------------------------------------ 51–81 el escudo
X(L1(51), 60, "campus@golden", [tes("campus", 960, 860, .80, cols=8, rows=6, psi=106, sh=("s69f",), pitch=20, seed=31, adv=1)], cam=C("wide", "push"), top=[lab(960, 120, "dos razones", w(51, "dos", dt=-.1), 64, box=True)], name="e_dos_razones")
X(L1(52), 60, "campus@golden", [fc("cent69", 460, 1020, H12("campus", 1020, 1.05), 62, "shout", wp="vitis")] + [fc(K12("l69", i), 860 + i * 230, 1000, H12("campus", 1000, 1.0), 104, "tortuga", low=0, up=0, seed=0) for i in range(4)], cam=C("wide", "push"), top=[lab(960, 120, "1. la disciplina", w(52, "disciplina", dt=-.2), 64, box=True)], gags=[snd(52, "disciplina", "march:1", .4)], name="e_disciplina")
X(L1(53), NOW, "parch", [Esc("s69f", 960, 620, 600, None, 80, turn=22)], top=[lab(960, 120, "2. el escudo", w(53, "escudo", dt=-.2), 64, box=True)], key="paper", cam=C("wide", "push"), name="e_segunda")
X(L1(54), NOW, "taller17", [fc("carpint", 620, 1025, 580, 70, "offer", mouth="talk", look=60), Esc("s36", 1230, 610, 620, None, 100, turn=8)], top=[carta(2, "El scutum", w(54, "scutum", dt=-.3), None)], cam=C("full", "push"), gags=[snd(54, "scutum", "file:ting", .3)], name="e_scutum") if False else X(L1(54), 20, "taller17", [fc("carpint", 620, 1025, 580, 70, "offer", mouth="talk", look=60), Esc("s36", 1230, 610, 600, None, 100, turn=8)], top=[carta(2, "El scutum", w(54, "scutum", dt=-.3), None)], cam=C("wide", "push"), gags=[snd(54, "scutum", "file:ting", .3)], name="e_scutum")
X(L1(55), 20, "taller17", [fc("aprendiz", 700, 1030, 540, 74, "carry", item="bundle", mouth="smile"), fc("carpint", 1240, 1030, 580, 104, "refuse", mouth="talk")], cam=C("full", "push"), name="e_no_tabla")
X(cut(56, "que conoció"), -160, "scrib", [fc("polibio", 960, 1025, 610, 84, "tale")], cam=C("full", "push"), tags=[("Polibio", "historiador griego, siglo II a. C.", wt(56, "Polibio"))], name="e_polibio")
X(L1(56), -160, "campus@day", [fc("polibio", 520, 1020, H12("campus", 1020, 1.02), 60, "think", look=50)] + [fc(K12("has", i * 2), 960 + i * 270, 1015, H12("campus", 1015, 1.0), 100, "rguard", wp="gladius") for i in range(3)], under=[mass("has", 14, 2, "campus", 700, 1860, 700, 780, 90, "idle", k=.8)], cam=C("full", "push"), top=[src(*POL, w(56, "explica", dt=-.2))], name="e_polibio_mira")
X(cut(57, "se cubrían"), -160, "taller17", [tbl(960, 1035, 600, 1.0), fc("carpint", 960, 1005, 580, 84, "hammer"), fc("aprendiz", 420, 1020, 530, 60, "carry", item="bundle", look=50)], cam=C("full", "push"), top=[lab(960, 120, "dos tablas pegadas", w(57, "tablas", dt=-.3), 56, box=True)], gags=[snd(57, "pegaban", "chop:1.4", .35)], name="e_pegan")
X(L1(57), -160, "parch", over=[capas([Ab(-9), Ab(-9)] and [a0(57, -9), a0(57, -9)], w(57, "tela", dt=-.25), w(57, "piel", dt=-.25), y=900, dz=140), call(1300, 560, 1560, 420, "tela", w(57, "tela", dt=-.1), 60), call(1260, 400, 1530, 240, "piel de becerro", w(57, "piel", dt=-.05), 56), call(655, 745, 330, 560, "2 tablas", a0(57, .1), 56)], top=[src(*POL, w(57, "tela"))], key="paper", cam=C("wide", None), gags=[snd(57, "tela", "file:pop", .25), snd(57, "piel", "file:pop", .25)], name="e_capas_pol")
X(cut(58, "y en el centro"), -160, "parch", [Esc("s150", 960, 560, 780, None, 84)], over=[ring(960, 190, 190, 46, w(58, "arriba", dt=-.1)), ring(960, 930, 190, 46, w(58, "abajo", dt=-.1)), lab(1400, 330, "borde de hierro", w(58, "hierro", dt=-.4), 54, box=True)], key="paper", cam=C("wide", "push"), gags=[snd(58, "hierro", "chop:.5", .5)], name="e_bordes")
X(L1(58), -160, "parch", [Esc("s150", 960, 640, 1500, None, 76, turn=10)], over=[call(1000, 640, 1500, 330, "umbo", w(58, "umbo", dt=-.15), 90)], key="paper", cam=C("wide", "push"), gags=[snd(58, "umbo", "poste:.5", .5)], name="e_umbo")
X(L1(59), -160, "parch", [Esc("s150", 820, 540, 720, None, 86), fc(K12("has", 1), 1420, 920, 1010 * .66, 100, "idle", sh=None, wp=None)], over=[dim(604, 930, 1036, 930, "76 cm", w(59, "setenta", dt=-.1), 60), dim(520, 180, 520, 900, "120 cm", w(59, "metro", dt=-.2), 60)], top=[src(*POL, w(59, "alto"), y=1020) if False else lab(1420, 1000, "Polibio 6, 23", w(59, "alto"), 36, box=True)], key="paper", cam=C("wide", None), gags=[snd(59, "setenta", "file:pop", .3), snd(59, "metro", "file:pop", .3)], name="e_medidas")
X(L1(60), -160, "campus@golden", [fig(K12("has", 0), 960, 1030, H12("campus", 1030, 1.12), [(0, 128), (3.2, 76)], "tortuga", low=0, up=0, look="cam")], over=[lab(1400, 380, "curvo", w(60, "curvo", dt=-.15), 72, box=True)], cam=C("full", "push"), name="e_abraza")
CU(L1(61), NOW, "host", "estudio17", 98, "think", .88, zoom=1.12, focus=(.5, .47), over=[], top=[crossed(1500, 330, 90, w(61, "libro", dt=-.1))] if False else None, name="host_no_libro")
X(L1(62), 1932, "dura17@golden", [fc("arq30", 620, 1015, H12("dura17", 1015, 1.0), 72, "dig"), fc("arq30b", 1300, 1010, H12("dura17", 1010, .97), 108, "dig")], under=[fc("obrero30", 1010, 800, H12("dura17", 800, .95), 90, "dig")], cam=C("full", "push"), gags=[snd(62, "arqueología", "chop:1.5", .4)], name="e_arqueologia")
X(cut(63, "en la actual"), 1932, ("map", "or17"), over=[pls(*mp("or17", 40.73, 34.75), w(63, "Dura", dt=-.1)), ring(*mp("or17", 40.73, 34.75), 110, 70, w(63, "Dura", dt=0)), rt([mp("or17", 38.3, 36.6), mp("or17", 39.2, 35.9), mp("or17", 40.1, 35.2), mp("or17", 40.73, 34.75), mp("or17", 42.2, 34.2)], w(63, "Éufrates", dt=-.4), 1.2, (60, 110, 140))], cam=C("full", "push", None, (.43, .67)), name="e_dura_mapa")
X(L1(63), 1932, "dura17@day", [fc("arq30", 660, 1010, H12("dura17", 1010, 1.0), 66, "kneel", look=60, brow="raised", mouth="o"), Prop3(1010, 1000, H12("dura17", 1000, 1.0), lambda rig, t: R3_.scutum(rig, V3(0, .34, 0), V3(.12, .30, 1), V3(.10, 1, -.25), "dura", .92)), fc("arq30b", 1390, 1010, H12("dura17", 1010, .97), 116, "cheer")], cam=C("full", "push"), over=[glow(1010, 800, 230, 50, (255, 230, 150))], gags=[snd(63, "apareció", "file:ting", .35)], name="e_aparece")
X(L1(64), NOW, "museo16", [Esc("dura", 960, 520, 560, None, 84, turn=6), fig("arqueologa", 1500, 1015, 570, 132, "point", say=True, look=112), fig("amigo", 400, 1015, 570, 40, "idle", look=62)], cam=C("wide", "push"), key="interior", top=[lab(960, 970, "el mejor conservado que tenemos", w(64, "mejor", dt=-.2), 50, box=True)], name="e_museo")
CU(L1(65), NOW, "arqueologa", "museo16", 82, "tale", .84, brow="raised", mouth="smile", name="e_fascinante")
_C3 = [w(67, "tres", dt=-.35), w(67, "tres", dt=.15), w(67, "otra", dt=-.3)]
X(cut(66, "de entre"), 230, "taller17", [tbl(960, 1035, 600, 1.05), fc("carpint", 780, 1005, 580, 76, "hammer"), fc("aprendiz", 1330, 1020, 530, 112, "carry", item="bundle")], cam=C("full", "push"), gags=[snd(66, "tiras", "chop:1", .35)], name="e_tiras")
def tira17(at, a1, a2):
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .5))
        for i in range(5): y = 330 + i * 92; c = sh17((222, 184, 128), 1 + .08 * math.sin(i * 2.6)); x1 = 300 + 1180 * min(1, u * 1.3 - i * .06) if u > .05 * i else 300; pen.poly([(300, y), (max(301, x1), y), (max(301, x1), y + 80), (300, y + 80)], fill=c, outline=OUT, w=5); [pen.line([(330, y + 18 + k * 18), (max(331, x1 - 30), y + 16 + k * 18 + 4 * math.sin(i + k))], sh17(c, .82), 3) for k in range(3)]
        if t > lo(a2): pen.poly([(1520, 330), (1700, 330), (1700, 410), (1520, 410)], fill=None, outline=(206, 92, 30), w=5); pen.line([(1600, 322), (1600, 418)], (222, 184, 128), 9); pen.line([(1595, 322), (1595, 418)], OUT, 3); pen.line([(1605, 322), (1605, 418)], OUT, 3)
    return f
X(L1(66), 230, "parch", over=[tira17(a0(66, .5), w(66, "treinta"), w(66, "grosor", dt=-1.2)), dim(230, 330, 230, 410, "", w(66, "treinta", dt=-.1)), lab(700, 200, "30–80 mm de ancho", w(66, "treinta", dt=-.1), 64, box=True), lab(1300, 880, "1–2 mm de grosor", w(66, "grosor", dt=-1.0), 58, box=True)], top=[src("Escudo de Dura Europos", "Yale University Art Gallery", w(66, "grosor", dt=-.2))], key="paper", cam=C("wide", None), gags=[snd(66, "treinta", "file:pop", .3), snd(66, "grosor", "file:pop", .3)], name="e_tiras_mm")
X(L1(67), 230, "parch", over=[capas(_C3, y=900, dz=170, press=w(67, "plancha", dt=-.3)), lab(1510, 330, "tres capas", w(67, "tres", dt=-.1), 64, box=True), lab(1510, 470, "5–6 mm en total", w(67, "milímetros", dt=-.8), 60, RED_, box=True)], key="paper", cam=C("wide", None), gags=[snd(67, "tres", "file:pop", .3), snd(67, "otra", "file:pop", .3), snd(67, "plancha", "poste:.5", .45)], name="e_tres_capas")
X(L1(68), 230, "parch", over=[capas([a0(68, -9), a0(68, -8), a0(68, -7)], w(68, "tela", dt=-.35), w(68, "cuero", dt=-.35), y=880, dz=86), lab(1510, 420, "tela", w(68, "tela", dt=-.1), 64, box=True), lab(1510, 280, "cuero", w(68, "cuero", dt=-.1), 64, box=True)], key="paper", cam=C("wide", None), gags=[snd(68, "tela", "file:pop", .3), snd(68, "cuero", "file:pop", .3)], name="e_tela_cuero")
two(L1(69), NOW, "taller17", ("amiga", "talk", dict(brow="raised")), ("amigo", "think", {}), top=[lab(960, 120, "contrachapado", w(69, "contrachapado", dt=-.2), 78, box=True)], name="e_contrachapado")
X(cut(70, "más resistentes"), NOW, "parch", over=[capas([a0(70, .1), a0(70, .35), a0(70, .6)], y=900, dz=150)], key="paper", cam=C("wide", None), name="e_capas_finas")
def rompe(at, x, thick, s):
    """a board across two trestles loaded with a weight: the solid one cracks, the glued one only bends"""
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at) + .6)); b = thick; sag = (150 if not b else 36) * u; brk = not b and u > .75; [pen.poly([(x + q * 270 - 26, 560), (x + q * 270 + 26, 560), (x + q * 270 + 60, 850), (x + q * 270 - 60, 850)], fill=(134, 92, 58), outline=OUT, w=5) for q in (-1, 1)]; g_ = 26 if brk else 0
        for k in (range(3) if b else range(1)):
            hh = 13 if b else 39; col = ((224, 188, 132), (196, 152, 98), (224, 188, 132))[k] if b else (206, 164, 108); up_ = lambda q: 520 + k * hh + sag * (1 - abs(q)) ** (1.0 if brk else .8)
            for a0_, b0_ in (((-1, 0), (0, 1)) if brk else ((-1, 1),)): P_ = [(x + q * 330 + (g_ * (1 if a0_ == 0 else -1) if brk else 0), up_(q)) for q in np_lin(a0_, b0_, 16)]; pen.poly(P_ + [(a, c + hh) for a, c in P_[::-1]], fill=col, outline=OUT, w=4)
        yy = 520 + sag - 100 + (90 if brk else 0); pen.poly([(x - 74, yy + 96), (x + 74, yy + 96), (x + 52, yy - 40), (x - 52, yy - 40)], fill=(122, 126, 136), outline=OUT, w=6); pen.text((x, 950), s, F("BOOKOSB.TTF", 54), fill=PAPER)
    return f
X(L1(70), NOW, "parch", over=[rompe(w(70, "resistentes", dt=-.1), 520, True, "láminas encoladas"), rompe(w(70, "maciza", dt=-.5), 1400, False, "tabla maciza")], key="paper", cam=C("wide", None), gags=[snd(70, "maciza", "chop:.5", .6, dt=.1)], name="e_mas_resistentes")
X(cut(71, "y su curva"), 230, "parch", [Esc("dura", 960, 560, 700, None, 84)], over=[dim(640, 210, 640, 910, "105 cm", w(71, "ciento", dt=-.1), 66)], key="paper", cam=C("wide", None), gags=[snd(71, "ciento", "file:pop", .3)], name="e_105")
def fondo17(at):
    P = lambda a, r: (960 + math.sin(math.radians(a)) * r, 900 - math.cos(math.radians(a)) * r)
    def f(pen, t, D): pen.poly([P(a, 470) for a in np_lin(-68, 68, 40)] + [P(a, 430) for a in np_lin(68, -68, 40)], fill=(206, 164, 108), outline=OUT, w=5); pen.poly([P(a, 484) for a in np_lin(-68, 68, 40)] + [P(a, 470) for a in np_lin(68, -68, 40)], fill=(176, 44, 38), outline=OUT, w=4); pen.ellipse(960, 640, 96, 78, fill=(206, 190, 160), outline=OUT, w=5); pen.ellipse(960, 636, 48, 50, fill=(196, 160, 90), outline=OUT, w=5); pen.line([P(-68, 450), P(68, 450)], (150, 120, 90), 3)
    return f
X(L1(71), 230, "parch", over=[fondo17(0), dim(1680, 430, 1680, 730, "30 cm", w(71, "treinta", dt=-.2), 66), lab(960, 860, "el soldado, visto desde arriba", a0(71, -9), 44, box=True)], key="paper", cam=C("wide", None), gags=[snd(71, "treinta", "file:pop", .3)], name="e_30_fondo")
X(L1(72), 230, "campus@morning", [fc(K12("l230", 0), 960, 1025, H12("campus", 1025, 1.10), 80, "tortuga", low=0, up=[(0, .15), (1.2, .55), (2, .3)], sag=0)], cam=C("full", "push"), top=[lab(960, 120, "¿cuánto pesaba?", w(72, "Cuánto", dt=-.1), 60, box=True)], name="e_pesaba")
X(L1(73), 230, "parch", [Esc("dura", 700, 690, 420, None, 78)], over=[balanza(840, 330, a0(73, .1), w(73, "diez", dt=0), "≈ 10 kg")], key="paper", cam=C("wide", None), gags=[snd(73, "diez", "poste:.5", .45)], name="e_10kg")
X(cut(74, "a veces"), 100, "campus@noon", grp("l69", [(420, 1005), (960, 1030), (1500, 1005)], "campus", [74, 88, 106], "tortuga", 0, k=1.08, low=0, up=.05, brow="focused"), over=[ring(1010, 800, 90, 120, w(74, "brazo", dt=-.2))], cam=C("full", "push"), name="e_un_brazo")
X(L1(74), 100, "campus@sunset", grp("l69", [(420, 1005), (960, 1030), (1500, 1005)], "campus", [76, 90, 104], "tortuga", 3, k=1.08, low=0, up=1, tired=1), under=[mass("l69", 12, 2, "campus", 300, 1620, 760, 860, 90, "tortuga", k=.84, low=0, up=1)], cam=C("full", "push"), over=[lab(960, 140, "horas", w(74, "horas", dt=-.15), 80, box=True)], name="e_horas")
X(L1(75), 69, "campus@day", [fc("volusio", 960, 1030, H12("campus", 1030, 1.12), 74, "rguard", wp="gladius", brow="angry")], cam=C("full", "push"), name="e_no_solo")
X(L1(76), 69, "sentino@golden", [fig("volusio", 720, 1030, H12("sentino", 1030, 1.10), 34, "golpe", wp="gladius", look=58, at=w(76, "golpear", dt=-.05)), fig(K12("l69v", 1), 1230, 1025, H12("sentino", 1025, 1.05), 146, "slash", look=122, fall_at=w(76, "golpear", dt=.2), brow="pain")], over=[lambda pen, t, D: star(pen, 1080, 560, 120, None, 4) if 0 < t - lo(w(76, "golpear", dt=.12)) < .22 else None], cam=C("full", "handheld"), top=[lab(960, 120, "el golpe con el umbo", w(76, "umbo", dt=-.2), 56, box=True)], gags=[snd(76, "golpear", "poste:.5", .8, dt=.1), snd(76, "enemigo", "crowd:1.5", .4)], name="e_umbo_golpe")
X(L1(77), 69, "parch", [Esc("s69f", 960, 640, 1500, None, 84, turn=14)], over=[lambda pen, t, D: None], top=[bt(["un escudo, un arma"], w(77, "arma", dt=-.5), 88, 140)], key="paper", cam=C("wide", "push"), gags=[snd(77, "arma", "swords:1", .5)], name="e_arma")
_EV = [("s150", 400, 78, None), ("s69f", 960, 90, w(80, "rectangular", dt=-.2)), ("biz", 1520, 102, w(81, "ovalado", dt=-.3))]
X(L1(78), NOW, "parch", [Esc("s150", 330, 520, 560, w(78, "forma", dt=-.2), 80)], over=[timeline(900, -250, 350, [], a0(78), Ab(L1(78)))], key="paper", cam=C("wide", None), name="e_forma")
_mk = lambda *L: timeline(900, -250, 350, list(L), a0(78, -9), a0(78, -8))
X(L1(79), NOW, "parch", [Esc("s150", 330, 520, 560, None, 80, turn=6)], over=[_mk(), lab(330, 160, "ovalado", w(79, "ovalado", dt=-.2), 60, box=True), lab(330, 990, "República", w(79, "ovalado"), 44, box=True)], key="paper", cam=C("wide", None), gags=[snd(79, "ovalado", "file:pop", .3)], name="e_ovalado")
X(cut(80, "el escudo"), NOW, "parch", [Esc("s150", 330, 520, 560, None, 80), Esc("s69f", 800, 520, 560, w(80, "rectangular", dt=-.25), 90, turn=6)], over=[_mk(), lab(330, 160, "ovalado", a0(80, -9), 60, box=True), lab(330, 990, "República", a0(80, -9), 44, box=True), lab(800, 160, "rectangular", w(80, "rectangular", dt=-.1), 60, box=True), lab(800, 990, "comienzos del Imperio", w(80, "Imperio", dt=-.1), 44, box=True)], key="paper", cam=C("wide", None), gags=[snd(80, "rectangular", "file:pop", .3)], name="e_rectangular")
X(L1(80), 100, "leon@golden", grp("l69", [(420, 1005), (780, 1030), (1150, 1030), (1510, 1005)], "leon", [76, 86, 96, 106], "rguard", 0, k=1.02), under=[mass("l69", 16, 3, "leon", 200, 1720, 700, 840, 90, "idle", k=.84)], cam=C("full", "push"), name="e_imaginamos")
X(L1(81), NOW, "parch", [Esc("s150", 330, 520, 560, None, 80), Esc("s69f", 800, 520, 560, None, 90), Esc("biz", 1230, 520, 500, w(81, "ovalado", dt=-.3), 98), Esc("late" if "late" in R3_.SHIELDS else "franco", 1610, 520, 330, w(81, "redondo", dt=-.2), 98)], over=[_mk(), lab(330, 160, "ovalado", a0(81, -9), 60, box=True), lab(800, 160, "rectangular", a0(81, -9), 60, box=True), lab(1430, 160, "ovalado o redondo", w(81, "ovalado", dt=-.1), 60, box=True), lab(330, 990, "República", a0(81, -9), 44, box=True), lab(800, 990, "comienzos del Imperio", a0(81, -9), 44, box=True), lab(1430, 990, "Imperio tardío", w(81, "ovalado", dt=0), 44, box=True)], key="paper", cam=C("wide", None), gags=[snd(81, "ovalado", "file:pop", .3)], name="e_tardio")

# ------------------------------------------------------------------ 82–107 ¿rebotaban?
hostx(L1(82), "talk", .88, 84, brow="raised", name="host_titulo")
_t = tes("carras", 960, 860, .92, cols=8, rows=6, psi=70, sh=("s36", "s36b"), pitch=20, seed=41, arrows=(26, w(83, "flechas"), Ab(L1(83))))
X(L1(83), -36, "carras@day", [_t], over=[lluvia(_t, 34, a0(83, .1), Ab(L1(83)), .5)], top=[carta(3, "¿Rebotaban?", w(83, "rebotaban", dt=-.3), None, y=960)], cam=C("wide", "push"), gags=[snd(83, "flechas", "arrows:3", .5), snd(83, "rebotaban", "file:ting", .3)], name="r_pregunta")
hostx(L1(84), "shrug", .92, 90, mouth="talk", top=[lab(420, 300, "algunas, sí", w(84, "algunas", dt=-.1), 60, (70, 120, 70), box=True), lab(1500, 300, "muchas, no", w(84, "muchas", dt=-.1), 60, RED_, box=True)], name="host_honesta")
CU(L1(85), -36, "cent36", "carras@golden", 86, "refuse", .90, wp=None, mouth="smirk", at=.1, name="r_no_importaba")
X(cut(86, "puede"), -36, "parch", over=[corte(a0(86, -.3), [(w(86, "lado", dt=-.1), 36, True)])], key="paper", cam=C("wide", "push"), gags=[snd(86, "lado", "poste:.5", .45)], name="r_de_lado")
X(L1(86), -36, "carras@day", [fc(K12("l36", 1), 960, 1040, H12("carras", 1040, 1.45), 80, "tortuga", low=0, up=.0)], over=[lambda pen, t, D: [(_arrow(pen, *(lambda u: (1260 - 260 * u, 180 + 480 * u))(min(1, q / .3)), -.48, .88, 190, 7) if q < .3 else _arrow(pen, 1000 - 900 * (q - .3), 660 - 300 * (q - .3) + 500 * (q - .3) ** 2, math.cos(3.4 + 9 * (q - .3)), math.sin(3.4 + 9 * (q - .3)), 190, 7)) or (star(pen, 1000, 660, 70, None, 4) if .3 < q < .42 else None) for q in [t - lo(w(86, "desviarse", dt=-.35)), t - lo(w(86, "despedida", dt=-.3))] if 0 < q < 1.4]], cam=C("wide", "push"), gags=[snd(86, "desviarse", "poste:.5", .5), snd(86, "despedida", "poste:.4", .5)], name="r_desvia")
def clava(te_or, pts, x=0): 
    """arrows that strike a man's shield and stay: pts = [(x, y, time)]"""
    def f(pen, t, D):
        for i, (px, py, at) in enumerate(pts):
            q = t - lo(at)
            if q < -.25: continue
            k = max(0, -q / .25); d = ((-.42, .90) if i % 2 else (.36, .93)); w_ = .05 * math.sin(q * 45) * math.exp(-q * 8) if q > 0 else 0; L_ = 170; _arrow(pen, px - d[0] * 800 * k, py - d[1] * 800 * k, d[0] + w_, d[1], L_, 6.5); (star(pen, px, py, 46, None, 4) if 0 < q < .1 else None)
    return f
X(L1(87), -36, "carras@day", [fc(K12("l36", 3), 960, 1040, H12("carras", 1040, 1.45), 86, "tortuga", low=0, up=0, seed=0, brow="focused")], over=[clava(None, [(990, 560, a0(87, .3)), (1060, 700, w(87, "clavaban", dt=-.4)), (960, 820, w(87, "clavaban", dt=0)), (1070, 880, w(87, "madera", dt=-.1))])], cam=C("wide", "push"), gags=[snd(87, "muchas", "poste:.4", .5), snd(87, "clavaban", "poste:.5", .6), snd(87, "madera", "poste:.4", .5)], name="r_clavaban")
X(L1(88), -36, "parch", over=[corte(a0(88, -.4), [(w(88, "trabajo"), -22, False), (w(88, "flecha", dt=0), 4, False), (w(88, "él", dt=-.2), 26, False)], y=620), lambda pen, t, D: (pen.ellipse(960, 830, 130, 92, fill=(206, 190, 160), outline=OUT, w=6), pen.ellipse(960, 824, 60, 62, fill=(196, 160, 90), outline=OUT, w=6)), lab(960, 975, "el cuerpo, intacto", w(88, "cuerpo", dt=-.2), 54, (70, 120, 70), box=True)], key="paper", cam=C("wide", None), gags=[snd(88, "trabajo", "poste:.5", .5), snd(88, "flecha", "poste:.5", .5)], name="r_trabajo")
X(L1(89), -36, "carras@golden", [tes("carras", 960, 860, .95, cols=8, rows=6, psi=108, sh=("s36", "s36b"), pitch=22, seed=42, arrows=(70, 0, 0))], cam=C("wide", "push"), top=[lab(960, 120, "¿escudos indestructibles?", w(89, "indestructibles", dt=-.5), 58, box=True), crossed(960, 120, 60, w(89, "indestructibles", dt=.3))], name="r_no_indestructibles")
X(L1(90), -36, "carras@golden", [Testudo(960, 1130, 480, 7, 5, 88, sh=("s36", "s36b"), pitch=26, seed=43)], cam=C("wide", "push"), top=[bt(["sin huecos"], w(90, "huecos", dt=-.25), 110, 200)], gags=[snd(90, "huecos", "drums:1", .5)], name="r_sin_huecos")
X(L1(91), -36, "carras@day", [fc(K12("l36", 5), 960, 1020, H12("carras", 1020, 1.12), 62, "tortuga", low=0, up=0, brow="worried")], over=[bandada(a0(91, .1), Ab(L1(91)), (860, 1060, 640, 960), 6), lab(1310, 400, "¿y por los lados?", w(91, "delante", dt=.1), 52, RED_, box=True)], cam=C("full", "push"), gags=[snd(91, "aislado", "arrows:1", .4)], name="r_aislado")
X(cut(92, "como las tejas"), -36, "carras@day", [tes("carras", 960, 880, 1.0, cols=9, rows=7, psi=76, sh=("s36", "s36b"), pitch=26, seed=44)], cam=C("wide", "push"), gags=[snd(92, "solapados", "chop:2", .45)], name="r_solapados")
X(cut(92, "protegen"), -36, "parch", [Testudo(1420, 830, 300, 5, 5, 82, sh=("s36", "s36b"), pitch=34, seed=45)], over=[tejas(w(92, "tejas", dt=-.4), 500, 560, 6, 6, 118)], key="paper", cam=C("wide", None), gags=[snd(92, "tejas", "chop:1", .45)], name="r_tejas")
_t = tes("carras", 960, 860, .95, cols=9, rows=7, psi=96, sh=("s36", "s36b"), pitch=22, seed=46, arrows=(20, a0(92), Ab(L1(92) + .3)))
X(L1(92), -36, "carras@golden", [_t], over=[lluvia(_t, 26, w(92, "protegen", dt=-.4), Ab(L1(92) + .3), .4)], cam=C("wide", "push"), gags=[snd(92, "protegen", "arrows:4", .5)], name="r_protegen")
_t = Testudo(960, 930, 330, 6, 6, 82, sh=("s36", "s36b"), pitch=30, seed=47, holes=[(2, 3, a0(93, -.2), a0(93, 60))])
_h = _t.at(2 * .46, .5 * .335)
def entra(p, at, dur=.35, dy=70, s=190):
    """one arrow falls through the open tile"""
    def f(pen, t, D):
        q = t - lo(at)
        if -dur < q < .06: k = max(0, -q / dur); _arrow(pen, p[0] + 420 * k, p[1] + dy - 900 * k, -.42, .90, s, 6)
        if 0 < q < .5: pen.ellipse(p[0], p[1] + 30, 150 * q * 2, 80 * q * 2, fill=None, outline=(190, 40, 34, int(255 * (1 - q * 2))), w=9)
    return f
X(L1(93), -36, "carras@storm", [_t], over=[ring(_h[0], _h[1] + 12, 104, 66, w(93, "hueco", dt=-.4)), entra(_h, w(93, "matar", dt=-.2))], cam=C("full", "push"), gags=[snd(93, "hueco", "arrows:2", .5, dt=-.3), snd(93, "matar", "poste:.5", .6, dt=-.2)], name="r_hueco_mata")
X(L1(94), -36, "carras@day", [fc(K12("l36", 7), 960, 1040, H12("carras", 1040, 1.45), 92, "tortuga", low=0, up=0, seed=0, mouth="smirk")], over=[clava(None, [(930, 620, w(94, "clava", dt=0)), (1040, 760, w(94, "cuero", dt=0))])], cam=C("wide", "push"), top=[lab(430, 300, "en el escudo: no mata", w(94, "no", dt=-.1), 56, (70, 120, 70), box=True)], gags=[snd(94, "clava", "poste:.5", .6), snd(94, "cuero", "poste:.4", .5)], name="r_en_cuero")
hostx(L1(95), "talk", .84, 82, name="host_disciplina")
X(L1(96), 60, "campus@morning", [fc("cent69", 400, 1015, H12("campus", 1015, 1.05), 60, "refuse", wp="vitis", mouth="shout")] + [fc(K12("l69", i), 760 + i * 240, 1010 + (i % 2) * 16, H12("campus", 1010, 1.0), 92 + i * 5, "tortuga", low=0, up=(.9, .4, 1, .6)[i], seed=i * .3, brow="worried") for i in range(4)], cam=C("full", "push"), gags=[snd(96, "fácil", "chop:1", .35)], name="r_no_facil")
X(cut(97, "a qué altura"), 60, "campus@day", under=[mass("l69", 10, 3, "campus", 360, 1560, 760, 900, 90, "tortuga", k=.86, jit=.04, low=0, up=0)], acts=[fig(K12("l69", 3), 960, 760, H12("campus", 760, .9), 90, "idle", look="cam", route=[(1300, 800), (960, 1020)], hz=600, end_act="tortuga")], over=[lambda pen, t, D: pen.ellipse(960, 1030, 130, 34, fill=None, outline=HOT, w=9)], cam=C("full", "push"), top=[lab(960, 120, "dónde ponerse", w(97, "dónde", dt=-.2), 58, box=True)], name="r_donde")
X(cut(97, "y cómo"), 60, "campus@day", grp("l69", [(520, 1015), (960, 1030), (1400, 1015)], "campus", [82, 90, 98], "tortuga", 2, k=1.08, low=0, up=[(w(97, "altura", dt=-.3), 0), (w(97, "levantar", dt=.1), 1)]), over=[lambda pen, t, D: [pen.line([(200 + k * 60, 400), (236 + k * 60, 400)], HOT, 7) for k in range(26)] if t > lo(w(97, "altura", dt=-.2)) else None], cam=C("full", "push"), top=[lab(960, 120, "a qué altura", w(97, "altura", dt=-.3), 58, box=True)], gags=[snd(97, "levantar", "chop:.8", .45)], name="r_altura")
X(L1(97), 60, "campus@day", [Testudo(960, 900, 330, 5, 4, 78, sh=("s69f",), pitch=30, seed=48, holes=[(1, 2, -9.0, w(97, "encajarlo", dt=0))])], cam=C("wide", "push"), top=[lab(960, 120, "cómo encajarlo", w(97, "encajarlo", dt=-.2), 58, box=True)], gags=[snd(97, "encajarlo", "chop:.6", .5, dt=.3)], name="r_encajar")
_t = Testudo(960, 930, 330, 6, 6, 98, sh=("s69f",), pitch=30, seed=49, holes=[(1, 1, w(98, "mueve", dt=-.2), a0(98, 60))]); _h = _t.at(.46, -1.5 * .335)
X(L1(98), 60, "carras@overcast", [_t], over=[ring(_h[0], _h[1] + 12, 104, 66, w(98, "hueco", dt=-.3))], cam=C("full", "push"), gags=[snd(98, "hueco", "drums:1", .4)], name="r_se_mueve")
X(L1(99), 60, "carras@overcast", grp("l69", [(520, 1010), (960, 1030), (1400, 1010)], "carras", [82, 90, 98], "tortuga", 4, k=1.12, low=0, up={"each": [1, [(w(99, "baja", dt=-.2), 1), (w(99, "cansancio", dt=-.2), .35)], 1]}, tired=1), over=[ring(960, 470, 190, 80, w(99, "hueco", dt=-.3))], cam=C("full", "push"), gags=[snd(99, "hueco", "drums:1", .4)], name="r_cansancio")
_t = Testudo(960, 930, 330, 6, 6, 84, sh=("s69f",), pitch=30, seed=50, holes=[(2, 2, -9.0, a0(100, 60)), (3, 4, -9.0, a0(100, 60))]); _h = _t.at(.92, -.5 * .335)
X(L1(100), 60, "carras@storm", [_t], over=[entra(_h, w(100, "hueco")), entra(_h, w(100, "muerte", dt=-.1))], cam=C("full", "push"), gags=[snd(100, "hueco", "arrows:1", .5), snd(100, "muerte", "thunder:2", .5)], name="r_entra_muerte")
X(L1(101), 100, "parch", [Esc("s69f", 700, 690, 420, None, 82)], over=[balanza(840, 330, a0(101, -.2), w(101, "peso", dt=-.2), "peso")], key="paper", cam=C("wide", None), name="r_peso")
X(cut(102, "era un suplicio"), 100, "carras@noon", grp("l69", [(470, 1005), (800, 1030), (1130, 1030), (1460, 1005)], "carras", [78, 86, 94, 102], "tortuga", 1, k=1.10, low=0, up=1, tired=[(0, 0), (4, 1)] if False else 1), over=[lab(960, 130, "≈ 10 kg cada uno", w(102, "diez", dt=-.2), 58, box=True), lambda pen, t, D: None], cam=C("full", "push"), name="r_sostener")
CU(L1(102), 100, K12("l69", 4), "carras@noon", 88, "tortuga", .80, low=0, up=1, tired=1, brow="pain", mouth="grit", sweat=True, name="r_suplicio")
X(L1(103), 60, "campus@golden", [tes("campus", 960, 860, .84, cols=9, rows=6, psi=74, sh=("s69f",), pitch=18, seed=51, adv=1)], cam=C("wide", "push"), top=[lab(560, 120, "coordinación", w(103, "coordinación", dt=-.2), 60, box=True)], gags=[snd(103, "coordinación", "march:2", .5, dt=-.8)], name="r_coordinacion")
CU(L1(104), 100, K12("l69", 2), "carras@sunset", 94, "tortuga", .84, low=0, up=1, tired=1, sweat=True, top=[lab(1450, 800, "aguante", w(104, "aguante", dt=-.2), 80, box=True)], name="r_aguante")
X(cut(105, "hasta"), 60, "campus@day", [tes("campus", 960, 860, .84, cols=8, rows=6, psi=84, sh=("s69f",), pitch=20, seed=52, broken=[(0, .0), (.1, 0)], low=[(0, 0), (.8, 1), (1.6, 0), (2.4, 1), (3.2, 0)]), fc("cent69", 300, 1015, H12("campus", 1015, 1.05), 60, "shout", wp="vitis")], cam=C("wide", "push"), gags=[snd(105, "practicaban", "chop:2", .45)], name="r_practicaban")
_t = Testudo(960, 1000, 235, 10, 7, 90, sh=("juego",), slope=.10, pitch=22, seed=53)
X(L1(105), -170, "arena@golden", [_t, encima(_t, "luchador_a", 1.2, -.9, -.9, 34, "lucha", 1.02, wp="gladius", look=62), encima(_t, "luchador_b", 1.0, .35, .35, 146, "lucha", 1.02, wp="gladius", look=118, off=.5)], cam=C("wide", "push"), gags=[snd(105, "juegos", "crowd:2", .45)], name="r_juegos2")
X(L1(106), 60, "sentino@day", [fc("cent69", 960, 1030, H12("sentino", 1030, 1.08), 86, "refuse", wp=None, mouth="talk")], under=[mass("l69", 14, 3, "sentino", 200, 1720, 640, 800, 90, "idle", k=.86)], cam=C("full", "push"), name="r_no_truco")
X(L1(107), 60, "aereo@golden" if False else "campus@golden", [tes("campus", 480, 800, .74, cols=6, rows=5, psi=70, sh=("s69f",), pitch=20, seed=54, low=[(0, 0), (.6, 0), (1.1, 1), (2.2, 1), (2.7, 0)]), tes("campus", 1440, 800, .74, cols=6, rows=5, psi=110, sh=("s69v",), pitch=20, seed=54, low=[(0, 0), (.6, 0), (1.1, 1), (2.2, 1), (2.7, 0)])], cam=C("wide", "push"), top=[lab(960, 970, "casi una coreografía", w(107, "coreografía", dt=-.3), 60, box=True)], gags=[snd(107, "ensayado", "march:2.5", .5)], name="r_coreografia")

# ------------------------------------------------------------------ 108–112 el canal
hostx(L1(108), "talk", .84, 86, name="host_canal")
X(L1(109), NOW, "estudio17", [fc("host", 960, 1035, 640, 86, "wave", mouth="smile")], top=[bt(["Hispania Cotidiana"], w(109, "Hispania", dt=-.15), 92, 930)], cam=C("full", "push"), key="interior", name="host_bienvenido")
X(L1(110), NOW, "estudio17", [fc("host", 700, 1035, 610, 78, "talk"), fc("amiga", 1180, 1035, 580, 98, "read"), fc("amigo", 1560, 1035, 600, 110, "idle", mouth="smile")], cam=C("wide", "push"), key="interior", top=[lab(420, 120, "con fuentes", w(110, "fuentes", dt=-.15), 54, box=True), lab(960, 120, "con mapas", w(110, "mapas", dt=-.15), 54, box=True), lab(1480, 120, "y sin prisas", w(110, "sin", dt=-.1), 54, box=True)], name="host_fuentes")
X(cut(111, "porque subimos"), NOW, "parch", top=[sub_card], key="paper", cam=C("wide", None), gags=[snd(111, "suscríbete", "file:pop", .35), snd(111, "campanita", "file:ting", .4)], name="host_sub")
X(L1(111), NOW, "estudio17", [fc("host", 960, 1035, 640, 92, "thumbs", mouth="smile")], cam=C("full", "push"), key="interior", name="host_semana")
_t = tes(SR, 960, 850, .84, cols=8, rows=6, psi=72, low=1, pitch=20, seed=55, arrows=(50, 0, 0))
X(L1(112), AN, "sierra36@storm", [_t] , over=[lluvia(_t, 22, a0(112), Ab(L1(112)), .4)], cam=C("wide", "push"), gags=[snd(112, "flechas", "arrows:5", .5, dt=-.8)], name="m_volvamos")

# ------------------------------------------------------------------ 113–138 Marco Antonio, 36 a. C.
X(L1(113), AN, "sierra36@dawn", [fc("antonio_h", 960, 1035, H12(SR, 1035, 1.10), 84, "look_far", wp=None)], under=[mass("l36m", 18, 3, SR, 100, 1820, 580, 720, 90, "idle", k=.82)], top=[carta(4, "Partia, 36 a. C.", a0(113, .3), None)], cam=C("full", "push"), gags=[("sfx", L0(113) + .3, "file:ting", .3)], name="m_36")
_R1 = [mp("or17", 37.0, 36.8), mp("or17", 39.4, 39.4), mp("or17", 42.8, 39.7), mp("or17", 45.6, 38.7), mp("or17", 47.2, 37.0)]
X(L1(114), AN, ("map", "or17"), over=[rt(_R1, w(114, "invadido", dt=-.5), 1.8), lab(*mp("or17", 38.4, 41.3), "Antonio", w(114, "Antonio", dt=0), 48, box=True)], cam=C("full", "push", None, (.5, .42)), gags=[snd(114, "ejército", "march:2", .4, dt=-1)], name="m_invade")
X(cut(115, "perseguido"), AN, "paso36@overcast", marching("l36m", "paso36", 440, 4, 3, 610, 1010, 740, 1180, 5, hmul=.88), under=[niebla(6, (430, 600), 80)], cam=C("wide", "push"), gags=[snd(115, "retirarse", "march:3", .45)], name="m_retira")
X(L1(115), AN, "paso36@golden", [jin(i, PS, x, 640 + i * 12, x1, 1010, k=.95) for i, (x, x1) in enumerate(((760, 260), (960, 860), (1160, 1560)))], over=[polvo([(560, 800, 90), (1300, 800, 90)]), nube(w(115, "día"), Ab(L1(115)), 60, 6, (60, 300))], cam=C("wide", "handheld"), gags=[snd(115, "perseguido", "gallop:3.5", .55)], name="m_perseguido")
X(L1(116), AN, "parch", [jin(1, SR, 560, 900, psi=62, k=1.15, at=.55), fc("leg_h", 1380, 930, 560, 104, "rguard", wp="gladius")], over=[lab(960, 540, "≠", w(116, "distinto", dt=-.1), 150, RED_)], key="paper", cam=C("wide", None), name="m_distinto")
X(L1(117), AN, "sierra36@day", [jin(2, SR, 620, 640, 300, 1000, k=.95), jin(4, SR, 1300, 640, 1640, 1000, k=.95)], under=[mass("l36", 12, 2, SR, 640, 1280, 590, 640, 90, "rguard", k=.82)], over=[crossed(960, 640, 120, w(117, "cuerpo", 2, dt=-.1))], cam=C("wide", "handheld"), gags=[snd(117, "jinetes", "gallop:3", .5)], name="m_no_choque")
X(cut(118, "se alejaban"), AN, "sierra36@golden", [jin(0, SR, 1500, 620, 700, 1020, k=1.0, at=w(118, "disparaban", dt=0)), jin(3, SR, 1780, 640, 1240, 1010, k=1.0, at=w(118, "disparaban", dt=.2))], over=[polvo([(1200, 780, 110)])], cam=C("wide", "handheld"), top=[lab(420, 120, "1. se acercan", w(118, "acercaban", dt=-.2), 54, box=True), lab(960, 120, "2. disparan", w(118, "disparaban", dt=-.2), 54, box=True)], gags=[snd(118, "acercaban", "gallop:2", .55), snd(118, "disparaban", "arrows:1", .5)], name="m_acercan")
X(L1(118), AN, "sierra36@golden", [jin(0, SR, 760, 1010, 1240, 640, k=1.0), jin(3, SR, 1260, 1020, 1700, 640, k=1.0), jin(1, SR, 420, 1010, 60, 660, k=1.0)], over=[polvo([(700, 960, 100), (1200, 960, 100)])], cam=C("wide", "handheld"), top=[lab(420, 120, "3. se alejan", w(118, "alejaban", dt=-.2), 54, box=True), lab(1100, 120, "4. y vuelven a disparar", w(118, "volvían", dt=-.2), 54, box=True)], gags=[snd(118, "alejaban", "gallop:2.4", .55), snd(118, "volvían", "arrows:2", .5)], name="m_alejan")
X(L1(119), AN, "sierra36@overcast", grp("l36m", [(380, 1000), (780, 1030), (1160, 1030), (1540, 1000)], SR, [70, 84, 98, 110], "hurt", 3, k=1.05, sh=None), over=[bandada(a0(119), Ab(L1(119)), (200, 1700, 700, 1020), 14), suelo(18, seed=7)], cam=C("full", "handheld"), gags=[snd(119, "táctica", "arrows:3", .5)], name="m_terrible")
_t = tes(SR, 960, 860, .88, cols=9, rows=6, psi=84, pitch=20, seed=56, arrows=(24, a0(120), Ab(L1(120))), low=[(w(120, "tortuga", dt=-.3), 0), (w(120, "tortuga", dt=.3), 1)])
X(L1(120), AN, "sierra36@golden", [_t], over=[lluvia(_t, 26, a0(120), Ab(L1(120)), .45)], cam=C("wide", "push"), gags=[snd(120, "tortuga", "chop:1", .5), snd(120, "defensa", "arrows:4", .45)], name="m_defensa")
X(L1(121), 225, "scrib", [tbl(960, 1035, 600, .95), fc("dion", 960, 1005, 590, 96, "write")], cam=C("full", "push"), top=[src(*DIO, w(121, "episodio"))], name="m_dion")
X(L1(122), AN, "paso36@storm", grp("l36m", [(420, 1010), (820, 1035), (1200, 1035), (1560, 1005)], PS, [66, 82, 100, 114], "cielo", 1, k=1.05, sh=None), under=[mass("l36m", 9, 3, PS, 560, 1360, 600, 760, 90, "idle", k=.8), nube(w(122, "emboscada", dt=-.3), Ab(L1(122)), 220, 8, (20, 360))], over=[bandada(w(122, "lluvia", dt=-.3), Ab(L1(122)), (200, 1700, 760, 1040), 16)], cam=C("full", "handheld", "low"), gags=[snd(122, "emboscada", "tuba:1", .45), snd(122, "lluvia", "arrows:6", .6)], name="m_emboscada")
_u, _a = muro("paso36@storm", 1015, "l36", 6, 1.22, low=1, up=1, start=5)
X(cut(123, "y apoyaron"), AN, "paso36@storm", grp("l36", [(960 + (i - 2.5) * 205, 1030) for i in range(6)], PS, 88, "tortuga", 4, k=1.10, low=0, up=[(w(123, "tortuga", dt=-.2), 0), (w(123, "tortuga", dt=.3), 1)]), under=[mass("l36", 10, 3, PS, 330, 1590, 800, 950, 88, "tortuga", k=.90, jit=.05, low=0, up=1)], cam=C("full", "push"), gags=[snd(123, "tortuga", "chop:1", .5)], name="m_forman")
X(L1(123), AN, "paso36@storm", [fc(K12("l36", 1), 960, 1020, H12(PS, 1020, 1.25), 64, "tortuga", low=[(w(123, "apoyaron", dt=-.2), 0), (w(123, "rodilla", dt=.1), 1)], up=0, seed=0)] + [fc(K12("l36", 3 + i), 420 + i * 1080, 1000, H12(PS, 1000, 1.2), 64, "tortuga", low=[(w(123, "apoyaron", dt=-.1), 0), (w(123, "rodilla", dt=.2), 1)], up=0, seed=0) for i in range(2)], top=[lab(960, 120, "la rodilla izquierda", w(123, "izquierda", dt=-.3), 54, box=True)], cam=C("full", "push"), gags=[snd(123, "rodilla", "chop:.6", .5)], name="m_rodilla")
X(cut(124, "y que bastaba"), AN, "paso36@overcast", [jin(4, PS, 520, 990, psi=64, arco=False, k=.78, brow="raised"), jin(1, PS, 1400, 990, psi=116, arco=False, k=.78)], under=[tes(PS, 960, 640, .8, cols=8, rows=5, psi=90, low=1, pitch=16, arrows=(30, 0, 0))], cam=C("full", "push"), name="m_piensan")
CU(L1(124), AN, K12("par", 4), "paso36@overcast", 84, "proud", .84, mouth="smirk", name="m_bastaba")
X(cut(125, "bajaron"), AN, "paso36@day", [fc(K12("par", i + 2), x, 1015, H12(PS, 1015, 1.05), p_, "tira", at=w(125, "arcos", dt=-.25 + i * .15)) for i, (x, p_) in enumerate(((480, 68), (960, 90), (1440, 112)))], cam=C("full", "push"), gags=[snd(125, "arcos", "chop:.8", .35)], name="m_dejan")
X(L1(125), AN, "paso36@day", grp("par", [(560, 1000), (960, 1035), (1360, 1000)], PS, [74, 90, 106], "punal", 5, k=1.1) + [], under=[Prop3(330, 820, H12(PS, 820, 1.0), lambda rig, t: things3.horse(rig, (0, 0, 0), 50, t, "stand", (120, 76, 50), (40, 30, 30), (60, 96, 120), .80)), Prop3(1590, 820, H12(PS, 820, 1.0), lambda rig, t: things3.horse(rig, (0, 0, 0), 130, t, "stand", (226, 222, 212), (190, 186, 176), (150, 60, 52), .80)), mass("par", 8, 2, PS, 560, 1360, 660, 760, 90, "punal", k=.88)], cam=C("full", "push", "low"), gags=[snd(125, "puñales", "swords:2", .4)], name="m_punales")
X(cut(126, "extendieron"), AN, "paso36@golden", grp("l36", [(960 + (i - 2) * 300, 1030) for i in range(5)], PS, 88, "tortuga", 2, k=1.14, arma=True, wp="gladius", low=[(w(126, "levantaron", dt=-.2), 1), (w(126, "levantaron", dt=.25), 0)], up=0, brow="angry", mouth="shout"), under=[mass("l36", 10, 2, PS, 360, 1560, 760, 880, 90, "rguard", k=.9)], cam=C("full", "handheld", "low"), gags=[snd(126, "levantaron", "crowd:3", .65), snd(126, "levantaron", "tuba:1", .4)], name="m_levantan")
X(cut(126, "porque"), AN, "paso36@golden", pelea(PS, wt(126, "masacraron") - .5, 2, (40, 142, 38), k=1.05), under=[mass("l36", 9, 2, PS, 420, 1500, 640, 740, 70, "rstab", k=.85)], over=[polvo([(700, 900, 80), (1300, 900, 80)])], cam=C("full", "handheld"), gags=[snd(126, "línea", "swords:2", .55), snd(126, "masacraron", "swords:3", .65)], name="m_masacran")
X(L1(126), AN, "parch", [fc(K12("l36", 2), 620, 950, 700, 74, "rguard", wp="gladius"), fc(K12("par", 3), 1320, 950, 690, 104, "refuse", brow="fear", mouth="o", wp=None)], over=[tick16(300, 330, w(126, "completa", dt=-.2)), crossed(1620, 360, 80, w(126, "no", dt=-.1)), lab(620, 1010, "armadura completa", w(126, "completa", dt=-.3), 46, box=True), lab(1320, 1010, "sin armadura", w(126, "partos", dt=-.1), 46, box=True)], key="paper", cam=C("wide", None), name="m_armadura")
X(cut(127, "dejaron"), 100, "scrib", [fc("plutarco", 960, 1025, 610, 96, "tale")], cam=C("full", "push"), top=[src(*PLA, w(127, "Plutarco", dt=.3))], name="m_plutarco")
X(L1(127), AN, "sierra36@day", [fig(K12("par", i), x, 700, H12(SR, 700, .95), 90, "punal", look="cam", route=[(x, 700), (x2, 1010)], hz=450) for i, (x, x2) in enumerate(((620, 380), (840, 760), (1080, 1160), (1300, 1540)))], over=[clavadas([(300, 960, 70), (1700, 930, 70)])], cam=C("wide", "push"), name="m_se_acercan")
X(cut(128, "y los pusieron"), AN, "sierra36@golden", grp("l36", [(420, 1005), (780, 1030), (1150, 1030), (1510, 1005)], SR, [80, 86, 94, 100], "tortuga", 6, k=1.12, arma=True, wp="gladius", low=[(w(128, "levantaron", dt=-.2), 1), (w(128, "levantaron", dt=.2), 0)], up=0, brow="angry", mouth="shout"), under=[mass("l36", 12, 2, SR, 240, 1680, 780, 900, 90, "rguard", k=.9)], cam=C("full", "handheld", "low"), top=[bt(["¡¡AAAH!!"], w(128, "grito", dt=-.1), 110, 150, box=False)], gags=[snd(128, "golpe", "crowd:3", .75)], name="m_grito")
X(L1(128), AN, "sierra36@golden", [fig(K12("par", i), x, 700 + i * 8, H12(SR, 700, .95), 90, "idle", look="cam", route=[(x, 720), (x2, 1040)], hz=450, run=True, wp=None, brow="fear", eyes="wide", mouth="shout", seed=i * .27) for i, (x, x2) in enumerate(((560, 180), (780, 640), (1010, 1060), (1240, 1480), (1420, 1850)))], under=[mass("l36", 14, 2, SR, 260, 1660, 600, 660, 90, "rguard", k=.86)], cam=C("wide", "handheld"), gags=[snd(128, "fuga", "march:1.5", .5), snd(128, "fuga", "crowd:2", .5)], name="m_fuga")
CU(L1(129), 225, "dion", "scrib", 82, "point", .86, say=True, mouth="smirk", name="m_curioso")
X(cut(130, "e incluso"), AN, "sierra36@overcast", [tes(SR, 960, 860, .88, cols=9, rows=6, psi=76, pitch=20, seed=57, arrows=(30, 0, 0), low=[(w(130, "agachaban", dt=-.3), 0), (w(130, "agachaban", dt=.3), 1)])], under=[jin(i, SR, x, 620, x1, 640, k=.9) for i, (x, x1) in enumerate(((60, 700), (1860, 1200)))], cam=C("wide", "push"), gags=[snd(130, "agachaban", "chop:1", .5), snd(130, "rodeaban", "gallop:2", .4, dt=-.6)], name="m_agachan")
def caballo17(x, g, h, psi, at, coat, cloth, s=0.0):
    """a horse trained to fold its legs and lie down"""
    def fn(rig, t): u = ease_io(seg_(t, lo(at) + s, lo(at) + s + .8)); things3.horse(rig, (0, 0, 0), psi, t, "stand", coat, (50, 38, 34), cloth, .80, fall=None if u <= 0 else u * .55)
    return Prop3(x, g, h, fn)
X(cut(130, "de modo"), AN, "sierra36@overcast", [caballo17(560, 980, H12(SR, 980, 1.05), 60, w(130, "arrodillarse", dt=-.2), (120, 76, 50), (150, 44, 40)), fc(K12("cv36", 0), 900, 1010, H12(SR, 1010, 1.05), 84, "kneel"), caballo17(1330, 980, H12(SR, 980, 1.05), 118, w(130, "tumbarse", dt=-.3), (196, 190, 180), (60, 84, 110)), fc(K12("cv36", 2), 1680, 1005, H12(SR, 1005, 1.05), 108, "kneel")], cam=C("wide", "push"), top=[lab(960, 120, "caballos entrenados", w(130, "entrenados", dt=-.2), 56, box=True), src(*DIO, w(130, "tumbarse"))], name="m_caballos")
two(L1(130), AN, "sierra36@overcast", ("jefe_p", "point", dict(say=True)), (K12("par", 2), "idle", dict(mouth="smirk", brow="raised")), name="m_creyera")
X(L1(131), AN, "sierra36@golden", rush("l36", 8, SR, 360, 1560, 700, 1040, 960, 5, .8, wp="gladius", mouth="shout", brow="angry") + [jin(2, SR, 960, 640, None, None, 70, False, rear_at=.6)], over=[polvo([(500, 860, 90), (1400, 860, 90)])], cam=C("wide", "handheld", "low"), gags=[snd(131, "golpe", "crowd:2.5", .65), snd(131, "confusión", "swords:4", .5)], name="m_confusion")
hostx(L1(132), "talk", .84, 80, name="host_no_solo_escudo")
CU(L1(133), AN, "cent36", "sierra36@golden", 86, "idle", .98, mouth="smirk", wp=None, top=[bt(["un engaño"], w(133, "engaño", dt=-.2), 100, 910)], gags=[snd(133, "engaño", "drums:1", .5)], name="m_engano")
X(L1(134), AN, "sierra36@overcast", marching("l36m", SR, 450, 3, 3, 640, 1010, 780, 1140, 8, hmul=.86), under=[niebla(7, (440, 640), 110)], over=[suelo(14, seed=9)], cam=C("wide", "push"), gags=[snd(134, "retirada", "march:2.5", .4)], name="m_no_exito")
_R2 = [mp("or17", 47.2, 37.2), mp("or17", 46.7, 38.0), mp("or17", 46.1, 38.6), mp("or17", 45.6, 39.0)]
X(L1(135), AN, ("map", "or17"), over=[rt(_R2, w(135, "marchó", dt=-.2), 2.6), lambda pen, t, D: [pen.line([(x - 9, y - 9), (x + 9, y + 9)], RED_, 5) or pen.line([(x + 9, y - 9), (x - 9, y + 9)], RED_, 5) for i, (x, y) in enumerate([(lerp(_R2[int(q * 2.99)][0], _R2[int(q * 2.99) + 1][0], q * 2.99 % 1) + 26 * math.sin(i_ * 2.2), lerp(_R2[int(q * 2.99)][1], _R2[int(q * 2.99) + 1][1], q * 2.99 % 1) + 18 * math.cos(i_ * 1.7)) for i_, q in enumerate([k / 18 for k in range(18)])]) if t > lo(w(135, "dieciocho", dt=-.2)) + i * .06]], top=[counter(470, 720, 0, 27, w(135, "veintisiete", dt=-.3), w(135, "veintisiete", dt=.4), 105, "", " días", box=True), counter(470, 900, 0, 18, w(135, "dieciocho", dt=-.3), w(135, "dieciocho", dt=.4), 105, "", " batallas", col=RED_, box=True)], cam=C("full", "push", None, (.52, .30)), gags=[snd(135, "marchó", "march:3", .4), snd(135, "dieciocho", "swords:3", .45)], name="m_27_dias")
X(L1(136), AN, "sierra36@sunset", dead("l36m", [(300, 760), (620, 900), (980, 800), (1320, 930), (1620, 780), (820, 1010), (1500, 1020)], SR) , over=[suelo(26, seed=11), counter(960, 190, 0, 20000, w(136, "veinte", dt=-.3), w(136, "infantes", dt=-.1), 120, "", " infantes", box=True), counter(960, 390, 0, 4000, w(136, "cuatro", dt=-.3), w(136, "jinetes", dt=-.1), 120, "", " jinetes", box=True)], cam=C("wide", None), top=[src(*PLA, w(136, "jinetes"))], gags=[snd(136, "veinte", "drums:2", .5)], name="m_bajas")
X(L1(137), AN, "sierra36@bluehour", [fc(K12("l36m", 3), 520, 1010, H12(SR, 1010, 1.0), 74, "hurt", sh=None, wp=None, brow="pain"), fc(K12("l36m", 6), 960, 1030, H12(SR, 1030, 1.0), 90, "mourn", sh=None, wp=None), fc(K12("l36m", 9), 1420, 1010, H12(SR, 1010, 1.0), 108, "kneel", sh=None, wp=None, brow="sad")], over=[niebla(7, (640, 1000), 90)], cam=C("full", "push"), top=[lab(960, 120, "más de la mitad, por enfermedad", w(137, "mitad", dt=-.2), 56, box=True)], name="m_enfermedad")
_t = tes(SR, 960, 860, .90, cols=9, rows=7, psi=100, pitch=20, seed=58, arrows=(80, 0, 0), adv=1)
X(L1(138), AN, "sierra36@dawn", [_t], cam=C("wide", "pull"), over=[suelo(20, seed=12)], gags=[snd(138, "tortuga", "march:2.5", .45)], name="m_sin_tortuga")


# ------------------------------------------------------------------ 139–164 Carras, 53 a. C.
hostx(L1(139), "talk", .92, 84, brow="worried", name="c_otra_cara")
X(cut(140, "los romanos"), CR, "carras@golden", horda("carras", 6, 380, 1540, 630, 0, 220, 2), over=[polvo([(420, 820, 110), (1500, 820, 110), (960, 780, 90)])], cam=C("wide", "handheld"), gags=[snd(140, "terreno", "gallop:3", .5)], name="c_mismo_enemigo")
X(L1(140), CR, "carras@sunset", dead("l36", [(300, 780), (640, 900), (1000, 800), (1340, 930), (1640, 800), (860, 1010), (1480, 1020)], "carras") + [fc(K12("sg36", 1), 1160, 960, H12("carras", 960, 1.0), 96, "mourn", brow="sad")], over=[suelo(24, seed=21), humo(0, 8, (900, 1050), 60, (206, 190, 160))], cam=C("wide", "push"), gags=[snd(140, "desastres", "drums:2", .5)], name="c_desastre")
X(L1(141), CR, "carras@dawn", marching("l36", "carras", 440, 4, 3, 610, 1010, 740, 1180, 3, hmul=.9), cam=C("wide", "push"), top=[carta(5, "Carras, 53 a. C.", a0(141, .1), None)], gags=[("sfx", L0(141) + .2, "file:ting", .3)], name="c_53")
X(L1(142), CR, ("map", "or17"), over=[pls(*mp("or17", 39.03, 36.86), w(142, "Carras", dt=-.1)), ring(*mp("or17", 39.03, 36.86), 120, 74, w(142, "Carras", dt=0))], cam=C("full", "push", None, (.40, .50)), name="c_mapa")
X(cut(143, "se enfrenta"), CR, "carras@morning", [fc("craso", 960, 1030, H12("carras", 1030, 1.12), 84, "proud")], under=[mass("l36", 18, 3, "carras", 100, 1820, 580, 720, 90, "idle", k=.84)], cam=C("full", "push"), tags=[("Marco Licinio Craso", "triunviro, unos 61 años", wt(143, "Craso"))], name="c_craso")
X(L1(143), CR, "carras@golden", [jin(1, "carras", 1010, 1000, psi=74, arco=False, k=.80, who="surena", brow="focused")] + [cata(i, "carras", x, 880, None, None, p_, k=.78) for i, (x, p_) in enumerate(((420, 66), (1540, 112)))], under=[jin(i + 3, "carras", 240 + i * 290, 660, psi=70 + i * 8, arco=False, k=.9) for i in range(6)], cam=C("full", "push"), tags=[("Surena", "general parto", wt(143, "Surena") - .2)], name="c_surena")
CU(L1(144), 100, "plutarco", "scrib", 82, "tale", .88, brow="worried", name="c_plutarco")
def rompe17(pts):
    return clava(None, pts)
X(cut(145, "y atravesaban"), CR, "carras@storm", grp("l36", [(500, 1010), (960, 1035), (1420, 1010)], "carras", [74, 88, 104], "rguard", 2, k=1.10, brow="fear", wp="gladius"), over=[clava(None, [(560, 760, w(145, "flechas")), (1010, 720, w(145, "rompían", dt=0)), (1440, 800, w(145, "armaduras", dt=0)), (930, 860, w(145, "armaduras", dt=.3))])], cam=C("full", "handheld"), gags=[snd(145, "flechas", "arrows:3", .55), snd(145, "rompían", "poste:.5", .6), snd(145, "armaduras", "poste:.5", .6)], name="c_rompian")
def dura17b(at1, at2):
    """hard and soft: the same arrow goes through wood and through mail"""
    def f(pen, t, D):
        for x, s, at, col in ((560, "dura", at1, (206, 164, 108)), (1360, "blanda", at2, (150, 160, 172))):
            u = ease_out(prog(t, lo(at) - .5, lo(at))); q = t - lo(at) - .15
            if u <= 0: continue
            W_ = 56 if s == "dura" else 26; pen.poly([(x - W_, 260), (x + W_, 260), (x + W_, 820), (x - W_, 820)], fill=col, outline=OUT, w=7); [pen.line([(x - W_ + 8, 300 + i * 40), (x + W_ - 8, 306 + i * 40)], OUT, 3) for i in range(13)]; k = max(0, -q / .3); xx = x + 150 - 700 * k; (_arrow(pen, xx, 520, 1, 0, 330, 11) if q > -.3 else None); (star(pen, x, 520, 110, None, 5) if 0 < q < .14 else None); pen.text((x, 900), s, F("BOOKOSB.TTF", 72), fill=PAPER)
    return f
X(L1(145), CR, "parch", over=[dura17b(w(145, "dura"), w(145, "blanda"))], top=[src(*PLC, w(145, "blanda", dt=-.2), 1836, 100)], key="paper", cam=C("wide", None), gags=[snd(145, "dura", "poste:.5", .6, dt=.15), snd(145, "blanda", "poste:.5", .6, dt=.15)], name="c_dura_blanda")
X(cut(146, "así que"), CR, "carras@golden", [Prop3(x, g, H12("carras", g, 1.0), (lambda p_, s_: lambda rig, t: camel17(rig, t, p_, True, s_, True))(p, sd)) for x, g, p, sd in ((560, 960, 62, .1), (1080, 1000, 74, .5), (1540, 920, 100, .8))] + [fc(K12("par", 2), 820, 1030, H12("carras", 1030, 1.0), 82, "idle", wp=None)], cam=C("wide", "push"), top=[lab(660, 1000, "camellos cargados de flechas", w(146, "camellos", dt=-.1), 58, box=True), src(*PLC, w(146, "repuesto"))], name="c_camellos")
X(L1(146), CR, "carras@golden", [jin(i, "carras", x, 1000, psi=p_, k=.80, at=w(146, "arqueros", dt=i * .35)) for i, (x, p_) in enumerate(((470, 60), (1000, 84), (1500, 112)))], under=[Prop3(1240, 760, H12("carras", 760, .95), lambda rig, t: camel17(rig, t, 80, False, 0, True))], over=[nube(w(146, "arqueros"), Ab(L1(146)), 90, 12, (20, 280), dir=-1)], cam=C("full", "push"), gags=[snd(146, "arqueros", "arrows:3", .5)], name="c_sin_agotar")
_t = tes("carras", 960, 860, .86, cols=8, rows=6, psi=96, sh=("s36", "s36b"), low=1, pitch=20, seed=61, arrows=(110, a0(147), Ab(L1(147))))
X(L1(147), CR, "carras@storm", [_t], over=[lluvia(_t, 50, a0(147, -.5), Ab(L1(147)), .3), nube(a0(147), Ab(L1(147)), 160, 14, (10, 260))], cam=C("wide", "push"), gags=[snd(147, "lluvia", "arrows:6", .6, dt=-.3)], name="c_no_paraba")
hostx(L1(148), "shrug", .92, 84, brow="raised", mouth="talk", top=[lab(420, 300, "¿por qué falló?", w(148, "funcionó", dt=-.2), 60, RED_, box=True)], name="c_por_que")
CU(L1(149), CR, "surena", "carras@golden", 86, "refuse", .90, mouth="smirk", name="c_surena_no_solo")
X(cut(150, "jinetes"), CR, "carras@day", [cata(0, "carras", 960, 1010, None, None, 74, k=.88)], cam=C("wide", "push"), top=[bt(["CATAFRACTOS"], w(150, "catafractos", dt=-.1), 100, 960)], gags=[snd(150, "catafractos", "drums:1", .5)], name="c_catafractos")
X(cut(150, "armados con"), CR, "carras@day", [cata(1, "carras", 960, 1040, None, None, 66, k=1.0)], over=[lab(500, 330, "casco y máscara", w(150, "cabeza", dt=-.3), 50, box=True), lab(1360, 480, "armadura de escamas", w(150, "armadura", dt=-.1), 50, box=True), lab(500, 800, "caballo acorazado", w(150, "pies", dt=-.2), 50, box=True)], cam=C("wide", "push"), name="c_cata_armadura")
X(L1(150), CR, "carras@golden", [cata(i, "carras", x, 610 + i * 6, x1, 1020 - i * 12, 80, k=1.0, couch=True) for i, (x, x1) in enumerate(((560, 240), (820, 700), (1100, 1200), (1360, 1680)))], over=[polvo([(500, 860, 120), (1000, 880, 120), (1500, 860, 120)])], cam=C("wide", "handheld", "low"), top=[lab(960, 120, "lanzas de casi 4 metros", w(150, "lanzas", dt=-.1), 56, box=True)], gags=[snd(150, "armados", "gallop:3", .65)], name="c_lanzas")
CU(L1(151), CR, K12("l36", 6), "carras@storm", 88, "idle", .94, brow="fear", eyes="wide", mouth="o", wp=None, sh=None, name="c_dilema")
X(cut(152, "los catafractos"), CR, "carras@overcast", [tes("carras", 960, 860, .92, cols=9, rows=6, psi=84, sh=("s36", "s36b"), pitch=20, seed=62, gap=[0][0], arrows=(40, w(152, "flechas", dt=-1), w(152, "flechas", dt=.4)), low=[(w(152, "juntaban", dt=-.2), 0), (w(152, "juntaban", dt=.4), .5)])], cam=C("wide", "push"), top=[lab(960, 120, "si cierran filas…", w(152, "cerraban", dt=-.2), 60, box=True), src(*DIO40, w(152, "escudos"))], gags=[snd(152, "juntaban", "chop:1", .5)], name="c_cierran")
_t = tes("carras", 1010, 890, .86, cols=8, rows=5, psi=108, sh=("s36", "s36b"), pitch=20, seed=63, broken=[(w(152, "arrollaban", dt=-.5), 0), (w(152, "arrollaban", dt=.6), 1)])
X(L1(152), CR, "carras@storm", [_t] + [cata(i, "carras", x, 640, x1, 1000 - i * 26, p_, k=1.05, couch=True) for i, (x, x1, p_) in enumerate(((60, 640, 50), (300, 980, 56), (640, 1330, 60)))], over=[polvo([(700, 900, 130), (1100, 900, 130), (1400, 860, 100)])], cam=C("wide", "handheld"), gags=[snd(152, "catafractos", "gallop:2", .7), snd(152, "arrollaban", "poste:.6", .7), snd(152, "arrollaban", "crowd:2", .6), snd(152, "arrollaban", "swords:2", .5)], name="c_arrollan")
X(L1(153), CR, "carras@storm", [fc(K12("l36", i), x, g, H12("carras", g, 1.02), p_, "rguard", wp="gladius", brow="fear", fall_at=w(153, "expuestos", dt=.1 + .4 * i) if i in (1, 3) else None) for i, (x, g, p_) in enumerate(((330, 960, 70), (700, 1030, 80), (1060, 950, 92), (1400, 1030, 102), (1700, 950, 114)))], over=[bandada(w(153, "expuestos", dt=-.5), Ab(L1(153)), (260, 1740, 700, 1040), 26)], cam=C("wide", "handheld"), top=[lab(960, 120, "si abren filas…", w(153, "abrían", dt=-.2), 60, box=True)], gags=[snd(153, "expuestos", "arrows:3", .6, dt=-.3)], name="c_abren")
X(L1(154), CR, "parch", over=[dilema(a0(154, -.3), w(154, "tortuga", dt=0), w(154, "formación", dt=-.4), w(154, "abierta", dt=-.1))], key="paper", cam=C("wide", None), gags=[snd(154, "tortuga", "file:pop", .3), snd(154, "abierta", "file:pop", .3)], name="c_dilema_plano")
X(L1(155), CR, "carras@overcast", [fc("craso", 960, 1035, H12("carras", 1035, 1.16), 88, "mourn", brow="sad")], under=[mass("l36m", 14, 3, "carras", 200, 1720, 620, 780, 90, "idle", k=.84, march="sad")], cam=C("full", "push"), gags=[snd(155, "error", "drums:1", .5)], name="c_error")
X(L1(156), 100, "scrib", [tbl(960, 1035, 600, .95), fc("plutarco", 960, 1005, 590, 88, "write")], cam=C("full", "push"), top=[src(*PLC, w(156, "escena"))], name="c_escena")
X(cut(157, "salió"), CR, "carras@day", [Rider3("publio", 960, 1020, H12("carras", 1020, .80), 76, "stand", wp="gladius", coat="white", look="cam")], under=[mass("l36", 14, 2, "carras", 200, 1720, 640, 730, 90, "idle", k=.84)], cam=C("full", "push"), tags=[("Publio Craso", "hijo de Craso", wt(157, "Publio"))], name="c_publio")
X(L1(157), CR, "carras@day", [Rider3("publio", 960, 640, H12("carras", 640, 1.0), 84, "gallop", route=[(960, 640), (900, 1030)], hz=_hz("carras"), wp="gladius", coat="white", look="cam", brow="angry", mouth="shout")] + [Rider3(K12("cv36", i), x, 630, H12("carras", 630, .98), 84, "gallop", route=[(x, 630), (x1, 1000)], hz=_hz("carras"), wp="hasta", coat=COATS[i], look="cam", seed=i * .2) for i, (x, x1) in enumerate(((620, 260), (780, 580), (1130, 1260), (1290, 1640)))], over=[polvo([(500, 880, 120), (1400, 880, 120)])], cam=C("wide", "handheld", "low"), gags=[snd(157, "caballería", "gallop:3", .65), snd(157, "cohortes", "crowd:2", .5)], name="c_carga")
X(cut(158, "lo atrajeron"), CR, "carras@golden", [jin(i, "carras", x, 1010 - i * 10, x1, 640, k=1.0) for i, (x, x1) in enumerate(((620, 420), (1000, 960), (1380, 1540)))], over=[polvo([(600, 980, 110), (1000, 960, 110), (1400, 960, 110)])], cam=C("wide", "handheld"), top=[lab(960, 120, "fingen huir", w(158, "fingieron", dt=-.1), 60, box=True)], gags=[snd(158, "retirarse", "gallop:2.5", .6)], name="c_fingen")
def cerco17(at0, at1):
    """the lure and the ring, seen from above"""
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at0), lo(at0) + 1.4)); v = ease_io(prog(t, lo(at1) - .5, lo(at1) + .6)); pen.poly([(230, 440), (520, 440), (520, 700), (230, 700)], fill=(176, 48, 42), outline=OUT, w=6); pen.text((375, 770), "Craso", F("BOOKOSB.TTF", 52), fill=PAPER); x = lerp(560, 1330, u); [pen.line([(560 + i * 40, 570), (580 + i * 40, 570)], (176, 48, 42), 7) for i in range(int((x - 640) / 40))]
        for i in range(14): a = i / 14 * 6.283; d = lerp(1, 0, v); px, py = lerp(1330 + math.cos(a) * 270, x + 200 + (i % 5) * 46, d), lerp(570 + math.sin(a) * 270, 470 + (i // 5) * 90, d); pen.ellipse(px, py, 24, 24, fill=(72, 96, 140), outline=OUT, w=4); (pen.line([(px, py), (lerp(px, 1330, .35), lerp(py, 570, .35))], OUT, 5) if v > .9 else None)
        pen.poly([(x - 90, 500), (x + 90, 500), (x + 90, 640), (x - 90, 640)], fill=(206, 74, 62), outline=OUT, w=6); pen.text((x, 570), "Publio", F("BOOKOSB.TTF", 42), fill=(252, 240, 214))
    return f
X(L1(158), CR, "parch", over=[cerco17(w(158, "atrajeron", dt=-.2), w(158, "rodearon", dt=-.1))], key="paper", cam=C("wide", None), gags=[snd(158, "atrajeron", "gallop:2", .4), snd(158, "rodearon", "drums:1", .5)], name="c_cerco")
_CO = "colina17"
X(L1(159), CR, "colina17@golden", [tes(_CO, 960, 700, 1.05, cols=8, rows=5, psi=84, sh=("s36", "s36b"), low=.6, pitch=20, seed=64)], cam=C("wide", "push"), top=[lab(960, 120, "una colina de arena", w(159, "colina", dt=-.1), 56, box=True)], gags=[snd(159, "juntaron", "chop:1", .5)], name="c_colina")
_t = tes(_CO, 960, 700, 1.05, cols=8, rows=5, psi=96, sh=("s36", "s36b"), low=.6, pitch=20, seed=65, arrows=(60, a0(160), Ab(L1(160))))
X(L1(160), CR, "colina17@storm", [_t, jin(1, _CO, 300, 1010, psi=52, k=1.0), jin(2, _CO, 1620, 1010, psi=128, k=1.0)], over=[lluvia(_t, 26, a0(160), Ab(L1(160)), .3)], cam=C("wide", "push"), gags=[snd(160, "defensa", "arrows:4", .55), snd(160, "atrapados", "drums:1", .5)], name="c_atrapados")
X(L1(161), CR, "colina17@sunset", [fc("publio_h", 820, 1000, H12(_CO, 1000, 1.05), 76, "hurt", brow="pain"), fc("escudero", 1200, 1010, H12(_CO, 1010, 1.05), 112, "mourn", brow="sad")], cam=C("full", "push"), top=[src(*PLC, w(161, "escudero"))], gags=[snd(161, "matara", "drums:1.5", .5)], name="c_publio_herido")
X(L1(162), CR, "carras@bluehour", dead("l36", [(260, 820), (560, 930), (900, 820), (1250, 940), (1600, 820), (800, 1020)], "carras"), over=[suelo(26, seed=23), counter(960, 200, 0, 20000, w(162, "veinte", dt=-.2), w(162, "romanos", dt=-.1), 120, "≈ ", " muertos", box=True), counter(960, 400, 0, 10000, w(162, "diez", dt=-.2), w(162, "hechos", dt=0), 120, "≈ ", " prisioneros", box=True)], cam=C("wide", None), top=[src(*PLC, w(162, "prisioneros", dt=-.5))], gags=[snd(162, "veinte", "drums:2", .5)], name="c_bajas")
_t = tes("carras", 960, 860, .88, cols=8, rows=6, psi=78, sh=("s36", "s36b"), pitch=20, seed=66, arrows=(60, a0(163), Ab(L1(163))))
X(L1(163), CR, "carras@golden", [_t], over=[lluvia(_t, 24, a0(163), Ab(L1(163)), .4)], cam=C("wide", "push"), gags=[snd(163, "flechas", "arrows:2", .5, dt=-.5)], name="c_resistir")
X(L1(164), CR, "carras@storm", [cata(0, "carras", 640, 640, 420, 1020, 76, k=1.05), jin(1, "carras", 960, 630, 960, 1010, k=1.0), cata(1, "carras", 1280, 640, 1500, 1020, 104, k=1.05)], under=[jin(i + 2, "carras", 300 + i * 440, 600, psi=70 + i * 12, k=.85) for i in range(4)], over=[polvo([(420, 880, 120), (1500, 880, 120)])], cam=C("wide", "handheld", "low"), top=[lab(480, 1000, "arqueros", w(164, "arqueros", dt=-.1), 60, box=True), lab(860, 1000, "+", w(164, "jinetes", dt=-.2), 60, RED_, box=True), lab(1320, 1000, "jinetes pesados", w(164, "jinetes", dt=-.1), 60, box=True)], gags=[snd(164, "siempre", "gallop:4", .6)], name="c_combinar")

# ------------------------------------------------------------------ 165–187 los asedios
X(L1(165), 69, "cremona@golden", [Testudo(960, 940, 300, 7, 6, 84, sh=("s69f",), pitch=22, seed=71, adv=1)], under=wall("cremona", [-16, -11, 11, 16], "l69v", 90, "idle", 0), cam=C("wide", "push"), top=[carta(6, "Los asedios", w(165, "asedios", dt=-.5), None)], gags=[snd(165, "asedios", "file:ting", .3)], name="s_asedios")
_AQ = mp("it17", 14.35, 41.90)
X(cut(166, "los romanos atacaron"), -293, ("map", "it17"), over=[pls(*_AQ, w(166, "Italia", dt=0)), ring(*_AQ, 200, 120, w(166, "samnitas", dt=-.1))], cam=C("full", "push", None, (.55, .62)), top=[bt(["293 a. C."], w(166, "293", dt=-.1), 92, 930), src(*LIV10, w(166, "samnitas"))], name="s_mapa_aq")
X(L1(166), -293, "aquilonia@day", grp("l293", [(380, 1000), (760, 1030), (1160, 1030), (1540, 1000)], "aquilonia", [250, 262, 278, 290], "rguard", 0, k=.95, wp="gladius"), under=wall("aquilonia", [-12.6, -9.8, 9.8, 12.6], "sam", 90, "rspear", 0) + [mass("l293", 14, 2, "aquilonia", 160, 1760, 880, 930, 270, "idle", k=.7)], cam=C("wide", "push"), tags=[("Aquilonia", "ciudad de los samnitas", wt(166, "Aquilonia") - .1)], gags=[snd(166, "atacaron", "crowd:3", .45)], name="s_aquilonia")
X(L1(167), -293, "aquilonia@golden", [fc("escipion", 960, 1035, H12("aquilonia", 1035, 1.35), 84, "talk", brow="angry")], cam=C("full", "push"), name="s_comandante")
X(L1(168), -293, "campus@golden", grp("l293", [(330, 1000), (650, 1025), (960, 1035), (1270, 1025), (1590, 1000)], "campus", [74, 82, 90, 98, 106], "cheer", 0, k=1.05, mouth="shout", brow="angry"), under=[mass("l293", 14, 2, "campus", 200, 1720, 700, 800, 90, "cheer", k=.84)], cam=C("full", "handheld"), top=[bt(["¡NO!"], w(168, "no", dt=-.1), 150, 170, box=False)], gags=[snd(168, "gritaron", "crowd:2.5", .75)], name="s_no") if False else X(L1(168), -293, "sentino@golden", grp("l293", [(330, 1000), (650, 1025), (960, 1035), (1270, 1025), (1590, 1000)], "sentino", [74, 82, 90, 98, 106], "cheer", 0, k=1.05, mouth="shout", brow="angry"), under=[mass("l293", 14, 2, "sentino", 200, 1720, 640, 760, 90, "cheer", k=.84)], cam=C("full", "handheld"), top=[bt(["¡NO!"], w(168, "no", dt=-.1), 150, 170, box=False)], gags=[snd(168, "gritaron", "crowd:2.5", .75)], name="s_no")
X(cut(169, "y corrió"), -293, "aquilonia@golden", [fig("escipion", 960, 1035, H12("aquilonia", 1035, 1.3), 88, "tortuga", look="cam", low=0, up=[(w(169, "levantó", dt=-.1), 0), (w(169, "levantó", dt=.5), 1)], brow="angry", sh="s150")], cam=C("full", "push", "low"), gags=[snd(169, "escudo", "chop:.6", .5)], name="s_levanta")
X(L1(169), -293, "aquilonia@golden", [fig("escipion", 960, 1040, H12("aquilonia", 1040, 1.1), 270, "tortuga", look=None, carry="tortuga", atras=True, sh="s150", run=True, route=[(960, 1040), (960, 880)], hz=640)], under=wall("aquilonia", [-12.6, -9.8, 9.8, 12.6], "sam", 90, "rspear", 0), over=[bandada(w(169, "corrió", dt=-.3), Ab(L1(169)), (760, 1160, 880, 1030), 8)], cam=C("wide", "push"), gags=[snd(169, "corrió", "march:1.5", .5)], name="s_corre")
_t = Testudo(960, 1000, 235, 7, 5, 268, sh=("s150", "s150b"), pitch=18, seed=72, adv=1.6, route=((960, 1050, 300), (960, 900, 205), a0(170), Ab(L1(170) + .5)), arrows=(18, a0(170), Ab(L1(170))))
X(cut(170, "y entraron"), -293, "aquilonia@golden", [_t], under=wall("aquilonia", [-12.6, -9.8, 9.8, 12.6], "sam", 90, "rspear", 0), over=[bandada(a0(170), Ab(L1(170)), (700, 1220, 820, 960), 14, 5, (200, 1700), (330, 420), .7)], cam=C("wide", "push"), top=[src(*LIV10, w(170, "escudos"))], gags=[snd(170, "soldados", "march:2", .5), snd(170, "cubriéndose", "arrows:2", .5)], name="s_cubiertos")
X(L1(170), -293, "aquilonia_ab@golden", [fig(K12("l293", i), x, 1040, H12("aquilonia_ab", 1040, 1.0), 270, "idle", look=None, run=True, wp="gladius", route=[(x, 1040 - (i % 2) * 60), (x1, 865)], hz=640, seed=i * .27) for i, (x, x1) in enumerate(((560, 880), (780, 930), (1000, 980), (1220, 1020), (1420, 1060)))], over=[polvo([(960, 900, 90)])], cam=C("wide", "push"), gags=[snd(170, "entraron", "crowd:3", .6), snd(170, "entraron", "swords:2", .4)], name="s_entran")
X(L1(171), 105, "scrib", [tbl(960, 1035, 600, .95), fc("tacito", 960, 1005, 590, 88, "write")], cam=C("full", "push"), tags=[("Tácito", "historiador, h. 56 – 120", wt(171, "Tácito") - .3)], name="s_tacito")
X(L1(172), 69, "parch", [fc("cent69", 470, 930, 660, 72, "shout", wp="gladius"), fc("cent69v", 1450, 930, 660, 108, "shout", wp="gladius")], over=[lab(960, 540, "contra", w(172, "enfrentaron", dt=-.2), 64, RED_, box=True)], top=[bt(["69 d. C."], w(172, "69", dt=-.1), 100, 120)], key="paper", cam=C("wide", None), gags=[snd(172, "enfrentaron", "swords:2", .55)], name="s_69")
X(L1(173), 69, ("map", "it17"), over=[pls(*mp("it17", 10.02, 45.13), w(173, "Cremona", dt=-.1)), ring(*mp("it17", 10.02, 45.13), 150, 90, w(173, "Cremona", dt=0))], cam=C("full", "push", None, (.36, .30)), top=[src(*TAC, w(173, "ciudad"))], name="s_mapa_cr")
CRW = lambda s=0, act="idle", kind="l69v", xs=(-15, -11, 11, 15), **k: wall("cremona", list(xs), kind, 90, act, s, **k)
_t = Testudo(960, 1000, 235, 8, 6, 268, sh=("s69f",), pitch=20, seed=73, adv=1.4, route=((960, 1060, 270), (960, 940, 215), a0(174), Ab(L1(174) + .4)))
X(L1(174), 69, "cremona@golden", [_t], under=CRW(0, "rspear"), over=[bandada(a0(174, .4), Ab(L1(174)), (660, 1260, 800, 960), 10, 6, (200, 1700), (330, 420), .7)], cam=C("wide", "push"), gags=[snd(174, "avanzaron", "march:3", .55)], name="s_avanzan")
CU(L1(175), 105, "tacito", "scrib", 84, "tale", .88, name="s_cuenta")
_t = Testudo(960, 940, 225, 8, 6, 268, sh=("s69f",), pitch=22, seed=74, sag=[(w(176, "piedras", dt=.2), 0), (w(176, "enormes", dt=.4), 1)])
X(L1(176), 69, "cremona@storm", [_t], under=CRW(1, "piedron", xs=(-9.5, -6.5, 6.5, 9.5)), over=[rocas([(w(176, "piedras", dt=-.6 + i * .33), x0, 470, x1, y1, R) for i, (x0, x1, y1, R) in enumerate(((560, 780, 640, 56), (1350, 1140, 660, 62), (700, 960, 690, 52), (1230, 1010, 620, 66), (600, 860, 720, 50), (1300, 1180, 730, 58)))])], cam=C("wide", "handheld"), top=[lab(960, 1000, "piedras enormes", w(176, "piedras", dt=-.1), 56, box=True)], gags=[snd(176, "piedras", "poste:.5", .7), snd(176, "enormes", "poste:.5", .7), snd(176, "escudos", "poste:.5", .7), snd(176, "piedras", "rumble", .3)], name="s_piedras")
_t = Testudo(960, 960, 250, 7, 6, 268, sh=("s69f",), pitch=26, seed=75, holes=[(4, 2, w(177, "lanzas", dt=0), a0(177, 60)), (4, 4, w(177, "picas", dt=0), a0(177, 60)), (3, 3, w(177, "separar", dt=0), a0(177, 60)), (5, 3, w(177, "abrirla", dt=-.2), a0(177, 60))], sag=1)
def picas17(L):
    """long spears worked into the joints from above"""
    def f(pen, t, D):
        for i, (at, x0, y0, x1, y1) in enumerate(L):
            q = t - lo(at)
            if q < -.4: continue
            k = clamp17(1 + q / .4); j = .06 * math.sin(max(0, q) * 7 + i); a = lambda v: (lerp(x0, x1, v), lerp(y0, y1, v)); e = a(k * (.94 + j)); b_ = a(k * (.94 + j) - .95); pen.line([b_, e], OUT, 15); pen.line([b_, e], (170, 122, 74), 9); d = math.hypot(e[0] - b_[0], e[1] - b_[1]); ux, uy = (e[0] - b_[0]) / d, (e[1] - b_[1]) / d; pen.poly([(e[0] + ux * 40, e[1] + uy * 40), (e[0] - uy * 12, e[1] + ux * 12), (e[0] + uy * 12, e[1] - ux * 12)], fill=(196, 200, 208), outline=OUT, w=4)
    return f
X(L1(177), 69, "cremona@storm", [_t], under=CRW(2, "lanza_abajo", xs=(-9, -6.5, 6.5, 9)), over=[picas17([(w(177, "lanzas"), 545, 480, 850, 650), (w(177, "picas"), 1375, 480, 1070, 650), (w(177, "separar", dt=-.1), 385, 480, 950, 700), (w(177, "abrirla", dt=-.2), 1530, 480, 980, 640)])], cam=C("wide", "push", None, (.5, .62)), top=[lab(960, 1000, "lanzas por las juntas", w(177, "juntas", dt=-.4), 56, box=True), src(*TAC, w(177, "separar"))], gags=[snd(177, "lanzas", "swords:2", .5), snd(177, "picas", "poste:.4", .5), snd(177, "separar", "swords:3", .5)], name="s_picas")
_t = Testudo(960, 940, 235, 7, 6, 268, sh=("s69f",), pitch=22, seed=76, broken=[(a0(178, .2), 0), (w(178, "rompió", dt=.5), 1)])
X(L1(178), 69, "cremona@storm", [_t], under=CRW(3, "cheer", xs=(-9.5, -6.5, 6.5, 9.5)), over=[polvo([(700, 860, 120), (1200, 860, 120)])], cam=C("wide", "handheld"), gags=[snd(178, "rompió", "poste:.6", .75), snd(178, "rompió", "crowd:1.5", .6)], name="s_rompio")
_t = Testudo(960, 940, 235, 7, 6, 268, sh=("s69f",), pitch=22, seed=76, broken=[(a0(179, .3), 1), (w(179, "formar", dt=.1), 0)])
X(L1(179), 69, "cremona@golden", [_t], under=CRW(3, "rspear", xs=(-9.5, -6.5, 6.5, 9.5)), cam=C("wide", "push"), gags=[snd(179, "formar", "chop:1.5", .6), snd(179, "volvieron", "tuba:1", .4)], name="s_reforman")
_t = Testudo(960, 940, 235, 7, 5, 268, sh=("s69f",), pitch=20, seed=77)
X(L1(180), 69, "cremona@golden", [_t] + [sube(_t, K12("l69", 1 + i * 2), l, 1.8, .1, w(180, "subieron", dt=-.4 + i * .5), wp="gladius", seed=i * .3) for i, l in enumerate((-.7, .05, .75))], under=CRW(4, "slash", xs=(-10, -7, 7, 10)), cam=C("wide", "push"), top=[lab(960, 1000, "sobre los hombros de sus compañeros", w(180, "hombros", dt=-.2), 52, box=True)], gags=[snd(180, "subieron", "crowd:3", .6), snd(180, "muro", "swords:2", .55)], name="s_hombros")
_ME = Testudo(1200, 1000, 215, 7, 4, 268, sh=("s69f",), pitch=20, seed=78, broken=[(w(181, "cayera", dt=.35), 0), (w(181, "cayera", dt=.9), .9)])
X(L1(181), 69, "cremona@storm", [_ME], under=CRW(5, "empuja", xs=(5.0, 6.6)) + CRW(7, "shout", xs=(-11, -8, 13)), over=[cae17(w(181, "cayera", dt=-1.1), 1310, 500, 1190, 930, 300, 0)], cam=C("wide", "handheld"), top=[lab(560, 1000, "su propia máquina de guerra", w(181, "máquinas", dt=-.2), 52, box=True)], gags=[snd(181, "empujar", "rumble", .5), snd(181, "cayera", "poste:.7", .8, dt=.3), snd(181, "cayera", "crowd:2", .6, dt=.3)], name="s_maquina")
X(L1(182), 69, "cremona@storm", [Fig(K12("l69", i), x, g, H12("cremona", g, .95), 40 + i * 70, "idle", fall_at=-9, wp=None) for i, (x, g) in enumerate(((1060, 960), (1420, 990), (1560, 930)))], under=CRW(5, "refuse", xs=(-11, -8, 13), brow="fear"), over=[cae17(a0(182, -.9), 1310, 500, 1250, 950, 300, 16), polvo([(1250, 940, 170), (1100, 940, 130)])], cam=C("wide", "handheld"), top=[lab(560, 1000, "cae parte del parapeto", w(182, "parapeto", dt=-.4), 52, box=True)], gags=[snd(182, "Aplastó", "poste:.7", .7), snd(182, "arrastró", "rumble", .6), snd(182, "parapeto", "chop:1.5", .6)], name="s_parapeto")
X(cut(183, "y el campamento"), 69, "cremona_r@golden", [fig("volusio", 960, 1000, H12("cremona_r", 1000, 1.0), 270, "slash", look=200, wp="gladius", per=.7)] + [fig(K12("l69", i), x, 1050, H12("cremona_r", 1050, 1.0), 270, "idle", look=None, run=True, wp="gladius", route=[(x, 1050), (x1, 850)], hz=620, seed=i * .3) for i, (x, x1) in enumerate(((520, 850), (760, 900), (1200, 1000), (1420, 1040)))], over=[polvo([(960, 860, 120)])], cam=C("wide", "handheld"), top=[lab(960, 120, "la legión III rompe la puerta", w(183, "legión", dt=-.1), 56, box=True), src(*TAC, w(183, "puertas"))], gags=[snd(183, "rompió", "chop:1", .7), snd(183, "rompió", "poste:.6", .7), snd(183, "puertas", "crowd:2", .6)], name="s_puerta")
X(L1(183), 69, "cremona_r@sunset", [fc("volusio", 960, 1030, H12("cremona_r", 1030, 1.15), 86, "cheer", wp="gladius", mouth="shout")] + grp("l69", [(470, 1000), (1450, 1000)], "cremona_r", [72, 108], "cheer", 1, k=1.05, mouth="shout"), over=[fire([(300, 760, 90), (1640, 760, 90)]) if False else humo(0, 6, (300, 760), 110, (96, 84, 80))], cam=C("full", "push"), tags=[("Gayo Volusio", "legión III, el primero en entrar (Tácito)", wt(183, "campamento"))], gags=[snd(183, "cayó", "crowd:2.5", .65)], name="s_cayo")
hostx(L1(184), "talk", .84, 84, name="s_host_debil")
X(L1(185), 69, "sentino@day", [Testudo(960, 900, 270, 7, 6, 78, sh=("s69f",), pitch=20, seed=79, adv=.5)], cam=C("wide", "push"), top=[lab(960, 120, "1. lenta", w(185, "lenta", dt=-.2), 70, box=True)], gags=[snd(185, "lenta", "march:1.2", .45, dt=-.6)], name="s_lenta")
X(L1(186), 69, "sentino@golden", [fc(K12("l69", i), 960 + (i - 3) * 150, 1010 + (i % 2) * 20, H12("sentino", 1010, 1.1), 88, "tortuga", low=0, up=(1, 0, 1, 0, 1, 0, 1)[i], brow="worried", mouth="grit") for i in range(7)], under=[mass("l69", 12, 3, "sentino", 440, 1480, 780, 930, 90, "tortuga", k=.9, jit=.04, low=0, up=1)], cam=C("full", "push"), top=[lab(960, 120, "2. sin espacio para luchar", w(186, "cuerpo", dt=-.2), 60, box=True)], gags=[snd(186, "apretados", "chop:1", .4)], name="s_apretados")
_t = Testudo(960, 940, 260, 7, 6, 88, sh=("s69f",), pitch=24, seed=80, broken=[(w(187, "romperse", dt=-.3), 0), (w(187, "romperse", dt=.5), 1)], sag=[(w(187, "pesados"), 0), (w(187, "arriba"), 1)])
X(L1(187), 69, "sentino@storm", [_t], over=[rocas([(w(187, k_, dt=d_), x0, -80, x1, y1, R) for k_, d_, x0, x1, y1, R in (("objetos", 0, 700, 800, 560, 70), ("pesados", -.1, 1300, 1140, 600, 80), ("arriba", -.4, 1000, 960, 520, 74), ("romperse", -.5, 860, 900, 640, 90))])], cam=C("wide", "handheld"), top=[lab(960, 1000, "3. vulnerable desde arriba", w(187, "arriba", dt=-.4), 60, box=True)], gags=[snd(187, "objetos", "poste:.6", .7, dt=.5), snd(187, "pesados", "poste:.6", .7, dt=.4), snd(187, "romperse", "poste:.7", .75), snd(187, "romperse", "crowd:1.5", .5)], name="s_romperse")


# ------------------------------------------------------------------ 188–200 después de Roma
X(L1(188), NOW, "parch", [Testudo(560, 860, 200, 6, 5, 74, sh=("s36", "s36b"), pitch=24, seed=81), Testudo(1400, 860, 200, 6, 5, 106, sh=("riot",), pitch=24, seed=82, t_in=w(188, "desapareció", dt=-.1))], over=[lab(560, 940, "Roma", a0(188, .2), 56, box=True), lab(1400, 940, "hoy", w(188, "desapareció", dt=0), 56, box=True)], top=[carta(7, "Después de Roma", a0(188, .4), None, y=130)], key="paper", cam=C("wide", None), gags=[("sfx", L0(188) + .4, "file:ting", .3)], name="d_no_desaparecio")
hostx(L1(189), "refuse", .88, 84, mouth="talk", brow="raised", name="d_host_no_exclusivo")
X(cut(190, "en la batalla"), -10, "scrib", [tbl(960, 1035, 600, .95), fc("livio", 960, 1005, 590, 84, "write")], cam=C("full", "push"), top=[bt(["295 a. C."], w(190, "295", dt=-.1), 92, 150), src(*LIVS, w(190, "295"))], name="d_livio")
X(cut(190, "fueron los galos"), -295, ("map", "it17"), over=[pls(*mp("it17", 12.85, 43.42), w(190, "Sentino", dt=-.1)), ring(*mp("it17", 12.85, 43.42), 130, 80, w(190, "Sentino", dt=0))], cam=C("full", "push", None, (.50, .52)), name="d_mapa_sentino")
X(cut(190, "quienes"), -295, "sentino@golden", [fc("jefe_g", 960, 1035, H12("sentino", 1035, 1.12), 84, "shout", brow="angry")], under=[mass("gal", 14, 3, "sentino", 160, 1760, 620, 780, 90, "cheer", k=.86)], cam=C("full", "push"), tags=[("Guerreros galos", "Sentino, 295 a. C.", wt(190, "galos"))], gags=[snd(190, "galos", "crowd:3", .6)], name="d_galos")
_t = tes("sentino", 960, 880, .95, cols=8, rows=6, psi=76, sh=("g1", "g2", "g3"), pitch=20, seed=83, arrows=None, low=[(w(190, "cubrieron", dt=-.2), 0), (w(190, "cubrieron", dt=.4), .5)])
X(L1(190), -295, "sentino@golden", [_t], over=[volley14([(w(190, "escudos", dt=i * .16), -100 + i * 90, 260 + (i % 3) * 40, 640 + i * 90, 640 + (i % 3) * 60, .8, "pilum") for i in range(8)])], cam=C("wide", "push"), top=[lab(960, 120, "una tortuga gala", w(190, "tortuga", dt=-.2), 58, box=True)], gags=[snd(190, "cubrieron", "chop:1", .5), snd(190, "escudos", "arrows:2", .5)], name="d_tortuga_gala")
X(L1(191), -36, "parch", [fc(K12("l36", 1), 420, 930, 560, 74, "idle", sh="s36", wp=None), fc(K12("gal", 0), 960, 930, 560, 90, "idle", wp=None), fc(K12("l169", 0), 1500, 930, 560, 106, "idle", wp=None)], key="paper", cam=C("wide", "push"), name="d_cualquiera") if False else CU(L1(191), -295, K12("gal", 3), "sentino@day", 86, "proud", .84, mouth="smirk", wp=None, name="d_cualquiera")
_t = tes("sentino", 960, 870, .92, cols=11, rows=7, psi=82, sh=("s69f",), pitch=20, seed=84, adv=1, arrows=(50, a0(192), Ab(L1(192))))
X(L1(192), 69, "sentino@storm", [_t], over=[lluvia(_t, 34, w(192, "lluvia", dt=-1.2), Ab(L1(192)), .4)], cam=C("wide", "push"), top=[lab(420, 120, "cientos de hombres", w(192, "cientos", dt=-.1), 50, box=True), lab(960, 120, "durante horas", w(192, "horas", dt=-.2), 50, box=True), lab(1480, 120, "bajo los proyectiles", w(192, "lluvia", dt=-.1), 50, box=True)], gags=[snd(192, "hacerla", "march:2", .5), snd(192, "lluvia", "arrows:3", .55)], name="d_dificil")
X(L1(193), 100, "campus@golden", marching("l69", "campus", world12.CAM12["campus"][0], 4, 3, 660, 1010, 720, 1200, 0, hmul=.95), cam=C("wide", "push"), gags=[snd(193, "legiones", "march:3", .5, dt=-1.2)], name="d_legiones")
X(cut(194, "y tuvo"), 620, "estepa17@golden", [tes("estepa17", 960, 880, .95, cols=9, rows=5, psi=80, sh=("biz", "biz2"), pitch=20, seed=85)], cam=C("wide", "push"), top=[bt(["foulkon"], w(194, "foulkon", dt=-.15), 120, 150)], gags=[snd(194, "foulkon", "file:ting", .35)], name="d_foulkon")
X(L1(194), 620, "estepa17@golden", [tes("estepa17", 1240, 900, .86, cols=7, rows=5, psi=118, sh=("biz", "biz2"), pitch=18, seed=86), jin(0, "estepa17", 60, 660, 560, 1010, 55, True, 1.0, who=K12("per", 0)), jin(2, "estepa17", 420, 640, 820, 940, 60, True, .95, who=K12("per", 1))], over=[polvo([(400, 860, 110), (700, 860, 100)])], cam=C("wide", "handheld"), top=[lab(960, 120, "contra los enemigos de Oriente", w(194, "enemigos", dt=-.2), 54, box=True)], gags=[snd(194, "guerras", "gallop:3", .55), snd(194, "enemigos", "arrows:2", .5)], name="d_oriente")
X(L1(195), 801, "barna801@storm", [Testudo(960, 1000, 215, 7, 5, 268, sh=("franco", "franco2"), pitch=20, seed=87, adv=1)], under=wall("barna801", [-10, -5, 5, 10], "and", 90, "piedron", 0), over=[rocas([(a0(195, .3 + i * .6), 700 + i * 170, 420, 760 + i * 130, 760, 46) for i in range(4)])], cam=C("wide", "push"), gags=[snd(195, "asedios", "poste:.6", .6)], name="d_edad_media")
X(cut(196, "el asedio"), NOW, "parch", over=[cover(960, 540, ["Barcelona"], "en los asedios medievales", "800 – 801", a0(196, .1), 0, 1.0)], key="paper", cam=C("wide", "push"), name="d_cerca") if False else hostx(cut(196, "el asedio"), "talk", .90, 86, brow="raised", name="d_cerca")
X(cut(196, "cuando"), 801, ("map", "ca17"), over=[pls(*mp("ca17", 2.17, 41.39), w(196, "Barcelona", dt=-.1)), ring(*mp("ca17", 2.17, 41.39), 140, 86, w(196, "Barcelona", dt=0))], cam=C("full", "push", None, (.53, .70)), top=[bt(["800 – 801"], w(196, "800", dt=-.1), 92, 150)], name="d_barcelona")
X(cut(196, "entonces"), 801, "barna801@day", grp("fra", [(420, 1000), (1500, 1000)], "barna801", [252, 288], "rguard", 0, k=1.0) + [Testudo(960, 1000, 215, 6, 5, 268, sh=("franco", "franco2"), pitch=20, seed=88, adv=1)], under=wall("barna801", [-10, -5, 5, 10], "and", 90, "rspear", 0), cam=C("wide", "push"), tags=[("Los francos", "ejército de Carlomagno", wt(196, "francos"))], gags=[snd(196, "sitiaron", "crowd:3", .5)], name="d_francos")
X(L1(196), 801, "barna801@golden", [fc("sadun", 960, 1035, H12("barna801", 1035, 1.2), 86, "talk", brow="focused")] + grp("and", [(440, 1005), (1480, 1005)], "barna801", [72, 108], "idle", 1, k=1.1), cam=C("full", "push"), name="d_musulmana")
X(L1(197), NOW, "patio17@day", [tes("patio17", 960, 900, .9, cols=6, rows=4, psi=84, sh=("riot",), pitch=20, seed=89)], cam=C("wide", "push"), name="d_hoy")
_u = [mass("pol", 9, 3, "patio17", 400, 1520, 820, 950, 88, "tortuga", k=.95, jit=.04, low=0, up=[(w(198, "juntan", dt=-.2), 0), (w(198, "juntan", dt=.5), 1)])] if False else []
X(cut(198, "que"), NOW, "patio17@overcast", [fc(K12("pol", i), 960 + (i - 2.5) * 210, 1025, H12("patio17", 1025, 1.05), 88, "tortuga", low=0, up=0, seed=0) for i in range(6)], under=[mass("pol", 10, 2, "patio17", 360, 1560, 820, 900, 90, "idle", k=.9)], cam=C("full", "push"), tags=[("Unidad antidisturbios", "en nuestros días", wt(198, "antidisturbios"))], name="d_antidisturbios")
X(cut(198, "exactamente"), NOW, "patio17@overcast", [fc(K12("pol", i), 960 + (i - 2.5) * 210, 1025, H12("patio17", 1025, 1.05), 88, "tortuga", low=0, up=[(w(198, "juntan", dt=-.2), 0), (w(198, "juntan", dt=.4), 1)], seed=0) for i in range(6)], under=[mass("pol", 10, 2, "patio17", 360, 1560, 860, 930, 90, "tortuga", k=.92, low=0, up=1)], cam=C("full", "push", "low"), gags=[snd(198, "juntan", "chop:1", .5)], name="d_sobre_cabeza")
X(L1(198), NOW, "parch", [fc(K12("pol", 1), 560, 940, 640, 76, "tortuga", low=0, up=1), fc("host", 9000, 940, 10, 90, "idle"), ][:1], over=[], key="paper", cam=C("wide", None), name="d_como_legion") if False else X(L1(198), NOW, "parch", [Testudo(590, 880, 210, 5, 5, 74, sh=("riot",), pitch=24, seed=90), Testudo(1320, 880, 210, 5, 5, 106, sh=("s69f",), pitch=24, seed=90)], over=[lab(930, 560, "=", w(198, "exactamente", dt=0), 130, RED_)], key="paper", cam=C("wide", "push"), name="d_como_legion")
_t = tes("kiev14", 960, 900, .92, cols=7, rows=5, psi=84, sh=("riot",), pitch=18, seed=91)
X(L1(199), 2014, "kiev14@bluehour", [_t, fc(K12("man", 0), 390, 1010, H12("kiev14", 1010, .95), 50, "shout"), fc(K12("man", 1), 1540, 1010, H12("kiev14", 1010, .95), 128, "shout")], over=[humo(0, 9, (420, 700), 120, (96, 96, 104)), humo(0, 9, (1500, 700), 120, (96, 96, 104)), snowfx(60) if False else (lambda pen, t, D: None)], cam=C("wide", "push"), tags=[("Kiev", "2014", wt(199, "Kiev"))], gags=[snd(199, "protestas", "crowd:4", .5)], name="d_kiev")
X(cut(200, "pero"), -36, "carras@golden", [fc(K12("l36", 5), 960, 1030, H12("carras", 1030, 1.18), 84, "tortuga", low=0, up=0)], cam=C("wide", "push"), top=[lab(960, 120, "un escudo protege a un hombre", w(200, "protege", dt=-.3), 56, box=True)], name="d_un_escudo")
X(L1(200), -36, "carras@golden", [tes("carras", 960, 860, .92, cols=10, rows=7, psi=80, sh=("s36", "s36b"), pitch=22, seed=92)], cam=C("wide", "pull"), top=[bt(["juntos protegen a todos"], w(200, "juntos", dt=-.1), 84, 140)], gags=[snd(200, "juntos", "drums:2", .55)], name="d_todos")

# ------------------------------------------------------------------ 201–212 respuesta y despedida
hostx(L1(201), "talk", .86, 84, brow="raised", name="f_entonces")
X(L1(202), NOW, "parch", [Esc("dura", 520, 560, 640, None, 80, turn=10)], over=[capas([a0(202, -9), a0(202, -8), w(202, "madera", dt=-.2)], w(202, "tela", dt=-.2), w(202, "cuero", dt=-.2), x=1330, y=950, dz=84)], top=[lab(960, 110, "1. un buen escudo", w(202, "escudo", dt=-.2), 62, box=True)], key="paper", cam=C("wide", None), gags=[snd(202, "madera", "file:pop", .3), snd(202, "tela", "file:pop", .3), snd(202, "cuero", "file:pop", .3)], name="f_escudo")
_t = tes("carras", 960, 870, .92, cols=8, rows=7, psi=100, sh=("s36", "s36b"), pitch=28, seed=93)
X(L1(203), -36, "carras@day", [_t], cam=C("wide", "push"), top=[lab(960, 110, "2. una formación sin huecos", w(203, "formación", dt=-.2), 62, box=True)], gags=[snd(203, "cubría", "chop:1.5", .45)], name="f_sin_huecos")
X(cut(204, "confiando"), -36, "carras@storm", grp("l36", [(960 + (i - 2.5) * 205, 1025) for i in range(6)], "carras", 88, "tortuga", 4, k=1.12, low=0, up=1, brow="focused"), under=[mass("l36", 11, 3, "carras", 330, 1590, 800, 950, 88, "tortuga", k=.9, jit=.05, low=0, up=1)], over=[bandada(w(204, "quedarse"), Ab(L1(204)), (260, 1660, 480, 580), 14)], cam=C("full", "push"), top=[lab(960, 110, "3. la disciplina", w(204, "disciplina", dt=-.2), 62, box=True)], gags=[snd(204, "lluvia", "arrows:3", .55)], name="f_disciplina")
two(L1(204), -36, "carras@storm", (K12("l36", 2), "tortuga", dict(low=0, up=1, brow="focused")), (K12("l36", 5), "tortuga", dict(low=0, up=1, brow="focused", mouth="smirk")), name="f_companero")
CU(L1(205), -36, "cent36", "carras@overcast", 88, "refuse", .90, wp=None, brow="sad", name="f_no_invencible")
_t = tes("carras", 1010, 890, .86, cols=8, rows=5, psi=108, sh=("s36", "s36b"), pitch=20, seed=94, broken=[(w(206, "rompió", dt=-.4), 0), (w(206, "rompió", dt=.4), 1)])
X(cut(206, "y en Cremona"), CR, "carras@storm", [_t] + [cata(i, "carras", x, 640, x1, 1000 - i * 26, p_, k=1.05, couch=True) for i, (x, x1, p_) in enumerate(((60, 640, 50), (300, 980, 56)))], over=[polvo([(700, 900, 130), (1100, 900, 130)])], cam=C("wide", "handheld"), gags=[snd(206, "Carras", "gallop:1.6", .6), snd(206, "rompió", "poste:.6", .7)], name="f_carras")
_t = Testudo(960, 940, 225, 8, 6, 268, sh=("s69f",), pitch=22, seed=95, broken=[(w(206, "golpe", dt=0), 0), (w(206, "piedra", dt=.4), 1)], sag=1)
X(L1(206), 69, "cremona@storm", [_t], under=wall("cremona", [-9.5, -6.5, 6.5, 9.5], "l69v", 90, "piedron", 1), over=[rocas([(w(206, "desmontaron", dt=-.4 + i * .3), x0, 470, x1, y1, R) for i, (x0, x1, y1, R) in enumerate(((560, 780, 640, 60), (1350, 1140, 660, 66), (700, 960, 690, 56), (1230, 1010, 620, 70)))])], cam=C("wide", "handheld"), gags=[snd(206, "desmontaron", "poste:.6", .7), snd(206, "golpe", "poste:.6", .7), snd(206, "piedra", "poste:.6", .7)], name="f_cremona")
_t = tes(SR, 960, 860, .90, cols=9, rows=7, psi=78, pitch=20, seed=96, adv=1, arrows=(50, 0, 0))
X(cut(207, "podía"), AN, "sierra36@dawn", [_t], cam=C("wide", "push"), gags=[snd(207, "siglos", "march:3", .5)], name="f_siglos")
X(L1(207), AN, "sierra36@golden", grp("l36", [(340, 1000), (650, 1025), (960, 1035), (1270, 1025), (1580, 1000)], SR, [74, 82, 90, 98, 106], "cheer", 0, k=1.05, mouth="smile"), under=[mass("l36", 16, 3, SR, 160, 1760, 620, 780, 90, "cheer", k=.86)], cam=C("full", "push"), gags=[snd(207, "sobrevivir", "crowd:3", .55)], name="f_sobrevivir")
hostx(cut(208, "preferirías"), "point", .88, 84, say=True, brow="raised", name="f_pregunta")
X(cut(208, "o dentro"), AN, "sierra36@day", grp("l36", [(960 + (i - 2.5) * 205, 1025) for i in range(6)], SR, 88, "tortuga", 1, k=1.10, low=[(w(208, "primera", dt=0), 0), (w(208, "delante", dt=0), .9)], up=0, seed=0), under=[mass("l36", 11, 2, SR, 330, 1590, 840, 930, 88, "tortuga", k=.9, jit=.05, low=0, up=1)], cam=C("full", "push"), top=[lab(960, 120, "¿la primera fila?", w(208, "primera", dt=-.2), 64, box=True)], gags=[snd(208, "primera", "file:pop", .3)], name="f_primera_fila")
X(L1(208), AN, "sierra36@day", grp("l36", [(520, 1010), (960, 1035), (1400, 1010)], SR, [76, 90, 104], "tortuga", 7, k=1.2, low=0, up=1), under=[mass("l36", 10, 3, SR, 330, 1590, 780, 940, 88, "tortuga", k=.92, jit=.05, low=0, up=1)], over=[tapa(y=170)], cam=C("full", "push"), top=[lab(960, 960, "¿o sosteniendo el techo?", w(208, "techo", dt=-.6), 64, box=True)], gags=[snd(208, "techo", "file:pop", .3)], name="f_techo")
hostx(L1(209), "wave", .84, 84, mouth="smile", name="f_comentarios")
X(L1(210), NOW, "parch", over=[cartel17(960, 480, "LEGIONARIO", "en cuatro meses", w(210, "otro", dt=-.1)), lambda pen, t, D: None], top=[lab(960, 1000, "vídeo: de campesino a legionario", w(210, "campesino", dt=-.1), 52, box=True)], key="paper", cam=C("wide", None), name="f_otro_video") if False else X(L1(210), 100, "parch", [fc(K12("civr", 2), 700, 800, 470, 78, "idle", t_in=w(210, "campesino", dt=-.15), wp=None), fc(K12("l69", 0), 1220, 800, 470, 98, "idle", t_in=w(210, "legionario", dt=-.15), wp="pilum")], under=[cartel17(960, 500, "LEGIONARIO", "en cuatro meses", w(210, "otro", dt=-.1))], over=[rt([(850, 620), (960, 600), (1070, 620)], w(210, "legionario", dt=-.3), .4)], key="paper", cam=C("wide", None), gags=[snd(210, "campesino", "file:pop", .3), snd(210, "legionario", "file:pop", .3)], name="f_otro_video")
X(L1(211), NOW, "estudio17", [fc("host", 700, 1035, 610, 78, "wave", mouth="smile"), fc("amiga", 1160, 1035, 580, 96, "wave", mouth="smile"), fc("amigo", 1540, 1035, 600, 110, "wave", mouth="smile")], cam=C("full", "push"), key="interior", top=[bt(["¡Suscríbete!"], w(211, "Suscríbete", dt=-.1), 84, 960)], gags=[snd(211, "Suscríbete", "file:ting", .35)], name="f_suscribete")
_t = tes(SR, 960, 850, .82, cols=9, rows=7, psi=84, pitch=20, seed=97, adv=1)
X(TOTAL_VO + 1.6, AN, "sierra36@sunset", [_t], cam=C("wide", "pull"), top=[bt(["HISPANIA COTIDIANA"], a0(212, .5), 92, 960)], gags=[("sfx", L0(212), "march:2.4", .35)], name="f_fin")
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
    sheet.save(os.path.join(HERE, "qc", f"ep17_{part}.jpg"), quality=86)


def mux():
    import audio17
    lst = os.path.join(BUILD, "segs_all.txt")
    with open(lst, "w") as f:
        for s in SC: f.write(f"file '{s['id']}.mp4'\n")
    wav = os.path.join(BUILD, "mix_all.wav"); audio17.build(wav, SC, TOTAL)
    out = os.path.join(EP, "11_EXPORT", "EP017_la_tortuga_romana_v01.mp4"); tmp = out + ".tmp.mp4"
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
