# -*- coding: utf-8 -*-
"""EP015 «Legionario en cuatro meses» — shot table, QC stills, render and mux (v5 system: 1525 wardrobe + armour (ren), warhorses and
riders (horse), gunpowder acts (actions3: arquebus cycle, pikes, sappers, cannon), Pavía/Mirabello/Madrid/Bidasoa plates
(world25), real-geography maps (geomap), chapter cards and name tags).
    python ep15.py list
    python ep15.py stills P0 | all            -> qc/ep9_<part>.jpg (3 frames per shot)
    python ep15.py render [--jobs N] [--part P0] [--force]
    python ep15.py mux                        -> 11_EXPORT/EP015_legionario_cuatro_meses_v01.mp4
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


# =================================================================== EP015 «Legionario en cuatro meses» — every cut on a word of the voice
NOW = 2026; M2 = 120; PO = -160; VE = 390; LL = "leon@morning"
def mp(m, lon, lat): b = {"hispania15": (-12.888, 35.6, 7.288, 44.3), "roma15": (-18.031, 29.0, 50.031, 57.0)}[m]; return ((lon - b[0]) / (b[2] - b[0]) * W, (b[3] - lat) / (b[3] - b[1]) * H)
LEG = mp("hispania15", -5.57, 42.60)
def VEG(c): return ("Vegecio, «Compendio de técnica militar»", f"{c} · finales del siglo IV")
def POL(c): return ("Polibio, «Historias»", f"libro VI, {c} · siglo II a. C.")
JOS = ("Flavio Josefo, «La guerra de los judíos»", "libro III, 5 · siglo I d. C.")
def tbl(x, g, h, w_=.8, c=(140, 98, 62)): return Prop3(x, g, h, lambda rig, t: (act3.slab(rig, V3(0, .40, 0), w_, .04, .42, c, bias=.3), [rig.rod(V3(a * w_ * .42, 0, b), V3(a * w_ * .42, .4, b), .02, (110, 74, 48)) for a in (1, -1) for b in (-.14, .14)]))
def sfx(t, n, v=.4): return ("sfx", t, n, v)
OS = {"each": [0, .35, .7, 1.05, .2, .55]}
PK = dict(post=pack(), L=(.15, .13, .50), fistL=True, sh=None)
def legion(n=5, start=0, bg="campus", g=1020, act="idle", k=1.0, **kw): return grp("l120", [(960 + (i - (n - 1) / 2) * (1560 / n), g + (14 if i % 2 else 0)) for i in range(n)], bg, [90 + (i - (n - 1) / 2) * 6 for i in range(n)], act, start, k=k, **dict(dict(look="cam"), **kw))
def marching(kind, bg, hz, cols=3, rows=3, g0=600, g1=1040, x0=800, x1=1120, start=0, hmul=1.0, who=None, pace=None, **kw):
    """a column in step coming down to the camera: one seed for all"""
    out = []
    for r_ in range(rows):
        for c in range(cols):
            x = lerp(x0, x1, c / max(1, cols - 1)); g = g0 + r_ * (g1 - g0) * .16; i = r_ * cols + c; w_ = (who or {}).get(i, K12(kind, start + i)); out.append(Fig(w_, x + (x - 960) * r_ * .16, g, (g - hz) * hmul, 90, "idle", route=[(x + (x - 960) * r_ * .16, g), (960 + (x - 960) * (1.9 + r_ * .5), g1 + r_ * 70)], hz=hz, seed=.0, **({"pace": pace} if pace else {}), **{a: _deal(b, i) for a, b in kw.items()}))
    return out

# =================================================================== 1–26  Marco
X(L1(1), M2, ("map", "roma15"), stamps=[(["año 120 después de Cristo"], a0(1), 960, 130, 60)], cam=C("wide", "push", None, (.40, .52)), name="m_120")
X(L1(2), M2, ("map", "hispania15"), over=[pls(*LEG, w(2, "Norte"))], cam=C("medium", "push", None, (.40, .28)), name="m_norte")
X(cut(3, "en el lugar"), M2, LL, [fig("marco_f", 960, 1010, 470, 272, "idle", look=265)] + grp("l120", [(560, 900), (1370, 900)], "leon", [76, 104], "idle", 0, k=.92, look=90), cam=C("wide", "push"), gags=[sfx(0, "pajaros:5", .2)], name="m_puertas")
X(cut(3, "espera"), [M2, 2026], ("map", "hispania15"), over=[pls(*LEG, w(3, "lugar"))], cam=C("medium", "push", None, (.40, .30)), top=[lab(960, 930, "Legio  →  León", w(3, "León", dt=-.4), 70, RED_, box=True)], name="m_leon")
X(L1(3), M2, LL, [fc("marco_f", 900, 1020, 510, 82, "idle", mouth="line", brow="worried"), fig(K12("l120", 2), 1500, 985, 450, 112, "idle", look=130)], cam=C("full", "push"), top=[lab(900, 160, "18 años", w(3, "dieciocho", dt=-.1), 62, box=True)], name="m_espera")
CU(L1(4), M2, "marco_f", LL, 80, "idle", .98, look=[(0, 120), (.5, "cam")], brow="neutral", mouth="smile", tags=[("Marco", "hijo de campesinos, 18 años", a0(4, .3))], name="m_marco")
X(L1(5), M2, "aldea_n@morning", [fc("padre15", 620, 1010, 500, 72, "comrade", sd=1, mouth="smile"), fc("marco", 880, 1020, 490, 88, "idle", mouth="smile"), fc("madre15", 1180, 1010, 460, 104, "idle", mouth="smile")], cam=C("wide", "push"), name="m_campesinos")
X(cut(6, "sabe cuidar"), M2, "surcos@morning", [Prop3(1060, 940, 460, lambda rig, t: oxen15(rig, t, 60)), fig("marco", 700, 900, 400, 60, "arar", look="cam")], cam=C("wide", "push"), name="m_arar")
X(cut(6, "sabe cargar"), M2, "aldea_n@day", [Prop3(x, g, 520, lambda rig, t, i=i: goat15(rig, t, (50, 120, 80, 140)[i], ((226, 218, 200), (120, 84, 60), (206, 180, 140), (236, 232, 222))[i], i * .3)) for i, (x, g) in enumerate(((420, 1000), (760, 950), (1250, 960), (1600, 1010)))] + [fc("marco", 1000, 1020, 480, 88, "staff", mouth="smile")], cam=C("full", "push"), name="m_cabras")
X(L1(6), M2, "aldea_n@day", [fig("marco", 960, 800, 320, 90, "idle", route=[(1000, 780), (920, 1030)], hz=470, carry="sack", sackcol=(232, 214, 170), look="cam")], cam=C("wide", "push"), name="m_sacos")
X(L1(7), M2, LL, [fc("marco_f", 800, 1020, 510, 70, "manos", down=False, at=.1), fig(K12("l120", 1), 1300, 1010, 500, 122, "idle", look=140)], top=[icons15([("espada", 760, 190, "", w(7, "espada", dt=-.4))], 110), crossed(760, 180, 105, w(7, "espada", dt=.1))], cam=C("full", "push"), name="m_espada")
X(cut(8, "Marco será"), M2, "parch", top=[meses15(a0(8, .1), .22)], key="paper", cam=C("wide", "push"), name="m_cuatro_meses")
X(L1(8), M2, "camino@day", marching("recg", "camino", 440, 3, 3, 620, 1060, 900, 1080, who={1: "marco_g"}, **PK), top=[counter(960, 140, 0, 30, w(8, "casi"), w(8, "kilómetros"), 96, pre="≈ ", suf=" km en 5 horas", box=True)], cam=C("wide", "push", "low"), gags=[sfx(wt(8, "marchar"), "march:4.4", .45)], name="m_marchar")
X(L1(9), M2, "camino@golden", [fc("marco_g", 820, 1020, 540, 74, "idle", **PK), fc(K12("recg", 4), 1330, 1010, 500, 108, "idle", **PK)], top=[lab(1330, 180, "20 kg", w(9, "veinte", dt=-.1), 96, RED_, box=True)], cam=C("full", "push"), name="m_veinte_kilos")
X(cut(10, "en una sola"), M2, "llano14@golden", [fc("marco_r", 900, 1025, 500, 80, "dig")] + grp("rec", [(420, 1000), (1380, 1010), (1650, 990)], "llano14", [60, 108, 120], "dig", 0, k=.96), under=mass("rec", 9, 2, "llano14", 200, 1740, 640, 720, 84, "chop", k=.82, wp="dolabra"), cam=C("wide", "push"), gags=[sfx(L0(10), "chop:2", .35)], name="m_campamento")
X(L1(10), M2, "aereo@golden", cam=C("wide", "push"), name="m_una_tarde")
X(cut(11, "con una estocada"), M2, "campus@overcast", legion(5, 0, act="rstab", wp="gladius", off=OS), under=mass("l120", 12, 3, "campus", 100, 1820, 660, 800, 90, "guard", k=.62, wp="gladius"), cam=C("wide", "push", "low"), gags=[sfx(wt(11, "matar"), "swords:1", .35)], name="m_matar")
X(L1(11), M2, "parch", top=[stab_cm(a0(11, 2.0), w(11, "cinco", dt=-.2))], key="paper", cam=C("wide", "push"), gags=[sfx(L0(11) + 2.1, "poste:.5", .5)], name="m_cinco_cm")
hostx(L1(12), "refuse", .80, 84, at=.3, mouth="talk", brow="raised", name="host_no_pelicula")
X(cut(13, "y que se siguió"), VE, "scrib", [tbl(700, 1030, 600, .8), fig("vegecio", 700, 1000, 590, 80, "write", look=None), fc("emperador4", 1330, 1010, 600, 112, "proud")], cam=C("full", "push"), top=[lab(960, 130, "un manual para el emperador", w(13, "emperador", dt=-.7), 50, box=True)], name="m_manual")
X(L1(13), NOW, "parch", top=[cover(560, 540, ["VEGECIO", "compendio de", "técnica militar"], "Flavio Vegecio", "s. IV", a0(13, 3.2), -.05, 1.05), lab(1300, 440, "más de 1.000 años", w(13, "mil años", dt=-.3), 72, RED_, box=True), lab(1300, 580, "leído en toda Europa", w(13, "mil años", dt=.1), 48)], key="paper", cam=C("wide", "push"), name="m_mil_anos")
X(L1(14), M2, "campus@morning", [fc("marco_r", 960, 1025, 510, 88, "idle")] + grp("rec", [(360, 1010), (660, 1020), (1260, 1020), (1560, 1010)], "campus", [74, 82, 98, 106], "idle", 4, k=1.0, look="cam"), under=mass("rec", 14, 4, "campus", 120, 1800, 680, 840, 90, "idle", k=.8), cam=C("wide", "pull"), name="m_excepcion")
X(cut(15, "desde Britania"), M2, ("map", "roma15"), [fc(K12("prov", i), 260 + i * 280, 1010 + (i % 2) * 16, 440, 74 + i * 6, "idle", t_in=Ab(L0(15) + .5 + i * .28)) for i in range(6)], under=[dark(46)], cam=C("wide", None), name="m_provincias")
X(cut(15, "fue una"), M2, ("map", "roma15"), over=[pls(*mp("roma15", -2.0, 54.5), w(15, "Britania")), pls(*mp("roma15", 37.5, 35.0), w(15, "Siria")), rt([mp("roma15", -2.0, 54.5), mp("roma15", 8, 47), mp("roma15", 22, 43), mp("roma15", 37.5, 35.0)], w(15, "hasta"), .9)], cam=C("wide", "push"), name="m_britania_siria")
X(L1(15), M2, ("map", "roma15"), over=[growring(*mp("roma15", 17, 38), w(15, "dominar")), lab(*mp("roma15", 17, 38), "Mare Nostrum", w(15, "Mediterráneo", dt=-.2), 60, box=True)], cam=C("wide", "push", None, (.5, .62)), name="m_mediterraneo")
X(L1(16), 50, "cerro14@overcast", grp("ene", [(420, 1010), (760, 1030), (1140, 1030), (1490, 1010)], "cerro14", [76, 84, 96, 104], "shout", 0, k=1.06, look="cam"), under=mass("ene", 20, 6, "cerro14", -20, 1940, 600, 850, 90, "idle", k=.86), over=[crossed(960, 560, 300, w(16, "numerosos", dt=-.2))], cam=C("wide", "push"), gags=[sfx(L0(16), "crowd:1", .35)], name="m_no_fuertes")
X(L1(17), M2, "campus@morning", legion(7, 0, act="rguard", k=1.0, wp="gladius"), under=mass("l120", 16, 4, "campus", 40, 1880, 660, 840, 90, "idle", k=.8), cam=C("wide", "push", "low"), top=[bt(["los mejor entrenados"], w(17, "mejor", dt=-.2), 78, 150)], gags=[sfx(wt(17, "entrenados"), "drums:1", .4)], name="m_entrenados")
X(L1(18), M2, "parch", [fc("marco", 960, 900, 590, 88, "wave", mouth="smile")], top=[lab(960, 985, "personaje imaginario", w(18, "imaginario", dt=-.2), 54, box=True)], key="paper", cam=C("wide", "push"), name="m_imaginario")
X(L1(19), [VE, PO, 70], "scrib", [fc("vegecio", 460, 1015, 560, 74, "read", t_in=w(19, "un alto", dt=-.2)), fc("polibio", 960, 1015, 560, 90, "talk", t_in=w(19, "un historiador", dt=-.2)), fc("josefo", 1460, 1015, 560, 106, "think", t_in=w(19, "un judío", dt=-.2))], top=[lab(460, 180, "Vegecio", w(19, "un alto"), 52, box=True), lab(960, 180, "Polibio", w(19, "un historiador"), 52, box=True), lab(1460, 180, "Josefo", w(19, "un judío"), 52, box=True)], cam=C("wide", "push"), name="m_fuentes")
X(L1(20), M2, "leon_in@morning", [fc("marco_f", 900, 820, 290, 90, "idle", route=[(1000, 760), (920, 1040)], hz=583, mouth="smile")], under=mass("l120", 4, 2, "leon_in", 560, 1360, 660, 720, 90, "idle", k=.9), cam=C("wide", "push"), name="m_paso_a_paso")
X(L1(21), M2, "leon_in@day", [fc("instructor", 560, 1010, 530, 60, "mira", look=40), fig("marco", 960, 1020, 500, 112, "idle", look=150), fig(K12("cam", 0), 1300, 1010, 480, 116, "idle", look=140), fig(K12("cam", 3), 1580, 1000, 480, 120, "idle", look=140)], cam=C("full", "push"), name="m_elegia")
CU(L1(22), M2, "marco_r", "campus@golden", 84, "jura", .84, name="m_juraban")
X(cut(23, "a pelear") - .12, M2, "camino@day", marching("recg", "camino", 440, 3, 2, 700, 1040, 900, 1080, who={1: "marco_g"}), cam=C("wide", "push"), name="m_caminar")
X(cut(23, "y a cavar") + .22, M2, "campus@day", drill([(820, 1000, 500, 1), (1400, 990, 480, 1)], who={0: "marco_r"}), cam=C("full", "push"), gags=[sfx(wt(23, "pelear"), "poste:.8", .5)], name="m_pelear")
X(L1(23), M2, "llano14@golden", [fc("marco_r", 960, 1020, 530, 84, "dig")], cam=C("full", "push"), name="m_cavar")
X(L1(24), PO, "via@overcast", [fig("tribuno", 660, 1010, 520, 46, "point", say=True, el=.8, look=40, brow="angry"), fig("dormido_s", 1180, 1025, 490, 118, "chained", look=150)], under=mass("tun", 10, 3, "via", 420, 1500, 720, 830, 90, "idle", k=.95), cam=C("full", "push"), name="m_fallaban")
X(cut(25, "para convertir"), M2, "parch", top=[meses15(a0(25, .5), .2, y=440, s=.9), lab(960, 830, "¿bastaban?", w(25, "bastaban", dt=-.2), 96, RED_, box=True)], key="paper", cam=C("wide", "push"), name="m_bastaban")
X(L1(25), M2, "parch", [fc("marco", 520, 930, 600, 76, "manos", down=False), fc("marco_l", 1400, 930, 620, 104, "rguard", wp="gladius", t_in=w(25, "máquina", dt=-.3))], over=[rt([(760, 560), (960, 520), (1150, 560)], w(25, "campesino"), .7)], key="paper", cam=C("wide", "push"), name="m_maquina")
hostx(L1(26), "talk", .92, 82, brow="skeptic", name="host_trampa")

# =================================================================== 27–60  el canal, el recluta
hostx(L1(27), "idle", .95, 80, mouth="smile", name="host_rapida")
X(L1(28), NOW, "estudio15", [fc("host", 700, 1030, 600, 78, "wave"), fc("amiga", 1230, 1030, 560, 104, "wave")], cam=C("full", "push"), key="interior", name="host_bienvenido")
X(cut(29, "Roma"), NOW, "estudio15", [fc("host", 960, 1030, 600, 86, "talk")], cam=C("medium", "push"), key="interior", name="host_contamos")
X(L1(29), [M2, 1200, 1580], "parch", [fc("marco_l", 330, 900, 520, 78, "idle", t_in=w(29, "Roma", dt=-.15)), fc(K12("pa", 1), 1170, 900, 520, 94, "idle", t_in=w(29, "Tercios", dt=-.15)), fc("maestre", 1590, 900, 530, 102, "proud", t_in=w(29, "Imperio", dt=-.15))], over=[lambda pen, t, D: (lambda u: (pen.poly([(650, 900), (650, 520), (690, 520), (690, 480), (730, 480), (730, 520), (790, 520), (790, 480), (830, 480), (830, 520), (870, 520), (870, 900)], fill=(206, 186, 146), outline=OUT, w=6), pen.poly([(725, 900), (725, 760), (760, 720), (795, 760), (795, 900)], fill=(104, 70, 48), outline=OUT, w=5)) if u > 0 else None)(prog(t, lo(w(29, "Edad", dt=-.15)), lo(w(29, "Media"))))], top=[lab(x, 975, s_, at_, 44, box=True) for x, s_, at_ in ((330, "Roma", w(29, "Roma")), (760, "Edad Media", w(29, "Edad")), (1170, "Tercios", w(29, "Tercios")), (1590, "Imperio", w(29, "Imperio")))], key="paper", cam=C("wide", None), name="c_epocas")
X(cut(30, "porque"), NOW, "parch", top=sub_card, gags=[("sfx", wt(30, "suscríbete"), "file:pop", .4), ("sfx", wt(30, "campanita"), "file:ting", .4)], name="c_suscribete")
X(L1(30), NOW, "estudio15", [fc("host", 620, 1030, 600, 76, "thumbs"), fc("amiga", 1060, 1030, 560, 92, "cheer"), fc("amigo", 1430, 1035, 580, 106, "thumbs")], cam=C("full", "push"), key="interior", name="host_creciendo")
X(L1(31), M2, LL, [fc("marco_f", 900, 1020, 500, 84, "idle", look=[(0, 130), (1.0, 40), (2.0, "cam")]), fc("instructor", 1400, 1000, 500, 112, "proud", t_in=w(31, "esperando", dt=-.3))], cam=C("full", "push"), name="r_esperando")
two(cut(32, "no es preguntarle"), M2, LL, ("instructor", "idle", dict(brow="focused")), ("marco_f", "idle", dict(brow="worried")), size=.60, focus=(.5, .55), name="r_oficial")
X(L1(32), M2, LL, [fig("instructor", 560, 1010, 530, 58, "idle", look=40, brow="skeptic"), fc("marco_f", 1080, 1020, 500, 104, "shrug")], top=[icons15([("espada", 1150, 190, "", w(32, "armas", dt=-.5))], 110), crossed(1150, 190, 105, w(32, "armas", dt=-.1))], cam=C("full", "push"), name="r_no_preguntarle")
X(L1(33), M2, "parch", top=[hands15(a0(33, .25))], key="paper", cam=C("wide", "push"), name="r_manos")
X(cut(34, "que escribió"), VE, "scrib", [tbl(960, 1030, 600, .95), fig("vegecio", 960, 1000, 590, 88, "write", look=None)], tags=[("Vegecio", "autor romano, finales del siglo IV", wt(34, "Vegecio"))], cam=C("full", "push"), name="r_vegecio")
X(L1(34), VE, "aula", [fc("emperador4", 1180, 1000, 600, 104, "idle"), fig("vegecio", 660, 1010, 570, 48, "bow", look=40)], cam=C("full", "push"), top=[lab(660, 160, "Vegecio", w(34, "manual", dt=-.2), 46, box=True), lab(1180, 160, "el emperador", w(34, "emperador", dt=-.2), 46, box=True)], name="r_emperador")
X(L1(35), M2, "aldea_n@golden", grp("cam", [(360, 1000), (680, 1025), (1260, 1025), (1580, 1000)], "aldea_n", [72, 82, 98, 108], "idle", 2, k=.96, look="cam") + [fc("marco", 960, 1030, 510, 90, "idle", mouth="smile")], top=[src(*VEG("I, 3"), w(35, "reclutas")), lab(960, 130, "los mejores salen del campo", w(35, "campo", dt=-.6), 54, box=True)], cam=C("wide", "push"), name="r_campo")
X(L1(36), M2, "surcos@day", [fc("marco", 900, 1000, 500, 84, "dig"), fc("padre15", 1350, 985, 480, 108, "dig", seed=.4)], cam=C("full", "push"), name="r_aptos")
X(L1(37), M2, "foro@day", [fc("urbano", 960, 1015, 500, 88, "talk", brow="raised")] + grp("civ", [(460, 1000), (1470, 1000)], "foro", [66, 114], "idle", 2, k=.95), cam=C("full", "push"), top=[lab(960, 130, "solo si no hay más remedio", w(37, "necesidad", dt=-.7), 50, box=True)], name="r_ciudad")
hostx(L1(38), "shrug", .92, 84, name="host_por_que")
X(cut(39, "al frío"), M2, "surcos@noon", [fc("marco", 960, 1010, 520, 86, "sudor")], top=[lab(400, 180, "el sol", w(39, "sol"), 60, box=True)], cam=C("full", "push"), name="r_sol")
X(cut(39, "a dormir"), M2, "aldea_n@overcast", [fc("marco_f", 960, 1010, 520, 86, "frio")], over=[snowfx(130)], top=[lab(400, 180, "el frío", w(39, "frío"), 60, box=True)], cam=C("full", "push"), name="r_frio")
X(cut(39, "a comer"), M2, "aldea_n@night", sleeper(960, 900, 560, "marco", 0), top=[lab(400, 180, "dormir mal", w(39, "dormir"), 60, box=True)], cam=C("wide", "push"), name="r_dormir")
CU(cut(39, "y a trabajar"), M2, "marco", "aldea_n@dawn", 86, "eat", .82, top=[lab(400, 180, "comer poco", w(39, "comer"), 60, box=True)], name="r_comer")
X(L1(39), M2, "surcos@sunset", [Prop3(1120, 930, 420, lambda rig, t: oxen15(rig, t, 64)), fig("marco", 760, 900, 380, 62, "arar", look="cam")], cam=C("wide", "push"), name="r_sol_a_sol")
X(L1(40), 100, "foro@noon", [fc("urbano", 960, 1015, 510, 86, "yawn", wp=None), fc(K12("civ", 5), 520, 1000, 480, 70, "idle"), fc(K12("civ", 6), 1420, 1000, 490, 110, "drink", wp=None)], cam=C("full", "push"), name="r_ablanda")
X(L1(41), M2, "leon_in@day", [fc("escriba", 560, 1010, 510, 64, "read", look=60)] + grp("cam", [(1000, 1015), (1270, 1010), (1540, 1000)], "leon_in", [112, 116, 120], "idle", 5, k=1.1, look=140), cam=C("full", "push"), name="r_oficio")
X(cut(42, "gente con"), M2, "parch", [fc("herrero", 330, 900, 540, 78, "hammer", t_in=w(42, "herreros", dt=-.2)), fc("carpintero", 750, 900, 520, 86, "chop", wp="dolabra", t_in=w(42, "carpinteros", dt=-.2)), fc("carnicero", 1170, 900, 530, 94, "chop", wp="cuchilla", t_in=w(42, "carniceros", dt=-.2)), fc("cazador", 1590, 900, 520, 102, "guard", wp="hasta", t_in=w(42, "cazadores", dt=-.2))], top=[lab(x, 985, s_, at_, 44, box=True) for x, s_, at_ in ((330, "herreros", w(42, "herreros")), (750, "carpinteros", w(42, "carpinteros")), (1170, "carniceros", w(42, "carniceros")), (1590, "cazadores", w(42, "cazadores")))], key="paper", cam=C("wide", None), gags=[sfx(wt(42, "herreros"), "chop:2", .35)], name="r_si")
X(L1(42), M2, "leon_in@golden", [fc("herrero", 700, 1015, 560, 78, "proud"), fc("cazador", 1220, 1015, 530, 100, "proud")], top=[src(*VEG("I, 7"), w(42, "fuerza"))], cam=C("full", "push"), name="r_brazos")
X(L1(43), M2, "parch", [fc("pescador", 330, 900, 520, 78, "idle", wp="cana", t_in=w(43, "pescadores", dt=-.2)), fc("pajarero", 750, 900, 500, 86, "muestra", item="jaula", t_in=w(43, "cazadores", dt=-.2)), fc("pastelero", 1170, 900, 520, 94, "lleva", item="bandeja", t_in=w(43, "pasteleros", dt=-.2)), fc("tejedor", 1590, 900, 500, 102, "lleva", item="tela", t_in=w(43, "tejedores", dt=-.2))], over=[crossed(x, 640, 150, at_) for x, at_ in ((330, w(43, "pescadores", dt=.5)), (750, w(43, "pájaros", dt=.4)), (1170, w(43, "pasteleros", dt=.5)), (1590, w(43, "tejedores", dt=.4)))], top=[lab(x, 985, s_, at_, 42, box=True) for x, s_, at_ in ((330, "pescadores", w(43, "pescadores")), (750, "pajareros", w(43, "cazadores")), (1170, "pasteleros", w(43, "pasteleros")), (1590, "tejedores", w(43, "tejedores")))], key="paper", cam=C("wide", None), name="r_no")
CU(L1(44), M2, "pastelero", "leon_in@day", 88, "lleva", .78, item="bandeja", brow="sad", mouth="frown", name="r_delicados")
X(L1(45), M2, "leon_in@day", [fc("marco_f", 960, 1015, 510, 86, "idle", brow="raised")], cam=C("medium", "push", None, (.5, .62)), top=[lab(960, 150, "¿la edad?", a0(45, .1), 72, box=True)], name="r_edad")
X(L1(46), M2, "aldea_n@morning", [fc("padre15", 620, 1005, 500, 72, "idle", mouth="smile"), fig("marco", 960, 1020, 380, 88, "idle", look="cam"), fc("madre15", 1270, 1005, 460, 106, "idle")], top=[src(*VEG("I, 4"), w(46, "pubertad", dt=-.4))], cam=C("full", "push"), name="r_pubertad")
X(L1(47), M2, "leon_in@morning", grp("rec", [(360, 1005), (660, 1025), (1260, 1025), (1560, 1005)], "leon_in", [74, 82, 98, 106], "idle", 8, k=1.12, look="cam") + [fc("marco_r", 960, 1030, 505, 90, "idle")], top=[counter(960, 140, 15, 18, w(47, "dieciocho", dt=-.6), w(47, "dieciocho", dt=.1), 110, suf=" – 20 años", box=True)], cam=C("wide", "push"), name="r_dieciocho")
X(L1(48), M2, "leon_in@day", [fc("marco_f", 800, 1015, 480, 84, "idle", look=70), fc(K12("rec", 12), 1160, 1015, 590, 100, "idle", look=110)], cam=C("full", "push"), top=[lab(960, 130, "¿la estatura?", a0(48, .1), 72, box=True)], name="r_estatura")
X(L1(49), M2, "campus@morning", [fc("marco_r", 640, 1015, 470, 78, "lleva", item="sack", hip=.46, brow="focused", mouth="smile"), fc(K12("rec", 12), 1280, 1015, 610, 104, "lleva", item="sack", lean=24, brow="worried", mouth="grit", sweat=True)], top=[lab(640, 250, "fuerte", w(49, "fuerte", dt=-.1), 64, (70, 110, 60), box=True), lab(1280, 130, "alto", w(49, "alto", dt=-.1), 64, RED_, box=True), src(*VEG("I, 5"), w(49, "Vegecio"))], cam=C("full", "push"), name="r_fuerte")
X(L1(50), NOW, "parch", [fc("arqueologa", 1480, 950, 620, 112, "point", say=True, el=.8, look=140)], over=[bones(720, 950, 600, w(50, "ciento", dt=-.2))], key="paper", cam=C("wide", "push"), name="r_esqueletos")
X(L1(51), M2, "leon@day", [fc("marco_f", 960, 1020, 490, 88, "idle", mouth="smile"), *grp("cam", [(460, 1005), (1460, 1005)], "leon", [72, 108], "idle", 8, k=1.18, look="cam")], cam=C("wide", "push"), top=[lab(960, 130, "voluntarios", w(51, "obligar", dt=.2), 60, box=True)], name="r_obligar")
X(cut(52, "primero"), M2, "leon_in@day", [tbl(700, 1030, 560, .8), fig("escriba", 700, 1000, 540, 78, "write", look=None), fc("marco_f", 1220, 1015, 500, 110, "idle")], cam=C("full", "push"), name="r_firmaban")
X(L1(52), [-13, 5, M2], "parch", top=[bars12([("al principio", 16, 16, w(52, "dieciséis", dt=-.1), (206, 170, 96)), ("más tarde", 20, 20, w(52, "veinte", dt=-.1), (206, 130, 70)), ("después", 25, 25, w(52, "veinticinco", dt=-.1), (190, 60, 50))], x=620, y=360, w_=900, gap=170, vmax=25), lab(960, 880, "años de servicio", w(52, "dieciséis"), 52)], key="paper", cam=C("wide", "push"), name="r_anos")
X(L1(53), [M2, 145], "parch", [fc("marco_l", 560, 930, 600, 78, "idle", sh=None, wp=None), fc("marco_v", 1360, 930, 620, 102, "idle", sh=None, wp=None, t_in=w(53, "siglo", dt=-.4))], over=[rt([(780, 560), (960, 530), (1130, 560)], a0(53, .2), .9)], top=[lab(960, 1010, "25 años después", w(53, "siglo", dt=-.2), 52, box=True)], key="paper", cam=C("wide", "push"), name="r_cuarto_siglo")
X(cut(54, "y, si"), M2, "parch", top=[coins(300, 420, 3, w(54, "paga", dt=-.1), 62), icons15([("pan", 900, 420, "comida", w(54, "comida")), ("hacha", 1300, 420, "un oficio", w(54, "oficio"))], 120), lab(465, 588, "paga fija", w(54, "paga"), 40)], key="paper", cam=C("wide", "push"), gags=[sfx(wt(54, "paga"), "monedas:3", .35)], name="r_cambio")
X(L1(54), 145, "aldea_n@golden", [fc("marco_vc", 960, 1010, 530, 86, "proud", mouth="smile"), Prop3(1330, 960, 420, lambda rig, t: oxen15(rig, t, 120))], top=[lab(960, 130, "y al licenciarse, una recompensa", w(54, "recompensa", dt=-.2), 50, box=True)], cam=C("wide", "push"), name="r_licenciarse")
X(L1(55), PO, "foro@morning", grp("rep", [(380, 1005), (700, 1025), (1230, 1025), (1550, 1005)], "foro", [70, 80, 100, 110], "idle", 0, k=1.0, look="cam"), under=mass("rep", 10, 2, "foro", 260, 1660, 720, 780, 90, "idle", k=.9), stamps=[(["la República"], wt(55, "República") - .3, 960, 130, 64)], cam=C("wide", "push"), name="r_republica")
X(cut(56, "los tribunos"), PO, "scrib", [fc("polibio", 960, 1010, 600, 86, "talk")], tags=[("Polibio", "historiador griego, siglo II a. C.", wt(56, "Polibio"))], top=[src(*POL("19-20"), w(56, "leva"))], cam=C("full", "push"), name="r_polibio")
X(cut(56, "y de cada"), PO, "foro@day", [fc("tribuno", 560, 1010, 530, 62, "shout", look=60, wp=None), fc("tribuno_b", 320, 1000, 520, 70, "idle", wp=None)] + grp("rep", [(960, 1005), (1220, 1020), (1480, 1005), (1700, 990)], "foro", [112, 114, 118, 122], "idle", 4, k=1.0), under=mass("rep", 12, 3, "foro", 600, 1860, 700, 800, 100, "idle", k=.9), cam=C("wide", "push"), top=[lab(560, 130, "tribu por tribu", w(56, "tribu", dt=-.1), 52, box=True)], name="r_tribus")
X(cut(56, "para repartirlos"), PO, "foro@day", [fc(K12("rep", 1 + i * 2), 480 + i * 320, 1015 + (i % 2) * 12, 490, 78 + i * 8, "idle", t_in=Ab(float(w(56, "cuatro", dt=-.1)) + i * .16)) for i in range(4)], top=[lab(960, 130, "de cuatro en cuatro", w(56, "cuatro"), 56, box=True)], cam=C("wide", "push"), name="r_cuatro")
X(L1(56), PO, "parch", top=[lambda pen, t, D: [(lambda u, x, y, c: (pen.ellipse(x, y - 34, 22 * u, 22 * u, fill=c, outline=OUT, w=4), pen.poly([(x - 28 * u, y + 50), (x + 28 * u, y + 50), (x + 20 * u, y - 8), (x - 20 * u, y - 8)], fill=c, outline=OUT, w=4)) if u > .05 else None)(back_out(prog(t, .1 + k * .17, .4 + k * .17)), 360 + (k % 4) * 400, 420 + (k // 4) * 170, ((190, 70, 56), (70, 110, 150), (206, 160, 60), (96, 130, 80))[(k // 4 + k) % 4]) for k in range(12)]] + [lab(360 + i * 400, 250, f"legión {s_}", w(56, "repartirlos", dt=i * .15), 46, box=True) for i, s_ in enumerate(("I", "II", "III", "IV"))], key="paper", cam=C("wide", "push"), name="r_repartir")
X(cut(57, "que abrió"), -105, "foro@overcast", [fc("mario", 960, 1015, 560, 86, "proud")] + grp("lgm", [(460, 1005), (1460, 1005)], "foro", [72, 108], "idle", 0, k=1.0, look="cam"), tags=[("Cayo Mario", "general romano", wt(57, "Mario"))], cam=C("full", "push"), name="r_mario")
X(L1(57), -107, "foro@overcast", [fc("mario", 420, 1000, 530, 62, "point", say=True, el=.8, look=50)] + [fig(K12("rep", 11 + i * 3 if i else 13), x, 800, 260, 90, "idle", route=[(x, 790), (x2, 1030)], hz=661, look="cam") for i, (x, x2) in enumerate(((900, 820), (1040, 1120), (1180, 1420)))], cam=C("wide", "push"), stamps=[(["hacia el 107 a. C."], wt(57, "hacia"), 1200, 130, 56)], name="r_pobres")
X(L1(58), NOW, "parch", top=[book("Mario", [("«la reforma", w(58, "reforma", dt=-.2)), ("de Mario»", w(58, "Mario", dt=-.1))])], key="paper", cam=C("wide", "push"), name="r_reforma")
hostx(cut(59, "muchos"), "refuse", .84, 82, at=.1, mouth="talk", brow="raised", name="host_cuidado")
X(L1(59), NOW, "parch", top=[book("Mario", [("«la reforma", 0.0), ("de Mario»", 0.0)]), lab(1280, 660, "¿invento moderno?", w(59, "construcción", dt=-.1), 60, RED_, box=True)], over=[], key="paper", cam=C("wide", "push"), name="r_construccion")
X(L1(60), [-150, -100, -54], "parch", top=[timeline(560, -160, -20, [], a0(60, .1), w(60, "lentos", dt=.6)), lambda pen, t, D: [(lambda u, x, d: pen.line([(x, 560), (x, 560 + d * 70 * u)], (150, 60, 44), 8) if u > 0 else None)(prog(t, .5 + i * .18, .7 + i * .18), 330 + i * 92 + (i * 37 % 40), 1 if i % 2 else -1) for i in range(14)], lab(960, 800, "poco a poco, y sin orden", w(60, "desordenados", dt=-.3), 56, box=True)], key="paper", cam=C("wide", "push"), name="r_lentos")


# =================================================================== 61–81  la marca y el juramento
X(L1(61), M2, ("map", "hispania15"), over=[pls(*LEG, a0(61, .1))], cam=C("medium", "push", None, (.40, .30)), name="j_leon")
X(L1(62), M2, LL, [fc("instructor", 640, 1010, 530, 62, "talk", look=50), fc("marco_f", 1150, 1020, 500, 104, "cheer")], cam=C("full", "push"), name="j_aceptado")
CU(L1(63), M2, "marco_r", "leon_in@day", 84, "idle", .95, brow="worried", mouth="line", name="j_no_soldado")
X(cut(64, "al recluta"), VE, "scrib", [fc("vegecio", 960, 1010, 600, 86, "refuse", at=.5, mouth="talk")], top=[src(*VEG("I, 8"), w(64, "detalle", dt=-.3))], cam=C("full", "push"), name="j_detalle")
X(L1(64), M2, "parch", over=[forearm(99), crossed(900, 600, 170, w(64, "marca", dt=-.1))], key="paper", cam=C("wide", "push"), name="j_no_marca")
X(L1(65), M2, "campus@day", drill([(700, 1000, 500, 1), (1480, 985, 470, 1)], 3, who={0: "marco_r"}) + [fig("instructor", 300, 1010, 520, 56, "mira", look=40)], over=[mes(1)], cam=C("full", "push"), gags=[sfx(L0(65) + .4, "poste:3.6", .45)], name="j_comprobar")
X(cut(66, "recibe"), M2, "campus@golden", [fc("instructor", 640, 1010, 530, 64, "idle", look=50, hp=[(0, 0), (1.2, 12), (1.6, 0)], mouth="smile"), fc("marco_r", 1120, 1020, 500, 106, "sudor", mouth="smile")], over=[mes(4)], cam=C("full", "push"), name="j_superado")
X(L1(66), M2, "parch", over=[forearm(a0(66, 2.2), dur=2.0)], key="paper", cam=C("wide", "push"), name="j_recibe")
hostx(L1(67), "shrug", .90, 84, name="host_que_marca")
X(L1(68), M2, "parch", over=[forearm(a0(68, -3.0), dur=4.6)], key="paper", cam=C("medium", "push", None, (.52, .56)), top=[lab(960, 130, "puntos en la piel", w(68, "puntos", dt=-.1), 60, box=True), src(*VEG("I, 8 y II, 5"), w(68, "pequeños"))], name="j_puntos")
CU(L1(69), M2, "marco_s", "barraca", 84, "muestra", .80, item=None, brow="raised", mouth="smirk", key="candle", name="j_tatuaje")
X(L1(70), M2, "parch", over=[forearm(-9)], key="paper", cam=C("medium", "push", None, (.46, .58)), top=[lab(960, 930, "para siempre", w(70, "borrar", dt=-.2), 66, RED_, box=True)], name="j_borrar")
X(L1(71), M2, "leon_in@sunset", [fig("marco_r", 960, 1000, 480, 270, "idle", route=[(960, 1040), (960, 800)], hz=583)], cam=C("wide", "push"), name="j_vuelta_atras")
X(L1(72), M2, "leon_in@golden", grp("rec", [(380, 1005), (670, 1025), (1250, 1025), (1540, 1005)], "leon_in", [76, 84, 96, 104], "jura", 14, k=1.12, look="cam", at={"each": [.5, .7, .8, .6]}, say=False) + [fc("marco_r", 960, 1030, 505, 90, "jura", say=False)], cam=C("wide", "push", "low"), name="j_juramento")
X(cut(73, "se elegía"), PO, "via@golden", [fc("polibio", 520, 1010, 520, 70, "talk")] + grp("tun", [(1000, 1010), (1260, 1020), (1520, 1005)], "via", [104, 108, 112], "idle", 14, k=1.08, look="cam"), top=[src(*POL("21"), w(73, "tiempo", dt=-.4))], cam=C("full", "push"), name="j_polibio")
X(L1(73), PO, "via@golden", [fc(K12("tun", 15), 900, 1030, 540, 86, "jura", at=.6), fig("tribuno", 420, 1005, 520, 60, "idle", look=40), fig("tribuno_b", 1480, 1005, 520, 118, "idle", look=140)], under=mass("tun", 12, 3, "via", 420, 1500, 700, 820, 90, "idle", k=.95), top=[lab(960, 130, "obedecer y cumplir las órdenes", w(73, "obedecer"), 52, box=True)], cam=C("wide", "push"), name="j_voz_alta")
X(L1(74), PO, "via@golden", [fc(K12("tun", 16 + i), 300 + i * 264, 1005 + (i % 2) * 22, 480, 74 + i * 6, "jura", at=Ab(float(a0(74, .2)) + i * .5)) for i in range(6)], cam=C("wide", "pan_r"), top=[lab(960, 130, "«yo también»", w(74, "lo mismo", dt=-.3), 60, box=True)], name="j_uno_por_uno")
CU(L1(75), VE, "vegecio", "scrib", 82, "read", .82, look=None, mouth="line", name="j_posterior")
X(L1(76), VE, "leon_in@overcast", grp("leg390", [(300, 1005), (600, 1025), (1320, 1025), (1620, 1005)], "leon_in", [74, 82, 98, 106], "jura", 0, k=1.12, look="cam", sh=None, wp=None, at=.2) + [fc(K12("leg390", 5), 960, 1030, 510, 90, "jura", at=.1, sh=None, wp=None)], over=[chirho(960, 300, 100)], top=[src(*VEG("II, 5"), w(76, "Cristo"))], cam=C("wide", "push"), name="j_cristo")
hostx(cut(77, "nos dice"), "talk", .80, 84, top=[lab(960, 130, "¡recuérdalo!", w(77, "recordar", dt=-.2), 72, RED_, box=True)], gags=[sfx(wt(77, "recordar"), "file:ting", .3)], name="j_recordar")
X(L1(77), [M2, VE], "parch", [fc("marco_l", 330, 900, 480, 78, "idle", sh=None), fc(K12("leg390", 5), 1590, 900, 490, 102, "idle", sh=None)], over=[chirho(1590, 250, 70)], top=[lab(960, 520, "casi 300 años", w(77, "siglos", dt=-.1), 72, RED_, box=True), lab(330, 985, "Marco · 120", w(77, "Vegecio"), 44, box=True), lab(1590, 985, "Vegecio · h. 390", w(77, "Vegecio"), 44, box=True)], key="paper", cam=C("wide", None), name="j_siglos")
X(L1(78), VE, "scrib", [fc("vegecio", 960, 1010, 600, 86, "talk")], cam=C("full", "push"), top=[lab(960, 130, "la cifra del título", w(78, "cifra", dt=-.1), 54, box=True)], name="j_cifra")
X(cut(79, "antes de"), M2, "parch", top=[meses15(a0(79, .5), .3), src(*VEG("II, 5"), w(79, "meses")), lab(960, 800, "todos los días", w(79, "todos", dt=-.1), 60, box=True)], key="paper", cam=C("wide", "push"), name="j_cuatro_meses")
X(L1(79), M2, "campus@morning", legion(6, 2, act="idle"), under=mass("l120", 16, 4, "campus", 40, 1880, 660, 840, 90, "idle", k=.8), cam=C("wide", "push"), name="j_la_legion")
X(L1(80), M2, "parch", top=[bt(["CUATRO MESES"], a0(80, -.05), 130, 540, False)], key="paper", cam=C("wide", "push"), gags=[sfx(L0(80), "drums:1.4", .45)], name="j_cuatro")
X(L1(81), M2, "barraca", [fc("marco_r", 960, 1015, 540, 86, "yawn", wp=None)] + grp("rec", [(430, 1010), (1500, 1010)], "barraca", [64, 116], "idle", 18, k=1.0), cam=C("full", "push"), gags=[sfx(L0(81), "tuba:1", .3)], name="j_cada_dia")

# =================================================================== 82–108  andar, correr, nadar, cargar
CU(cut(82, "lo primero"), M2, "marco_g", "campus@morning", 86, "idle", .92, brow="skeptic", mouth="smirk", name="a_broma")
X(L1(82), M2, "campus@morning", [fig("marco_g", 960, 800, 300, 90, "idle", route=[(960, 760), (960, 1030)], hz=569, look="cam")] + grp("recg", [(460, 1000), (1460, 1000)], "campus", [70, 110], "idle", 0, k=.98), over=[mes(1)], cam=C("wide", "push"), name="a_andar")
X(L1(83), M2, "camino@day", [fc("urbano", 960, 1000, 470, 80, "idle", mouth="smile", brow="raised")], over=[crossed(960, 700, 190, w(83, "pasear", dt=.1))], cam=C("full", "push"), name="a_pasear")
X(L1(84), M2, "camino@day", marching("recg", "camino", 440, 4, 2, 760, 1060, 820, 1140, who={1: "marco_g"}), cam=C("wide", "push", "low"), gags=[sfx(L0(84), "march:1.2", .6)], name="a_marchar")
X(L1(85), M2, "camino@morning", marching("recg", "camino", 440, 4, 3, 600, 1050, 780, 1140, who={1: "marco_g"}), over=[mes(1)], top=[lab(960, 140, "al mismo paso, sin romper la fila", w(85, "paso", dt=-.2), 50, box=True)], cam=C("wide", "push"), gags=[sfx(L0(85), "march:4.6", .5)], name="a_mismo_paso")
X(cut(86, "un ejército"), VE, "scrib", [tbl(960, 1030, 600, .95), fc("vegecio", 960, 1000, 590, 88, "talk")], top=[src(*VEG("I, 9"), w(86, "Vegecio"))], cam=C("full", "push"), name="a_vegecio")
X(L1(86), M2, "campo_alto@day", under=[lambda pen, t, D: crowd(pen, t, [(K12("l120", (i * 5) % 7), 960 + ((i % 9) - 4) * (62 + 34 * u_ * ((i * 7 % 5) / 4)) + 60 * u_ * math.sin(i * 2.3), 420 + (i // 9) * 92 + 46 * u_ * math.cos(i * 1.7), 118, 90 + 40 * u_ * math.sin(i * 3.1), "idle", dict(pitch=34, march="walk")) for i in range(45) for u_ in [ease_io(prog(t, lo(w(86, "desordenado", dt=-.3)), lo(w(86, "huecos"))))]], "day")], top=[lab(960, 980, "huecos = peligro", w(86, "peligro", dt=-.5), 60, RED_, box=True)], cam=C("wide", None), name="a_huecos")
hostx(L1(87), "talk", .84, 80, brow="raised", name="host_numeros")
X(L1(88), M2, "parch", [fc(w_, x, 1000, 400, p_, "idle") for w_, x, p_ in (("marco_g", 700, 80), (K12("recg", 1), 960, 90), (K12("recg", 2), 1220, 100))], top=[lab(960, 170, "la marcha de los reclutas", a0(88, .2), 56, box=True), milla([(20, 29.6, "paso militar", w(88, "militar", dt=-.2))], y=400), src(*VEG("I, 9"), w(88, "millas"))], key="paper", cam=C("wide", "push"), name="a_veinte_millas")
X(L1(89), M2, "camino@golden", marching("recg", "camino", 440, 3, 2, 700, 1060, 880, 1100, who={1: "marco_g"}), top=[lab(960, 140, "casi 30 km", w(89, "treinta", dt=-.3), 84, RED_, box=True)], cam=C("wide", "push"), gags=[sfx(L0(89), "march:2.2", .5)], name="a_treinta")
X(cut(90, "unos treinta"), M2, "parch", top=[milla([(20, 29.6, "paso militar", -9), (24, 35.5, "paso rápido", w(90, "veinticuatro", dt=-.4))], y=360)], key="paper", cam=C("wide", "push"), name="a_veinticuatro")
X(L1(90), M2, "camino@noon", [fig(q, x, 660, 180, 90, "idle", route=[(x, 660), (x2, 1070)], hz=440, seed=0.0, pace=1.4, look="cam", sweat=True, mouth="open", end_act="sudor") for q, x, x2 in (("marco_g", 1000, 960), (K12("recg", 5), 940, 640), (K12("recg", 6), 1060, 1290))], top=[lab(960, 140, "unos 35 km", w(90, "cinco", dt=-.3), 84, RED_, box=True)], cam=C("wide", "handheld"), gags=[sfx(wt(90, "unos"), "march:1.8", .55)], name="a_rapido")
X(L1(91), M2, "parch", top=[lambda pen, t, D: [(pen.poly([(420 + (i % 10) * 120 - 48, 330 + (i // 10) * 150 - 56), (420 + (i % 10) * 120 + 48, 330 + (i // 10) * 150 - 56), (420 + (i % 10) * 120 + 48, 330 + (i // 10) * 150 + 56), (420 + (i % 10) * 120 - 48, 330 + (i // 10) * 150 + 56)], fill=(206, 92, 30) if i in (6, 15, 25) and t > lo(w(91, "tres")) + (6, 15, 25).index(i) * .2 else (250, 242, 220), outline=OUT, w=4), pen.text((420 + (i % 10) * 120, 330 + (i // 10) * 150), str(i + 1), F("BOOKOSB.TTF", 44), fill=PAPER)) for i in range(30)], src(*VEG("I, 27"), w(91, "marchas")), lab(960, 830, "tres marchas al mes", w(91, "tres", dt=.2), 58, box=True)], key="paper", cam=C("wide", "push"), name="a_tres_al_mes")
hostx(L1(92), "talk", .90, 84, brow="skeptic", name="host_ojo")
X(L1(93), M2, "parch", top=[dayhours(w(93, "doce", dt=-.4), w(93, "más larga", dt=-.8))], key="paper", cam=C("wide", "push"), name="a_horas")
CU(L1(94), M2, "marco_g", "camino@noon", 86, "sudor", .88, name="a_durisimo")
X(L1(95), M2, "zanja@morning", leaps("recg", [760, 1180], 600, 1330, 470, 130, [0, .3], 7, who={0: "marco_g"}, hop=.20, pace=1.5), over=[mes(2)], cam=C("wide", "push"), name="a_carrera")
X(cut(96, "y para alcanzar"), M2, "campus@day", rush("recg", 6, "campus", 420, 1500, 700, 1080, start=8, k=.86, seed=5), cam=C("wide", "handheld", "low"), gags=[sfx(L0(96), "march:3", .5)], name="a_correr")
X(L1(96), M2, "cerro14@day", [fig(K12("ene", i), x, 840, 330, 90, "idle", route=[(x, 840), (x2, 1090)], hz=500, run=True, wp=None, sh=None, brow="fear", eyes="wide") for i, (x, x2) in enumerate(((800, 640), (1130, 1290)))] + [fig(K12("l120", 1 + i * 2), x, 720, 210, 90, "idle", route=[(x, 720), (x2, 960)], hz=500, run=True, wp="gladius") for i, (x, x2) in enumerate(((700, 520), (960, 960), (1220, 1420)))], cam=C("wide", "handheld"), name="a_alcanzar")
X(L1(97), M2, "zanja@day", leaps("recg", [620, 960, 1320], 620, 1330, 470, 130, [.2, .75, 1.2], 11, who={1: "marco_g"}, hop=.22, pace=1.6), over=[mes(2)], cam=C("wide", "push", "low"), gags=[sfx(wt(97, "zanjas"), "splash:0", .0)], name="a_saltar")
X(L1(98), M2, "rio15@noon", over=[waves(480, 40)], cam=C("wide", "push"), gags=[sfx(L0(98), "rio:1.2", .4)], name="a_rio")
X(L1(99), M2, "rio15@noon", [Swim("marco_s", 960, 820, H12("rio15", 820, 1.25), 90, "rio15", 930, False, seed=.1, look="cam")] + swimmers(("recs",), 4, "rio15", 360, 1600, 680, 800, 8, 0, 1.2, False), over=[waves(480, 40), mes(3)], top=[src(*VEG("I, 10"), w(99, "Vegecio"))], cam=C("wide", "push"), gags=[sfx(L0(99), "splash:1", .45), sfx(L0(99) + 2.6, "splash:2", .4)], name="a_nadar")
X(cut(100, "y un río"), M2, "rio15@overcast", grp("l120", [(420, 1030), (960, 1040), (1500, 1030)], "rio15", [286, 270, 254], "idle", 4, k=.86), cam=C("wide", "push"), top=[lab(960, 130, "¿y el puente?", w(100, "puentes", dt=-.2), 56, box=True)], name="a_puentes")
X(L1(100), M2, "rio15@storm", [Swim(K12("recs", 6), 820, 760, H12("rio15", 760, 1.25), 90, "rio15", 840, False, seed=.2, look="cam"), Swim(K12("recs", 7), 1260, 720, H12("rio15", 720, 1.2), 90, "rio15", 780, False, seed=.6, look="cam")], over=[waves(480, 70), rainfx(90)], cam=C("wide", "handheld"), gags=[sfx(wt(100, "río"), "rio:3", .5)], name="a_trampa_mortal")
X(L1(101), M2, "camino@golden", [fc("marco_g", 960, 1020, 560, 84, "sudor", post=pack(), sh=None)], over=[mes(3)], cam=C("full", "push"), name="a_carga")
X(L1(102), M2, "camino@day", marching("recg", "camino", 440, 3, 3, 600, 1050, 820, 1120, who={1: "marco_g"}, **PK), top=[counter(960, 140, 0, 60, w(102, "sesenta", dt=-.5), w(102, "sesenta", dt=.4), 100, suf=" libras", box=True), src(*VEG("I, 19"), w(102, "libras"))], cam=C("wide", "push"), gags=[sfx(L0(102), "march:7", .4)], name="a_sesenta")
X(L1(103), M2, "parch", top=[icons15([("comida", 620, 520, "", a0(103, -.1))], 190), lab(1220, 520, "≈ 20 kg", w(103, "veinte", dt=-.2), 130, RED_)], key="paper", cam=C("wide", "push"), name="a_veinte")
X(L1(104), M2, "camino@day", [fig("marco_g", 960, 1010, 560, 270, "idle", **PK)], cam=C("full", "push"), name="a_espalda")
X(cut(105, "fue capturado"), 67, "cerro14@golden", [fig("josefo_p", 560, 1025, 490, 46, "guard", wp="framea", look=40), *grp("leg70", [(1120, 1025), (1420, 1010)], "cerro14", [134, 128], "guard", 1, k=.98, wp="gladius")], cam=C("wide", "handheld"), tags=[("Flavio Josefo", "combatió contra Roma", wt(105, "Flavio"))], name="a_josefo")
X(cut(105, "y acabó") + .2, 67, "via@sunset", [fc("josefo_p", 960, 1015, 500, 88, "chained"), *grp("leg70", [(560, 1005), (1370, 1005)], "via", [70, 110], "guard", 4, k=1.1, wp="gladius")], cam=C("full", "push"), name="a_capturado")
X(L1(105), 75, "scrib", [tbl(960, 1030, 600, .95), fig("josefo", 960, 1000, 600, 88, "write", look=None)], cam=C("full", "push"), name="a_historia")
X(L1(106), M2, "parch", top=[icons15([("sierra", 300, 330, "una sierra", w(106, "una sierra")), ("cesta", 740, 330, "una cesta", w(106, "una cesta")), ("pico", 1180, 330, "un pico", w(106, "un pico")), ("hacha", 1620, 330, "un hacha", w(106, "un hacha")), ("correa", 420, 720, "una correa", w(106, "una correa")), ("gancho", 900, 720, "un gancho", w(106, "un gancho")), ("comida", 1440, 720, "comida para tres días", w(106, "provisiones"))], 118), src(*JOS, w(106, "tres"), y=1014), lab(960, 110, "la carga de un soldado", a0(106, .2), 56, box=True)], key="paper", cam=C("wide", None), name="a_lista")
def mula15(rig, t): things3.horse(rig, (0, 0, 0), 62, t, "stand", (150, 120, 92), (134, 94, 58), (206, 176, 120), .78)
X(L1(107), M2, "camino@golden", [Prop3(1360, 1000, 560, mula15), fc("marco_g", 700, 1020, 560, 78, "idle", mouth="smirk", brow="skeptic", **PK)], over=[crossed(1360, 700, 190, w(107, "mula", dt=-.1))], cam=C("full", "push"), name="a_mula")
X(L1(108), [-104, M2], "camino@sunset", marching("l120", "camino", 440, 3, 3, 600, 1050, 820, 1120, who={1: "marco_l"}, **PK), top=[bt(["las mulas de Mario"], w(108, "mulas", dt=-.2), 78, 140)], cam=C("wide", "push"), gags=[sfx(L0(108), "march:5", .4)], name="a_mulas_mario")

# =================================================================== 109–133  el poste
X(L1(109), M2, "leon_in@morning", [fc("instructor", 560, 1010, 540, 66, "point", say=True, el=.8, look=50), fc("marco_r", 1100, 1020, 500, 104, "cheer")], over=[mes(2)], cam=C("full", "push"), name="p_armas")
CU(L1(110), M2, "marco_r", "leon_in@morning", 84, "idle", .95, eyes="wide", brow="skeptic", mouth="frown", name="p_no_imaginaba")
X(L1(111), M2, "campus@morning", [fc("marco_r", 960, 1025, 560, 84, "idle", wp="madera", sh="mimbre")], over=[call(1120, 740, 1360, 430, "mimbre trenzado", w(111, "mimbre", dt=-.2)), call(868, 800, 600, 480, "espada de madera", w(111, "espada", dt=-.1))], cam=C("full", "push"), top=[src(*VEG("I, 11"), w(111, "trenzado"))], name="p_mimbre")
X(L1(112), M2, "parch", [fc("marco_r", 520, 930, 600, 78, "idle", wp="madera", sh="mimbre", lean=10, brow="worried", mouth="grit"), fc("marco_l", 1400, 930, 620, 102, "idle", wp="gladius")], top=[bt(["×2"], w(112, "doble", dt=-.2), 190, 480, False), lab(520, 1010, "de entrenamiento", a0(112, .2), 44, box=True), lab(1400, 1010, "de verdad", w(112, "verdad", dt=-.2), 44, box=True)], key="paper", cam=C("wide", "push"), name="p_doble")
hostx(L1(113), "talk", .86, 82, name="host_idea")
X(cut(114, "cuando por fin"), M2, "campus@day", drill([(820, 1000, 520, 1)], who={0: "marco_r"}) + [fig("instructor", 1520, 1005, 520, 122, "mira", look=140)], over=[mes(2)], cam=C("full", "push"), gags=[sfx(L0(114) + .3, "poste:3.6", .5)], name="p_acostumbras")
X(L1(114), M2, "campus@golden", [fc("marco_l", 960, 1025, 560, 78, "slash", wp="gladius", mouth="smile", brow="raised", per=.8)], top=[lab(960, 130, "¡ligeras!", w(114, "ligeras", dt=-.1), 72, box=True)], cam=C("full", "push"), gags=[sfx(wt(114, "ligeras") - .8, "swords:1", .25)], name="p_ligeras")
X(L1(115), M2, "cerro14@sunset", [fig("marco_l", 720, 1015, 530, 36, "rstab", wp="gladius", look=50), fig(K12("ene", 3), 1200, 1015, 510, 144, "hurt", look=140, sweat=True), *grp("l120", [(400, 985)], "cerro14", [44], "rguard", 1, k=.95, wp="gladius")], cam=C("wide", "push"), gags=[sfx(L0(115) + .3, "swords:2", .4)], name="p_brazos")
hostx(L1(116), "shrug", .88, 84, name="host_contra_quien")
X(L1(117), M2, "campus@day", [Prop3(960, 1010, 640, lambda rig, t: post15(rig, t))], cam=C("full", "push"), gags=[sfx(L0(117), "poste:.5", .6)], name="p_poste")
X(L1(118), M2, "campus@day", [Prop3(820, 1000, 560, lambda rig, t: post15(rig, t)), fc("marco_r", 1080, 1010, 540, 96, "idle", wp=None)], over=[dim(660, 1000, 660, 1000 - .985 * 560, "", w(118, "seis", dt=-.2)), lab(450, 640, "6 pies", w(118, "seis"), 64, box=True), lab(450, 760, "≈ 1,80 m", w(118, "metro", dt=-.2), 60, RED_, box=True)], under=[lambda pen, t, D: [Prop3(1300 + i * 150, 900 - i * 34, 380 - i * 50, lambda rig, t_: post15(rig, t_)).draw(pen, t, D, "day") for i in range(4)]], top=[src(*VEG("I, 11"), w(118, "pies"))], cam=C("wide", "push"), name="p_seis_pies")
X(L1(119), M2, "campus@sunset", [Prop3(700, 1000, 560, lambda rig, t: post15(rig, t)), fig("marco_r", 1180, 1015, 530, 132, "rguard", wp="madera", sh="mimbre", look=138, brow="angry")], cam=C("full", "push"), name="p_enemigo")
X(L1(120), M2, "campus@day", drill([(760, 1005, 600, 1)], who={0: "marco_r"}, per=1.05), over=[lab(330, 400, "cabeza", w(120, "cabeza", dt=-.1), 50, box=True), lab(330, 520, "cara", w(120, "la cara", dt=-.1), 50, box=True), lab(330, 680, "costados", w(120, "costados", dt=-.1), 50, box=True), lab(330, 860, "piernas", w(120, "piernas", dt=-.1), 50, box=True)], cam=C("full", None, None, (.45, .6)), gags=[sfx(L0(120) + .4, "poste:5.4", .5)], name="p_cabeza")
X(L1(121), M2, "campus@morning", [Prop3(760, 1000, 560, lambda rig, t: post15(rig, t)), fig("marco_r", 1060, 1010, 540, 142, "palo", wp="madera", sh="mimbre", per=.9, lift=[(0, 0), (a0(121, 2.0), 0), (a0(121, 2.25), .14), (a0(121, 2.5), 0)]), *drill([(1500, 960, 420, 1)], 4)], over=[mes(3)], top=[lab(960, 130, "siempre cubierto", w(121, "cubrirse", dt=-.2), 56, box=True)], cam=C("full", "handheld"), gags=[sfx(L0(121) + .2, "poste:5", .5)], name="p_avanzando")
X(cut(122, "y por la tarde"), M2, "campus@morning", drill([(420, 1000, 480, 1), (960, 1010, 490, 1), (1500, 1000, 480, 1)], 5, who={1: "marco_r"}), top=[lab(960, 130, "por la mañana…", w(122, "mañana", dt=-.3), 56, box=True)], cam=C("wide", "push"), gags=[sfx(L0(122), "poste:2.6", .5)], name="p_manana")
X(L1(122), M2, "campus@sunset", drill([(420, 1000, 480, 1), (960, 1010, 490, 1), (1500, 1000, 480, 1)], 5, who={1: "marco_r"}), top=[lab(960, 130, "…y por la tarde", w(122, "tarde", dt=-.2), 56, box=True)], cam=C("wide", "push"), gags=[sfx(wt(122, "tarde") - .4, "poste:1", .5)], name="p_tarde")
X(L1(123), M2, "parch", top=[meses15(-9, 0, s=.95), bt(["todos los días"], a0(123), 90, 860)], key="paper", cam=C("wide", "push"), gags=[sfx(L0(123), "drums:1", .4)], name="p_todos_los_dias")
CU(L1(124), M2, "marco_r", "campus@noon", 84, "sudor", .86, name="p_imagina")
X(cut(125, "o bajo la lluvia"), M2, "campus@noon", drill([(780, 1005, 560, 1), (1440, 985, 480, 1)], 8, who={0: "marco_r"}, per=.85), cam=C("full", "push"), gags=[sfx(L0(125), "poste:4.2", .5)], name="p_agosto")
X(L1(125), M2, "campus@storm", drill([(780, 1005, 560, 1), (1440, 985, 480, 1)], 8, who={0: "marco_r"}, per=.9), over=[rainfx(120)], cam=C("full", "handheld"), gags=[sfx(wt(125, "lluvia"), "rain:2", .4), sfx(wt(125, "lluvia"), "poste:1.4", .5)], name="p_lluvia")
CU(L1(126), M2, "marco_r", "campus@storm", 82, "idle", 1.0, eyes="squint", brow="worried", mouth="grit", sweat=True, name="p_ardiendo")
X(L1(127), M2, "campus@overcast", [fc("instructor", 560, 1010, 560, 60, "shout", look=50), Prop3(1480, 1000, 520, lambda rig, t: post15(rig, t)), fig("marco_r", 1180, 1015, 510, 40, "palo", wp="madera", sh="mimbre", off=.5)], top=[lab(560, 130, "¡ese escudo!", w(127, "escudo", dt=-.2), 58, RED_, box=True)], cam=C("full", "push"), gags=[sfx(L0(127) + .2, "crowd:1", .35)], name="p_instructor")
X(L1(128), M2, "barraca", [fc("marco_r", 960, 1015, 540, 86, "sudor", eyes="half", brow="sad")] + sleeper(420, 980, 440, K12("rec", 20), 0), key="candle", cam=C("full", "push"), name="p_gloria")
X(L1(129), M2, "campus@day", drill([(300, 985, 430, 1), (760, 1000, 460, 1), (1220, 1000, 460, 1), (1680, 985, 430, 1)], 9, who={1: "marco_r"}, off=0.0), cam=C("wide", "push"), gags=[sfx(L0(129), "poste:1.6", .55)], name="p_repeticion")
X(cut(130, "mantendría"), M2, "campus@golden", drill([(760, 1005, 580, 1)], who={0: "marco_r"}), over=[mes(4)], cam=C("full", "push"), gags=[sfx(L0(130), "poste:2.4", .5)], name="p_esa_repeticion")
X(L1(130), 140, "cerro14@sunset", [fig("marco_v", 760, 1015, 540, 40, "rstab", wp="gladius", look=48, brow="focused", mouth="grim"), fig(K12("ene", 5), 1210, 1010, 510, 142, "thrust", look=140), fig(K12("ene", 6), 1500, 985, 470, 150, "slash", look=150), *grp("l120", [(420, 985), (160, 1010)], "cerro14", [46, 44], "rguard", 3, k=.96, wp="gladius")], under=mass("ene", 14, 2, "cerro14", 900, 1940, 640, 720, 130, "shout", k=.8), over=[sparks([(1000, 700)])], cam=C("wide", "handheld"), gags=[sfx(wt(130, "vivo"), "swords:3", .45), sfx(wt(130, "batalla"), "swords:4", .4)], name="p_batalla")
X(L1(131), M2, "campus@morning", [fig("marco_l", 720, 1015, 540, 36, "rstab", wp="madera", sh="mimbre", look=48), fig(K12("l120", 8), 1200, 1015, 530, 144, "rguard", wp="madera", sh="mimbre", look=138), fc("instructor", 1600, 985, 480, 118, "idle")], over=[mes(4)], cam=C("full", "push"), gags=[sfx(L0(131) + .3, "poste:2.6", .45)], name="p_perfeccionando")
X(cut(132, "la armatura"), 110, "arena@day", [fig("murmillo", 700, 1010, 540, 38, "thrust", wp="gladius", look=48, per=1.3), fig("tracio", 1210, 1010, 520, 142, "slash", wp="gladius", look=138, per=1.3)], over=[sparks([(960, 720)])], cam=C("wide", "push"), gags=[sfx(L0(132) + .4, "crowd:2", .4), sfx(L0(132) + 1.4, "swords:5", .4)], name="p_gladiadores")
X(L1(132), M2, "campus@day", legion(5, 3, act="rstab", wp="gladius", per=1.0, off=0.0), top=[bt(["ARMATURA"], w(132, "armatura", dt=-.1), 104, 150)], cam=C("wide", "push", "low"), name="p_armatura")
X(cut(133, "en el circo"), VE, "scrib", [fc("vegecio", 960, 1010, 600, 86, "mourn", eyes="half", mouth="talk")], cam=C("full", "push"), name="p_lamenta")
X(L1(133), VE, "arena@golden", [fig(K12("leg390", 1), 720, 1010, 530, 40, "thrust", wp="hasta", look=50), fig(K12("leg390", 2), 1210, 1010, 520, 140, "guard", wp="hasta", look=138)], top=[lab(960, 130, "solo en días de fiesta", w(133, "fiesta", dt=-.3), 54, box=True), src(*VEG("II, 23"), w(133, "circo"))], cam=C("wide", "push"), gags=[sfx(wt(133, "circo"), "crowd:3", .45)], name="p_circo")


# =================================================================== 134–150  no cortar, herir de punta
CU(L1(134), M2, "instructor", "campus@golden", 86, "talk", .80, name="e_leccion")
X(L1(135), M2, "parch", [fc("marco", 520, 930, 600, 76, "idle"), fc("marco_l", 1400, 930, 620, 104, "rguard", wp="gladius", t_in=w(135, "soldado", dt=-.2))], over=[rt([(760, 560), (960, 520), (1150, 560)], w(135, "campesino"), .9)], key="paper", cam=C("wide", "push"), name="e_peligroso")
X(cut(136, "no cortar") - .1, VE, "scrib", [tbl(960, 1030, 600, .95), fig("vegecio", 960, 1000, 590, 88, "write", look=None)], top=[lab(960, 130, "el título de un capítulo", w(136, "título", dt=-.2), 52, box=True)], cam=C("full", "push"), name="e_resume")
X(L1(136), M2, "parch", top=[cite([("«…no cortar,", w(136, "no cortar", dt=-.1)), ("sino herir de punta»", w(136, "sino", dt=-.1))], 92, 480), src(*VEG("I, 12"), w(136, "no cortar"))], key="paper", cam=C("wide", "push"), name="e_titulo")
X(L1(137), M2, "campus@day", [fc(K12("l120", 2), 960, 1020, 580, 78, "tajo", wp="gladius", sh=None, at=w(137, "fuerte"), per=2.4)], top=[lab(960, 130, "el tajo", w(137, "tajo"), 72, box=True)], cam=C("full", "push"), gags=[sfx(wt(137, "fuerte"), "arrows:0", .25)], name="e_tajo")
X(L1(138), M2, "campus@day", [fig(K12("l120", 2), 700, 1015, 560, 38, "tajo", wp="gladius", sh=None, at=w(138, "armadura", dt=-.2), per=2.0, look=50), fig("instructor_c", 1230, 1015, 560, 142, "proud", look=140)], over=[lambda pen, t, D: star(pen, 1080, 640, 70, None, 4) if 0 < t - lo(w(138, "armadura", dt=-.1)) < .16 else None], cam=C("full", "push"), gags=[sfx(wt(138, "armadura") - .1, "swords:6", .45)], name="e_choca")
X(L1(139), M2, "campus@day", [fc(K12("l120", 2), 960, 1025, 620, 80, "tajo", wp="gladius", sh=None, per=9, off=3.3)], over=[ring(985, 700, 110, 170, w(139, "cuerpo", dt=-.1)), lab(1330, 560, "¡descubierto!", w(139, "descubierto", dt=-.2), 60, RED_, box=True)], cam=C("full", "push"), name="e_descubierto")
X(cut(140, "aunque"), M2, "campus@golden", [fc("marco_l", 960, 1025, 580, 66, "punta", wp="gladius", look=75, per=1.7)], top=[lab(960, 130, "la estocada", w(140, "estocada", dt=-.2), 72, box=True)], cam=C("full", "push"), gags=[sfx(wt(140, "estocada"), "swords:7", .3)], name="e_estocada")
X(L1(140), M2, "parch", top=[stab_cm(w(140, "penetre"), w(140, "dos pulgadas", dt=-.1)), lab(560, 900, "2 pulgadas", w(140, "pulgadas", dt=-.2), 60, box=True), src(*VEG("I, 12"), w(140, "mortal", dt=-.3), y=1014)], key="paper", cam=C("wide", "push"), gags=[sfx(wt(140, "penetre"), "poste:.5", .5)], name="e_dos_pulgadas")
X(L1(141), M2, "campus@golden", [fc("marco_l", 960, 1025, 600, 78, "rguard", wp="gladius")], over=[lab(1350, 420, "bien cubierto", w(141, "protegido", dt=-.2), 56, (70, 110, 60), box=True)], cam=C("full", "push"), name="e_guardia")
X(L1(142), M2, "campus@sunset", [fc("marco_l", 960, 1030, 640, 86, "rguard", wp="gladius", brow="focused")], top=[bt(["la máquina de matar"], w(142, "máquina", dt=-.2), 78, 140)], cam=C("full", "push", "low"), gags=[sfx(wt(142, "máquina"), "drums:1.2", .5)], name="e_maquina")
X(L1(143), 100, "cerro14@overcast", [fc(K12("ene", 7), 960, 1020, 580, 84, "tajo", wp="spatha", sh=None, per=1.1)], over=[crossed(960, 640, 210, w(143, "golpes", dt=-.2))], cam=C("full", "handheld"), gags=[sfx(L0(143), "crowd:4", .35)], name="e_furioso")
X(cut(144, "que espera"), M2, "cerro14@morning", grp("l120", [(280, 1010), (620, 1022), (1300, 1022), (1640, 1010)], "cerro14", [80, 85, 95, 100], "rguard", 1, k=1.04, look="cam", wp="gladius") + [fc("marco_l", 960, 1030, 560, 90, "rguard", wp="gladius", brow="neutral", mouth="line")], under=mass("l120", 18, 4, "cerro14", -20, 1940, 620, 860, 90, "idle", k=.88), cam=C("wide", "push"), name="e_tranquilo")
X(L1(144), M2, "cerro14@morning", [fig("marco_l", 760, 1025, 570, 42, "rstab", wp="gladius", look=50, per=2.6, off=.0, t0=0, brow="focused", mouth="grim"), fig(K12("ene", 8), 1230, 1015, 530, 140, "slash", look=138, fall_at=w(144, "corta", dt=-.2)), *grp("l120", [(420, 1000), (130, 1020)], "cerro14", [46, 44], "rguard", 5, k=1.0, wp="gladius")], cam=C("wide", "push"), gags=[sfx(wt(144, "estocada"), "swords:8", .45)], name="e_espera")
hostx(L1(145), "talk", .84, 80, name="host_no_solo")
X(L1(146), M2, "campus@morning", [Prop3(1420, 900, 440, lambda rig, t: post15(rig, t)), fig("marco_r", 560, 1020, 560, 34, "throw", at=w(146, "lanzándolas", dt=.1), wp="pesada", sh=None, look=44)], over=[volley14([(w(146, "lanzándolas", dt=.1), 720, 600, 1400, 640, .55, "pesada")]), mes(3)], top=[src(*VEG("I, 14"), w(146, "jabalinas"))], cam=C("wide", "push"), gags=[sfx(wt(146, "lanzándolas") + .6, "poste:.5", .6)], name="e_jabalinas")
X(L1(147), M2, "campus@day", [fc("marco_r", 800, 1020, 560, 74, "sling"), fc(K12("rec", 21), 1330, 1000, 500, 104, "sling", seed=.6)], top=[src(*VEG("I, 16"), w(147, "honda", dt=-.4))], cam=C("full", "push"), gags=[sfx(L0(147) + .4, "arrows:1", .3)], name="e_honda")
X(L1(148), M2, "campus@golden", [fig(K12("rec", 22 + i) if i else "marco_r", 420 + i * 330, 1015 - i * 12, 520 - i * 14, 46 + i * 2, "arco", look=56 + i * 2, per=2.4, off=i * .35) for i in range(4)], over=[volley14([(Ab(L0(148) + 1.2 + i * .62), 560 + (i % 4) * 330, 560, 2100, 260, .8, "flecha") for i in range(9)])], top=[lab(960, 130, "entre 1 de cada 3 y 1 de cada 4", w(148, "tercera", dt=-.1), 52, box=True), src(*VEG("I, 15"), w(148, "arco", dt=-.4))], cam=C("wide", "push"), gags=[sfx(wt(148, "tercera"), "arrows:2", .4), sfx(wt(148, "entrenaban"), "arrows:3", .35)], name="e_arco")
X(L1(149), M2, "leon_in@day", [fc("instructor", 480, 1010, 530, 62, "point", say=True, el=.7, look=50), Prop3(1200, 1000, 420, lambda rig, t: horse15(rig, t, 24))], cam=C("full", "push"), name="e_montar")
X(cut(150, "después"), M2, "campus@morning", [Prop3(960, 990, 430, lambda rig, t: horse15(rig, t, 62)), Vault("marco_r", 960, 1000, 470, 1, t0=a0(150, 1.6), per=2.6, look="cam")] + grp("rec", [(330, 1010), (1600, 1010)], "campus", [66, 114], "idle", 23, k=.98), over=[mes(4)], top=[lab(960, 130, "primero, sin armas", w(150, "primero", dt=-.1), 54, box=True), src(*VEG("I, 18"), w(150, "caballos"))], cam=C("wide", "push"), name="e_caballos")
X(L1(150), M2, "campus@golden", [Prop3(960, 990, 430, lambda rig, t: horse15(rig, t, 118)), Vault("marco_c", 960, 1000, 470, -1, t0=0, per=2.4, look="cam"), fc("instructor", 1640, 1000, 490, 112, "proud")], top=[lab(960, 130, "después, con todo el equipo", w(150, "después", dt=-.1), 54, box=True), lab(960, 230, "y por los dos lados", w(150, "por los dos", dt=-.1), 46, box=True)], cam=C("wide", "push"), name="e_equipo")

# =================================================================== 151–167  la pala
CU(cut(151, "se equivocaba"), M2, "marco_g", "campus@morning", 84, "proud", .84, mouth="smirk", name="c_pensaba")
X(L1(151), M2, "llano14@morning", [fc("instructor", 520, 1010, 540, 64, "offer", mouth="talk", look=50), fc("marco_r", 1120, 1020, 510, 108, "dig", brow="sad", mouth="frown")], cam=C("full", "push"), name="c_equivocaba")
X(L1(152), M2, "llano14@day", grp("rec", [(340, 1000), (660, 1025), (1280, 1025), (1590, 1000)], "llano14", [62, 76, 104, 120], "dig", 4, k=1.0) + [fc("marco_r", 960, 1035, 520, 88, "dig")], under=mass("rec", 12, 3, "llano14", 100, 1820, 630, 760, 84, "dig", k=.84), over=[mes(3)], cam=C("wide", "push"), gags=[sfx(L0(152), "chop:3", .3)], name="c_cavando")
X(L1(153), M2, "puerta@day", grp("rec", [(420, 1015), (780, 1030)], "puerta", [60, 80], "hammer", 8, k=1.06) + [fc("marco_r", 1140, 1035, 500, 100, "carry", item="sod"), fc(K12("rec", 10), 1500, 1015, 480, 112, "carry", item="bundle")], under=walk("puerta", [-12, -8, 8, 12], "rec", 270, "hammer", 11), top=[src(*VEG("I, 21"), w(153, "fortificar"))], cam=C("full", "push"), gags=[sfx(L0(153), "chop:3.4", .35)], name="c_fortificar")
hostx(L1(154), "refuse", .88, 82, at=.1, mouth="talk", name="host_menor")
X(cut(155, "y a construir"), NOW, "estudio15", [fc("arqueologo", 620, 1030, 590, 72, "talk", look=60), fc("host", 1200, 1030, 600, 108, "think", look=120)], cam=C("full", "push"), key="interior", name="c_historiadores")
X(L1(155), M2, "puerta@golden", [fig(K12("rec", i), x, 800, 220, 90, "idle", route=[(x, 780), (x2, 1050)], hz=583, run=True, carry=None) for i, (x, x2) in enumerate(((820, 560), (1000, 980), (1120, 1400)))] + grp("rec", [(300, 1010)], "puerta", 56, "hammer", 4, k=1.04), under=walk("puerta", [-12, 12], "rec", 270, "hammer", 9), top=[lab(960, 130, "¡deprisa!", w(155, "deprisa", dt=-.1), 70, RED_, box=True)], cam=C("wide", "push"), gags=[sfx(wt(155, "deprisa") - .3, "chop:3", .4)], name="c_deprisa")
X(L1(156), 70, "cerro14@day", [fc("josefo", 960, 1015, 560, 84, "look_far")], under=mass("leg70", 16, 4, "cerro14", 100, 1820, 590, 700, 90, "idle", k=.8, march="walk"), tags=[("Flavio Josefo", "vio a las legiones de cerca", wt(156, "Josefo"))], cam=C("full", "push"), name="c_josefo")
X(cut(157, "lo primero"), 70, "llano14@overcast", grp("leg70", [(420, 840), (760, 800), (1120, 800), (1480, 840)], "llano14", 90, "idle", 0, k=.95, route={"each": [[(560, 760), (330, 1030)], [(800, 740), (700, 1040)], [(1110, 740), (1180, 1040)], [(1360, 760), (1590, 1030)]]}, hz=500), under=mass("leg70", 12, 5, "llano14", 460, 1460, 590, 720, 90, "idle", k=.9, march="walk"), cam=C("wide", "push"), top=[lab(960, 130, "en territorio enemigo", w(157, "enemigo", dt=-.4), 52, box=True)], gags=[sfx(L0(157), "march:3.4", .45)], name="c_enemigo")
X(L1(157), 70, "pext_c@day", grp("leg70", [(420, 1020), (960, 1035), (1500, 1020)], "pext_c", [78, 90, 102], "idle", 3, k=1.06, look="cam"), under=wall("pext_c", [-14, -9, 9, 14], "leg70t", 90, "hammer", 2), top=[src(*JOS, w(157, "amurallado", dt=-.5))], cam=C("wide", "push"), name="c_amurallado")
X(cut(158, "lo trazaban"), 70, "cerro14@morning", grp("leg70t", [(380, 1005), (760, 1030), (1150, 1030), (1540, 1005)], "cerro14", [56, 78, 104, 126], "dig", 2, k=1.04), cam=C("wide", "push"), gags=[sfx(L0(158), "chop:1.6", .35)], name="c_allanaban")
X(cut(158, "levantaban"), 70, "aereo1@morning", over=[lambda pen, t, D: [pen.line([a, (lerp(a[0], b[0], u_), lerp(a[1], b[1], u_))], HOT, 10) for a, b in [(at3("aereo1", *p)[:2], at3("aereo1", *q)[:2]) for p, q in (((-50, 3, -50), (50, 3, -50)), ((50, 3, -50), (50, 3, 50)), ((50, 3, 50), (-50, 3, 50)), ((-50, 3, 50), (-50, 3, -50)))] for u_ in [ease_io(prog(t, .1, 1.1))]]], cam=C("wide", "push"), name="c_cuadrada")
X(cut(158, "y abrían"), 70, "aereo2@morning", over=[spots([(s * x, 7, z) for z in (-50, 50) for x in (4.6, 26, 50) for s in (-1, 1)] + [(x, 7, s * z) for x in (-50, 50) for z in (4.6, 26) for s in (-1, 1)], "aereo2", 15, at=w(158, "torres", dt=-.2), step=.04)], cam=C("wide", "push"), top=[lab(960, 130, "torres", w(158, "torres"), 56, box=True)], name="c_torres")
X(L1(158), 70, "aereo2@morning", over=[spots([(0, 3, -50), (0, 3, 50), (-50, 3, 0), (50, 3, 0)], "aereo2", 24, at=w(158, "cuatro", dt=-.1), step=.12)], cam=C("wide", "push"), top=[lab(960, 130, "cuatro puertas", w(158, "cuatro"), 56, box=True)], name="c_puertas")
X(cut(159, "un mercado"), 70, "via@day", grp("leg70", [(560, 830), (1360, 830)], "via", 90, "idle", 4, k=1.0, route={"each": [[(800, 740), (520, 1030)], [(1120, 740), (1400, 1030)]]}, hz=584, sh=None), cam=C("wide", "push"), top=[lab(960, 130, "calles", w(159, "calles"), 56, box=True)], name="c_calles")
X(cut(159, "y un lugar") + .2, 70, "via@day", [tbl(640, 1030, 540, .9), fc("pastelero", 640, 1000, 520, 76, "lleva"), fc(K12("leg70t", 5), 1120, 1015, 500, 106, "offer", look=140), Prop3(640, 1030, 540, lambda rig, t: rig.rod(V3(-.5, 0, -.2), V3(-.5, 1.4, -.2), .012, WD_))], cam=C("full", "push"), top=[lab(960, 130, "un mercado", w(159, "mercado"), 56, box=True)], name="c_mercado")
X(L1(159), 70, "tienda_rom", [fc(K12("cen70", 0), 960, 1005, 580, 88, "talk", wp=None), fig(K12("leg70t", 6), 480, 1015, 540, 50, "point", say=True, look=40), fig(K12("leg70t", 7), 1440, 1015, 540, 130, "shrug", look=140)], cam=C("full", "push"), top=[lab(960, 130, "un lugar para los pleitos", w(159, "juzgar", dt=-.1), 52, box=True)], name="c_pleitos")
X(L1(160), 70, "aereo@golden", cam=C("wide", "push"), top=[cite([("«…como una ciudad construida de repente»", w(160, "ciudad", dt=-.4))], 52, 900), src(*JOS, w(160, "describe"), y=1030)], gags=[sfx(wt(160, "ciudad"), "file:pop", .35)], name="c_ciudad")
X(L1(161), 70, "puerta@morning", grp("leg70t", [(400, 1010), (760, 1030), (1160, 1030), (1520, 1010)], "puerta", [58, 78, 102, 120], "hammer", 8, k=1.04), under=walk("puerta", [-14, -11, -8, 8, 11, 14], "leg70t", 270, "hammer", 2), cam=C("wide", "push"), gags=[sfx(L0(161), "chop:5.6", .45)], name="c_asombroso")
X(L1(162), M2, "parch", [Clip(K12("rec", 12), 776, 690 + 1.72 * 150, 258, 84, "dig", 2000, look="cam")], under=[profile14(a0(162, .3))], over=[dim(600, 690, 600, 690 + 270, "≈ 2 m", w(162, "dos metros", dt=-.2), 54), lab(1370, 560, "cuatro codos", w(162, "cuatro codos"), 60, RED_, box=True)], key="paper", cam=C("wide", "push"), name="c_foso")
X(L1(163), 100, "aereo@night", over=[torches([(at3("aereo", x, 6, z)[0], at3("aereo", x, 6, z)[1], 9) for x, z in ((-50, -50), (50, -50), (50, 50), (-50, 50), (0, -50), (0, 50), (-50, 0), (50, 0))])], cam=C("wide", "push"), top=[lab(960, 960, "cada noche, uno nuevo", w(163, "nuevo", dt=-.4), 54, box=True)], name="c_cada_noche")
X(L1(164), M2, "aereo1@golden", over=[lambda pen, t, D: [pen.line([at3("aereo1", a, 3, z)[:2], at3("aereo1", b, 3, z)[:2]] if h_ else [at3("aereo1", z, 3, a)[:2], at3("aereo1", z, 3, b)[:2]], c_, 22) for i, (a, b, z, h_, c_) in enumerate([(-50 + 25 * k, -27 + 25 * k, s * 50, hh, ((206, 70, 50), (70, 110, 150), (220, 170, 60), (96, 130, 80))[(k + (s > 0) + hh) % 4]) for hh in (True, False) for s in (-1, 1) for k in range(4)]) if t > i * .14]], cam=C("wide", "push"), top=[lab(960, 540, "¿y la de Marco?", w(164, "parte", dt=-.2), 54, box=True)], name="c_parte")
X(L1(165), NOW, "llano14@day", [fc("arqueologa", 700, 1015, 530, 74, "mira", look=None), fc("arqueologo", 1220, 1010, 550, 106, "dig")], cam=C("full", "push"), name="c_arqueologia")
X(cut(166, "y las huellas"), NOW, "campus@day", [fc("arqueologa", 560, 1015, 530, 70, "point", say=True, el=.82, look=60), *posts([(1000, 960, 420), (1250, 940, 390), (1480, 925, 360)])], cam=C("wide", "push"), top=[lab(960, 130, "campos de maniobras y zonas de tiro", w(166, "maniobras", dt=-.2), 50, box=True)], name="c_maniobras")
X(L1(166), NOW, "practica@day", cam=C("wide", "push"), top=[lab(960, 130, "campamentos de práctica, unos sobre otros", w(166, "innumerables", dt=-.3), 48, box=True)], over=[growring(960, 560, w(166, "mismo", dt=-.3), R=700)], name="c_huellas")
X(L1(167), M2, "llano14@sunset", [fc("marco_r", 960, 1025, 540, 86, "sudor"), *grp("rec", [(460, 1005), (1450, 1005)], "llano14", [70, 110], "dig", 13, k=1.0)], cam=C("full", "push"), top=[lab(960, 130, "solo para entrenarse", w(167, "entrenarse", dt=-.4), 54, box=True)], name="c_solo_entrenar")

# =================================================================== 168–190  castigos y recompensas
CU(L1(168), M2, "marco_r", "leon_in@overcast", 84, "idle", .92, look=[(0, 60), (1.0, "cam")], eyes="wide", brow="fear", mouth="open", name="d_fallaba")
X(L1(169), M2, "campus@overcast", legion(7, 1, act="idle"), under=mass("l120", 18, 4, "campus", 0, 1920, 660, 840, 90, "idle", k=.8), cam=C("wide", "pan_r"), gags=[sfx(L0(169), "drums:2.4", .4)], name="d_disciplina")
X(L1(170), M2, "leon_in@night", [fc("instructor", 960, 1020, 560, 88, "idle", brow="angry", mouth="grim")], over=[torches([(560, 700, 16), (1360, 700, 16)]), glow(960, 700, 520, 40)], cam=C("full", "push"), name="d_oscuro")
X(L1(171), PO, "via@overcast", [fc("polibio", 600, 1010, 520, 70, "talk")] + grp("tun", [(1080, 1010), (1340, 1020), (1600, 1005)], "via", [104, 108, 112], "idle", 10, k=1.05, look="cam", wp="club", brow="angry"), top=[bt(["fustuario"], w(171, "fustuario", dt=-.2), 88, 140), src(*POL("37"), w(171, "castigo"))], cam=C("full", "push"), name="d_fustuario")
X(L1(172), PO, "adarve14@night", [fc("dormido", 960, 1030, 540, 86, "doze")], over=[torches([(560, 560, 14)])], cam=C("full", "push"), gags=[sfx(L0(172), "night:3.6", .25)], name="d_centinela")
X(L1(173), PO, "via@overcast", [fig("tribuno", 700, 1010, 520, 28, "tap", at=w(173, "tocaba"), wp="club", look=40), fig("dormido_s", 1120, 1020, 500, 120, "mourn", look=150, eyes="wide", brow="fear")], under=mass("tun", 12, 3, "via", 420, 1500, 720, 830, 90, "idle", k=.95), cam=C("full", "push"), name="d_baston")
X(L1(174), PO, "via@overcast", [fig("dormido_s", 960, 985, 480, 90, "mourn", fall_at=w(174, "caían", dt=.3), fall_back=False, eyes="wide", brow="fear")] + [fig(K12("tun", i), x, g, h, ps, a, wp="club" if a == "club" else None, off=i * .23, per=p_, brow="angry") for i, (x, g, h, ps, a, p_) in enumerate(((560, 1010, 480, 20, "club", .95), (1370, 1010, 480, 160, "club", 1.05), (700, 1050, 520, 310, "club", 1.0), (1230, 1055, 520, 232, "club", .9), (360, 960, 440, 24, "stone", 1.5), (1580, 960, 440, 156, "stone", 1.7)))], under=mass("tun", 12, 3, "via", 380, 1540, 720, 850, 90, "shout", k=.95), cam=C("wide", "handheld"), gags=[sfx(wt(174, "todos"), "crowd:5", .5), sfx(wt(174, "palos"), "chop:1.4", .35)], name="d_palos")
X(L1(175), PO, "via@overcast", grp("tun", [(420, 1010), (780, 1030), (1140, 1030), (1500, 1010)], "via", [66, 80, 100, 114], "mourn", 4, k=1.02), cam=C("full", "pull"), name="d_moria")
X(cut(176, "el castigo"), PO, "cerro14@overcast", [fig(K12("has", i), x, 760, 240, 90, "idle", route=[(x, 760), (x2, 1080)], hz=500, run=True, sh=None, wp=None, brow="fear", eyes="wide") for i, (x, x2) in enumerate(((620, 420), (860, 800), (1080, 1140), (1300, 1500)))], over=[rainfx(90)], cam=C("wide", "handheld"), gags=[sfx(L0(176), "march:2.6", .5)], name="d_huia")
X(L1(176), PO, "parch", [fc(K12("has", i), x, 900, 440, p_, "mourn", sh=None, wp=None) for i, (x, p_) in enumerate(((380, 72), (670, 80), (960, 90), (1250, 100), (1540, 108)))], top=[bt(["LA DIEZMA"], w(176, "diezma", dt=-.2), 110, 130, False)], key="paper", cam=C("wide", "push"), gags=[sfx(wt(176, "diezma"), "drums:1", .5)], name="d_diezma")
X(L1(177), PO, "parch", top=[lots(20, (6, 13), a0(177, .1), w(177, "uno de cada", dt=-.1)), lab(960, 800, "≈ 1 de cada 10", w(177, "diez", dt=-.2), 72, RED_, box=True), src(*POL("38"), w(177, "sorteaba"))], key="paper", cam=C("wide", "push"), name="d_sorteo")
X(L1(178), PO, "via@overcast", grp("has", [(400, 1010), (760, 1030), (1160, 1030), (1520, 1010)], "via", [70, 82, 98, 110], "mourn", 4, k=1.05, sh=None, wp=None), over=[dark(70)], cam=C("full", "push"), gags=[sfx(L0(178), "drums:2.6", .4)], name="d_ejecutados")
X(cut(179, "y tenían"), PO, "via@day", [fc(K12("has", 8), 620, 1015, 500, 72, "lleva", item="cebada", brow="sad", mouth="frown", sh=None), fc(K12("has", 9), 1280, 1015, 490, 106, "lleva", item="cebada", brow="sad", mouth="frown", sh=None)], top=[lab(960, 130, "cebada, en vez de trigo", w(179, "cebada", dt=-.1), 56, box=True)], cam=C("full", "push"), name="d_cebada")
X(L1(179), PO, "ext_a@bluehour", grp("has", [(520, 1020), (960, 1035), (1400, 1020)], "ext_a", [76, 90, 104], "frio", 10, k=1.05, sh=None, wp=None), over=[fire([(740, 1040, 60), (1190, 1040, 56)]), glow(960, 960, 460, 40)], top=[lab(960, 130, "fuera de los muros", w(179, "fuera", dt=-.1), 56, box=True)], cam=C("wide", "push"), name="d_fuera")
X(cut(180, "no solo"), 75, "scrib", [fc("josefo", 960, 1010, 600, 86, "talk", brow="worried")], top=[src(*JOS, w(180, "romanos"))], cam=C("full", "push"), name="d_josefo")
X(L1(180), 70, "via@noon", [fc(K12("leg70t", 9), 1180, 1015, 480, 106, "yawn", wp=None), fig(K12("cen70", 1), 620, 1010, 530, 56, "shout", look=44, brow="angry")], top=[lab(1180, 200, "¿pereza?", w(180, "pereza", dt=-.3), 62, RED_, box=True)], cam=C("full", "push"), name="d_pereza")
hostx(L1(181), "talk", .86, 82, brow="raised", name="host_no_castigo")
X(L1(182), PO, "via@golden", [fc("consul", 960, 1005, 540, 88, "offer", mouth="smile")] + grp("has", [(480, 1010), (1440, 1010)], "via", [72, 108], "cheer", 2, k=1.05, sh=None, wp=None, look="cam"), cam=C("full", "push"), name="d_recompensas")
X(L1(183), PO, "via@golden", [fc("consul", 460, 1000, 530, 66, "shout", look=58), fc(K12("has", 3), 960, 1015, 500, 92, "proud", sh=None, wp=None), fc(K12("has", 6), 1260, 1010, 490, 100, "proud", sh=None, wp=None)], under=mass("has", 14, 4, "via", 360, 1560, 680, 840, 90, "cheer", k=.95), top=[src(*POL("39"), w(183, "Polibio"))], cam=C("wide", "push"), gags=[sfx(wt(183, "elogiaba"), "crowd:6", .45)], name="d_elogiaba")
X(L1(184), PO, "parch", [fc(K12("has", 3), 620, 930, 540, 80, "idle", wp="hasta", sh=None, mouth="smile")], top=[icons15([("lanza", 1280, 470, "una lanza", w(184, "lanza", dt=-.2))], 200)], key="paper", cam=C("wide", "push"), name="d_lanza")
X(cut(185, "o unos"), PO, "parch", [fc(K12("has", 4), 960, 930, 530, 86, "muestra", item="copa", sh=None, mouth="smile")], top=[lab(1420, 420, "una copa", w(185, "copa", dt=-.1), 64, box=True)], key="paper", cam=C("wide", "push"), name="d_copa")
X(L1(185), PO, "cerro14@golden", [Rider3(K12("eq", 4), 930, 1010, 400, 60, "stand", coat="chestnut", cloth=(150, 44, 40), look="cam", wp=None, mouth="smile")], top=[lab(960, 130, "adornos para el caballo", w(185, "adornos", dt=-.2), 54, box=True)], cam=C("full", "push"), name="d_adornos")
X(cut(186, "una corona"), PO, "ciudad@day", [ladder3(1010, 1010, 560, 270, 14, 11), fig(K12("has", 5), 1010, 760, 330, 270, "climb", wp=None, sh=None, nocast=True, lift=[(0, 0), (3.0, .34)]), *grp("has", [(420, 1020), (640, 1035), (1480, 1025)], "ciudad", [292, 284, 250], "shout", 6, k=.96)], cam=C("wide", "push"), gags=[sfx(L0(186), "crowd:7", .45)], name="d_muralla")
X(L1(186), PO, "parch", [fc(K12("has", 5), 960, 940, 540, 88, "proud", sh=None, wp=None, mouth="smile")], top=[icons15([("corona", 1440, 420, "corona de oro", a0(186, 3.6))], 170)], key="paper", cam=C("wide", "push"), gags=[sfx(wt(186, "corona"), "file:ting", .4)], name="d_corona")
hostx(L1(187), "shrug", .90, 84, name="host_paga")
X(L1(188), PO, "parch", [fc(K12("has", 8), 400, 930, 580, 74, "manos", sh=None, wp=None, down=False)], top=[coins(990, 470, 2, w(188, "dos", dt=-.1), 130, .25), lab(1170, 740, "2 óbolos al día", w(188, "óbolos", dt=-.1), 70, box=True), src(*POL("39"), w(188, "infantería"))], key="paper", cam=C("wide", "push"), gags=[sfx(wt(188, "dos"), "monedas:2", .5)], name="d_obolos")
X(L1(189), PO, "parch", top=[coins(400, 300, 6, -9, 62, 0, off=[(5, w(189, "comida", dt=-.1)), (4, w(189, "ropa", dt=-.1)), (3, w(189, "armas", dt=-.1)), (2, w(189, "necesitara", dt=-.1))]), icons15([("pan", 480, 680, "la comida", w(189, "comida")), ("tunica", 960, 680, "la ropa", w(189, "ropa")), ("espada", 1440, 680, "las armas", w(189, "armas"))], 130)], key="paper", cam=C("wide", "push"), gags=[sfx(wt(189, "comida"), "monedas:1", .35), sfx(wt(189, "ropa"), "monedas:1", .35), sfx(wt(189, "armas"), "monedas:1", .35)], name="d_descontaban")
X(L1(190), M2, "leon_in@day", [fc("marco_c", 960, 1015, 530, 86, "manos", down=True, mouth="frown", brow="raised")], cam=C("full", "push"), top=[lab(960, 130, "no te hacía rico", w(190, "rico", dt=-.4), 56, box=True)], name="d_rico")

# =================================================================== 191–227  la trampa y el cierre
hostx(L1(191), "tale", .84, 84, name="host_la_trampa")
X(L1(192), VE, "parch", top=[meses15(a0(192, .4), .2), src(*VEG("II, 5"), w(192, "Vegecio"))], key="paper", cam=C("wide", "push"), name="z_verdad")
hostx(L1(193), "refuse", .92, 80, at=.1, mouth="talk", brow="skeptic", name="host_cuidado2")
X(L1(194), VE, "scrib", [tbl(700, 1030, 600, .8), fig("vegecio", 700, 1000, 590, 80, "write", look=None), fc(K12("leg390", 3), 1400, 1010, 560, 108, "idle", sh=None)], over=[crossed(1400, 640, 150, w(194, "soldado", dt=.1))], cam=C("full", "push"), name="z_no_soldado")
X(cut(195, "y miraba"), VE, "cerro14@sunset", grp("leg390", [(420, 1010), (960, 1030), (1500, 1010)], "cerro14", [72, 90, 108], "hurt", 4, k=1.0, look="cam", sh=None, wp="hasta"), over=[smoke([(300, 560, 90), (1640, 560, 100)], 120)], cam=C("wide", "push"), name="z_crisis")
X(L1(195), VE, "parch", [fc("vegecio", 420, 960, 600, 66, "think", look=60)], under=[mass("l120", 12, 4, "llano14", 820, 1840, 560, 800, 96, "idle", k=.9, key="sunset")], over=[lambda pen, t, D: pen.poly([(760, 120), (1900, 120), (1900, 900), (760, 900)], fill=(240, 226, 190, 96), outline=(150, 110, 70), w=8)], top=[lab(1330, 960, "las legiones de antes", w(195, "legiones", dt=-.2), 52, box=True)], key="paper", cam=C("wide", "push"), name="z_nostalgia")
X(L1(196), VE, "parch", top=[cover(300, 440, ["CATÓN", "sobre", "lo militar"], "Catón", "s. II a. C.", w(196, "Catón", dt=-.2), -.06, .78), cover(720, 470, ["FRONTINO", "estrate-", "gemas"], "Frontino", "s. I d. C.", w(196, "Frontino", dt=-.2), .05, .78), rt([(930, 480), (1060, 460), (1180, 480)], w(196, "escogidos", dt=-.3), .6), cover(1480, 500, ["VEGECIO", "compendio de", "técnica militar"], "una mezcla", "s. IV", a0(196, .2), -.02, 1.05), src(*VEG("I, 8"), w(196, "Frontino"), y=1010)], key="paper", cam=C("wide", "push"), name="z_mezcla")
X(L1(197), M2, "campus@golden", legion(7, 4, act="rguard", wp="gladius"), under=mass("l120", 18, 5, "campus", 0, 1920, 650, 840, 90, "idle", k=.8), over=[glow(960, 500, 900, 60, (255, 226, 160))], top=[lab(960, 130, "un ejército ideal", w(197, "ideal", dt=-.2), 60, box=True)], cam=C("wide", "push"), name="z_ideal")
X(L1(198), M2, "parch", top=[meses15(-9, 0, x=520, s=.62, y=520), lambda pen, t, D: (lambda u: (pen.line([(960, 520), (lerp(960, 1830, u), 520)], OUT, 46), pen.line([(960, 520), (lerp(960, 1830, u), 520)], (206, 130, 70), 32)) if u > 0 else None)(ease_io(prog(t, lo(w(198, "solo", dt=-.2)), lo(w(198, "principio", dt=.3))))), lab(1400, 400, "25 años", w(198, "principio", dt=-.1), 70, RED_, box=True)], key="paper", cam=C("wide", "push"), name="z_principio")
X(L1(199), M2, "campus@morning", drill([(760, 1005, 580, 1)], who={0: "marco_l"}, sh="s120") + grp("l120", [(1500, 985)], "campus", [116], "rguard", 5, k=.98, wp="gladius"), cam=C("full", "push"), gags=[sfx(L0(199) + .4, "poste:4", .5)], name="z_no_dejaba")
CU(L1(200), 145, "marco_v", "campus@sunset", 86, "idle", .98, brow="focused", mouth="grim", wp=None, sh=None, name="z_nunca")
X(L1(201), 75, "scrib", [fc("josefo", 960, 1010, 600, 86, "talk")], tags=[("Flavio Josefo", "La guerra de los judíos, III", wt(201, "Josefo"))], cam=C("full", "push"), name="z_josefo")
X(L1(202), 70, "cerro14@day", grp("leg70", [(330, 1005), (650, 1025), (970, 1030), (1290, 1025), (1610, 1005)], "cerro14", [40, 44, 48, 52, 56], "rstab", 1, k=1.02, wp="gladius", off=0.0, per=1.1, look=60), cam=C("wide", "push"), gags=[sfx(L0(202) + .4, "poste:3.4", .4)], name="z_no_esperan")
X(L1(203), 70, "campus@day", [fig(K12("leg70", i * 2), x, 1010, 520, ps, "rstab" if i % 2 == 0 else "rguard", wp="gladius", look=lk, per=1.0) for i, (x, ps, lk) in enumerate(((430, 40, 50), (800, 140, 134), (1180, 40, 50), (1550, 140, 134)))], cam=C("wide", "handheld"), top=[lab(960, 130, "como si estuvieran en guerra", w(203, "guerra", dt=-.6), 52, box=True)], gags=[sfx(L0(203) + .5, "swords:9", .35), sfx(L0(203) + 2.6, "swords:10", .35)], name="z_empeno")
X(cut(204, "ni el desorden"), 70, "cerro14@overcast", grp("leg70", [(300, 1010), (620, 1025), (960, 1032), (1300, 1025), (1620, 1010)], "cerro14", [80, 85, 90, 95, 100], "rguard", 1, k=1.04, look="cam", wp="gladius"), under=mass("leg70", 18, 4, "cerro14", -20, 1940, 620, 860, 90, "idle", k=.88), over=[smoke([(260, 560, 90), (1700, 560, 100)], 120)], cam=C("wide", "push"), name="z_aguantan")
X(L1(204), 70, "cerro14@overcast", grp("leg70", [(300, 1010), (620, 1025), (960, 1032), (1300, 1025), (1620, 1010)], "cerro14", [80, 85, 90, 95, 100], "rguard", 1, k=1.04, look="cam", wp="gladius"), under=mass("leg70", 18, 4, "cerro14", -20, 1940, 620, 860, 90, "idle", k=.88), over=[rain14(14, a0(204, 3.4), w(204, "sitio"), (100, 1820, 800, 1060), ("flecha", "piedra"), 5, (-200, 1200), (-160, -40), .9)], top=[lab(430, 130, "ni el desorden", w(204, "desorden", dt=-.2), 50, box=True), lab(960, 130, "ni el miedo", w(204, "miedo", dt=-.2), 50, box=True), lab(1480, 130, "ni el trabajo", w(204, "trabajo", dt=-.2), 50, box=True)], cam=C("wide", "handheld"), gags=[sfx(wt(204, "desorden"), "arrows:4", .4)], name="z_ni_miedo")
X(L1(205), M2, "parch", [fc("marco_l", 1400, 930, 620, 104, "rguard", wp="gladius")], top=[meses15(-9, 0, x=560, s=.62), crossed(560, 500, 260, w(205, "cuatro", dt=.1))], key="paper", cam=C("wide", "push"), name="z_no_fabricaba")
X(L1(206), M2, "campus@dawn", drill([(760, 1005, 580, 1)], who={0: "marco_r"}), over=[mes(1)], top=[lab(960, 130, "se empezaba", w(206, "empezaba", dt=-.1), 60, box=True)], cam=C("full", "push"), gags=[sfx(L0(206), "poste:2.6", .5)], name="z_empezaba")
X(L1(207), 145, "campus@golden", drill([(760, 1005, 590, 1)], who={0: "marco_v"}, sh="s120"), top=[counter(960, 130, 0, 25, w(207, "veinte", dt=-.4), w(207, "veinticinco", dt=.3), 96, suf=" años de servicio", box=True)], cam=C("full", "push"), gags=[sfx(L0(207) + .3, "poste:4.4", .45)], name="z_engrasada")
X(L1(208), M2, "leon@golden", [fc(K12("sg120", 1), 960, 1020, 440, 86, "idle")] + grp("l120", [(460, 1010), (1460, 1010)], "leon", [72, 108], "idle", 2, k=1.12, look="cam"), cam=C("wide", "push"), top=[lab(960, 130, "existió de verdad", w(208, "existió", dt=-.1), 56, box=True)], name="z_existio")
X(L1(209), 68, "cerro14@morning", [fc("galba", 960, 1010, 550, 86, "shout", wp="gladius")] + grp("leg70", [(430, 1010), (1490, 1010)], "cerro14", [72, 108], "cheer", 4, k=1.02, look="cam"), under=mass("leg70", 16, 4, "cerro14", 60, 1860, 610, 820, 90, "idle", k=.86), tags=[("Galba", "se rebela contra Nerón, año 68", wt(209, "Galba") - .6)], top=[lab(960, 130, "Legio VII · año 68", w(209, "68", dt=-.2), 54, box=True)], cam=C("wide", "push"), gags=[sfx(wt(209, "rebelaba"), "crowd:8", .4)], name="z_galba")
X(L1(210), M2, ("map", "hispania15"), over=[pls(*LEG, w(210, "norte", dt=-.3))], cam=C("medium", "push", None, (.40, .32)), top=[lab(960, 930, "desde el año 74", w(210, "74"), 60, box=True)], name="z_74")
X(L1(211), M2, "parch", top=[timeline(540, 60, 410, [(74, "llega a León", a0(211, .3), True), (390, "sigue allí", w(211, "cuarto", dt=-.3), True)], a0(211), w(211, "cuarto")), counter(960, 800, 0, 300, w(211, "trescientos", dt=-.5), w(211, "trescientos", dt=.5), 96, pre="≈ ", suf=" años")], key="paper", cam=C("wide", "push"), name="z_trescientos")
X(L1(212), NOW, "leon_hoy@day", [fc("host", 760, 1030, 480, 78, "talk"), fc("amiga", 1200, 1030, 450, 104, "look_far")], cam=C("wide", "push"), name="z_leon_hoy")
X(L1(213), M2, "leon@golden", cam=C("wide", "push"), top=[bt(["LEGIO"], a0(213, -.1), 150, 930)], name="z_legio")
X(L1(214), NOW, "leon_hoy@golden", cam=C("wide", "push"), top=[bt(["LEÓN"], a0(214, -.1), 150, 930)], gags=[sfx(L0(214), "file:sting", .3)], name="z_leon")
X(L1(215), M2, "aldea_n@morning", [fc("marco", 960, 1020, 540, 86, "idle", mouth="smile")], cam=C("full", "push"), name="z_campesino")
X(L1(216), M2, "parch", [fc("marco_g", 330, 900, 520, 76, "idle", t_in=w(216, "marchas", dt=-.2), **PK), fig("marco_r", 800, 900, 520, 74, "palo", look="cam", wp="madera", sh="mimbre", t_in=w(216, "postes", dt=-.2)), fc("marco_r", 1240, 900, 520, 96, "dig", t_in=w(216, "palas", dt=-.2)), fc("instructor", 1640, 900, 530, 106, "shout", t_in=w(216, "castigos", dt=-.2))], top=[lab(x, 985, s_, at_, 46, box=True) for x, s_, at_ in ((330, "marchas", w(216, "marchas")), (780, "postes", w(216, "postes")), (1240, "palas", w(216, "palas")), (1640, "castigos", w(216, "castigos")))], key="paper", cam=C("wide", None), name="z_resumen")
X(L1(217), 145, "campus@sunset", [fc("marco_v", 960, 1030, 580, 86, "idle")] + grp("l120", [(420, 1005), (1500, 1005)], "campus", [72, 108], "idle", 5, k=.98, look="cam"), cam=C("full", "push"), name="z_toda_vida")
X(L1(218), M2, "campus@morning", legion(7, 2, act="idle"), under=mass("l120", 18, 5, "campus", 0, 1920, 650, 840, 90, "idle", k=.8), cam=C("wide", "push", "low"), gags=[sfx(L0(218), "drums:2.6", .4)], name="z_gran_arma")
X(L1(219), M2, "parch", top=[icons15([("espada", 620, 470, "una espada mágica", w(219, "espada", dt=-.1)), ("corona", 1300, 470, "un general genial", w(219, "general", dt=-.1))], 180), crossed(620, 470, 200, w(219, "mágica", dt=.2)), crossed(1300, 470, 200, w(219, "genial", dt=.1))], key="paper", cam=C("wide", "push"), name="z_no_magica")
X(L1(220), M2, "campus@dawn", drill([(420, 1000, 470, 1), (960, 1010, 490, 1), (1500, 1000, 470, 1)], 5, who={1: "marco_r"}, off=0.0), top=[bt(["una rutina"], a0(220, -.1), 100, 140)], cam=C("wide", "push"), gags=[sfx(L0(220), "poste:1.3", .55)], name="z_rutina")
X(cut(221, "y también"), M2, ("map", "roma15"), over=[pls(*mp("roma15", a, b), Ab(L0(221) + .6 + i * .22)) for i, (a, b) in enumerate(((-2.7, 54.9), (-1.1, 53.9), (6.4, 51.7), (8.3, 50.0), (16.4, 48.2), (19.1, 47.5), (26.6, 44.1), (36.2, 36.2), (38.3, 34.6), (31.3, 30.0), (6.6, 35.5)))], cam=C("wide", None), top=[lab(960, 950, "cientos de campamentos", w(221, "cientos", dt=-.2), 54, box=True)], name="z_campamentos")
X(L1(221), M2, ("map", "hispania15"), over=[pls(*LEG, w(221, "aquí", dt=-.2))], cam=C("medium", "push", None, (.42, .36)), name="z_aqui")
X(cut(222, "no se equivocaría"), 75, "scrib", [tbl(960, 1030, 600, .95), fc("josefo", 960, 1000, 600, 88, "write")], cam=C("full", "push"), name="z_frase1")
X(L1(222), 70, "campus@golden", [fig(K12("leg70t", i), x, 1010, 500, ps, "club" if i % 2 == 0 else "rguard", wp="madera", sh="mimbre", look=lk, per=1.1) for i, (x, ps, lk) in enumerate(((430, 40, 50), (790, 140, 134), (1190, 40, 50), (1550, 140, 134)))], top=[cite([("«…sus ejercicios, batallas sin sangre;", w(222, "sus ejercicios", dt=-.1)), ("sus batallas, ejercicios con sangre»", w(222, "sus batallas", dt=-.1))], 54, 210), src(*JOS, w(222, "sangre"))], cam=C("wide", "push"), gags=[sfx(wt(222, "ejercicios"), "poste:3", .35)], name="z_frase2")
hostx(L1(223), "talk", .84, 80, brow="raised", name="host_pregunta")
X(L1(224), M2, "parch", [fc("marco_g", 400, 900, 520, 78, "idle", **PK), fig("marco_r", 930, 900, 520, 74, "palo", look="cam", wp="madera", sh="mimbre"), fc("marco_r", 1500, 900, 520, 98, "dig")], top=[lab(960, 130, "¿qué parte es más dura?", a0(224, .2), 60, box=True)] + [lab(x, 985, s_, w(224, q_), 46, box=True) for x, s_, q_ in ((400, "la marcha", "marcha"), (930, "el poste", "poste"), (1500, "la pala", "pala"))], key="paper", cam=C("wide", "push"), name="z_cual")
hostx(L1(225), "wave", .85, 86, name="host_comentarios")
X(L1(226), NOW, "estudio15", [fc("host", 640, 1030, 600, 78, "thumbs"), fc("amiga", 1250, 1030, 560, 106, "thumbs")], over=[heart(960, 560, 100, w(226, "me gusta", dt=-.2))], cam=C("full", "push"), key="interior", name="host_gusta")
X(TOTAL_VO + 1.6, NOW, "estudio15", [fc("host", 620, 1030, 600, 78, "wave"), fc("amiga", 1060, 1030, 560, 92, "wave"), fc("amigo", 1440, 1035, 580, 106, "wave")], cam=C("full", "pull"), key="interior", name="host_adios")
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
    sheet.save(os.path.join(HERE, "qc", f"ep15_{part}.jpg"), quality=86)


def mux():
    import audio15
    lst = os.path.join(BUILD, "segs_all.txt")
    with open(lst, "w") as f:
        for s in SC: f.write(f"file '{s['id']}.mp4'\n")
    wav = os.path.join(BUILD, "mix_all.wav"); audio15.build(wav, SC, TOTAL)
    out = os.path.join(EP, "11_EXPORT", "EP015_legionario_cuatro_meses_v01.mp4"); tmp = out + ".tmp.mp4"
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
