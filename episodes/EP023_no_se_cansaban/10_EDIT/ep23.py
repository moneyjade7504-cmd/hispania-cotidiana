# -*- coding: utf-8 -*-
"""EP023 «No se cansaban» — shot table, QC stills, render and mux (v5 system: 1525 wardrobe + armour (ren), warhorses and
riders (horse), gunpowder acts (actions3: arquebus cycle, pikes, sappers, cannon), Pavía/Mirabello/Madrid/Bidasoa plates
(world25), real-geography maps (geomap), chapter cards and name tags).
    python ep23.py list
    python ep23.py stills P0 | all            -> qc/ep9_<part>.jpg (3 frames per shot)
    python ep23.py render [--jobs N] [--part P0] [--force]
    python ep23.py mux                        -> 11_EXPORT/EP023_no_se_cansaban_v01.mp4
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


# =================================================================== v23 DSL additions (spliced after dsl22 by build23.py)
import cast23, world23, gym23
from cast23 import K12
from gym23 import pira23, carro23, columna23, lapida23, olla23
world12.IND.update({"estudio23": None, "sala23": None})
def hostx(end, act="talk", size=.80, psi=84, bg="estudio23", **k): return CU(end, 2026, "host", bg, psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))
OPEN.update({"salas23": (), "puerto23": (), "norte23": ("hierba",), "pantano23": ("hierba",), "gergovia23": ("hierba",), "ladera23": ("hierba",), "fuerte23": (), "danubio23": (), "rin23": (), "lamb23": (), "obra23": ()})
BB.update({"mun23": (-13.725, 28.0, 44.725, 53.0), "gerg23": (-.823, 44.4, 8.423, 48.0), "afr23": (0.0, 32.606, 14.0, 38.994), "lim23": (-1.756, 43.0, 27.756, 54.0), "cim23": (-22.674, 36.0, 34.674, 58.0)})
HA = ("Historia Augusta, «Vida de Adriano»", "10"); TAC = lambda c: ("Tácito, «Anales»", c); MARI = ("Plutarco, «Vida de Mario»", "13"); INS = ("Inscripción de Lambaesis", "CIL VIII 18042"); GAL = lambda c: ("Julio César, «La guerra de las Galias»", c)
VERDE = (50, 120, 70); TRIGO, CEBADA = dict(grano=(236, 200, 120), grano2=(252, 230, 166)), dict(grano=(150, 124, 92), grano2=(186, 160, 120))
MIM = dict(sh="mimbre", wp="madera")
def palos23(pairs, bg="campus", start=0, act="palo", **k):
    """recruits of the year 70 at their posts: [(x of the post, g, k, side)]"""
    out = []
    for i, (x, g, q, sd) in enumerate(pairs):
        h = H12(bg, g, q); who = (k.get("who") or {}).get(i, K12("tir", start + i)); kk = {a: b for a, b in k.items() if a != "who"}; out += [Prop3(x, g - 8, h, lambda rig, t: post15(rig, t)), Fig(who, x + sd * h * .50, g + 10, h, 138 if sd > 0 else 42, act, **dict(dict(off=i * .31, per=.95 * (1 + .05 * (i % 3)), look=104 if sd > 0 else 76, **MIM), **kk))]
    return out
def muralla23(xs, kind, act="rguard", start=0, h=350, psi=None, cy=412, **kw):
    """defenders behind the palisade of the camp of Gergovia, seen from the attackers' side"""
    return [Clip(K12(kind, start + i) if kind in cast12.KERA else kind, x, cy + .52 * h, h, 78 + 24 * i / max(1, len(xs) - 1) if psi is None else psi, act, cy, look="cam", seed=.23 * i % 1, **{a: _deal(b, i) for a, b in kw.items()}) for i, x in enumerate(xs)]
def espada23(x, y, e, kind="madera", at=-9, ang=0.0, a2=None):
    """paper swords: the wooden one of the recruits (thick) or the steel gladius"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .4))
        if u < .03: return
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); P = lambda L: [(x + (a * c - b * s) * e * u, y + (a * s + b * c) * e * u) for a, b in L]; mad = kind == "madera"
        pen.poly(P([(-10, -2.4), (30, -2.4 if not mad else -3.4), (36, 0), (30, 2.4 if not mad else 3.4), (-10, 2.4)] if not mad else [(-10, -3.4), (30, -3.6), (37, 0), (30, 3.6), (-10, 3.4)]), fill=(186, 138, 88) if mad else (196, 202, 212), outline=OUT, w=6); pen.line(P([(-8, 0), (31, 0)]), (146, 102, 62) if mad else (236, 240, 246), 4); mad and [pen.line(P([(-6 + i * 7, -1.8 + i % 2), (-1 + i * 7, -1.6 + i % 2)]), (146, 102, 62), 3) for i in range(5)]
        g_ = (150, 104, 64) if mad else (206, 170, 110); pen.poly(P([(-12.5, -5.5), (-10, -5.5), (-10, 5.5), (-12.5, 5.5)]), fill=g_, outline=OUT, w=6); pen.poly(P([(-22, -1.6), (-12.5, -1.6), (-12.5, 1.6), (-22, 1.6)]), fill=mix(g_, (255, 255, 255), .2), outline=OUT, w=6); q = P([(-24, 0)])[0]; pen.ellipse(q[0], q[1], 3.0 * e * u, 3.0 * e * u, fill=g_, outline=OUT, w=6)
    return f
def balanza23(at, cae, y=300):
    """the scale: the wooden sword outweighs the real one"""
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .4)); v = ease_io(prog(t, lo(cae), lo(cae) + .7)); w_ = .03 * math.sin(t * 5) * math.exp(-max(0, t - lo(cae) - .7) * 2); a = (.20 * v + w_) * -1
        if u < .05: return
        cx = 960; pen.line([(cx, y - 40), (cx, 900)], OUT, 30); pen.line([(cx, y - 40), (cx, 900)], (176, 126, 76), 18); pen.poly([(cx - 150, 930), (cx - 100, 880), (cx + 100, 880), (cx + 150, 930)], fill=(150, 104, 64), outline=OUT, w=7); L = (cx - 520 * math.cos(a), y - 520 * math.sin(a)); R = (cx + 520 * math.cos(a), y + 520 * math.sin(a)); pen.line([L, R], OUT, 32); pen.line([L, R], (196, 150, 90), 20); pen.ellipse(cx, y, 26, 26, fill=(222, 180, 84), outline=OUT, w=6)
        for (px, py), k in ((L, "madera"), (R, "acero")):
            for q in (-190, 190): pen.line([(px, py), (px + q, py + 300)], OUT, 5)
            pen.poly([(px - 220, py + 300), (px + 220, py + 300), (px + 150, py + 356), (px - 150, py + 356)], fill=(206, 160, 90), outline=OUT, w=7); espada23(px - 40, py + 268, 9.4 if k == "madera" else 8.6, k)(pen, t, D)
        for (px, py), s in ((L, "madera"), (R, "acero")): pen.text((px, py + 420), s, F("BOOKOSB.TTF", 56), fill=PAPER, stroke=6, stroke_fill=(246, 234, 204))
    return f
ICO_ = {}
def ico23(kind, x, y, s, at, txt=None, size=50, col=None):
    """the ration and other small drawings: trigo, cebada, pan, galleta, gachas, tocino, queso, posca, medicina, mula, leon, taza, cama, corre, espada, escudo"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .4)) * s
        if u < .06 * s: return
        P = lambda L: [(x + a * u, y + b * u) for a, b in L]; pl = lambda L, c, w=6: pen.poly(P(L), fill=c, outline=OUT, w=w); ln = lambda L, c, w: pen.line(P(L), c, w); el = lambda a, b, r, q, c, w=5: pen.ellipse(x + a * u, y + b * u, r * u, q * u, fill=c, outline=OUT, w=w)
        if kind in ("trigo", "cebada"):
            c = (226, 180, 80) if kind == "trigo" else (178, 150, 104)
            for j, q in enumerate((-.34, 0, .34)):
                ln([(q * .4, .95), (q, -.1)], OUT, 13); ln([(q * .4, .95), (q, -.1)], c, 7)
                for i in range(6): [el(q + sd * .085, -.12 - i * .13, .07, .085, c, 3) for sd in (-1, 1)]; kind == "cebada" and [ln([(q + sd * .1, -.12 - i * .13), (q + sd * .30, -.62 - i * .13)], (130, 104, 66), 3) for sd in (-1, 1)]
                el(q, -.90, .06, .09, c, 3)
        elif kind == "pan": el(0, 0, .85, .62, (206, 146, 78), 7); [ln([(-.62 * math.cos(a), -.46 * math.sin(a)), (.62 * math.cos(a), .46 * math.sin(a))], (150, 96, 50), 9) for a in (0, math.pi / 4, math.pi / 2, 3 * math.pi / 4)]
        elif kind == "galleta": [(pl([(-.7 + d, -.36 + e), (.5 + d, -.42 + e), (.62 + d, .30 + e), (-.62 + d, .38 + e)], (222, 178, 112)), [el(-.42 + .24 * i + d, -.16 + .22 * j + e, .03, .03, (130, 90, 56), 2) for i in range(4) for j in range(3)]) for d, e in ((.14, -.24), (-.06, .10))]
        elif kind == "gachas": pl([(-.8, -.1), (.8, -.1), (.5, .6), (-.5, .6)], (166, 104, 66)); el(0, -.1, .80, .22, (238, 208, 140), 7); [ln([(q + .05 * math.sin(t * 3 + j), -.4 - .12 * j) for j in range(4)], (190, 176, 150), 7) for q in (-.3, 0, .3)]
        elif kind == "tocino": pl([(-.85, -.2), (.7, -.42), (.9, .2), (-.7, .45)], (222, 130, 112), 7); pl([(-.85, -.2), (.7, -.42), (.75, -.24), (-.82, -.02)], (248, 230, 210), 4); ln([(-.7, .2), (.8, -.02)], (248, 226, 206), 14)
        elif kind == "queso": pl([(-.8, .35), (-.8, -.05), (.2, -.45), (.85, -.05), (.85, .35)], (240, 206, 110), 7); pl([(-.8, -.05), (.2, -.45), (.85, -.05)], (250, 226, 150), 5); [el(a, b, r, r * .8, (214, 170, 80), 4) for a, b, r in ((-.4, .15, .09), (.1, .2, .12), (.55, .1, .08))]
        elif kind == "posca": pl([(-.42, -.6), (.42, -.6), (.34, .75), (-.34, .75)], (176, 112, 72), 7); el(0, -.6, .42, .13, (200, 116, 116), 6); ln([(.40, -.3), (.72, -.15), (.68, .3), (.36, .4)], OUT, 20); ln([(.40, -.3), (.72, -.15), (.68, .3), (.36, .4)], (176, 112, 72), 11)
        elif kind == "medicina": pl([(-.22, -.8), (.22, -.8), (.22, -.45), (.46, -.2), (.46, .8), (-.46, .8), (-.46, -.2), (-.22, -.45)], (120, 170, 150), 7); pl([(-.26, -.98), (.26, -.98), (.26, -.78), (-.26, -.78)], (150, 106, 66), 5); pl([(-.36, .1), (.36, .1), (.36, .55), (-.36, .55)], (246, 236, 206), 4); ln([(-.2, .32), (.2, .32)], (150, 34, 32), 8)
        elif kind == "corre": el(.16, -.78, .15, .16, (226, 180, 140)); ln([(.08, -.6), (-.08, -.05)], OUT, .26 * u); ln([(.08, -.6), (-.08, -.05)], (176, 44, 40), .20 * u); [ln(L, OUT, .125 * u) for L in ([(.05, -.5), (.38, -.34), (.56, -.55)], [(.05, -.5), (-.34, -.42), (-.46, -.12)], [(-.08, -.05), (.32, .16), (.20, .62), (.40, .66)], [(-.08, -.05), (-.34, .36), (-.80, .34)])]; [ln(L, (226, 180, 140), .078 * u) for L in ([(.05, -.5), (.38, -.34), (.56, -.55)], [(.05, -.5), (-.34, -.42), (-.46, -.12)], [(-.08, -.05), (.32, .16), (.20, .62), (.40, .66)], [(-.08, -.05), (-.34, .36), (-.80, .34)])]
        elif kind == "limpia": espada23(x - .1 * u, y + .1 * u, u / 44, "acero", -9, -38)(pen, t, D); pl([(.05, -.1), (.5, -.2), (.62, .2), (.15, .35)], (226, 212, 182)); [ln([(a, b - .13), (a, b + .13)], (222, 176, 70), 7) or ln([(a - .13, b), (a + .13, b)], (222, 176, 70), 7) for a, b in ((.7, -.6), (-.6, -.45))]
        elif kind == "cama": pl([(-.9, .2), (.9, .2), (.9, .42), (-.9, .42)], (150, 104, 64)); pl([(-.35, .2), (-.3, -.10), (.85, -.02), (.9, .2)], (150, 60, 54)); el(-.62, -.02, .19, .18, (226, 180, 140)); pen.text((x + .15 * u, y - .55 * u), "z z", F("BOOKOSB.TTF", max(8, int(.5 * u))), fill=PAPER)
        elif kind == "cruce": [espada23(x, y, u / 40, "madera", -9, a)(pen, t, D) for a in (-45, -135)]
        elif kind == "mula":
            c = (150, 122, 96); [pl([(a, .1), (a + .16, .1), (a + .12, .92), (a + .02, .92)], c, 5) for a in (-.62, -.38, .20, .42)]; pl([(-.78, -.30), (-.5, -.42), (.3, -.40), (.58, -.95), (.62, -1.36), (.74, -.98), (.84, -1.34), (.90, -.92), (1.22, -.52), (1.12, -.38), (.82, -.52), (.62, .02), (.5, .26), (-.6, .26), (-.84, .02)], c, 7); el(.86, -.74, .035, .045, (30, 24, 22), 2); ln([(-.80, -.2), (-.98, .1), (-.92, .5)], OUT, 12); [pl([(a, -.56), (a + .5, -.56), (a + .54, .12), (a - .04, .12)], (200, 164, 110), 6) for a in (-.52, -.02)]; ln([(-.52, -.2), (.5, -.2)], (130, 92, 58), 8)
        elif kind == "leon":
            c = (222, 172, 92); [pl([(a, .1), (a + .18, .1), (a + .16, .9), (a - .04, .9)], c, 5) for a in (-.66, -.40, .18, .44)]; pl([(-.8, -.28), (-.3, -.36), (.4, -.40), (.6, .1), (.5, .30), (-.6, .28), (-.86, .0)], c, 7); ln([(-.8, -.2), (-1.1, -.5), (-1.02, -.86)], OUT, 14); ln([(-.8, -.2), (-1.1, -.5), (-1.02, -.86)], c, 8); el(-1.02, -.9, .12, .14, (130, 76, 40)); pen.poly([(x + (.66 + (.52 + .09 * (i % 2)) * math.cos(i * math.pi / 11)) * u, y + (-.52 + (.52 + .09 * (i % 2)) * math.sin(i * math.pi / 11)) * u) for i in range(22)], fill=(150, 86, 44), outline=OUT, w=7); el(.70, -.52, .32, .34, c, 6); [el(a, -.60, .035, .045, (30, 24, 22), 2) for a in (.58, .82)]; pl([(.63, -.46), (.77, -.46), (.70, -.38)], (90, 50, 36), 3); ln([(.58, -.30), (.70, -.26), (.82, -.30)], OUT, 6)
        if txt: pen.text((x, y + s * 1.32), txt, F("BOOKOSB.TTF", max(8, int(size * u / s))), fill=col or PAPER, stroke=6, stroke_fill=(246, 234, 204))
    return f
DIAS = (("corre", "correr"), ("limpia", "limpiar"), ("cama", "descansar"), ("cruce", "combatir"), ("corre", "correr"))
def semana23(n, at=None, y=150, big=False, foco=()):
    """Scipio's programme: five boxes; the first n are filled in, the n-th pops at `at`"""
    def f(pen, t, D):
        W_, H_, dx = (262, 330, 290) if big else (146, 156, 164); x0 = 960 - 2 * dx
        for i, (k, s) in enumerate(DIAS):
            X_ = x0 + i * dx; on = i < n - 1 or (i == n - 1 and (at is None or t >= lo(at))); hi = (i == n - 1 and not big) or any(i == j and t >= lo(a) for j, a in foco); j_ = 1 + (.12 * math.exp(-max(0, t - lo(at)) * 5) if i == n - 1 and on and at is not None else 0) + (.05 if hi and big else 0); a, b = W_ / 2 * j_, H_ / 2 * j_
            pen.poly([(X_ - a + 7, y - b + 9), (X_ + a + 7, y - b + 9), (X_ + a + 7, y + b + 9), (X_ - a + 7, y + b + 9)], fill=(90, 66, 46, 90), outline=None, w=0); pen.poly([(X_ - a, y - b), (X_ + a, y - b), (X_ + a, y + b), (X_ - a, y + b)], fill=(250, 240, 212) if on else (222, 208, 178), outline=RED_ if hi and on else OUT, w=9 if hi and on else 5); pen.text((X_, y - b + (34 if big else 22)), str(i + 1), F("BOOKOSB.TTF", 50 if big else 32), fill=RED_ if on else (170, 150, 120))
            if on: ico23(k, X_, y + (.03 if big else .10) * H_, W_ * .30, -9)(pen, t, D)
            if big and on: pen.text((X_, y + b + 48), s, F("BOOKOSB.TTF", 48), fill=PAPER)
    return f
def esfuerzo23(ats, y=790):
    """effort – light work – rest – effort: the line goes up and comes down"""
    V_ = (1.0, .45, .08, 1.0)
    def f(pen, t, D):
        pen.line([(260, y), (1680, y)], OUT, 8); P = [(260, y - 40)]
        for i, (v, a) in enumerate(zip(V_, ats)):
            u = ease_out(prog(t, lo(a), lo(a) + .45)); x = 420 + i * 350; h = 470 * v * u
            if u > .02: pen.poly([(x - 110, y), (x - 110, y - h), (x + 110, y - h), (x + 110, y)], fill=((196, 60, 50), (222, 170, 80), (110, 160, 110), (196, 60, 50))[i], outline=OUT, w=7); pen.text((x, y + 60), ("esfuerzo", "suave", "descanso", "esfuerzo")[i], F("BOOKOSB.TTF", 54), fill=PAPER); P.append((x, y - h - 30))
        len(P) > 1 and pen.line(P, (150, 34, 32), 9)
    return f
def muelle23(ats, y=560):
    """he squeezed them and let them go: a spring"""
    def f(pen, t, D):
        k = 0.0
        for i, a in enumerate(ats): k += (1 if i % 2 == 0 else -1) * ease_io(prog(t, lo(a), lo(a) + .45))
        L_ = 760 - 420 * k; x0 = 960 - L_ / 2; P = [(x0 + L_ * i / 120, y + 120 * math.sin(i * 2 * math.pi / 10)) for i in range(121)]; pen.line(P, OUT, 34); pen.line(P, mix((110, 160, 110), (196, 60, 50), k), 22)
        for sd, xx in ((-1, x0 - 30), (1, x0 + L_ + 30)): pen.poly([(xx - 26, y - 190), (xx + 26, y - 190), (xx + 26, y + 190), (xx - 26, y + 190)], fill=(150, 104, 64), outline=OUT, w=7)
    return f
def relevo23(at=None, sin=False, y=560, n=9, ene=True):
    """the turn: the tired front rank (red) steps back, fresh men (green) take the place; sin=True nobody comes"""
    def f(pen, t, D):
        a = 0.0 if at is None else lo(at); ph = max(0, t - a) / 1.9; k = int(ph); u = ease_io(min(1, (ph - k) * 1.8)) if ph > 0 and not sin else 0
        if ene: [mini22(pen, 960 + (i - (n - 1) / 2) * 130 + 4 * math.sin(t * 6 + i), y - 240 + 14 * math.sin(t * 7 + i * 2), 40, (84, 110, 70)) for i in range(n)]
        pen.line([(300, y - 100), (1620, y - 100)], (170, 140, 96), 6)
        for r_ in range(1 if sin else 3):
            for i in range(n):
                X_ = 960 + (i - (n - 1) / 2) * 130; q = (r_ - k) % 3 if not sin else 0; Y0, Y1 = y + q * 150, y + ((q - 1) % 3) * 150
                if q == 0 and not sin: X2, Y_ = X_ + 65 * math.sin(math.pi * u), lerp(Y0, Y1, u)
                else: X2, Y_ = X_, lerp(Y0, Y1, u) if not sin else Y0
                c = mix((70, 140, 80), (196, 50, 44), min(1, (ph - k))) if q == 0 and not sin else (mix((70, 140, 80), (120, 40, 40), min(1, max(0, t - a) / 3)) if sin else (mix((196, 50, 44), (222, 170, 80), min(1, ph - k)) if q == 2 and k > 0 else (70, 140, 80))); sink = 24 * min(1, max(0, t - a) / 3) if sin else 0; mini22(pen, X2 + 3 * math.sin(t * 8 + i), Y_ + sink, 42, c)
    return f
def muro23(x0, x1, y, h, a, b, n=7, seed=3, wf=1.0):
    """a wall of big uneven stones goes up course by course between two word times"""
    r = random.Random(seed); B = []
    for j in range(n):
        x = x0 - r.uniform(0, 60); hh = h / n
        while x < x1: w_ = r.uniform(70, 150) * wf; B.append((x, y - j * hh, w_, hh * r.uniform(.92, 1.06), r.uniform(.86, 1.10), [r.uniform(-7, 7) for _ in range(8)])); x += w_
    def f(pen, t, D):
        m = len(B) * prog(t, lo(a), lo(b))
        for i, (x, yy, w_, hh, c, J) in enumerate(B):
            if i > m: break
            u = min(1, (m - i) / 5); d = -60 * (1 - u); xa, xb = max(x, x0), min(x + w_, x1)
            if xb - xa < 16: continue
            pen.poly([(xa + J[0] * .4, yy + d), (xa + J[1], yy - hh * .5 + d), (xa + J[2] * .5 + 5, yy - hh + d + 2), ((xa + xb) / 2, yy - hh + J[3] * .5 + d), (xb - 5 + J[4] * .5, yy - hh + d + 2), (xb + J[5] * .4, yy - hh * .5 + d), (xb + J[6] * .3, yy + d)], fill=tuple(int(min(255, q * c)) for q in (200, 184, 154)), outline=OUT, w=5); pen.line([(xa + 14, yy - hh * .78 + d), (xa + 14 + (xb - xa) * .5, yy - hh * .80 + d)], tuple(int(min(255, q * c * 1.12)) for q in (200, 184, 154)), 5)
    return f
def encias23(x, y, s, at, dedo=None):
    """an old mouth, wide open: gums and no teeth; at `dedo` a finger touches them"""
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .4)) * s
        if u < .05 * s: return
        el = lambda a, b, r, q, c, w=7: pen.ellipse(x + a * u, y + b * u, r * u, q * u, fill=c, outline=OUT, w=w); el(0, .05, 1.36, 1.12, (206, 160, 120), 9); [pen.poly([(x + a * u, y + b * u) for a, b in L], fill=(214, 208, 198), outline=OUT, w=6) for L in ([(-1.0, -.62), (-.5, -.96), (0, -.84), (.5, -.96), (1.0, -.62), (.5, -.70), (0, -.66), (-.5, -.70)],)]; el(0, .08, 1.0, .70, (184, 96, 86), 9); el(0, .08, .88, .58, (92, 34, 36), 6); el(0, .42, .50, .22, (196, 96, 92), 5)
        pen.poly([(x + .84 * u * math.cos(a), y + (.06 - .52 * math.sin(a)) * u) for a in np_lin(.12, math.pi - .12, 24)] + [(x + .72 * u * math.cos(a), y + (.02 - .34 * math.sin(a)) * u) for a in np_lin(math.pi - .12, .12, 24)], fill=(226, 134, 126), outline=OUT, w=5); pen.poly([(x + .80 * u * math.cos(a), y + (.12 + .52 * math.sin(a)) * u) for a in np_lin(.16, math.pi - .16, 24)] + [(x + .70 * u * math.cos(a), y + (.10 + .38 * math.sin(a)) * u) for a in np_lin(math.pi - .16, .16, 24)], fill=(226, 134, 126), outline=OUT, w=5); [pen.line([(x + a * .78 * u, y + (.10 + .44 * math.sqrt(max(0, 1 - a * a * .9))) * u - 8), (x + a * .76 * u, y + (.10 + .44 * math.sqrt(max(0, 1 - a * a * .9))) * u + 8)], (190, 100, 96), 5) for a in (-.7, -.45, -.2, .05, .3, .55)]
        for sd in (-1, 1): pen.line([(x + sd * 1.20 * u, y - .55 * u), (x + sd * 1.08 * u, y + .1 * u), (x + sd * 1.18 * u, y + .7 * u)], (160, 116, 84), 7)
        if dedo is not None:
            v = ease_io(prog(t, lo(dedo), lo(dedo) + .7)); X_, Y_ = x + lerp(3.2, .62, v) * u, y + lerp(1.3, .50, v) * u + 5 * math.sin(t * 4); dx, dy = 2.4 * u, .95 * u; pen.line([(X_, Y_), (X_ + dx, Y_ + dy)], OUT, .40 * u); pen.line([(X_, Y_), (X_ + dx, Y_ + dy)], (236, 192, 154), .33 * u); pen.ellipse(X_, Y_, .165 * u, .165 * u, fill=(236, 192, 154), outline=None, w=0); pen.line([(X_ - .15 * u, Y_ - .06 * u), (X_ - .10 * u, Y_ - .13 * u)], (250, 226, 206), 10); pen.line([(X_ + .55 * u, Y_ + .08 * u), (X_ + .50 * u, Y_ + .32 * u)], (196, 146, 110), 5)
    return f
def arco23(x, y, r, a0_, a1_, at, dur=.5, col=RED_, w_=16):
    """the path of a blow"""
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at) + dur))
        if u < .03: return
        P = [(x + r * math.cos(math.radians(lerp(a0_, a1_, q * u))), y + r * math.sin(math.radians(lerp(a0_, a1_, q * u)))) for q in np_lin(0, 1, 30)]; pen.line(P, (250, 240, 214), w_ + 10); pen.line(P, col, w_); (a, b), (c, d) = P[-3], P[-1]; q = math.atan2(d - b, c - a); pen.poly([(c + 40 * math.cos(q), d + 40 * math.sin(q)), (c + 30 * math.cos(q + 2.2), d + 30 * math.sin(q + 2.2)), (c + 30 * math.cos(q - 2.2), d + 30 * math.sin(q - 2.2))], fill=col, outline=(250, 240, 214), w=4)
    return f
def flecha23(x0, y0, x1, y1, at, dur=.3, col=VERDE, w_=18):
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at) + dur))
        if u < .03: return
        x, y = lerp(x0, x1, u), lerp(y0, y1, u); q = math.atan2(y1 - y0, x1 - x0); pen.line([(x0, y0), (x, y)], (250, 240, 214), w_ + 10); pen.line([(x0, y0), (x, y)], col, w_); pen.poly([(x + 44 * math.cos(q), y + 44 * math.sin(q)), (x + 34 * math.cos(q + 2.2), y + 34 * math.sin(q + 2.2)), (x + 34 * math.cos(q - 2.2), y + 34 * math.sin(q - 2.2))], fill=col, outline=(250, 240, 214), w=4)
    return f
def blanco23(x, y, h, ats):
    """the man of straw as a target: face, sides, legs are ringed when named"""
    def f(pen, t, D):
        P = lambda a, b: (x + a * h, y - b * h); pen.poly([P(-.05, 0), P(-.05, .98), P(.05, .98), P(.05, 0)], fill=(160, 114, 72), outline=OUT, w=7); [pen.line([P(-.03, z), P(.035, z - .02)], (104, 72, 46), 6) for z in (.9, .72, .55, .3)]
        for (dx, z, rx, ry), a, s in zip(((0, .88, .14, .10), (0, .58, .20, .13), (0, .18, .16, .15)), ats, ("la cara", "los costados", "las piernas")):
            if t > lo(a): u = back_out(prog(t, lo(a), lo(a) + .3)); pen.ellipse(*P(dx, z), rx * h * u, ry * h * u, fill=(196, 60, 50, 60), outline=RED_, w=11); pen.text(P(.62, z), s, F("BOOKOSB.TTF", 66), fill=RED_, stroke=6, stroke_fill=(246, 234, 204))
    return f
def fila23(n, x0, y, dx, at, dur, col=(176, 44, 40), cada=1, fin=None, e=26):
    """rows of little soldiers fill up while the voice counts"""
    def f(pen, t, D):
        k = int(n * prog(t, lo(at), lo(at) + dur)); per = int(1500 / dx); [mini22(pen, x0 + (i % per) * dx, y + (i // per) * e * 3.2, e, col) for i in range(k)]
    return f


# =================================================================== EP023 «No se cansaban» — 1–131
S.clear(); YEARS.clear()
NOW, REC, TAR, JOS7, CN9, POL2, MAR, NUM2, GER, LAM, MOT = 2026, 70, 390, 75, -209, -150, -104, -134, -52, 128, 14
CA, SA, SL, PO_, NO_, PA_, GE, LD, FU, DN, RI, LB, OB = "campus", "sala23", "salas23", "puerto23", "norte23", "pantano23", "gergovia23", "ladera23", "fuerte23", "danubio23", "rin23", "lamb23", "obra23"
C8, CP, CN, FO, TA, CM, LL = "camp18", "campo20", "cnova20", "forjas20", "taller20", "camino22", "llanura18"
def tiro1(act="palo", k=1.15, bg="campus", x=760, g=1005, **kw): return palos23([(x, g, k, 1)], bg, who={0: "tiro"}, act=act, **kw)
# ------------------------------------------------------------------ 1–29 el palo
X(L1(1), REC, "campus@morning", tiro1(), cam=C("wide", "push"), gags=[("sfx", 0.2, "poste:2.6", .6)], name="a_golpea_un_palo")
X(L1(2), REC, "campus@morning", [pj("inst70", 960, 1035, CA, 86, "refuse", 1.10)], under=[mass("tir", 9, 1, CA, 300, 1620, 760, 766, 90, "idle", k=.98)], cam=C("full", "push"), gags=[("sfx", L0(2), "poste:.8", .4)], name="a_no_es_castigo")
CU(L1(3), REC, "tiro", "campus@morning", 86, "sudor", .86, sweat=True, gags=[("sfx", L0(3), "poste:1.4", .35)], name="a_no_se_ha_vuelto_loco")
X(L1(4), REC, "campus@morning", [Prop3(1100, 1000, H12(CA, 1000, 1.12), lambda rig, t: post15(rig, t)), pj("tiro", 760, 1010, CA, 82, "idle", 1.10, look=70, **MIM)], top=[cota(1300, 1301, 560, "", w(4, "altura", dt=9)), lab(1450, 420, "6 pies", w(4, "menos", dt=-.1), 70, box=True)], cam=C("full", "push"), gags=[snd(4, "clavado", "poste:.5", .55)], name="a_el_poste")
X(L1(5), REC, "campus@morning", [pj("tiro", 960, 1040, CA, 80, "muestra", 1.20, item="nada", sh="mimbre", wp=None)] if False else [pj("tiro", 960, 1040, CA, 78, "alza23", 1.10, wp="madera", sh=None)], cam=C("full", "push"), top=[lab(520, 200, "espada", w(5, "espada", dt=-.1), 78, box=True)], gags=[snd(5, "espada", "poste:.3", .4)], name="a_la_espada")
X(L1(6), REC, "campus@morning", [pj("tiro", 960, 1040, CA, 84, "rguard", 1.18, **MIM)], cam=C("full", "push"), top=[lab(1400, 200, "escudo", w(6, "escudo", dt=-.1), 78, box=True)], gags=[snd(6, "escudo", "poste:.3", .4)], name="a_el_escudo")
X(cut(7, "retrocede"), REC, "campus@day", tiro1(k=1.25), cam=C("full", "handheld"), gags=[("sfx", L0(7) + .1, "poste:.6", .6)], name="a_golpea")
X(cut(7, "vuelve"), REC, "campus@day", [Prop3(700, 990, H12(CA, 990, 1.15), lambda rig, t: post15(rig, t)), pj("tiro", 1120, 1015, CA, 104, "rguard", 1.12, brow="focused", **MIM)], cam=C("full", "handheld"), top=[lab(960, 130, "retrocede · se cubre", w(7, "retrocede", dt=-.1), 66, box=True)], name="a_se_cubre")
X(L1(7), REC, "campus@day", tiro1(k=1.3, x=700, per=.8), cam=C("full", "handheld"), gags=[snd(7, "golpear", "poste:.8", .65, dt=-.3)], name="a_vuelve_a_golpear")
X(L1(8), REC, "campus@dawn", palos23([(420, 1000, 1.05, 1), (960, 1010, 1.10, 1), (1500, 1000, 1.05, 1)], who={1: "tiro"}), cam=C("wide", "push"), top=[lab(960, 130, "por la mañana…", w(8, "mañana", dt=-.3), 66, box=True)], gags=[("sfx", L0(8), "poste:1.4", .5)], name="a_por_la_manana")
X(L1(9), REC, "campus@sunset", palos23([(420, 1000, 1.05, 1), (960, 1010, 1.10, 1), (1500, 1000, 1.05, 1)], who={1: "tiro_s"}), cam=C("wide", "push"), top=[lab(960, 130, "…y por la tarde", w(9, "tarde", dt=-.2), 66, box=True)], gags=[("sfx", L0(9), "poste:2", .5)], name="a_por_la_tarde")
X(L1(10), REC, "campus@sunset", [pj("tiro_s", 960, 1040, CA, 88, "jadea23", 1.22)], cam=C("full", "push"), gags=[snd(10, "arden", "fire:1", .3)], name="a_le_arden_los_brazos")
hostx(L1(11), "point", .92, 84, brow="raised", name="a_todavia_no_sabe")
X(L1(12), REC, "campus@sunset", [pj("inst70", 620, 1035, CA, 78, "proud", 1.12, mouth="smirk"), pj("tiro_s", 1220, 1035, CA, 98, "sudor", 1.10, look=96)], cam=C("full", "push"), top=[lab(960, 130, "trampa", w(12, "trampa", dt=-.1), 92, RED_, box=True)], gags=[snd(12, "trampa", "drums:1", .55)], name="a_trampa")
X(L1(13), REC, "parch", over=[balanza23(a0(13, -9), w(13, "doble", dt=-.4))], key="paper", cam=C("wide", None), top=[lab(960, 150, "× 2", w(13, "doble", dt=-.1), 130, RED_)], gags=[snd(13, "doble", "poste:.6", .6)], name="a_pesa_el_doble")
X(L1(14), REC, "campus@day", [pj("tiro_s", 960, 1040, CA, 86, "rguard", 1.22, brow="worried", mouth="grit", sweat=True, **MIM)], cam=C("full", "push"), top=[lab(1420, 220, "× 2", w(14, "escudo", dt=-.1), 120, RED_, box=True)], gags=[snd(14, "escudo", "poste:.5", .5)], name="a_y_el_escudo")
X(cut(15, "le van"), REC, "campus@golden", [pj("inst70", 560, 1030, CA, 72, "give", 1.12, look=80), pj("tiro", 1080, 1035, CA, 104, "manos", 1.10, look=100), cosa(lambda rig, t: gym20.armero20(rig, t), 1560, 990, CA, 1.0)], cam=C("full", "push"), name="a_las_armas_autenticas")
X(L1(15), REC, "campus@golden", [pj("tiro_a", 960, 1040, CA, 84, "alza23", 1.08, wp="gladius", sh=None, mouth="smile", brow="raised")], over=[brillos(200, 620, 40)], cam=C("full", "push"), top=[lab(960, 130, "¡qué ligeras!", w(15, "ligeras", dt=-.4), 76, VERDE, box=True)], gags=[snd(15, "ligeras", "file:ting", .4)], name="a_parecen_ligeras")
X(L1(16), REC, "campus@golden", [pj("tiro_a", 960, 1035, CA, 88, "proud", 1.10, wp=None)], under=[mass("leg70", 12, 2, CA, 220, 1700, 700, 780, 90, "idle", k=1.0)], cam=C("wide", "push"), gags=[("sfx", L0(16), "march:2", .5)], name="a_asi_fabricaba_roma")
X(cut(17, "escribió"), 67, "galilea22@day", [f for i, (x0, x1) in enumerate(((520, 830), (1130, 1440))) for f in (pj("josefo_p" if i == 0 else K12("ju67", 2), x0, 1030, "galilea22", 52, "slash", 1.06, wp="spatha", look=70), pj(K12("leg70", i), x1, 1030, "galilea22", 128, "rguard", 1.06, wp="gladius", sh="s70", look=110))], over=[polvo([(700, 1010, 110), (1300, 1010, 110)])], cam=C("full", "handheld"), gags=[("sfx", L0(17) + .6, "swords:2.4", .55)], name="a_habia_luchado")
X(L1(17), JOS7, "scrib", [tbl(960, 1035, 600, .95), fc("josefo", 960, 1005, 590, 88, "write", brow="raised")], cam=C("full", "push"), key="interior", gags=[snd(17, "frase", "file:ting", .3)], name="a_una_frase_asombrosa")
X(L1(18), JOS7, "parch", over=[cite([("«…ni el trabajo", a0(18, .5)), ("los cansa»", w(18, "podía", dt=-.1))], 104, 470)], key="paper", cam=C("wide", "push"), top=[src(*JOS("3, 5"), w(18, "podía", dt=0))], gags=[snd(18, "cansancio", "drums:1.2", .5)], name="a_no_podia_con_ellos")
X(L1(19), JOS7, "scrib", [pj("josefo", 960, 1035, "scrib", 86, "talk", 1.06)] if False else [fc("josefo", 960, 1040, 640, 86, "proud")], cam=C("full", "push"), key="interior", tags=[("Flavio Josefo", "«La guerra de los judíos»", wt(19, "Flavio") - .1)], name="a_flavio_josefo")
X(cut(20, "fue capturado"), 67, "galilea22@day", [pj("josefo_p", 960, 1035, "galilea22", 84, "exige", 1.10, mouth="shout")], under=[mass("ju67", 11, 1, "galilea22", 220, 1700, 740, 746, 90, "guard", k=.92)], cam=C("full", "push"), top=[lab(960, 125, "67 d. C.", w(20, "siglo", dt=-.1), 76, box=True)], gags=[snd(20, "combatió", "swords:1.2", .45)], name="a_combatio")
X(cut(20, "y acabó"), 67, "galilea22@overcast", [pj(K12("leg70", 1), 620, 1025, "galilea22", 78, "guard", 1.06, wp="pilum"), pj("josefo_p", 960, 1035, "galilea22", 90, "chained", 1.06, brow="sad"), pj(K12("leg70", 3), 1300, 1025, "galilea22", 102, "guard", 1.06, wp="pilum")], cam=C("full", "push"), gags=[snd(20, "capturado", "poste:.5", .5)], name="a_capturado")
X(L1(20), JOS7, "foro19@golden", [pj("josefo", 960, 1035, "foro19", 86, "idle", 1.40)], under=[mass("civ", 10, 2, "foro19", 200, 1720, 780, 850, 90, "idle", k=.95)], cam=C("full", "push"), gags=[snd(20, "romanos", "crowd:1.4", .3)], name="a_entre_romanos")
X(L1(21), REC, "parch", acts=[fc("josefo_p", 520, 960, 660, 78, "guard", wp="spatha"), fc("josefo", 1400, 960, 660, 102, "write" if False else "idle")], over=[lambda pen, t, D: pen.line([(960, 180), (960, 960)], (170, 140, 96), 8), lab(520, 190, "desde fuera", a0(21, .15), 66), lab(1400, 190, "desde dentro", w(21, "dos", dt=-.1), 66)], key="paper", cam=C("wide", None), gags=[snd(21, "dos", "file:pop", .3)], name="a_desde_los_dos_lados")
X(cut(22, "no habló"), JOS7, "scrib", [tbl(960, 1035, 600, .95), fc("josefo", 960, 1005, 590, 86, "think")], cam=C("full", "push"), key="interior", name="a_por_que_ganaban")
X(L1(22), NOW, "parch", over=[lab(960, 480, "suerte", a0(22, -9), 170), crossed(960, 480, 230, w(22, "suerte", dt=0))], key="paper", cam=C("wide", "push"), gags=[snd(22, "suerte", "poste:.5", .5)], name="a_no_suerte")
X(L1(23), REC, "campus@day", palos23([(330, 985, 1.0, 1), (760, 1005, 1.05, 1), (1190, 1005, 1.05, 1), (1620, 985, 1.0, 1)], start=2), cam=C("wide", "push"), top=[lab(960, 130, "entrenamiento", w(23, "entrenamiento", dt=-.1), 92, VERDE, box=True)], gags=[("sfx", L0(23), "poste:1.6", .55)], name="a_entrenamiento")
hostx(L1(24), "offer", .86, 84, mouth="smile", name="a_hoy_vamos_a_ver")
X(cut(25, "por una marcha"), CN9, "campo20@day", rush("h200", 4, CP, 480, 1440, 820, 1040, k=1.2, wp=None, sh=None, hmax=740, mouth="o"), over=[polvo([(520, 1010, 120), (1400, 1010, 120)])], cam=C("full", "push"), top=[lab(960, 125, "Cartagena", w(25, "Cartagena", dt=-.2), 76, box=True)], gags=[("sfx", L0(25), "march:2.4", .45)], name="a_en_cartagena")
X(cut(25, "por un muro"), GER, "camino22@night", columna("leg54", CM, 4, 3, 560, 1030, 300, pk=False), cam=C("full", "push"), top=[lab(960, 125, "la Galia", w(25, "Galia", dt=-.4), 76, box=True)], gags=[snd(25, "marcha", "march:2", .5)], name="a_en_la_galia")
X(L1(25), LAM, "obra23@day", [pj(K12("sol", i), x, g, OB, p_, a_, 1.04) for i, x, g, p_, a_ in ((1, 460, 1010, 74, "sillar23"), (2, 1460, 1010, 106, "sillar23"), (3, 960, 1035, 90, "dig"))], under=[muro23(420, 1500, 730, 210, w(25, "muro", dt=0), w(25, "norte", dt=.2))], cam=C("full", "push"), top=[lab(960, 125, "África", w(25, "África", dt=-.5), 76, box=True)], gags=[snd(25, "muro", "poste:1.6", .5)], name="a_en_africa")
X(L1(26), MOT, "rin23@overcast", [pj(K12("vt14", i), x, g, RI, p_, a_, 1.06) for i, x, g, p_, a_ in ((0, 480, 1015, 76, "talk"), (1, 960, 1040, 90, "idle"), (2, 1440, 1015, 104, "torcido23"))], cam=C("full", "push"), gags=[snd(26, "soldados", "crowd:1.2", .35)], name="a_los_propios_soldados")
def mano23(end, bg, t_, name, k=1.12, dx=135, focus=None, **kw):
    """the scene of the hand: the veteran at the left, Germanicus at the right"""
    X(end, MOT, bg, [pj("germanico", 960 + dx, 1040, RI, 132, "cede23", k, look=104, at=t_), pj("desdent", 960 - dx - 30, 1040, RI, 46, "encias23", k * .97, look=70, at=t_)], cam=C("full", "push"), name=name, **kw)
mano23(cut(27, "fingieron"), "rin23@overcast", 99, "a_cogieron_la_mano", gags=[snd(27, "mano", "drums:.8", .45)])
mano23(L1(27), "rin23@overcast", w(27, "metieron", dt=0), "a_se_la_metieron", k=1.24, dx=130, gags=[snd(27, "boca", "drums:1.6", .6, dt=-.2)])
CU(L1(28), MOT, "germanico", "rin23@overcast", 92, "idle", .96, brow="fear", eyes="wide", mouth="open", name="a_que_tocara_algo")
X(cut(29, "desmonta"), MOT, "rin23@overcast", [pj("germanico", 960, 1040, RI, 88, "manos", 1.16, brow="fear")], under=[mass("vt14", 10, 1, RI, 260, 1660, 780, 786, 90, "mourn", k=.95)], cam=C("full", "push"), gags=[("sfx", L0(29), "wind:3", .45)], name="a_lo_que_toco")
X(L1(29), NOW, "parch", over=[lab(960, 460, "«nunca se cansaban»", -9, 120), lambda pen, t, D: (lambda u: pen.line([(300, 470), (300 + 1320 * u, 470 - 20 * u)], RED_, 18) if u > 0 else None)(ease_io(prog(t, lo(w(29, "mitad")), lo(w(29, "mitad")) + .5)))], key="paper", cam=C("wide", "push"), gags=[snd(29, "mitad", "chop:.6", .5)], name="a_la_leyenda")
# ------------------------------------------------------------------ 30–53 el poste
X(L1(30), REC, "campus@morning", [Prop3(960, 1000, H12(CA, 1000, 1.25), lambda rig, t: post15(rig, t))], cam=C("full", "push"), top=[carta(1, "El poste", a0(30, .1), None)], gags=[("sfx", L0(30) + .2, "file:ting", .3)], name="p_carta")
X(L1(31), TAR, "scrib", [tbl(960, 1035, 600, .95), fc("vegecio", 960, 1005, 590, 88, "write")], cam=C("full", "push"), key="interior", tags=[("Vegecio", "escritor romano, hacia 390", wt(31, "Vegecio") - .1)], name="p_vegecio")
hostx(L1(32), "talk", .92, 84, name="p_con_honestidad")
X(cut(33, "cuando el"), NOW, "parch", over=[timeline(560, -250, 500, [(-209, "Escipión", a0(33, .2), True), (75, "Josefo", a0(33, .5), False), (390, "Vegecio", w(33, "final", dt=-.1), True)], a0(33, .0), w(33, "Imperio"))], key="paper", cam=C("wide", None), gags=[snd(33, "final", "file:pop", .35)], name="p_final_del_imperio")
X(cut(33, "miren lo que hacíamos"), TAR, "camp18@overcast", [pj(K12("rec390", i), x, 1020, C8, p_, a_, 1.24, wp=None, sh=None) for i, x, p_, a_ in ((0, 500, 76, "yawn"), (3, 960, 90, "sentado"), (4, 1420, 104, "shrug"))], cam=C("full", "push"), gags=[("sfx", L0(33) + 3, "wind:2.4", .35)], name="p_ya_no_era_el_de_antes")
X(cut(33, "y miren"), REC, "campus@day", palos23([(520, 1000, 1.08, 1), (1240, 1000, 1.08, 1)], start=4), cam=C("wide", "push"), top=[lab(960, 130, "lo que hacíamos", w(33, "hacíamos", dt=-.2), 70, VERDE, box=True)], gags=[snd(33, "miren", "poste:1.4", .5)], name="p_lo_que_haciamos")
CU(L1(33), TAR, "vegecio", "scrib", 86, "mourn" if False else "refuse", .86, key="interior", brow="sad", over=[lab(960, 140, "lo que hemos dejado de hacer", w(33, "dejado", dt=-.3), 60, RED_, box=True)], name="p_lo_que_hemos_dejado")
X(L1(34), NOW, "parch", over=[ico23("escudo" if False else "cruce", 960, 400, 190, a0(34, .05)), lab(960, 780, "un ideal", w(34, "ideal", dt=-.2), 120, RED_)], key="paper", cam=C("wide", "push"), gags=[snd(34, "ideal", "file:pop", .35)], name="p_un_ideal")
X(L1(35), NOW, "parch", over=[cover(520, 520, ["Compendio de", "técnica militar"], "Vegecio", "", a0(35, .0), -.04, .86), cover(960, 520, ["Historias"], "Polibio", "", w(35, "antiguos", dt=-.2), .02, .86), cover(1400, 520, ["La guerra de", "los judíos"], "Flavio Josefo", "", w(35, "coincide", dt=-.1), .05, .86)], key="paper", cam=C("wide", None), gags=[snd(35, "antiguos", "file:pop", .3), snd(35, "coincide", "file:pop", .3)], name="p_autores_antiguos")
X(L1(36), REC, "campus@day", tiro1(k=1.2), over=[], cam=C("full", "push"), top=[lab(330, 200, "6 pies de alto", w(36, "seis", dt=-.1), 66, box=True), src(*VEG("1, 11"), w(36, "pies", dt=0))], gags=[("sfx", L0(36) + .3, "poste:4", .45)], name="p_seis_pies")
X(L1(37), REC, "campus@day", [pj("inst70", 480, 1030, CA, 66, "point", 1.12, look=78, mouth="shout"), *tiro1(k=1.12, x=960)], cam=C("full", "push"), gags=[snd(37, "enemigo", "drums:1", .5)], name="p_como_a_un_enemigo")
def blanco(n, k, name, z): X(L1(n), REC, "campus@day", tiro1(k=1.28, x=700, per=.85, off=z), cam=C("full", "handheld"), top=[lab(330, 220 + 0 * k, ("cara", "costados", "piernas")[k], w(n, ("cara", "costados", "piernas")[k], dt=-.1), 92, RED_, box=True)], gags=[snd(n, ("cara", "costados", "piernas")[k], "poste:.5", .7)], name=name)
blanco(38, 0, "p_la_cara", 0.0); blanco(39, 1, "p_los_costados", 1.9); blanco(40, 2, "p_las_piernas", 2.7)
X(cut(41, "y todo"), REC, "campus@day", [Prop3(1000, 900, H12(CA, 900, 1.1), lambda rig, t: post15(rig, t)), pj("tiro", 640, 1035, CA, 64, "rstab", 1.14, look=78, per=1.1, lift=[(0, 0), (1.0, 0), (1.2, .12), (1.4, 0)], **MIM), pj(K12("tir", 3), 1400, 1030, CA, 118, "rstab", 1.10, look=102, per=1.3, **MIM)], cam=C("full", "handheld"), top=[lab(960, 130, "avanzar · saltar · retirarse", a0(41, .1), 64, box=True)], gags=[("sfx", L0(41) + .3, "poste:2", .5)], name="p_avanzar_saltar")
X(L1(41), REC, "campus@day", [pj("tiro", 960, 1040, CA, 86, "rguard", 1.24, **MIM)], cam=C("full", "push"), top=[lab(960, 130, "siempre cubierto", w(41, "cuerpo", dt=-.5), 72, box=True)], gags=[snd(41, "cuerpo", "poste:.4", .45)], name="p_siempre_cubierto")
X(L1(42), NOW, "parch", over=[sol22(a0(42, -.2), n=11)], key="paper", cam=C("wide", "push"), top=[lab(960, 560, "mañana y tarde", w(42, "tarde", dt=-.3), 96)], gags=[snd(42, "tarde", "file:pop", .3)], name="p_manana_y_tarde")
X(L1(43), REC, "campus@golden", [pj("tiro_s", 960, 1040, CA, 88, "rguard", 1.22, brow="worried", mouth="grit", sweat=True, **MIM)], cam=C("full", "push"), top=[lab(1420, 200, "× 2", w(43, "doble", dt=-.1), 140, RED_, box=True)], gags=[snd(43, "peso", "poste:.6", .55)], name="p_doble_de_peso")
X(L1(44), NOW, "estudio23", [pj("host", 960, 1040, "estudio23", 86, "flota23", 1.08, at=99)], cam=C("full", "push"), key="interior", gags=[snd(44, "bolsas", "poste:.4", .4)], name="p_bolsas_pesadas")
X(L1(45), NOW, "estudio23", [pj("host", 960, 1040, "estudio23", 86, "flota23", 1.08, at=w(45, "sueltas", dt=0))], cam=C("full", "push"), key="interior", top=[lab(960, 130, "¡suben solos!", w(45, "suben", dt=-.1), 72, VERDE, box=True)], gags=[snd(45, "sueltas", "poste:.6", .5)], name="p_suben_solos")
X(L1(46), REC, "campus@day", palos23([(330, 985, 1.0, 1), (760, 1005, 1.05, 1), (1190, 1005, 1.05, 1), (1620, 985, 1.0, 1)], start=6, off=0.0), cam=C("wide", "push"), top=[lab(960, 130, "un método", w(46, "método", dt=-.3), 84, box=True)], gags=[("sfx", L0(46), "poste:3", .5)], name="p_un_metodo")
CU(L1(47), REC, "inst70", "campus@day", 84, "point", .86, name="p_otro_detalle")
X(cut(48, "no a dar"), REC, "campus@day", [pj("tiro", 960, 1040, CA, 58, "rstab", 1.16, per=1.1, **MIM)], cam=C("full", "handheld"), top=[lab(960, 130, "la punta", w(48, "punta", dt=-.1), 92, VERDE, box=True)], gags=[snd(48, "punta", "poste:.5", .6)], name="p_la_punta")
X(L1(48), REC, "campus@day", [pj(K12("tir", 2), 960, 1040, CA, 84, "tajo", 1.20, per=1.6, **MIM)], over=[crossed(960, 640, 240, w(48, "tajos", dt=0))], cam=C("full", None), gags=[snd(48, "tajos", "poste:.5", .5)], name="p_no_tajos")
X(L1(49), REC, "parch", acts=[fc(K12("tir", 2), 900, 960, 680, 80, "tajo", at=w(49, "amplio", dt=.1), **MIM)], over=[arco23(900, 640, 400, -165, 15, w(49, "amplio", dt=-.1), .6), lab(960, 170, "amplio, vistoso y agotador", w(49, "vistoso", dt=-.3), 72, RED_)], key="paper", cam=C("wide", None), gags=[snd(49, "amplio", "wind:.7", .6), snd(49, "agotador", "drums:.8", .45)], name="p_golpe_de_filo")
X(L1(50), REC, "parch", acts=[fc("tiro", 780, 960, 680, 60, "rstab", per=1.4, **MIM)], over=[flecha23(1120, 520, 1420, 520, w(50, "estocada", dt=-.1)), lab(960, 170, "corta", w(50, "corta", dt=-.1), 110, VERDE)], key="paper", cam=C("wide", None), gags=[snd(50, "corta", "poste:.4", .6)], name="p_estocada_corta")
X(L1(51), NOW, "parch", top=[stab_cm(w(51, "punta", dt=-.1), w(51, "mata", dt=0)), src(*VEG("1, 12"), w(51, "mata", dt=0))], key="paper", cam=C("wide", "push"), gags=[snd(51, "punta", "poste:.5", .6)], name="p_la_punta_mata")
CU(L1(52), TAR, "vegecio", "scrib", 86, "think", .88, key="interior", name="p_piensa_en_el_cansancio")
X(L1(53), REC, "galilea22@golden", [f for i, (x0, x1) in enumerate(((430, 760), (1160, 1490))) for f in (pj(K12("leg70", i), x0, 1030, "galilea22", 56, "rstab" if i == 0 else "rguard", 1.05, wp="gladius", sh="s70", look=76), pj(K12("ju67", i + 1), x1, 1030, "galilea22", 124, "slash" if i == 0 else "jadea23", 1.02, look=104))], over=[polvo([(600, 1010, 110), (1320, 1010, 110)])], cam=C("full", "handheld"), top=[lab(960, 125, "aguanta más", w(53, "aguanta", dt=-.1), 80, VERDE, box=True)], gags=[("sfx", L0(53), "swords:3.6", .5)], name="p_aguanta_mas")
# ------------------------------------------------------------------ 54–85 correr, saltar, nadar
X(L1(54), REC, "campus@morning", [pj("inst70", 960, 1040, CA, 86, "exige", 1.18, mouth="shout")], under=[mass("tir", 12, 2, CA, 240, 1680, 700, 780, 90, "idle", k=1.0)], cam=C("full", "push"), top=[carta(2, "Todo lo demás", a0(54, .1), None)], gags=[("sfx", L0(54) + .2, "file:ting", .3)], name="c_carta")
X(L1(55), REC, "llanura18@morning", rush("tir", 5, LL, 420, 1500, 800, 1040, k=1.02, wp=None, sh=None, mouth="o"), cam=C("full", "handheld"), gags=[("sfx", L0(55), "march:.9", .6)], name="c_correr")
X(L1(56), REC, "zanja@day", leaps("tir", [620, 960, 1320], 768, 1330, 470, 290, [0, .1, .2], 5, who={1: "tiro"}, hop=.22, pace=2.6), cam=C("wide", "push", "low"), gags=[("sfx", L0(56), "march:1", .5)], name="c_saltar_zanjas")
X(L1(57), REC, "rio15@noon", [Swim("tiro_s", 960, 820, H12("rio15", 820, 1.25), 90, "rio15", 930, False, seed=.1, look="cam")] + swimmers(("tir",), 4, "rio15", 360, 1600, 680, 800, 8, 0, 1.2, False), over=[waves(480, 40)], cam=C("wide", "push"), top=[src(*VEG("1, 10"), w(57, "verano", dt=0))], gags=[("sfx", L0(57), "splash:1", .5), ("sfx", L0(57) + 1.6, "splash:1.2", .45)], name="c_nadar")
X(cut(58, "y después"), REC, "campus@day", [Prop3(960, 990, H12(CA, 990, .95), lambda rig, t: horse15(rig, t, 62)), Vault("tiro", 960, 1000, H12(CA, 1000, 1.05), 1, t0=0.0, per=2.9, look="cam"), pj("inst70", 1640, 1010, CA, 112, "idle", 1.05)], cam=C("full", "push"), top=[lab(960, 125, "primero, sin armas", w(58, "primero", dt=-.1), 64, box=True)], gags=[snd(58, "salto", "poste:.5", .5)], name="c_caballo_de_madera")
X(L1(58), REC, "campus@golden", [Prop3(960, 990, H12(CA, 990, .95), lambda rig, t: horse15(rig, t, 118)), Vault("tiro_a", 960, 1000, H12(CA, 1000, 1.05), -1, t0=0.0, per=2.2, look="cam"), pj("inst70", 320, 1010, CA, 70, "idle", 1.05)], cam=C("full", "push"), top=[lab(960, 125, "después, con ellas", w(58, "después", dt=-.1), 64, box=True), src(*VEG("1, 18"), w(58, "derecha", dt=0))], gags=[snd(58, "derecha", "clash:.5", .45), snd(58, "izquierda", "clash:.5", .45)], name="c_con_armas")
X(L1(59), REC, "camino22@morning", columna("leg70", CM, 3, 3, 560, 1010, 300, start=1), cam=C("full", "push"), top=[lab(960, 125, "3 veces al mes", w(59, "tres", dt=-.1), 76, box=True)], gags=[("sfx", L0(59), "march:2.6", .5)], name="c_tres_veces_al_mes")
X(cut(60, "con todo"), NOW, "parch", over=[rt([(360, 640), (700, 560), (1100, 600), (1560, 520)], w(60, "ida", dt=-.4), .8), rt([(1560, 720), (1100, 800), (700, 760), (360, 840)], w(60, "vuelta", dt=-.4), .8), lab(960, 420, "10 millas de ida", w(60, "Diez", dt=0), 80), lab(960, 930, "10 de vuelta", w(60, "vuelta", dt=-.4), 80)], key="paper", cam=C("wide", None), top=[src(*VEG("1, 27"), w(60, "vuelta", dt=0), y=180)], gags=[snd(60, "ida", "march:1", .4), snd(60, "vuelta", "march:1", .4)], name="c_ida_y_vuelta")
X(L1(60), REC, "camino22@day", [pj("tiro_a", 960, 1040, CM, 82, "carga22", 1.16, **PKS("s70"))], cam=C("full", "push"), gags=[snd(60, "equipo", "poste:.4", .45)], name="c_todo_el_equipo")
X(L1(61), NOW, "parch", over=[counter(960, 480, 0, 30, a0(61, .1), w(61, "treinta", dt=.2), 200, pre="≈ ", suf=" km", col=RED_)], key="paper", cam=C("wide", "push"), gags=[snd(61, "treinta", "file:pop", .4)], name="c_treinta_km")
X(L1(62), REC, "campus@storm", palos23([(700, 1005, 1.2, 1), (1420, 985, 1.05, 1)], who={0: "tiro_s"}), over=[rainfx(140)], cam=C("full", "handheld"), gags=[("sfx", L0(62), "rain:1.2", .5)], name="c_si_llovia")
X(L1(63), REC, "salas23@fog", [pj("tiro", 760, 1035, SL, 82, "frio", 1.08), pj(K12("tir", 1), 1200, 1030, SL, 98, "frio", 1.06)], over=[snowfx(170)], cam=C("full", "push"), gags=[("sfx", L0(63), "wind:1.3", .55)], name="c_si_nevaba")
X(L1(64), REC, "salas23@fog", [pj("inst70", 960, 1040, SL, 86, "point", 1.14, mouth="shout", brow="angry")], over=[snowfx(150)], cam=C("full", "push"), gags=[("sfx", L0(64), "wind:1.6", .4)], name="c_sin_excusa")
X(L1(65), REC, "salas23@overcast", over=[snowfx(90)], cam=C("full", "push"), top=[lab(300, 210, "teja", w(65, "teja", dt=-.1), 76, box=True), lab(960, 210, "tablillas", w(65, "tablillas", dt=-.1), 76, box=True), lab(1610, 210, "juncos y paja", w(65, "juncos", dt=-.1), 68, box=True), src(*VEG("2, 23"), w(65, "paja", dt=0))], gags=[snd(65, q, "file:pop", .35) for q in ("teja", "tablillas", "juncos")], name="c_salas_cubiertas")
X(L1(66), REC, "sala23", palos23([(560, 1000, 1.05, 1), (1260, 1000, 1.05, 1)], SA, who={0: "tiro"}), key="interior", cam=C("wide", "push"), gags=[("sfx", L0(66), "poste:2", .6)], name="c_alli_dentro")
X(L1(67), REC, "campus@morning", rush("tir", 6, CA, 380, 1540, 820, 1040, k=1.05, sh="mimbre", wp="madera", mouth="smile"), cam=C("full", "push"), top=[lab(960, 125, "otra vez al campo", w(67, "campo", dt=-.5), 70, box=True)], gags=[("sfx", L0(67), "march:2.6", .5)], name="c_otra_vez_al_campo")
X(L1(68), REC, "campus@day", palos23([(760, 1005, 1.18, 1)], who={0: "volusio"}, sh="s70", wp="madera"), cam=C("full", "push"), top=[lab(960, 125, "los veteranos, tampoco", w(68, "veteranos", dt=-.1), 64, box=True)], gags=[("sfx", L0(68), "poste:1.8", .5)], name="c_los_veteranos")
X(L1(69), REC, "parch", acts=[fc("tiro", 480, 960, 640, 80, "rguard", **MIM)], over=[lab(480, 180, "reclutas", a0(69, .05), 70), lab(1240, 480, "2 al día", w(69, "dos", dt=-.1), 150, RED_)], key="paper", cam=C("wide", None), gags=[snd(69, "dos", "file:pop", .35)], name="c_dos_veces")
X(L1(70), REC, "parch", acts=[fc("volusio", 480, 960, 640, 80, "rguard", wp="gladius", sh="s70")], over=[lab(480, 180, "veteranos", a0(70, .05), 70), lab(1240, 480, "1 al día", w(70, "una", dt=-.1), 150, RED_)], key="paper", cam=C("wide", None), gags=[snd(70, "una", "file:pop", .35)], name="c_una_vez")
X(L1(71), REC, "campus@golden", palos23([(420, 1000, 1.05, 1), (960, 1010, 1.10, 1), (1500, 1000, 1.05, 1)], who={0: "volusio", 1: "tiro"}, start=3), cam=C("wide", "push"), top=[lab(960, 130, "todos los días", w(71, "Todos", dt=0), 80, box=True)], gags=[("sfx", L0(71), "poste:1.6", .55)], name="c_todos_los_dias")
X(L1(72), REC, "campus@overcast", [pj(K12("tir", 5), 960, 1040, CA, 88, "jadea23", 1.16), pj("inst70", 1480, 1010, CA, 114, "proud", 1.08, brow="angry", look=100)], cam=C("full", "push"), gags=[snd(72, "talla", "drums:1", .45)], name="c_no_daba_la_talla")
hostx(L1(73), "talk", .88, 84, mouth="smirk", name="c_muy_practicos")
X(L1(74), REC, "campus@overcast", [pj("inst70", 960, 1040, CA, 84, "proud", 1.16, wp=None)], over=[crossed(960, 640, 250, w(74, "látigo", dt=0))], cam=C("full", None), gags=[snd(74, "látigo", "chop:.5", .5)], name="c_no_un_latigo")
X(L1(75), REC, "parch", over=[ico23("gachas", 960, 520, 300, a0(75, .05))], key="paper", cam=C("wide", "push"), gags=[snd(75, "plato", "file:ting", .4)], name="c_el_plato")
X(L1(76), REC, "parch", over=[ico23("trigo", 520, 440, 270, a0(76, .05), "trigo", 80), ico23("cebada", 1400, 440, 270, w(76, "cebada", dt=-.1), "cebada", 80, RED_), crossed(520, 440, 210, w(76, "lugar", dt=0))], key="paper", cam=C("wide", None), top=[src(*VEG("1, 13"), w(76, "trigo", dt=0), y=160)], gags=[snd(76, "cebada", "file:pop", .4), snd(76, "lugar", "poste:.4", .45)], name="c_cebada_en_lugar_de_trigo")
X(L1(77), REC, "camp18@day", [mula(1120, 1010, C8, 118, 1.25, carga=None), pj(K12("tir", 5), 640, 1035, C8, 76, "lleva", 1.24, item="cebada", brow="sad", mouth="frown")], cam=C("full", "push"), top=[lab(960, 125, "comida de animales", w(77, "animales", dt=-.3), 68, box=True)], gags=[snd(77, "animales", "gallop:.7", .25)], name="c_comida_de_animales")
X(L1(78), REC, "camp18@day", [pj("inst70", 960, 1040, C8, 86, "come23", 1.32, wp=None, animo="bien", **TRIGO)], cam=C("full", "push"), top=[lab(1450, 220, "× 2", w(78, "doble", dt=-.1), 130, VERDE, box=True)], gags=[snd(78, "doble", "file:ting", .4)], name="c_racion_doble")
X(L1(79), REC, "camp18@golden", [cosa(olla23, 960, 940, C8, 1.35), pj(K12("tir", 1), 790, 1000, C8, 72, "remueve23", 1.22, look=80), pj(K12("tir", 2), 1380, 1030, C8, 108, "sentado", 1.20)], cam=C("full", "push"), gags=[("sfx", L0(79), "fire:2.2", .4)], name="c_la_hora_de_comer")
X(L1(80), REC, "camp18@golden", [cosa(lambda rig, t: molino22(rig, t, True, 1.0), 700, 930, C8, 1.35), pj(K12("tir", 1), 600, 900, C8, 66, "muele22", 1.40, look=82, mouth="smile"), cosa(lambda rig, t: molino22(rig, t, True, 1.0), 1360, 930, C8, 1.35), pj(K12("tir", 4), 1270, 900, C8, 74, "muele22", 1.40, look=86, mouth="smile")], cam=C("full", "push"), top=[lab(960, 125, "trigo", w(80, "trigo", dt=-.2), 84, box=True)], gags=[("sfx", L0(80), "poste:.4", .3)], name="c_muelen_su_trigo")
X(L1(81), REC, "camp18@overcast", [cosa(lambda rig, t: molino22(rig, t, True, 1.0), 1050, 930, C8, 1.5), pj(K12("tir", 5), 940, 900, C8, 68, "muele22", 1.55, look=84, brow="sad", mouth="frown")], cam=C("full", "push"), top=[lab(960, 125, "tu cebada", w(81, "cebada", dt=-.2), 84, RED_, box=True)], gags=[snd(81, "cebada", "poste:.4", .4)], name="c_tu_cebada")
X(L1(82), REC, "camp18@sunset", [pj(K12("tir", 5), 960, 1040, C8, 88, "come23", 1.26, animo="mal", **CEBADA), pj(K12("tir", 1), 440, 1010, C8, 74, "come23", 1.18, look=82, **TRIGO), pj(K12("tir", 2), 1500, 1010, C8, 108, "come23", 1.18, look=100, **TRIGO)], cam=C("full", "push"), gags=[("sfx", L0(82), "wind:2.6", .35)], name="c_nadie_dice_nada")
hostx(L1(83), "idle", .92, 84, name="c_bien")
X(L1(84), NOW, "parch", over=[cover(700, 520, ["Compendio de", "técnica militar"], "Vegecio", "", a0(84, -.1), -.04, .95), cover(1220, 520, ["La guerra de", "los judíos"], "Flavio Josefo", "", a0(84, .2), .04, .95)], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(84) + .1, "file:pop", .3)], name="c_los_libros")
hostx(L1(85), "shrug", .98, 86, brow="raised", name="c_se_hacia_de_verdad")
# ------------------------------------------------------------------ 86–131 Cartago Nova
X(L1(86), CN9, ("map", "ib20"), over=[ruta20("ib20", [(6.4, 41.6), (3.4, 40.6), (.6, 38.6), (-.85, 37.7)], a0(86, .1), 1.5)], cam=C("wide", "push", None, (.6, .5)), top=[lab(760, 130, "Hispania", w(86, "Hispania", dt=-.2), 90, box=True)], gags=[("sfx", L0(86), "wind:2", .3)], name="n_a_hispania")
X(L1(87), CN9, "cnova20@morning", cam=C("wide", "push"), top=[carta(3, "Cartagena", a0(87, .1), None), bt(["209 a. C."], w(87, "nueve", dt=-.3), 100, 170)], gags=[("sfx", L0(87) + .2, "file:ting", .3), snd(87, "nueve", "drums:1.2", .5)], name="n_carta")
X(L1(88), CN9, "campo20@morning", [pj("escipion_j", 960, 1040, CP, 86, "proud", 1.34)], under=[mass("h200", 12, 1, CP, 220, 1700, 780, 786, 90, "idle", k=1.15)], cam=C("full", "push"), top=[lab(960, 125, "26 años", w(88, "veintiséis", dt=-.2), 80, box=True)], gags=[snd(88, "nadie", "drums:1", .45)], name="n_un_general_joven")
X(cut(89, "la gran"), CN9, "campo20@storm", rush("h200", 5, CP, 420, 1500, 820, 1045, k=1.25, carry="charge", brow="angry", mouth="shout", hmax=760), over=[incendio([(1300, 420, 80), (1650, 400, 90)]), polvo([(500, 1010, 140), (1400, 1010, 140)])], cam=C("full", "handheld"), top=[lab(960, 125, "Cartago Nova", w(89, "Cartago", dt=-.1), 78, box=True)], gags=[("sfx", L0(89), "swords:2.4", .55), ("sfx", L0(89), "crowd:2.2", .45)], name="n_ha_tomado_cartago_nova")
X(L1(89), CN9, ("map", "ib20"), over=[pls(*pt("ib20", -.98, 37.6), w(89, "gran", dt=0)), ring(*mp("ib20", -.98, 37.75), 170, 120, w(89, "base", dt=-.1))], cam=C("full", "push", None, (.6, .72)), top=[lab(960, 130, "la gran base cartaginesa", w(89, "base", dt=-.1), 62, box=True)], gags=[snd(89, "base", "file:pop", .35)], name="n_la_gran_base")
CU(L1(90), CN9, "escipion_j", "campo20@morning", 86, "proud", .84, tags=[("Publio Cornelio Escipión", "general romano, 209 a. C.", wt(90, "Publio") - .1)], name="n_escipion")
X(L1(91), CN9, "parch", acts=[fc("escipion_j", 640, 960, 680, 82, "idle")], over=[lab(1300, 480, "«el Africano»", a0(91, .1), 88), crossed(1300, 480, 200, w(91, "Todavía", dt=.4)), lab(1300, 700, "aún no", w(91, "no", dt=.1), 70, RED_)], key="paper", cam=C("wide", None), gags=[snd(91, "Africano", "file:pop", .3)], name="n_todavia_no_africano")
X(L1(92), CN9, "forjas20@golden", [pj(K12("h200", i), x, 1030, FO, p_, "toast", 1.38, sh=None, wp=None, hat=None) for i, x, p_ in ((0, 480, 76), (1, 960, 90), (3, 1440, 104))], cam=C("full", "push"), gags=[("sfx", L0(92), "crowd:2.6", .45)], name="n_celebrar_la_victoria")
CU(L1(93), CN9, "escipion_j", "campo20@day", 88, "refuse", .90, name="n_hizo_otra_cosa")
X(L1(94), CN9, "campo20@morning", [pj("escipion_j", 420, 1035, CP, 68, "point", 1.34, look=78)], under=[mass("ent", 11, 3, CP, 560, 1740, 740, 880, 90, "rstab", k=1.15)], over=[polvo([(900, 960, 100), (1500, 960, 100)])], cam=C("wide", "push"), top=[lab(960, 125, "¡a entrenar!", w(94, "entrenar", dt=-.4), 78, box=True)], gags=[("sfx", L0(94) + 1, "march:2.4", .5)], name="n_a_entrenar")
X(L1(95), POL2, "scrib", [tbl(960, 1035, 600, .95), fc("polibio20", 960, 1005, 590, 88, "write")], cam=C("full", "push"), key="interior", tags=[("Polibio", "historiador griego, siglo II a. C.", wt(95, "Polibio") - .1)], name="n_polibio")
X(cut(96, "porque"), NOW, "parch", over=[semana23(5, a0(96, .3), 470, True)], key="paper", cam=C("wide", "push"), top=[src(*POL("10, 20"), w(96, "maravilla", dt=-.2))], gags=[("sfx", L0(96) + .3, "file:pop", .35)], name="n_el_programa")
X(L1(96), NOW, "lacio21@day", [pj("host", 700, 1035, "lacio21", 80, "point", 1.08, mouth="smile"), pj("amigo", 1240, 1035, "lacio21", 98, "jadea23", 1.04)], cam=C("full", "push"), top=[lab(960, 125, "un preparador físico", w(96, "preparador", dt=-.2), 64, box=True)], gags=[snd(96, "preparador", "file:ting", .3)], name="n_preparador_fisico")
def dia23(n): return semana23(n, a0({1: 97, 2: 101, 3: 104, 4: 109, 5: 113}[n], .05))
RH = lambda bg, i0=0, **k: rush("h200", 5, CP, 480, 1440, 820, 1045, start=i0, k=1.22, hmax=740, mouth="o", **k)
X(L1(97), CN9, "campo20@dawn", [pj("escipion_j", 960, 1040, CP, 86, "exige", 1.34, mouth="shout")], cam=C("full", "push"), top=[dia23(1)], gags=[("sfx", L0(97), "tuba:1", .5)], name="n_primer_dia")
X(L1(98), CN9, "campo20@morning", RH(CP, wp=None, sh=None), over=[polvo([(500, 1010, 130), (1400, 1010, 130)])], cam=C("full", "handheld"), top=[semana23(1), lab(960, 320, "30 estadios", w(98, "treinta", dt=-.1), 76, box=True)], gags=[("sfx", L0(98), "march:3", .55)], name="n_treinta_estadios")
X(L1(99), NOW, "parch", over=[counter(960, 470, 0, 5, a0(99, .1), w(99, "cinco", dt=.1), 220, pre="+ ", suf=" km", col=RED_)], key="paper", cam=C("wide", "push"), gags=[snd(99, "cinco", "file:pop", .4)], name="n_cinco_kilometros")
X(L1(100), CN9, "campo20@day", [anda(K12("h200", 2), 960, 820, 960, 1040, CP, 1.36, run=True, mouth="open", sweat=True)], over=[polvo([(700, 1010, 120), (1220, 1010, 120)])], cam=C("full", "push"), top=[lab(400, 240, "casco", w(100, "casco", dt=-.1), 70, box=True), lab(400, 380, "escudo", w(100, "escudo", dt=-.1), 70, box=True), lab(400, 520, "armadura", w(100, "armadura", dt=-.1), 70, box=True)], gags=[("sfx", L0(100), "march:3", .5)], name="n_con_todo_encima")
X(L1(101), CN9, "campo20@golden", [pj(K12("h200", 0), 960, 1040, CP, 86, "examina", 1.32, sh=None, wp="hispana")], cam=C("full", "push"), top=[dia23(2)], gags=[("sfx", L0(101), "file:ting", .3)], name="n_segundo_dia")
X(L1(102), NOW, "parch", over=[ico23("corre", 960, 470, 300, a0(102, -9)), crossed(960, 470, 270, w(102, "Nada", dt=.2))], key="paper", cam=C("wide", None), gags=[snd(102, "carreras", "poste:.4", .45)], name="n_nada_de_carreras")
X(L1(103), CN9, "campo20@golden", [pj(K12("h200", i), x, g, CP, p_, a, 1.30, sh=None, wp="hispana") for i, x, g, p_, a in ((0, 460, 1010, 74, "limpia"), (1, 960, 1040, 90, "limpia"), (3, 1460, 1010, 106, "examina"))], under=[mass("h200", 11, 1, CP, 260, 1660, 780, 786, 90, "mira", k=1.12)], cam=C("full", "push"), top=[semana23(2)], gags=[snd(103, "Limpiar", "clash:.5", .35), snd(103, "revisarlas", "clash:.5", .35)], name="n_limpiar_y_revisar")
X(L1(104), CN9, "campo20@morning", [pj(K12("ent", 2), 960, 1040, CP, 88, "yawn", 1.32, sh=None, wp=None)], cam=C("full", "push"), top=[dia23(3)], gags=[("sfx", L0(104), "file:ting", .3)], name="n_tercer_dia")
X(L1(105), CN9, "campo20@noon", [pj(K12("ent", i), x, g, CP, p_, "sentado", 1.42, sh=None, wp=None, eyes="closed" if i % 2 else "half") for i, x, g, p_ in ((0, 440, 930, 74), (3, 960, 960, 90), (5, 1480, 930, 106))], cam=C("full", "push"), top=[semana23(3)], name="n_descanso")
hostx(L1(106), "point", .96, 84, mouth="smile", name="n_has_oido_bien")
X(L1(107), CN9, "campo20@noon", [*sleeper(700, 890, 620, K12("ent", 1)), pj(K12("ent", 4), 1440, 1010, CP, 104, "sentado", 1.22, sh=None, wp=None, eyes="closed")], cam=C("full", "push"), top=[lab(960, 320, "descanso", a0(107, .05), 92, VERDE, box=True)], gags=[("sfx", L0(107), "wind:1", .25)], name="n_durmiendo")
X(L1(108), CN9, ("map", "ib20"), over=[ruta20("ib20", [(1.25, 41.12), (-.2, 39.6), (-.9, 37.8)], a0(108, .1), 1.0), crossed(*mp("ib20", -.98, 37.6), 1, a0(108, 90))], cam=C("full", "push", None, (.6, .6)), top=[lab(960, 130, "en plena guerra contra Cartago", w(108, "guerra", dt=-.1), 58, RED_, box=True)], gags=[snd(108, "guerra", "drums:1.2", .5)], name="n_en_mitad_de_una_guerra")
X(L1(109), CN9, "campo20@morning", [pj(K12("ent", 0), 700, 1035, CP, 78, "guard", 1.30, wp="madera20"), pj(K12("ent", 3), 1240, 1035, CP, 102, "guard", 1.30, wp="madera20")], cam=C("full", "push"), top=[dia23(4)], gags=[("sfx", L0(109), "drums:.8", .5)], name="n_cuarto_dia")
X(L1(110), CN9, "campo20@day", [f for i, (x0, x1) in enumerate(((380, 760), (1140, 1520))) for f in (pj(K12("ent", i), x0, 1030, CP, 56, "estoca", 1.28, brow="angry", look=74, per=1.1, wp="madera20"), pj(K12("ent", i + 3), x1, 1030, CP, 124, "rguard", 1.28, look=106, wp="madera20"))], over=[polvo([(560, 1010, 100), (1340, 1010, 100)])], cam=C("full", "handheld"), gags=[("sfx", L0(110), "clash:.9", .55)], name="n_combate")
def boton23(x, y, e, a1, a2):
    """the training sword of 209 BC: wood, leather, a button on the point"""
    def f(pen, t, D):
        espada23(x, y, e, "madera")(pen, t, D); v = ease_io(prog(t, lo(a1), lo(a1) + .7)); k = back_out(prog(t, lo(a2), lo(a2) + .3)); [pen.poly([(x + (-9 + i * 3.0) * e, y - 4.0 * e), (x + (-6.4 + i * 3.0) * e, y - 4.0 * e), (x + (-5.8 + i * 3.0) * e, y + 4.0 * e), (x + (-8.4 + i * 3.0) * e, y + 4.0 * e)], fill=(112, 70, 46), outline=OUT, w=3) for i in range(int(13 * v))]
        if k > .05: pen.ellipse(x + 37 * e, y, 5.4 * e * k, 5.4 * e * k, fill=(214, 168, 104), outline=OUT, w=6)
    return f
X(L1(111), CN9, "parch", over=[boton23(860, 480, 17, w(111, "forradas", dt=0), w(111, "botón", dt=-.1)), lab(700, 740, "madera y cuero", w(111, "cuero", dt=-.2), 74), lab(1460, 300, "un botón", w(111, "botón", dt=-.1), 74, RED_)], key="paper", cam=C("wide", None), gags=[snd(111, "forradas", "chop:.4", .3), snd(111, "botón", "file:pop", .4)], name="n_espadas_de_madera")
X(L1(112), CN9, "campo20@day", [pj(K12("ent", i), x, g, CP, p_, "throw", 1.28, wp="jboton23", sh=None, per=2.0, off=q) for i, x, g, p_, q in ((0, 460, 1010, 70, .2), (2, 960, 1040, 82, .5), (4, 1460, 1010, 98, .8))], cam=C("full", "push"), top=[semana23(4)], gags=[snd(112, "jabalinas", "wind:.7", .5), snd(112, "matarse", "poste:.4", .45)], name="n_jabalinas_con_boton")
X(L1(113), CN9, "campo20@dawn", [pj("escipion_j", 960, 1040, CP, 86, "point", 1.34, mouth="shout")], cam=C("full", "push"), top=[dia23(5)], gags=[("sfx", L0(113), "tuba:1.2", .5)], name="n_quinto_dia")
X(L1(114), CN9, "campo20@morning", RH(CP, 4, wp=None, sh=None), over=[polvo([(500, 1010, 130), (1400, 1010, 130)])], cam=C("full", "handheld"), top=[semana23(5)], gags=[("sfx", L0(114), "march:1.2", .6)], name="n_a_correr")
hostx(L1(115), "point", .92, 84, brow="raised", name="n_fijate_en_el_orden")
X(L1(116), NOW, "parch", over=[esfuerzo23([w(116, "Esfuerzo", dt=0), w(116, "suave", dt=-.4), w(116, "descanso", dt=-.1), w(116, "descanso", dt=1.0)])], key="paper", cam=C("wide", None), gags=[snd(116, "Esfuerzo", "drums:.8", .5), snd(116, "suave", "file:pop", .3), snd(116, "descanso", "file:ting", .3), snd(116, "descanso", "drums:.8", .5, dt=1.1)], name="n_esfuerzo_descanso")
X(L1(117), CN9, "campo20@golden", [pj("escipion_j", 620, 1040, CP, 78, "refuse", 1.32), pj(K12("h200", 1), 1160, 1035, CP, 98, "jadea23", 1.26, sh=None, wp=None), pj(K12("h200", 4), 1560, 1000, CP, 108, "sudor", 1.20, sh=None, wp=None)], cam=C("full", "push"), name="n_no_hacia_sufrir")
X(L1(119), NOW, "parch", over=[muelle23([w(118, "apretaba", dt=-.1), w(118, "soltaba", dt=-.1), w(119, "apretaba", dt=-.1), w(119, "soltaba", dt=-.1)]), lab(700, 200, "apretar", w(118, "apretaba", dt=-.1), 80, RED_), lab(1220, 200, "soltar", w(118, "soltaba", dt=-.1), 80, VERDE)], key="paper", cam=C("wide", None), gags=[snd(118, "apretaba", "poste:.4", .45), snd(119, "apretaba", "poste:.4", .45)], name="n_apretaba_y_soltaba")
hostx(L1(120), "talk", .90, 84, mouth="smile", name="n_uno_de_los_secretos")
X(L1(121), CN9, "campo20@overcast", [pj(K12("h200", 2), 960, 1040, CP, 84, "carga22", 1.30, **dict(PKS("s150"), brow="sad", dirt=True, sweat=True))], cam=C("full", "push"), gags=[("sfx", L0(121), "march:3", .35)], name="n_nunca_descansa")
X(L1(122), CN9, "campo20@overcast", [pj(K12("h200", 2), 960, 830, CP, 86, "hurt", 2.1, sh=None, wp=None, fall_at=w(122, "rompe", dt=-.1))], cam=C("full", "push"), top=[lab(960, 125, "se rompe", w(122, "rompe", dt=-.1), 90, RED_, box=True)], gags=[snd(122, "rompe", "poste:.7", .7)], name="n_se_rompe")
X(L1(123), CN9, "forjas20@morning", under=[mass("arn", 16, 4, FO, 420, 1500, 720, 940, 90, "hammer", k=1.25)], over=[humo(y=(360, 560), a=70)], cam=C("wide", "push"), gags=[("sfx", L0(123) + z, "poste:.4", .4) for z in (.3, .9, 1.5, 2.1)], name="n_la_ciudad_trabajaba")
X(L1(124), CN9, "puerto23@day", [Galley(520, 690, 520, 24, v=26, turk=False, band=(150, 40, 36), flag=None, oars=14, masts=0), Galley(1010, 600, 300, 20, v=20, seed=.4, turk=False, band=(206, 170, 90), flag=None, oars=12, masts=0)], over=[waves(600, 30)], cam=C("wide", "push"), gags=[("sfx", L0(124), "splash:1.6", .45)], name="n_los_barcos")
X(cut(125, "y se trabajaba"), CN9, "taller20", [cosa(gym20.yunque20, 700, 1045, TA, 1.10), pj("maestro_a", 640, 1005, TA, 78, "forja", 1.14), pj(K12("arn", 1), 1300, 1030, TA, 100, "limpia", 1.10, wp="hispana")], over=[chispas(720, 780, [a0(125, .5), a0(125, 1.4)])], key="interior", cam=C("full", "push"), gags=[("sfx", L0(125) + .5, "poste:.4", .5), snd(125, "espadas", "clash:.6", .4)], name="n_los_talleres")
X(L1(125), CN9, "taller20", [pj(K12("arn", 0), 520, 1030, TA, 72, "hammer", 1.10), pj(K12("arn", 3), 1000, 1035, TA, 88, "carry", 1.10), pj(K12("arn", 4), 1460, 1025, TA, 106, "fuelle20", 1.06)], key="interior", cam=C("full", "push"), top=[lab(960, 130, "bronce y madera", w(125, "bronce", dt=-.1), 66, box=True)], gags=[snd(125, "bronce", "poste:.4", .5)], name="n_bronce_y_madera")
X(L1(126), CN9, "taller20", [pj("escipion_j", 760, 1025, TA, 70, "give", 1.14, look=78), pj(K12("arn", 1), 1180, 1025, TA, 110, "manos", 1.10, look=104), pj(K12("arn", 4), 1560, 990, TA, 108, "idle", 1.04)], key="interior", cam=C("full", "push"), top=[lab(960, 130, "cada día", w(126, "día", dt=-.2), 72, box=True), src(*POL("10, 20"), w(126, "materiales", dt=-.2))], name="n_escipion_en_los_talleres")
X(L1(127), POL2, "parch", acts=[fc("polibio20", 480, 960, 650, 78, "talk")], over=[cover(1300, 520, ["Helénicas"], "Jenofonte", "siglo IV a. C.", w(127, "Jenofonte", dt=-.4), .03, 1.0)], key="paper", cam=C("wide", None), gags=[snd(127, "Jenofonte", "file:pop", .35)], name="n_jenofonte")
X(L1(128), CN9, "cnova20@golden", over=[humo(y=(330, 480), a=90), brillos(420, 620, 60), chispas(760, 520, [a0(128, z) for z in (.6, 1.8, 3.0)], s=.5), chispas(1160, 520, [a0(128, z) for z in (1.2, 2.4)], s=.5)], cam=C("wide", "push"), top=[bt(["«un taller de guerra»"], w(128, "taller", dt=-.1), 96, 180)], gags=[("sfx", L0(128) + z, "poste:.4", .35) for z in (.6, 1.2, 1.8, 2.4)], name="n_taller_de_guerra")
X(L1(129), -206, ("map", "ib20"), over=[zona("ib20", [(-9.0, 37.0), (-6.4, 36.2), (-2.0, 36.6), (-.3, 38.6), (.4, 40.6), (3.2, 42.4), (-1.6, 43.2), (-9.0, 43.0)], w(129, "perdido", dt=-.2), (176, 44, 40), 80)], cam=C("wide", "push"), top=[bt(["206 a. C."], a0(129, .1), 100, 170)], gags=[snd(129, "perdido", "drums:1.4", .5)], name="n_perdieron_hispania")
hostx(L1(130), "shrug", .88, 84, mouth="smile", name="n_no_solo_por_correr")
X(L1(131), CN9, "cnova20@morning", under=[mass("h200", 16, 3, CN, 200, 1720, 800, 960, 90, "idle", k=.55, march=True, vel=14)], cam=C("wide", "push"), top=[lab(960, 130, "mucho mejor preparado", w(131, "preparado", dt=-.7), 68, VERDE, box=True)], gags=[("sfx", L0(131), "march:5.6", .5)], name="n_mejor_preparado")


# ------------------------------------------------------------------ 132–155 las mulas de Mario
X(L1(132), NOW, "parch", over=[timeline(560, -230, -80, [(-209, "Escipión", a0(132, .05), True), (-104, "Mario", w(132, "cien", dt=0), True)], a0(132, .0), w(132, "años"))], key="paper", cam=C("wide", None), gags=[snd(132, "cien", "file:pop", .35)], name="m_cien_anos")
X(L1(133), MAR, "foro19@storm", [pj("senador", 620, 1035, "foro19", 78, "recula", 1.36, brow="fear"), pj("senador_b", 1280, 1035, "foro19", 102, "mourn", 1.34, brow="fear")], under=[mass("pleb", 11, 2, "foro19", 180, 1740, 780, 850, 90, "recula", k=.95)], cam=C("full", "push"), top=[carta(4, "Las mulas de Mario", a0(133, .0), None)], gags=[("sfx", L0(133), "thunder:1.6", .5)], name="m_roma_tiene_miedo")
X(cut(134, "han destrozado"), MAR, "norte23@overcast", [pj("rey_c", 960, 1040, NO_, 86, "proud", 1.0), pj(K12("cimb", 0), 480, 1010, NO_, 74, "idle", 1.06), pj(K12("cimb", 1), 1450, 1010, NO_, 106, "idle", 1.06)], under=[mass("cimb", 14, 2, NO_, 160, 1760, 680, 760, 90, "idle", k=.98)], cam=C("full", "push"), top=[lab(960, 125, "cimbrios y teutones", w(134, "cimbrios", dt=-.1), 68, box=True)], gags=[snd(134, "norte", "drums:1.4", .55)], name="m_cimbrios_y_teutones")
X(L1(134), -105, "norte23@storm", rush("cimb", 5, NO_, 360, 1560, 620, 1030, k=1.02, carry="charge", brow="angry", mouth="shout") + dead("c101", [(560, 860), (1380, 850)], NO_, 1), over=[polvo([(500, 1010, 120), (1400, 1010, 120)])], cam=C("full", "handheld"), gags=[("sfx", L0(134) + 2.6, "swords:2.6", .55), ("sfx", L0(134) + 2.8, "crowd:2.4", .5)], name="m_destrozan_ejercitos")
CU(L1(135), MAR, "mario", "camp18@overcast", 86, "refuse", .88, brow="angry", mouth="grim", name="m_muy_mal_caracter")
X(L1(136), MAR, "camp18@day", [pj("mario", 960, 1040, C8, 86, "proud", 1.32)], under=[mass("c101", 11, 1, C8, 260, 1660, 740, 746, 90, "idle", k=1.2)], cam=C("full", "push"), tags=[("Cayo Mario", "cónsul, 104 a. C.", wt(136, "Mario") - .1)], gags=[snd(136, "Mario", "drums:1", .5)], name="m_cayo_mario")
hostx(L1(137), "talk", .88, 84, brow="raised", name="m_suerte_inesperada")
X(L1(138), MAR, ("map", "cim23"), over=[ruta20("cim23", [(9.5, 55.0), (12, 50.5), (8.0, 47.6), (4.6, 45.0)], a0(138, -.6), 1.2), ruta20("cim23", [(4.6, 45.0), (2.6, 43.0), (.4, 41.6), (-3.2, 41.0)], w(138, "desvían", dt=-.1), 1.0), crossed(*mp("cim23", 9.2, 45.2), 60, w(138, "Italia", dt=0))], cam=C("wide", "push", None, (.45, .6)), gags=[snd(138, "enemigos", "march:2.4", .4), snd(138, "desvían", "file:pop", .35)], name="m_se_desvian_a_hispania")
X(L1(139), NOW, "parch", over=[sol22(a0(139, -.3), n=10), lab(960, 640, "tiempo", w(139, "tiempo", dt=-.2), 120, VERDE)], key="paper", cam=C("wide", None), gags=[snd(139, "tiempo", "file:ting", .4)], name="m_le_regalan_tiempo")
X(L1(140), MAR, "camp18@morning", [pj("mario", 620, 1040, C8, 74, "exige", 1.30, look=80, mouth="shout")], under=[mass("lgm", 9, 2, C8, 860, 1720, 720, 800, 90, "idle", k=1.2)], cam=C("full", "push"), gags=[("sfx", L0(140) + 1.5, "march:2.2", .4)], name="m_sabe_en_que_gastarlo")
X(L1(141), 100, "scrib", [tbl(960, 1035, 600, .95), fc("plutarco", 960, 1005, 590, 88, "write")], cam=C("full", "push"), key="interior", tags=[("Plutarco", "«Vida de Mario»", wt(141, "Plutarco") - .1)], name="m_plutarco")
X(cut(142, "marchas"), MAR, "llanura18@morning", rush("c101", 6, LL, 360, 1560, 680, 1035, k=1.02, sh=None, wp=None, mouth="o"), over=[polvo([(600, 1010, 110), (1320, 1010, 110)])], cam=C("full", "handheld"), gags=[("sfx", L0(142), "march:1.8", .55)], name="m_carreras")
X(L1(142), MAR, "camino22@golden", columna("c101", CM, 3, 4, 540, 1010, 300, start=1, s="s150"), cam=C("full", "push"), gags=[snd(142, "marchas", "march:2", .5)], name="m_marchas_larguisimas")
X(cut(143, "cada uno se"), MAR, "camino22@day", [pj(K12("c101", 1), 960, 1040, CM, 80, "carga22", 1.05, **PKS("s150"))], cam=C("full", "push"), top=[lab(960, 125, "1 · su propio equipaje", w(143, "equipaje", dt=-.5), 64, box=True)], gags=[snd(143, "equipaje", "poste:.5", .5)], name="m_su_equipaje")
X(L1(143), MAR, "camp18@golden", [cosa(olla23, 950, 1030, C8, 1.35), pj(K12("c101", 1), 760, 1035, C8, 70, "remueve23", 1.30, look=82, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "2 · su propia comida", w(143, "comida", dt=-.4), 64, box=True)], gags=[snd(143, "comida", "fire:1.4", .4)], name="m_su_comida")
X(L1(144), MAR, "camino22@day", [anda(K12("c101", 3), 960, 760, 960, 1035, CM, 1.12, **PKS("s150"))], cam=C("full", "push"), top=[src(*MARI, w(144, "espalda", dt=0))], gags=[("sfx", L0(144), "march:2", .45)], name="m_todo_a_la_espalda")
X(L1(145), MAR, "camino22@golden", columna("c101", CM, 4, 2, 700, 1040, 290, start=4, s="s150", br="focused"), cam=C("full", "push"), gags=[("sfx", L0(145), "march:3", .45)], name="m_sin_protestar")
X(L1(146), MAR, "camino22@golden", [mula(1230, 640, CM, x1=1360, g1=1020), anda(K12("c101", 0), 760, 640, 660, 1035, CM, 1.05, **PKS("s150"))], cam=C("full", "push"), top=[lab(960, 125, "las mulas de Mario", w(146, "mulas", dt=-.1), 78, box=True)], gags=[snd(146, "mulas", "gallop:1", .35)], name="m_mulas_de_mario")
CU(L1(147), 100, "plutarco", "scrib", 86, "shrug", .86, key="interior", name="m_otra_version")
X(L1(148), NUM2, "numancia20@morning", cam=C("wide", "push"), top=[lab(960, 140, "Numancia", w(148, "Numancia", dt=-.1), 92, box=True), bt(["134 a. C."], w(148, "Numancia", dt=.2), 70, 270)], gags=[snd(148, "Numancia", "drums:1", .45)], name="m_en_numancia")
X(cut(149, "tan sana"), NUM2, "camp18@day", [pj("emiliano", 480, 1035, C8, 72, "mira", 1.28, brow="raised", look=80), mula(1080, 1010, C8, 74, 1.35, carga=None), pj("mario_j", 1500, 1035, C8, 104, "proud", 1.26, mouth="smile")], cam=C("full", "push"), top=[lab(1470, 180, "Mario, de joven", w(149, "Mario", dt=-.1), 56, box=True)], gags=[snd(149, "mula", "gallop:.8", .3)], name="m_la_inspeccion")
X(L1(149), NUM2, "camp18@golden", [mula(960, 1030, C8, 66, 1.6, carga=None)], over=[brillos(300, 720, 40)], under=[mass("h133", 9, 1, C8, 300, 1620, 740, 746, 90, "mira", k=1.2)], cam=C("full", "push"), top=[lab(960, 125, "sana · dócil · fuerte", w(149, "sana", dt=-.1), 70, VERDE, box=True)], gags=[snd(149, "famosa", "file:ting", .4)], name="m_la_mula_famosa")
X(L1(150), NUM2, "camp18@day", [pj(K12("h133", 1), 560, 1035, C8, 76, "carga22", 1.24, **PKS("s150")), pj(K12("h133", 3), 1100, 1035, C8, 100, "rie23", 1.24, lado=-1, sh=None, wp=None), pj(K12("h133", 5), 1540, 1010, C8, 106, "rie23", 1.20, lado=-1, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "«¡mula de Mario!»", w(150, "mula", dt=-.3), 76, box=True)], gags=[snd(150, "broma", "crowd:1.4", .4)], name="m_medio_en_broma")
hostx(L1(151), "shrug", .90, 84, name="m_cual_es_la_verdadera")
X(L1(152), NOW, "parch", over=[cartel17(520, 480, "", "", a0(152, -.1)) if False else lambda pen, t, D: ([mini22(pen, 520 + (i % 4 - 1.5) * 96, 370 + i // 4 * 130 + 3 * math.sin(t * 5 + i), 38) for i in range(12)], pen.text((520, 804), "sus soldados", F("BOOKOSB.TTF", 60), fill=PAPER)), ico23("mula", 1380, 500, 230, a0(152, .2), "una mula", 60), lab(960, 480, "=", w(152, "mismo", dt=-.1), 200, RED_)], key="paper", cam=C("wide", None), gags=[snd(152, "mismo", "file:pop", .35)], name="m_dicen_lo_mismo")
X(L1(153), NOW, "parch", over=[ico23("leon", 960, 600, 250, a0(153, .1)), crossed(960, 580, 270, w(153, "león", dt=.05))], key="paper", cam=C("wide", "push"), gags=[snd(153, "león", "poste:.6", .55)], name="m_no_era_un_leon")
X(L1(154), NOW, "parch", over=[ico23("mula", 960, 640, 250, a0(154, -.1))], key="paper", cam=C("wide", "push"), top=[lab(640, 260, "una mula", w(154, "mula", dt=-.1), 100, VERDE)], gags=[snd(154, "mula", "file:ting", .4)], name="m_era_una_mula")
X(cut(155, "y sigue"), MAR, "camp18@day", [pj(K12("c101", 1), 560, 1035, C8, 76, "come23", 1.26, sh=None, wp=None, **CEBADA), pj(K12("c101", 3), 1300, 1035, C8, 98, "carga22", 1.26, **PKS("s150"))], cam=C("full", "push"), gags=[snd(155, "carga", "poste:.5", .5)], name="m_come_y_carga")
X(L1(155), MAR, "camino22@sunset", [mula(1180, 640, CM, x1=1300, g1=1000), anda(K12("c101", 2), 800, 640, 720, 1020, CM, 1.05, **PKS("s150"))], cam=C("full", "push"), gags=[snd(155, "sigue", "march:1.6", .5)], name="m_sigue_andando")
# ------------------------------------------------------------------ 156–177 la ración
X(L1(156), LAM, "camp18@golden", [cosa(olla23, 960, 850, C8, 1.9)], cam=C("full", "push"), top=[carta(5, "La ración", a0(156, .1), None)], gags=[("sfx", L0(156) + .2, "file:ting", .3), ("sfx", L0(156), "fire:2.2", .4)], name="r_carta")
X(L1(157), NOW, "parch", over=[ico23("trigo", 960, 520, 250, a0(157, .1), "trigo", 90)], key="paper", cam=C("wide", "push"), gags=[snd(157, "trigo", "file:pop", .4)], name="r_trigo")
X(L1(158), NOW, "parch", over=[ico23("pan", 420, 460, 230, w(158, "Pan", dt=0), "pan", 70), ico23("galleta", 960, 460, 230, w(158, "galleta", dt=-.1), "galleta dura", 70), ico23("gachas", 1500, 460, 230, w(158, "gachas", dt=-.1), "gachas", 70)], key="paper", cam=C("wide", None), gags=[snd(158, q, "file:pop", .35) for q in ("Pan", "galleta", "gachas")], name="r_pan_galleta_gachas")
X(cut(159, "una bebida"), NOW, "parch", over=[lab(960, 170, "y además…", a0(159, .05), 70), ico23("tocino", 560, 460, 280, w(159, "tocino", dt=-.1), "tocino", 76), ico23("queso", 1360, 460, 280, w(159, "queso", dt=-.1), "queso", 76)], key="paper", cam=C("wide", None), gags=[snd(159, q, "file:pop", .35) for q in ("tocino", "queso")], name="r_tocino_y_queso")
X(L1(159), LAM, "camp18@day", [pj(K12("l120", 2), 960, 1040, C8, 86, "bebe23", 1.36, sh=None, wp=None, at=1.3), pj(K12("l120", 4), 1480, 1000, C8, 108, "rie23", 1.24, lado=-1, sh=None, wp=None)], cam=C("full", "push"), gags=[snd(159, "torcer", "splash:.6", .35)], name="r_torcer_la_cara")
X(L1(160), NOW, "parch", over=[ico23("posca", 600, 480, 300, a0(160, -.1)), lab(1240, 420, "posca", w(160, "posca", dt=-.1), 150, RED_), lab(1240, 600, "agua + vinagre", w(160, "posca", dt=.2), 70)], key="paper", cam=C("wide", None), gags=[snd(160, "posca", "file:ting", .4)], name="r_posca")
CU(L1(161), LAM, "adriano", "camp18@day", 86, "proud", .84, name="r_un_emperador")
X(cut(162, "cuenta"), NOW, "parch", over=[cover(760, 520, ["Historia", "Augusta"], "biografías", "leer con cuidado", a0(162, .05), -.03, 1.0), lab(1360, 480, "¡cuidado!", w(162, "cuidado", dt=-.1), 84, RED_)], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(162) + .1, "file:pop", .3), snd(162, "cuidado", "drums:.6", .4)], name="r_historia_augusta")
X(L1(162), LAM, "camp18@golden", [pj("adriano_m", 960, 1040, C8, 86, "tocino23", 1.32), pj(K12("l120", 1), 480, 1015, C8, 76, "come23", 1.24, sh=None, wp=None, look=84, **TRIGO), pj(K12("l120", 5), 1460, 1015, C8, 104, "tocino23", 1.24, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "Adriano, con la tropa", w(162, "Adriano", dt=-.1), 64, box=True)], gags=[snd(162, "tropa", "crowd:1", .35)], name="r_adriano_come_con_la_tropa")
X(L1(163), NOW, "parch", over=[ico23(k, x, 460, 220, w(163, q, dt=-.05), s, 70) for k, x, q, s in (("tocino", 420, "Tocino", "tocino"), ("queso", 960, "queso", "queso"), ("posca", 1500, "vinagre", "vinagre"))], key="paper", cam=C("wide", None), top=[src(*HA, w(163, "vinagre", dt=.1), y=1000)], gags=[snd(163, q, "file:pop", .3) for q in ("Tocino", "queso", "vinagre")], name="r_tocino_queso_vinagre")
X(L1(164), LAM, "galilea22@day", [anda("adriano_m", 960, 660, 960, 1035, "galilea22", 1.12)] + [anda(K12("l120", i), x0, 620, x1, 980, "galilea22", 1.0, wp="pilum") for i, x0, x1 in ((1, 820, 520), (4, 1100, 1420))], cam=C("full", "push"), top=[lab(960, 125, "20 millas con armadura", w(164, "veinte", dt=-.1), 66, box=True)], gags=[("sfx", L0(164), "march:3.8", .5)], name="r_veinte_millas")
X(L1(165), NOW, "parch", over=[lab(960, 480, "un banquete", a0(165, -.9), 150), crossed(960, 480, 230, w(165, "banquete", dt=-.1))], key="paper", cam=C("wide", None), gags=[snd(165, "banquete", "poste:.4", .45)], name="r_no_un_banquete")
X(L1(166), LAM, "camp18@golden", [pj(K12("l120", 1), 960, 1040, C8, 86, "come23", 1.36, sh=None, wp=None, **TRIGO)], over=[], cam=C("full", "push"), top=[lab(960, 125, "combustible", w(166, "combustible", dt=-.1), 92, VERDE, box=True)], gags=[snd(166, "combustible", "fire:1", .4)], name="r_era_combustible")
X(L1(167), REC, "camp18@overcast", [*sleeper(720, 890, 640, K12("enf7", 3)), pj(K12("leg70t", 2), 1440, 1030, C8, 106, "mira", 1.22, brow="worried")], cam=C("full", "push"), gags=[snd(167, "enfermo", "drums:1", .4)], name="r_si_esta_enfermo")
X(L1(168), REC, "camp18@fog", [pj(K12("enf7", i), x, g, C8, p_, a_, 1.20) for i, x, g, p_, a_ in ((0, 400, 1010, 76, "enfermo22"), (2, 960, 1040, 90, "hurt"), (4, 1500, 1010, 104, "enfermo22"))], cam=C("full", "push"), top=[lab(960, 125, "mataba sin espada", w(168, "mataba", dt=-.1), 72, RED_, box=True)], gags=[("sfx", L0(168), "wind:4", .4)], name="r_mataba_sin_espada")
CU(L1(169), TAR, "vegecio", "scrib", 86, "point", .86, key="interior", name="r_vegecio_insiste")
X(L1(170), REC, "pantano23@overcast", [pj("cent69", 960, 1040, PA_, 86, "refuse", 1.08, brow="angry")], cam=C("full", "push"), top=[lab(960, 125, "junto a un pantano, no", w(170, "pantano", dt=-.4), 66, RED_, box=True)], gags=[("sfx", L0(170), "wind:1.8", .35)], name="r_ni_pantanos")
X(L1(171), REC, "pantano23@overcast", [pj(K12("leg70t", 1), 760, 1035, PA_, 82, "bebe23", 1.08, at=1.2)], cam=C("full", "push"), top=[lab(960, 125, "agua mala = veneno", w(171, "veneno", dt=-.6), 72, RED_, box=True), src(*VEG("3, 2"), w(171, "veneno", dt=0))], gags=[snd(171, "agua", "splash:.8", .4), snd(171, "veneno", "drums:1", .5)], name="r_ni_agua_mala")
X(L1(172), REC, "camino22@dawn", columna("leg70", CM, 3, 4, 540, 1000, 300, start=5), cam=C("full", "push"), top=[lab(960, 125, "antes del calor", w(172, "antes", dt=-.1), 70, box=True)], gags=[("sfx", L0(172), "march:4", .45)], name="r_andar_al_amanecer")
hostx(L1(173), "talk", .90, 84, brow="raised", name="r_parece_escrita_ayer")
X(L1(174), NOW, "parch", over=[ico23("corre", 520, 480, 270, w(174, "ejercicio", dt=-.1), "ejercicio diario", 66, VERDE), ico23("medicina", 1400, 480, 250, w(174, "medicinas", dt=-.1), "medicinas", 66), lab(960, 480, ">", w(174, "medicinas", dt=.2), 220, RED_)], key="paper", cam=C("wide", None), top=[src(*VEG("3, 2"), w(174, "sano", dt=-.1), y=1000), lab(960, 150, "según los expertos", w(174, "expertos", dt=-.1), 60)], gags=[snd(174, "ejercicio", "file:pop", .35), snd(174, "medicinas", "file:pop", .35)], name="r_ejercicio_o_medicinas")
hostx(L1(175), "offer", .88, 84, name="r_tenemos_las_piezas")
X(L1(176), NOW, "parch", over=[ico23("cruce", 300, 470, 170, w(176, "Peso", dt=0), "peso", 62), ico23("corre", 740, 470, 190, w(176, "repetición", dt=-.1), "repetición", 62), ico23("cama", 1180, 470, 190, w(176, "descanso", dt=-.1), "descanso", 62), ico23("pan", 1620, 470, 180, w(176, "comida", dt=-.1), "comida", 62)], key="paper", cam=C("wide", None), gags=[snd(176, q, "file:pop", .35) for q in ("Peso", "repetición", "descanso", "comida")], name="r_las_cuatro_piezas")
X(L1(177), GER, "gergovia23@overcast", under=[mass("leg54", 14, 2, GE, 200, 1720, 800, 900, 90, "idle", k=.98)], cam=C("full", "push"), gags=[("sfx", L0(177) + 1.6, "drums:2", .5)], name="r_puesto_a_prueba")
# ------------------------------------------------------------------ 178–226 Gergovia
X(L1(178), GER, "gergovia23@morning", cam=C("wide", "push"), top=[carta(6, "Gergovia", a0(178, .1), None), bt(["52 a. C."], w(178, "dos", dt=0), 100, 420)], gags=[("sfx", L0(178) + .2, "file:ting", .3), snd(178, "dos", "drums:1.2", .5)], name="g_carta")
X(L1(179), GER, "gergovia23@day", [pj("cesar_g", 700, 1040, GE, 80, "look_far", 1.10, wp=None)], cam=C("full", "push"), tags=[("Julio César", "campaña de las Galias", wt(179, "Julio") - .1)], top=[lab(1320, 130, "Gergovia", w(179, "Gergovia", dt=-.1), 70, box=True)], name="g_cesar_frente_a_gergovia")
X(L1(180), GER, "camp18@night", [pj("cesar_g", 700, 1040, C8, 78, "escucha", 1.30, wp=None), pj("eporedo", 1240, 1040, C8, 104, "tale", 1.28, brow="fear")], over=[torches([(420, 700, 18), (1500, 700, 18)]), glow(960, 860, 460, 50)], cam=C("full", "push"), top=[lab(960, 125, "casi medianoche", w(180, "medianoche", dt=-.2), 68, box=True)], gags=[("sfx", L0(180), "night:3", .4), snd(180, "terrible", "drums:1.2", .5)], name="g_noticia_a_medianoche")
X(L1(181), GER, "trigal22@night", under=[mass("edu", 14, 4, "trigal22", 220, 1700, 640, 920, 90, "idle", k=.95, march=True, vel=10)], cam=C("full", "push"), top=[counter(960, 135, 0, 10000, a0(181, .0), w(181, "mil", dt=.1), 110, suf=" eduos", box=True), src(*GAL("7, 37-40"), w(181, "eduos", dt=0))], gags=[("sfx", L0(181), "march:3.6", .5)], name="g_diez_mil_eduos")
X(L1(182), GER, "trigal22@night", [pj("litavico", 960, 1040, "trigal22", 86, "exige", 1.10, mouth="shout")], under=[mass("edu", 11, 1, "trigal22", 220, 1700, 740, 746, 90, "huelga23", k=.95, wp=None, sh=None)], over=[torches([(360, 720, 16), (1580, 720, 16)])], cam=C("full", "push"), top=[lab(960, 125, "Litavico los ha engañado", w(182, "engañado", dt=-.3), 64, RED_, box=True)], gags=[snd(182, "engañado", "crowd:1.8", .5)], name="g_su_jefe_los_engana")
CU(L1(183), GER, "cesar_g", "camp18@night", 88, "refuse", .88, brow="angry", name="g_no_pierde_un_momento")
X(L1(184), GER, "camino22@night", columna("leg54", CM, 4, 4, 520, 1020, 290, pk=False), over=[torches([(300, 620, 14), (1620, 620, 14)])], cam=C("full", "push"), top=[lab(960, 125, "4 legiones, sin equipaje", w(184, "cuatro", dt=-.1), 66, box=True)], gags=[("sfx", L0(184), "march:4.6", .55)], name="g_cuatro_legiones")
X(L1(185), GER, "camino22@night", [Rider3("cesar_g", 700, 1000, H12(CM, 1000, .92), 68, "walk", wp=None, look="cam", coat="white", cloth=(150, 36, 44), hz=_hz(CM), mouth="talk"), anda(K12("leg54", 1), 1180, 760, 1300, 1035, CM, 1.02), anda(K12("leg54", 4), 1380, 700, 1620, 980, CM, 1.0)], cam=C("full", "push"), gags=[("sfx", L0(185), "march:3", .4)], name="g_que_no_se_desanimen")
X(L1(186), GER, ("map", "gerg23"), over=[punto("gerg23", 3.12, 45.71, "Gergovia", -9, 60, dx=-230, dy=8), ruta20("gerg23", [(3.12, 45.71), (3.2, 45.95), (3.36, 46.16)], a0(186, .1), 1.4)], cam=C("full", "push", None, (.44, .56)), top=[lab(960, 130, "25 millas", w(186, "veinticinco", dt=-.1), 90, box=True)], gags=[("sfx", L0(186), "march:2.4", .45)], name="g_mapa_veinticinco_millas")
X(L1(187), GER, "camino22@dawn", columna("leg54", CM, 3, 4, 620, 1040, 300, start=5, pk=False, sweat=True), cam=C("full", "push"), top=[counter(960, 135, 0, 37, a0(187, .1), w(187, "siete", dt=.1), 110, suf=" km", box=True)], gags=[("sfx", L0(187), "march:2.2", .5)], name="g_treinta_y_siete_km")
X(L1(188), GER, "trigal22@morning", [pj("cesar_g", 560, 1040, "trigal22", 72, "offer", 1.10, wp=None, look=80), pj(K12("edu", 0), 1120, 1030, "trigal22", 102, "rinde", 1.04, wp=None, sh=None), pj(K12("edu", 4), 1520, 1000, "trigal22", 108, "rinde", 1.02, wp=None, sh=None)], under=[mass("edu", 9, 2, "trigal22", 860, 1740, 700, 780, 90, "idle", k=.95)], cam=C("full", "push"), top=[lab(960, 125, "sin una batalla", w(188, "batalla", dt=-.4), 70, VERDE, box=True)], gags=[snd(188, "Alcanzan", "march:1.2", .4)], name="g_detenerlos_sin_batalla")
X(L1(189), GER, "trigal22@golden", [pj(K12("leg54", i), x, g, "trigal22", p_, "cheer", 1.05, sh=None, wp=None) for i, x, g, p_ in ((1, 500, 1010, 78), (2, 960, 1040, 90), (5, 1420, 1010, 102))], cam=C("full", "push"), gags=[("sfx", L0(189), "crowd:1.2", .5)], name="g_mision_cumplida")
X(L1(190), GER, "trigal22@bluehour", [pj(K12("leg54", 2), 1460, 1030, "trigal22", 104, "yawn", 1.05, sh=None, wp=None), *sleeper(620, 860, 520, K12("leg54t", 1))], cam=C("full", "push"), name="g_a_dormir")
X(L1(191), GER, "camp18@night", [pj("cesar_g", 960, 1040, C8, 86, "alza23", 1.32, wp=None)], over=[torches([(420, 700, 18), (1500, 700, 18)])], cam=C("full", "push"), top=[lab(960, 125, "3 horas", w(191, "tres", dt=-.1), 110, RED_, box=True)], gags=[snd(191, "tres", "drums:1", .55)], name="g_tres_horas")
X(L1(192), GER, "trigal22@night", [*sleeper(420, 830, 460, K12("leg54t", 1)), *sleeper(1080, 880, 520, K12("leg54t", 3)), pj(K12("leg54", 4), 1400, 850, "trigal22", 108, "guard", .98, wp="pilum")], cam=C("full", "push"), gags=[("sfx", L0(192), "night:2.6", .5)], name="g_tres_horas_de_descanso")
X(L1(193), GER, "trigal22@night", [pj("cent54" if "cent54" in CASTX else "cent36", 520, 1035, "trigal22", 72, "exige", 1.08, mouth="shout", look=80), pj(K12("leg54t", 1), 1040, 1035, "trigal22", 96, "ata22", 1.08, levanta=.6), pj(K12("leg54", 3), 1500, 1010, "trigal22", 104, "yawn", 1.02, sh=None, wp=None)] if False else [pj(K12("leg54c", 0), 520, 1035, "trigal22", 72, "exige", 1.08, mouth="shout", look=80), pj(K12("leg54t", 1), 1040, 1035, "trigal22", 96, "ata22", 1.08, levanta=.6), pj(K12("leg54", 3), 1500, 1010, "trigal22", 104, "yawn", 1.02, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "¡en pie!", w(193, "pie", dt=-.1), 92, RED_, box=True)], gags=[("sfx", L0(193), "tuba:1.4", .5)], name="g_en_pie")
X(L1(194), GER, ("map", "gerg23"), over=[punto("gerg23", 3.12, 45.71, "Gergovia", -9, 60, dx=-230, dy=8), ruta20("gerg23", [(3.36, 46.16), (3.2, 45.95), (3.12, 45.71)], a0(194, .05), .9)], cam=C("full", "push", None, (.44, .56)), gags=[("sfx", L0(194), "march:1.2", .5)], name="g_hay_que_volver")
X(L1(195), GER, "camino22@night", [Rider3(K12("cav54", i), x, g, H12(CM, g, .92), 80, "gallop", look="cam", coat=c_, cloth=(150, 60, 50), hz=_hz(CM), route=[(960 + (x - 960) * .3, 560), (x, g)], seed=.3 * i) for i, x, g, c_ in ((0, 600, 1010, "bay"), (1, 1320, 1010, "black"))], over=[polvo([(560, 1010, 130), (1360, 1010, 130)])], cam=C("full", "handheld"), gags=[("sfx", L0(195), "gallop:2.6", .6)], name="g_jinetes_al_galope")
X(L1(196), GER, "camino22@night", [pj(K12("cav54", 0), 1160, 1040, CM, 102, "tale", 1.10, brow="fear", mouth="shout", sh=None, wp=None), pj("cesar_g", 680, 1040, CM, 78, "escucha", 1.10, wp=None, brow="worried")], cam=C("full", "push"), top=[lab(960, 125, "¡han atacado el campamento!", w(196, "campamento", dt=-.1), 58, RED_, box=True)], gags=[snd(196, "atacado", "drums:1.2", .55)], name="g_han_atacado")
X(cut(197, "y los galos"), GER, "fuerte23@night", muralla23((260, 520, 780, 1040, 1300, 1560), "leg54", wp="pilum"), over=[torches([(300, 600, 14), (1640, 600, 14)])], cam=C("full", "push", None, (.5, .36)), top=[lab(960, 125, "solo 2 legiones", w(197, "dos", dt=-.1), 78, box=True)], gags=[("sfx", L0(197), "crowd:2.4", .4)], name="g_dos_legiones")
X(cut(197, "contra"), GER, "gergovia23@night", rush("arv", 7, GE, 300, 1620, 640, 1040, k=1.02, carry="charge", brow="angry", mouth="shout"), over=[polvo([(500, 1010, 130), (1420, 1010, 130)])], cam=C("full", "handheld"), top=[lab(960, 125, "hombres frescos, sin parar", w(197, "frescos", dt=-.3), 64, RED_, box=True)], gags=[("sfx", L0(197) + 3, "march:2.6", .55), ("sfx", L0(197) + 3, "crowd:2.6", .5)], name="g_hombres_frescos")
X(L1(197), GER, "fuerte23@night", muralla23((300, 640, 980, 1320, 1640), "leg54", start=3, wp="gladius", sweat=True, eyes="half"), over=[rain14(16, a0(197, 5.2), L1(197), (240, 1700, 300, 520), ("flecha",), 5, x0=(-300, 700), y0=(500, 900)), torches([(300, 600, 14), (1640, 600, 14)])], under=[mass("arv", 13, 2, FU, 160, 1760, 860, 960, 270, "idle", k=.95, march=True, vel=10)], cam=C("wide", "push"), top=[lab(960, 125, "sin relevo", w(197, "releve", dt=-.5), 80, RED_, box=True)], gags=[("sfx", L0(197) + 5.4, "arrows:1.6", .5), ("sfx", L0(197) + 6, "swords:2.4", .45)], name="g_nadie_los_releva")
X(L1(198), GER, "camino22@night", columna("leg54", CM, 4, 3, 560, 1050, 300, start=2, pk=False, run=True, mouth="open"), cam=C("full", "handheld"), gags=[("sfx", L0(198), "march:2", .6)], name="g_aprietan_el_paso")
X(L1(199), GER, "gergovia23@dawn", under=[mass("leg54", 14, 4, GE, 260, 1660, 720, 960, 270, "idle", k=.95, march=True, vel=12)], cam=C("full", "push"), top=[lab(960, 125, "antes de que salga el sol", w(199, "antes", dt=-.1), 66, box=True), src(*GAL("7, 41"), w(199, "sol", dt=0))], gags=[("sfx", L0(199), "march:2.6", .5)], name="g_de_vuelta")
hostx(L1(200), "point", .96, 84, name="g_haz_la_cuenta")
X(L1(201), NOW, "parch", over=[lab(560, 330, "37 km", a0(201, .1), 110), lab(960, 330, "+", a0(201, .3), 110), lab(1360, 330, "37 km", a0(201, .5), 110), counter(960, 600, 0, 74, w(201, "setenta", dt=-.2), w(201, "cuatro", dt=.2), 210, pre="≈ ", suf=" km", col=RED_), lab(960, 860, "en poco más de un día", w(201, "poco", dt=-.1), 64)], key="paper", cam=C("wide", None), gags=[snd(201, "setenta", "file:pop", .4), snd(201, "día", "drums:.8", .4)], name="g_setenta_y_cuatro_km")
X(L1(202), GER, "camino22@dawn", [pj(K12("leg54", 2), 960, 1040, CM, 86, "idle", 1.16, wp="pilum", dirt=True, brow="worried", sweat=True)], cam=C("full", "push"), gags=[snd(202, "armas", "clash:.5", .5)], name="g_con_armas")
X(L1(203), NOW, "parch", over=[ico23("cama", 960, 450, 260, a0(203, .0)), lab(960, 800, "solo 3 horas", w(203, "tres", dt=-.1), 100, RED_)], key="paper", cam=C("wide", None), gags=[snd(203, "tres", "file:pop", .35)], name="g_solo_tres_horas")
X(L1(204), GER, "fuerte23@dawn", cam=C("full", "push", None, (.5, .36)), under=muralla23((420, 760, 1100, 1440), "leg54", wp=None, sh=None, act="mourn"), gags=[("sfx", L0(204), "wind:3", .4)], name="g_desde_el_muro")
X(L1(205), GER, "puerta22@dawn", [pj(K12("leg54", i), x, g, "puerta22", p_, "rguard", 1.05, wp="pilum") for i, x, g, p_ in ((1, 460, 1015, 78), (4, 960, 1040, 90), (6, 1460, 1015, 102))], cam=C("full", "push"), gags=[("sfx", L0(205), "clash:.6", .35)], name="g_tambien_legionarios")
X(L1(206), GER, "parch", acts=[fc(K12("leg54", 2), 560, 960, 640, 80, "idle", wp="pilum"), fc(K12("leg54", 5), 1360, 960, 640, 100, "idle", wp="pilum")], over=[lab(960, 480, "=", w(206, "mismo", dt=-.1), 200, RED_), lab(560, 170, "los que marchan", a0(206, -.1), 56), lab(1360, 170, "los del muro", a0(206, .1), 56)], key="paper", cam=C("wide", None), gags=[snd(206, "mismo", "file:pop", .35)], name="g_mismo_entrenamiento")
X(L1(207), GER, "puerta22@dawn", [pj(K12("leg54", 1), 520, 1015, "puerta22", 78, "jadea23", 1.05, sh=None, wp=None), pj(K12("leg54", 4), 1000, 1040, "puerta22", 90, "hurt", 1.05, sh=None, wp=None), pj(K12("leg54", 6), 1480, 1015, "puerta22", 104, "sentado", 1.02, sh=None, wp=None, eyes="closed")], cam=C("full", "push"), top=[lab(960, 125, "agotados", w(207, "agotados", dt=-.1), 88, RED_, box=True)], gags=[snd(207, "agotados", "drums:1", .5)], name="g_estaban_agotados")
hostx(L1(208), "shrug", 1.02, 86, brow="raised", name="g_por_que")
X(L1(209), NOW, "parch", over=[relevo23(a0(209, .1), sin=True), lab(960, 860, "nadie detrás", w(209, "nadie", dt=-.1), 88, RED_)], key="paper", cam=C("wide", None), gags=[snd(209, "nadie", "swords:1.4", .4)], name="g_nadie_detras")
hostx(L1(210), "talk", .88, 84, mouth="smile", name="g_otro_secreto")
CU(L1(211), GER, K12("leg54", 4), "puerta22@day", 86, "proud", .84, wp=None, sh=None, name="g_no_solo_dentro")
X(L1(212), NOW, "parch", over=[relevo23(a0(212, -.1), y=440), lab(960, 950, "el turno", w(212, "turno", dt=-.1), 96, VERDE)], key="paper", cam=C("wide", None), gags=[snd(212, "turno", "march:1", .5)], name="g_el_turno")
X(L1(213), GER, "llanura18@day", [pj(K12("leg54", 1), 520, 1015, LL, 82, "jadea23", 1.05, sh=None, wp=None), anda(K12("leg54", 5), 1180, 800, 1060, 1035, LL, 1.08, wp="gladius")], under=[mass("leg54", 9, 1, LL, 360, 1560, 760, 766, 90, "idle", k=.95)], cam=C("full", "push"), top=[lab(960, 125, "alguien detrás", w(213, "alguien", dt=-.1), 74, VERDE, box=True)], gags=[snd(213, "ocupar", "march:1.2", .5)], name="g_alguien_ocupa_tu_sitio")
X(L1(214), GER, "gergovia23@overcast", cam=C("wide", "push"), gags=[("sfx", L0(214), "drums:1.8", .5)], name="g_quedo_muy_claro")
X(cut(215, "y pelearon"), GER, "ladera23@day", rush("leg54", 7, LD, 320, 1600, 1040, 640, k=1.0, carry="charge"), over=[polvo([(520, 1000, 110), (1400, 1000, 110)])], cam=C("full", "handheld"), top=[lab(960, 125, "cuesta arriba, corriendo", w(215, "corriendo", dt=-.1), 66, box=True)], gags=[("sfx", L0(215), "march:3.6", .6), ("sfx", L0(215) + 1, "crowd:2.4", .45)], name="g_suben_corriendo")
X(L1(215), GER, "ladera23@day", lucha(LD, w(215, "pelearon", dt=.1), 0, a="arv", b="leg54", wa="gala", wb="gladius", step=.6, k=1.02), over=[polvo([(480, 1010, 100), (1440, 1010, 100)])], cam=C("full", "handheld"), gags=[("sfx", L0(215) + 3.9, "swords:2.4", .6)], name="g_pelean_demasiado")
X(cut(216, "estaban"), GER, "tienda_rom", [tbl(960, 1035, 600, .95), fc("cesar_g", 960, 1005, 590, 88, "write")], cam=C("full", "push"), key="interior", name="g_cesar_lo_escribe")
X(cut(216, "no podían"), GER, "ladera23@overcast", [pj(K12("leg54", 2), 560, 1030, LD, 78, "jadea23", 1.05, sh=None, wp=None), pj(K12("leg54", 6), 1000, 1040, LD, 90, "sudor", 1.06, sh=None, wp="gladius"), pj(K12("leg54", 1), 1460, 1020, LD, 104, "jadea23", 1.03, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "agotados por la carrera", w(216, "agotados", dt=-.1), 66, RED_, box=True)], gags=[("sfx", L0(216) + 2.4, "wind:2.4", .35)], name="g_agotados_por_la_carrera")
X(L1(216), GER, "ladera23@overcast", rush("arv", 6, LD, 340, 1580, 560, 1030, k=1.02, carry="charge", brow="angry", mouth="shout"), cam=C("full", "handheld"), top=[src(*GAL("7, 48"), w(216, "resistir", dt=0))], gags=[("sfx", L0(216) + 5.4, "crowd:2.4", .55), ("sfx", L0(216) + 5.6, "march:2.4", .5)], name="g_galos_recien_llegados")
X(L1(217), NOW, "parch", over=[fila23(140, 230, 330, 74, a0(217, .1), 1.8, e=24), counter(960, 180, 0, 700, a0(217, .2), w(217, "setecientos", dt=.3), 130, pre="casi ", col=RED_)], key="paper", cam=C("wide", None), gags=[snd(217, "setecientos", "drums:1.4", .5)], name="g_casi_setecientos")
X(L1(218), GER, "ladera23@sunset", dead("leg54c", [(380, 780), (760, 860), (1160, 790), (1500, 870)], LD, 0, 1.0), cam=C("full", "push"), top=[lab(960, 125, "46 centuriones", w(218, "cuarenta", dt=-.1), 88, RED_, box=True), src(*GAL("7, 51"), w(218, "centuriones", dt=0))], gags=[snd(218, "cayeron", "poste:.7", .5), ("sfx", L0(218), "wind:2.4", .4)], name="g_cuarenta_y_seis_centuriones")
X(L1(219), NOW, "parch", over=[relevo23(a0(219, -1.5), sin=True), lab(960, 850, "sin relevo, como cualquiera", w(219, "Sin", dt=0), 76, RED_)], key="paper", cam=C("wide", None), gags=[snd(219, "cansaba", "drums:1.2", .5)], name="g_sin_relevo")
hostx(L1(220), "point", .92, 84, mouth="smile", name="g_te_toca_a_ti")
X(L1(221), NOW, "camino22@day", [mula(1240, 1010, CM, 108, 1.05), pj("host", 760, 1035, CM, 84, "offer", 1.10, mouth="smile")], cam=C("full", "push"), top=[lab(960, 125, "auténtica mula de Mario", w(221, "auténtica", dt=-.1), 64, box=True)], gags=[snd(221, "mula", "gallop:.8", .3)], name="g_autentica_mula")
X(L1(222), NOW, "camp18@golden", [cosa(olla23, 1010, 1030, C8, 1.35), pj("host", 820, 1035, C8, 78, "remueve23", 1.30, mouth="smile", look=84)], cam=C("full", "push"), gags=[("sfx", L0(222), "fire:2", .35)], name="g_repartir_la_racion")
X(L1(223), NOW, "estudio23", [pj("host", 420, 1035, "estudio23", 76, "point", 1.05, mouth="smile")], cam=C("wide", "push"), key="interior", top=[sub_card, ico23("trigo", 1440, 740, 120, w(223, "trigo", dt=-.1)), lab(1660, 720, "× 2", w(223, "doble", dt=-.1), 100, VERDE, box=True)], gags=[snd(223, "suscriban", "file:ting", .4), snd(223, "doble", "file:pop", .35)], name="g_suscribete")
X(L1(224), NOW, "camp18@overcast", [pj("amigo", 960, 1040, C8, 88, "come23", 1.34, animo="mal", **CEBADA)], cam=C("full", "push"), top=[lab(960, 125, "cebada", w(224, "cebada", dt=-.1), 92, RED_, box=True)], gags=[snd(224, "cebada", "poste:.4", .45)], name="g_para_los_que_no")
hostx(L1(225), "shrug", .90, 84, mouth="smirk", name="g_es_la_tradicion")
X(cut(226, "que cruzamos"), REC, "camino22@day", [pj("tiro_a", 960, 1040, CM, 84, "ata22", 1.22, sh=None, wp=None, levanta=1.7)], cam=C("full", "push"), gags=[snd(226, "correas", "chop:.4", .35)], name="g_ajustate_las_correas")
X(L1(226), LAM, ("map", "mun23"), over=[ruta20("mun23", [(3.1, 45.7), (5.0, 43.2), (6.0, 39.6), (6.26, 35.6)], w(226, "cruzamos", dt=0), 1.2)], cam=C("full", "push", None, (.36, .56)), gags=[snd(226, "mar", "splash:1.2", .45)], name="g_cruzamos_el_mar")


# ------------------------------------------------------------------ 227–256 Lambaesis
X(L1(227), LAM, "lamb23@morning", cam=C("wide", "push"), top=[carta(7, "Lambaesis", a0(227, .1), None), bt(["128 d. C."], w(227, "veintiocho", dt=0), 100, 150)], gags=[("sfx", L0(227) + .2, "file:ting", .3)], name="l_carta")
X(cut(228, "en la base"), LAM, ("map", "afr23"), over=[punto("afr23", 6.26, 35.49, "Lambaesis", w(228, "Lambaesis", dt=-.1), 72), pls(*pt("afr23", 6.26, 35.49), w(228, "Lambaesis", dt=0))], cam=C("full", "push", None, (.46, .52)), gags=[snd(228, "Lambaesis", "file:pop", .35)], name="l_mapa_lambaesis")
X(L1(228), LAM, "lamb23@day", under=[mass("l120", 14, 2, LB, 200, 1720, 760, 850, 90, "idle", k=.98)], cam=C("full", "push"), top=[lab(960, 125, "legión III Augusta", w(228, "legión", dt=-.3), 68, box=True)], gags=[("sfx", L0(228) + 2.6, "march:2", .45)], name="l_la_base")
X(L1(229), LAM, "lamb23@day", [pj("catulino", 620, 1035, LB, 78, "escucha" if False else "proud", 1.10), pj(K12("l120", 1), 1300, 1035, LB, 102, "salute", 1.06)], cam=C("full", "push"), top=[lab(960, 125, "un invitado especial", w(229, "invitado", dt=-.1), 66, box=True)], gags=[snd(229, "invitado", "tuba:1.4", .45)], name="l_invitado_especial")
X(L1(230), LAM, "lamb23@day", [anda("adriano", 960, 700, 960, 1035, LB, 1.14)], under=[mass("l120", 6, 1, LB, 240, 640, 760, 766, 90, "idle", k=.98), mass("l120", 6, 1, LB, 1280, 1680, 760, 766, 90, "idle", k=.98, start=3)], cam=C("full", "push"), tags=[("Adriano", "emperador, 117-138 d. C.", wt(230, "Adriano") - .1)], gags=[snd(230, "Adriano", "drums:1.2", .5)], name="l_adriano")
CU(L1(231), LAM, "adriano", "lamb23@day", 86, "salute", .86, name="l_no_solo_saluda")
X(cut(232, "después"), LAM, "lamb23@day", [pj("adriano", 460, 1040, LB, 72, "look_far", 1.12), jin_e(K12("cv128", 0), 1000, 640, LB, x1=1060, g1=900, gait="gallop", wp="hasta"), jin_e(K12("cv128", 1), 1300, 620, LB, x1=1560, g1=980, gait="gallop", wp="hasta", coat="black", seed=.4)], cam=C("full", "push"), gags=[("sfx", L0(232), "gallop:2", .5)], name="l_observa_los_ejercicios")
X(L1(232), LAM, "lamb23@golden", [pj("adriano", 960, 1040, LB, 86, "talk", 1.04)], under=[mass("aux128", 7, 2, LB, 220, 760, 720, 800, 90, "escucha", k=.98), mass("l120", 7, 2, LB, 1160, 1700, 720, 800, 90, "escucha", k=.98)], cam=C("full", "push"), top=[lab(960, 125, "una por una", w(232, "una", dt=-.1), 70, box=True)], name="l_habla_a_las_unidades")
X(L1(233), LAM, "lamb23@day", [Prop3(1140, 1010, H12(LB, 1010, .95), lambda rig, t: columna23(rig, t, min(1, .35 + t * .12))), pj("cantero", 760, 1035, LB, 66, "cincela23", 1.08, look=80)], cam=C("full", "push"), top=[src(*INS, w(233, "piedra", dt=0))], gags=[("sfx", L0(233) + z, "poste:.25", .4) for z in (.3, .8, 1.3, 1.8, 2.3)], name="l_grabar_sus_palabras")
X(L1(234), NOW, "parch", over=[puesto22(Prop3(960, 900, 800, lapida23), a0(234, -.1))], key="paper", cam=C("wide", "push"), top=[lab(960, 130, "lo que ha llegado", w(234, "llegado", dt=-.4), 66)], gags=[snd(234, "piedra", "poste:.4", .4)], name="l_el_fragmento")
hostx(L1(235), "point", .92, 84, brow="raised", name="l_que_habia_visto")
SOLS = lambda k0=0, k=1.04: [pj(K12("sol", k0 + i), x, g, OB, p_, a_, k, **kw) for i, x, g, p_, a_, kw in ((1, 420, 1015, 74, "sillar23", dict(per=3.0)), (2, 960, 1040, 90, "sillar23", {}), (4, 1500, 1015, 106, "sillar23", dict(per=3.4)))]
X(L1(236), LAM, "obra23@day", SOLS(), under=[muro23(380, 1540, 730, 300, a0(236, .2), w(236, "día", dt=.2))], cam=C("full", "push"), top=[lab(960, 125, "en un solo día", w(236, "solo", dt=-.2), 84, VERDE, box=True)], gags=[("sfx", L0(236) + z, "poste:.4", .45) for z in (.4, 1.2, 2.0, 2.8)], name="l_un_muro_en_un_dia")
X(L1(237), NOW, "parch", over=[lab(560, 200, "otros", w(237, "Otros", dt=0), 80), lab(1360, 200, "ellos", w(237, "repartido", dt=-.2), 80, VERDE)] + [ico23("cama" if False else "pan", 0, 0, 0, 99)] * 0 + [lambda pen, t, D: [(pen.poly([(300 + i % 3 * 180, 330 + i // 3 * 200), (450 + i % 3 * 180, 330 + i // 3 * 200), (450 + i % 3 * 180, 490 + i // 3 * 200), (300 + i % 3 * 180, 490 + i // 3 * 200)], fill=(250, 240, 212), outline=OUT, w=6), pen.text((375 + i % 3 * 180, 410 + i // 3 * 200), str(i + 1), F("BOOKOSB.TTF", 80), fill=PAPER)) for i in range(6) if t > .4 + i * .25], lambda pen, t, D: (pen.poly([(1210, 340), (1510, 340), (1510, 680), (1210, 680)], fill=(220, 236, 206), outline=OUT, w=8), pen.text((1360, 510), "1", F("BOOKOSB.TTF", 210), fill=(50, 120, 70))) if t > lo(w(237, "repartido")) else None], key="paper", cam=C("wide", None), gags=[("sfx", L0(237) + .4 + i * .25, "file:pop", .22) for i in range(6)], name="l_otros_en_varios_dias")
CU(L1(238), LAM, K12("sol", 2), "obra23@noon", 86, "sillar23", .82, name="l_no_era_facil")
X(L1(239), LAM, "obra23@noon", [pj(K12("sol", 3), 960, 1040, OB, 86, "sillar23", 1.05)], under=[muro23(380, 1540, 730, 220, -9, -8)], cam=C("full", "push"), top=[lab(960, 125, "grandes · pesadas · desiguales", w(239, "grandes", dt=-.1), 60, RED_, box=True)], gags=[snd(239, "pesadas", "poste:.6", .55)], name="l_piedras_desiguales")
X(L1(240), LAM, "obra23@day", [pj(K12("sol", i), x, g, OB, p_, a_, 1.06, wp="dolabra" if a_ == "chop" else None) for i, x, g, p_, a_ in ((0, 420, 1015, 74, "dig"), (5, 960, 1035, 90, "chop"), (3, 1500, 1015, 106, "dig"))], under=[muro23(380, 1540, 730, 300, -9, -8)], cam=C("full", "push"), top=[lab(960, 125, "un foso en grava dura", w(240, "foso", dt=-.1), 66, box=True)], gags=[("sfx", L0(240) + z, "chop:.4", .5) for z in (.3, 1.1, 1.9, 2.7)], name="l_foso_en_la_grava")
X(L1(241), LAM, "obra23@golden", [pj(K12("sol", 1), 560, 1030, OB, 78, "sudor", 1.06), pj(K12("sol", 4), 1020, 1040, OB, 90, "jadea23", 1.08), pj(K12("sol", 2), 1460, 1020, OB, 104, "sentado", 1.04)], under=[muro23(380, 1540, 730, 340, -9, -8)], cam=C("full", "push"), top=[lab(960, 125, "¿a descansar?", w(241, "descansar", dt=-.2), 76, box=True)], name="l_a_descansar")
hostx(L1(242), "refuse", 1.02, 86, name="l_no")
X(cut(243, "y salieron"), LAM, "lamb23@golden", [anda(K12("sol", 1), 800, 700, 460, 1030, LB, 1.06, run=True), pj(K12("l120", 2), 1060, 1035, LB, 88, "tocino23", 1.08, sh=None, wp=None), pj(K12("l120", 5), 1500, 1010, LB, 106, "arma21" if False else "rguard", 1.04, wp="gladius")], cam=C("full", "push"), top=[lab(960, 125, "comida y armas", w(243, "comida", dt=-.1), 74, box=True)], gags=[("sfx", L0(243), "march:2.6", .5), snd(243, "armas", "clash:.5", .45)], name="l_comida_y_armas")
X(L1(243), LAM, "lamb23@golden", [jin_e(K12("cv128", 2), 960, 640, LB, x1=760, g1=980, gait="trot", wp="hasta"), anda(K12("l120", 1), 1060, 620, 1240, 1000, LB, 1.04, run=True, wp="pilum"), anda(K12("l120", 3), 1220, 600, 1600, 960, LB, 1.02, run=True, wp="pilum")], over=[polvo([(700, 1000, 130), (1300, 1000, 120)])], cam=C("full", "handheld"), top=[lab(960, 125, "tras la caballería", w(243, "caballería", dt=-.3), 70, box=True)], gags=[("sfx", L0(243) + 4, "gallop:2.4", .5), ("sfx", L0(243) + 4, "march:2.4", .45)], name="l_tras_la_caballeria")
X(L1(244), LAM, "obra23@day", [pj(K12("sol", 1), 960, 1040, OB, 86, "sillar23", 1.04)], under=[muro23(380, 1540, 730, 300, -9, -8)], cam=C("full", "push"), top=[lab(960, 125, "primero, albañiles", w(244, "albañiles", dt=-.2), 74, box=True)], gags=[snd(244, "albañiles", "poste:.5", .5)], name="l_primero_albaniles")
X(L1(245), LAM, "lamb23@golden", [pj(K12("l120", 1), 960, 1040, LB, 86, "rguard", 1.03, wp="gladius")], cam=C("full", "push"), top=[lab(960, 125, "después, soldados", w(245, "soldados", dt=-.2), 74, box=True)], gags=[snd(245, "soldados", "clash:.6", .55)], name="l_despues_soldados")
hostx(L1(246), "talk", .88, 84, mouth="smirk", name="l_un_buen_dia")
CU(L1(247), LAM, "adriano", "lamb23@overcast", 88, "refuse", .88, brow="angry", name="l_tambien_criticaba")
X(L1(248), LAM, "lamb23@overcast", [pj("adriano", 460, 1040, LB, 70, "point", 1.12, look=78, brow="angry")] + [anda(K12("aux128", i), x0, 900 + 20 * (i % 2), x1, 990 + 20 * (i % 2), LB, 1.0, pace=.4, sh="auxr", wp="hasta") for i, x0, x1 in ((0, 860, 960), (1, 1240, 1200), (2, 1640, 1460), (3, 1880, 1700))], cam=C("full", "push"), top=[lab(960, 125, "¡demasiado despacio!", w(248, "demasiado", dt=-.1), 70, RED_, box=True)], gags=[("sfx", L0(248), "march:3.4", .35)], name="l_filas_demasiado_despacio")
X(L1(249), LAM, "lamb23@overcast", [Prop3(1130, 1010, H12(LB, 1010, .95), lambda rig, t: columna23(rig, t, 1.0)), pj("cantero", 740, 1035, LB, 66, "cincela23", 1.10, look=80, brow="raised")], cam=C("full", "push"), gags=[("sfx", L0(249) + z, "poste:.25", .45) for z in (.2, .7, 1.2, 1.7)], name="l_tambien_grabado")
hostx(L1(250), "shrug", .92, 84, mouth="smile", name="l_jefes_que_no_olvidan")
CU(L1(251), JOS7, "josefo", "scrib", 86, "talk", .86, key="interior", name="l_josefo_lo_resumio")
X(L1(252), REC, "campus@golden", [f for i, (x0, x1) in enumerate(((430, 790), (1130, 1490))) for f in (pj(K12("tir", i), x0, 1030, CA, 56, "rstab", 1.10, look=74, per=1.1, **MIM), pj(K12("tir", i + 3), x1, 1030, CA, 124, "rguard", 1.10, look=106, **MIM))], cam=C("full", "handheld"), top=[lab(960, 125, "batallas sin sangre", w(252, "batallas", dt=-.1), 74, box=True), src(*JOS("3, 5"), w(252, "sangre", dt=0))], gags=[("sfx", L0(252), "poste:2.8", .55)], name="l_batallas_sin_sangre")
X(L1(253), REC, "galilea22@sunset", lucha("galilea22", a0(253, .4), 1, a="leg70", b="ju67", wa="gladius", wb="spatha", step=.7, k=1.04), over=[polvo([(480, 1010, 110), (1440, 1010, 110)])], cam=C("full", "handheld"), top=[lab(960, 125, "ejercicios con sangre", w(253, "ejercicios", dt=-.1), 74, RED_, box=True)], gags=[("sfx", L0(253), "swords:2.4", .6)], name="l_ejercicios_con_sangre")
hostx(L1(254), "offer", .86, 84, name="l_podriamos_terminar")
X(L1(255), REC, "campus@golden", [pj("cent69", 960, 1040, CA, 86, "proud", 1.14)], under=[mass("leg70", 13, 3, CA, 200, 1720, 680, 820, 90, "cheer", k=1.0)], cam=C("wide", "push"), gags=[("sfx", L0(255), "crowd:3.6", .5), ("sfx", L0(255), "tuba:1.6", .4)], name="l_roma_vencio")
X(L1(256), NOW, "parch", over=[lab(960, 480, "una historia perfecta", a0(256, .0), 120)], key="paper", cam=C("wide", "push"), gags=[snd(256, "perfecta", "file:ting", .4)], name="l_historia_perfecta")
# ------------------------------------------------------------------ 257–289 la mano
X(L1(257), NOW, "parch", over=[lab(960, 480, "una historia perfecta", -9, 120), crossed(960, 480, 260, w(257, "no", dt=-.1))], key="paper", cam=C("wide", "push"), gags=[snd(257, "no", "poste:.7", .65)], name="e_no_es_verdad")
X(L1(258), MOT, "danubio23@overcast", cam=C("wide", "push"), top=[carta(8, "La mano", a0(258, .05), None), bt(["año 14"], w(258, "catorce", dt=-.1), 110, 160)], gags=[("sfx", L0(258) + .2, "file:ting", .3), snd(258, "catorce", "drums:1.4", .5)], name="e_carta")
X(L1(259), MOT, "foro19@sunset", [cosa(pira23, 960, 960, "foro19", 1.75)], under=[mass("civ", 14, 2, "foro19", 160, 1760, 780, 860, 90, "mourn", k=.95)], over=[incendio([(560, 900, 130), (960, 930, 150), (1360, 900, 130), (760, 800, 90), (1160, 800, 90)])], cam=C("full", "push"), top=[lab(960, 125, "muere Augusto", w(259, "Augusto", dt=-.3), 76, box=True)], gags=[("sfx", L0(259), "fire:2.6", .5)], name="e_muere_augusto")
X(cut(260, "varias"), MOT, ("map", "lim23"), over=[punto("lim23", 15.1, 46.1, "Danubio", w(260, "Danubio", dt=-.1), 66, dy=62), punto("lim23", 6.9, 51.0, "Rin", w(260, "Rin", dt=-.1), 66, dy=62), pls(*pt("lim23", 15.1, 46.1), w(260, "Danubio", dt=0)), pls(*pt("lim23", 6.9, 51.0), w(260, "Rin", dt=0))], cam=C("wide", "push"), gags=[snd(260, "Danubio", "file:pop", .35), snd(260, "Rin", "file:pop", .35)], name="e_mapa_fronteras")
X(L1(260), MOT, "danubio23@storm", [pj(K12("leg15h", i), x, g, DN, p_, "huelga23", 1.08, sh=None, wp=None) for i, x, g, p_ in ((0, 440, 1010, 76), (1, 960, 1040, 90), (3, 1480, 1010, 104))], under=[mass("vt14", 12, 2, DN, 200, 1720, 740, 830, 90, "huelga23", k=.98)], cam=C("full", "handheld"), gags=[("sfx", L0(260) + 3.6, "crowd:2.4", .6)], name="e_lo_impensable")
X(L1(261), MOT, "danubio23@overcast", [pj(K12("vt14", i), x, g, DN, p_, "cruza23", 1.0) for i, x, g, p_ in ((0, 460, 1015, 78), (1, 960, 1040, 90), (3, 1460, 1015, 102))], cam=C("full", "push"), top=[lab(960, 125, "¡no!", w(261, "niegan", dt=-.1), 110, RED_, box=True)], gags=[snd(261, "niegan", "drums:1", .55)], name="e_se_niegan")
X(L1(262), 110, "scrib", [tbl(960, 1035, 600, .95), fc("tacito", 960, 1005, 590, 88, "write")], cam=C("full", "push"), key="interior", tags=[("Tácito", "historiador romano, hacia 110", wt(262, "Tácito") - .1)], name="e_tacito")
CU(L1(263), MOT, K12("vt14", 0), "danubio23@overcast", 86, "talk", .86, brow="sad", over=[lab(960, 140, "30 años de campañas", w(263, "treinta", dt=-.1), 72, box=True)], name="e_treinta_anos")
CU(L1(264), MOT, "torcido", "danubio23@overcast", 92, "mourn", .90, over=[lab(960, 140, "40", w(264, "cuarenta", dt=-.1), 110, RED_, box=True)], gags=[snd(264, "cuarenta", "drums:.8", .5)], name="e_cuarenta")
X(L1(265), MOT, "danubio23@overcast", [pj(K12("vt14", i), x, g, DN, p_, a_, 1.10) for i, x, g, p_, a_ in ((2, 460, 1015, 78, "idle"), (3, 960, 1040, 90, "mourn"), (5, 1460, 1015, 102, "idle"))], cam=C("full", "push"), top=[src(*TAC("1, 18"), w(265, "blanco", dt=-.1))], gags=[("sfx", L0(265), "wind:1.8", .35)], name="e_el_pelo_blanco")
X(L1(266), MOT, "danubio23@overcast", [pj(K12("vt14", 2), 960, 1040, DN, 86, "torcido23", 1.04, bandage=True), pj(K12("vt14", 6), 1440, 1010, DN, 106, "hurt", 1.0)], cam=C("full", "push"), top=[lab(960, 125, "heridas y golpes", w(266, "heridas", dt=-.1), 74, RED_, box=True)], gags=[snd(266, "golpes", "poste:.5", .5)], name="e_heridas_y_golpes")
X(L1(267), MOT, "pantano23@overcast", [pj(K12("vt14", 4), 640, 1035, PA_, 82, "shrug", 1.08, brow="sad"), pj("desdent", 1180, 1030, PA_, 98, "mourn", 1.06)], cam=C("wide", "push"), top=[lab(500, 200, "un pantano", w(267, "pantano", dt=-.1), 72, RED_, box=True), lab(1500, 200, "una ladera estéril", w(267, "ladera", dt=-.1), 64, RED_, box=True)], gags=[snd(267, "pantano", "splash:.6", .35), snd(267, "ladera", "wind:1", .4)], name="e_un_pantano_o_una_ladera")
X(L1(268), MOT, "danubio23@day", [pj("lucilio", 960, 1040, DN, 86, "proud", 1.02, brow="angry", mouth="grim")], cam=C("full", "push"), top=[lab(960, 125, "«tráeme otra»", w(268, "tráeme", dt=-.1), 88, RED_, box=True), src(*TAC("1, 23"), w(268, "otra", dt=0))], gags=[snd(268, "tráeme", "drums:1", .5)], name="e_traeme_otra")
X(L1(269), MOT, "danubio23@day", [pj("lucilio", 700, 1035, DN, 56, "vara23", 1.12, look=72, rompe=w(269, "soldado", dt=.1)), pj(K12("leg15t", 2), 1160, 1040, DN, 96, "azotado", 1.06)], cam=C("full", "handheld"), top=[lab(960, 125, "¡otra!", w(269, "siguiente", dt=-.3), 92, RED_, box=True)], gags=[("sfx", L0(269) + .4, "poste:.4", .55), ("sfx", L0(269) + 1.2, "poste:.4", .55), ("sfx", L0(269) + 2.0, "poste:.4", .55), snd(269, "soldado", "chop:.6", .65, dt=.1), snd(269, "gritos", "crowd:.8", .4)], name="e_rompia_la_vara")
X(L1(270), MOT, "parch", over=[lambda pen, t, D: [(lambda x, u: u > 0 and (pen.line([(x - 150, 330 + 60 - 300 * (1 - u)), (x + 10, 420 - 300 * (1 - u))], OUT, 40), pen.line([(x - 148, 330 + 60 - 300 * (1 - u)), (x + 8, 420 - 300 * (1 - u))], (130, 92, 58), 28), pen.line([(x + 40, 470 - 300 * (1 - u)), (x + 160, 610 - 300 * (1 - u))], OUT, 40), pen.line([(x + 42, 472 - 300 * (1 - u)), (x + 158, 608 - 300 * (1 - u))], (130, 92, 58), 28), pen.line([(x + 10, 420 - 300 * (1 - u)), (x + 30, 404 - 300 * (1 - u))], (206, 170, 120), 12)))(480 + i * 480, ease_out(prog(t, .05 + i * .35, .35 + i * .35))) for i in range(3)], lab(960, 830, "y otra más", w(270, "otra", dt=-.1), 90, RED_)], key="paper", cam=C("wide", None), gags=[("sfx", L0(270) + .1 + i * .35, "chop:.4", .5) for i in range(3)], name="e_y_otra_mas")
X(cut(271, "y lo cargaron"), MOT, "danubio23@day", [Prop3(1300, 960, H12(DN, 960, .95), lambda rig, t: carro23(rig, t, 60)), pj("rufo23", 900, 1000, DN, 90, "agarrado23", 1.08), pj(K12("leg15h", 1), 610, 1035, DN, 66, "pull", 1.08, sh=None, wp=None, look=80), pj(K12("vt14", 1), 1180, 1035, DN, 112, "agarra22" if False else "pull", 1.06, look=100)], cam=C("full", "handheld"), gags=[snd(271, "agarraron", "crowd:1.8", .55), snd(271, "carro", "poste:.6", .5)], name="e_lo_bajan_del_carro")
X(L1(271), MOT, "danubio23@day", [pj("rufo23c", 960, 1040, DN, 86, "carga22", 1.14, brow="fear", **PKS("s15")), pj(K12("leg15h", 0), 1420, 1030, DN, 108, "give", 1.08, sh=None, wp=None)], cam=C("full", "push"), top=[src(*TAC("1, 20"), w(271, "equipaje", dt=-.1))], gags=[snd(271, "cargaron", "poste:.6", .6)], name="e_lo_cargan")
X(L1(272), MOT, "danubio23@day", [anda("rufo23c", 960, 760, 960, 1030, DN, 1.10, brow="fear", **PKS("s15"))], under=[mass("leg15h", 6, 2, DN, 160, 700, 740, 840, 90, "rie23", k=1.0), mass("vt14", 6, 2, DN, 1220, 1760, 740, 840, 90, "rie23", k=1.0)], cam=C("full", "push"), gags=[("sfx", L0(272), "march:1.8", .4), ("sfx", L0(272), "crowd:1.8", .4)], name="e_delante_de_todos")
X(L1(273), MOT, "danubio23@day", [pj("rufo23c", 960, 1035, DN, 86, "carga22", 1.10, brow="sad", **PKS("s15")), pj(K12("leg15h", 1), 440, 1030, DN, 74, "rie23", 1.08, lado=1, sh=None, wp=None), pj(K12("vt14", 3), 1480, 1030, DN, 106, "rie23", 1.08, lado=-1)], cam=C("full", "push"), top=[lab(960, 125, "«¿te gustan las marchas largas?»", w(273, "gustaban", dt=-.2), 56, RED_, box=True)], gags=[snd(273, "riéndose", "crowd:3", .5)], name="e_le_gustaban_los_pesos")
hostx(L1(274), "point", .92, 84, name="e_ahi_las_tienes")
X(L1(275), MOT, "danubio23@golden", [pj(K12("vt14", i), x, g, DN, p_, "huelga23", 1.10) for i, x, g, p_ in ((1, 460, 1015, 78), (3, 960, 1040, 90), (4, 1460, 1015, 102))], under=[mass("leg15h", 12, 2, DN, 200, 1720, 740, 830, 90, "huelga23", k=1.0)], cam=C("full", "push"), top=[lab(960, 125, "las mulas hablan", w(275, "hablando", dt=-.2), 74, box=True)], gags=[snd(275, "hablando", "crowd:1.6", .5)], name="e_las_mulas_hablan")
CU(L1(276), MOT, "desdent", "rin23@overcast", 86, "manos", .92, down=False, gags=[snd(276, "mano", "drums:1.2", .5)], name="e_y_ahora_la_mano")
X(L1(277), MOT, "rin23@overcast", [anda("germanico", 960, 720, 960, 1035, RI, 1.14)], under=[mass("vt14", 6, 2, RI, 180, 660, 740, 840, 90, "idle", k=.98), mass("leg15h", 6, 2, RI, 1260, 1740, 740, 840, 90, "idle", k=.98)], cam=C("full", "push"), tags=[("Germánico", "sobrino del emperador Tiberio", wt(277, "Germánico") - .1)], gags=[("sfx", L0(277), "wind:5", .35)], name="e_germanico")
X(L1(278), MOT, "rin23@overcast", [pj("germanico", 960, 1000, RI, 88, "idle", 1.10, brow="worried"), pj(K12("vt14", 0), 560, 1035, RI, 62, "manos", 1.08, look=78), pj(K12("vt14", 3), 1360, 1035, RI, 118, "manos", 1.08, look=102), pj(K12("vt14", 5), 240, 1000, RI, 58, "idle", 1.02), pj(K12("vt14", 1), 1690, 1000, RI, 122, "idle", 1.02)], cam=C("full", "push"), gags=[("sfx", L0(278), "march:1.2", .4)], name="e_lo_rodean")
mano23(L1(279), "rin23@overcast", 99, "e_le_toman_la_mano")
mano23(L1(280), "rin23@overcast", w(280, "meten", dt=0), "e_los_dedos_en_la_boca", k=1.26, dx=130, gags=[snd(280, "boca", "drums:1.6", .6)])
X(L1(281), MOT, "parch", over=[encias23(900, 500, 330, -9, w(281, "toque", dt=-.1))], key="paper", cam=C("wide", "push"), gags=[snd(281, "encías", "drums:1", .5)], name="e_que_toque_sus_encias")
CU(L1(282), MOT, "desdent", "rin23@overcast", 88, "manos", 1.02, down=False, mouth="o", eyes="half", brow="sad", over=[lab(960, 140, "no les quedan dientes", w(282, "dientes", dt=-.5), 66, RED_, box=True)], gags=[("sfx", L0(282), "wind:1.6", .45)], name="e_no_les_quedan_dientes")
X(L1(283), MOT, "rin23@overcast", [pj("torcido", 700, 1040, RI, 82, "torcido23", 1.18), pj(K12("vt14", 2), 1280, 1035, RI, 100, "torcido23", 1.12)], cam=C("full", "push"), top=[src(*TAC("1, 34"), w(283, "torcidos", dt=0))], gags=[("sfx", L0(283), "wind:3.6", .35)], name="e_brazos_torcidos")
X(L1(284), MOT, "rin23@bluehour", [pj("desdent", 960, 1040, RI, 88, "suplica22", 1.24), pj(K12("vt14", 0), 480, 1010, RI, 74, "suplica22", 1.12), pj(K12("vt14", 5), 1460, 1010, RI, 106, "mourn", 1.12)], cam=C("full", "push"), name="e_una_sola_cosa")
X(L1(285), NOW, "parch", over=[lab(960, 480, "descanso", a0(285, -.05), 200, VERDE)], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(285), "file:ting", .5)], name="e_descanso")
X(L1(286), MOT, "rin23@sunset", [pj("desdent", 960, 1035, RI, 86, "carga22", 1.14, br="sad", **PKS("s15"))], under=[lejos("leg15", RI, 6, 2, 640, 1280, 640, 690, 270, vel=5, k=1.0)], cam=C("full", "push"), gags=[("sfx", L0(286), "march:3", .3)], name="e_no_morir_alli")
CU(L1(287), MOT, "desdent", "rin23@sunset", 88, "idle", .92, brow="sad", eyes="half", gags=[snd(287, "cansaba", "drums:1.4", .5)], name="e_ese_es_el_soldado")
X(L1(288), MOT, "tienda_rom", [tbl(960, 1035, 600, .95), fc("germanico", 960, 1005, 590, 88, "write", brow="worried")], cam=C("full", "push"), key="interior", top=[lab(960, 130, "en nombre del emperador", w(288, "nombre", dt=-.1), 60, box=True)], gags=[snd(288, "prisa", "chop:.3", .3)], name="e_una_carta_a_toda_prisa")
X(L1(289), MOT, "rin23@morning", [pj("germanico", 960, 1040, RI, 86, "lee23", 1.03)], under=[mass("vt14", 12, 2, RI, 200, 1720, 740, 830, 90, "escucha", k=.98)], cam=C("full", "push"), top=[lab(960, 125, "licencia a los 20 años", w(289, "veinte", dt=-.2), 72, VERDE, box=True), src(*TAC("1, 36"), w(289, "servicio", dt=0))], gags=[snd(289, "veinte", "crowd:1.6", .45)], name="e_licencia_a_los_veinte")


# ------------------------------------------------------------------ 290–309 hasta una mula
hostx(L1(290), "shrug", .90, 84, brow="raised", name="f_mentia_josefo")
X(L1(291), JOS7, "scrib", [fc("josefo", 960, 1040, 640, 86, "refuse")], cam=C("full", "push"), key="interior", name="f_no_exactamente")
X(L1(292), 67, "galilea22@day", [pj("josefo_p", 420, 1035, "galilea22", 70, "look_far", 1.08), pj(K12("leg70", 1), 1000, 1035, "galilea22", 92, "rguard", 1.04, wp="gladius"), pj(K12("leg70", 4), 1400, 1015, "galilea22", 100, "rguard", 1.02, wp="gladius")], under=[mass("leg70", 12, 2, "galilea22", 620, 1740, 640, 720, 90, "idle", k=.95)], cam=C("full", "push"), gags=[("sfx", L0(292), "march:4", .45)], name="f_vio_a_las_legiones")
X(L1(293), REC, "campus@day", palos23([(520, 1000, 1.08, 1), (1240, 1000, 1.08, 1)], start=1, who={0: "tiro"}), cam=C("wide", "push"), top=[lab(960, 130, "una base real", w(293, "real", dt=-.2), 72, VERDE, box=True)], gags=[("sfx", L0(293), "poste:1.6", .5)], name="f_una_base_real")
X(L1(294), MOT, "parch", acts=[fc(K12("leg15", 1), 520, 960, 640, 80, "rguard", wp="gladius"), fc("desdent", 1400, 960, 620, 100, "mourn")], over=[lambda pen, t, D: pen.line([(960, 180), (960, 960)], (170, 140, 96), 8), lab(520, 180, "desde fuera", w(294, "veía", dt=-.4), 66), lab(1400, 180, "desde dentro", w(294, "fuera", dt=-.1), 66, RED_)], key="paper", cam=C("wide", None), gags=[snd(294, "fuera", "file:pop", .35)], name="f_desde_fuera")
hostx(L1(295), "talk", .86, 84, mouth="smile", name="f_mucho_mas_interesante")
X(L1(296), NOW, "parch", over=[lab(960, 480, "nunca se cansaban", a0(296, .1), 130), crossed(960, 480, 240, w(296, "cansaran", dt=0))], key="paper", cam=C("wide", None), gags=[snd(296, "cansaran", "poste:.6", .55)], name="f_no_incansables")
X(L1(297), REC, "camino22@golden", columna("leg70", CM, 3, 3, 620, 1035, 300, start=2, br="worried", dirt=True), cam=C("full", "push"), top=[lab(960, 125, "seguir, estando cansados", w(297, "seguir", dt=-.1), 66, VERDE, box=True)], gags=[("sfx", L0(297), "march:3", .5)], name="f_seguir_estando_cansados")
X(cut(298, "con un día"), REC, "campus@day", tiro1(k=1.25), cam=C("full", "push"), top=[lab(330, 200, "el doble de peso", w(298, "doble", dt=-.1), 60, box=True)], gags=[("sfx", L0(298) + .4, "poste:2.4", .5)], name="f_armas_de_madera")
X(cut(298, "con trigo"), CN9, "campo20@noon", [pj(K12("ent", i), x, g, CP, p_, "sentado", 1.42, sh=None, wp=None, eyes="closed" if i % 2 else "half") for i, x, g, p_ in ((0, 440, 930, 74), (3, 960, 960, 90), (5, 1480, 930, 106))], cam=C("full", "push"), top=[lab(960, 125, "un día de descanso", w(298, "descanso", dt=-.3), 66, box=True)], gags=[snd(298, "descanso", "file:ting", .3)], name="f_un_dia_de_descanso")
X(cut(298, "y con un compañero"), LAM, "camp18@golden", [cosa(olla23, 960, 960, C8, 1.35), pj(K12("l120", 1), 540, 1030, C8, 76, "come23", 1.26, sh=None, wp=None, **TRIGO), pj(K12("l120", 5), 1400, 1030, C8, 104, "tocino23", 1.26, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "trigo y tocino", w(298, "trigo", dt=-.1), 70, box=True)], gags=[snd(298, "trigo", "fire:1.6", .35)], name="f_trigo_y_tocino")
X(L1(298), GER, "llanura18@day", [pj(K12("leg54", 1), 520, 1015, LL, 82, "jadea23", 1.05, sh=None, wp=None), anda(K12("leg54", 5), 1180, 800, 1060, 1035, LL, 1.08, wp="gladius")], under=[mass("leg54", 9, 1, LL, 360, 1560, 760, 766, 90, "idle", k=.95)], cam=C("full", "push"), top=[lab(960, 125, "un compañero en tu sitio", w(298, "compañero", dt=-.1), 64, box=True)], gags=[snd(298, "ocupar", "march:1.4", .5)], name="f_un_companero")
X(L1(299), GER, "ladera23@overcast", [pj(K12("leg54", 2), 560, 1030, LD, 78, "jadea23", 1.05, sh=None, wp=None), pj(K12("leg54", 6), 1000, 900, LD, 90, "hurt", 1.06, sh=None, wp=None, fall_at=w(299, "relevo", dt=.2)), pj(K12("leg54", 1), 1460, 1020, LD, 104, "jadea23", 1.03, sh=None, wp=None)], cam=C("full", "push"), top=[lab(960, 125, "sin descanso, sin relevo", w(299, "descanso", dt=-.1), 66, RED_, box=True)], gags=[snd(299, "relevo", "poste:.6", .55)], name="f_ni_el_mejor_entrenamiento")
hostx(L1(300), "think", .88, 84, name="f_la_leccion")
X(L1(301), MAR, "camino22@sunset", [mula(1120, 1010, CM, 74, 1.15), pj(K12("c101", 2), 620, 1035, CM, 84, "sentado", 1.10, sh=None, wp=None, eyes="closed")], cam=C("full", "push"), top=[lab(960, 125, "hasta una mula necesita parar", w(301, "mula", dt=-.1), 58, VERDE, box=True)], gags=[("sfx", L0(301), "wind:2.2", .3)], name="f_hasta_una_mula")
hostx(L1(302), "point", .90, 84, mouth="smile", name="f_cuentanos_tu")
hostx(L1(303), "talk", .84, 84, brow="raised", name="f_que_parte")
X(L1(304), NOW, "parch", over=[ico23("cruce", 420, 470, 200, w(304, "poste", dt=-.1), "el poste", 70), ico23("corre", 960, 470, 230, w(304, "carrera", dt=-.1), "la carrera", 70), ico23("cebada", 1500, 470, 220, w(304, "cebada", dt=-.1), "la cebada", 70, RED_)], key="paper", cam=C("wide", None), gags=[snd(304, q, "file:pop", .35) for q in ("poste", "carrera", "cebada")], name="f_poste_carrera_o_cebada")
hostx(L1(305), "wave", .86, 84, mouth="smile", name="f_comentarios")
X(L1(306), NOW, "parch", over=[cover(280 + i * 340, 520, a, b, "", a0(306, .15 + i * .28), (-.05, .02, -.02, .03, .05)[i], .66) for i, (a, b) in enumerate(((["Compendio de", "técnica militar"], "Vegecio"), (["Historias"], "Polibio"), (["La guerra de", "los judíos"], "Flavio Josefo"), (["La guerra de", "las Galias"], "Julio César"), (["Anales"], "Tácito")))] + [lab(960, 150, "fuentes en la descripción", w(306, "fuentes", dt=-.1), 70)], key="paper", cam=C("wide", None), gags=[("sfx", L0(306) + .15 + .28 * i, "file:pop", .28) for i in range(5)], name="f_fuentes")
X(L1(307), NOW, "campus@golden", [pj("host", 960, 1035, CA, 86, "salute", 1.10, mouth="smile")], under=[mass("leg70", 11, 2, CA, 220, 1700, 700, 780, 90, "idle", k=1.0)], cam=C("full", "push"), gags=[("sfx", L0(307), "march:1.2", .4)], name="f_gracias")
X(L1(308), REC, "campus@sunset", [Prop3(1300, 1000, H12(CA, 1000, 1.05), lambda rig, t: post15(rig, t)), pj("tiro_s", 860, 1035, CA, 86, "sentado", 1.14, eyes="closed", mouth="smile")], cam=C("full", "push"), gags=[("sfx", L0(308), "wind:2.4", .25)], name="f_descansa_un_poco")
X(L1(309), REC, "campus@sunset", palos23([(420, 1000, 1.05, 1), (960, 1010, 1.10, 1), (1500, 1000, 1.05, 1)], who={1: "tiro"}, start=3), cam=C("wide", "pull"), gags=[("sfx", L0(309), "poste:1.4", .5)], name="f_proxima_historia")
X(TOTAL_VO + 1.6, REC, "campus@bluehour", [Prop3(960, 1000, H12(CA, 1000, 1.1), lambda rig, t: post15(rig, t))], cam=C("wide", "pull"), top=[bt(["HISPANIA COTIDIANA"], -9, 92, 900 if False else 200)], gags=[("sfx", L1(309) + .1, "drums:2", .4)], name="f_fin")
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
    sheet.save(os.path.join(HERE, "qc", f"ep23_{part}.jpg"), quality=86)


def mux():
    import audio23
    lst = os.path.join(BUILD, "segs_all.txt")
    with open(lst, "w") as f:
        for s in SC: f.write(f"file '{s['id']}.mp4'\n")
    wav = os.path.join(BUILD, "mix_all.wav"); audio23.build(wav, SC, TOTAL)
    out = os.path.join(EP, "11_EXPORT", "EP023_no_se_cansaban_v01.mp4"); tmp = out + ".tmp.mp4"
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
