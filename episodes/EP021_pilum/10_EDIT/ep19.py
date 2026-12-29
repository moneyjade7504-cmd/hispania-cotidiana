# -*- coding: utf-8 -*-
"""EP019 «El río del Olvido» — shot table, QC stills, render and mux (v5 system: 1525 wardrobe + armour (ren), warhorses and
riders (horse), gunpowder acts (actions3: arquebus cycle, pikes, sappers, cannon), Pavía/Mirabello/Madrid/Bidasoa plates
(world25), real-geography maps (geomap), chapter cards and name tags).
    python ep19.py list
    python ep19.py stills P0 | all            -> qc/ep9_<part>.jpg (3 frames per shot)
    python ep19.py render [--jobs N] [--part P0] [--force]
    python ep19.py mux                        -> 11_EXPORT/EP019_rio_del_olvido_v01.mp4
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


# =================================================================== EP019 «El río del Olvido» — 1–74
S.clear(); YEARS.clear()
NOW, RO, LU, LI = 2026, -138, -138, -137
LM, LN, CM, FR, MO, OL, DU, MI, CT, TB, CS, AC, OC, TM, PU, XI = "limia19", "limian19", "camino19", "foro19", "moron19", "olisipo19", "duero19", "mino19", "castro19", "talabriga19", "casa19", "academia19", "ocaso19", "tumbas19", "puente19", "xinzo19"
def ejercito(lz="", cols=17, rows=4, act="idle", start=0, g0=560, g1=690, k=.86, **kw): return mass("l145", cols, rows, LN, 90, 1830, g0, g1, 90, act, start=start, k=k, **kw)
def fila(acts, g=705, kind="l145", start=0, k=1.0, xs=None, **kw):
    """the first rank on the southern bank, at the edge of the water: each man does something of his own"""
    n = len(acts); return [pj(K12(kind, start + i) if a != "S" else "signif", (xs or [300 + 1320 * j / max(1, n - 1) for j in range(n)])[i], g - 10 * (i % 2), LN, 70 + 40 * i / max(1, n - 1), "estandarte" if a == "S" else a, k, **kw) for i, a in enumerate(acts)]
# ------------------------------------------------------------------ 1–17 el ejército que no quiso cruzar
X(cut(1, "llega"), LI, "camino19@fog", marching("l145", CM, 440, 4, 4, 600, 1040, 760, 1180, 0, hmul=.88), over=[niebla(12, (460, 760), 120)], cam=C("wide", "push"), top=[bt(["137 a. C."], a0(1, .15), 120, 190)], gags=[("sfx", 0.0, "march:3", .5), ("sfx", 0.0, "wind:6", .35)], name="i_llega")
X(L1(1), LI, "limian19@fog", under=[ejercito(act="idle")], acts=fila(["idle", "look_far", "S", "idle", "look_far"], start=3), over=[niebla(10, (420, 700), 110), brillos(740, 1040)], cam=C("wide", "push"), top=[lab(960, 960, "Noroeste de Hispania", w(1, "noroeste", dt=-.1), 62, box=True)], gags=[snd(1, "río", "rio:4", .5, dt=-.8)], name="i_orilla")
X(L1(2), LI, "limia19@fog", over=[lab(960, 480, "sin murallas", w(2, "murallas", dt=-.15), 90, box=True), niebla(10, (420, 620), 120), brillos(600, 820)], cam=C("wide", "push"), name="i_sin_murallas")
X(L1(3), LI, "limia19@golden", over=[brillos(590, 830, 110)], cam=C("full", "push", None, (.5, .66)), gags=[snd(3, "agua", "splash:1.2", .4)], name="i_solo_agua")
X(L1(4), LI, "limia19@golden", [pj("bruto", 960, 1035, LM, 86, "point", 1.12, mouth="shout", brow="angry")], cam=C("full", "push", "low"), gags=[snd(4, "orden", "tuba:1.6", .5, dt=-.2)], name="i_orden")
X(L1(5), LI, "limian19@golden", under=[ejercito()], acts=fila(["idle", "mira", "S", "refuse", "idle"], start=8, brow="worried", mouth="line"), over=[brillos(740, 1040)], cam=C("wide", "push"), gags=[snd(5, "nadie", "wind:2.5", .5)], name="i_nadie_se_mueve")
X(L1(6), LU, "castro18@golden", lucha("castro18", wt(6, "asaltando") - .4, 0, b="lus", step=.6), under=[mass("l145", 12, 2, "castro18", 160, 1760, 700, 780, 90, "rstab", k=.85)], over=[incendio([(300, 520, 80), (1600, 510, 90)])], cam=C("full", "handheld"), gags=[snd(6, "asaltando", "swords:2.4", .5)], name="i_asaltan")
X(L1(7), LU, "ocaso19@golden", [pj(K12("l145", 2), 560, 1010, OC, 72, "point", 1.05), pj("signif", 960, 1035, OC, 88, "estandarte", .92), pj(K12("l145", 5), 1360, 1010, OC, 108, "look_far", 1.05)], over=[bandada_g(6)], cam=C("wide", "push"), gags=[snd(7, "océano", "splash:2", .45, dt=-.4)], name="i_oceano")
X(cut(8, "que hoy"), LI, "limian19@overcast", under=[ejercito(rows=3, g1=650)], acts=[pj(K12("l145", 11), 480, 712, LN, 74, "recula", 1.25), pj(K12("l145", 14), 960, 716, LN, 90, "refuse", 1.25, brow="fear"), pj(K12("l145", 17), 1440, 712, LN, 106, "recula", 1.25)], over=[brillos(740, 1040)], cam=C("full", "push"), name="i_se_niegan")
X(L1(8), NOW, "puente19@day", [pj("lectora", 620, 1020, PU, 76, "wave", 1.05, mouth="smile"), pj("guia19", 1240, 1020, PU, 104, "muestra", 1.05)], over=[brillos(640, 830)], top=[lab(960, 130, "hoy", w(8, "hoy", dt=-.1), 84, box=True)], cam=C("wide", "push"), gags=[snd(8, "puente", "pajaros:2", .4)], name="i_puente_hoy")
hostx(L1(9), "shrug", .92, 84, brow="raised", name="i_por_que")
X(L1(10), LI, "limia19@bluehour", [pj(K12("l145", 7), 960, 1035, LM, 88, "recula", 1.12)], over=[niebla(12, (560, 900), 150)], cam=C("full", "push"), gags=[snd(10, "terrible", "drums:2", .55)], name="i_nombre_terrible")
X(L1(11), LI, "limia19@bluehour", over=[niebla(8, (420, 600), 120), brillos(600, 830, 90, col=(210, 230, 244))], cam=C("wide", "push"), top=[palabra(960, 640, "RÍO DEL OLVIDO", w(11, "río", dt=-.2), w(11, "Olvido", dt=.5), 170)], gags=[snd(11, "Olvido", "rio:3", .5, dt=-.6)], name="i_rio_del_olvido")
X(L1(12), NOW, ("map", "hoy19"), over=[rio19("hoy19", "Limia", a0(12, -.1), .9, 15, "Limia", 40, -56, 70)], cam=C("wide", "push", None, (.45, .6)), name="i_limia")
X(L1(13), NOW, ("map", "hoy19"), over=[rio19("hoy19", "Limia", w(13, "Nace", dt=0), w(13, "Atlántico") - w(13, "Nace"), 16, "Limia", 40, -56, 66), pls(*mp("hoy19", -7.62, 42.12), w(13, "Nace", dt=.1)), rio19("hoy19", "Raya", w(13, "Portugal", dt=-.6), .7, 6, col=(170, 50, 44), dash=True), pls(*mp("hoy19", -8.84, 41.69), w(13, "Atlántico", dt=-.1))], cam=C("wide", "push", None, (.45, .55)), gags=[snd(13, "Nace", "rio:4", .4)], name="i_nace")
X(L1(14), NOW, "xinzo19@day", [pj("bruto_f", 960, 1035, XI, 88, "estandarte", 1.12, mouth="smile")] + [pj(K12("fro", i), x, 1000, XI, p_, "cheer", 1.02) for i, x, p_ in ((1, 520, 72), (4, 1400, 108))], under=[mass("fga", 9, 2, XI, 180, 1740, 860, 930, 90, "cheer", k=.95)], over=[confeti()], cam=C("wide", "push"), gags=[snd(14, "representa", "crowd:2.4", .5)], name="i_cada_verano")
hostx(L1(15), "talk", .88, 82, mouth="smirk", name="i_sorpresa", bg="limia19@day")
X(L1(16), NOW, "parch", over=[cover(560, 500, ["Períocas"], "Tito Livio", "resumen", w(16, "escena", dt=-.2), -.06), cover(1360, 500, ["Sobre", "Iberia"], "Apiano", "siglo II", w(16, "famosa", dt=-.1), .05), lab(960, 520, "?", w(16, "aparece", dt=-.1), 260, RED_)], key="paper", cam=C("wide", "push"), gags=[snd(16, "escena", "file:pop", .3)], name="i_no_aparece")
X(L1(17), NOW, "parch", over=[papel(560, 520, ["lo que cuentan", "los antiguos"], a0(17, -.2), 330, -.04, size=44), papel(1360, 520, ["lo que se", "añadió después"], w(17, "añadió", dt=-.2), 330, .04, size=44), lambda pen, t, D: pen.line([(960, 200), (960, 200 + 640 * ease_io(prog(t, lo(w(17, "separar")), lo(w(17, "separar")) + .6)))], RED_, 12) if t > lo(w(17, "separar")) else None], key="paper", cam=C("wide", None), gags=[snd(17, "separar", "file:pop", .35)], name="i_separar")

# ------------------------------------------------------------------ 18–40 un cónsul en la cárcel
X(L1(18), RO, "foro19@morning", [pj("bruto_c", 960, 1040, FR, 86, "idle", 1.44)], under=[mass("pleb", 10, 2, FR, 160, 1760, 800, 860, 90, "idle", k=.95)], cam=C("full", "push"), tags=[("Décimo Junio Bruto", "cónsul en 138 a. C.", wt(18, "Décimo") - .1)], gags=[snd(18, "general", "crowd:2", .3)], name="c_bruto")
X(cut(19, "para eso"), -44, "curia18", [pj("cesar_t", 1200, 1030, "curia18", 108, "hurt", 1.35, look=96), pj("bruto_m", 760, 1030, "curia18", 62, "apunala", 1.35, brow="angry", look=78)], over=[crossed(760, 640, 230, w(19, "No", dt=.25))], cam=C("full", "push"), key="interior", tags=[("Marco Junio Bruto", "44 a. C.", wt(19, "apuñaló") - .1)], gags=[snd(19, "apuñaló", "swords:.8", .4)], name="c_no_es_el_bruto")
X(L1(19), NOW, "parch", over=[timeline(560, -150, -30, [(-138, "nuestro Bruto", a0(19, 1.0), True), (-44, "el Bruto de César", w(19, "siglo", dt=-.6), False)], w(19, "para", dt=-.1), w(19, "siglo"))], key="paper", cam=C("wide", None), name="c_un_siglo")
X(L1(20), RO, "foro19@golden", [pj("bruto_c", 960, 1030, FR, 86, "proud", 1.36)] + [pj(K12("lict", i), x, 1000, FR, p_, "idle", 1.04) for i, x, p_ in ((0, 470, 74), (1, 700, 80), (2, 1220, 100), (3, 1450, 106))], cam=C("full", "push"), top=[bt(["Cónsul", "138 a. C."], w(20, "cónsul", dt=-.1), 90, 170)], gags=[snd(20, "cónsul", "tuba:1.4", .4)], name="c_consul")
X(L1(21), RO, "foro19@overcast", [pj("bruto_c", 760, 1035, FR, 78, "refuse", 1.39, brow="worried"), pj("nasica", 1200, 1035, FR, 102, "exige", 1.34, brow="angry")], under=[mass("pleb", 14, 3, FR, 120, 1800, 760, 870, 90, "shout", k=.95)], cam=C("full", "handheld"), gags=[snd(21, "mal", "crowd:2", .5, dt=-.6)], name="c_muy_mal")
X(L1(22), RO, "foro19@day", marching("recl", FR, _hz(FR), 3, 3, 780, 1050, 700, 1220, 0, hmul=.95, mouth="line"), cam=C("wide", "push"), top=[lab(960, 130, "se buscan soldados", w(22, "soldados", dt=-.2), 62, box=True)], gags=[snd(22, "soldados", "march:1.4", .4, dt=-.6)], name="c_soldados")
X(L1(23), -20, "scrib", [tbl(960, 1035, 600, .95), fc("livio", 960, 1005, 590, 86, "write")], over=[cover(1470, 400, ["Períocas"], "Tito Livio", "resumen, libro 55", w(23, "resumen", dt=0), .05, .72)], cam=C("full", "push"), key="interior", tags=[("Tito Livio", "historiador romano; su libro 55 solo queda en resumen", wt(23, "Tito") - .1)], name="c_livio")
X(cut(24, "de haber"), RO, "foro19@overcast", [pj("matieno", 960, 1035, FR, 88, "chained", 1.39, brow="fear"), pj(K12("lict", 1), 540, 1000, FR, 70, "idle", 1.34), pj(K12("lict", 4), 1380, 1000, FR, 110, "idle", 1.34)], cam=C("full", "push"), tags=[("Cayo Matieno", "acusado de desertar", wt(24, "Cayo") - .1)], name="c_matieno")
X(L1(24), -139, "llanura18@night", [pj("matieno", 620, 700, "llanura18", 60, "huye", 1.05, brow="fear", route=[(620, 700), (1240, 1010)], hz=_hz("llanura18"))], under=[mass("l145", 9, 1, "llanura18", 200, 900, 590, 600, 90, "idle", k=.84)], over=[oscurece(-1, .1, 50)], cam=C("full", "handheld"), gags=[snd(24, "desertado", "night:2.4", .5)], name="c_deserta")
X(L1(25), RO, "foro19@overcast", [pj("nasica", 960, 1035, FR, 88, "point", 1.41, brow="angry", mouth="shout")], under=[mass("sen", 9, 1, FR, 260, 1660, 850, 860, 90, "refuse", k=.98)], cam=C("full", "push", "low"), top=[lab(960, 130, "¡Culpable!", a0(25, .1), 92, RED_, box=True)], gags=[snd(25, "condenaron", "poste:.6", .5)], name="c_condena")
X(L1(26), RO, "foro19@overcast", [pj("matieno_p", 1090, 1030, FR, 108, "azotado", 1.41), pj("verdugo", 700, 1010, FR, 52, "azota", 1.41, look=66)], under=[mass("recl", 12, 2, FR, 160, 1760, 780, 850, 90, "mira", k=.95, brow="fear")], cam=C("full", "push"), top=[src(*LIV19, a0(26, .2))], gags=[snd(26, "azotaron", "chop:1.6", .5)], name="c_varas")
X(L1(27), RO, "foro19@day", [pj("matieno_p", 960, 1030, FR, 90, "chained", 1.36, brow="sad"), pj("comprador", 1400, 1030, FR, 112, "offer", 1.36, mouth="smirk"), pj("verdugo", 520, 1010, FR, 70, "point", 1.36)], cam=C("full", "push"), top=[lab(960, 130, "vendido", w(27, "vendieron", dt=-.1), 84, RED_, box=True)], gags=[snd(27, "sestercio", "monedas:1", .5)], name="c_vendido")
X(L1(28), RO, "parch", over=[sestercio(960, 470, 250, a0(28, -.5), 1.0)], key="paper", cam=C("wide", None), top=[lab(960, 900, "1 sestercio", w(28, "moneda", dt=-.3), 96, box=True)], gags=[("sfx", L0(28) - .1, "monedas:1", .6)], name="c_una_moneda")
X(L1(29), RO, "foro19@day", [pj(K12("recl", i), x, g, FR, p_, a, 1.05, brow="fear") for i, x, g, p_, a in ((0, 380, 1000, 72, "mira"), (2, 760, 1035, 84, "halla"), (5, 1160, 1035, 96, "mira"), (7, 1540, 1000, 108, "escucha"))], under=[mass("recl", 14, 2, FR, 160, 1760, 780, 850, 90, "mira", k=.95, start=9)], cam=C("full", "push"), name="c_reclutas")
CU(L1(30), RO, "nasica", "foro19@overcast", 84, "point", .88, brow="angry", mouth="talk", over=[lab(960, 150, "un desertor = 1 sestercio", w(30, "vale", dt=-.1), 62, RED_, box=True)], name="c_mensaje")
X(L1(31), RO, "foro19@storm", under=[mass("pleb", 16, 4, FR, 100, 1820, 740, 900, 90, "shout", k=.95), mass("plem", 6, 1, FR, 300, 1600, 930, 940, 90, "shout", k=.98)], cam=C("wide", "handheld"), gags=[snd(31, "tensión", "crowd:2.4", .55)], name="c_tension")
X(L1(32), RO, "foro19@day", [pj("tribuno_p", 720, 1035, FR, 80, "exige", 1.39, mouth="talk"), pj("tribuno_q", 1200, 1035, FR, 100, "point", 1.36)], under=[mass("recl", 10, 1, FR, 200, 1720, 840, 850, 90, "idle", k=1.0)], cam=C("full", "push"), top=[lab(960, 120, "10 hombres por tribuno, libres", w(32, "diez", dt=-.1), 62, box=True)], tags=[("Tribunos de la plebe", "defensores del pueblo en Roma", wt(32, "tribunos") - .1)], name="c_tribunos")
two(L1(33), RO, "foro19@day", ("bruto_c", "refuse", dict(brow="angry")), ("nasica", "refuse", dict(brow="angry")), name="c_no_permitieron")
hostx(L1(34), "think", .86, 84, brow="raised", name="c_y_que_hicieron", bg="univ19")
X(L1(35), RO, "foro19@storm", [pj("bruto_c", 780, 1030, FR, 84, "chained", 1.36, brow="angry"), pj("nasica", 1140, 1030, FR, 96, "chained", 1.32, brow="angry"), pj("tribuno_p", 380, 1010, FR, 66, "point", 1.34, mouth="shout"), pj("tribuno_q", 1550, 1010, FR, 114, "cheer", 1.31)], under=[mass("pleb", 14, 2, FR, 160, 1760, 800, 870, 90, "cheer", k=.95)], cam=C("full", "push"), top=[src(*LIV19, w(35, "cónsules", dt=-.2))], gags=[snd(35, "prisión", "crowd:2", .5)], name="c_a_prision")
CU(L1(36), RO, "bruto_c", "carcel19", 86, "idle", .94, brow="angry", key="interior", gags=[("sfx", L0(36), "poste:.6", .6)], name="c_si")
X(cut(37, "por una"), RO, "carcel19", [pj("bruto_c", 760, 1000, "carcel19", 78, "think", 1.05, brow="worried"), pj("nasica", 1220, 1010, "carcel19", 104, "exige", 1.02, brow="angry")], cam=C("full", "push"), key="interior", over=[lambda pen, t, D: [pen.line([(x, -10), (x, H + 10)], c, w_) for x in range(140, W, 330) for c, w_ in ((OUT, 40), ((92, 88, 96), 28), ((140, 136, 146), 7))]], gags=[snd(37, "cárcel", "clash:.8", .4)], name="c_carcel")
X(L1(37), RO, "foro19@overcast", [pj(K12("recl", 3), 620, 1030, FR, 78, "refuse", 1.36, brow="fear"), pj("tribuno_p", 980, 1035, FR, 92, "protege", 1.36), pj("nasica", 1400, 1030, FR, 112, "point", 1.34, mouth="shout")], cam=C("full", "push"), top=[lab(960, 120, "¿quién va a la guerra?", w(37, "quién", dt=-.1), 66, box=True)], name="c_quien_va")
hostx(L1(38), "point", .92, 84, name="c_detalle")
X(L1(39), LU, "camp18@night", [pj(K12("l145s", 2), 960, 1030, "camp18", 88, "mira", 1.28, brow="fear")], over=[oscurece(-1, .1, 60)], top=[sestercio(960, 210, 130, w(39, "imaginar", dt=0), .7)], cam=C("full", "push"), gags=[snd(39, "imaginar", "night:3", .45)], name="c_imaginar")
X(L1(40), LI, "limian19@golden", under=[ejercito(start=5)], acts=fila(["refuse", "recula", "S", "refuse", "recula"], start=1, brow="fear"), over=[brillos(740, 1040)], cam=C("wide", "push"), gags=[snd(40, "desobedecieron", "drums:2", .5, dt=-.1)], name="c_desobedecieron")

# ------------------------------------------------------------------ 41–74 una guerra sin frente
X(L1(41), LU, ("map", "ib19"), top=[carta(2, "Una guerra sin frente", a0(41, .1), None)], cam=C("wide", "push"), gags=[("sfx", L0(41) + .2, "file:ting", .3)], name="g_mapa")
X(L1(42), LU, "sierra18@fog", under=[mass("lus", 9, 1, "sierra18", 200, 1720, 640, 700, 90, "guard", k=.9)], acts=[pj(K12("lus", 3), 960, 1030, "sierra18", 86, "guard", 1.08)], over=[niebla(16, (480, 940), 150)], cam=C("wide", "push"), name="g_sin_frente")
X(L1(43), -139, "tienda18", [fc("viriato_d", 1120, 890, 600, 4, "idle", fall_at=-9, fall_back=True, wp=None, sh=None)], over=[lampara18(1500, 900), oscurece(w(43, "asesinado", dt=-.2), 1.2, 150)], cam=C("full", "push"), key="interior", top=[lab(960, 130, "Viriato, 139 a. C.", w(43, "Viriato", dt=-.1), 62, box=True)], gags=[snd(43, "asesinado", "drums:2", .5)], name="g_viriato")
X(L1(44), -139, "tienda_rom", [fc(q, x, 1025, 600, p_, "soborno", brow="worried", wp=None, sh=None, at=w(44, "comprados", dt=-.3)) for q, x, p_ in (("audax", 520, 76), ("ditalcon", 960, 88), ("minuro", 1400, 104))], cam=C("full", "push"), key="interior", gags=[snd(44, "comprados", "monedas:1", .55)], name="g_comprados")
X(L1(45), LU, "sierra18@golden", [pj(K12("lus", 2), 960, 1035, "sierra18", 84, "cheer", 1.12)], under=[mass("lus", 13, 2, "sierra18", 200, 1720, 640, 760, 90, "cheer", k=.86, start=4)], cam=C("full", "push", "low"), gags=[snd(45, "vivo", "crowd:1.6", .5, dt=-.4)], name="g_ejemplo_vivo")
X(cut(46, "y recorrían"), LU, "tribola18@golden", rush("lus", 7, "tribola18", 480, 1440, 640, 1040, 960, 2, .9, hmax=540, brow="angry", mouth="shout"), over=[polvo([(560, 860, 90), (1360, 860, 90)])], cam=C("wide", "handheld"), top=[src(*ap("71"), w(46, "Apiano", dt=0))], gags=[snd(46, "bandas", "march:2", .5)], name="g_bandas")
X(cut(46, "y desapareciendo"), LU, "sierra18@morning", lucha("sierra18", wt(46, "atacando") - .3, 3, a="lus", b="l145", aa="slash", ab="rguard", wa="falcata", wb="gladius", step=.3), cam=C("full", "handheld"), gags=[snd(46, "atacando", "swords:1.4", .55)], name="g_atacan")
X(L1(46), LU, "sierra18@fog", under=[mass("l145", 7, 1, "sierra18", 420, 1500, 720, 740, 90, "look_far", k=.9)], over=[niebla(18, (460, 1000), 170)], cam=C("wide", "pull"), gags=[snd(46, "desapareciendo", "wind:2", .5)], name="g_desaparecen")
X(L1(47), LU, "tienda_rom", [tbl(960, 1035, 600, .95), fc("bruto", 960, 1005, 600, 86, "think")], cam=C("full", "push"), key="interior", name="g_calculos")
X(cut(48, "se movían"), LU, "llanura18@golden", galopan("llanura18", 4, 480, 1440, 640, 300, 5, "lusc", .7, .82), over=[polvo([(560, 860, 90), (1360, 860, 90)])], cam=C("wide", "handheld"), gags=[snd(48, "Perseguir", "gallop:2", .5)], name="g_perseguir")
X(L1(48), LU, ("map", "norte19"), over=[ring(*mp("norte19", -7.4, 40.3), 230, 190, w(48, "territorio", dt=-.1)), rio19("norte19", "Tajo", w(48, "grandes", dt=-.1), .8, 13, "Tajo", 0, 50), rio19("norte19", "Duero", w(48, "ríos", dt=-.1), .8, 13, "Duero")], cam=C("wide", "push", None, (.42, .55)), name="g_territorio")
CU(L1(49), LU, "bruto", "llanura18@overcast", 84, "sudor", .86, brow="worried", over=[lab(960, 140, "¿no las alcanza? El ridículo", w(49, "alcanzaba", dt=0), 58, box=True)], name="g_ridiculo")
CU(L1(50), LU, "bruto", "llanura18@overcast", 96, "shrug", .86, brow="raised", over=[lab(960, 140, "¿las alcanza? Poca gloria", w(50, "alcanzaba", dt=0), 58, box=True)], name="g_poca_gloria")
X(L1(51), LU, "tienda_rom", [tbl(960, 1035, 600, .95), fc("bruto", 960, 1005, 600, 88, "golpe", brow="angry")], cam=C("full", "push", "low"), key="interior", gags=[snd(51, "decisión", "poste:.6", .5)], name="g_decision")
X(L1(52), LU, "sierra18@overcast", under=[mass("lus", 9, 1, "sierra18", 260, 1660, 640, 660, 90, "rguard", k=.9)], over=[crossed(960, 640, 330, w(52, "guerreros", dt=-.2))], cam=C("wide", "push"), gags=[snd(52, "guerreros", "poste:.5", .4)], name="g_no_guerreros")
X(L1(53), LU, "castro18@storm", rush("l145", 8, "castro18", 440, 1480, 700, 1050, 960, 2, .95, hmax=560, wp="gladius"), over=[incendio([(320, 520, 90), (900, 500, 100), (1560, 520, 90)])], cam=C("wide", "handheld", "low"), gags=[snd(53, "Atacaría", "march:1.6", .5), snd(53, "ciudades", "fire:2", .4)], name="g_ciudades")
X(cut(54, "y también"), LU, "castro18@overcast", [pj(K12("lusm", 1), 700, 1030, "castro18", 78, "protege", 1.05, brow="fear"), pj(K12("lusp", 6), 1220, 1030, "castro18", 102, "protege", 1.05, brow="fear")], under=[mass("lusm", 9, 2, "castro18", 260, 1660, 720, 800, 90, "idle", k=.86, brow="fear")], cam=C("full", "push"), name="g_familias")
X(L1(54), LU, "castro18@overcast", [cosa(arcones19, 960, 970, "castro18", .85), pj(K12("l145", 1), 420, 1000, "castro18", 68, "carry", 1.05), pj(K12("l145", 6), 1500, 1000, "castro18", 112, "carry", 1.05)], cam=C("full", "push"), gags=[snd(54, "botín", "monedas:1.2", .5)], name="g_botin")
X(L1(55), LU, "camp18@morning", [pj("bruto", 960, 1035, "camp18", 86, "point", 1.34)] + [pj(K12("l145s", i), x, 1000, "camp18", p_, "dig", 1.02) for i, x, p_ in ((2, 460, 72), (5, 1460, 108))], cam=C("full", "push"), gags=[snd(55, "terreno", "chop:1.6", .4, dt=-.6)], name="g_prepara")
X(cut(56, "llamada"), -5, "scrib", [tbl(960, 1035, 600, .95), fc("estrabon", 960, 1005, 590, 86, "write")], over=[cover(1470, 400, ["Geografía"], "Estrabón", "siglo I", w(56, "Estrabón", dt=0), .05, .72)], cam=C("full", "push"), key="interior", tags=[("Estrabón", "geógrafo griego, 64 a. C. - 24 d. C.", wt(56, "Estrabón"))], name="g_estrabon")
X(L1(56), LU, "moron19@golden", [cosa(barco19, 700, 770, MO, .9), pj(K12("l145", 4), 1240, 1020, MO, 104, "idle", 1.0)], over=[lab(1310, 250, "Morón", w(56, "Morón", dt=-.2), 80, box=True), brillos(630, 830)], cam=C("wide", "push"), top=[src(*EST19("3, 3, 1"), w(56, "Morón", dt=0))], name="g_moron")
X(cut(57, "la actual"), LU, "olisipo19@day", [pj(K12("l145s", 1), 560, 1010, OL, 74, "hammer", 1.02), pj(K12("l145s", 4), 1000, 1030, OL, 90, "carry", 1.02), pj(K12("l145s", 7), 1430, 1010, OL, 106, "dig", 1.02)], cam=C("wide", "push"), top=[lab(960, 130, "Olisipo", w(57, "Olisipo", dt=-.1), 84, box=True)], gags=[snd(57, "fortificó", "chop:2", .5)], name="g_olisipo")
X(L1(57), LU, ("map", "norte19"), over=[pls(*mp("norte19", -9.14, 38.72), a0(57, 1.6)), lab(mp("norte19", -9.14, 38.72)[0] + 330, mp("norte19", -9.14, 38.72)[1] + 10, "Lisboa", w(57, "Lisboa", dt=-.1), 64, box=True), rio19("norte19", "Tajo", w(57, "entrada", dt=-.3), .8, 14, "Tajo", 60, -50), ring(*mp("norte19", -9.14, 38.72), 74, 50, w(57, "entrada", dt=0))], cam=C("full", "push", None, (.40, .82)), name="g_lisboa")
X(L1(58), LU, "moron19@morning", [cosa(barco19, 520, 720, MO, 1.0), cosa(barco19, 1280, 800, MO, 1.0, c=(120, 82, 56), vela=(210, 150, 110))], over=[brillos(630, 830), bandada_g(4)], cam=C("wide", "push"), top=[lab(960, 130, "provisiones río arriba", w(58, "provisiones", dt=-.3), 62, box=True)], gags=[snd(58, "barcos", "splash:2", .45)], name="g_barcos")
hostx(L1(59), "point", .88, 84, name="g_detalle", bg="puente19@day")
X(L1(60), LU, "camino19@overcast", [pj("bruto", 960, 1035, CM, 86, "refuse", 1.12)], cam=C("full", "push"), top=[lab(960, 130, "ni un loco...", w(60, "loco", dt=-.1), 66, box=True)], name="g_no_loco")
X(L1(61), LU, "camp18@golden", [pj("bruto", 960, 1035, "camp18", 88, "reparte", 1.34, mouth="smile"), pj(K12("l145s", 3), 520, 1010, "camp18", 70, "eat", 1.24), pj(K12("l145s", 8), 1410, 1010, "camp18", 110, "eat", 1.24)], cam=C("full", "push"), top=[lab(960, 130, "primero, el pan", w(61, "pan", dt=-.1), 70, box=True)], name="g_el_pan")
X(L1(62), LU, "castro18@storm", lucha("castro18", wt(62, "victoria") - .3, 5, a="lus", b="l145", aa="slash", ab="rguard", wa="falcata", wb="gladius", step=.6), under=[mass("lus", 10, 1, "castro18", 200, 1720, 720, 740, 90, "slash", k=.86)], cam=C("full", "handheld"), gags=[snd(62, "victoria", "swords:2", .55, dt=-.6)], name="g_no_facil")
X(cut(63, "y que morían"), LU, "castro18@golden", [pj("guerrera", 960, 1035, "castro18", 84, "slash", 1.12, brow="angry"), pj(K12("lus", 1), 500, 1005, "castro18", 68, "guard", 1.05), pj(K12("gkw", 2), 1420, 1005, "castro18", 112, "rguard", 1.05, brow="angry")], cam=C("full", "push", "low"), top=[src(*ap("71"), w(63, "Apiano", dt=0))], gags=[snd(63, "luchaban", "swords:1.8", .5)], name="g_mujeres")
X(L1(63), LU, "castro18@storm", [pj("guerrera", 960, 1030, "castro18", 86, "hurt", 1.10, mouth="line", brow="focused", eyes="half", fall_at=w(63, "grito", dt=.1))], over=[oscurece(w(63, "morían", dt=0), 1.4, 90)], cam=C("full", "push"), gags=[snd(63, "grito", "drums:2", .5)], name="g_sin_grito")
X(L1(64), LU, "sierra18@bluehour", rush("lusp", 5, "sierra18", 560, 1360, 600, 1030, 960, 31, .9, hmax=540, brow="fear", mouth="o"), cam=C("wide", "handheld"), gags=[snd(64, "huyeron", "march:1.6", .4)], name="g_montanas")
X(cut(65, "pero"), LU, "castro18@golden", [pj("bruto", 1240, 1030, "castro18", 104, "offer", 1.10), pj(K12("lusp", 1), 460, 1010, "castro18", 68, "kneel", 1.05, brow="sad"), pj(K12("lusm", 3), 800, 1025, "castro18", 78, "kneel", 1.05, brow="sad")], cam=C("full", "push"), top=[lab(960, 130, "la vida, sí", w(65, "vida", dt=-.1), 66, box=True)], name="g_perdon")
X(L1(65), LU, "castro18@golden", [cosa(arcones19, 960, 970, "castro18", .85), pj("bruto", 1420, 1015, "castro18", 110, "point", 1.05), pj(K12("lusp", 1), 480, 1005, "castro18", 70, "mourn", 1.02)], cam=C("full", "push"), top=[lab(960, 130, "los bienes, no", w(65, "bienes", dt=-.2), 66, RED_, box=True), src(*ap("71"), w(65, "bienes", dt=0))], gags=[snd(65, "bienes", "monedas:1", .5)], name="g_bienes")
X(L1(66), LU, ("map", "ib19"), over=[ring(*mp("ib19", -2.44, 41.81), 130, 90, w(66, "pesadilla", dt=-.2))], cam=C("wide", "push", None, (.5, .32)), gags=[snd(66, "pesadilla", "thunder:2", .45)], name="g_otra_parte")
X(L1(67), LI, "sierra18@storm", acts=[pj("jefe_n19", 960, 1035, "sierra18", 86, "guard", 1.12, brow="angry")] + [pj(K12("num", i), x, 1000, "sierra18", p_, "guard", 1.04) for i, x, p_ in ((1, 500, 72), (4, 1420, 108))], cam=C("full", "push", "low"), top=[bt(["NUMANCIA"], a0(67, .2), 130, 170)], gags=[snd(67, "Numancia", "drums:2", .6)], name="g_numancia")
X(L1(68), LI, "camp18@overcast", [pj("mancino", 700, 1030, "camp18", 78, "tratado", 1.32, brow="sad"), pj("jefe_n19", 1220, 1030, "camp18", 102, "exige", 1.32, brow="angry")], cam=C("full", "push"), tags=[("Cayo Hostilio Mancino", "cónsul en 137 a. C.", wt(68, "Mancino") - .1)], name="g_mancino")
X(L1(69), LI, "parch", under=[mass("l145", 20, 4, "llanura18", 120, 1040, 620, 800, 90, "hurt", k=.72, key=None), mass("num", 4, 2, "llanura18", 1360, 1680, 700, 800, 90, "guard", k=.80)], over=[lab(580, 330, "40.000 romanos", w(69, "cuarenta", dt=-.1), 80, box=True), lab(1500, 330, "4.000", w(69, "cuatro", dt=-.1), 100, RED_, box=True), lab(1500, 430, "numantinos", w(69, "numantinos", dt=-.2), 60, box=True)], key="paper", cam=C("wide", None), top=[src(*LIV19, w(69, "Livio", dt=0))], name="g_cifras")
hostx(L1(70), "shrug", .86, 84, brow="raised", top=[lab(960, 140, "¿40.000?", w(70, "cifra", dt=-.1), 80, box=True)], name="g_exagerada")
CU(L1(71), LI, "mancino", "camp18@storm", 88, "mourn", .92, brow="sad", gags=[snd(71, "humillación", "drums:1.4", .5)], name="g_humillacion")
X(L1(72), LI, "camp18@bluehour", [pj(K12("l145s", i), x, 1015, "camp18", p_, a, 1.02, brow="worried") for i, x, p_, a in ((1, 520, 74, "mira"), (4, 960, 90, "sudor"), (6, 1400, 106, "escucha"))], over=[lluviafina()], cam=C("full", "push"), gags=[("sfx", L0(72), "rain:2", .4)], name="g_ambiente")
X(L1(73), LI, "llanura18@storm", dead("l145", [(360, 800), (700, 930), (1080, 830), (1480, 950), (1640, 800)], "llanura18"), under=[pj("signif", 960, 760, "llanura18", 88, "estandarte", 1.0, brow="sad")], cam=C("wide", "push"), top=[lab(960, 130, "Roma podía perder", w(73, "Roma", dt=0), 70, RED_, box=True)], gags=[snd(73, "perder", "thunder:2", .4)], name="g_podia_perder")
X(L1(74), LI, "camino19@golden", [pj("bruto_h", 960, 1040, CM, 86, "point", 1.12)], under=[mass("l145", 13, 2, CM, 200, 1720, 640, 760, 90, "idle", k=.86)], cam=C("full", "push", "low"), gags=[snd(74, "lejos", "tuba:1.6", .45, dt=-.4)], name="g_mas_lejos")


# ------------------------------------------------------------------ 75–107 hacia el borde del mundo
X(cut(75, "Bruto"), LI, ("map", "norte19"), over=[rio19("norte19", "Duero", a0(75, .1), 1.4, 15, "Duero", 0, -56, 66)], cam=C("wide", "push", None, (.45, .4)), top=[carta(3, "Hacia el borde del mundo", a0(75, .1), None)], gags=[("sfx", L0(75) + .2, "file:ting", .3)], name="b_mapa_duero")
X(L1(75), LI, "duero19@golden", [moj("bruto_h", 960, 830, "duero19", 88, "point", 1.25, .26)] + vadean("l145", "duero19", [(420, 720, 340, 820), (690, 700, 640, 790), (1240, 700, 1290, 790), (1500, 720, 1580, 820)], start=2, k=1.15), over=[brillos(610, 830)], cam=C("full", "push"), gags=[snd(75, "cruzó", "splash:2", .55, dt=-.6)], name="b_cruza_duero")
X(L1(76), LI, "ocaso19@fog", [pj(K12("l145", 3), 660, 1020, OC, 78, "look_far", 1.08), pj(K12("l145", 9), 1260, 1020, OC, 102, "recula", 1.08)], over=[niebla(16, (430, 760), 170)], cam=C("wide", "push"), top=[lab(960, 130, "el borde del mundo", w(76, "borde", dt=-.1), 72, box=True)], gags=[snd(76, "borde", "wind:3", .5, dt=-.6)], name="b_borde")
X(cut(77, "y que"), LI, "castro19@storm", lucha(CT, wt(77, "guerra") - .3, 1, a="l145", b="gko", step=.5), under=[mass("l145", 12, 1, CT, 200, 1720, 690, 710, 90, "rstab", k=.9), incendio([(420, 470, 70), (1500, 470, 70)])], cam=C("full", "handheld"), top=[src(*ap("72"), w(77, "Apiano", dt=0))], gags=[snd(77, "guerra", "swords:2", .55)], name="b_guerra")
X(L1(77), LI, "castro19@overcast", [pj("bruto", 1330, 1025, CT, 108, "point", 1.10), pj(K12("gkp", 1), 420, 1000, CT, 72, "chained", 1.02), pj(K12("gkm", 2), 700, 1010, CT, 80, "chained", 1.02), pj(K12("gkp", 5), 970, 1000, CT, 88, "chained", 1.02)], cam=C("full", "push"), top=[lab(960, 130, "rehenes", w(77, "rehenes", dt=-.1), 76, RED_, box=True)], name="b_rehenes")
hostx(L1(78), "think", .88, 84, brow="raised", name="b_que_habia", bg="limia19@overcast")
X(L1(79), -5, "castro19@fog", [pj("estrabon", 960, 1035, CT, 88, "tale", 1.10)], under=[mass("gkp", 7, 1, CT, 260, 1660, 740, 760, 90, "idle", k=.92), mass("gkm", 5, 1, CT, 400, 1500, 790, 800, 90, "idle", k=.92)], over=[niebla(8, (440, 640), 90)], cam=C("full", "push"), top=[src(*EST19("3, 3, 7"), w(79, "Estrabón", dt=0))], name="b_montaneses")
X(L1(80), LI, "castro19@day", [cosa(cesta19, 960, 950, CT, 1.0), pj(K12("gkm", 1), 470, 1010, CT, 74, "eat", 1.05), pj(K12("gkp", 4), 1450, 1010, CT, 108, "eat", 1.05)], cam=C("full", "push"), top=[lab(960, 130, "pan de bellota, 8 meses al año", w(80, "dos", dt=0), 62, box=True)], name="b_bellota")
X(L1(81), LI, "castro19@golden", [pj(K12("gko", 2), 520, 1020, CT, 74, "drink", 1.08), pj(K12("gkp", 6), 960, 1035, CT, 90, "toast", 1.08, mouth="smile"), pj(K12("gkm", 4), 1400, 1020, CT, 106, "drink", 1.08)], cam=C("full", "push"), top=[lab(620, 130, "agua y cerveza", w(81, "agua", dt=-.1), 62, box=True), lab(1360, 130, "vino: escaso", w(81, "vino", dt=-.1), 62, RED_, box=True)], name="b_cerveza")
X(L1(82), LI, "castro19@golden", [cosa(cesta19, 1080, 960, CT, 1.0, kind="manteca"), pj(K12("gkm", 3), 520, 1015, CT, 74, "offer", 1.08)], cam=C("full", "push"), top=[lab(960, 130, "manteca, no aceite", w(82, "manteca", dt=-.1), 64, box=True)], name="b_manteca")
X(L1(83), LI, "castro19@night", [fc(K12("gkp", i), x, g, H12(CT, g, .95), p_, "idle", fall_at=-9, fall_back=True, wp=None, sh=None) for i, x, g, p_ in ((2, 900, 850, 6), (7, 1130, 920, 176))], over=[oscurece(-1, .1, 40)], cam=C("full", "push"), gags=[snd(83, "dormían", "night:2", .5)], name="b_suelo")
X(L1(84), -5, "scrib", [tbl(960, 1035, 600, .95), fc("estrabon", 960, 1005, 590, 86, "shrug", wp=None)], cam=C("full", "push"), key="interior", top=[lab(960, 120, "nunca estuvo en Hispania", w(84, "nunca", dt=-.1), 62, RED_, box=True)], name="b_nunca_estuvo")
CU(L1(85), LI, K12("l145", 6), "camino19@fog", 84, "look_far", .92, eyes="wide", name="b_ojos_soldados")
X(cut(86, "una tierra"), LI, "casa19@golden", [pj("madre_it", 640, 1010, CS, 76, "lleva", 1.05), pj("soldado19_s", 1080, 1030, CS, 96, "toast", 1.08, mouth="smile")], cam=C("full", "push"), top=[lab(960, 130, "Italia: vino y aceite", w(86, "Italia", dt=-.2), 62, box=True)], gags=[snd(86, "Italia", "pajaros:1.6", .4)], name="b_italia")
X(L1(86), LI, "camino19@overcast", [pj("soldado19", 960, 1035, CM, 88, "mira", 1.10, brow="sad")], over=[lluviafina(110)], cam=C("full", "push"), top=[lab(960, 130, "otro mundo", w(86, "otro", dt=-.1), 78, box=True)], gags=[snd(86, "tierra", "rain:3", .4)], name="b_otro_mundo")
X(L1(87), LI, "camino19@bluehour", marching("l145", CM, 440, 3, 4, 600, 1040, 780, 1160, 6, hmul=.88, brow="sad"), cam=C("wide", "pull"), gags=[snd(87, "marcha", "march:3", .5, dt=-.5)], name="b_cada_dia")
X(L1(88), LI, "limian19@fog", under=[ejercito(start=3)], acts=fila(["look_far", "idle", "S", "point", "idle"], start=2), over=[niebla(10, (440, 700), 120), brillos(740, 1040)], cam=C("wide", "push"), gags=[snd(88, "río", "rio:2", .5, dt=-.5)], name="b_otro_rio")
X(L1(89), 140, "scrib", [tbl(960, 1035, 600, .95), fc("apiano", 960, 1005, 590, 86, "write")], over=[cover(1470, 420, ["Sobre", "Iberia"], "Apiano", "siglo II", w(89, "Apiano", dt=0), .05, .72)], cam=C("wide", "push"), key="interior", tags=[("Apiano de Alejandría", "historiador griego, siglo II d. C.", wt(89, "Apiano"))], name="b_apiano")
X(L1(90), 140, "parch", over=[cite([("el primero de los romanos", w(90, "primer", dt=-.2)), ("que pensó en cruzar este río", w(90, "pensó", dt=-.1))], 66, 470)], key="paper", cam=C("wide", "push"), top=[src(*ap("72 (traducción libre)"), w(90, "Bruto", dt=0))], name="b_frase")
hostx(cut(91, "no el"), "point", .92, 84, name="b_fijate", bg="univ19")
X(L1(91), LI, "limia19@golden", [moj("bruto", 960, 800, LM, 88, "idle", 1.3, .30)], over=[brillos(600, 830), crossed(960, 560, 200, w(91, "cruzó", dt=-.2))], cam=C("full", "push"), top=[lab(960, 130, "¿el primero en cruzar?", w(91, "primero", dt=-.1), 62, box=True)], gags=[snd(91, "cruzó", "poste:.5", .45)], name="b_no_cruzo")
CU(L1(92), LI, "bruto", "limia19@golden", 86, "think", .92, mouth="smirk", over=[lab(960, 140, "el primero al que se le ocurrió", w(92, "primero", dt=-.1), 60, box=True)], name="b_se_le_ocurrio")
X(L1(93), LI, "limia19@fog", over=[brillos(600, 830)], cam=C("wide", "push"), top=[palabra(960, 560, "LETE", w(93, "Lete", dt=-.2), None, 260), lab(960, 800, "en griego", w(93, "griegos", dt=-.1), 60, box=True)], gags=[snd(93, "Lete", "splash:1", .4)], name="b_lete")
X(L1(94), LI, "limia19@fog", over=[brillos(600, 830)], cam=C("wide", "push"), top=[palabra(960, 560, "OBLIVIO", w(94, "Oblivio", dt=-.2), None, 240), lab(960, 800, "en latín", w(94, "romanos", dt=-.1), 60, box=True)], gags=[snd(94, "Oblivio", "splash:1", .4)], name="b_oblivio")
X(L1(95), LI, "limia19@bluehour", over=[niebla(8, (560, 860), 110), brillos(600, 830, col=(210, 230, 244))], cam=C("wide", "push"), top=[palabra(520, 440, "LETE", a0(95, -.4), None, 130), palabra(1380, 440, "OBLIVIO", a0(95, -.4), None, 130), palabra(960, 700, "OLVIDO", w(95, "olvido", dt=-.2), w(95, "olvido", dt=.4), 230)], gags=[snd(95, "olvido", "drums:1.6", .5)], name="b_olvido")
X(cut(96, "los soldados"), -20, "scrib", [tbl(960, 1035, 600, .95), fc("livio", 960, 1005, 590, 86, "write")], cam=C("full", "push"), key="interior", top=[lab(960, 130, "«Períocas», 55", w(96, "resumen", dt=-.1), 62, box=True)], name="b_livio_resumen")
X(L1(96), LI, "limian19@golden", under=[ejercito(start=7)], acts=fila(["refuse", "refuse", "S", "recula", "refuse"], start=10, brow="fear"), over=[brillos(740, 1040)], cam=C("full", "push"), top=[src(*LIV19, w(96, "soldados", dt=0))], gags=[snd(96, "negaron", "drums:1.6", .5)], name="b_se_negaron")
X(L1(97), NOW, "parch", over=[cite([("«...»", a0(97, 0))], 200, 480)], key="paper", cam=C("full", "push"), name="b_nada_mas")
X(L1(98), LI, "limian19@sunset", under=[ejercito(start=2)], acts=fila(["idle", "S", "idle"], start=4, xs=[500, 960, 1420]), over=[brillos(740, 1040)], cam=C("wide", "push"), top=[lab(960, 930, "¿cuánto duró?", w(98, "cuánto", dt=-.1), 66, box=True)], name="b_cuanto")
two(L1(99), LI, "limian19@overcast", (K12("l145", 1), "shout", dict(brow="angry")), (K12("l145", 12), "idle", dict(brow="worried", mouth="line")), name="b_gritaron")
X(L1(100), LI, "limian19@overcast", under=[ejercito(rows=3, g1=660, start=6)], acts=[pj(K12("l145", 4), 960, 712, LN, 88, "refuse", 1.3, brow="angry")], over=[lab(960, 330, "¿quién?", w(100, "quién", dt=-.1), 84, RED_, box=True)], cam=C("full", "push"), name="b_primero")
X(cut(101, "y que"), LI, "limian19@golden", under=[ejercito(cols=20, rows=5, start=1)], over=[brillos(740, 1040)], cam=C("wide", "pull"), gags=[snd(101, "detuvo", "march:.8", .5, dt=-.8)], name="b_se_detuvo")
X(L1(101), LI, "limia19@golden", [pj("bruto", 960, 1035, LM, 88, "idle", 1.12, brow="worried")], over=[brillos(600, 830)], cam=C("wide", "push"), gags=[snd(101, "agua", "rio:3", .45, dt=-1)], name="b_solo_general")
hostx(L1(102), "talk", .88, 84, mouth="smirk", name="b_dentro_momento")
X(L1(103), NOW, "limia19@day", [fc("host", 700, 1035, 640, 80, "wave", mouth="smile")], over=[brillos(600, 830)], cam=C("full", "push"), top=[bt(["¡No te olvides!"], w(103, "olvide", dt=-.2), 92, 180)], gags=[snd(103, "olvide", "file:ting", .35)], name="b_favor")
X(L1(104), NOW, "parch", top=[sub_card], key="paper", cam=C("wide", None), gags=[snd(104, "botón", "file:pop", .35), snd(104, "campana", "file:ting", .4)], name="b_suscribete")
hostx(L1(105), "think", .86, 84, mouth="smile", over=[lab(960, 140, "te refrescamos la memoria", w(105, "refrescamos", dt=-.1), 58, box=True)], name="b_memoria", bg="puente19@golden")
X(L1(106), LI, "limian19@sunset", under=[ejercito(start=4)], acts=fila(["idle", "mira", "S", "idle", "look_far"], start=9), over=[brillos(740, 1040)], cam=C("wide", "push"), gags=[snd(106, "orilla", "rio:1.6", .5, dt=-.5)], name="b_volvamos")
CU(L1(107), LI, "soldado19", "limian19@bluehour", 86, "sudor", .86, brow="fear", eyes="wide", gags=[snd(107, "miedo", "drums:1.6", .45)], name="b_miedo")

# ------------------------------------------------------------------ 108–163 ¿por qué «Olvido»?
X(L1(108), NOW, ("map", "hoy19"), over=[rio19("hoy19", "Limia", None, 1, 14)], top=[carta(4, "¿Por qué «Olvido»?", a0(108, .1), None)], cam=C("wide", "push", None, (.45, .55)), gags=[("sfx", L0(108) + .2, "file:ting", .3)], name="o_solo_nombre")
X(L1(109), LI, "hades19", [pj(K12("alma", i), x, g, "hades19", p_, "idle", 1.0) for i, x, g, p_ in ((1, 520, 960, 74), (4, 960, 1010, 90), (6, 1420, 960, 108))], over=[niebla(10, (560, 960), 90)], cam=C("wide", "push"), gags=[snd(109, "lugar", "wind:3", .5, dt=-1)], name="o_un_lugar")
X(L1(110), LI, "hades19", acts=[pj(K12("alma", i), x, 960, "hades19", p_, "idle", 1.0) for i, x, p_ in ((3, 300, 70), (6, 1620, 110))], over=[brillos(570, 830, 90, col=(210, 240, 250)), niebla(8, (560, 860), 80)], cam=C("wide", "push"), top=[palabra(960, 690, "LETE", w(110, "Lete", dt=-.1), None, 190, (226, 244, 250), (20, 40, 60)), lab(960, 130, "río del más allá", w(110, "más", dt=-.2), 62, box=True)], gags=[snd(110, "ríos", "rio:2.4", .45)], name="o_rio_mas_alla")
X(cut(111, "cuenta"), -375, "academia19@golden", [pj("platon", 960, 1035, AC, 88, "tale", 1.10)], cam=C("full", "push"), tags=[("Platón", "filósofo griego, c. 427-347 a. C.", wt(111, "Platón") - .1)], top=[src("Platón, «República»", "libro X", w(111, "siglos", dt=0))], name="o_platon")
X(L1(111), -380, "llanura18@bluehour", [pj("er", 960, 1030, "llanura18", 88, "yawn", 1.12, brow="raised")], over=[humo(0, 6, (880, 1050), 60, (206, 214, 226))], cam=C("full", "push"), top=[lab(960, 130, "Er, el soldado que regresa", w(111, "Er", dt=-.1), 62, box=True)], gags=[snd(111, "muere", "wind:2", .45)], name="o_er")
X(L1(112), -380, "hades19", [pj(K12("alma", i), x, g, "hades19", p_, "bebe", 1.02, off=o) for i, x, g, p_, o in ((0, 480, 1000, 76, 0), (2, 960, 1030, 90, .7), (5, 1440, 1000, 104, 1.4))], over=[brillos(570, 830, 80, col=(210, 240, 250))], cam=C("full", "push"), gags=[snd(112, "beber", "splash:1.4", .45)], name="o_beben")
X(L1(113), -380, "hades19", [pj(K12("alma", 2), 960, 1030, "hades19", 88, "olvida", 1.12)], over=[velo19(w(113, "olvidaban", dt=-.2), 1.2, (200, 224, 236), 90)], cam=C("full", "push"), gags=[snd(113, "olvidaban", "rio:1.6", .4)], name="o_olvidan")
X(L1(114), -380, "hades19", [pj("er", 960, 1030, "hades19", 86, "refuse", 1.14, brow="focused")], cam=C("full", "push"), top=[lab(960, 130, "Er no bebió", a0(114, .05), 72, box=True)], gags=[("sfx", L0(114), "drums:1", .45)], name="o_no_bebio")
X(L1(115), -380, "academia19@dawn", [pj("er", 960, 1035, AC, 88, "tale", 1.10, mouth="talk")], cam=C("full", "push"), name="o_pudo_contarlo")
X(L1(116), LI, "camino19@dawn", [pj("soldado19_s", 960, 1035, CM, 88, "mira", 1.12, brow="sad")], cam=C("full", "push"), gags=[snd(116, "casa", "wind:2.4", .4, dt=-.8)], name="o_imagina")
CU(L1(117), LI, "soldado19_s", "camino19@dawn", 86, "think", .94, brow="sad", name="o_que_le_queda")
_tr = lambda: [pj("soldado19_s", 420, 1035, LM, 76, "mira", 1.05, brow="sad")]
X(L1(118), LI, "limia19@golden", _tr(), cam=C("wide", None), top=[recuerdo(1180, 430, 270, "madre", a0(118, -.05))], gags=[("sfx", L0(118), "file:ting", .25)], name="o_madre")
X(L1(119), LI, "limia19@golden", _tr(), cam=C("wide", None), top=[recuerdo(850, 300, 150, "madre", a0(119, -9)), recuerdo(1300, 480, 270, "hijos", a0(119, -.05), seed=2)], gags=[("sfx", L0(119), "file:ting", .25)], name="o_hijos")
X(L1(120), LI, "limia19@golden", _tr(), cam=C("wide", None), top=[recuerdo(850, 300, 150, "madre", a0(120, -9)), recuerdo(1230, 230, 150, "hijos", a0(120, -9), seed=2), recuerdo(1400, 610, 260, "camino", a0(120, -.05), seed=3)], gags=[("sfx", L0(120), "file:ting", .25)], name="o_camino")
X(L1(121), LI, "limia19@bluehour", [pj("soldado19_s", 420, 1035, LM, 76, "recula", 1.05)], over=[brillos(600, 830, col=(210, 230, 244))], cam=C("wide", None), top=[recuerdo(850, 300, 170, "madre", a0(121, -9), w(121, "borra", dt=-.1)), recuerdo(1250, 250, 170, "hijos", a0(121, -9), w(121, "borra", dt=.25), seed=2), recuerdo(1500, 560, 190, "camino", a0(121, -9), w(121, "borra", dt=.6), seed=3)], gags=[snd(121, "borra", "splash:1.6", .5)], name="o_borra")
X(L1(122), LI, "limian19@night", under=[ejercito(start=6)], acts=fila(["mira", "S", "sudor"], start=5, xs=[480, 960, 1440], brow="fear"), over=[niebla(10, (640, 980), 120), oscurece(-1, .1, 30)], cam=C("full", "push"), top=[lab(960, 960, "¿el río de los muertos?", w(122, "muertos", dt=-.4), 64, box=True)], gags=[snd(122, "muertos", "night:2", .45, dt=-.6)], name="o_creian")
hostx(L1(123), "shrug", .86, 84, brow="raised", name="o_no_podemos", bg="limia19@fog")
X(L1(124), -20, "scrib", [tbl(960, 1035, 600, .95), fc("livio", 960, 1005, 590, 86, "shrug")], cam=C("full", "push"), key="interior", top=[lab(960, 130, "¿el motivo? No lo dice", w(124, "motivo", dt=-.3), 62, RED_, box=True)], name="o_livio_no_explica")
X(L1(125), 130, "scrib", [tbl(960, 1035, 600, .95), fc("floro", 960, 1005, 590, 88, "tale")], over=[cover(1470, 420, ["Epítome"], "Floro", "siglo II", w(125, "Floro", dt=0), .05, .72)], cam=C("wide", "push"), key="interior", tags=[("Lucio Anneo Floro", "historiador romano, siglo II d. C.", wt(125, "Floro") - .1)], name="o_floro")
X(L1(126), LI, "limia19@fog", over=[niebla(12, (560, 860), 130)], cam=C("wide", "push"), top=[palabra(960, 640, "OLVIDO", w(126, "sugiere", dt=-.1), None, 230)], name="o_lo_sugiere")
hostx(L1(127), "point", .86, 84, name="o_otra_pista")
X(cut(128, "habla"), 90, "scrib", [tbl(960, 1035, 600, .95), fc("silio", 960, 1005, 590, 86, "write")], cam=C("full", "push"), key="interior", tags=[("Silio Itálico", "poeta romano, siglo I d. C.", wt(128, "Silio") - .1)], top=[src("Silio Itálico, «Púnica»", "libro 1", w(128, "romano", dt=0))], name="o_silio")
X(L1(128), 90, "limia19@golden", over=[brillos(600, 830, 170, 7, (255, 226, 130)), brillos(850, 1000, 60, 9, (255, 230, 150), 4)], cam=C("full", "push", None, (.5, .72)), top=[lab(960, 130, "arenas brillantes", w(128, "arenas", dt=-.1), 66, box=True)], gags=[snd(128, "río", "rio:3", .45)], name="o_arenas")
X(L1(129), 90, "hades19", under=[mass("alma", 7, 1, "hades19", 300, 1620, 900, 910, 90, "olvida", k=.95)], over=[brillos(570, 830, 110, col=(230, 236, 200)), niebla(8, (560, 860), 80)], cam=C("wide", "push"), top=[lab(960, 130, "como el Lete del infierno", w(129, "Lete", dt=-.1), 62, box=True)], name="o_lete_infierno")
X(L1(130), 90, "parch", over=[timeline(560, -150, 110, [(-137, "Bruto en el río", w(130, "Bruto", dt=-1.2), True), (85, "Silio Itálico", a0(130, .1), False)], a0(130, 0), w(130, "Bruto"))], key="paper", cam=C("wide", None), top=[lab(960, 170, "más de 200 años", w(130, "doscientos", dt=-.1), 78, RED_, box=True)], name="o_doscientos")
X(L1(131), 90, "parch", over=[papel(610, 480, ["Limia", "el río de Hispania"], a0(131, .05), 270, -.04, size=46), papel(1310, 480, ["Lete", "el río de los muertos"], a0(131, 1.0), 270, .04, size=46), lab(960, 480, "=", w(131, "unir", dt=0), 170, RED_)], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(131) + .05, "file:pop", .3), ("sfx", L0(131) + 1.0, "file:pop", .3)], name="o_unir")
hostx(L1(132), "talk", .90, 84, brow="raised", name="o_pregunta_mejor", bg="puente19@day")
X(L1(133), NOW, "puente19@golden", [pj("lectora", 960, 1030, PU, 88, "think", 1.10)], over=[brillos(640, 830)], cam=C("full", "push"), top=[lab(960, 130, "¿por qué «Olvido»?", a0(133, .1), 70, box=True)], name="o_por_que_galicia")
X(L1(134), -5, "scrib", [tbl(960, 1035, 600, .95), fc("estrabon", 960, 1005, 590, 88, "tale")], over=[cover(1470, 420, ["Geografía"], "Estrabón", "libro 3", w(134, "Estrabón", dt=-.3), .05, .72)], cam=C("full", "push"), key="interior", top=[], name="o_respuesta")
CU(L1(135), -5, "estrabon", "scrib", 86, "refuse", .90, key="interior", over=[lab(960, 150, "¿magia?", w(135, "magia", dt=-.1), 76, box=True), crossed(960, 150, 110, w(135, "magia", dt=.25))], name="o_no_magia")
X(L1(136), -200, "camino19@storm", under=[mass("clt", 7, 1, CM, 260, 1660, 700, 720, 90, "mourn", k=.95)], cam=C("wide", "handheld"), top=[lab(960, 130, "un desastre", w(136, "desastre", dt=-.1), 84, RED_, box=True)], gags=[snd(136, "desastre", "thunder:1.6", .5)], name="o_desastre")
X(cut(137, "hicieron"), -141, "llanura18@golden", [pj("jefe_c", 660, 1030, "llanura18", 78, "point", 1.10), pj("jefe_t", 1260, 1030, "llanura18", 102, "jura", 1.08)], under=[mass("clt", 6, 3, "llanura18", 120, 820, 640, 780, 90, "idle", k=.86), mass("tdl", 6, 3, "llanura18", 1100, 1800, 640, 780, 90, "idle", k=.86)], cam=C("full", "push"), top=[lab(520, 130, "célticos", w(137, "célticos", dt=-.1), 66, box=True), lab(1400, 130, "túrdulos", w(137, "túrdulos", dt=-.1), 66, box=True)], name="o_dos_pueblos")
X(L1(137), -141, ("map", "ib19"), over=[rt([mp("ib19", -6.6, 38.0), mp("ib19", -7.4, 39.4), mp("ib19", -7.9, 40.8), mp("ib19", -8.2, 41.8)], w(137, "expedición", dt=-.3), 1.6)], cam=C("full", "push", None, (.27, .4)), top=[src(*EST19("3, 3, 5"), w(137, "noroeste", dt=-.2))], gags=[snd(137, "expedición", "march:1.6", .4)], name="o_expedicion")
X(L1(138), -141, "limia19@day", vadean("clt", LM, [(520, 640, 420, 800), (820, 620, 780, 780)], start=1, k=1.15) + vadean("tdl", LM, [(1120, 620, 1160, 780), (1400, 640, 1520, 800)], start=2, k=1.15), over=[brillos(600, 830)], cam=C("full", "push"), gags=[snd(138, "Cruzaron", "splash:1.6", .55)], name="o_cruzaron")
X(L1(139), -141, "limia19@storm", lucha(LM, wt(139, "pelearon") - .3, 1, a="clt", b="tdl", aa="slash", ab="guard", wa="falcata", wb="falcata", g=(1010, 930, 1010), step=.4), cam=C("full", "handheld"), gags=[snd(139, "pelearon", "swords:2", .55)], name="o_pelearon")
X(L1(140), -141, "limia19@overcast", [pj("jefe_c", 960, 1035, LM, 88, "hurt", 1.10, wp=None, sh=None, fall_at=w(140, "perdieron", dt=.1)), pj(K12("clt", 3), 460, 1000, LM, 72, "mourn", 1.02, wp=None), pj(K12("clt", 5), 1460, 1000, LM, 108, "mourn", 1.02, wp=None)], cam=C("full", "push"), gags=[snd(140, "jefe", "drums:2", .5)], name="o_pierden_jefe")
X(L1(141), -141, "camino19@overcast", [pj(K12("clt", i), x, 760, CM, p_, "idle", 1.0, route=[(x, 760), (x1, g1)], hz=440, brow="sad", wp=None) for i, x, x1, g1, p_ in ((0, 860, 260, 980, 74), (2, 940, 720, 1040, 84), (4, 1010, 1210, 1040, 96), (6, 1080, 1680, 980, 106))], cam=C("wide", "pull"), gags=[snd(141, "deshizo", "wind:2", .45)], name="o_se_deshizo")
X(L1(142), -140, "castro19@day", [pj(K12("clt", 1), 480, 1010, CT, 74, "hammer", 1.02, wp=None), pj(K12("gkm", 0), 960, 1030, CT, 90, "lleva", 1.05), pj(K12("clt", 4), 1420, 1010, CT, 106, "carry", 1.02, wp=None)], cam=C("full", "push"), gags=[snd(142, "vivir", "chop:1.4", .4, dt=-.8)], name="o_se_quedan")
X(L1(143), -140, "llanura18@sunset", [pj(K12("lusm", 2), 700, 1025, "llanura18", 78, "look_far", 1.08, brow="sad"), pj(K12("lusp", 5), 1220, 1025, "llanura18", 102, "look_far", 1.05, brow="sad")], cam=C("full", "push"), top=[lab(960, 130, "nunca regresaron", w(143, "Nunca", dt=0), 72, RED_, box=True)], gags=[("sfx", L0(143), "wind:2", .45)], name="o_nunca")
X(L1(144), -5, "limia19@bluehour", over=[brillos(600, 830, col=(210, 230, 244)), niebla(8, (560, 860), 100)], cam=C("wide", "push"), top=[palabra(960, 660, "RÍO DEL OLVIDO", w(144, "río", dt=-.1), None, 160), src(*EST19("3, 3, 5"), w(144, "Estrabón", dt=0))], gags=[snd(144, "Olvido", "rio:1.6", .45)], name="o_recibio_nombre")
hostx(L1(145), "point", .94, 84, name="o_piensalo", bg="limia19@bluehour")
X(L1(146), LI, "limia19@fog", vadean("clt", LM, [(620, 780, 700, 630), (960, 800, 960, 640), (1300, 780, 1220, 630)], start=7, k=1.1), over=[niebla(16, (520, 820), 190)], cam=C("wide", "pull"), top=[lab(960, 940, "cruzaron... y no volvieron", w(146, "cruzaron", dt=-.1), 64, box=True)], gags=[snd(146, "cruzaron", "splash:2", .45)], name="o_vista_desde_sur")
X(L1(147), NOW, "univ19", [pj("inv_a", 960, 1035, "univ19", 88, "talk", 1.35)], cam=C("full", "push"), key="interior", tags=[("Juan Carlos Olivares", "historiador (representación)", wt(147, "Juan") - .1)], name="o_olivares")
X(L1(148), NOW, "parch", over=[timeline(560, -146, -132, [(-141, "¿la migración?", w(148, "ciento", dt=-.1), True), (-137, "Bruto en el Limia", w(148, "Bruto", dt=-.4), False)], a0(148), w(148, "Bruto"))], key="paper", cam=C("wide", None), top=[lab(960, 170, "hipótesis de Olivares", w(148, "migración", dt=0), 60, box=True)], name="o_141")
hostx(L1(149), "refuse", .86, 84, over=[lab(960, 140, "es una hipótesis", w(149, "hipótesis", dt=-.1), 64, RED_, box=True)], name="o_hipotesis")
X(L1(150), LI, "limian19@overcast", under=[ejercito(start=11)], acts=fila(["mira", "escucha", "S", "refuse", "sudor"], start=13, brow="fear"), over=[brillos(740, 1040)], cam=C("full", "push"), name="o_no_temian_solo")
X(L1(151), LI, "camp18@night", [pj(K12("l145s", 1), 960, 1035, "camp18", 88, "tale", 1.25, brow="fear"), pj(K12("l145s", 4), 480, 1015, "camp18", 74, "escucha", 1.2, brow="fear"), pj(K12("l145s", 7), 1450, 1015, "camp18", 106, "escucha", 1.2, brow="worried")], over=[lampara18(960, 1010, .9)], cam=C("full", "push"), top=[lab(960, 130, "una historia reciente", w(151, "historia", dt=-.1), 64, box=True)], gags=[snd(151, "historia", "night:2", .45, dt=-.5)], name="o_reciente")
X(L1(152), NOW, "univ19", [pj("inv_a", 960, 1035, "univ19", 86, "think", 1.35)], cam=C("full", "push"), key="interior", top=[lab(960, 120, "¿y si la leyenda es más antigua?", w(152, "leyenda", dt=-.1), 60, box=True)], name="o_matiz")
X(L1(153), NOW, "univ19", [pj("inv_b", 960, 1035, "univ19", 90, "talk", 1.35)], cam=C("full", "push"), key="interior", tags=[("Marco García Quintela", "Universidad de Santiago (representación)", wt(153, "Marco") - .1)], name="o_quintela")
X(L1(154), NOW, "univ19", [pj("inv_b", 960, 1035, "univ19", 84, "refuse", 1.38)], cam=C("full", "push"), key="interior", top=[lab(600, 130, "¿historia?", w(154, "historia", dt=-.1), 70, box=True), crossed(600, 130, 110, w(154, "historia", dt=.3)), lab(1320, 130, "un mito", w(154, "mito", dt=-.1), 78, RED_, box=True)], name="o_es_mito")
X(L1(155), -200, "limia19@bluehour", [pj(K12("gkp", 3), 520, 1025, LM, 76, "look_far", 1.08), pj(K12("gkm", 5), 1400, 1025, LM, 104, "pray", 1.05)], under=[mass("alma", 11, 1, LM, 300, 1640, 578, 582, 90, "idle", k=1.1)], over=[niebla(16, (500, 780), 150), brillos(600, 830, col=(210, 230, 244))], cam=C("wide", "push"), top=[lab(560, 130, "este mundo", w(155, "este", dt=-.1), 62, box=True), lab(1360, 130, "el otro", w(155, "otro", dt=-.1), 62, box=True)], name="o_agua_que_separa")
two(L1(156), -100, "castro19@day", (K12("gkp", 2), "talk", dict(mouth="talk")), ("griego19", "escucha", dict(brow="raised")), top=[lab(560, 130, "¿Limia?", w(156, "nombre", dt=-.1), 74, box=True), lab(1360, 130, "¿¡Lete!?", w(156, "Lete", dt=-.1), 74, RED_, box=True)], name="o_les_sono")
hostx(L1(157), "point", .88, 84, name="o_fijate", bg="limia19@day")
X(L1(158), LI, "camino19@day", marching("l145", CM, 440, 3, 3, 620, 1040, 800, 1140, 9, hmul=.88), over=[lab(960, 330, "miedo", w(158, "miedo", dt=-.1), 84, RED_, box=True), crossed(960, 330, 120, w(158, "miedo", dt=.3))], cam=C("wide", "push"), gags=[snd(158, "romanos", "march:2", .45)], name="o_no_llevaron")
X(L1(159), LI, "limia19@fog", under=[mass("alma", 9, 1, LM, 320, 1620, 576, 580, 90, "idle", k=1.1)], over=[niebla(16, (480, 860), 180)], cam=C("wide", "push"), top=[palabra(960, 690, "MIEDO", w(159, "esperándolos", dt=-.2), None, 200, (226, 236, 244), (30, 44, 60))], gags=[snd(159, "esperándolos", "wind:2.4", .5)], name="o_esperandolos")
X(L1(160), NOW, "univ19", [pj("linguista", 960, 1035, "univ19", 90, "tale", 1.33)], cam=C("full", "push"), key="interior", top=[lab(960, 130, "la explicación de los lingüistas", w(160, "lingüistas", dt=-.3), 58, box=True)], name="o_linguistas")
X(L1(161), -200, "limia19@storm", over=[brillos(600, 830), lluviafina(140), (lambda pen, t, D: pen.poly([(x, 850 - 90 * min(1, t / 3.5) + 7 * math.sin(x * .02 + t * 2)) for x in range(-20, W + 60, 40)] + [(W + 40, H + 20), (-20, H + 20)], fill=(90, 128, 134, 170), outline=None, w=0))], cam=C("wide", "push"), top=[palabra(960, 480, "LIMIA", w(161, "Limia", dt=-.2), None, 200), lab(960, 720, "¿el agua que inunda?", w(161, "agua", dt=-.1), 62, box=True)], gags=[snd(161, "inunda", "rio:2", .5, dt=-.8)], name="o_inunda")
X(L1(162), NOW, "parch", over=[papel(610, 480, ["«inundar»", "¿el sentido original?"], w(162, "confundirse", dt=-.3), 270, -.04, size=44), papel(1310, 480, ["«olvidar»", "lo que se entendió"], w(162, "olvidar", dt=-.4), 270, .04, size=44), lab(960, 470, "→", w(162, "palabra", dt=-.1), 160, RED_)], key="paper", cam=C("wide", "push"), gags=[snd(162, "confundirse", "file:pop", .3), snd(162, "olvidar", "file:pop", .3)], name="o_confundirse")
X(L1(163), LI, "castro19@golden", [pj(q, x, g, CT, p_, a, 1.05, mouth=m) for q, x, g, p_, a, m in ((K12("gkm", 2), 330, 1005, 70, "talk", "talk"), (K12("clt", 2), 720, 1030, 82, "escucha", "o"), ("griego19", 1160, 1030, 98, "tale", "talk"), (K12("l145s", 5), 1570, 1005, 112, "escucha", "o"))], top=[lab(400, 200, "«inunda»", w(163, "boca", dt=-.2), 54, box=True), lab(930, 120, "«¿olvida?»", w(163, "boca", 2, dt=-.1), 58, box=True), lab(1500, 200, "«¡Olvido!»", w(163, "leyenda", dt=-.3), 66, RED_, box=True)], cam=C("wide", "push"), gags=[snd(163, "leyenda", "crowd:1.4", .35, dt=-1)], name="o_malentendido")


# ------------------------------------------------------------------ 164–192 el estandarte
def cruza(x, g, x1, g1, act="idle", who="bruto", k=1.12, hondo=.30, pace=.5, real="insignia", **kw):
    """Bruto wades with the standard in his hand; the face to us"""
    return fc(who, x, g, H12(LN, g, k), 88, act, dip=hondo, route=[(x, g), (x1, g1)], hz=_hz(LN), pace=pace, end=88, wp=real, **kw)
X(L1(164), LI, "limian19@golden", under=[ejercito(start=2)], acts=fila(["idle", "mira", "S", "idle", "sudor"], start=1), over=[brillos(740, 1040)], cam=C("wide", "push"), top=[carta(5, "El estandarte", a0(164, .1), None)], gags=[("sfx", L0(164) + .2, "file:ting", .3)], name="e_volvamos")
X(L1(165), LI, "limian19@golden", under=[ejercito(rows=3, g1=650, start=9)], acts=[pj(K12("l145", i), x, 712, LN, p_, "idle", 1.10, brow="worried") for i, x, p_ in ((3, 560, 78), (8, 1360, 102))] + [pj("signif", 960, 716, LN, 90, "estandarte", 1.08, brow="worried")], over=[brillos(740, 1040)], cam=C("wide", "push"), gags=[snd(165, "quieto", "wind:2", .45, dt=-.6)], name="e_sigue_quieto")
CU(L1(166), LI, "bruto", "limia19@golden", 86, "think", .92, brow="worried", name="e_salidas")
X(L1(167), LI, "limia19@overcast", [pj("bruto", 1200, 1035, LM, 104, "point", 1.10, brow="angry", mouth="shout"), pj(K12("l145s", 3), 700, 1030, LM, 80, "azotado", 1.05), pj("verdugo", 340, 1010, LM, 52, "azota", 1.08, look=66)], cam=C("full", "push"), top=[lab(960, 130, "¿castigar?", w(167, "castigar", dt=-.1), 76, box=True)], gags=[snd(167, "castigar", "chop:.8", .45)], name="e_castigar")
X(L1(168), LI, "limia19@overcast", [pj("bruto", 960, 1035, LM, 86, "exige", 1.14, brow="angry", mouth="shout")], cam=C("full", "handheld", "low"), top=[lab(1420, 220, "¿amenazar?", w(168, "amenazar", dt=-.1), 76, box=True)], gags=[snd(168, "amenazar", "poste:.5", .45)], name="e_amenazar")
X(L1(169), RO, "foro19@overcast", [pj("matieno_p", 1130, 1035, FR, 108, "azotado", 1.42), pj("verdugo", 640, 1015, FR, 52, "azota", 1.42, look=66)], under=[mass("recl", 12, 2, FR, 160, 1760, 780, 850, 90, "mira", k=.95, brow="fear")], top=[sestercio(1580, 230, 120, w(169, "cruel", dt=-.1), .7)], cam=C("full", "push"), gags=[snd(169, "cruel", "chop:1.4", .45)], name="e_roma_cruel")
X(L1(170), LI, "camino19@overcast", under=[mass("l145", 9, 2, CM, 460, 1460, 640, 760, 270, "idle", k=.9, look=None)], acts=[pj("bruto", 1330, 1035, CM, 104, "refuse", 1.10, brow="sad")], cam=C("full", "push"), top=[lab(960, 130, "¿dar la vuelta?", w(170, "vuelta", dt=-.1), 70, box=True)], name="e_dar_la_vuelta")
CU(L1(171), LI, "bruto", "limia19@golden", 84, "refuse", .94, brow="focused", gags=[snd(171, "nada", "drums:1.2", .5)], name="e_nada_de_eso")
X(cut(172, "le quitó"), LI, "limian19@golden", under=[ejercito(rows=3, g1=640, start=3)], acts=[pj("bruto", 620, 712, LN, 72, "idle", 1.12, brow="focused"), pj("signif", 1200, 712, LN, 98, "estandarte", 1.08, brow="worried")], over=[brillos(740, 1040)], cam=C("wide", "push"), top=[src(*LIV19, w(172, "Livio", dt=0))], name="e_segun_livio")
X(L1(172), LI, "limian19@golden", under=[ejercito(rows=3, g1=640, start=3)], acts=[pj("bruto", 815, 712, LN, 60, "arrebata", 1.04, at=w(172, "estandarte", dt=-.1), look=76), pj("signif_v", 1105, 712, LN, 112, "suelta", 1.02, at=w(172, "estandarte", dt=-.1), look=98)], over=[brillos(740, 1040)], cam=C("wide", None), gags=[snd(172, "quitó", "clash:.8", .5), snd(172, "estandarte", "drums:2", .6)], name="e_le_quita")
X(L1(173), LI, "limian19@golden", under=[ejercito(start=5)], acts=[cruza(960, 750, 960, 960, pace=.55)], over=[brillos(740, 1040)], cam=C("wide", "push"), gags=[snd(173, "cruzó", "splash:3", .6, dt=-1)], name="e_cruza")
hostx(L1(174), "think", .84, 84, mouth="smile", name="e_imaginar", bg="limia19@golden")
X(L1(175), LI, "limian19@golden", under=[ejercito(rows=3, start=1)], acts=[cruza(960, 900, 960, 980, k=1.05, pace=.3)], over=[brillos(740, 1040, 100)], cam=C("wide", "push", "low"), gags=[snd(175, "agua", "splash:2", .6, dt=-.8)], name="e_dentro_del_agua")
X(L1(176), LI, "limia19@golden", under=[fc("bruto", 960, 800, H12(LM, 800, 1.15), 270, "idle", dip=.30, route=[(960, 800), (960, 640)], hz=_hz(LM), pace=.5, end=270, wp="insignia", look=None)], over=[brillos(600, 830)], cam=C("full", "push"), gags=[snd(176, "alejándose", "splash:2", .5, dt=-.6)], name="e_alejandose")
X(cut(177, "esperando"), LI, "limian19@golden", under=[ejercito(cols=20, rows=5, start=4, act="look_far")], over=[brillos(740, 1040)], cam=C("wide", "push"), top=[lab(960, 930, "miles de ojos", w(177, "ojos", dt=-.1), 66, box=True)], gags=[snd(177, "ojos", "wind:3", .5)], name="e_miles_ojos")
two(L1(177), LI, "limian19@golden", (K12("l145", 2), "idle", dict(brow="fear", mouth="o", eyes="wide")), ("signif_v", "mira", dict(brow="fear")), name="e_esperando")
X(L1(178), LI, "limian19@golden", acts=[moj("bruto", 960, 960, LN, 88, "estandarte", 1.05, .30, brow="raised")], under=[ejercito(rows=3, start=4)], over=[brillos(740, 1040)], cam=C("wide", "push"), top=[lab(1400, 200, "nada", w(178, "nada", dt=0), 100, box=True)], name="e_no_paso_nada")
X(L1(179), LI, "limia19@golden", under=[mass("l145", 34, 1, LM, 100, 1820, 572, 576, 90, "idle", k=1.05)], acts=[pj("bruto", 960, 1035, LM, 88, "planta", .88, at=w(179, "lado", dt=0))], over=[brillos(600, 830)], cam=C("wide", "push"), gags=[snd(179, "lado", "poste:.7", .6)], name="e_otro_lado")
X(L1(180), LI, "limian19@golden", under=[ejercito(rows=2, g1=620, start=7)], acts=vadean("l145", LN, [(360, 730, 260, 850), (660, 735, 600, 930), (960, 740, 960, 980), (1260, 735, 1320, 930), (1560, 730, 1660, 850)], start=0, k=1.05, pace=.6), over=[brillos(740, 1040)], cam=C("full", "push"), top=[src(*LIV19, w(180, "Livio", dt=0))], gags=[snd(180, "siguieran", "splash:2.4", .6, dt=-1.2), snd(180, "convenció", "march:2", .4)], name="e_lo_siguen")
hostx(L1(181), "point", .88, 84, mouth="smile", name="e_inteligente")
X(L1(182), LI, "llanura18@golden", under=[mass("l145", 16, 3, "llanura18", 100, 1820, 640, 780, 90, "idle", k=.86)], acts=[pj("signif", 960, 1040, "llanura18", 88, "alza", .78, at=w(182, "estandarte", dt=0))], cam=C("wide", "push", "low"), top=[lab(960, 960, "lo que habían aprendido a seguir", w(182, "aprendido", dt=-.1), 58, box=True)], gags=[snd(182, "estandarte", "cornu:1.6", .45)], name="e_aprendido_seguir")
two(L1(183), LI, "limian19@overcast", ("bruto", "refuse", dict(brow="focused")), (K12("l145", 4), "sudor", dict(brow="fear")), name="e_no_discutio")
X(L1(184), LI, "limian19@golden", under=[ejercito(rows=4, start=8)], acts=[moj("bruto", 960, 930, LN, 88, "alza", .82, .30, at=a0(184, .3))], over=[brillos(740, 1040)], cam=C("wide", "push", "low"), gags=[snd(184, "delante", "tuba:1.4", .5)], name="e_delante")
X(L1(185), NOW, "univ19", [pj("inv_b", 960, 1035, "univ19", 88, "tale", 1.36)], cam=C("full", "push"), key="interior", top=[lab(960, 130, "¿un rito en la orilla?", w(185, "rito", dt=-.3), 64, box=True)], name="e_rito_propone")
X(L1(186), LI, "limia19@sunset", [pj("sac19", 960, 1035, LM, 88, "liba", 1.12, at=w(186, "dioses", dt=-.2))] + [pj(K12("l145", i), x, 1000, LM, p_, "idle", 1.0) for i, x, p_ in ((1, 460, 74), (6, 1460, 106))], over=[humo(0, 6, (900, 1050), 60, (236, 214, 190))], cam=C("full", "push"), top=[lab(960, 130, "llamar a los dioses del enemigo", w(186, "llamar", dt=-.1), 60, box=True)], gags=[snd(186, "fórmula", "drums:2.4", .4)], name="e_formula")
X(L1(187), 430, "scrib", [tbl(960, 1035, 600, .95), fc("macrobio", 960, 1005, 590, 86, "write")], cam=C("full", "push"), key="interior", tags=[("Macrobio", "escritor romano, siglo V d. C.", wt(187, "Macrobio") - .1)], top=[src("Macrobio, «Saturnales»", "3, 9", w(187, "tardío", dt=0))], name="e_macrobio")
X(L1(188), LI, "limia19@storm", under=[mass("gko", 9, 1, LM, 260, 1660, 900, 920, 90, "recula", k=.98, brow="fear")], cam=C("wide", "push"), top=[lab(420, 230, "miedo", w(188, "miedo", dt=-.1), 92, RED_, box=True), lab(960, 230, "terror", w(188, "terror", dt=-.1), 92, RED_, box=True), lab(1500, 230, "olvido", w(188, "olvido", dt=-.1), 92, RED_, box=True)], gags=[snd(188, "miedo", "poste:.5", .5), snd(188, "terror", "poste:.5", .5), snd(188, "olvido", "thunder:2", .6)], name="e_tres_cosas")
X(L1(189), LI, "limia19@bluehour", over=[brillos(600, 830, col=(210, 230, 244)), niebla(8, (560, 860), 100)], cam=C("full", "push"), top=[palabra(960, 600, "OLVIDO", a0(189, -.1), None, 260)], gags=[("sfx", L0(189), "drums:1.4", .6)], name="e_olvido")
X(L1(190), LI, "limia19@bluehour", over=[brillos(600, 830, col=(210, 230, 244)), niebla(8, (560, 860), 100)], cam=C("wide", None), top=[palabra(960, 600, "OLVIDO", a0(190, -9), w(190, "río", dt=0), 260), lab(960, 830, "la misma palabra", w(190, "misma", dt=-.1), 62, box=True)], name="e_misma_palabra")
hostx(L1(191), "refuse", .88, 84, over=[lab(960, 140, "no hay prueba", w(191, "prueba", dt=-.1), 68, RED_, box=True)], name="e_no_hay_prueba", bg="univ19")
CU(L1(192), LI, "soldado19_s", "limian19@fog", 86, "frio", .90, brow="fear", eyes="wide", gags=[snd(192, "escalofríos", "wind:2", .5, dt=-.6)], name="e_escalofrios")

# ------------------------------------------------------------------ 193–220 la leyenda
X(L1(193), LI, "limia19@golden", over=[brillos(600, 830)], cam=C("wide", "push"), top=[carta(6, "La leyenda de los nombres", a0(193, .1), None)], gags=[("sfx", L0(193) + .2, "file:ting", .3)], name="l_leyenda")
X(cut(194, "y empezó"), LI, "limia19@golden", under=[mass("l145", 34, 1, LM, 100, 1820, 572, 576, 90, "idle", k=1.05)], acts=[pj("bruto", 960, 1035, LM, 88, "estandarte", .88)], over=[brillos(600, 830)], cam=C("wide", "push"), gags=[snd(194, "orilla", "rio:2", .4, dt=-.4)], name="l_desde_la_otra")
X(L1(194), LI, "limia19@golden", under=[mass("l145", 34, 1, LM, 100, 1820, 572, 576, 90, "idle", k=1.05)], acts=[pj("bruto", 960, 1035, LM, 86, "llama", 1.12)], over=[brillos(600, 830)], cam=C("full", "push"), top=[lab(520, 250, "¡Cayo!", w(194, "llamarlos", dt=0), 72, RED_, box=True), lab(1420, 210, "¡Lucio!", w(194, "nombre", dt=0), 72, RED_, box=True)], gags=[snd(194, "llamarlos", "crowd:1.4", .35)], name="l_los_llama")
X(L1(195), LI, "limian19@golden", under=[ejercito(rows=2, g1=620, start=2)], acts=[pj(K12("l145", i), x, 714, LN, p_, "idle", 1.15, brow="raised", mouth="smile") for i, x, p_ in ((1, 420, 72), (6, 780, 84), (9, 1140, 96), (12, 1500, 108))], cam=C("wide", "push"), top=[nombres([("Cayo", a0(195, -.35), 420, 330), ("Lucio", a0(195, -.05), 780, 330), ("Marco", a0(195, .25), 1140, 330), ("Quinto", a0(195, .55), 1500, 330)], 960, 980, 78)], gags=[("sfx", L0(195), "file:pop", .3), ("sfx", L0(195) + .4, "file:pop", .3)], name="l_uno_por_uno")
CU(L1(196), LI, "bruto", "limia19@golden", 86, "llama", .90, over=[lab(960, 130, "no había perdido la memoria", w(196, "perdido", dt=-.1), 58, box=True)], name="l_no_perdio_memoria")
X(L1(197), LI, "limian19@golden", under=[ejercito(rows=2, g1=620, start=4)], acts=vadean("l145", LN, [(380, 730, 300, 860), (680, 735, 620, 940), (980, 740, 980, 990), (1280, 735, 1340, 940), (1560, 730, 1640, 860)], start=6, k=1.05, pace=.6, mouth="smile"), over=[brillos(740, 1040)], cam=C("full", "push"), gags=[snd(197, "cruzaron", "splash:2", .6, dt=-1), snd(197, "cruzaron", "crowd:1.4", .4, dt=-.4)], name="l_por_fin")
hostx(L1(198), "tale", .84, 84, mouth="smile", name="l_preciosa", bg="puente19@golden")
X(L1(199), NOW, "parch", over=[pantalla(400, 480, 480, 560, a0(199, .05), ["EL PERIÓDICO", "Los llamó uno a uno", "la leyenda del Limia"]), pantalla(960, 480, 480, 560, w(199, "guías", dt=-.1), ["GUÍA DE VIAJE", "El río del Olvido", "qué ver en la ruta"], (70, 110, 80)), pantalla(1520, 480, 480, 560, w(199, "fiestas", dt=-.1), ["PROGRAMA", "Fiesta del Olvido", "agosto"], (150, 50, 44))], key="paper", cam=C("wide", None), gags=[("sfx", L0(199) + .05, "file:pop", .3), snd(199, "guías", "file:pop", .3), snd(199, "fiestas", "file:pop", .3)], name="l_la_repiten")
X(L1(200), NOW, "puente19@day", [pj("guia19", 1180, 1030, PU, 102, "tale", 1.10, mouth="talk"), pj("lectora", 560, 1030, PU, 76, "escucha", 1.05, mouth="smile")], over=[brillos(640, 830)], cam=C("full", "push"), top=[lab(960, 130, "«lo dicen los antiguos...»", w(200, "autores", dt=-.1), 60, box=True)], name="l_como_si")
X(L1(201), NOW, "parch", over=[cover(960, 500, ["Períocas"], "Tito Livio", "libro 55", a0(201, -.1), 0, 1.1), crossed(960, 500, 260, w(201, "no", dt=0))], key="paper", cam=C("wide", None), top=[lab(960, 970, "no está", w(201, "está", dt=-.1), 78, RED_, box=True)], gags=[snd(201, "no", "poste:.5", .5)], name="l_no_esta")
X(L1(202), LI, "limian19@golden", under=[ejercito(rows=3, start=2)], acts=[moj("bruto", 960, 950, LN, 88, "estandarte", 1.0, .30)], over=[brillos(740, 1040)], cam=C("wide", "push"), top=[src(*LIV19, w(202, "estandarte", dt=0))], name="l_solo_estandarte")
X(L1(203), 140, "scrib", [tbl(960, 1035, 600, .95), fc("apiano", 960, 1005, 590, 86, "refuse")], cam=C("full", "push"), key="interior", top=[lab(960, 130, "Apiano, tampoco", w(203, "Apiano", dt=-.1), 64, RED_, box=True)], name="l_apiano_tampoco")
X(L1(204), 140, "parch", over=[cover(620, 500, ["Sobre", "Iberia"], "Apiano", "siglo II", w(204, "Apiano", dt=-.1), -.04), lab(1320, 430, "¿se negaron?", w(204, "menciona", dt=-.1), 70, box=True), lab(1320, 580, "ni una palabra", w(204, "negaran", dt=-.3), 62, RED_, box=True)], key="paper", cam=C("wide", None), name="l_ni_menciona")
hostx(L1(205), "think", .88, 84, brow="raised", name="l_de_donde", bg="univ19")
hostx(L1(206), "shrug", .92, 90, over=[lab(960, 140, "origen: ?", w(206, "origen", dt=-.1), 74, RED_, box=True)], name="l_sin_origen")
X(cut(207, "y que el escritor"), NOW, ("map", "hoy19"), over=[rio19("hoy19", "Raya", a0(207, .8), 1.4, 7, col=(170, 50, 44), dash=True), rio19("hoy19", "Limia", None, 1, 13), ring(*mp("hoy19", -7.72, 42.12), 210, 130, w(207, "Galicia", dt=-.1)), ring(*mp("hoy19", -8.5, 41.72), 210, 130, w(207, "Portugal", dt=-.1))], cam=C("wide", "push", None, (.45, .55)), name="l_dos_orillas")
X(L1(207), 1935, "cafe18", [tbl(960, 1035, 600, .95, (110, 78, 56)), fc("almada", 960, 1005, 600, 86, "write")], cam=C("full", "push"), key="interior", tags=[("José de Almada Negreiros", "escritor y artista portugués, 1893-1970", wt(207, "Almada") - .1)], name="l_almada")
hostx(L1(208), "talk", .94, 84, brow="raised", name="l_mentira", bg="xinzo19@day")
X(L1(209), LI, "limia19@sunset", [pj("bruto", 960, 1035, LM, 86, "llama", 1.10)], over=[brillos(600, 830)], cam=C("full", "push"), top=[bt(["una leyenda"], w(209, "leyenda", dt=-.1), 100, 950)], gags=[snd(209, "leyenda", "file:ting", .3)], name="l_es_leyenda")
X(cut(210, "si el agua"), LI, "limian19@sunset", under=[ejercito(rows=3, start=8)], acts=[pj(K12("l145s", 2), 960, 714, LN, 88, "think", 1.25, brow="worried")], over=[brillos(740, 1040)], cam=C("full", "push"), name="l_pregunta_todos")
X(L1(210), LI, "limia19@bluehour", [pj("bruto", 420, 1035, LM, 76, "llama", 1.05)], over=[brillos(600, 830, col=(210, 230, 244))], cam=C("wide", None), top=[recuerdo(900, 330, 190, "madre", w(210, "agua", dt=-.3), w(210, "borra", dt=0)), recuerdo(1420, 430, 240, "nombre", w(210, "demuestras", dt=-.1), seed=5)], gags=[snd(210, "borra", "splash:1.4", .45), snd(210, "recuerdas", "file:ting", .35)], name="l_demuestras")
hostx(L1(211), "point", .86, 84, name="l_otra_duda", bg="puente19@morning")
X(L1(212), LI, ("map", "hoy19"), over=[rio19("hoy19", "Limia", None, 1, 14)] + [lab(mp("hoy19", a, b)[0], mp("hoy19", a, b)[1] - 70, "?", w(212, "punto", dt=.2 * i - .2), 120, RED_) for i, (a, b) in enumerate(((-7.75, 42.05), (-8.2, 41.88), (-8.6, 41.76)))], cam=C("full", "push", None, (.42, .6)), name="l_que_punto")
hostx(L1(213), "shrug", .94, 84, name="l_no_sabemos", bg="limia19@day")
X(L1(214), NOW, "parch", over=[papel(620, 460, ["El nombre", "Lete, Oblivio"], a0(214, .05), 290, -.04, size=48), papel(1300, 460, ["El lugar", "¿?"], w(214, "lugar", dt=-.2), 290, .04, size=48), crossed(1300, 460, 150, w(214, "lugar", dt=.3))], key="paper", cam=C("wide", None), gags=[("sfx", L0(214) + .05, "file:pop", .3), snd(214, "lugar", "file:pop", .3)], name="l_nombre_no_lugar")
X(L1(215), NOW, "xinzo19@golden", [pj("bruto_f", 700, 1035, XI, 80, "estandarte", 1.10, mouth="smile"), pj(K12("fga", 2), 1240, 1030, XI, 102, "cheer", 1.10)], under=[mass("fro", 8, 1, XI, 200, 1720, 860, 870, 90, "cheer", k=.95)], over=[confeti(50)], cam=C("wide", "push"), top=[lab(960, 130, "Xinzo de Limia, Galicia", w(215, "Xinzo", dt=-.1), 62, box=True)], gags=[snd(215, "Xinzo", "crowd:1.6", .4)], name="l_xinzo")
X(cut(216, "mientras"), NOW, "puente19@morning", under=[mass("est19", 5, 2, PU, 360, 1560, 900, 1010, 90, "estatua", k=1.0)], over=[brillos(640, 830)], cam=C("full", "push"), top=[lab(960, 130, "Ponte de Lima, Portugal", w(216, "Ponte", dt=-.1), 62, box=True)], gags=[snd(216, "estatuas", "pajaros:2", .4)], name="l_estatuas")
X(L1(216), NOW, "puente19@golden", [cosa(pedestal18, 960, 1050, PU, .42, ariete=False), jl(1, PU, 960, 788, psi=70, who="est_b", k=1.0, coat=(108, 100, 80), cloth=(92, 86, 70), wp=None)], over=[brillos(640, 830)], cam=C("wide", "push", "low"), top=[lab(960, 965, "Bruto, en la otra orilla", w(216, "Bruto", dt=0), 62, box=True)], name="l_bruto_bronce")
X(L1(217), NOW, "limia19@day", [pj("guia19", 700, 1030, LM, 78, "wave", 1.08, mouth="smile"), pj("bruto_f", 1220, 1030, LM, 102, "wave", 1.08, mouth="smile")], over=[brillos(600, 830), bandera18(330, 420, 200, 130, "pt", w(217, "dos", dt=-.1)), bandera18(1420, 420, 200, 130, "es", w(217, "pueblos", dt=-.1))], cam=C("full", "push"), gags=[snd(217, "río", "rio:2", .4)], name="l_comparten")
X(L1(218), LI, ("map", "hoy19"), over=[rio19("hoy19", "Limia", None, 1, 13), lambda pen, t, D: rio19("hoy19", "Raya", None, 1, 8, col=(170, 50, 44), dash=True)(pen, t, D) if t < lo(w(218, "sencillamente")) else None], cam=C("wide", "push", None, (.45, .5)), top=[lab(960, 130, "la frontera no existía", w(218, "existía", dt=-.4), 66, box=True)], gags=[snd(218, "sencillamente", "file:pop", .4)], name="l_frontera")
X(L1(219), LI, "limian19@sunset", under=[ejercito(rows=1, g1=570, start=4)], acts=vadean("l145", LN, [(340, 740, 240, 880), (640, 740, 580, 960), (1280, 740, 1340, 960), (1580, 740, 1680, 880)], start=2, k=1.05, pace=.7) + [cruza(960, 760, 960, 1000, who="signif_v", k=1.0, pace=.6)], over=[brillos(740, 1040)], cam=C("wide", "push"), gags=[snd(219, "cruzó", "splash:2", .6, dt=-.6)], name="l_el_ejercito_cruzo")
two(L1(220), LI, "limia19@golden", (K12("l145s", 3), "comrade", dict(mouth="smile")), (K12("l145s", 8), "cheer", dict(mouth="smile")), over=[lab(960, 130, "nadie olvidó su nombre", w(220, "Nadie", dt=0), 62, box=True)], name="l_nadie_olvido")


# ------------------------------------------------------------------ 221–254 al otro lado
X(L1(221), LI, "castro19@fog", under=[mass("gko", 9, 1, CT, 240, 1680, 720, 740, 90, "rguard", k=.92), mass("gkw", 6, 1, CT, 360, 1560, 800, 810, 90, "rguard", k=.92)], over=[niebla(12, (460, 900), 130)], cam=C("wide", "push"), top=[carta(7, "Al otro lado", a0(221, .1), None)], gags=[("sfx", L0(221) + .2, "file:ting", .3)], name="n_al_otro_lado")
X(L1(222), LI, ("map", "norte19"), over=[rio19("norte19", "Limia", None, 1, 9), rt([mp("norte19", -8.5, 41.78), mp("norte19", -8.45, 41.95), mp("norte19", -8.4, 42.15)], a0(222, .1), 1.0), rio19("norte19", "Miño", w(222, "Miño", dt=-.7), .9, 13, "Miño", 120, -20, 60)], cam=C("full", "push", None, (.38, .30)), gags=[snd(222, "norte", "march:2", .4)], name="n_mapa_mino")
X(cut(223, "porque"), LI, "castro19@storm", rush("l145", 8, CT, 440, 1480, 700, 1050, 960, 6, .95, hmax=560, wp="gladius"), over=[incendio([(420, 470, 80), (1500, 470, 80)])], cam=C("wide", "handheld", "low"), tags=[("Brácaros", "pueblo de la zona de la actual Braga", wt(223, "brácaros") - .1)], gags=[snd(223, "atacó", "march:2", .55)], name="n_ataca_bracaros")
X(L1(223), LI, "camino19@golden", [pj(K12("gko", 1), 420, 1010, CM, 72, "carry", 1.05), pj(K12("gko", 4), 1480, 1010, CM, 108, "carry", 1.05), pj(K12("l145", 2), 960, 1030, CM, 88, "refuse", 1.05, brow="fear")], under=[mass("gko", 7, 1, CM, 300, 1620, 700, 720, 90, "slash", k=.9)], cam=C("full", "handheld"), top=[src(*ap("72"), w(223, "provisiones", dt=0))], gags=[snd(223, "asaltado", "swords:1.4", .5)], name="n_provisiones")
X(L1(224), LI, "castro19@golden", [pj(K12("gko", 3), 960, 1035, CT, 86, "slash", 1.12, brow="angry"), pj(K12("gko", 5), 500, 1005, CT, 70, "guard", 1.05, brow="angry"), pj(K12("gko", 7), 1430, 1005, CT, 110, "guard", 1.05, brow="angry")], under=[mass("gko", 11, 1, CT, 200, 1720, 740, 750, 90, "rguard", k=.92)], cam=C("full", "push", "low"), gags=[snd(224, "combativo", "swords:1.6", .5, dt=-.4)], name="n_combativo")
X(cut(225, "y no daban"), LI, "castro19@day", [pj(K12("gkw", i), x, g, CT, p_, a, 1.10, brow="angry") for i, x, g, p_, a in ((0, 460, 1010, 72, "rguard"), (2, 960, 1035, 88, "slash"), (5, 1460, 1010, 108, "guard"))], cam=C("full", "push", "low"), top=[src(*ap("72"), w(225, "mujeres", dt=0))], gags=[snd(225, "armas", "clash:1", .45)], name="n_mujeres_armas")
X(L1(225), LI, "castro19@golden", lucha(CT, wt(225, "espalda") - .5, 3, a="gkw", b="l145", aa="slash", ab="rguard", wa="falcata", wb="gladius", step=.5), under=[mass("gkw", 8, 1, CT, 260, 1660, 720, 730, 90, "slash", k=.92)], cam=C("full", "handheld"), gags=[snd(225, "espalda", "swords:2", .55, dt=-.6)], name="n_no_espalda")
X(L1(226), LI, "castro19@bluehour", [pj(K12("gkm", 2), 700, 1030, CT, 80, "chained", 1.08, brow="focused"), pj(K12("gkm", 5), 1220, 1030, CT, 100, "chained", 1.08, brow="focused")], over=[oscurece(w(226, "muerte", dt=-.2), 1.6, 130)], cam=C("full", "push"), top=[src(*ap("72"), w(226, "prisioneras", dt=0))], gags=[snd(226, "muerte", "drums:2.4", .5)], name="n_prisioneras")
X(cut(227, "con cincuenta"), 417, "scrib", [tbl(960, 1035, 600, .95), fc("orosio", 960, 1005, 590, 86, "write")], cam=C("full", "push"), key="interior", tags=[("Paulo Orosio", "historiador, siglo V d. C.", wt(227, "Orosio") - .1)], top=[lab(960, 130, "60.000 galaicos", w(227, "sesenta", dt=-.1), 74, RED_, box=True)], name="n_orosio")
X(L1(227), LI, "castro19@storm", lucha(CT, wt(227, "cincuenta") - .3, 7, a="l145", b="gko", step=.4), under=[mass("l145", 9, 1, CT, 100, 860, 700, 710, 60, "rstab", k=.92), mass("gko", 9, 1, CT, 1060, 1820, 700, 710, 120, "slash", k=.92)], cam=C("full", "handheld"), top=[lab(960, 130, "50.000 muertos", w(227, "cincuenta", dt=0), 74, RED_, box=True)], gags=[snd(227, "cincuenta", "swords:2", .55)], name="n_gran_batalla")
X(cut(228, "así que"), NOW, "parch", over=[timeline(560, -160, 440, [(-137, "la campaña", a0(228, .1), True), (417, "escribe Orosio", w(228, "después", dt=-.2), False)], a0(228, .1), w(228, "después"))], key="paper", cam=C("wide", None), top=[lab(960, 170, "más de 5 siglos", w(228, "cinco", dt=-.1), 78, RED_, box=True)], name="n_cinco_siglos")
hostx(L1(228), "refuse", .88, 84, over=[lab(960, 140, "¿60.000? ¿50.000?", w(228, "cifras", dt=-.1), 70, RED_, box=True)], name="n_cautela")
X(L1(229), RO + 2, "foro19@golden", [pj("heraldo", 960, 1040, FR, 88, "read", 1.35, mouth="shout")], under=[mass("pleb", 14, 3, FR, 120, 1800, 760, 870, 90, "cheer", k=.95)], cam=C("full", "push"), top=[lab(960, 130, "¡algo enorme!", w(229, "enorme", dt=-.2), 78, box=True)], gags=[snd(229, "enorme", "crowd:1.6", .5, dt=-.4)], name="n_recordar")
X(L1(230), LI, "mino19@golden", [pj("bruto_h", 960, 1040, MI, 88, "look_far", .92)], over=[brillos(580, 840)], cam=C("full", "push"), top=[lab(960, 130, "el Miño, el límite", w(230, "Miño", dt=-.1), 64, box=True), src(*EST19("3, 3, 4"), w(230, "límite", dt=0))], gags=[snd(230, "Miño", "rio:2", .5)], name="n_limite")
X(L1(231), LI, ("map", "norte19"), over=[rio19("norte19", "Miño", None, 1, 13), rt([mp("norte19", -9.0, 38.9), mp("norte19", -8.5, 39.5), mp("norte19", -8.3, 40.6), mp("norte19", -8.2, 41.2), mp("norte19", -8.4, 41.8), mp("norte19", -8.35, 42.08)], a0(231, 0), .9)], cam=C("wide", "push", None, (.42, .45)), gags=[("sfx", L0(231), "drums:1.2", .5)], name="n_hasta_alli")
X(L1(232), 130, "scrib", [tbl(960, 1035, 600, .95), fc("floro", 960, 1005, 590, 88, "tale", mouth="talk")], cam=C("full", "push"), key="interior", tags=[("Floro", "«Epítome», siglo II d. C.", wt(232, "Floro") - .1)], name="n_floro")
X(L1(233), LI, "ocaso19@sunset", under=[sol19(a0(233, .2), w(233, "agua", dt=.2), 960, 500, 130, 300)], acts=[fc("bruto", 520, 1020, H12(OC, 1020, 1.0), 74, "look_far")], cam=C("wide", "push", None, (.5, .5)), top=[src(*FLO, w(233, "océano", dt=0))], gags=[snd(233, "océano", "splash:3", .45), snd(233, "apagarse", "wind:2", .4)], name="n_sol")
CU(L1(234), LI, "bruto", "ocaso19@sunset", 86, "idle", .92, brow="fear", eyes="wide", mouth="o", gags=[snd(234, "prohibido", "drums:2", .5)], name="n_temor")
hostx(L1(235), "think", .86, 84, mouth="smirk", name="n_curioso", bg="ocaso19@golden")
X(L1(236), LI, "ocaso19@bluehour", [pj("bruto", 960, 1035, OC, 88, "recula", 1.08)], over=[brillos(520, 800, 80, col=(255, 200, 150))], cam=C("full", "pull"), gags=[snd(236, "mar", "splash:2.4", .5, dt=-.5)], name="n_su_miedo")
X(L1(237), 140, "scrib", [tbl(960, 1035, 600, .95), fc("apiano", 960, 1005, 590, 88, "point")], over=[cover(1470, 420, ["Sobre", "Iberia"], "Apiano", "73", w(237, "Apiano", dt=0), .05, .72)], cam=C("wide", "push"), key="interior", name="n_otra_escena")
X(L1(238), LI + 1, "talabriga19@golden", under=[mass("gko", 9, 1, TB, 240, 1680, 660, 680, 90, "shout", k=.92)], cam=C("wide", "push"), top=[lab(960, 130, "Talábriga", w(238, "Talábriga", dt=-.1), 84, box=True), lab(560, 960, "se rinde...", w(238, "rendía", dt=-.1), 58, box=True), lab(1360, 960, "...se rebela", w(238, "rebelaba", dt=-.1), 58, RED_, box=True)], gags=[snd(238, "rebelaba", "crowd:1.6", .45)], name="n_talabriga")
X(L1(239), LI + 1, "talabriga19@overcast", [pj("bruto", 1330, 1030, TB, 106, "escucha", 1.10), pj(K12("gkp", 2), 400, 1005, TB, 70, "kneel", 1.05, brow="sad"), pj(K12("gkm", 1), 700, 1025, TB, 80, "kneel", 1.05, brow="sad"), pj(K12("gkp", 6), 980, 1005, TB, 90, "kneel", 1.05, brow="sad")], cam=C("full", "push"), top=[src(*ap("73"), w(239, "perdón", dt=0))], name="n_piden_perdon")
X(L1(240), LI + 1, "talabriga19@overcast", [pj("bruto", 960, 1035, TB, 88, "exige", 1.12, brow="angry", mouth="talk")], under=[mass("l145", 11, 1, TB, 160, 1760, 720, 730, 90, "idle", k=.9)], cam=C("full", "push"), top=[lab(330, 200, "desertores", w(240, "desertores", dt=-.1), 58, box=True), lab(420, 330, "prisioneros", w(240, "prisioneros", dt=-.1), 58, box=True), lab(1500, 330, "armas", w(240, "armas", dt=-.1), 58, box=True), lab(1590, 200, "rehenes", w(240, "rehenes", dt=-.1), 58, box=True)], gags=[snd(240, k_, "file:pop", .3) for k_ in ("desertores", "prisioneros", "armas", "rehenes")], name="n_exige")
X(L1(241), LI + 1, "talabriga19@overcast", marching("gkm", TB, 440, 2, 3, 600, 1010, 800, 1120, 1, hmul=.92, brow="sad", mouth="line", pace=.5) + [pj(K12("gkp", 1), 420, 980, TB, 72, "abraza", 1.05), pj(K12("gkp", 5), 1500, 980, TB, 108, "abraza", 1.05)], cam=C("wide", "push"), gags=[snd(241, "salir", "march:2", .35)], name="n_salir")
X(L1(242), LI + 1, "talabriga19@overcast", under=[mass("gkp", 9, 2, TB, 460, 1460, 720, 820, 90, "mourn", k=.92), mass("gkm", 7, 1, TB, 520, 1400, 880, 890, 90, "mourn", k=.92)], cam=C("wide", "push"), gags=[("sfx", L0(242), "wind:2", .45)], name="n_obedecieron")
X(L1(243), LI + 1, "talabriga19@storm", under=[mass("l145", 22, 1, TB, 60, 1860, 600, 606, 90, "rguard", k=.92), mass("gkm", 6, 2, TB, 640, 1280, 720, 800, 90, "recula", k=.92, brow="fear")], acts=[pj(K12("l145", i), x, g, TB, p_, "rguard", 1.05) for i, x, g, p_ in ((1, 250, 900, 60), (3, 520, 1030, 74), (6, 1400, 1030, 106), (8, 1670, 900, 120))], over=[trampa18(w(243, "rodeó", dt=-.1), 960, 770, 300)], cam=C("wide", "push"), gags=[snd(243, "rodeó", "march:1.6", .55)], name="n_los_rodea")
CU(L1(244), LI + 1, K12("gkm", 4), "talabriga19@storm", 86, "idle", .90, brow="fear", eyes="wide", mouth="o", name="n_imagina")
X(cut(245, "y un general"), LI + 1, "talabriga19@storm", [pj(K12("gkp", 3), 560, 1025, TB, 76, "protege", 1.08, brow="fear"), pj(K12("gkm", 0), 960, 1035, TB, 88, "abraza", 1.08, bulto=True), pj(K12("gkm", 6), 1370, 1025, TB, 104, "protege", 1.05, brow="fear")], under=[mass("l145", 18, 1, TB, 100, 1820, 640, 650, 90, "rguard", k=.92)], cam=C("full", "push"), gags=[snd(245, "campo", "rain:2.4", .4)], name="n_familias")
CU(L1(245), LI + 1, "bruto_h", "talabriga19@storm", 84, "point", .82, brow="angry", mouth="shout", gags=[snd(245, "rebelado", "thunder:1.6", .5, dt=-.4)], name="n_les_recuerda")
X(L1(246), LI + 1, "talabriga19@storm", [pj(K12("l145", i), x, 1020, TB, p_, "rguard", 1.10, wp="gladius", brow="angry") for i, x, p_ in ((2, 380, 66), (7, 1540, 114))] + [pj(K12("gkm", 2), 760, 1025, TB, 82, "kneel", 1.05, brow="fear"), pj(K12("gkp", 4), 1160, 1025, TB, 98, "kneel", 1.05, brow="fear")], over=[oscurece(a0(246, 0), 1.0, 70)], cam=C("full", "push"), gags=[snd(246, "peor", "drums:2", .55)], name="n_lo_peor")
X(L1(247), LI + 1, "talabriga19@dawn", [pj("bruto_h", 960, 1035, TB, 88, "idle", 1.0, brow="worried")], under=[mass("l145", 13, 1, TB, 200, 1720, 700, 710, 90, "idle", k=.9)], cam=C("full", "push"), name="n_no_llego")
CU(L1(248), LI + 1, "bruto", "talabriga19@dawn", 86, "refuse", .92, brow="focused", gags=[("sfx", L0(248), "poste:.6", .5)], name="n_se_detuvo")
X(L1(249), LI + 1, "talabriga19@day", [cosa(arcones19, 960, 970, TB, .85), jl(1, TB, 420, 1000, psi=68, who=K12("l145s", 2), k=.78, wp=None), pj(K12("l145", 5), 1500, 1010, TB, 110, "carry", 1.05)], cam=C("full", "push"), top=[lab(420, 130, "caballos", w(249, "caballos", dt=-.1), 60, box=True), lab(960, 130, "comida", w(249, "comida", dt=-.1), 60, box=True), lab(1500, 130, "dinero", w(249, "dinero", dt=-.1), 60, box=True)], gags=[snd(249, "caballos", "gallop:.8", .35), snd(249, "dinero", "monedas:1", .5)], name="n_les_quito")
X(L1(250), LI + 1, "talabriga19@golden", [pj(K12("gkp", 2), 480, 1010, TB, 74, "wave", 1.05), pj(K12("gkm", 3), 960, 1035, TB, 90, "abraza", 1.08), pj(K12("gkm", 7), 1440, 1010, TB, 106, "pray", 1.05)], under=[mass("gkm", 9, 1, TB, 300, 1620, 700, 710, 90, "idle", k=.92), mass("gkp", 7, 1, TB, 380, 1500, 620, 630, 90, "idle", k=.92)], cam=C("full", "push"), top=[lab(960, 130, "les devolvió la ciudad", w(250, "devolvió", dt=-.1), 64, box=True)], gags=[snd(250, "devolvió", "pajaros:2", .4)], name="n_devuelve")
X(L1(251), LI, "limian19@golden", under=[ejercito(rows=3, start=3)], acts=[moj("bruto", 960, 940, LN, 88, "estandarte", .95, .30)], over=[brillos(740, 1040)], cam=C("wide", "push"), gags=[snd(251, "río", "splash:1.4", .5, dt=-.6)], name="n_mismo_hombre")
CU(L1(252), LI + 1, "bruto", "camp18@night", 86, "idle", .92, brow="worried", name="n_sabia")
X(L1(253), LI, "limia19@golden", [pj(K12("l145s", i), x, 1025, LM, p_, a, 1.08, mouth="smile") for i, x, p_, a in ((1, 520, 74, "cheer"), (4, 960, 90, "comrade"), (6, 1400, 106, "cheer"))], over=[brillos(600, 830)], cam=C("full", "push"), top=[lab(960, 130, "a los suyos, se lo quitó", w(253, "quitó", dt=-.2), 62, box=True)], gags=[snd(253, "quitó", "crowd:1.2", .4)], name="n_se_lo_quito")
X(L1(254), LI + 1, "talabriga19@bluehour", [pj(K12("gkp", 0), 560, 1025, TB, 76, "mourn", 1.08, brow="fear"), pj(K12("gkm", 5), 1360, 1025, TB, 104, "recula", 1.08)], cam=C("full", "push"), top=[lab(960, 130, "a sus enemigos, se lo dejó grabado", w(254, "dejó", dt=-.2), 60, RED_, box=True)], gags=[snd(254, "grabado", "drums:1.6", .5)], name="n_grabado")

# ------------------------------------------------------------------ 255–268 Galaico
X(L1(255), -136, "foro19@golden", carro19(960, 1040, 560) + [jl(0, FR, 330, 1010, psi=68, kind="cv145", k=1.0, coat=(236, 232, 224)), jl(1, FR, 1590, 1010, psi=112, kind="cv145", k=1.0, coat=(236, 232, 224))], under=[mass("pleb", 7, 2, FR, 90, 640, 800, 900, 60, "cheer", k=1.1), mass("plem", 7, 2, FR, 1280, 1830, 800, 900, 120, "cheer", k=1.1), mass("trf", 6, 1, FR, 700, 1220, 780, 790, 90, "cheer", k=1.0)], over=[petalos()], cam=C("full", "push"), top=[carta(8, "Galaico", a0(255, .1), None)], gags=[snd(255, "triunfo", "tuba:2", .5), snd(255, "triunfo", "crowd:2.4", .5)], name="z_triunfo")
X(L1(256), -132, "templo19@day", [pj("bruto_c", 700, 1035, "templo19", 78, "point", 1.35), pj(K12("pleb", 3), 1240, 1025, "templo19", 104, "hammer", 1.2)], cam=C("full", "push"), top=[lab(960, 130, "templo de Marte", w(256, "Marte", dt=-.2), 66, box=True)], gags=[snd(256, "levantar", "chop:1.4", .45)], name="z_templo")
X(L1(257), -136, "foro19@golden", carro19(960, 1040, 560, act="wave"), over=[petalos(40)], under=[mass("pleb", 7, 2, FR, 90, 640, 800, 900, 60, "cheer", k=1.1), mass("plem", 7, 2, FR, 1280, 1830, 800, 900, 120, "cheer", k=1.1)], cam=C("full", "push", "low"), top=[bt(["GALAICO"], w(257, "Galaico", dt=-.15), 150, 930)], gags=[snd(257, "Galaico", "drums:2", .6)], name="z_galaico")
X(L1(258), LI, "castro19@sunset", [pj("bruto_h", 960, 1040, CT, 88, "proud", 1.02)] + [pj(K12("gko", i), x, 1010, CT, p_, "chained", 1.0, wp=None, sh=None) for i, x, p_ in ((2, 480, 72), (5, 1440, 108))], cam=C("full", "push", "low"), name="z_vencedor")
X(cut(259, "pero lo recoge"), NOW, "estudio19", [fc("host", 960, 1035, 640, 86, "tale", mouth="talk")], cam=C("full", "push"), key="interior", name="z_parece_inventado")
X(L1(259), 100, "scrib", [tbl(960, 1035, 600, .95), fc("plutarco", 960, 1005, 590, 86, "write")], cam=C("full", "push"), key="interior", tags=[("Plutarco", "«Cuestiones romanas», 34; cita a Cicerón", wt(259, "Plutarco") - .1)], name="z_plutarco")
X(L1(260), -132, "tumbas19@overcast", [cosa(tumba19, 960, 1000, TM, .75), pj(K12("sen", 1), 480, 1015, TM, 74, "liba", 1.05, at=w(260, "ofrendas", dt=0)), pj(K12("plem", 2), 1430, 1015, TM, 106, "mourn", 1.02)], cam=C("full", "push"), top=[lab(960, 130, "los romanos: febrero", w(260, "febrero", dt=-.1), 66, box=True)], name="z_febrero")
X(L1(261), -128, "tumbas19@bluehour", [cosa(tumba19, 1180, 1000, TM, .75), pj("bruto_v", 700, 1030, TM, 80, "liba", 1.12, at=a0(261, .4))], over=[nieve18(50), lampara18(1180, 640, .01)], cam=C("full", "push"), top=[lab(960, 130, "Bruto: diciembre", w(261, "diciembre", dt=-.1), 70, RED_, box=True)], gags=[snd(261, "diciembre", "wind:2", .45)], name="z_diciembre")
CU(L1(262), 100, "plutarco", "scrib", 86, "think", .90, brow="raised", key="interior", name="z_por_que")
X(cut(263, "aquel"), 100, "scrib", [tbl(960, 1035, 600, .95), fc("plutarco", 960, 1005, 590, 88, "point")], cam=C("full", "push"), key="interior", name="z_nadie_dudara")
X(L1(263), LI, "limian19@golden", under=[ejercito(rows=2, g1=620, start=6)], acts=vadean("l145", LN, [(420, 750, 380, 860), (1500, 750, 1540, 860)], start=1, k=1.05) + [cruza(960, 800, 960, 980, k=1.0, pace=.5)], over=[brillos(740, 1040)], cam=C("wide", "push"), top=[src(*PLU, w(263, "Bruto", dt=0)), lab(1400, 110, "el primero en cruzar el Lete", w(263, "primero", dt=-.1), 62, box=True)], gags=[snd(263, "cruzar", "splash:2.4", .55, dt=-.6)], name="z_primero_lete")
X(L1(264), 100, "parch", over=[lab(560, 430, "¿?", w(264, "varias", dt=-.1), 200, RED_), lab(960, 430, "¿?", w(264, "explicaciones", dt=-.1), 200, RED_), lab(1360, 430, "¿?", w(264, "explicaciones", dt=.25), 200, RED_), lab(960, 720, "ninguna segura", w(264, "ninguna", dt=-.1), 70, box=True)], key="paper", cam=C("wide", None), name="z_ninguna")
hostx(L1(265), "shrug", .90, 84, name="z_nosotros_tampoco", bg="univ19")
X(L1(266), -128, "tumbas19@sunset", [cosa(tumba19, 1240, 1000, TM, .75), pj("bruto_v", 760, 1035, TM, 84, "mira", 1.14, brow="sad")], cam=C("full", "push"), top=[lab(960, 130, "no olvidó a sus muertos", w(266, "olvidar", dt=-.2), 64, box=True)], gags=[snd(266, "muertos", "drums:2", .4)], name="z_no_olvidar")
X(L1(267), LI, "limia19@sunset", over=[brillos(600, 830, 110)], cam=C("wide", "push"), top=[palabra(960, 650, "OLVIDO", a0(267, 0), w(267, "contrario", dt=-.1), 230)], gags=[snd(267, "contrario", "splash:1.6", .5)], name="z_lo_contrario")
X(L1(268), LI, "limia19@golden", [pj("bruto", 960, 1035, LM, 86, "alza", .78, at=w(268, "nombre", dt=-.3))], over=[brillos(600, 830)], cam=C("wide", "push", "low"), top=[bt(["Décimo Junio Bruto Galaico"], w(268, "nombre", dt=0), 72, 960)], gags=[snd(268, "nombre", "tuba:1.6", .5)], name="z_nombre_para_siempre")

# ------------------------------------------------------------------ 269–281 la Fiesta del Olvido
X(L1(269), NOW, "xinzo19@day", [pj(K12("fga", 1), 480, 1025, XI, 74, "danza", 1.32, mouth="smile"), pj(K12("fga", 4), 960, 1035, XI, 90, "toast", 1.32, mouth="smile"), pj(K12("fro", 2), 1440, 1025, XI, 106, "cheer", 1.32, mouth="smile")], under=[mass("fga", 9, 1, XI, 200, 1720, 860, 870, 90, "cheer", k=.95)], over=[confeti(100)], cam=C("full", "push"), top=[bt(["Festa do Esquecemento"], w(269, "Festa", dt=-.1), 84, 170)], gags=[snd(269, "Festa", "crowd:2.4", .5), snd(269, "Festa", "drums:2", .4)], name="f_festa")
X(L1(270), NOW, "xinzo19@golden", marching("fro", XI, _hz(XI), 2, 3, 840, 1050, 640, 860, 0, hmul=1.0, mouth="smile") + marching("fga", XI, _hz(XI), 2, 3, 840, 1050, 1080, 1300, 3, hmul=1.0, mouth="smile"), over=[confeti(60)], cam=C("wide", "push"), top=[lab(960, 130, "desde 2001", w(270, "dos", dt=-.1), 70, box=True)], gags=[snd(270, "romanos", "march:2.4", .45)], name="f_vecinos")
X(L1(271), NOW, "limian19@day", under=[mass("fro", 11, 2, LN, 200, 1720, 600, 660, 90, "cheer", k=.95), mass("fga", 9, 1, LN, 260, 1660, 700, 704, 90, "cheer", k=.95)], acts=[cruza(960, 800, 960, 970, who="bruto_f", k=1.05, pace=.45, mouth="smile")], over=[brillos(740, 1040, 100)], cam=C("wide", "push"), gags=[snd(271, "cruzar", "splash:2.4", .55, dt=-.8), snd(271, "levantar", "crowd:2", .4)], name="f_vuelve_a_cruzar")
hostx(L1(272), "talk", .88, 84, brow="raised", name="f_entonces", bg="limia19@golden")
X(L1(273), LI, "limia19@bluehour", over=[niebla(8, (560, 860), 100), brillos(600, 830, col=(210, 230, 244))], cam=C("wide", "push"), top=[palabra(960, 640, "OLVIDO", w(273, "nombre", dt=-.2), None, 230)], gags=[snd(273, "nombre", "drums:1.2", .5)], name="f_por_un_nombre")
X(L1(274), LI, "limia19@fog", vadean("clt", LM, [(620, 780, 700, 630), (960, 800, 960, 640), (1300, 780, 1220, 630)], start=3, k=1.1), over=[niebla(16, (520, 820), 180)], cam=C("wide", "pull"), gags=[snd(274, "regresaron", "wind:2.4", .5, dt=-.8)], name="f_no_regresaron")
X(L1(275), LI, "limia19@bluehour", [pj("soldado19_s", 420, 1035, LM, 76, "olvida", 1.05, brow="fear")], over=[brillos(600, 830, col=(210, 230, 244))], cam=C("wide", None), top=[recuerdo(880, 330, 180, "madre", a0(275, -9), w(275, "olvidar", dt=-.1)), recuerdo(1260, 280, 180, "hijos", a0(275, -9), w(275, "olvidar", dt=.2), seed=2), recuerdo(1520, 580, 200, "nombre", a0(275, -9), w(275, "quiénes", dt=0), seed=3)], gags=[snd(275, "olvidar", "splash:1.6", .5)], name="f_miedo_a_olvidar")
X(L1(276), LI, "limian19@overcast", under=[ejercito(rows=3, start=5)], acts=[pj(K12("l145", i), x, 714, LN, p_, "slash", 1.12, wp="gladius", brow="fear") for i, x, p_ in ((2, 480, 72), (6, 960, 90), (11, 1440, 108))], over=[brillos(740, 1040)], cam=C("full", "push"), gags=[snd(276, "espadas", "swords:1.4", .5)], name="f_espadas")
X(L1(277), LI, "limian19@golden", under=[ejercito(rows=4, start=1)], acts=[cruza(960, 760, 960, 950, k=1.08, pace=.5)], over=[brillos(740, 1040, 110)], cam=C("wide", "push"), gags=[snd(277, "agua", "splash:2.4", .6, dt=-1.2), snd(277, "primero", "tuba:1.6", .45)], name="f_primero_en_el_agua")
hostx(L1(278), "point", .92, 84, mouth="smile", name="f_te_toca", bg="puente19@golden")
X(cut(279, "cuál"), NOW, "limia19@golden", [fc("lectora", 420, 1035, 600, 76, "think")], over=[brillos(600, 830)], cam=C("wide", None), top=[recuerdo(860, 330, 180, "madre", w(279, "salvar", dt=-.2)), recuerdo(1240, 260, 180, "hijos", w(279, "solo", dt=-.1), seed=2), recuerdo(1540, 560, 190, "camino", w(279, "recuerdo", dt=-.1), seed=3)], gags=[snd(279, "recuerdo", "file:ting", .3)], name="f_un_recuerdo")
hostx(L1(279), "shrug", .94, 84, brow="raised", name="f_cual", bg="limia19@golden")
hostx(L1(280), "wave", .86, 84, mouth="smile", name="f_comentarios")
X(TOTAL_VO + 1.6, LI, "limia19@sunset", [pj("bruto", 960, 1035, LM, 86, "estandarte", .86)], under=[mass("l145", 34, 1, LM, 100, 1820, 572, 576, 90, "idle", k=1.05)], over=[brillos(600, 830, 110)], cam=C("wide", "pull"), top=[bt(["HISPANIA COTIDIANA"], a0(281, .4), 92, 960)], gags=[("sfx", L0(281), "drums:2", .4), ("sfx", L0(281) + .3, "rio:3", .4)], name="f_fin")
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
    sheet.save(os.path.join(HERE, "qc", f"ep19_{part}.jpg"), quality=86)


def mux():
    import audio19
    lst = os.path.join(BUILD, "segs_all.txt")
    with open(lst, "w") as f:
        for s in SC: f.write(f"file '{s['id']}.mp4'\n")
    wav = os.path.join(BUILD, "mix_all.wav"); audio19.build(wav, SC, TOTAL)
    out = os.path.join(EP, "11_EXPORT", "EP019_rio_del_olvido_v01.mp4"); tmp = out + ".tmp.mp4"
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
