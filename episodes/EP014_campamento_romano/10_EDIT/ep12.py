# -*- coding: utf-8 -*-
"""EP012 «Castelnuovo 1539» — shot table, QC stills, render and mux (v5 system: 1525 wardrobe + armour (ren), warhorses and
riders (horse), gunpowder acts (actions3: arquebus cycle, pikes, sappers, cannon), Pavía/Mirabello/Madrid/Bidasoa plates
(world25), real-geography maps (geomap), chapter cards and name tags).
    python ep12.py list
    python ep12.py stills P0 | all            -> qc/ep9_<part>.jpg (3 frames per shot)
    python ep12.py render [--jobs N] [--part P0] [--force]
    python ep12.py mux                        -> 11_EXPORT/EP012_castelnuovo_v01.mp4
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


# =================================================================== EP012 «Castelnuovo» — shots, every cut on a word of the voice
NOW = 2026; Y9 = 1539; GR = -480; FLAGX, FLAGY = 1145, 345
def mp(m, lon, lat):
    b = {"adriatico12": (5.674, 34.8, 32.326, 46.2), "grecia12": (16.222, 35.6, 31.778, 42.4), "boka12": (17.115, 41.85, 19.885, 43.0)}[m]; return ((lon - b[0]) / (b[2] - b[0]) * W, (b[3] - lat) / (b[3] - b[1]) * H)
CNA, CNB = mp("adriatico12", 18.54, 42.45), mp("boka12", 18.54, 42.45)
REL = ("Relación de los cabos Juan de Alcaraz y Juan de Tapia", "Andria, 4 de septiembre de 1539 · ed. J. M. Floristán, 2023")
def fig(*a, **k): return Fig(*a, **k)
SMK = smoke([(760, 250, 50), (1010, 190, 70), (1200, 300, 46)])

def tflag(kind):
    """the flag on the upper castle changes with its masters"""
    fl = {"turk": ((176, 40, 36), "moon", (240, 236, 226)), "ven": ((176, 40, 36), "lion", GOLD)}[kind]
    def f(pen, t, D): Prop3(FLAGX, FLAGY, 130, lambda rig, t_: (rig.rod(V3(0, 0, 0), V3(0, .62, 0), .014, WD_), act3.banner(rig, V3(0, .60, 0), V3(0, -1, 0), fl, t, .55, .34)), contour=False).draw(pen, t, D, "day")
    return f
# =================================================================== 1–14  gancho
X(cut(1, "hacia"), Y9, "cn_mar_rota@noon", [Galley(330, 890, 420, 24, v=10, oars=12), Galley(1560, 950, 520, 158, v=-9, seed=.4)], cam=C("wide", "push", None, (.5, .5)), over=[SMK, waves(790, 40)], stamps=[(["7 de agosto de 1539"], wt(1, "agosto"), 960, 130, 66)], name="g_fecha")
X(L1(1), Y9, "alto_roto@noon", grp("piq", [(620, 900), (1210, 940), (940, 985)], "alto_roto", [75, 105, 90], "hurt", 3, k=1.0, wp={"each": ["pike", "estoque", "pike"]}, bandage={"each": [True, None, None]}, look="cam"), under=smoke([(420, 560, 60), (1500, 540, 80)]), cam=C("wide", "push", "low"), name="g_mediodia")
X(cut(2, "a orillas"), Y9, "cn_aerea_rota@noon", over=[smoke([(640, 190, 46), (760, 330, 40), (980, 420, 34)]), ring(1390 * .46, 165, 150, 64, w(2, "lo alto"))], cam=C("wide", "push", None, (.38, .25)), name="g_alto")
X(cut(2, "un hombre"), Y9, ("map", "boka12"), over=[pls(CNB[0], CNB[1], w(2, "Adri"))], top=[lab(960, 900, "hoy, Montenegro", w(2, "Montenegro"), 56, box=True)], cam=C("medium", "push", None, (.5, .48)), name="g_mapa")
X(L1(2), Y9, "plaza_rota@noon", [Rider3("sarmiento_h", 980, 1010, 500, 72, "stand", coat="white", look="cam", arm="down", mouth="grit", lean=8)] + grp("piq", [(330, 900), (520, 930), (1500, 910), (1660, 960)], "plaza_rota", [60, 75, 110, 118], "guard", 8, k=1.05), under=smoke([(300, 520, 60), (1660, 500, 70)]), cam=C("full", "push", None, (.5, .5)), name="g_hombre")
CU(cut(3, "y es el maestre"), Y9, "sarmiento_h", "plaza_rota@noon", 70, "idle", 1.0, look=[(0, 40), (.7, "cam")], brow="focused", mouth="line", wp=None, focus=(.2, .45), tags=[("Francisco de Sarmiento", "maestre de campo", wt(3, "Francisco"))], name="g_sarmiento")
X(L1(3), Y9, "plaza_rota@noon", [Rider3("sarmiento_h", 960, 1000, 470, 90, "stand", coat="white", arm="up")] + [fig(K12("piq", 20), 1290, 985, 450, 100, "idle", wp=SPFLAG)] + grp("piq", [(470, 960), (640, 925), (1480, 940), (1640, 975)], "plaza_rota", [70, 80, 100, 110], "guard", 21, k=1.08) + grp("arc", [(300, 985)], "plaza_rota", 65, "idle", 5, k=1.05), cam=C("wide", "push", "low"), name="g_tercio")
X(cut(4, "frente a"), Y9, "muralla_rota@golden", grp("piq", [(420, 985), (640, 950), (860, 1000)], "muralla_rota", 292, "thrust", 30, k=1.0, off={"each": [0, .5, 1.0]}) + grp("arc", [(1130, 960), (1370, 1000)], "muralla_rota", [284, 296], "aim", 12, k=1.0, fire_per=2.4) + [fig("sarmiento_h", 1640, 1015, 440, 250, "shout", wp="estoque")], cam=C("wide", "handheld"), gags=gun(wt(4, "resistiendo"), wt(4, "hombres"), g=.3), name="g_resiste")
X(L1(4), Y9, "campo_turco@golden", grp("jan", [(380, 1010), (700, 1025), (1010, 1015), (1330, 1030), (1640, 1010)], "campo_turco", [80, 86, 90, 96, 102], "idle", 0, k=1.0, look="cam", brow="focused"), under=mass("jan", 15, 5, "campo_turco", -40, 1960, 660, 890, 90, "idle", nvar=6), cam=C("wide", "tilt_down", None, (.5, .5)), name="g_ejercito")
X(L1(5), Y9, "muralla_rota@noon", cam=C("wide", "handheld"), over=[balls([(Ab(22.95), -80, 420, 560, 560, .40, 12), (Ab(23.5), 2000, 380, 1330, 540, .40, 13), (Ab(24.2), -80, 500, 930, 640, .42, 14)])], gags=[("sfx", 23.35, "cannon:1", .5), ("sfx", 23.9, "cannon:2", .5), ("sfx", 24.6, "cannon:3", .45), ("shake", 23.35, .4, 12), ("shake", 24.6, .4, 12)], name="g_murallas")
X(L1(6), Y9, "alto_roto@sunset", [fig(K12("piq", 40), 700, 985, 430, 60, "mourn", wp=None), fig("obispo", 1010, 960, 420, 120, "pray"), fig(K12("arc", 41), 1330, 1000, 440, 130, "mourn", wp=None)] + [fig(K12("piq", 43 + i), x, g, 380, ps, "idle", fall_at=-5, fall_back=True) for i, (x, g, ps) in enumerate(((420, 880, 20), (1560, 890, 150)))], cam=C("wide", "push"), name="g_muertos")
X(cut(7, "para descolgarse"), Y9, "bajo@noon", [Rider3("sarmiento_h", 1010, 1015, 470, 118, "stand", coat="white", arm="down", hp=-14, look=150), fig(K12("arc", 50), 640, 1000, 430, 60, "point", el=1.0, wp=None)], over=[rope3(548, -20, 700, 720)], cam=C("wide", "tilt_up"), name="g_cuerda")
CU(L1(7), Y9, K12("arc", 50), "bajo@noon", 70, "rope", .72, x=900, look="cam", wp=None, over=[rope3(1235, -60, 1150, 900, 6)], stamps=[], name="g_salvar")
CU(L1(8), Y9, "sarmiento_h", "bajo@noon", 96, "refuse", 1.0, at=.15, wp=None, name="g_rechaza")
X(L1(9), Y9, "plaza_rota@noon", [Rider3("sarmiento_h", 1000, 1030, 560, 270, "gallop", route=[(1010, 1040), (950, 790)], hz=584, coat="white", arm="up", pace=1.1)], under=mass("jan", 11, 4, "plaza_rota", 430, 1490, 700, 800, 90, "shout", k=.95, wp="kilij", nvar=6), over=[smoke([(500, 800, 60), (1420, 800, 60)], 90)], cam=C("wide", "handheld", "low"), gags=[("sfx", 34.4, "synth:steps:2.0", .5), ("sfx", 35.2, "file:whoosh", .4)], name="g_carga")
X(L1(10), Y9, "plaza_rota@sunset", [Rider3(None, 1000, 1000, 470, 84, "walk", route=[(930, 820), (1010, 1010)], hz=584, coat="white", pace=1.0)], over=[smoke([(380, 760, 90), (1540, 760, 90)], 120)], cam=C("wide", "push"), name="g_caballo")
X(cut(11, "contra"), NOW, "parch", top=[dots(470, 560, 35, 7, 13, 40, RED_, w(11, "tres mil"), .8), counter(470, 290, 0, 3500, w(11, "tres mil"), w(11, "españoles"), 96), lab(470, 810, "españoles", w(11, "españoles"), 52), bt(["las cifras más repetidas"], Ab(L0(11) + .1), 64, 130, False), lambda pen, t, D: [pen.ellipse(470 + (i % 7 - 3) * 40, 560 + (i // 7 - 2) * 40, 13, 13, fill=None, outline=(190, 168, 130), w=2) for i in range(35)], lambda pen, t, D: [pen.ellipse(1260 + (i % 25 - 12) * 40, 560 + (i // 25 - 9.5) * 40 + 30, 11, 11, fill=None, outline=(206, 186, 148), w=1.5) for i in range(500)] if t > .6 else None], name="g_3500")
X(L1(11), NOW, "parch", top=[lambda pen, t, D: [pen.ellipse(1260 + (i % 25 - 12) * 40, 590 + (i // 25 - 9.5) * 40, 11, 11, fill=None, outline=(206, 186, 148), w=1.5) for i in range(500)], dots(470, 560, 35, 7, 13, 40, RED_, Ab(0), .01), lambda pen, t, D: (pen.text((470, 290), "3.500", F("BOOKOSB.TTF", 96), fill=PAPER), pen.text((470, 810), "españoles", F("BOOKOSB.TTF", 52), fill=PAPER)), dots(1260, 590, 500, 25, 13, 40, (60, 90, 96), w(11, "cincuenta mil"), 1.3), lambda pen, t, D: counter(1260, 130, 0, 50000, w(11, "cincuenta mil"), w(11, "soldados"), 84)(pen, t, D), lab(1260, 1034, "soldados otomanos   ·   1 punto = 100 hombres", w(11, "Imperio"), 40)], name="g_50000")
X(cut(12, "Termópilas"), NOW, soft("estudio12", (.5, .5), 1.15, 3), [fig("host", 960, 1500, 1150, 78, "talk", look="cam", pitch=4)], cam=("extreme_wide", "push"), key="interior", name="host_siglos")
X(L1(12), [GR, Y9], soft("termopilas@golden", (.4, .5), 1.6, 8), [fig("leonidas_c", 560, 1730, 1350, 66, "idle", look="cam", wp=None, pitch=4, brow="focused"), fig("sarmiento", 1380, 1720, 1340, 114, "idle", look="cam", wp=None, pitch=4, brow="focused")], cam=("extreme_wide", "push"), top=[lab(540, 960, "480 a. C.", w(12, "Termópilas", dt=-.1), 54, box=True), lab(1400, 960, "1539", w(12, "españolas", dt=-.1), 54, box=True)], gags=[("sfx", wt(12, "Termópilas"), "file:sting", .25)], name="g_dos")
hostx(L1(13), "talk", .78, 86, stamps=[(["Castelnuovo, 1539"], wt(13, "Castelnuovo"), 960, 120, 58)], name="host_verdad")
hostx(L1(14), "think", .95, 70, name="host_justa")

# =================================================================== 15–21  las Termópilas
hostx(cut(15, "viene"), "point", .78, 60, name="host_recordemos")
X(L1(15), NOW, ("map", "grecia12"), over=[pls(*mp("grecia12", 22.54, 38.80), w(15, "comparac"))], cam=C("medium", "push", None, (.42, .5)), name="t_mapa")
X(cut(16, "invadió"), GR, "persia@golden", [fig("jerjes", 960, 985, 560, 88, "proud", look="cam")] + grp("inm", [(420, 1000), (640, 965), (1290, 965), (1510, 1000)], "persia", [70, 76, 104, 110], "idle", 0, k=.98, look={"each": [60, 70, 110, 120]}), under=mass("per", 16, 4, "persia", -40, 1960, 620, 830, 90, "idle"), tags=[("Jerjes", "rey de Persia", wt(16, "Jerjes"))], cam=C("wide", "push", "low"), name="t_jerjes")
X(L1(16), GR, "persia@golden", rush("per", 7, "persia", 260, 1660, 820, 1060, start=10, run=False, k=.95, spread=.35), under=mass("per", 20, 7, "persia", -60, 1980, 590, 850, 90, "idle", march="walk", vel=26, nvar=8), cam=C("wide", "pull"), stamps=[(["480 a. C."], wt(16, "invadió"), 960, 120, 60)], gags=[("sfx", wt(16, "invadió"), "synth:steps:2.6", .4)], name="t_invade")
X(cut(17, "dirigidos"), GR, "termopilas@morning", grp("esp", [(520, 1015), (800, 1035), (1080, 1030)], "termopilas", [76, 88, 96], "idle", 0, k=.95, sh=("hoplon", BR_, (150, 40, 36))), under=mass("teb", 7, 5, "termopilas", 560, 1130, 760, 930, 88, "idle", k=.85, nvar=5), cam=C("wide", "push"), top=[counter(1450, 200, 0, 7000, w(17, "siete mil"), w(17, "griegos"), 84), lab(1450, 290, "griegos", w(17, "griegos"), 46)], name="t_griegos")
CU(cut(17, "se colocaron"), GR, "leonidas_c", "termopilas@morning", 104, "idle", .95, look=[(0, 140), (.8, "cam")], brow="focused", wp=None, tags=[("Leónidas", "rey de Esparta", wt(17, "Leónidas"))], name="t_leonidas")
X(L1(17), GR, "termopilas@morning", under=mass("esp", 6, 3, "termopilas", 560, 1040, 800, 880, 88, "shieldwall", k=.85, sh=("hoplon", BR_, (150, 40, 36)), nvar=5), top=[call(330, 420, 520, 210, "montaña", w(17, "montañas")), call(1560, 760, 1600, 420, "mar", w(17, "el mar")), lab(820, 930, "el paso", w(17, "estrecho"), 54, box=True)], cam=C("wide", "push", None, (.45, .6)), name="t_paso")
X(L1(18), GR, "termopilas@noon", grp("esp", [(480, 1010), (700, 1020), (920, 1012)], "termopilas", 46, "thrust", 4, k=1.0, off={"each": [0, .45, .9]}, sh=("hoplon", BR_, (150, 40, 36)), ang=4) + [fig(K12("per", 30), 1250, 985, 400, 222, "idle", fall_at=.7, fall_back=True), fig(K12("per", 31), 1430, 1020, 420, 215, "thrust", off=.4)], cam=C("wide", "handheld"), gags=[("sfx", 78.8, "swords:1", .4), ("sfx", 79.5, "swords:2", .4)], name="t_aguantan")
X(cut(19, "Leónidas"), GR, "termopilas@overcast", [fig(K12("tes", 3), 1180, 1010, 450, 120, "point", el=.96, say=True, wp=None, look=140), fig("leonidas_c", 720, 1020, 480, 52, "idle", look=[(0, 60), (1.2, 10), (3, "cam")], wp=None, brow="worried")], over=[route([(120, 120), (330, 250), (470, 420), (600, 560)], .6, 3.2)], top=[lab(430, 120, "el sendero", w(19, "sendero"), 50, box=True)], cam=C("wide", "push", None, (.45, .5)), name="t_sendero")
X(cut(19, "se quedó"), GR, "termopilas@overcast", [fig("leonidas", 520, 1030, 480, 74, "point", el=.80, side=-.3, wp=None, look="cam")] + grp("teb", [(860, 960), (1010, 930), (1130, 985)], "termopilas", 262, "idle", 2, k=1.0) + rush("teb", 5, "termopilas", 800, 1180, 1000, 800, gx=900, start=5, run=False, k=.95, wp="spear"), under=mass("teb", 6, 5, "termopilas", 640, 960, 730, 830, 270, "idle", march="walk", vel=20, k=.8), cam=C("wide", "push"), name="t_despide")
X(L1(19), GR, "termopilas@overcast", grp("esp", [(380, 1020)], "termopilas", 80, "idle", 0, k=1.05, look="cam", sh=("hoplon", BR_, (150, 40, 36)), t_in=w(19, "trescientos")) + grp("tes", [(860, 1020)], "termopilas", 88, "idle", 1, k=1.05, look="cam", sh=("hoplon", BR_, (60, 90, 140)), t_in=w(19, "setecientos")) + grp("teb", [(1330, 1020)], "termopilas", 98, "idle", 2, k=1.05, look="cam", sh=("hoplon", BR_, (200, 180, 130)), t_in=w(19, "cuatrocientos")), top=[lab(400, 300, "300 espartanos", w(19, "trescientos"), 50, box=True), lab(880, 300, "700 tespios", w(19, "setecientos"), 50, box=True), lab(1350, 300, "400 tebanos", w(19, "cuatrocientos"), 50, box=True)], cam=C("wide", "push"), name="t_quedan")
X(L1(20), GR, "termopilas@sunset", [fig(K12("esp", 7), 640, 985, 400, 40, "idle", fall_at=-4, fall_back=True), fig(K12("tes", 8), 1010, 1010, 400, 130, "idle", fall_at=-4, fall_back=True), Prop3(820, 1020, 460, lambda rig, t: act3.shield(rig, V3(0, .17, 0), V3(.25, .35, 1), .20, "hoplon", BR_, (150, 40, 36)))], cam=C("wide", "push"), name="t_murieron")
X(L1(21), [GR, NOW], "termopilas@golden", grp("esp", [(330, 1030), (610, 1045), (900, 1050), (1180, 1045)], "termopilas", [278, 272, 268, 264], "guard", 0, k=1.08, wp="spear"), under=mass("per", 9, 8, "termopilas", 560, 1060, 660, 850, 92, "idle", march="walk", vel=12, k=.80, nvar=8), cam=C("wide", "push", "low"), stamps=[(["«Termópilas»"], wt(21, "Termópilas"), 960, 120, 66)], name="t_significa")

# =================================================================== 22–26  el canal
hostx(L1(22), "idle", .95, 80, mouth="smile", wp=None, name="host_una_cosa")
X(cut(23, "y siempre"), NOW, "estudio12", [fig("host", 620, 1030, 590, 72, "talk", look="cam"), fig("amiga", 1090, 1030, 560, 110, "idle", look=130, mouth="smile"), fig("amigo", 1370, 1035, 570, 122, "idle", look=140, mouth="smile")], cam=C("full", "push"), key="interior", name="host_amigos")
X(L1(23), NOW, "parch", top=[cover(480, 520, ["RELACIÓN", "de la pérdida", "de Castilnovo"], "Alcaraz y Tapia", "1539", w(23, "siempre"), -.05), cover(960, 500, ["HISTORIA", "del emperador", "Carlos V"], "P. de Sandoval", "siglo XVII", w(23, "fuentes", dt=-.1), .02), cover(1440, 520, ["LA PÉRDIDA", "de Castelnuovo", "en 1539"], "R. González Castrillo", "2013", w(23, "reales", dt=-.1), .05)], stamps=[(["fuentes reales"], wt(23, "reales"), 960, 960, 56)], name="c_fuentes")
X(L1(24), NOW, "parch", top=sub_card, gags=[("sfx", wt(24, "suscríbete"), "file:pop", .4), ("sfx", wt(24, "campanita"), "file:ting", .4)], name="c_suscribete")
X(L1(25), NOW, "estudio12", [fig("host", 700, 1030, 600, 80, "thumbs", look="cam"), fig("amiga", 1210, 1035, 570, 104, "wave", look="cam")], cam=C("full", "push"), key="interior", name="host_gratis")
X(L1(26), Y9, "cn_mar@morning", [Galley(1500, 900, 460, 168, v=-14, turk=False, band=(60, 80, 120), flag=((240, 236, 226), "aspa", RED_))], cam=C("wide", "push", None, (.5, .5)), over=[waves(790, 40)], top=[bt(["CASTELNUOVO"], w(26, "Castelnuovo"), 96, 150)], gags=[("sfx", wt(26, "Castelnuovo"), "file:sting", .3)], name="c_vamos")

# =================================================================== 27–35  el tablero
X(L1(27), 1538, ("map", "adriatico12"), cam=C("wide", "push", None, (.6, .5)), stamps=[(["siglo XVI"], wt(27, "siglo"), 560, 900, 64)], name="m_siglo")
X(cut(28, "es la gran"), 1538, "topkapi", [fig("soliman", 960, 985, 600, 86, "proud", look="cam")] + grp("jan", [(400, 1000), (1520, 1000)], "topkapi", [72, 108], "idle", 2, k=1.02, wp="spear"), tags=[("Solimán el Magnífico", "sultán otomano", wt(28, "Solimán"))], cam=C("full", "push", None, (.5, .5)), name="m_soliman")
X(L1(28), 1538, "constantinopla@golden", [Galley(1290, 905, 560, 152, v=-16), Galley(560, 830, 330, 28, v=12, seed=.3), Galley(1650, 780, 240, 160, v=-8, seed=.6)], over=[waves(700, 44)], cam=C("wide", "push"), name="m_potencia")
CU(cut(29, "es el marino"), 1538, "barbarroja", "cubierta@golden", 64, "idle", .92, look=[(0, 30), (1.0, "cam")], tags=[("Barbarroja", "Jayr al-Din, almirante", wt(29, "Barbarroja"))], brow="focused", name="m_barbarroja")
X(L1(29), 1538, "mar12@golden", [Galley(960, 800, 900, [(0, 72), (5, 80)], pitch=12), Galley(330, 640, 330, 66, seed=.3), Galley(1620, 650, 340, 110, seed=.7)], over=[waves(520, 50)], cam=C("wide", "push", "low"), name="m_marino")
X(cut(30, "una alianza"), 1538, "papal", [fig("paulo3", 960, 930, 560, 90, "bless", look="cam", big=True)] + grp("cle", [(430, 985), (1500, 985)], "papal", [58, 122], "pray", 0, k=.98), tags=[("Pablo III", "papa", wt(30, "Pablo"))], stamps=[(["febrero de 1538"], wt(30, "febrero"), 960, 110, 52)], cam=C("full", "push", None, (.5, .48)), name="m_papa")
X(cut(30, "el Papado"), 1538, "papal", [fig("paulo3", 960, 960, 520, 90, "talk", look="cam"), fig("dux", 520, 985, 520, 58, "idle", look=70), fig("carlosV", 1400, 985, 530, 122, "idle", look=110)], cam=C("full", "push"), top=[bt(["LA SANTA LIGA"], w(30, "Santa Liga"), 80, 130)], name="m_liga")
X(L1(30), 1538, "papal", [fig("paulo3", 480, 1010, 570, 80, "idle", look="cam", t_in=w(30, "Papado", dt=-.2)), fig("dux", 960, 1010, 560, 90, "idle", look="cam", t_in=w(30, "Venecia", dt=-.2)), fig("carlosV", 1440, 1010, 570, 100, "proud", look="cam", t_in=w(30, "emperador", dt=-.2))], cam=C("full", None, None, (.5, .5)), top=[lab(480, 210, "el Papado", w(30, "Papado"), 50, box=True), lab(960, 210, "Venecia", w(30, "Venecia"), 50, box=True), lab(1440, 210, "Carlos V", w(30, "Carlos"), 50, box=True)], name="m_tres")
X(cut(31, "Barbarroja derrotó"), 1538, "mar12@overcast", [Galley(420, 800, 620, 22, v=14, fire_at=[Ab(wt(31, "septiembre")), Ab(wt(31, "batalla"))]), Galley(1530, 830, 640, 160, v=-12, turk=False, band=(60, 80, 120), flag=((240, 236, 226), "aspa", RED_), fire_at=[Ab(wt(31, "naval")), Ab(wt(31, "Préveza"))]), Galley(950, 610, 320, 18, seed=.4, fire_at=Ab(wt(31, "ese año"))), Galley(1250, 590, 280, 165, turk=False, band=(150, 110, 50), flag=((176, 40, 36), "lion", GOLD), seed=.7)], over=[waves(520, 50), smoke([(900, 640, 70), (1200, 700, 80)], 100)], stamps=[(["Préveza · 28-IX-1538"], wt(31, "Préveza"), 960, 110, 54)], cam=C("wide", "handheld"), gags=[("sfx", wt(31, "septiembre"), "cannon:1", .4), ("sfx", wt(31, "batalla"), "cannon:2", .4), ("sfx", wt(31, "Préveza"), "cannon:3", .4)], name="m_preveza")
X(L1(31), 1538, "cubierta@overcast", [fig("barbarroja", 960, 1000, 560, 88, "cheer", look="cam", mouth="laugh")] + grp("lev", [(470, 985), (680, 940), (1250, 940), (1480, 990)], "cubierta", [70, 80, 100, 112], "shout", 0, k=.9, wp="kilij"), over=[smoke([(300, 560, 80), (1600, 520, 90)], 110)], cam=C("wide", "push"), name="m_derrota")
X(cut(32, "tomaron"), 1538, "playa@morning", rush("piq", 6, "playa", 300, 1620, 800, 1050, start=50, k=.95, spread=.3), under=mass("piq", 12, 3, "playa", 260, 1660, 770, 820, 90, "idle", march="run", vel=60, k=.8), cam=C("wide", "handheld"), name="m_desembarco")
X(cut(32, "Castelnuovo"), 1538, "cn_mar_sf@morning", [Galley(420, 890, 480, 30, v=12, turk=False, band=(60, 80, 120), flag=((240, 236, 226), "aspa", RED_), fire_at=[Ab(wt(32, "fortificada"))]), Galley(1560, 950, 520, 156, v=-10, turk=False, band=(150, 110, 50), flag=((176, 40, 36), "lion", GOLD), fire_at=[Ab(wt(32, "costa"))])], over=[waves(790, 40), tflag("turk")], cam=C("wide", "push", None, (.5, .5)), gags=[("sfx", wt(32, "fortificada"), "cannon:1", .35), ("sfx", wt(32, "costa"), "cannon:2", .35)], name="m_toman")
X(cut(32, "que hoy"), 1538, ("map", "adriatico12"), over=[pls(CNA[0], CNA[1], w(32, "Castelnuovo", dt=-.1))], cam=C("medium", "push", None, (.48, .36)), name="m_donde")
X(L1(32), NOW, "herceg_hoy@morning", [fig(K12("tur", 2), 830, 1010, 440, 92, "idle", route=[(700, 800), (800, 1030)], hz=555, look="cam"), fig(K12("tur", 3), 1010, 940, 400, 268, "idle", route=[(980, 960), (900, 740)], hz=555)], cam=C("wide", "push"), top=[lab(960, 110, "Herceg Novi, Montenegro", w(32, "Herceg"), 60, box=True)], name="m_hoy")
X(L1(33), 1539, "papal", [fig("paulo3", 960, 985, 560, 90, "mourn"), fig("dux", 560, 1000, 540, [(0, 60), (.8, 232)], "idle"), fig("carlosV", 1360, 1000, 550, [(0, 120), (1.0, -54)], "idle", brow="angry")], cam=C("full", "pull"), name="m_rompe")
two(cut(34, "firmando"), 1539, "ducal", ("dux", "talk", {}), ("doria", "refuse", dict(at=.8)), size=.60, name="m_venecia")
X(L1(34), 1539, "venecia@golden", [fig("dux", 640, 1030, 600, 46, "give", at=.4, look=60), fig("renegado", 1230, 1030, 590, 134, "bow"), fig(K12("ven", 1), 330, 1010, 560, 62, "idle", look=50), fig(K12("sip", 2), 1560, 1010, 570, 120, "idle", look=130)], cam=C("full", "push"), name="m_acuerdo")
X(L1(35), 1539, ("map", "boka12"), over=[lambda pen, t, D: pen.ellipse(CNB[0], CNB[1] - 20, 118, 96, fill=None, outline=RED_, w=8), pls(CNB[0], CNB[1], w(35, "Castelnuovo"))] + [route([(x0, y0), (lerp(x0, CNB[0], .62), lerp(y0, CNB[1], .62))], wt(35, "rodeada") - L0(35) + i * .12, wt(35, "rodeada") - L0(35) + .9 + i * .12, (40, 96, 92)) for i, (x0, y0) in enumerate(((560, 160), (960, 90), (1400, 180), (1560, 520), (1380, 800)))], cam=C("wide", "push", None, (.5, .48)), name="m_isla")

# =================================================================== 36–48  el tercio y Sarmiento
X(L1(36), 1538, "plaza@morning", rush("piq", 4, "plaza", 700, 1220, 800, 1040, start=60, run=False, k=1.0, spread=.8) + [fig(K12("piq", 64), 960, 830, 250, 90, "idle", route=[(960, 830), (960, 1050)], hz=584, wp=SPFLAG)], under=mass("piq", 6, 5, "plaza", 740, 1180, 690, 790, 90, "idle", march="walk", vel=14, k=1.0), cam=C("wide", "push"), gags=[("sfx", 177.5, "synth:steps:3.0", .4)], name="s_entra")
CU(L1(37), 1538, K12("piq", 65), "plaza@morning", 72, "idle", .95, look=[(0, 50), (.5, "cam")], brow="skeptic", mouth="smirk", wp=None, focus=(.2, .45), name="s_cualquiera")
X(L1(38), 1538, "alto@morning", [fig(K12("piq", 66 + i), 250 + i * 240, 930 + (i % 2) * 50, 360 + (i % 2) * 26, 84 + i * 2, "idle", wp=SPFLAG, seed=i * .13) for i in range(7)], under=mass("piq", 14, 4, "alto", 120, 1800, 720, 850, 90, "idle", k=.9), top=[counter(960, 960, 1, 15, w(38, "quince"), w(38, "compañías"), 90, suf=" compañías", box=True)], cam=C("wide", "push"), name="s_quince")
X(cut(39, "que el año"), 1538, "alto@golden", grp("piq", [(430, 1015), (800, 1030), (1160, 1020), (1510, 1030)], "alto", [74, 84, 96, 106], "idle", 72, k=1.0, look="cam"), cam=C("full", "push"), stamps=[(["Tercio Viejo de Lombardía"], wt(39, "Tercio Viejo"), 960, 120, 56)], name="s_lombardia")
X(L1(39), 1538, "plaza@golden", [fig("gallego", 1330, 1000, 480, 136, "shrug", look=160), Prop3(1500, 1010, 420, lambda rig, t: (rig.begin(0), act3.slab(rig, V3(0, 0, 0), .44, .24, .28, (120, 80, 50), yaw=-24), None))] + grp("arc", [(330, 1030), (560, 985), (800, 1020)], "plaza", [36, 42, 30], "shout", 8, k=1.05, wp="estoque"), top=[lab(960, 150, "motín: sin paga", w(39, "motín"), 56, box=True)], cam=C("wide", "handheld"), name="s_motin")
X(L1(40), 1539, "cn_aerea@morning", top=[counter(1480, 830, 0, 4000, w(40, "cuatro mil", dt=-.4), w(40, "hombres"), 120), lab(1480, 930, "hombres", w(40, "hombres"), 50)], cam=C("wide", "push", None, (.42, .42)), name="s_4000")
X(L1(41), 1539, "adarve@morning", grp("piq", [(560, 1030), (900, 1000)], "adarve", [78, 92], "idle", 78, k=.95, look="cam") + grp("arc", [(1190, 1040)], "adarve", 104, "idle", 14, k=.95, look="cam"), under=mass("piq", 2, 7, "adarve", 830, 990, 560, 800, 90, "idle", k=.9), cam=C("wide", "push", "low"), top=[lab(960, 130, "3.500 infantes españoles", w(41, "tres mil"), 54, box=True)], name="s_3500")
X(cut(42, "un pequeño"), 1539, "plaza@morning", [Rider3(K12("jin", i), x, g, h, 90, "trot", route=[(x, g), (x + (x - 960) * .4, g + 170)], hz=584, coat=c, pace=.6, wp="lance", couch=False) for i, (x, g, h, c) in enumerate(((700, 830, 330, "bay"), (990, 800, 300, "grey"), (1260, 840, 340, "black")))], cam=C("wide", "push"), top=[lab(960, 990, "150 jinetes ligeros", w(42, "ciento cincuenta"), 54, box=True)], gags=[("sfx", 203.0, "synth:steps:3.0", .4)], name="s_jinetes")
X(cut(42, "quince artilleros"), 1539, "alto@morning", grp("est", [(560, 1015), (960, 1030), (1360, 1015)], "alto", [70, 90, 112], "idle", 0, k=1.02, look="cam"), cam=C("full", "push"), top=[lab(960, 150, "soldados griegos", w(42, "soldados griegos", dt=-.2), 54, box=True)], name="s_griegos")
X(cut(42, "y un obispo"), 1539, "adarve@morning", [Cannon(1010, 1020, 640, 40), fig(K12("art", 1), 620, 1010, 470, 60, "load"), fig(K12("art", 2), 400, 1035, 480, 76, "idle", look="cam")], cam=C("wide", "push"), top=[lab(760, 150, "15 artilleros", w(42, "artilleros", dt=-.4), 54, box=True)], name="s_artilleros")
X(L1(42), 1539, "plaza@morning", [fig("obispo_m", 960, 985, 530, 90, "bless", look="cam", big=True)] + grp("cle", [(560, 1000), (720, 950)], "plaza", [70, 78], "idle", 3, k=1.1, look="cam") + grp("civ", [(1240, 950), (1420, 1000), (1600, 970)], "plaza", [104, 110, 116], "idle", 0, k=1.12, look="cam"), tags=[("Jeremías", "obispo de Castelnuovo", wt(42, "Jeremías"))], cam=C("full", "push"), name="s_obispo")
X(L1(43), NOW, "parch", top=[cover(520, 500, ["CRÓNICA", "I"], "", "", a0(43, .3), -.06, .8), cover(960, 480, ["CRÓNICA", "II"], "", "", a0(43, .7), .02, .8), cover(1400, 500, ["CRÓNICA", "III"], "", "", a0(43, 1.1), .06, .8), lab(520, 830, "≈ 4.000", w(43, "distintas"), 60), lab(960, 830, "3.500", w(43, "distintas", dt=.35), 60), lab(1400, 830, "menos de 3.000", w(43, "menos de"), 60, RED_)], name="s_cifras")
CU(cut(44, "con una larga"), 1538, "sarmiento_b", "alto@golden", 68, "idle", .95, look=[(0, 30), (.9, "cam")], wp=None, brow="focused", tags=[("Francisco de Sarmiento", "Burgos, 1498", wt(44, "Francisco"))], name="s_sarmiento")
X(L1(44), 1538, "alto@golden", [fig("sarmiento_b", 820, 1015, 500, 60, "point", el=.80, say=True, look=50)] + grp("piq", [(1200, 985), (1420, 1015), (1620, 980)], "alto", [140, 148, 152], "idle", 84, k=1.02, look={"each": [170, 165, 170]}), cam=C("wide", "push"), name="s_experiencia")
X(L1(45), 1539, "adarve@sunset", [fig("sarmiento_b", 960, 1030, 560, [(0, 300), (1.2, 320), (2.2, 60)], "idle", wp=None, look=[(0, 320), (1.5, 330), (2.2, "cam")])], cam=C("full", "push"), name="s_sabia")
CU(cut(46, "pero él"), 1538, "sarmiento_b", "casa_cabos", 70, "read", .72, look=None, wp=None, stamps=[(["noviembre de 1538"], wt(46, "noviembre"), 960, 110, 52)], name="s_ordenes")
X(L1(46), 1539, "muralla@morning", grp("arc", [(360, 1000), (640, 1025), (1480, 1010)], "muralla", [50, 74, 128], "dig", 18, k=1.0, wp=None) + [fig("sarmiento_b", 1010, 1000, 470, 100, "point", say=True, side=.3, look="cam"), fig(K12("civ", 2), 1240, 960, 400, 88, "idle", route=[(1240, 800), (1290, 980)], hz=570, carry="carryR", item="bag")], under=[lambda pen, t, D: [Prop3(x, g, 300, lambda rig, t: gabion(rig, V3(0, 0, 0), .20, .42)).draw(pen, t, D, "morning") for x, g in ((760, 800), (850, 806), (940, 800), (1110, 806))]], cam=C("wide", "push"), name="s_fortifica")
X(cut(47, "donde estaba"), 1539, ("map", "adriatico12"), over=[pls(CNA[0], CNA[1], Ab(L0(47)))] + [lambda pen, t, D: route([CNA, (820, 470), (430, 560), (60, 600)], lo(w(47, "España", dt=-.2)), lo(w(47, "España", dt=.9)))(pen, t, D), lambda pen, t, D: route([CNA, (880, 520), mp("adriatico12", 14.6, 37.9)], lo(w(47, "Sicilia", dt=-.2)), lo(w(47, "Sicilia", dt=.7)))(pen, t, D), lambda pen, t, D: route([CNA, mp("adriatico12", 17.98, 40.75)], lo(w(47, "Bríndisi", dt=-.2)), lo(w(47, "Bríndisi", dt=.6)))(pen, t, D)], cam=C("wide", "push", None, (.38, .5)), name="s_mensajeros")
CU(L1(47), 1539, "doria", "cubierta@overcast", 110, "idle", .88, look=[(0, 150), (.9, "cam")], brow="worried", tags=[("Andrea Doria", "almirante de Carlos V", wt(47, "Andrea"))], name="s_doria")
X(L1(48), 1539, "adarve@overcast", [fig("sarmiento_b", 760, 1030, 560, 292, "idle", wp=None)], cam=C("wide", "push"), name="s_ninguno")

# =================================================================== 49–61  llega Barbarroja
X(cut(49, "aparecieron"), 1539, "adarve@morning", [fig(K12("arc", 30), 760, 1020, 520, 315, "look_far", wp=None), fig(K12("piq", 90), 1010, 1040, 530, 60, "shout", wp=None, look="cam")], cam=C("wide", "push"), stamps=[(["verano de 1539"], wt(49, "verano"), 960, 120, 56)], name="b_verano")
X(L1(49), 1539, "mar12@morning", [Galley(960 + dx, g, L_, p, v=v, seed=i * .17) for i, (dx, g, L_, p, v) in enumerate(((-620, 500, 130, 60, 3), (-420, 490, 110, 62, 3), (-190, 510, 150, 72, 2), (40, 496, 120, 80, 1), (250, 512, 150, 100, -2), (470, 496, 120, 112, -3), (690, 506, 140, 118, -3)))], over=[waves(520, 50)], cam=C("wide", "push", None, (.5, .46)), gags=[("sfx", wt(49, "velas"), "file:sting", .2)], name="b_velas")
X(L1(50), 1539, "playa@morning", rush("lev", 7, "playa", 300, 1640, 800, 1060, start=0, spread=.35, k=.95) , under=[lambda pen, t, D: [Galley(x, g, L_, p, seed=x, furled=True).draw(pen, t, D, "morning") for x, g, L_, p in ((330, 720, 420, 64), (960, 700, 400, 86), (1580, 724, 430, 112))]], cam=C("wide", "handheld"), gags=[("sfx", 252.6, "synth:steps:2.6", .45)], name="b_desembarca")
X(cut(51, "salieron"), 1539, "muralla@morning", grp("arc", [(560, 1000), (1330, 1010)], "muralla", [66, 110], "idle", 33, k=1.0, look={"each": [20, 160]}) + [fig("munguia", 950, 1020, 480, 88, "shout", wp="estoque", look="cam")], cam=C("wide", "push"), name="b_no_esperan")
X(L1(51), 1539, "muralla@morning", rush("piq", 7, "muralla", 420, 1500, 800, 1060, start=92, spread=.5, k=1.0), under=mass("arc", 12, 2, "muralla", 300, 1640, 760, 800, 90, "idle", march="run", vel=70, k=.6), cam=C("wide", "handheld", "low"), gags=[("sfx", wt(51, "salieron"), "file:whoosh", .4), ("sfx", wt(51, "salieron"), "synth:steps:2.4", .5)], name="b_salen")
X(cut(52, "se llamaba"), 1539, "playa@morning", [fig("munguia", 900, 1020, 500, 58, "slash", off=0, per=1.15, wp="estoque"), fig(K12("lev", 11), 1180, 1040, 480, 236, "parry", off=0, per=1.15, wp="kilij")] + fight("playa", [(420, 980, 40, 0, 1.6), (1530, 985, 120, 0, 1.0)], start=4, tr="lev"), over=[sparks([(1060, 700)], 1.15)], cam=C("wide", "handheld"), gags=[("sfx", 260.8, "swords:1", .4), ("sfx", 261.9, "swords:2", .4), ("sfx", 262.6, "swords:3", .35)], name="b_combate")
CU(L1(52), 1539, "munguia", "playa@morning", 66, "idle", 1.0, look=[(0, 40), (.5, "cam")], wp=None, brow="focused", mouth="smirk", tags=[("Machín de Munguía", "capitán", wt(52, "Machín"))], name="b_munguia")
CU(L1(53), 1539, "munguia", "playa@morning", 84, "idle", 1.45, wp=None, brow="focused", gaze=(0, 0), name="b_nombre")
X(L1(54), 1539, "mar12@golden", [Galley(960, 900, 1150, 82, pitch=13), Galley(290, 660, 420, 70, seed=.3), Galley(1640, 670, 440, 106, seed=.6), Galley(640, 560, 230, 78, seed=.8), Galley(1270, 556, 220, 100, seed=.1)], over=[waves(520, 50)], cam=C("wide", "push", "low"), top=[lab(400, 130, "mediados de julio", w(54, "julio"), 54, box=True)], gags=[("sfx", wt(54, "grueso"), "file:sting", .25)], name="b_flota")
X(cut(55, "con unos veinte"), 1539, "mar12@golden", [Galley(120 + (i % 7) * 290 + (i // 7) * 90, 500 + (i // 7) * 110, 170 + (i // 7) * 90, 60 + (i % 7) * 9, seed=i * .13, oars=9) for i in range(21)], over=[waves(520, 50)], top=[counter(960, 130, 0, 200, w(55, "doscientos"), w(55, "barcos"), 110, suf=" barcos")], cam=C("wide", "pull"), name="b_200")
X(cut(55, "la infantería"), 1539, "playa@golden", grp("jan", [(340, 1020), (640, 1035), (960, 1025), (1280, 1035), (1580, 1020)], "playa", [78, 84, 90, 96, 102], "idle", 4, k=.95, look="cam"), under=mass("jan", 17, 4, "playa", -20, 1940, 790, 920, 90, "idle", k=.85), top=[counter(960, 130, 0, 20000, w(55, "veinte mil"), w(55, "combatientes"), 80, suf=" combatientes", box=True)], cam=C("wide", "push"), name="b_20000")
CU(L1(55), 1539, K12("jan", 7), "playa@golden", 74, "idle", .92, look=[(0, 30), (.6, "cam")], brow="angry", wp=None, stamps=[(["jenízaros"], wt(55, "élite"), 960, 960, 60)], name="b_jenizaro")
X(L1(56), 1539, "campo_turco@golden", [Rider3(K12("sip", i), x, g, h, 90, "walk", route=[(x, g), (x + (x - 960) * .25, g + 130)], hz=520, coat=c, wp=w_, arm="down", cloth=(50, 96, 100)) for i, (x, g, h, c, w_) in enumerate(((520, 860, 330, "bay", "kilij"), (960, 880, 350, "white", TRFLAG), (1400, 860, 330, "black", "kilij")))], under=mass("azap", 18, 5, "campo_turco", -40, 1960, 620, 800, 90, "idle", march="walk", vel=18, k=.9), top=[counter(960, 130, 0, 30000, w(56, "treinta mil"), w(56, "hombres"), 80, suf=" por tierra", box=True)], cam=C("wide", "push"), gags=[("sfx", 280.7, "synth:steps:3.2", .4)], name="b_30000")
X(L1(57), NOW, "parch", top=[lab(420, 470, "20.000", Ab(L0(57) + .1), 110), lab(420, 580, "por mar", Ab(L0(57) + .1), 46), lab(690, 470, "+", Ab(L0(57) + .5), 110), lab(960, 470, "30.000", Ab(L0(57) + .5), 110), lab(960, 580, "por tierra", Ab(L0(57) + .5), 46), lab(1230, 470, "=", w(57, "famosa"), 110), lab(1520, 470, "50.000", w(57, "cincuenta"), 130, RED_)], name="b_suma")
hostx(L1(58), "shrug", .78, 88, name="host_fuentes")
X(cut(59, "y escribieron"), 1539, "casa_cabos", [fig("alcaraz", 700, 1010, 560, 62, "talk", look=[(0, 70), (1.2, "cam")]), fig("tapia", 1090, 1000, 550, 100, "idle", look="cam", brow="sad")], tags=[("Juan de Alcaraz y Juan de Tapia", "cabos de escuadra", wt(59, "cabos"))], cam=C("full", "push"), name="b_cabos")
X(L1(59), 1539, "casa_cabos", [fig(K12("cle", 5), 1290, 1010, 540, 118, "write"), Prop3(1150, 1012, 540, lambda rig, t: (act3.slab(rig, V3(0, .40, 0), .62, .035, .34, (130, 88, 56), bias=.3), [rig.rod(V3(x, 0, z), V3(x, .4, z), .02, (110, 74, 48)) for x in (-.18, .18) for z in (-.09, .09)])), fig("alcaraz", 620, 1010, 560, 50, "talk", look=30), fig("tapia", 400, 990, 540, 62, "idle", look=30)], top=[src(*REL, w(59, "relato"))], cam=C("full", "push"), name="b_relato")
X(L1(60), NOW, "parch", top=[cover(700, 520, ["CRÓNICA", "de su tiempo"], "", "", a0(60, .1), -.06), cover(1220, 520, ["CARTA", "al emperador"], "", "", a0(60, .5), .05), lab(960, 930, "menos", w(60, "menos"), 70, RED_)], name="b_menos")
X(L1(61), 1539, "muralla@sunset", [fig(K12("piq", 100 + i), x, g, 250, p, "guard", ang=12) for i, (x, g, p) in enumerate(((800, 800, 70), (900, 815, 82), (1010, 818, 94), (1120, 802, 108)))], over=mass("jan", 11, 2, "muralla", -60, 1980, 1080, 1230, 272, "idle", k=.80, nvar=7), under=mass("piq", 7, 2, "muralla", 760, 1180, 745, 775, 90, "idle", k=.9), cam=C("wide", "push", "high"), name="b_aplastante")

# =================================================================== 62–68  la oferta
X(L1(62), 1539, "tienda", [fig("barbarroja", 960, 1010, 600, 80, "think", look="cam"), fig(K12("jan", 8), 420, 990, 540, 66, "idle", wp="spear"), fig(K12("jan", 9), 1500, 990, 540, 114, "idle", wp="spear")], cam=C("full", "push"), name="o_conocia")
two(L1(63), 1539, "tienda", ("barbarroja", "point", dict(say=True, el=.70)), ("renegado", "bow", {}), size=.60, name="o_manda")
X(cut(64, "podrían"), 1539, "muralla@morning", [fig("renegado", 660, 1015, 490, 52, "read", look=60), fig("sarmiento", 1240, 1005, 500, 132, "idle", look=130, wp=None, brow="focused"), fig("vizcaino", 1480, 985, 470, 124, "idle", look=140, wp=None), fig(K12("azap", 4), 400, 1000, 460, 60, "idle", wp=("flag", ((240, 236, 226), None, None)))], top=[src(*REL, w(64, "entregaban"))], cam=C("wide", "push"), name="o_lee")
X(cut(64, "con sus banderas"), 1539, "mar12@morning", [Galley(960, 800, 760, 28, v=20, turk=False, band=(150, 110, 50), flag=((240, 236, 226), "stripe", (176, 40, 36))), Galley(420, 610, 320, 24, v=12, seed=.4, turk=False, band=(150, 110, 50), flag=None)], over=[waves(520, 50)], top=[lab(960, 130, "a Italia, sanos y salvos", w(64, "Italia"), 54, box=True)], cam=C("wide", "push"), name="o_italia")
X(cut(64, "y cada soldado"), 1539, "plaza@morning", grp("piq", [(560, 985), (960, 1010), (1360, 985)], "plaza", [80, 90, 100], "idle", 110, k=1.12, wp=SPFLAG, look="cam"), under=mass("piq", 6, 4, "plaza", 720, 1200, 700, 810, 90, "idle", march="walk", vel=10), cam=C("wide", "push"), name="o_banderas")
X(L1(64), 1539, "parch", top=[lambda pen, t, D: coin_stack(pen, 960, 760, max(1, int(round(20 * ease_io(prog(t, lo(w(64, "recibiría")), lo(w(64, "ducados"))))))), 3.4), counter(960, 230, 0, 20, w(64, "recibiría"), w(64, "ducados"), 110, suf=" ducados"), lab(960, 900, "a cada soldado", Ab(0), 52)], gags=[("sfx", wt(64, "veinte"), "file:ting", .4)], name="o_ducados")
X(L1(65), 1539, "alto@morning", [fig("sarmiento", 960, 1010, 520, 90, "idle", look=[(0, 60), (.9, 120)], wp=None, brow="focused"), fig("vizcaino", 600, 1000, 500, 46, "talk", look=40), fig("munguia", 1330, 1005, 510, 136, "shrug", look=140, wp=None)], cam=C("full", "push"), name="o_consejo")
CU(L1(66), 1539, "sarmiento", "alto@morning", 92, "refuse", .85, at=.05, wp=None, name="o_rechazada")
X(L1(67), 1539, "adarve@golden", [fig("munguia", 700, 1020, 540, 74, "shout", wp="estoque", look="cam", t0=0), fig("sarmiento", 990, 1030, 550, 88, "proud", wp=None, look="cam"), fig("vizcaino", 1260, 1040, 530, 104, "shout", wp="estoque", look="cam")], top=[cite([("«Que vengan cuando quieran»", w(67, "Que vengan"))], 70, 200)], cam=C("full", "push"), gags=[("punch", wt(67, "Que vengan"), .06)], name="o_vengan")
two(cut(68, "menos desafiante"), 1539, "casa_cabos", ("alcaraz", "talk", {}), ("tapia", "idle", dict(brow="sad")), size=.60, name="o_version")
X(cut(68, "los oficiales"), 1539, "alto@sunset", [fig("sarmiento", 960, 1010, 540, 88, "idle", look=[(0, 120), (1.6, "cam")], wp=None, brow="sad")] + grp("piq", [(520, 1000), (700, 960), (1240, 960), (1430, 1000)], "alto", [62, 72, 108, 118], "idle", 120, k=1.02, look={"each": [70, 80, 100, 110]}), cam=C("full", "push"), name="o_impresionante")
X(L1(68), 1539, "alto@sunset", [fig("sarmiento", 960, 1010, 540, 90, "kneel", look="cam", wp=None, bow=0)] + grp("piq", [(420, 990), (660, 1010), (1270, 1010), (1510, 990)], "alto", [66, 76, 104, 114], "pray", 124, k=1.0, wp=None), top=[cite([("«…que querían morir en servicio de Dios", w(68, "querían morir")), ("y de su Maestà…»", w(68, "y de Su"))], 56, 190), src(*REL, w(68, "contestaron"))], cam=C("full", "push"), name="o_morir")

# =================================================================== 69–76  el asedio
X(L1(69), 1539, "bateria@morning", grp("azap", [(430, 1010), (760, 1030), (1120, 1020), (1480, 1030)], "bateria", [40, 60, 120, 138], "dig", 8, k=.92, wp=None), cam=C("wide", "push"), name="a_comienza")
X(L1(70), 1539, "bateria@golden", [Cannon(470, 985, 620, 300), Cannon(1010, 1000, 660, 292), Cannon(1560, 985, 620, 284), fig(K12("top", 0), 720, 1030, 470, 290, "load"), fig(K12("top", 1), 1290, 1035, 480, 60, "shout", look="cam", wp=None)], under=[lambda pen, t, D: [Prop3(x, 850, 420, lambda rig, t: gabion(rig, V3(0, 0, 0), .16, .34)).draw(pen, t, D, "golden") for x in (200, 330, 740, 870, 1270, 1400, 1800)]], cam=C("wide", "push"), name="a_canones")
_f1 = [wt(71, "bombardeo"), wt(71, "bombardeo") + .35]
X(cut(71, "día y"), 1539, "bateria@golden", [Cannon(520, 1000, 680, 296, fires=[Ab(_f1[0])]), Cannon(1300, 1000, 680, 288, fires=[Ab(_f1[1])]), fig(K12("top", 2), 880, 1030, 480, 300, "fire", at=w(71, "bombardeo"))], over=[balls([(Ab(_f1[0] + .02), 560, 690, 330, 260, .5, 10), (Ab(_f1[1] + .02), 1250, 690, 640, 330, .5, 10)])], cam=C("wide", "handheld"), gags=[("sfx", _f1[0], "cannon:1", .55), ("sfx", _f1[1], "cannon:2", .5), ("shake", _f1[0], .5, 12)], name="a_bombardeo")
X(L1(71), 1539, "cn_mar@bluehour", [Galley(380, 900, 480, 40, fire_at=[Ab(wt(71, "y noche"))]), Galley(1580, 950, 520, 140, seed=.4, fire_at=[Ab(wt(71, "y noche") + .3)])], under=moonlight(1560, 150), over=[fire([(820, 400, 26), (1110, 440, 24)]), smoke([(820, 380, 50), (1110, 420, 46)], 110, (120, 110, 130)), balls([(Ab(wt(71, "y noche")), 500, 850, 900, 300, .55, 9), (Ab(wt(71, "y noche") + .3), 1480, 880, 1050, 260, .55, 9)]), waves(790, 40)], cam=C("wide", "push", None, (.5, .5)), look=PEMB, gags=[("sfx", wt(71, "y noche"), "cannon:3", .5), ("sfx", wt(71, "y noche") + .3, "cannon:1", .45)], name="a_noche")
X(cut(72, "murieron"), 1539, "alto_roto@overcast", [fig(K12("piq", 130), 560, 1010, 440, 70, "rain", wp=None), fig(K12("arc", 40), 960, 1030, 450, 80, "idle", fall_at=w(72, "siete"), fall_back=True), fig(K12("piq", 131), 1330, 1000, 440, 250, "idle", route=[(1330, 1000), (1450, 820)], run=True, hz=540, wp=None)], over=[balls([(w(72, "siete", dt=-.45), -80, 120, 930, 560, .45, 13), (w(72, "cañoneo", dt=-.2), 2000, 100, 1450, 560, .45, 13)])], top=[src(*REL, w(72, "relato")), lab(960, 130, "7 días de cañoneo", w(72, "siete días"), 54, box=True)], gags=[("sfx", wt(72, "siete"), "cannon:1", .5), ("sfx", wt(72, "cañoneo") + .25, "cannon:2", .5), ("shake", wt(72, "siete"), .4, 12)], cam=C("wide", "handheld"), name="a_siete")
X(L1(72), 1539, "alto_roto@sunset", [fig("obispo", 960, 985, 480, 90, "bless", look=110, brow="sad"), fig(K12("piq", 133), 600, 1015, 440, 50, "kneel", wp=None), fig(K12("arc", 42), 1350, 1015, 440, 128, "mourn", wp=None)] + [fig(K12("piq", 135 + i), x, g, 400, p, "idle", fall_at=-5, fall_back=True) for i, (x, g, p) in enumerate(((760, 940, 30), (1180, 950, 150)))], top=[counter(960, 130, 0, 1000, w(72, "mil defensores", dt=-.5), w(72, "defensores"), 80, suf=" muertos en 7 días", box=True)], cam=C("wide", "push"), name="a_mil")
X(L1(73), 1539, "muralla@overcast", cam=C("wide", "handheld"), under=[lambda pen, t, D: pen.img.alpha_composite((lambda im: (im.putalpha(im.getchannel("A").point(lambda v: int(v * ease_io(prog(t, 1.0, 1.6))))), im)[1])(BG["muralla_rota@overcast"](t).convert("RGBA").resize(pen.img.size))) if t > 1.0 else None], over=[balls([(Ab(362.5), -80, 300, 760, 520, .45, 14), (Ab(362.9), 2000, 260, 1050, 500, .45, 15), (Ab(364.0), -80, 360, 960, 560, .45, 15)]), smoke([(700, 720, 90), (980, 720, 120), (1260, 720, 90)], 150, (200, 186, 160), Ab(363.0))], gags=[("sfx", 362.95, "cannon:1", .5), ("sfx", 363.35, "cannon:2", .5), ("sfx", 363.6, "rumble:1", .5), ("sfx", 364.45, "cannon:3", .45), ("shake", 363.3, .9, 14)], name="a_desmorona")
X(L1(74), 1539, "muralla_rota@bluehour", rush("arc", 6, "muralla_rota", 640, 1280, 800, 1060, start=44, spread=.9, k=1.0, wp="estoque") + [fig("munguia", 960, 830, 260, 90, "idle", route=[(960, 830), (960, 1060)], run=True, hz=570, wp="estoque")], look=PEMB, cam=C("wide", "handheld", "low"), gags=[("sfx", 366.5, "synth:steps:2.6", .5)], name="a_salidas")
X(cut(75, "y las pérdidas"), 1539, "campo_turco@bluehour", fight("campo_turco", [(430, 1000, 48, 0, 1.2), (930, 1030, 70, 0, 2.2), (1480, 1000, 120, None, 0)], start=20, es="arc", k=.92) + [fig(K12("jan", 21), 1180, 860, 320, 84, "idle", route=[(1180, 800), (1250, 940)], run=True, hz=520, eyes="wide", brow="fear", wp=None)], over=[fire([(260, 830, 46), (1700, 820, 52)]), sparks([(470, 690), (960, 700), (1480, 690)])], look=PEMB, cam=C("wide", "handheld"), gags=[("sfx", 370.2, "swords:1", .4), ("sfx", 371.2, "swords:2", .4), ("sfx", 372.0, "swords:3", .35)], name="a_sorpresa")
CU(L1(75), 1539, "barbarroja", "campo_turco@bluehour", 84, "refuse", .80, at=w(75, "prohibió"), brow="angry", mouth="shout", name="a_prohibe")
X(L1(76), 1539, "bateria_rota@sunset", [Cannon(1220, 985, 760, 20, fires=[w(76, "artillería")], el=8), fig("barbarroja", 430, 1030, 520, 66, "proud", look="cam"), fig(K12("top", 3), 820, 1030, 480, 48, "fire", at=w(76, "artillería"))], cam=C("wide", "push"), gags=[("sfx", wt(76, "artillería"), "cannon:2", .55), ("shake", wt(76, "artillería"), .5, 12)], name="a_artilleria")

# =================================================================== 77–88  los asaltos
X(cut(77, "contra"), 1539, "muralla_rota@morning", rush("jan", 8, "muralla_rota", 260, 1660, 1070, 830, gx=960, start=30, spread=.5, k=.95, wp="kilij"), under=[mass("azap", 15, 2, "muralla_rota", 300, 1620, 770, 830, 270, "idle", march="run", k=.62, vel=20), mass("piq", 9, 1, "muralla_rota", 780, 1140, 705, 706, 90, "guard", k=.50)], stamps=[(["4 de agosto"], wt(77, "agosto"), 960, 110, 64)], cam=C("wide", "handheld"), gags=[("sfx", 381.0, "synth:steps:3.2", .5), ("sfx", 382.4, "crowd:1", .4)], name="x_asalto4")
X(L1(77), 1539, "alto_roto@morning", [fig("sarmiento", 960, 1030, 500, 300, "shout", wp="estoque")] + grp("piq", [(420, 1010), (680, 985), (1250, 990), (1500, 1015)], "alto_roto", [296, 284, 256, 246], "thrust", 140, k=1.0, off={"each": [0, .4, .8, 1.2]}), under=mass("jan", 8, 2, "alto_roto", 700, 1200, 690, 720, 90, "shout", k=.85, wp="kilij"), cam=C("wide", "push"), top=[lab(960, 110, "el fuerte alto", w(77, "fuerte"), 54, box=True)], gags=[("sfx", 384.2, "swords:1", .4), ("sfx", 385.1, "swords:2", .35)], name="x_fuerte")
X(L1(78), 1539, "alto_roto@bluehour", grp("piq", [(440, 1015), (760, 1030), (1130, 1025), (1470, 1010)], "alto_roto", [66, 82, 98, 112], "guard", 145, k=1.0, look="cam", ang=14) + [fig(K12("arc", 46), 1660, 985, 430, 118, "idle", wp=None)], over=[fire([(240, 900, 60), (1760, 900, 60)])], look=PEMB, cam=C("wide", "push"), name="x_noche")
X(L1(79), 1539, "muralla_rota@noon", [ladder3(560, 985, 520, 292, 16), ladder3(1410, 985, 520, 248, 16), fig(K12("jan", 40), 566, 900, 400, 288, "climb"), fig(K12("jan", 41), 1404, 860, 390, 252, "climb")] + rush("jan", 5, "muralla_rota", 720, 1240, 1060, 850, start=43, spread=.3, k=.95, wp="kilij"), under=[mass("jan", 13, 2, "muralla_rota", 300, 1620, 765, 825, 270, "idle", march="run", k=.60, vel=20)], stamps=[(["5 de agosto"], wt(79, "agosto"), 960, 110, 64)], cam=C("wide", "handheld"), gags=[("sfx", 389.2, "crowd:2", .4)], name="x_asalto5")
X(L1(80), 1539, "torre_a@noon", under=[lambda pen, t, D: pen.img.alpha_composite((lambda im: (im.putalpha(im.getchannel("A").point(lambda v: int(v * ease_io(prog(t, .30, .62))))), im)[1])(BG["torre_b@noon"](t).convert("RGBA").resize(pen.img.size))) if t > .30 else None], over=[balls([(Ab(391.85), -80, 200, 1330, 360, .30, 18)]), smoke([(1200, 720, 130), (1390, 690, 170), (1590, 720, 130)], 200, (206, 190, 160), Ab(392.15)), lambda pen, t, D: [pen.poly([(x - r_, y), (x - r_ * .2, y - r_), (x + r_, y - r_ * .3), (x + r_ * .4, y + r_ * .8)], fill=(188, 170, 138), outline=OUT, w=3) for i in range(22) for x, y, r_ in [(1250 + (i * 67) % 300 + ((i * 37) % 11 - 5) * 26 * max(0, t - .2), min(770 + (i * 13) % 60, 330 + (i * 41) % 260 + 900 * max(0, t - .2) ** 2), 14 + (i * 7) % 22)]] if t > .2 else None], cam=C("full", "handheld", None, (.66, .5)), gags=[("sfx", 392.12, "cannon:1", .6), ("sfx", 392.3, "rumble:2", .7), ("shake", 392.15, 1.0, 18)], name="x_torre")
X(L1(81), 1539, "torre_b@noon", grp("azap", [(620, 1010), (900, 1030)], "torre_b", [60, 72], "dig", 20, k=.95, wp=None, t_out=w(81, "mina", dt=.1)) + [fig(K12("azap", 24), 1240, 1000, 430, 88, "idle", route=[(1230, 860), (1330, 1040)], run=True, t0=w(81, "mina"), hz=570, eyes="wide", brow="fear", wp=None), fig(K12("azap", 25), 500, 985, 420, 100, "idle", route=[(640, 860), (420, 1040)], run=True, t0=w(81, "mina"), hz=570, eyes="wide", brow="fear", wp=None, t_in=w(81, "mina"))], over=[lambda pen, t, D: (star(pen, 930, 860, 300 * (1 - prog(t, lo(w(81, "mina", dt=.15)), lo(w(81, "mina", dt=.45)))) + 2, None, 2) if lo(w(81, "mina", dt=.12)) < t < lo(w(81, "mina", dt=.45)) else None), balls([(w(81, "mina", dt=.1), 930, 900, 930, 860, .02, 26)])], gags=[("sfx", wt(81, "mina") + .12, "rumble:3", .7), ("sfx", wt(81, "mina") + .12, "cannon:3", .6), ("shake", wt(81, "mina") + .12, .8, 18)], top=[lab(960, 110, "la mina fracasa", w(81, "fracasaron", dt=-.2), 54, box=True)], cam=C("wide", "handheld"), name="x_mina")
X(L1(82), 1539, "torre_b@sunset", [fig(K12("jan", 50 + i), x, g, 400, p, "idle", fall_at=-5, fall_back=bool(i % 2)) for i, (x, g, p) in enumerate(((420, 880, 30), (820, 915, 160), (1230, 885, 60), (1560, 900, 130)))] + [Prop3(1010, 930, 420, lambda rig, t: (rig.rod(V3(0, 0, 0), V3(.22, 1.5, 0), .012, WD_, parts=3), act3.banner(rig, V3(.22, 1.48, 0), V3(-.1, -1, 0), ((176, 40, 36), "moon", (240, 236, 226)), t * .5, .6, .46)))], top=[src(*REL, w(82, "cabos"))], cam=C("wide", "pull"), over=[smoke([(560, 760, 90), (1400, 760, 100)], 100)], name="x_miles")
CU(cut(83, "se puso"), 1539, K12("arc", 47), "alto_roto@overcast", 80, "look_far", .80, hp=-18, look=None, wp=None, eyes="wide", brow="worried", over=[lambda pen, t, D: pen.poly([(0, 0), (W, 0), (W, H), (0, H)], fill=(40, 48, 66, int(90 * prog(t, 0, D))), outline=None)], name="x_naturaleza")
X(L1(83), 1539, "cn_mar_rota@storm", over=[waves(790, 40), rainfx(120), lambda pen, t, D: (pen.poly([(1380, 0), (1330, 170), (1372, 176), (1310, 360), (1440, 150), (1392, 146), (1440, 0)], fill=(246, 246, 226), outline=None) if .7 < t < .82 or .92 < t < 1.0 else None)], cam=C("wide", "push", None, (.5, .5)), gags=[("sfx", wt(83, "se puso"), "thunder:1", .5), ("sfx", wt(83, "se puso"), "rain:9", .35)], name="x_tormenta")
X(cut(84, "y la lluvia"), 1539, "alto_roto@storm", grp("arc", [(480, 1010), (820, 1030), (1170, 1020), (1500, 1010)], "alto_roto", [62, 80, 100, 118], "rain", 48, k=1.0, look={"each": [None, "cam", None, None]}), over=[rainfx()], stamps=[(["6 de agosto"], wt(84, "agosto"), 960, 110, 64)], cam=C("wide", "push"), gags=[("sfx", 406.0, "rain:11", .4)], name="x_lluvia")
CU(L1(84), 1539, K12("arc", 49), "alto_roto@storm", 78, "rain", .74, look=None, over=[rainfx(120), lambda pen, t, D: [pen.ellipse(1120 + 14 * math.sin(i * 2 + t), 560 - ((t * 60 + i * 30) % 160), 16 + i * 3, 12 + i * 2, fill=(220, 224, 230, 70), outline=None, w=0) for i in range(5)]], top=[lab(960, 960, "mechas empapadas", w(84, "mechas"), 56, box=True)], name="x_mechas")
X(L1(85), 1539, "alto_roto@storm", [fig(K12("arc", 51), 560, 1010, 460, 66, "aim", fires=[], reload=False), fig(K12("arc", 52), 960, 1030, 470, 88, "shrug", wp=None, look="cam"), fig(K12("arc", 53), 1370, 1010, 460, 112, "idle", wp="estoque", look="cam", brow="worried")], over=[rainfx()], cam=C("full", "push"), gags=[("sfx", wt(85, "Sin fuego"), "file:click", .6), ("sfx", wt(85, "Sin fuego") + .7, "file:click", .5)], name="x_sin_fuego")
X(cut(86, "cayó"), 1539, "alto_roto@noon", grp("piq", [(560, 1020), (960, 1035), (1360, 1020)], "alto_roto", [288, 270, 252], "thrust", 150, k=1.0, off={"each": [0, .5, 1.0]}), under=mass("jan", 9, 3, "alto_roto", 640, 1260, 690, 740, 90, "idle", march="run", wp="kilij", k=.85), over=[smoke([(400, 700, 80), (1500, 700, 80)], 110)], stamps=[(["7 de agosto"], wt(86, "agosto"), 960, 110, 64)], cam=C("wide", "handheld"), gags=[("sfx", 416.8, "crowd:1", .4), ("sfx", 417.6, "swords:1", .4)], name="x_dia7")
X(L1(86), 1539, "alto_roto@noon", [fig(K12("jan", 60), 960, 985, 520, 88, "shout", wp=TRFLAG, look="cam")] + rush("jan", 6, "alto_roto", 480, 1440, 790, 1060, start=61, spread=.7, k=1.0, wp="kilij"), under=mass("jan", 10, 3, "alto_roto", 600, 1300, 690, 760, 90, "cheer", k=.85), cam=C("wide", "push", "low"), gags=[("sfx", wt(86, "cayó"), "rumble:1", .4), ("sfx", wt(86, "cayó"), "crowd:2", .4)], name="x_cae")
X(L1(87), 1539, "plaza_rota@noon", grp("piq", [(560, 1000), (800, 1020), (1110, 1020), (1370, 1000)], "plaza_rota", [74, 84, 96, 106], "hurt", 156, k=1.12, look="cam", wp={"each": ["pike", "estoque", "pike", "estoque"]}, bandage={"each": [None, True, None, True]}), under=mass("piq", 6, 3, "plaza_rota", 720, 1210, 700, 800, 90, "idle", k=.9, wp="pike"), top=[lambda pen, t, D: counter(960, 130, 4000, 600, w(87, "miles de"), w(87, "quinientos"), 120)(pen, t, D) if t < lo(w(87, "quinientos", dt=.1)) else pen.text((960, 130), "500 – 600", F("BOOKOSB.TTF", 120), fill=RED_, stroke=5, stroke_fill=(244, 234, 206)), lab(960, 232, "con vida", w(87, "con vida", dt=-.2), 46), src(*REL, w(87, "quedaban"))], cam=C("wide", "push"), name="x_quinientos")
X(L1(88), 1539, "plaza_rota@noon", [fig(K12("arc", 55), 700, 1010, 480, 62, "kneel", wp=None, bandage=True, look="cam"), fig("obispo", 1010, 990, 500, 130, "offer", look=150), fig(K12("piq", 162), 1330, 1020, 490, 112, "hurt", wp="estoque", bandage=True, look="cam")], cam=C("full", "push"), name="x_heridos")

# =================================================================== 89–99  el final
X(L1(89), 1539, "plaza_rota@noon", rush("piq", 6, "plaza_rota", 520, 1420, 800, 1060, start=164, spread=.6, k=1.0, wp={"each": ["estoque", None, "estoque"]}) + [fig(K12("piq", 171), 980, 880, 330, 268, "guard", wp="pike")], under=mass("jan", 8, 2, "plaza_rota", 640, 1280, 690, 730, 90, "shout", k=.9, wp="kilij"), over=[smoke([(360, 640, 90), (1580, 620, 100)], 130), fire([(250, 780, 50), (1700, 770, 56)])], cam=C("wide", "handheld"), gags=[("sfx", 429.9, "crowd:1", .35), ("sfx", 430.2, "synth:steps:3.6", .5)], name="f_repliegan")
X(L1(90), 1539, "plaza_rota@noon", [fig("vizcaino", 900, 1015, 520, 62, "slash", off=0, per=1.05, wp="estoque", fall_at=w(90, "murió", dt=.35), fall_back=True), fig(K12("jan", 70), 1230, 1030, 500, 238, "parry", off=0, per=1.05, wp="kilij"), fig(K12("jan", 71), 560, 985, 480, 30, "slash", off=.5, wp="kilij")], over=[sparks([(1080, 690)], 1.05), smoke([(300, 640, 90), (1640, 620, 100)], 120)], tags=[("Juan Vizcaíno", "capitán", wt(90, "Juan"))], cam=C("full", "handheld"), gags=[("sfx", 435.2, "swords:1", .4), ("sfx", 436.1, "swords:2", .4)], name="f_vizcaino")
CU(L1(91), 1539, "sarmiento_h", "plaza_rota@noon", 112, "idle", 1.05, look=[(0, 150), (.8, "cam")], wp=None, brow="focused", mouth="grit", focus=(.8, .45), name="f_vuelta")
X(cut(92, "rechazó"), 1539, "bajo@noon", [Rider3("sarmiento_h", 1060, 1010, 480, [(0, 60), (2.2, 110)], "stand", coat="white", arm="down", lean=9, look=[(0, "cam"), (1.8, 160)], hp=[(0, 4), (1.8, -14)])], cam=C("wide", "push"), over=[smoke([(380, 400, 80)], 120)], name="f_herido")
X(cut(92, "para escapar"), 1539, "bajo@noon", [Rider3("sarmiento_h", 1080, 1015, 500, 100, "stand", coat="white", ract="refuse", at=w(92, "rechazó"), look="cam"), fig(K12("arc", 57), 660, 1000, 450, 58, "offer", wp=None, look=40)], over=[rope3(548, -20, 720, 730)], cam=C("full", "push"), name="f_cuerda")
X(cut(92, "y cargó"), 1539, "bajo@noon", over=[rope3(548, -20, 660, 820, 26)], cam=C("full", "tilt_up", None, (.32, .45)), name="f_muralla")
X(L1(92), 1539, "plaza_rota@noon", [Rider3("sarmiento_h", 960, 800, 250, 90, "gallop", route=[(900, 800), (1000, 1010)], hz=584, coat="white", arm="up", look="cam", mouth="shout", brow="angry", pace=.75)] + grp("jan", [(330, 1010), (560, 1050), (1420, 1050), (1640, 1010)], "plaza_rota", [320, 300, 240, 220], "guard", 72, k=1.12, wp="kilij"), over=[smoke([(560, 760, 80), (1400, 760, 80)], 110)], cam=C("wide", "handheld", "low"), gags=[("sfx", wt(92, "y cargó"), "synth:steps:2.2", .6), ("sfx", wt(92, "y cargó"), "file:whoosh", .4), ("sfx", wt(92, "jenízaros"), "crowd:2", .4)], name="f_carga")
two(cut(93, "no se le"), 1539, "casa_cabos", ("alcaraz", "talk", {}), ("tapia", "mourn", dict(look=None)), size=.60, name="f_cabos")
X(L1(93), 1539, "plaza_rota@sunset", [Rider3(None, 1330, 985, 420, 118, "stand", coat="white"), Prop3(800, 1010, 460, lambda rig, t: act3.sword(rig, V3(0, .62, 0), V3(.10, -1, .12), .62, "estoque"))], over=[smoke([(380, 640, 90), (1560, 620, 100)], 110)], top=[cite([("«No se halla muerto ny vivo", w(93, "no se le")), ("ni saben lo que se hizo.»", w(93, "ni muerto"))], 60, 200), src(*REL, w(93, "no se le"))], cam=C("wide", "push"), name="f_cita")
X(L1(94), 1539, "bajo@sunset", grp("piq", [(800, 1010), (1080, 1030)], "bajo", [100, 112], "kneel", 176, k=1.08, wp=None, look={"each": [120, "cam"]}) + grp("jan", [(1360, 985), (560, 985)], "bajo", [150, 40], "guard", 76, k=1.1, wp="kilij") + [Prop3(940, 1045, 400, lambda rig, t: act3.sword(rig, V3(-.2, .02, 0), V3(1, .0, .3), .6, "estoque"))], cam=C("wide", "push"), name="f_rinden")
CU(L1(95), 1539, "munguia_p", "bajo@sunset", 72, "chained", .90, look="cam", brow="angry", eyes="open", mouth="grim", hp=2, name="f_no_todos")
X(cut(96, "recibió"), 1539, "cubierta@golden", [fig("munguia_p", 960, 1010, 540, 90, "chained", look="cam", brow="angry", eyes="open", hp=4)] + grp("jan", [(560, 985), (1370, 985)], "cubierta", [64, 116], "idle", 78, k=1.0, wp="spear", look={"each": [40, 140]}), tags=[("Machín de Munguía", "herido y prisionero", wt(96, "Machín"))], cam=C("full", "push"), name="f_munguia")
two(cut(96, "la libertad"), 1539, "cubierta@golden", ("munguia_p", "chained", dict(brow="angry", eyes="open", hp=0)), ("barbarroja", "talk", {}), size=.62, name="f_oferta")
ots(L1(96), 1539, "cubierta@golden", ("munguia_p", {}), ("barbarroja", "offer", dict(brow="raised", mouth="talk")), side=-1, name="f_libertad")
CU(L1(97), 1539, "munguia_p", "cubierta@golden", 88, "chained", 1.15, look="cam", brow="angry", eyes="open", mouth="grim", hy=[(0, -14), (.4, 14), (.8, -12), (1.1, 0)], hp=0, name="f_rechazo")
X(L1(98), 1539, "cubierta@sunset", [fig(K12("jan", 80), 960, 1010, 560, 96, "shout", wp="kilij", brow="sad", mouth="grim")], over=[lambda pen, t, D: pen.poly([(0, 0), (W, 0), (W, H), (0, H)], fill=(30, 10, 14, int(255 * ease_io(prog(t, .75, 1.15)))), outline=None)], cam=C("full", "push", "low"), gags=[("sfx", 473.7, "file:whoosh", .5)], name="f_decapitado")
X(L1(99), 1539, "cubierta@sunset", [fig("obispo", 960, 1000, 540, 88, "bless", look="cam", brow="sad")] + grp("cau", [(520, 1020), (700, 985), (1230, 985), (1430, 1020)], "cubierta", [52, 66, 116, 128], "pray", 0, k=.92, wp=None), tags=[("Jeremías", "obispo", wt(99, "Jeremías"))], cam=C("full", "push"), name="f_obispo")

# =================================================================== 100–110  los cautivos
hostx(L1(100), "think", .90, 72, name="host_cuantos")
hostx(L1(101), "shrug", .78, 92, name="host_coinciden")
X(L1(102), NOW, "parch", top=[f for i, (n_, wd_, lb_) in enumerate(((100, "cien", "≈ 100"), (200, "doscientos", "200"), (400, "cuatrocientos", "400"), (800, "ochocientos", "800"))) for f in (dots(330 + i * 420, 560, n_ // 10, 8, 14, 42, [RED_, (206, 120, 60), (60, 90, 96), (110, 70, 110)][i], w(102, wd_, dt=-.1), .5), lab(330 + i * 420, 260, lb_, w(102, wd_, dt=-.1), 76))] + [bt(["¿cuántos sobrevivieron?"], Ab(0), 60, 120, False), lab(960, 960, "1 punto = 10 prisioneros", Ab(0), 42)], name="p_cifras")
X(L1(103), 1539, "playa@overcast", grp("jan", [(360, 1020), (660, 1035), (980, 1025), (1300, 1035), (1600, 1020)], "playa", [66, 78, 90, 102, 114], "shout", 84, k=.95, wp="kilij", look="cam", bandage={"each": [None, True, None, None, True]}), under=mass("jan", 14, 3, "playa", 0, 1920, 790, 900, 90, "shout", k=.85, wp="kilij"), cam=C("wide", "handheld", "low"), gags=[("sfx", 487.8, "crowd:1", .4), ("sfx", 490.2, "crowd:2", .4)], name="p_vengarse")
X(L1(104), 1539, "tienda", [fig("barbarroja", 700, 1015, 590, 50, "give", at=.8, look=60), fig(K12("jan", 90), 1180, 1010, 570, 138, "offer", wp=None, look=140), fig(K12("jan", 91), 1430, 985, 540, 128, "idle", wp="kilij", look=150)], over=[lambda pen, t, D: coin_stack(pen, 960, 1030, int(1 + 11 * ease_io(prog(t, lo(w(104, "pagar")), lo(w(104, "ducados"))))), 2.0)], top=[counter(960, 130, 0, 5000, w(104, "cinco mil"), w(104, "ducados"), 80, suf=" ducados", box=True)], gags=[("sfx", wt(104, "cinco mil"), "file:ting", .4)], cam=C("full", "push"), name="p_paga")
X(L1(105), 1539, "bajo@overcast", [fig(K12("cau", i), x, g, h, 90, "idle", route=[(x, g), (x + 60, g + 190)], hz=540, carry="chained", per=1.5, look=lk, seed=i * .2) for i, (x, g, h, lk) in enumerate(((880, 850, 330, "cam"), (1010, 820, 300, 110), (800, 790, 270, 70), (940, 760, 240, "cam")))] + [fig(K12("azap", 30), 560, 980, 470, 60, "idle", wp="spear", look=80)], cam=C("wide", "push"), gags=[("sfx", 501.0, "file:clank", .3), ("sfx", 502.2, "file:clank", .3)], name="p_esclavos")
X(cut(106, "o encerrados"), 1540, "cubierta@noon", [fig(K12("gal", i), x, g, H12("cubierta", g, 1.0) * .98, p, "row", seed=0.0, off=0, look=lk) for i, (x, g, p, lk) in enumerate(((520, 800, 62, None), (690, 730, 66, None), (400, 900, 58, "cam"), (1400, 800, 118, None), (1230, 730, 114, None), (1520, 900, 122, "cam")))] + [fig(K12("lev", 20), 960, 960, 500, 90, "shout", wp=None, look="cam")], over=[lambda pen, t, D: [pen.line([(x0, y0), (x1 + (40 if x1 > 960 else -40) * math.sin(t * 2.4), y1 - 30 * math.cos(t * 2.4))], (150, 110, 70), 13) for x0, y0, x1, y1 in ((560, 640, 60, 760), (1360, 640, 1860, 760), (470, 720, -40, 900), (1450, 720, 1960, 900))]], cam=C("wide", "push"), gags=[("sfx", 504.2, "file:creak", .4), ("sfx", 506.0, "file:creak", .35)], name="p_galeras")
X(L1(106), 1540, "prision12", [fig(K12("cau", 10), 700, 985, 460, 66, "sit", seat=.16, eyes="sad", brow="sad", grip=False, look="cam"), fig(K12("cau", 11), 1210, 1000, 480, 112, "chained", look="cam")], cam=C("full", "push"), top=[lab(960, 110, "Constantinopla", w(106, "Constantinopla"), 54, box=True)], name="p_encerrados")
two(cut(107, "para negociar"), 1540, "palacio", ("carlosV", "point", dict(say=True, el=.72)), ("gallego", "bow", {}), size=.58, focus=(.5, .4), tags=[("Juan Gallego", "enviado de Carlos V", wt(107, "Juan Gallego"))], stamps=[(["marzo de 1540"], wt(107, "marzo"), 960, 100, 52)], name="p_carlos")
X(cut(107, "ofreciendo"), 1540, "topkapi", [fig("gallego", 660, 1010, 560, 46, "give", at=.5, look=60), fig("soliman", 1260, 970, 570, 124, "proud", look=130), fig(K12("jan", 93), 1580, 985, 540, 118, "idle", wp="spear")], cam=C("full", "push"), name="p_negociar")
X(L1(107), 1540, "parch", top=[lambda pen, t, D: [coin_stack(pen, x, 700, max(1, int(n_ * ease_io(prog(t, 0.1, lo(w(107, "cuarenta")))))), 3.0) for x, n_ in ((660, 15), (960, 20), (1260, 15))], lab(960, 230, "30 – 40 ducados de oro", w(107, "treinta"), 78), lab(960, 880, "por persona", w(107, "persona", dt=-.2), 54)], gags=[("sfx", wt(107, "treinta"), "file:ting", .4)], name="p_ducados")
X(L1(108), 1545, "prision12", [Prop3(960, 930, 560, lambda rig, t: [rig.op_ell(V3(-.5 + i * .09, .02 + .02 * (i % 2), 0), rig.h * .022, rig.h * .015, (110, 112, 120), OUT, rig.lw) for i in range(12)] if rig.begin(0) else None)], cam=C("wide", "push"), name="p_nunca")
CU(cut(109, "todavía"), 1556, K12("cau", 14), "prision12", 70, "idle", .88, look=[(0, 30), (1.4, "cam")], eyes="sad", brow="sad", name="p_testimonio")
X(L1(109), 1556, "constantinopla@sunset", [fig(K12("cau", 15), 640, 1030, 500, 284, "idle"), fig(K12("cau", 16), 1010, 1040, 510, 272, "idle"), fig(K12("cau", 17), 1350, 1030, 500, 70, "mourn")], under=[lambda pen, t, D: pen.poly([(-40, 890), (W + 40, 880), (W + 40, H + 40), (-40, H + 40)], fill=(120, 84, 70), outline=OUT, w=4)], stamps=[(["1556"], wt(109, "1556"), 960, 110, 70)], cam=C("wide", "push"), name="p_1556")
X(cut(110, "lograron"), 1545, "mar12@bluehour", [Galley(960, 780, 430, 64, v=0, masts=1, flag=None, turk=False, band=(90, 70, 50), oars=6)], under=moonlight(1500, 190), over=[waves(520, 50)], look=PLAIN, top=[lab(960, 130, "seis años después", w(110, "seis"), 54, box=True)], cam=C("wide", "push"), name="p_huida")
X(L1(110), 1545, "mesina@dawn", rush("cau", 6, "mesina", 460, 1460, 800, 1050, start=20, spread=.3, k=.95, wp=None) + [fig(K12("cau", 28), 960, 985, 500, 88, "cheer", look="cam")], under=[lambda pen, t, D: Galley(960, 730, 520, 72, masts=1, furled=True, flag=None, turk=False, band=(90, 70, 50), oars=6, row=False).draw(pen, t, D, "dawn")], top=[lab(960, 130, "25 llegan a Mesina", w(110, "Mesina", dt=-.3), 56, box=True)], cam=C("wide", "push"), name="p_mesina")

# =================================================================== 111–120  el coste y la fama
hostx(L1(111), "talk", .80, 84, name="host_pregunta")
_B = [("cifra repetida", 20000, 20000, w(112, "veinte mil"), RED_), ("«a dicho de turcos»", 20000, 25000, w(113, "veinte y"), (60, 90, 96)), ("otras crónicas", 15000, 17000, w(115, "quince"), (206, 150, 70)), ("Andrea Doria", 3000, 3000, w(115, "mucho menor", dt=-.3), (70, 92, 130))]
X(L1(112), NOW, "parch", top=[bt(["¿cuántos murieron?"], Ab(L0(112) + .1), 60, 120, False), bars12(_B, vmax=26000, w_=820, x=640)], name="v_veinte")
X(L1(113), NOW, "parch", top=[bt(["¿cuántos murieron?"], Ab(0), 60, 120, False), bars12([(a, b, c_, Ab(0), e) if i < 1 else (a, b, c_, d_, e) for i, (a, b, c_, d_, e) in enumerate(_B)], vmax=26000, w_=820, x=640), src(*REL, w(113, "relato"))], name="v_turcos")
hostx(L1(114), "refuse", .85, 90, at=.2, name="host_prudentes")
X(L1(115), NOW, "parch", top=[bt(["¿cuántos murieron?"], Ab(0), 60, 120, False), bars12([(a, b, c_, Ab(0), e) if i < 2 else (a, b, c_, d_, e) for i, (a, b, c_, d_, e) in enumerate(_B)], vmax=26000, w_=820, x=640), src("Informe de Andrea Doria", "según Laiglesia, 1906 · citado por Floristán, 2023", w(115, "Andrea"))], name="v_doria")
hostx(L1(116), "shrug", .78, 80, name="host_exacto")
X(L1(117), 1539, "alto_roto@golden", [fig(K12("piq", 180), 960, 1020, 520, 270, "guard", wp="pike")], under=mass("jan", 11, 4, "alto_roto", 560, 1380, 690, 800, 90, "idle", k=.9, wp="kilij"), over=[smoke([(380, 700, 80), (1560, 700, 80)], 100)], cam=C("wide", "push", "low"), name="v_caro")
X(L1(118), 1539, ("map", "adriatico12"), over=[pls(CNA[0], CNA[1], Ab(L0(118)))] + [lambda pen, t, D, r_=r_: (pen.ellipse(CNA[0], CNA[1], 1500 * u_, 1000 * u_, fill=None, outline=(176, 40, 36, int(190 * (1 - u_))), w=7) if (u_ := ((t * .42 + r_) % 1)) > .02 and t > .8 else None) for r_ in (0, .33, .66)], cam=C("wide", "pull", None, (.48, .4)), name="v_europa")
X(L1(119), 1540, "venecia@morning", [fig(K12("civ", 10), 960, 1000, 560, 88, "read", look=None, mouth="open"), fig(K12("ven", 4), 480, 1020, 560, 46, "idle", look=40, mouth="smile"), fig(K12("civ", 7), 690, 985, 530, 58, "idle", look=50, mouth="smile"), fig(K12("civ", 8), 1250, 985, 540, 124, "idle", look=130, mouth="smile"), fig(K12("ven", 5), 1470, 1025, 560, 132, "idle", look=140)], cam=C("full", "push"), top=[lab(960, 130, "poemas y canciones", w(119, "canciones", dt=-.2), 54, box=True)], name="v_poetas")
X(cut(120, "hasta que"), 1600, "cn_mar_sf@golden", [Galley(500, 890, 480, 26, v=14), Galley(1540, 950, 480, 160, v=-10, seed=.4)], over=[waves(790, 40), tflag("turk")], top=[lab(960, 110, "en manos otomanas", w(120, "manos"), 54, box=True)], cam=C("wide", "push", None, (.5, .5)), name="v_otomanas")
X(L1(120), 1687, "cn_mar_sf@morning", [Galley(480, 890, 520, 30, v=14, turk=False, band=(150, 110, 50), flag=((176, 40, 36), "lion", GOLD), fire_at=[Ab(wt(120, "tomaron"))]), Galley(1530, 950, 500, 152, v=-10, turk=False, band=(150, 110, 50), flag=((176, 40, 36), "lion", GOLD), seed=.5)], over=[waves(790, 40), tflag("ven")], stamps=[(["1687 · Venecia"], wt(120, "1687"), 960, 110, 62)], cam=C("wide", "push", None, (.5, .5)), gags=[("sfx", wt(120, "tomaron"), "cannon:1", .35)], name="v_1687")

# =================================================================== 121–134  ¿es justa la comparación?
hostx(L1(121), "talk", .80, 76, name="host_titulo")
X(L1(122), [GR, Y9], soft("muralla_rota@golden", (.5, .4), 1.5, 8), [fig("leonidas", 560, 1750, 1360, 70, "idle", look="cam", wp=None, pitch=4), fig("sarmiento", 1380, 1740, 1350, 110, "idle", look="cam", wp=None, pitch=4, brow="focused")], cam=("extreme_wide", "push"), top=[bt(["¿las Termópilas españolas?"], w(122, "Termópilas"), 64, 960)], name="j_dos")
hostx(L1(123), "point", .85, 64, name="host_diferencias")
X(L1(124), GR, "termopilas@morning", [fig("leonidas", 900, 1025, 500, 88, "shieldwall", look="cam")] + grp("esp", [(560, 1010), (730, 985), (1080, 985)], "termopilas", [80, 84, 92], "shieldwall", 10, k=1.0), under=mass("teb", 5, 3, "termopilas", 660, 900, 720, 790, 270, "idle", march="walk", vel=14, k=.8), top=[lab(1480, 200, "un paso que defender", w(124, "un paso"), 50, box=True)], cam=C("wide", "push", "low"), name="j_paso")
X(L1(125), 1539, "cn_aerea@overcast", over=[route([(1500, 220), (1180, 300), (960, 330)], .5, 1.5, (40, 96, 92)), route([(380, 900), (560, 700), (700, 520)], .8, 1.8, (40, 96, 92)), route([(1780, 700), (1500, 640), (1300, 560)], 1.1, 2.1, (40, 96, 92)), route([(260, 200), (420, 190), (560, 200)], 1.3, 2.3, (40, 96, 92))], cam=C("wide", "push", None, (.42, .42)), top=[lab(1440, 930, "ni paso, ni ejército", w(125, "ni un"), 52, box=True)], name="j_sin_paso")
X(L1(126), 1539, "adarve@sunset", [fig("sarmiento", 820, 1030, 560, [(0, 300), (2.6, 300), (3.4, 78)], "idle", wp=None, look=[(0, 310), (2.6, 310), (3.4, "cam")], brow="sad"), fig(K12("piq", 184), 1080, 960, 440, 290, "idle")], cam=C("full", "push"), name="j_solos")
X(L1(127), NOW, "parch", top=[lambda pen, t, D: pen.text((960, 480), f"{int(round(lerp(30, 130, ease_io(prog(t, lo(w(127, 'inflado', dt=-1.2)), lo(w(127, 'inflado', dt=.6)))))))}.000", F("BOOKOSB.TTF", 110 + 90 * ease_io(prog(t, lo(w(127, "inflado", dt=-1.2)), lo(w(127, "inflado", dt=.6))))), fill=RED_), lab(960, 680, "el mismo ejército, según quién lo cuente", w(127, "otros", dt=.1), 50)], gags=[("sfx", wt(127, "inflado"), "file:pop", .3)], name="j_inflado")
hostx(L1(128), "talk", .92, 88, name="host_esencial")
X(L1(129), 1539, "campo_turco@golden", grp("piq", [(560, 1040), (860, 1055), (1150, 1050), (1430, 1035)], "campo_turco", [276, 272, 268, 264], "guard", 186, k=1.0), under=mass("jan", 20, 7, "campo_turco", -20, 1940, 640, 880, 90, "idle", k=.8, march="walk", vel=10), cam=C("wide", "push", "low"), name="j_punado")
ots(L1(130), 1539, "alto@golden", ("renegado", {}), ("sarmiento", "refuse", dict(at=w(130, "rechazada", dt=-.2), wp=None)), side=1, name="j_rechazo")
X(L1(131), 1539, "plaza_rota@sunset", [fig(K12("piq", 190), 960, 1020, 540, 90, "guard", wp="estoque", bandage=True, dirt=True, look="cam")] + grp("jan", [(360, 985), (600, 930), (1330, 930), (1570, 985)], "plaza_rota", [30, 46, 134, 150], "guard", 95, k=1.1, wp="kilij"), over=[smoke([(300, 640, 90), (1640, 620, 100)], 120)], cam=C("full", "push"), name="j_ultimo")
X(L1(132), [GR, Y9], soft("termopilas@golden", (.45, .5), 1.3, 5), [fig("leonidas", 520, 1270, 960, 74, "guard", look="cam", wp="spear", ang=14), fig(K12("esp", 12), 210, 1210, 860, 70, "guard", wp="spear", ang=14, t_in=.1), fig("sarmiento", 1370, 1270, 960, 106, "guard", look="cam", wp="estoque", t_in=w(132, "los soldados")), fig(K12("piq", 192), 1710, 1210, 860, 110, "guard", wp="pike", ang=14, t_in=w(132, "los soldados", dt=.2))], cam=("extreme_wide", "push"), name="j_como")
CU(cut(133, "de Leónidas"), 1539, "sarmiento", "cn_mar@sunset", 76, "idle", .92, look="cam", wp=None, brow="sad", name="j_dura")
X(L1(133), [GR, NOW], "termopilas@noon", [Prop3(960, 1010, 640, lambda rig, t: (act3.slab(rig, V3(0, 0, 0), .62, .34, .50, (206, 200, 188)), None)), fig("leonidas_b", 960, 800, 480, 78, "proud", wp="spear"), fig("amiga", 470, 1030, 460, 40, "point", el=.95, look=30), fig("amigo", 1440, 1030, 470, 140, "look_far", look=140), fig(K12("tur", 5), 1640, 1010, 450, 130, "idle", look=140)], cam=C("full", "push"), name="j_estatua")
X(L1(134), 1539, "adarve@overcast", [fig("sarmiento", 960, 1030, 560, 84, "idle", look="cam", wp=None, brow="sad", t_out=w(134, "casi nadie", dt=.2)), fig(K12("piq", 195), 660, 985, 480, 76, "idle", look="cam", t_out=w(134, "casi nadie", dt=-.1)), fig(K12("arc", 60), 1240, 1000, 490, 100, "idle", look="cam", t_out=w(134, "casi nadie", dt=.0))], cam=C("full", "push"), name="j_nadie")

# =================================================================== 135–142  hoy y cierre
X(L1(135), NOW, "herceg_hoy@golden", [fig(K12("tur", 10), 760, 800, 300, 90, "idle", route=[(760, 790), (840, 1010)], hz=555, look="cam", mouth="smile"), fig(K12("tur", 11), 960, 760, 260, 90, "idle", route=[(940, 770), (1080, 1020)], hz=555, look=70, mouth="smile"), fig(K12("tur", 13), 640, 985, 430, 280, "idle", route=[(640, 985), (760, 760)], hz=555)], cam=C("wide", "push"), name="h_ciudad")
X(cut(136, "en el verano"), NOW, "herceg_hoy@morning", [fig("amiga", 700, 1015, 480, 74, "look_far", look=60), fig("amigo", 1010, 1030, 490, 96, "talk", look=120), fig(K12("tur", 14), 880, 780, 260, 90, "idle", route=[(880, 760), (930, 900)], hz=555, per=1.3)], cam=C("full", "push"), name="h_calles")
X(L1(136), [NOW, Y9], "herceg_hoy@sunset", [fig("amiga", 640, 1030, 480, 290, "idle", wp=None), fig("amigo", 860, 1040, 490, 280, "idle", wp=None)] + [fig(K12("piq", 200 + i), x, g, h, 90, "idle", look="cam", t_in=w(136, "unos miles", dt=i * .12), seed=i * .2) for i, (x, g, h) in enumerate(((620, 800, 260), (760, 780, 240), (900, 770, 230), (1030, 780, 240), (1150, 800, 256)))], over=[], cam=C("wide", "push"), name="h_recuerdo")
hostx(L1(137), "talk", .82, 88, name="host_habias")
hostx(L1(138), "think", .95, 74, name="host_crees")
X(L1(139), NOW, "parch", top=lambda pen, t, D: [comment(pen, 960, 360 + k * 180, prog(t, .05 + k * .25, .3 + k * .25), k) for k in range(3)], name="z_comentarios")
X(cut(140, "y compártelo"), NOW, "estudio12", [fig("host", 760, 1030, 600, 80, "thumbs", look="cam"), fig("amiga", 1270, 1035, 570, 106, "thumbs", look="cam")], over=[heart(1010, 560, 80, w(140, "me gusta"))], cam=C("full", "push"), key="interior", name="z_gusta")
X(L1(140), 1539, "adarve@golden", [fig("sarmiento_b", 960, 1030, 560, 88, "idle", look="cam", wp=None, brow="focused"), fig("munguia", 640, 1000, 520, 74, "idle", look="cam", brow="focused"), fig("vizcaino", 1270, 1010, 520, 104, "idle", look="cam", brow="focused")] + [fig(K12("piq", 210), 800, 900, 400, 84, "idle", wp=SPFLAG)], cam=C("full", "push"), name="z_olvido")
X(cut(141, "aquí tienes"), 1539, "alto@golden", grp("piq", [(420, 1010), (720, 1030), (1040, 1030), (1360, 1015)], "alto", [64, 72, 80, 88], "guard", 214, k=1.0), under=mass("piq", 12, 4, "alto", 160, 1760, 720, 850, 84, "idle", k=.9), cam=C("wide", "push"), name="z_tercio")
hostx(L1(141), "point", .78, 58, name="host_video")
X(TOTAL_VO + 1.6, 1539, "cn_mar@sunset", [Galley(420, 890, 480, 30, v=10, turk=False, band=(60, 80, 120), flag=((240, 236, 226), "aspa", RED_))], over=[waves(790, 40)], top=[bt(["LOS TERCIOS"], w(142, "Los Tercios"), 110, 170)], cam=C("wide", "pull", None, (.5, .5)), name="fin")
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
    sheet.save(os.path.join(HERE, "qc", f"ep12_{part}.jpg"), quality=86)


def mux():
    import audio12
    lst = os.path.join(BUILD, "segs_all.txt")
    with open(lst, "w") as f:
        for s in SC: f.write(f"file '{s['id']}.mp4'\n")
    wav = os.path.join(BUILD, "mix_all.wav"); audio12.build(wav, SC, TOTAL)
    out = os.path.join(EP, "11_EXPORT", "EP012_castelnuovo_v01.mp4"); tmp = out + ".tmp.mp4"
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
