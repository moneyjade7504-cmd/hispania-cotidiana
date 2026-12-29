# -*- coding: utf-8 -*-
"""EP022 «Los rezagados» — shot table, QC stills, render and mux (v5 system: 1525 wardrobe + armour (ren), warhorses and
riders (horse), gunpowder acts (actions3: arquebus cycle, pikes, sappers, cannon), Pavía/Mirabello/Madrid/Bidasoa plates
(world25), real-geography maps (geomap), chapter cards and name tags).
    python ep22.py list
    python ep22.py stills P0 | all            -> qc/ep9_<part>.jpg (3 frames per shot)
    python ep22.py render [--jobs N] [--part P0] [--force]
    python ep22.py mux                        -> 11_EXPORT/EP022_rezagados_v01.mp4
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


# =================================================================== v22 DSL additions (spliced after dsl21 by build22.py)
import cast22, world22, gym22
from cast22 import K12
from gym15 import pack
from gym22 import molino22, molinos22, cama22, paja22, camilla22, fuego22, tienda22, utiles22, Mula22
world12.IND.update({"estudio22": None})
def hostx(end, act="talk", size=.80, psi=84, bg="estudio22", **k): return CU(end, 2026, "host", bg, psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))
OPEN.update({"camino22": ("hierba",), "atras22": ("hierba",), "galilea22": ("hierba",), "cuartel22": (), "flojo22": (), "palantia22": ("hierba",), "rastrojo22": ("hierba",), "puerta22": (), "trigal22": (), "carrhae22": (), "media22": ("hierba",)})
BB.update({"mun22": (-9, 24.335, 50, 50.665), "or22": (30.961, 32, 52.039, 41.5), "gali22": (34.031, 32.2, 36.569, 33.4), "cel22": (-5.962, 40.6, -.238, 43.0)})
F21.update({"galilea22": .95, "palantia22": .98, "trigal22": .96, "media22": .96, "atras22": .98, "cuartel22": .98, "flojo22": .98, "puerta22": .98})
JOS = lambda c: ("Flavio Josefo, «La guerra de los judíos»", c); VEG = lambda c: ("Vegecio, «Compendio de técnica militar»", c); DIG = ("Digesto", "49, 16"); API = lambda c: ("Apiano, «Sobre Iberia»", c); CRA = ("Plutarco, «Vida de Craso»", "27-28"); ANT = ("Plutarco, «Vida de Antonio»", "45-47")
def PKS(s="s70"): return dict(post=pack(s), L=(.15, .13, .50), fistL=True, sh=None, wp=None)
def anda(who, x0, g0, x1, g1, bg, k=1.0, **kw): return pj(who, x1, g1, bg, 90, "idle", k, route=[(x0, g0), (x1, g1)], hz=_hz(bg), **dict(dict(look="cam"), **kw))
def columna(kind, bg, n=3, filas=3, g0=560, g1=1030, ancho=250, start=0, k=1.0, cx=960, hueco=70, s="s70", pk=True, **kw):
    """the column comes down the road toward us, rank after rank, all in step"""
    out = []
    for r_ in range(filas):
        for c in range(n):
            u = c - (n - 1) / 2; a = g0 - 0 + r_ * hueco; b = min(1075, g1 + r_ * hueco * .4); f0 = (a - _hz(bg)) / (1030 - _hz(bg)); f1 = (b - _hz(bg)) / (1030 - _hz(bg)); out.append(anda(K12(kind, start + r_ * n + c), cx + u * ancho * f0, a, cx + u * ancho * f1, b, bg, k, seed=.0, **{**(PKS(s) if pk else {}), **kw}))
    return out
def lejos(kind, bg, cols=3, rows=5, x0=880, x1=1040, g0=490, g1=560, psi=270, **kw): return mass(kind, cols, rows, bg, x0, x1, g0, g1, psi, "idle", march=True, **dict(dict(vel=8, k=.9), **kw))
def jin_e(who, x, g, bg, psi=66, k=.9, x1=None, g1=None, **kw): return Rider3(who, x if x1 is None else x1, g if g1 is None else g1, H12(bg, g if g1 is None else g1, k), psi, kw.pop("gait", "walk"), **dict(dict(wp=None, look="cam", hz=_hz(bg), coat="bay", cloth=(150, 60, 50), route=None if x1 is None else [(x, g), (x1, g1)]), **kw))
FIEBRE = dict(ract="enfermo22", lean=20, hp=24, eyes="half", brow="sad", mouth="open", dirt=True)
def mula(x, g, bg, psi=70, k=.95, x1=None, g1=None, **kw): X_, G_ = (x, g) if x1 is None else (x1, g1); return Mula22(X_, G_, H12(bg, G_, k), psi, **dict(dict(hz=_hz(bg), route=None if x1 is None else [(x, g), (x1, g1)]), **kw))
def cosas(L): return [cosa(fn, x, g, bg, k, **kw) for fn, x, g, bg, k, kw in L]
def mini22(pen, x, y, s, c=(176, 44, 40), caballo=False):
    if caballo: pen.poly([(x - s * .9, y + s * .1), (x - s * .5, y - s * .35), (x + s * .4, y - s * .35), (x + s * .7, y - s * .9), (x + s * 1.1, y - s * .7), (x + s * .8, y - s * .1), (x + s * .7, y + s * .9), (x + s * .4, y + s * .9), (x + s * .3, y + s * .2), (x - s * .4, y + s * .2), (x - s * .5, y + s * .9), (x - s * .8, y + s * .9)], fill=c, outline=OUT, w=3.4); pen.ellipse(x, y - s * .95, s * .34, s * .34, fill=(226, 180, 140), outline=OUT, w=3); return
    pen.poly([(x - s * .62, y - s), (x + s * .62, y - s), (x + s * .62, y + s), (x - s * .62, y + s)], fill=c, outline=OUT, w=3.6); pen.ellipse(x, y, s * .24, s * .24, fill=(222, 176, 84), outline=OUT, w=2.6); pen.ellipse(x, y - s * 1.32, s * .36, s * .36, fill=(176, 182, 192), outline=OUT, w=3)
def cuerda22(hueco=None, frena=None, choca=None, estira=None, y=500):
    """the column on paper: a gap opens, the next one brakes, another bumps, and it becomes a stretched rope"""
    r = random.Random(8); J = [(r.uniform(-1, 1), r.uniform(-1, 1)) for _ in range(60)]
    def f(pen, t, D):
        q = lambda a, d=.6: 0 if a is None else ease_io(prog(t, lo(a), lo(a) + d)); h, fr, ch, es = q(hueco), q(frena), q(choca, .35), q(estira, 2.2); pen.line([(60, y + 150), (1860, y + 150)], (170, 140, 96), 8)
        for c in range(15):
            x = 1560 - c * 74
            if c == 6: x -= 62 * h
            if c > 6: x -= 62 * h * (1 if c > 6 else 0) + 10 * fr
            if c == 8: x += 34 * ch * (1 - es)
            x += es * ((7 - c) * 40 + (-60 if c in (3, 4) else 0) + (70 if c in (9, 10) else 0) + (-110 if c > 12 else 0)); x += 3 * math.sin(t * 5 + c) * (1 - fr)
            for k in range(3): j = J[c * 3 + k]; mini22(pen, x + es * j[0] * 26, y - 100 + k * 92 + es * j[1] * 34, 28, (176, 44, 40) if c != 6 else (206, 140, 60))
        if ch > .3 and es < .3: [pen.line([(1560 - 8 * 74 + 10 + 40 * math.cos(a), y - 190 + 26 * math.sin(a)), (1560 - 8 * 74 + 10 + 74 * math.cos(a), y - 190 + 50 * math.sin(a))], RED_, 8) for a in np_lin(3.4, 6.0, 5)]
    return f
def orden22(ats, y=520, hi=None):
    """Vespasian's order of march on paper: four bodies, the head of the column at the right"""
    B = [(1650, "exploradores", (120, 134, 84), 6, True), (1270, "camineros", (176, 130, 74), 6, False), (820, "legiones", (176, 44, 40), 15, False), (290, "retaguardia", (60, 92, 130), 10, True)]
    def f(pen, t, D):
        pen.line([(60, y + 120), (1860, y + 120)], (170, 140, 96), 10); pen.poly([(1890, y + 120), (1850, y + 98), (1850, y + 142)], fill=(170, 140, 96), outline=None, w=0)
        for (x, s, c, n, cab), a in zip(B, ats):
            if a is None: continue
            u = ease_out(prog(t, lo(a), lo(a) + .45))
            if u < .03: continue
            cols = (n + 2) // 3
            for i in range(n): mini22(pen, x + (i // 3 - (cols - 1) / 2) * 76 - 500 * (1 - u), y - 90 + (i % 3) * 84 + 2 * math.sin(t * 5 + i), 25, c, cab and i % 3 != 1)
            pen.text((x, y + 190), s, F("BOOKOSB.TTF", 50), fill=RED_ if hi and t > lo(hi) and s == "retaguardia" else PAPER, stroke=6, stroke_fill=(246, 234, 204))
    return f
def toque22(n, at):
    """the trumpet calls counted"""
    def f(pen, t, D):
        for i in range(3):
            on = i < n - 1 or (i == n - 1 and t > lo(at)); u = 1 + (.35 * math.exp(-max(0, t - lo(at)) * 5) if i == n - 1 and on else 0); x = 170 + i * 150; pen.ellipse(x, 140, 60 * u, 60 * u, fill=(196, 60, 50) if on else (246, 238, 214), outline=OUT, w=6); pen.text((x, 140), str(i + 1), F("BOOKOSB.TTF", int(74 * u)), fill=(250, 240, 214) if on else (190, 170, 140))
    return f
def util22(kind, x, y, s, at, txt=None):
    """the tools of Josephus on paper"""
    MA, HI = (166, 118, 72), (140, 146, 158)
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .35)) * s
        if u < .06 * s: return
        P = lambda L: [(x + a * u, y + b * u) for a, b in L]; pl = lambda L, c: pen.poly(P(L), fill=c, outline=OUT, w=5)
        if kind == "sierra": pl([(-.9, -.1), (.9, -.1), (.9, .12)] + [(.9 - i * .1, .12 + (.12 if i % 2 else 0)) for i in range(1, 19)], HI); [pl([(a - .07, -.5), (a + .07, -.5), (a + .07, .2), (a - .07, .2)], MA) for a in (-.9, .9)]; pen.line(P([(-.9, -.44), (.9, -.44)]), OUT, 8)
        elif kind == "cesta": pl([(-.7, -.3), (.7, -.3), (.5, .7), (-.5, .7)], (200, 158, 96)); [pen.line(P([(-.66 + .04 * i, -.1 + .2 * i), (.66 - .04 * i, -.1 + .2 * i)]), (150, 108, 62), 5) for i in range(4)]; pen.line(P([(-.6, -.3), (-.4, -.75), (0, -.9), (.4, -.75), (.6, -.3)]), OUT, 14); pen.line(P([(-.6, -.3), (-.4, -.75), (0, -.9), (.4, -.75), (.6, -.3)]), (180, 136, 80), 8)
        elif kind == "pico": pl([(-.08, -.6), (.08, -.6), (.1, .9), (-.1, .9)], MA); pl([(-.95, -.35), (-.4, -.72), (0, -.8), (.4, -.72), (.95, -.35), (.4, -.52), (0, -.58), (-.4, -.52)], HI)
        elif kind == "hacha": pl([(-.08, -.8), (.08, -.8), (.1, .9), (-.1, .9)], MA); pl([(.06, -.7), (.6, -.86), (.74, -.45), (.6, -.05), (.06, -.25)], HI); pl([(-.06, -.62), (-.34, -.58), (-.34, -.36), (-.06, -.32)], HI)
        elif kind == "correa": Q = P([(.5 * math.cos(a) * (1 - a * .05), .5 * math.sin(a) * (1 - a * .05)) for a in np_lin(0, 11, 60)] + [(.5, .3), (.9, .6)]); pen.line(Q, OUT, .17 * u); pen.line(Q, (150, 96, 58), .10 * u)
        elif kind == "gancho": Q = P([(0, -.8), (0, .2)] + [(-.3 + .3 * math.cos(a), .2 + .35 * math.sin(a)) for a in np_lin(0, 3.6, 16)]); pen.line(Q, OUT, .24 * u); pen.line(Q, HI, .15 * u)
        elif kind == "pan": [(pen.ellipse(x + a * u, y + b * u, .42 * u, .30 * u, fill=(206, 150, 84), outline=OUT, w=5), pen.line([(x + (a - .2) * u, y + (b - .06) * u), (x + (a + .2) * u, y + (b - .06) * u)], (150, 100, 56), 6), pen.line([(x + a * u, y + (b - .2) * u), (x + a * u, y + (b + .12) * u)], (150, 100, 56), 6)) for a, b in ((-.46, .3), (.46, .3), (0, -.2))]
        if txt: pen.text((x, y + s * 1.28), txt, F("BOOKOSB.TTF", max(8, int(44 * u / s))), fill=PAPER, stroke=5, stroke_fill=(246, 234, 204))
    return f
def sandalia22(x, y, s, at=-9, rota=None):
    """a caliga seen from the side: hobnails, straps; at `rota` a strap snaps"""
    CU_, CL = (150, 96, 56), (120, 74, 44)
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .4))
        if u < .03: return
        k = 0 if rota is None else back_out(prog(t, lo(rota), lo(rota) + .3)); P = lambda L: [(x + a * s, y + b * s + 300 * (1 - u)) for a, b in L]; piel = (222, 172, 130)
        pen.poly(P([(-.62, .30), (-.70, 0), (-.60, -.30), (-.62, -1.3), (-.12, -1.3), (-.10, -.44), (.18, -.22), (.62, -.02), (.92, .12), (.96, .30)]), fill=piel, outline=OUT, w=7); [pen.line(P([(.82 - i * .07, .30), (.84 - i * .07, .18)]), (170, 120, 90), 4) for i in range(3)]; pen.poly(P([(-.72, .30), (1.0, .30), (.98, .44), (-.70, .46)]), fill=CL, outline=OUT, w=7); [pen.ellipse(x + (-.6 + i * .16) * s, y + .47 * s + 300 * (1 - u), .04 * s, .035 * s, fill=(150, 154, 164), outline=OUT, w=3) for i in range(10)]
        for i, L in enumerate(([(-.70, .28), (-.52, -.10), (-.10, -.40)], [(-.30, .30), (-.20, -.10), (-.08, -.44)], [(.10, .30), (.14, .0), (.0, -.32)], [(.44, .30), (.42, .06), (.20, -.20)], [(.74, .30), (.64, .12), (.44, -.08)])):
            if i == 3 and k > .05: L = [(.44, .30), (.42 + .06 * k, .06), (.40 + .22 * k, -.10 - .18 * k)]
            pen.line(P(L), OUT, .13 * s); pen.line(P(L), CU_, .085 * s)
        if k > .05: pen.line(P([(.14, -.26), (.06 - .10 * k, -.44 - .20 * k), (-.02 - .02 * k, -.62 - .1 * k)]), OUT, .11 * s); pen.line(P([(.14, -.26), (.06 - .10 * k, -.44 - .20 * k), (-.02 - .02 * k, -.62 - .1 * k)]), CU_, .07 * s); [pen.line(P([(.36 + .22 * math.cos(a), -.34 + .22 * math.sin(a)), (.36 + .34 * math.cos(a), -.34 + .34 * math.sin(a))]), RED_, 9) for a in np_lin(3.6, 6.2, 5)]
        [pen.line(P([(-.64, b), (-.10, b + .04)]), OUT, .10 * s) for b in (-.66, -.92)]; [pen.line(P([(-.64, b), (-.10, b + .04)]), CU_, .06 * s) for b in (-.66, -.92)]
    return f
def lista22(rows, x=560, y=250, dy=170, size=66):
    """a list: [(text, at, mark)] mark = 'si' | 'no' | None"""
    def f(pen, t, D):
        for i, (s, a, m) in enumerate(rows):
            u = ease_out(prog(t, lo(a), lo(a) + .35))
            if u < .05: continue
            Y = y + i * dy; pen.text((x + 40 * (1 - u), Y), s, F("BOOKOSB.TTF", size), fill=PAPER, anchor="lm", alpha=int(255 * u))
            if m == "si": pen.line([(x - 130, Y), (x - 100, Y + 32), (x - 40, Y - 42)], (50, 120, 70), 15)
            elif m == "no": [pen.line([(x - 120, Y - 36 * s_), (x - 48, Y + 36 * s_)], RED_, 15) for s_ in (1, -1)]
    return f
def distancia22(a, b, at0, at1, y=150):
    """how far the column is"""
    return counter(960, y, a, b, at0, at1, 92, suf=" pasos", col=RED_, box=True)
def sol22(at, h0=6, n=5, r=560, cx=960, cy=830):
    """five hours of a summer day: the sun goes up along its arc"""
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at) + 2.4)); A = [math.pi - math.pi * i / 12 for i in range(13)]; pen.line([(cx + r * math.cos(a), cy - r * .92 * math.sin(a)) for a in np_lin(math.pi, 0, 50)], (170, 140, 96), 7); pen.line([(cx - r - 80, cy), (cx + r + 80, cy)], OUT, 8)
        [pen.ellipse(cx + r * math.cos(a), cy - r * .92 * math.sin(a), 11, 11, fill=(246, 238, 214) if i > n * u else RED_, outline=OUT, w=4) for i, a in enumerate(A)]; a = math.pi - math.pi * n * u / 12; X_, Y_ = cx + r * math.cos(a), cy - r * .92 * math.sin(a); [pen.line([(X_ + 74 * math.cos(q), Y_ + 74 * math.sin(q)), (X_ + 104 * math.cos(q), Y_ + 104 * math.sin(q))], (222, 160, 50), 9) for q in np_lin(0, 5.76, 12)]; pen.ellipse(X_, Y_, 60, 60, fill=(250, 200, 80), outline=OUT, w=6)
    return f
def puesto22(act, at=None): return lambda pen, t, D: act.draw(pen, t, D, "day") if at is None or t > lo(at) else None      # an actor painted over the cards


# =================================================================== EP022 «Los rezagados» — 1–77
S.clear(); YEARS.clear()
NOW, AD67, TAR, SEV, POL2, NUMA, PAL, ATU, CAR, ANTO = 2026, 67, 390, 220, -150, -134, -136, -53, -53, -36
CM, AT, GL, CT, FJ, PT, RJ, PU, TG, CH, MD = "camino22", "atras22", "galilea22", "cuartel22", "flojo22", "palantia22", "rastrojo22", "puerta22", "trigal22", "carrhae22", "media22"
PK70 = PKS("s70")
# ------------------------------------------------------------------ 1–24 has perdido la fila
X(cut(1, "correa"), AD67, "camino22@day", columna("leg70", CM, 3, 3, 520, 1010, 330) , under=[lejos("leg70", CM, 4, 6, 880, 1040, 480, 540, 90, vel=6)], cam=C("full", "push"), gags=[("sfx", 0.0, "march:3", .55)], name="a_columna")
X(L1(1), AD67, "parch", over=[sandalia22(900, 600, 330, -9, w(1, "correa", dt=0))], key="paper", cam=C("wide", "push"), gags=[snd(1, "correa", "chop:.4", .7)], name="a_correa_rota")
CU(L1(2), AD67, "tu", "camino22@day", 86, "shrug", .84, sh=None, wp=None, mouth="line", name="a_nada_grave")
X(L1(3), AD67, "camino22@day", [pj("tu", 560, 1035, CM, 76, "ata22", 1.14, sh=None, wp=None)] + columna("leg70", CM, 2, 3, 560, 1040, 300, start=3, cx=1330), cam=C("full", "push"), gags=[("sfx", L0(3), "march:4", .5), snd(3, "nudo", "chop:.3", .3)], name="a_haces_un_nudo")
X(L1(4), AD67, "camino22@day", [pj("tu", 420, 1040, CM, 72, "ata22", 1.05, sh=None, wp=None)] + columna("leg70", CM, 2, 3, 640, 1050, 320, start=8, cx=1240), cam=C("full", "push"), gags=[("sfx", L0(4), "march:2", .55)], name="a_siguen_pasando")
X(L1(5), AD67, "camino22@day", [anda(K12("leg70", 1), 1020, 640, 1180, 1040, CM, 1.0, **PK70), mula(860, 600, CM, x1=640, g1=1020), anda(K12("leg70", 4), 980, 560, 980, 960, CM, 1.0, wp="pilum", sh="s70"), mula(1130, 560, CM, x1=1600, g1=960, seed=.4)], under=[lejos("leg70", CM, 4, 5, 880, 1040, 480, 540, 90, vel=6)], cam=C("full", "push"), gags=[("sfx", L0(5), "march:3.6", .55), snd(5, "mulas", "gallop:.8", .25)], name="a_cascos_escudos_mulas")
CU(L1(6), AD67, K12("leg70", 2), "camino22@day", 88, "carga22", .82, sh=None, wp=None, name="a_nadie_habla")
X(L1(7), AD67, "camino22@day", columna("leg70", CM, 4, 3, 640, 1060, 300, start=5, k=1.05), cam=C("full", "push", None, (.5, .8)), gags=[("sfx", L0(7), "march:3.2", .7)], name="a_miles_de_pies")
X(cut(8, "tu fila"), AD67, "camino22@day", [pj("tu", 960, 1035, CM, 84, "ata22", 1.24, sh=None, wp=None, levanta=w(8, "levantas", dt=0))], cam=C("full", "push"), gags=[snd(8, "cabeza", "wind:1.6", .4)], name="a_levantas_cabeza")
X(L1(8), AD67, "camino22@day", [pj("tu", 700, 1040, CM, 262, "look_far", 1.10, look=262, sh=None, wp=None)], over=[], under=[lejos("leg70", CM, 3, 5, 925, 995, 478, 500, 270, vel=3, k=.7)], cam=C("full", "push"), gags=[snd(8, "está", "drums:1.2", .5)], name="a_tu_fila_no_esta")
X(L1(9), AD67, "camino22@day", under=[lejos("leg70", CM, 3, 6, 925, 995, 476, 498, 270, vel=2, k=.7)], top=[distancia22(0, 200, a0(9, .1), w(9, "doscientos", dt=.5))], cam=C("wide", "push"), gags=[snd(9, "doscientos", "drums:1", .5)], name="a_doscientos_pasos")
X(L1(10), AD67, "camino22@day", under=[lejos("leg70", CM, 3, 6, 930, 990, 472, 488, 270, vel=1, k=.6)], top=[distancia22(200, 300, a0(10, .1), w(10, "trescientos", dt=.5))], cam=C("full", "push"), gags=[snd(10, "trescientos", "drums:1.2", .55)], name="a_trescientos")
X(cut(11, "tienes los"), AD67, "camino22@day", [pj("tu", 960, 1040, CM, 78, "carga22", 1.16, **PK70)], cam=C("full", "push"), top=[lab(1420, 300, "unos 20 kilos", w(11, "veinte", dt=-.1), 66, RED_, box=True)], gags=[snd(11, "kilos", "poste:.4", .4)], name="a_veinte_kilos")
X(cut(11, "y la columna"), AD67, "parch", over=[sandalia22(900, 600, 330, a0(11, -9)), ring(1100, 640, 150, 90, w(11, "carne", dt=-.1))], key="paper", cam=C("wide", "push"), gags=[snd(11, "carne", "file:pop", .35)], name="a_pies_carne_viva")
X(L1(11), AD67, "camino22@overcast", under=[lejos("leg70", CM, 3, 6, 930, 990, 474, 492, 270, vel=2, k=.65)], cam=C("full", "push"), gags=[snd(11, "columna", "march:2", .3)], name="a_no_va_a_parar")
X(L1(12), AD67, "camino22@overcast", [anda("tu", 980, 620, 950, 1010, CM, 1.05, **PK70)], cam=C("full", "handheld"), gags=[("sfx", L0(12), "march:2.8", .4)], name="a_aprietas_el_paso")
CU(L1(13), AD67, "tu", "atras22@overcast", 100, "idle", .86, sh=None, wp=None, look=[(0, 90), (.8, 150)], brow="worried", eyes="wide", name="a_miras_atras")
X(L1(14), AD67, "atras22@overcast", cam=C("wide", "push"), gags=[("sfx", L0(14), "wind:1.8", .55)], name="a_camino_vacio")
X(L1(15), AD67, "atras22@fog", over=[niebla(10, a=90)], cam=C("full", "push", None, (.2, .5)), gags=[("sfx", L0(15), "wind:2", .5), snd(15, "bosque", "drums:1.6", .55)], name="a_un_bosque")
hostx(cut(16, "que se"), "talk", .88, 84, name="a_hoy_contamos")
X(L1(16), AD67, "camino22@sunset", [pj("tu", 960, 1035, CM, 84, "carga22", 1.05, **PK70)], under=[lejos("leg70", CM, 3, 6, 930, 990, 474, 492, 270, vel=2, k=.65)], cam=C("wide", "push"), top=[lab(960, 125, "¿y si te quedas atrás?", w(16, "atrás", dt=-.2), 72, box=True)], name="a_se_quedaba_atras")
hostx(cut(17, "que lo"), "tale", .92, 84, brow="raised", name="a_respuesta_rapida")
X(L1(17), POL2, "camp18@overcast", [pj(K12("enf", 5), 960, 1010, "camp18", 86, "encoge22", 1.25)] + [pj(K12("l145", i), x, g, "camp18", p_, "palos22", 1.24, wp="club", sh=None, look=l_) for i, x, g, p_, l_ in ((1, 520, 1030, 40, 60), (3, 1400, 1030, 140, 120))], cam=C("full", "handheld"), gags=[snd(17, "mataban", "poste:.5", .5), snd(17, "palos", "poste:.5", .6)], name="a_a_palos")
X(cut(18, "y a veces"), NOW, "parch", over=[cover(560, 520, ["La guerra de", "los judíos"], "Flavio Josefo", "", a0(18, .0), -.05, .86), cover(960, 520, ["Sobre", "Iberia"], "Apiano", "", a0(18, .25), .01, .86), cover(1370, 520, ["Vidas", "paralelas"], "Plutarco", "", a0(18, .5), .05, .86)], key="paper", cam=C("wide", None), gags=[("sfx", L0(18) + .1 + .25 * i, "file:pop", .3) for i in range(3)], name="a_las_fuentes")
hostx(L1(18), "refuse", .92, 86, mouth="talk", name="a_mas_cruel")
X(L1(19), NOW, "parch", over=[lab(960, 330, "la pregunta", a0(19, .05), 70), lab(960, 540, "¿por qué te quedaste atrás?", w(19, "habías", dt=-.6), 84, RED_)], key="paper", cam=C("wide", "push"), acts=[], gags=[("sfx", L0(19) + .1, "file:pop", .3), snd(19, "atrás", "drums:1.2", .5)], under=[lambda pen, t, D: [pen.line([(200, 790 + i), (1720, 790 + i)], (206, 180, 130), 8) for i in (0, 60)]], name="a_la_pregunta")
X(L1(20), AD67, "camino22@day", [pj(K12("leg70", 3), 620, 1030, CM, 78, "carga22", 1.10, **PK70), pj(K12("leg70t", 1), 1300, 1030, CM, 100, "enfermo22", 1.08)], cam=C("full", None), top=[lab(520, 200, "cansado", w(20, "cansado", dt=-.1), 70, box=True), lab(1400, 200, "enfermo", w(20, "enfermo", dt=-.1), 70, RED_, box=True)], gags=[snd(20, "enfermo", "file:pop", .3)], name="a_cansado_enfermo")
X(L1(21), AD67, "atras22@day", [pj("tu", 560, 1035, AT, 80, "look_far", 1.10, sh=None, wp=None), pj(K12("leg70t", 2), 1480, 960, AT, 104, "protege", 1.0)], cam=C("full", None), top=[lab(520, 180, "perdido", w(21, "perderse", dt=-.1), 70, box=True), lab(1420, 180, "escondido", w(21, "esconderse", dt=-.1), 70, RED_, box=True)], gags=[snd(21, "esconderse", "file:pop", .3)], name="a_perdido_escondido")
X(cut(22, "que cuando"), AD67, "camino22@day", columna("leg70", CM, 4, 3, 540, 1010, 300, start=2), cam=C("full", "push"), top=[lab(960, 125, "avanzaba", w(22, "avanzaba", dt=-.2), 74, box=True)], gags=[snd(22, "ejército", "march:2.4", .5)], name="a_avanzaba")
X(L1(22), PAL, "rastrojo22@storm", rush("l145", 6, RJ, 340, 1580, 700, 1040, k=1.0, carry="sad", sh=None, wp=None), cam=C("full", "handheld"), top=[lab(960, 125, "huía", w(22, "huía", dt=-.4), 86, RED_, box=True)], gags=[snd(22, "huía", "thunder:1.6", .5, dt=-.4)], name="a_huia")
X(cut(23, "para subir"), NUMA, "llanura18@day", [pj("emiliano", 480, 1030, "llanura18", 72, "point", 1.08), jin_e(K12("cv134", 0), 1130, 1000, "llanura18", 68, gait="stand")], cam=C("full", "push"), gags=[snd(23, "caballo", "gallop:1", .3)], name="a_un_general")
X(L1(23), NUMA, "llanura18@day", [pj(K12("cv134", 0), 560, 1035, "llanura18", 80, "guia22", 1.06), jin_e("enf_a", 1100, 1000, "llanura18", 66, gait="stand", **FIEBRE)], cam=C("full", "push"), top=[lab(560, 125, "los enfermos, a caballo", w(23, "enfermos", dt=-.4), 62, box=True)], name="a_subir_enfermos")
X(cut(24, "abandonaron"), PAL, "rastrojo22@night", under=[mass("l145", 14, 3, RJ, 200, 1720, 540, 640, 270, "idle", k=.8, march=True, vel=10, sh=None, wp=None)], cam=C("wide", "push"), top=[lab(960, 125, "dos años antes", w(24, "años", dt=-.4), 68, box=True)], gags=[("sfx", L0(24), "night:4", .4), ("sfx", L0(24) + .5, "march:3", .3)], name="a_dos_anos_antes")
X(L1(24), PAL, "rastrojo22@bluehour", [pj(K12("enf", 3), 700, 1030, RJ, 88, "agarra22", 1.12, lado=1), pj(K12("l145", 1), 890, 1020, RJ, 92, "zafa22", 1.10, sh=None, wp=None), pj(K12("enf", 2), 1400, 1035, RJ, 96, "suplica22", 1.12)], over=[brasas18(300, 900)], cam=C("full", "push"), gags=[snd(24, "abandonaron", "drums:1.6", .55), snd(24, "suplicaban", "crowd:2", .4, dt=-.6)], name="a_se_agarraban")
X(L1(25), AD67, "camino22@morning", columna("leg70", CM, 3, 3, 540, 980, 300, start=1), cam=C("wide", "push"), top=[carta(1, "La marcha", a0(25, .1), None)], gags=[("sfx", L0(25) + .2, "file:ting", .3), ("sfx", L0(25), "march:2.4", .4)], name="m_carta")
# ------------------------------------------------------------------ 26–50 la marcha
X(cut(26, "recogió"), TAR, "scrib", [tbl(960, 1035, 600, .95), fc("vegecio", 960, 1005, 590, 88, "write")], cam=C("full", "push"), key="interior", tags=[("Vegecio", "escritor romano, hacia 390", wt(26, "Vegecio") - .1)], name="m_vegecio")
X(L1(26), TAR, "camp18@morning", [pj("instr390", 560, 1035, "camp18", 74, "point", 1.28, mouth="talk")] + [pj(K12("rec390", i), x, 1000, "camp18", 100, "idle", 1.18, wp=None, sh=None) for i, x in ((0, 1000), (1, 1260), (2, 1520))], cam=C("full", "push"), gags=[snd(26, "reclutas", "march:1", .35)], name="m_reclutas")
X(cut(27, "pero mirando"), NOW, "parch", over=[timeline(560, -200, 500, [(-100, "Mario", a0(27, .3), False), (67, "Josefo", a0(27, .6), True), (390, "Vegecio", w(27, "tarde", dt=-.1), True)], a0(27, .0), w(27, "Imperio"))], key="paper", cam=C("wide", None), gags=[snd(27, "tarde", "file:pop", .3)], name="m_escribio_tarde")
CU(L1(27), TAR, "vegecio", "scrib", 86, "think", .86, key="interior", name="m_viejos_tiempos")
X(cut(28, "veinte millas"), TAR, "llanura18@morning", [anda(K12("rec390", i), 960 + (x - 960) * .6, 740, x, 1000, "llanura18", 1.0) for i, x in ((0, 420), (1, 960), (3, 1500))], cam=C("full", "push"), gags=[("sfx", L0(28), "march:3", .45)], name="m_aprender_a_recorrer")
X(L1(28), NOW, "parch", over=[sol22(w(28, "veinte", dt=0)), lab(960, 640, "20 millas · 5 horas", w(28, "cinco", dt=-.2), 88, RED_)], key="paper", cam=C("wide", None), top=[src(*VEG("1, 9"), w(28, "verano", dt=-.2))], gags=[snd(28, "cinco", "file:ting", .3)], name="m_cinco_horas")
X(L1(29), NOW, "parch", over=[lab(960, 480, "casi 30 km", a0(29, .05), 190, RED_)], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(29) + .1, "file:pop", .4)], name="m_treinta_km")
X(L1(30), TAR, "llanura18@day", [anda(K12("rec390", i), 960 + (x - 960) * .6, 740, x, 1010, "llanura18", 1.02, pace=1.35) for i, x in ((4, 380), (2, 760), (6, 1160), (5, 1540))], cam=C("full", "handheld"), top=[lab(960, 125, "a paso rápido: 24 millas", w(30, "veinticuatro", dt=-.2), 62, box=True)], gags=[("sfx", L0(30), "march:3.6", .55)], name="m_paso_rapido")
X(L1(31), TAR, "camp18@day", [pj(K12("rec390", 0), 960, 1040, "camp18", 82, "reparte22", 1.32, brow="worried")], cam=C("full", "push"), gags=[snd(31, "peso", "poste:.4", .5)], name="m_anade_peso")
X(L1(32), TAR, "camp18@day", [pj(K12("rec390", 3), 560, 1035, "camp18", 78, "carga22", 1.26, post=pack("late"), L=(.15, .13, .50), fistL=True, sh=None, wp=None), pj("instr390", 1330, 1035, "camp18", 106, "refuse", 1.28)], cam=C("full", "push"), top=[lab(960, 125, "hasta 60 libras", w(32, "sesenta", dt=-.2), 74, RED_, box=True), src(*VEG("1, 19"), w(32, "sesenta", dt=.2))], gags=[snd(32, "sesenta", "poste:.5", .5)], name="m_sesenta_libras")
X(L1(33), NOW, "parch", over=[lab(960, 480, "≈ 20 kg", a0(33, .05), 200, RED_)], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(33) + .1, "poste:.5", .5)], name="m_veinte_kg")
CU(L1(34), AD67, "tu", "camino22@day", 86, "refuse", .84, sh=None, wp=None, name="m_no_solo_arma")
X(cut(35, "y después"), AD67, "galilea22@day", [pj("josefo_p", 960, 1035, GL, 86, "exige", 1.12)], under=[mass("ju67", 11, 1, GL, 220, 1700, 740, 746, 90, "guard", k=.92)], cam=C("full", "push"), tags=[("Flavio Josefo", "historiador judío, siglo I", wt(35, "Josefo") - .1)], gags=[snd(35, "combatió", "swords:1.2", .4)], name="m_josefo_combatio")
X(cut(35, "enumera"), 75, "scrib", [tbl(960, 1035, 600, .95), fc("josefo", 960, 1005, 590, 88, "write")], cam=C("full", "push"), key="interior", name="m_josefo_escribe")
X(L1(35), AD67, "parch", acts=[fc("tu", 390, 960, 720, 74, "carga22", **PK70)], over=[util22("sierra", 860, 260, 120, w(35, "sierra", dt=-.1), "sierra"), util22("cesta", 1210, 260, 120, w(35, "cesta", dt=-.1), "cesta"), util22("pico", 1560, 260, 120, w(35, "pico", dt=-.1), "pico"), util22("hacha", 860, 660, 120, w(35, "hacha", dt=-.1), "hacha"), util22("correa", 1130, 660, 120, w(35, "correa", dt=-.1), "correa"), util22("gancho", 1390, 660, 120, w(35, "gancho", dt=-.1), "gancho"), util22("pan", 1660, 660, 120, w(35, "comida", dt=-.1), "3 días")], key="paper", cam=C("wide", None), top=[src(*JOS("3, 5"), w(35, "comida", dt=.4))], gags=[snd(35, q, "file:pop", .35) for q in ("sierra", "cesta", "pico", "hacha", "correa", "gancho", "comida")], name="m_utiles")
X(L1(36), AD67, "camino22@day", [pj("tu", 600, 1035, CM, 78, "carga22", 1.08, **PK70), mula(1280, 1010, CM, 112, 1.0)], cam=C("full", "push"), top=[lab(960, 125, "casi como una mula", w(36, "mula", dt=-.4), 68, box=True)], gags=[snd(36, "mula", "gallop:.8", .25)], name="m_como_una_mula")
hostx(L1(37), "point", .92, 84, name="m_imaginalo")
X(L1(38), AD67, "camino22@morning", [anda("tu", 960, 700, 960, 960, CM, 1.05, **PK70)], cam=C("full", "push"), gags=[("sfx", L0(38), "march:1.2", .4)], name="m_una_manana")
X(L1(39), AD67, "camino22@sunset", columna("leg70", CM, 3, 3, 620, 1020, 300, start=6, br="sad"), cam=C("full", "push"), gags=[("sfx", L0(39), "march:3", .5)], name="m_un_dia_y_otro")
hostx(L1(40), "shrug", .90, 84, brow="raised", name="m_por_que_paso")
CU(L1(41), TAR, "vegecio", "scrib", 88, "talk", .86, key="interior", name="m_una_idea")
X(L1(42), NOW, "parch", over=[cuerda22(estira=w(42, "partido", dt=-.1)), lab(960, 830, "siempre en peligro", w(42, "siempre", dt=-.1), 82, RED_)], key="paper", cam=C("wide", None), top=[src(*VEG("1, 9"), w(42, "peligro", dt=-.1))], gags=[snd(42, "partido", "march:1.4", .45), snd(42, "peligro", "drums:1.2", .5)], name="m_ejercito_partido")
hostx(L1(43), "point", .96, 84, brow="raised", name="m_fijate")
X(L1(44), AD67, "camino22@overcast", [pj("tu", 960, 1035, CM, 82, "carga22", 1.10, **PK70)], over=[crossed(960, 640, 230, w(44, "queda", dt=0))], cam=C("full", None), gags=[snd(44, "queda", "poste:.5", .5)], name="m_no_solo_para_el")
X(L1(45), AD67, "camino22@overcast", columna("leg70", CM, 5, 3, 640, 1030, 300, start=4), cam=C("full", "push"), top=[lab(960, 125, "para todos", w(45, "todos", dt=-.2), 88, RED_, box=True)], gags=[snd(45, "todos", "drums:1.2", .55)], name="m_para_todos")
X(L1(46), NOW, "parch", over=[cuerda22(hueco=w(46, "hueco", dt=-.4)), lab(960, 830, "se abre un hueco", w(46, "hueco", dt=-.2), 78)], key="paper", cam=C("wide", None), gags=[snd(46, "hueco", "file:pop", .4)], name="m_un_hueco")
X(L1(47), NOW, "parch", over=[cuerda22(hueco=-9, frena=w(47, "frena", dt=-.2)), lab(960, 830, "el de detrás frena", w(47, "frena", dt=-.2), 78)], key="paper", cam=C("wide", None), gags=[snd(47, "frena", "poste:.4", .5)], name="m_frena")
X(L1(48), AD67, "camino22@day", [pj(K12("leg70", 5), 780, 1000, CM, 86, "idle", 1.06, **PK70), pj(K12("leg70", 6), 1090, 1035, CM, 96, "tropieza21", 1.10, at=w(48, "choca", dt=-.1), arriba=w(48, "choca", dt=.4), sh=None, wp=None)], cam=C("full", "handheld"), gags=[snd(48, "choca", "clash:.7", .6)], name="m_choca")
X(L1(49), NOW, "parch", over=[cuerda22(hueco=-9, frena=-9, choca=-9, estira=w(49, "convierte", dt=0)), lab(960, 830, "una cuerda estirada", w(49, "cuerda", dt=-.1), 82, RED_)], key="paper", cam=C("wide", None), gags=[snd(49, "cuerda", "drums:1", .45)], name="m_cuerda_estirada")
X(L1(50), ATU, "atras22@fog", [pj(K12("sug", i), x, g, AT, p_, "guard", 1.02, look=l_) for i, x, g, p_, l_ in ((1, 330, 960, 60, 74), (0, 620, 1020, 74, 84), (3, 1560, 960, 118, 104))], over=[niebla(8, a=80)], cam=C("full", "push"), gags=[snd(50, "enemigo", "drums:1.6", .5), ("sfx", L0(50), "wind:3", .4)], name="m_enemigo_escondido")
# ------------------------------------------------------------------ 51–77 tres toques
X(L1(51), AD67, "camp18@dawn", [pj(K12("leg70", 7), 960, 1040, "camp18", 38, "tuba", 1.30, sh=None, wp=None)], cam=C("full", "push"), top=[carta(2, "Tres toques", a0(51, .1), None)], gags=[("sfx", L0(51) + .2, "file:ting", .3), ("sfx", L0(51) + 1.6, "tuba:2", .5)], name="t_carta")
X(L1(52), AD67, "camp18@dawn", [pj("josefo", 960, 1040, "camp18", 86, "apunta20", 1.26)] + [cosa(tienda22, x, 940, "camp18", 1.6) for x in (380, 1560)], cam=C("full", "push"), top=[src(*JOS("3, 5"), w(52, "campamento", dt=-.2))], name="t_levantar_campamento")
def toca(n, k, bg, start, name): X(L1(n), AD67, bg, [pj(K12("leg70", start), 960, 1040, "camp18", 38, "tuba", 1.34, sh=None, wp=None)], cam=C("full", "push"), top=[toque22(k, w(n, {1: "primera", 2: "segunda", 3: "tercera"}[k], dt=0))], gags=[snd(n, {1: "primera", 2: "segunda", 3: "tercera"}[k], "tuba:1.6", .65)], name=name)
toca(53, 1, "camp18@dawn", 8, "t_primera")
X(L1(54), AD67, "camp18@dawn", [cosa(lambda rig, t: tienda22(rig, t, baja=ease_io(prog(t, .5, 1.5))), 960, 880, "camp18", 1.9), pj(K12("leg70t", 0), 560, 1035, "camp18", 60, "pull", 1.24, look=74), pj(K12("leg70t", 3), 1370, 1035, "camp18", 120, "pull", 1.24, look=106)], cam=C("full", "push"), top=[toque22(1, -9)], gags=[snd(54, "desmontan", "poste:.6", .5), snd(54, "tiendas", "chop:.6", .4)], name="t_desmontan")
toca(55, 2, "camp18@morning", 8, "t_segunda")
X(cut(56, "y prenden"), AD67, "camp18@morning", [mula(1200, 1010, "camp18", 108, 1.25), pj(K12("leg70t", 1), 760, 1035, "camp18", 66, "reparte22", 1.26, look=78), pj(K12("leg70", 3), 380, 1010, "camp18", 78, "carga22", 1.20, **PK70)], cam=C("full", "push"), top=[toque22(2, -9)], gags=[snd(56, "mulas", "gallop:1", .3), snd(56, "salir", "march:1", .35)], name="t_cargan_mulas")
X(cut(56, "para que"), AD67, "camp18@morning", [pj(K12("leg70", 2), 960, 1040, "camp18", 84, "torch", 1.26, sh=None, wp=None), cosa(tienda22, 420, 930, "camp18", 1.5), cosa(tienda22, 1540, 930, "camp18", 1.5)], over=[incendio([(420, 860, 80), (1540, 860, 84)], w(56, "prenden", dt=.1))], cam=C("full", "push"), top=[toque22(2, -9)], gags=[snd(56, "fuego", "fire:2.4", .6)], name="t_prenden_fuego")
X(L1(56), AD67, "camp18@sunset", over=[incendio([(380, 760, 90), (800, 700, 70), (1220, 710, 74), (1580, 770, 96)])], under=[lejos("leg70", "camp18", 5, 3, 860, 1080, 640, 720, 90, vel=8, k=1.2)], cam=C("wide", "push"), top=[toque22(2, -9)], gags=[("sfx", L0(56) + 4.4, "fire:2.6", .6)], name="t_nada_para_el_enemigo")
toca(57, 3, "camp18@day", 8, "t_tercera")
CU(L1(58), AD67, K12("leg70t", 2), "camp18@day", 86, "yawn", .86, over=[lab(960, 140, "para los lentos", w(58, "lentos", dt=-.2), 76, RED_, box=True)], name="t_para_los_lentos")
X(L1(59), AD67, "camp18@day", [pj("cent69", 540, 1035, "camp18", 70, "exige", 1.28, look=78, mouth="shout", wp="vitis"), pj(K12("leg70t", 2), 1080, 1035, "camp18", 96, "ata22", 1.24), pj(K12("leg70", 6), 1560, 1000, "camp18", 104, "carga22", 1.18, **PK70)], cam=C("full", "push"), gags=[snd(59, "prisa", "poste:.4", .4), snd(59, "fila", "march:1.4", .4)], name="t_meter_prisa")
hostx(cut(60, "el que"), "point", .90, 84, mouth="smile", name="t_un_toque_para_ti")
X(L1(60), AD67, "camp18@day", [anda("tu", 1000, 700, 940, 1040, "camp18", 1.26, run=True, **PK70)], cam=C("full", "handheld"), top=[lab(960, 125, "el que siempre llega tarde", w(60, "siempre", dt=-.2), 60, box=True)], gags=[("sfx", L0(60) + 3.6, "march:2.2", .5)], name="t_llega_tarde")
X(cut(61, "preguntaba"), AD67, "camp18@day", [pj("vespasiano", 1240, 1040, "camp18", 84, "proud", 1.28), pj("heraldo22", 700, 1040, "camp18", 92, "idle", 1.28)], cam=C("full", "push"), top=[lab(1330, 170, "Vespasiano", w(61, "general", dt=-.1), 60, box=True), lab(560, 170, "a su derecha", w(61, "derecha", dt=-.1), 60, box=True)], name="t_a_la_derecha")
X(L1(61), AD67, "camp18@day", [pj("heraldo22", 960, 1040, "camp18", 86, "llama", 1.30, mouth="shout")], under=[mass("leg70", 12, 1, "camp18", 240, 1680, 740, 746, 90, "idle", k=1.2)], cam=C("full", "push"), top=[lab(960, 125, "¿listos para la guerra?", w(61, "listos", dt=-.2), 68, box=True)], gags=[snd(61, "tres", "drums:.8", .5), snd(61, "listos", "drums:.8", .5), snd(61, "guerra", "drums:1", .55)], name="t_tres_preguntas")
X(L1(62), AD67, "camp18@day", [pj(K12("leg70", i), x, g, "camp18", p_, "cheer", 1.24, wp="pilum", mouth="shout") for i, x, g, p_ in ((1, 420, 1010, 78), (4, 960, 1040, 90), (5, 1500, 1010, 102))], under=[mass("leg70", 12, 2, "camp18", 220, 1700, 660, 760, 90, "cheer", k=1.2, wp=None)], cam=C("full", "handheld"), gags=[("sfx", L0(62) + .3, "crowd:.8", .6), ("sfx", L0(62) + 1.1, "crowd:.8", .65), ("sfx", L0(62) + 1.9, "crowd:1", .7)], name="t_responden")
X(L1(63), AD67, "camino22@morning", columna("leg70", CM, 4, 3, 520, 960, 300), cam=C("full", "push"), gags=[("sfx", L0(63), "march:1.8", .5)], name="t_echan_a_andar")
X(L1(64), AD67, "camino22@morning", columna("leg70", CM, 3, 3, 660, 1050, 340, start=7, k=1.05), cam=C("full", "push"), gags=[("sfx", L0(64), "march:2.8", .5)], name="t_en_silencio")
hostx(L1(65), "think", .92, 84, brow="raised", name="t_quien_iba_al_final")
X(cut(66, "de Vespasiano"), AD67, ("map", "gali22"), over=[ruta20("gali22", [(35.08, 32.93), (35.22, 32.90), (35.36, 32.86), (35.48, 32.82)], a0(66, .3), 1.4)], cam=C("full", "push", None, (.5, .5)), gags=[snd(66, "marcha", "march:1.6", .4)], name="t_mapa_galilea")
X(L1(66), AD67, "galilea22@day", [Rider3("vespasiano", 960, 1010, H12(GL, 1010, .80), 78, "walk", wp=None, look="cam", coat="white", cloth=(150, 36, 44), hz=_hz(GL))], under=[mass("leg70", 9, 3, GL, 560, 1360, 560, 700, 90, "idle", k=.9, march=True, vel=8)], cam=C("full", "push"), gags=[("sfx", L0(66) + 2, "gallop:1.6", .35)], name="t_vespasiano_galilea")
X(L1(67), AD67, "galilea22@day", [anda(K12("aux67", 0), 700, 640, 460, 1020, GL, 1.0), anda(K12("aux67", 1), 960, 600, 960, 1000, GL, 1.0), jin_e(K12("cv67", 0), 1160, 600, GL, x1=1500, g1=1000, gait="trot", wp="hasta")], cam=C("full", "push"), top=[lab(960, 125, "exploradores", w(67, "exploradores", dt=-.1), 74, box=True)], gags=[("sfx", L0(67), "gallop:2", .4)], name="t_exploradores")
X(L1(68), AD67, "galilea22@day", [pj(K12("gas", 0), 460, 1030, GL, 76, "chop", 1.08, wp="dolabra"), pj(K12("gas", 1), 960, 1035, GL, 88, "dig", 1.08, wp=None), pj(K12("gas", 2), 1460, 1030, GL, 102, "chop", 1.08, wp="dolabra")], cam=C("full", "push"), top=[lab(960, 125, "los que abren camino", w(68, "allanaban", dt=-.2), 66, box=True)], gags=[snd(68, "allanaban", "chop:.8", .5), snd(68, "cortaban", "chop:.8", .5), snd(68, "columna", "chop:.8", .4)], name="t_camineros")
X(L1(69), AD67, "galilea22@day", [pj(K12("sig70", 2), 960, 1035, GL, 88, "idle", .92)] , under=[mass("leg70", 12, 3, GL, 420, 1500, 640, 860, 90, "idle", k=.95, march=True, vel=6)], cam=C("full", "push"), top=[lab(420, 125, "las legiones", w(69, "legiones", dt=-.2), 74, RED_, box=True)], gags=[("sfx", L0(69), "march:2.2", .55)], name="t_legiones")
X(L1(70), AD67, "parch", over=[orden22((-9, -9, -9, w(70, "cerrando", dt=-.1)), hi=w(70, "jinetes", dt=0))], key="paper", cam=C("wide", None), top=[src(*JOS("3, 6"), w(70, "proteger", dt=0))], gags=[snd(70, "cerrando", "march:1.4", .45), snd(70, "jinetes", "gallop:1.4", .4)], name="t_cerrando_marcha")
X(L1(71), AD67, "camino22@day", [jin_e(K12("cv67", i), 960 + (x - 960) * .5, 640, CM, x1=x, g1=1000, wp="hasta", coat=c_, seed=.3 * i) for i, x, c_ in ((0, 440, "bay"), (1, 960, "black"), (2, 1480, "chestnut"))], cam=C("full", "push"), top=[lab(960, 125, "la retaguardia", w(71, "retaguardia", dt=-.2), 80, RED_, box=True)], gags=[("sfx", L0(71), "gallop:1.8", .45)], name="t_retaguardia")
X(L1(72), AD67, "camino22@overcast", [pj("tu", 800, 1035, CM, 80, "carga22", 1.10, **PK70), jin_e(K12("cv67", 3), 1240, 640, CM, x1=1400, g1=960, wp="hasta")], cam=C("full", "push"), top=[lab(960, 125, "tu última oportunidad", w(72, "última", dt=-.1), 70, RED_, box=True)], gags=[snd(72, "última", "drums:1.2", .5)], name="t_ultima_oportunidad")
X(L1(73), AD67, "camino22@overcast", [anda("tu", 960, 760, 960, 1035, CM, 1.05, **PK70)], under=[mass("cv67", 7, 1, CM, 700, 1220, 640, 646, 90, "idle", k=.95, wp="hasta")], cam=C("full", "push"), gags=[("sfx", L0(73), "march:3", .4)], name="t_dentro_del_ejercito")
X(L1(74), AD67, "camino22@overcast", [pj("cent69", 600, 1035, CM, 66, "exige", 1.10, look=76, mouth="shout", wp="vitis"), pj("tu", 1130, 1035, CM, 96, "carga22", 1.08, brow="fear", **PK70)], cam=C("full", "handheld"), gags=[snd(74, "gritarte", "poste:.4", .45), snd(74, "empujarte", "clash:.5", .4)], name="t_gritarte_empujarte")
hostx(L1(75), "shrug", .88, 84, name="t_no_nos_ha_llegado")
CU(L1(76), AD67, K12("cv67", 1), "camino22@overcast", 88, "idle", .84, wp=None, brow="focused", name="t_logica_clara")
X(cut(77, "estabas"), AD67, "camino22@overcast", [pj("tu", 620, 1035, CM, 82, "carga22", 1.08, **PK70), jin_e(K12("cv67", 2), 1120, 620, CM, x1=1560, g1=1060, wp="hasta", gait="trot")], cam=C("full", "push"), gags=[("sfx", L0(77), "gallop:2.2", .5)], name="t_el_ultimo_jinete")
X(L1(77), AD67, "atras22@sunset", [pj("tu", 960, 960, AT, 86, "look_far", .92, sh=None, wp=None)], cam=C("wide", "pull"), top=[lab(960, 125, "solo", w(77, "solo", dt=-.1), 96, RED_, box=True)], gags=[snd(77, "solo", "wind:2", .6), snd(77, "solo", "drums:1.4", .5)], name="t_solo")


# ------------------------------------------------------------------ 78–108 el castigo
X(L1(78), POL2, "camp18@overcast", [pj(K12("l145", 0), 480, 1035, "camp18", 74, "point", 1.26, sh=None, wp=None), pj(K12("enf", 1), 1180, 1035, "camp18", 98, "recula", 1.22, brow="fear")], cam=C("full", "push"), top=[carta(3, "El castigo", a0(78, .1), None)], gags=[("sfx", L0(78) + .2, "file:ting", .3)], name="c_carta")
X(L1(79), POL2, "camp18@overcast", [pj(K12("l145", i), x, g, "camp18", p_, "idle", 1.24, wp="club", sh=None, brow="angry") for i, x, g, p_ in ((1, 420, 1010, 74), (2, 960, 1040, 90), (3, 1500, 1010, 106))], cam=C("full", "push", "low"), gags=[snd(79, "paliza", "drums:1.6", .6)], name="c_famosa_paliza")
X(L1(80), NOW, "parch", over=[lab(960, 460, "fustuarium", w(80, "fustuarium", dt=-.1), 170, RED_), lab(960, 690, "existió de verdad", w(80, "existió", dt=-.1), 72)], key="paper", cam=C("wide", "push"), gags=[snd(80, "fustuarium", "poste:.6", .6)], under=[lambda pen, t, D: [(pen.line([(560 + i * 70, 860), (1160 + i * 90, 800 + 14 * i)], OUT, 26), pen.line([(560 + i * 70, 860), (1160 + i * 90, 800 + 14 * i)], (166, 118, 72), 17)) for i in range(3)]], name="c_fustuarium")
X(L1(81), POL2, "scrib", [tbl(960, 1035, 600, .95), fc("polibio20", 960, 1005, 590, 86, "write")], cam=C("full", "push"), key="interior", tags=[("Polibio", "historiador griego, siglo II a. C.", wt(81, "Polibio") - .1)], top=[src(*POL("6, 37"), w(81, "siglo", dt=0))], name="c_polibio")
X(L1(82), POL2, "camp18@overcast", [pj("tribuno", 700, 1035, "camp18", 58, "toca22", 1.28, wp="vitis", look=72, at=w(82, "palo", dt=.1)), pj(K12("enf", 1), 1130, 1035, "camp18", 104, "chained", 1.22, brow="fear", look=96)], cam=C("full", "push"), top=[lab(960, 125, "apenas un roce", w(82, "apenas", dt=-.1), 74, box=True)], gags=[snd(82, "roce", "poste:.3", .4)], name="c_apenas_un_roce")
CU(L1(83), POL2, "tribuno", "camp18@overcast", 86, "idle", .92, brow="angry", name="c_la_senal", gags=[("sfx", L0(83) + .3, "drums:1", .6)])
X(L1(84), POL2, "camp18@storm", [pj(K12("enf", 1), 960, 960, "camp18", 88, "encoge22", 1.10)] + [pj(K12("l145", i), x, g, "camp18", p_, a_, 1.24, wp="club" if a_ == "palos22" else None, sh=None, look=l_) for i, x, g, p_, l_, a_ in ((1, 420, 1035, 44, 62, "palos22"), (2, 700, 1050, 62, 74, "palos22"), (3, 1260, 1050, 118, 106, "palos22"), (4, 1560, 1035, 136, 118, "stone"))], cam=C("full", "handheld"), gags=[snd(84, "caían", "poste:.5", .6), snd(84, "palos", "poste:.5", .6), snd(84, "piedras", "poste:.6", .6), ("sfx", L0(84) + .4, "crowd:3", .5)], name="c_palos_y_piedras")
X(L1(85), POL2, "camp18@storm", under=[mass("l145", 13, 1, "camp18", 200, 1720, 800, 806, 270, "idle", k=1.2, sh=None, wp=None)], over=[oscurece(a0(85, .3), 1.4, 90)], cam=C("full", "push"), gags=[snd(85, "moría", "drums:1.8", .6)], name="c_alli_mismo")
hostx(L1(86), "point", .90, 84, brow="raised", name="c_mira_para_quien")
X(L1(87), POL2, "camp18@night", [pj(K12("l145", 5), 960, 1040, "camp18", 82, "doze", 1.30, wp="hasta", sh=None)], over=[torches([(420, 700, 16), (1500, 700, 16)])], cam=C("full", "push"), top=[lab(960, 125, "el centinela dormido", w(87, "centinela", dt=-.1), 66, box=True)], gags=[("sfx", L0(87), "night:2", .5)], name="c_centinela")
X(L1(88), POL2, "camp18@bluehour", [pj(K12("l145", 6), 960, 1035, "camp18", 72, "reparte22", 1.26, sh=None, wp=None, gaze=(.8, 0), brow="worried", look=[(0, 60), (.8, 60), (1.3, 120)]), sleeper(420, 1020, 520, K12("l145", 1)) if False else cosa(tienda22, 420, 960, "camp18", 1.7), cosa(tienda22, 1540, 960, "camp18", 1.7)], cam=C("full", "push"), top=[lab(960, 125, "el ladrón", w(88, "robaba", dt=-.1), 74, box=True)], gags=[snd(88, "robaba", "monedas:.8", .4)], name="c_ladron")
X(L1(89), POL2, "llanura18@storm", [anda(K12("l145", 7), 1000, 640, 900, 1035, "llanura18", 1.05, run=True, sh=None, wp=None, brow="fear", mouth="open")], under=[mass("l145", 11, 1, "llanura18", 300, 1620, 600, 606, 270, "guard", k=.95)], cam=C("full", "handheld"), top=[lab(960, 125, "el que huye por miedo", w(89, "abandonaba", dt=-.1), 66, box=True)], gags=[("sfx", L0(89), "march:2.2", .5)], name="c_abandona_puesto")
X(cut(90, "las leyes"), 75, "scrib", [tbl(960, 1035, 600, .95), fc("josefo", 960, 1005, 590, 88, "talk")], cam=C("full", "push"), key="interior", top=[src(*JOS("3, 5"), w(90, "Josefo", dt=.3))], name="c_josefo_dice")
X(L1(90), AD67, "camino22@storm", [pj(K12("leg70t", 3), 960, 1035, CM, 88, "chained", 1.08, brow="fear"), pj(K12("leg70", 1), 470, 1020, CM, 74, "guard", 1.06, wp="pilum"), pj(K12("leg70", 4), 1450, 1020, CM, 106, "guard", 1.06, wp="pilum")], cam=C("full", "push"), top=[lab(960, 125, "desertar: la muerte", w(90, "muerte", dt=-.1), 74, RED_, box=True)], gags=[snd(90, "muerte", "drums:1.6", .6)], name="c_desertar_muerte")
X(L1(91), AD67, "camp18@day", [pj(K12("leg70t", 0), 1080, 1035, "camp18", 96, "sentado", 1.24, eyes="half"), pj("cent69", 560, 1035, "camp18", 66, "exige", 1.28, wp="vitis", look=76)], cam=C("full", "push"), top=[lab(960, 125, "hasta la pereza", w(91, "pereza", dt=-.1), 74, box=True)], gags=[snd(91, "cara", "poste:.4", .45)], name="c_la_pereza")
X(L1(92), POL2, "llanura18@storm", [pj(K12("l145", 2), 960, 1035, "llanura18", 100, "recula", 1.10, brow="fear", sh=None, wp=None)], under=[mass("mac20" if False else "l145", 12, 1, "llanura18", 240, 1680, 700, 706, 90, "guard", k=.95)], cam=C("full", "push"), top=[lab(960, 125, "abandonar tu puesto", w(92, "puesto", dt=-.3), 68, RED_, box=True)], gags=[snd(92, "enemigo", "drums:1", .5)], name="c_una_cosa")
X(L1(93), AD67, "parch", over=[sandalia22(900, 600, 330, a0(93, 0), -8), lab(1450, 300, "es otra", w(93, "otra", dt=-.2), 90, AZ)], key="paper", cam=C("wide", "push"), gags=[snd(93, "sandalia", "chop:.4", .4)], name="c_otra_cosa")
hostx(L1(94), "shrug", .92, 84, brow="raised", name="c_distinguian")
X(L1(95), NOW, "parch", over=[lab(960, 500, "sí", a0(95, .0), 240, (50, 120, 70))], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(95) + .05, "file:ting", .5)], name="c_si")
X(L1(96), SEV, "scrib", [tbl(960, 1035, 600, .95), fc("modestino", 960, 1005, 590, 88, "read")], cam=C("full", "push"), key="interior", name="c_sus_leyes")
X(L1(97), NOW, "parch", over=[cover(560, 520, ["Digesto", ""], "derecho romano", "libro 49, título 16", a0(97, .1), -.04, 1.0), lab(1310, 420, "un capítulo entero", w(97, "capítulo", dt=-.1), 70), lab(1310, 560, "los soldados", w(97, "soldados", dt=-.2), 92, RED_)], key="paper", cam=C("wide", None), top=[src(*DIG, w(97, "soldados", dt=.2))], gags=[snd(97, "Digesto", "file:pop", .35)], name="c_digesto")
X(L1(98), SEV, "scrib", [fc("menandro", 480, 1010, 620, 76, "read"), fc("modestino", 960, 1030, 640, 88, "idle"), fc("paulo22", 1440, 1010, 620, 102, "read")], cam=C("full", "push"), key="interior", top=[lab(960, 125, "juristas del Imperio", w(98, "juristas", dt=-.1), 66, box=True)], name="c_juristas")
CU(L1(99), SEV, "modestino", "scrib", 86, "point", .86, key="interior", tags=[("Modestino", "jurista, siglo III", wt(99, "Modestino") - .1)], name="c_modestino")
X(cut(100, "y acaba"), SEV, "atras22@day", [anda("vuelve", 1130, 620, 640, 1000, AT, 1.0)], cam=C("full", "push"), top=[lab(960, 125, "1 · se ausenta", w(100, "ausenta", dt=-.1), 70, box=True)], gags=[("sfx", L0(100), "march:2.4", .25)], name="c_vaga")
X(L1(100), SEV, "cuartel22@day", [pj("vuelve", 700, 1035, CT, 80, "tabla22", 1.08), pj("cent220", 1230, 1035, CT, 100, "proud", 1.10, wp="vitis")], cam=C("full", "push"), top=[lab(960, 125, "vuelve por su propio pie", w(100, "volviendo", dt=-.2), 62, (50, 120, 70), box=True)], name="c_vuelve_solo")
X(L1(101), NOW, "parch", over=[lab(960, 270, "en latín", a0(101, .05), 62), lab(960, 500, "emansor", w(101, "emansor", dt=-.3), 190, AZ)], key="paper", cam=C("wide", "push"), under=[lambda pen, t, D: pen.line([(560, 660), (1360, 660)], (190, 160, 110), 8)], gags=[snd(101, "emansor", "file:ting", .35)], name="c_emansor")
X(L1(102), SEV, "cuartel22@sunset", [pj("vuelve", 960, 1035, CT, 84, "shrug", 1.10)], cam=C("full", "push"), top=[lab(960, 125, "el rezagado", w(102, "rezagado", dt=-.1), 80, AZ, box=True)], name="c_el_rezagado")
X(L1(103), SEV, "cuartel22@overcast", [anda("desertor", 960, 740, 960, 1030, CT, 1.05, carry="chained"), anda(K12("l220", 0), 760, 730, 560, 1015, CT, 1.05), anda(K12("l220", 3), 1160, 730, 1360, 1015, CT, 1.05)], cam=C("full", "push"), top=[lab(960, 125, "2 · lo traen a la fuerza", w(103, "traído", dt=-.2), 64, RED_, box=True)], gags=[("sfx", L0(103), "march:3.6", .45), snd(103, "fuerza", "clash:.6", .4)], name="c_traido_a_la_fuerza")
CU(L1(104), SEV, "desertor", "cuartel22@overcast", 88, "chained", .88, brow="angry", over=[lab(960, 140, "el desertor", w(104, "desertor", dt=-.2), 78, RED_, box=True)], gags=[snd(104, "desertor", "drums:1", .5)], name="c_el_desertor")
hostx(L1(105), "point", .94, 84, brow="raised", name="c_ves_la_diferencia")
X(L1(106), NOW, "parch", over=[sol22(a0(106, .0), n=9), crossed(960, 480, 260, w(106, "tardado", dt=-.2))], key="paper", cam=C("wide", None), gags=[snd(106, "tardado", "poste:.4", .45)], name="c_no_cuanto_tardas")
X(L1(107), SEV, "parch", acts=[fc("vuelve", 560, 960, 660, 80, "idle"), fc("desertor", 1360, 960, 660, 100, "chained")], over=[lambda pen, t, D: pen.line([(960, 200), (960, 960)], (190, 160, 110), 8)], key="paper", cam=C("wide", None), name="c_quien_te_trae")
X(L1(108), SEV, "parch", acts=[fc("vuelve", 560, 900, 600, 80, "idle"), fc("desertor", 1360, 900, 600, 100, "chained")], over=[lambda pen, t, D: pen.line([(960, 200), (960, 960)], (190, 160, 110), 8), lab(560, 180, "tus pies", w(108, "pies", dt=-.1), 84, AZ), lab(1360, 180, "una cuerda", w(108, "cuerda", dt=-.1), 84, RED_)], key="paper", cam=C("wide", None), gags=[snd(108, "pies", "march:.8", .4), snd(108, "cuerda", "chop:.5", .45)], name="c_pies_o_cuerda")
# ------------------------------------------------------------------ 109–132 las excusas
hostx(L1(109), "refuse", .90, 84, mouth="smile", name="e_todavia_mas")
X(L1(110), SEV, "scrib", [tbl(960, 1035, 600, .95), fc("menandro", 960, 1005, 590, 88, "talk")], cam=C("full", "push"), key="interior", tags=[("Arrio Menandro", "jurista, hacia 200", wt(110, "Menandro") - .1)], top=[carta(4, "Las excusas", a0(110, 2.2), None, 200)], gags=[("sfx", L0(110) + 2.3, "file:ting", .3)], name="e_carta")
EXC = [("la enfermedad", 112, "enfermedad"), ("la familia", 113, "familia"), ("un esclavo fugitivo", 114, "esclavo"), ("ser un novato", 115, "novato")]
X(L1(111), NOW, "parch", over=[papel(960, 500, ["excusas", "que merecen", "el perdón"], a0(111, .05), 430, -.03, size=70)], key="paper", cam=C("wide", "push"), top=[src(*DIG, w(111, "perdón", dt=-.2))], gags=[("sfx", L0(111) + .1, "file:pop", .35)], name="e_lista")
X(L1(112), SEV, "patio14" if False else "camp18@overcast", [pj(K12("l220", 1), 960, 1040, "camp18", 84, "enfermo22", 1.26)], cam=C("full", "push"), top=[lab(960, 125, "1 · la enfermedad", a0(112, .1), 72, (50, 120, 70), box=True)], gags=[("sfx", L0(112) + .1, "file:pop", .35)], name="e_enfermedad")
X(L1(113), SEV, "cuartel22@golden", [pj(K12("l220", 2), 800, 1035, CT, 76, "comrade", 1.08, look=84, sd=1), pj("madre22", 1010, 1035, CT, 104, "comrade", 1.08, look=96, sd=-1)], cam=C("full", "push"), top=[lab(960, 125, "2 · la familia", a0(113, .2), 72, (50, 120, 70), box=True)], gags=[("sfx", L0(113) + .2, "file:pop", .35)], name="e_familia")
X(L1(114), SEV, "atras22@day", [anda("fugitivo", 1080, 640, 620, 1030, AT, 1.0, run=True, brow="fear"), anda(K12("l220", 4), 1140, 560, 1180, 900, AT, 1.0, run=True, wp=None, sh=None)], cam=C("full", "handheld"), top=[lab(960, 125, "3 · un esclavo fugitivo", w(114, "esclavo", dt=-.3), 62, (50, 120, 70), box=True)], gags=[("sfx", L0(114), "march:2.2", .5)], name="e_esclavo_fugitivo")
X(L1(115), SEV, "cuartel22@day", [pj("novato", 1060, 1035, CT, 94, "tabla22", 1.08, brow="fear"), pj("cent220", 560, 1035, CT, 72, "exige", 1.10, wp="vitis", look=80)], cam=C("full", "push"), top=[lab(960, 125, "4 · ser un novato", w(115, "novato", dt=-.2), 70, (50, 120, 70), box=True)], gags=[snd(115, "novato", "file:pop", .35)], name="e_novato")
X(cut(116, "si volvías"), SEV, "scrib", [tbl(960, 1035, 600, .95), fc("paulo22", 960, 1005, 590, 88, "talk")], cam=C("full", "push"), key="interior", tags=[("Paulo", "jurista, hacia 210", wt(116, "Paulo") - .1)], name="e_paulo")
X(L1(116), SEV, "atras22@bluehour", [pj("vuelve", 960, 1035, AT, 88, "rinde" if False else "suplica22", 1.06), pj("ladron", 500, 1035, AT, 60, "guard", 1.06, look=74), pj("ladron", 1440, 1035, AT, 120, "exige", 1.06, look=106, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "5 · los ladrones", w(116, "ladrones", dt=-.5), 72, (50, 120, 70), box=True)], gags=[snd(116, "retenido", "drums:1", .45), snd(116, "ladrones", "monedas:.8", .4)], name="e_ladrones")
X(L1(117), SEV, "cuartel22@day", [pj("cent220", 620, 1035, CT, 78, "read", 1.10, wp=None), pj("vuelve", 1220, 1035, CT, 100, "bow", 1.08)], cam=C("full", "push"), top=[lab(960, 125, "recuperabas tu puesto", w(117, "recuperabas", dt=-.1), 66, (50, 120, 70), box=True), src(*DIG, w(117, "puesto", dt=-.1))], gags=[snd(117, "puesto", "file:ting", .35)], name="e_recuperabas_puesto")
hostx(L1(118), "talk", .88, 84, mouth="laugh", name="e_casi_divertido")
X(L1(119), SEV, "cuartel22@day", [pj("vuelve", 1180, 1035, CT, 100, "tale", 1.08, brow="worried"), pj("cent220", 640, 1035, CT, 76, "think", 1.10, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "«me han asaltado»", w(119, "asaltado", dt=-.3), 72, box=True)], name="e_lo_habian_asaltado")
CU(L1(120), SEV, "paulo22", "scrib", 86, "shrug", .86, key="interior", over=[lab(960, 140, "«que lo demuestre»", w(120, "demuestre", dt=-.3), 72, box=True)], name="e_que_lo_demuestre")
hostx(L1(121), "refuse", .90, 84, name="e_corregir")
X(cut(122, "no aparece"), AD67, "camino22@sunset", [pj("tu", 960, 1035, CM, 84, "carga22", 1.08, **PK70)], cam=C("full", "push"), top=[lab(960, 125, "por agotamiento", w(122, "agotamiento", dt=-.2), 74, box=True)], name="e_por_agotamiento")
X(L1(122), NOW, "parch", over=[lab(960, 420, "¿pena de muerte?", w(122, "aparece", dt=-.2), 120), crossed(960, 430, 300, w(122, "vida", dt=-.3)), lab(960, 780, "no en las leyes que conservamos", w(122, "vida", dt=-.1), 60, AZ)], key="paper", cam=C("wide", None), gags=[snd(122, "vida", "poste:.5", .5)], name="e_no_es_crimen")
X(L1(123), NOW, "parch", over=[lista22([("huir", w(123, "huir", dt=-.1), "no"), ("esconderse", w(123, "esconderse", dt=-.1), "no"), ("abandonar un puesto", w(123, "abandonar", dt=-.1), "no")], 700, 340, 190, 92)], key="paper", cam=C("wide", None), acts=[], gags=[snd(123, q, "poste:.4", .45) for q in ("huir", "esconderse", "abandonar")], under=[lab(960, 170, "lo que se castigaba", a0(123, .1), 58)], name="e_lo_que_se_castigaba")
hostx(L1(124), "point", .94, 84, brow="raised", name="e_cuidado")
X(L1(125), SEV, "cuartel22@day", [pj(K12("l220", i), x, g, CT, p_, "idle", 1.06) for i, x, g, p_ in ((0, 440, 1010, 78), (3, 960, 1035, 90), (6, 1480, 1010, 102))], cam=C("full", "push"), top=[lab(960, 125, "un ejército profesional", w(125, "profesional", dt=-.4), 64, box=True)], name="e_ejercito_profesional")
X(L1(126), NUMA, "llanura18@sunset", [pj("emiliano", 960, 1035, "llanura18", 88, "proud", 1.12)], under=[mass("h133", 13, 1, "llanura18", 200, 1720, 760, 766, 90, "idle", k=.95)], cam=C("full", "push"), top=[lab(960, 125, "del hombre que mandaba", w(126, "hombre", dt=-.2), 64, box=True)], gags=[snd(126, "mandaba", "drums:1", .5)], name="e_el_que_mandaba")
hostx(L1(127), "talk", .86, 84, name="e_lo_que_viene")
X(L1(128), NOW, "camp18@day", [pj("host", 960, 1040, "camp18", 84, "apunta20", 1.26, mouth="smile")], under=[mass("leg70", 11, 1, "camp18", 260, 1660, 760, 766, 90, "idle", k=1.2)], cam=C("full", "push"), gags=[snd(128, "lista", "tuba:1", .4)], name="e_pasemos_lista")
X(L1(129), AD67, "camino22@day", columna("leg70", CM, 4, 3, 600, 1010, 320, start=3) , cam=C("full", "push"), top=[lab(960, 125, "tu sitio en la columna", w(129, "sitio", dt=-.2), 66, (50, 120, 70), box=True)], gags=[("sfx", L0(129), "march:3.6", .45)], name="e_tu_sitio")
X(L1(130), NOW, "estudio22", [pj("host", 420, 1035, "estudio22", 76, "point", 1.05, mouth="smile")], cam=C("wide", "push"), key="interior", top=[sub_card], gags=[snd(130, "Suscríbete", "file:ting", .4), snd(130, "trompeta", "tuba:1.4", .45)], name="e_suscribete")
X(cut(131, "enfermedad"), NOW, "estudio22", [pj("host", 960, 1035, "estudio22", 86, "wave", 1.08, mouth="smile")], cam=C("full", "push"), key="interior", name="e_tranquilo")
X(L1(131), NOW, "parch", over=[lista22([("enfermedad", w(131, "enfermedad", dt=-.1), "si"), ("familia", w(131, "familia", dt=-.1), "si"), ("ladrones", w(131, "ladrones", dt=-.1), "si")], 780, 340, 190, 100)], key="paper", cam=C("wide", None), gags=[snd(131, q, "file:pop", .35) for q in ("enfermedad", "familia", "ladrones")], name="e_tres_excusas")
X(L1(132), NOW, ("map", "mun22"), over=[ruta20("mun22", [(12.5, 41.9), (7, 43.6), (1.5, 42.0), (-2.4, 41.8)], w(132, "marcha", dt=-.2), 1.6), pls(*pt("mun22", -2.4, 41.8), w(132, "Hispania", dt=0))], cam=C("wide", None), gags=[snd(132, "marcha", "march:2", .5)], name="e_a_hispania")


# ------------------------------------------------------------------ 133–163 Numancia
X(L1(133), NUMA, "numancia20@morning", cam=C("wide", "push"), top=[carta(5, "Numancia", a0(133, .1), None), bt(["134 a. C."], w(133, "treinta", dt=0), 100, 170)], gags=[("sfx", L0(133) + .2, "file:ting", .3), snd(133, "treinta", "drums:1.2", .5)], name="n_carta")
X(L1(134), NUMA, ("map", "cel22"), over=[punto("cel22", -2.44, 41.81, "Numancia", w(134, "ciudad", dt=-.1), 70), pls(*pt("cel22", -2.44, 41.81), w(134, "ciudad", dt=0))], cam=C("full", "push", None, (.6, .5)), gags=[snd(134, "estrellándose", "swords:1.4", .4), snd(134, "ciudad", "file:pop", .35)], name="n_mapa")
X(L1(135), NUMA, "numancia20@overcast", under=[], cam=C("full", "push"), gags=[("sfx", L0(135) + .1, "drums:1.4", .6)], name="n_numancia")
X(L1(136), NUMA, "llanura18@day", [pj("emiliano", 960, 1035, "llanura18", 86, "proud", 1.14)], under=[mass("h133", 12, 1, "llanura18", 220, 1700, 760, 766, 90, "idle", k=.95)], cam=C("full", "push"), tags=[("Escipión Emiliano", "destruyó Cartago en el 146 a. C.", wt(136, "Escipión") - .1)], gags=[snd(136, "Cartago", "fire:1.2", .35)], name="n_escipion")
CU(L1(137), NUMA, "emiliano", "flojo22@day", 86, "look_far", .86, brow="raised", name="n_lo_primero_que_ve")
X(cut(138, "adivinos"), NUMA, "flojo22@day", [pj(K12("mer", 0), 420, 1030, FJ, 74, "offer", 1.04), pj(K12("mer", 1), 960, 1040, FJ, 88, "tale", 1.06), pj(K12("h133", 1), 1440, 1030, FJ, 104, "toast", 1.04, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "comerciantes", w(138, "comerciantes", dt=-.1), 70, box=True)], gags=[("sfx", L0(138), "crowd:3", .4), snd(138, "comerciantes", "monedas:1", .4)], name="n_comerciantes")
X(L1(138), NUMA, "flojo22@golden", [pj(K12("adi", 0), 520, 1035, FJ, 76, "offer", 1.06), pj(K12("adi", 1), 1000, 1040, FJ, 92, "point", 1.04), cosa(utiles22, 1480, 1010, FJ, 1.1)], cam=C("full", "push"), top=[lab(960, 125, "adivinos y comodidades", w(138, "adivinos", dt=0), 64, box=True)], gags=[snd(138, "carros", "gallop:.8", .25)], name="n_adivinos")
X(L1(139), NUMA, "flojo22@overcast", [pj("emiliano", 480, 1040, FJ, 70, "exige", 1.12, look=78, mouth="shout"), anda(K12("mer", 2), 1000, 1000, 1180, 1050, FJ, .98, brow="fear"), pj(K12("adi", 0), 1520, 1010, FJ, 112, "recula", 1.0, brow="fear")], cam=C("full", "handheld"), gags=[snd(139, "echa", "drums:1", .55), snd(139, "todos", "crowd:1", .45)], name="n_los_echa")
X(L1(140), NUMA, "flojo22@overcast", [pj(K12("h133", 3), 960, 1040, FJ, 80, "soborno", 1.08, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "carros, en venta", w(140, "carros", dt=-.3), 72, box=True)], gags=[snd(140, "Vende", "monedas:1.2", .5)], name="n_vende_carros")
X(cut(141, "y él mismo"), NUMA, "camp18@day", [cosa(cama22, 960, 960, "camp18", 1.9)], over=[crossed(960, 800, 260, w(141, "camas", dt=-.1))], cam=C("full", None), gags=[snd(141, "camas", "poste:.5", .5)], name="n_prohibe_camas")
X(L1(141), NUMA, "camp18@night", [cosa(paja22, 960, 900, "camp18", 1.7), *sleeper(880, 890, 620, "emiliano", blanket=(44, 40, 46))], over=[torches([(420, 720, 16), (1500, 720, 16)])], cam=C("full", "push"), top=[lab(960, 125, "el primero en dormir sobre paja", w(141, "primero", dt=-.1), 58, box=True)], gags=[("sfx", L0(141) + 1.8, "night:2.6", .5)], name="n_sobre_paja")
X(L1(142), NUMA, "llanura18@day", [jin_e(K12("h133", 2), 960, 1000, "llanura18", 72, gait="stand", coat="grey")], over=[crossed(960, 700, 260, w(142, "mula", dt=0))], cam=C("full", None), gags=[snd(142, "mula", "poste:.5", .5)], name="n_ni_en_mula")
CU(cut(143, "de un hombre"), NUMA, "emiliano", "llanura18@day", 88, "talk", .88, brow="angry", name="n_que_se_puede_esperar")
X(L1(143), NUMA, "llanura18@day", [anda(K12("h133", i), 960 + (x - 960) * .5, 660, x, 1030, "llanura18", 1.05, sh=None, wp=None) for i, x in ((0, 480), (4, 960), (5, 1440))], cam=C("full", "push"), top=[lab(960, 125, "a pie", w(143, "pie", dt=-.4), 88, RED_, box=True)], gags=[("sfx", L0(143) + 3, "march:2.4", .5)], name="n_ir_a_pie")
X(L1(144), NUMA, "llanura18@morning", [anda(K12("h133", i), 960 + (x - 960) * .5, 640, x, 1020, "llanura18", 1.04, run=True, wp="gladius") for i, x in ((1, 420), (2, 960), (3, 1500))], cam=C("full", "handheld"), gags=[("sfx", L0(144), "march:2", .55)], name="n_entrenarlos")
X(cut(145, "y cada día"), NUMA, "camp18@morning", [pj(K12("h133", 0), 480, 1030, "camp18", 74, "hammer", 1.22, sh=None, wp=None), cosa(tienda22, 1000, 960, "camp18", 1.8), pj(K12("h133", 5), 1500, 1030, "camp18", 106, "pull", 1.22, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "lo construyen", w(145, "construyen", dt=-.1), 72, box=True)], gags=[snd(145, "construyen", "poste:.5", .5), snd(145, "campamento", "poste:.5", .5)], name="n_construyen")
X(L1(145), NUMA, "camp18@sunset", [cosa(lambda rig, t: tienda22(rig, t, baja=ease_io(prog(t, .3, 1.2))), 1000, 960, "camp18", 1.8), pj(K12("h133", 0), 480, 1030, "camp18", 70, "pull", 1.22, sh=None, wp=None), pj(K12("h133", 5), 1500, 1030, "camp18", 110, "pull", 1.22, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "lo destruyen", w(145, "destruyen", dt=-.3), 72, RED_, box=True)], gags=[snd(145, "destruyen", "poste:.7", .6)], name="n_destruyen")
X(L1(146), NUMA, "foso18@day", [pj(K12("h133", i), x, g, "foso18", p_, a_, 1.06, sh=None, wp=None) for i, x, g, p_, a_ in ((1, 440, 1020, 76, "dig"), (2, 960, 1035, 90, "dump"), (3, 1480, 1020, 104, "dig"))], cam=C("full", "push"), gags=[snd(146, "Cavan", "chop:.8", .5), snd(146, "llenar", "chop:.8", .5)], name="n_fosos")
X(L1(147), NOW, "parch", over=[sol22(a0(147, .0), n=8), lab(960, 640, "con el tiempo medido", w(147, "tiempo", dt=-.2), 76, RED_)], key="paper", cam=C("wide", "push"), gags=[snd(147, "medido", "file:ting", .35)], name="n_tiempo_medido")
hostx(L1(148), "point", .90, 84, brow="raised", name="n_nuestro_tema")
X(cut(149, "los soldados"), 140, "scrib", [tbl(960, 1035, 600, .95), fc("apiano", 960, 1005, 590, 88, "write")], cam=C("full", "push"), key="interior", tags=[("Apiano", "historiador griego, siglo II", wt(149, "Apiano") - .1)], name="n_apiano")
X(L1(149), NUMA, "llanura18@day", [anda(K12("h133", 1), 700, 640, 330, 1000, "llanura18", 1.0, sh=None, wp=None), pj(K12("h133", 2), 860, 800, "llanura18", 120, "drink", .95, sh=None, wp=None), anda(K12("h133", 4), 1240, 600, 1560, 960, "llanura18", 1.0, sh=None, wp=None), pj(K12("h133", 5), 1120, 1040, "llanura18", 70, "sentado", 1.05, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "cada uno por su lado", w(149, "dispersaban", dt=-.2), 64, box=True)], gags=[snd(149, "dispersaban", "march:1.6", .3)], name="n_se_dispersaban")
def cuadro22(at, cierra=None):
    """the marching square on paper: men on the four sides, the baggage inside"""
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at) + 1.0)); r = random.Random(5); P = [(960 + (i - 6) * 84, 270) for i in range(13)] + [(960 + (i - 6) * 84, 790) for i in range(13)] + [(960 - 504, 270 + 87 * j) for j in range(1, 6)] + [(960 + 504, 270 + 87 * j) for j in range(1, 6)]
        for x, y in P: a, b = r.uniform(200, 1720), r.uniform(200, 880); mini22(pen, lerp(a, x, u), lerp(b, y, u) + 2 * math.sin(t * 5 + x), 25)
        if u > .8: [mini22(pen, 960 + (i - 2) * 150, 530, 34, (150, 122, 96), True) for i in range(5)]
    return f
X(L1(150), NUMA, "parch", over=[cuadro22(w(150, "avanzar", dt=0)), lab(960, 920, "en formación cuadrada", w(150, "formación", dt=-.1), 74, RED_)], key="paper", cam=C("wide", None), top=[src(*API("86"), w(150, "cuadrada", dt=0))], gags=[snd(150, "avanzar", "march:1.6", .5)], name="n_formacion_cuadrada")
X(L1(151), NUMA, "llanura18@day", columna("h133", "llanura18", 5, 3, 620, 1020, 300, s="s150", pk=False, wp=None), cam=C("full", "push"), top=[lab(960, 125, "nadie cambia de sitio", w(151, "nadie", dt=-.1), 66, box=True)], gags=[("sfx", L0(151), "march:3.6", .5)], name="n_cada_uno_su_lugar")
X(L1(152), NUMA, "llanura18@overcast", [pj(K12("enf", 6), 960, 1035, "llanura18", 88, "sentado", 1.06, brow="sad", hp=18)], under=[lejos("h133", "llanura18", 6, 3, 700, 1220, 500, 540, 270, vel=6, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "¿en la cuneta?", w(152, "cuneta", dt=-.3), 72, box=True)], gags=[("sfx", L0(152), "wind:2.6", .4)], name="n_en_la_cuneta")
hostx(L1(153), "refuse", 1.0, 84, name="n_pues_no")
X(cut(154, "y se acercaba"), NUMA, "llanura18@day", [Rider3("emiliano", 700, 1000, H12("llanura18", 1000, .92), 66, "walk", wp=None, look="cam", coat="white", cloth=(44, 40, 46), hz=_hz("llanura18"))], under=[mass("h133", 12, 1, "llanura18", 200, 1720, 720, 726, 90, "idle", k=.95)], cam=C("full", "push"), gags=[("sfx", L0(154), "gallop:2.4", .35)], name="n_recorria_la_columna")
X(L1(154), NUMA, "llanura18@day", [jin_e("emiliano", 1240, 620, "llanura18", x1=1100, g1=980, coat="white", cloth=(44, 40, 46)), pj(K12("enf", 1), 480, 1030, "llanura18", 78, "apoyado22", 1.02), pj(K12("h133", 1), 640, 1020, "llanura18", 88, "sostiene22", 1.04, lado=-1, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "a la parte de atrás", w(154, "atrás", dt=-.4), 68, RED_, box=True)], gags=[("sfx", L0(154) + 2.6, "gallop:2", .35)], name="n_a_la_parte_de_atras")
X(L1(155), NUMA, "llanura18@day", [pj(K12("enf", i), x, g, "llanura18", p_, a_, 1.05) for i, x, g, p_, a_ in ((1, 420, 1010, 78, "enfermo22"), (2, 960, 1040, 88, "hurt"), (4, 1480, 1010, 102, "enfermo22"))], cam=C("full", "push"), gags=[("sfx", L0(155), "wind:3", .35)], name="n_los_que_no_pueden_mas")
X(cut(156, "y les cedieran"), NUMA, "llanura18@day", [pj("emiliano", 420, 1035, "llanura18", 70, "exige", 1.10, look=76), jin_e(K12("cv134", 1), 1130, 1000, "llanura18", 70, gait="stand", brow="raised")], cam=C("full", "push"), top=[lab(560, 125, "«¡abajo!»", w(156, "bajaran", dt=-.1), 84, RED_, box=True)], gags=[snd(156, "ordenaba", "drums:.8", .45), snd(156, "caballo", "gallop:.8", .3)], name="n_bajad_del_caballo")
X(L1(156), NUMA, "llanura18@golden", [jin_e(K12("enf", 1), 1120, 1000, "llanura18", 68, gait="stand", **FIEBRE), pj(K12("cv134", 1), 620, 1035, "llanura18", 82, "guia22", 1.08)], cam=C("full", "push"), top=[src(*API("86"), w(156, "montura", dt=-.2))], gags=[snd(156, "montura", "drums:1", .4)], name="n_cedieran_la_montura")
X(L1(157), NUMA, "llanura18@day", [mula(1240, 1000, "llanura18", 110, 1.0), pj(K12("h133", 0), 780, 1035, "llanura18", 76, "reparte22", 1.08, sh=None, wp=None), pj(K12("h133", 3), 420, 1030, "llanura18", 80, "carga22", 1.05, **PKS("s150"))], cam=C("full", "push"), top=[lab(960, 125, "el peso, entre todos", w(157, "repartía", dt=-.1), 66, box=True)], gags=[snd(157, "mulas", "gallop:.8", .25), snd(157, "repartía", "poste:.4", .45)], name="n_reparte_el_peso")
hostx(L1(158), "think", .90, 84, name="n_piensa_en_la_escena")
X(L1(159), NUMA, "llanura18@golden", [anda(K12("cv134", 2), 940, 760, 960, 1035, "llanura18", 1.10, wp=None)], over=[polvo([(700, 1010, 120), (1220, 1010, 120)])], cam=C("full", "push"), gags=[("sfx", L0(159), "march:2.4", .4)], name="n_jinete_por_el_polvo")
X(L1(160), NUMA, "llanura18@golden", [jin_e("enf_a", 1000, 720, "llanura18", x1=1120, g1=1000, **FIEBRE), anda(K12("cv134", 2), 760, 760, 620, 1035, "llanura18", 1.06, wp=None)], over=[polvo([(700, 1010, 100)])], cam=C("full", "push"), top=[lab(520, 125, "un soldado con fiebre", w(160, "soldado", dt=-.1), 64, box=True)], gags=[("sfx", L0(160), "gallop:3", .3)], name="n_un_soldado_con_fiebre")
CU(L1(161), NUMA, "emiliano", "llanura18@golden", 86, "refuse", .88, name="n_no_era_ternura")
hostx(L1(162), "shrug", .94, 84, mouth="smirk", name="n_o_no_solo")
X(cut(163, "una columna"), NUMA, "llanura18@day", [pj("emiliano", 960, 1035, "llanura18", 86, "point", 1.12)], under=[mass("h133", 12, 2, "llanura18", 220, 1700, 680, 770, 90, "idle", k=.95)], cam=C("full", "push"), name="n_lo_mismo_que_vegecio")
X(L1(163), NOW, "parch", over=[cuerda22(), lab(960, 830, "tan fuerte como el último", w(163, "fuerte", dt=-.1), 84, RED_), ring(1560 - 14 * 74, 490, 70, 190, w(163, "último", dt=-.1))], key="paper", cam=C("wide", None), gags=[snd(163, "último", "drums:1.2", .55)], name="n_el_ultimo_hombre")
# ------------------------------------------------------------------ 164–192 Palantia
X(L1(164), PAL, "palantia22@overcast", cam=C("wide", "push"), top=[carta(6, "Palantia", a0(164, .1), None)], gags=[("sfx", L0(164) + .2, "file:ting", .3), ("sfx", L0(164), "wind:4", .4)], name="p_carta")
X(cut(165, "otro ejército"), NOW, "parch", over=[timeline(560, -138, -132, [(-136, "Palantia", w(165, "treinta", dt=0), True), (-134, "Numancia", a0(165, .2), True)], a0(165, .0), a0(165, .8))], key="paper", cam=C("wide", None), gags=[snd(165, "treinta", "file:pop", .35)], name="p_dos_anos_antes")
X(cut(165, "una ciudad"), PAL, "palantia22@day", [pj(K12("l145", i), x, 1030, PT, p_, "idle", 1.05, wp="pilum") for i, x, p_ in ((1, 420, 78), (3, 1500, 102))], under=[mass("l145", 12, 1, PT, 300, 1620, 830, 836, 270, "idle", k=.95)], cam=C("full", "push"), gags=[snd(165, "asediaba", "march:1.6", .4)], name="p_asediaba")
X(L1(165), PAL, ("map", "cel22"), over=[punto("cel22", -4.53, 42.01, "Palantia", w(165, "ciudad", dt=-.1), 70), punto("cel22", -2.44, 41.81, "Numancia", -9, 46), pls(*pt("cel22", -4.53, 42.01), w(165, "ciudad", dt=0))], cam=C("full", "push", None, (.36, .48)), gags=[snd(165, "Palencia", "file:pop", .35)], name="p_mapa_palantia")
X(L1(166), PAL, "camp18@day", [pj("lepido", 640, 1040, "camp18", 78, "proud", 1.28), pj("bruto", 1280, 1040, "camp18", 102, "idle", 1.28)], cam=C("full", "push"), top=[lab(470, 150, "Emilio Lépido", w(166, "Emilio", dt=-.1), 58, box=True), lab(1450, 150, "Décimo Bruto", w(166, "Décimo", dt=-.1), 58, box=True)], name="p_lepido_y_bruto")
X(L1(167), PAL, "curia18", [fc("senador", 420, 1010, 560, 74, "refuse"), fc("nasica", 960, 1035, 600, 88, "read"), fc("senador_b", 1500, 1010, 560, 104, "refuse")], cam=C("full", "push"), key="interior", top=[lab(960, 125, "«no empieces esa guerra»", w(167, "empezara", dt=-.3), 62, box=True)], name="p_el_senado")
CU(L1(168), PAL, "lepido", "camp18@day", 86, "refuse", .88, brow="angry", name="p_siguio_adelante")
X(L1(169), PAL, "palantia22@sunset", under=[mass("l145", 13, 1, PT, 260, 1660, 830, 836, 270, "idle", k=.95, sh=None, wp=None)], cam=C("full", "push"), gags=[("sfx", L0(169), "wind:1.4", .4)], name="p_se_alargo")
X(L1(170), PAL, "camp18@overcast", [cosa(lambda rig, t: gym22.fuego22(rig, t, True), 1160, 1010, "camp18", 1.4), pj(K12("l145", 2), 700, 1035, "camp18", 78, "sentado", 1.24, sh=None, wp=None, brow="sad", hp=16)], cam=C("full", "push"), gags=[("sfx", L0(170), "fire:1.4", .35)], name="p_se_acabo_la_comida")
X(cut(171, "y después"), PAL, "camp18@overcast", [Mula22(960, 1000, H12("camp18", 1000, 1.25), 60, cae=w(171, "animales", dt=.1) and .9, carga=None)], cam=C("full", "push"), gags=[snd(171, "animales", "poste:.6", .5)], name="p_mueren_los_animales")
X(L1(171), PAL, "camp18@bluehour", [pj(K12("enf", 0), 520, 1030, "camp18", 78, "enfermo22", 1.20), pj(K12("enf", 4), 1000, 1040, "camp18", 90, "hurt", 1.20, fall_at=w(171, "morir", dt=0)), pj(K12("enf", 3), 1480, 1030, "camp18", 104, "mourn", 1.20)], cam=C("full", "push"), gags=[snd(171, "morir", "drums:1.6", .5)], name="p_mueren_los_hombres")
X(L1(172), PAL, "camp18@night", [pj("lepido", 660, 1035, "camp18", 76, "think", 1.26), pj("bruto", 1260, 1035, "camp18", 104, "refuse", 1.26)], over=[torches([(960, 780, 20)]), glow(960, 780, 420, 60)], cam=C("full", "push"), gags=[("sfx", L0(172), "night:2.6", .45)], name="p_aguantaron")
X(L1(173), PAL, "camp18@night", [pj("lepido", 960, 1040, "camp18", 86, "exige", 1.30, mouth="shout")], under=[mass("l145", 11, 1, "camp18", 260, 1660, 760, 766, 90, "idle", k=1.2, sh=None, wp=None)], over=[torches([(420, 700, 18), (1500, 700, 18)])], cam=C("full", "push"), top=[lab(960, 125, "¡retirada!", w(173, "retirarse", dt=-.2), 90, RED_, box=True)], gags=[snd(173, "noche", "drums:1", .5), snd(173, "orden", "crowd:1.6", .45)], name="p_orden_de_retirarse")
X(L1(174), PAL, "camp18@night", [anda("cent150", 700, 680, 420, 1035, "camp18", 1.26, run=True, wp="vitis", mouth="shout"), anda(K12("l145", 1), 960, 620, 1000, 1000, "camp18", 1.22, run=True, sh=None, wp=None), anda("tribuno", 1240, 680, 1500, 1035, "camp18", 1.26, run=True, mouth="shout")], over=[torches([(300, 660, 16), (1620, 660, 16)])], cam=C("full", "handheld"), gags=[("sfx", L0(174), "march:3", .5), ("sfx", L0(174) + .3, "crowd:2.4", .45)], name="p_metiendo_prisa")
X(L1(175), PAL, "rastrojo22@night", under=[mass("l145", 14, 3, RJ, 200, 1720, 560, 680, 270, "idle", k=.85, march=True, vel=12, sh=None, wp=None)], cam=C("wide", "push"), top=[lab(960, 125, "antes de que amanezca", w(175, "antes", dt=-.1), 64, box=True)], gags=[("sfx", L0(175), "march:2.4", .4)], name="p_antes_del_amanecer")
X(L1(176), PAL, "camp18@bluehour", [cosa(tienda22, 480, 950, "camp18", 1.7), cosa(utiles22, 1080, 1010, "camp18", 1.4), cosa(tienda22, 1560, 930, "camp18", 1.6)], cam=C("full", "push"), top=[src(*API("82"), w(176, "Apiano", dt=0))], gags=[("sfx", L0(176), "wind:3.4", .5)], name="p_lo_dejaron_todo")
X(L1(177), PAL, "camp18@bluehour", [cosa(camilla22, 720, 1010, "camp18", 1.25), pj(K12("enf", 2), 1160, 1035, "camp18", 88, "sentado", 1.22, brow="sad", hp=14), pj(K12("enf", 6), 1560, 1010, "camp18", 104, "enfermo22", 1.18)], cam=C("full", "push"), top=[lab(960, 125, "a los enfermos y heridos", w(177, "enfermos", dt=-.1), 62, RED_, box=True)], gags=[snd(177, "enfermos", "drums:1.6", .55)], name="p_tambien_a_los_enfermos")
CU(L1(178), PAL, K12("enf", 2), "camp18@bluehour", 88, "look_far" if False else "idle", .88, brow="fear", eyes="wide", mouth="open", name="p_entendieron_enseguida")
X(L1(179), PAL, "camp18@bluehour", [pj(K12("enf", 3), 720, 1035, "camp18", 88, "agarra22", 1.26, lado=1), pj(K12("l145", 1), 950, 1020, "camp18", 92, "zafa22", 1.24, sh=None, wp=None), pj(K12("enf", 1), 1500, 1020, "camp18", 100, "agarra22", 1.20, lado=-1), pj(K12("l145", 5), 1290, 1010, "camp18", 88, "zafa22", 1.20, sh=None, wp=None)], cam=C("full", "push"), gags=[("sfx", L0(179), "crowd:1.8", .45)], name="p_se_agarraban")
X(L1(180), PAL, "camp18@bluehour", [pj(K12("enf", 6), 960, 1040, "camp18", 88, "suplica22", 1.40)], under=[lejos("l145", "camp18", 6, 2, 700, 1220, 660, 700, 270, vel=14, k=1.15, sh=None, wp=None)], cam=C("full", "push"), gags=[("sfx", L0(180), "march:2.4", .35), ("sfx", L0(180) + .4, "crowd:2", .4)], name="p_les_rogaban")
CU(L1(181), 140, "apiano", "scrib", 86, "mourn" if False else "think", .86, key="interior", name="p_apiano_no_dice")
X(L1(182), PAL, "camp18@dawn", [cosa(camilla22, 960, 1010, "camp18", 1.4)], cam=C("full", "push"), gags=[("sfx", L0(182), "wind:2.6", .5)], name="p_no_hace_falta_imaginacion")
hostx(L1(183), "refuse", .86, 84, name="p_tampoco_les_fue_mejor")
X(cut(184, "por los costados"), PAL, "rastrojo22@dawn", rush("vac", 6, RJ, 300, 1620, 580, 1000, k=1.02, carry="charge"), over=[polvo([(520, 1000, 120), (1400, 1000, 120)])], cam=C("full", "handheld"), gags=[("sfx", L0(184), "march:3", .55), ("sfx", L0(184) + .4, "crowd:2.6", .5)], name="p_salieron_detras")
X(cut(184, "desde el"), PAL, "rastrojo22@day", lucha(RJ, w(184, "costados", dt=.2), 0, a="vac", b="l145", wa="hispana", wb="gladius", step=.5), over=[polvo([(480, 1010, 100), (1440, 1010, 100)])], cam=C("full", "handheld"), gags=[snd(184, "costados", "swords:2.6", .55)], name="p_costados_y_espalda")
X(L1(184), PAL, "rastrojo22@golden", [pj(K12("l145", 3), 560, 1030, RJ, 80, "apoyado22", 1.02, sh=None, wp=None), pj(K12("l145", 4), 720, 1030, RJ, 92, "sostiene22", 1.04, lado=-1, sh=None, wp=None), pj(K12("l145", 0), 1360, 1035, RJ, 98, "rguard", 1.06, wp="gladius")], over=[rain14(9, a0(184, 4.8), L1(184), (200, 1700, 900, 1050), ("flecha",), 7)], cam=C("full", "push"), top=[lab(960, 125, "de sol a sol", w(184, "tarde", dt=-.5), 72, box=True)], gags=[("sfx", L0(184) + 5, "arrows:1.6", .45)], name="p_hasta_la_tarde")
X(L1(185), PAL, "rastrojo22@bluehour", [pj(K12("l145", n), x, g, RJ, p_, "hurt", 1.04, sh=None, wp=None, fall_at=w(185, "caer", dt=q)) for n, x, g, p_, q in ((1, 420, 840, 78, 0), (2, 660, 900, 100, .3), (6, 1240, 860, 84, .5), (5, 1500, 920, 104, .8), (3, 940, 960, 90, 1.1))], cam=C("full", "push"), gags=[snd(185, "caer", "poste:.6", .5), ("sfx", L0(185) + 2.4, "night:2.6", .4)], name="p_se_dejaron_caer")
CU(L1(186), PAL, K12("l145", 3), "rastrojo22@bluehour", 88, "hurt", .86, sh=None, wp=None, eyes="half", hp=14, name="p_no_podian_mas")
X(L1(187), PAL, "rastrojo22@night", under=[mass("vac", 14, 2, RJ, 200, 1720, 600, 680, [(0, 90), (1.0, 90)] if False else 270, "idle", k=.9, march=True, vel=12)], over=[farfires(16, 4, 470, 500)], cam=C("full", "push"), top=[lab(960, 125, "dieron media vuelta", w(187, "dieron", dt=-.1), 68, box=True)], gags=[("sfx", L0(187), "march:4", .35), snd(187, "vuelta", "drums:1", .45)], name="p_media_vuelta")
X(L1(188), PAL, "rastrojo22@night", [pj(K12("vac", 1), 960, 1035, RJ, 88, "cielo", 1.10)], over=[rayos(5, 2, 40)], cam=C("full", "push"), top=[lab(960, 125, "«algún dios los detuvo»", w(188, "algún", dt=-.1), 64, box=True), src(*API("82"), w(188, "dios", dt=0))], gags=[snd(188, "dios", "thunder:1.8", .45)], name="p_algun_dios")
X(L1(189), PAL, "curia18", [fc("lepido", 960, 1035, 620, 88, "chained" if False else "bow", torso=None) if False else fc("senador_c", 960, 1035, 600, 88, "mourn"), fc("senador", 440, 1010, 560, 70, "exige"), fc("senador_b", 1480, 1010, 560, 110, "refuse")], cam=C("full", "push"), key="interior", top=[lab(960, 125, "sin mando, sin consulado y con multa", w(189, "perdió", dt=-.1), 54, RED_, box=True)], gags=[snd(189, "multa", "monedas:1.2", .5)], name="p_la_multa")
X(L1(190), -134, "parch", acts=[fc("emiliano", 520, 960, 680, 78, "proud"), fc("lepido", 1400, 960, 680, 102, "proud")], over=[lab(520, 170, "134 a. C.", w(190, "Dos", dt=0), 66), lab(1400, 170, "136 a. C.", w(190, "Dos", dt=.3), 66), lab(960, 560, "2 años", w(190, "años", dt=-.2), 80, RED_)], key="paper", cam=C("wide", None), gags=[snd(190, "años", "file:pop", .35)], name="p_dos_generales")
X(L1(191), NUMA, "llanura18@golden", [jin_e("enf_a", 1100, 1000, "llanura18", 68, gait="walk", **FIEBRE), pj(K12("cv134", 0), 600, 1035, "llanura18", 82, "guia22", 1.06)], cam=C("full", "push"), top=[lab(560, 125, "a caballo", w(191, "caballo", dt=-.2), 84, (50, 120, 70), box=True)], gags=[snd(191, "caballo", "gallop:1.2", .35)], name="p_viajabas_a_caballo")
X(L1(192), PAL, "rastrojo22@night", [pj(K12("enf", 2), 960, 1035, RJ, 88, "sentado", 1.05, brow="fear", eyes="wide")], under=[lejos("l145", RJ, 9, 2, 600, 1320, 480, 500, 270, vel=8, k=.7, sh=None, wp=None)], over=[oscurece(a0(192, 1.0), 4.0, 120)], cam=C("full", "push"), top=[lab(960, 125, "en la oscuridad", w(192, "oscuridad", dt=-.2), 76, RED_, box=True)], gags=[("sfx", L0(192), "march:4.5", .3), snd(192, "pasos", "wind:1.4", .5)], name="p_en_la_oscuridad")
# ------------------------------------------------------------------ 193–215 la puerta
hostx(L1(193), "point", .88, 84, name="g_tercera_posibilidad")
X(L1(194), ATU, "puerta22@day", [pj(K12("enf", 1), 560, 1030, PU, 80, "apoyado22", 1.02), pj(K12("leg54", 1), 720, 1025, PU, 90, "sostiene22", 1.04, lado=-1, sh=None, wp=None), cosa(camilla22, 1340, 1000, PU, 1.05)], cam=C("full", "push"), top=[carta(7, "La puerta", a0(194, .1), None)], gags=[("sfx", L0(194) + .2, "file:ting", .3)], name="g_carta")
hostx(L1(195), "talk", .90, 84, mouth="smile", name="g_lo_sensato")
X(L1(196), ATU, "puerta22@overcast", [pj(K12("leg54", 2), 480, 1030, PU, 76, "rguard", 1.06, wp="pilum"), pj(K12("leg54", 4), 1460, 1030, PU, 104, "rguard", 1.06, wp="pilum")], cam=C("full", "push"), gags=[("sfx", L0(196), "wind:2.4", .45)], name="g_tampoco_seguro")
X(cut(197, "Julio César"), ATU, ("map", "gal21"), over=[punto("gal21", 5.46, 50.78, "Atuatuca", w(197, "cincuenta", dt=0), 66, dy=62)], top=[bt(["53 a. C."], w(197, "tres", dt=0), 96, 900)], cam=C("wide", None), gags=[snd(197, "cincuenta", "drums:1", .45)], name="g_mapa_atuatuca")
X(L1(197), ATU, "puerta22@morning", [pj("cesar_g", 700, 1040, PU, 80, "point", 1.10, wp=None), pj(K12("enf", 4), 1200, 1030, PU, 96, "enfermo22", 1.02), pj(K12("enf", 0), 1500, 1010, PU, 104, "sentado", 1.02)], cam=C("full", "push"), tags=[("Julio César", "campaña de las Galias", wt(197, "Julio") - .1)], name="g_cesar_deja_enfermos")
X(L1(198), ATU, "puerta22@overcast", [pj("baculo", 960, 1040, PU, 86, "enfermo22", 1.10)], cam=C("full", "push"), tags=[("Publio Sextio Báculo", "centurión, enfermo", wt(198, "Publio") - .1)], name="g_baculo")
CU(L1(199), ATU, "baculo", "puerta22@overcast", 88, "idle", .88, eyes="half", brow="sad", over=[lab(960, 140, "cinco días sin comer", w(199, "cinco", dt=-.1), 66, RED_, box=True)], name="g_cinco_dias")
X(L1(200), ATU, "atras22@overcast", [Rider3(K12("sug", i), x, g, H12(AT, g, .92), 80, "gallop", wp="hasta", look="cam", coat=c_, cloth=(104, 84, 62), hz=_hz(AT), route=[(960 + (x - 960) * .5, 560), (x, g)], seed=.27 * i) for i, x, g, c_ in ((0, 420, 1000, "bay"), (1, 960, 1040, "black"), (2, 1500, 1000, "chestnut"))], over=[polvo([(520, 1000, 130), (1400, 1000, 130)])], cam=C("full", "handheld"), gags=[snd(200, "jinetes", "gallop:3.4", .6), snd(200, "puertas", "crowd:1.6", .5)], name="g_jinetes_germanos")
X(cut(201, "cogió las"), ATU, "puerta22@storm", [cosa(tienda22, 1420, 940, PU, 1.5), anda("baculo", 1240, 860, 900, 1040, PU, 1.10, brow="angry")], cam=C("full", "push"), top=[lab(960, 125, "desarmado", w(201, "desarmado", dt=-.1), 74, box=True)], gags=[snd(201, "tienda", "drums:1", .45), snd(201, "encima", "gallop:1.6", .4)], name="g_sale_desarmado")
X(cut(201, "y se plantó"), ATU, "puerta22@storm", [pj("baculo", 860, 1040, PU, 80, "slash", 1.12, wp="gladius", sh=None, brow="angry"), pj(K12("leg54", 3), 1300, 1035, PU, 104, "give", 1.06, sh=None, wp=None, brow="raised")], cam=C("full", "handheld"), gags=[snd(201, "armas", "swords:1", .55)], name="g_coge_las_armas")
X(L1(201), ATU, "puerta22@storm", [pj("baculo", 960, 1040, PU, 88, "rguard", 1.14, wp="gladius", sh="s54", brow="angry", mouth="shout")], cam=C("full", "push", "low"), gags=[snd(201, "plantó", "drums:1.6", .6)], name="g_se_planta_en_la_puerta")
X(L1(202), ATU, "puerta22@storm", [pj("baculo", 960, 1040, PU, 86, "rstab", 1.12, wp="gladius", sh="s54", brow="angry"), pj(K12("sug", 1), 420, 1020, PU, 50, "guard", 1.04, look=66), pj(K12("sug", 2), 1500, 1020, PU, 130, "slash", 1.04, wp="spatha", look=114)], cam=C("full", "handheld"), top=[lab(960, 125, "un enfermo tapando una puerta", w(202, "tapando", dt=-.2), 58, RED_, box=True)], gags=[("sfx", L0(202) + .3, "swords:3.2", .6)], name="g_tapando_la_puerta")
X(L1(203), ATU, "puerta22@storm", [pj("baculo", 960, 900, PU, 88, "hurt", 1.12, wp="gladius", fall_at=w(203, "cayó", dt=0)), pj(K12("leg54", 1), 460, 1030, PU, 70, "rstab", 1.06, wp="gladius"), pj(K12("leg54", 5), 1460, 1030, PU, 110, "rstab", 1.06, wp="gladius")], cam=C("full", "push"), gags=[snd(203, "cayó", "poste:.7", .7), snd(203, "heridas", "swords:1", .45)], name="g_cae_desmayado")
X(L1(204), ATU, "puerta22@overcast", [cosa(camilla22, 960, 980, PU, .95, manta=(150, 50, 44)), pj(K12("leg54", 3), 430, 1030, PU, 72, "pull", 1.06, sh=None, wp=None, look=80), pj(K12("leg54", 6), 1500, 1030, PU, 108, "pull", 1.06, sh=None, wp=None, look=100)], cam=C("full", "push"), top=[src(*BG_("6, 38"), w(204, "mano", dt=0))], gags=[("sfx", L0(204), "march:2.6", .4)], name="g_de_mano_en_mano")
X(L1(205), ATU, "puerta22@day", [pj(K12("leg54", i), x, g, PU, p_, "rguard", 1.08, wp="pilum", brow="angry") for i, x, g, p_ in ((1, 380, 1010, 78), (2, 760, 1035, 86), (4, 1160, 1035, 94), (5, 1540, 1010, 102))], cam=C("full", "push"), top=[lab(960, 125, "había ganado tiempo", w(205, "tiempo", dt=-.3), 68, (50, 120, 70), box=True)], gags=[snd(205, "defender", "march:1.4", .5), snd(205, "muro", "clash:.8", .5)], name="g_gano_tiempo")
X(cut(206, "marchando"), ATU, "trigal22@day", [pj(K12("leg54h", i), x, g, TG, p_, "idle", 1.02, wp="pilum") for i, x, g, p_ in ((0, 520, 1010, 78), (1, 960, 1035, 90), (2, 1400, 1010, 102))], cam=C("full", "push"), top=[lab(960, 125, "300 convalecientes", w(206, "trescientos", dt=-.1), 70, box=True)], gags=[snd(206, "trescientos", "file:pop", .35)], name="g_trescientos")
X(L1(206), ATU, "trigal22@day", [anda(K12("sig54", 1), 960, 640, 960, 1000, TG, .92)] + [anda(K12("leg54h", i), 960 + (x - 960) * .5, g0, x, g1, TG, .96, wp=None) for i, x, g0, g1 in ((3, 560, 620, 980), (4, 1360, 620, 980), (0, 700, 570, 900), (1, 1220, 570, 900))], cam=C("full", "push"), top=[lab(420, 125, "bajo un estandarte", w(206, "estandarte", dt=-.4), 58, box=True)], gags=[("sfx", L0(206) + 5.4, "march:3", .5)], name="g_bajo_un_estandarte")
X(L1(207), ATU, "trigal22@overcast", [Rider3(K12("sug", i), x, 960, H12(TG, 960, .92), p_, "gallop", wp="hasta", look="cam", coat=c_, cloth=(104, 84, 62), hz=_hz(TG), route=[(960 + (x - 960) * .4, 560), (x, 960)], seed=.3 * i) for i, x, p_, c_ in ((3, 460, 80, "grey"), (4, 1440, 100, "bay"))], cam=C("full", "handheld"), gags=[("sfx", L0(207), "gallop:2", .6)], name="g_en_campo_abierto")
X(cut(208, "y llegaron"), ATU, "trigal22@storm", rush("leg54h", 6, TG, 620, 1300, 600, 1010, k=1.0, wp="gladius", carry="charge", spread=.3), cam=C("full", "handheld"), top=[lab(960, 125, "todos a una", w(208, "todos", dt=-.1), 78, (50, 120, 70), box=True)], gags=[snd(208, "apretaron", "clash:.8", .5), snd(208, "cargaron", "crowd:1.6", .6), snd(208, "cargaron", "march:2", .55)], name="g_veteranos_cargan")
X(L1(208), ATU, "puerta22@day", [pj(K12("leg54h", i), x, g, PU, p_, "cheer", 1.06, sh=None, wp=None) for i, x, g, p_ in ((0, 440, 1010, 78), (3, 960, 1035, 90), (4, 1480, 1010, 102))], cam=C("full", "push"), top=[lab(960, 125, "sanos y salvos", w(208, "sanos", dt=-.1), 78, (50, 120, 70), box=True)], gags=[snd(208, "sanos", "crowd:1.6", .5)], name="g_sanos_y_salvos")
X(L1(209), ATU, "trigal22@overcast", [pj(K12("rec53", i), x, g, TG, p_, a_, 1.04, brow="fear") for i, x, g, p_, a_ in ((0, 480, 1010, 78, "recula"), (1, 960, 1035, 90, "shrug"), (2, 1440, 1010, 102, "think"))], cam=C("full", "push"), top=[lab(960, 125, "los reclutas dudan", w(209, "dudó", dt=-.3), 68, box=True)], name="g_reclutas_dudan")
X(L1(210), ATU, "colina17@overcast" if False else "trigal22@overcast", under=[mass("rec53", 6, 2, TG, 330, 610, 500, 520, 90, "guard", k=.9)], over=[ring(470, 500, 230, 80, w(210, "colina", dt=-.1))], cam=C("full", "push", None, (.32, .48)), gags=[snd(210, "colina", "file:pop", .35)], name="g_en_la_colina")
X(L1(211), ATU, "trigal22@storm", rush("rec53", 5, TG, 420, 1100, 580, 960, k=.98, carry="sad"), cam=C("full", "handheld"), gags=[("sfx", L0(211), "march:2.4", .5)], name="g_bajan_tarde_y_mal")
X(L1(212), ATU, "trigal22@storm", dead("rec53", [(420, 800), (760, 900), (1180, 830), (1540, 910)], TG) + [pj(K12("rec53", 5), 960, 860, TG, 90, "hurt", .98, fall_at=.5)], cam=C("full", "push"), gags=[("sfx", L0(212) + .4, "poste:.6", .5), ("sfx", L0(212), "drums:1.6", .55)], name="g_muchos_murieron")
hostx(L1(213), "talk", .88, 84, name="g_la_leccion")
X(L1(214), NOW, "parch", over=[lambda pen, t, D: [mini22(pen, 960 + (i % 6 - 2.5) * 78, 380 + (i // 6) * 110 + 2 * math.sin(t * 5 + i), 34, (60, 120, 80)) for i in range(18)], lab(960, 830, "juntos, pasaban", w(214, "Juntos", dt=0), 90, (50, 120, 70))], key="paper", cam=C("wide", None), gags=[snd(214, "Juntos", "march:1.4", .5)], name="g_juntos")
X(L1(215), NOW, "parch", over=[lambda pen, t, D: (lambda r: [mini22(pen, lerp(960 + (i % 6 - 2.5) * 78, r.uniform(200, 1720), ease_io(prog(t, 0, 1.0))), lerp(380 + (i // 6) * 110, r.uniform(240, 700), ease_io(prog(t, 0, 1.0))), 34, (176, 44, 40)) for i in range(18)])(random.Random(9)), lab(960, 830, "separados, caían", w(215, "Separados", dt=.1), 90, RED_)], key="paper", cam=C("wide", None), gags=[snd(215, "caían", "drums:1.2", .55)], name="g_separados")


# ------------------------------------------------------------------ 216–246 Carras
X(L1(216), CAR, "carras@morning", cam=C("wide", "push"), top=[carta(8, "Carras", a0(216, .1), None)], gags=[("sfx", L0(216) + .2, "file:ting", .3), ("sfx", L0(216), "wind:4", .5)], name="k_carta")
X(cut(217, "el ejército"), CAR, ("map", "or22"), over=[punto("or22", 39.03, 36.86, "Carras", w(217, "lejos", dt=0), 72, dx=40, dy=62), pls(*pt("or22", 39.03, 36.86), w(217, "lejos", dt=0))], top=[bt(["53 a. C."], a0(217, .2), 92, 150)], cam=C("full", "push", None, (.42, .5)), gags=[snd(217, "Turquía", "drums:1", .45)], name="k_mapa_carras")
X(cut(217, "acaba de"), CAR, "carras@sunset", [pj("craso", 960, 1035, "carras", 88, "mourn", 1.10)], under=[mass("l36m", 12, 1, "carras", 220, 1700, 740, 746, 90, "idle", k=.92, sh=None, wp=None)], cam=C("full", "push"), tags=[("Marco Craso", "triunviro", wt(217, "Craso") - .1)], name="k_craso")
X(L1(217), CAR, "carras@day", horda("carras", 5, 240, 1680, 640, dg=300), over=[nube(a0(217, 5.6), L1(217), 90), polvo([(420, 1000, 150), (1500, 1000, 150)])], cam=C("full", "handheld"), gags=[snd(217, "destrozado", "arrows:2.6", .6), snd(217, "partos", "gallop:2.6", .6)], name="k_arqueros_partos")
X(L1(218), CAR, "carras@bluehour", [cosa(tienda22, x, g, "carras", k) for x, g, k in ((420, 760, 1.2), (800, 720, 1.1), (1240, 730, 1.1), (1600, 780, 1.25))], over=[farfires(12, 3, 470, 490), oscurece(a0(218, 0), 1.4, 70)], cam=C("wide", "push"), gags=[("sfx", L0(218), "night:1.6", .5)], name="k_cae_la_noche")
X(L1(219), CAR, "carras@night", [pj("vargunt", 640, 1035, "carras", 74, "refuse", 1.08, sh=None, wp=None, look=80), pj("cent36", 1240, 1035, "carras", 106, "escucha", 1.08, wp=None)], over=[torches([(960, 820, 18)]), glow(960, 820, 380, 55)], cam=C("full", "push"), top=[lab(960, 125, "huir en silencio", w(219, "huir", dt=-.1), 74, box=True)], gags=[("sfx", L0(219), "night:2.6", .45)], name="k_huir_en_silencio")
X(L1(220), CAR, "carras@night", [cosa(camilla22, 640, 960, "carras", 1.05), pj(K12("enf", 2), 1060, 1035, "carras", 88, "sentado", 1.06, brow="sad"), pj(K12("enf", 0), 1500, 1010, "carras", 104, "enfermo22", 1.04)], under=[mass("enf", 12, 1, "carras", 240, 1680, 700, 706, 90, "sentado", k=.95)], cam=C("full", "push"), top=[lab(960, 125, "miles de heridos", w(220, "miles", dt=-.1), 74, RED_, box=True)], gags=[("sfx", L0(220), "crowd:2", .25)], name="k_miles_de_heridos")
X(L1(221), 100, "scrib", [tbl(960, 1035, 600, .95), fc("plutarco", 960, 1005, 590, 88, "write")], cam=C("full", "push"), key="interior", tags=[("Plutarco", "biógrafo griego", wt(221, "Plutarco") - .1)], name="k_plutarco")
X(L1(222), NOW, "parch", over=[opciones21([(560, "llevarlos", ("demasiado", "despacio"), a0(222, .02), w(222, "demasiado", dt=0))]), puesto22(Prop3(560, 700, 210, lambda rig, t: camilla22(rig, t)), a0(222, .3))], key="paper", cam=C("wide", None), gags=[snd(222, "despacio", "file:pop", .35)], name="k_si_los_llevaban")
X(L1(223), CAR, "parch", over=[opciones21([(560, "llevarlos", ("demasiado", "despacio"), -9, -9), (1360, "dejarlos", ("los gritos", "avisan"), a0(223, .02), w(223, "gritos", dt=0))]), puesto22(Prop3(560, 700, 210, lambda rig, t: camilla22(rig, t))), puesto22(fc(K12("enf", 2), 1360, 700, 480, 88, "suplica22"), a0(223, .3))], key="paper", cam=C("wide", None), top=[src(*CRA, w(223, "avisarían", dt=0))], gags=[snd(223, "gritos", "crowd:1", .4), snd(223, "enemigo", "drums:1", .45)], name="k_si_los_dejaban")
X(L1(224), CAR, "carras@night", under=[mass("l36m", 14, 2, "carras", 220, 1700, 560, 620, 270, "idle", k=.85, march=True, vel=12, sh=None, wp=None)], cam=C("full", "push"), gags=[("sfx", L0(224), "march:1.3", .35), ("sfx", L0(224) + .1, "drums:1.4", .6)], name="k_los_dejaron")
CU(L1(225), CAR, K12("enf", 6), "carras@night", 88, "idle", .88, brow="fear", eyes="wide", mouth="open", name="k_se_dieron_cuenta")
X(L1(226), CAR, "carras@night", [pj(K12("enf", i), x, g, "carras", p_, a_, 1.06) for i, x, g, p_, a_ in ((1, 420, 1010, 78, "suplica22"), (3, 960, 1040, 88, "suplica22"), (5, 1500, 1010, 102, "suplica22"))], under=[mass("enf", 11, 1, "carras", 260, 1660, 720, 726, 90, "suplica22", k=.95)], cam=C("full", "handheld"), gags=[("sfx", L0(226), "crowd:2.8", .6)], name="k_gritos_y_lamentos")
X(L1(227), CAR, "carras@night", [anda(K12("enf", 1), 860, 700, 620, 1030, "carras", 1.02, carry="hurt"), anda(K12("enf", 4), 1100, 660, 1240, 1000, "carras", 1.02, carry="hurt")], cam=C("full", "push"), gags=[("sfx", L0(227), "march:2.8", .3)], name="k_seguir_como_pudieron")
X(L1(228), CAR, "carras@night", [pj(K12("enf", 1), 860, 1035, "carras", 80, "apoyado22", 1.06), pj(K12("l36m", 1), 1050, 1030, "carras", 92, "sostiene22", 1.08, lado=-1, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "a ratos, los recogían", w(228, "recogían", dt=-.3), 64, box=True)], name="k_los_recogian")
X(L1(229), CAR, "carras@night", [pj(K12("enf", 1), 780, 1040, "carras", 88, "agarra22", 1.06, lado=1), pj(K12("l36m", 1), 1010, 1030, "carras", 94, "zafa22", 1.08, sh=None, wp=None), cosa(camilla22, 1500, 1000, "carras", .95)], cam=C("full", "push"), top=[lab(960, 125, "a ratos, los dejaban", w(229, "dejarlos", dt=-.3), 64, RED_, box=True)], gags=[snd(229, "suelo", "poste:.4", .45)], name="k_volver_a_dejarlos")
X(L1(230), CAR, "carras@dawn", [jin(i, "carras", x0, 580, x1, 1000, arco=False, wp="hasta" if i % 2 else None) for i, x0, x1 in ((0, 760, 420), (1, 960, 960), (2, 1160, 1500))] + [cosa(tienda22, 300, 700, "carras", 1.1), cosa(tienda22, 1640, 700, "carras", 1.1)], over=[polvo([(520, 1000, 130), (1420, 1000, 130)])], cam=C("full", "handheld"), gags=[snd(230, "partos", "gallop:3.4", .6), snd(230, "mataron", "drums:1.6", .55)], name="k_entran_los_partos")
X(L1(231), CAR, "carras@dawn", dead("enf", [(320, 860), (620, 960), (980, 880), (1300, 990), (1620, 870), (820, 1040)], "carras"), cam=C("wide", "push"), top=[lab(960, 150, "≈ 4.000", w(231, "cuatro", dt=-.1), 120, RED_, box=True), src(*CRA, w(231, "Plutarco", dt=0))], gags=[snd(231, "cuatro", "drums:1.4", .55)], name="k_cuatro_mil")
X(L1(232), CAR, "carras@day", [jin(3, "carras", 1300, 560, 1240, 960, arco=True), jin(4, "carras", 1560, 600, 1640, 1000, arco=True), anda(K12("l36m", 2), 760, 640, 480, 1035, "carras", 1.02, run=True, sh=None, wp=None, brow="fear")], over=[polvo([(1300, 980, 140)])], cam=C("full", "handheld"), gags=[("sfx", L0(232), "gallop:3.8", .55), snd(232, "atrapando", "arrows:1", .45)], name="k_atrapando_perdidos")
X(L1(233), CAR, "carras@day", [pj("vargunt", 960, 1035, "carras", 88, "look_far", 1.10, sh=None, wp=None)], under=[mass("l36", 14, 4, "carras", 220, 1700, 600, 800, 90, "idle", k=.92)], cam=C("full", "push"), top=[lab(960, 125, "4 cohortes", w(233, "cuatro", dt=-.1), 84, box=True)], tags=[("Varguntino", "legado de Craso", a0(233, 1.4) if False else wt(233, "cohortes") - .1)], gags=[("sfx", L0(233), "march:2.6", .45)], name="k_cuatro_cohortes")
X(L1(234), CAR, "carras@night", under=[mass("l36", 9, 3, "carras", 260, 820, 600, 700, 250, "idle", k=.9, march=True, vel=12, sh=None, wp=None), mass("l36", 9, 2, "carras", 1140, 1700, 560, 620, 290, "idle", k=.9, march=True, vel=12, sh=None, wp=None)], top=[lab(960, 125, "se equivocaron de camino", w(234, "equivocaron", dt=-.1), 62, RED_, box=True)], cam=C("full", "push"), gags=[("sfx", L0(234), "march:3.4", .35), snd(234, "equivocaron", "drums:1", .5)], name="k_camino_equivocado")
X(L1(235), CAR, "colina17@day", [jin(i, "colina17", x, 940, None, None, p_, k=.9) for i, x, p_ in ((0, 380, 60), (2, 1540, 120))], under=[mass("l36", 9, 2, "colina17", 660, 1260, 560, 640, 90, "rguard", k=.95)], over=[nube(a0(235, .4), L1(235), 70)], cam=C("full", "handheld"), gags=[snd(235, "rodearon", "gallop:2", .5), snd(235, "acabaron", "arrows:2", .55)], name="k_rodeados_en_la_colina")
X(L1(236), CAR, "colina17@sunset", [pj("vargunt" if i == 2 else K12("l36m", i), x, g, "colina17", 84 + 3 * i, "idle", .98, wp="gladius") for i, x, g in ((0, 480, 1000), (1, 720, 1020), (2, 960, 1040), (3, 1200, 1020), (4, 1440, 1000))], cam=C("full", "push"), gags=[("sfx", L0(236), "wind:2", .5)], name="k_quedaban")
X(L1(237), NOW, "parch", over=[lab(960, 330, "20", a0(237, .02), 230, RED_), lambda pen, t, D: [mini22(pen, 960 + (i % 10 - 4.5) * 90, 640 + (i // 10) * 130, 34) for i in range(int(20 * prog(t, .05, .6)))]], key="paper", cam=C("wide", None), gags=[("sfx", L0(237) + .05, "drums:1", .65)], name="k_veinte")
X(L1(238), CAR, "colina17@storm", [pj(K12("l36m", 1), 760, 940, "colina17", 80, "rguard", .95, wp="gladius"), pj("vargunt", 960, 960, "colina17", 90, "rguard", .98, wp="gladius"), pj(K12("l36m", 3), 1160, 940, "colina17", 100, "rguard", .95, wp="gladius"), jin(0, "colina17", 400, 1030, None, None, 50, arco=False), jin(5, "colina17", 1520, 1030, None, None, 130, arco=False)], cam=C("full", "push"), gags=[("sfx", L0(238), "gallop:1.8", .5)], name="k_rodeados")
X(cut(239, "y se lanzaron"), CAR, "colina17@storm", [pj("vargunt", 960, 1040, "colina17", 86, "alza20" if False else "slash", 1.06, wp="gladius", brow="angry", mouth="shout"), pj(K12("l36m", 0), 440, 1020, "colina17", 78, "slash", 1.02, wp="gladius", brow="angry"), pj(K12("l36m", 4), 1480, 1020, "colina17", 102, "slash", 1.02, wp="gladius", brow="angry")], cam=C("full", "push", "low"), gags=[snd(239, "espadas", "swords:1.2", .6)], name="k_sacaron_las_espadas")
X(L1(239), CAR, "carras@storm", rush("l36m", 7, "carras", 420, 1500, 600, 1020, k=1.0, wp="gladius", carry="charge"), over=[polvo([(520, 1010, 140), (1400, 1010, 140)])], cam=C("full", "handheld"), gags=[("sfx", L0(239) + 2.4, "march:2.4", .6), ("sfx", L0(239) + 2.4, "crowd:2.4", .6)], name="k_se_lanzan")
hostx(L1(240), "tale", .92, 84, brow="raised", name="k_dificil_de_creer")
X(L1(241), CAR, "carras@golden", [jin(i, "carras", x, g, None, None, p_, arco=False, brow="raised") for i, x, g, p_ in ((0, 420, 990, 70), (1, 960, 1020, 84), (2, 1500, 990, 110))], cam=C("full", "push"), gags=[("sfx", L0(241), "wind:2.2", .5)], name="k_se_quedaron_mirandolos")
X(L1(242), CAR, "carras@golden", [jin(0, "carras", 300, 1000, None, None, 50, arco=False), jin(3, "carras", 560, 800, None, None, 56, arco=False), jin(5, "carras", 1640, 1000, None, None, 130, arco=False), jin(4, "carras", 1380, 800, None, None, 124, arco=False), anda("vargunt", 960, 620, 960, 1035, "carras", 1.04, wp=None), anda(K12("l36m", 1), 900, 570, 830, 930, "carras", 1.0, sh=None, wp=None), anda(K12("l36m", 3), 1020, 570, 1100, 930, "carras", 1.0, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "abrieron sus filas", w(242, "abrieron", dt=-.1), 72, (50, 120, 70), box=True), src(*CRA, w(242, "pasar", dt=-.3))], gags=[snd(242, "abrieron", "gallop:1.4", .4), snd(242, "pasar", "drums:1.4", .5)], name="k_los_dejaron_pasar")
X(L1(243), CAR, "carrhae22@golden", under=[mass("l36m", 6, 3, CH, 780, 1140, 640, 760, 270, "idle", k=.95, march=True, vel=10, sh=None, wp=None)], cam=C("full", "push"), gags=[("sfx", L0(243), "march:2.6", .45)], name="k_llegaron_caminando")
hostx(L1(244), "talk", .88, 84, mouth="smile", name="k_la_mejor_historia")
hostx(L1(245), "refuse", .92, 84, name="k_la_excepcion")
X(L1(246), CAR, "carras@sunset", dead("l36m", [(420, 960), (1240, 900), (1560, 1010)], "carras") + [pj("vargunt", 860, 1000, "carras", 88, "mourn", 1.0, sh=None, wp=None)], cam=C("full", "pull"), top=[lab(960, 125, "muchísimos no volvieron", w(246, "muchísimos", dt=-.1), 64, RED_, box=True)], gags=[("sfx", L0(246), "wind:5", .5), snd(246, "volvieron", "drums:1.4", .5)], name="k_no_volvieron")
# ------------------------------------------------------------------ 247–279 el pan y los heridos
X(L1(247), ANTO, "media22@day", [pj("antonio", 960, 1035, MD, 86, "point", 1.12)], under=[mass("l36m", 9, 3, MD, 620, 1300, 580, 700, 90, "idle", k=.92, march=True, vel=6, sh=None, wp=None)], cam=C("full", "push"), top=[carta(9, "El pan y los heridos", a0(247, 1.9), None), lab(960, 125, "Marco Antonio · 36 a. C.", w(247, "Marco", dt=-.1), 58, box=True)], gags=[("sfx", L0(247) + 2.0, "file:ting", .3), ("sfx", L0(247), "march:4", .35)], name="f_carta")
CU(L1(248), ANTO, "antonio", "media22@day", 86, "refuse", .86, name="f_algo_distinto")
X(cut(249, "y los que quedaban"), ANTO, "media22@overcast", [Mula22(960, 890, H12(MD, 890, 1.0), 66, cae=1.0, hz=_hz(MD)), pj(K12("l36m", 2), 480, 1030, MD, 74, "mourn", 1.02, sh=None, wp=None)], cam=C("full", "push"), gags=[("sfx", L0(249) + 1.1, "poste:.7", .6)], name="f_animales_mueren")
X(L1(249), ANTO, "media22@day", [jin_e(K12("enf", 2), 1180, 640, MD, x1=1240, g1=1000, coat="grey", **FIEBRE), anda(K12("l36m", 3), 800, 660, 620, 1030, MD, 1.02, sh=None, wp=None), jin_e(K12("enf", 5), 900, 560, MD, x1=900, g1=840, **FIEBRE)], cam=C("full", "push"), top=[lab(560, 125, "para los enfermos y heridos", w(249, "enfermos", dt=-.2), 58, (50, 120, 70), box=True)], gags=[("sfx", L0(249) + 2.6, "gallop:3", .35)], name="f_llevar_a_los_heridos")
X(cut(250, "los que servían"), ANTO, "media22@day", [cosa(molinos22, 960, 900, MD, 1.3)], cam=C("full", "push"), top=[lab(960, 125, "los molinos de mano", w(250, "molinos", dt=-.1), 70, box=True)], gags=[snd(250, "molinos", "poste:.6", .5)], name="f_molinos")
X(cut(250, "se quedaron"), ANTO, "camp18@golden", [cosa(lambda rig, t: molino22(rig, t, True, 1.3), 1070, 960, "camp18", 1.35), pj(K12("l36m", 1), 880, 950, "camp18", 62, "muele22", 1.30, sh=None, wp=None, look=76), cosa(lambda rig, t: gym22.fuego22(rig, t, True), 1560, 980, "camp18", 1.2)], cam=C("full", "push"), top=[lab(960, 125, "trigo · harina · pan", w(250, "moler", dt=-.1), 66, box=True)], gags=[snd(250, "moler", "chop:.8", .35)], name="f_moler_el_trigo")
X(L1(250), ANTO, "media22@sunset", [cosa(molinos22, 760, 900, MD, 1.2, n=8)], under=[lejos("l36m", MD, 4, 4, 1030, 1130, 480, 520, 270, vel=4, k=.75, sh=None, wp=None)], cam=C("full", "push"), top=[src(*ANT, w(250, "camino", dt=-.3))], gags=[("sfx", L0(250) + 5.4, "wind:2", .5)], name="f_se_quedan_en_el_camino")
X(L1(251), ANTO, "parch", acts=[Prop3(960, 720, 560, lambda rig, t: camilla22(rig, t))], over=[lab(960, 230, "primero, los hombres", w(251, "hombres", dt=-.5), 92, (50, 120, 70))], key="paper", cam=C("wide", None), gags=[snd(251, "hombres", "file:pop", .35)], name="f_primero_los_hombres")
X(L1(252), ANTO, "parch", acts=[Prop3(960, 760, 1000, lambda rig, t: molino22(rig, t, False, 1.2))], over=[lab(960, 230, "después, el pan", w(252, "pan", dt=-.6), 92, RED_)], key="paper", cam=C("wide", None), gags=[snd(252, "pan", "file:pop", .35)], name="f_despues_el_pan")
CU(L1(253), ANTO, K12("l36m", 2), "media22@overcast", 88, "idle", .86, sh=None, wp=None, eyes="half", brow="sad", hp=8, name="f_el_hambre")
X(cut(254, "y una de"), ANTO, "media22@day", [pj(K12("l36m", i), x, g, MD, p_, "raices22", 1.06, sh=None, wp=None) for i, x, g, p_ in ((0, 460, 1010, 76), (3, 960, 1040, 88), (5, 1460, 1010, 104))], cam=C("full", "push"), top=[lab(960, 125, "raíces y hierbas", w(254, "raíces", dt=-.1), 72, box=True)], gags=[snd(254, "raíces", "chop:.4", .35)], name="f_raices_y_hierbas")
X(L1(254), ANTO, "media22@overcast", [pj(K12("l36m", 1), 520, 1030, MD, 76, "loco22", 1.06, sh=None, wp=None), pj(K12("l36m", 4), 1060, 1040, MD, 92, "loco22", 1.08, sh=None, wp=None), pj(K12("l36m", 2), 1520, 1020, MD, 104, "recula", 1.02, sh=None, wp=None, brow="fear")], cam=C("full", "handheld"), top=[lab(960, 125, "la hierba que enloquecía", w(254, "locos", dt=-.4), 62, RED_, box=True), src(*ANT, w(254, "matarlos", dt=-.4))], gags=[snd(254, "locos", "drums:1.2", .5), snd(254, "matarlos", "poste:.6", .45)], name="f_volvia_locos")
hostx(L1(255), "talk", .86, 84, name="f_tenia_un_precio")
X(L1(256), ANTO, "media22@overcast", [pj(K12("l36m", 3), 700, 1035, MD, 82, "enfermo22", 1.04, sh=None, wp=None), pj(K12("l36m", 5), 1180, 1030, MD, 98, "hurt", 1.04)], under=[lejos("l36m", MD, 4, 5, 1000, 1140, 490, 550, 270, vel=6, k=.8, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "el final de la columna", w(256, "final", dt=-.1), 66, RED_, box=True)], gags=[("sfx", L0(256), "wind:5", .45)], name="f_el_peor_lugar")
X(L1(257), ANTO, "media22@night", columna("l36m", MD, 4, 3, 560, 1030, 300, pk=False, wp=None, sh=None, br="sad"), cam=C("full", "push"), top=[lab(960, 125, "más de 40 km de noche", w(257, "cuarenta", dt=-.2), 66, box=True)], gags=[("sfx", L0(257), "march:5", .45), ("sfx", L0(257), "night:3", .3)], name="f_marcha_de_noche")
X(L1(258), ANTO, "media22@night", [pj(K12("sin36", i), x, g, MD, p_, "agua22", 1.08, sh=None, wp=None, bebe=b) for i, x, g, p_, b in ((1, 460, 1015, 78, None), (4, 960, 1040, 88, 2.0), (5, 1460, 1015, 102, None))], over=[torches([(240, 640, 14), (1700, 640, 14)])], cam=C("full", "push"), top=[lab(960, 125, "agua en el casco", w(258, "casco", dt=-.4), 74, box=True)], gags=[snd(258, "agua", "splash:.8", .4)], name="f_agua_en_el_casco")
X(L1(259), ANTO, "media22@dawn", [jin(i, MD, x0, 560, x1, 980, arco=True) for i, x0, x1 in ((0, 820, 480), (2, 1060, 1010), (4, 1260, 1540))], over=[polvo([(520, 980, 140), (1420, 980, 140)])], cam=C("full", "handheld"), gags=[("sfx", L0(259), "gallop:3", .6), snd(259, "alcanzaron", "arrows:1.2", .5)], name="f_al_salir_el_sol")
hostx(L1(260), "point", .92, 84, brow="raised", name="f_a_quien_primero")
X(L1(261), ANTO, "media22@dawn", [pj(K12("l36m", i), x, g, MD, p_, a_, 1.06, wp="gladius", eyes="half") for i, x, g, p_, a_ in ((0, 440, 1010, 78, "rguard"), (3, 960, 1040, 88, "hurt"), (4, 1480, 1010, 102, "rguard"))], over=[rain14(12, a0(261, .3), L1(261), (200, 1720, 880, 1050), ("flecha",), 5)], cam=C("full", "handheld"), top=[lab(960, 125, "la retaguardia", w(261, "retaguardia", dt=-.1), 76, RED_, box=True)], gags=[("sfx", L0(261) + .4, "arrows:2.4", .55)], name="f_retaguardia_agotada")
X(L1(262), ANTO, "media22@morning", [pj(K12("l36m", 1), 640, 1035, MD, 82, "apoyado22", 1.04, sh=None, wp=None), pj(K12("l36m", 5), 820, 1030, MD, 92, "sostiene22", 1.06, lado=-1, sh=None, wp=None), pj(K12("l36m", 2), 1380, 1030, MD, 100, "enfermo22", 1.04, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "ahora, los rezagados son ellos", w(262, "convertido", dt=-.2), 56, RED_, box=True)], gags=[snd(262, "convertido", "drums:1.4", .55)], name="f_ahora_son_ellos")
X(L1(263), AD67, "camino22@sunset", [pj("tu", 960, 1035, CM, 84, "ata22", 1.16, sh=None, wp=None, levanta=.6)], cam=C("full", "push"), gags=[("sfx", L0(263), "wind:1.6", .4)], name="f_volvamos_a_ti")
X(L1(264), AD67, "parch", over=[sandalia22(900, 600, 330, -9, -8)], key="paper", cam=C("wide", "push"), gags=[snd(264, "correa", "chop:.4", .45)], name="f_correa_rota")
X(cut(265, "que te lleves"), AD67, "camino22@day", [pj("tu", 640, 1035, CM, 80, "carga22", 1.08, **PK70), jin_e(K12("cv67", 1), 1200, 620, CM, x1=1420, g1=980, wp="hasta")], cam=C("full", "push"), top=[lab(960, 125, "si avanza en orden", w(265, "avanza", dt=-.1), 66, box=True)], gags=[("sfx", L0(265) + 1.6, "gallop:2.4", .4)], name="f_te_alcanza_la_retaguardia")
X(cut(265, "y que duermas"), AD67, "camino22@golden", [pj("cent69", 560, 1035, CM, 68, "exige", 1.10, wp="vitis", look=76, mouth="shout"), pj("tu", 1160, 1035, CM, 98, "bow", 1.08, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "unos gritos", w(265, "gritos", dt=-.1), 78, box=True)], gags=[snd(265, "gritos", "poste:.4", .4)], name="f_unos_gritos")
X(L1(265), AD67, "camp18@night", [cosa(tienda22, 1380, 940, "camp18", 1.8), *sleeper(620, 900, 620, "tu_t"), cosa(lambda rig, t: gym22.fuego22(rig, t, True), 960, 960, "camp18", 1.1)], over=[glow(960, 880, 420, 60)], cam=C("full", "push"), gags=[("sfx", L0(265) + 5.6, "night:2.6", .5), ("sfx", L0(265) + 5.6, "fire:2.4", .35)], name="f_duermes_en_tu_tienda")
X(L1(266), NUMA, "llanura18@golden", [jin_e("enf_a", 1120, 1000, "llanura18", 68, gait="stand", **FIEBRE), pj("emiliano", 560, 1035, "llanura18", 80, "point", 1.10)], cam=C("full", "push"), top=[lab(560, 125, "quizá te suban a un caballo", w(266, "quizá", dt=-.1), 58, (50, 120, 70), box=True)], gags=[snd(266, "caballo", "gallop:1", .3)], name="f_si_te_manda_un_escipion")
X(L1(267), SEV, "cuartel22@day", [pj("vuelve", 1160, 1035, CT, 98, "tabla22", 1.08), pj("cent220", 620, 1035, CT, 76, "idle", 1.10, wp="vitis", brow="skeptic" if False else "angry")], cam=C("full", "push"), top=[lab(960, 125, "más vale que sean buenas", w(267, "vale", dt=-.1), 62, box=True)], gags=[snd(267, "explicaciones", "file:pop", .3)], name="f_dar_explicaciones")
X(L1(268), PAL, "rastrojo22@storm", rush("l145", 6, RJ, 360, 1560, 1000, 580, k=1.0, carry="sad", sh=None, wp=None) if False else [pj(K12("enf", 2), 960, 1040, RJ, 88, "suplica22", 1.08)], under=[lejos("l145", RJ, 9, 3, 600, 1320, 500, 560, 270, vel=14, k=.85, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "nadie va a volver por ti", w(268, "nadie", dt=-.1), 64, RED_, box=True)], gags=[("sfx", L0(268), "thunder:2.4", .5), ("sfx", L0(268), "march:4", .4)], name="f_nadie_va_a_volver")
CU(L1(269), AD67, "tu", "atras22@bluehour", 88, "idle", .86, sh=None, wp=None, brow="fear", eyes="wide", name="f_deja_de_importar")
X(L1(270), ATU, "atras22@night", [Rider3(K12("sug", i), x, g, H12(AT, g, .9), p_, "stand", wp="hasta", look="cam", coat=c_, cloth=(104, 84, 62), hz=_hz(AT)) for i, x, g, p_, c_ in ((0, 420, 960, 64, "black"), (1, 1480, 960, 116, "grey"))] + [pj(K12("sug", 5), 960, 1000, AT, 90, "guard", .98)], over=[niebla(7, a=70)], cam=C("full", "push"), gags=[snd(270, "quién", "drums:1.8", .6), snd(270, "bosque", "wind:1.4", .5)], name="f_quien_sale_del_bosque")
X(L1(271), AD67, "camino22@day", columna("leg70", CM, 5, 3, 640, 1040, 280, start=2, k=1.03), cam=C("full", "push"), gags=[("sfx", L0(271), "march:2.4", .55)], name="f_marchaban_tan_juntos")
X(L1(272), AD67, "camino22@day", [pj("cent69", 960, 1035, CM, 86, "proud", 1.12, wp="vitis", brow="angry")], under=[lejos("leg70", CM, 5, 3, 800, 1120, 560, 640, 90, vel=4, k=.95)], cam=C("full", "push"), gags=[("sfx", L0(272), "march:1.8", .4)], name="f_no_solo_miedo")
X(L1(273), AD67, "camino22@overcast", [pj("tu", 960, 1035, CM, 262, "idle", 1.06, look=262, sh=None, wp=None)], under=[lejos("leg70", CM, 3, 6, 925, 995, 476, 500, 270, vel=2, k=.7)], top=[distancia22(0, 300, w(273, "distancia", dt=0), w(273, "cientos", dt=.2))], cam=C("full", "push"), gags=[snd(273, "perdido", "wind:1.8", .5), snd(273, "cientos", "drums:1.4", .55)], name="f_unos_cientos_de_pasos")
hostx(L1(274), "point", .88, 84, brow="raised", name="f_que_habrias_hecho")
X(L1(275), NOW, "parch", over=[opciones21([(560, "¿los molinos?", ("pan para", "todos"), a0(275, .02), w(275, "comer", dt=-.2)), (1360, "¿los heridos?", ("cargar", "con ellos"), w(275, "cargar", dt=-.2), w(275, "heridos", dt=-.2))]), puesto22(Prop3(560, 660, 620, lambda rig, t: molino22(rig, t, True, 1.0)), a0(275, .35)), puesto22(Prop3(1360, 700, 210, lambda rig, t: camilla22(rig, t)), w(275, "cargar", dt=.15))], key="paper", cam=C("wide", None), gags=[snd(275, "molinos", "file:pop", .35), snd(275, "cargar", "file:pop", .35)], name="f_molinos_o_heridos")
hostx(L1(276), "wave", .86, 84, mouth="smile", name="f_comentarios")
X(L1(277), NOW, "parch", over=[cover(330, 520, ["La guerra de", "los judíos"], "Flavio Josefo", "", a0(277, .3), -.05, .74), cover(750, 520, ["Sobre", "Iberia"], "Apiano", "", a0(277, .55), .02, .74), cover(1170, 520, ["La guerra de", "las Galias"], "Julio César", "", a0(277, .8), -.02, .74), cover(1590, 520, ["Vidas", "paralelas"], "Plutarco", "", a0(277, 1.05), .05, .74), lab(960, 150, "fuentes en la descripción", a0(277, .05), 64)], key="paper", cam=C("wide", None), gags=[("sfx", L0(277) + .35 + .25 * i, "file:pop", .3) for i in range(4)], name="f_fuentes")
X(L1(278), NOW, "camino22@golden", [pj("host", 960, 1035, CM, 86, "salute", 1.08, mouth="smile")], under=[lejos("leg70", CM, 5, 3, 800, 1120, 560, 640, 90, vel=4, k=.95)], cam=C("full", "push"), gags=[("sfx", L0(278), "march:2", .45)], name="f_gracias")
X(L1(279), AD67, "camino22@golden", columna("leg70", CM, 3, 3, 620, 960, 300, start=1), cam=C("full", "push"), gags=[("sfx", L0(279), "march:1.5", .5), ("sfx", L0(279) + .2, "tuba:1.2", .5)], name="f_no_te_quedes_atras")
X(TOTAL_VO + 1.6, AD67, "camino22@sunset", under=[lejos("leg70", CM, 3, 6, 925, 995, 476, 500, 270, vel=2, k=.7)], cam=C("wide", "pull"), top=[bt(["HISPANIA COTIDIANA"], -9, 92, 900)], gags=[("sfx", L1(279) + .1, "drums:2", .4)], name="f_fin")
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
    sheet.save(os.path.join(HERE, "qc", f"ep22_{part}.jpg"), quality=86)


def mux():
    import audio22
    lst = os.path.join(BUILD, "segs_all.txt")
    with open(lst, "w") as f:
        for s in SC: f.write(f"file '{s['id']}.mp4'\n")
    wav = os.path.join(BUILD, "mix_all.wav"); audio22.build(wav, SC, TOTAL)
    out = os.path.join(EP, "11_EXPORT", "EP022_rezagados_v01.mp4"); tmp = out + ".tmp.mp4"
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
