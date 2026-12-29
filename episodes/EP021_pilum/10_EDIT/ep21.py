# -*- coding: utf-8 -*-
"""EP021 «El pilum» — shot table, QC stills, render and mux (v5 system: 1525 wardrobe + armour (ren), warhorses and
riders (horse), gunpowder acts (actions3: arquebus cycle, pikes, sappers, cannon), Pavía/Mirabello/Madrid/Bidasoa plates
(world25), real-geography maps (geomap), chapter cards and name tags).
    python ep21.py list
    python ep21.py stills P0 | all            -> qc/ep9_<part>.jpg (3 frames per shot)
    python ep21.py render [--jobs N] [--part P0] [--force]
    python ep21.py mux                        -> 11_EXPORT/EP021_pilum_v01.mp4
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


# =================================================================== v18 DSL additions (spliced after dsl17 by build18.py)
import cast18, world18, gym18
from cast18 import K12
from gym18 import pira18, oveja18, altar18, pedestal18, vajilla18, monton18
world12.IND.update(world18.IND); world12.IND.update({"estudio18": None, "tienda18": None, "plato18": None, "espacio18": None})
def hostx(end, act="talk", size=.80, psi=84, **k): return CU(end, 2026, "host", "estudio18", psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))
OPEN.update({"llanura18": ("hierba",), "castro18": ("hierba",), "sierra18": ("hierba", "rama"), "tribola18": ("hierba", "rama"), "venus18": ("hierba", "rama"), "camp18": ("hierba", "lanzas"), "erisana18": ("hierba",), "trampa18": ("hierba",), "viseu18": ("rama",), "angola18": ("hierba",), "foso18": (), "oceano18": (), "puerto18": (), "precipicio18": (), "cartago18": (), "zamora18": ("rama",), "frente18": ()})
BB = {"ib18": (-12.965, 35.6, 6.965, 44.2), "med18": (-10, 29.976, 30, 47.524), "hoy18": (-12.501, 35.8, 6.501, 44.0), "ang18": (1.952, -19, 30.048, -3.5)}
def mp(m, lon, lat): b = BB[m]; return ((lon - b[0]) / (b[2] - b[0]) * W, (b[3] - lat) / (b[3] - b[1]) * H)
def ap(c): return ("Apiano, «Sobre Iberia»", c)
DIOD = ("Diodoro de Sicilia, «Biblioteca histórica»", "libro 33 (fragmentos)"); LIV = ("Tito Livio, «Períocas»", "52 y 54"); EUT = ("Eutropio, «Breviario»", "libro 4, 16")


def pj(who, x, g, bg, psi=90, act="idle", k=1.05, **kw): return fc(who, x, g, H12(bg, g, k), psi, act, **kw)
def cosa(fn, x, g, bg, k=1.0, **kw): return Prop3(x, g, H12(bg, g, k), lambda rig, t: fn(rig, t, **kw))
def rebano(bg, pts, k=1.0): return [cosa(oveja18, x, g, bg, k, psi=(40, 150, 75, 120, 20)[i % 5], seed=i * .27 % 1, c=((232, 222, 202), (222, 208, 184), (120, 100, 88))[(i % 7) // 3], graze=i % 3 != 1) for i, (x, g) in enumerate(pts)]
def jl(i, bg, x, g, x1=None, g1=None, psi=66, k=.84, kind="lusc", who=None, **kw):
    """a rider of Lusitania (or a Roman one): stands, or rides from (x, g) to (x1, g1) with the face to us"""
    q = dict(coat=COATS[(i * 2 + (kind == "cv145")) % 5], cloth=((150, 60, 52) if kind == "cv145" else CLO[(i + 1) % 4]), look="cam", hz=_hz(bg), route=None if x1 is None else [(x, g), (x1, g1)], seed=i * .29 % 1); q.update(kw)
    return Rider3(who or K12(kind, i), x, g, H12(bg, g, k), psi, q.pop("gait", "gallop" if x1 is not None else "stand"), **q)
def galopan(bg, n, x0, x1, g, dg=170, start=0, kind="lusc", spread=.8, k=.84, **kw):
    r = random.Random(start + 5); out = []
    for i in range(n): x = lerp(x0, x1, i / max(1, n - 1)); g_ = g + r.uniform(-16, 16); out.append(jl(start + i, bg, x, g_, x + (x - 960) * spread + r.uniform(-30, 30), g_ + dg + r.uniform(-20, 30), 80, k, kind, **kw))
    return out
def lucha(bg, t0, start=0, a="l145", b="lus", ps=(38, 146, 40), k=1.05, xs=(490, 960, 1430), g=(1010, 850, 1010), step=.55, aa="rstab", ab="slash", wa="gladius", wb="falcata", cae=True):
    """close quarters in pairs: the men `a` strike, the men `b` go down one after another"""
    out = []
    for i, x in enumerate(xs):
        h = H12(bg, g[i], k); q = ps[i % len(ps)]; dx = math.cos(math.radians(q)) * h * .44; dg = math.sin(math.radians(q)) * h * .16; f = dict(fall_at=Ab(float(t0) + i * step)) if cae else {}
        out += [fig(K12(a, start + i * 2), x - dx, g[i] - dg, h, q, aa, wp=wa, look=(q + 90) / 2 + 8, per=1.3, off=i * .4, brow="angry"), fig(K12(b, start + i + 1), x + dx, g[i] + dg, h * .98, q + 180, ab, wp=wb, look=118 if q < 90 else 62, brow="fear", mouth="o", **f)]
    return out
def lanzadas(t0, t1, box, n=16, seed=4, dir=1): f = rain14(n, t0, t1, box, ("flecha",), seed, x0=(-200, 300) if dir > 0 else (1620, 2100), y0=(300, 460), fl=.7); return f


def papel(x, y, lines, at, w_=300, tilt=-.04, seal=True, size=40, out=None):
    """a letter with a wax seal drops on the table"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .35))
        if u <= .02 or (out is not None and t > lo(out)): return
        h_ = 60 + len(lines) * size * .82; yy = y - (1 - u) * 260; c, n = math.cos(tilt), math.sin(tilt); P = lambda a, b: (x + a * c - b * n, yy + a * n + b * c); pen.poly([P(-w_ + 12, -h_ + 14), P(w_ + 12, -h_ + 14), P(w_ + 12, h_ + 14), P(-w_ + 12, h_ + 14)], fill=(70, 50, 40, 90), outline=None, w=0); pen.poly([P(-w_, -h_), P(w_, -h_), P(w_ + 8, h_), P(-w_ - 6, h_)], fill=(238, 222, 184), outline=OUT, w=5)
        for i, s in enumerate(lines): pen.text(P(0, (i - (len(lines) - 1) / 2) * size * 1.5 - (14 if seal else 0)), s, F("BOOKOSB.TTF" if i == 0 else "BOOKOSI.TTF", size), fill=PAPER)
        if seal: q = P(w_ - 60, h_ - 20); pen.ellipse(q[0], q[1], 36, 36, fill=(170, 40, 36), outline=OUT, w=4); pen.ellipse(q[0], q[1], 24, 24, fill=(196, 60, 50), outline=(120, 26, 26), w=3)
    return f
def _tela(pen, x, y, w_, h_, t, bands, amp=16, n=22, ph=0.0):
    """a waving cloth: bands = [(v0, v1, colour)]"""
    q = lambda u, v: (x + w_ * u, y + h_ * v + amp * u * math.sin(u * 6.5 - t * 3.4 + ph) + 5 * math.sin(t * 2 + ph) * u)
    for v0, v1, c in bands: pen.poly([q(i / n, v0) for i in range(n + 1)] + [q(i / n, v1) for i in range(n, -1, -1)], fill=c, outline=None, w=0)
    pen.line([q(i / n, 0) for i in range(n + 1)] + [q(i / n, 1) for i in range(n, -1, -1)] + [q(0, 0)], OUT, 4); [pen.poly([q(i / n, 0), q((i + 1.6) / n, 0), q((i + 1.6) / n, 1), q(i / n, 1)], fill=(20, 14, 20, int(38 * max(0, math.sin(i / n * 6.5 - t * 3.4 + ph + 1.2)))), outline=None, w=0) for i in range(0, n - 1, 1)]; return q
def bandera18(x, y, w_, h_, kind, at=None):
    def f(pen, t, D):
        u = 1.0 if at is None else back_out(prog(t, lo(at), lo(at) + .4))
        if u < .05: return
        W_, H_ = w_ * u, h_ * u; pen.line([(x, y - 24), (x, y + H_ * 2.1)], OUT, 18); pen.line([(x, y - 24), (x, y + H_ * 2.1)], (150, 112, 72), 11); pen.ellipse(x, y - 30, 14, 14, fill=GOLD, outline=OUT, w=4)
        if kind == "es": q = _tela(pen, x, y, W_, H_, t, ((0, .25, (190, 36, 40)), (.25, .75, (240, 196, 60)), (.75, 1, (190, 36, 40)))); c = q(.32, .5); pen.poly([(c[0] - 22, c[1] - 30), (c[0] + 22, c[1] - 30), (c[0] + 22, c[1] + 12), (c[0], c[1] + 32), (c[0] - 22, c[1] + 12)], fill=(170, 50, 50), outline=OUT, w=3)
        else: q = _tela(pen, x, y, W_, H_, t, ((0, 1, (190, 40, 44)),)); n = 22; g_ = lambda u_, v: q(u_, v); pen.poly([g_(i / 20 * .4, 0) for i in range(21)] + [g_(i / 20 * .4, 1) for i in range(20, -1, -1)], fill=(40, 112, 72), outline=OUT, w=3); c = g_(.4, .5); r = H_ * .22; pen.ellipse(c[0], c[1], r, r, fill=(236, 200, 76), outline=OUT, w=3); pen.poly([(c[0] - r * .5, c[1] - r * .55), (c[0] + r * .5, c[1] - r * .55), (c[0] + r * .5, c[1] + r * .2), (c[0], c[1] + r * .7), (c[0] - r * .5, c[1] + r * .2)], fill=(238, 236, 228), outline=OUT, w=3)
    return f
def bermeja(x, y, L_, s, at, cuenta=None):
    """the Seña Bermeja of Zamora: loose strips on a pole, eight red ones and a green one on top"""
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .5))
        if u < .03: return
        pen.line([(x, y - 60), (x, y + s * 9 + 260)], OUT, 26); pen.line([(x, y - 60), (x, y + s * 9 + 260)], (150, 112, 72), 17); pen.poly([(x, y - 150), (x + 22, y - 90), (x, y - 56), (x - 22, y - 90)], fill=(206, 210, 218), outline=OUT, w=5)
        for i in range(9):
            n = 26; c = (52, 124, 74) if i == 0 else (190, 34, 40); hot = cuenta is not None and i > 0 and t >= lo(cuenta) + (i - 1) * .14; ln = L_ * u * (1 - .035 * ((i * 5) % 4)); q = lambda k, v: (x + ln * k, y + i * s + v * s * .86 + (22 + 5 * i) * k * math.sin(k * 6 - t * 3.6 + i * .5) + 40 * k * k * (i / 8 - .2)); pen.poly([q(k / n, 0) for k in range(n + 1)] + [q(k / n, 1) for k in range(n, -1, -1)], fill=sh17(c, 1.14 if hot else 1), outline=OUT, w=4); pen.line([q(k / n, .24) for k in range(1, n)], sh17(c, 1.3), 3)
            if hot: pen.text((x - 66, y + i * s + s * .44), str(i), F("BOOKOSB.TTF", 52), fill=(250, 240, 214), stroke=5, stroke_fill=(70, 30, 26))
    return f
def dispersa(t0, t1, n=120, seed=3, tri=(1560, 300), c0=(760, 600)):
    """the order of battle dissolves in every direction and gathers again in Tribola"""
    r = random.Random(seed); L = [((c0[0] + (i % 20 - 9.5) * 24, c0[1] + (i // 20 - 2.5) * 30), r.uniform(0, 6.283), r.uniform(260, 560), r.uniform(0, .5)) for i in range(n)]
    def f(pen, t, D):
        a, b = lo(t0), lo(t1)
        for j in range(3):
            for i in range(5): x, y = 170 + j * 62, 420 + i * 86; pen.poly([(x, y), (x + 48, y), (x + 48, y + 66), (x, y + 66)], fill=(176, 44, 38), outline=OUT, w=4); pen.line([(x + 6, y + 60), (x + 42, y + 6)], (236, 220, 190), 4)
        pen.text((250, 372), "romanos", F("BOOKOSB.TTF", 44), fill=(150, 36, 34)); k = back_out(prog(t, b - .2, b + .3))
        if k > .05: pen.ellipse(tri[0], tri[1], 120 * k, 88 * k, fill=(226, 204, 150), outline=OUT, w=6); pen.text((tri[0], tri[1] - 124), "TRIBOLA", F("BOOKOSB.TTF", 58), fill=PAPER)
        for (x, y), an, d, dl in L:
            u = ease_io(prog(t, a + dl, a + dl + 1.5)); v = ease_io(prog(t, b + dl * .8, b + dl * .8 + 1.6)); p = ((lambda q_: q_ if q_ > 400 else 400 + (400 - q_) * .8)(x + math.cos(an) * d * u * 1.35), max(150, min(980, y + math.sin(an) * d * u * .8))); q = (lerp(p[0], tri[0] + math.cos(an * 3) * 90 * (dl + .4), v), lerp(p[1], tri[1] + math.sin(an * 3) * 62 * (dl + .4), v))
            if 0 < u < 1: pen.line([(lerp(x, p[0], max(0, .6)), lerp(y, p[1], .6)), p], (150, 110, 70), 3)
            pen.ellipse(q[0], q[1], 11, 11, fill=(96, 120, 76), outline=OUT, w=3)
        if t < a + .4: pen.text((c0[0], c0[1] - 130), "orden de batalla", F("BOOKOSBI.TTF", 44), fill=PAPER)
    return f
def planeta(x, y, r, at, sx=560, sy=520, sr=150, nombre=None, estrella=None):
    """the orange star and its giant planet"""
    def f(pen, t, D):
        for k, a_ in ((2.1, 26), (1.6, 44), (1.25, 80)): pen.ellipse(sx, sy, sr * k * (1 + .02 * math.sin(t * 3)), sr * k * (1 + .02 * math.sin(t * 3)), fill=(255, 150, 60, a_), outline=None, w=0)
        pen.ellipse(sx, sy, sr, sr, fill=(250, 158, 66), outline=(120, 50, 30), w=5); [pen.ellipse(sx + a * sr, sy + b * sr, sr * c, sr * c * .5, fill=(255, 190, 96), outline=None, w=0) for a, b, c in ((-.3, -.4, .3), (.35, -.1, .22), (-.1, .45, .34))]
        u = back_out(prog(t, lo(at), lo(at) + .6)); R = r * u
        if u > .05:
            pen.ellipse(x, y, R, R, fill=(196, 156, 120), outline=OUT, w=7)
            for i in range(9): v = -.82 + i * .205; w_ = math.sqrt(max(0, 1 - v * v)) * .985; hh = .085; P = [(x + R * w_ * s, y + R * (v + .03 * math.sin(s * 5 + i + t * .6))) for s in np_lin(-1, 1, 18)]; pen.poly(P + [(a, b + R * hh) for a, b in P[::-1]], fill=((226, 196, 156), (168, 118, 92), (210, 172, 130))[i % 3], outline=None, w=0)
            pen.ellipse(x + R * (.3 + .1 * math.sin(t * .4)), y + R * .3, R * .20, R * .11, fill=(190, 84, 60), outline=(120, 60, 46), w=3); pen.poly([(x + R * math.cos(a), y + R * math.sin(a)) for a in np_lin(-1.45, 1.45, 24)] + [(x + R * .55 * math.cos(a), y + R * math.sin(a)) for a in np_lin(1.45, -1.45, 24)], fill=(20, 14, 34, 120), outline=None, w=0); pen.ellipse(x, y, R, R, fill=None, outline=OUT, w=7)
        for s, a, X_0, Y_0, z in ((nombre, nombre and nombre[1], x, y - r - 60, 76), (estrella, estrella and estrella[1], sx, sy + sr + 90, 52)):
            if s and t >= lo(a): pen.text((X_0, Y_0), s[0], F("BOOKOSB.TTF", z), fill=(252, 240, 214), stroke=6, stroke_fill=(30, 20, 40))
    return f
def trampa18(t0, x=960, y=600, r=300):
    """a hand-drawn ring closes"""
    return lambda pen, t, D: pen.line([(x + r * 1.7 * math.cos(a), y + r * .6 * math.sin(a)) for a in np_lin(-1.57, -1.57 + 6.283 * ease_io(prog(t, lo(t0), lo(t0) + 1.0)), 60)], RED_, 12) if t > lo(t0) + .03 else None
def estatua_z(bg, x, g, who="estatua18", act="estatua", k=1.12, ks=1.22, psi=86):
    """the bronze of Barrón on its granite: the statue stands on the pedestal"""
    P_ = cosa(pedestal18, x, g, bg, k, ariete=who == "estatua18"); f = fc(who, x, g - H12(bg, g, k) * 1.245, H12(bg, g, ks), psi, act, nocast=True); f.zs = g + 1; f.shadow = False; return [P_, f]
def bandada_g(n=5, y=(140, 330), seed=3):
    """gulls"""
    r = random.Random(seed); L = [(r.uniform(0, W), r.uniform(*y), r.uniform(26, 46), r.uniform(20, 46), r.random() * 6) for _ in range(n)]
    def f(pen, t, D):
        for x, y_, s, v, ph in L: a = math.sin(t * 5 + ph) * .5; X_0 = (x + v * t) % (W + 100) - 50; pen.line([(X_0 - s, y_ - s * a), (X_0 - s * .4, y_ - s * .25), (X_0, y_), (X_0 + s * .4, y_ - s * .25), (X_0 + s, y_ - s * a)], (60, 56, 62), 5)
    return f
def lluviafina(n=80, a=120):
    r = random.Random(9); L = [(r.uniform(0, W), r.uniform(0, H), r.uniform(.8, 1.2)) for _ in range(n)]
    return lambda pen, t, D: [pen.line([(x - 8, (y + 1500 * t * q) % (H + 60) - 60), (x - 16, (y + 1500 * t * q) % (H + 60) - 14)], (206, 216, 226, a), 3) for x, y, q in L]
def timeline(y, a, b, marks, at0, at1):
    """marks = [(year, label, word time, up?)]; years before Christ are written as such"""
    X_ = lambda yr: 260 + 1400 * (yr - a) / (b - a)
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at0), lo(at1))); pen.line([(260, y), (260 + 1400 * u, y)], OUT, 16); pen.line([(260, y), (260 + 1400 * u, y)], (190, 60, 50), 9)
        for yr, s, at, up in marks:
            k = back_out(prog(t, lo(at), lo(at) + .4))
            if k <= 0: continue
            x = X_(yr); d = -1 if up else 1; pen.ellipse(x, y, 20 * k, 20 * k, fill=GOLD, outline=OUT, w=4); pen.line([(x, y + d * 24), (x, y + d * 80)], OUT, 4); pen.text((x, y + d * 116), f"{-yr} a. C." if yr < 0 else str(yr), F("BOOKOSB.TTF", 62), fill=PAPER); pen.text((x, y + d * 178), s, F("BOOKOSI.TTF", 40), fill=(120, 70, 50))
    return f
def nieve18(n=70):
    r = random.Random(4); L = [(r.uniform(0, W), r.uniform(0, H), r.uniform(.7, 1.3), r.uniform(0, 6)) for _ in range(n)]
    return lambda pen, t, D: [pen.ellipse((x + 40 * math.sin(t * .9 + p)) % W, (y + 120 * t * q) % (H + 20) - 10, 5 * q, 5 * q, fill=(248, 250, 252, 220), outline=None, w=0) for x, y, q, p in L]
def lampara18(x, y, s=1.0):
    """a small oil lamp and its light"""
    def f(pen, t, D):
        k = 1 + .06 * math.sin(t * 11) + .04 * math.sin(t * 17 + 1)
        for r_, a in ((330, 16), (220, 26), (130, 42), (70, 70)): pen.ellipse(x, y - 40 * s, r_ * k * s, r_ * k * s, fill=(255, 190, 90, a), outline=None, w=0)
        pen.poly([(x - 60 * s, y - 18 * s), (x + 50 * s, y - 18 * s), (x + 82 * s, y - 30 * s), (x + 78 * s, y - 12 * s), (x + 36 * s, y + 20 * s), (x - 40 * s, y + 20 * s)], fill=(176, 104, 64), outline=OUT, w=4); fx, fy = x + 78 * s, y - 30 * s; [pen.poly([(fx - 12 * q * s, fy), (fx - 9 * q * s, fy - 22 * q * s), (fx + 5 * math.sin(t * 9) * s, fy - 58 * q * k * s), (fx + 10 * q * s, fy - 20 * q * s), (fx + 11 * q * s, fy)], fill=c, outline=None, w=0) for q, c in ((1, (244, 140, 50)), (.6, (255, 226, 130)))]
    return f
def destello18(at):
    """the blow is not shown: the lamp goes out in a red blink"""
    return lambda pen, t, D: pen.poly([(-10, -10), (W + 10, -10), (W + 10, H + 10), (-10, H + 10)], fill=(110, 16, 20, int(210 * math.exp(-max(0, t - lo(at)) * 1.6))) if t < lo(at) + .5 else (10, 8, 14, int(200 * min(1, (t - lo(at) - .5) * 2 + .4))), outline=None, w=0) if t >= lo(at) else None
def brasas18(x, y, n=46, seed=8):
    """sparks rising from the pyre into the night"""
    r = random.Random(seed); L = [(r.uniform(-240, 240), r.uniform(0, 1), r.uniform(.12, .26), r.uniform(3, 8), r.uniform(0, 6)) for _ in range(n)]
    def f(pen, t, D):
        for dx, p, v, s, ph in L: u = (p + t * v) % 1; pen.ellipse(x + dx * (1 - .3 * u) + 40 * math.sin(t * 1.4 + ph) * u, y + 180 - 760 * u, s * (1 - .5 * u), s * (1 - .5 * u), fill=(255, 170 + int(60 * (1 - u)), 80, int(230 * (1 - u) ** .7)), outline=None, w=0)
    return f
def marco18(x, y, a, b, at):
    """the frame of a painted portrait"""
    def f(pen, t, D):
        k = back_out(prog(t, lo(at), lo(at) + .4))
        if k < .05: return
        for q, c, w_ in ((0, OUT, 46), (0, (196, 150, 70), 34), (14, (240, 206, 120), 6), (-14, (120, 80, 40), 6)): A, B = (a - q) * k, (b - q) * k; pen.line([(x - A, y - B), (x + A, y - B), (x + A, y + B), (x - A, y + B), (x - A, y - B)], c, w_)
    return f


# =================================================================== v19 DSL additions (spliced after dsl18 by build19.py)
import cast19, world19, gym19
from cast19 import K12
from gym19 import cesta19, tumba19, barco19, arcones19, insignia_clavada
world12.IND.update(world19.IND); world12.IND.update({"estudio19": None, "hades19": None})
def hostx(end, act="talk", size=.80, psi=84, bg="estudio19", **k): return CU(end, 2026, "host", bg, psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))
OPEN.update({"limia19": (), "limian19": (), "camino19": ("hierba", "rama"), "foro19": (), "templo19": (), "moron19": (), "olisipo19": (), "duero19": (), "mino19": (), "castro19": ("hierba",), "talabriga19": ("hierba",), "casa19": ("hierba", "rama"), "academia19": ("rama",), "ocaso19": (), "tumbas19": ("rama",), "puente19": (), "xinzo19": ()})
BB.update({"ib19": (-12.965, 35.6, 6.965, 44.2), "norte19": (-13.606, 38.3, -0.394, 43.9), "hoy19": (-9.835, 41.3, -6.365, 42.75)})
LIV19 = ("Tito Livio, «Períocas»", "55"); EST19 = lambda c: ("Estrabón, «Geografía»", c); FLO = ("Floro, «Epítome»", "1, 33"); PLU = ("Plutarco, «Cuestiones romanas»", "34")
RIOS = {"Tajo": [(-4.03, 39.86), (-5.2, 39.8), (-6.9, 39.7), (-7.5, 39.66), (-8.2, 39.46), (-8.5, 39.38), (-8.75, 39.15), (-9.0, 38.85), (-9.3, 38.68)], "Duero": [(-3.6, 41.65), (-4.9, 41.5), (-5.75, 41.5), (-6.25, 41.52), (-6.93, 41.03), (-7.2, 41.16), (-7.79, 41.16), (-8.2, 41.07), (-8.67, 41.14)],
        "Limia": [(-7.62, 42.12), (-7.73, 42.05), (-7.92, 41.97), (-8.05, 41.92), (-8.2, 41.87), (-8.42, 41.81), (-8.58, 41.77), (-8.72, 41.72), (-8.84, 41.69)], "Miño": [(-7.54, 43.02), (-7.72, 42.66), (-7.87, 42.34), (-8.12, 42.27), (-8.33, 42.10), (-8.65, 42.05), (-8.76, 41.95), (-8.87, 41.87)],
        "Raya": [(-8.87, 41.87), (-8.65, 42.05), (-8.33, 42.10), (-8.2, 42.13), (-8.18, 41.98), (-8.17, 41.86), (-8.06, 41.81), (-7.92, 41.88), (-7.88, 41.93), (-7.6, 41.84), (-7.42, 41.82), (-7.2, 41.88), (-6.98, 41.96), (-6.6, 41.95), (-6.55, 41.70), (-6.4, 41.67)]}
def rio19(m, name, at, dur=1.2, w_=12, label=None, dx=0, dy=-46, size=52, col=(56, 128, 168), dash=False):
    """a river runs on the map from its source to the sea; a border is drawn in dashes"""
    q = [mp(m, *p) for p in RIOS[name]]; P = []; r = random.Random(len(name))
    for a, b in zip(q, q[1:]): n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 14)); P += [(lerp(a[0], b[0], i / n) + r.uniform(-3, 3), lerp(a[1], b[1], i / n) + r.uniform(-3, 3)) for i in range(n)]
    P.append(q[-1]); amp = 0 if dash else 7; P = [(x, y + amp * math.sin(i * .62) + amp * .7 * math.sin(i * .27 + 1)) if 0 < i < len(P) - 1 else (x, y) for i, (x, y) in enumerate(P)]; mid = P[len(P) // 2]
    def f(pen, t, D):
        k = 1.0 if at is None else ease_io(prog(t, lo(at), lo(at) + dur)); n = int(len(P) * k)
        if n < 2: return
        if dash: [pen.line(P[i:i + 2], col, w_) for i in range(0, n - 1, 3)]
        else:
            pen.line(P[:n], (30, 60, 84), w_ + 7); pen.line(P[:n], col, w_); s = int(t * 26) % 9; [pen.line(P[i:i + 2], (196, 226, 236), w_ * .4) for i in range(s, n - 2, 9)]
        if label and k > .5: pen.text((mid[0] + dx, mid[1] + dy), label, F("BOOKOSBI.TTF", size), fill=(24, 66, 96), stroke=6, stroke_fill=(244, 234, 206), alpha=int(255 * min(1, (k - .5) * 4)))
    return f
def moj(who, x, g, bg, psi, act="idle", k=1.05, hondo=.30, **kw): return pj(who, x, g, bg, psi, act, k, dip=hondo, **kw)
def vadean(kind, bg, pts, x1=None, g1=None, start=0, k=1.0, hondo=.30, who=None, **kw):
    """men who wade towards us (or stand in the river): [(x, g, x1, g1)] or [(x, g)]"""
    out = []
    for i, p in enumerate(pts):
        w_ = (who or {}).get(i) or K12(kind, start + i); x, g = p[:2]; h = H12(bg, g, k)
        if len(p) == 4: out.append(fc(w_, x, g, h, 90, "idle", dip=hondo, route=[(x, g), (p[2], p[3])], hz=_hz(bg), pace=kw.get("pace", .55), end=90, **{a: b for a, b in kw.items() if a != "pace"}))
        else: out.append(fc(w_, x, g, h, 74 + (i * 11) % 34, kw.get("act", "idle"), dip=hondo, **{a: b for a, b in kw.items() if a != "act"}))
    return out
def brillos(y0, y1, n=70, seed=5, col=(255, 240, 196), v=30):
    """the light of the sky dances on the water"""
    r = random.Random(seed); L = [(r.uniform(0, W), r.random(), r.uniform(0, 6)) for _ in range(n)]
    def f(pen, t, D):
        for x, u, p in L:
            a = math.sin(t * 2.4 + p * 3)
            if a > 0: y = lerp(y0, y1, u ** 1.4); L_ = (12 + 60 * u) * a; xx = (x + v * t * (.4 + u)) % (W + 80) - 40; pen.line([(xx - L_, y), (xx + L_, y)], (*col, int(170 * a)), 2 + 3 * u)
    return f
def velo19(at, dur=1.0, col=(214, 230, 236), a=150):
    """everything pales: memory goes"""
    return lambda pen, t, D: pen.poly([(-10, -10), (W + 10, -10), (W + 10, H + 10), (-10, H + 10)], fill=(*col, int(a * ease_io(prog(t, lo(at), lo(at) + dur)))), outline=None, w=0) if t > lo(at) else None
def _ico19(pen, kind, x, y, s, a=255):
    q = lambda c: (*c, a); P = lambda L: [(x + u * s, y + v * s) for u, v in L]
    if kind == "madre": pen.ellipse(x, y - .10 * s, .34 * s, .40 * s, fill=q((222, 176, 136)), outline=q(OUT), w=4); pen.poly(P([(-.40, -.02), (-.36, -.42), (0, -.62), (.36, -.42), (.40, -.02), (.26, -.30), (0, -.38), (-.26, -.30)]), fill=q((150, 138, 128)), outline=q(OUT), w=4); [pen.line(P([(d - .06, -.10), (d + .06, -.10)]), q(OUT), 4) for d in (-.14, .14)]; pen.line(P([(-.10, .10), (0, .15), (.10, .10)]), q((150, 60, 50)), 5); pen.poly(P([(-.52, .62), (-.34, .32), (.34, .32), (.52, .62)]), fill=q((206, 150, 104)), outline=q(OUT), w=4)
    elif kind == "hijos":
        for d, z, c, h_ in ((-.26, 1, (90, 62, 42), 0), (.28, .86, (120, 80, 50), .10)): pen.ellipse(x + d * s, y + (-.06 + h_) * s, .22 * z * s, .26 * z * s, fill=q((232, 188, 148)), outline=q(OUT), w=4); pen.poly([(x + (d + u * z) * s, y + (h_ + v * z) * s) for u, v in ((-.25, -.06), (-.20, -.34), (0, -.42), (.20, -.34), (.25, -.06), (.12, -.20), (-.12, -.20))], fill=q(c), outline=q(OUT), w=4); [pen.ellipse(x + (d + e * z) * s, y + (-.04 + h_) * s, 4, 6, fill=q(OUT), outline=None, w=0) for e in (-.09, .09)]; pen.line([(x + (d - .07) * s, y + (.08 + h_) * s), (x + d * s, y + (.12 + h_) * s), (x + (d + .07) * s, y + (.08 + h_) * s)], q((150, 60, 50)), 4); pen.poly([(x + (d + u * z) * s, y + (.24 + h_ + v) * s) for u, v in ((-.26, .40), (-.18, 0), (.18, 0), (.26, .40))], fill=q(((214, 196, 156), (206, 130, 100))[d > 0]), outline=q(OUT), w=4)
    elif kind == "camino": pen.poly(P([(-.8, .2), (-.3, -.10), (.3, -.16), (.8, .1), (.8, .7), (-.8, .7)]), fill=q((170, 164, 96)), outline=q(OUT), w=3); pen.poly(P([(.20, -.13), (.26, -.13), (.10, .14), (.36, .70), (-.30, .70), (-.06, .16)]), fill=q((236, 218, 172)), outline=q(OUT), w=3); pen.poly(P([(.02, -.10), (.02, -.34), (.40, -.34), (.40, -.10)]), fill=q((240, 220, 180)), outline=q(OUT), w=3); pen.poly(P([(-.03, -.32), (.06, -.50), (.36, -.50), (.45, -.32)]), fill=q((200, 108, 72)), outline=q(OUT), w=3); pen.poly(P([(-.52, .10), (-.42, -.56), (-.32, .10)]), fill=q((76, 102, 66)), outline=q(OUT), w=3)
    elif kind == "nombre": pen.poly(P([(-.72, -.30), (.72, -.30), (.72, .34), (-.72, .34)]), fill=q((226, 196, 140)), outline=q(OUT), w=5); pen.text((x, y + .02 * s), "CAYO", F("BOOKOSB.TTF", max(8, .42 * s)), fill=(72, 44, 30), alpha=a)
def recuerdo(x, y, s, kind, at, borra=None, dur=1.1, seed=1):
    """a memory in a cloud of light; at `borra` the water takes it: it breaks into drops and pales"""
    r = random.Random(seed); G = [(r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(.5, 1.3)) for _ in range(34)]
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .45)); v = 0 if borra is None else ease_io(prog(t, lo(borra), lo(borra) + dur))
        if u < .05: return
        z = s * u; yy = y + 8 * math.sin(t * 1.6 + seed); a = int(255 * (1 - v))
        if a > 8:
            for k, al in ((1.28, 40), (1.14, 80)): pen.ellipse(x, yy, z * k, z * .92 * k, fill=(255, 246, 214, int(al * (1 - v))), outline=None, w=0)
            pen.ellipse(x, yy, z, z * .92, fill=(250, 240, 212, a), outline=(*OUT, a), w=5); _ico19(pen, kind, x, yy, z * .86, a)
        if 0 < v < 1:
            for gx, gy, q in G: pen.ellipse(x + gx * z * (.8 + .3 * v), yy + gy * z * .7 + 340 * v * v * q, 13 * q * (1 - v * .5), 18 * q * (1 - v * .5), fill=(150, 200, 220, int(230 * math.sin(math.pi * v))), outline=None, w=0)
    return f
def palabra(x, y, s, at, borra=None, size=150, col=(250, 240, 214), st=(40, 60, 76), dur=1.3):
    """a word written on the water; the current takes its letters one by one"""
    fnt = F("BOOKOSB.TTF", size); wd = [fnt.getlength(c) / SS if fnt.getlength("M") > size * 1.4 else fnt.getlength(c) for c in s]; tot = sum(wd)
    def f(pen, t, D):
        k = ease_out(prog(t, lo(at), lo(at) + .5))
        if k < .03: return
        xx = x - tot / 2
        for i, c in enumerate(s):
            v = 0 if borra is None else ease_io(prog(t, lo(borra) + i * .09, lo(borra) + i * .09 + dur)); cx = xx + wd[i] / 2; xx += wd[i]; a = int(255 * k * (1 - v))
            if a > 4 and c != " ": pen.text((cx + 260 * v * v, y + 7 * math.sin(t * 2.2 + i * .7) + 60 * v), c, fnt, fill=col, stroke=7, stroke_fill=st, alpha=a)
    return f
def nombres(L_, x0=960, y0=300, size=74):
    """names that fly over the water: [(name, word time, x of the man, y of the man)]"""
    def f(pen, t, D):
        for i, (s, at, x, y) in enumerate(L_):
            u = prog(t, lo(at), lo(at) + 1.1)
            if u <= 0: continue
            e = ease_io(u); a = int(255 * min(1, u * 5) * (1 - max(0, (t - lo(at) - 1.9)) * 2 if t - lo(at) > 1.9 else 1))
            if a > 5: pen.text((lerp(x0, x, e), lerp(y0, y, e) - 90 * math.sin(math.pi * e)), s, F("BOOKOSB.TTF", max(10, int(size * (.5 + .5 * e)))), fill=(250, 240, 214), stroke=7, stroke_fill=(120, 34, 32), alpha=a)
    return f
def sestercio(x, y, r, at, giro=.9, out=None):
    """one coin: spins down and lies there. 138 BC: a small silver piece with Roma and the Twins, mark IIS"""
    def f(pen, t, D):
        u = prog(t, lo(at), lo(at) + giro)
        if u <= 0: return
        e = ease_out(u); c = abs(math.cos((1 - e) * 14)); w_ = max(.06, c) * r; yy = lerp(y - 700, y, e); pen.ellipse(x + 12, yy + 16, w_ * 1.02, r, fill=(40, 28, 24, 90), outline=None, w=0); pen.ellipse(x, yy, w_, r, fill=(206, 208, 212), outline=OUT, w=8); pen.ellipse(x, yy, w_ * .88, r * .88, fill=(224, 226, 228), outline=(136, 138, 146), w=4)
        if c > .55:
            q = lambda L: [(x + a * w_, yy + b * r) for a, b in L]; g1, g2, g3 = (176, 178, 188), (198, 200, 208), (92, 94, 106)
            pen.poly(q([(-.24, .58), (-.14, .30), (-.18, .08), (-.16, -.12), (.10, -.22), (.30, -.16), (.36, -.04), (.47, .09), (.38, .13), (.40, .20), (.36, .24), (.38, .30), (.30, .39), (.14, .38), (.10, .44), (.20, .62)]), fill=g1, outline=g3, w=5); pen.poly(q([(-.40, .20), (-.38, -.20), (-.20, -.48), (.08, -.56), (.32, -.40), (.44, -.14), (.30, -.17), (.10, -.20), (-.04, -.02), (-.10, .14), (-.24, .28)]), fill=g2, outline=g3, w=5)
            pen.poly(q([(.10, -.56), (.02, -.76), (-.24, -.74), (-.46, -.52), (-.54, -.20), (-.38, -.30), (-.18, -.50)]), fill=g1, outline=g3, w=4); [pen.line(q([(-.12 - .05 * k_, -.10 + .05 * k_), (-.32 - .03 * k_, -.32 + .08 * k_)]), g3, 5) for k_ in range(4)]; pen.line(q([(.20, -.05), (.30, -.05)]), g3, 6); pen.line(q([(.26, .24), (.36, .24)]), g3, 5); pen.ellipse(x + .02 * w_, yy + .20 * r, .03 * w_, .04 * r, fill=g3, outline=None, w=0)
            pen.text((x - w_ * .62, yy + r * .12), "IIS", F("BOOKOSB.TTF", max(8, int(r * .26))), fill=(96, 98, 108))
    return f
def sol19(t0, t1, x=960, y=500, r=120, y0=260):
    """the sun goes down into the ocean and is put out: red disc, broken road of light, a breath of steam"""
    def f(pen, t, D):
        u = prog(t, lo(t0), lo(t1)); cy = lerp(y0, y + r * 1.06, u); up = min(1.0, max(0.0, (y - (cy - r)) / (2 * r)))
        for k, a in ((3.4, 26), (2.4, 40), (1.6, 66)):
            n = 40; P = [(x + r * k * math.cos(q), min(y, cy + r * k * math.sin(q))) for q in np_lin(0, 6.283, n)]; pen.poly(P, fill=(255, 170, 80, int(a * (.35 + .65 * up))), outline=None, w=0)
        if up > .01: pen.poly([(x + r * math.cos(q), min(y, cy + r * math.sin(q))) for q in np_lin(0, 6.283, 60)], fill=(250, 128, 58), outline=(150, 50, 36), w=4); pen.poly([(x + r * .8 * math.cos(q), min(y, cy + r * .8 * math.sin(q))) for q in np_lin(0, 6.283, 60)], fill=(255, 170, 84), outline=None, w=0)
        for i in range(22): v = i / 21; yy = y + 8 + 300 * v; w_ = r * (.9 + .9 * v) * (.55 + .45 * math.sin(t * 2.6 + i * 1.9)) * (.25 + .75 * up); pen.line([(x - w_ + 24 * math.sin(i * 2.1), yy), (x + w_ + 24 * math.sin(i * 2.1), yy)], (255, 186, 100, int(200 * (1 - .6 * v) * (.3 + .7 * up))), 4 + 5 * v)
        if u > .45:
            for i in range(9): v = (t * .32 + i / 9) % 1; humo16.puff(pen, x + (i - 4) * r * .34 + 20 * math.sin(i + t), y - 150 * v, 26 + 60 * v, 120 * (1 - v) * min(1, (u - .45) * 4), col=(250, 226, 206), i=i, dark=.9)
    return f
def pantalla(x, y, w_, h_, at, lines, col=(52, 84, 110)):
    """the page of a newspaper or of a web, today"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .4))
        if u < .05: return
        a, b = w_ * u / 2, h_ * u / 2; pen.poly([(x - a + 10, y - b + 12), (x + a + 10, y - b + 12), (x + a + 10, y + b + 12), (x - a + 10, y + b + 12)], fill=(40, 30, 26, 90), outline=None, w=0); pen.poly([(x - a, y - b), (x + a, y - b), (x + a, y + b), (x - a, y + b)], fill=(250, 246, 236), outline=OUT, w=5); pen.poly([(x - a, y - b), (x + a, y - b), (x + a, y - b + 58 * u), (x - a, y - b + 58 * u)], fill=col, outline=OUT, w=4)
        if u > .8:
            pen.text((x, y - b + 29), lines[0], F("BOOKOSB.TTF", 34), fill=(250, 244, 226)); [pen.text((x, y - b + 104 + i * 50), s, F("BOOKOSB.TTF" if i == 0 else "BOOKOSI.TTF", 40), fill=PAPER) for i, s in enumerate(lines[1:])]; q = y - b + 104 + 50 * (len(lines) - 1); [pen.line([(x - a + 30, q + i * 22), (x + a - 30 - (i % 3) * 40, q + i * 22)], (186, 176, 160), 5) for i in range(int(max(0, (y + b - q - 14) // 22)))]
    return f
def aguaborra(pen, t, D): pass
def confeti(n=80, seed=3):
    r = random.Random(seed); L = [(r.uniform(0, W), r.uniform(0, H), r.uniform(.6, 1.3), r.uniform(0, 6), r.choice(((206, 50, 44), (238, 198, 80), (70, 130, 160), (244, 238, 224)))) for _ in range(n)]
    return lambda pen, t, D: [pen.poly([(X_ + 8 * math.cos(t * 5 * q + p), Y_), (X_ + 5, Y_ + 9), (X_ - 8 * math.cos(t * 5 * q + p), Y_ + 5)], fill=c, outline=None, w=0) for x, y, q, p, c in L for X_, Y_ in [((x + 30 * math.sin(t + p)) % W, (y + 110 * t * q) % (H + 20) - 10)]]
def petalos(n=60, seed=4):
    r = random.Random(seed); L = [(r.uniform(0, W), r.uniform(0, H), r.uniform(.6, 1.3), r.uniform(0, 6)) for _ in range(n)]
    return lambda pen, t, D: [pen.ellipse((x + 50 * math.sin(t * .8 + p)) % W, (y + 90 * t * q) % (H + 20) - 10, 9 * q * abs(math.cos(t * 2 + p)) + 2, 6 * q, fill=(206, 60, 70) if i % 3 else (244, 214, 200), outline=(110, 30, 40), w=1.2) for i, (x, y, q, p) in enumerate(L)]
def carro19(x, g, h, who="bruto_t", psi=80, act="proud"):
    """the triumphal car: four white horses seen a little from the side are too much for one frame; the car stands towards us and he stands in it"""
    def car(rig, t):
        import gym18 as g8; from rig3 import V as V3; rr = rig.rod
        for s in (-1, 1):
            for q in range(8): a = q * .785 + t * 1.5; rr(V3(s * .62, .30, .1), V3(s * .62 + .05 * math.cos(a), .30 + .28 * math.sin(a), .1 + .28 * math.cos(a)), .012, (196, 150, 70))
            rig.begin(.2); rig.op_ell(V3(s * .62, .30, .1), rig.h * .09, rig.h * .30, None, OUT, rig.lw * 6); rig.op_ell(V3(s * .62, .30, .1), rig.h * .09, rig.h * .30, None, (206, 160, 76), rig.lw * 3)
        P = [V3(.50 * math.sin(a), .24, .42 * math.cos(a)) for a in np_lin(-1.6, 1.6, 14)]; Q = [V3(.54 * math.sin(a), .78 + .10 * math.cos(a), .44 * math.cos(a)) for a in np_lin(-1.6, 1.6, 14)]; rig.begin(5); rig.op_poly(P + Q[::-1], (150, 36, 60), OUT, rig.lw * 1.6); rig.op_line(Q, (226, 180, 84), rig.lw * 5); rig.op_line(P, (226, 180, 84), rig.lw * 5); [rig.op_ell(V3(.52 * math.sin(a), .52, .45 * math.cos(a)), rig.h * .045, rig.h * .060, (226, 180, 84), OUT, rig.lw) for a in (-1.15, 1.15)]; z_ = .45
        for s in (-1, 1): L_ = [V3(s * (.05 + .13 * math.sin(q)), .52 - .17 * math.cos(q), z_) for q in np_lin(.15, 2.9, 10)]; rig.op_line(L_, OUT, rig.lw * 7); rig.op_line(L_, (236, 194, 96), rig.lw * 4.4); [rig.op_ell(p, rig.h * .020, rig.h * .013, (246, 212, 120), OUT, rig.lw * .7) for p in L_[1:]]
        rig.op_poly([V3(0, .66, z_), V3(.045, .52, z_), V3(0, .38, z_), V3(-.045, .52, z_)], (236, 194, 96), OUT, rig.lw * 1.2)
    c = Prop3(x, g, h, car); f = fc(who, x, g - h * .30, h, psi, act, nocast=True); f.zs = g - 1; f.shadow = False; return [f, c]


# =================================================================== v20 DSL additions (spliced after dsl19 by build20.py)
import cast20, world20, gym20
import espada20 as E20
from cast20 import K12
from gym20 import yunque20, fragua20, pila20, hierro20, caballo20, andas20, armero20, monton20, espadas_suelo
world12.IND.update(world20.IND); world12.IND.update({"estudio20": None})
def hostx(end, act="talk", size=.80, psi=84, bg="estudio20", **k): return CU(end, 2026, "host", bg, psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))
OPEN.update({"mace20": ("hierba",), "po20": ("hierba",), "meseta20": ("hierba",), "bilbilis20": (), "cannas20": ("hierba",), "cnova20": (), "forjas20": (), "campo20": (), "zama20": (), "numancia20": ("hierba",), "anio20": (), "smihel20": ("hierba",), "delos20": (), "alfaro20": ()})
BB.update({"ib20": (-12.965, 35.6, 6.965, 44.2), "celt20": (-5.195, 40.4, .995, 43.0), "med20": (-9, 31.47, 28, 47.53)})
RIOS.update({"Ebro": [(-4.05, 43.0), (-3.3, 42.75), (-2.45, 42.47), (-1.75, 42.18), (-1.2, 41.88), (-.88, 41.66), (-.3, 41.37), (.25, 41.25), (.52, 40.82), (.8, 40.7)], "Jalón": [(-2.42, 41.10), (-2.05, 41.28), (-1.64, 41.36), (-1.4, 41.45), (-1.15, 41.70), (-1.08, 41.80)], "DueroN": [(-2.85, 42.0), (-2.46, 41.86), (-2.40, 41.68), (-2.55, 41.50), (-3.1, 41.57), (-3.7, 41.65), (-4.9, 41.5)]})
LIV20 = ("Tito Livio, «Historia de Roma»", "31, 34"); POL = lambda c: ("Polibio, «Historias»", c); DIO = ("Diodoro, «Biblioteca»", "5, 33"); PLI = ("Plinio, «Historia natural»", "34, 144"); SUD = lambda c: ("Suda (de Polibio)", c)
def esp(x, y, e, kind="hispana", at=0.0, ang=0.0, bend=None, hot=None, gris=0.0, desde=(0, -500), out=None, hasta=None):
    """a sword of paper falls in place; bend = (time, seconds, angle); hot = (time, seconds) it cools; hasta = (time, seconds, x, y, ang) it moves"""
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .45)); v = 0 if out is None else ease_io(prog(t, lo(out), lo(out) + .4))
        if u < .02 or v > .97: return
        X_, Y_, A_ = x, y, ang
        if hasta: m = ease_io(prog(t, lo(hasta[0]), lo(hasta[0]) + hasta[1])); X_, Y_, A_ = lerp(x, hasta[2], m), lerp(y, hasta[3], m), lerp(ang, hasta[4], m)
        b = 0 if not bend else bend[2] * ease_io(prog(t, lo(bend[0]), lo(bend[0]) + bend[1])); h_ = 0 if not hot else 1 - ease_io(prog(t, lo(hot[0]), lo(hot[0]) + hot[1])); E20.espada2(pen, X_ + desde[0] * (1 - u) + 1500 * v, Y_ + desde[1] * (1 - u), e, kind, A_, b, hot=h_, gris=gris)
    return f
def vai(x, y, e, at, ang=0.0, ats=(None, None, None), kind=None):
    """the scabbard: frame, rings, baldric appear at the times `ats`; kind = a sword is in it (only its hilt is seen)"""
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .45))
        if u < .02: return
        P = tuple(1.0 if a is None else ease_io(prog(t, lo(a), lo(a) + .5)) for a in ats); y_ = y - 500 * (1 - u)
        if kind: E20.espada2(pen, x, y_, e, kind, ang, 0, k=.12, sombra=False)
        E20.vaina2(pen, x, y_, e, ang, 66, P)
    return f
def cota(x0, x1, y, s, at, size=62, col=(150, 34, 32), dy=-52):
    """a measure: line with two ends and its number"""
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at) + .5))
        if u < .02: return
        m = (x0 + x1) / 2; a, b = lerp(m, x0, u), lerp(m, x1, u); pen.line([(a, y), (b, y)], (250, 240, 214), 15); pen.line([(a, y), (b, y)], col, 7); [(pen.line([(q, y - 26), (q, y + 26)], (250, 240, 214), 15), pen.line([(q, y - 26), (q, y + 26)], col, 7)) for q in (a, b)]; pen.text((m, y + dy), s, F("BOOKOSB.TTF", max(8, int(size * u))), fill=col, stroke=8, stroke_fill=(250, 240, 214))
    return f
def ruta20(m, pts, at, dur=1.2, col=(170, 44, 40), w_=11, kind=None, e=1.6):
    """a road is drawn on the map with an arrow; kind = a small sword travels at its head"""
    q = [mp(m, *p) for p in pts]; P = []
    for a, b in zip(q, q[1:]): n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 12)); P += [(lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n) - 26 * math.sin(math.pi * i / n)) for i in range(n)]
    P.append(q[-1])
    def f(pen, t, D):
        n = int(len(P) * ease_io(prog(t, lo(at), lo(at) + dur)))
        if n < 3: return
        [pen.line(P[i:i + 4], (250, 240, 214), w_ + 8) for i in range(0, n - 3, 5)]; [pen.line(P[i:i + 4], col, w_) for i in range(0, n - 3, 5)]; x, y = P[n - 1]; a = math.atan2(y - P[n - 3][1], x - P[n - 3][0])
        if kind: E20.espada2(pen, x, y - 6, e, kind, -38 if x > P[0][0] else -142)
        else: pen.poly([(x + 30 * math.cos(a), y + 30 * math.sin(a)), (x + 22 * math.cos(a + 2.3), y + 22 * math.sin(a + 2.3)), (x + 22 * math.cos(a - 2.3), y + 22 * math.sin(a - 2.3))], fill=col, outline=(250, 240, 214), w=4)
    return f
def punto(m, lon, lat, s, at, size=50, dx=0, dy=-46, col=(150, 34, 32)):
    x, y = mp(m, lon, lat)
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .35))
        if u < .05: return
        pen.ellipse(x, y, 15 * u, 15 * u, fill=col, outline=(250, 240, 214), w=5); pen.text((x + dx, y + dy), s, F("BOOKOSB.TTF", max(8, int(size * u))), fill=PAPER, stroke=8, stroke_fill=(250, 240, 214))
    return f
def zona(m, pts, at, col=(170, 60, 60), a=90):
    P = [mp(m, *p) for p in pts]
    return lambda pen, t, D: pen.poly(P, fill=(*col, int(a * ease_io(prog(t, lo(at), lo(at) + .6)))), outline=(*col, int(230 * ease_io(prog(t, lo(at), lo(at) + .6)))), w=6) if t > lo(at) else None
def chispas(x, y, ats, n=26, s=1.0):
    """sparks fly in the picture at each time"""
    r = random.Random(6); G = [(r.uniform(-3.0, -.14), r.uniform(.4, 1.2), r.uniform(.6, 1.2)) for _ in range(n)]
    def f(pen, t, D):
        for a in ats:
            u = (t - lo(a)) / .6
            if 0 < u < 1: [pen.line([(x + 330 * s * v * u * math.cos(q), y + 260 * s * v * u * math.sin(q) + 300 * s * u * u), (x + 330 * s * v * (u + .07) * math.cos(q), y + 260 * s * v * (u + .07) * math.sin(q) + 300 * s * (u + .07) ** 2)], (255, 226 - int(110 * u), 110, int(255 * (1 - u))), 7 * z * (1 - u) + 2) for q, v, z in G]
    return f
def rejilla(n=30, x0=150, x1=1770, y0=200, y1=800, col=(80, 50, 36)): pass
def escudo2(x, y, s, at, c=(166, 52, 42), c2=(230, 214, 180), roto=None):
    """an oval shield of paper; at `roto` it is cut"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .4)); v = 0 if roto is None else ease_out(prog(t, lo(roto), lo(roto) + .3))
        if u < .05: return
        a, b = .56 * s * u, s * u; q = np_lin(0, 6.283, 40)
        if v <= 0: pen.ellipse(x, y, a, b, fill=c, outline=OUT, w=7); pen.ellipse(x, y, a * .92, b * .94, fill=None, outline=c2, w=8)
        else:
            for sd in (-1, 1): A_ = [p for p in q if (math.cos(p) - .25 * math.sin(p)) * sd >= 0]; A_.sort(key=lambda p: math.atan2(math.sin(p), math.cos(p) * sd)); pen.poly([(x + sd * 46 * v + a * math.cos(p), y + sd * 20 * v + b * math.sin(p)) for p in A_], fill=c, outline=OUT, w=7)
            return
        pen.line([(x, y - b * .8), (x, y + b * .8)], (150, 108, 70), 16); pen.ellipse(x, y, .17 * s * u, .17 * s * u, fill=(186, 190, 200), outline=OUT, w=6)
    return f
def ico20(kind, x, y, s, at):
    """small drawings on paper: casco, hueso, cuero, lanza, bolsa, mano, gota, oro, libro"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .4)) * s
        if u < .05 * s: return
        P = lambda L: [(x + a * u, y + b * u) for a, b in L]
        if kind == "casco": pen.poly(P([(-.6, .25), (-.58, -.1), (-.36, -.5), (0, -.64), (.36, -.5), (.58, -.1), (.6, .25), (.4, .32), (.34, .8), (.14, .6), (.12, .2), (-.12, .2), (-.14, .6), (-.34, .8), (-.4, .32)]), fill=(200, 148, 76), outline=OUT, w=6); pen.line(P([(-.54, .02), (.54, .02)]), (140, 96, 48), 6); pen.poly(P([(-.07, -.6), (-.07, -.98), (.07, -.98), (.07, -.6)]), fill=(122, 40, 104), outline=OUT, w=5)
        elif kind == "hueso": pen.line(P([(-.55, .3), (.55, -.3)]), OUT, .30 * u); [pen.ellipse(x + a * u, y + b * u, .17 * u, .17 * u, fill=(244, 236, 216), outline=OUT, w=5) for a, b in ((-.66, .22), (-.52, .46), (.66, -.22), (.52, -.46))]; pen.line(P([(-.58, .32), (.58, -.32)]), (244, 236, 216), .22 * u)
        elif kind == "lanza": pen.line(P([(-.9, .7), (.5, -.4)]), OUT, .13 * u); pen.line(P([(-.9, .7), (.5, -.4)]), (160, 114, 70), .08 * u); pen.poly(P([(.42, -.44), (.92, -.74), (.58, -.28)]), fill=(190, 196, 206), outline=OUT, w=5)
        elif kind == "bolsa": pen.poly(P([(-.24, -.4), (.24, -.4), (.56, .3), (.4, .7), (-.4, .7), (-.56, .3)]), fill=(150, 100, 62), outline=OUT, w=6); pen.line(P([(-.28, -.4), (.28, -.4)]), (206, 160, 84), 12); [pen.ellipse(x + a * u, y + .82 * u, .13 * u, .09 * u, fill=(226, 180, 84), outline=OUT, w=4) for a in (-.6, -.3, .5, .74)]
        elif kind == "gota": pen.poly(P([(0, -.8), (.30, -.2), (.44, .24), (.30, .6), (0, .74), (-.30, .6), (-.44, .24), (-.30, -.2)]), fill=(110, 176, 206), outline=OUT, w=6); pen.line(P([(-.22, .1), (-.24, .36), (-.10, .54)]), (226, 244, 250), 9)
        elif kind == "tierra": pen.poly(P([(-.9, .5), (-.5, -.1), (0, -.3), (.5, -.1), (.9, .5)]), fill=(150, 108, 70), outline=OUT, w=6); pen.poly(P([(-.34, .02), (.34, -.08), (.38, .10), (-.30, .2)]), fill=(150, 154, 164), outline=OUT, w=5)
        elif kind == "martillo": pen.line(P([(-.6, .7), (.3, -.3)]), OUT, .20 * u); pen.line(P([(-.6, .7), (.3, -.3)]), (160, 114, 70), .13 * u); pen.poly(P([(.0, -.62), (.62, -.02), (.44, .18), (-.20, -.42)]), fill=(120, 124, 136), outline=OUT, w=6)
        elif kind == "papiro": pen.poly(P([(-.6, -.7), (.6, -.7), (.6, .7), (-.6, .7)]), fill=(240, 224, 184), outline=OUT, w=6); [pen.line(P([(-.44, -.5 + i * .2), (.44 - .14 * (i % 2), -.5 + i * .2)]), (150, 116, 80), 6) for i in range(6)]
    return f
def sit20(*a, **k): return fc(*a, **k)


# =================================================================== v21 DSL additions (spliced after dsl20 by build21.py)
import cast21, world21, gym21
import pilum21 as P21
from cast21 import K12
from gym21 import escudo_tierra, blanco21, lanzas_haz, tumba21
world12.IND.update(world21.IND); world12.IND.update({"estudio21": None})
def hostx(end, act="talk", size=.80, psi=84, bg="estudio21", **k): return CU(end, 2026, "host", bg, psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))
OPEN.update({"ladera21": ("hierba",), "valle21": ("hierba",), "lacio21": ("hierba",), "sagunto21": (), "brecha21": (), "matorral21": ("hierba",), "cerco21": (), "fuera21": (), "vercelas21": ("hierba",), "tumbas21": (), "excava21": ("hierba",), "patio21": ("hierba",)})
BB.update({"gal21": (-7.341, 43, 16.341, 52), "ib21": (-12.965, 35.6, 6.965, 44.2), "occ21": (-16.143, 34.6, 24.143, 51.2)})
BG_ = lambda c: ("César, «La guerra de las Galias»", c); LIV = lambda c: ("Tito Livio, «Historia de Roma»", c); PLU = ("Plutarco, «Vida de Mario»", "25")
AZ = (40, 90, 130)
def val(v, t):
    """number, or (time, seconds, from, to)"""
    return v if not isinstance(v, tuple) else lerp(v[2], v[3], ease_io(prog(t, lo(v[0]), lo(v[0]) + v[1])))
def PLM(x, y, e, at=-9, ang=0.0, desde=(-1500, 0), fuego=False, **k):
    """a pilum of paper comes in; every other argument of pilum2 may be a number or (time, seconds, from, to)"""
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .5))
        if u < .02: return
        P21.pilum2(pen, x + desde[0] * (1 - u), y + desde[1] * (1 - u), e, val(ang, t), fuego=t if fuego is True or (fuego is not False and t > lo(fuego)) else None, **{a: (val(b, t) if a not in ("rem", "barbas", "sombra") else b) for a, b in k.items()})
    return f
def SLF(x, y, e, at=-9, ang=0.0, u=0.0, desde=(-1500, 0), **k):
    def f(pen, t, D):
        q = ease_out(prog(t, lo(at), lo(at) + .5)); (P21.sol2(pen, x + desde[0] * (1 - q), y + desde[1] * (1 - q), e, val(ang, t), val(u, t), **{a: val(b, t) for a, b in k.items()}) if q > .02 else None)
    return f
def fle(x0, y0, x1, y1, at, col=RED_, w_=14, s=34):
    """an arrow grows"""
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at) + .4))
        if u < .05: return
        x, y = lerp(x0, x1, u), lerp(y0, y1, u); a = math.atan2(y1 - y0, x1 - x0); pen.line([(x0, y0), (x, y)], (250, 240, 214), w_ + 9); pen.line([(x0, y0), (x, y)], col, w_); pen.poly([(x + s * math.cos(a), y + s * math.sin(a)), (x + s * .8 * math.cos(a + 2.3), y + s * .8 * math.sin(a + 2.3)), (x + s * .8 * math.cos(a - 2.3), y + s * .8 * math.sin(a - 2.3))], fill=col, outline=(250, 240, 214), w=4)
    return f
def corte21(keys, x=1010, y=520, e=10.5, hueco=None, aprieta=None, barbas=False, y0=170, y1=930, tira=None):
    """the shield in section: the point drives through; keys = [(time, cm of the point beyond the outer face)]; aprieta = time when the wood closes; tira = time from which it jerks back"""
    def f(pen, t, D):
        K = [(lo(a), b) for a, b in keys]; p = K[0][1]
        for (a, b), (c, d) in zip(K, K[1:]): p = lerp(b, d, ease_io(prog(t, a, c))) if t >= a else p
        if tira is not None and t > lo(tira): p -= 1.1 * max(0, math.sin((t - lo(tira)) * 7))
        cut = p > -1.5 or (hueco is not None and t > lo(hueco)); q = 0 if aprieta is None else 11 * ease_io(prog(t, lo(aprieta), lo(aprieta) + .5)); g = 26
        P21.tabla2(pen, x, y0, y1, g, y if cut else None, 19, aprieta=q); P21.pilum2(pen, x - g + p * e - 71 * e, y, e, barbas=barbas, sombra=False)
        [pen.poly([(x - g - 9 if s < 0 else x + g, y + z * (19 - q)), (x + s * (g + 9), y + z * (19 - q)), (x + s * (g + 9), y + z * 60), (x + s * g, y + z * 60)], fill=(150, 44, 38) if s < 0 else (196, 154, 100), outline=OUT, w=3) for s, z in ((-1, -1), (-1, 1))] if cut and p < 8 else None
        if K[0][1] < 0 and -1 < p < 9: [pen.line([(x + g + 6, y + (j - 3) * 9), (x + g + 6 + (24 + 13 * (j % 3)) * min(1, max(0, p) / 4), y + (j - 3) * 21)], (150, 108, 66), 6) for j in range(7)]
    return f
def cuenta21(n, at):
    """the seconds are counted: a big figure and five marks"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .22))
        if u < .05: return
        X0 = 270; pen.ellipse(X0, 230, 150 * u, 150 * u, fill=(250, 240, 214), outline=OUT, w=8); pen.ellipse(X0, 230, 132 * u, 132 * u, fill=None, outline=RED_, w=7); pen.text((X0, 228), str(n), F("BOOKOSB.TTF", max(8, int(190 * u))), fill=RED_); [pen.ellipse(X0 + (i - 2) * 54, 430, 17, 17, fill=RED_ if i < n else (250, 240, 214), outline=OUT, w=5) for i in range(5)]
    return f
def enlace21(a, b, bend=.25):
    """one javelin through two shields: drawn between the carried shields of two men"""
    def f(pen, t, D):
        if not (hasattr(a, "last") and hasattr(b, "last")): return
        S = [q.last["rig"].P(q.last["wL"])[:2] for q in (a, b)]; (x0, y0), (x1, y1) = S; h = a.last["h"]; e = h / 170 * .98; an = math.degrees(math.atan2(y0 - y1, x0 - x1)); d = math.hypot(x1 - x0, y1 - y0) / e; P21.pilum2(pen, x1 + math.cos(math.radians(an)) * (h * .16), y1 + math.sin(math.radians(an)) * (h * .16) - h * .10, e, an + 180 if False else an, sombra=False, punta=1.6, L=max(66, d + 10), bend=bend * .4)
    return f
def vuelo21(shots, e=1.0):
    """javelins with their iron fly and stick: [(t0, x0, y0, x1, y1, seconds, kind)], kinds pilum, falarica, jab, sol"""
    def f(pen, t, D):
        for k, (t0, x0, y0, x1, y1, fl, kd) in enumerate(shots):
            u = (t - lo(t0)) / fl
            if u < 0: continue
            raso = kd.endswith("_r"); kd = kd.replace("_r", ""); arc = 26 if raso else abs(x1 - x0) * .10 + 170 * fl; pos = lambda q: (lerp(x0, x1, q), lerp(y0, y1, q) - math.sin(math.pi * q) * arc); q = min(1, u); x, y = pos(q); a, b = pos(max(0, q - .03)), pos(min(1, q + .001)); an = math.atan2(b[1] - a[1], b[0] - a[0]) + (.10 * math.exp(-(u - 1) * 6) * math.sin((u - 1) * 40) if u > 1 else 0); s = lerp(.42, 1.0, max(0, min(1, (lerp(y0, y1, q) - 380) / 640))) * e; ln = 205 * s; c, n = math.cos(an), math.sin(an); L = lambda p, v=0: (x - c * p - n * v, y - n * p + c * v)
            if kd in ("pilum", "falarica"):
                m = 70 * s if kd == "pilum" else 96 * s; pen.line([L(ln), L(m)], OUT, 11 * s); pen.line([L(ln), L(m)], (176, 128, 80), 6.5 * s); pen.line([L(m + 20 * s), L(m)], OUT, 16 * s); pen.line([L(m + 20 * s), L(m)], (146, 102, 62), 11 * s); pen.line([L(m), L(0)], OUT, 6.4 * s); pen.line([L(m), L(0)], (140, 144, 156), 3.6 * s); pen.poly([L(-7 * s), L(5 * s, 5 * s), L(5 * s, -5 * s)], fill=(196, 202, 212), outline=OUT, w=2)
                if kd == "falarica": X_, Y_ = L(80 * s); [pen.ellipse(*(lambda P: (P[0] - c * 80 * s, P[1] - n * 80 * s))(pos(max(0, q - j * .02))), (26 - j * 3) * s, (22 - j * 3) * s, fill=(255, 160 - j * 14, 60, 130 - j * 18), outline=None, w=0) for j in range(1, 7)] if u < 1 else None; P21.llama2(pen, X_, Y_, 38 * s, t + k)
            else: col = (128, 132, 146) if kd == "sol" else (186, 142, 92); pen.line([L(ln * (.95 if kd == "sol" else .8)), L(0)], OUT, 9 * s); pen.line([L(ln * (.95 if kd == "sol" else .8)), L(0)], col, 5 * s); pen.poly([L(-12 * s), L(8 * s, 7 * s), L(8 * s, -7 * s)], fill=(196, 202, 212), outline=OUT, w=2)
    return f
def lluvia21(n, t0, t1, box, kind="pilum", seed=3, x0=(-500, 300), y0=(60, 260), fl=.9, e=1.0):
    r = random.Random(seed); T0 = float(t0); T1 = float(t1); mk = (lambda v: Ab(v)) if isinstance(t0, Ab) else (lambda v: v); return vuelo21(sorted([(mk(lerp(T0, T1, (i + r.random()) / n)), r.uniform(*x0), r.uniform(*y0), r.uniform(box[0], box[1]), r.uniform(box[2], box[3]), fl * r.uniform(.85, 1.15), kind) for i in range(n)], key=lambda q: q[4]), e)
def clav21(x, y, e, at, cambia=None, salta=None, a2=78):
    """the joint of Marius: two rivets, one is changed for a wooden peg (`cambia`); the peg snaps (`salta`) and the shaft hangs"""
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .5))
        if u < .02: return
        m = cambia is not None and t > lo(cambia); s = 0 if salta is None else back_out(prog(t, lo(salta), lo(salta) + .5)); r = ("m", "h") if m else ("h", "h"); r = ("-", "h") if s > .05 else r; P21.pilum2(pen, x - 1500 * (1 - u), y, e, 0, colgado=-a2 * s, rem=r, haft=.62)
        if m and s <= .05: q = back_out(prog(t, lo(cambia), lo(cambia) + .3)); pen.ellipse(x - 5 * e, y, e * 2.6 * q, e * 2.6 * q, fill=None, outline=RED_, w=8)
        if 0 < s: v = (t - lo(salta)); [pen.poly([(x - 5 * e + d * 300 * v, y - 170 * v + 420 * v * v), (x - 5 * e + d * 300 * v + 26, y - 170 * v + 420 * v * v + 8), (x - 5 * e + d * 300 * v + 20, y - 170 * v + 420 * v * v + 22)], fill=(222, 176, 112), outline=OUT, w=3) for d in (-1, .6)] if v < 1.6 else None
    return f
def opciones21(rows):
    """three doors, all bad: [(x, title, bad, at, at_bad)]"""
    def f(pen, t, D):
        for x, a, b, at, ab in rows:
            u = back_out(prog(t, lo(at), lo(at) + .35)); v = back_out(prog(t, lo(ab), lo(ab) + .3))
            if u < .05: continue
            w_, h_ = 236 * u, 330 * u; pen.poly([(x - w_, 520 - h_), (x + w_, 520 - h_), (x + w_, 520 + h_), (x - w_, 520 + h_)], fill=(244, 230, 196), outline=OUT, w=6); pen.text((x, 520 - h_ + 62), a, F("BOOKOSB.TTF", max(8, int(54 * u))), fill=PAPER)
            if v > .05: [pen.text((x, 760 + i * 46), s, F("BOOKOSB.TTF", max(8, int(37 * v))), fill=RED_) for i, s in enumerate(b)]
    return f
def alberca21(x0, x1, y, at, half=None):
    """an Olympic pool: 50 m; half of it fills with colour"""
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .4)); h = 90
        if u < .05: return
        X = lerp(x0, x1, u); pen.poly([(x0, y - h), (X, y - h), (X, y + h), (x0, y + h)], fill=(120, 184, 208), outline=OUT, w=7); [pen.line([(x0 + 20, y - h + h * 2 * i / 5), (X - 20, y - h + h * 2 * i / 5)], (226, 240, 244), 5) for i in range(1, 5)]; [pen.line([(q, y - 60 + 30 * math.sin(q)), (q + 40, y - 60 + 30 * math.sin(q))], (200, 228, 238), 4) for q in range(int(x0) + 40, int(X) - 60, 120)]
        if half is not None: v = ease_io(prog(t, lo(half), lo(half) + .5)); (pen.poly([(x0, y - h), (lerp(x0, (x0 + x1) / 2, v), y - h), (lerp(x0, (x0 + x1) / 2, v), y + h), (x0, y + h)], fill=(190, 60, 50, 120), outline=RED_, w=7) if v > .03 else None)
    return f
def nieve21(n=70): return snowfx(n)
def pt(m, a, b): return mp(m, a, b)
_pj20 = pj; F21 = {"valle21": .86, "ladera21": .86, "fuera21": .91, "cerco21": .94, "lacio21": .92}
def pj(who, x, g, bg, psi=90, act="idle", k=1.05, **kw): return _pj20(who, x, g, bg, psi, act, k * F21.get(bg, 1.0), **kw)
def salen21(xs, at, y=400, step=.05): return vuelo21([(Ab(float(at) + i * step + .02), x, y, x + (x - 960) * 1.0 + 60, 1420, .62, "pilum_r") for i, x in enumerate(xs)], 1.5)


# =================================================================== EP021 «El pilum» — 1–54
S.clear(); YEARS.clear()
ME, NU = "meseta20", "numancia20"
NOW, BIB, NER, SAG, SIL, POP, VER = 2026, -58, -54, -219, -207, -350, -101
LA, VA, LC, SG, BR, MT, CE, FU, VC, TU, EX, PA = "ladera21", "valle21", "lacio21", "sagunto21", "brecha21", "matorral21", "cerco21", "fuera21", "vercelas21", "tumbas21", "excava21", "patio21"
CLA = dict(clavado=dict(p=(.12, .22)))
def solo(n, act, k=1.18, psi=86, bg="valle21@day", who="helv", cam=None, name="", gags=(), top=(), over=(), end=None, x=960, g=1035, **kw): X(end or L1(n), BIB, bg, [pj(who, x, g, bg.split("@")[0], psi, act, k, **kw)], over=list(over), top=list(top), cam=cam or C("full", "push"), gags=list(gags), name=name)
# ------------------------------------------------------------------ 1–23 la trampa
solo(1, "golpe21", 1.20, 84, name="t_clavada", clavado=dict(p=(.12, .22)), cl_at=w(1, "clavada", dt=0), at=w(1, "clavada", dt=0), gags=[("sfx", 0.0, "crowd:2", .4), snd(1, "clavada", "poste:.7", .8)])
CU(L1(2), BIB, "helv", "valle21@day", 86, "pesa21", .80, sh="g1", brow="worried", eyes="wide", name="t_no_tocado", **CLA)
CU(L1(3), BIB, "helv", "valle21@day", 88, "pesa21", .92, sh="g1", mouth="smile", brow="raised", name="t_ni_rasguno", **CLA)
X(cut(4, "y por"), BIB, "parch", over=[escudo2(960, 500, 330, a0(4, .03), (62, 100, 92), GOLD), PLM(1060, 440, 5.2, a0(4, .45), ang=196, desde=(1300, -300), haft=1.0)], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(4) + .55, "poste:.6", .6)], name="t_escudo_trabajo")
solo(4, "pesa21", 1.16, 80, name="t_suerte", mouth="smile", brow="raised", hp=0, **CLA)
solo(5, "sacude21", 1.16, 78, name="t_mover_brazo", gags=[("sfx", L0(5) + .4, "poste:.4", .35)], **CLA)
solo(6, "pesa21", 1.24, 92, name="t_no_responde", **CLA)
X(L1(7), BIB, "valle21@day", [pj("helv", 960, 1035, VA, 88, "pesa21", 1.16, **CLA)], top=[lab(960, 130, "pesa más", w(7, "más", dt=-.1), 92, RED_, box=True)], cam=C("full", "push"), gags=[snd(7, "más", "drums:1", .5)], name="t_pesa_mas")
X(L1(8), BIB, "valle21@day", [pj("helv", 960, 1035, VA, 74, "pesa21", 1.20, **CLA)], over=[fle(1290, 430, 1330, 700, w(8, "inclina", dt=.1))], cam=C("full", "push"), gags=[snd(8, "inclina", "poste:.4", .4)], name="t_se_inclina")
X(cut(9, "contra tus"), BIB, "valle21@day", [pj("helv", 960, 1000, VA, 84, "pesa21", 1.05, clavado=dict(p=(.1, .2), cae=52, osc=2.2))], over=[ring(900, 975, 150, 70, w(9, "suelo", dt=-.15))], cam=C("full", "push", None, (.5, .75)), gags=[snd(9, "suelo", "poste:.5", .6), snd(9, "choca", "poste:.4", .4)], name="t_cuelga_palo")
X(L1(9), BIB, "valle21@day", [pj("vecino", 560, 1000, VA, 76, "recula", 1.08, look=60, sh=None), pj("helv", 1080, 1030, VA, 96, "sacude21", 1.14, clavado=dict(p=(.1, .2), lado=-1.1, cae=30)), pj(K12("hel", 3), 1540, 990, VA, 104, "guard", 1.05)], cam=C("full", "handheld"), gags=[snd(9, "piernas", "poste:.4", .5), snd(9, "compañero", "clash:.6", .4)], name="t_choca_companero")
solo(10, "tira21", 1.20, 92, name="t_agarras", at=w(10, "agarras", dt=-.15), gags=[snd(10, "tiras", "chop:.6", .4)], **CLA)
CU(L1(11), BIB, "helv", "valle21@day", 90, "tira21", .86, sh="g1", at=-1, name="t_no_sale", gags=[("sfx", L0(11), "poste:.4", .5)], **CLA)
solo(12, "tira21", 1.28, 96, name="t_otra_vez", at=-1, per=.75, cam=C("full", "handheld"), **CLA)
CU(L1(13), BIB, "helv", "valle21@day", 90, "tira21", .82, sh="g1", at=-1, vista=w(13, "levantas", dt=0), name="t_levantas_vista", gags=[snd(13, "levantas", "drums:1.2", .5)], **CLA)
X(L1(14), BIB, "ladera21@day", [pj("leg58", 960, 560, LA, 90, "idle", 1.15, wp="gladius", route=[(990, 560), (950, 1010)], run=True, hz=_hz(LA))], under=[mass("leg54", 12, 1, LA, 200, 1720, 560, 570, 90, "rguard", k=.9)], over=[polvo([(700, 1000, 100), (1260, 1000, 100)])], cam=C("full", "handheld"), top=[], gags=[("sfx", L0(14), "march:3", .5), ("sfx", L0(14) + 1.2, "crowd:1.8", .5)], name="t_casco_bronce")
CU(L1(15), BIB, "leg58", "ladera21@day", 88, "shout", .84, sh=None, wp=None, mouth="shout", brow="angry", name="t_ya_no_lanza")
X(L1(16), BIB, "ladera21@day", [pj("leg58", 960, 1035, LA, 84, "slash", 1.22, wp="gladius", brow="angry")], cam=C("full", "handheld"), gags=[snd(16, "espada", "clash:.6", .5)], name="t_espada_corta")
X(L1(17), BIB, "valle21@day", [pj("helv", 700, 1035, VA, 72, "tira21", 1.16, at=-1, vista=w(17, "manos", dt=-.4), look=66, **CLA), pj("leg58", 1330, 1030, VA, 116, "slash", 1.20, wp="gladius", look=106, brow="angry", mouth="shout")], cam=C("full", "handheld"), gags=[snd(17, "manos", "drums:1.4", .6)], name="t_manos_ocupadas")
hostx(cut(18, "arrancar"), "talk", .88, 84, name="t_hoy_contamos")
X(L1(18), NOW, "parch", over=[PLM(1130, 480, 7.2, a0(18, 0)), lab(960, 740, "¿por qué no arrancarla?", w(18, "arrancar", dt=0), 84, RED_)], key="paper", cam=C("wide", "push"), gags=[snd(18, "vida", "drums:1.4", .5)], name="t_costarte_vida")
X(cut(19, "qué tenía"), -50, "tienda_rom", [pj("cesar_g", 960, 1000, "tienda_rom", 86, "read", 1.15)], key="interior", cam=C("full", "push"), tags=[("Julio César", "autor de «La guerra de las Galias»", wt(19, "Julio") - .1)], name="t_que_escribio")
X(cut(19, "qué armas"), NOW, "parch", over=[PLM(-1740, 480, 44, -9), lab(960, 830, "una punta especial", w(19, "punta", dt=-.1), 78, RED_)], key="paper", cam=C("wide", "push"), gags=[snd(19, "punta", "clash:.5", .4)], name="t_punta_hierro")
X(L1(19), SAG, "sagunto21@golden", [pj("sagunt", 620, 1030, SG, 76, "arma21", 1.08, sh=None, asta="falarica"), pj("ibero_s", 1280, 1030, SG, 102, "arma21", 1.08, asta="soliferreum")], cam=C("full", "push"), top=[lab(960, 120, "también en la península ibérica", w(19, "península", dt=-.2), 58, box=True)], name="t_peninsula")
hostx(L1(20), "refuse", .92, 86, brow="raised", name="t_cuenta_mal")
X(L1(21), NOW, "parch", over=[PLM(1140, 470, 7.6, -9, bend=(w(21, "doblaba", dt=-.1), .5, 0, 1.5)), lab(960, 740, "¿se doblaba sola?", w(21, "doblaba", dt=0), 90)], key="paper", cam=C("wide", None), gags=[snd(21, "doblaba", "clash:.6", .5)], name="t_se_doblaba_sola")
X(L1(22), NOW, "patio21@day", [cosa(blanco21, 1390, 960, PA, 1.0, hits=[(2.6, .1, .2)]), pj("tester", 620, 1010, PA, 48, "lanza21", 1.05, at=w(22, "lanzaron", dt=.1), look=62), pj("tester_b", 300, 960, PA, 76, "mira", 1.0)], cam=C("full", "push"), over=[vuelo21([(w(22, "lanzaron", dt=.15), 760, 640, 1350, 660, .5, "pilum")]) if False else brillos(0, 1, 1)], gags=[snd(22, "lanzaron", "poste:.6", .6, dt=.55)], name="t_la_fabricaron")
X(L1(23), BIB, "valle21@day", [pj("helv", 960, 1035, VA, 96, "tira21", 1.22, at=-1, clavado=dict(p=(.12, .22), bend=.9), cl_bend=w(23, "tirar", dt=0))], cam=C("full", "push"), top=[lab(960, 125, "tirar: la peor idea", w(23, "peor", dt=-.1), 68, RED_, box=True)], gags=[snd(23, "tirar", "chop:.6", .4), snd(23, "peor", "drums:1.6", .5)], name="t_peor_idea")

# ------------------------------------------------------------------ 24–54 Bibracte
X(L1(24), BIB, "valle21@morning", under=[], cam=C("wide", "push"), top=[carta(1, "Bibracte", a0(24, .1), None)], gags=[("sfx", L0(24) + .2, "file:ting", .3), ("sfx", L0(24), "pajaros:3", .35)], name="b_carta")
X(L1(25), BIB, ("map", "gal21"), over=[], top=[bt(["58 a. C."], a0(25, .1), 120, 170)], cam=C("wide", "push"), gags=[("sfx", L0(25) + .2, "drums:1.4", .4)], name="b_58")
X(cut(26, "y busca"), BIB, "valle21@overcast", [pj("vecino", 520, 1020, VA, 76, "idle", 1.05, sh=None, wp=None), pj("helv_s", 1330, 1020, VA, 100, "idle", 1.05)] + [pj(K12("hel", i), x, 940, VA, 88, "idle", 1.0, wp=None, sh=None) for i, x in ((2, 820), (4, 1080))], under=[mass("hel", 16, 2, VA, 160, 1760, 740, 800, 90, "idle", k=.9, wp=None, sh=None, march=True, vel=16)], cam=C("full", "push"), tags=[("Los helvecios", "pueblo galo de la actual Suiza", wt(26, "helvecios") - .1)], gags=[snd(26, "abandonado", "march:3", .4)], name="b_helvecios")
X(L1(26), BIB, ("map", "gal21"), over=[zona("gal21", [(6.3, 46.3), (7.4, 47.4), (9.0, 47.7), (9.3, 46.9), (7.6, 46.3)], -9), ruta20("gal21", [(7.2, 46.9), (5.8, 46.2), (4.7, 46.4), (4.0, 46.9)], w(26, "busca", dt=-.1), 1.6)], cam=C("full", "push", None, (.52, .5)), name="b_buscan_tierra")
CU(L1(27), BIB, "cesar_g", "ladera21@morning", 88, "refuse", .84, brow="focused", tags=[("Julio César", "gobernador de la Galia romana", wt(27, "Julio") - .1)], name="b_cesar_corta")
X(L1(28), BIB, ("map", "gal21"), over=[punto("gal21", 4.04, 46.92, "Bibracte", w(28, "Bibracte", dt=-.1), 76), pls(*pt("gal21", 4.04, 46.92), w(28, "Bibracte", dt=0))], cam=C("full", "push", None, (.48, .5)), gags=[snd(28, "Bibracte", "drums:1", .5)], name="b_mapa_bibracte")
X(L1(29), BIB, "ladera21@morning", under=[mass("leg54", 20, 1, LA, 120, 1800, 520, 526, 90, "idle", k=1.0), mass("leg54", 18, 1, LA, 120, 1800, 610, 616, 90, "idle", k=.95), mass("leg54", 15, 1, LA, 140, 1780, 730, 736, 90, "idle", k=.92)], cam=C("wide", "push"), top=[lab(960, 130, "legiones veteranas, en la ladera", w(29, "ladera", dt=-.6), 60, box=True)], gags=[("sfx", L0(29), "march:3", .45)], name="b_tres_lineas")
X(L1(30), BIB, "ladera21@day", [Rider3(None, 600, 900, H12(LA, 900, .80), 62, "stand") if False else cosa(caballo20, 560, 930, LA, .86, psi=66, estaca=False, coat="grey", cloth=(150, 40, 40)), pj("cesar_g", 1150, 1030, LA, 94, "point", 1.14, look=90, mouth="talk"), pj(K12("leg54", 2), 860, 960, LA, 78, "rope", 1.0, wp=None, sh=None)], under=[mass("leg54", 14, 1, LA, 160, 1760, 620, 626, 90, "idle", k=.95)], cam=C("full", "push"), top=[src(*BG_("1, 25"), w(30, "caballo", dt=0))], gags=[snd(30, "caballo", "gallop:1.4", .35)], name="b_su_caballo")
X(L1(31), BIB, "ladera21@day", [cosa(caballo20, x, 880, LA, .80, psi=p_, estaca=False, coat=c_, cloth=cl) for x, p_, c_, cl in ((330, 70, "bay", (150, 60, 50)), (760, 82, "black", (120, 100, 70)), (1190, 96, "bay", (70, 84, 110)), (1610, 108, "grey", (150, 60, 50)))], cam=C("wide", "pull"), gags=[("sfx", L0(31), "gallop:2", .4)], name="b_los_demas")
CU(L1(32), BIB, "cesar_g", "ladera21@day", 86, "proud", .90, name="b_mensaje")
X(L1(33), BIB, "ladera21@day", [pj("cesar_g", 960, 1035, LA, 88, "refuse", 1.18, brow="angry", mouth="talk")], under=[mass("leg54", 13, 2, LA, 160, 1760, 660, 740, 90, "idle", k=.95)], cam=C("full", "push"), gags=[snd(33, "huye", "drums:1", .5)], name="b_nadie_huye")
X(L1(34), BIB, "ladera21@day", [pj("leg58", 500, 1010, LA, 76, "idle", 1.10, wp="pilum"), pj("cesar_g", 960, 1035, LA, 90, "proud", 1.12), pj(K12("leg54", 1), 1430, 1010, LA, 104, "idle", 1.10, wp="pilum")], cam=C("full", "push"), top=[lab(960, 125, "el mismo peligro", w(34, "mismo", dt=-.1), 72, box=True)], name="b_mismo_peligro")
X(L1(35), BIB, "valle21@day", under=[mass("hel", 20, 1, VA, 100, 1820, 690, 694, 90, "guard", k=.98), mass("hel", 17, 1, VA, 100, 1820, 780, 784, 90, "guard", k=1.0), mass("hel", 14, 1, VA, 80, 1840, 890, 894, 90, "guard", k=1.02)], cam=C("wide", "push"), gags=[("sfx", L0(35), "march:5", .5), ("sfx", L0(35) + .8, "crowd:3", .4)], name="b_hombro_con_hombro")
X(L1(36), BIB, "valle21@day", [pj(K12("hel", i), x, 1035, VA, 86 + i, "rguard", 1.22, wp="gala", brow="angry") for i, x in enumerate((240, 480, 720, 960, 1200, 1440, 1680))], under=[mass("hel", 15, 1, VA, 120, 1800, 880, 890, 90, "guard", k=1.05)], cam=C("full", "push"), gags=[snd(36, "cerrada", "clash:1", .45), snd(36, "empujar", "march:1.4", .5)], name="b_formacion_cerrada")
X(L1(37), BIB, "ladera21@day", [pj(K12("leg54", i), x, g, LA, p_, "idle", 1.14, wp="pilum") for i, x, g, p_ in ((1, 420, 1005, 76), (2, 960, 1035, 90), (4, 1500, 1005, 104))], under=[mass("leg54", 14, 1, LA, 160, 1760, 800, 806, 90, "idle", k=.95, wp="pilum")], cam=C("full", "push"), gags=[("sfx", L0(37), "wind:2", .45)], name="b_esperan")
X(L1(38), BIB, "valle21@day", rush("hel", 6, VA, 300, 1620, 760, 1010, k=1.0, carry="charge"), under=[mass("hel", 18, 2, VA, 100, 1820, 700, 740, 90, "guard", k=.98)], cam=C("full", "handheld"), gags=[("sfx", L0(38), "march:2.2", .55)], name="b_cuesta_arriba")
X(L1(39), BIB, "ladera21@day", [pj(K12("leg54", i), x, g, LA, p_, "throw", 1.14, wp="pilum", at=w(39, "lanzan", dt=.05 * j), brow="angry") for j, (i, x, g, p_) in enumerate(((1, 330, 1000, 78), (2, 750, 1030, 86), (4, 1170, 1030, 94), (5, 1590, 1000, 102)))], under=[mass("leg54", 14, 1, LA, 160, 1760, 780, 786, 90, "throw", k=.95, wp="pilum")], over=[salen21((290, 700, 1120, 1540), w(39, "lanzan"))], cam=C("full", "handheld"), gags=[snd(39, "lanzan", "arrows:1.4", .6), snd(39, "lanzan", "crowd:1.2", .5)], name="b_lanzan")
X(cut(40, "en el"), -50, "tienda_rom", [tbl(960, 1035, 620, .95), fc("cesar_g", 960, 1005, 620, 86, "write")], key="interior", cam=C("full", "push"), name="b_cesar_escribe")
X(L1(40), NOW, "parch", over=[cover(960, 520, ["La guerra", "de las Galias"], "Julio César", "libro primero", a0(40, .0), -.03, 1.0)], key="paper", cam=C("wide", "push"), gags=[snd(40, "Galias", "file:pop", .3)], name="b_libro_primero")
X(L1(41), BIB, "valle21@storm", rush("hel", 4, VA, 500, 1420, 780, 960, k=1.0, carry="charge") + [pj(K12("hel", 7), 420, 1010, VA, 78, "recula", 1.05, brow="fear", fall_at=w(41, "rompieron", dt=0)), pj(K12("hel", 8), 1480, 1010, VA, 102, "recula", 1.05, brow="fear", fall_at=w(41, "rompieron", dt=.4))], under=[mass("hel", 16, 2, VA, 100, 1820, 720, 790, 90, "guard", k=.98)], over=[lluvia21(34, a0(41, .1), w(41, "formación"), (120, 1800, 740, 1030), x0=(-700, 700), y0=(-260, 60)), polvo([(420, 1010, 130), (1480, 1010, 130)])], cam=C("full", "handheld"), gags=[("sfx", L0(41) + .2, "arrows:2.6", .65), snd(41, "rompieron", "crowd:2", .55)], name="b_caen_de_lo_alto")
CU(L1(42), BIB, "cesar_g", "ladera21@day", 88, "look_far", .84, brow="raised", name="b_lo_que_mas_llamo")
def pareja(end, act="sacude21", name="", swing=0, cam=None, top=(), gags=(), acts=("sacude21", "sacude21"), bend=.25, **kw):
    a = pj("helv", 700, 1030, VA, 78, acts[0], 1.16, **kw); b = pj("vecino", 1210, 1030, VA, 100, acts[1], 1.12, **kw); X(end, BIB, "valle21@day", [a, b], over=[enlace21(a, b, bend)], cam=cam or C("full", "handheld"), top=list(top), gags=list(gags), name=name)
X(L1(43), BIB, "parch", over=[escudo2(760, 470, 300, a0(43, .02), (62, 100, 92), GOLD), escudo2(1160, 510, 300, a0(43, .2), (134, 40, 44), (230, 214, 180)), PLM(560, 455, 9.5, w(43, "atravesado", dt=-.15), ang=5, desde=(-1400, -160), L=100)], key="paper", cam=C("wide", None), top=[src(*BG_("1, 25"), w(43, "vez", dt=-.3))], gags=[snd(43, "atravesado", "poste:.7", .7)], name="b_varios_escudos")
pareja(L1(44), name="b_unos_con_otros", acts=("pesa21", "pesa21"), gags=[snd(44, "clavados", "poste:.5", .5)])
X(L1(45), BIB, "valle21@day", [pj("helv", 960, 1035, VA, 94, "tira21", 1.22, at=-1, clavado=dict(p=(.12, .22), bend=1.0))], cam=C("full", "push"), top=[lab(960, 125, "el hierro, doblado", w(45, "doblado", dt=-.1), 68, box=True)], gags=[snd(45, "doblado", "clash:.5", .4), snd(45, "arrancarlo", "chop:.6", .4)], name="b_hierro_doblado")
X(L1(46), BIB, "valle21@day", [pj("helv", 720, 1030, VA, 70, "pesa21", 1.16, wp="gala", look=74, **CLA), pj(K12("leg54", 1), 1330, 1030, VA, 114, "rguard", 1.14, wp="gladius", look=104)], over=[ring(790, 700, 120, 110, w(46, "izquierda", dt=-.1))], cam=C("full", "push"), name="b_mano_atrapada")
hostx(L1(47), "point", .96, 84, brow="raised", name="b_imaginalo")
pareja(L1(48), name="b_dos_vecinos", acts=("pesa21", "sacude21"), top=[lab(960, 125, "unidos por el mismo hierro", w(48, "mismo", dt=-.2), 60, box=True)])
pareja(L1(49), name="b_tira_y_arrastra", acts=("sacude21", "tropieza21"), at=w(49, "arrastra", dt=-.2), gags=[snd(49, "arrastra", "poste:.5", .5)])
X(L1(50), BIB, "valle21@day", [pj("vecino", 620, 960, VA, 80, "recula", 1.02, brow="fear", sh=None), pj("helv", 1130, 1030, VA, 92, "recula", 1.14, sh=None, brow="fear", eyes="wide", mouth="o")], over=[vuelo21([(w(50, "defensa", dt=-.4), -300, 60, 880, 1010, .7, "pilum"), (w(50, "defensa", dt=-.1), 2100, 40, 1420, 1030, .7, "pilum")])], cam=C("full", "handheld"), gags=[snd(50, "defensa", "arrows:1", .5, dt=-.3)], name="b_sin_defensa")
X(L1(51), BIB, "valle21@day", [pj(K12("hel", i), x, g, VA, p_, "sacude21", 1.10, clavado=dict(p=(.1, .2), lado=l_)) for i, x, g, p_, l_ in ((0, 430, 1000, 78, -.3), (2, 960, 1035, 92, -.7), (3, 1480, 1000, 102, .5))], under=[mass("hel", 13, 1, VA, 160, 1760, 800, 806, 90, "sacude21", k=1.0, clavado=dict(p=(.1, .2)))], cam=C("full", "handheld"), gags=[("sfx", L0(51) + .3, "poste:.4", .45), ("sfx", L0(51) + 1.1, "poste:.4", .45), ("sfx", L0(51) + 2.0, "poste:.4", .45)], name="b_sacudieron")
X(cut(52, "y siguieron"), BIB, "valle21@day", [pj("helv", 960, 1000, VA, 86, "shout", 1.10, clavado=dict(p=(.12, .22)), suelta_at=w(52, "soltaron", dt=0), brow="angry"), pj("vecino", 420, 970, VA, 78, "shout", 1.02, clavado=dict(p=(.1, .2)), suelta_at=w(52, "soltaron", dt=.2)), pj(K12("hel", 3), 1500, 970, VA, 102, "shout", 1.02, clavado=dict(p=(.1, .2)), suelta_at=w(52, "soltaron", dt=.4))], cam=C("full", "push"), top=[src(*BG_("1, 25"), w(52, "escudo", dt=.4))], gags=[snd(52, "soltaron", "poste:.7", .6), snd(52, "escudo", "poste:.6", .5)], name="b_soltaron")
X(L1(52), BIB, "valle21@storm", rush("hel", 5, VA, 420, 1500, 760, 1020, k=1.05, sh=None, wp="gala", carry="charge") + [cosa(escudo_tierra, 260, 1000, VA, 1.0), cosa(escudo_tierra, 1650, 1000, VA, 1.0, name="g3", bend=.7)], cam=C("full", "handheld"), gags=[("sfx", L0(52) + 4.2, "crowd:2.4", .55)], name="b_cuerpo_descubierto")
X(L1(53), BIB, "valle21@overcast", [cosa(escudo_tierra, 960, 960, VA, 1.5, n=2, bend=.6), cosa(escudo_tierra, 330, 800, VA, 1.0, name="g3"), cosa(escudo_tierra, 1580, 800, VA, 1.0, name="g2", bend=.6)], cam=C("wide", "push"), top=[lab(960, 130, "peor que no tenerlo", w(53, "peor", dt=-.1), 74, RED_, box=True)], gags=[snd(53, "peor", "drums:1.2", .5)], name="b_peor_que_no_tenerlo")
X(cut(54, "y cargaron"), BIB, "ladera21@day", [pj(K12("leg54", i), x, g, LA, p_, "slash", 1.14, wp="gladius", brow="angry", mouth="shout") for i, x, g, p_ in ((0, 430, 1000, 78), (3, 960, 1035, 90), (5, 1490, 1000, 102))], under=[mass("leg54", 13, 1, LA, 160, 1760, 780, 786, 90, "rguard", k=.95, wp="gladius")], cam=C("full", "push"), gags=[snd(54, "espadas", "swords:1", .55)], name="b_sacan_espadas")
X(L1(54), BIB, "ladera21@day", rush("leg54", 6, LA, 320, 1600, 600, 1010, k=1.05, wp="gladius", carry="charge"), under=[mass("leg54", 18, 1, LA, 120, 1800, 540, 545, 90, "rguard", k=.95)], over=[polvo([(500, 1010, 140), (1400, 1010, 140)])], cam=C("full", "handheld"), gags=[("sfx", L0(54) + 3.0, "march:2", .6), ("sfx", L0(54) + 3.0, "crowd:2", .6)], name="b_cargan")


# ------------------------------------------------------------------ 55–86 el pilum
X(L1(55), NOW, "parch", over=[PLM(1130, 500, 7.2, a0(55, .05))], top=[carta(2, "El pilum", a0(55, .15), None)], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(55) + .2, "file:ting", .3)], name="p_que_lanza")
X(L1(56), NOW, "parch", over=[PLM(1130, 420, 7.2, -9), lab(960, 740, "pilum", w(56, "pilum", dt=-.1), 170, RED_)], key="paper", cam=C("wide", "push"), gags=[snd(56, "pilum", "drums:1", .5)], name="p_pilum")
X(L1(57), NOW, "parch", over=[PLM(1080, y, 6.6, a0(57, .12 * i)) for i, y in enumerate((280, 420, 560))] + [lab(960, 790, "pila", w(57, "pila", dt=-.1), 170, RED_)], key="paper", cam=C("wide", None), gags=[snd(57, "pila", "file:pop", .4)], name="p_pila")
X(L1(58), NOW, "parch", over=[PLM(1240, 460, 8.0, a0(58, .02), rem=("-", "-"), haft=1.0, iron=.16, punta=0), lambda pen, t, D: pen.poly([(1300, 432), (1470, 460), (1300, 488), (1270, 460)], fill=(190, 196, 206), outline=OUT, w=5) if t > .45 else None, lab(700, 640, "un palo largo", w(58, "palo", dt=-.1), 66), lab(1400, 640, "punta corta", w(58, "punta", dt=-.1), 66, AZ), lab(960, 200, "una lanza normal", a0(58, .5), 60)], key="paper", cam=C("wide", None), gags=[snd(58, "punta", "file:pop", .3)], name="p_lanza_normal")
X(L1(59), NOW, "parch", over=[PLM(1130, 460, 7.2, a0(59, .02)), lab(960, 290, "el pilum era distinto", w(59, "distinto", dt=-.2), 66, RED_)], key="paper", cam=C("wide", "push"), name="p_distinto")
X(L1(60), NOW, "parch", over=[PLM(1180, 460, 7.8, a0(60, .02), iron=(w(60, "varilla", dt=-.3), 1.4, 0, 1), punta=(w(60, "delgada", dt=.1), .3, 0, 0)), lab(660, 640, "mango de madera", w(60, "mango", dt=-.1), 66), lab(1440, 300, "varilla de hierro", w(60, "varilla", dt=-.1), 66, RED_)], key="paper", cam=C("wide", None), gags=[snd(60, "varilla", "clash:.6", .4)], name="p_mango_y_varilla")
X(L1(61), NOW, "parch", over=[PLM(1180, 460, 7.8, -9), ring(1715, 460, 90, 70, w(61, "punta", dt=-.15)), lab(1560, 620, "punta pequeña", w(61, "punta", dt=-.1), 66, RED_)], key="paper", cam=C("wide", None), gags=[snd(61, "punta", "file:ting", .3)], name="p_punta_pequena")
X(cut(62, "dejó"), -150, "scrib", [tbl(960, 1035, 600, .95), fc("polibio20", 960, 1005, 590, 86, "write")], cam=C("full", "push"), key="interior", tags=[("Polibio", "historiador griego, siglo II a. C.", wt(62, "Polibio") - .1)], name="p_polibio")
X(L1(62), -150, "camp18@morning", [pj("polibio20", 640, 1030, "camp18", 78, "apunta20", 1.30, brow="raised"), pj(K12("h133", 1), 1240, 1030, "camp18", 100, "mide21", 1.30, sh=None, wp=None)], cam=C("full", "push"), name="p_descripcion_cuidadosa")
X(L1(63), -150, "parch", over=[PLM(1180, 430, 7.8, -9, iron=0, punta=0), cota(1180 - 133 * 7.8 + 8, 1180, 580, "3 codos · 1,30 m", w(63, "tres", dt=-.1), 74, dy=74)], key="paper", cam=C("wide", None), top=[src(*POL("6, 23"), w(63, "treinta", dt=0))], gags=[snd(63, "tres", "file:pop", .35)], name="p_tres_codos")
X(L1(64), -150, "parch", over=[PLM(1180, 330, 7.8, -9, iron=0, punta=0), cota(150, 1180, 440, "1,30 m", -9, 56, dy=56), lambda pen, t, D: (lambda u: (pen.poly([(400, 660), (400 + 1037 * u, 660), (400 + 1037 * u, 676), (400, 676)], fill=(118, 122, 134), outline=OUT, w=4), P21.punta2(pen, P21._T(400 + 1037 * u, 668, 7.8, 0), 0, 0, 0, 1.0, 3) if u > .97 else None))(ease_out(prog(t, .1, .8))), cota(400, 1437, 780, "lo mismo", w(64, "mismo", dt=-.2), 64, dy=66)], key="paper", cam=C("wide", None), gags=[snd(64, "mismo", "clash:.5", .4)], name="p_hierro_igual")
X(L1(65), -150, "parch", over=[PLM(1180, 470, 7.8, -9, ghost=(w(65, "metida", dt=-.1), 1.0, 0, 1)), cota(665, 1180, 640, "dentro de la madera", w(65, "mitad", dt=-.2), 60, dy=66), ring(1110, 470, 110, 74, w(65, "remaches", dt=-.15), AZ), lab(1110, 300, "remaches", w(65, "remaches", dt=-.1), 62, AZ)], key="paper", cam=C("wide", None), gags=[snd(65, "metida", "poste:.5", .5), snd(65, "remaches", "clash:.4", .4)], name="p_hierro_dentro")
X(L1(66), -150, "camp18@day", [pj(K12("h133", 0), 960, 1040, "camp18", 88, "arma21", 1.22, sh=None, wp=None)], over=[lambda pen, t, D: None], top=[lab(1400, 500, "2 metros", w(66, "dos", dt=-.1), 88, RED_, box=True)], cam=C("full", None), gags=[snd(66, "dos", "file:pop", .35)], name="p_dos_metros")
CU(L1(67), -150, "polibio20", "scrib", 88, "point", .88, key="interior", brow="raised", name="p_conviene_recordar")
X(L1(68), -150, "parch", over=[PLM(-300, 470, 24, -9, ang=0, haft=1.0, iron=1) if False else PLM(760, 470, 22, -9, ghost=.8), lab(960, 740, "antes se rompe el hierro", w(68, "rompía", dt=-.2), 78, RED_)], key="paper", cam=C("wide", "push"), top=[src(*POL("6, 23"), w(68, "soltarse", dt=0))], gags=[snd(68, "firme", "clash:.6", .4)], name="p_union_firme")
hostx(L1(69), "think", .90, 84, brow="raised", name="p_guarda_dato")
def gorda(at=-9, **k): return PLM(-1900, 480, 44, at, **k)
X(L1(70), NOW, "parch", over=[PLM(-1740, 480, 44, a0(70, .0))], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(70) + .2, "clash:.6", .5)], name="p_fijate_punta")
def piram(x, y, s, at):
    """the pyramid with its four faces, turning"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .35)) * s
        if u < 5: return
        q = t * .9; V_ = [(math.cos(q + i * math.pi / 2), math.sin(q + i * math.pi / 2)) for i in range(4)]; P = [(x + a * u * .52, y + u * .62 + b * u * .17) for a, b in V_]; top = (x, y - u * .85); O = sorted(range(4), key=lambda i: V_[i][1] + V_[(i + 1) % 4][1]); [pen.poly([P[i], P[(i + 1) % 4], top], fill=tuple(int(c * (.74 + .24 * ((V_[i][0] + V_[(i + 1) % 4][0]) * -.35 + .5))) for c in (206, 212, 222)), outline=OUT, w=6) for i in O]
    return f
X(L1(71), NOW, "parch", over=[piram(620, 470, 330, a0(71, .05)), lab(1330, 380, "maciza", w(71, "maciza", dt=-.1), 78), lab(1330, 520, "4 caras", w(71, "cuatro", dt=-.1), 78, RED_)], key="paper", cam=C("wide", None), gags=[snd(71, "pirámide", "file:ting", .35), snd(71, "cuatro", "file:pop", .3)], name="p_piramide")
X(L1(72), NOW, "parch", over=[PLM(-1740, 480, 44, -9), lambda pen, t, D: [(pen.line([(1290, 480 + s * 60), (1290, 480 + s * 120)], RED_, 9), pen.line([(700, 480 + s * 26), (700, 480 + s * 90)], AZ, 9)) for s in (-1, 1)] if t > lo(w(72, "ancha")) - .1 else None, lab(1290, 690, "más ancha", w(72, "ancha", dt=-.1), 78, RED_), lab(700, 650, "más fina", w(72, "varilla", dt=-.1), 78, AZ)], key="paper", cam=C("wide", None), gags=[snd(72, "ancha", "file:pop", .35), snd(72, "varilla", "file:pop", .35)], name="p_mas_ancha")
X(L1(73), NOW, "parch", over=[corte21([(a0(73, .0), -26), (w(73, "golpea", dt=.1), -.5), (w(73, "abre", dt=.2), 9)])], key="paper", cam=C("wide", "push"), gags=[snd(73, "golpea", "poste:.7", .8)], name="p_abre_agujero")
X(L1(74), NOW, "parch", over=[corte21([(a0(74, .1), 9), (w(74, "rozar"), 34)]), lab(520, 730, "la varilla no roza", w(74, "pasa", dt=-.1), 66, AZ)], key="paper", cam=C("wide", None), gags=[snd(74, "entra", "chop:.5", .4)], name="p_pasa_varilla")
X(L1(75), NOW, "parch", over=[corte21([(a0(75, .1), 34), (L1(75), 40)]), fle(140, 330, 620, 330, w(75, "peso", dt=-.1)), lab(390, 250, "el peso del mango", w(75, "mango", dt=-.2), 62, RED_)], key="paper", cam=C("wide", None), gags=[snd(75, "empujando", "rumble:1.4", .4)], name="p_peso_detras")
def hombre21(x, y0=170, at=-9, c=(96, 118, 92)):
    """a man in profile behind the wood: chest, arm to the grip"""
    def f(pen, t, D):
        P = [(x + 330, y0 + 760), (x + 20, y0 + 760), (x + 6, y0 + 560), (x - 14, y0 + 380), (x - 10, y0 + 250), (x + 30, y0 + 190), (x + 100, y0 + 160), (x + 330, y0 + 150)]; pen.poly(P, fill=c, outline=OUT, w=7); [pen.line([(x + 60 + i * 70, y0 + 180), (x + 60 + i * 70, y0 + 756)], (206, 170, 96), 5) for i in range(4)]; [pen.line([(x + 2, y0 + 260 + i * 100), (x + 330, y0 + 260 + i * 100)], (206, 170, 96), 5) for i in range(5)]; pen.poly([(x + 90, y0 + 160), (x + 96, y0 + 96), (x + 190, y0 + 96), (x + 210, y0 + 156)], fill=(226, 180, 144), outline=OUT, w=6); pen.line([(x + 170, y0 + 260), (x + 90, y0 + 520), (x - 150, y0 + 500)], OUT, 78); pen.line([(x + 170, y0 + 260), (x + 90, y0 + 520), (x - 150, y0 + 500)], (108, 132, 102), 64); pen.ellipse(x - 170, y0 + 500, 40, 36, fill=(226, 180, 144), outline=OUT, w=6)
    return f
X(L1(76), NOW, "parch", over=[hombre21(1500), corte21([(a0(76, .0), 30), (L1(76), 40)])], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(76) + .1, "rumble:1.4", .45)], name="p_sigue_avanzando")
X(L1(77), NOW, "parch", over=[hombre21(1500), corte21([(a0(77, .0), 40), (w(77, "llegar", dt=.2), 43.5)]), lambda pen, t, D: [pen.line([(1478 + 60 * math.cos(a), 520 + 60 * math.sin(a)), (1478 + 104 * math.cos(a), 520 + 104 * math.sin(a))], RED_, 9) for a in np_lin(1.9, 4.4, 6)] if t > lo(w(77, "llegar", dt=.2)) else None], key="paper", cam=C("wide", None), gags=[snd(77, "llegar", "poste:.6", .7, dt=.2)], name="p_llega_al_cuerpo")
X(L1(78), NOW, "parch", over=[PLM(1180, 460, 7.8, -9), cota(1180, 1700, 600, "para eso servía", w(78, "servía", dt=-.1), 70, dy=72)], key="paper", cam=C("wide", None), gags=[snd(78, "varilla", "file:pop", .3)], name="p_para_eso")
X(L1(79), BIB, "valle21@golden", [pj("helv", 960, 1035, VA, 48, "rguard", 1.20, wp="gala", look=66)], cam=C("full", "push"), name="p_no_pegado")
X(L1(80), NOW, "parch", over=[hombre21(1500), lambda pen, t, D: P21.tabla2(pen, 1010, 170, 930, 26), cota(1040, 1486, 330, "un espacio", w(80, "espacio", dt=-.1), 72)], key="paper", cam=C("wide", None), gags=[snd(80, "espacio", "file:pop", .35)], name="p_un_espacio")
X(L1(81), NOW, "parch", over=[hombre21(1500), lambda pen, t, D: (lambda u: (P21.tabla2(pen, 1010, 170, 930, 26, 520 if u > .9 else None, 30), pen.poly([(-900 + 900 * u, 500), (880 * 1.0 - 900 + 900 * u, 500), (880 - 900 + 900 * u, 540), (-900 + 900 * u, 540)], fill=(176, 128, 80), outline=OUT, w=5), pen.poly([(870 - 900 + 900 * u, 480), (1090 - 900 + 900 * u, 520), (870 - 900 + 900 * u, 560)], fill=(196, 202, 212), outline=OUT, w=5)))(ease_out(prog(t, .1, .7))), lab(1270, 800, "te salvaba", w(81, "salvaba", dt=-.1), 74, AZ)], key="paper", cam=C("wide", None), gags=[("sfx", L0(81) + .55, "poste:.6", .7)], name="p_lanza_corriente")
X(L1(82), NOW, "parch", over=[hombre21(1500), corte21([(a0(82, .0), -10), (a0(82, .7), 43.5)]), lab(1270, 800, "quizá no", w(82, "quizá", dt=-.1), 84, RED_)], key="paper", cam=C("wide", None), gags=[("sfx", L0(82) + .5, "poste:.6", .8), snd(82, "quizá", "drums:1", .5)], name="p_quiza_no")
X(L1(83), NOW, "univ19", [pj("inv20", 660, 1005, "univ19", 78, "refuse", 1.10, mouth="talk"), pj("arq20b", 1260, 1005, "univ19", 102, "mide21", 1.06)], key="interior", cam=C("full", "push"), name="p_primera_intencion")
X(L1(84), BIB, "valle21@storm", [pj(K12("hel", 2), 960, 1035, VA, 88, "hurt", 1.18, brow="fear", fall_at=w(84, "herirte", dt=.4))], over=[vuelo21([(w(84, "atravesarlo", dt=-.2), 2200, -60, 1010, 640, .55, "pilum")]) if False else lluvia21(6, a0(84, .1), w(84, "herirte"), (300, 1640, 900, 1040), x0=(1500, 2300), y0=(-200, 40))], cam=C("full", "handheld"), gags=[snd(84, "atravesarlo", "arrows:1", .5), snd(84, "herirte", "poste:.6", .6)], name="p_herirte_a_ti")
hostx(L1(85), "talk", .88, 84, over=[lab(960, 140, "el segundo peligro: el escudo", w(85, "segundo", dt=-.1), 58, box=True)], name="p_segundo_peligro")
solo(86, "pesa21", 1.16, 84, bg="valle21@day", name="p_creias_librarte", mouth="smile", clavado=dict(p=(.12, .22)))

# ------------------------------------------------------------------ 87–108 por qué no sale
X(L1(87), BIB, "valle21@golden", [pj("helv", 960, 1035, VA, 86, "pesa21", 1.10, **CLA)], top=[carta(3, "¿Por qué no sale?", a0(87, .05), None)], cam=C("full", "push"), gags=[("sfx", L0(87) + .1, "file:ting", .3)], name="q_guerrero")
solo(88, "tira21", 1.18, 96, bg="valle21@golden", name="q_quiere_sacarla", at=w(88, "quiere", dt=-.2), **CLA)
hostx(L1(89), "shrug", .96, 84, brow="raised", name="q_por_que")
X(L1(90), NOW, "parch", over=[PLM(-1740, 480, 44, a0(90, .0)), lab(960, 740, "1 · la punta", w(90, "primera", dt=-.1), 92, RED_)], key="paper", cam=C("wide", "push"), gags=[snd(90, "punta", "clash:.5", .5)], name="q_razon_punta")
X(L1(91), NOW, "parch", over=[corte21([(a0(91, .1), -10), (w(91, "golpes", dt=0), 24), (w(91, "salir", dt=-.2), 24), (w(91, "revés", dt=.3), 10.8)]), fle(1500, 400, 1160, 400, w(91, "salir", dt=-.1))], key="paper", cam=C("wide", None), gags=[snd(91, "golpes", "poste:.6", .7), snd(91, "salir", "chop:.6", .4)], name="q_al_reves")
X(L1(92), NOW, "parch", over=[corte21([(a0(92, .0), 14), (a0(92, .4), 8.2)], x=900, e=22, tira=a0(92, .5)), ring(980, 520, 120, 120, w(92, "tropieza", dt=-.1)), lab(1400, 760, "tropieza", w(92, "tropieza", dt=-.1), 84, RED_)], key="paper", cam=C("wide", "push"), gags=[snd(92, "tropieza", "poste:.6", .7)], name="q_tropieza")
X(L1(93), NOW, "parch", over=[PLM(-1740, 460, 44, -9, barbas=True), lab(960, 720, "barbas, como un anzuelo", w(93, "barbas", dt=-.1), 78, RED_)], key="paper", cam=C("wide", "push"), gags=[snd(93, "barbas", "file:ting", .35)], name="q_barbas")
X(L1(94), NOW, "parch", over=[lambda pen, t, D: P21.tabla2(pen, 960, 150, 700, 60, 420, 30), lab(960, 820, "2 · la madera", w(94, "madera", dt=-.1), 92, RED_)], key="paper", cam=C("wide", "push"), gags=[snd(94, "madera", "poste:.5", .5)], name="q_razon_madera")
X(cut(95, "recuerda"), NOW, "parch", over=[cover(960, 520, ["Armas de la", "antigua Iberia"], "F. Quesada Sanz", "arqueología", a0(95, .05), -.03, 1.0)], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(95) + .1, "file:pop", .3)], name="q_quesada")
X(L1(95), NOW, "parch", over=[corte21([(-9, 26), (0, 26)], x=900, e=16, aprieta=w(95, "cerrarse", dt=-.1)), fle(900, 260, 900, 430, w(95, "cerrarse", dt=-.1)), fle(900, 780, 900, 610, w(95, "cerrarse", dt=-.1))], key="paper", cam=C("wide", None), gags=[snd(95, "cerrarse", "chop:.7", .5)], name="q_se_cierra")
def muerde21(at):
    def f(pen, t, D):
        u = .5 + .5 * math.cos(max(0, t - lo(at)) * 6) * (1 if t > lo(at) else 1); u = u if t > lo(at) else 1.0; a = 26 + 70 * u; P21.pilum2(pen, 960 - 40 * 16, 540, 16, sombra=False)
        for s in (-1, 1): Z = lambda x, y: (x, 540 + s * y); pen.poly([Z(700, a + 210), Z(700, a + 26)] + [Z(700 + i * 40 + 20 * (0 if j else 1) * 0 + (20 if j else 0), a + (0 if j else 34)) for i in range(13) for j in (0, 1)] + [Z(1220, a + 26), Z(1220, a + 210)], fill=(196, 154, 100), outline=OUT, w=7); pen.line([Z(720, a + 120), Z(1200, a + 120)], (150, 108, 66), 6); pen.line([Z(720, a + 176), Z(1200, a + 176)], (150, 108, 66), 6)
    return f
X(L1(96), NOW, "parch", over=[muerde21(w(96, "muerde", dt=-.1)), lab(960, 180, "muerde el hierro", w(96, "muerde", dt=-.1), 82, RED_)], key="paper", cam=C("wide", None), gags=[snd(96, "muerde", "poste:.5", .6)], name="q_muerde")
X(L1(97), BIB, "valle21@day", [pj("helv", 960, 1035, VA, 66, "pesa21", 1.18, look=78, **CLA)], top=[lab(960, 125, "3 · la postura", w(97, "tercera", dt=-.1), 78, RED_, box=True)], cam=C("full", "push"), name="q_postura")
hostx(L1(98), "think", .92, 84, name="q_imaginacion")
X(L1(99), BIB, "valle21@day", [pj("helv", 960, 1035, VA, 262, "rguard", 1.20, wp="gala", look=262)], over=[ring(830, 640, 130, 210, w(99, "izquierda", dt=-.1), AZ)], cam=C("full", "push"), top=[lab(960, 125, "el escudo, por dentro", w(99, "dentro", dt=-.4), 62, AZ, box=True)], name="q_por_dentro")
X(L1(100), BIB, "valle21@day", [pj("helv", 960, 1035, VA, 40, "pesa21", 1.20, look=60, clavado=dict(p=(.1, .2), cae=20, lado=-.1))], cam=C("full", "push"), name="q_por_fuera")
solo(101, "tira21", 1.26, 90, name="q_rodear", at=w(101, "rodear", dt=-.1), **CLA)
X(L1(102), BIB, "valle21@day", [pj("helv", 960, 1035, VA, 82, "pesa21", 1.24, wp="gala", **CLA)], over=[ring(800, 650, 130, 110, w(102, "arma", dt=-.2))], cam=C("full", "push"), gags=[snd(102, "arma", "clash:.5", .4)], name="q_tu_arma")
CU(L1(103), BIB, "helv", "valle21@day", 88, "pesa21", .90, sh="g1", wp="gala", brow="worried", eyes="wide", name="q_que_haces", **CLA)
X(L1(104), BIB, "valle21@day", [pj("helv", 960, 1000, VA, 90, "deja20", 1.10, sh=None, kind="gala", at=.7), Prop3(1130, 1005, H12(VA, 1005, 1.1), lambda rig, t: espadas_suelo(rig, t, "gala") if t > .72 else None)], cam=C("full", "push"), gags=[("sfx", L0(104) + .7, "clash:.6", .5)], name="q_la_sueltas")
solo(105, "tira21", 1.20, 100, name="q_sin_fuerza", at=-1, per=1.5, brow="worried", **CLA)
X(L1(106), BIB, "valle21@golden", [pj("helv_s", 960, 960, VA, 78, "pisa21", 1.24)], cam=C("full", "push"), top=[lab(960, 125, "pisarlo y tirar con las dos manos", w(106, "pisarlo", dt=-.1), 56, box=True)], gags=[snd(106, "tirar", "chop:.6", .4)], name="q_pisarlo")
X(L1(107), BIB, "valle21@bluehour", [pj("helv_s", 860, 960, VA, 80, "pisa21", 1.18, sale=w(107, "lograrías", dt=-.1)), pj("vecino", 1330, 1000, VA, 102, "cheer", 1.08, sh=None, wp=None)], over=[brasas18(1560, 900)], cam=C("full", "push"), gags=[snd(107, "campamento", "night:3", .4), snd(107, "lograrías", "chop:.6", .5)], name="q_con_calma")
X(L1(108), BIB, "valle21@storm", rush("leg54", 4, VA, 460, 1460, 760, 1000, k=1.0, wp="gladius", carry="charge"), cam=C("full", "handheld"), gags=[("sfx", L0(108), "thunder:2", .5), ("sfx", L0(108), "crowd:2", .5)], name="q_no_campamento")


# ------------------------------------------------------------------ 109–149 cinco segundos
X(L1(109), BIB, "ladera21@storm", under=[mass("leg54", 16, 2, LA, 120, 1800, 560, 640, 90, "rguard", k=.95, wp="gladius")], cam=C("wide", "push"), top=[carta(4, "Cinco segundos", a0(109, .1), None)], gags=[("sfx", L0(109) + .2, "file:ting", .3), ("sfx", L0(109) + .5, "drums:3", .5)], name="s_carta")
X(L1(110), NOW, "parch", over=[lab(960, 500, "el tiempo", a0(110, .02), 200, RED_)], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(110) + .1, "drums:1.4", .7)], name="s_el_tiempo")
X(L1(111), BIB, "ladera21@day", [pj(K12("leg54", 1), 700, 1030, LA, 84, "throw", 1.16, wp="pilum", at=w(111, "lanzaba", dt=0)), pj(K12("leg54", 4), 1230, 1030, LA, 96, "throw", 1.14, wp="pilum", at=w(111, "lanzaba", dt=.25))], cam=C("full", "push"), gags=[snd(111, "lanzaba", "arrows:1", .5)], name="s_no_muy_lejos")
X(cut(112, "de unos"), NOW, "univ19", [pj("inv20", 960, 1005, "univ19", 88, "mide21", 1.12)], key="interior", cam=C("full", "push"), name="s_quesada_calcula")
X(L1(112), BIB, "valle21@day", [pj("leg58", 300, 1000, VA, 40, "lanza21", 1.0, at=w(112, "unos", dt=.1), look=60), pj("helv", 1640, 1000, VA, 128, "rguard", 1.0, look=112)], over=[cota(480, 1430, 560, "25-30 metros", w(112, "veinticinco", dt=-.1), 92)], cam=C("full", None), gags=[snd(112, "veinticinco", "file:pop", .35)], name="s_25_30")
X(L1(113), NOW, "parch", over=[alberca21(260, 1660, 480, a0(113, .02), w(113, "mitad", dt=-.1)), cota(260, 960, 660, "25 m", w(113, "mitad", dt=0), 74, dy=76)], key="paper", cam=C("wide", None), gags=[("sfx", L0(113) + .1, "splash:1", .4)], name="s_piscina")
X(L1(114), BIB, "ladera21@day", [pj(K12("leg54", i), x, g, LA, p_, "refuse" if i == 2 else "idle", 1.12, wp=None) for i, x, g, p_ in ((1, 460, 1000, 78), (2, 960, 1035, 90), (4, 1460, 1000, 102))], cam=C("full", "push"), name="s_no_miraban")
X(L1(115), BIB, "ladera21@day", rush("leg54", 6, LA, 320, 1600, 600, 1000, k=1.05, wp="gladius", carry="charge"), over=[lluvia21(10, a0(115, .0), a0(115, .6), (200, 1700, 1010, 1060), x0=(200, 1700), y0=(300, 420), fl=.5), polvo([(500, 1010, 130), (1400, 1010, 130)])], cam=C("full", "handheld"), gags=[("sfx", L0(115), "arrows:1", .5), ("sfx", L0(115) + .4, "march:1.6", .6)], name="s_lanzaban_y_corrian")
X(cut(116, "pasaban"), BIB, "valle21@day", [pj("helv", 700, 1035, VA, 76, "golpe21", 1.16, clavado=dict(p=(.12, .22)), cl_at=w(116, "golpe", dt=0), at=w(116, "golpe", dt=0), look=74), pj("leg58", 1350, 1030, VA, 110, "idle", 1.0, wp="gladius", route=[(1560, 640), (1330, 1010)], run=True, hz=_hz(VA), look=100)], cam=C("full", "handheld"), gags=[snd(116, "golpe", "poste:.6", .7), snd(116, "espada", "march:1.6", .5)], name="s_entre_golpe_y_espada")
X(L1(116), NOW, "parch", over=[cover(500, 520, ["Armas de la", "antigua Iberia"], "F. Quesada Sanz", "arqueología", -9, -.04, .95), lab(1260, 500, "«breves segundos»", w(116, "breves", dt=-.1), 92, RED_)], key="paper", cam=C("wide", None), gags=[snd(116, "breves", "file:pop", .35)], name="s_breves_segundos")
hostx(L1(117), "point", .94, 84, brow="raised", name="s_vamos_a_contarlos")
def seg21(n, k, act, name, num, psi=86, size=1.22, at_n=None, extra=(), gags=(), cam="handheld", **kw): X(L1(n), BIB, "valle21@storm", [pj("helv", 860 if extra else 960, 1035, VA, psi, act, size, **kw)] + list(extra), top=[cuenta21(num, -9 if at_n is None else at_n)], cam=C("full", cam), gags=list(gags), name=name)
C_G = dict(clavado=dict(p=(.12, .22)))
seg21(118, 1, "golpe21", "s_uno", 1, at_n=a0(118, .0), clavado=dict(p=(.12, .22)), cl_at=.45, at=.45, gags=[("sfx", L0(118), "file:ting", .5), ("sfx", L0(118) + .45, "poste:.7", .9)])
seg21(119, 1, "golpe21", "s_notas_golpe", 1, 80, 1.34, at=-.05, gags=[("sfx", L0(119), "rumble:1.4", .4)], **C_G)
seg21(120, 1, "golpe21", "s_brazo_atras", 1, 70, 1.28, at=w(120, "atrás", dt=-.3), gags=[snd(120, "atrás", "poste:.4", .5)], **C_G)
seg21(121, 2, "pesa21", "s_dos", 2, 90, 1.22, at_n=a0(121, .0), gags=[("sfx", L0(121), "file:ting", .5)], **C_G)
seg21(122, 2, "pesa21", "s_miras_escudo", 2, 82, 1.36, eyes="open", hp=20, cam="push", **C_G)
seg21(123, 2, "pesa21", "s_entiendes", 2, 92, 1.46, eyes="wide", mouth="o", brow="fear", hp=0, cam="push", gags=[("sfx", L0(123) + .4, "drums:1", .5)], **C_G)
seg21(124, 3, "tira21", "s_tres", 3, 92, 1.24, at_n=a0(124, .0), at=.1, gags=[("sfx", L0(124), "file:ting", .5)], **C_G)
LEG = lambda x0, g0, x1, g1, **k: pj("leg58", x1, g1, VA, 104, "idle", 1.05, wp="gladius", route=[(x0, g0), (x1, g1)], run=True, hz=_hz(VA), look=98, **k)
seg21(125, 3, "tira21", "s_agarras_mango", 3, 96, 1.24, at=-1, extra=[LEG(1560, 560, 1520, 680)], gags=[("sfx", L0(125) + .2, "march:1.2", .4)], **C_G)
seg21(126, 3, "tira21", "s_tiras", 3, 96, 1.34, at=-1, per=.7, gags=[("sfx", L0(126) + .2, "chop:.6", .5)], **C_G)
seg21(127, 4, "tira21", "s_cuatro", 4, 92, 1.24, at_n=a0(127, .0), at=-1, extra=[LEG(1530, 680, 1500, 780)], gags=[("sfx", L0(127), "file:ting", .5)], **C_G)
seg21(128, 4, "tira21", "s_no_sale_4", 4, 100, 1.42, at=-1, per=.8, brow="fear", gags=[("sfx", L0(128) + .1, "poste:.5", .6)], **C_G)
seg21(129, 4, "tira21", "s_vuelves_a_tirar", 4, 94, 1.22, at=-1, per=.7, vista=1.3, extra=[LEG(1500, 760, 1450, 930)], gags=[("sfx", L0(129), "march:1.8", .55), ("sfx", L0(129) + .3, "chop:.6", .4)], **C_G)
X(L1(130), BIB, "ladera21@storm", [pj("leg58", 960, 1030, LA, 90, "idle", 1.2, wp="gladius", route=[(970, 800), (960, 1040)], run=True, hz=_hz(LA))], top=[cuenta21(5, a0(130, .0))], cam=C("full", "handheld"), gags=[("sfx", L0(130), "file:ting", .6), ("sfx", L0(130), "march:1", .6)], name="s_cinco")
CU(L1(131), BIB, "leg58", "ladera21@storm", 90, "slash", .96, wp="gladius", brow="angry", mouth="shout", name="s_ya_esta_aqui", gags=[("sfx", L0(131) + .1, "swords:.9", .7), ("sfx", L0(131) + .3, "thunder:1.6", .5)])
X(L1(132), NOW, "parch", over=[lab(960, 500, "la trampa", a0(132, .02), 180, RED_)], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(132) + .1, "drums:1.2", .6)], name="s_la_trampa")
OP = [(390, "tirar", ("manos", "ocupadas"), -9, w(134, "manos", dt=-.1)), (960, "dejarla", ("escudo", "torpe"), -9, w(135, "torpe", dt=-.1)), (1530, "soltar", ("sin", "defensa"), -9, w(136, "nada", dt=-.1))]
OPI = [PLM(440, 500, 1.05, -9, ang=205), escudo2(370, 480, 120, -9, (62, 100, 92), GOLD), escudo2(960, 460, 120, -9, (62, 100, 92), GOLD), PLM(975, 500, 1.35, -9, ang=-76), escudo2(1530, 500, 120, -9, (62, 100, 92), GOLD)]
def opc(n, k, at=-9): return [opciones21([(x, a, b, at if at != -9 else -9, (c if i == k else -9 if i < k else a0(n, 99))) for i, (x, a, b, _, c) in enumerate(OP)])] + OPI
X(L1(133), NOW, "parch", over=[opciones21([(x, a, b, a0(133, .02 + .3 * i), w(133, "malas", dt=-.5 + .15 * i)) for i, (x, a, b, _, c) in enumerate(OP)])] + [(lambda f: (lambda pen, t, D: f(pen, t, D) if t > 1.0 else None))(q) for q in OPI], key="paper", cam=C("wide", None), gags=[snd(133, "elegir", "file:pop", .35), snd(133, "malas", "drums:1", .5)], name="s_elegir")
X(cut(134, "y la"), BIB, "valle21@day", [pj("helv", 960, 1035, VA, 94, "tira21", 1.22, at=-1, **CLA)], cam=C("full", "push"), top=[lab(960, 125, "tirar: manos ocupadas", w(134, "manos", dt=-.1), 64, RED_, box=True)], name="s_op_tirar")
X(L1(134), BIB, "valle21@day", [pj("helv", 760, 1035, VA, 80, "tira21", 1.18, at=-1, look=70, hp=20, **CLA), pj("leg58", 1340, 1020, VA, 112, "slash", 1.16, wp="gladius", look=104, brow="angry")], cam=C("full", "handheld"), gags=[snd(134, "equivocado", "swords:1", .55)], name="s_mirada_equivocada")
X(cut(135, "que se"), BIB, "valle21@day", [pj("helv", 760, 1035, VA, 66, "pesa21", 1.16, wp="gala", look=74, **CLA), pj("leg58", 1310, 1030, VA, 116, "rstab", 1.14, wp="gladius", look=106)], cam=C("full", "handheld"), top=[lab(960, 125, "dejarla: escudo torpe", w(135, "torpe", dt=-.1), 64, RED_, box=True)], gags=[snd(135, "luchabas", "swords:1.2", .5)], name="s_op_dejar")
X(L1(135), BIB, "valle21@day", [pj("helv", 960, 1035, VA, 84, "pesa21", 1.34, wp="gala", hp=2, **CLA)], over=[ring(945, 470, 180, 90, w(135, "cuello", dt=-.1))], cam=C("full", "push"), gags=[snd(135, "cuello", "drums:1", .5)], name="s_cuello_hombro")
X(cut(136, "te quedabas"), BIB, "valle21@day", [pj("helv", 960, 1000, VA, 88, "idle", 1.14, wp="gala", clavado=dict(p=(.12, .22)), suelta_at=w(136, "soltabas", dt=.1))], cam=C("full", "push"), gags=[snd(136, "soltabas", "poste:.6", .6, dt=.3)], name="s_op_soltar")
X(L1(136), BIB, "valle21@day", [pj("helv", 700, 1030, VA, 70, "recula", 1.14, sh=None, wp="gala", brow="fear", look=74), pj("leg58", 1290, 1035, VA, 112, "rguard", 1.18, wp="gladius", look=102)], cam=C("full", "push"), top=[lab(960, 125, "soltar: sin nada delante", w(136, "nada", dt=-.1), 64, RED_, box=True)], gags=[snd(136, "legionario", "march:1", .45)], name="s_sin_nada")
hostx(L1(137), "talk", .88, 84, name="s_justos_fuentes")
X(L1(138), NOW, "univ19", [pj("inv20", 700, 1000, "univ19", 78, "read", 1.08), pj("arq20b", 1230, 1000, "univ19", 102, "shrug", 1.05)], key="interior", cam=C("full", "push"), top=[lab(960, 120, "ningún autor retrata a un hombre concreto", w(138, "concreto", dt=-.3), 52, box=True)], name="s_ningun_autor")
X(cut(139, "brazos"), BIB, "valle21@overcast", [cosa(escudo_tierra, 960, 960, VA, 1.4, n=2, bend=.5), cosa(escudo_tierra, 420, 860, VA, 1.0, name="g2"), cosa(escudo_tierra, 1500, 860, VA, 1.0, name="g3", bend=.5)], cam=C("wide", "push"), top=[lab(960, 125, "escudos inútiles", w(139, "inútiles", dt=-.2), 66, box=True)], name="s_escudos_inutiles")
X(cut(139, "y, enseguida"), BIB, "valle21@day", [pj(K12("hel", i), x, 1030, VA, p_, "sacude21", 1.12, clavado=dict(p=(.1, .2), lado=l_)) for i, x, p_, l_ in ((0, 560, 78, -.4), (3, 1330, 100, .4))], cam=C("full", "handheld"), top=[lab(960, 125, "brazos atrapados", w(139, "atrapados", dt=-.4), 66, box=True)], gags=[snd(139, "brazos", "poste:.4", .5)], name="s_brazos_atrapados")
X(L1(139), BIB, "valle21@storm", lucha(VA, w(139, "enseguida", dt=.4), 0, a="leg54", b="hel", wa="gladius", wb="gala", xs=(520, 1400), g=(1010, 1010), step=.5), cam=C("full", "handheld"), gags=[snd(139, "enseguida", "swords:2.4", .6)], name="s_enseguida_espadas")
X(L1(140), -20, "scrib", [tbl(960, 1035, 600, .95), fc("livio", 960, 1005, 590, 86, "shrug")], cam=C("full", "push"), key="interior", name="s_cesar_no_unico")
X(cut(141, "del siglo"), -20, "scrib", [tbl(960, 1035, 600, .95), fc("livio", 960, 1005, 590, 88, "write")], cam=C("full", "push"), key="interior", tags=[("Tito Livio", "historiador romano, siglo I a. C.", wt(141, "Tito") - .1)], name="s_livio")
X(L1(141), POP, "lacio21@morning", [pj("popilio", 960, 1035, LC, 88, "point", 1.12, brow="angry", wp=None)], under=[mass("l350", 14, 1, LC, 160, 1760, 720, 726, 90, "idle", k=.95)], cam=C("full", "push"), top=[lab(400, 200, "350 a. C.", w(141, "siglo", dt=0), 84, box=True)], name="s_siglo_cuarto")
X(L1(142), POP, "lacio21@day", [pj(K12("l350", i), x, g, LC, p_, "throw", 1.12, wp="pilum", at=w(142, "lanzaron", dt=.1 * i), brow="angry") for i, x, g, p_ in ((0, 430, 1000, 78), (1, 960, 1035, 90), (2, 1490, 1000, 102))], under=[mass("l350", 13, 1, LC, 160, 1760, 760, 766, 90, "throw", k=.95, wp="pilum")], over=[salen21((390, 910, 1440), w(142, "lanzaron"), step=.1)], cam=C("full", "handheld"), gags=[snd(142, "lanzaron", "arrows:1.4", .6)], name="s_desde_mas_alto")
X(L1(143), POP, "llanura18@storm", [pj(K12("glc", i), x, g, "llanura18", p_, "recula", 1.10, brow="fear", fall_at=w(143, "cuerpos", dt=q)) for i, x, g, p_, q in ((0, 460, 1000, 78, -.4), (1, 960, 1030, 90, -.1), (2, 1460, 1000, 102, .2))], over=[lluvia21(16, a0(143, .0), w(143, "cuerpos"), (300, 1640, 900, 1040), x0=(-500, 500), y0=(-200, 60), fl=.7)], cam=C("full", "handheld"), gags=[("sfx", L0(143), "arrows:1.6", .6)], name="s_atravesaron_cuerpos")
X(cut(144, "y los volvieron"), POP, "llanura18@day", [pj(K12("glc", i), x, 1030, "llanura18", p_, "golpe21", 1.12, clavado=dict(p=(.1, .2), lado=l_), cl_at=w(144, "clavadas", dt=q), at=w(144, "clavadas", dt=q)) for i, x, p_, l_, q in ((0, 500, 80, -.4, -.3), (4, 960, 90, -.6, 0), (2, 1420, 100, .5, .3))], cam=C("full", "push"), gags=[snd(144, "clavadas", "poste:.6", .7), snd(144, "escudos", "poste:.6", .6)], name="s_quedaron_clavadas")
X(L1(144), POP, "llanura18@day", [pj(K12("glc", 1), 640, 960, "llanura18", 72, "tropieza21", 1.14, at=w(144, "arrastraban", dt=-.4), clavado=[dict(p=(.1, .3)), dict(p=(-.2, -.2), lado=.5)], brow="fear"), pj(K12("glc", 4), 1290, 1030, "llanura18", 104, "pesa21", 1.14, clavado=[dict(p=(.1, .3)), dict(p=(-.3, -.1), lado=.6)])], cam=C("full", "push"), top=[src(*LIV("7, 23"), w(144, "arrastraban", dt=0))], gags=[snd(144, "arrastraban", "poste:.6", .6)], name="s_arrastraban")
# ------------------------------------------------------------------ la tregua
hostx(L1(145), "refuse", .88, 84, mouth="smile", name="s_tregua")
X(L1(146), NOW, "estudio21", [pj("host", 420, 1035, "estudio21", 76, "point", 1.05, mouth="smile")], cam=C("wide", "push"), key="interior", top=[sub_card], gags=[snd(146, "suscríbete", "file:ting", .4)], name="s_suscribete")
X(cut(147, "no pesa"), NOW, "patio21@day", [pj("host", 960, 1035, PA, 84, "lanza21", 1.14, at=w(147, "lanzar", dt=0), mouth="smile")], cam=C("full", "push"), gags=[snd(147, "lanzar", "arrows:1", .5)], name="s_unico_pilum")
X(L1(147), NOW, "patio21@day", [pj("amigo", 960, 1035, PA, 86, "pesa21", 1.16, sh="mimbre", clavado=dict(p=(.1, .2)), mouth="smile", brow="raised")], cam=C("full", "push"), gags=[snd(147, "quitar", "chop:.5", .4)], name="s_se_puede_quitar")
hostx(L1(148), "wave", .92, 84, mouth="smirk", name="s_dejalo_clavado")
X(L1(149), NOW, "sagunto21@golden", [pj("host", 960, 1035, SG, 86, "rguard", 1.12, sh="ib1", wp=None, mouth="smile")], cam=C("full", "push"), top=[lab(960, 125, "a Hispania", w(149, "Hispania", dt=-.1), 84, box=True)], gags=[snd(149, "Hispania", "drums:1.4", .5)], name="s_a_hispania")

# ------------------------------------------------------------------ 150–169 Sagunto
X(L1(150), SAG, "sagunto21@morning", cam=C("wide", "push"), top=[carta(5, "Sagunto", a0(150, .1), None)], gags=[("sfx", L0(150) + .2, "file:ting", .3), ("sfx", L0(150), "wind:3", .35)], name="f_carta")
X(cut(151, "hacia"), SAG, ("map", "ib21"), over=[punto("ib21", -.27, 39.68, "Sagunto", w(151, "Sagunto", dt=-.1), 76), pls(*pt("ib21", -.27, 39.68), w(151, "Sagunto", dt=0))], cam=C("full", "push", None, (.62, .55)), gags=[snd(151, "Sagunto", "drums:1", .45)], name="f_mapa_sagunto")
X(L1(151), SAG, "sagunto21@day", under=[mass("pun", 18, 2, SG, 120, 1800, 760, 850, 270, "idle", k=.6, march=True, vel=10)], cam=C("wide", "push"), top=[bt(["219 a. C."], w(151, "doscientos", dt=0), 100, 150)], gags=[snd(151, "doscientos", "march:3", .4)], name="f_219")
X(L1(152), SAG, "sagunto21@golden", [pj("anibal_j", 960, 1035, SG, 86, "point", 1.12, brow="focused")], under=[mass("pun", 13, 1, SG, 160, 1760, 790, 796, 90, "idle", k=.92)], cam=C("full", "push"), tags=[("Aníbal", "general cartaginés, 28 años", wt(152, "Aníbal") - .1)], name="f_anibal")
X(L1(153), SAG, "brecha21@day", over=[humo(y=(560, 720), a=110), polvo([(960, 700, 220), (640, 690, 160), (1290, 690, 160)])], cam=C("wide", "push"), top=[lab(960, 125, "tres torres y el muro entre ellas", w(153, "torres", dt=-.1), 58, box=True), src(*LIV("21, 8"), w(153, "tramo", dt=0))], gags=[("sfx", L0(153) + .3, "rumble:3", .6), snd(153, "derribado", "poste:.7", .7)], name="f_torres_caidas")
X(L1(154), SAG, "llanura18@storm", rush("pun", 6, "llanura18", 340, 1580, 660, 1000, k=1.05, carry="charge"), over=[polvo([(500, 1010, 140), (1400, 1010, 140)])], cam=C("full", "handheld"), gags=[("sfx", L0(154) + 1.4, "crowd:2.4", .55), ("sfx", L0(154) + 1.4, "march:2.4", .5)], name="f_se_lanzan")
X(L1(155), SAG, "brecha21@day", [pj("sagunt", 960, 1030, BR, 88, "rguard", 1.10, brow="angry", mouth="shout")] + [pj(K12("sag", i), x, g, BR, p_, "guard", 1.06, brow="angry") for i, x, g, p_ in ((0, 300, 960, 78), (1, 620, 1000, 84), (3, 1300, 1000, 96), (4, 1620, 960, 102))], under=[mass("sag", 11, 1, BR, 380, 1540, 760, 766, 90, "guard", k=.98)], cam=C("full", "push"), gags=[snd(155, "cerrarla", "drums:1.4", .5), snd(155, "cuerpos", "crowd:1.4", .5)], name="f_con_sus_cuerpos")
X(L1(156), SAG, "brecha21@day", [pj("sagunt", 960, 1035, BR, 86, "arma21", 1.0, sh=None, asta="falarica")], cam=C("full", "push", "low"), gags=[snd(156, "terrible", "drums:1.4", .55)], name="f_arma_terrible")
X(L1(157), SAG, "parch", over=[PLM(900, 430, 7.4, a0(157, .02), L=96, H_=100, tow=1), lab(960, 740, "falárica", w(157, "falárica", dt=-.1), 160, RED_)], key="paper", cam=C("wide", "push"), top=[src(*LIV("21, 8"), w(157, "falárica", dt=.2))], gags=[snd(157, "falárica", "drums:1", .5)], name="f_falarica")
X(L1(158), SAG, "parch", over=[PLM(1020, 330, 7.0, -9), lab(400, 210, "pilum", a0(158, .1), 54), PLM(1020, 620, 7.0, a0(158, .5), L=96, H_=100), cota(1020, 1692, 760, "3 pies · casi 1 m", w(158, "tres", dt=-.5), 72, dy=74), lab(400, 510, "falárica", a0(158, .7), 54, RED_)], key="paper", cam=C("wide", None), gags=[snd(158, "tres", "file:pop", .35)], name="f_tres_pies")
X(L1(159), SAG, "llanura18@day", [pj(K12("pun", 1), 960, 1030, "llanura18", 86, "hurt", 1.18, brow="fear", fall_at=w(159, "cuerpo", dt=.2))], over=[lluvia21(5, a0(159, .3), w(159, "cuerpo"), (500, 1420, 960, 1050), kind="pilum", x0=(1500, 2200), y0=(-160, 60), fl=.6)], cam=C("full", "handheld"), gags=[snd(159, "atravesar", "arrows:1.4", .5), snd(159, "cuerpo", "poste:.6", .6)], name="f_atravesar_armadura")
X(L1(160), SAG, "brecha21@golden", [pj("sagunt_v", 620, 1020, BR, 78, "offer", 1.10, mouth="talk"), pj("sagunt", 1220, 1030, BR, 100, "mide21", 1.12, sh=None, asta="falarica")], cam=C("full", "push"), name="f_algo_mas")
X(cut(161, "la untaban"), SAG, "brecha21@golden", [pj("sagunt", 700, 1030, BR, 82, "unta21", 1.16, sh=None), pj(K12("sag", 2), 1300, 1020, BR, 98, "unta21", 1.12, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "estopa", w(161, "estopa", dt=-.1), 80, box=True)], name="f_estopa")
X(cut(161, "y le"), SAG, "parch", over=[PLM(900, 480, 7.4, -9, L=96, H_=100, tow=1, pez=(w(161, "untaban", dt=-.1), 1.1, 0, 1)), lab(960, 740, "pez", w(161, "pez", dt=-.1), 130)], key="paper", cam=C("wide", "push"), gags=[snd(161, "untaban", "splash:.6", .3)], name="f_pez")
X(L1(161), SAG, "brecha21@bluehour", [pj("sagunt", 960, 1030, BR, 84, "unta21", 1.20, sh=None, arde=.25)], over=[glow(560, 640, 420, 70)], cam=C("full", "push"), gags=[snd(161, "fuego", "fire:2", .6)], name="f_prenden")
X(L1(162), SAG, "sagunto21@night", over=[vuelo21([(a0(162, .05 + .35 * i), 300 + 260 * i, 420, 700 + 330 * i, 980, 1.5, "falarica") for i in range(5)], 1.5)], cam=C("full", "push"), gags=[("sfx", L0(162) + .1, "fire:3", .55), snd(162, "volar", "arrows:1.4", .5), snd(162, "avivaba", "wind:1.6", .5)], name="f_vuelan_ardiendo")
hostx(L1(163), "point", .90, 84, brow="raised", bg="sagunto21@golden", name="f_lo_interesante")
X(L1(164), SAG, "llanura18@bluehour", [pj(K12("pun", 2), 960, 1035, "llanura18", 86, "golpe21", 1.20, clavado=dict(kind="falarica", p=(.1, .2)), cl_at=w(164, "quedaba", dt=0), at=w(164, "quedaba", dt=0))], over=[], cam=C("full", "handheld"), top=[src(*LIV("21, 8"), w(164, "soldado", dt=0))], gags=[snd(164, "quedaba", "poste:.7", .8), snd(164, "escudo", "fire:2.4", .5)], name="f_en_el_escudo")
CU(L1(165), SAG, K12("pun", 2), "llanura18@bluehour", 88, "pesa21", .86, sh="mk1", brow="fear", eyes="wide", clavado=dict(kind="falarica", p=(.1, .78)), name="f_no_herido")
X(L1(166), SAG, "llanura18@bluehour", [pj(K12("pun", 2), 960, 1000, "llanura18", 88, "sacude21", 1.16, clavado=dict(kind="falarica", p=(.1, .2)), suelta_at=w(166, "soltaba", dt=.1), brow="fear", mouth="shout", eyes="wide")], cam=C("full", "handheld"), gags=[("sfx", L0(166), "fire:4", .55), snd(166, "soltaba", "poste:.6", .6, dt=.2)], name="f_suelta_aterrado")
X(L1(167), SAG, "llanura18@storm", [pj(K12("pun", 2), 960, 1025, "llanura18", 86, "recula", 1.16, sh=None, brow="fear", eyes="wide", fall_at=w(167, "golpes", dt=.2))], over=[lluvia21(9, w(167, "llegaban", dt=-.4), w(167, "golpes", dt=.1), (400, 1500, 940, 1050), kind="falarica", x0=(1400, 2300), y0=(-200, 60), fl=.7)], cam=C("full", "handheld"), gags=[snd(167, "llegaban", "arrows:1.6", .6), snd(167, "golpes", "poste:.6", .6)], name="f_siguientes_golpes")
X(L1(168), NOW, "parch", over=[PLM(960, 340, 6.4, -9), PLM(960, 600, 6.4, -9, L=96, H_=100, tow=1), lab(960, 830, "la misma trampa", w(168, "misma", dt=-.1), 92, RED_)], key="paper", cam=C("wide", None), gags=[snd(168, "misma", "drums:1", .45)], name="f_misma_trampa")
X(L1(169), NOW, "parch", over=[PLM(960, 340, 6.4, -9), PLM(960, 600, 6.4, -9, L=96, H_=100, tow=1, fuego=w(169, "ardiendo", dt=-.2)), lab(960, 830, "ardiendo", w(169, "ardiendo", dt=-.1), 110, RED_)], key="paper", cam=C("wide", "push"), gags=[snd(169, "ardiendo", "fire:1.8", .7)], name="f_ardiendo")

# ------------------------------------------------------------------ 170–197 todo de hierro
X(L1(170), -230, "meseta20@golden", [pj("ibero_s", 960, 1035, ME, 86, "arma21", 1.14, asta="soliferreum")], under=[], cam=C("full", "push"), top=[carta(6, "Todo de hierro", a0(170, .1), None)], gags=[("sfx", L0(170) + .2, "file:ting", .3)], name="h_carta")
X(L1(171), -230, "parch", over=[SLF(940, 400, 6.4, a0(171, .02)), lab(960, 680, "soliferreum", w(171, "soliferreum", dt=-.1), 130, RED_), lab(960, 840, "todo de hierro", w(171, "todo", dt=-.1), 74)], key="paper", cam=C("wide", "push"), gags=[snd(171, "soliferreum", "clash:.7", .5)], name="h_soliferreum")
hostx(L1(172), "talk", .90, 84, mouth="smile", name="h_nombre_exacto")
X(L1(173), -230, "parch", over=[PLM(1080, 330, 7.0, -9), SLF(960, 620, 7.0, -9), crossed(620, 330, 170, w(173, "mango", dt=-.2))], key="paper", cam=C("wide", None), gags=[snd(173, "mango", "poste:.5", .5)], name="h_sin_mango")
X(L1(174), -230, "fragua20", [cosa(yunque20, 1000, 1045, "fragua20", 1.05), pj("herrero_c", 950, 1000, "fragua20", 86, "forja", 1.12, per=.8)], over=[chispas(1010, 760, [a0(174, .4 + .8 * i) for i in range(4)])], key="interior", cam=C("full", "push"), top=[lab(960, 125, "una sola barra", w(174, "sola", dt=-.1), 74, box=True)], gags=[("sfx", L0(174) + .4 + .8 * i, "poste:.5", .55) for i in range(4)], name="h_barra_forjada")
X(L1(175), NOW, "tumbas21@day", [pj("arq20", 560, 960, TU, 78, "dig", 1.05), cosa(tumba21, 1010, 850, TU, .95), pj("arq20b", 1500, 960, TU, 102, "read", 1.02)], cam=C("full", "push"), gags=[snd(175, "tumbas", "chop:.7", .3)], name="h_tumbas_ibericas")
X(L1(176), NOW, "parch", over=[SLF(960, 420, 7.8, -9), cota(200, 1722, 580, "1,90 m de media", w(176, "metro", dt=-.6), 84, dy=80)], key="paper", cam=C("wide", None), gags=[snd(176, "metro", "file:pop", .35)], name="h_metro_noventa")
X(L1(177), NOW, "parch", over=[SLF(-1700, 470, 30, -9), lab(960, 740, "con barbas", w(177, "barbas", dt=-.1), 92, RED_)], key="paper", cam=C("wide", "push"), gags=[snd(177, "barbas", "file:ting", .35)], name="h_puntas_barbas")
X(cut(178, "justo"), -230, "meseta20@day", [pj("ibero_s", 960, 1035, ME, 82, "lanza21", 1.18, asta="soliferreum", at=w(178, "cerca", dt=0), brow="angry", mouth="shout")], under=[mass("ibr", 12, 1, ME, 160, 1760, 780, 786, 90, "guard", k=.95)], cam=C("full", "handheld"), gags=[snd(178, "cerca", "arrows:1", .6)], name="h_de_cerca")
X(L1(178), -230, "meseta20@day", [pj(K12("ibr", i), x, g, ME, p_, "slash", 1.12, wp="falcata", brow="angry", mouth="shout") for i, x, g, p_ in ((1, 480, 1000, 78), (0, 960, 1035, 90), (2, 1440, 1000, 102))], cam=C("full", "handheld"), gags=[snd(178, "espada", "swords:1", .55)], name="h_sacar_espada")
hostx(L1(179), "tale", .88, 84, bg="tumbas21@golden", name="h_hermoso_extrano")
X(L1(180), NOW, "parch", over=[SLF(960, 480, 7.6, -9, u=(w(180, "doblados", dt=-.2), 1.6, 0, .55)), lab(960, 850, "doblados a propósito", w(180, "propósito", dt=-.3), 80, RED_)], key="paper", cam=C("wide", None), gags=[snd(180, "doblados", "clash:.8", .5), snd(180, "propósito", "poste:.5", .5)], name="h_doblados")
X(L1(181), NOW, "parch", over=[SLF(960, 480, 9.0, -9, u=(a0(181, .1), 1.1, .55, 1)), lab(960, 850, "en forma de ocho", w(181, "ocho", dt=-.2), 86, RED_)], key="paper", cam=C("wide", None), gags=[snd(181, "ocho", "clash:.6", .5)], name="h_ocho")
X(cut(182, "el dueño"), -230, "tumbas21@sunset", [pj(K12("sag", 0), 560, 1000, TU, 76, "mourn", 1.05, wp=None, sh=None), cosa(tumba21, 960, 850, TU, .95), pj("sagunt_v", 1400, 1000, TU, 104, "mourn", 1.05)], cam=C("full", "push"), top=[lab(960, 125, "un ritual", w(182, "ritual", dt=-.1), 78, box=True)], name="h_ritual")
X(L1(182), -230, "tumbas21@bluehour", [cosa(tumba21, 960, 800, TU, 1.6)], over=[brasas18(420, 900), brasas18(1500, 900)], cam=C("full", "push"), gags=[snd(182, "muerto", "drums:1.4", .5), snd(182, "arma", "fire:2.4", .4)], name="h_murio_con_el")
X(L1(183), SIL, "matorral21@morning", [pj(K12("h200", 0), 560, 1030, MT, 60, "rguard", 1.08, wp="pilum", look=74), pj("jefe_ctb", 1330, 1030, MT, 120, "guard", 1.10, look=106)], cam=C("full", "push"), gags=[("sfx", L0(183), "wind:3", .4)], name="h_se_encontraron")
X(L1(184), SIL, "matorral21@day", cam=C("wide", "push"), top=[bt(["207 a. C."], w(184, "siete", dt=-.3), 110, 160), src(*LIV("28, 1-2"), w(184, "siete", dt=0))], gags=[snd(184, "siete", "drums:1.4", .5)], name="h_207")
X(cut(185, "se enfrenta"), SIL, "matorral21@day", [pj("silano", 960, 1035, MT, 86, "point", 1.12, wp=None, brow="focused")], under=[mass("h200", 13, 1, MT, 160, 1760, 790, 796, 90, "idle", k=.95, wp="pilum")], cam=C("full", "push"), tags=[("Marco Silano", "general romano en Hispania", wt(185, "Silano") - .1)], name="h_silano")
X(L1(185), SIL, "matorral21@day", under=[mass("ctb", 17, 2, MT, 140, 1780, 690, 790, 90, "guard", k=.95)], cam=C("wide", "push"), top=[lab(960, 125, "unos 4.000 con escudo", w(185, "miles", dt=-.1), 60, box=True)], gags=[("sfx", L0(185) + 2.5, "crowd:3", .45)], name="h_miles_celtiberos")
X(L1(186), SIL, "matorral21@day", [pj(K12("h200", i), x, g, MT, p_, "throw", 1.12, wp="pilum", at=w(186, "lanzan", dt=.1 * j), brow="angry") for j, (i, x, g, p_) in enumerate(((0, 380, 1000, 78), (1, 800, 1030, 86), (3, 1180, 1030, 94), (4, 1570, 1000, 102)))], under=[mass("h200", 13, 1, MT, 160, 1760, 780, 786, 90, "throw", k=.95, wp="pilum")], over=[salen21((340, 750, 1130, 1520), w(186, "lanzan"), step=.1)], cam=C("full", "handheld"), gags=[snd(186, "lanzan", "arrows:1.4", .6)], name="h_lanzan_pila")
CU(L1(187), SIL, "jefe_ctb", "matorral21@day", 88, "look_far", .84, wp=None, sh=None, brow="focused", name="h_que_hacen")
def filac(end, name, xs=(300, 630, 960, 1290, 1620), k=1.06, over=(), gags=(), top=(), cam="push", **kw): X(end, SIL, "matorral21@day", [pj(K12("ctb", i) if i != 2 else "jefe_ctb", x, 1030 - 20 * abs(i - 2), MT, 78 + 6 * i, "agacha21", k, wp="hasta", **kw) for i, x in enumerate(xs)], under=[mass("ctb", 14, 1, MT, 160, 1760, 790, 796, 90, "agacha21", k=.98, wp="hasta", **{q: v for q, v in kw.items() if q == "at" and not isinstance(v, Ab)})], over=list(over), top=list(top), cam=C("full", cam), gags=list(gags))if False else X(end, SIL, "matorral21@day", [pj(K12("ctb", i) if i != 2 else "jefe_ctb", x, 1030 - 20 * abs(i - 2), MT, 78 + 6 * i, "agacha21", k, wp="hasta", **kw) for i, x in enumerate(xs)] + [pj(K12("ctb", 5 + i), x, 860, MT, 82 + 4 * i, "agacha21", .98, wp="hasta", **kw) for i, x in enumerate((460, 795, 1125, 1455))], over=list(over), top=list(top), cam=C("full", cam), gags=list(gags), name=name)
filac(L1(188), "h_se_agachan", at=a0(188, .15), gags=[("sfx", L0(188) + .2, "poste:.6", .7)])
filac(L1(189), "h_toda_la_fila", at=a0(189, .25), over=[lluvia21(22, a0(189, .8), L1(189), (2200, 3400, 420, 640), kind="pilum_r", x0=(-1500, -300), y0=(330, 520), fl=.8, e=1.7)], gags=[("sfx", L0(189) + .3, "poste:.6", .7)], cam=None)
filac(L1(190), "h_pasan", at=-1, over=[lluvia21(44, a0(190, -.3), L1(190), (2200, 3400, 420, 640), kind="pilum_r", x0=(-1500, -300), y0=(330, 520), fl=.8, e=1.7)], gags=[("sfx", L0(190), "arrows:1.8", .7)], cam="handheld")
filac(L1(191), "h_saltan_y_lanzan", at=-1, arriba=w(191, "salto", dt=-.5), lanza=w(191, "lanzan", dt=.1), gags=[snd(191, "salto", "crowd:1.6", .6), snd(191, "lanzan", "arrows:1.2", .6)], cam="handheld")
X(L1(192), SIL, "matorral21@day", [pj(K12("h200", i), x, 1035, MT, 86 + i, "rguard", 1.18, wp="hispana", brow="angry", clavado=dict(kind="jab21", p=(.1 * (i % 3) - .1, .2), lado=-.4 + .3 * (i % 3), cae=24), cl_at=w(192, "escudos", dt=.12 * i)) for i, x in enumerate((230, 470, 715, 960, 1205, 1450, 1690))], under=[mass("h200", 14, 1, MT, 120, 1800, 880, 886, 90, "rguard", k=1.02)], cam=C("full", "handheld"), gags=[snd(192, "escudos", "poste:.6", .7), snd(192, "juntos", "poste:.6", .6), snd(192, "sobre", "clash:.8", .5)], name="h_escudos_juntos")
X(L1(193), SIL, "matorral21@day", lucha(MT, w(193, "encuentran", dt=0), 0, a="h200", b="ctb", wa="hispana", wb="hispana", step=.5), over=[polvo([(500, 1010, 120), (1400, 1010, 120)])], cam=C("full", "handheld"), gags=[("sfx", L0(193) + .8, "swords:3.4", .6)], name="h_pie_contra_pie")
X(L1(194), SIL, "matorral21@sunset", [pj("silano", 960, 1035, MT, 88, "proud", 1.12)], under=[mass("h200", 13, 2, MT, 160, 1760, 720, 790, 90, "cheer", k=.95, wp=None)], cam=C("full", "push"), gags=[snd(194, "Roma", "tuba:1.4", .5)], name="h_gano_roma")
hostx(L1(195), "point", .88, 84, name="h_nos_ensena")
X(L1(196), BIB, "valle21@day", [pj("helv", 960, 1035, VA, 94, "tira21", 1.20, at=-1, **CLA)], over=[crossed(960, 620, 260, w(196, "arrancarlo", dt=0))], cam=C("full", None), gags=[snd(196, "arrancarlo", "poste:.6", .6)], name="h_no_arrancarlo")
filac(L1(197), "h_que_no_se_clave", at=a0(197, .3), over=[lluvia21(22, a0(197, .6), a0(197, 2.4), (2200, 3400, 420, 640), kind="pilum_r", x0=(-1500, -300), y0=(330, 520), fl=.8, e=1.7)], top=[lab(960, 125, "que no llegue a clavarse", w(197, "clavarse", dt=-.6), 64, box=True)], gags=[("sfx", L0(197) + .7, "arrows:1.6", .5)])


# ------------------------------------------------------------------ 198–222 Pulón y Voreno
X(L1(198), NER, "cerco21@morning", under=[mass("leg54c", 13, 2, CE, 200, 1720, 760, 840, 90, "frio", k=.92, sh=None, wp=None)], over=[nieve21(80)], cam=C("wide", "push"), top=[carta(7, "Pulón y Voreno", a0(198, .1), None)], gags=[("sfx", L0(198) + .2, "file:ting", .3), ("sfx", L0(198), "wind:4", .4)], name="v_carta")
CU(L1(199), NER, K12("leg54", 1), "cerco21@overcast", 88, "talk", .86, sh=None, wp=None, over=[nieve21(50)], name="v_de_sobra")
X(cut(200, "una legión"), NER, ("map", "gal21"), over=[punto("gal21", 4.04, 46.92, "Bibracte, 58 a. C.", w(200, "Bibracte", dt=-.1), 50, dy=56), punto("gal21", 4.2, 50.35, "54 a. C.", w(200, "invierno", dt=0), 70)], cam=C("full", "push", None, (.5, .36)), gags=[snd(200, "invierno", "wind:2", .4)], name="v_invierno_54")
X(cut(200, "por los"), NER, "cerco21@overcast", [pj("qcicero", 960, 1035, CE, 88, "look_far", 1.10)] + [pj(K12("leg54c", i), x, 960, CE, p_, "frio", 1.02, sh=None, wp=None) for i, x, p_ in ((0, 480, 76), (2, 1440, 104))], over=[nieve21(80)], cam=C("full", "push"), top=[src(*BG_("5, 44"), w(200, "cercada", dt=0))], name="v_cercada")
X(L1(200), NER, "fuera21@overcast", under=[mass("ner", 18, 3, FU, 120, 1800, 640, 800, 90, "shout", k=.92)], over=[nieve21(90)], cam=C("wide", "push"), top=[lab(960, 125, "los nervios", w(200, "nervios", dt=-.1), 78, box=True)], gags=[snd(200, "nervios", "crowd:3", .55)], name="v_los_nervios")
X(L1(201), NER, "cerco21@day", [pj("pulon", 640, 1035, CE, 76, "proud", 1.12, wp=None, sh=None, look=80, brow="angry"), pj("voreno", 1280, 1035, CE, 104, "proud", 1.12, wp=None, sh=None, look=100, brow="angry")], over=[nieve21(50)], cam=C("full", "push"), top=[lab(470, 150, "Tito Pulón", w(201, "Tito", dt=-.1), 62, box=True), lab(1440, 150, "Lucio Voreno", w(201, "Lucio", dt=-.1), 62, box=True)], gags=[snd(201, "soportarse", "drums:1", .45)], name="v_dos_centuriones")
X(L1(202), NER, "cerco21@day", [pj("pulon", 700, 1030, CE, 66, "point", 1.10, wp=None, sh=None, look=76, mouth="talk"), pj("voreno", 1240, 1030, CE, 114, "refuse", 1.10, wp=None, sh=None, look=104)], over=[nieve21(50)], cam=C("full", "push"), name="v_compitiendo")
X(L1(203), NER, "cerco21@overcast", [pj("pulon", 860, 1035, CE, 82, "exige", 1.14, wp=None, sh=None, mouth="shout"), pj("voreno", 1420, 1000, CE, 108, "guard", 1.06, wp="gladius")], under=[mass("leg54c", 11, 1, CE, 200, 1720, 780, 786, 90, "rguard", k=.95, wp="gladius")], over=[nieve21(80)], cam=C("full", "handheld"), gags=[("sfx", L0(203), "crowd:2.4", .5), snd(203, "reta", "drums:1", .5)], name="v_reto")
two(L1(204), NER, "cerco21@overcast", ("pulon", "talk", dict(sh=None, wp=None, mouth="shout", brow="angry")), ("voreno", "escucha", dict(sh=None, wp=None, brow="raised")), name="v_a_que_espera")
X(L1(205), NER, "fuera21@overcast", [pj("pulon", 960, 1030, FU, 90, "idle", 1.14, wp="pilum", route=[(960, 640), (950, 1010)], run=True, hz=_hz(FU))], over=[nieve21(90)], cam=C("full", "handheld"), gags=[("sfx", L0(205), "march:3", .5), snd(205, "enemigos", "crowd:1.8", .6)], name="v_sale_solo")
X(cut(206, "y derriba"), NER, "fuera21@overcast", [pj("pulon", 960, 1035, FU, 82, "throw", 1.20, wp="pilum", at=w(206, "pilum", dt=0), brow="angry")], over=[nieve21(80)], cam=C("full", "handheld"), gags=[snd(206, "pilum", "arrows:1", .6)], name="v_lanza_pilum")
X(L1(206), NER, "fuera21@storm", [pj(K12("ner", 0), 960, 1030, FU, 88, "recula", 1.14, brow="fear", fall_at=w(206, "derriba", dt=.2))], under=[mass("ner", 13, 1, FU, 160, 1760, 780, 786, 90, "guard", k=.98)], cam=C("full", "handheld"), gags=[snd(206, "derriba", "poste:.6", .7)], name="v_derriba")
X(L1(207), NER, "fuera21@overcast", [pj(K12("ner", i), x, g, FU, p_, "lanza21", 1.12, asta="jab21", at=w(207, "inmediata", dt=-.2 + .1 * j), brow="angry", mouth="shout") for j, (i, x, g, p_) in enumerate(((1, 460, 1000, 78), (0, 960, 1035, 90), (4, 1460, 1000, 102)))], over=[nieve21(80)], cam=C("full", "handheld"), gags=[snd(207, "inmediata", "arrows:1.4", .6), ("sfx", L0(207), "crowd:1.6", .5)], name="v_respuesta")
X(L1(208), NER, "fuera21@overcast", [pj("pulon", 960, 1035, FU, 84, "golpe21", 1.24, wp=None, clavado=dict(kind="jab21", p=(.1, -.05), cae=26), cl_at=w(208, "atraviesa", dt=0), at=w(208, "atraviesa", dt=0))], over=[nieve21(80)], cam=C("full", "handheld"), top=[src(*BG_("5, 44"), w(208, "cinturón", dt=0))], gags=[snd(208, "atraviesa", "poste:.7", .9), snd(208, "cinturón", "clash:.6", .5)], name="v_atraviesa_escudo")
X(L1(209), NER, "fuera21@overcast", [pj("pulon", 960, 1035, FU, 60, "hurt", 1.30, wp=None, look=74, sh=None)], over=[ring(850, 740, 150, 170, w(209, "vaina", dt=-.1)), nieve21(60)], cam=C("full", "push"), gags=[snd(209, "tuerce", "clash:.6", .5)], name="v_tuerce_vaina")
X(L1(210), NER, "fuera21@overcast", [pj("pulon", 960, 1035, FU, 78, "busca21", 1.28, wp=None, clavado=dict(kind="jab21", p=(.1, 0), cae=26))], over=[nieve21(80)], cam=C("full", "push"), gags=[snd(210, "busca", "poste:.3", .35), snd(210, "encuentra", "drums:1.2", .55)], name="v_no_la_encuentra")
X(L1(211), NER, "parch", over=[escudo2(960, 480, 310, a0(211, .0), (166, 44, 40), GOLD), lambda pen, t, D: (pen.line([(1010, 440), (1620, 700)], OUT, 26), pen.line([(1010, 440), (1620, 700)], (186, 142, 92), 16), [pen.line([(1010, 440), (1010 + a, 440 + b)], OUT, 6) for a, b in ((-44, -26), (-30, 40), (20, -46), (6, 50))]) if t > .3 else None, lab(960, 880, "el escudo, clavado", w(211, "clavado", dt=-.1), 72, RED_)], key="paper", cam=C("wide", None), gags=[("sfx", L0(211) + .3, "poste:.6", .7)], name="v_escudo_clavado")
X(L1(212), NER, "parch", over=[esp(560, 440, 13, "hispana", a0(212, .0)), crossed(900, 440, 240, w(212, "fuera", dt=0)), lab(960, 800, "la espada, fuera de su alcance", w(212, "alcance", dt=-.2), 68, RED_)], key="paper", cam=C("wide", None), gags=[snd(212, "fuera", "poste:.5", .5)], name="v_espada_fuera")
X(L1(213), NER, "fuera21@storm", [pj("pulon", 960, 960, FU, 88, "busca21", 1.06, wp=None, clavado=dict(kind="jab21", p=(.1, 0), cae=26))] + [pj(K12("ner", i), x, g, FU, p_, "guard", 1.10, brow="angry", look=l_) for i, x, g, p_, l_ in ((0, 380, 1010, 40, 60), (2, 1540, 1010, 140, 120), (3, 620, 860, 60, 76), (4, 1300, 860, 120, 104))], cam=C("full", "push"), gags=[("sfx", L0(213), "crowd:2.2", .6)], name="v_rodeandolo")
X(L1(214), NER, "parch", over=[lab(560, 180, "el galo, 58 a. C.", a0(214, .1), 58), lab(1360, 180, "el romano, 54 a. C.", w(214, "romano", dt=-.4), 58, RED_)], acts=[fc("helv", 560, 980, 720, 84, "tira21", at=-1, clavado=dict(p=(.12, .22))), fc("pulon", 1360, 980, 720, 96, "busca21", wp=None, clavado=dict(kind="jab21", p=(.1, 0), cae=26))], key="paper", cam=C("wide", None), name="v_esta_vez_romano")
hostx(L1(215), "think", .94, 84, brow="raised", name="v_que_lo_salva")
X(cut(216, "que ha salido"), NER, "cerco21@overcast", [pj("voreno", 960, 1035, CE, 88, "shout", 1.18, wp="gladius", brow="angry", mouth="shout")], over=[nieve21(60)], cam=C("full", "push"), gags=[snd(216, "Voreno", "drums:1.2", .55)], name="v_voreno")
X(L1(216), NER, "fuera21@storm", [pj("pulon", 560, 990, FU, 70, "busca21", 1.06, wp=None, look=80, clavado=dict(kind="jab21", p=(.1, 0), cae=26)), pj("voreno", 1020, 1035, FU, 64, "rstab", 1.16, wp="gladius", look=76, brow="angry"), pj(K12("ner", 0), 1560, 1020, FU, 122, "slash", 1.12, wp="spatha", look=106, brow="angry")], cam=C("full", "handheld"), gags=[snd(216, "mete", "swords:2", .6)], name="v_se_mete_en_medio")
X(L1(217), NER, "fuera21@storm", [pj("voreno", 960, 1000, FU, 88, "rstab", 1.12, wp="gladius", brow="angry")] + [pj(K12("ner", i), x, 1025, FU, p_, "slash", 1.10, wp="spatha", brow="angry", mouth="shout", look=l_) for i, x, p_, l_ in ((1, 420, 46, 64), (2, 1500, 134, 116))], cam=C("full", "handheld"), gags=[("sfx", L0(217), "swords:2", .6)], name="v_contra_voreno")
X(L1(218), NER, "fuera21@storm", [pj("voreno", 960, 1000, FU, 80, "tropieza21", 1.20, wp="gladius", at=w(218, "tropieza", dt=0))], cam=C("full", "handheld"), gags=[snd(218, "tropieza", "poste:.5", .5), snd(218, "cae", "drums:1.2", .6)], name="v_tropieza_y_cae")
X(L1(219), NER, "fuera21@overcast", [pj("voreno", 560, 960, FU, 78, "tropieza21", 1.10, wp="gladius", at=-1, arriba=w(219, "rescatarlo", dt=-.2)), pj("pulon", 1080, 1030, FU, 70, "rstab", 1.16, wp="gladius", look=78, brow="angry", mouth="shout"), pj(K12("ner", 5), 1590, 1010, FU, 122, "recula", 1.10, look=108, brow="fear", fall_at=w(219, "rescatarlo", dt=.4))], cam=C("full", "handheld"), gags=[snd(219, "corre", "march:1.2", .5), snd(219, "rescatarlo", "swords:1.4", .6)], name="v_pulon_rescata")
X(L1(220), NER, "cerco21@golden", [pj("pulon", 760, 1035, CE, 82, "comrade", 1.12, wp=None, sh=None, sd=1, dirt=True), pj("voreno", 1130, 1035, CE, 98, "comrade", 1.12, wp=None, sh=None, sd=-1, dirt=True)], under=[mass("leg54c", 13, 2, CE, 180, 1740, 740, 810, 90, "cheer", k=.95, sh=None, wp=None)], over=[nieve21(40)], cam=C("full", "push"), gags=[snd(220, "aplausos", "crowd:2.4", .6)], name="v_vuelven_vivos")
X(L1(221), -50, "tienda_rom", [tbl(960, 1035, 620, .95), fc("cesar_g", 960, 1005, 620, 88, "write")], key="interior", cam=C("full", "push"), top=[lab(960, 125, "¿cuál era más valiente?", w(221, "valiente", dt=-.4), 64, box=True), src(*BG_("5, 44"), w(221, "decidir", dt=0))], name="v_cual_mas_valiente")
X(cut(222, "que alguien"), NER, "fuera21@bluehour", [pj("pulon", 960, 1035, FU, 86, "pesa21", 1.18, wp=None, clavado=dict(kind="jab21", p=(.1, .1), cae=26))], over=[nieve21(70)], cam=C("full", "push"), top=[lab(960, 125, "una esperanza", w(222, "esperanza", dt=-.1), 74, box=True)], name="v_una_esperanza")
X(L1(222), NER, "fuera21@golden", [pj("pulon", 700, 1030, FU, 82, "pesa21", 1.12, wp=None, clavado=dict(kind="jab21", p=(.1, .1), cae=26)), pj("voreno", 1200, 1035, FU, 84, "rguard", 1.16, wp="gladius", look=84)], over=[nieve21(50)], cam=C("full", "push"), top=[lab(960, 125, "unos segundos", w(222, "segundos", dt=-.1), 82, RED_, box=True)], gags=[snd(222, "segundos", "file:ting", .4)], name="v_regalar_segundos")

# ------------------------------------------------------------------ 223–261 ¿se doblaba?
X(L1(223), NOW, "estudio21", [pj("host", 960, 1035, "estudio21", 88, "refuse", 1.08)], key="interior", cam=C("full", "push"), top=[carta(8, "¿Se doblaba?", a0(223, .1), None)], gags=[("sfx", L0(223) + .2, "file:ting", .3)], name="d_carta")
X(cut(224, "para que"), VER, "fragua20", [cosa(yunque20, 1000, 1045, "fragua20", 1.05), pj("carpint", 950, 1000, "fragua20", 86, "forja", 1.12)], key="interior", cam=C("full", "push"), top=[lab(960, 125, "¿hierro blando, a propósito?", w(224, "blando", dt=-.1), 60, box=True)], gags=[snd(224, "fabricaban", "poste:.5", .5), snd(224, "blando", "poste:.5", .5), snd(224, "propósito", "poste:.5", .5)], name="d_hierro_blando")
X(L1(224), NOW, "parch", over=[lambda pen, t, D: P21.tabla2(pen, 1500, 200, 800, 30, 460, 24), PLM(1000, 460, 7.0, -9, bend=(w(224, "doblara", dt=-.1), .4, 0, 1.4)), lab(780, 760, "¿para que se doblara?", w(224, "doblara", dt=0), 74)], key="paper", cam=C("wide", None), gags=[snd(224, "doblara", "clash:.6", .5)], name="d_para_doblarse")
X(L1(225), BIB, "valle21@overcast", [pj("helv", 960, 1035, VA, 94, "tira21", 1.18, at=-1, clavado=dict(p=(.12, .22), bend=1.0))], cam=C("full", "push"), top=[lab(960, 125, "ni sacarlo ni devolverlo", w(225, "sacarlo", dt=-.1), 62, box=True)], name="d_ni_devolverlo")
X(L1(226), -50, "tienda_rom", [pj("cesar_g", 960, 1000, "tienda_rom", 88, "talk", 1.14)], key="interior", cam=C("full", "push"), name="d_base_antigua")
X(L1(227), NOW, "parch", over=[PLM(1130, 440, 7.2, -9, bend=1.3), lab(960, 720, "César: «el hierro, doblado»", w(227, "hierro", dt=-.1), 72, RED_)], key="paper", cam=C("wide", "push"), top=[src(*BG_("1, 25"), w(227, "doblado", dt=0))], name="d_cesar_dice")
X(cut(228, "hizo un"), 100, "scrib", [tbl(960, 1035, 600, .95), fc("plutarco", 960, 1005, 590, 86, "write")], cam=C("full", "push"), key="interior", tags=[("Plutarco", "biógrafo griego, siglos I-II d. C.", wt(228, "Plutarco") - .1)], name="d_plutarco")
X(cut(228, "la de Vercelas"), VER, "camp18@morning", [pj("mario", 960, 1040, "camp18", 88, "point", 1.32, brow="angry")], under=[mass("c101", 12, 1, "camp18", 200, 1720, 780, 786, 90, "idle", k=.98)], cam=C("full", "push"), tags=[("Cayo Mario", "general y cónsul", a0(228, 3.4) if False else wt(228, "cambio") - .1)], name="d_mario")
X(L1(228), VER, "vercelas21@day", under=[mass("c101", 18, 3, VC, 120, 1800, 640, 790, 90, "idle", k=.92)], over=[polvo([(420, 960, 120), (1500, 960, 120)])], cam=C("wide", "push"), top=[bt(["Vercelas", "101 a. C."], w(228, "Vercelas", dt=0), 90, 170)], gags=[snd(228, "Vercelas", "tuba:1.4", .45)], name="d_vercelas")
X(L1(229), VER, "parch", over=[clav21(1080, 470, 20, a0(229, .02)), ring(980, 470, 70, 80, w(229, "dos", dt=-.1), AZ), ring(820, 470, 70, 80, w(229, "clavos", dt=0), AZ), lab(960, 760, "dos clavos de metal", w(229, "clavos", dt=-.1), 78, AZ)], key="paper", cam=C("wide", None), top=[src(*PLU, w(229, "metal", dt=0))], gags=[snd(229, "dos", "clash:.4", .4), snd(229, "clavos", "clash:.4", .4)], name="d_dos_clavos")
X(L1(230), VER, "parch", over=[clav21(1080, 470, 20, -9, cambia=w(230, "clavija", dt=-.1)), lab(960, 760, "una clavija de madera", w(230, "clavija", dt=-.1), 78, RED_)], key="paper", cam=C("wide", None), gags=[snd(230, "clavija", "poste:.4", .5)], name="d_clavija")
X(cut(231, "arrastrándose"), VER, "parch", over=[clav21(1080, 330, 13, -9, cambia=-8, salta=w(231, "saltaba", dt=-.05), a2=74)], key="paper", cam=C("wide", None), gags=[snd(231, "saltaba", "poste:.6", .8)], name="d_salta")
X(L1(231), VER, "vercelas21@golden", [pj(K12("hel", 4) if False else K12("gal", 1), 960, 1030, VC, 88, "pesa21", 1.18, sh="g1", clavado=dict(p=(.1, .2), cae=62, osc=2.2))], cam=C("full", "push"), top=[], gags=[snd(231, "arrastrándose", "poste:.4", .5), snd(231, "suelo", "poste:.4", .5)], name="d_arrastrandose")
hostx(L1(232), "point", .90, 84, mouth="smirk", name="d_muy_astuta")
CU(L1(233), 100, "plutarco", "scrib", 88, "point", .88, key="interior", brow="raised", name="d_mira_plutarco")
X(L1(234), VER, "parch", over=[clav21(1080, 400, 20, -9, cambia=-8), ring(980, 400, 90, 100, w(234, "rompía", dt=-.1)), lab(960, 720, "se rompía la clavija", w(234, "clavija", dt=-.2), 78, RED_)], key="paper", cam=C("wide", "push"), gags=[snd(234, "rompía", "poste:.5", .6)], name="d_rompia_clavija")
X(L1(235), VER, "parch", over=[PLM(1140, 420, 7.8, -9, bend=1.3), crossed(1610, 440, 170, w(235, "hierro", dt=-.1)), lab(960, 720, "no el hierro", w(235, "hierro", dt=-.1), 84)], key="paper", cam=C("wide", None), gags=[snd(235, "hierro", "poste:.5", .6)], name="d_no_el_hierro")
hostx(L1(236), "shrug", .92, 84, name="d_otro_problema")
X(cut(237, "los arqueólogos"), -134, "numancia20@day", [pj(K12("r133", 1), 620, 1030, NU, 78, "arma21", 1.05, sh=None, wp=None), pj(K12("r133", 3), 1300, 1030, NU, 102, "arma21", 1.05, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "frente a Numancia", w(237, "Numancia", dt=-.1), 70, box=True)], name="d_frente_numancia")
X(L1(237), NOW, "excava21@day", [pj("arq20", 700, 940, EX, 78, "dig", 1.02), pj("arq20b", 1240, 940, EX, 102, "mide21", 1.02), Prop3(960, 900, H12(EX, 900, 1.0), lambda rig, t: gym21.asta(rig, V3(-.5, .03, .1), V3(1, .02, .3), "pilum", t))], cam=C("full", "push"), gags=[("sfx", L0(237) + 4.6, "chop:.7", .35)], name="d_excavacion")
X(L1(238), NOW, "parch", over=[clav21(1080, 470, 20, a0(238, .02)), ring(980, 470, 70, 80, w(238, "dos", dt=-.1)), ring(820, 470, 70, 80, w(238, "remaches", dt=0)), lab(960, 760, "dos remaches macizos", w(238, "macizo", dt=-.3), 78, RED_)], key="paper", cam=C("wide", None), gags=[snd(238, "dos", "clash:.4", .4), snd(238, "remaches", "clash:.4", .4)], name="d_dos_remaches")
X(L1(239), NOW, "parch", over=[clav21(1080, 470, 20, -9), lab(960, 760, "los dos de hierro", a0(239, .1), 92, RED_)], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(239) + .2, "clash:.6", .5)], name="d_los_dos_hierro")
CU(L1(240), VER, "mario", "camp18@overcast", 88, "shrug", .88, name="d_no_fue_norma")
hostx(L1(241), "shrug", 1.0, 84, brow="raised", name="d_se_doblaba_o_no")
X(cut(242, "que es"), NOW, "parch", over=[papel(560, 470, ["Mike Bishop", "investigador"], a0(242, .05), 330, -.04, size=54), papel(1370, 560, ["David Sim", "herrero"], w(242, "David", dt=-.1), 330, .04, size=54), fle(900, 500, 1030, 530, w(242, "llamó", dt=0))], key="paper", cam=C("wide", None), gags=[("sfx", L0(242) + .1, "file:pop", .3), snd(242, "David", "file:pop", .3)], name="d_bishop_y_sim")
X(L1(242), NOW, "fragua21", [cosa(yunque20, 1010, 1045, "fragua21", 1.05), pj("herrero_x", 950, 1000, "fragua21", 86, "forja", 1.12)], key="interior", cam=C("full", "push"), gags=[snd(242, "herrero", "poste:.5", .55), snd(242, "metal", "poste:.5", .55)], name="d_herrero")
X(cut(243, "y las"), NOW, "fragua21", [pj("tester_b", 1220, 1000, "fragua21", 100, "mide21", 1.08), cosa(lanzas_haz, 640, 1000, "fragua21", 1.0, kinds=("pilum",) * 5)], key="interior", cam=C("full", "push"), top=[lab(960, 125, "réplicas", w(243, "réplicas", dt=-.1), 74, box=True)], name="d_replicas")
X(L1(243), NOW, "patio21@day", [pj("tester", 520, 1020, PA, 44, "lanza21", 1.08, at=.45, look=62), Prop3(1420, 980, H12(PA, 980, 1.15), lambda rig, t: blanco21(rig, t, hits=[(.85, .1, .2)]))], over=[vuelo21([(.47, 700, 600, 1370, 640, .36, "pilum")])] if False else [], cam=C("full", "push"), gags=[("sfx", L0(243) + 1.3 + .85, "poste:.7", .8)], name="d_pruebas")
X(L1(244), NOW, "patio21@day", [Prop3(960, 1010, H12(PA, 1010, 1.5), lambda rig, t: blanco21(rig, t, hits=[(-1, .1, .2), (.5, -.3, -.2)]))], cam=C("full", "push"), top=[lab(960, 125, "no se doblaban", w(244, "doblaban", dt=-.2), 80, RED_, box=True)], gags=[("sfx", L0(244) + .5, "poste:.7", .8)], name="d_no_se_doblaban")
X(L1(245), NOW, "patio21@day", [Prop3(1330, 1000, H12(PA, 1000, 1.2), lambda rig, t: blanco21(rig, t, hits=[(-1, .1, .2)])), pj("tester_b", 1700, 980, PA, 108, "mira", 1.0)], over=[vuelo21([(w(245, "tierra", dt=-.7), -200, 260, 640, 960, .6, "pilum")], 1.7), lab(1330, 330, "en el escudo", w(245, "escudo", dt=-.2), 52, box=True), lab(560, 480, "en la tierra", w(245, "tierra", dt=-.1), 52, box=True)], cam=C("full", None), gags=[snd(245, "tierra", "poste:.6", .7)], name="d_escudo_y_tierra")
hostx(L1(246), "point", .96, 84, brow="raised", name="d_sabes_cuando")
X(L1(247), NOW, "patio21@day", [pj("tester", 960, 1035, PA, 88, "tira21", 1.06, sh="s54", wp=None, at=a0(247, .1), clavado=dict(p=(.12, .22), bend=1.0), cl_bend=w(247, "sacarlas", dt=0))], cam=C("full", "push"), top=[lab(960, 125, "al sacarlas", w(247, "sacarlas", dt=-.1), 84, RED_, box=True)], gags=[snd(247, "sacarlas", "chop:.6", .5)], name="d_al_sacarlas")
X(cut(248, "el hierro"), NOW, "patio21@day", [pj("tester", 960, 1035, PA, 76, "sacude21", 1.10, sh="s54", wp=None, clavado=dict(p=(.12, .22), bend=.5))], cam=C("full", "handheld"), gags=[("sfx", L0(248) + .3, "poste:.4", .5), ("sfx", L0(248) + 1.2, "chop:.5", .4)], name="d_sacudir_tirar")
X(L1(248), NOW, "parch", over=[PLM(-1740, 460, 44, -9, quiebre=.86, bend=(w(248, "cedía", dt=-.1), .8, 0, .75)), fle(930, 740, 930, 560, w(248, "debajo", dt=-.1)), lab(620, 850, "cede justo bajo la punta", w(248, "debajo", dt=-.2), 74, RED_)], key="paper", cam=C("wide", None), gags=[snd(248, "cedía", "clash:.7", .5)], name="d_cede")
def parte21(at):
    def f(pen, t, D):
        s = max(0.0, t - lo(at)); P21.pilum2(pen, -1740, 460, 44, 0, bend=.75 if s <= 0 else 0, quiebre=.86, iron=1 if s <= 0 else .86, punta=1 if s <= 0 else 0)
        if s > 0: T_ = P21._T(1100 + 160 * s, 500 + 520 * s * s + 40, 44, 50 + 160 * s); pen.poly([T_(0, -.55), T_(9, -.55), T_(9, .55), T_(0, .55)], fill=(140, 144, 154), outline=OUT, w=8); P21.punta2(pen, T_, 9, 0, 0, 1, 8)
    return f
X(L1(249), NOW, "parch", over=[parte21(w(249, "romperse", dt=-.05)), lab(480, 720, "y al final se rompe", w(249, "romperse", dt=-.2), 78, RED_)], key="paper", cam=C("wide", None), gags=[snd(249, "romperse", "clash:.8", .7)], name="d_se_rompe")
hostx(L1(250), "think", .90, 84, name="d_piensa")
X(L1(251), NOW, "parch", over=[cover(960, 520, ["La guerra", "de las Galias"], "Julio César", "1, 25", a0(251, .0), -.03, 1.05)], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(251) + .1, "file:pop", .3)], name="d_vuelve_a_leer")
X(L1(252), BIB, "valle21@day", [pj("helv", 660, 1030, VA, 82, "sacude21", 1.14, clavado=dict(p=(.12, .22), bend=1.0)), pj(K12("hel", 3), 1270, 1030, VA, 100, "sacude21", 1.12, clavado=dict(p=(.1, .2), bend=1.0, lado=.4))], cam=C("full", "handheld"), gags=[("sfx", L0(252) + .4, "poste:.4", .5), ("sfx", L0(252) + 1.4, "poste:.4", .5)], name="d_sacudian")
X(L1(253), BIB, "valle21@day", [pj("helv", 960, 1035, VA, 86, "golpe21", 1.22, clavado=dict(p=(.12, .22)), cl_at=.7, at=.7)], cam=C("full", "push"), top=[lab(960, 125, "¿recto al principio?", w(253, "principio", dt=-.4), 66, box=True)], gags=[("sfx", L0(253) + .7, "poste:.7", .7)], name="d_no_desde_principio")
X(L1(254), BIB, "valle21@day", [pj("helv", 960, 1035, VA, 96, "tira21", 1.24, at=-1, clavado=dict(p=(.12, .22), bend=1.1), cl_bend=w(254, "tirar", dt=0))], cam=C("full", "push"), top=[lab(960, 125, "lo torcían ellos", w(254, "torciendo", dt=-.4), 74, RED_, box=True)], gags=[snd(254, "tirar", "chop:.6", .5), snd(254, "torciendo", "clash:.5", .4)], name="d_lo_torcian")
hostx(L1(255), "refuse", .88, 84, name="d_interpretacion")
X(L1(256), NOW, "univ19", [pj("inv20", 700, 1000, "univ19", 78, "tale", 1.10, mouth="talk"), pj("arq20", 1250, 1000, "univ19", 102, "think", 1.06)], key="interior", cam=C("full", "push"), top=[lab(960, 120, "lo que pudo pasar ≠ lo que pasó", w(256, "pudo", dt=-.1), 56, box=True)], name="d_pudo_pasar")
X(L1(257), NOW, "parch", over=[papel(960, 500, ["Mike Bishop", "lo reconoce"], a0(257, .05), 420, -.03, size=66)], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(257) + .1, "file:pop", .3)], name="d_bishop_reconoce")
X(L1(258), BIB, "valle21@storm", [pj("helv", 960, 1035, VA, 92, "tira21", 1.26, at=-1, per=.7, brow="fear", clavado=dict(p=(.12, .22), bend=1.1), cl_bend=w(258, "luchabas", dt=0))], cam=C("full", "push"), top=[lab(960, 125, "cuanto más luchabas, más atrapado", w(258, "atrapado", dt=-.4), 56, RED_, box=True)], gags=[snd(258, "luchabas", "chop:.6", .5), snd(258, "atrapado", "drums:1.6", .55)], name="d_mas_atrapado")
hostx(L1(259), "talk", .88, 84, brow="raised", name="d_mas_lejos")
X(L1(260), NOW, "parch", over=[hombre21(1500), corte21([(a0(260, .1), -20), (w(260, "atravesarlos", dt=0), 8), (w(260, "hombre", dt=0), 43.5)]), lab(500, 800, "atravesar y alcanzar", w(260, "alcanzar", dt=-.1), 68, RED_)], key="paper", cam=C("wide", None), gags=[snd(260, "atravesarlos", "poste:.7", .8), snd(260, "hombre", "poste:.5", .6)], name="d_para_atravesar")
CU(L1(261), BIB, "cesar_g", "ladera21@golden", 88, "talk", .86, brow="raised", over=[lab(960, 140, "lo contó porque era raro", w(261, "raro", dt=-.4), 60, box=True)], name="d_porque_era_raro")

# ------------------------------------------------------------------ 262–293 los segundos robados
X(L1(262), NOW, "estudio21", [pj("host", 960, 1035, "estudio21", 88, "point", 1.08)], key="interior", cam=C("full", "push"), top=[carta(9, "Los segundos robados", a0(262, .02), None)], gags=[("sfx", L0(262) + .1, "file:ting", .3)], name="z_ultima_pregunta")
X(L1(263), BIB, "valle21@day", [pj("helv_s", 960, 1035, VA, 84, "mide21", 1.18, brow="raised")], cam=C("full", "push"), top=[lab(960, 125, "¿devolverlo?", w(263, "devolverlo", dt=-.2), 78, box=True)], name="z_devolverlo")
X(L1(264), BIB, "valle21@storm", lucha(VA, a0(264, 9), 2, a="leg54", b="hel", wa="gladius", wb="gala", xs=(520, 1400), g=(1010, 1010), cae=False), under=[mass("leg54", 12, 1, VA, 160, 1760, 780, 786, 90, "rguard", k=.95, wp="gladius")], cam=C("full", "handheld"), gags=[("sfx", L0(264), "swords:2.2", .55)], name="z_en_medio_carga")
X(L1(265), BIB, "valle21@sunset", [pj(K12("leg54", 1), 960, 1000, VA, 86, "recoge20", 1.10, sh=None, wp=None, at=9) if False else pj(K12("leg54", 1), 960, 1030, VA, 86, "mide21", 1.14, sh=None, wp=None)], cam=C("full", "push"), name="z_despues_si")
X(L1(266), BIB, "valle21@sunset", [pj(K12("leg54t", i), x, g, VA, p_, "mide21" if i != 1 else "arma21", 1.08) for i, x, g, p_ in ((0, 480, 980, 76), (1, 960, 1030, 90), (2, 1440, 980, 104))] + [cosa(escudo_tierra, 260, 900, VA, 1.0), cosa(escudo_tierra, 1680, 900, VA, 1.0, name="g2")], cam=C("full", "push"), name="z_se_aprovechaban")
X(cut(267, "salvo"), -216, "camp18@golden", [pj("curioso", 960, 1040, "camp18", 88, "jura", 1.34, sh=None, wp=None)], under=[mass("x225", 12, 2, "camp18", 220, 1700, 760, 840, 90, "jura", k=.98, sh=None, wp=None)], cam=C("full", "push"), top=[src(*LIV("22, 38"), w(267, "puesto", dt=0))], gags=[snd(267, "juraban", "crowd:2", .45)], name="z_juramento")
X(L1(267), -216, "llanura18@storm", [pj(K12("x225", i), x, 1035, "llanura18", 86 + i, "rguard", 1.18, brow="angry") for i, x in enumerate((240, 480, 720, 960, 1200, 1440, 1680))], cam=C("full", "push"), gags=[("sfx", L0(267) + 4, "march:2", .4)], name="z_en_la_fila")
X(L1(268), -216, "llanura18@storm", [pj("curioso", 960, 980, "llanura18", 86, "tropieza21", 1.16, wp=None, sh=None, at=.5, brow="focused")] if False else [pj("curioso", 960, 1000, "llanura18", 86, "recogep", 1.14, wp=None, sh=None, at=w(268, "recoger", dt=.1)), Prop3(1110, 1010, H12("llanura18", 1010, 1.1), lambda rig, t: gym21.asta(rig, V3(-.5, .03, .1), V3(1, .02, .2), "pilum", t) if t < lo(w(268, "recoger", dt=.1)) else None)], cam=C("full", "push"), gags=[snd(268, "recoger", "chop:.4", .35)], name="z_recoger_arma")
X(L1(269), NOW, "fragua21", [cosa(yunque20, 1010, 1045, "fragua21", 1.10), pj("herrero_x", 950, 1000, "fragua21", 88, "forja", 1.16, per=.75)], over=[chispas(1020, 750, [a0(269, .5 + .75 * i) for i in range(6)])], key="interior", cam=C("full", "push"), top=[lab(960, 125, "se arreglaba en muy poco tiempo", w(269, "arreglaba", dt=-.1), 56, box=True)], gags=[("sfx", L0(269) + .5 + .75 * i, "poste:.5", .5) for i in range(6)], name="z_se_arregla")
X(L1(270), BIB, "valle21@sunset", [pj("helv", 960, 1030, VA, 86, "pesa21", 1.0, **CLA)], under=[mass("hel", 14, 1, VA, 160, 1760, 780, 786, 90, "sacude21", k=.95, clavado=dict(p=(.1, .2)))], cam=C("wide", "push"), gags=[("sfx", L0(270), "wind:3", .45)], name="z_volvamos")
CU(L1(271), BIB, "helv", "valle21@sunset", 88, "pesa21", .84, sh="g1", name="z_lanza_en_escudo", **CLA)
solo(272, "pesa21", 1.20, 80, bg="valle21@sunset", name="z_no_herido", hp=2, **CLA)
CU(L1(273), BIB, "helv", "valle21@sunset", 90, "tira21", .90, sh="g1", at=-1, brow="fear", name="z_lo_que_no_sabia", **CLA)
X(L1(274), NOW, "parch", over=[PLM(-1740, 480, 44, -9), lab(960, 740, "la punta es más ancha", w(274, "ancha", dt=-.2), 78, RED_)], key="paper", cam=C("wide", "push"), gags=[snd(274, "ancha", "file:pop", .35)], name="z_punta_ancha")
X(L1(275), NOW, "parch", over=[corte21([(-9, 26), (0, 26)], x=900, e=16, aprieta=a0(275, .3)), fle(900, 260, 900, 430, a0(275, .25)), fle(900, 780, 900, 610, a0(275, .25))], key="paper", cam=C("wide", None), gags=[snd(275, "aprieta", "chop:.6", .5)], name="z_madera_aprieta")
X(L1(276), NOW, "parch", over=[PLM(-1740, 460, 44, -9, quiebre=.86, bend=(w(276, "torcer", dt=-.1), .7, 0, .75)), lab(620, 850, "puede torcer el hierro", w(276, "torcer", dt=-.1), 78, RED_)], key="paper", cam=C("wide", None), gags=[snd(276, "torcer", "clash:.6", .5)], name="z_torcer_hierro")
X(L1(277), BIB, "ladera21@sunset", rush("leg54", 6, LA, 320, 1600, 580, 1000, k=1.05, wp="gladius", carry="charge"), over=[polvo([(500, 1010, 140), (1400, 1010, 140)])], cam=C("full", "handheld"), gags=[("sfx", L0(277), "march:2.8", .6), ("sfx", L0(277) + .3, "crowd:2.2", .55)], name="z_ya_vienen")
X(L1(278), BIB, "valle21@sunset", [pj("helv", 960, 1035, VA, 94, "tira21", 1.20, at=-1, **CLA)], cam=C("full", "push"), top=[lab(960, 125, "no lo mataba la lanza", w(278, "mataba", dt=-.4), 68, box=True)], name="z_no_lo_mataba")
X(L1(279), BIB, "valle21@bluehour", [pj("helv", 720, 1035, VA, 80, "tira21", 1.16, at=-1, vista=1.4, look=74, **CLA), pj("leg58", 1330, 1030, VA, 114, "slash", 1.18, wp="gladius", look=104, brow="angry")], cam=C("full", "handheld"), top=[lab(960, 125, "lo mataba el tiempo", w(279, "tiempo", dt=-.2), 76, RED_, box=True)], gags=[snd(279, "tiempo", "drums:1.6", .65)], name="z_el_tiempo")
X(L1(280), NOW, "parch", over=[PLM(1130, 480, 7.2, a0(280, .0)), lab(960, 740, "la inteligencia del arma", w(280, "inteligencia", dt=-.1), 80, RED_)], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(280) + .2, "clash:.6", .4)], name="z_inteligencia")
X(L1(281), BIB, "ladera21@golden", [pj(K12("leg54", i), x, 1030, LA, p_, "throw", 1.12, wp="pilum", at=.9 + .15 * j) for j, (i, x, p_) in enumerate(((1, 560, 82), (4, 1320, 98)))], cam=C("full", "push"), gags=[("sfx", L0(281) + .9, "arrows:1", .5)], name="z_no_acertar_siempre")
X(L1(282), BIB, "valle21@storm", [pj(K12("hel", 6), 960, 1030, VA, 88, "recula", 1.14, brow="fear", fall_at=w(282, "hería", dt=0))], over=[lluvia21(5, a0(282, -.2), w(282, "hería"), (600, 1320, 960, 1050), x0=(1500, 2300), y0=(-200, 40), fl=.5)], cam=C("full", "handheld"), gags=[snd(282, "daba", "arrows:.8", .5), snd(282, "hería", "poste:.6", .7)], name="z_te_heria")
X(cut(283, "te robaba"), BIB, "valle21@day", [pj("helv", 960, 1035, VA, 82, "golpe21", 1.20, clavado=dict(p=(.12, .5)), cl_at=w(283, "quedaba", dt=0), at=w(283, "quedaba", dt=0))], cam=C("full", "push"), gags=[snd(283, "quedaba", "poste:.7", .8)], name="z_fallaba_por_un_palmo")
X(L1(283), BIB, "valle21@day", [pj("helv", 860, 1035, VA, 92, "tira21", 1.24, at=-1, **CLA)], top=[lambda pen, t, D: cuenta21(min(4, 1 + int(max(0, t - .3) * 1.1)), -9)(pen, t, D), lab(860, 125, "3 o 4 segundos de atención", w(283, "tres", dt=-.1), 58, RED_, box=True)], cam=C("full", "push"), gags=[("sfx", L0(283) + 3.6 + .9 * i, "file:ting", .4) for i in range(4)], name="z_segundos_de_atencion")
X(L1(284), BIB, "ladera21@storm", [pj("leg58", 960, 1035, LA, 86, "slash", 1.26, wp="gladius", brow="angry", mouth="shout")], under=[mass("leg54", 12, 1, LA, 160, 1760, 800, 806, 90, "rguard", k=.95, wp="gladius")], cam=C("full", "push", "low"), gags=[snd(284, "espada", "swords:1.2", .65), snd(284, "espada", "drums:1.6", .55)], name="z_con_una_espada")
hostx(L1(285), "point", .92, 84, mouth="smile", name="z_te_toca")
X(L1(286), BIB, "valle21@day", [pj("helv", 700, 1035, VA, 78, "pesa21", 1.14, look=78, **CLA), pj("leg58", 1360, 930, VA, 106, "rguard", 1.0, wp="gladius", look=100)], over=[cota(860, 1240, 420, "10 pasos", w(286, "diez", dt=-.1), 74)], cam=C("full", None), gags=[snd(286, "diez", "file:pop", .35)], name="z_diez_pasos")
hostx(L1(287), "shrug", 1.0, 84, brow="raised", name="z_que_harias")
X(L1(288), NOW, "parch", over=[opciones21([(390, "¿tirar?", ("1",), w(288, "Tirarías", dt=-.1), w(288, "lanza", dt=0)), (960, "¿luchar?", ("2",), w(288, "lucharías", dt=-.1), w(288, "colgando", dt=-.2)), (1530, "¿soltar?", ("3",), w(288, "soltarías", dt=-.1), w(288, "soltarías", dt=.3))])] + [(lambda f, a: (lambda pen, t, D: f(pen, t, D) if t > lo(a) + .2 else None))(q, a) for q, a in zip(OPI, (w(288, "Tirarías"), w(288, "Tirarías"), w(288, "lucharías"), w(288, "lucharías"), w(288, "soltarías")))], key="paper", cam=C("wide", None), gags=[snd(288, "Tirarías", "file:pop", .35), snd(288, "lucharías", "file:pop", .35), snd(288, "soltarías", "file:pop", .35)], name="z_tres_opciones")
hostx(L1(289), "wave", .86, 84, mouth="smile", name="z_comentarios")
X(L1(290), NOW, "parch", over=[cover(420, 520, ["La guerra", "de las Galias"], "Julio César", "", w(290, "César", dt=-.1), -.05, .82), cover(960, 520, ["Historia", "de Roma"], "Tito Livio", "", w(290, "Livio", dt=-.1), .02, .82), cover(1500, 520, ["Historias", ""], "Polibio", "", w(290, "Polibio", dt=-.1), .05, .82), lab(960, 150, "fuentes en la descripción", a0(290, .05), 64)], key="paper", cam=C("wide", None), gags=[snd(290, "César", "file:pop", .3), snd(290, "Livio", "file:pop", .3), snd(290, "Polibio", "file:pop", .3)], name="z_fuentes")
hostx(L1(291), "talk", .86, 84, mouth="smile", name="z_gracias")
hostx(L1(292), "wave", .84, 84, mouth="smile", name="z_proxima")
X(L1(293), NOW, "estudio21", [pj("host", 960, 1035, "estudio21", 86, "rguard", 1.10, sh="g1", wp=None, mouth="smile")], key="interior", cam=C("full", "push"), gags=[snd(293, "alto", "drums:1.6", .5)], name="z_escudo_en_alto")
X(TOTAL_VO + 1.6, BIB, "valle21@sunset", [cosa(escudo_tierra, 960, 860, VA, 1.4, n=1)], cam=C("wide", "pull"), top=[bt(["HISPANIA COTIDIANA"], -9, 92, 900)], gags=[("sfx", L1(293) + .1, "drums:2", .4)], name="z_fin")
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
    sheet.save(os.path.join(HERE, "qc", f"ep21_{part}.jpg"), quality=86)


def mux():
    import audio21
    lst = os.path.join(BUILD, "segs_all.txt")
    with open(lst, "w") as f:
        for s in SC: f.write(f"file '{s['id']}.mp4'\n")
    wav = os.path.join(BUILD, "mix_all.wav"); audio21.build(wav, SC, TOTAL)
    out = os.path.join(EP, "11_EXPORT", "EP021_pilum_v01.mp4"); tmp = out + ".tmp.mp4"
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
