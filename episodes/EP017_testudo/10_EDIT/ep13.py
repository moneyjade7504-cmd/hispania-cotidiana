# -*- coding: utf-8 -*-
"""EP013 «Un tercio por dentro» — shot table, QC stills, render and mux (v5 system: 1525 wardrobe + armour (ren), warhorses and
riders (horse), gunpowder acts (actions3: arquebus cycle, pikes, sappers, cannon), Pavía/Mirabello/Madrid/Bidasoa plates
(world25), real-geography maps (geomap), chapter cards and name tags).
    python ep13.py list
    python ep13.py stills P0 | all            -> qc/ep9_<part>.jpg (3 frames per shot)
    python ep13.py render [--jobs N] [--part P0] [--force]
    python ep13.py mux                        -> 11_EXPORT/EP013_tercio_por_dentro_v01.mp4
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


# =================================================================== EP013 «Un tercio por dentro» — every cut on a word of the voice
NOW = 2026; ML = 1547; RC = 1570; fig = Fig
def mp(m, lon, lat): b = {"europa13": (-20.51, 35.6, 31.51, 56.0), "lenguas13": (-23.087, 35.6, 35.087, 58.0)}[m]; return ((lon - b[0]) / (b[2] - b[0]) * W, (b[3] - lat) / (b[3] - b[1]) * H)
MU = mp("europa13", 13.22, 51.43); SAXFLAG = ("flag", ((230, 200, 90), "stripe", (44, 42, 48))); FRFLAG = ("flag", ((240, 238, 230), None, None)); ESFLAG = SPFLAG
AVI = ("Luis de Ávila y Zúñiga, «Comentario de la guerra de Alemania»", "testigo de la campaña · siglo XVI"); LON = ("Sancho de Londoño, «Discurso sobre la disciplina militar»", "escrito en 1568 · Bruselas, 1589")
def tbl(x, g, h, w_=.8, c=(140, 98, 62)): return Prop3(x, g, h, lambda rig, t: (act3.slab(rig, V3(0, .40, 0), w_, .04, .42, c, bias=.3), [rig.rod(V3(a * w_ * .42, 0, b), V3(a * w_ * .42, .4, b), .02, (110, 74, 48)) for a in (1, -1) for b in (-.14, .14)]))

# =================================================================== 1–13  Mühlberg
X(L1(1), ML, "elba@fog", [fig(K12("ar", 0), 420, 1010, 440, 292, "look_far", wp=None), fig(K12("pa", 1), 640, 1030, 450, 280, "idle")], over=[fogbank(8, a=80)], stamps=[(["24 de abril de 1547"], wt(1, "24"), 960, 130, 62)], cam=C("wide", "push"), name="g_amanecer")
X(L1(2), ML, ("map", "europa13"), over=[pls(MU[0], MU[1], w(2, "Elba"))], cam=C("medium", "push", None, (.63, .28)), top=[lab(MU[0] + 150, MU[1] + 40, "río Elba", w(2, "Elba"), 34, box=True)], name="g_mapa")
X(L1(3), ML, "orilla@fog", over=[fogbank(11, 5, 95), waves(470, 30)], cam=C("wide", "pan_r"), name="g_niebla")
X(cut(4, "el río es"), ML, "llano@fog", grp("saj", [(480, 1010), (1330, 1020)], "llano", [72, 108], "toast", 0, k=.95, wp=None) + [fig(K12("saj", 3), 900, 1035, 500, 92, "idle", wp=SAXFLAG, look="cam", mouth="smirk"), fig(K12("saj", 4), 1620, 1000, 480, 114, "idle", look="cam")], under=[lambda pen, t, D: [Prop3(x, g, s, lambda rig, t_: tent3(rig, V3(0, 0, 0), col=(206, 166, 60), col2=(70, 66, 70))).draw(pen, t, D, "fog") for x, g, s in ((240, 720, 300), (700, 690, 240), (1220, 694, 250), (1700, 722, 310))]], cam=C("wide", "push"), top=[lab(960, 980, "príncipes protestantes", w(4, "príncipes"), 52, box=True)], name="g_sajones")
X(L1(4), ML, "elba@fog", over=[fogbank(5, 9, 46, 470, 760), dim(960, 890, 960, 552, "", w(4, "ancho")), lab(1130, 720, "¿cruzar?", w(4, "cruzarlo", dt=-.3), 60, box=True)], cam=C("wide", "push"), name="g_ancho")
X(cut(5, "se meten"), ML, "orilla@fog", [Swim(K12("ar", 3 + i) if i % 2 == 0 else K12("it", i), x, g, H12("orilla", g, .9), 90, "orilla", g + 70, True, seed=i * .3) for i, (x, g) in enumerate(((640, 640), (960, 690), (1290, 650)))], over=[fogbank(9, 12, 85, 440, 900)], cam=C("wide", "push"), name="g_entre")
X(L1(5), ML, "orilla@fog", swimmers(("ar", "it"), 6, "orilla", 380, 1560, 690, 860, 6, 5, .95), over=[fogbank(5, 14, 50, 420, 700), waves(560, 40)], cam=C("wide", "handheld", "low"), gags=[("sfx", wt(5, "agua"), "splash:1", .5), ("sfx", wt(5, "nado") - .4, "splash:2", .45)], top=[src(*AVI, w(5, "cruzan"))], name="g_nadan")
two(L1(6), ML, "elba@fog", ("campesino", "point", dict(say=True, el=.74)), ("alba47", "idle", dict(brow="focused", wp=None)), size=.60, focus=(.3, .6), top=[lab(960, 130, "el vado", w(6, "el vado", dt=-.2), 60, box=True)], name="g_campesino")
X(L1(7), ML, "orilla@morning", [Rider3(K12("her", i), x, g, h, 90, "walk", route=[(x, g), (x + (x - 960) * .25, g + 190)], hz=400, coat=c, wp="estoque", arm="up", pace=.9) for i, (x, g, h, c) in enumerate(((560, 760, 330, "bay"), (960, 780, 350, "black"), (1380, 756, 330, "grey")))], over=[waves(470, 50), lambda pen, t, D: [pen.ellipse(x + 8 * math.sin(t * 3 + x), 800 + (x % 70) + t * 30, 120, 14, fill=(226, 238, 236, 120), outline=None, w=0) for x in (560, 960, 1380)], fogbank(4, 15, 34, 420, 640)], cam=C("wide", "push"), gags=[("sfx", 30.4, "splash:3", .5), ("sfx", 31.4, "splash:1", .45)], name="g_ejercito")
X(cut(8, "está herido"), ML, "llano@sunset", [fig("juanfed_h", 960, 1015, 530, 86, "hurt", look="cam", wp=None), fig(K12("ar", 10), 600, 1000, 490, 58, "guard", wp="estoque", look=40), fig(K12("her", 4), 1330, 1005, 500, 124, "guard", wp="estoque", look=140)], cam=C("full", "push"), tags=[("Juan Federico", "príncipe elector de Sajonia", wt(8, "elector"))], name="g_elector")
CU(L1(8), ML, "juanfed_h", "llano@sunset", 100, "chained", .88, look=[(0, 130), (.7, "cam")], brow="sad", name="g_prisionero")
X(L1(9), ML, "llano@sunset", grp("pa", [(420, 1010), (1480, 1010)], "llano", [66, 114], "cheer", 4, k=.95, wp=None) + [fig("alba47", 960, 1020, 530, 88, "proud", look="cam", wp=None)] + grp("ar", [(700, 985), (1220, 985)], "llano", [78, 102], "cheer", 12, k=.95, wp=None), top=[lab(960, 140, "unas pocas decenas de bajas", w(9, "pocas"), 54, box=True)], cam=C("wide", "push"), name="g_bajas")
X(L1(10), ML, "elba@golden", [Rider3("carlos47", 960, 1000, 420, 74, "stand", coat="black", cloth=(150, 34, 36), look="cam", wp="lance", couch=False)], top=[bt(["MÜHLBERG"], w(10, "Mühlberg", dt=-.1), 100, 985)], cam=C("full", "push"), gags=[("sfx", wt(10, "Mühlberg"), "file:sting", .3)], name="g_muhlberg")
X(cut(11, "a la unidad"), ML, "orilla@morning", grp("ar", [(480, 1020), (1610, 1020)], "orilla", [72, 108], "idle", 16, k=.95, look="cam") + [fig(K12("pa", 8), 800, 1035, 520, 84, "idle", look="cam", wp=ESFLAG), fig(K12("it", 2), 1110, 1030, 500, 98, "idle", look="cam")], cam=C("full", "push"), name="g_hombres")
X(L1(11), RC, "campo_alto", under=[squadron(960, 600, 17, 9)], cam=C("wide", "pull"), top=[bt(["LOS TERCIOS"], w(11, "tercios"), 110, 960)], gags=[("sfx", wt(11, "tercios"), "drums:3", .5)], name="g_tercios")
hostx(L1(12), "refuse", .80, 84, at=.6, brow="raised", mouth="talk", name="host_no_solo")
hostx(cut(13, "quién"), "talk", .78, 78, name="host_dentro")
X(cut(13, "cómo se entraba"), RC, "parch", pyr_men(), under=[pyramid()], cam=C("wide", "push"), key="paper", name="i_manda")
X(cut(13, "cómo se formaba"), RC, "pueblo@morning", [fig("capitan", 900, 1010, 480, 78, "talk", look="cam"), fig("tambor", 1280, 1010, 460, 104, "drum", look="cam"), fig("mozo", 560, 1010, 450, 48, "idle", look=60, brow="raised")], cam=C("full", "push"), name="i_entraba")
X(cut(13, "y por qué"), RC, "llano@morning", grp("pa", [(520, 1010), (820, 1030), (1130, 1030), (1430, 1010)], "llano", [72, 82, 96, 106], "guard", 12, k=.95, look="cam", ang=6), under=mass("ps", 14, 4, "llano", 120, 1800, 620, 830, 90, "idle", k=.85), cam=C("wide", "push", "low"), name="i_formaba")
X(L1(13), NOW, ("map", "europa13"), over=[lambda pen, t, D, r_=r_: (pen.ellipse(820, 470, 900 * u_, 620 * u_, fill=None, outline=(176, 40, 36, int(190 * (1 - u_))), w=8) if (u_ := ((t * .5 + r_) % 1)) > .02 else None) for r_ in (0, .33, .66)], top=[lab(960, 930, "casi siglo y medio", w(13, "siglo"), 60, box=True)], cam=C("wide", "push", None, (.45, .45)), name="i_domino")

# =================================================================== 14–28  qué es, de dónde viene
X(L1(14), RC, "campo_alto", under=[squadron(960, 560, 15, 8)], over=[crossed(960, 560, 250, w(14, "no era")), ring(960, 560, 620, 330, w(14, "formación"), w_=10)], cam=C("wide", "push"), top=[lab(960, 980, "¿una formación de combate?", w(14, "formación"), 54, box=True)], name="q_no_formacion")
X(cut(15, "algo así"), RC, "parch", [fig(q, 320 + i * 320, 800, 420, 90, a, look="cam", seed=i * .2, **kw) for i, (q, a, kw) in enumerate((("maestre", "proud", {}), ("smayor", "staff", {}), ("capitan", "idle", {}), ("alferez", "idle", dict(wp=ESFLAG)), ("sargento", "idle", {})))], top=[bt(["una organización"], w(15, "organización", dt=-.3), 72, 950, False)], key="paper", cam=C("wide", "push"), name="q_organizacion")
X(L1(15), NOW, "base@noon", grp("hoy", [(420, 1010), (720, 1030), (1010, 1035), (1300, 1030), (1580, 1010)], "base", [78, 84, 90, 96, 102], "salute", 0, k=.95, look="cam"), under=mass("hoy", 12, 4, "base", 220, 1700, 700, 860, 90, "idle", k=.85), cam=C("wide", "push"), top=[lab(960, 130, "un regimiento de hoy", w(15, "regimiento"), 54, box=True)], name="q_regimiento")
X(L1(16), 1536, "palacio", [fig("carlos36x", 960, 985, 600, 88, "proud", look="cam")] + grp("al", [(430, 1000), (1490, 1000)], "palacio", [74, 106], "idle", 0, k=1.0), tags=[("Carlos V", "emperador", wt(16, "Carlos"))], cam=C("full", "push"), name="q_carlos")
X(cut(17, "organizó"), 1536, "palacio", [tbl(960, 1016, 560, .9), fig("carlos36c", 960, 985, 580, 90, "write", look=None), fig("gallego", 1430, 1005, 560, 128, "idle", look=140), fig(K12("al", 2), 480, 1000, 560, 62, "idle")], stamps=[(["Génova, 1536"], wt(17, "Génova"), 960, 120, 62)], top=[src("Ordenanza de Génova, dada por Carlos V", "15 de noviembre de 1536", w(17, "ordenanza"))], cam=C("full", "push"), name="q_ordenanza")
X(L1(17), 1536, "llano_it@morning", grp("pa", [(520, 1020), (960, 1035), (1400, 1020)], "llano_it", [78, 90, 102], "idle", 20, k=.95, look="cam", wp={"each": [ESFLAG, ESFLAG, ESFLAG]}), under=mass("pa", 16, 5, "llano_it", 60, 1860, 620, 860, 90, "idle", k=.85), cam=C("wide", "push"), top=[lab(960, 130, "infantería española de Italia", w(17, "infantería"), 54, box=True)], name="q_italia")
X(cut(18, "que a principios"), 1503, "llano_it@golden", [Rider3("granc", 960, 1010, 500, 76, "stand", coat="white", cloth=(120, 30, 36), look="cam", wp="estoque", arm="down")] + grp("es03", [(420, 1010), (620, 985), (1330, 985), (1540, 1010)], "llano_it", [70, 78, 102, 110], "idle", 0, k=.95, look="cam"), tags=[("El Gran Capitán", "Gonzalo Fernández de Córdoba", wt(18, "Gran Capitán"))], cam=C("full", "push"), name="q_gran_capitan")
X(L1(18), 1503, "llano_it@sunset", grp("es03", [(480, 1010), (760, 1030), (1040, 1030)], "llano_it", 40, "thrust", 4, k=.95, wp="pike", off={"each": [0, .4, .8]}) + [Rider3(K12("fr03", 0), 1480, 1000, 480, 222, "stand", coat="black", cloth=(44, 72, 150), rear_at=w(18, "demostrado"), rear_for=3.0), fig(K12("fr03", 2), 1230, 985, 440, 215, "idle", fall_at=w(18, "vencer"), fall_back=True)], cam=C("wide", "handheld"), gags=[("sfx", wt(18, "demostrado"), "swords:1", .4), ("sfx", wt(18, "vencer"), "swords:2", .4)], name="q_vencer")
hostx(L1(19), "shrug", .85, 88, name="host_por_que")
X(L1(20), NOW, "parch", top=[bt(["«tercio»"], a0(20, -.1), 130, 540, False)], name="q_teorias")
X(cut(21, "según él"), 1568, "despacho", [tbl(960, 1030, 600, .9), fig("londono13", 960, 1000, 600, 88, "write", look=None)], tags=[("Sancho de Londoño", "maestre de campo", wt(21, "Sancho"))], cam=C("full", "push"), name="q_londono")
X(L1(21), 1568, "campo_alto", under=[lambda pen, t, D: [squadron(400 + i * 560, 470, 9, 7, 46, 38, shot=False)(pen, t, D) for i in range(3) if t > i * .3]], top=[counter(960, 130, 0, 3000, w(21, "tres mil", dt=-.6), w(21, "tres mil", dt=.5), 110, suf=" soldados", box=True), cite([("«…antiguamente eran tres mil soldados,", w(21, "se llamaban", dt=-.4)), ("por lo cual se llamaban tercios»", w(21, "se llamaban", dt=.5))], 46, 815), src(*LON, w(21, "según"))], cam=C("wide", None), name="q_tres_mil")
X(L1(22), NOW, "parch", top=[timeline(540, 1500, 1646, [(1503, "el Gran Capitán", w(22, "Gran Capitán"), True), (1643, "Rocroi", w(22, "Rocroi"), True)], w(22, "Desde"), w(22, "Rocroi", dt=.2)), counter(960, 800, 0, 140, w(22, "pasaron"), w(22, "cincuenta"), 100, pre="≈ ", suf=" años")], name="q_linea")
X(L1(23), 1590, ("map", "europa13"), over=[pls(*mp("europa13", a, b), Ab(L0(23) + .3 + i * .35)) for i, (a, b) in enumerate(((9.16, 45.19), (4.48, 51.03), (3.29, 49.85), (13.22, 51.43), (7.39, 53.31)))], top=[lab(470, 900, "la referencia de Europa", w(23, "referencia"), 52, box=True)], cam=C("wide", "push", None, (.55, .4)), name="q_referencia")
hostx(L1(24), "idle", .95, 80, mouth="smile", name="host_una_cosa")
X(cut(25, "y siempre"), NOW, "estudio13", [fig("host", 620, 1030, 590, 72, "talk", look="cam"), fig("amiga", 1090, 1030, 560, 110, "idle", look=130, mouth="smile"), fig("amigo", 1370, 1035, 570, 122, "idle", look=140, mouth="smile")], cam=C("full", "push"), key="interior", name="host_amigos")
X(L1(25), NOW, "parch", top=[cover(480, 520, ["COMENTARIO", "de la guerra", "de Alemania"], "L. de Ávila y Zúñiga", "siglo XVI", a0(25, 2.6), -.05), cover(960, 500, ["DISCURSO", "sobre la", "disciplina militar"], "Sancho de Londoño", "1568", w(25, "fuentes", dt=-.1), .02), cover(1440, 520, ["MILICIA,", "discurso y regla", "militar"], "Martín de Eguíluz", "1592", w(25, "reales", dt=-.1), .05)], stamps=[(["fuentes reales"], wt(25, "reales"), 960, 960, 56)], name="c_fuentes")
X(L1(26), NOW, "parch", top=sub_card, gags=[("sfx", wt(26, "suscríbete"), "file:pop", .4), ("sfx", wt(26, "campanita"), "file:ting", .4)], name="c_suscribete")
X(L1(27), NOW, "estudio13", [fig("host", 700, 1030, 600, 80, "thumbs", look="cam"), fig("amigo", 1210, 1035, 590, 104, "wave", look="cam")], cam=C("full", "push"), key="interior", name="host_gratis")
X(L1(28), RC, "campamento13@morning", [fig("sargento", 820, 1030, 530, 78, "point", say=True, side=.4, wp=None, look="cam"), fig("tambor", 1220, 1020, 490, 102, "drum", look="cam")], under=mass("pa", 8, 4, "campamento13", 620, 1340, 640, 820, 90, "idle", k=.85), cam=C("wide", "push"), top=[bt(["dentro de un tercio"], w(28, "entrar"), 72, 140)], name="c_entrar")

# =================================================================== 29–42  el reclutamiento
CU(cut(29, "de un pueblo"), RC, "mozo", "pueblo@morning", 70, "idle", .95, look=[(0, 40), (.6, "cam")], mouth="smile", focus=(.85, .5), name="r_joven")
X(L1(29), RC, "pueblo@morning", [fig("mozo", 860, 1010, 470, 84, "idle", route=[(860, 840), (900, 1030)], hz=595, carry="sack", look=80), fig(K12("vil", 1), 430, 990, 440, 62, "idle", look=80), fig(K12("vil", 2), 1440, 1000, 450, 116, "idle", look=100)], under=mass("vil", 5, 2, "pueblo", 560, 1380, 720, 780, 90, "idle", k=.9), cam=C("wide", "push"), top=[lab(960, 110, "un pueblo de Castilla", w(29, "pueblo"), 52, box=True)], name="r_pueblo")
X(L1(30), RC, "pueblo@morning", [fig("tambor", 800, 1000, 480, 90, "idle", route=[(850, 800), (800, 1030)], hz=595, carry="drum", look="cam", per=1.2), fig("pifano", 1060, 1000, 460, 90, "idle", route=[(1010, 800), (1080, 1030)], hz=595, carry="fife", look="cam", per=1.2)], under=mass("vil", 8, 2, "pueblo", 420, 1500, 700, 740, 90, "idle", k=.9), cam=C("wide", "push"), gags=[("sfx", wt(30, "oyes"), "drums:3", .6), ("sfx", wt(30, "pífanos"), "fife:2", .35)], name="r_tambores")
CU(L1(31), RC, "capitan", "pueblo@morning", 78, "proud", .84, look=[(0, 40), (.4, "cam")], focus=(.85, .45), tags=[("El capitán", "recluta su compañía", wt(31, "capitán") - .4)], name="r_capitan")
X(cut(32, "y para hacerlo"), RC, "pueblo@golden", [fig("capitan", 960, 1015, 520, 86, "talk", look="cam")] + grp("vil", [(420, 1000), (600, 960), (1330, 960), (1510, 1000)], "pueblo", [48, 60, 124, 134], "idle", 4, k=1.02, look={"each": [40, 50, 130, 140]}), cam=C("full", "push"), name="r_solo")
CU(L1(32), RC, "capitan", "pueblo@golden", 80, "read", .74, focus=(.85, .45), look=None, over=[], top=[lab(960, 960, "permiso firmado por el rey", w(32, "permiso"), 56, box=True)], name="r_permiso")
X(cut(33, "su alférez"), RC, "pueblo@morning", [fig("capitan", 960, 900, 360, 90, "idle", route=[(960, 830), (960, 1040)], hz=595, per=1.2), fig("tambor", 720, 880, 330, 90, "idle", route=[(790, 820), (640, 1030)], hz=595, carry="drum", per=1.2), fig("pifano", 1200, 880, 320, 90, "idle", route=[(1130, 820), (1290, 1030)], hz=595, carry="fife", per=1.2)], under=mass("vil", 9, 2, "pueblo", 420, 1500, 690, 720, 90, "cheer", k=.9), cam=C("wide", "push"), gags=[("sfx", 160.6, "drums:2.5", .5)], name="r_musica")
X(cut(33, "y enseñaba"), RC, "pueblo@morning", [fig("alferez", 900, 1030, 540, 82, "shout", wp=ESFLAG, look="cam", mouth="smile", brow="raised")], under=mass("vil", 9, 2, "pueblo", 420, 1500, 720, 770, 90, "idle", k=.9), tags=[("El alférez", "lleva la bandera", wt(33, "alférez"))], cam=C("full", "push", "low"), name="r_bandera")
two(L1(33), RC, "pueblo@morning", ("capitan", "give", dict(at=.3)), ("alcalde", "read", dict(brow="raised")), size=.60, focus=(.15, .5), name="r_autoridades")
X(cut(34, "a contar"), RC, "taberna", [fig("cabo", 500, 1010, 520, 64, "toast", look=80, wp=None), fig("sargento", 900, 1030, 540, 84, "toast", look="cam", wp=None), fig("tabernero", 1400, 1000, 520, 116, "offer", look=120)], cam=C("full", "push"), gags=[("sfx", wt(34, "tabernas"), "crowd:1", .22)], name="r_taberna")
X(cut(34, "de botín"), RC, "taberna", [fig("sargento", 960, 1010, 570, 88, "tale", look="cam", wp=None), fig("mozo", 520, 1030, 530, 40, "idle", look=30, eyes="wide", brow="raised", mouth="o"), fig(K12("vil", 6), 1400, 1030, 530, 138, "drink", look=150)], cam=C("full", "push"), name="r_gloria")
X(L1(34), RC, "mar12@golden", [Galley(560, 760, 620, 26, v=16, turk=False, band=(150, 110, 50), flag=((240, 236, 226), "aspa", RED_)), Galley(1500, 640, 330, 30, v=10, turk=False, band=(150, 110, 50), flag=((240, 236, 226), "aspa", RED_), seed=.5)], over=[waves(520, 50), coinbag(1180, 1010, 130, w(34, "botín"), 3)], top=[lab(960, 130, "gloria · botín · tierras lejanas", w(34, "tierras"), 52, box=True)], cam=C("wide", "push"), name="r_tierras")
X(cut(35, "no ser viejos"), RC, "pueblo@noon", [fig("mozo", 620, 1030, 510, 62, "idle", look=50), tbl(1080, 1030, 540, .8), fig("cabo", 1080, 1000, 540, 100, "write", wp=None, look=None), fig("capitan", 1440, 1000, 530, 118, "idle", look=130)], top=[lab(620, 250, "más de 20 años", w(35, "veinte"), 54, box=True)], cam=C("full", "push"), name="r_veinte")
X(L1(35), RC, "pueblo@noon", [fig("alcalde", 480, 1020, 520, 80, "shrug", look="cam", t_in=w(35, "viejos", dt=-.2)), fig(K12("ps", 4), 960, 1020, 520, 90, "hurt", look="cam", wp=None, t_in=w(35, "mutilados", dt=-.2), bandage=True), fig(K12("vil", 8), 1440, 1020, 520, 100, "mourn", look="cam", t_in=w(35, "enfermos", dt=-.4))], over=[crossed(480, 690, 120, w(35, "viejos", dt=.3)), crossed(960, 690, 120, w(35, "mutilados", dt=.4)), crossed(1440, 690, 120, w(35, "enfermos", dt=.2))], under=mass("vil", 8, 2, "pueblo", 420, 1500, 690, 730, 90, "idle", k=.9), cam=C("full", None, None, (.5, .5)), name="r_no")
X(L1(36), RC, "pueblo@golden", [fig("capitan", 780, 1015, 520, 66, "idle", hr=6, look="cam", eyes="half", mouth="smirk", brow="skeptic"), fig("mozo", 1140, 1030, 430, 118, "salute", look="cam", mouth="smile")], cam=C("full", "push"), top=[lab(1140, 300, "¿veinte años? seguro…", w(36, "saltaban"), 44, box=True)], name="r_saltaban")
X(L1(37), RC, "pueblo@golden", grp("vil", [(420, 1000), (780, 1020), (1140, 1020), (1500, 1000)], "pueblo", [78, 86, 94, 102], "cheer", 10, k=1.02, look="cam"), top=[bt(["todos voluntarios"], w(37, "voluntarios", dt=-.3), 72, 140)], cam=C("full", "push"), name="r_voluntarios")
CU(L1(38), RC, "mozo_b", "campamento13@morning", 76, "idle", .95, look=[(0, 120), (.7, "cam")], brow="worried", mouth="line", wp=None, top=[bt(["bisoño"], w(38, "bisoños"), 100, 930)], name="r_bisono")
X(L1(39), NOW, "parch", top=[lab(620, 480, "bisogno", w(39, "bisogno"), 110), lab(620, 590, "italiano", w(39, "italiano", dt=.2), 44), lab(1330, 480, "necesidad", w(39, "necesidad"), 100, RED_), lambda pen, t, D: route([(900, 480), (1010, 460), (1060, 480)], lo(w(39, "significa")), lo(w(39, "necesidad")))(pen, t, D)], name="r_bisogno")
X(cut(40, "y el manejo"), RC, "campamento13@morning", [fig("sargento", 480, 1010, 520, 48, "baton", say=True, look=40)] + grp("ps", [(900, 1000), (1150, 1020), (1400, 1000)], "campamento13", [118, 112, 106], "idle", 10, k=.98, look={"each": [160, 150, 140]}), cam=C("full", "push"), name="r_instruccion")
X(L1(40), RC, "alto@morning", grp("ar", [(420, 1010), (760, 1030), (1100, 1030), (1440, 1010)], "alto", [60, 66, 72, 78], "aim", 20, k=1.0, fires={"each": [[w(40, "armas")], [w(40, "armas", dt=.12)], [w(40, "armas", dt=.24)], [w(40, "armas", dt=.36)]]}) + [fig("cabo", 1720, 1000, 470, 130, "shout", wp="estoque")], cam=C("wide", "push"), gags=gun(wt(40, "armas"), wt(40, "armas") + .2, g=.3), name="r_armas")
X(cut(41, "empezaban"), RC, "alto@morning", [fig("mozo_b", 820, 1020, 520, 78, "shrug", look="cam", wp=None), fig("cabo", 1240, 1010, 520, 128, "offer", look=140, wp=None)], over=[], cam=C("full", "push"), name="r_no_saben")
X(L1(41), RC, "alto@morning", [fig("mozo_b", 960, 1030, 560, [(0, 60), (2.0, 90)], "idle", wp="pike", look="cam")], top=[lab(1330, 430, "la pica", w(41, "la pica"), 60, box=True), lab(1330, 540, "sin armadura", w(41, "sin armadura"), 48, box=True)], cam=C("full", "push"), name="r_pica")
X(L1(42), RC, "alto@golden", grp("ps", [(420, 1010), (780, 1030), (1140, 1030), (1500, 1010)], "alto", [76, 84, 96, 104], "idle", 16, k=1.0, look="cam"), top=[bt(["picas secas"], w(42, "picas", dt=-.2), 84, 150)], cam=C("wide", "push"), name="r_secas")

# =================================================================== 43–57  la pirámide
X(L1(43), RC, "parch", pyr_men(at={i: Ab(L0(43) + .2 + (5 - i) * .30) for i in range(6)}), under=[pyramid()], key="paper", cam=C("wide", "push"), name="p_piramide")
X(cut(44, "con una guardia"), RC, "palacio", [fig("maestre", 960, 985, 600, 88, "proud", look="cam")], tags=[("Maestre de campo", "nombrado por el rey", wt(44, "maestre"))], cam=C("full", "push", "low"), name="p_maestre")
X(L1(44), RC, "campamento13@noon", [fig("maestre", 960, 1010, 540, 90, "proud", look="cam")] + grp("al", [(220, 1020), (400, 990), (570, 1010), (730, 980), (1190, 980), (1350, 1010), (1520, 990), (1700, 1020)], "campamento13", [80, 82, 85, 88, 92, 95, 98, 100], "idle", 0, k=.92, look="cam"), top=[lab(960, 120, "8 alabarderos", w(44, "ocho"), 58, box=True)], cam=C("wide", "push"), name="p_alabarderos")
CU(L1(45), RC, "maestre", "campamento13@noon", 94, "idle", 1.0, look="cam", brow="focused", mouth="grim", name="p_jefe")
X(L1(46), RC, "parch", pyr_men(), under=[pyramid((1,), w(46, "sargento"))], key="paper", cam=C("medium", "push", None, (.5, .36)), top=[lab(1440, 260, "el sargento mayor", w(46, "sargento"), 54, box=True)], name="p_mayor")
X(cut(47, "de la seguridad"), RC, "alto@morning", [fig("smayor", 560, 1015, 530, 52, "baton", say=True, look="cam")] + grp("pa", [(980, 1000), (1220, 1020), (1460, 1000), (1680, 1020)], "alto", [112, 108, 104, 100], "guard", 30, k=.98, ang=4), cam=C("wide", "push"), top=[lab(960, 120, "instrucción", w(47, "instrucción"), 54, box=True)], name="p_tactica")
X(cut(47, "y transmitía"), RC, "campamento13@sunset", [fig("smayor", 960, 1015, 530, 90, "staff", look=[(0, 60), (1.2, 120)])] + grp("ar", [(470, 1000), (1450, 1000)], "campamento13", [74, 106], "idle", 30, k=.96), top=[lab(560, 130, "seguridad", w(47, "seguridad"), 52, box=True), lab(1360, 130, "alojamiento", w(47, "alojamiento"), 52, box=True)], cam=C("full", "push"), name="p_seguridad")
two(L1(47), RC, "campamento13@noon", ("maestre", "point", dict(say=True, el=.70)), ("smayor", "bow", {}), size=.60, focus=(.5, .55), name="p_ordenes")
X(L1(48), RC, "campo_alto", under=[squadron(960, 560, 15, 8, form=(w(48, "encargado"), w(48, "marcha", dt=.9)))], cam=C("wide", "push"), gags=[("sfx", wt(48, "encargado"), "drums:3.5", .45)], name="p_colocar")
X(L1(49), RC, "campo_alto", under=[lambda pen, t, D: [squadron(330 + (i % 4) * 420, 330 + (i // 4) * 400, 6, 4, 46, 40, shot=False, kp=(("pa", "ps"), ("ar", "ar"))[i % 2])(pen, t, D) for i in range(8)]], top=[bt(["compañías"], w(49, "compañías"), 84, 990)], cam=C("wide", "push"), name="p_companias")
X(L1(50), RC, "parch", top=[lambda pen, t, D: [(lambda x, y, k: (pen.poly([(x - 3, y + 60), (x + 3, y + 60), (x + 3, y - 90), (x - 3, y - 90)], fill=(134, 94, 58), outline=OUT, w=2), pen.poly([(x + 3, y - 88), (x + 108 * k, y - 80), (x + 104 * k, y - 22), (x + 3, y - 26)], fill=(244, 240, 230), outline=OUT, w=3), pen.line([(x + 10, y - 82), (x + 98 * k, y - 28)], RED_, 8), pen.line([(x + 98 * k, y - 76), (x + 10, y - 32)], RED_, 8)) if k > .05 else None)(300 + (i % 10) * 145, 420 + (i // 10) * 270, back_out(prog(t, (lo(w(50, "diez", dt=-.6)) + i * .05) if i < 10 else (lo(w(50, "quince", dt=-.2)) + (i - 10) * .12), (lo(w(50, "diez", dt=-.6)) + i * .05 + .3) if i < 10 else (lo(w(50, "quince", dt=-.2)) + (i - 10) * .12 + .3)))) for i in range(20)], lab(960, 180, "al principio: 10", w(50, "diez", dt=-.3), 60), lab(960, 880, "con el tiempo: entre 15 y 20", w(50, "quince"), 60, RED_)], name="p_veinte")
X(L1(51), RC, "campamento13@morning", [fig("capitan", 330, 1015, 500, 78, "idle", look="cam", t_in=w(51, "capitán", dt=-.15)), fig("alferez", 660, 1030, 500, 84, "idle", wp=ESFLAG, look="cam", t_in=w(51, "alférez", dt=-.15)), fig("sargento", 970, 1015, 500, 90, "idle", look="cam", t_in=w(51, "sargento", dt=-.15)), fig("cabo", 1260, 1030, 490, 96, "idle", look="cam", t_in=w(51, "cabos", dt=-.15)), fig("tambor", 1530, 1015, 470, 102, "drum", look="cam", t_in=w(51, "músicos", dt=-.15)), fig("pifano", 1750, 1030, 460, 106, "fife", look="cam", t_in=w(51, "músicos", dt=0))], over=[lab(x, 320, s_, w(51, k_), 42, box=True) for x, s_, k_ in ((330, "capitán", "capitán"), (700, "alférez", "alférez"), (1010, "sargento", "sargento"), (1290, "cabos", "cabos"), (1640, "músicos", "músicos"))], under=mass("ps", 14, 3, "campamento13", 420, 1500, 640, 760, 90, "idle", k=.85), cam=C("wide", None, None, (.5, .5)), gags=[("sfx", wt(51, "músicos"), "drums:1.5", .45)], name="p_cargos")
X(cut(52, "y aquello"), RC, "llano@morning", [fig("alferez", 900, 1030, 560, 80, "shout", wp=ESFLAG, look="cam", mouth="line", brow="focused")] + grp("pa", [(420, 985), (1420, 985)], "llano", [74, 108], "idle", 34, k=.95), cam=C("full", "push", "low"), name="p_alferez")
X(L1(52), RC, "llano@sunset", [fig("alferez", 900, 930, 500, 78, "flagfall", wp=ESFLAG, at=w(52, "la bandera caía", dt=-.1))] + grp("pa", [(430, 1000), (1500, 1000)], "llano", [60, 124], "hurt", 36, k=.95, wp="pike", look={"each": [40, 150]}), over=[smoke([(300, 560, 80), (1620, 560, 90)], 110)], top=[lab(960, 130, "bandera caída = batalla perdida", w(52, "perdida", dt=-.5), 52, box=True)], cam=C("full", "push"), gags=[("sfx", wt(52, "caía"), "rumble:1", .3)], name="p_cae")
X(L1(53), RC, "campamento13@morning", [fig("sargento", 620, 1020, 540, 66, "idle", wp="halberd", look="cam", mouth="talk")] + grp("ps", [(1060, 985), (1290, 1010), (1520, 985)], "campamento13", [112, 106, 100], "idle", 22, k=.96), over=[call(540, 360, 300, 250, "alabarda", w(53, "alabarda"))], tags=[], cam=C("wide", "push"), name="p_sargento")
X(cut(54, "aunque"), RC, "llano@morning", [fig("cabo", 330, 1030, 520, 58, "point", say=True, wp=None, look="cam")], under=[lambda pen, t, D: crowd(pen, t, [(K12(("pa", "ar", "ps")[i % 3], i % 7), 700 + (i % 5) * 250 + (i // 5) * 20, 700 + (i // 5) * 78, 250 + (i // 5) * 34, 90, "idle", {}) for i in range(25) if t > lo(w(54, "escuadra", dt=-.2)) + i * .05], "morning")], top=[counter(1200, 130, 0, 25, w(54, "papel"), w(54, "hombres"), 100, suf=" hombres", box=True)], cam=C("wide", None), name="p_escuadra")
X(L1(54), RC, "llano@morning", [fig("cabo", 330, 1030, 520, 58, "shrug", wp=None, look="cam")], under=[lambda pen, t, D: crowd(pen, t, [(K12(("pa", "ar", "ps")[i % 3], i % 7), 700 + (i % 5) * 250 + (i // 5) * 20, 700 + (i // 5) * 78, 250 + (i // 5) * 34, 90, "idle", {}) for i in range(25) if i % 5 in (1, 3) and i not in (3, 21) or t < lo(w(54, "realidad", dt=-.3))], "morning")], top=[lab(1200, 130, "en realidad, muchos menos", w(54, "muchos menos", dt=-.2), 56, box=True)], cam=C("wide", None), name="p_menos")
X(L1(55), RC, "parch", pyr_men(), under=[pyramid()], over=[lambda pen, t, D: route([(1560, 1010), (1440, 860), (1330, 710), (1220, 560), (1110, 420), (1030, 300)], lo(w(55, "subir", dt=-.4)), lo(w(55, "abajo", dt=.4)), w=12)(pen, t, D)], key="paper", cam=C("wide", "push"), name="p_subir")
def _career(end, nm, upto, cam):
    Q = [("mozo_b", "idle", dict(wp="pike"), "soldado", a0(56, .1)), ("cabo", "idle", {}, "cabo", w(56, "a cabo")), ("sargento", "idle", {}, "sargento", w(56, "hasta sargento", dt=.3)), ("alferez", "idle", dict(wp=ESFLAG), "alférez", w(56, "hasta alférez", dt=.3)), ("capitan", "proud", {}, "capitán", w(56, "hasta capitán", dt=.2))]; Y_ = [("5 años", w(56, "cinco años")), ("1 año", w(56, "uno de cabo")), ("2 años", w(56, "dos de")), ("3 años", w(56, "tres de"))]
    X(end, RC, "parch", [fig(q, 250 + i * 360, 994 - i * 165, 330, 80 + i * 3, a, look="cam", t_in=tt, seed=i * .2, **kw) for i, (q, a, kw, _, tt) in enumerate(Q)], under=[stairs13()], over=[lab(250 + i * 360, 1046 - i * 165, n_, tt, 38, box=True) for i, (_, _, _, n_, tt) in enumerate(Q)] + [lab(430 + i * 360, 780 - i * 165, y_, tt, 46, RED_, box=True) for i, (y_, tt) in enumerate(Y_)], key="paper", cam=cam, name=nm)
_career(L1(56), "p_carrera", 5, C("wide", None, None, (.5, .5)))
X(cut(57, "que empezó"), RC, "campamento13@golden", [fig("romero", 960, 1015, 560, 84, "proud", look="cam", wp=None)] + grp("pa", [(430, 1000), (1490, 1000)], "campamento13", [74, 106], "idle", 40, k=.96), tags=[("Julián Romero", "de soldado a maestre de campo", wt(57, "Julián"))], cam=C("full", "push"), name="p_romero")
X(L1(57), [1534, 1570], "parch", [fig("romero_j", 560, 880, 560, 76, "idle", look="cam", wp="pike"), fig("romero", 1360, 880, 590, 100, "proud", look="cam", wp=None, t_in=w(57, "terminó", dt=-.1))], over=[lambda pen, t, D: route([(800, 620), (960, 590), (1100, 620)], lo(w(57, "y terminó", dt=-.5)), lo(w(57, "terminó", dt=.5)), w=10)(pen, t, D)], top=[lab(560, 970, "soldado común", w(57, "soldado común"), 50, box=True), lab(1360, 970, "maestre de campo", w(57, "maestre"), 50, box=True)], key="paper", cam=C("wide", "push"), name="p_romero2")

# =================================================================== 58–66  los camaradas
X(L1(58), RC, "parch", pyr_men(), under=[pyramid()], over=[lambda pen, t, D: pen.poly([(0, 0), (W, 0), (W, H), (0, H)], fill=(236, 226, 200, int(190 * prog(t, 1.2, D))), outline=None)], key="paper", cam=C("wide", "pull"), name="a_cadena")
X(cut(59, "lejos"), RC, "campamento13@sunset", [fig(K12("ar", 40), 620, 1020, 490, 76, "comrade", sd=1, wp=None), fig(K12("ps", 41), 860, 1020, 490, 90, "comrade", sd=-1, wp=None), fig(K12("pa", 42), 1230, 1020, 500, 102, "drink", wp=None, look="cam"), fig(K12("mq", 43), 1500, 1005, 490, 112, "tale", wp=None, look=130)], over=[fire([(1060, 1040, 60)])], cam=C("full", "push"), name="a_juntos")
X(L1(59), RC, "campamento13@bluehour", [fig("mozo_b", 820, 1030, 530, 300, "idle", wp=None)], look=PLAIN, under=moonlight(1450, 180), cam=C("wide", "push"), top=[lab(960, 930, "lejos de casa", w(59, "lejos"), 54, box=True)], name="a_lejos")
X(L1(60), RC, "cuarto", [fig(K12("ar", 40), 500, 1010, 530, 66, "idle", look="cam", wp=None, mouth="smile"), fig(K12("ps", 41), 800, 1030, 530, 80, "comrade", sd=1, wp=None), fig(K12("pa", 42), 1060, 1030, 530, 96, "comrade", sd=-1, wp=None), fig(K12("mq", 43), 1380, 1010, 530, 112, "idle", look="cam", wp=None, mouth="smile")], top=[bt(["una camarada"], w(60, "camaradas"), 80, 140)], cam=C("full", "push"), name="a_camarada")
X(cut(61, "se ayudaban"), RC, "campamento13@golden", [fig(K12("ar", 40), 560, 1010, 500, 56, "eat", seat=.29, wp=None), fig(K12("ps", 41), 820, 1030, 500, 72, "eat", seat=.29, wp=None), fig(K12("pa", 42), 1120, 1030, 500, 106, "drink", seat=.29, wp=None), fig(K12("mq", 43), 1380, 1010, 500, 124, "eat", seat=.29, wp=None)], over=[fire([(970, 1060, 50)])], cam=C("full", "push"), name="a_comian")
X(cut(61, "compartían"), RC, "alto@overcast", [fig(K12("pa", 42), 820, 1020, 500, 76, "hurt", wp=None, bandage=True), fig(K12("ar", 40), 1030, 1015, 500, 104, "comrade", sd=-1, wp=None, mouth="line", eyes="open", brow="worried")], cam=C("full", "push"), name="a_ayudaban")
X(cut(61, "y cuando no"), RC, "cuarto", [fig(K12("ar", 40), 520, 1000, 530, 70, "sew", seat=.30, wp=None), fig(K12("ps", 41), 1010, 1010, 530, 88, "tale", wp=None, look="cam"), fig(K12("mq", 43), 1430, 1000, 530, 118, "drink", seat=.30, wp=None, look=130)], cam=C("full", "push"), name="a_casa")
X(L1(61), RC, "campamento13@overcast", [fig(K12("ar", 40), 620, 1020, 500, 60, "hammer", wp=None), fig(K12("ps", 41), 1330, 1020, 500, 124, "hammer", wp=None, seed=.6), fig(K12("pa", 42), 1660, 985, 470, 110, "idle", route=[(1640, 800), (1700, 1000)], hz=560, carry="sack", sackcol=(206, 176, 108))], under=[lambda pen, t, D: (lambda u: [pen.line([(a[0], a[1]), (lerp(a[0], b[0], u), lerp(a[1], b[1], u))], c, w_) for a, b in (((680, 1000), (975, 560)), ((1270, 1000), (975, 560)), ((760, 960), (1000, 600)), ((1200, 960), (960, 600)), ((860, 720), (1100, 720)), ((790, 850), (1170, 850))) for c, w_ in ((OUT, 26), ((150, 108, 66), 17))])(ease_out(prog(t, 0, .8))), lambda pen, t, D: [pen.poly([(700 + i * 34, 985 - i * 60), (735 + i * 34, 925 - i * 60), (1215 - i * 34, 925 - i * 60), (1250 - i * 34, 985 - i * 60)], fill=shade((206, 176, 108), .9 + .06 * (i % 2)), outline=OUT, w=3) for i in range(7) if t > 1.0 + i * .28], lambda pen, t, D: pen.poly([(905, 985), (1045, 985), (1015, 800), (935, 800)], fill=(70, 52, 42), outline=OUT, w=4) if t > 3.0 else None], cam=C("wide", "push"), gags=[("sfx", wt(61, "construían") + i * .45, "file:click", .5) for i in range(5)], name="a_barraca")
X(L1(62), RC, "campamento13@sunset", [fig(K12("ps", 41), 700, 1025, 520, 78, "comrade", sd=1, wp=None, look="cam"), fig(K12("ar", 40), 960, 1035, 520, 90, "comrade", sd=1, wp=None, look="cam"), fig(K12("pa", 42), 1210, 1025, 520, 102, "comrade", sd=-1, wp=None, look="cam")], top=[lab(960, 130, "su verdadera familia", w(62, "verdadera"), 60, box=True)], cam=C("full", "push"), name="a_familia")
hostx(cut(63, "significaba"), "point", .80, 72, name="host_curioso")
X(L1(63), RC, "cuarto", [fig(K12("ar", 40), 560, 1030, 540, 62, "idle", look=80, wp=None), fig(K12("ps", 41), 1310, 1030, 540, 118, "wave", look="cam", wp=None)], top=[bt(["cámara → camarada"], w(63, "compañero de cámara", dt=.3), 84, 130), lab(960, 930, "el que duerme en la misma habitación", w(63, "el que"), 46, box=True)], cam=C("full", "push"), name="a_camara")
X(L1(64), RC, ("map", "lenguas13"), over=[route([mp("lenguas13", -3.7, 40.4), mp("lenguas13", 2, 45), mp("lenguas13", 4.5, 50.8)], .5, 1.6), route([mp("lenguas13", -3.7, 40.4), mp("lenguas13", 5, 42), mp("lenguas13", 11, 44)], .8, 1.9), route([mp("lenguas13", 4.5, 50.8), mp("lenguas13", 10, 51.5)], 1.7, 2.6)], top=[lab(*mp("lenguas13", -3.7, 40.0), "camarada", a0(64, .1), 60, RED_)], cam=C("extreme_wide", None), name="a_extiende")
X(L1(65), NOW, ("map", "lenguas13"), top=[lab(*mp("lenguas13", -3.7, 40.0), "camarada", Ab(0), 60, RED_), lab(*mp("lenguas13", -2.0, 53.6), "comrade", w(65, "comrade"), 60), lab(*mp("lenguas13", 12.0, 51.6), "Kamerad", w(65, "Kamerad"), 60), lab(*mp("lenguas13", 13.5, 43.0), "camerata", w(65, "camerata"), 60), lab(*mp("lenguas13", 2.4, 46.9), "camarade", w(65, "muchas"), 48)], cam=C("extreme_wide", None), name="a_lenguas")
X(L1(66), [RC, NOW], "campamento13@golden", [fig(K12("ar", 40), 800, 1025, 540, 80, "comrade", sd=1, wp=None, look="cam"), fig(K12("ps", 41), 1060, 1025, 540, 96, "comrade", sd=-1, wp=None, look="cam")], cam=C("full", "push"), top=[bt(["camarada"], w(66, "palabra"), 96, 150)], name="a_palabra")

# =================================================================== 67–77  las armas
X(L1(67), RC, "llano@morning", [fig(K12("pa", 50), 480, 1020, 540, 80, "idle", look="cam", t_in=a0(67, .2)), fig(K12("ar", 50), 960, 1030, 530, 90, "idle", look="cam", t_in=w(67, "compañía", dt=-.1)), fig(K12("mq", 50), 1440, 1020, 540, 100, "idle", look="cam", t_in=w(67, "combinaba", dt=-.1))], cam=C("full", "push"), name="w_tres")
X(L1(68), RC, "llano@morning", grp("pa", [(480, 1010), (800, 1030), (1120, 1030), (1440, 1010)], "llano", [70, 80, 96, 108], "idle", 52, k=.95, look="cam"), top=[bt(["piqueros"], w(68, "piqueros"), 84, 930)], cam=C("wide", "push", "low"), name="w_piqueros")
X(cut(69, "y se colocaban"), RC, "alto@morning", [fig(K12("pa", 51), 900, 1040, 640, 84, "idle", look="cam", wp="pike")], over=[call(930, 620, 1330, 520, "coselete", w(69, "coselete")), call(900, 430, 1300, 300, "casco", w(69, "casco"))], top=[lab(1400, 860, "picas armadas", w(69, "picas armadas"), 60, box=True)], cam=C("wide", None, None, (.5, .5)), name="w_armadas")
X(L1(69), RC, "llano@noon", grp("pa", [(420, 1020), (740, 1035), (1060, 1035), (1380, 1020)], "llano", [62, 70, 78, 86], "guard", 56, k=.95, ang=5), under=mass("ps", 14, 4, "llano", 60, 1860, 620, 840, 80, "idle", k=.85), top=[lab(960, 980, "primeras filas", w(69, "primeras"), 52, box=True)], cam=C("wide", "push"), name="w_primeras")
X(L1(70), RC, "campo_alto", under=[squadron(960, 560, 15, 8, shot=False)], over=[ring(960, 530, 330, 110, w(70, "fondo", dt=-.6), w_=9)], top=[lab(960, 930, "picas secas, al fondo", w(70, "fondo", dt=-.4), 54, box=True)], cam=C("medium", "push", None, (.5, .52)), name="w_fondo")
X(cut(71, "que disparaba"), RC, "llano@morning", [fig(K12("ar", 52), 900, 1040, 600, 70, "idle", look="cam")], over=[call(1010, 560, 1380, 440, "arcabuz", w(71, "arma de fuego"))], top=[bt(["arcabuceros"], w(71, "arcabuceros"), 80, 140)], cam=C("full", None, None, (.5, .5)), name="w_arcabuz")
X(L1(71), RC, "llano@noon", rush("ar", 6, "llano", 380, 1560, 780, 1040, start=54, k=.95, spread=.4) , under=mass("ar", 8, 1, "llano", 300, 1620, 730, 732, 90, "aim", k=.85, fire_per=3.0), cam=C("wide", "handheld"), gags=gun(wt(71, "disparaba"), wt(71, "corta"), g=.3), name="w_rapidez")
X(cut(72, "que tenía"), RC, "llano@morning", [fig(K12("mq", 52), 820, 1040, 590, 36, "musket", fires=[], look="cam")], top=[bt(["mosqueteros"], w(72, "mosqueteros"), 80, 140)], over=[call(1120, 575, 1440, 420, "mosquete", w(72, "mosquete,"))], cam=C("full", None, None, (.5, .5)), name="w_mosquete")
X(L1(72), RC, "llano@golden", grp("mq", [(460, 1010), (860, 1030), (1260, 1010)], "llano", [40, 44, 48], "musket", 54, k=.95, fires={"each": [[w(72, "alcance")], [w(72, "poder")], [w(72, "penetración")]]}) + [fig(K12("fr57", 1), 1690, 860, 330, 232, "idle", fall_at=w(72, "alcance", dt=.15), fall_back=True, wp=None)], cam=C("wide", "handheld"), gags=[("sfx", wt(72, "alcance"), "cannon:1", .35), ("sfx", wt(72, "poder"), "cannon:2", .35), ("sfx", wt(72, "penetración"), "cannon:3", .3)], name="w_alcance")
X(L1(73), 1567, "llano_fl@overcast", [fig("alba67", 620, 1020, 550, 62, "point", el=.76, say=True, look="cam", wp=None)] + grp("mq", [(1100, 1000), (1400, 1020), (1680, 1000)], "llano_fl", [104, 98, 94], "idle", 60, k=.95), tags=[("El duque de Alba", "introduce el mosquete, 1567", wt(73, "duque"))], cam=C("full", "push"), name="w_alba")
X(L1(74), RC, "alto@golden", [fig(K12("mq", 62), 800, 1030, 590, 34, "musket", fires=[w(74, "disparar")])], over=[call(1130, 760, 1480, 660, "horquilla", w(74, "horquilla"))], cam=C("full", None, None, (.5, .5)), gags=[("sfx", wt(74, "disparar"), "cannon:1", .4)], name="w_horquilla")
X(cut(75, "salvo"), RC, "campamento13@golden", [fig(K12("ar", 64), 560, 1020, 530, 52, "give", at=w(75, "pagaba"), look=40), fig("tabernero", 1160, 1010, 530, 130, "carrybox", look=140)], top=[powderhorn(1600, 230, 100), lab(1600, 390, "la pólvora", w(75, "la pólvora"), 50, box=True)], cam=C("full", "push"), name="w_bolsillo")
X(L1(75), RC, "bateria@sunset", [Cannon(560, 1000, 660, 296, fires=[w(75, "asedios", dt=-.2)]), fig(K12("ar", 66), 1080, 1030, 500, 290, "aim", fire_per=2.0), fig(K12("ar", 67), 1440, 1030, 500, 284, "aim", fire_per=2.2)], cam=C("wide", "handheld"), gags=[("sfx", wt(75, "asedios") - .2, "cannon:2", .45)], name="w_asedios")
X(L1(76), RC, "llano@noon", grp("ar", [(360, 1010), (680, 1030), (1000, 1030), (1320, 1010)], "llano", [52, 56, 60, 64], "aim", 70, k=.95, fire_per={"each": [1.3, 1.1, 1.2, 1.4]}, reload=False, mouth="laugh", off={"each": [0, .3, .6, .9]}), over=[coinbag(1540, 1000, 120, w(76, "rey", dt=-.1), 2)], cam=C("wide", "handheld"), gags=gun(*[wt(76, "Cuando") + .25 + i * .33 for i in range(8)], g=.26), name="w_rey")
X(cut(77, "gastar"), NOW, "parch", over=[powderhorn(960, 600, 190)], top=[bt(["«disparar con pólvora del rey»"], w(77, "disparar"), 74, 250), lambda pen, t, D: _crown(pen, 960, 430, 60 * back_out(prog(t, lo(w(77, "del rey", dt=-.1)), lo(w(77, "del rey", dt=.4)))))], name="w_expresion")
X(L1(77), NOW, "estudio13", [fig("amigo", 620, 1030, 590, 70, "offer", look="cam", mouth="laugh", brow="raised"), fig("host", 1250, 1030, 590, 116, "shrug", look=130)], over=[lambda pen, t, D: [coin_stack(pen, 840 + i * 70, 880, max(1, int(9 * (1 - prog(t, .4 + i * .5, 1.6 + i * .5)))), 1.6) for i in range(3)]], key="interior", top=[lab(960, 120, "gastar sin medida", w(77, "gastar"), 56, box=True)], cam=C("full", "push"), name="w_gastar")

# =================================================================== 78–86  el escuadrón
X(L1(78), RC, "campo_alto", under=[squadron(960, 560, 15, 8, form=(w(78, "tenía que"), w(78, "combate", dt=.2)))], top=[bt(["el escuadrón"], w(78, "el escuadrón", dt=-.1), 84, 985)], cam=C("wide", "push"), gags=[("sfx", wt(78, "tenía"), "drums:5", .4)], name="e_transforma")
CU(L1(79), RC, "smayor", "campo_alto", 78, "staff", .88, look=[(0, 120), (.6, "cam")], brow="focused", focus=(.5, .3), tags=[("El sargento mayor", "el que forma el escuadrón", wt(79, "sargento") - .3)], name="e_mayor")
X(L1(80), RC, "llano@morning", [fig("smayor", 620, 1030, 560, 290, "point", el=.80, wp=None)], under=[mass("pa", 14, 3, "llano", 660, 1860, 620, 720, 90, "idle", k=.8)], top=[lab(960, 130, "el terreno", w(80, "el terreno"), 54, box=True), lab(1200, 230, "el número", w(80, "el número"), 54, box=True), lab(1440, 330, "el enemigo", w(80, "el enemigo"), 54, box=True)], cam=C("wide", "push"), name="e_decidir")
X(L1(81), RC, "despacho", [tbl(960, 1030, 600, .9), fig("smayor_c", 960, 1000, 600, 88, "write", look=None)], cam=C("medium", "push", None, (.5, .62)), name="e_calculos")
X(cut(82, "con nombres"), RC, "parch", top=[cover(560, 520, ["MILICIA,", "discurso y regla", "militar"], "Martín de Eguíluz", "1592", w(82, "tratados"), -.05), cover(1000, 500, ["DISCURSO", "sobre la", "disciplina militar"], "Sancho de Londoño", "1568", w(82, "tratados", dt=.4), .02), lambda pen, t, D: [pen.poly([(1400 + (i % 3 - 1) * 150 - 50, 390 + (i // 3) * 200 - 40 * k), (1400 + (i % 3 - 1) * 150 + 50, 390 + (i // 3) * 200 - 40 * k), (1400 + (i % 3 - 1) * 150 + 50, 390 + (i // 3) * 200 + 40 * k), (1400 + (i % 3 - 1) * 150 - 50, 390 + (i // 3) * 200 + 40 * k)], fill=RED_, outline=OUT, w=4) for i, k in enumerate((1, .5, 1.4, .7)) if t > lo(w(82, "distintos")) + i * .25]], name="e_tratados")
X(cut(82, "calculando"), RC, "parch", top=[grid13(520, 560, 19, 8, 34, 60, w(82, "cuadro de terreno", dt=-.2), .8), lab(520, 230, "«cuadro de terreno»", w(82, "cuadro de terreno", dt=-.2), 56), dim(200, 850, 840, 850, "el mismo frente que fondo", w(82, "cuadro de terreno", dt=.6), 36), grid13(1400, 560, 12, 12, 34, 40, w(82, "cuadro de gente", dt=-.2), .8, (60, 90, 96)), lab(1400, 230, "«cuadro de gente»", w(82, "cuadro de gente", dt=-.2), 56), dim(1200, 850, 1600, 850, "tantas filas como hileras", w(82, "cuadro de gente", dt=.6), 36)], name="e_cuadros")
X(L1(82), RC, "despacho", [tbl(760, 1030, 600, 1.0), fig("smayor_c", 760, 1000, 600, 84, "write", look=None), fig("capitan", 1330, 1010, 580, 122, "think", look=140)], top=[lab(1100, 130, "filas × hileras = ?", w(82, "filas"), 64, box=True)], cam=C("full", "push"), name="e_filas")
X(L1(83), RC, "parch", top=[lambda pen, t, D: [pen.text((960, 360 + i * 130), s_, F("BOOKOSB.TTF", 92), fill=PAPER if i < 2 else RED_, alpha=255 * prog(t, .1 + i * .55, .4 + i * .55)) for i, s_ in enumerate(("1.200 picas", "√ 1.200 ≈ 34,6", "34 × 35"))], lab(960, 820, "¡aritmética!", w(83, "aritmética"), 70)], name="e_aritmetica")
X(L1(84), RC, "campo_alto", under=[squadron(960, 560, 15, 8)], cam=C("wide", "push"), name="e_resultado")
X(L1(85), RC, "campo_alto", under=[squadron(960, 560, 15, 8)], over=[ring(960, 560, 400, 200, w(85, "bloque", dt=-.3), w_=12)], top=[lab(960, 900, "el bloque de picas", w(85, "bloque"), 60, box=True)], cam=C("full", "push", None, (.5, .52)), name="e_centro")
X(cut(86, "que algunos"), RC, "campo_alto", under=[squadron(960, 560, 15, 8)], over=[ring(960 + sx * 465, 560 + sy * 140, 130, 90, w(86, "esquinas", dt=(sx + 1) * .12 + (sy + 1) * .06), (60, 90, 96), 10) for sx in (-1, 1) for sy in (-1, 1)], top=[lab(960, 960, "arcabuceros y mosqueteros", w(86, "arcabuceros"), 54, box=True)], cam=C("wide", "push"), name="e_mangas")
X(L1(86), RC, "campo_alto", under=[squadron(960, 560, 15, 8)], over=[ghost_castle(960, 560, 760, 330, w(86, "comparaban"), w(86, "torres"))], top=[lab(960, 980, "como las torres de un castillo", w(86, "torres"), 54, box=True)], cam=C("wide", None), name="e_castillo")

# =================================================================== 87–100  la batalla
hostx(L1(87), "talk", .88, 80, brow="raised", name="host_imagina")
X(L1(88), RC, "campo_alto", under=[squadron(960, 420, 15, 7), lambda pen, t, D: crowd(pen, t, [(K12("ar", i % 6), 960 + (i % 8 - 3.5) * (70 + 60 * ease_io(prog(t, .6, 3.6))) , 590 + (i // 8) * 60 + 330 * ease_io(prog(t, .6, 4.0)), 110, 90, "idle", dict(pitch=34, march="run" if .6 < t < 4.0 else None) if .6 < t < 4.0 else dict(pitch=34)) for i in range(16)])], top=[lab(400, 900, "tiradores", w(88, "tiradores", dt=-.2), 54, box=True)], cam=C("wide", "push"), name="b_salen")
X(cut(89, "preparaban"), RC, "llano@morning", [fig(K12("ar", 80), 560, 1010, 490, 62, "look_far", wp=None), fig(K12("ar", 81), 900, 1030, 500, 78, "kneel", wp="arquebus", bow=0), fig(K12("ar", 82), 1290, 1000, 470, 84, "idle", route=[(1180, 800), (1330, 1030)], hz=500, run=True)], under=[lambda pen, t, D: [world13.bush(pen, x, y, s, seed=i) for i, (x, y, s) in enumerate(((240, 960, 70), (1680, 970, 80), (1740, 1010, 90)))]], cam=C("wide", "push"), name="b_exploran")
X(L1(89), RC, "llano@overcast", grp("ar", [(420, 1020), (760, 1040), (1100, 1030)], "llano", [44, 50, 56], "aim", 84, k=.95, fires={"each": [[w(89, "desgastaban")], [w(89, "enemigo")], [w(89, "lejos", dt=-.2)]]}) + [fig(K12("fr57", 2 + i), x, g, 260, 232, "idle", **({"fall_at": w(89, "enemigo", dt=.1), "fall_back": True} if i == 1 else {})) for i, (x, g) in enumerate(((1440, 720), (1590, 740), (1740, 726)))], over=[lambda pen, t, D: [world13.bush(pen, x, 1060, 90, seed=i) for i, x in enumerate((260, 560, 900, 1260))]], cam=C("wide", "handheld"), gags=gun(wt(89, "desgastaban"), wt(89, "enemigo"), wt(89, "lejos") - .2, g=.3), name="b_emboscada")
X(L1(90), RC, "llano@overcast", rush("fr57", 7, "llano", 320, 1600, 760, 1040, start=10, run=False, k=.95, spread=.4), under=mass("fr57", 16, 4, "llano", 60, 1860, 600, 740, 90, "idle", march="walk", vel=16, k=.85), cam=C("wide", "push", "low"), gags=[("sfx", 478.8, "drums:2.6", .4)], name="b_enemigo")
X(L1(91), RC, "llano@overcast", grp("mq", [(330, 1010), (690, 1030), (1050, 1030), (1410, 1010)], "llano", [68, 72, 76, 80], "musket", 70, k=.95, fires={"each": [[w(91, "mosquetes", dt=i * .09)] for i in range(4)]}), under=mass("pa", 14, 3, "llano", 60, 1860, 640, 760, 84, "idle", k=.85), top=[lab(960, 130, "a más de 100 metros", w(91, "cien"), 56, box=True)], cam=C("wide", "handheld"), gags=[("sfx", wt(91, "mosquetes") + i * .09, f"cannon:{i % 3 + 1}", .32) for i in range(4)] + [("shake", wt(91, "mosquetes"), .4, 8)], name="b_mosquetes")
X(L1(92), RC, "llano@overcast", grp("ar", [(330, 1020), (640, 1040), (950, 1045), (1260, 1040), (1570, 1020)], "llano", [78, 82, 88, 94, 98], "aim", 90, k=.95, fires={"each": [[w(92, "disparaban", dt=i * .08)] for i in range(5)]}), under=mass("mq", 10, 2, "llano", 160, 1760, 690, 780, 88, "idle", k=.85), cam=C("wide", "handheld", "low"), gags=gun(*[wt(92, "disparaban") + i * .08 for i in range(5)], g=.3), name="b_arcabuces")
X(L1(93), RC, "llano@overcast", grp("ar", [(420, 1020), (960, 1040), (1500, 1020)], "llano", [74, 90, 106], "aim", 96, k=.95, fires={"each": [[w(93, "Descarga"), w(93, "tras", dt=1.6)], [w(93, "tras")], [w(93, "descarga")]]}, reload=False), over=[confused(w(93, "Descarga"), w(93, "campo"))], cam=C("wide", "handheld"), gags=gun(wt(93, "Descarga"), wt(93, "tras"), wt(93, "descarga"), wt(93, "humo"), g=.3), name="b_humo")
X(L1(94), RC, "llano@noon", rush("pa", 6, "llano", 420, 1500, 820, 1040, start=60, run=False, k=.95, spread=.35), under=mass("ps", 13, 6, "llano", 260, 1660, 600, 800, 90, "idle", march="walk", vel=18, k=.85), top=[lab(960, 980, "una barrera de hierro", w(94, "barrera"), 56, box=True)], cam=C("wide", "push", "low"), gags=[("sfx", 493.5, "drums:4.5", .45), ("sfx", 493.6, "synth:steps:4.4", .4)], name="b_avanza")
X(cut(95, "los tiradores"), 1547, "llano@noon", [Rider3(K12("sajc", i), x, g, h, 90, "gallop", route=[(x, g), (x + (x - 960) * .5, g + 260)], hz=500, coat=c, cloth=(60, 56, 60)) for i, (x, g, h, c) in enumerate(((420, 720, 230, "bay"), (800, 740, 240, "black"), (1180, 730, 235, "grey"), (1540, 718, 230, "chestnut")))], cam=C("wide", "handheld", "low"), gags=[("sfx", 498.4, "synth:steps:2.2", .6)], name="b_carga")
X(L1(95), RC, "llano@noon", rush("ar", 5, "llano", 480, 1440, 1060, 800, start=100, k=.95, spread=.3), under=mass("pa", 13, 4, "llano", 300, 1620, 650, 780, 90, "guard", k=.85, ang=14), cam=C("wide", "push"), name="b_refugio")
X(L1(96), 1547, "llano@noon", [Rider3(K12("sajc", 4), 430, 1000, 440, 40, "stand", coat="black", cloth=(60, 56, 60), rear_at=.2, rear_for=2.6), Rider3(K12("sajc", 5), 760, 900, 360, 36, "stand", coat="bay", cloth=(60, 56, 60), rear_at=.7, rear_for=2.4)] + grp("pa", [(1270, 1020), (1440, 985), (1600, 1020), (1760, 985)], "llano", [214, 210, 206, 202], "guard", 66, k=.95, ang=18), cam=C("wide", "handheld", "low"), gags=[("shake", wt(96, "muro"), .4, 9)], name="b_muro")
X(L1(97), RC, "llano@overcast", grp("pa", [(330, 1010), (560, 1035), (790, 1010)], "llano", [30, 34, 38], "thrust", 70, k=.95, off={"each": [0, .25, .5]}, per=1.2) + grp("fr57", [(1180, 1010), (1400, 1035), (1620, 1010)], "llano", [216, 212, 208], "thrust", 20, k=.95, off={"each": [.6, .85, .1]}, per=1.2), over=[smoke([(400, 560, 80), (1500, 560, 80)], 100)], cam=C("wide", "handheld"), gags=[("sfx", wt(97, "choque"), "crowd:2", .5), ("sfx", wt(97, "choque"), "swords:2", .4), ("shake", wt(97, "empujaba"), .6, 10)], name="b_choque")
X(cut(98, "y el enemigo"), RC, "llano@noon", [fig(K12("pa", 76 + j), 880 - j * 170, 1015 - j * 16, 470, 40, "guard", ang=2 + j * 4, seed=.2) for j in (3, 2, 1, 0)], over=[lab(620 + 220 * i, 330, s_, w(98, "varias", dt=i * .25), 50, box=True) for i, s_ in enumerate(("1.ª", "2.ª", "3.ª", "4.ª fila"))], cam=C("wide", "push"), name="b_filas")
X(L1(98), RC, "llano@sunset", [fig(K12("fr57", 30), 960, 1040, 560, 270, "guard", wp="estoque")], under=mass("pa", 13, 5, "llano", 300, 1620, 660, 860, 90, "guard", k=.95, ang=12), cam=C("wide", "push", "low"), top=[lab(960, 110, "un bosque de hierro", w(98, "bosque"), 58, box=True)], name="b_bosque")
X(L1(99), RC, "campamento13@bluehour", [fig("capitan", 960, 1020, 530, 86, "point", side=.4, el=.62, look="cam", mouth="line")] + grp("ar", [(560, 1005), (1370, 1005)], "campamento13", [66, 114], "idle", 104, k=.96, wp=None), under=moonlight(1480, 170), look=PLAIN, cam=C("full", "push"), name="b_noche")
X(cut(100, "ataques"), RC, "campamento13@bluehour", [fig(K12("ar", 110), 560, 1020, 500, 70, "idle", wp=None, t_out=w(100, "encamisadas", dt=.2)), fig(K12("enc", 0), 560, 1020, 500, 70, "idle", look="cam", t_in=w(100, "encamisadas", dt=.1)), fig(K12("ar", 111), 960, 1035, 510, 88, "idle", wp=None, t_out=w(100, "encamisadas", dt=.4)), fig(K12("enc", 1), 960, 1035, 510, 88, "idle", look="cam", t_in=w(100, "encamisadas", dt=.3)), fig(K12("ar", 112), 1360, 1020, 500, 106, "idle", wp=None, t_out=w(100, "encamisadas", dt=.6)), fig(K12("enc", 2), 1360, 1020, 500, 106, "idle", look="cam", t_in=w(100, "encamisadas", dt=.5))], look=PLAIN, top=[bt(["la encamisada"], w(100, "encamisadas"), 80, 140)], cam=C("full", "push"), name="b_encamisada")
X(cut(100, "para reconocerse"), RC, "llano@bluehour", rush("enc", 7, "llano", 380, 1540, 780, 1040, start=3, run=False, k=.95, spread=.4, wp="estoque"), under=[moonlight(1500, 150), mass("enc", 12, 3, "llano", 260, 1680, 640, 750, 90, "idle", march="walk", vel=14, k=.85)], look=PLAIN, top=[lab(960, 980, "unos 50 hombres, camisas blancas", w(100, "cincuenta"), 52, box=True)], cam=C("wide", "push"), name="b_camisas")
X(cut(100, "y caer"), RC, "llano@bluehour", [fig(K12("enc", 12), 780, 1030, 540, 64, "comrade", sd=1, wp=None, mouth="line", eyes="open", look=40), fig(K12("enc", 13), 1080, 1030, 540, 112, "idle", wp=None, look=140)], under=moonlight(1500, 150), look=PLAIN, cam=C("full", "push"), name="b_reconocerse")
X(L1(100), RC, "llano_fl@bluehour", rush("enc", 5, "llano_fl", 560, 1360, 1060, 800, start=16, k=.95, spread=.3, wp="estoque") + [fig(K12("hol", i), x, g, 340, p, "idle", eyes="wide", brow="fear", mouth="o", wp=None, **({"fall_at": w(100, "campamento"), "fall_back": True} if i == 1 else {})) for i, (x, g, p) in enumerate(((640, 800, 80), (960, 770, 92), (1300, 806, 104)))], under=[lambda pen, t, D: [Prop3(x, g, s, lambda rig, t_: tent3(rig, V3(0, 0, 0), col=(230, 140, 50), col2=(236, 226, 200))).draw(pen, t, D, "bluehour") for x, g, s in ((330, 700, 300), (760, 660, 240), (1180, 660, 240), (1620, 702, 310))]], over=[fire([(470, 760, 50), (1480, 756, 56)])], look=PEMB, cam=C("wide", "handheld"), gags=[("sfx", wt(100, "sorpresa"), "crowd:2", .5), ("sfx", wt(100, "campamento"), "swords:1", .4)], name="b_sorpresa")

# =================================================================== 101–109  disciplina, paga, hospital
X(L1(101), RC, "alto@morning", grp("pa", [(330, 1015), (640, 1030), (950, 1035), (1260, 1030), (1570, 1015)], "alto", [90, 90, 90, 90, 90], "idle", 84, k=.98, look="cam", seed=.3), under=mass("pa", 14, 4, "alto", 120, 1800, 710, 850, 90, "idle", k=.95), top=[bt(["disciplina"], w(101, "disciplina"), 90, 130)], cam=C("wide", "push"), name="d_disciplina")
X(L1(102), RC, "alto@golden", [fig("maestre", 660, 1010, 540, 58, "idle", look=50), fig(K12("ps", 60), 1130, 1030, 520, 124, "kneel", wp=None, look=150, bow=-4), fig("alferez", 1500, 1000, 520, 116, "idle", wp=ESFLAG)], top=[lab(760, 130, "honor", w(102, "honor"), 60, box=True), lab(1160, 130, "lealtad", w(102, "lealtad"), 60, box=True)], cam=C("full", "push"), name="d_honor")
X(cut(103, "lo echaban"), RC, "campamento13@overcast", [fig("sargento", 560, 1010, 530, 54, "point", say=True, wp=None, el=.76), fig(K12("ar", 120), 1060, 1030, 520, 108, "mourn", wp=None)] + grp("pa", [(1420, 985), (1640, 1005)], "campamento13", [118, 122], "idle", 88, k=.96, look={"each": [150, 150]}), cam=C("full", "push"), name="d_falta")
X(cut(103, "para que todo"), RC, "campamento13@overcast", [fig(K12("ar", 120), 960, 960, 430, 90, "idle", route=[(950, 830), (970, 1050)], hz=560, carry="sad", per=1.5, wp=None), fig("tambor", 520, 1000, 480, 66, "drum", bpm=1.3, hr=8, look=70, mouth="smirk"), fig("pifano", 1420, 1000, 460, 114, "drum", bpm=1.7, drumcol=(70, 96, 130), look=110)], top=[bt(["«a cajas destempladas»"], w(103, "a cajas"), 80, 140)], cam=C("wide", "push"), gags=[("sfx", wt(103, "a cajas"), "baddrums:5", .55)], name="d_cajas")
X(L1(103), RC, "llano_fl@overcast", [fig(K12("ar", 120), 860, 1000, 470, 280, "idle", route=[(860, 1020), (1010, 700)], hz=500, carry="sad", per=1.5, wp=None)] + grp("ps", [(360, 1030), (1560, 1030)], "llano_fl", [40, 140], "idle", 66, k=.95, look={"each": [10, 170]}), cam=C("wide", "push"), name="d_deshonra")
hostx(L1(104), "talk", .84, 82, name="host_expresion")
X(L1(105), RC, "campamento13@storm", [fig(K12("ps", 70), 640, 1020, 510, 66, "rain", wp=None), fig(K12("ar", 122), 1000, 1030, 510, 88, "hurt", wp=None, look="cam"), fig(K12("pa", 92), 1360, 1010, 500, 112, "mourn", wp=None)], over=[rainfx(150)], cam=C("full", "push"), gags=[("sfx", 560.6, "rain:3", .35)], name="d_vida")
X(cut(106, "y en Flandes"), RC, "campamento13@overcast", [fig("cabo", 1330, 1010, 520, 132, "shrug", wp=None, look=150)] + grp("ar", [(420, 1010), (700, 1030), (980, 1015)], "campamento13", [46, 52, 58], "offer", 124, k=.96, wp=None, look=40), top=[lab(960, 130, "la paga no llega", w(106, "retrasaba"), 54, box=True)], cam=C("full", "push"), name="d_paga")
X(L1(106), 1576, "malinas@sunset", grp("ar", [(360, 1010), (680, 1030), (1000, 1035), (1320, 1030), (1620, 1010)], "malinas", [78, 84, 90, 96, 102], "shout", 130, k=1.0, wp="estoque", look="cam"), under=mass("ps", 12, 3, "malinas", 300, 1640, 700, 830, 90, "shout", k=.95, wp="pike"), top=[lab(960, 120, "motines en Flandes", w(106, "motines"), 58, box=True)], cam=C("wide", "handheld", "low"), gags=[("sfx", wt(106, "Flandes"), "crowd:1", .45), ("sfx", wt(106, "motines"), "crowd:2", .45)], name="d_motines")
X(L1(107), RC, "campamento13@overcast", [fig("medico", 620, 1010, 530, 56, "nurse", look=40), fig(K12("pa", 94), 960, 1030, 520, 90, "kneel", wp=None, bandage=True, look="cam"), fig(K12("ps", 72), 1340, 1020, 510, 112, "hurt", wp=None, bandage=True, look="cam")], cam=C("full", "push"), name="d_heridos")
X(cut(108, "abrió"), 1567, "malinas@morning", [fig("alba67", 900, 1020, 560, 84, "proud", look="cam", wp=None)] + grp("al", [(440, 1000), (1400, 1000)], "malinas", [74, 106], "idle", 4, k=1.02), tags=[("El duque de Alba", "Malinas, 1567", wt(108, "duque"))], cam=C("full", "push"), name="d_alba")
X(L1(108), 1567, "hospital", [fig("monja", 780, 1010, 520, 80, "nurse", look=60), fig("medico", 1150, 1015, 550, 102, "talk", look="cam")], top=[lab(960, 130, "hospital militar de Malinas", w(108, "hospital"), 54, box=True)], cam=C("full", "push"), name="d_hospital")
X(cut(109, "volvió"), 1585, "malinas@overcast", grp("ps", [(420, 1010), (760, 1030), (1100, 1030), (1440, 1010)], "malinas", [76, 86, 94, 104], "shout", 76, k=1.0, wp=None, look="cam", bandage={"each": [True, None, True, None]}), cam=C("wide", "handheld"), top=[lab(960, 120, "protestas", w(109, "protestas"), 54, box=True)], name="d_protestas")
X(cut(109, "pagadas"), 1585, "hospital", bed13(560, 1010, 480, K12("enf", 0)) + bed13(1400, 1010, 480, K12("enf", 1), blanket=(90, 110, 120)) + [fig("monja", 960, 1000, 520, 88, "idle", route=[(960, 820), (970, 1010)], hz=585, look="cam")], top=[counter(960, 130, 0, 330, w(109, "trescientas"), w(109, "camas"), 100, suf=" camas", box=True)], cam=C("wide", "push"), name="d_camas")
X(L1(109), 1585, "hospital", [tbl(960, 1030, 560, .8), fig("medico", 960, 1000, 560, 90, "write", look=None), fig(K12("ar", 142), 520, 1020, 540, 50, "give", at=.4, look=40, wp=None), fig(K12("pa", 96), 1410, 1015, 540, 128, "offer", look=140, wp=None)], over=[lambda pen, t, D: [coin_stack(pen, 860 + i * 80, 788, int(2 + 5 * prog(t, .6 + i * .3, 2.2 + i * .3)), 1.5) for i in range(3)]], cam=C("full", "push"), name="d_pagadas")

# =================================================================== 110–119  vuelta a Mühlberg y más batallas
X(L1(110), ML, "elba@morning", [fig(K12("ar", 12), 560, 1010, 470, 300, "look_far", wp=None), Rider3("alba47", 1180, 1010, 480, 108, "stand", coat="bay", cloth=(150, 34, 36), look="cam", arm="down")], over=[fogbank(4, 22, 34, 470, 800)], cam=C("wide", "push"), top=[lab(960, 120, "Mühlberg, 1547", w(110, "Mühlberg"), 58, box=True)], name="m_volvamos")
X(L1(111), ML, "orilla@morning", [fig(K12("ar", 5 + i), x, g, h, 90, "idle", route=[(x, g), (x + (x - 960) * .3, g + 220)], hz=400, carry="wade", wp=None, dip=[(0, .42), (2.2, .0)], per=1.3, bandage=None) for i, (x, g, h) in enumerate(((620, 800, 330), (900, 820, 340), (1130, 806, 330)))], over=[waves(470, 40)], cam=C("wide", "handheld"), gags=[("sfx", 590.6, "splash:2", .5), ("sfx", 592.0, "splash:1", .4)], name="m_salen")
X(cut(112, "y fue suyo"), ML, "elba@morning", [fig("alba47", 900, 1020, 560, 80, "proud", look="cam", wp=None)] + grp("pa", [(420, 1000), (1430, 1000)], "elba", [72, 110], "idle", 98, k=.85), tags=[("El duque de Alba", "comandante en jefe imperial", wt(112, "duque"))], cam=C("full", "push"), name="m_alba")
X(L1(112), ML, "parch", over=[lambda pen, t, D: (pen.poly([(0, 470), (500, 440), (1100, 500), (W, 450), (W, 620), (1100, 670), (500, 610), (0, 640)], fill=(150, 176, 178), outline=OUT, w=4)), lambda pen, t, D: route([(700, 880), (760, 760), (860, 560), (1000, 360)], lo(w(112, "buscar")), lo(w(112, "río", dt=.1)), w=13)(pen, t, D), lab(960, 560, "Elba", a0(112, 3.0), 50, (60, 90, 110)), lab(700, 930, "imperiales", a0(112, 3.2), 46, RED_, box=True), lab(1300, 260, "sajones", a0(112, 3.4), 46, box=True), lab(1180, 620, "el vado", w(112, "paso"), 50, box=True)], name="m_plan")
X(cut(113, "fue en gran"), ML, "parch", over=[lambda pen, t, D: [pen.poly([(x - w_, y - 40), (x + w_, y - 40), (x + w_, y + 40), (x - w_, y + 40)], fill=c, outline=OUT, w=5) for x, y, w_, c in ((960, 320, 230, (206, 166, 60)), (960, 780, 200, RED_))], lab(960, 320, "sajones", Ab(0), 46), lab(960, 780, "caballería imperial", Ab(0), 38), lambda pen, t, D: route([(960, 720), (960, 400)], .3, 1.6, w=12)(pen, t, D), lambda pen, t, D: route([(460, 820), (400, 520), (520, 340), (700, 320)], lo(w(113, "flanco", dt=-.4)), lo(w(113, "tercios", dt=.4)), w=15)(pen, t, D), lab(520, 890, "tercios de Alba", w(113, "flanco"), 50, RED_, box=True)], name="m_flanco")
X(L1(113), ML, "llano@golden", rush("pa", 5, "llano", 420, 1200, 780, 1050, start=100, k=.95, spread=.4) + [Rider3("alba47", 1480, 900, 400, 96, "gallop", route=[(1420, 790), (1600, 1030)], hz=500, coat="bay", cloth=(150, 34, 36), arm="up", mouth="shout")], under=mass("ar", 12, 2, "llano", 260, 1500, 680, 740, 90, "idle", march="run", vel=40, k=.85), cam=C("wide", "handheld", "low"), gags=[("sfx", wt(113, "gran parte"), "crowd:2", .4), ("sfx", wt(113, "gran parte"), "synth:steps:4", .5)], name="m_victoria")
X(cut(114, "Vine"), ML, "llano@sunset", [Rider3("carlos47", 960, 1010, 430, 78, "stand", coat="black", cloth=(150, 34, 36), look="cam", wp="lance", couch=False)] + grp("pa", [(360, 1000), (1600, 1000)], "llano", [70, 110], "idle", 104, k=.95), tags=[("Carlos V", "emperador", wt(114, "Carlos"))], cam=C("full", "push"), name="m_carlos")
CU(L1(114), ML, "carlos47_c", "llano@sunset", 84, "idle", .86, wp=None, brow="focused", top=[cite([("«Vine, vi y venció Dios»", w(114, "Vine"))], 78, 880)], name="m_vine")
hostx(L1(115), "point", .85, 68, name="host_no_unica")
X(cut(116, "donde"), 1525, "llano_it@overcast", grp("piquero25", [(420, 1010), (760, 1030), (1100, 1010)], "llano_it", [40, 46, 52], "thrust", 0, k=.95, off={"each": [0, .4, .8]}) + [Rider3(K12("fr03", 6), 1400, 1000, 430, 220, "stand", coat="white", cloth=(44, 72, 150), rear_at=.6, rear_for=2.0)], stamps=[(["Pavía, 1525"], wt(116, "Pavía"), 960, 120, 64)], cam=C("wide", "handheld"), gags=[("sfx", 618.2, "swords:1", .4), ("sfx", 619.4, "crowd:1", .35)], name="m_pavia")
X(L1(116), 1525, "llano_it@overcast", [fig("francisco13", 960, 1025, 560, 88, "chained", look="cam", brow="sad"), fig(K12("piquero25", 3), 560, 1005, 500, 60, "guard", look=40), fig(K12("piquero25", 4), 1390, 1005, 500, 122, "guard", look=140)], tags=[("Francisco I", "rey de Francia, prisionero", wt(116, "rey"))], cam=C("full", "push"), name="m_rey")
X(L1(117), 1557, "llano_fl@morning", grp("ar", [(380, 1010), (700, 1030)], "llano_fl", [44, 50], "aim", 146, k=.95, fires={"each": [[w(117, "Quintín")], [w(117, "agosto")]]}) + [fig(K12("pa", 110), 1020, 1030, 500, 56, "thrust"), fig(K12("fr57", 40), 1420, 1000, 470, 222, "idle", fall_at=w(117, "agosto", dt=.1), fall_back=True), fig(K12("fr57", 41), 1620, 1030, 480, 216, "parry", wp="estoque")], stamps=[(["San Quintín, 1557"], wt(117, "Quintín"), 960, 120, 64)], cam=C("wide", "handheld"), gags=gun(wt(117, "Quintín"), wt(117, "agosto"), g=.3), name="m_quintin")
X(L1(118), 1568, "llano_fl@overcast", rush("mq", 3, "llano_fl", 420, 1000, 820, 1040, start=80, k=.95, spread=.3) + [fig(K12("hol", 6), 1420, 900, 380, 70, "idle", route=[(1380, 830), (1520, 1030)], hz=500, run=True, wp=None, eyes="wide", brow="fear")], stamps=[(["Jemmingen, 1568"], wt(118, "Jemmingen"), 960, 120, 64)], cam=C("wide", "handheld"), name="m_jemmingen")
X(L1(119), RC, "campo_alto", under=[squadron(960, 520, 15, 8, march=16)], top=[lab(400, 130, "organización", w(119, "organización"), 50, box=True), lab(960, 130, "armas combinadas", w(119, "armas"), 50, box=True), lab(1530, 130, "experiencia", w(119, "experiencia", dt=-.3), 50, box=True)], cam=C("wide", "push"), gags=[("sfx", 630.0, "drums:7", .35)], name="m_sistema")

# =================================================================== 120–128  Rocroi, el final y la herencia
hostx(L1(120), "refuse", .86, 88, at=.5, brow="sad", name="host_siempre")
X(cut(121, "un ejército"), 1643, "rocroi13@dawn", grp("es43", [(380, 1010), (700, 1030), (1020, 1035), (1340, 1030), (1640, 1010)], "rocroi13", [78, 84, 90, 96, 102], "idle", 0, k=.95, look="cam"), under=mass("es43", 15, 5, "rocroi13", 80, 1840, 600, 850, 90, "idle", k=.85), stamps=[(["Rocroi, 19-V-1643"], wt(121, "Rocroi"), 960, 120, 62)], cam=C("wide", "push"), name="x_rocroi")
X(L1(121), 1643, "rocroi13@overcast", [Rider3("enghien13", 960, 900, 400, 90, "gallop", route=[(930, 780), (1000, 1030)], hz=500, coat="white", cloth=(60, 80, 140), wp="estoque", arm="up", mouth="shout")] + rush("fr43", 5, "rocroi13", 380, 1560, 760, 1040, start=0, k=.95, spread=.4), under=mass("fr43", 14, 2, "rocroi13", 160, 1760, 660, 730, 90, "idle", march="run", vel=40, k=.85), cam=C("wide", "handheld", "low"), gags=[("sfx", wt(121, "francés"), "crowd:2", .45), ("sfx", wt(121, "francés"), "synth:steps:3.5", .5)], name="x_franceses")
X(cut(122, "pero"), 1643, "rocroi13@overcast", grp("es43", [(420, 1010), (700, 1035), (980, 1040), (1260, 1035), (1520, 1010)], "rocroi13", [64, 76, 90, 104, 116], "guard", 8, k=.95, ang=12, look="cam", bandage={"each": [None, True, None, None, True]}, wp="pike"), under=mass("es43", 11, 3, "rocroi13", 320, 1600, 680, 820, 90, "idle", k=.9, wp="pike"), over=[smoke([(260, 620, 100), (1660, 620, 110)], 130)], cam=C("wide", "push"), gags=[("sfx", 648.0, "cannon:2", .35)], name="x_aguantan")
X(L1(122), 1643, "rocroi13@sunset", [fig(K12("es43", 12), 640, 1020, 490, 72, "hurt", wp="pike", broken=True, look="cam"), fig(K12("es43", 13), 1000, 1035, 500, 90, "kneel", wp=None), fig(K12("es43", 14), 1360, 1015, 490, 110, "mourn", wp=None)] + [fig(K12("es43", 16 + i), x, g, 380, p, "idle", fall_at=-5, fall_back=True) for i, (x, g, p) in enumerate(((380, 880, 20), (1600, 890, 150)))], top=[lab(960, 120, "se rompe el mito", w(122, "rompió"), 58, box=True)], cam=C("wide", "push"), name="x_mito")
X(L1(123), 1695, "llano@overcast", grp("bay", [(480, 1010), (960, 1030), (1440, 1010)], "llano", [78, 90, 102], "idle", 0, k=.95, look="cam"), cam=C("full", "push"), name="x_cambian")
X(cut(124, "y a finales"), 1695, "llano@overcast", grp("bay", [(330, 1015), (650, 1035), (970, 1035), (1290, 1015)], "llano", [56, 60, 64, 68], "aim", 4, k=.95, fires={"each": [[w(124, "armas", dt=i * .07)] for i in range(4)]}, reload=False), under=mass("bay", 12, 2, "llano", 80, 1600, 700, 800, 62, "idle", k=.85), cam=C("wide", "handheld"), gags=gun(*[wt(124, "armas") + i * .07 for i in range(4)], g=.3), name="x_fuego")
X(L1(124), 1695, "parch", cam=C("wide", "push"), top=[bayonet_gfx((w(124, "bayoneta", dt=-.4), w(124, "bayoneta", dt=.4))), lab(960, 250, "la bayoneta sustituye a la pica", w(124, "bayoneta"), 58), lambda pen, t, D: (pole(300, 950, 1620, 950)(pen, t, D), cross_out(pen, 960, 950, 70, prog(t, lo(w(124, "sustituir")), lo(w(124, "pica")))))], gags=[("sfx", wt(124, "bayoneta") + .4, "file:click", .5)], name="x_bayoneta")
X(L1(125), 1706, "alto@morning", grp("reg", [(330, 1015), (640, 1030), (950, 1035), (1260, 1030), (1570, 1015)], "alto", 90, "idle", 0, k=.98, look="cam", seed=.2), under=mass("reg", 14, 4, "alto", 120, 1800, 710, 850, 90, "idle", k=.95), top=[lab(960, 120, "regimientos", w(125, "regimientos"), 62, box=True)], cam=C("wide", "push"), name="x_regimientos")
X(L1(126), [NOW, RC], "parch", [fig(K12("pa", 120), 620, 900, 600, 78, "idle", look="cam"), fig(K12("hoy", 2), 1300, 900, 600, 102, "salute", look="cam", t_in=w(126, "huella", dt=-.3))], key="paper", cam=C("wide", "push"), name="x_huella")
X(L1(127), NOW, "base@morning", grp("hoy", [(360, 1015), (670, 1030), (980, 1035), (1290, 1030), (1590, 1015)], "base", [80, 85, 90, 95, 100], "salute", 4, k=.95, look="cam", at=.4), under=mass("hoy", 13, 4, "base", 160, 1760, 690, 850, 90, "idle", k=.85), cam=C("wide", "push"), name="x_herederas")
X(cut(128, "celebró"), NOW, "base@noon", [Prop3(1290, 985, 420, lambda rig, t: tank13(rig, t, 128)), fig("coronel", 560, 1025, 520, 72, "idle", look="cam")], top=[lab(960, 120, "Regimiento Acorazado «Córdoba» n.º 10", w(128, "Regimiento"), 50, box=True)], cam=C("wide", "push"), name="x_cordoba")
X(L1(128), [NOW, 1566, RC], "base@golden", [fig("coronel", 560, 1025, 530, 74, "salute", look="cam", at=.2), fig(K12("pa", 121), 1340, 1025, 540, 104, "idle", wp=ESFLAG, look="cam", t_in=w(128, "Tercio de", dt=-.3))], top=[lab(960, 120, "1566 → 2016 · 450 años", w(128, "cuatrocientos"), 58, box=True), lab(1340, 930, "Tercio de Figueroa", w(128, "Figueroa", dt=-.3), 48, box=True)], cam=C("full", "push"), name="x_figueroa")

# =================================================================== 129–137  cierre
hostx(cut(129, "recuerda"), "talk", .80, 82, name="host_proxima")
X(L1(129), RC, "llano@golden", [fig(K12("pa", 122), 700, 1030, 560, 76, "idle", look="cam"), fig(K12("mq", 90), 1240, 1030, 560, 104, "idle", look="cam")], over=[crossed(970, 560, 90, w(129, "no estaba"))], cam=C("full", "push"), name="z_arma")
X(cut(130, "un sargento"), RC, "pueblo@golden", [fig("capitan", 960, 1015, 530, 84, "talk", look="cam"), fig("tambor", 1380, 1005, 480, 110, "drum"), fig("mozo", 520, 1010, 490, 46, "idle", look=40)], cam=C("full", "push"), name="z_capitan")
X(cut(130, "unos camaradas"), RC, "despacho", [tbl(960, 1030, 600, 1.0), fig("smayor_c", 960, 1000, 600, 88, "write", look=None)], top=[lab(1380, 330, "34 × 35", w(130, "calcular"), 60, box=True)], cam=C("full", "push"), name="z_sargento")
X(cut(130, "unos tiradores"), RC, "campamento13@sunset", [fig(K12("ar", 40), 640, 1015, 500, 62, "eat", seat=.29, wp=None), fig(K12("ps", 41), 960, 1035, 500, 88, "eat", seat=.29, wp=None), fig(K12("pa", 42), 1280, 1015, 500, 114, "eat", seat=.29, wp=None)], over=[fire([(800, 1060, 46)])], cam=C("full", "push"), name="z_camaradas")
X(L1(130), RC, "llano@noon", grp("ar", [(480, 1030), (900, 1045), (1320, 1030)], "llano", [78, 90, 102], "aim", 150, k=.95, fires={"each": [[w(130, "bosque")], [w(130, "bosque", dt=.1)], [w(130, "bosque", dt=.2)]]}), under=mass("pa", 16, 4, "llano", 120, 1800, 650, 820, 90, "idle", k=.9), cam=C("wide", "push"), gags=gun(wt(130, "bosque"), g=.28), name="z_tiradores")
X(L1(131), RC, "campo_alto", under=[squadron(960, 540, 17, 9, march=20)], top=[bt(["un solo cuerpo"], w(131, "un solo", dt=-.1), 84, 985)], cam=C("wide", "pull"), gags=[("sfx", 704.8, "drums:4.6", .45)], name="z_cuerpo")
hostx(cut(132, "camarada"), "talk", .82, 88, name="host_pregunto")
X(L1(132), NOW, "parch", top=[lab(960, 330, "«camarada»", w(132, "camarada"), 84), lab(960, 530, "«disparar con pólvora del rey»", w(132, "disparar"), 72), lab(960, 730, "«a cajas destempladas»", w(132, "a cajas"), 78, RED_)], name="z_expresiones")
hostx(L1(133), "think", .95, 74, name="host_otra")
X(L1(134), NOW, "parch", top=lambda pen, t, D: [comment(pen, 960, 360 + k * 180, prog(t, .05 + k * .25, .3 + k * .25), k) for k in range(3)], name="z_comentarios")
X(L1(135), NOW, "estudio13", [fig("host", 760, 1030, 600, 80, "thumbs", look="cam"), fig("amiga", 1270, 1035, 570, 106, "thumbs", look="cam")], over=[heart(1010, 560, 80, w(135, "me gusta"))], cam=C("full", "push"), key="interior", name="z_gusta")
X(cut(136, "aquí tienes"), RC, "llano@sunset", [fig(K12("pa", 124 + j), 560 - j * 150, 1015 - j * 16, 480, 42, "guard", ang=2 + j * 4, seed=.2) for j in (2, 1, 0)], under=mass("pa", 12, 3, "llano", 700, 1860, 640, 760, 60, "idle", k=.85), top=[lab(960, 120, "la pica", w(136, "la pica"), 64, box=True)], cam=C("wide", "push"), name="z_pica")
hostx(L1(136), "point", .78, 58, name="host_video")
X(TOTAL_VO + 1.6, RC, "campo_alto", under=[squadron(960, 600, 17, 9)], top=[bt(["LOS TERCIOS"], w(137, "Los Tercios"), 110, 170)], cam=C("wide", "pull"), name="fin")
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
    sheet.save(os.path.join(HERE, "qc", f"ep13_{part}.jpg"), quality=86)


def mux():
    import audio13
    lst = os.path.join(BUILD, "segs_all.txt")
    with open(lst, "w") as f:
        for s in SC: f.write(f"file '{s['id']}.mp4'\n")
    wav = os.path.join(BUILD, "mix_all.wav"); audio13.build(wav, SC, TOTAL)
    out = os.path.join(EP, "11_EXPORT", "EP013_tercio_por_dentro_v01.mp4"); tmp = out + ".tmp.mp4"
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
