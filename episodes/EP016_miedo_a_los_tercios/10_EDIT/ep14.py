# -*- coding: utf-8 -*-
"""EP014 «Campamento romano de noche» — shot table, QC stills, render and mux (v5 system: 1525 wardrobe + armour (ren), warhorses and
riders (horse), gunpowder acts (actions3: arquebus cycle, pikes, sappers, cannon), Pavía/Mirabello/Madrid/Bidasoa plates
(world25), real-geography maps (geomap), chapter cards and name tags).
    python ep14.py list
    python ep14.py stills P0 | all            -> qc/ep9_<part>.jpg (3 frames per shot)
    python ep14.py render [--jobs N] [--part P0] [--force]
    python ep14.py mux                        -> 11_EXPORT/EP014_campamento_romano_v01.mp4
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


# =================================================================== EP014 «Campamento romano de noche» — every cut on a word of the voice
NOW = 2026; GA = -54; JO = 70; PO = -150; GE = 15; VE = 390
def mp(m, lon, lat): b = {"galia14": (0.547, 48.9, 8.053, 51.6), "germania14": (3.606, 50.6, 11.394, 53.3), "imperio14": (-15.91, 34.0, 37.91, 55.5)}[m]; return ((lon - b[0]) / (b[2] - b[0]) * W, (b[3] - lat) / (b[3] - b[1]) * H)
CIC = mp("galia14", 4.55, 50.42); CES = mp("galia14", 2.30, 49.89); SAB = mp("galia14", 5.46, 50.78)
def CAE(c): return ("César, «Guerra de las Galias»", f"libro V, {c} · siglo I a. C.")
def POL(c): return ("Polibio, «Historias»", f"libro VI, {c} · siglo II a. C.")
JOS = ("Flavio Josefo, «La guerra de los judíos»", "libro III, 5 · siglo I d. C."); VEG = ("Vegecio, «Compendio de técnica militar»", "libro III, 8 · siglos IV–V d. C.")
def TAC(c): return ("Tácito, «Anales»", f"libro I, {c} · siglo II d. C.")
def tbl(x, g, h, w_=.8, c=(140, 98, 62)): return Prop3(x, g, h, lambda rig, t: (act3.slab(rig, V3(0, .40, 0), w_, .04, .42, c, bias=.3), [rig.rod(V3(a * w_ * .42, 0, b), V3(a * w_ * .42, .4, b), .02, (110, 74, 48)) for a in (1, -1) for b in (-.14, .14)]))
def sfx(t, n, v=.4): return ("sfx", t, n, v)
OS = {"each": [0, .35, .7, 1.05, .2, .55]}

# =================================================================== 1–13  la noche de los nervios
X(cut(1, "en tierras"), GA, "inv_gal@overcast", [fig(K12("ner", 1), 640, 1020, 430, 66, "look_far", wp=None, sh=None), fig(K12("ner", 0), 1180, 1030, 440, 108, "idle", look=[(0, 150), (1.1, 60)])], over=[snowfx()], stamps=[(["invierno del 54 a. C."], wt(1, "Invierno"), 960, 130, 58)], cam=C("wide", "push"), gags=[sfx(0.0, "wind:4", .35)], name="g_invierno")
X(L1(1), GA, ("map", "galia14"), over=[pls(*mp("galia14", 3.9, 50.6), w(1, "Bélgica", dt=-.3))], cam=C("medium", "push", None, (.46, .36)), top=[lab(960, 960, "la actual Bélgica", w(1, "Bélgica", dt=-.2), 54, box=True)], name="g_belgica")
X(L1(2), GA, "ext_a@night", under=[torches([(at3("ext_a", x, RH + 1.9, 1.6)[0], at3("ext_a", x, RH + 1.9, 1.6)[1], 9) for x in (-12, -3, 3, 12)])], over=[snowfx(70)], cam=C("wide", "push"), gags=[sfx(L0(2), "night:3", .2)], name="g_noche")
X(cut(3, "en el que"), GA, "ext_a@bluehour", grp("ner", [(430, 1030), (900, 1040), (1440, 1030)], "ext_a", [292, 272, 250], "shout", 0, k=1.05), under=[mass("ner", 20, 5, "ext_a", -40, 1960, 800, 960, 270, "idle", k=.62), torches([(120 + i * 190, 730 + (i * 37 % 60), 10) for i in range(10)])], cam=C("wide", "push"), gags=[sfx(wt(3, "guerreros"), "crowd:1", .35)], name="g_miles")
X(L1(3), GA, "solo14@night", over=[ringfires(), ringfires(R=128, n=60, seed=7)], cam=C("wide", "push"), top=[lab(960, 985, "una sola legión", w(3, "una sola", dt=-.1), 58, box=True)], name="g_rodean")
X(L1(4), GA, "bosque14@bluehour", rush("ner", 5, "bosque14", 620, 1300, 640, 1030, start=3, k=.95, seed=6), over=[torches([(700, 520, 12), (1230, 530, 12)])], cam=C("wide", "handheld", "low"), gags=[sfx(L0(4), "crowd:2", .4)], name="g_llegan")
X(cut(5, "lejos"), GA, "adarve14@bluehour", [fig(K12("leg54c", 1), 620, 1030, 520, 290, "idle", look=250), fig(K12("leg54c", 2), 1300, 1030, 510, 252, "idle", look=290, wp="pilum")], under=[farfires(40, 3, 470, 640)], cam=C("wide", "push"), name="g_solos")
X(L1(5), GA, ("map", "galia14"), over=[pls(*CIC, a0(5)), lambda pen, t, D: route([CIC, ((CIC[0] + CES[0]) / 2, CIC[1] + 120), CES], lo(w(5, "lejos", dt=-.1)), lo(w(5, "ayuda")), w=8)(pen, t, D)], cam=C("medium", "push", None, (.42, .52)), top=[lab(960, 970, "la ayuda, a días de marcha", w(5, "lejos"), 50, box=True)], name="g_lejos")
X(cut(6, "dentro"), GA, "via54@night", [fig(K12("leg54t", 2), 560, 1020, 440, 74, "torch", look="cam"), fig(K12("leg54c", 4), 1370, 1010, 440, 108, "idle", look="cam")], over=[snowfx(60)], cam=C("wide", "push"), gags=[sfx(L0(6), "fire:3", .2)], name="g_misma")
X(L1(6), GA, "via54@bluehour", [fig(K12("leg54t", i), x, g, H12("via54", g, 1.0), 90, "idle", route=[(x, g), (x2, 1030)], hz=583, run=r_, carry=c_, t0=i * .2) for i, (x, g, x2, r_, c_) in enumerate(((880, 760, 560, True, None), (1030, 740, 1300, True, None), (960, 720, 940, False, "sack")))] + [fig(K12("leg54t", 5), 320, 1010, 430, 70, "torch", look=80)], over=[torches([(250, 700, 13), (1690, 710, 13)])], cam=C("wide", "push"), name="g_nadie")
X(cut(7, "levantan"), GA, "via54@bluehour", grp("leg54t", [(560, 1020), (960, 1030), (1380, 1020)], "via54", [52, 78, 118], "chop", 0, k=1.05, wp="dolabra"), under=[lambda pen, t, D: [Prop3(x, g, 430, lambda rig, t_: rig.rod(V3(-.5, .10, .1), V3(.5, .10, -.05), .055, WD_, parts=3)).draw(pen, t, D, "bluehour") for x, g in ((760, 1030), (1150, 1040))]], over=[torches([(250, 700, 13), (1690, 710, 13)])], cam=C("full", "push"), gags=[sfx(L0(7), "chop:4.4", .5)], name="g_cortan")
X(cut(7, "y construyen"), GA, "puerta@bluehour", grp("leg54t", [(470, 1020), (820, 1035)], "puerta", [60, 84], "hammer", 4, k=1.02) + [fig(K12("leg54t", 7), 1180, 1030, 440, 100, "carry", item="bundle", look="cam"), fig(K12("leg54t", 8), 1500, 1015, 430, 112, "carry", item="sod", look="cam")], under=walk("puerta@bluehour", [-12, -9, 9, 12], "leg54", 270, "idle", 3), over=[torches([(690, 600, 11), (1240, 600, 11)])], cam=C("full", "push"), name="g_parapetos")
X(L1(7), GA, "ext_b@night", wall("ext_b@night", [-20, -12, -5.4, 5.4, 12, 20], "leg54t", 90, "hammer", 2, big=1.25), under=[torches([(at3("ext_b", x, RH + 4.6, 2.8)[0], at3("ext_b", x, RH + 4.6, 2.8)[1], 10) for x in (-23.5, -16, -8.6, 8.6, 16, 23.5)])], cam=C("medium", "pan_r", None, (.5, .42)), gags=[sfx(wt(7, "torres") - .5, "chop:1.4", .4)], name="g_torres")
X(cut(8, "ven algo"), GA, "inv_gal@dawn", grp("ner", [(380, 1010), (720, 1035), (1090, 1035), (1450, 1010)], "inv_gal", [70, 82, 98, 112], "idle", 4, k=.98, look="cam", eyes="half"), over=[fogbank(5, 4, 50, 470, 800)], cam=C("wide", "push"), name="g_amanecer")
CU(cut(8, "según"), GA, K12("ner", 3), "inv_gal@dawn", 84, "idle", .95, eyes=[(0, "half"), (.35, "wide")], brow=[(0, "neutral"), (.35, "raised")], mouth=[(0, "line"), (.4, "o")], wp=None, sh=None, name="g_no_esperaban")
X(L1(8), GA, "ext_b@dawn", grp("ner", [(260, 1040), (1660, 1040)], "ext_b", [292, 250], "idle", 7, k=1.05), under=wall("ext_b", [-26, -19, -12, -5.2, 5.2, 12, 19, 26], "leg54", 90, "idle", 0, big=1.2), top=[counter(960, 150, 0, 120, w(8, "una sola"), w(8, "ciento veinte", dt=.5), 120, suf=" torres", box=True), src(*CAE("40"), w(8, "César"))], cam=C("wide", "push"), gags=[sfx(wt(8, "ciento"), "file:sting", .25)], name="g_ciento_veinte")
X(L1(9), GA, "ext_b@sunset", [Prop3(330, 900, 520, siege14), Prop3(1620, 890, 500, lambda rig, t: siege14(rig, t, 262))] + grp("ner", [(660, 1030), (1010, 1040), (1330, 1030)], "ext_b", [280, 270, 258], "idle", 9, k=1.0), under=mass("ner", 18, 3, "ext_b", 100, 1820, 800, 880, 270, "idle", k=.62), cam=C("wide", "push"), name="g_asedio")
X(cut(10, "heridos"), GA, "via54@night", [fig(K12("leg54t", 9), 620, 1015, 430, 60, "idle", route=[(760, 800), (480, 1030)], hz=583, run=True)], over=[glow(1500, 640, 420, 90), fire([(330, 640, 130), (1420, 650, 170), (1640, 700, 190), (1270, 600, 90)]), smoke([(1500, 520, 110), (330, 520, 90)], 130, (90, 84, 84))], cam=C("wide", "handheld"), gags=[sfx(L0(10), "fire:2.6", .6)], name="g_fuego")
X(cut(10, "y hambre"), GA, "via54@overcast", grp("leg54h", [(560, 1015), (960, 1030), (1360, 1015)], "via54", [70, 90, 112], "hurt", 1, k=1.05, look="cam", wp=None, sh=None), cam=C("full", "push"), name="g_heridos")
CU(L1(10), GA, K12("leg54c", 5), "via54@overcast", 86, "eat", .85, eyes="half", brow="sad", mouth="line", wp=None, sh=None, name="g_hambre")
X(L1(11), GA, "adarve14@dawn", [fig(K12("sig54", 2), 960, 1010, 400, 84, "idle", look="cam")] + grp("leg54", [(420, 1010), (1480, 1010)], "adarve14", [70, 110], "guard", 1, k=.72, look="cam"), cam=C("wide", "push"), gags=[sfx(wt(11, "caería") - .3, "tuba:1", .25)], name="g_no_caeria")
X(cut(12, "si no podemos"), [PO, GA, GE, 100], ("map", "imperio14"), [fig(K12("cel", 0), 330, 1000, 470, 72, "idle", look="cam", t_in=a0(12, .1)), fig(K12("ner", 0), 750, 1020, 490, 84, "idle", look="cam", t_in=w(12, "muchos", dt=-.2)), fig(K12("ger", 1), 1170, 1020, 490, 96, "idle", look="cam", t_in=w(12, "pueblos", dt=-.2)), fig(K12("dac", 1), 1590, 1000, 470, 108, "idle", look="cam", t_in=w(12, "pensaron", dt=-.2))], under=[dark(50)], cam=C("wide", None), top=[lab(x, 1040, s_, at_, 40, box=True) for x, s_, at_ in ((330, "celtíberos", a0(12, .2)), (750, "galos", w(12, "muchos")), (1170, "germanos", w(12, "pueblos")), (1590, "dacios", w(12, "pensaron")))], name="i_pueblos")
X(cut(12, "les atacaremos"), GA, "llano14@noon", grp("leg54", [(330, 1010), (640, 1025), (960, 1030), (1280, 1025), (1590, 1010)], "llano14", [80, 85, 90, 95, 100], "guard", 1, k=.98, wp="gladius"), under=mass("leg54", 16, 4, "llano14", -20, 1940, 640, 860, 90, "idle", k=.86), cam=C("wide", "push"), name="i_campo_abierto")
X(cut(12, "mientras"), GA, "bosque14@bluehour", [fig("jefe_n", 960, 1010, 530, 88, "talk", look="cam", brow="angry")] + grp("ner", [(440, 1025), (1480, 1025)], "bosque14", [44, 136], "idle", 2, k=.95), over=[torches([(680, 560, 15), (1240, 560, 15)])], cam=C("full", "push"), name="i_de_noche")
X(L1(12), GA, "via@night", sleeper(620, 880, 500, K12("leg54t", 10), 0) + sleeper(1340, 930, 520, K12("leg54t", 11), 180, (96, 78, 66)), over=[glow(960, 700, 260, 30)], cam=C("wide", "push"), gags=[sfx(wt(12, "mientras"), "night:2", .2)], name="i_duermen")
hostx(cut(13, "que parecía"), "talk", .80, 84, name="host_hoy")
X(L1(13), GA, "foso@bluehour", inditch([-3.9, -1.4, 1.2, 3.8], "ner", ["dump", "pull", "climb", "dump"], 0, wp=None, sh=None), under=wall("foso", [-8, -5, -2, 1, 4, 7], "leg54", 90, "throw", 1, per=2.4, off=OS), top=[bt(["una trampa mortal"], w(13, "trampa", dt=-.2), 92, 560)], cam=C("wide", "push"), gags=[sfx(wt(13, "trampa"), "file:sting", .35)], name="i_trampa")

# =================================================================== 14–29  por qué de noche
X(L1(14), GA, "inv_gal@sunset", grp("ner", [(420, 1010), (780, 1035), (1500, 1010)], "inv_gal", [268, 282, 250], "idle", 5, k=.98, look={"each": [60, None, 130]}) + [fig("jefe_n", 1140, 1030, 450, [(0, 250), (1.0, 110)], "talk", look=[(0, 250), (1.0, "cam")])], under=mass("ner", 14, 3, "inv_gal", 160, 1760, 600, 720, 270, "idle", k=.8), cam=C("wide", "push"), name="n_lugar")
X(cut(15, "tenían"), GA, "inv_gal@overcast", grp("leg54", [(300, 1000), (520, 1015), (740, 1025), (960, 1030), (1180, 1025), (1400, 1015), (1620, 1000)], "inv_gal", [80, 83, 87, 90, 93, 97, 100], "guard", 1, k=.94, wp="gladius", sh={"each": ["s54", "s54b"]}), under=mass("leg54", 18, 4, "inv_gal", -20, 1940, 620, 850, 90, "idle", k=.80), cam=C("wide", "pan_r"), gags=[sfx(wt(15, "legión"), "march:3", .4)], name="n_formada")
X(L1(15), GA, "inv_gal@overcast", grp("ner", [(560, 1015), (960, 1030), (1370, 1015)], "inv_gal", [84, 90, 98], "idle", 8, k=.98, look="cam", brow="worried", mouth="frown"), cam=C("full", "push"), name="n_pocas")
X(L1(16), GA, "bosque14@night", grp("ner", [(620, 1010), (1300, 1010)], "bosque14", [62, 118], "idle", 11, k=1.0, look="cam", mouth="smirk", brow="angry"), over=[torches([(960, 600, 20)]), glow(960, 600, 320, 50)], cam=C("full", "push"), gags=[sfx(L0(16), "night:3", .2)], name="n_distinto")
X(L1(17), GA, "via@night", sleeper(560, 820, 440, K12("leg54t", 12), 0) + sleeper(1360, 850, 460, K12("leg54t", 13), 180, (96, 78, 66)) + sleeper(980, 980, 540, K12("leg54t", 14), 0, (110, 70, 56)), cam=C("wide", "push"), name="n_duermen")
X(L1(18), GA, "tienda_rom", [fig(K12("leg54t", 15), 760, 1015, 560, 74, "yawn", wp=None, look="cam"), Prop3(1280, 1010, 560, lambda rig, t: (rig.rod(V3(0, 0, 0), V3(0, .78, 0), .014, WD_, parts=2), rig.rod(V3(-.14, .62, 0), V3(.14, .62, 0), .012, WD_), rig.loft([(V3(0, u, 0), V3(r_, 0, 0), V3(0, 0, r_ * .6)) for u, r_ in ((.24, .12), (.40, .095), (.56, .13), (.63, .07))], (150, 154, 164), n=20), rig.loft([(V3(0, .78 + u, 0), V3(r_, 0, 0), V3(0, 0, r_)) for u, r_ in ((0, .085), (.06, .08), (.12, .03))], (190, 138, 70), n=16))), Prop3(1500, 1030, 560, lambda rig, t: roma3.scutum(rig, V3(0, .38, 0), V3(-.35, .25, 1), V3(0, 1, -.2), "s54"))], key="candle", cam=C("full", "push"), name="n_armadura")
CU(L1(19), GA, K12("leg54t", 12), "via@night", 88, "idle", 1.05, eyes="squint", brow="worried", hy=0, look=[(0, 60), (.5, 120), (.9, 80)], name="n_no_ven")
X(L1(20), GA, "via@night", grp("leg54t", [(520, 1010), (960, 1030), (1400, 1010)], "via", [[(0, 60), (1, 130)], [(0, 120), (.9, 50)], [(0, 100), (1.1, 40)]], "idle", 16, k=1.05, brow="fear", eyes="wide"), cam=C("wide", "orbit"), name="n_donde")
CU(cut(21, "un incendio"), GA, K12("leg54t", 17), "via@night", 86, "shout", .92, eyes="wide", brow="fear", gags=[sfx(L0(21), "crowd:1", .45)], name="n_grito")
X(cut(21, "y el pánico"), GA, "via@night", over=[glow(1450, 700, 460, 90), fire([(1380, 760, 170), (1600, 850, 230), (300, 780, 150)]), smoke([(1480, 620, 120)], 130, (80, 76, 78))], acts=[fig(K12("leg54t", 18), 860, 1000, 460, 100, "refuse", at=0, eyes="wide", brow="fear")], cam=C("wide", "handheld"), gags=[sfx(wt(21, "incendio"), "fire:2", .6)], name="n_incendio")
X(L1(21), GA, "via@night", rush("leg54t", 6, "via", 620, 1300, 720, 1060, start=10, k=1.0, seed=9, brow="fear", mouth={"each": ["scream", "open", "shout"]}, eyes="wide"), over=[glow(300, 700, 420, 70), fire([(250, 760, 160), (1680, 790, 150)])], cam=C("wide", "handheld", "low"), name="n_panico")
X(L1(22), [PO, GA, GE], "cerro14@night", [*fight("cerro14", [(620, 1010, 40, 0, 1.4), (1300, 1020, 140, 0, 2.2)], 1.0, 2, "ner", "leg54t", "spatha", "gladius")], under=mass("ger", 12, 3, "cerro14", 100, 1820, 620, 760, 70, "idle", k=.8), over=[torches([(300, 620, 14), (960, 600, 13), (1640, 620, 14)]), fire([(1760, 640, 80), (130, 630, 70)]), sparks([(700, 760), (1220, 770)])], cam=C("wide", "handheld"), gags=[sfx(wt(22, "guerra"), "swords:1", .4), sfx(wt(22, "batallas"), "swords:2", .4)], name="n_historia")
X(L1(23), GA, "adarve14@bluehour", [fig("pulon", 960, 1030, 540, 88, "idle", look="cam", brow="skeptic", mouth="smirk")] + grp("leg54", [(430, 1020), (1490, 1020)], "adarve14", [72, 108], "idle", 2, k=.92, look="cam"), over=[torches([(690, 560, 14), (1240, 560, 14)])], cam=C("full", "push"), name="n_sabian")
X(L1(24), PO, "aereo@golden", over=[spots([(0, 0, 0)], at=99)], cam=C("wide", "push"), top=[lab(960, 975, "un campamento pensado para la noche", w(24, "precisamente", dt=-.3), 50, box=True)], name="n_disenado")
hostx(L1(25), "idle", .95, 80, mouth="smile", name="host_una_cosa")
X(cut(26, "y siempre"), NOW, "estudio14", [fig("host", 620, 1030, 590, 72, "talk", look="cam"), fig("amiga", 1090, 1030, 560, 110, "idle", look=130, mouth="smile"), fig("amigo", 1370, 1035, 570, 122, "idle", look=140, mouth="smile")], cam=C("full", "push"), key="interior", name="host_amigos")
X(L1(26), NOW, "parch", top=[cover(300 + i * 440, 500 + (i % 2) * 26, t_, a_, y_, at_, (-.05, .02, -.02, .05)[i], .92) for i, (t_, a_, y_, at_) in enumerate(((["GUERRA", "de las", "Galias"], "Julio César", "s. I a. C.", w(26, "fuentes", dt=-.4)), (["HISTORIAS"], "Polibio", "s. II a. C.", w(26, "fuentes", dt=.2)), (["LA GUERRA", "de los", "judíos"], "Flavio Josefo", "s. I d. C.", w(26, "en este caso", dt=.1)), (["ANALES"], "Cornelio Tácito", "s. II d. C.", w(26, "propios", dt=-.1))))], stamps=[(["los propios autores antiguos"], wt(26, "autores"), 960, 960, 54)], name="c_fuentes")
X(L1(27), NOW, "parch", top=sub_card, gags=[("sfx", wt(27, "suscríbete"), "file:pop", .4), ("sfx", wt(27, "campanita"), "file:ting", .4)], name="c_suscribete")
X(L1(28), NOW, "estudio14", [fig("host", 700, 1030, 600, 80, "thumbs", look="cam"), fig("amigo", 1210, 1035, 590, 104, "wave", look="cam")], cam=C("full", "push"), key="interior", name="host_gratis")
X(L1(29), JO, "pext@morning", grp("leg70", [(560, 1030), (1380, 1030)], "pext", [78, 102], "idle", 0, k=1.0, look="cam"), cam=C("wide", "push"), top=[bt(["dentro del campamento"], w(29, "campamento", dt=-.3), 72, 140)], gags=[sfx(wt(29, "entrar"), "tuba:1", .3)], name="c_entrar")

# =================================================================== 30–42  Josefo: una ciudad de repente
X(cut(30, "un historiador"), JO, "scrib", [tbl(960, 1030, 600, .95), fig("josefo", 960, 1000, 600, 88, "write", look=None)], tags=[("Flavio Josefo", "historiador judío", wt(30, "Flavio"))], cam=C("full", "push"), name="j_josefo")
X(cut(30, "y después"), JO, "cerro14@golden", grp("leg70", [(1060, 1030), (1330, 1015), (1600, 1000)], "cerro14", [130, 126, 122], "guard", 1, k=.98) + [fig("josefo", 520, 1030, 480, 52, "shout", look=40, brow="focused", mouth="shout")] + grp("civ", [(260, 1000)], "cerro14", 56, "guard", 4, k=.95, wp="framea"), cam=C("wide", "handheld"), top=[lab(520, 260, "combatió contra Roma", w(30, "combatió"), 46, box=True)], name="j_combatio")
X(L1(30), JO, "aldea_it@noon", [fig("josefo", 900, 1020, 520, 84, "talk", look="cam")] + grp("civ", [(420, 1000), (1400, 1010)], "aldea_it", [64, 112], "idle", 1, k=1.0, look="cam"), cam=C("full", "push"), top=[lab(960, 130, "y vivió entre los romanos", w(30, "vivió"), 50, box=True)], name="j_vivio")
CU(cut(31, "los romanos"), JO, "josefo", "scrib", 80, "think", .88, brow="raised", name="j_impresionado")
X(L1(31), JO, "pext_c@morning", grp("leg70", [(420, 1020), (960, 1035), (1500, 1020)], "pext_c", [78, 90, 102], "idle", 2, k=1.02, look="cam"), under=wall("pext_c", [-14, -9, 9, 14], "leg70", 90, "idle", 6), top=[src(*JOS, w(31, "no empezaban")), lab(960, 130, "primero la muralla, luego la batalla", w(31, "amurallado", dt=-.6), 50, box=True)], cam=C("wide", "push"), name="j_muralla")
X(L1(32), JO, "llano14@morning", [fig(K12("cen70", 0), 960, 1020, 520, 88, "baton", say=True, side=.3, look="cam", wp="vitis")] + grp("leg70t", [(460, 1010), (1440, 1010)], "llano14", [66, 112], "idle", 0, k=1.0), cam=C("full", "push"), name="j_cualquier")
X(L1(33), JO, "cerro14@morning", grp("leg70t", [(380, 1005), (760, 1030), (1150, 1030), (1540, 1005)], "cerro14", [56, 78, 104, 126], "dig", 2, k=1.02) , under=mass("leg70t", 9, 2, "cerro14", 200, 1720, 640, 720, 80, "chop", k=.82, wp="dolabra"), cam=C("wide", "push"), gags=[sfx(L0(33), "chop:3", .35)], name="j_allanar")
X(cut(34, "con cuatro"), JO, "aereo1@morning", top=[lab(960, 130, "un cuadrado medido", w(34, "cuadrado"), 54, box=True)], over=[lambda pen, t, D: [pen.line([a, (lerp(a[0], b[0], u_), lerp(a[1], b[1], u_))], HOT, 9) for a, b in [(at3("aereo1", *p, )[:2], at3("aereo1", *q)[:2]) for p, q in (((-50, 3, -50), (50, 3, -50)), ((50, 3, -50), (50, 3, 50)), ((50, 3, 50), (-50, 3, 50)), ((-50, 3, 50), (-50, 3, -50)))] for u_ in [ease_io(prog(t, lo(w(34, "cuadrado")), lo(w(34, "precisión"))))]]], cam=C("wide", "push"), name="j_cuadrado")
X(cut(34, "torres"), JO, "aereo2@morning", over=[spots([(0, 3, -50), (0, 3, 50), (-50, 3, 0), (50, 3, 0)], "aereo2", 24, at=w(34, "cuatro", dt=-.1), step=.16)], cam=C("wide", "push"), top=[lab(960, 130, "4 puertas", w(34, "cuatro"), 60, box=True)], name="j_puertas")
X(cut(34, "y alrededor"), JO, "aereo2@morning", over=[spots([(s * x, 7, z) for z in (-50, 50) for x in (4.6, 26, 50) for s in (-1, 1)] + [(x, 7, s * z) for x in (-50, 50) for z in (4.6, 26) for s in (-1, 1)], "aereo2", 15, at=w(34, "torres"), step=.05)], cam=C("wide", "push"), top=[lab(960, 130, "torres a la misma distancia", w(34, "misma", dt=-.2), 54, box=True)], name="j_torres")
X(L1(34), JO, "parch", under=[profile14(a0(34, 7.4))], over=[lab(560, 900, "el foso", w(34, "un foso"), 56), lab(1500, 560, "cuatro codos", w(34, "cuatro codos"), 64, RED_, box=True)], key="paper", cam=C("wide", None), top=[src(*JOS, w(34, "cuatro codos"), y=1010)], name="j_foso")
X(L1(35), JO, "parch", [Clip(K12("leg70t", 3), 776, 690 + 1.72 * 150, 258, 84, "idle", 2000, look="cam", hy=0)], under=[profile14()], over=[dim(600, 690, 600, 690 + 270, "casi 2 m", a0(35, .5), 50)], key="paper", cam=C("medium", "push", None, (.37, .68)), name="j_dos_metros")
X(L1(36), JO, "puerta@morning", grp("leg70t", [(480, 1015), (960, 1035), (1440, 1015)], "puerta", [64, 88, 114], "hammer", 4, k=1.05) , under=walk("puerta", [-12, -8, 8, 12], "leg70t", 270, "hammer", 2), cam=C("full", "push"), gags=[sfx(L0(36), "chop:2.6", .45)], name="j_rapidez")
X(cut(37, "gracias"), JO, "llano14@golden", grp("leg70t", [(330, 1000), (620, 1025), (960, 1035)], "llano14", [60, 72, 84], "dig", 6, k=1.0) + [fig(K12("leg70t", 9), 1300, 1030, 440, 100, "carry", item="sod", look="cam"), fig(K12("leg70t", 10), 1590, 1010, 440, 110, "chop", wp="dolabra")], cam=C("wide", "push"), top=[src(*JOS, w(37, "Josefo"))], gags=[sfx(L0(37), "chop:4", .35)], name="j_antes")
X(L1(37), JO, "llano14@golden", [fig(K12("cen70", 1), 960, 1020, 520, 90, "point", say=True, el=.8, look="cam", wp=None)], under=[mass("leg70t", 18, 5, "llano14", 0, 1920, 640, 900, 84, "dig", k=.82)], cam=C("wide", "push"), top=[lab(620, 130, "muchos", w(37, "número", dt=-.1), 56, box=True), lab(1300, 130, "y hábiles", w(37, "habilidad", dt=-.1), 56, box=True)], name="j_numero")
X(L1(38), JO, "aereo1@golden", over=[lambda pen, t, D: [pen.line([at3("aereo1", a, 3, z)[:2], at3("aereo1", b, 3, z)[:2]] if h_ else [at3("aereo1", z, 3, a)[:2], at3("aereo1", z, 3, b)[:2]], c_, 22) for i, (a, b, z, h_, c_) in enumerate([(-50 + 25 * k, -27 + 25 * k, s * 50, hh, ((206, 70, 50), (70, 110, 150), (220, 170, 60), (96, 130, 80))[(k + (s > 0) + hh) % 4]) for hh in (True, False) for s in (-1, 1) for k in range(4)]) if t > i * .16]], cam=C("wide", "push"), top=[lab(960, 540, "cada unidad, su tramo", w(38, "tramo", dt=-.3), 56, box=True)], name="j_tramo")
X(cut(39, "decía"), JO, "aereo0@golden", cam=C("wide", "push"), name="j_vacio")
X(L1(39), JO, "aereo@golden", cam=C("wide", "push"), top=[cite([("«…como una ciudad", w(39, "aquello")), ("levantada de repente»", w(39, "construida", dt=-.1))], 54, 900), src(*JOS, w(39, "decía"), y=1034)], gags=[sfx(wt(39, "ciudad"), "file:pop", .35)], name="j_ciudad")
X(cut(40, "después"), NOW, "estudio14", [fig("host", 960, 1030, 600, 86, "think", look="cam")], cam=C("medium", "push"), key="interior", name="host_piensalo")
X(cut(40, "el ejército"), JO, "llano14@sunset", grp("leg70", [(420, 840), (760, 800), (1120, 800), (1480, 840)], "llano14", 90, "idle", 0, k=.95, route={"each": [[(560, 760), (330, 1030)], [(800, 740), (700, 1040)], [(1110, 740), (1180, 1040)], [(1360, 760), (1590, 1030)]]}, hz=500), under=mass("leg70", 10, 5, "llano14", 560, 1360, 590, 720, 90, "idle", k=.9, march="walk"), cam=C("wide", "push"), gags=[sfx(wt(40, "marchar") - .4, "march:2", .45)], name="j_marchar")
X(L1(40), JO, "aereo@sunset", cam=C("wide", "push"), top=[lab(960, 970, "una pequeña fortaleza cada noche", w(40, "fortaleza", dt=-.5), 54, box=True)], name="j_fortaleza")
X(cut(41, "para"), JO, "pext@morning", [fig(K12("leg70", i), x, 815, 130, 90, "idle", route=[(x, 815), (x2, 1250)], hz=631, t0=i * .2, pace=1.5) for i, (x, x2) in enumerate(((900, 640), (1010, 1240), (950, 930)))], over=[fire([(380, 660, 70), (1560, 660, 80)]), smoke([(380, 600, 80), (1560, 600, 90)], 120)], cam=C("wide", "push"), name="j_abandona")
X(L1(41), JO, "aereo1@day", cam=C("wide", "pull"), top=[lab(960, 540, "y otra vez a empezar", w(41, "otra", dt=-.3), 54, box=True)], name="j_otra")
hostx(L1(42), "talk", .82, 78, brow="raised", name="host_detalle")

# =================================================================== 43–58  Polibio: todos saben su sitio
X(cut(43, "que vivió"), PO, "scrib", [fig("polibio", 960, 1010, 600, 86, "talk", look="cam")], tags=[("Polibio", "historiador griego", wt(43, "Polibio"))], cam=C("full", "push"), name="p_polibio")
X(cut(43, "explica"), PO, "via@golden", [fig("polibio", 800, 1020, 500, 80, "look_far", look="cam")] + grp("has", [(1220, 1010), (1520, 1000)], "via", [108, 114], "idle", 0, k=1.05, look="cam"), stamps=[(["siglo II a. C."], wt(43, "siglo"), 960, 130, 56)], cam=C("full", "push"), name="p_conocio")
X(L1(43), PO, "aereo2@day", over=[path14([(0, -58), (0, 58)], w(43, "trazaba", dt=-.2), .8, "aereo2"), path14([(-58, 0), (58, 0)], w(43, "trazaba", dt=.3), .8, "aereo2")], cam=C("wide", "push"), top=[lab(960, 130, "siempre igual", w(43, "siempre"), 62, box=True), src(*POL("26-31"), w(43, "explica", dt=.3))], name="p_trazaba")
X(cut(44, "en el mismo"), PO, "via@day", grp("has", [(540, 830), (1380, 830)], "via", 90, "idle", 2, k=1.0, route={"each": [[(800, 740), (520, 1030)], [(1120, 740), (1400, 1030)]]}, hz=584), cam=C("wide", "push"), name="p_calles")
X(L1(44), PO, "aereo@day", over=[lambda pen, t, D: [(lambda P, u, c_: pen.poly(P, fill=c_ + (int(150 * u),), outline=OUT, w=3) if u > .02 else None)([at3("aereo", x, 2, z)[:2] for x, z in ((a, b), (a + 24, b), (a + 24, b + 25), (a, b + 25))], prog(t, i * .3, i * .3 + .3), cc) for i, (a, b, cc) in enumerate(((-28, -28, (206, 70, 50)), (4, -28, (70, 110, 150)), (4, 4, (220, 170, 60)), (-28, 4, (96, 130, 80))))]], cam=C("wide", "push"), top=[lab(960, 985, "cada unidad en su sitio", w(44, "sitio", dt=-.4), 54, box=True)], name="p_orden")
X(cut(45, "aunque"), PO, "via@sunset", [fig(K12("has", 5), 960, 1010, 470, [(0, 90), (1.4, 60)], "idle", look=[(0, "cam"), (1.2, 40)], mouth="smile", route=[(1010, 800), (900, 1030)], hz=584)], under=[], cam=C("full", "push"), name="p_su_tienda")
X(L1(45), PO, "aereo@sunset", over=[moving([(0, -60), (0, -16), (20, -16), (20, -12)], w(45, "aunque"), 2.4), spots([(20, 2, -10)], at=w(45, "nuevo", dt=-.8), r=20)], cam=C("wide", "push"), top=[lab(960, 130, "lugar nuevo, el mismo plano", w(45, "nuevo", dt=-.6), 52, box=True)], name="p_nuevo")
X(L1(46), PO, "aereo@golden", cam=C("medium", "push", None, (.5, .48)), top=[lab(960, 130, "una ciudad de tela", w(46, "ciudad", dt=-.2), 56, box=True), src(*POL("31"), w(46, "Polibio"))], name="p_ciudad")
hostx(L1(47), "tale", .85, 80, name="host_imagina")
X(L1(48), PO, "intv@night", under=walk("intv", [-15, -5, 6, 16], "vel", 270, "idle", 0), cam=C("wide", "push"), gags=[sfx(L0(48), "night:1.4", .25)], name="p_cerrada")
X(L1(49), PO, "adarve14@night", [fig(K12("vel", 2), 620, 1030, 520, 78, "shout", eyes="wide", look="cam"), fig(K12("vel", 3), 1260, 1030, 510, 285, "point", el=.8, wp=None, sh=None)], under=[farfires(26, 8, 480, 650, s=(5, 11))], cam=C("full", "handheld"), gags=[sfx(L0(49), "crowd:3", .5)], name="p_gritos")
X(L1(50), PO, "cerro14@night", rush("cel", 4, "cerro14", 560, 1360, 650, 1040, start=0, k=.98, seed=4, brow="fear", eyes="wide", run=True) + [fig(K12("cel", 6), 760, 985, 440, 60, "idle", fall_at=w(50, "pisaría")), fig(K12("cel", 7), 1300, 990, 440, 130, "idle", fall_at=w(50, "caería"))], over=[torches([(420, 640, 15), (1500, 650, 15)])], cam=C("wide", "handheld"), top=[lab(960, 130, "el caos", w(50, "caos", dt=-.1), 72, RED_, box=True)], name="p_caos")
CU(cut(51, "sabía"), PO, K12("has", 1), "via@night", 84, "idle", .92, brow="focused", mouth="grim", look="cam", name="p_legionario")
X(cut(51, "y por qué"), PO, "aereo@night", over=[moving([(-22, -14), (-3, -14), (-3, -48)], w(51, "sabía"), 2.2, n=4), moving([(22, 14), (3, 14), (3, 48)], w(51, "sabía", dt=.3), 2.2, n=4), moving([(-20, 18), (-20, 2), (-48, 2)], w(51, "dónde", 2), 2.0, n=4), moving([(20, -18), (20, -2), (48, -2)], w(51, "dónde", 2, dt=.3), 2.0, n=4)], cam=C("wide", "push"), top=[lab(960, 130, "su unidad · su puesto", w(51, "unidad"), 56, box=True)], name="p_puesto")
X(L1(51), PO, "via@bluehour", [fig(K12("has", i), x, 760, H12("via", 760, 1.0), 90, "idle", route=[(x, 760), (x2, 1050)], hz=584, run=True, t0=i * .15) for i, (x, x2) in enumerate(((880, 560), (960, 960), (1040, 1360)))], over=[torches([(690, 560, 12), (1230, 560, 12)])], cam=C("wide", "push", "low"), gags=[sfx(wt(51, "calle"), "march:2", .5)], name="p_correr")
hostx(L1(52), "talk", .90, 88, brow="raised", name="host_secreto")
X(cut(53, "unos doscientos"), PO, "aereo@day", over=[belt(w(53, "vacío", dt=-1.0))], cam=C("wide", "push"), top=[lab(960, 130, "un gran espacio vacío", w(53, "espacio"), 58, box=True)], name="p_vacio")
X(L1(53), PO, "intv@day", [fig(K12("tun", 1), 330, 1000, 330, 84, "idle", look="cam")], under=walk("intv", [-12, 0, 12], "vel", 270, "idle", 2), over=[dim(420, 935, 1120, 655, "", w(53, "doscientos", dt=-.2)), lab(960, 860, "200 pies", w(53, "doscientos"), 64, box=True), lab(960, 960, "unos 60 metros", w(53, "sesenta", dt=-.2), 56, RED_, box=True)], top=[src(*POL("31"), w(53, "pies"))], cam=C("wide", "push"), name="p_sesenta")
two(L1(54), PO, "scrib", ("polibio", "talk", {}), ("tribuno", "idle", dict(brow="raised")), size=.58, name="p_explica")
X(L1(55), PO, "intv@morning", grp("has", [(520, 780), (800, 780), (1120, 780), (1400, 780)], "intv", 270, "idle", 4, k=.9, route={"each": [[(380, 1040), (640, 730)], [(740, 1040), (860, 730)], [(1180, 1040), (1080, 730)], [(1540, 1040), (1290, 730)]]}, hz=569), under=mass("has", 12, 3, "intv", 480, 1440, 660, 740, 270, "idle", k=.62, march="walk"), cam=C("wide", "push"), gags=[sfx(L0(55), "march:2.6", .45)], name="p_salieran")
def buey(x, g, s, col=(150, 104, 70)):
    def f(pen, t, D): b = 3 * math.sin(t * 2 + x); P = lambda *q: [(x + a * s, g - c_ * s + b * (c_ > .5)) for a, c_ in q]; [pen.poly(P((a, .55), (a + .13, .55), (a + .11, 0), (a + .02, 0)), fill=shade(col, .8), outline=OUT, w=4) for a in (-.62, -.40, .30, .48)]; pen.poly(P((-.75, .95), (-.5, 1.10), (.3, 1.08), (.62, 1.16), (.72, .95), (.6, .55), (.1, .42), (-.5, .46), (-.74, .62)), fill=col, outline=OUT, w=5); pen.poly(P((.60, 1.20), (.82, 1.26), (1.04, 1.05), (1.08, .84), (.92, .78), (.68, .90)), fill=shade(col, 1.06), outline=OUT, w=5); pen.line(P((.72, 1.22), (.66, 1.44), (.80, 1.50)), OUT, 12); pen.line(P((.72, 1.22), (.66, 1.44), (.80, 1.50)), (232, 220, 190), 7); pen.ellipse(*P((.90, 1.08))[0], 6, 6, fill=OUT, outline=None, w=0); pen.line(P((-.75, .92), (-.86, .6 + .03 * math.sin(t * 3)), (-.82, .34)), OUT, 6)
    return f
X(L1(56), PO, "intv@morning", [fig(K12("tun", 4), 1500, 1010, 430, 116, "idle", look="cam"), fig(K12("tun", 5), 300, 1010, 420, 66, "carry", item="bundle", look="cam")], under=[buey(560, 800, 120), buey(760, 850, 150, (196, 170, 130)), buey(1010, 960, 200), coinbag(1230, 1000, 84, w(56, "botín", dt=-.3), 2)], cam=C("wide", "push"), name="p_ganado")
X(cut(57, "del fuego"), PO, "aereo@night", over=[belt(w(57, "sobre todo"))], cam=C("wide", "push"), top=[lab(960, 985, "las tiendas, lejos de la muralla", w(57, "lejos", dt=-.3), 52, box=True)], name="p_ataque")
X(L1(57), PO, "intv@bluehour", under=walk("intv", [-14, -4, 7, 16], "vel", 270, "guard", 4), over=[rain14(16, w(57, "fuego", dt=-.7), w(57, "enemigos"), (300, 1620, 690, 900), x0=(100, 1800), y0=(300, 380), fl=1.0)], cam=C("wide", "push"), top=[src(*POL("31"), w(57, "proyectiles"))], gags=[sfx(wt(57, "fuego"), "arrows:1", .5), sfx(wt(57, "proyectiles"), "arrows:2", .4)], name="p_proyectiles")
X(cut(58, "lanzaba"), GA, "ext_a@night", grp("ner", [(420, 1030), (960, 1040), (1500, 1030)], "ext_a", [290, 270, 250], "idle", 12, k=1.02, route={"each": [[(300, 1060), (620, 880)], [(960, 1060), (960, 870)], [(1620, 1060), (1320, 880)]]}, run=True, hz=619), over=[torches([(700, 760, 13), (1260, 760, 13)])], cam=C("wide", "push"), name="p_enemigo")
X(cut(58, "la mayoría"), GA, "bosque14@night", grp("ner", [(420, 1010), (960, 1030), (1500, 1010)], "bosque14", [70, 88, 110], "throw", 15, k=1.0, item="torch", at={"each": [w(58, "flechas"), w(58, "antorchas"), w(58, "encima")]}, sh=None), over=[volley14([(w(58, "flechas"), 520, 560, -200, 100, .8, "antorcha"), (w(58, "antorchas"), 1040, 560, 960, -300, .8, "antorcha"), (w(58, "encima"), 1580, 560, 2100, 120, .8, "antorcha")])], cam=C("full", "push"), name="p_antorchas")
X(L1(58), PO, "aereo@night", over=[belt(a0(58, 5.5)), rain14(34, w(58, "mayoría", dt=-.8), w(58, "dormidos", dt=-.6), (520, 1420, 896, 985), x0=(300, 1500), y0=(1100, 1250), fl=1.0, seed=5), rain14(18, w(58, "mayoría", dt=-.6), w(58, "dormidos", dt=-.8), (600, 1330, 168, 205), x0=(400, 1500), y0=(-200, -60), fl=1.0, seed=8)], cam=C("wide", "push"), top=[lab(960, 560, "las tiendas, a salvo", w(58, "no sobre"), 52, box=True)], gags=[sfx(wt(58, "caería"), "arrows:3", .45)], name="p_caeria")


# =================================================================== 59–78  la guardia, la contraseña, la ronda
X(L1(59), PO, "intv@bluehour", cam=C("wide", "pan_r"), name="v_no_bastan")
CU(L1(60), PO, K12("vel", 0), "adarve14@bluehour", 82, "idle", .86, look=[(0, 40), (1.0, "cam")], brow="focused", sh=None, focus=(.5, .35), name="v_vigile")
X(L1(61), PO, "aereo@bluehour", over=[spots([(x, 4, s * 50) for s in (-1, 1) for x in (-42, -30, -18, 18, 30, 42)] + [(s * 50, 4, z) for s in (-1, 1) for z in (-36, -22, 22, 36)], at=w(61, "sistema"), step=.06, r=11)], cam=C("wide", "push"), top=[lab(960, 560, "guardias por todas partes", w(61, "guardia", dt=-.1), 54, box=True), src(*POL("35"), w(61, "Polibio"))], name="v_sistema")
X(cut(62, "con diez"), PO, "adarve14@bluehour", grp("vel", [(380, 1020), (960, 1035), (1540, 1020)], "adarve14", [[(0, 290), (1.6, 70)], 84, [(0, 250), (2.0, 112)]], "idle", 4, k=.93, look={"each": [None, "cam", None]}), over=[torches([(690, 560, 13), (1240, 560, 13)])], tags=[("Los vélites", "los más jóvenes y ligeros", wt(62, "jóvenes"))], cam=C("full", "push"), name="v_velites")
X(L1(62), PO, "puerta@bluehour", [fig(K12("vel", i), 540 + (i % 5) * 210, 860 + (i // 5) * 170, 330 + (i // 5) * 90, 78 + (i % 5) * 6, "idle", look="cam", t_in=Ab(float(w(62, "diez", dt=-.2)) + i * .07)) for i in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9)], over=[torches([(700, 590, 12), (1220, 590, 12)])], cam=C("wide", "push"), top=[lab(960, 130, "10 hombres en cada entrada", w(62, "diez"), 54, box=True)], name="v_diez")
X(L1(63), PO, "via@bluehour", grp("tri", [(560, 1000), (1360, 1000)], "via", [74, 106], "idle", 0, k=1.08, look="cam") + [fig("consul", 960, 900, 350, 88, "proud", look="cam")], over=[torches([(780, 560, 12), (1140, 560, 12)])], tags=[("El cónsul", "general del ejército", wt(63, "cónsul"))], cam=C("full", "push"), name="v_consul")
X(L1(64), PO, "parch", over=[nightdial(a0(64, -.1))], key="paper", cam=C("wide", None), name="v_turnos")
X(L1(65), PO, "via@bluehour", [fig(K12("tub150", 0), 960, 1020, 520, 70, "tuba", look=70)] + grp("has", [(430, 1000), (1500, 1000)], "via", [66, 112], "idle", 6, k=1.05), over=[torches([(690, 560, 12), (1230, 560, 12)])], cam=C("full", "push"), gags=[sfx(wt(65, "trompeta") - .5, "tuba:1", .5)], name="v_trompeta")
two(L1(66), PO, "via@bluehour", ("optio150", "talk", dict(wp=None)), (K12("vel", 6), "idle", dict(wp=None, sh=None, brow="focused")), size=.60, name="v_contrasena")
X(cut(67, "que pasaba"), PO, "parch", over=[tabla14(960, 500, 330, ["tessera", "· · ·"], a0(67, .5))], key="paper", top=[lab(960, 900, "la tésera", w(67, "tésera", dt=-.2), 72, RED_, box=True), src(*POL("34"), w(67, "tablilla"))], cam=C("wide", "push"), name="v_tesera")
X(L1(67), PO, "aereo@sunset", over=[moving([(26, -24), (6, -24), (6, -14), (26, -14), (26, -6), (4, -6)], w(67, "que pasaba"), 2.0, r=16, col=(222, 182, 124)), moving([(-26, -24), (-6, -24), (-6, -14), (-26, -14), (-26, -6), (-4, -6)], w(67, "que pasaba", dt=.1), 2.0, r=16, col=(222, 182, 124))], cam=C("wide", "push"), name="v_pasa")
X(L1(68), PO, "tienda_rom", [tbl(960, 1035, 580, .95), fig("tribuno", 960, 1000, 590, 88, "tabread", look=None), fig("optio150", 1440, 1010, 560, 126, "tessera", wp=None, look=140)], over=[fichas(6, 960, 830, 110, w(68, "todas", dt=-.3), .15)], top=[lab(400, 130, "el tribuno", w(68, "tribuno"), 54, box=True)], key="candle", cam=C("full", "push"), name="v_tribuno")
X(L1(69), PO, "parch", over=[fichas(8, 960, 480, 180, a0(69), .04, 5, w(69, "faltaba", dt=-.1)), lambda pen, t, D: route([(960 + 1.5 * 180, 580), (960 + 1.5 * 180, 740)], lo(w(69, "exactamente", dt=-.3)), lo(w(69, "puesto", dt=-.2)), w=10)(pen, t, D)], key="paper", top=[lab(1230, 800, "aquí se detuvo", w(69, "detenido", dt=-.9), 56, box=True)], cam=C("wide", "push"), name="v_faltaba")
X(cut(70, "explica"), VE, "scrib", [tbl(960, 1030, 600, .95), fig("vegecio", 960, 1000, 590, 88, "write", look=None)], tags=[("Vegecio", "autor del Imperio tardío", wt(70, "Vegecio"))], cam=C("full", "push"), name="v_vegecio")
X(cut(70, "porque"), VE, "parch", over=[clepsidra(960, 520, 190)], key="paper", top=[lab(960, 900, "cuatro turnos, medidos con un reloj de agua", w(70, "turnos", dt=-.8), 48, box=True), src(*VEG, w(70, "explica", dt=.2), y=1010)], cam=C("wide", "push"), name="v_clepsidra")
CU(cut(70, "despierto"), VE, K12("leg390", 0), "adarve14@night", 86, "doze", .84, sh=None, focus=(.5, .35), name="v_imposible")
X(L1(70), VE, "adarve14@night", grp("leg390", [(560, 1030), (1360, 1030)], "adarve14", [[(0, 284), (1.6, 80)], 104], "yawn", 1, k=.94, sh=None, look="cam"), over=[torches([(960, 560, 14)]), lambda pen, t, D: pen.ellipse(lerp(300, 1600, t / max(D, 1)), 190 - 60 * math.sin(math.pi * t / max(D, 1)), 40, 40, fill=(246, 242, 222), outline=None, w=0)], cam=C("wide", "push"), name="v_toda_noche")
hostx(L1(71), "talk", .92, 80, brow="skeptic", name="host_vigilantes")
X(L1(72), PO, "via@bluehour", [fig("tribuno", 480, 1020, 500, 52, "point", say=True, el=.72, look=50, wp=None)] + [Rider3(K12("eq", i), x, g, h, ps, "stand", coat=c, cloth=(120, 44, 40), look="cam", wp=None) for i, (x, g, h, ps, c) in enumerate(((960, 960, 360, 100, "bay"), (1300, 930, 340, 108, "black"), (1620, 960, 350, 114, "grey")))], cam=C("wide", "push"), top=[lab(1270, 130, "los jinetes de la ronda", w(72, "ronda", dt=-.4), 50, box=True)], name="v_jinetes")
X(cut(73, "y recorrían"), PO, "parch", over=[fichas(4, 960, 470, 220, a0(73, .2), .2)], key="paper", top=[lab(960, 760, "una ficha por puesto", w(73, "fichas"), 56, box=True), src(*POL("35-36"), w(73, "fichas"))], cam=C("wide", "push"), name="v_fichas")
X(L1(73), PO, "aereo@night", over=[moving([(-44, -44), (44, -44), (44, 44), (-44, 44), (-44, -30)], w(73, "recorrían", dt=-.2), 2.6, r=17), spots([(x, 4, s * 50) for s in (-1, 1) for x in (-30, 0, 30)] + [(s * 50, 4, z) for s in (-1, 1) for z in (-25, 0, 25)], r=12)], cam=C("wide", "push"), name="v_ronda")
X(L1(74), PO, "intv@night", [Rider3(K12("eq", 0), 620, 960, 400, 62, "walk", coat="bay", cloth=(120, 44, 40), route=[(420, 900), (760, 1010)], hz=569, wp=None, ract="torch", look=60), fig(K12("vel", 8), 1340, 1010, 440, 118, "salute", look="cam")], under=walk("intv", [-12, 12], "vel", 270, "idle", 3), over=[torches([(1600, 660, 12)])], cam=C("wide", "push"), gags=[sfx(L0(74), "night:4", .2)], name="v_despierto")
X(cut(75, "el jinete"), PO, "intv@night", [fig("dormido", 1300, 1020, 500, 104, "doze"), Rider3(K12("eq", 1), 400, 940, 390, 50, "walk", route=[(420, 900), (700, 1000)], hz=569, coat="black", cloth=(120, 44, 40), wp=None, ract="torch", look=40, brow="angry")], over=[glow(620, 560, 260, 60)], cam=C("full", "push"), name="v_dormido")
X(L1(75), PO, "intv@night", [fig("dormido", 1480, 1020, 480, 112, "doze"), fig(K12("eq", 1), 900, 1020, 500, 60, "point", side=-.2, el=.74, say=True, look="cam"), fig(K12("eq", 2), 420, 1010, 480, 48, "torch", look=40), fig(K12("eq", 3), 640, 1030, 490, 56, "idle", look=40, brow="raised")], cam=C("full", "push"), top=[lab(560, 130, "testigos", w(75, "testigos", dt=-.1), 56, box=True)], name="v_testigos")
X(L1(76), PO, "tienda_rom", [tbl(960, 1035, 580, .95), fig("tribuno", 960, 1000, 590, 88, "offer", look="cam", brow="focused"), fig(K12("eq", 0), 480, 1010, 560, 50, "give", at=.2, look=40), fig(K12("eq", 2), 1440, 1010, 560, 130, "give", at=.5, look=140)], over=[fichas(4, 960, 830, 130, a0(76, .7), .3)], cam=C("full", "push"), name="v_entregan")
X(L1(77), PO, "parch", over=[fichas(4, 960, 500, 240, a0(77, -.3), .05, 2, w(77, "faltaba", dt=-.1))], key="paper", cam=C("medium", "push", None, (.56, .48)), top=[lab(1080, 800, "¿qué pasó en ese puesto?", w(77, "investigaba"), 52, box=True)], name="v_investiga")
X(L1(78), PO, "tienda_rom", [fig("dormido_s", 960, 1020, 560, 90, "shrug", look="cam", brow="fear"), fig("tribuno", 470, 1010, 560, 52, "refuse", at=.9, look=40), fig("cent150", 1460, 1010, 560, 128, "proud", look=140, wp=None)], cam=C("full", "push"), top=[lab(960, 130, "«yo no estaba»", w(78, "yo no"), 60, box=True)], name="v_yo_no")

# =================================================================== 79–92  el fustuario
CU(L1(79), PO, "dormido", "adarve14@night", 84, "doze", 1.0, focus=(.5, .35), name="f_dormia")
hostx(L1(80), "idle", .98, 86, brow="worried", mouth="grim", name="host_dura")
X(L1(81), PO, "tienda_rom", [fig("tribuno_b", 420, 1000, 560, 60, "idle", look=40, brow="angry"), fig("tribuno", 760, 1010, 570, 72, "talk", look=50, brow="angry"), fig("dormido_s", 1180, 1030, 540, 118, "chained", look=150), fig("cent150", 1560, 1010, 560, 130, "idle", look=140)], cam=C("full", "push"), top=[lab(600, 130, "consejo de guerra", w(81, "consejo"), 54, box=True), src(*POL("37"), w(81, "Polibio"))], name="f_consejo")
CU(L1(82), PO, "dormido_s", "via@overcast", 88, "chained", .92, look="cam", eyes="wide", brow="fear", mouth="open", top=[bt(["FUSTUARIUM"], w(82, "fustuario", dt=-.2), 104, 930)], gags=[sfx(wt(82, "fustuario"), "drums:1.2", .5)], name="f_fustuario")
X(L1(83), PO, "via@overcast", [fig("tribuno", 700, 1010, 520, 28, "tap", at=w(83, "ligeramente", dt=-.1), wp="club", look=40), fig("dormido_s", 1120, 1020, 500, 120, "mourn", look=150, eyes="wide", brow="fear")], under=mass("tun", 12, 3, "via", 420, 1500, 720, 830, 90, "idle", k=.95), cam=C("full", "push"), name="f_toca")
X(L1(84), PO, "via@overcast", [fig("dormido_s", 960, 985, 480, 90, "mourn", fall_at=w(84, "caían", dt=.3), fall_back=False, eyes="wide", brow="fear")] + [fig(K12("tun", i), x, g, h, ps, a, wp="club" if a == "club" else None, t0=0, off=i * .23, per=p_, route=None, look=None, brow="angry") for i, (x, g, h, ps, a, p_) in enumerate(((560, 1010, 480, 20, "club", .95), (1370, 1010, 480, 160, "club", 1.05), (700, 1050, 520, 310, "club", 1.0), (1230, 1055, 520, 232, "club", .9), (360, 960, 440, 24, "stone", 1.5), (1580, 960, 440, 156, "stone", 1.7)))], under=mass("tun", 12, 3, "via", 380, 1540, 720, 850, 90, "shout", k=.95), over=[volley14([(Ab(L0(84) + 1.8 + i * .42), 380 + (i % 2) * 1180, 620, 900 + (i % 3) * 60, 930, .45, "piedra") for i in range(8)])], cam=C("wide", "handheld"), gags=[sfx(wt(84, "señal"), "crowd:2", .5), sfx(wt(84, "palos"), "chop:1.6", .35)], name="f_palos")
X(L1(85), PO, "via@overcast", [fig("dormido_s", 1210, 930, 480, 0, "idle", fall_at=-9, fall_back=True)] + grp("tun", [(420, 1030), (1560, 1030)], "via", [50, 130], "idle", 8, k=1.0, wp="club", look={"each": [20, 160]}, brow="sad"), cam=C("full", "pull"), name="f_moria")
X(cut(86, "no podía"), PO, "cerro14@overcast", [fig("dormido_h", 960, 1000, 480, 90, "hurt", look="cam")], cam=C("full", "push"), name="f_destrozada")
X(cut(86, "y nadie"), PO, "aldea_it@sunset", [fig("dormido_h", 620, 1030, 480, 300, "idle", route=[(500, 1060), (760, 880)], hz=583, carry="sad")] + grp("civ", [(1180, 830)], "aldea_it", 100, "refuse", 3, k=1.05, at=1.0), cam=C("wide", "push"), name="f_tierra")
X(L1(86), PO, "aldea_it@sunset", [fig("padre", 1330, 1000, 500, 130, "refuse", at=.5, look=150, brow="sad"), fig("madre", 1590, 985, 470, 120, "mourn"), fig("dormido_h", 720, 1030, 500, 46, "kneel", look=30, brow="sad")], cam=C("full", "push"), name="f_casa")
X(L1(87), PO, "via@overcast", [fig("optio150", 960, 1020, 530, 86, "idle", look=[(0, 60), (1.0, "cam")], brow="worried", wp="hasta")], under=mass("tun", 8, 2, "via", 560, 1360, 720, 800, 90, "idle", k=.95), cam=C("full", "push"), name="f_no_limitaba")
X(L1(88), PO, "tienda_rom", [fig("optio150", 1120, 1020, 560, 112, "bow", look=140, brow="sad", wp=None), fig("tribuno", 700, 1010, 570, 52, "point", say=True, el=.80, look=40, brow="angry"), fig("cent150", 1520, 1000, 550, 130, "idle", look=150)], cam=C("full", "push"), top=[lab(960, 130, "el oficial también respondía", w(88, "también", dt=-.2), 50, box=True)], name="f_oficial")
CU(L1(89), PO, "tribuno", "via@overcast", 90, "idle", .98, brow="angry", mouth="grim", look="cam", name="f_mensaje")
X(L1(90), PO, "adarve14@bluehour", [fig("dormido", 960, 1030, 540, 88, "doze")], over=[crossed(960, 620, 170, w(90, "descuido"))], cam=C("full", "push"), name="f_descuido")
X(L1(91), PO, "via@night", sleeper(560, 820, 440, K12("tun", 6), 0) + sleeper(1370, 840, 450, K12("tun", 7), 180, (96, 78, 66)) + sleeper(980, 980, 540, K12("tun", 9), 0, (110, 70, 56)), cam=C("wide", "pull"), name="f_todos")
X(L1(92), PO, "via@overcast", grp("tun", [(330, 1010), (640, 1030), (960, 1035), (1280, 1030), (1590, 1010)], "via", [76, 83, 90, 97, 104], "idle", 10, k=1.02, look="cam", wp="club", brow="angry", mouth="grim"), under=mass("tun", 12, 3, "via", 380, 1540, 720, 850, 90, "idle", k=.95), cam=C("wide", "push"), name="f_participaban")

# =================================================================== 93–124  Cecina, Arminio e Inguiomero
hostx(L1(93), "refuse", .82, 84, at=.5, mouth="talk", brow="raised", name="host_maquinas")
CU(L1(94), GE, K12("leg15", 1), "adarve14@night", 88, "idle", 1.0, eyes="wide", brow="fear", mouth="grit", look=[(0, 60), (.7, "cam")], wp=None, sh=None, focus=(.5, .35), name="t_miedo")
X(L1(95), 110, "scrib", [tbl(960, 1030, 600, .95), fig("tacito", 960, 1000, 590, 88, "write", look=None)], tags=[("Cornelio Tácito", "historiador romano", wt(95, "Tácito"))], cam=C("full", "push"), name="t_tacito")
X(L1(96), GE, ("map", "germania14"), over=[pls(*mp("germania14", 7.6, 52.05), w(96, "Germania"))], stamps=[(["año 15 d. C."], a0(96, .1), 960, 130, 62)], cam=C("wide", "push", None, (.55, .45)), name="t_mapa")
X(cut(97, "regresa"), GE, "llano14@overcast", [Rider3("cecina", 930, 1000, 440, 58, "stand", coat="grey", cloth=(150, 36, 36), look="cam", wp=None)] + grp("leg15", [(430, 1010), (1500, 1010)], "llano14", [72, 108], "idle", 0, k=.95, look="cam"), tags=[("Aulo Cecina", "cuarenta años de servicio", wt(97, "Aulo"))], cam=C("full", "push"), name="t_cecina")
X(L1(97), GE, "pontes@overcast", [Rider3("cecina", 960, 640, 180, 90, "walk", route=[(985, 640), (945, 900)], hz=440, coat="grey", cloth=(150, 36, 36), wp=None, pace=.8)] + [fig(K12("leg15", i), x, 560, 80, 90, "idle", route=[(x, 560), (x2, 760)], hz=440, pace=1) for i, (x, x2) in enumerate(((975, 900), (1010, 1010)))], under=[lambda pen, t, D: crowd(pen, t, [(K12("leg15", i), 985 + (i % 3 - 1) * (26 + i * 4) - i * 4, 476 + i * 9 + t * 10, 34 + i * 5 + t * 5, 90, "idle", dict(march="walk")) for i in range(12)], "overcast")], cam=C("wide", "push"), top=[lab(960, 130, "de vuelta hacia el Rin", w(97, "Rin", dt=-.5), 52, box=True)], gags=[sfx(wt(97, "regresa"), "march:2.6", .35)], name="t_regresa")
X(cut(98, "el jefe"), GE, "selva@overcast", [fig("arminio", 960, 1020, 550, 86, "idle", look=[(0, 50), (.5, "cam")], brow="angry", wp=None)] + grp("ger", [(470, 1000), (1460, 1000)], "selva", [64, 116], "idle", 1, k=.95), tags=[("Arminio", "jefe de los queruscos", wt(98, "Arminio") + .1)], cam=C("full", "push"), name="t_arminio")
X(L1(98), 9, "selva@storm", [*grp("leg15", [(640, 1010), (900, 1030)], "selva", [200, 220], "guard", 2, k=.95, fall_at={"each": [w(98, "tres", dt=.2), None]}), *grp("ger", [(300, 1020), (1290, 1000), (1560, 1020)], "selva", [20, 200, 196], "thrust", 4, k=1.0, off=OS)], over=[rainfx(120)], under=mass("ger", 10, 2, "selva", 420, 1500, 560, 640, 90, "shout", k=.9), stamps=[(["Teutoburgo, año 9"], wt(98, "Teutoburgo") - .6, 960, 130, 58)], cam=C("wide", "handheld"), gags=[sfx(wt(98, "aniquilado"), "swords:1", .4), sfx(wt(98, "tres"), "swords:3", .4)], name="t_teutoburgo")
X(cut(99, "los romanos"), GE, "pontes@storm", grp("leg15", [(560, 1010), (940, 1030), (1330, 1010)], "pontes", [72, 88, 106], "hurt", 6, k=.95, wp={"each": [None, "pilum", None]}, sh=None, look="cam"), over=[rainfx(90)], cam=C("wide", "handheld"), gags=[sfx(L0(99), "rain:3", .25)], name="t_pantanos")
X(L1(99), GE, "puerta@storm", grp("leg15t", [(420, 1010), (800, 1035), (1500, 1010)], "puerta", [58, 80, 118], "chop", 0, k=1.02, wp="dolabra") + [fig(K12("leg15t", 4), 1160, 1030, 440, 100, "carry", item="bundle", look="cam")], over=[rainfx(70)], cam=C("full", "push"), name="t_montan")
X(L1(100), GE, "via@night", [Rider3(None, 900, 760, 300, 90, "gallop", coat="black", cloth=None, route=[(1010, 740), (900, 1060)], hz=584, pace=.55), fig(K12("leg15t", 6), 620, 980, 440, 40, "refuse", at=1.0, fall_at=w(100, "derriba", dt=-.1), fall_back=True, eyes="wide"), fig(K12("leg15t", 7), 1260, 1000, 450, 130, "idle", fall_at=w(100, "derriba", dt=.3), fall_back=True, eyes="wide"), fig(K12("leg15t", 8), 1560, 960, 420, 130, "refuse", at=.8, eyes="wide")], over=[glow(330, 720, 260, 50), fire([(330, 780, 60)])], cam=C("wide", "handheld"), gags=[sfx(L0(100) + .6, "gallop:4", .55)], name="t_caballo")
CU(L1(101), GE, K12("leg15t", 9), "via@night", 86, "shout", .88, eyes="wide", brow="fear", mouth="scream", top=[lab(960, 960, "¡Los germanos!", w(101, "germanos", dt=-.3), 70, RED_, box=True)], gags=[sfx(L0(101), "crowd:1", .5)], name="t_grita")
X(L1(102), GE, "via@night", rush("leg15t", 8, "via", 560, 1360, 700, 1060, start=10, k=1.0, seed=12, brow="fear", eyes="wide", mouth={"each": ["scream", "open", "shout"]}), over=[gateframe], cam=C("wide", "handheld", "low"), gags=[sfx(L0(102), "march:2", .5), sfx(L0(102) + .3, "crowd:4", .45)], name="t_cunde")
X(cut(103, "se tumba"), GE, "via@night", [fig("cecina", 960, 1030, 540, 270, "block_gate", look=250)] + [fig(K12("leg15t", 10 + i), x, 760, 180, 90, "idle", route=[(x, 760), (x2, 900)], hz=584, run=True, brow="fear", eyes="wide") for i, (x, x2) in enumerate(((800, 620), (960, 900), (1120, 1290)))], over=[gateframe], cam=C("full", "push"), name="t_extraordinario")
X(L1(103), GE, "via@night", [fig(K12("leg15t", 10 + i), x, 800, 220, 90, "idle", route=[(x, 800), (x2, 925)], hz=584, run=True, pace=1.3, end_act="refuse", brow="fear", eyes="wide") for i, (x, x2) in enumerate(((760, 560), (900, 830), (1040, 1120), (1180, 1400)))] + [fig("cecina", 1240, 1020, 560, 0, "idle", fall_at=w(103, "se tumba", dt=.1), fall_back=True, eyes="open", mouth="shout", brow="angry", dirt=False)], over=[gateframe], cam=C("wide", "push"), top=[src(*TAC("66"), w(103, "suelo"), y=1010)], name="t_tumba")
X(L1(104), GE, "via@night", [fig(K12("leg15t", 10 + i), x, 925, 400, ps, "idle", look=lk, eyes="wide", brow="worried", mouth="open") for i, (x, ps, lk) in enumerate(((560, 76, 60), (830, 84, 90), (1120, 96, 100), (1400, 108, 120)))] + [fig("cecina", 1230, 1020, 560, 0, "idle", fall_at=-9, fall_back=True, eyes="open", mouth="shout", brow="angry", dirt=False)], over=[gateframe], cam=C("medium", "push", None, (.5, .72)), name="t_por_encima")
X(L1(105), GE, "via@night", grp("leg15t", [(420, 1000), (780, 1025), (1140, 1025), (1500, 1000)], "via", [74, 84, 96, 106], "mourn", 10, k=1.02, look="cam", eyes="half"), over=[gateframe], cam=C("full", "push"), name="t_detienen")
X(L1(106), GE, "via@night", [fig(K12("cen15", 0), 800, 1020, 520, 68, "talk", wp=None, look=50), fig("optio15", 1200, 1020, 510, 112, "refuse", at=.8, wp=None, look=130)] + grp("leg15t", [(380, 1000), (1600, 1000)], "via", [52, 128], "idle", 14, k=1.0), over=[torches([(690, 560, 12), (1230, 560, 12)])], cam=C("full", "push"), top=[lab(960, 130, "¡era solo un caballo!", w(106, "falsa", dt=-.3), 54, box=True)], name="t_falsa")
X(L1(107), GE, "via@bluehour", grp("leg15", [(420, 1010), (780, 1030), (1140, 1030), (1500, 1010)], "via", [78, 86, 94, 102], "idle", 0, k=1.02, look="cam"), under=mass("leg15", 10, 3, "via", 420, 1500, 700, 800, 90, "idle", k=.95), cam=C("wide", "push"), name="t_orden")
hostx(L1(108), "talk", .88, 82, brow="raised", name="host_interesante")
X(cut(109, "quedarse"), GE, "tienda_rom", [fig("cecina", 960, 1010, 590, 86, "talk", look="cam", brow="focused")] + grp(K12("cen15", 1), [(460, 1020)], "tienda_rom", 52, "idle", k=.98, look=40, wp=None) + [fig("optio15", 1460, 1020, 560, 130, "idle", look=140, wp=None)], key="candle", cam=C("full", "push"), name="t_reune")
X(cut(109, "y entonces"), GE, "puerta@bluehour", grp("leg15", [(440, 1010), (800, 1035), (1160, 1035), (1500, 1010)], "puerta", [300, 284, 258, 240], "guard", 4, k=1.02, wp="gladius"), under=walk("puerta", [-12, 12], "leg15", 270, "guard", 1), cam=C("wide", "push"), top=[lab(960, 130, "quietos dentro…", w(109, "dentro"), 56, box=True)], name="t_quietos")
X(L1(109), GE, "pext@dawn", rush("leg15", 5, "pext", 860, 1060, 800, 1320, k=.66, pace=1.35, start=1, seed=5, t0=0, wp="gladius", hmax=600), cam=C("wide", "push", "low"), top=[lab(960, 130, "…y salir con todo", w(109, "salir", dt=-.1), 60, RED_, box=True)], gags=[sfx(wt(109, "salir"), "crowd:3", .4)], name="t_salir")
CU(L1(110), GE, "cecina", "tienda_rom", 80, "shout", .82, wp="gladius", look="cam", brow="angry", mouth="talk", top=[src(*TAC("67"), w(110, "espada", dt=-.4))], name="t_espada")
X(L1(111), GE, "selva@night", [fig("arminio", 660, 1010, 540, 54, "talk", look=40, wp=None), fig("inguiomero", 1280, 1010, 530, 126, "refuse", at=1.2, look=140, wp=None, mouth="talk")] + grp("gern", [(960, 960)], "selva", 90, "idle", 1, k=.9, look="cam"), over=[fire([(960, 1060, 90)]), glow(960, 900, 420, 60)], cam=C("full", "push"), gags=[sfx(L0(111), "fire:3", .25)], name="t_discuten")
X(cut(112, "y atraparlos"), GE, "pontes@night", [fig("arminio", 620, 1020, 520, 60, "point", el=.72, side=.2, say=True, look="cam")], under=[lambda pen, t, D: crowd(pen, t, [(K12("leg15", i), 985 - i * 7 + (i % 2) * 34, 520 + i * 22, 50 + i * 8, 90, "idle", dict(march="walk")) for i in range(7)], "bluehour")], cam=C("wide", "push"), top=[lab(1250, 130, "dejarlos salir…", w(112, "salgan", dt=-.3), 50, box=True)], name="t_plan")
X(L1(112), GE, "pontes@night", grp("ger", [(330, 1010), (640, 1030)], "pontes", [30, 40], "thrust", 8, k=.95, off=OS) + grp("ger", [(1600, 1010)], "pontes", [152], "thrust", 11, k=.95) + [fig(K12("leg15", 8), 960, 985, 400, 110, "guard", wp="gladius"), fig(K12("leg15", 9), 1190, 1010, 410, 60, "guard", wp="gladius", fall_at=w(112, "nuevo", dt=.3))], cam=C("wide", "handheld"), gags=[sfx(wt(112, "atraparlos"), "swords:2", .35)], name="t_pantano_otra")
X(cut(113, "asaltar"), GE, "selva@night", [fig("inguiomero", 960, 1015, 550, 88, "talk", look="cam", wp=None, brow="angry")] + grp("ger", [(450, 1000), (1480, 1000)], "selva", [62, 118], "idle", 2, k=.95), over=[fire([(680, 1050, 60), (1250, 1050, 60)])], tags=[("Inguiomero", "tío de Arminio", wt(113, "Inguiomero"))], cam=C("full", "push"), name="t_inguiomero")
X(L1(113), GE, "ext_a@night", [fig("inguiomero", 620, 1030, 500, 300, "point", el=.86, wp=None)] + grp("ger", [(1180, 1030), (1500, 1030)], "ext_a", [262, 250], "shout", 4, k=1.05), under=mass("ger", 16, 3, "ext_a", 0, 1920, 820, 920, 270, "idle", k=.62), cam=C("wide", "push"), name="t_asaltar")
CU(L1(114), GE, "inguiomero", "selva@night", 84, "idle", .95, mouth="laugh", eyes="happy", brow="raised", look="cam", name="t_facil")
X(L1(115), GE, "ext_a@dawn", rush("ger", 7, "ext_a", 300, 1640, 1050, 800, start=3, k=.96, seed=8, spread=.7), under=mass("ger", 16, 3, "ext_a", 100, 1820, 760, 820, 270, "idle", k=.6, march="run"), cam=C("wide", "handheld"), gags=[sfx(L0(115), "crowd:5", .5)], name="t_lanzan")
X(L1(116), GE, "foso@dawn", inditch([-4.4, -2.2, 0, 2.2, 4.4], "ger", ["dump", "pull", "dump", "dump", "pull"], 6, wp=None, sh=None, item={"each": ["bundle", "sod"]}) + inditch([-3.2, 1.1], "ger", "climb", 14, y=1.1, z=-.05, wp=None, sh=None), under=wall("foso", [-6.5, -3, 0, 3, 6.5], "leg15", 90, "idle", 0, wp="pilum"), cam=C("wide", "push"), gags=[sfx(L0(116), "chop:2", .25)], name="t_rellenar")
X(L1(117), GE, "puerta@dawn", [fig(K12("cor15", 0), 960, 1025, 540, 66, "cornu", look=66), fig("cecina", 480, 1010, 500, 60, "point", el=1.0, look="cam", mouth="shout")] + grp("leg15", [(1500, 1010)], "puerta", 112, "idle", 5, k=1.02, wp="gladius"), cam=C("full", "push"), gags=[sfx(wt(117, "suena") - .1, "cornu:1", .55)], name="t_senal")
X(cut(118, "y los romanos"), GE, "intv@dawn", [fig(K12("cor15", 1), 620, 1020, 500, 64, "tuba", look=64)] + grp("leg15", [(1100, 1020), (1460, 1010)], "intv", [92, 106], "shout", 6, k=1.02, wp="gladius"), cam=C("full", "push"), gags=[sfx(wt(118, "trompetas") - .2, "tuba:2", .5)], name="t_trompetas")
X(L1(118), GE, "pext@dawn", rush("leg15", 7, "pext", 840, 1080, 790, 1320, k=.66, pace=1.35, start=4, seed=9, wp="gladius", hmax=600, spread=1.6), cam=C("wide", "handheld", "low"), gags=[sfx(wt(118, "lanzan") - .4, "crowd:6", .55), sfx(wt(118, "retaguardia"), "swords:4", .45)], top=[src(*TAC("68"), w(118, "retaguardia", dt=-.3))], name="t_retaguardia")
X(L1(119), GE, "foso@morning", inditch([-4.5, -2.6, -.6, 1.6, 3.6], "ger", ["guard", "parry", "climb", "guard", "parry"], 12, psi=[300, 80, 270, 100, 250], fall_at={"each": [None, w(119, "foso"), None, w(119, "muralla"), None]}) + grp("leg15", [(250, 1075), (1090, 1090), (1700, 1075)], "foso", [300, 270, 244], "thrust", 1, k=.80, wp="gladius", off=OS), under=wall("foso", [-7, -3.4, 0, 3.4, 7], "leg15", 90, "throw", 2, per=1.9, off=OS, wp="pilum"), cam=C("wide", "handheld"), gags=[sfx(L0(119) + .5, "swords:5", .45), sfx(wt(119, "pegados"), "swords:6", .45)], name="t_atrapados")
X(L1(120), GE, "ext_a@morning", grp("ger", [(420, 1020), (980, 1000), (1500, 1030)], "ext_a", [100, 80, 120], "idle", 14, k=1.0, fall_at={"each": [a0(120, .1), a0(120, .5), None]}, route={"each": [None, None, [(1380, 900), (1620, 1060)]]}, hz=619) + grp("leg15", [(700, 960), (1230, 960)], "ext_a", [84, 96], "thrust", 8, k=1.0, wp="gladius"), cam=C("wide", "handheld"), name="t_derrota")
X(L1(121), GE, "selva@morning", [Rider3("arminio", 960, 800, 340, 90, "gallop", route=[(1000, 640), (900, 1060)], hz=430, coat="black", cloth=(90, 62, 46), wp=None, pace=.8)], cam=C("wide", "handheld"), gags=[sfx(L0(121), "gallop:1.9", .5)], name="t_escapa")
X(L1(122), GE, "selva@morning", [fig("inguiomero_h", 960, 1020, 530, 88, "hurt", look="cam", wp=None), fig(K12("ger", 16), 560, 1020, 510, 70, "comrade", sd=1, wp=None, sh=None, mouth="grim", eyes="half", brow="worried"), fig(K12("ger", 17), 1370, 1010, 500, 112, "idle", wp=None, sh=None, look=140, brow="worried")], cam=C("full", "push"), name="t_herido")
hostx(cut(123, "el campamento"), "talk", .90, 80, brow="focused", name="host_trampa")
X(L1(123), GE, "foso@day", wall("foso", [-7, -3.4, 0, 3.4, 7], "leg15", 90, "guard", 2, wp="pilum"), cam=C("wide", "push"), top=[lab(960, 900, "no solo te para…", w(123, "no solo"), 60, box=True)], name="t_para")
X(L1(124), GE, "parch", under=[profile14()], acts=[Clip(K12("ger", 4), 776, 690 + 1.72 * 150, 255, 20, "climb", 2000, wp=None, sh=None, eyes="wide", brow="fear"), fig(K12("leg15", 3), 300, 690, 258, 8, "thrust", wp="gladius"), Clip(K12("leg15", 5), 1170, 392, 250, 172, "throw", 2000, wp="pilum", per=1.6)], key="paper", cam=C("wide", "push", None, (.45, .5)), top=[lab(760, 1000, "…te atrapa contra su muralla", w(124, "atrapa"), 56, RED_, box=True)], name="t_atrapa")

# =================================================================== 125–156  Quinto Cicerón y César
X(L1(125), GA, ("map", "galia14"), over=[pls(*CIC, a0(125, .2))], cam=C("medium", "push", None, (.5, .5)), top=[lab(960, 960, "invierno del 54 a. C.", w(125, "principio"), 54, box=True)], name="q_volvamos")
X(cut(126, "y la historia"), GA, "via54@overcast", [fig("qcicero", 960, 1015, 540, 86, "proud", look="cam")] + grp("leg54c", [(440, 1010), (1480, 1010)], "via54", [72, 108], "idle", 0, k=1.05, look="cam"), over=[snowfx(50)], tags=[("Quinto Cicerón", "legado de César", wt(126, "Quinto"))], cam=C("full", "push"), name="q_ciceron")
X(L1(126), GA, "tienda_rom", [tbl(960, 1035, 600, .95), fig("cesar", 960, 1000, 600, 88, "write", look=None)], tags=[("Julio César", "general y autor", wt(126, "Julio"))], key="candle", cam=C("full", "push"), name="q_cesar")
X(L1(127), GA, "ext_a@overcast", rush("ner", 6, "ext_a", 320, 1620, 1060, 830, start=2, k=.96, seed=5, spread=.6), under=[mass("ner", 16, 3, "ext_a", 60, 1860, 770, 830, 270, "idle", k=.6, march="run"), *wall("ext_a", [-14, -9, 9, 14], "leg54", 90, "throw", 1, per=2.0, off=OS)], over=[snowfx(60)], cam=C("wide", "handheld"), gags=[sfx(L0(127), "crowd:7", .5), sfx(wt(127, "atacaron"), "swords:1", .35)], name="q_atacan")
two(L1(128), GA, "pext_c@overcast", ("jefe_n", "offer", dict(wp=None, mouth="talk")), ("qcicero", "idle", dict(brow="skeptic")), size=.60, focus=(.5, .6), name="q_pactada")
X(L1(129), GA, "pext_c@overcast", [fig("qcicero", 960, 1025, 560, 88, "refuse", at=.8, look="cam", brow="focused", mouth="talk")] + grp("leg54", [(470, 1010), (1450, 1010)], "pext_c", [74, 106], "guard", 2, k=1.15, look="cam"), top=[cite([("«No es costumbre del pueblo romano", w(129, "costumbre", dt=-.3)), ("aceptar condiciones", w(129, "aceptar", dt=-.1)), ("de un enemigo armado»", w(129, "enemigo", dt=-.3))], 46, 180), src(*CAE("41"), w(129, "pueblo"))], cam=C("full", "push"), name="q_respuesta")
X(L1(130), GA, "inv_gal@overcast", [fig("jefe_n", 960, 1010, 520, 70, "think", look=50, wp=None)] + grp("ner", [(480, 1020), (1440, 1020)], "inv_gal", [58, 122], "idle", 6, k=.98, wp=None, sh=None), cam=C("full", "push"), name="q_aprendieron")
X(cut(131, "construyeron"), GA, "inv_gal@overcast", [fig(K12("leg54h", 1), 620, 1025, 490, 56, "chained", look=40, wp=None, sh=None), fig(K12("leg54h", 2), 860, 1010, 480, 66, "point", el=.62, wp=None, sh=None, look=50), fig("jefe_n", 1290, 1010, 520, 122, "idle", look=140, wp=None, brow="raised")], cam=C("full", "push"), top=[lab(740, 130, "prisioneros romanos", w(131, "prisioneros"), 50, box=True)], name="q_prisioneros")
X(cut(131, "una empalizada"), GA, "inv_gal@overcast", grp("ner", [(360, 1005), (720, 1030), (1090, 1030), (1450, 1005)], "inv_gal", [58, 76, 102, 120], "dig", 9, k=1.0, wp=None, sh=None), under=mass("ner", 14, 4, "inv_gal", 60, 1860, 600, 780, 84, "dig", k=.8, wp=None, sh=None), cam=C("wide", "push"), gags=[sfx(wt(131, "construyeron"), "chop:3", .35)], name="q_construyen")
X(cut(131, "en un circuito"), GA, "parch", under=[profile14(w(131, "foso", dt=-.1), w(131, "empalizada", dt=-.2), w(131, "empalizada", dt=.2))], key="paper", cam=C("wide", None), top=[lab(1440, 190, "11 pies", w(131, "once"), 64, RED_, box=True), lab(560, 900, "13 pies", w(131, "trece", dt=-.1), 64, RED_, box=True)], name="q_medidas")
X(L1(131), GA, "cerco@overcast", over=[lambda pen, t, D: (lambda u: pen.line([at3("cerco", math.cos(a) * 132, 4, math.sin(a) * 128)[:2] for a in [2 * math.pi * i / 80 * u - 1.57 for i in range(81)]], (206, 60, 40), 12) if u > .01 else None)(ease_io(prog(t, lo(w(131, "circuito")), lo(w(131, "millas", dt=.4)))))], cam=C("wide", "push"), top=[lab(960, 110, "10 millas de muralla", w(131, "diez"), 58, box=True), lab(960, 985, "en menos de tres horas", w(131, "menos", dt=-.1), 58, RED_, box=True), src(*CAE("42"), w(131, "millas"), y=880)], name="q_cerco")
X(L1(132), GA, "ext_b@overcast", [Prop3(420, 1000, 620, siege14), Prop3(1480, 980, 590, lambda rig, t: siege14(rig, t, 262))] + grp("ner", [(760, 1035), (1010, 1045), (1230, 1030)], "ext_b", [284, 270, 256], "pull", 12, k=.98, wp=None, sh=None), cam=C("wide", "push", "low"), gags=[sfx(L0(132), "rumble:2", .3)], name="q_torres")
X(cut(133, "y dardos"), GA, "inv_gal@sunset", grp("ner", [(430, 1010), (940, 1030), (1450, 1010)], "inv_gal", [64, 84, 104], "sling", 5, k=1.0, sh=None, hot=True), over=[volley14([(Ab(L0(133) + 1.2 + i * .5), 500 + (i % 3) * 480, 620, 700 + i * 330, -240, .7, "barro") for i in range(5)]), fire([(690, 1000, 70), (1210, 1000, 70)])], cam=C("full", "push"), top=[src(*CAE("43"), w(133, "séptimo"))], gags=[sfx(wt(133, "bolas"), "arrows:4", .4), sfx(L0(133), "wind:4", .35)], name="q_bolas")
X(L1(133), GA, "via54@sunset", over=[rain14(16, a0(133, 3.3), w(133, "techo", dt=.2), (200, 1720, 600, 800), ("barro", "antorcha", "barro"), 6, x0=(500, 1500), y0=(-160, -40), fl=.8), fire([(330, 640, 60), (1590, 640, 70)])], acts=[fig(K12("leg54c", 6), 960, 1015, 440, 90, "look_far", wp=None, sh=None, brow="fear")], cam=C("wide", "push"), gags=[sfx(wt(133, "encendidos"), "arrows:5", .4)], name="q_techo")
X(L1(134), GA, "via54@sunset", rush("leg54t", 3, "via54", 800, 1120, 760, 1010, start=6, k=1.0, seed=3), over=[glow(400, 600, 520, 80), glow(1540, 600, 520, 80), fire([(170, 660, 230), (430, 600, 160), (640, 570, 90), (1300, 575, 90), (1500, 610, 170), (1760, 670, 240)]), smoke([(300, 480, 160), (1620, 480, 170)], 150, (84, 78, 78))], cam=C("wide", "handheld"), gags=[sfx(L0(134), "fire:2", .7)], name="q_arder")
X(L1(135), GA, "foso@sunset", inditch([-5, -3, 3, 5], "ner", ["thrust", "throw", "thrust", "throw"], 14, off=OS) + inditch([-2, .2, 2.2], "ner", "climb", 19, y=1.2, z=-.05, wp=None, sh=None), under=wall("foso", [-7.6, -5, -2.4, .2, 2.8, 5.4, 8], "leg54", 90, "rstab", 3, off=OS, wp="gladius"), over=[smoke([(400, 250, 150), (1500, 240, 160)], 130, (90, 84, 84))], cam=C("wide", "handheld"), gags=[sfx(L0(135), "swords:7", .45), sfx(wt(135, "abandonaron"), "swords:8", .4)], name="q_muralla")
X(L1(136), GA, "puerta@sunset", grp("leg54h", [(520, 1015), (1400, 1015)], "puerta", [[(0, 270), (1.4, 60)], [(0, 262), (1.8, 120)]], "guard", 4, k=1.05, wp="gladius") + [fig(K12("leg54", 7), 960, 1030, 450, 88, "idle", look=[(0, 120), (1.2, "cam")], brow="sad", mouth="grit")], under=walk("puerta", [-13, -9, 9, 13], "leg54", 270, "thrust", 4, off=OS, wp="gladius"), over=[fire([(200, 880, 150), (1740, 880, 160)]), glow(200, 820, 420, 70), glow(1740, 820, 420, 70)], cam=C("wide", "push"), gags=[sfx(L0(136), "fire:4", .5), sfx(wt(136, "Combatían") + .4, "swords:9", .35)], name="q_pertenencias")
X(cut(137, "que competían"), GA, "puerta@overcast", [fig("pulon", 660, 1020, 540, 62, "idle", look=[(0, "cam"), (2.2, 30)], brow="angry", mouth="smirk"), fig("voreno", 1260, 1020, 530, 118, "idle", look=[(0, "cam"), (2.2, 150)], brow="angry", mouth="smirk")], tags=[("Pulón y Voreno", "centuriones rivales", wt(137, "Pulón"))], cam=C("full", "push"), top=[src(*CAE("44"), w(137, "César"))], name="q_pulon_voreno")
two(L1(137), GA, "puerta@overcast", ("pulon", "point", dict(say=True, el=.76, wp=None, sh=None, brow="angry")), ("voreno", "proud", dict(brow="skeptic", wp=None, sh=None)), size=.60, focus=(.5, .55), name="q_compiten")
X(cut(138, "y cada uno"), GA, "ext_a@overcast", [fig("pulon", 760, 1000, 440, 66, "idle", route=[(930, 830), (640, 1030)], hz=619, run=True), fig("voreno", 1160, 1000, 430, 108, "idle", route=[(1000, 830), (1250, 1030)], hz=619, run=True, t0=.4)], under=[*wall("ext_a", [-12, -6, 6, 12], "leg54", 90, "cheer", 1)], cam=C("wide", "handheld"), gags=[sfx(L0(138) + .4, "crowd:8", .4)], name="q_salen")
X(L1(138), GA, "inv_gal@overcast", [fig("pulon", 760, 1000, 500, 24, "parry", wp="gladius", brow="angry"), fig("voreno", 1010, 1030, 510, 20, "thrust", off=.2), *grp("ner", [(1330, 1005), (1590, 1025)], "inv_gal", [196, 204], "thrust", 10, k=1.0, off=OS, fall_at={"each": [w(138, "vida"), None]}), fig(K12("ner", 14), 420, 1010, 480, 22, "thrust", fall_at=w(138, "salvando"), fall_back=True)], over=[sparks([(1180, 700)]), snowfx(40)], cam=C("wide", "handheld"), gags=[sfx(wt(138, "acabó"), "swords:10", .45), sfx(wt(138, "salvando"), "swords:11", .45)], name="q_salvando")
X(L1(139), GA, "puerta@golden", [fig("pulon", 760, 1020, 540, 80, "comrade", sd=1, wp=None, sh=None, look="cam", dirt=True), fig("voreno", 1070, 1020, 530, 96, "comrade", sd=-1, wp=None, sh=None, look="cam", dirt=True)] + grp("leg54", [(340, 990), (1560, 990)], "puerta", [64, 116], "cheer", 8, k=1.02), cam=C("full", "push"), name="q_mejor")
X(cut(140, "escondido"), GA, "bosque14@night", [fig("esclavo", 960, 800, 360, 90, "idle", route=[(1000, 700), (900, 1030)], hz=430, run=True, wp="framea", brow="fear", look="cam")], over=[torches([(300, 560, 9), (1640, 570, 9)])], cam=C("wide", "handheld"), name="q_esclavo")
X(L1(140), GA, "parch", over=[lambda pen, t, D: (pen.line([(300, 620), (1620, 420)], OUT, 46), pen.line([(300, 620), (1620, 420)], (176, 130, 80), 34), pen.poly([(1610, 396), (1610, 448), (1800, 396)], fill=(176, 182, 192), outline=OUT, w=6)), lambda pen, t, D: (lambda u: pen.poly([(760 + 180 * u, 510 - 27 * u), (1120 + 180 * u, 455 - 27 * u), (1128 + 180 * u, 500 - 27 * u), (768 + 180 * u, 555 - 27 * u)], fill=(236, 216, 166), outline=OUT, w=5))(1 - ease_io(prog(t, .1, 1.1)))], key="paper", cam=C("wide", None), top=[lab(960, 800, "el mensaje, dentro de la jabalina", w(140, "jabalina", dt=-.6), 54, box=True), src(*CAE("45"), w(140, "jabalina", dt=-.6))], name="q_jabalina")
X(cut(141, "atada"), GA, "tienda_rom", [tbl(700, 1035, 600, .8), fig("cesar", 700, 1000, 590, 84, "write", look=None)], key="candle", over=[carta14(1400, 480, 290, ["ΚΑΙΣΑΡ", "ΚΙΚΕΡΩΝΙ"], w(141, "letras", dt=-.2))], cam=C("full", "push"), top=[lab(1400, 730, "en letras griegas", w(141, "griegas", dt=-.1), 46, box=True)], name="q_griego")
X(L1(141), GA, "ext_b@bluehour", [fig(K12("cav54", 0), 560, 1030, 500, 290, "throw", at=w(141, "lanzada", dt=.1), wp="hasta", sh=None)], over=[volley14([(w(141, "lanzada", dt=.1), 640, 620, at3("ext_b", -8.6, RH + 4, 1.2)[0], at3("ext_b", -8.6, RH + 4, 1.2)[1], 1.3, "pilum")])], cam=C("wide", "push"), gags=[sfx(wt(141, "lanzada") + .2, "arrows:6", .35)], name="q_lanzada")
X(cut(142, "y un soldado"), GA, "parch", under=[lambda pen, t, D: [pen.poly([(-20, 120 + i * 190), (W + 20, 120 + i * 190), (W + 20, 296 + i * 190), (-20, 296 + i * 190)], fill=shade((150, 108, 68), .92 + .1 * (i % 2)), outline=OUT, w=6) for i in range(-1, 6)], lambda pen, t, D: [pen.line([(90 + (k * 377) % 1700, 150 + k * 61 % 880), (260 + (k * 377) % 1700, 154 + k * 61 % 880)], (112, 80, 52), 4) for k in range(26)]], over=[stuck(1180, 470, 230, a0(142, .4))], key="day", cam=C("wide", None), top=[lab(480, 900, "nadie la vio en dos días", w(142, "torre", dt=-.2), 50, box=True)], gags=[sfx(L0(142) + .4, "chop:.45", .6)], name="q_clavada")
X(L1(142), GA, "adarve14@morning", [fig(K12("leg54c", 8), 900, 1030, 540, 60, "point", el=1.02, side=-.1, wp=None, sh=None, eyes="wide", brow="raised", mouth="open", look=40), fig(K12("leg54c", 9), 430, 1010, 500, 50, "idle", look=40)], over=[lambda pen, t, D: ([pen.poly([(1250, 120 + i * 84), (W + 20, 120 + i * 84), (W + 20, 200 + i * 84), (1250, 200 + i * 84)], fill=shade((150, 108, 68), .92 + .1 * (i % 2)), outline=OUT, w=4) for i in range(4)], [pen.poly([(x, 100), (x + 46, 100), (x + 46, 900), (x, 900)], fill=(134, 94, 58), outline=OUT, w=5) for x in (1270, 1840)]), stuck(1560, 260, 100, -5)], cam=C("full", "push"), top=[lab(960, 130, "al tercer día", w(142, "tercer", dt=-.1), 56, box=True), src(*CAE("48"), w(142, "encontró", dt=-.2))], name="q_tercer_dia")
X(cut(143, "César estaba"), GA, "via54@morning", [fig("qcicero", 960, 1015, 540, 88, "read", mouth="talk", brow="raised", look=None)] + grp("leg54h", [(420, 1000), (1500, 1000)], "via54", [56, 124], "idle", 5, k=1.05, wp=None, sh=None), cam=C("full", "push"), name="q_lee")
X(L1(143), GA, "via54@morning", grp("leg54h", [(330, 1005), (640, 1030), (960, 1035), (1280, 1030), (1590, 1005)], "via54", [76, 83, 90, 97, 104], "cheer", 1, k=1.02, look="cam", wp=None, sh=None), under=mass("leg54", 10, 3, "via54", 420, 1500, 700, 800, 90, "cheer", k=.95, sh=None, wp=None), cam=C("wide", "push"), gags=[sfx(wt(143, "César"), "crowd:9", .5)], name="q_en_camino")
X(L1(144), GA, "inv_gal@overcast", grp("nern", [(560, 1010), (1360, 1010)], "inv_gal", [70, 110], "shout", 0, k=.98), under=mass("ner", 26, 8, "inv_gal", -40, 1960, 560, 900, 84, "idle", k=.78, march="walk"), cam=C("wide", "push"), top=[counter(960, 130, 0, 60000, w(144, "sesenta", dt=-.4), w(144, "mil", dt=.2), 110, suf=" galos", box=True)], gags=[sfx(L0(144), "march:5", .5), sfx(wt(144, "fueron"), "crowd:10", .35)], name="q_sesenta_mil")
X(L1(145), GA, "inv_gal@morning", [Rider3("cesar", 930, 1020, 430, 58, "stand", coat="white", cloth=(150, 36, 36), look="cam", wp=None)], under=mass("leg54", 12, 4, "inv_gal", 420, 1500, 600, 800, 90, "idle", k=.8), cam=C("full", "push"), top=[counter(960, 130, 0, 7000, w(145, "siete", dt=-.4), w(145, "mil", dt=.1), 100, suf=" romanos", box=True)], name="q_siete_mil")
X(L1(146), GA, "parch", over=[dots(640, 520, 300, 20, 10, 30, (96, 110, 70), a0(146), .5), dots(1500, 520, 35, 7, 10, 30, RED_, a0(146), .5), lambda pen, t, D: pen.poly([(1360, 400), (1640, 400), (1640, 640), (1360, 640)], fill=None, outline=(120, 84, 54), w=14) if t > lo(w(146, "campamento")) else None], key="paper", cam=C("wide", "push"), top=[lab(1640, 760, "el cebo", w(146, "cebo", dt=-.1), 70, RED_, box=True), lab(560, 840, "60.000", a0(146, .1), 54), lab(1640, 300, "7.000", a0(146, .1), 54)], name="q_cebo")
X(L1(147), GA, "mini@overcast", cam=C("wide", "push"), over=[path14([(0, -40), (0, 40)], w(147, "calles"), .8, "mini", w_=8)], top=[lab(960, 130, "pequeño y de calles estrechas", w(147, "pequeño"), 54, box=True), src(*CAE("49-51"), w(147, "débil", dt=-.4))], name="q_pequeno")
X(L1(148), GA, "pext@overcast", [Rider3(K12("cav54", i), x, g, 330, 270, "trot", route=[(x, g), (x2, 830)], hz=631, coat=c, cloth=(120, 60, 50), wp="hasta") for i, (x, g, x2, c) in enumerate(((760, 1050, 900, "bay"), (1000, 1070, 970, "black"), (1240, 1050, 1030, "grey")))], cam=C("wide", "push"), gags=[sfx(L0(148), "gallop:2.1", .45)], name="q_retirada")
X(cut(149, "fingiendo"), GA, "puerta@overcast", grp("leg54t", [(700, 985), (960, 1000), (1230, 985)], "puerta", [300, 270, 244], "dump", 8, k=.98, item="sod") + [fig(K12("leg54t", 13), 380, 1020, 440, 60, "carry", item="sod", look="cam")], under=walk("puerta", [-13, -9, 9, 13], "leg54t", 270, "hammer", 6), cam=C("wide", "push"), gags=[sfx(L0(149), "chop:3", .35)], name="q_bloquear")
X(L1(149), GA, "adarve14@overcast", grp("leg54", [(520, 1030), (960, 1035), (1400, 1030)], "adarve14", [84, 90, 98], "idle", 10, k=.92, look="cam", eyes="wide", brow="fear", mouth={"each": ["open", "smirk", "open"]}, wp=None), cam=C("full", "push"), top=[lab(960, 130, "¡qué miedo!", w(149, "fingiendo"), 54, box=True)], name="q_fingen")
X(L1(150), GA, "ext_a@overcast", grp("ner", [(420, 1025), (800, 1040), (1180, 1040), (1540, 1025)], "ext_a", [78, 86, 96, 104], "cheer", 16, k=1.05, look="cam"), cam=C("wide", "push"), name="q_caen")
X(cut(151, "empezaron"), GA, "pext_c@overcast", grp("ner", [(520, 1060), (960, 1060), (1400, 1060)], "pext_c", [282, 270, 258], "idle", 4, k=.95, route={"each": [[(440, 1070), (680, 900)], [(960, 1070), (960, 890)], [(1480, 1070), (1240, 900)]]}, hz=631), cam=C("wide", "push"), name="q_confiados")
X(L1(151), GA, "foso@overcast", inditch([-4.6, -2.8, -1, .9, 2.8, 4.6], "ner", ["dump", "pull", "dump", "dump", "pull", "dump"], 17, wp=None, sh=None) + inditch([-1.9, 1.9], "ner", "climb", 24, y=1.2, z=-.05, wp=None, sh=None), cam=C("wide", "push"), gags=[sfx(wt(151, "arrancar"), "chop:2", .35)], name="q_arrancar")
X(cut(152, "todas"), GA, "puerta_ab@morning", [fig("cesar", 620, 1015, 520, 66, "point", el=.96, say=True, look="cam", brow="angry", mouth="shout"), fig(K12("tub54", 0), 1240, 1020, 510, 104, "tuba", look=100)], cam=C("full", "push"), gags=[sfx(wt(152, "abrió") - .2, "tuba:3", .55)], name="q_abrio")
X(L1(152), GA, "mini@morning", over=[moving(q, w(152, "todas", dt=-.1), 1.1, "mini", n=6, gap=.12, r=15, col=(206, 60, 44)) for q in ([(0, -8), (0, -56)], [(0, 8), (0, 60)], [(-6, 0), (-64, 0)], [(6, 0), (64, 0)])], cam=C("wide", "push"), top=[lab(960, 130, "¡todas a la vez!", w(152, "todas"), 62, RED_, box=True)], name="q_todas")
X(cut(153, "y su caballería"), GA, "pext@morning", rush("leg54", 7, "pext", 840, 1080, 790, 1320, k=.66, pace=1.35, start=3, seed=14, wp="gladius", hmax=600, spread=1.6), cam=C("wide", "handheld", "low"), gags=[sfx(L0(153), "crowd:11", .55), sfx(L0(153) + .8, "swords:12", .4)], name="q_infanteria")
X(L1(153), GA, "inv_gal@morning", [Rider3(K12("cav54", i), x, g, h, 90, "gallop", route=[(x, g), (x2, g + 260)], hz=500, coat=c, cloth=(120, 60, 50), wp="hasta") for i, (x, g, h, x2, c) in enumerate(((700, 690, 210, 480, "bay"), (1010, 670, 200, 960, "black"), (1310, 690, 210, 1480, "chestnut")))] + [fig(K12("ner", 20 + i), x, 860, 340, 90, "idle", route=[(x, 860), (x2, 1070)], hz=500, run=True, wp=None, sh=None, brow="fear", eyes="wide") for i, (x, x2) in enumerate(((560, 420), (1480, 1640)))], cam=C("wide", "handheld"), gags=[sfx(wt(153, "caballería"), "gallop:3", .55)], name="q_caballeria")
X(L1(154), GA, "inv_gal@morning", [Prop3(x, g, 420, lambda rig, t, k=k: roma3.scutum(rig, V3(0, .03, 0), V3(.15 * (-1) ** k, 1, .30), V3(1, 0, .4), ("g1", "g2", "g3")[k % 3])) for k, (x, g) in enumerate(((420, 900), (820, 1000), (1230, 930), (1600, 1010)))] + grp("ner", [(700, 640), (960, 620), (1240, 640)], "inv_gal", 270, "idle", 23, k=.9, run=True, route={"each": [[(700, 700), (760, 580)], [(960, 690), (960, 570)], [(1240, 700), (1180, 580)]]}, hz=500, wp=None, sh=None), cam=C("wide", "push"), top=[lab(960, 130, "nadie se detuvo a luchar", w(154, "ninguno"), 54, box=True)], name="q_ninguno")
X(L1(155), GA, "pext@morning", [Rider3("cesar", 960, 1000, 440, 262, "walk", route=[(960, 1060), (955, 880)], hz=631, coat="white", cloth=(150, 36, 36), wp=None, pace=.8)] + grp("leg54h", [(520, 1010), (1420, 1010)], "pext", [60, 120], "salute", 8, k=1.0, wp=None, sh=None), cam=C("wide", "push"), name="q_llega")
X(cut(156, "ni uno"), GA, "via54@morning", [fig("cesar", 620, 1020, 530, 62, "idle", look=[(0, "cam"), (1.2, 30)], brow="sad"), fig("qcicero", 1010, 1015, 520, 110, "talk", look="cam", brow="sad")] + grp("leg54h", [(1400, 1000), (1650, 1010)], "via54", [118, 122], "hurt", 10, k=1.05, wp=None, sh=None), cam=C("full", "push"), name="q_descubrio")
X(L1(156), GA, "via54@morning", [fig(K12("leg54h", i + 12) if i != 6 else K12("leg54c", 9), 240 + i * 160, 1000 + (i % 2) * 34, 400, 76 + i * 3, "hurt" if i != 6 else "idle", look="cam", wp=None, sh=None, t_in=Ab(float(w(156, "ni uno", dt=-.2)) + i * .07)) for i in range(10)], cam=C("wide", "push"), top=[lab(960, 130, "ni 1 de cada 10 sin herida", w(156, "diez"), 60, RED_, box=True), src(*CAE("52"), w(156, "soldados"))], name="q_uno_de_diez")

# =================================================================== 157–166  Sabino y Cota
hostx(L1(157), "talk", .86, 82, brow="worried", name="host_ultima")
X(cut(158, "Sabino"), GA, ("map", "galia14"), over=[pls(*SAB, a0(158, .6))], cam=C("medium", "push", None, (.62, .46)), name="s_mapa")
X(L1(158), GA, "via54@bluehour", [fig("sabino", 680, 1015, 540, 74, "idle", look="cam"), fig("cota", 1220, 1015, 540, 106, "idle", look="cam")], over=[torches([(250, 700, 13), (1690, 710, 13)]), snowfx(50)], top=[lab(680, 250, "Sabino", w(158, "Sabino"), 56, box=True), lab(1220, 250, "Cota", w(158, "Cota"), 56, box=True)], cam=C("full", "push"), name="s_legados")
X(cut(159, "les convenció"), GA, "pext_c@overcast", [fig("ambiorix", 960, 1020, 560, 86, "talk", look="cam", mouth="smile", wp=None)] + grp("ebu", [(450, 1005), (1480, 1005)], "pext_c", [66, 114], "idle", 0, k=1.1), tags=[("Ambiórix", "rey de los eburones", wt(159, "Ambiórix") - .1)], cam=C("full", "push"), name="s_ambiorix")
two(L1(159), GA, "pext_c@overcast", ("ambiorix", "offer", dict(wp=None, mouth="talk", brow="raised")), ("sabino", "think", {}), size=.60, focus=(.5, .6), top=[lab(960, 130, "«paso libre»", w(159, "paso", dt=-.1), 60, box=True)], name="s_paso_libre")
X(L1(160), GA, "tienda_rom", [fig("cota", 760, 1015, 570, 72, "refuse", at=.3, look="cam", brow="angry", mouth="talk"), fig(K12("sig54", 1), 1290, 1015, 550, 112, "shrug", wp=None, look=140)], key="candle", cam=C("full", "push"), name="s_cota")
CU(L1(161), GA, "sabino", "tienda_rom", 84, "talk", .80, brow="angry", mouth="shout", name="s_sabino")
X(L1(162), GA, "pext@dawn", [fig(K12("leg54c", 10 + i), x, 830, 130, 90, "idle", route=[(x, 830), (x2, 1060)], hz=631, carry="sack", t0=i * .3, sh=None, wp=None) for i, (x, x2) in enumerate(((900, 600), (960, 940), (1020, 1300), (940, 780)))], over=[snowfx(60)], cam=C("wide", "push"), gags=[sfx(L0(162), "march:4.4", .4)], name="s_salen")
X(L1(163), GA, "bosque14@overcast", grp("leg54c", [(820, 800), (1060, 820)], "bosque14", [90, 96], "look_far", 14, k=.9, wp=None, sh=None, brow="fear") + grp("ebu", [(260, 990), (520, 1030), (1420, 1030), (1680, 990)], "bosque14", [24, 34, 146, 156], "idle", 3, k=1.0, t_in={"each": [w(163, "galos", dt=-.2), w(163, "galos"), w(163, "galos", dt=.1), w(163, "tendieron", dt=-.2)]}), cam=C("wide", "push"), gags=[sfx(wt(163, "galos"), "crowd:12", .5)], name="s_emboscada")
X(cut(164, "Cota"), GA, "bosque14@overcast", [fig("sabino", 960, 1010, 520, 60, "offer", look=40, fall_at=w(164, "negociación", dt=-.1), fall_back=False), fig("ambiorix", 1440, 1010, 540, 130, "idle", look=140, brow="angry", wp=None), fig(K12("ebu", 6), 620, 1000, 490, 18, "thrust", wp="framea", sh=None, per=2.4, at=w(164, "negociación", dt=-.2)), fig(K12("ebu", 7), 1230, 980, 470, 160, "idle")], cam=C("full", "push"), gags=[sfx(wt(164, "negociación"), "swords:13", .4)], name="s_asesinado")
X(cut(164, "y casi"), GA, "bosque14@overcast", [fig("cota_h", 960, 1015, 530, 80, "slash", wp="gladius", look="cam", brow="angry")] + grp("ebu", [(480, 1010), (1440, 1010)], "bosque14", [20, 160], "thrust", 8, k=1.0, off=OS), over=[sparks([(760, 700), (1170, 700)])], cam=C("full", "handheld"), gags=[sfx(wt(164, "luchando"), "swords:14", .45)], name="s_cota_lucha")
X(L1(164), GA, "bosque14@sunset", [fig("petrosidio", 1180, 1010, 500, 96, "idle", look="cam", brow="sad", mouth="grit", fall_at=w(164, "murieron", dt=.2)), *grp("leg54c", [(520, 1000), (800, 1030), (1500, 1020)], "bosque14", [70, 90, 110], "guard", 18, k=.98, wp="gladius", fall_at={"each": [w(164, "casi", dt=.2), w(164, "todos", dt=.2), w(164, "hombres")]})], under=mass("ebu", 12, 2, "bosque14", 420, 1500, 560, 640, 90, "shout", k=.9), cam=C("wide", "handheld"), gags=[sfx(wt(164, "todos"), "crowd:13", .4)], name="s_murieron")
X(L1(165), GA, "aereo54@golden", over=[belt(a0(165, .4), "aereo54", .90, 1.06, (90, 190, 110))], cam=C("wide", "push"), top=[lab(960, 130, "dentro: a salvo", w(165, "salvo", dt=-.3), 62, box=True)], name="s_dentro")
X(L1(166), GA, "bosque14@bluehour", [Prop3(x, g, 440, lambda rig, t, k=k: roma3.scutum(rig, V3(0, .03, 0), V3(.2 * (-1) ** k, 1, .32), V3(1, 0, .35), "s54")) for k, (x, g) in enumerate(((520, 940), (1000, 1010), (1450, 950)))], over=[snowfx(120)], cam=C("wide", "push"), top=[lab(960, 130, "fuera: perdidos", w(166, "perdidos", dt=-.3), 62, RED_, box=True)], gags=[sfx(L0(166), "wind:2.8", .4)], name="s_perdidos")

# =================================================================== 167–177  cierre
hostx(L1(167), "talk", .80, 84, brow="raised", name="host_asi_que")
X(L1(168), PO, "via@night", sleeper(560, 880, 480, K12("tun", 12), 0) + sleeper(1380, 900, 480, K12("tun", 13), 180, (96, 78, 66)), over=[crossed(960, 720, 230, w(168, "dormidos"))], cam=C("wide", "push"), name="z_no_dormidos")
X(cut(169, "un espacio"), PO, "foso@night", under=wall("foso", [-6, 0, 6], "has", 90, "idle", 0), top=[lab(960, 960, "un foso", w(169, "foso"), 58, box=True), lab(960, 130, "una muralla", w(169, "muralla"), 58, box=True)], cam=C("wide", "push"), name="z_foso")
X(cut(169, "centinelas"), PO, "aereo@night", over=[belt(w(169, "vacío", dt=-.4)), rain14(16, w(169, "detenía", dt=-.5), w(169, "flechas"), (520, 1420, 896, 985), x0=(300, 1500), y0=(1100, 1250), fl=.8, seed=5)], cam=C("wide", "push"), gags=[sfx(wt(169, "detenía"), "arrows:7", .4)], name="z_vacio")
X(cut(169, "rondas"), PO, "adarve14@bluehour", grp("vel", [(500, 1025), (960, 1035), (1420, 1025)], "adarve14", [76, 88, 102], "idle", 0, k=.93, look="cam", eyes="wide", brow="focused"), over=[torches([(690, 560, 13), (1240, 560, 13)])], cam=C("full", "push"), name="z_centinelas")
X(cut(169, "y miles"), PO, "intv@bluehour", [Rider3(K12("eq", 0), 760, 980, 420, 76, "walk", route=[(560, 900), (860, 1030)], hz=569, coat="bay", cloth=(120, 44, 40), wp=None, ract="torch", look="cam"), fig(K12("vel", 5), 1400, 1010, 440, 116, "idle", look="cam")], under=walk("intv", [-12, 12], "vel", 270, "idle", 3), cam=C("wide", "push"), name="z_rondas")
X(L1(169), PO, "via@bluehour", grp("has", [(330, 1005), (640, 1030), (960, 1035), (1280, 1030), (1590, 1005)], "via", [76, 83, 90, 97, 104], "guard", 0, k=1.02, look="cam"), under=mass("has", 12, 5, "via", 380, 1540, 660, 850, 90, "idle", k=.95), cam=C("wide", "push"), gags=[sfx(wt(169, "miles"), "march:2.6", .4)], name="z_miles")
X(L1(170), GA, "pext@bluehour", rush("leg54", 7, "pext", 840, 1080, 790, 1320, k=.66, pace=1.35, start=8, seed=21, wp="gladius", hmax=600, spread=1.6, t0=.4), cam=C("wide", "push", "low"), gags=[sfx(wt(170, "puertas"), "tuba:4", .45), sfx(wt(170, "abrían"), "crowd:14", .5)], name="z_puertas")
X(cut(171, "para los romanos"), JO, "scrib", [fig("josefo", 960, 1010, 600, 86, "talk", look="cam")], tags=[("Flavio Josefo", "La guerra de los judíos, III", wt(171, "Josefo"))], cam=C("full", "push"), name="z_josefo")
X(L1(171), JO, "llano14@golden", fight("llano14", [(560, 1010, 30, None, None), (1380, 1010, 150, None, None)], 1.0, 0, "leg70t", "leg70t", "club"), top=[cite([("«…los ejercicios, batallas sin sangre;", w(171, "los ejercicios")), ("las batallas, ejercicios con sangre»", w(171, "y las batallas", dt=.1))], 52, 200), src(*JOS, w(171, "sangre"))], under=mass("leg70t", 14, 3, "llano14", 100, 1820, 640, 760, 60, "club", k=.82, wp="club"), cam=C("wide", "push"), gags=[sfx(wt(171, "ejercicios"), "chop:3", .3)], name="z_frase")
hostx(L1(172), "talk", .84, 80, brow="raised", name="host_pregunta")
X(L1(173), NOW, "base@noon", grp("hoy", [(420, 1010), (960, 1030), (1500, 1010)], "base", [70, 88, 110], "dig", 0, k=1.0), under=mass("hoy", 10, 3, "base", 300, 1620, 700, 820, 84, "dig", k=.85), cam=C("wide", "push"), top=[lab(960, 130, "¿y hoy?", w(173, "hoy"), 70, box=True)], name="z_hoy")
hostx(L1(174), "wave", .85, 86, name="host_comentarios")
X(L1(175), NOW, "estudio14", [fig("host", 640, 1030, 600, 78, "thumbs", look="cam"), fig("amiga", 1250, 1030, 560, 106, "thumbs", look="cam")], over=[heart(960, 560, 100, w(175, "me gusta", dt=-.2))], cam=C("full", "push"), key="interior", name="host_gusta")
X(cut(176, "aquí tienes"), -133, "cerro14@golden", grp("cel", [(420, 1010), (760, 1030)], "cerro14", [62, 74], "idle", 8, k=1.0, look="cam") + grp("has", [(1200, 1030), (1530, 1010)], "cerro14", [104, 116], "idle", 8, k=1.0, look="cam"), under=[lambda pen, t, D: None], cam=C("wide", "push"), name="z_cercar")
X(L1(176), -133, ("map", "imperio14"), over=[pls(*mp("imperio14", -2.44, 41.81), w(176, "aquí", dt=-.2))], cam=C("medium", "push", None, (.26, .62)), top=[lab(*[q + 0 for q in (mp("imperio14", -2.44, 41.81)[0], mp("imperio14", -2.44, 41.81)[1] - 60)], "NUMANCIA", w(176, "Numancia", dt=-.4), 44, RED_, box=True)], gags=[sfx(wt(176, "Numancia"), "file:sting", .3)], name="z_numancia")
X(TOTAL_VO + 1.6, NOW, "estudio14", [fig("host", 760, 1030, 600, 82, "wave", look="cam"), fig("amiga", 1180, 1030, 560, 100, "wave", look="cam")], cam=C("full", "pull"), key="interior", name="host_adios")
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
    sheet.save(os.path.join(HERE, "qc", f"ep14_{part}.jpg"), quality=86)


def mux():
    import audio14
    lst = os.path.join(BUILD, "segs_all.txt")
    with open(lst, "w") as f:
        for s in SC: f.write(f"file '{s['id']}.mp4'\n")
    wav = os.path.join(BUILD, "mix_all.wav"); audio14.build(wav, SC, TOTAL)
    out = os.path.join(EP, "11_EXPORT", "EP014_campamento_romano_v01.mp4"); tmp = out + ".tmp.mp4"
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
