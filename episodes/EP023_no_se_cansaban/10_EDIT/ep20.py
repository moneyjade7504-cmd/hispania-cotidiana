# -*- coding: utf-8 -*-
"""EP020 «La espada hispana» — shot table, QC stills, render and mux (v5 system: 1525 wardrobe + armour (ren), warhorses and
riders (horse), gunpowder acts (actions3: arquebus cycle, pikes, sappers, cannon), Pavía/Mirabello/Madrid/Bidasoa plates
(world25), real-geography maps (geomap), chapter cards and name tags).
    python ep20.py list
    python ep20.py stills P0 | all            -> qc/ep9_<part>.jpg (3 frames per shot)
    python ep20.py render [--jobs N] [--part P0] [--force]
    python ep20.py mux                        -> 11_EXPORT/EP020_espada_hispana_v01.mp4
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


# =================================================================== EP020 «La espada hispana» — 1–54
S.clear(); YEARS.clear()
NOW, MA, PRE, CTY, CAN, CNY, G133 = 2026, -200, -223, -220, -216, -209, -133
MC, PO, ME, BI, CA, CN, FO, CP, ZA, NU, AN, SM, DE, AL = "mace20", "po20", "meseta20", "bilbilis20", "cannas20", "cnova20", "forjas20", "campo20", "zama20", "numancia20", "anio20", "smihel20", "delos20", "alfaro20"
def carga(bg, a, b, k=.80, **kw): return [jl(1, bg, 470, 720, 640, 960, psi=60, k=k, kind=a, act="slash"), jl(2, bg, 1450, 720, 1280, 960, psi=120, k=k, kind=b, act="slash")]
# ------------------------------------------------------------------ 1–20 los muertos de Filipo
X(L1(1), MA, "mace20@sunset", under=[mass("mac20", 14, 2, MC, 160, 1760, 640, 720, 90, "mourn", k=.9)], over=[humo(y=(560, 700), a=70)], cam=C("wide", "push"), top=[bt(["Macedonia", "200 a. C."], a0(1, .1), 104, 200)], gags=[("sfx", 0.0, "wind:4", .4), ("sfx", .2, "drums:2", .45)], name="i_macedonia")
X(cut(2, "después"), MA, "mace20@sunset", [cosa(andas20, 470, 940, MC, 1.0), cosa(andas20, 1480, 940, MC, 1.0, c=(60, 84, 110)), pj("filipo", 960, 1035, MC, 88, "mourn", 1.08)] + [pj(K12("mac20", i), x, 900, MC, p_, "mourn", 1.0, wp=None, sh=None) for i, x, p_ in ((1, 300, 70), (5, 1660, 110))], cam=C("full", "push"), tags=[("Filipo V", "rey de Macedonia", wt(2, "Filipo") - .1)], name="i_filipo")
X(L1(2), MA, "mace20@overcast", carga(MC, "mcv", "cv20"), under=[mass("mac20", 8, 1, MC, 200, 900, 600, 610, 90, "guard", k=.9)], over=[polvo([(420, 960, 150), (960, 980, 170), (1500, 960, 150)])], cam=C("full", "handheld"), gags=[snd(2, "choque", "gallop:2", .5, dt=-.3), snd(2, "caballería", "swords:1.6", .5)], name="i_choque")
X(L1(3), MA, "mace20@golden", dead("mcv", [(420, 900), (1440, 860)], MC) + dead("cv20", [(860, 960), (1180, 820)], MC, 2) + [cosa(caballo20, 1640, 1000, MC, .82, psi=112, estaca=False, coat="grey")], cam=C("wide", "push"), gags=[snd(3, "batalla", "wind:2", .4)], name="i_no_gran_batalla")
X(L1(4), MA, "parch", over=[ico20("casco", 560, 400, 150, a0(4, .05)), lab(560, 680, "40", w(4, "cuarenta", dt=-.1), 190), lab(560, 830, "macedonios", w(4, "cuarenta", dt=.1), 58), escudo2(1360, 400, 170, w(4, "treinta", dt=-.3)), lab(1360, 680, "35", w(4, "treinta", dt=-.1), 190), lab(1360, 830, "romanos", w(4, "enemigo", dt=-.3), 58)], key="paper", cam=C("wide", None), top=[src(*LIV20, w(4, "enemigo", dt=0))], gags=[snd(4, "cuarenta", "file:pop", .3), snd(4, "treinta", "file:pop", .3)], name="i_cuarenta")
CU(L1(5), MA, "oficial_m", "mace20@golden", 86, "shrug", .88, brow="worried", name="i_empate")
X(L1(6), MA, "mace20@sunset", [cosa(andas20, 560, 985, MC, 1.02), cosa(andas20, 1360, 985, MC, 1.02, c=(110, 40, 84)), pj("filipo", 960, 960, MC, 88, "jura", 1.05)], under=[mass("mac20", 16, 4, MC, 120, 1800, 640, 800, 90, "idle", k=.92)], cam=C("wide", "push"), gags=[snd(6, "honores", "tuba:1.8", .4, dt=-.3)], name="i_honores")
two(L1(7), MA, "mace20@sunset", ("filipo", "talk", dict(mouth="talk")), ("oficial_m", "escucha", dict()), name="i_con_mas_ganas")
X(L1(8), MA, "mace20@overcast", [pj(K12("mac20", i), x, g, MC, p_, a, 1.08, brow="fear", eyes="wide", mouth="o", wp=None, sh=None) for i, x, g, p_, a in ((0, 420, 1000, 74, "recula"), (1, 800, 1035, 84, "recula"), (2, 1160, 1035, 96, "recula"), (3, 1520, 1000, 106, "mira"))], under=[mass("mac20", 14, 2, MC, 160, 1760, 720, 800, 90, "recula", k=.95, brow="fear")], cam=C("full", "push"), gags=[snd(8, "helados", "drums:1.6", .55)], name="i_helados")
X(L1(9), MA, "parch", over=[lab(420, 760, "flecha", a0(9, .05), 64), lambda pen, t, D: (pen.line([(250, 560), (570, 330)], OUT, 13), pen.line([(250, 560), (570, 330)], (170, 124, 78), 7), pen.poly([(556, 318), (628, 290), (590, 354)], fill=(180, 186, 196), outline=OUT, w=4), [pen.poly([(250 + i * 22, 560 - i * 16), (214 + i * 22, 556 - i * 16), (236 + i * 22, 580 - i * 16)], fill=(230, 224, 206), outline=OUT, w=3) for i in range(3)]) if t > lo(a0(9, .05)) else None, ico20("lanza", 980, 450, 230, w(9, "jabalina", dt=-.1)), lab(960, 760, "jabalina", w(9, "jabalina", dt=-.1), 64), ico20("lanza", 1500, 430, 330, w(9, "lanza", dt=-.1)), lab(1500, 760, "lanza", w(9, "lanza", dt=-.1), 64)], key="paper", cam=C("wide", None), gags=[snd(9, "flecha", "file:pop", .3), snd(9, "jabalina", "file:pop", .3), snd(9, "lanza", "file:pop", .3)], name="i_flecha_jabalina")
CU(L1(10), MA, K12("mac20", 2), "mace20@overcast", 88, "recula", .84, brow="fear", eyes="wide", mouth="o", wp=None, sh=None, gags=[("sfx", L0(10), "drums:1", .5)], name="i_otra_cosa")
X(cut(11, "brazos"), -20, "scrib", [tbl(960, 1035, 600, .95), fc("livio", 960, 1005, 590, 86, "write")], cam=C("full", "push"), key="interior", tags=[("Tito Livio", "historiador romano, siglo I a. C.", wt(11, "Tito") - .1)], name="i_livio")
X(L1(11), MA, "mace20@storm", [pj(K12("mcv", 0), 960, 1035, MC, 90, "recula", 1.12, brow="fear", mouth="shout", eyes="wide"), pj(K12("cv20", 1), 560, 990, MC, 52, "slash", 1.10, wp="hispana", brow="angry", look=70)], over=[oscurece(-1, .1, 60), escudo2(1430, 470, 200, w(11, "brazos", dt=-.3), (120, 40, 60), GOLD, roto=w(11, "cabezas", dt=-.1))], cam=C("full", "handheld"), top=[src(*LIV20, w(11, "separadas", dt=0))], gags=[snd(11, "brazos", "swords:1.4", .55), snd(11, "cabezas", "thunder:2", .5)], name="i_brazos_cortados")
X(L1(12), -20, "parch", over=[esp(560, 520, 12, "hispana", w(12, "arma", dt=-.2))], key="paper", cam=C("wide", "push"), gags=[snd(12, "arma", "clash:.6", .5)], name="i_que_arma")
X(L1(13), -20, "parch", over=[esp(560, 420, 12, "hispana", -9), lab(960, 700, "espada romana", a0(13, .1), 92), crossed(960, 700, 170, w(13, "romana", dt=.1))], key="paper", cam=C("wide", None), gags=[snd(13, "romana", "poste:.5", .5)], name="i_no_romana")
X(L1(14), -20, "parch", over=[esp(560, 420, 12, "hispana", -9), lab(960, 690, "gladius Hispaniensis", w(14, "espada", dt=-.1), 104, RED_), lab(960, 820, "espada hispana", w(14, "hispana", dt=-.1), 66)], key="paper", cam=C("wide", "push"), top=[src(*LIV20, w(14, "hispana", dt=0))], gags=[snd(14, "hispana", "drums:1.4", .6)], name="i_espada_hispana")
hostx(L1(15), "think", .88, 84, brow="raised", name="i_piensalo")
X(L1(16), MA, ("map", "med20"), over=[pls(*mp("med20", 12.5, 41.9), a0(16, 0)), zona("med20", [(7.6, 44.2), (13.6, 45.6), (18.4, 40.2), (15.8, 37.9), (12.4, 37.6), (8.0, 39.0)], a0(16, .2)), ruta20("med20", [(12.5, 41.9), (21.2, 40.8)], w(16, "dominar", dt=-.2), .8), ruta20("med20", [(12.5, 41.9), (10.4, 37.2)], w(16, "dominar", dt=.1), .7), ruta20("med20", [(12.5, 41.9), (0.4, 40.9)], w(16, "Mediterráneo", dt=-.2), .8)], cam=C("wide", "push"), name="i_mediterraneo")
CU(cut(17, "tenía"), MA, "legionario", "llanura18@golden", 86, "examina", .72, sh=None, name="i_en_la_mano")
CU(L1(17), CTY, K12("ctb", 0), "meseta20@golden", 86, "examina", .72, sh=None, over=[lab(960, 140, "el nombre de otro pueblo", w(17, "nombre", dt=-.1), 62, box=True)], name="i_otro_pueblo")
X(cut(18, "y contra"), -200, "meseta20@overcast", lucha(ME, a0(18, .5), 0, a="h200", b="ctb", wa="hispana", wb="hispana", step=.5), under=[mass("h200", 7, 1, ME, 120, 800, 660, 690, 80, "guard", k=.88), mass("ctb", 7, 1, ME, 1120, 1800, 660, 690, 100, "guard", k=.88)], over=[polvo([(500, 1010, 130), (1400, 1010, 130)])], cam=C("full", "handheld"), gags=[("sfx", L0(18), "swords:2", .5)], name="i_habian_luchado")
X(L1(18), NOW, "parch", over=[timeline(560, -220, -10, [(-218, "la guerra empieza", w(18, "contra", 2, dt=.1), True), (-19, "la guerra termina", w(18, "siglos", dt=-.2), False)], w(18, "iban", dt=-.1), w(18, "siglos"))], key="paper", cam=C("wide", None), top=[lab(960, 150, "casi 200 años en Hispania", w(18, "dos", dt=-.1), 70, box=True)], name="i_dos_siglos")
hostx(cut(19, "por la"), "talk", .92, 84, brow="raised", name="i_por_que")
X(L1(19), NOW, "parch", over=[esp(470, 340, 9, "xifos", -9, gris=.5), esp(1000, 640, 11, "hispana", w(19, "enemigos", dt=-.4)), lab(640, 570, "la suya", -9, 58), crossed(640, 345, 170, w(19, "enemigos", dt=-.3)), lab(1360, 800, "la de sus enemigos", w(19, "enemigos", dt=-.2), 58, RED_)], key="paper", cam=C("wide", None), gags=[snd(19, "enemigos", "clash:.6", .4)], name="i_una_por_otra")
X(cut(20, "una ciudad"), CAN, "cannas20@storm", dead("x225", [(330, 760), (620, 860), (900, 740), (1220, 900), (1500, 780), (1720, 900), (460, 980), (1010, 990)], CA), over=[humo(y=(560, 820), a=90)], cam=C("wide", "push"), gags=[snd(20, "derrota", "thunder:2", .5)], name="i_derrota")
X(cut(20, "y un secreto"), CNY, "taller20", [cosa(yunque20, 620, 1040, "taller20", 1.0), pj("maestro_a", 560, 1000, "taller20", 82, "forja", 1.06), cosa(yunque20, 1390, 1040, "taller20", 1.0), pj(K12("arn", 0), 1330, 1000, "taller20", 96, "forja", 1.04, off=.4)], key="interior", cam=C("full", "push"), gags=[snd(20, "herreros", "poste:.5", .5), snd(20, "herreros", "poste:.5", .45, dt=.45)], name="i_herreros")
X(L1(20), CTY, "fragua20", [cosa(pila20, 1040, 1050, "fragua20", 1.05), pj("herrero_c", 960, 1000, "fragua20", 88, "templa", 1.1, at=1.1)], over=[oscurece(-1, .1, 50)], key="interior", cam=C("full", "push"), top=[lab(960, 140, "un secreto", w(20, "secreto", dt=-.1), 88, box=True)], gags=[snd(20, "secreto", "splash:1.6", .4), snd(20, "copiar", "drums:2", .5, dt=-.4)], name="i_secreto")

# ------------------------------------------------------------------ 21–54 la espada que abandonaron
X(L1(21), NOW, "parch", top=[carta(1, "La espada que abandonaron", a0(21, .1), None)], over=[esp(640, 430, 15, "xifos", a0(21, .05))], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(21) + .2, "file:ting", .3)], name="x_carta")
X(L1(22), PRE, "foro19@morning", [pj("romano_x", 960, 1035, "foro19", 88, "examina", 1.40, sh=None), pj(K12("x225", 1), 480, 1000, "foro19", 74, "idle", 1.32), pj(K12("x225", 2), 1440, 1000, "foro19", 106, "idle", 1.32)], cam=C("full", "push"), name="x_con_que")
X(L1(23), PRE, "parch", over=[esp(560, 480, 17, "xifos", a0(23, .05)), lab(960, 760, "xifos", w(23, "xifos", dt=-.1), 130, RED_), lab(960, 880, "de estilo griego", w(23, "griego", dt=-.1), 58)], key="paper", cam=C("wide", "push"), gags=[snd(23, "xifos", "file:ting", .3)], name="x_xifos")
X(L1(24), PRE, "parch", over=[esp(560, 430, 17, "xifos", -9), cota(560, 1325, 610, "45 cm", w(24, "cuarenta", dt=-.1)), lambda pen, t, D: (pen.poly([(1240 + 300 * math.sin(a) * .30, 830 - 110 * math.cos(a) * (1.25 if math.cos(a) > 0 else .9)) for a in np_lin(0, 6.283, 30)], fill=(122, 150, 78), outline=OUT, w=5), pen.line([(1240, 700), (1240, 960)], (70, 96, 48), 6), [pen.line([(1240, 780 + i * 40), (1240 + s * 56, 756 + i * 40)], (70, 96, 48), 4) for i in range(4) for s in (-1, 1)]) if t > lo(w(24, "hoja", 2, dt=-.1)) else None, lab(820, 830, "como una hoja", w(24, "árbol", dt=-.4), 62)], key="paper", cam=C("wide", None), gags=[snd(24, "cuarenta", "file:pop", .3), snd(24, "árbol", "file:pop", .3)], name="x_medida")
X(L1(25), PRE, "parch", over=[esp(470, 350, 12, "xifos", -9), esp(470, 640, 12, "gala", w(25, "espadas", dt=-.2)), lab(620, 480, "xifos", -9, 54), lab(900, 770, "de tipo galo: más larga", w(25, "galo", dt=-.1), 62, RED_)], key="paper", cam=C("wide", None), gags=[snd(25, "galo", "clash:.5", .4)], name="x_tipo_galo")
X(cut(26, "que dice"), NOW, "museo20", [pj("arq20b", 960, 1000, "museo20", 88, "muestra", 1.1, mouth="talk")], key="interior", cam=C("full", "push"), top=[lab(960, 140, "San Vittore del Lazio, siglo IV a. C.", w(26, "Lacio", dt=-.1), 58, box=True)], name="x_lacio")
X(L1(26), -330, "parch", over=[esp(330, 470, 16, "lacio", -9, gris=.35), lambda pen, t, D: pen.text((940, 474), "ME FECET ROMAI", F("BOOKOSB.TTF", 44), fill=(80, 60, 52), alpha=int(255 * ease_io(prog(t, .1, .7)))), lab(960, 720, "«me hizo en Roma»", w(26, "Roma", dt=-.2), 100, RED_)], key="paper", cam=C("wide", "push"), gags=[snd(26, "Roma", "file:ting", .3)], name="x_hecha_en_roma")
hostx(L1(27), "point", .86, 84, name="x_detalle")
X(L1(28), PRE, "llanura18@morning", [pj(K12("tr225", i), x, g, "llanura18", p_, "idle", 1.05) for i, x, g, p_ in ((0, 460, 1000, 74), (1, 960, 1035, 90), (2, 1460, 1000, 106))], under=[mass("tr225", 12, 2, "llanura18", 160, 1760, 700, 780, 90, "idle", k=.9)], cam=C("full", "push"), top=[lab(960, 130, "la espada no era la protagonista", w(28, "protagonista", dt=-.6), 60, box=True)], gags=[("sfx", L0(28) + .3, "march:2", .35)], name="x_no_protagonista")
X(cut(29, "la describe"), NOW, "parch", over=[cover(960, 500, ["Connor", "Beattie"], "un estudio sobre el gladius", "2026", a0(29, .05), -.03, 1.0)], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(29) + .1, "file:pop", .3)], name="x_beattie")
X(L1(29), PRE, "foro19@day", [pj("rico20", 760, 1035, "foro19", 80, "proud", 1.42), pj(K12("tr225", 3), 1260, 1035, "foro19", 100, "idle", 1.36, brow="worried", look=112)], cam=C("full", "push"), top=[lab(760, 150, "con espada", w(29, "pagarla", dt=-.5), 58, box=True), lab(1300, 150, "con lanza", w(29, "pagarla", dt=-.1), 58, box=True)], gags=[snd(29, "pagarla", "monedas:1", .45)], name="x_quien_podia_pagarla")
X(L1(30), PRE, "llanura18@day", rush("tr225", 5, "llanura18", 380, 1540, 660, 1000, k=.95, carry="charge"), under=[mass("tr225", 14, 1, "llanura18", 160, 1760, 640, 650, 90, "rspear", k=.9)], over=[polvo([(500, 1010, 130), (1400, 1010, 130)])], cam=C("full", "handheld"), top=[lab(960, 130, "la lanza", w(30, "lanza", dt=-.1), 92, box=True)], gags=[("sfx", L0(30), "march:2", .5)], name="x_la_lanza")
hostx(L1(31), "refuse", .88, 82, name="x_ojo")
X(cut(32, "pocos"), -150, "scrib", [tbl(960, 1035, 600, .95), fc("polibio20", 960, 1005, 590, 86, "write")], cam=C("full", "push"), key="interior", tags=[("Polibio", "historiador griego, siglo II a. C.", wt(32, "Polibio") - .1)], name="x_polibio")
X(L1(32), PRE, "po20@day", marching("x225", PO, _hz(PO), 4, 3, 600, 1040, 700, 1220, 0, hmul=.88), cam=C("wide", "push"), top=[bt(["Norte de Italia", "223 a. C."], w(32, "pocos", dt=0), 84, 190)], gags=[("sfx", L0(32) + 3, "march:2", .45)], name="x_norte_italia")
X(L1(33), PRE, "po20@day", [pj(K12("glc", i), x, g, PO, p_, a, 1.08, brow="angry", mouth="shout") for i, x, g, p_, a in ((0, 420, 1000, 74, "slash"), (1, 960, 1035, 90, "shout"), (2, 1500, 1000, 106, "slash"))], under=[mass("glc", 16, 3, PO, 120, 1800, 660, 800, 90, "shout", k=.9)], cam=C("full", "push"), gags=[("sfx", L0(33) - .1, "cornu:1.4", .5), ("sfx", L0(33), "crowd:1.6", .5)], name="x_los_galos")
X(cut(34, "y que tenían"), PRE, "po20@day", [pj(K12("glc", 1), 700, 1020, PO, 66, "dobla", 1.10, at=1.0), pj(K12("x225", 4), 1290, 1010, PO, 118, "rguard", 1.08, look=104)], cam=C("full", "handheld"), over=[chispas(1040, 620, [a0(34, 1.0)])], gags=[("sfx", L0(34) + 1.0, "clash:.8", .6)], name="x_se_doblaban")
X(L1(34), PRE, "po20@day", [pj(K12("glc", 0), 960, 1030, PO, 88, "endereza", 1.18, per=1.7)] + [pj(K12("glc", 4), 380, 940, PO, 70, "endereza", 1.02, per=1.5)], under=[mass("x225", 9, 1, PO, 900, 1760, 660, 670, 100, "rguard", k=.9)], cam=C("full", "push"), top=[src(*POL("2, 33"), w(34, "enderezarlas", dt=0))], gags=[snd(34, "pie", "poste:.5", .5, dt=-.1)], name="x_con_el_pie")
hostx(L1(35), "shrug", .90, 84, over=[lab(960, 140, "¿exageración?", w(35, "exageración", dt=-.1), 70, RED_, box=True)], name="x_exageracion")
X(L1(36), PRE, "po20@golden", [pj("romano_x", 960, 1035, PO, 88, "point", 1.10, mouth="talk")], under=[mass("x225", 12, 2, PO, 160, 1760, 700, 780, 90, "rguard", k=.92)], cam=C("full", "push"), name="x_lo_interesante")
X(L1(37), PRE, "po20@day", [pj(K12("tr225", i), x, 1025, PO, p_, "rspear", 1.08, look=70 + 20 * i) for i, x, p_ in ((0, 400, 60), (1, 760, 66))] + [pj(K12("glc", i + 1), x, 1000, PO, p_, "slash", 1.08, brow="angry", mouth="shout", look=104) for i, x, p_ in ((0, 1200, 128), (1, 1580, 122))], over=[chispas(960, 560, [a0(37, .7), a0(37, 1.5), a0(37, 2.3)]), polvo([(960, 1010, 140)])], cam=C("full", "handheld"), gags=[("sfx", L0(37) + .6, "swords:2.2", .5)], name="x_gastaron_golpes")
X(cut(38, "y atacaron"), PRE, "po20@day", lucha(PO, a0(38, 9), 2, a="x225", b="glc", wa="xifos", wb="gala", cae=False, xs=(520, 1400), g=(1010, 1010), aa="rguard"), under=[mass("x225", 10, 1, PO, 200, 1720, 760, 770, 90, "rguard", k=.95)], cam=C("full", "handheld"), gags=[("sfx", L0(38), "clash:1.4", .5)], name="x_se_pegaron")
X(L1(38), PRE, "po20@day", lucha(PO, w(38, "pecho", dt=0), 0, a="x225", b="glc", wa="xifos", wb="gala", xs=(520, 1400), g=(1010, 1010), aa="estoca", step=.6), cam=C("full", "handheld"), top=[lab(960, 130, "con la punta", w(38, "punta", dt=-.1), 88, RED_, box=True), src(*POL("2, 33"), w(38, "cara", dt=-.2))], gags=[snd(38, "pecho", "swords:1.4", .55)], name="x_con_la_punta")
X(L1(39), PRE, "po20@golden", [pj("romano_x", 960, 1035, PO, 84, "estoca", 1.14, sh=None, at=1.0)], under=[mass("x225", 10, 1, PO, 200, 1720, 700, 710, 90, "rguard", k=.9)], cam=C("full", "push"), top=[lab(960, 130, "ya sabía clavar", w(39, "clavar", dt=-.1), 70, box=True)], gags=[snd(39, "clavar", "clash:.5", .5)], name="x_sabia_clavar")
X(L1(40), NOW, "parch", over=[esp(430, 380, 11, "xifos", -9), esp(430, 620, 11, "gala", -9), lab(1260, 380, "clava", a0(40, .2), 78), lab(1520, 620, "corta", a0(40, .5), 78), lab(960, 830, "¿las dos cosas?", w(40, "dos", dt=-.1), 92, RED_)], key="paper", cam=C("wide", None), gags=[snd(40, "dos", "file:pop", .4)], name="x_las_dos_cosas")
X(L1(41), NOW, "parch", over=[esp(330, 520, 9, "xifos", -9), lab(960, 510, "→", a0(41, .3), 150), esp(1180, 520, 9, "hispana", w(41, "otra", dt=-.3)), lab(960, 780, "¿solo eso?", w(41, "solo", dt=0), 72, RED_)], key="paper", cam=C("wide", None), name="x_no_solo_una")
X(L1(42), -190, "mace20@storm", lucha(MC, a0(42, .5), 1, a="h200", b="mac20", wa="hispana", wb="hasta", xs=(520, 1400), g=(1010, 1010), step=.7), under=[mass("h200", 11, 2, MC, 160, 1760, 700, 770, 90, "rstab", k=.92)], cam=C("full", "handheld"), gags=[("sfx", L0(42), "swords:2", .55)], name="x_manera_de_matar")
hostx(L1(43), "think", .90, 84, brow="raised", name="x_humillacion")
CU(L1(44), NOW, "amigo", "univ19", 86, "shrug", .84, key="interior", name="x_para_nosotros")
CU(L1(45), CNY, "legionario", "camp18@golden", 86, "refuse", .84, sh=None, mouth="smirk", name="x_para_un_romano")
X(L1(46), -150, "foro19@golden", [pj("embajador", 960, 1035, "foro19", 88, "proud", 1.44, mouth="smile")], under=[mass("sen", 9, 1, "foro19", 260, 1660, 850, 860, 90, "cheer", k=.98)], top=[ico20("lanza", 330, 250, 130, w(46, "presumían", dt=-.1)), escudo2(1600, 250, 130, w(46, "copiar", dt=-.1))], cam=C("full", "push"), gags=[snd(46, "copiar", "crowd:1.2", .35)], name="x_presumian_copiar")
two(L1(47), -264, "puerto18@golden", ("embajador", "talk", dict(mouth="talk")), ("cartagines", "escucha", dict(brow="raised")), tags=[("Un romano y un cartaginés", "discurso conservado en un texto griego anónimo", wt(47, "cartaginés") - .1)], name="x_romano_cartagines")
CU(L1(48), -264, "embajador", "puerto18@golden", 88, "exige", .90, mouth="talk", over=[lab(960, 140, "«aprendemos de quien nos ataca»", w(48, "aprendemos", dt=-.1), 62, box=True)], name="x_aprendemos")
X(cut(49, "y después"), -264, "parch", over=[escudo2(420, 440, 190, a0(49, .05)), ico20("lanza", 960, 460, 230, w(49, "armas", dt=-.1)), esp(1240, 460, 7.4, "hispana", w(49, "armas", dt=.2)), lab(960, 800, "copiamos sus armas", w(49, "Copiamos", dt=0), 80)], key="paper", cam=C("wide", None), gags=[snd(49, "armas", "file:pop", .3)], name="x_copiamos")
X(L1(49), -260, "llanura18@storm", lucha("llanura18", w(49, "vencemos", dt=-.2), 3, a="x225", b="cart", wa="xifos", wb="xifos", xs=(520, 1400), g=(1010, 1010), step=.4), cam=C("full", "handheld"), gags=[snd(49, "vencemos", "swords:1.4", .55)], name="x_los_vencemos")
X(L1(50), NOW, "univ19", [pj("inv20", 700, 1000, "univ19", 78, "read", 1.08, brow="raised"), pj("arq20b", 1220, 1000, "univ19", 102, "think", 1.05)], key="interior", cam=C("full", "push"), name="x_dudan")
hostx(L1(51), "talk", .90, 84, mouth="smile", name="x_muy_romana")
X(L1(52), NOW, "parch", over=[esp(500, 500, 13, "hispana", -9), lab(960, 750, "patria: ninguna", w(52, "patria", dt=-.1), 88, RED_)], key="paper", cam=C("wide", "push"), name="x_sin_patria")
X(L1(53), CNY, "camp18@day", [pj("curioso_h", 760, 1030, "camp18", 82, "examina", 1.32, sh=None, mouth="smile"), pj("legionario", 1200, 1030, "camp18", 100, "cheer", 1.30, sh=None)], cam=C("full", "push"), gags=[snd(53, "adoptaba", "file:ting", .3)], name="x_se_adoptaba")
X(L1(54), CTY, "meseta20@sunset", [pj("noble", 960, 1035, ME, 88, "guard", 1.12, brow="angry")], over=[niebla(8, (560, 860), 70)], cam=C("full", "push", "low"), gags=[snd(54, "funcionaba", "drums:2", .55)], name="x_demasiado_bien")


# ------------------------------------------------------------------ 55–84 los mejores herreros del mundo
ZC = [(-3.6, 41.9), (-2.7, 42.15), (-1.85, 42.1), (-1.2, 41.7), (-1.1, 41.2), (-1.6, 40.8), (-2.6, 40.7), (-3.5, 41.2)]
X(L1(55), CTY, ("map", "ib20"), over=[zona("ib20", ZC, w(55, "interior", dt=0))], top=[carta(2, "Los mejores herreros", a0(55, .1), None)], cam=C("wide", "push", None, (.5, .4)), gags=[("sfx", L0(55) + .2, "file:ting", .3)], name="h_mapa")
X(cut(56, "entre"), CTY, "meseta20@morning", [pj(K12("ctp", 1), 620, 1010, ME, 76, "frio", 1.02), pj(K12("ctm", 0), 960, 1030, ME, 90, "idle", 1.0), pj(K12("ctp", 2), 1300, 1010, ME, 104, "frio", 1.02)], over=[niebla(8, (480, 700), 80)], cam=C("wide", "push"), gags=[snd(56, "frías", "wind:2.4", .5)], name="h_tierras_frias")
X(L1(56), CTY, ("map", "celt20"), over=[zona("celt20", ZC, a0(56, .2), a=60), rio19("celt20", "Ebro", w(56, "Ebro", dt=-.5), 1.0, 16, "Ebro", 80, -60, 74), rio19("celt20", "DueroN", w(56, "nacimiento", dt=-.3), .9, 16, "Duero", -60, -60, 74)], cam=C("wide", "push"), name="h_ebro_duero")
X(L1(57), CTY, "fragua20", [cosa(yunque20, 1010, 1045, "fragua20", 1.05), pj("herrero_c", 950, 1000, "fragua20", 86, "forja", 1.12), pj("aprendiz_c", 420, 1000, "fragua20", 70, "fuelle20", 1.05)], key="interior", cam=C("full", "push"), gags=[("sfx", L0(57) + .4, "poste:.5", .5), ("sfx", L0(57) + 1.3, "poste:.5", .5), ("sfx", L0(57) + 2.2, "poste:.5", .5)], name="h_mejores_espadas")
X(L1(58), CTY, "meseta20@overcast", [pj(K12("ctb", i), x, g, ME, p_, "guard", 1.08, brow="angry") for i, x, g, p_ in ((0, 440, 1000, 74), (1, 960, 1035, 90), (4, 1480, 1000, 106))], under=[mass("ctb", 12, 2, ME, 160, 1760, 680, 770, 90, "guard", k=.9)], cam=C("full", "push"), gags=[("sfx", L0(58), "drums:2", .5)], name="h_no_cualquiera")
CU(cut(59, "y cascos"), CTY, K12("ctb", 0), "meseta20@day", 88, "proud", .72, sh=None, wp=None, over=[lab(960, 140, "sago negro, de lana", w(59, "negras", dt=-.1), 62, box=True)], name="h_sago_negro")
CU(L1(59), CTY, K12("ctb", 1), "meseta20@day", 84, "idle", 1.02, sh=None, wp=None, over=[lab(960, 140, "bronce y púrpura", w(59, "penachos", dt=-.1), 62, box=True), lambda pen, t, D: src(*DIO, w(59, "púrpura", dt=0))(pen, t, D)], gags=[snd(59, "bronce", "file:ting", .3)], name="h_casco_purpura")
X(cut(60, "para"), CTY, "parch", over=[esp(560, 320, 12, "hispana", -9), esp(700, 640, 16, "punal", w(60, "puñal", dt=-.2)), cota(700, 1020, 800, "un palmo", w(60, "palmo", dt=-.55), dy=64)], key="paper", cam=C("wide", None), gags=[snd(60, "puñal", "clash:.4", .4)], name="h_punal")
X(L1(60), CTY, "meseta20@overcast", [pj(K12("ctb", 4), 760, 1025, ME, 56, "punal", 1.12, wp="punal20", sh=None, brow="angry", look=72), pj(K12("lus", 2), 1180, 1025, ME, 122, "recula", 1.10, brow="fear", look=106)], cam=C("full", "handheld"), gags=[snd(60, "cuerpo", "swords:1.2", .5)], name="h_cuerpo_a_cuerpo")
X(cut(61, "y cuando"), CTY, "meseta20@golden", galopan(ME, 4, 420, 1500, 700, 220, 0, "ctj", .55, .78, coat="bay"), over=[polvo([(420, 980, 140), (1000, 1000, 160), (1520, 980, 140)])], cam=C("wide", "handheld"), gags=[("sfx", L0(61), "gallop:2.4", .55)], name="h_a_caballo")
X(L1(61), CTY, "meseta20@golden", [cosa(caballo20, 170, 860, ME, .80, psi=72), cosa(caballo20, 1750, 860, ME, .80, psi=108, coat="black")] + rush("ctb", 3, ME, 700, 1220, 780, 1010, k=1.0, start=3, carry="charge", brow="angry"), over=[polvo([(700, 1010, 100), (1250, 1010, 100)])], cam=C("full", "handheld"), top=[src(*DIO, w(61, "tierra", dt=0))], gags=[snd(61, "tierra", "march:1.4", .5)], name="h_bajan_a_tierra")
hostx(L1(62), "talk", .88, 84, mouth="smile", bg="meseta20@golden", name="h_detalle_precioso")
X(L1(63), CTY, "meseta20@day", [cosa(caballo20, 900, 960, ME, .96, psi=62)], cam=C("full", "push", None, (.5, .66)), over=[ring(1150, 900, 120, 100, w(63, "estaca", dt=-.1))], top=[lab(560, 960, "una pequeña estaca", w(63, "pequeña", dt=-.1), 66, box=True)], gags=[snd(63, "estaca", "file:ting", .3)], name="h_riendas")
X(cut(64, "se iba"), CTY, "meseta20@day", [cosa(caballo20, 560, 900, ME, .90, psi=74, estaca=False), pj(K12("ctp", 1), 1080, 950, ME, 92, "estaca", 1.12, at=1.1)], cam=C("full", "push"), gags=[snd(64, "suelo", "poste:.5", .55, dt=-.2)], name="h_la_clavaba")
X(cut(64, "hasta"), CTY, "meseta20@golden", [cosa(caballo20, x, 940, ME, .84, psi=p_, coat=c_, cloth=cl) for x, p_, c_, cl in ((330, 74, "bay", (70, 60, 66)), (760, 84, "grey", (120, 44, 60)), (1190, 92, "black", (150, 120, 80)), (1620, 104, "bay", (60, 74, 90)))], cam=C("wide", "push"), gags=[snd(64, "quieto", "wind:2", .4)], name="h_quietos_en_fila")
X(L1(64), CTY, "meseta20@golden", [cosa(caballo20, 700, 960, ME, .92, psi=70), pj(K12("ctb", 2), 1240, 800, ME, 100, "idle", 1.0, sh=None, route=[(1300, 760), (1160, 1010)], hz=_hz(ME), mouth="smile")], cam=C("full", "push"), top=[src(*SUD("fragmento 95"), a0(64, 6.2))], name="h_hasta_que_volvia")
X(L1(65), CTY, "fragua20", [pj(K12("ctb", 0), 560, 1005, "fragua20", 76, "limpia", 1.08, sh=None), pj(K12("ctp", 2), 980, 1010, "fragua20", 90, "limpia", 1.06, wp="punal20"), pj(K12("ctp", 4), 1400, 1005, "fragua20", 104, "sew", 1.06)], key="interior", cam=C("full", "push"), name="h_cuidaban")
CU(L1(66), CTY, "noble", "fragua20", 88, "limpia", .76, sh=None, key="interior", over=[lab(960, 140, "la espada", w(66, "espada", dt=-.1), 84, box=True)], gags=[snd(66, "espada", "clash:.5", .4)], name="h_mas_la_espada")
X(L1(67), -40, "alejandria", [tbl(960, 1035, 600, .95), fc("diodoro", 960, 1005, 590, 86, "write")], cam=C("full", "push"), key="interior", tags=[("Diodoro de Sicilia", "historiador griego, siglo I a. C.", wt(67, "Diodoro") - .1)], name="h_diodoro")
X(L1(68), CTY, "meseta20@morning", [cosa(hierro20, 960, 1050, ME, 1.15), pj("herrero_c", 560, 905, ME, 72, "dig", 1.05), pj("aprendiz_c", 1380, 905, ME, 108, "carry", 1.05)], cam=C("full", "push"), gags=[snd(68, "Enterraban", "chop:1", .5), snd(68, "tierra", "chop:1", .4)], name="h_enterraban")
X(L1(69), CTY, "meseta20@overcast", [Prop3(960, 1010, 900, lambda rig, t: hierro20(rig, t, min(1.0, t / 2.6)))], over=[lluviafina()], top=[lab(960, 130, "el óxido se come lo débil", w(69, "óxido", dt=-.1), 68, box=True)], cam=C("full", "push"), gags=[("sfx", L0(69), "rain:3", .45)], name="h_oxido")
X(L1(70), CTY, "meseta20@golden", [Prop3(960, 1010, 900, lambda rig, t: hierro20(rig, t, 1.0))], top=[lab(960, 130, "queda lo más duro", w(70, "duro", dt=-.4), 74, RED_, box=True)], cam=C("full", "push"), gags=[snd(70, "duro", "file:ting", .35)], name="h_lo_mas_duro")
X(L1(71), CTY, "fragua20", [cosa(yunque20, 1030, 1050, "fragua20", 1.12), pj("herrero_c", 960, 1005, "fragua20", 86, "forja", 1.18, per=.7)], over=[chispas(1050, 760, [a0(71, .4), a0(71, 1.1), a0(71, 1.8)])], key="interior", cam=C("full", "push"), gags=[("sfx", L0(71) + .4, "poste:.5", .6), ("sfx", L0(71) + 1.1, "poste:.5", .6), ("sfx", L0(71) + 1.8, "poste:.5", .6)], name="h_forjaban")
X(L1(72), CTY, "parch", over=[escudo2(480, 440, 210, a0(72, .05), (84, 60, 72), GOLD, roto=w(72, "casco", dt=-.1)), ico20("casco", 960, 430, 190, w(72, "casco", dt=-.1)), ico20("hueso", 1440, 430, 200, w(72, "hueso", dt=-.1)), crossed(960, 430, 160, w(72, "hueso", dt=0)), crossed(1440, 430, 160, w(72, "resistía", dt=0)), lab(960, 800, "nada resistía su golpe", w(72, "resistía", dt=-.1), 82, RED_)], key="paper", cam=C("wide", None), top=[src(*DIO, w(72, "golpe", dt=-.2))], gags=[snd(72, "escudo", "file:pop", .3), snd(72, "casco", "clash:.5", .5), snd(72, "hueso", "poste:.5", .5), snd(72, "golpe", "drums:1", .5)], name="h_nada_resistia")
hostx(L1(73), "shrug", .96, 84, brow="raised", name="h_era_verdad")
CU(L1(74), NOW, "arq20", "museo20", 86, "refuse", .84, key="interior", mouth="smirk", over=[lab(960, 140, "exagerado", w(74, "exagerado", dt=-.1), 74, RED_, box=True)], name="h_exagerado")
X(L1(75), -40, "alejandria", [pj("diodoro", 960, 1010, "alejandria", 88, "tale", 1.12, mouth="talk")], top=[ico20("martillo", 1500, 330, 170, w(75, "talleres", dt=-.2)), lab(1500, 560, "¿lo vio?", w(75, "pisó", dt=-.1), 66, RED_, box=True)], key="interior", cam=C("full", "push"), name="h_nunca_piso")
hostx(L1(76), "point", .88, 84, mouth="smile", bg="fragua20", name="h_nadie_inventa")
X(L1(77), CTY, "bilbilis20@morning", over=[brillos(610, 840, 90)], cam=C("full", "push", None, (.5, .66)), top=[lab(960, 130, "¿el secreto está en el agua?", w(77, "agua", dt=-.4), 66, box=True)], gags=[snd(77, "agua", "rio:3", .5, dt=-.6)], name="h_en_el_agua")
X(cut(78, "junto"), 77, "scrib", [tbl(960, 1035, 600, .95), fc("plinio", 960, 1005, 590, 86, "write")], cam=C("full", "push"), key="interior", tags=[("Plinio el Viejo", "«Historia natural», hacia el año 77", wt(78, "Plinio") - .1)], name="h_plinio")
X(cut(78, "eran"), NOW, ("map", "celt20"), over=[punto("celt20", -1.60, 41.38, "Bilbilis", a0(78, 1.4), 66), rio19("celt20", "Jalón", w(78, "junto", dt=0), .9, 13), punto("celt20", -1.73, 41.90, "Turiaso", w(78, "Turiaso", dt=-.1), 66), lab(mp("celt20", -1.6, 41.38)[0] + 20, mp("celt20", -1.6, 41.38)[1] + 60, "Calatayud", w(78, "Calatayud", dt=-.1), 46), lab(mp("celt20", -1.73, 41.9)[0] + 20, mp("celt20", -1.73, 41.9)[1] + 60, "Tarazona", w(78, "Tarazona", dt=-.1), 46)], cam=C("full", "push", None, (.56, .46)), gags=[snd(78, "Turiaso", "file:pop", .3)], name="h_bilbilis_turiaso")
X(L1(78), 77, "bilbilis20@day", over=[brillos(610, 840)], cam=C("wide", "push"), top=[lab(560, 160, "famosas por su hierro", w(78, "famosas", dt=-.1), 60, box=True), lab(560, 280, "sin minas", w(78, "minas", dt=-.4), 76, RED_, box=True)], name="h_sin_minas")
X(cut(79, "donde"), -100, "bilbilis20@golden", [pj(K12("ctm", 1), 1320, 1030, BI, 104, "carry", 1.06), pj(K12("ctp", 1), 620, 1030, BI, 76, "manos", 1.08)], over=[brillos(610, 840, 90)], cam=C("full", "push"), top=[src(*PLI, a0(79, .5))], gags=[snd(79, "agua", "rio:2.4", .5, dt=-.6)], name="h_agua_de_sus_rios")
X(L1(79), -200, "fragua20", [cosa(pila20, 1040, 1050, "fragua20", 1.12), pj("herrero_c", 960, 1000, "fragua20", 88, "templa", 1.18, at=1.0)], over=[polvo([(1020, 720, 170)], (240, 244, 244), 130)], key="interior", cam=C("full", "push"), gags=[snd(79, "templaban", "splash:1.6", .5), snd(79, "templaban", "wind:1.4", .4)], name="h_templaban")
X(cut(80, "presumía"), 90, "bilbilis20@golden", [pj("marcial", 960, 1035, BI, 88, "proud", 1.12, mouth="smile")], over=[brillos(610, 840)], cam=C("full", "push"), tags=[("Marcial", "poeta romano nacido en Bilbilis, siglo I", wt(80, "Marcial") - .1)], name="h_marcial")
X(L1(80), 90, "bilbilis20@golden", [pj("marcial", 480, 1035, BI, 78, "tale", 1.05, mouth="talk")], over=[brillos(610, 840, 120), esp(1010, 800, 8, "hispana", w(80, "templa", dt=-.3), ang=-8)], cam=C("wide", "push"), top=[palabra(1250, 520, "SALO", w(80, "Salo", dt=-.1), None, 150), lab(1250, 300, "el Jalón", w(80, "Jalón", dt=-.1), 62, box=True)], gags=[snd(80, "Salo", "rio:4", .5), snd(80, "templa", "clash:.6", .4)], name="h_rio_salo")
X(L1(81), CTY, "parch", over=[ico20("tierra", 620, 480, 280, a0(81, .0)), lab(620, 800, "hierro enterrado", a0(81, .1), 70)], key="paper", cam=C("wide", None), gags=[("sfx", L0(81), "chop:.8", .5)], name="h_hierro_enterrado")
X(L1(82), CTY, "parch", over=[ico20("tierra", 620, 480, 280, -9), lab(620, 800, "hierro enterrado", -9, 70), ico20("gota", 1320, 470, 260, a0(82, 0)), lab(1320, 800, "agua helada", a0(82, .1), 70)], key="paper", cam=C("wide", None), gags=[("sfx", L0(82), "splash:.8", .5)], name="h_agua_helada")
X(L1(83), CTY, "parch", over=[ico20("tierra", 560, 500, 220, -9), ico20("gota", 1360, 490, 200, -9), lab(960, 490, "≠", a0(83, .2), 240, RED_), lab(960, 820, "¿el truco?", w(83, "truco", dt=-.2), 80)], key="paper", cam=C("wide", "push"), name="h_no_de_acuerdo")
X(L1(84), CTY, "parch", over=[esp(430, 480, 15, "hispana", a0(84, .0)), lab(960, 770, "el resultado", w(84, "resultado", dt=-.1), 100, RED_)], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(84) + .2, "clash:.7", .5)], name="h_resultado")

# ------------------------------------------------------------------ 85–111 Cannas
X(L1(85), -218, "foro19@day", [pj("embajador", 1300, 1030, "foro19", 104, "think", 1.40), pj(K12("pleb", 3), 620, 1030, "foro19", 76, "offer", 1.36, mouth="smile"), cosa(armero20, 960, 1040, "foro19", 1.36, kinds=("xifos", "xifos", "gala", "xifos"))], cam=C("full", "push"), top=[carta(3, "Cannas", a0(85, .1), None)], gags=[("sfx", L0(85) + .2, "file:ting", .3)], name="k_no_en_un_mercado")
X(L1(86), -218, "llanura18@storm", rush("ibr", 5, "llanura18", 420, 1500, 660, 1010, k=1.0, carry="charge", brow="angry", mouth="shout"), over=[polvo([(500, 1010, 140), (1400, 1010, 140)])], cam=C("full", "handheld"), gags=[("sfx", L0(86), "crowd:2", .55), ("sfx", L0(86) + .4, "drums:1.6", .5)], name="k_quien_queria_matarla")
X(L1(87), CAN, "cannas20@dawn", under=[mass("lib", 20, 2, CA, 100, 1820, 540, 590, 90, "idle", k=.9)], cam=C("wide", "push"), top=[bt(["Año 216 a. C."], a0(87, .2), 130, 230)], gags=[("sfx", L0(87), "wind:3", .45), ("sfx", L0(87) + .3, "drums:2", .5)], name="k_ano_216")
X(cut(88, "en la llanura"), CAN, "cannas20@morning", [pj("anibal_c", 960, 1035, CA, 86, "look_far", 1.12, brow="focused")], under=[mass("lib", 14, 2, CA, 160, 1760, 700, 780, 90, "idle", k=.92)], cam=C("full", "push"), tags=[("Aníbal", "general cartaginés, 31 años", wt(88, "Aníbal") - .1)], name="k_anibal")
X(L1(88), CAN, ("map", "med20"), over=[punto("med20", 16.13, 41.3, "Cannas", w(88, "Cannas", dt=-.1), 76), pls(*mp("med20", 16.13, 41.3), w(88, "Cannas", dt=0))], cam=C("full", "push", None, (.66, .42)), gags=[snd(88, "Cannas", "drums:1", .5)], name="k_cannas_mapa")
X(L1(89), CAN, "cannas20@morning", under=[mass("glc", 7, 4, CA, 120, 520, 640, 860, 90, "guard", k=.95, start=0), mass("ibr", 7, 4, CA, 560, 960, 640, 860, 90, "guard", k=.95, start=0), mass("glc", 7, 4, CA, 1000, 1400, 640, 860, 90, "guard", k=.95, start=7), mass("ibr", 7, 4, CA, 1440, 1820, 640, 860, 90, "guard", k=.95, start=7)], cam=C("wide", "push"), top=[lab(320, 250, "galos", w(89, "galos", dt=-.1), 64, box=True), lab(760, 250, "hispanos", w(89, "hispanos", dt=-.1), 64, RED_, box=True), lab(1200, 250, "galos", w(89, "alternas", dt=-.3), 64, box=True), lab(1630, 250, "hispanos", w(89, "alternas", dt=-.1), 64, RED_, box=True)], gags=[("sfx", L0(89) + .3, "march:2.4", .45)], name="k_companias_alternas")
X(L1(90), CAN, "cannas20@day", [pj(K12("glc", i), x, g, CA, p_, a, 1.10, brow="angry") for i, x, g, p_, a in ((0, 460, 1005, 74, "guard"), (3, 960, 1035, 90, "shout"), (2, 1460, 1005, 106, "guard"))], cam=C("full", "push"), top=[lab(960, 130, "torso desnudo", w(90, "torso", dt=-.1), 66, box=True)], gags=[("sfx", L0(90), "crowd:1.4", .45)], name="k_galos")
X(L1(91), CAN, "cannas20@day", [pj(K12("ibr", i), x, g, CA, p_, a, 1.10) for i, x, g, p_, a in ((0, 460, 1005, 74, "guard"), (1, 960, 1035, 90, "proud"), (2, 1460, 1005, 106, "guard"))], cam=C("full", "push"), top=[lab(960, 130, "lino blanco, franjas púrpura", w(91, "lino", dt=-.1), 62, box=True), src(*POL("3, 114"), w(91, "púrpura", dt=-.1))], gags=[snd(91, "lino", "file:ting", .3)], name="k_hispanos_de_lino")
X(L1(92), CAN, "cannas20@day", [pj(K12("x225", 0), 480, 1030, CA, 74, "recula", 1.12, brow="fear", eyes="wide"), pj(K12("x225", 2), 960, 1035, CA, 90, "rguard", 1.12, brow="fear", eyes="wide"), pj(K12("x225", 5), 1440, 1030, CA, 106, "recula", 1.12, brow="fear", eyes="wide")], cam=C("full", "push"), gags=[snd(92, "miedo", "drums:1.6", .55)], name="k_daba_miedo")
X(L1(93), CAN, "parch", over=[escudo2(620, 470, 270, a0(93, .05), (52, 110, 96), GOLD), escudo2(1300, 470, 270, w(93, "escudos", dt=-.1), (226, 210, 176), (120, 40, 92)), lab(960, 470, "≈", w(93, "parecían", dt=-.1), 200), lab(620, 850, "galo", a0(93, .1), 64), lab(1300, 850, "hispano", w(93, "escudos", dt=0), 64)], key="paper", cam=C("wide", None), gags=[("sfx", L0(93) + .1, "file:pop", .3)], name="k_escudos")
X(L1(94), CAN, "parch", over=[esp(420, 350, 12, "gala", a0(94, .0)), esp(420, 650, 12, "hispana", a0(94, .15)), lab(1660, 500, "≠", w(94, "no", dt=0), 200, RED_), lab(620, 480, "gala", a0(94, .1), 56), lab(620, 790, "hispana", a0(94, .25), 56)], key="paper", cam=C("wide", None), gags=[("sfx", L0(94) + .1, "clash:.6", .5)], name="k_espadas_no")
X(L1(95), CAN, "cannas20@day", [pj(K12("glc", 1), 960, 1035, CA, 84, "slash", 1.16, brow="angry", mouth="shout", sh=None)], cam=C("full", "push"), top=[lab(960, 130, "solo de filo", w(95, "filo", dt=-.1), 78, box=True)], gags=[snd(95, "golpear", "swords:.8", .5)], name="k_de_filo")
X(L1(96), CAN, "cannas20@day", [pj(K12("glc", 0), 960, 1025, CA, 88, "tajo", 1.12, brow="angry", sh=None, wp="gala")], cam=C("full", None), over=[cota(420, 1500, 300, "espacio", w(96, "espacio", dt=-.1), 84)], gags=[snd(96, "impulso", "wind:.8", .5)], name="k_necesita_espacio")
X(cut(97, "hería"), CAN, "parch", over=[esp(430, 470, 15, "hispana", a0(97, .0))], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(97) + .1, "clash:.6", .5)], name="k_la_hispana")
X(L1(97), CAN, "parch", over=[esp(430, 470, 15, "hispana", -9), ring(870, 470, 420, 84, w(97, "filo", dt=-.15)), lab(870, 290, "filo", w(97, "filo", dt=-.1), 88, RED_), ring(1350, 470, 110, 84, w(97, "punta", dt=-.15), (40, 90, 130)), lab(1390, 660, "punta", w(97, "punta", dt=-.1), 88, (40, 90, 130))], key="paper", cam=C("wide", None), gags=[snd(97, "filo", "file:pop", .3), snd(97, "punta", "file:pop", .3)], name="k_filo_y_punta")
CU(L1(98), CAN, K12("ibr", 2), "cannas20@day", 84, "slash", .74, wp="hispana", sh=None, brow="angry", gags=[("sfx", L0(98), "swords:.8", .55)], name="k_cortar")
X(L1(99), CAN, "cannas20@day", [pj(K12("ibr", 1), 960, 1035, CA, 84, "estoca", 1.18, wp="hispana", sh=None, brow="angry", at=.55)], cam=C("full", "push"), gags=[("sfx", L0(99) + .3, "clash:.6", .55)], name="k_clavarse")
hostx(L1(100), "shrug", .92, 84, name="k_parece_pequeno")
hostx(L1(101), "refuse", 1.02, 88, brow="angry", name="k_no_lo_es")
X(L1(102), CAN, "cannas20@storm", under=[mass("x225", 17, 5, CA, 120, 1800, 640, 900, 90, "rguard", k=.95)], over=[polvo([(300, 900, 170), (960, 930, 170), (1650, 900, 170)])], cam=C("wide", "push"), gags=[("sfx", L0(102), "crowd:2.4", .45), ("sfx", L0(102) + .5, "march:2", .45)], name="k_filas_se_aprietan")
X(L1(103), CAN, "cannas20@storm", [pj(K12("x225", i), x, 1035, CA, 86 + i, "rguard", 1.22, brow="fear") for i, x in enumerate((240, 480, 720, 960, 1200, 1440, 1680))], under=[mass("x225", 14, 1, CA, 120, 1800, 880, 890, 90, "rguard", k=1.05)], cam=C("full", "handheld"), gags=[("sfx", L0(103) + .2, "clash:1.4", .5)], name="k_hombro_contra_hombro")
X(L1(104), CAN, "cannas20@storm", [pj(K12("glc", 1), 960, 1040, CA, 88, "guard", 1.24, brow="fear", mouth="grit")] + [pj(K12("x225", i), x, 1010, CA, p_, "rguard", 1.18) for i, x, p_ in ((0, 700, 84), (1, 1220, 96), (3, 440, 80), (4, 1480, 100))], cam=C("full", "push"), top=[lab(960, 980, "sin sitio para el brazo", w(104, "brazo", dt=-.3), 62, RED_, box=True)], name="k_no_levantas_brazo")
X(L1(105), CAN, "cannas20@storm", [pj(K12("glc", 0), 1160, 1020, CA, 112, "slash", 1.14, brow="fear", fall_at=w(105, "perdido", dt=-.1)), pj(K12("x225", 4), 740, 1025, CA, 58, "estoca", 1.14, at=1.7, brow="angry", look=74)], under=[mass("x225", 12, 1, CA, 160, 1760, 860, 870, 90, "rguard", k=1.0)], cam=C("full", "handheld"), gags=[snd(105, "perdido", "clash:.8", .55)], name="k_esta_perdido")
X(L1(106), CAN, "cannas20@storm", [pj(K12("ibr", 1), 760, 1030, CA, 62, "estoca", 1.16, wp="hispana", brow="angry", look=76, per=1.1), pj(K12("x225", 2), 1180, 1020, CA, 118, "rguard", 1.12, brow="fear", look=106, fall_at=w(106, "peligroso", dt=0))], under=[mass("ibr", 12, 1, CA, 160, 1760, 860, 870, 90, "guard", k=1.0)], cam=C("full", "handheld"), gags=[snd(106, "punta", "swords:1", .5)], name="k_sigue_peligroso")
X(L1(107), CAN, "cannas20@storm", under=[mass("x225", 19, 6, CA, 420, 1500, 640, 880, 90, "rguard", k=.95, brow="fear"), mass("lib", 6, 6, CA, 60, 420, 640, 900, 72, "rstab", k=.98), mass("lib", 6, 6, CA, 1500, 1860, 640, 900, 108, "rstab", k=.98)], over=[polvo([(420, 900, 170), (1500, 900, 170)])], cam=C("wide", "push"), gags=[("sfx", L0(107), "swords:2.4", .5)], name="k_espacio_desaparecio")
def bolsa20(at):
    """Cannae from above: the Roman block, the crescent that closes on it"""
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at) + 2.0)); q = lerp(1, .80, u); pen.poly([(960 - 300 * q, 330), (960 + 300 * q, 330), (960 + 250 * q, 800), (960 - 250 * q, 800)], fill=(176, 52, 44), outline=OUT, w=6); [pen.line([(960 + (-280 + 560 * i / 9) * q, 340), (960 + (-236 + 472 * i / 9) * q, 790)], (120, 34, 32), 3) for i in range(1, 9)]
        for s in (-1, 1): X0 = 960 + s * lerp(650, 340, u); pen.poly([(X0 - 44, 300), (X0 + 44, 300), (X0 + 44, 760), (X0 - 44, 760)], fill=(70, 84, 120), outline=OUT, w=6); pen.poly([(X0 - s * 130, 520), (X0 - s * 54, 470), (X0 - s * 54, 570)], fill=(70, 84, 120), outline=OUT, w=4) if u < .95 else None
        P = [(960 + 420 * math.sin(a), 800 + lerp(-90, 90, u) * math.cos(a) + 30) for a in np_lin(-1.3, 1.3, 20)]; pen.line(P, OUT, 74); pen.line(P, (206, 150, 70), 62); yb = lerp(90, 260, u); pen.poly([(700, yb - 40), (1220, yb - 40), (1220, yb + 20), (700, yb + 20)], fill=(120, 90, 60), outline=OUT, w=6)
        pen.text((960, 560), "ROMANOS", F("BOOKOSB.TTF", 62), fill=(252, 240, 214)); pen.text((960, yb - 10), "caballería", F("BOOKOSB.TTF", 40), fill=(252, 240, 214)); pen.text((960, 1020), "galos e hispanos", F("BOOKOSB.TTF", 44), fill=PAPER); [pen.text((960 + s * lerp(650, 340, u) + s * 172, 530), "africanos", F("BOOKOSB.TTF", 44), fill=PAPER) for s in (-1, 1)]
    return f
X(cut(108, "y los romanos"), CAN, "parch", top=[bolsa20(a0(108, .1))], key="paper", cam=C("wide", None), gags=[snd(108, "trampa", "poste:.6", .6)], name="k_cerro_la_trampa")
X(L1(108), CAN, "cannas20@storm", [pj(K12("x225", i), x, 1035, CA, 84 + 3 * i, a, 1.24, brow="fear", mouth="o", eyes="wide") for i, x, a in ((0, 330, "rguard"), (1, 640, "recula"), (2, 960, "rguard"), (3, 1280, "recula"), (5, 1590, "rguard"))], under=[mass("x225", 16, 2, CA, 100, 1820, 840, 900, 90, "rguard", k=1.05)], over=[oscurece(-1, .1, 50)], cam=C("full", "handheld"), gags=[snd(108, "apretados", "crowd:2", .5)], name="k_tan_apretados")
X(L1(109), CAN, "cannas20@sunset", dead("x225", [(300, 740), (560, 840), (820, 720), (1080, 860), (1360, 750), (1620, 860), (430, 970), (900, 990), (1300, 980), (1760, 980)], CA), over=[humo(y=(560, 800), a=90), bandada_g(6)], cam=C("wide", "push"), gags=[("sfx", L0(109), "wind:3", .5)], name="k_peor_derrota")
X(L1(110), CAN, "cannas20@sunset", marching("x225", CA, _hz(CA), 4, 4, 600, 1040, 640, 1280, 3, hmul=.95, wp=None, sh=None, brow="sad", carry="sad"), cam=C("full", "push"), gags=[("sfx", L0(110), "drums:2.4", .45)], name="k_miles_de_muertos")
X(L1(111), CAN, "cannas20@bluehour", [pj("curioso_h", 960, 1040, CA, 88, "examina", 1.0, sh=None, brow="focused", wp="hispana")], cam=C("full", "push"), top=[lab(960, 110, "una lección", a0(111, .3), 84, box=True)], gags=[("sfx", L0(111) + .4, "clash:.6", .4)], name="k_una_leccion")


# ------------------------------------------------------------------ 112–131 la ciudad de las fraguas
TA = "taller20"
X(cut(112, "está"), CNY, "camp18@dawn", [pj("escipion_j", 960, 1035, "camp18", 88, "look_far", 1.34)], under=[mass("h200", 12, 1, "camp18", 200, 1720, 760, 770, 90, "idle", k=.95)], cam=C("full", "push"), top=[carta(4, "La ciudad de las fraguas", a0(112, .1), None)], gags=[("sfx", L0(112) + .2, "file:ting", .3)], name="c_joven_general")
X(L1(112), CNY, ("map", "ib20"), over=[punto("ib20", 1.25, 41.12, "", w(112, "mando", dt=-.2)), ruta20("ib20", [(1.25, 41.12), (-.2, 39.6), (-.9, 37.8)], w(112, "mando", dt=-.1), 1.0)], cam=C("wide", "push", None, (.6, .5)), top=[bt(["209 a. C."], w(112, "mando", dt=-.1), 100, 170)], name="c_209")
CU(L1(113), CNY, "escipion_j", "camp18@morning", 86, "proud", .84, tags=[("Publio Cornelio Escipión", "26 años, al mando en Hispania", wt(113, "Publio") - .1)], name="c_escipion")
X(L1(114), CNY, "camp18@morning", [tbl(960, 1040, 620, 1.0), pj("escipion_j", 960, 1000, "camp18", 88, "point", 1.32), pj("lelio", 480, 1010, "camp18", 72, "mira", 1.30, brow="raised"), pj("legionario", 1440, 1010, "camp18", 108, "shrug", 1.30, sh=None, brow="raised")], cam=C("full", "push"), name="c_nadie_espera")
X(L1(115), CNY, "cnova20@morning", under=[mass("h200", 16, 2, CN, 160, 1760, 850, 940, 270, "idle", k=.45, march=True, vel=26)], over=[brillos(420, 620, 60)], cam=C("wide", "push"), top=[lab(960, 140, "Cartago Nova", w(115, "Cartago", dt=-.1), 92, box=True), lab(960, 262, "hoy, Cartagena", w(115, "actual", dt=-.1), 56, box=True)], gags=[snd(115, "Ataca", "tuba:1.6", .5), snd(115, "Cartago", "march:2", .45)], name="c_cartago_nova")
X(L1(116), CNY, "campo20@storm", rush("h200", 5, CP, 420, 1500, 820, 1045, k=1.25, carry="charge", brow="angry", mouth="shout", hmax=760), under=[mass("h200", 14, 2, CP, 160, 1760, 700, 760, 90, "rstab", k=1.05)], over=[incendio([(1300, 420, 80), (1650, 400, 90)]), polvo([(500, 1010, 140), (1400, 1010, 140)])], cam=C("full", "handheld"), gags=[("sfx", L0(116), "swords:1.8", .55), ("sfx", L0(116), "crowd:1.8", .5)], name="c_la_toma")
X(L1(117), CNY, "parch", over=[ico20("bolsa", 960, 450, 260, a0(117, .05)), crossed(960, 460, 260, w(117, "no", dt=0)), lab(960, 830, "un tesoro que no es oro", w(117, "tesoro", dt=-.1), 78)], key="paper", cam=C("wide", None), gags=[snd(117, "tesoro", "monedas:1", .5), snd(117, "no", "poste:.5", .5)], name="c_no_es_oro")
X(L1(118), CNY, "forjas20@day", [pj("maestro_a", 960, 1040, FO, 88, "idle", 1.42), pj(K12("arn", 1), 480, 1005, FO, 74, "idle", 1.36), pj(K12("arn", 3), 1440, 1005, FO, 106, "idle", 1.36)], cam=C("full", "push"), top=[lab(960, 120, "artesanos", w(118, "artesanos", dt=-.1), 92, box=True)], gags=[snd(118, "artesanos", "drums:1", .5)], name="c_artesanos")
X(L1(119), CNY, "forjas20@day", under=[mass("arn", 18, 5, FO, 420, 1500, 700, 980, 90, "idle", k=1.25)], cam=C("wide", "push"), top=[bt(["2.000"], w(119, "dos", dt=-.1), 150, 170), src(*POL("10, 17"), w(119, "Polibio", dt=-.1))], gags=[("sfx", L0(119), "crowd:1.6", .4)], name="c_dos_mil")
X(L1(120), CNY, "forjas20@golden", [pj("escipion_j", 960, 1040, FO, 88, "offer", 1.44, mouth="talk"), pj(K12("vig", 0), 520, 1000, FO, 72, "idle", 1.34), pj(K12("vig", 1), 1400, 1000, FO, 108, "idle", 1.34)], under=[mass("arn", 13, 2, FO, 420, 1500, 760, 840, 90, "escucha", k=1.25)], cam=C("full", "push"), name="c_la_oferta")
X(L1(121), CNY, "forjas20@overcast", [pj(K12("arn", i), x, g, FO, p_, a, 1.38, brow="sad") for i, x, g, p_, a in ((0, 420, 1005, 74, "idle"), (4, 960, 1040, 90, "mourn"), (5, 1500, 1005, 106, "idle"))], cam=C("full", "push"), top=[lab(960, 120, "esclavos públicos de Roma", w(121, "esclavos", dt=-.1), 64, RED_, box=True)], gags=[snd(121, "esclavos", "poste:.5", .5)], name="c_esclavos_publicos")
X(L1(122), CNY, "forjas20@golden", [pj(K12("arn", 1), 560, 1030, FO, 78, "cielo", 1.38, brow="raised"), pj("maestro_a", 1000, 1040, FO, 90, "jura", 1.42), pj(K12("arn", 3), 1420, 1030, FO, 104, "comrade", 1.36, mouth="smile")], cam=C("full", "push"), top=[lab(960, 120, "libres al acabar la guerra", w(122, "libres", dt=-.4), 66, box=True), src(*POL("10, 17"), w(122, "libres", dt=0))], gags=[snd(122, "libres", "file:ting", .35)], name="c_seran_libres")
X(cut(123, "y pone"), CNY, "forjas20@day", [pj(K12("vig", 0), 700, 1035, FO, 76, "apunta20", 1.42), pj(K12("arn", 4), 1200, 1035, FO, 102, "talk", 1.36), pj(K12("arn", 1), 1580, 1000, FO, 108, "idle", 1.30)], cam=C("full", "push"), name="c_en_una_lista")
X(L1(123), CNY, "forjas20@day", [pj(K12("vig", 1), 960, 1045, FO, 88, "proud", 1.44)], under=[mass("arn", 10, 3, FO, 460, 1460, 740, 880, 90, "idle", k=1.25)], cam=C("wide", "push"), top=[lab(960, 120, "1 vigilante por cada 30", w(123, "vigilante", dt=-.1), 70, box=True)], name="c_uno_por_treinta")
X(L1(124), CNY, "forjas20@golden", [cosa(yunque20, 500, 1045, FO, 1.32), pj(K12("arn", 0), 440, 1005, FO, 78, "forja", 1.36), cosa(yunque20, 1480, 1045, FO, 1.32), pj(K12("arn", 3), 1420, 1005, FO, 100, "forja", 1.36), pj(K12("arn", 2), 960, 930, FO, 90, "carry", 1.32)], under=[mass("arn", 9, 1, FO, 480, 1440, 740, 750, 90, "hammer", k=1.25)], over=[humo(y=(360, 560), a=70), chispas(520, 760, [a0(124, .5), a0(124, 1.5)]), chispas(1500, 760, [a0(124, 1.0), a0(124, 2.0)])], cam=C("wide", "push"), gags=[("sfx", L0(124) + z, "poste:.5", .5) for z in (.4, .9, 1.4, 1.9)], name="c_un_taller")
X(cut(125, "y reparte"), CNY, "taller20", [cosa(yunque20, 1250, 1045, TA, 1.05), pj("maestro_a", 1190, 1005, TA, 98, "forja", 1.12), pj("escipion_j", 620, 1025, TA, 74, "mira", 1.12)], over=[chispas(1270, 780, [a0(125, .5), a0(125, 1.4)])], key="interior", cam=C("full", "push"), gags=[("sfx", L0(125) + .5, "poste:.5", .5), ("sfx", L0(125) + 1.4, "poste:.5", .5)], name="c_visita_las_forjas")
X(L1(125), CNY, "taller20", [pj("escipion_j", 760, 1025, TA, 70, "give", 1.14, look=78), pj(K12("arn", 1), 1180, 1025, TA, 110, "manos", 1.10, look=104), pj(K12("arn", 4), 1540, 990, TA, 108, "idle", 1.04)], key="interior", cam=C("full", "push"), top=[lab(960, 130, "él mismo", w(125, "mismo", dt=-.2), 70, box=True), src(*POL("10, 20"), w(125, "materiales", dt=-.2))], name="c_reparte_materiales")
X(L1(126), CNY, "campo20@morning", under=[mass("ent", 11, 3, CP, 200, 1720, 720, 860, 90, "rstab", k=1.15)], over=[polvo([(420, 960, 100), (1500, 960, 100)])], cam=C("wide", "push"), gags=[("sfx", L0(126), "march:1.6", .45), ("sfx", L0(126) + .3, "crowd:1.4", .35)], name="c_entrenan")
def dia20(n, s, at): return bt([f"Día {n}", s], at, 74, 170)
X(L1(127), CNY, "campo20@day", rush("h200", 5, CP, 480, 1440, 820, 1045, k=1.22, wp=None, sh=None, hmax=760, mouth="o"), over=[polvo([(500, 1010, 130), (1400, 1010, 130)])], cam=C("full", "handheld"), top=[dia20(1, "correr con armadura", a0(127, .05))], gags=[("sfx", L0(127), "march:2.4", .55)], name="c_dia_correr")
X(L1(128), CNY, "campo20@golden", [pj(K12("h200", i), x, g, CP, p_, a, 1.32, sh=None, wp="hispana") for i, x, g, p_, a in ((0, 480, 1010, 74, "limpia"), (1, 960, 1040, 90, "limpia"), (2, 1440, 1010, 106, "examina"))], cam=C("full", "push"), top=[dia20(2, "limpiar las armas", a0(128, .05))], gags=[("sfx", L0(128) + .3, "clash:.6", .35)], name="c_dia_limpiar")
X(L1(129), CNY, "campo20@sunset", [pj(K12("ent", i), x, g, CP, p_, a, 1.26, sh=None, wp=None) for i, x, g, p_, a in ((0, 480, 1000, 74, "sentado"), (2, 960, 1030, 90, "yawn"), (4, 1440, 1000, 106, "sentado"))], cam=C("full", "push"), top=[dia20(3, "descansar", a0(129, .05))], name="c_dia_descansar")
X(cut(130, "forradas"), CNY, "campo20@day", [f for i, (x0, x1) in enumerate(((380, 800), (1120, 1540))) for f in (pj(K12("ent", i), x0, 1030, CP, 56, "estoca", 1.30, brow="angry", look=74, per=1.3), pj(K12("ent", i + 3), x1, 1030, CP, 124, "rguard", 1.30, look=106))], cam=C("full", "handheld"), top=[dia20(4, "espadas de madera", a0(130, .05))], gags=[("sfx", L0(130) + .4, "clash:1.6", .4)], name="c_dia_madera")
def madera2(x, y, e, at, a1, a2):
    """the training sword: wood, leather winding, a button on the point"""
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .4)); yy = y - 400 * (1 - u); v = ease_io(prog(t, lo(a1), lo(a1) + .7)); k = back_out(prog(t, lo(a2), lo(a2) + .3))
        if u < .03: return
        L_ = 62 * e; pen.poly([(x, yy - 2.7 * e), (x + L_, yy - 2.5 * e), (x + L_, yy + 2.5 * e), (x, yy + 2.7 * e)], fill=(186, 138, 88), outline=OUT, w=5); [pen.line([(x + 20, yy + d * e), (x + L_ - 20, yy + d * e + 3)], (146, 102, 62), 3) for d in (-1.2, .3, 1.5)]
        for i in range(int(19 * v)): q = x + (4 + i * 3.0) * e; pen.poly([(q, yy - 3.0 * e), (q + 2.7 * e, yy - 3.0 * e), (q + 3.4 * e, yy + 3.0 * e), (q + .7 * e, yy + 3.0 * e)], fill=(112, 70, 46), outline=OUT, w=3)
        pen.poly([(x - 1.6 * e, yy - 4.6 * e), (x + .6 * e, yy - 4.6 * e), (x + .6 * e, yy + 4.6 * e), (x - 1.6 * e, yy + 4.6 * e)], fill=(150, 104, 64), outline=OUT, w=5); pen.poly([(x - 12 * e, yy - 1.6 * e), (x - 1.6 * e, yy - 1.6 * e), (x - 1.6 * e, yy + 1.6 * e), (x - 12 * e, yy + 1.6 * e)], fill=(150, 104, 64), outline=OUT, w=5)
        if k > .05: pen.ellipse(x + L_ + 1.6 * e, yy, 3.4 * e * k, 3.4 * e * k, fill=(214, 168, 104), outline=OUT, w=5)
    return f
X(L1(130), CNY, "parch", over=[madera2(520, 460, 15, -9, w(130, "forradas", dt=0), w(130, "botón", dt=-.1)), lab(960, 690, "madera + cuero", w(130, "cuero", dt=-.2), 74), lab(1430, 300, "un botón", w(130, "botón", dt=-.1), 74, RED_)], key="paper", cam=C("wide", None), top=[src(*POL("10, 20"), w(130, "herirse", dt=-.3))], gags=[snd(130, "botón", "file:pop", .35)], name="c_con_un_boton")
X(L1(131), CNY, "cnova20@golden", over=[humo(y=(330, 480), a=90), brillos(420, 620, 60), chispas(760, 520, [a0(131, z) for z in (.6, 1.8, 3.0)], s=.5), chispas(1160, 520, [a0(131, z) for z in (1.2, 2.4, 3.6)], s=.5)], cam=C("wide", "push"), top=[bt(["«un taller de guerra»"], w(131, "taller", dt=-.1), 96, 180), src(*POL("10, 20"), w(131, "guerra", dt=0))], gags=[("sfx", L0(131) + z, "poste:.4", .35) for z in (.6, 1.2, 1.8, 2.4, 3.0)], name="c_taller_de_guerra")

# ------------------------------------------------------------------ 132–138 el encargo
X(L1(132), CNY, "taller20", under=[mass("arn", 12, 3, TA, 240, 1680, 760, 900, 90, "hammer", k=1.0)], key="interior", cam=C("wide", "push"), gags=[("sfx", L0(132) + z, "poste:.4", .4) for z in (.3, .8, 1.3)], name="s_dos_mil")
hostx(cut(133, "y no"), "shrug", .88, 84, mouth="smirk", bg="taller20", name="s_bastantes_menos")
X(L1(133), NOW, "taller20", [pj("amigo", 620, 1010, TA, 78, "hammer", 1.08), pj("host", 1000, 1025, TA, 90, "refuse", 1.12, mouth="smile"), pj("amiga", 1400, 1010, TA, 104, "fuelle20", 1.06)], key="interior", cam=C("full", "push"), name="s_sin_libertad")
hostx(L1(134), "offer", .86, 84, mouth="smile", name="s_encargo")
X(L1(135), NOW, "estudio20", [pj("host", 420, 1035, "estudio20", 76, "point", 1.05, mouth="smile")], cam=C("wide", "push"), key="interior", top=[sub_card], gags=[snd(135, "suscríbete", "file:ting", .4)], name="s_suscribete")
X(cut(136, "y nos"), NOW, "campo20@day", [pj("host", 760, 1035, CP, 66, "estoca", 1.34, wp="madera20", mouth="smile", look=80, at=1.0), pj("amigo", 1240, 1030, CP, 112, "rguard", 1.30, sh="mimbre", wp=None, mouth="o", look=104)], cam=C("full", "handheld"), gags=[snd(136, "golpe", "clash:.5", .5)], name="s_un_golpe_rapido")
X(L1(136), NOW, "taller20", [cosa(yunque20, 1020, 1045, TA, 1.08), pj("host", 960, 1005, TA, 86, "forja", 1.14, mouth="smile")], key="interior", cam=C("full", "push"), gags=[("sfx", L0(136) + 4, "poste:.5", .5), ("sfx", L0(136) + 4.9, "poste:.5", .5)], name="s_forjando_videos")
hostx(L1(137), "think", 1.0, 86, brow="raised", mouth="smirk", name="s_ya_esta")
X(L1(138), CNY, "taller20", [cosa(yunque20, 1020, 1045, TA, 1.15), pj("maestro_a", 960, 1005, TA, 88, "forja", 1.20, per=.75)], over=[chispas(1040, 760, [a0(138, .3), a0(138, 1.05)])], key="interior", cam=C("full", "push"), gags=[("sfx", L0(138) + .3, "poste:.5", .6), ("sfx", L0(138) + 1.05, "poste:.5", .6)], name="s_a_la_fragua")

# ------------------------------------------------------------------ 139–159 ¿cuándo cambió todo?
X(L1(139), CNY, ("map", "ib20"), over=[ring(*mp("ib20", -.98, 37.75), 170, 120, w(139, "aquí", dt=-.1)), pls(*mp("ib20", -.98, 37.6), w(139, "aquí", dt=0))], cam=C("full", "push", None, (.6, .72)), top=[lab(960, 130, "aquí, o muy cerca", w(139, "aquí", dt=-.1), 70, box=True)], gags=[snd(139, "cambió", "drums:1", .5)], name="q_fue_aqui")
X(L1(140), -150, "scrib", [tbl(960, 1035, 600, .95), fc("polibio20", 960, 1005, 590, 86, "shrug")], cam=C("full", "push"), key="interior", top=[lab(960, 130, "fecha: ¿?", w(140, "día", dt=-.1), 78, RED_, box=True)], name="q_sin_dia")
X(cut(141, "conservado"), 980, "suda20", [tbl(960, 1035, 600, .95), fc("suda", 960, 1005, 590, 86, "write"), pj("suda_b", 1480, 990, "suda20", 106, "read", 1.0)], cam=C("full", "push"), key="interior", name="q_un_fragmento")
X(L1(141), 980, "suda20", [pj("suda", 480, 1015, "suda20", 74, "muestra", 1.08, item="scroll")], over=[cover(1240, 540, ["SUDA"], "enciclopedia bizantina", "siglo X", w(141, "enciclopedia", dt=-.2), .03, .95)], cam=C("wide", "push"), key="interior", gags=[snd(141, "Suda", "file:ting", .3)], name="q_la_suda")
X(L1(142), NOW, "parch", over=[timeline(560, -200, 1050, [(-150, "Polibio", w(142, "tardía", dt=-.6), True), (980, "la Suda", w(142, "tardía", dt=-.1), False)], a0(142, .05), w(142, "tardía", dt=.1)), lab(960, 840, "¿copia a Polibio? casi todos creen que sí", w(142, "copia", dt=-.2), 58)], key="paper", cam=C("wide", None), name="q_copia_a_polibio")
CU(L1(143), 980, "suda", "suda20", 88, "read", .86, key="interior", brow="raised", name="q_clarisimo")
X(cut(144, "y que"), CAN, "camp18@overcast", [Prop3(1130, 965, H12("camp18", 965, 1.36), lambda rig, t: espadas_suelo(rig, t, "xifos") if t > 1.65 else None), pj("curioso", 960, 950, "camp18", 88, "deja20", 1.30, wp=None, sh=None, at=1.6)], cam=C("wide", "push"), top=[lab(960, 130, "la espada de los antepasados", w(144, "antepasados", dt=-.4), 60, box=True)], gags=[snd(144, "antepasados", "clash:.7", .45)], name="q_abandonaron")
X(L1(144), CNY, "parch", over=[esp(430, 330, 10, "xifos", -9, out=w(144, "cambiaron", dt=0)), esp(430, 560, 14, "hispana", w(144, "cambiaron", dt=.2)), lab(960, 800, "las espadas de los iberos", w(144, "iberos", dt=-.2), 78, RED_)], key="paper", cam=C("wide", None), top=[src(*SUD("fragmento 96"), w(144, "iberos", dt=0))], gags=[snd(144, "cambiaron", "clash:.6", .5)], name="q_las_cambiaron")
X(cut(145, "sitúa"), NOW, "parch", over=[cover(960, 500, ["Gladius", "hispaniensis"], "F. Quesada Sanz", "arqueología", a0(145, .05), -.03, 1.0)], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(145) + .1, "file:pop", .3)], name="q_quesada")
X(L1(145), NOW, "parch", over=[lab(960, 230, "¿cuándo cambió la espada?", -9, 72), timeline(560, -220, -200, [(-216, "Cannas", w(145, "dieciséis", dt=-.4), True), (-209, "Cartago Nova", w(145, "nueve", dt=-.3), True)], w(145, "sitúa", dt=0), w(145, "nueve"))], key="paper", cam=C("wide", None), name="q_216_209")
X(L1(146), CNY, ("map", "med20"), over=[punto("med20", 16.13, 41.3, "Cannas", w(146, "Cannas", dt=-.1), 70), ruta20("med20", [(16.13, 41.3), (8, 39.6), (-.6, 37.8)], w(146, "Cannas", dt=.1), 1.0), ring(*mp("med20", -.98, 37.75), 110, 80, w(146, "Nova", dt=-.2))], cam=C("wide", "push"), name="q_entre_cannas")
X(L1(147), CNY, "campo20@golden", [pj("escipion_j", 960, 1040, CP, 86, "examina", 1.42)], over=[lab(960, 130, "el candidato más probable", w(147, "candidato", dt=-.1), 64, box=True)], cam=C("full", "push", "low"), gags=[snd(147, "Escipión", "drums:1", .45)], name="q_escipion_candidato")
X(L1(148), CNY, "parch", over=[ico20("casco", 420, 440, 170, w(148, "motivo", dt=-.2)), lab(420, 740, "el motivo", w(148, "motivo", dt=-.1), 64), ico20("martillo", 960, 440, 210, w(148, "talleres", dt=-.2)), lab(960, 740, "los talleres", w(148, "talleres", dt=-.1), 64), esp(1330, 440, 5.6, "roja", w(148, "hombres", dt=-.2), hot=(w(148, "oficio", dt=-.2), .8)), lab(1500, 740, "los que sabían", w(148, "hombres", dt=-.1), 64)], key="paper", cam=C("wide", None), gags=[snd(148, "motivo", "file:pop", .3), snd(148, "talleres", "file:pop", .3), snd(148, "hombres", "file:pop", .3)], name="q_motivo_talleres")
hostx(L1(149), "refuse", .88, 84, name="q_no_todos")
X(L1(150), NOW, "univ19", [pj("inv20", 660, 1005, "univ19", 76, "tale", 1.10, mouth="talk"), pj("arq20b", 1260, 1005, "univ19", 104, "think", 1.05)], key="interior", cam=C("full", "push"), top=[lab(960, 120, "¿un cambio lento?", w(150, "lento", dt=-.1), 66, box=True)], name="q_cambio_lento")
X(L1(151), CAN, "llanura18@sunset", under=[mass("x225", 9, 1, "llanura18", 200, 1720, 760, 770, 90, "idle", k=.95)], acts=[pj("curioso", 960, 1035, "llanura18", 88, "look_far", 1.10, sh=None, wp=None)], cam=C("wide", "push"), name="q_se_adelantaran")
X(cut(152, "la probara"), CAN, "llanura18@sunset", dead("ibr", [(560, 960), (1480, 880)], "llanura18") + [Prop3(1080, 1030, H12("llanura18", 1030, 1.1), lambda rig, t: espadas_suelo(rig, t, "hispana") if t < 2.55 else None), pj("curioso", 960, 1030, "llanura18", 86, "recoge20", 1.14, at=2.6)], cam=C("full", "push"), gags=[snd(152, "espada", "clash:.5", .4)], name="q_recogiera")
X(L1(152), CAN, "llanura18@golden", [pj("curioso", 960, 1035, "llanura18", 88, "guarda20", 1.16, wp="hispana", sh=None), pj("tribuno", 1500, 1000, "llanura18", 112, "exige", 1.05)], cam=C("full", "push"), top=[lab(700, 130, "«mía»", w(152, "nunca", dt=-.3), 84, box=True)], gags=[snd(152, "nunca", "file:ting", .3)], name="q_no_devolverla")
hostx(L1(153), "think", .88, 84, brow="raised", name="q_como_pasa")
X(L1(154), NOW, ("map", "med20"), over=[ruta20("med20", [(-3, 41), (3, 43.3), (8.4, 44.3), (12.3, 42.1)], w(154, "caminos", dt=-.5), 1.2, kind="hispana", e=2.0), ruta20("med20", [(-.98, 37.6), (6, 39.2), (12.2, 41.7)], w(154, "caminos", dt=-.2), 1.2, kind="hispana", e=2.0)], cam=C("wide", "push"), name="q_varios_caminos")
X(L1(155), -205, "camp18@day", [pj(K12("aux20", 1), 560, 1030, "camp18", 76, "proud", 1.34), pj(K12("aux20", 0), 960, 1040, "camp18", 90, "guard", 1.34), pj(K12("h200", 1), 1400, 1030, "camp18", 106, "comrade", 1.32, sh=None, mouth="smile")], cam=C("full", "push"), top=[lab(960, 120, "1 · los auxiliares hispanos", w(155, "auxiliares", dt=-.1), 62, box=True)], gags=[snd(155, "auxiliares", "file:pop", .3)], name="q_auxiliares")
X(cut(156, "derrotado"), -207, "llanura18@overcast", [pj("asdrubal", 960, 1035, "llanura18", 86, "point", 1.12, brow="angry", mouth="shout")], under=[mass("ibr", 12, 2, "llanura18", 160, 1760, 700, 780, 90, "guard", k=.92)], cam=C("full", "push"), tags=[("Asdrúbal", "hermano de Aníbal", wt(156, "Asdrúbal") - .1)], name="q_asdrubal")
X(L1(156), -207, "llanura18@storm", dead("ibr", [(420, 900), (1500, 890), (1180, 800)], "llanura18") + [cosa(monton20, 960, 1010, "llanura18", 1.0), pj(K12("h200", 0), 620, 1030, "llanura18", 70, "halla", 1.08, sh=None, wp=None), pj(K12("h200", 3), 1320, 1030, "llanura18", 110, "examina", 1.08, sh=None)], cam=C("full", "push"), top=[lab(960, 120, "2 · las armas del vencido, 207 a. C.", w(156, "Italia", dt=-.2), 58, box=True)], gags=[snd(156, "derrotado", "drums:1.4", .5)], name="q_armas_de_asdrubal")
X(L1(157), -200, "casa19@golden", [pj("veterano", 960, 1035, "casa19", 88, "wave", 1.12, mouth="smile"), pj(K12("vet", 1), 1420, 960, "casa19", 104, "idle", 1.05)] , cam=C("full", "push"), over=[lab(960, 120, "3 · los veteranos", w(157, "veteranos", dt=-.1), 62, box=True), ring(845, 790, 100, 150, w(157, "colgada", dt=-.1))], gags=[snd(157, "colgada", "file:ting", .3)], name="q_los_veteranos")
hostx(L1(158), "shrug", .92, 84, name="q_no_demostrarlo")
X(cut(159, "aquella"), -200, ("map", "med20"), over=[ruta20("med20", [(12.5, 41.9), (17.5, 40.6), (21.0, 40.8)], a0(159, .9), 1.0, kind="hispana", e=2.4)], cam=C("full", "push", None, (.68, .45)), name="q_pocos_anos")
X(L1(159), -200, "mace20@storm", [pj(K12("mac20", i), x, g, MC, p_, a, 1.12, brow="fear", eyes="wide", mouth="o") for i, x, g, p_, a in ((0, 440, 1000, 74, "recula"), (3, 960, 1035, 90, "recula"), (2, 1480, 1000, 106, "huye"))], under=[mass("mac20", 14, 2, MC, 160, 1760, 700, 780, 90, "recula", k=.95, brow="fear")], cam=C("full", "handheld"), gags=[snd(159, "aterrorizaba", "drums:2", .55), snd(159, "aterrorizaba", "crowd:1.4", .4)], name="q_aterrorizaba")


# ------------------------------------------------------------------ 160–186 la espada de verdad
X(L1(160), NOW, "museo20", [pj("host", 960, 1010, "museo20", 88, "refuse", 1.12)], key="interior", cam=C("full", "push"), top=[carta(5, "La espada de verdad", a0(160, .1), None)], gags=[("sfx", L0(160) + .2, "file:ting", .3)], name="v_olvida_peliculas")
X(L1(161), NOW, "parch", over=[esp(620, 480, 12, "imperial", a0(161, .05)), lab(960, 760, "¿muy corta?", w(161, "corta", dt=-.1), 92)], key="paper", cam=C("wide", "push"), gags=[snd(161, "gladius", "clash:.5", .4)], name="v_muy_corta")
X(L1(162), 50, "foro19@day", [pj("imperial", 960, 1040, "foro19", 88, "proud", 1.44)], cam=C("full", "push"), top=[lab(960, 130, "la espada del Imperio", w(162, "Imperio", dt=-.3), 64, box=True), lab(960, 250, "dos siglos después", w(162, "siglos", dt=-.2), 58, RED_, box=True)], name="v_del_imperio")
X(L1(163), CNY, "parch", over=[esp(430, 340, 14, "imperial", -9, gris=.4), esp(430, 640, 14, "hispana", w(163, "Hispania", dt=-.3)), lab(620, 480, "imperial, siglo I d. C.", -9, 50), lab(760, 800, "hispana, siglos III-II a. C.", w(163, "Hispania", dt=-.1), 54, RED_)], key="paper", cam=C("wide", None), gags=[snd(163, "distinta", "clash:.6", .5)], name="v_era_distinta")
X(L1(164), CNY, "parch", over=[esp(430, 440, 17, "hispana", -9), cota(430, 1535, 640, "60-70 cm de hoja", w(164, "sesenta", dt=-.1), 86, dy=80)], key="paper", cam=C("wide", None), gags=[snd(164, "sesenta", "file:pop", .35)], name="v_sesenta_setenta")
X(L1(165), CNY, "parch", over=[esp(430, 480, 17, "hispana", -9), lab(900, 330, "doble filo", w(165, "doble", dt=-.1), 74, RED_), lambda pen, t, D: [pen.line([(440, 480 + s * 62), (440 + 660 * ease_io(prog(t, lo(w(165, "doble")), lo(w(165, "doble")) + .5)), 480 + s * 62)], (190, 50, 44), 8) for s in (-1, 1)] if t > lo(w(165, "doble")) else None, ring(1410, 480, 150, 90, w(165, "punta", dt=-.1)), lab(1400, 660, "punta larga", w(165, "punta", dt=-.1), 74, RED_)], key="paper", cam=C("wide", None), gags=[snd(165, "doble", "file:pop", .3), snd(165, "punta", "file:pop", .3)], name="v_recta_doble_filo")
X(L1(166), NOW, "parch", over=[cover(480, 500, ["Gladius", "hispaniensis"], "F. Quesada Sanz", "arqueología", a0(166, .05), -.04, 1.05), lab(1250, 430, "«una espada", w(166, "espada", dt=-.1), 78), lab(1250, 550, "relativamente larga»", w(166, "relativamente", dt=-.1), 78, RED_)], key="paper", cam=C("wide", None), name="v_relativamente_larga")
X(L1(167), NOW, "museo20", [pj("arq20", 960, 1005, "museo20", 88, "muestra", 1.12, mouth="smile")], key="interior", cam=C("full", "push"), name="v_han_aparecido")
X(cut(168, "y se enterraron"), NOW, "smihel20@day", [pj("arq20", 700, 940, SM, 78, "halla", 1.02), pj("arq20b", 1240, 940, SM, 102, "dig", 1.0), cosa(espadas_suelo, 900, 900, SM, 1.0), cosa(espadas_suelo, 1010, 850, SM, 1.0)], cam=C("wide", "push"), top=[lab(960, 130, "Šmihel, Eslovenia", a0(168, 2.4), 74, box=True)], gags=[("sfx", L0(168) + 1.0, "chop:1", .35)], name="v_smihel")
X(L1(168), NOW, ("map", "med20"), over=[punto("med20", 14.15, 45.8, "Šmihel", a0(168, .2), 66), lab(960, 940, "enterradas hacia 175 a. C.", w(168, "setenta", dt=-.4), 70, box=True)], cam=C("full", "push", None, (.62, .3)), name="v_175")
X(L1(169), NOW, "delos20@day", [pj("arq20b", 960, 960, DE, 88, "muestra", 1.05, mouth="o"), cosa(espadas_suelo, 800, 880, DE, 1.0)], cam=C("wide", "push"), top=[lab(960, 130, "Delos, mar Egeo", w(169, "Delos", dt=-.1), 74, box=True)], gags=[snd(169, "isla", "splash:1.4", .3)], name="v_delos")
X(L1(170), NOW, "alfaro20@golden", [pj("arq20", 760, 950, AL, 80, "dig", 1.02), pj("inv20", 1240, 950, AL, 102, "read", 1.02), cosa(espadas_suelo, 960, 860, AL, 1.0)], cam=C("wide", "push"), top=[lab(960, 130, "Alfaro, La Rioja", w(170, "Alfaro", dt=-.1), 74, box=True)], name="v_alfaro")
X(L1(171), -170, ("map", "med20"), over=[ruta20("med20", [(-1.75, 42.18), (6, 44), (14.15, 45.6), (21, 41), (25.0, 37.6)], a0(171, .1), 1.7, kind="hispana", e=2.6), punto("med20", -1.75, 42.18, "Alfaro", a0(171, .0), 56), punto("med20", 14.15, 45.8, "Šmihel", a0(171, .5), 56, dy=64), punto("med20", 25.27, 37.4, "Delos", w(171, "Egeo", dt=-.1), 56, dy=60, dx=-70)], cam=C("wide", None), name="v_del_ebro_al_egeo")
X(L1(172), CTY, "parch", over=[esp(560, 460, 15, "falcata", a0(172, .05)), lab(960, 740, "la falcata", w(172, "falcata", dt=-.1), 104)], key="paper", cam=C("wide", "push"), top=[lab(960, 140, "un error muy repetido", w(172, "error", dt=-.1), 60, RED_, box=True)], gags=[snd(172, "falcata", "clash:.6", .5)], name="v_falcata")
CU(L1(173), CTY, K12("ibr", 0), "meseta20@golden", 86, "examina", .72, sh=None, wp="falcata", mouth="smile", name="v_es_preciosa")
X(L1(174), CTY, "parch", over=[esp(560, 460, 15, "falcata", -9), crossed(930, 470, 260, a0(174, .3))], key="paper", cam=C("wide", None), gags=[("sfx", L0(174) + .3, "poste:.5", .55)], name="v_no_encaja")
X(L1(175), CTY, "parch", over=[esp(430, 480, 15, "hispana", a0(175, 0)), lambda pen, t, D: pen.line([(330, 610), (330 + 1160 * ease_io(prog(t, .5, 1.0)), 610)], RED_, 9) if t > .5 else None, lab(960, 760, "recta", w(175, "recta", dt=-.1), 110, RED_)], key="paper", cam=C("wide", None), gags=[snd(175, "recta", "clash:.5", .5)], name="v_era_recta")
hostx(L1(176), "think", .92, 84, brow="raised", name="v_de_donde")
hostx(L1(177), "point", .84, 84, mouth="smile", bg="museo20", name="v_gran_sorpresa")
X(L1(178), -260, "llanura18@golden", [pj(K12("glc", 1), 960, 1035, "llanura18", 86, "proud", 1.14, sh=None, wp="gala")], cam=C("full", "push"), top=[lab(960, 130, "su abuela era gala", w(178, "abuela", dt=-.1), 78, box=True)], gags=[snd(178, "gala", "cornu:1.2", .45)], name="v_abuela_gala")
X(cut(179, "y en lugar"), -260, "meseta20@day", [pj(K12("glc", 2), 700, 1025, ME, 66, "offer", 1.10, sh=None, wp="gala", look=76), pj("herrero_c", 1240, 1025, ME, 112, "halla", 1.10, look=102)], cam=C("full", "push"), name="v_conocieron_galas")
X(L1(179), -260, "fragua20", [cosa(yunque20, 1020, 1045, "fragua20", 1.12), pj("herrero_c", 960, 1005, "fragua20", 88, "forja", 1.18, per=.8)], over=[chispas(1040, 760, [a0(179, 3.4), a0(179, 4.2)])], key="interior", cam=C("full", "push"), gags=[snd(179, "cambiaron", "poste:.5", .55)], name="v_las_cambiaron")
X(L1(180), -260, "parch", over=[esp(430, 460, 14, "gala", -9, out=w(180, "punta", dt=-.2)), esp(430, 460, 14, "hispana", w(180, "punta", dt=0)), ring(1270, 460, 130, 80, w(180, "punta", dt=.35)), lab(1000, 740, "una punta más útil", w(180, "útil", dt=-.2), 80, RED_)], key="paper", cam=C("wide", None), gags=[snd(180, "punta", "clash:.6", .5)], name="v_punta_mas_util")
X(cut(181, "unas"), -260, "parch", over=[vai(420, 560, 16, a0(181, .0), ats=(w(181, "reforzada", dt=-.1), 999, 999), kind="hispana"), lab(960, 260, "vaina reforzada con metal", w(181, "reforzada", dt=-.1), 72)], key="paper", cam=C("wide", None), gags=[snd(181, "metal", "clash:.5", .4)], name="v_la_vaina")
X(L1(181), -260, "parch", over=[vai(420, 560, 16, -9, ats=(-9, w(181, "anillas", dt=-.1), w(181, "tahalí", dt=-.1)), kind="hispana"), lab(1230, 210, "anillas", w(181, "anillas", dt=-.1), 78, RED_), lab(1230, 330, "y tahalí", w(181, "tahalí", dt=-.1), 78, RED_)], key="paper", cam=C("wide", None), gags=[snd(181, "anillas", "file:ting", .3)], name="v_anillas_tahali")
hostx(L1(182), "talk", .88, 84, name="v_la_cadena")
X(L1(183), -200, "parch", over=[esp(200, 340, 6, "gala", a0(183, .0)), lab(440, 470, "gala", a0(183, .1), 56), lab(870, 340, "→", a0(183, .4), 130), esp(1060, 340, 6, "hispana", w(183, "mejoraron", dt=0)), lab(1260, 470, "celtíbera", w(183, "mejoraron", dt=.1), 56)], key="paper", cam=C("wide", None), gags=[snd(183, "mejoraron", "file:pop", .35)], name="v_mejoraron")
X(L1(184), -200, "parch", over=[esp(200, 340, 6, "gala", -9), lab(440, 470, "gala", -9, 56), lab(870, 340, "→", -9, 130), esp(1060, 340, 6, "hispana", -9), lab(1260, 470, "celtíbera", -9, 56), lab(1260, 590, "↓", a0(184, .2), 120), esp(760, 760, 11, "hispana", w(184, "copiaron", dt=0)), lab(1120, 890, "romana", w(184, "copiaron", dt=.1), 66, RED_)], key="paper", cam=C("wide", None), gags=[snd(184, "copiaron", "file:pop", .35)], name="v_copiaron_la_mejora")
hostx(L1(185), "refuse", .92, 84, name="v_nadie_desde_cero")
X(L1(186), -200, "llanura18@sunset", [pj(K12("glc", 1), 420, 1030, "llanura18", 72, "examina", 1.10, sh=None, wp="gala"), pj(K12("ctb", 0), 960, 1035, "llanura18", 90, "examina", 1.10, sh=None, wp="hispana"), pj(K12("h200", 0), 1500, 1030, "llanura18", 108, "examina", 1.10, sh=None, wp="hispana")], cam=C("full", "push"), top=[lab(960, 130, "todos aprendieron del vecino", w(186, "aprendieron", dt=-.1), 62, box=True)], gags=[snd(186, "vecino", "file:ting", .3)], name="v_todos_aprendieron")

# ------------------------------------------------------------------ 187–195 lo que Roma no pudo copiar
X(L1(187), 980, "suda20", [tbl(960, 1035, 600, .95), fc("suda", 960, 1005, 590, 86, "write")], key="interior", cam=C("full", "push"), top=[carta(6, "Lo que Roma no pudo copiar", a0(187, .1), None)], gags=[("sfx", L0(187) + .2, "file:ting", .3)], name="o_ultima_frase")
X(L1(188), CNY, "parch", over=[esp(430, 330, 12, "hispana", -9), esp(430, 640, 12, "hispana", w(188, "copiaron", dt=-.1), gris=.25), lab(960, 830, "la forma, sí", w(188, "forma", dt=-.1), 84)], key="paper", cam=C("wide", None), gags=[snd(188, "forma", "file:pop", .35)], name="o_la_forma")
X(L1(189), CNY, "parch", over=[ico20("tierra", 560, 420, 220, a0(189, .05)), lab(560, 720, "el hierro", w(189, "hierro", dt=-.1), 74), ico20("martillo", 1360, 420, 220, w(189, "cuidado", dt=-.2)), lab(1360, 720, "el cuidado", w(189, "cuidado", dt=-.1), 74), crossed(560, 430, 210, w(189, "hierro", dt=.2)), crossed(1360, 430, 210, w(189, "fabricaba", dt=-.1))], key="paper", cam=C("wide", None), top=[src(*SUD("fragmento 96"), w(189, "fabricaba", dt=0))], gags=[snd(189, "hierro", "poste:.5", .5), snd(189, "fabricaba", "poste:.5", .5)], name="o_nunca_imitar")
hostx(L1(190), "think", .88, 84, name="o_imagina")
X(cut(191, "tenía el dinero"), -200, "camp18@golden", under=[mass("h200", 17, 5, "camp18", 120, 1800, 700, 960, 90, "idle", k=1.15)], cam=C("wide", "push"), gags=[("sfx", L0(191) + .3, "march:2", .45)], name="o_ejercito_poderoso")
X(L1(191), -200, "parch", over=[esp(270, 440, 6, "hispana", -9), lab(470, 720, "el diseño", -9, 64), ico20("bolsa", 960, 440, 200, w(191, "dinero", dt=-.2)), lab(960, 720, "el dinero", w(191, "dinero", dt=-.1), 64), ico20("martillo", 1470, 440, 190, w(191, "artesanos", dt=-.2)), lab(1470, 720, "los artesanos", w(191, "artesanos", dt=-.1), 64)], key="paper", cam=C("wide", None), gags=[snd(191, "dinero", "monedas:.8", .4), snd(191, "artesanos", "file:pop", .35)], name="o_diseno_dinero")
CU(L1(192), CNY, "escipion_j", "taller20", 86, "examina", .78, key="interior", brow="worried", over=[lab(960, 130, "faltaba algo", w(192, "faltaba", dt=-.1), 78, RED_, box=True)], name="o_le_faltaba_algo")
X(cut(193, "la paciencia"), CNY, "forjas20@overcast", [pj(K12("vig", 0), 960, 1040, FO, 88, "apunta20", 1.44, brow="raised")], under=[mass("arn", 12, 1, FO, 440, 1480, 780, 790, 90, "idle", k=1.25)], cam=C("full", "push"), name="o_no_en_una_lista")
X(L1(193), CTY, "fragua20", [cosa(yunque20, 1010, 1045, "fragua20", 1.10), pj("herrero_c", 700, 1005, "fragua20", 70, "muestra", 1.14, look=78, mouth="talk"), pj("aprendiz_c", 1180, 1005, "fragua20", 106, "forja", 1.10, look=100)], key="interior", cam=C("full", "push"), top=[lab(960, 130, "paciencia y oficio", w(193, "paciencia", dt=-.1), 74, box=True)], gags=[snd(193, "oficio", "poste:.5", .5), snd(193, "generaciones", "poste:.5", .5), snd(193, "herreros", "poste:.5", .5)], name="o_generaciones")
X(L1(194), CNY, "taller20", [cosa(armero20, 1080, 1035, TA, 1.05), pj(K12("arn", 1), 560, 1020, TA, 74, "muestra", 1.10)], key="interior", cam=C("full", "push"), name="o_una_tarde")
CU(L1(195), CTY, "herrero_c", "fragua20", 88, "refuse", .90, key="interior", gags=[("sfx", L0(195) + .2, "poste:.5", .6)], name="o_el_oficio_no")

# ------------------------------------------------------------------ 196–208 una espada que pide sitio
X(L1(196), -200, "llanura18@morning", marching("h200", "llanura18", _hz("llanura18"), 4, 3, 620, 1040, 720, 1200, 0, hmul=.95), cam=C("wide", "push"), top=[carta(7, "Una espada que pide sitio", a0(196, .1), None)], gags=[("sfx", L0(196), "march:2.4", .5)], name="e_roma_cambio")
X(cut(197, "se cubría"), -200, "llanura18@day", [pj(K12("h200", i), x, 1030, "llanura18", p_, "jabalina", 1.10, wp=None, brow="angry") for i, x, p_ in ((0, 460, 78), (1, 960, 88), (2, 1460, 98))], cam=C("full", "handheld"), gags=[snd(197, "lanzaba", "arrows:1", .5)], name="e_jabalina")
X(cut(197, "y entraba"), -200, "llanura18@day", [pj(K12("h200", 1), 960, 1040, "llanura18", 88, "rguard", 1.18)], cam=C("full", "push"), top=[lab(1500, 560, "más de 1 m", w(197, "metro", dt=-.3), 64, RED_, box=True)], name="e_escudo")
X(L1(197), -197, "mace20@overcast", lucha(MC, w(197, "mandaba", dt=-.2), 0, a="h200", b="mac20", wa="hispana", wb="hasta", xs=(520, 1400), g=(1015, 1015), aa="estoca", step=.35), under=[mass("h200", 11, 1, MC, 160, 1760, 760, 770, 90, "rstab", k=.95)], cam=C("full", "handheld"), gags=[snd(197, "espada", "swords:1.4", .55)], name="e_la_espada_mandaba")
X(cut(198, "excelente"), -200, "camp18@day", [pj("veterano", 960, 1040, "camp18", 82, "proud", 1.44)], over=[ring(820, 760, 105, 165, w(198, "muslo", dt=-.1))], cam=C("full", "push"), top=[lab(1330, 200, "en el muslo derecho", w(198, "muslo", dt=-.1), 62, box=True)], gags=[snd(198, "muslo", "file:ting", .3)], name="e_muslo_derecho")
X(L1(198), -200, "parch", over=[esp(430, 480, 16, "hispana", -9), ring(1370, 480, 130, 86, w(198, "punta", dt=-.1), (40, 90, 130)), lab(1370, 300, "excelente de punta", w(198, "excelente", dt=-.05), 60, (40, 90, 130)), lab(820, 680, "golpe fuerte por los dos filos", w(198, "fuerte", dt=-.1), 66, RED_)], key="paper", cam=C("wide", None), top=[src(*POL("6, 23"), w(198, "filos", dt=-.2))], gags=[snd(198, "fuerte", "clash:.6", .5)], name="e_punta_y_filos")
X(cut(199, "Polibio"), -202, "zama20@day", [pj("escipion_z", 700, 1035, ZA, 72, "point", 1.0, mouth="shout", brow="angry", look=80, sh=None), pj("anibal_c", 1240, 1035, ZA, 108, "guard", 1.0, brow="angry", look=100)], under=[mass("h200", 7, 2, ZA, 100, 820, 680, 760, 84, "rguard", k=.92), mass("lib", 7, 2, ZA, 1100, 1820, 680, 760, 96, "rguard", k=.92)], cam=C("full", "push"), top=[bt(["Zama, 202 a. C."], a0(199, .3), 70, 110)], gags=[("sfx", L0(199) + .2, "drums:2.4", .5)], name="e_zama")
X(L1(199), -202, "zama20@golden", lucha(ZA, w(199, "fuerza", dt=0), 1, a="h200", b="lib", wa="hispana", wb="xifos", xs=(500, 1420), g=(1015, 1015), step=.7), under=[mass("h200", 11, 1, ZA, 160, 1760, 740, 750, 90, "rstab", k=.95)], over=[polvo([(500, 1010, 140), (1400, 1010, 140)])], cam=C("full", "handheld"), top=[src(*POL("15, 15"), w(199, "victoria", dt=-.2))], gags=[snd(199, "fuerza", "swords:2", .55)], name="e_fuerza_de_la_espada")
hostx(L1(200), "point", .90, 84, over=[lab(960, 140, "sitio", w(200, "sitio", dt=-.1), 100, RED_, box=True)], name="e_sitio")
X(cut(201, "para manejar"), -200, "campo20@day", [pj("legionario", 960, 1035, CP, 88, "rguard", 1.36)], over=[cota(560, 1360, 330, "casi 2 metros", w(201, "dos", dt=-.1), 84)], cam=C("full", None), gags=[snd(201, "dos", "file:pop", .35)], name="e_dos_metros")
X(L1(201), -200, "campo20@day", [pj("legionario", 520, 1035, CP, 80, "slash", 1.32), pj(K12("h200", 1), 1400, 1035, CP, 98, "slash", 1.32, wp="hispana")], cam=C("full", "push"), gags=[snd(201, "espada", "swords:1", .45)], name="e_manejar_bien")
X(L1(202), NOW, "parch", over=[lambda pen, t, D: [(pen.ellipse(x + 190, y, 34, 34, fill=c, outline=OUT, w=5), pen.poly([(x + 160, y + 32), (x + 220, y + 32), (x + 220, y + 46), (x + 160, y + 46)], fill=(150, 108, 70), outline=OUT, w=4)) for c, y, xs in (((206, 120, 90), 360, [500 + i * 84 for i in range(8)]), ((176, 52, 44), 640, [190 + i * 330 for i in range(5)])) for x in xs], lab(960, 240, "en el cine", a0(202, .1), 64), lab(960, 780, "según Quesada", a0(202, .5), 64, RED_)], key="paper", cam=C("wide", None), name="e_mas_que_peliculas")
X(L1(203), -57, "llanura18@overcast", [pj("cesar_g", 960, 1040, "llanura18", 88, "shout", 1.14, brow="angry", mouth="shout")], under=[mass("leg54", 14, 2, "llanura18", 160, 1760, 740, 820, 90, "rguard", k=.98)], cam=C("full", "handheld"), tags=[("Julio César", "batalla del Sambre, 57 a. C.", wt(203, "Julio") - .1)], gags=[snd(203, "ordenar", "tuba:1.2", .5), snd(203, "batalla", "swords:1.6", .4)], name="e_cesar_ordena")
X(L1(204), -57, "llanura18@overcast", [pj(K12("leg54", i), x, 1035, "llanura18", 86 + i, "rguard", 1.22, brow="fear") for i, x in enumerate((420, 640, 860, 1080, 1300, 1520))], under=[mass("leg54", 16, 1, "llanura18", 160, 1760, 890, 900, 90, "rguard", k=1.1)], cam=C("full", "push"), top=[src("César, «Guerra de las Galias»", "2, 25", w(204, "gladius", dt=-.2))], gags=[("sfx", L0(204) + .2, "clash:1.4", .5)], name="e_tan_juntos")
X(L1(205), CAN, "parch", over=[esp(570, 470, 11, "hispana", a0(205, .05), gris=.3), lambda pen, t, D: [pen.poly([(960 + s * lerp(900, 600, ease_io(prog(t, lo(w(205, "espacio")) - .6, lo(w(205, "espacio")))) ) - 40, 240), (960 + s * lerp(900, 600, ease_io(prog(t, lo(w(205, "espacio")) - .6, lo(w(205, "espacio"))))) + 40, 240), (960 + s * lerp(900, 600, ease_io(prog(t, lo(w(205, "espacio")) - .6, lo(w(205, "espacio"))))) + 40, 720), (960 + s * lerp(900, 600, ease_io(prog(t, lo(w(205, "espacio")) - .6, lo(w(205, "espacio"))))) - 40, 720)], fill=(130, 96, 76), outline=OUT, w=6) for s in (-1, 1)], lab(960, 850, "sin espacio, no sirve", w(205, "sirve", dt=-.3), 80, RED_)], key="paper", cam=C("wide", None), gags=[snd(205, "espacio", "poste:.6", .5)], name="e_vieja_leccion")
X(L1(206), -201, "zama20@sunset", [pj("cartagines", 1200, 1030, ZA, 108, "kneel", 1.10, brow="sad", look=100), pj("escipion_z", 740, 1035, ZA, 74, "proud", .96, look=82, sh=None)], under=[mass("h200", 10, 1, ZA, 160, 1760, 740, 750, 90, "idle", k=.95)], cam=C("full", "push"), top=[lab(960, 130, "Cartago, 201 a. C.", w(206, "Cartago", dt=-.1), 70, box=True)], gags=[snd(206, "Cartago", "drums:1", .55)], name="e_cayo_cartago")
X(L1(207), -168, "mace20@sunset", [pj(K12("mac20", 0), 620, 1030, MC, 78, "kneel", 1.08, brow="sad", wp=None, sh=None), pj(K12("mac20", 2), 1300, 1030, MC, 102, "kneel", 1.08, brow="sad", wp=None, sh=None), cosa(monton20, 960, 1020, MC, 1.0, kinds=("xifos", "xifos", "gala", "xifos", "xifos"))], under=[mass("h200", 10, 1, MC, 160, 1760, 740, 750, 90, "idle", k=.95)], cam=C("full", "push"), top=[lab(960, 130, "Macedonia, 168 a. C.", w(207, "Macedonia", dt=-.1), 70, box=True)], gags=[snd(207, "Macedonia", "drums:1", .55)], name="e_cayo_macedonia")
X(L1(208), -153, ("map", "med20"), over=[ruta20("med20", [(12.5, 41.9), (6, 42.6), (-2.4, 41.6)], w(208, "volvió", dt=-.2), 1.3, kind="hispana", e=2.8), ring(*mp("med20", -2.4, 41.5), 120, 80, w(208, "nacido", dt=-.2))], cam=C("wide", "push", None, (.35, .4)), gags=[snd(208, "volvió", "wind:2", .45)], name="e_volvio")

# ------------------------------------------------------------------ 209–227 espadas hermanas
X(L1(209), -150, "meseta20@storm", [pj(K12("ctp", 1), 620, 1030, ME, 78, "look_far", 1.05, brow="worried"), pj(K12("ctm", 1), 960, 1035, ME, 90, "mourn", 1.02), pj(K12("ctp", 3), 1300, 1030, ME, 102, "look_far", 1.05, brow="worried")], cam=C("full", "push"), top=[carta(8, "Espadas hermanas", a0(209, .1), None)], gags=[("sfx", L0(209) + .2, "file:ting", .3), ("sfx", L0(209), "wind:3", .45)], name="n_parte_amarga")
X(L1(210), -150, "meseta20@overcast", marching("h133", ME, _hz(ME), 4, 4, 580, 1040, 720, 1200, 0, hmul=.88), over=[niebla(8, (460, 700), 90)], cam=C("wide", "push"), gags=[("sfx", L0(210), "march:4", .55)], name="n_suben_a_la_meseta")
X(L1(211), -150, "meseta20@overcast", [pj(K12("ctb", 0), 960, 1035, ME, 88, "guard", 1.14, brow="angry"), pj(K12("ctm", 0), 520, 1000, ME, 74, "recula", 1.0, brow="fear"), pj(K12("ctp", 2), 1420, 1000, ME, 106, "protege", 1.02)], cam=C("full", "push"), name="n_los_mismos_pueblos")
X(L1(212), -150, "meseta20@storm", lucha(ME, a0(212, 1.2), 0, a="h133", b="ctb", wa="hispana", wb="hispana", step=.7), under=[mass("h133", 7, 2, ME, 100, 860, 680, 760, 84, "rstab", k=.9), mass("ctb", 7, 2, ME, 1060, 1820, 680, 760, 96, "slash", k=.9)], over=[polvo([(500, 1010, 140), (1400, 1010, 140)])], cam=C("full", "handheld"), gags=[("sfx", L0(212), "swords:3", .6)], name="n_frente_a_frente")
CU(L1(213), -150, K12("ctb", 2), "meseta20@golden", 86, "limpia", .76, sh=None, wp="hispana", name="n_no_una_herramienta")
CU(L1(214), -150, K12("ctb", 1), "meseta20@golden", 88, "guarda20", .84, sh=None, wp="hispana", name="n_parte_de_quien")
X(L1(215), -142, "meseta20@day", [pj("occio", 700, 1030, ME, 58, "rstab", 1.14, wp="hispana", brow="angry", look=74), pj("noble", 1220, 1030, ME, 122, "slash", 1.14, wp="hispana", brow="angry", look=106)], under=[mass("h133", 7, 2, ME, 60, 760, 660, 730, 80, "cheer", k=.9), mass("ctb", 7, 2, ME, 1160, 1860, 660, 730, 100, "shout", k=.9)], cam=C("full", "handheld"), tags=[("Quinto Occio", "contra un noble celtíbero, hacia 142 a. C.", wt(215, "Quinto") - .1)], gags=[snd(215, "duelo", "swords:2", .55, dt=-.5), snd(215, "ejércitos", "crowd:1.6", .4)], name="n_duelo_de_occio")
X(L1(216), -142, "meseta20@golden", [pj("noble_v", 1200, 1030, ME, 106, "rinde", 1.14, manto=(48, 42, 46), look=100), pj("occio", 720, 1030, ME, 74, "manos", 1.12, wp=None, sh=None, look=82)], under=[mass("h133", 6, 1, ME, 100, 700, 680, 690, 82, "idle", k=.9), mass("ctb", 6, 1, ME, 1220, 1820, 680, 690, 98, "idle", k=.9)], cam=C("full", "push"), top=[src("Valerio Máximo", "3, 2, 21", w(216, "manto", dt=-.2))], gags=[snd(216, "espada", "clash:.5", .4)], name="n_espada_y_manto")
X(L1(217), -142, "meseta20@golden", [pj("occio_m", 960, 1035, ME, 88, "examina", 1.16, wp="hispana", sh=None, brow="raised")], cam=C("full", "push"), name="n_regalo_mas_grande")
X(cut(218, "aunque"), -140, "meseta20@overcast", [pj("tribuno", 520, 1030, ME, 70, "exige", 1.10, brow="angry", look=78), pj(K12("ctb", 1), 1040, 1035, ME, 94, "guarda20", 1.12, sh=None, wp="hispana"), pj(K12("ctb", 2), 1460, 1010, ME, 106, "guarda20", 1.08, sh=None, wp="hispana")], cam=C("full", "push"), gags=[snd(218, "negaban", "drums:1", .5)], name="n_se_negaban")
X(L1(218), -140, "meseta20@storm", under=[mass("ctb", 15, 3, ME, 140, 1780, 660, 820, 90, "slash", k=.92)], cam=C("wide", "handheld"), gags=[snd(218, "guerra", "crowd:1.6", .5, dt=-.5), snd(218, "guerra", "thunder:2", .4)], name="n_seguir_la_guerra")
CU(L1(219), -140, "noble", "meseta20@bluehour", 88, "guarda20", .86, wp="hispana", sh=None, over=[lab(960, 140, "pedirles el nombre", w(219, "nombre", dt=-.2), 74, box=True)], gags=[snd(219, "nombre", "drums:1.6", .55)], name="n_pedirles_el_nombre")
X(L1(220), G133, "numancia20@sunset", over=[humo(y=(200, 420), a=110), incendio([(760, 350, 70), (1180, 350, 80)]), bandada_g(6)], cam=C("wide", "push"), top=[bt(["Numancia", "133 a. C."], w(220, "ciento", dt=0), 84, 880)], gags=[("sfx", L0(220) + .3, "fire:4", .5), snd(220, "Numancia", "drums:2", .55)], name="n_numancia")
X(L1(221), G133, "numancia20@golden", [pj("emiliano", 960, 1035, NU, 86, "proud", 1.10)], under=[mass("r133", 12, 1, NU, 160, 1760, 780, 790, 90, "idle", k=.95)], cam=C("full", "push"), tags=[("Escipión Emiliano", "nieto adoptivo de Escipión el Africano", wt(221, "Escipión") - .1)], name="n_otro_escipion")
X(L1(222), CNY, "forjas20@golden", [pj("escipion_j", 960, 1040, FO, 88, "examina", 1.44)], cam=C("full", "push"), top=[lab(960, 130, "el abuelo aprendió", w(222, "aprendió", dt=-.1), 70, box=True)], name="n_el_abuelo")
X(L1(223), G133, "numancia20@overcast", [pj("emiliano", 960, 1035, NU, 88, "point", .98, brow="angry")], over=[humo(y=(200, 420), a=90)], cam=C("full", "push", "low"), top=[lab(960, 130, "el nieto venció", w(223, "venció", dt=-.1), 70, RED_, box=True)], gags=[snd(223, "venció", "drums:1", .5)], name="n_el_nieto")
hostx(L1(224), "point", .90, 84, mouth="smirk", name="n_ironia")
X(L1(225), G133, "numancia20@day", [pj("emiliano", 420, 1025, NU, 72, "point", 1.06, look=78), pj(K12("r133", 0), 860, 1035, NU, 88, "eat", 1.08, wp=None), pj(K12("r133", 2), 1240, 1035, NU, 98, "frio", 1.08, wp=None, sh=None), pj(K12("r133", 4), 1600, 1010, NU, 106, "eat", 1.04, wp=None, sh=None)], cam=C("full", "push"), top=[lab(960, 130, "ropa y comida de celtíbero", w(225, "vestirse", dt=-.1), 58, box=True)], name="n_vestirse_y_comer")
CU(L1(226), G133, K12("r133", 1), "numancia20@day", 86, "examina", .74, sh=None, wp="hispana", name="n_ya_la_espada")
CU(L1(227), G133, K12("r133", 2), "numancia20@day", 88, "shrug", .74, sh=None, wp=None, brow="raised", over=[lab(960, 140, "y ahora, la capa", w(227, "ropa", dt=-.2), 66, box=True)], gags=[snd(227, "ropa", "file:ting", .3)], name="n_ahora_su_ropa")

# ------------------------------------------------------------------ 228–250 el nombre
hostx(L1(228), "talk", .86, 84, brow="raised", name="f_entonces_por_que")
X(L1(229), CAN, "cannas20@storm", [pj(K12("x225", 1), 960, 1035, CA, 88, "hurt", 1.14, brow="fear", sh=None)], top=[lab(960, 130, "1 · la había sufrido", w(229, "sufrido", dt=-.2), 72, box=True)], cam=C("full", "push"), gags=[snd(229, "sufrido", "drums:1", .5)], name="f_la_habia_sufrido")
X(L1(230), CNY, "campo20@golden", [pj("legionario", 640, 1035, CP, 76, "slash", 1.36, sh=None), pj(K12("h200", 1), 1300, 1035, CP, 102, "estoca", 1.36, wp="hispana", sh=None, per=1.2)], top=[lab(960, 130, "2 · cortaba y clavaba", w(230, "cortaba", dt=-.1), 72, box=True)], cam=C("full", "push"), gags=[snd(230, "cortaba", "swords:.8", .5), snd(230, "clavaba", "clash:.6", .5)], name="f_cortaba_y_clavaba")
X(L1(231), CNY, "taller20", [cosa(yunque20, 560, 1045, TA, 1.05), pj(K12("arn", 0), 500, 1005, TA, 78, "forja", 1.10), cosa(yunque20, 1420, 1045, TA, 1.05), pj(K12("arn", 3), 1360, 1005, TA, 100, "forja", 1.10), pj("maestro_a", 960, 960, TA, 90, "examina", 1.05, wp="hispana")], top=[lab(960, 110, "3 · una ciudad de manos expertas", w(231, "manos", dt=-.3), 60, box=True)], over=[chispas(580, 780, [a0(231, .6), a0(231, 1.6), a0(231, 2.6)]), chispas(1440, 780, [a0(231, 1.1), a0(231, 2.1)])], key="interior", cam=C("wide", "push"), gags=[("sfx", L0(231) + z, "poste:.5", .45) for z in (.6, 1.1, 1.6, 2.1, 2.6)], name="f_ciudad_de_manos")
X(cut(232, "eran"), -200, "foro19@golden", [pj("embajador", 960, 1040, "foro19", 88, "think", 1.42)], under=[mass("sen", 9, 1, "foro19", 260, 1660, 850, 860, 90, "idle", k=.98)], cam=C("full", "push"), top=[lab(960, 130, "4 · una virtud incómoda", w(232, "virtud", dt=-.1), 66, box=True)], name="f_virtud_incomoda")
two(L1(232), -200, "camp18@golden", ("legionario", "salute", dict(sh=None, wp=None)), (K12("aux20", 1), "proud", dict(sh=None, wp="hispana")), name="f_reconocer")
hostx(L1(233), "talk", .84, 84, mouth="smile", bg="museo20", name="f_un_detalle")
X(L1(234), -100, "parch", over=[esp(430, 400, 14, "hispana", -9), papel(960, 740, ["nombre: ¿?"], a0(234, .05), 360, -.02, size=62)], key="paper", cam=C("wide", None), gags=[("sfx", L0(234) + .1, "file:pop", .3)], name="f_cambiarle_nombre")
X(L1(235), -100, "parch", over=[esp(430, 400, 14, "hispana", -9), lab(960, 700, "espada romana", w(235, "espada", dt=-.1), 110), lab(960, 850, "(¿y el origen?)", w(235, "borrar", dt=-.1), 62, RED_)], key="paper", cam=C("wide", None), name="f_espada_romana")
X(L1(236), -100, "parch", over=[esp(430, 400, 14, "hispana", -9), lab(960, 700, "espada romana", -9, 110), crossed(960, 700, 220, a0(236, .15))], key="paper", cam=C("wide", None), gags=[("sfx", L0(236) + .15, "poste:.6", .6)], name="f_no_lo_hicieron")
X(L1(237), -100, "parch", over=[esp(430, 380, 14, "hispana", -9), lambda pen, t, D: pen.text((960, 680), "GLADIVS HISPANIENSIS"[:max(1, int(20 * prog(t, lo(w(237, "gladius")) - .1, lo(w(237, "gladius")) + 1.2)))], F("BOOKOSB.TTF", 92), fill=RED_, stroke=6, stroke_fill=(250, 240, 214)) if t > lo(w(237, "gladius")) - .1 else None, lab(960, 850, "la espada hispana", w(237, "espada", dt=-.1), 78)], key="paper", cam=C("wide", "push"), gags=[snd(237, "gladius", "drums:2", .6)], name="f_gladius_hispaniensis")
hostx(L1(238), "tale", .86, 84, mouth="smirk", name="f_en_sus_leyendas")
X(cut(239, "cuenta"), -80, "scrib", [tbl(960, 1035, 600, .95), fc("cuadrigario", 960, 1005, 590, 86, "write")], cam=C("full", "push"), key="interior", tags=[("Claudio Cuadrigario", "historiador romano, hacia 80 a. C.", wt(239, "Claudio") - .1)], name="f_cuadrigario")
X(L1(239), -361, "anio20@golden", [pj("manlio", 700, 1040, AN, 62, "rguard", 1.05, look=74, brow="angry"), pj("galo_g", 1200, 1030, AN, 116, "guard", .94, look=104, brow="angry", mouth="shout")], cam=C("full", "push"), tags=[("Manlio Torcuato", "duelo sobre el río Anio, según la leyenda", wt(239, "Manlio") - .1)], gags=[snd(239, "gigantesco", "drums:2", .55)], name="f_manlio_y_el_gigante")
hostx(L1(240), "think", .92, 84, brow="raised", name="f_que_espada")
X(L1(241), -80, "parch", over=[esp(430, 460, 15, "hispana", a0(241, 0)), lab(960, 750, "¡la hispana!", a0(241, .1), 120, RED_)], key="paper", cam=C("wide", "push"), gags=[("sfx", L0(241) + .1, "clash:.7", .55)], name="f_la_hispana")
hostx(L1(242), "shrug", .94, 84, mouth="smirk", name="f_un_problema")
X(L1(243), NOW, "parch", over=[timeline(560, -380, -190, [(-361, "el duelo de Manlio", a0(243, .3), True), (-218, "guerra contra Aníbal", w(243, "guerra", dt=-.2), False)], a0(243, .1), w(243, "guerra")), lab(960, 850, "más de un siglo antes", w(243, "siglo", dt=-.1), 74, RED_)], key="paper", cam=C("wide", None), name="f_un_siglo_antes")
X(L1(244), -361, "anio20@sunset", [pj("manlio_t", 960, 1040, AN, 88, "alza20", 1.02)], under=[mass("x225", 6, 1, AN, 720, 1200, 700, 705, 90, "cheer", k=.9)], cam=C("full", "push", "low"), top=[esp(520, 965, 13, "hispana", w(244, "espada", dt=-.3))], gags=[snd(244, "héroe", "crowd:1.6", .45), snd(244, "espada", "clash:.6", .4)], name="f_heroe_con_espada_enemiga")
X(L1(245), G133, "numancia20@bluehour", [pj(K12("ctp", 1), 560, 1030, NU, 78, "mourn", 1.05), pj(K12("ctm", 1), 960, 1035, NU, 90, "mourn", 1.0), pj(K12("ctp", 3), 1360, 1030, NU, 102, "mourn", 1.05)], over=[incendio([(760, 350, 70), (1180, 350, 80)]), humo(y=(200, 420), a=90)], cam=C("full", "push"), gags=[("sfx", L0(245), "fire:4", .4), ("sfx", L0(245) + .3, "wind:3", .4)], name="f_lo_perdieron")
X(cut(246, "de batalla"), -190, "llanura18@golden", marching("h200", "llanura18", _hz("llanura18"), 3, 4, 620, 1050, 780, 1140, 2, hmul=.98), cam=C("full", "push"), gags=[("sfx", L0(246), "march:3", .5)], name="f_en_la_cintura")
X(L1(246), -168, ("map", "med20"), over=[ruta20("med20", [(-2.4, 41.6), (3, 43.3), (12.3, 42)], w(246, "batalla", dt=-.1), .7, kind="hispana", e=2.6), ruta20("med20", [(12.5, 41.9), (21.5, 40.6), (25.2, 37.6)], w(246, "batalla", 2, dt=0), .9, kind="hispana", e=2.6), ruta20("med20", [(12.5, 41.9), (11.5, 38), (9.6, 36.2)], w(246, "todo", dt=-.1), .8, kind="hispana", e=2.6), ruta20("med20", [(12.5, 41.9), (4, 39.6), (-4.8, 37.4)], w(246, "Mediterráneo", dt=-.3), .8, kind="hispana", e=2.6)], cam=C("wide", None), name="f_por_todo_el_mar")
hostx(L1(247), "point", .86, 84, mouth="smile", name="f_dime_una_cosa")
X(cut(248, "o el que"), G133, "numancia20@golden", [pj("emiliano", 960, 1035, NU, 88, "proud", 1.12)], cam=C("full", "push"), top=[lab(960, 130, "¿el que conquistó la tierra?", w(248, "conquistó", dt=-.2), 64, box=True)], name="f_quien_conquisto")
X(L1(248), CTY, "meseta20@sunset", [pj("noble", 960, 1035, ME, 88, "alza20", 1.0, sh=None)], cam=C("full", "push", "low"), top=[lab(960, 130, "¿o el que dejó su nombre?", w(248, "nombre", dt=-.2), 64, RED_, box=True)], gags=[snd(248, "nombre", "drums:2", .5)], name="f_quien_dejo_su_nombre")
hostx(L1(249), "wave", .86, 84, mouth="smile", name="f_comentarios")
hostx(L1(250), "salute", .84, 84, mouth="smile", name="f_proxima")
X(TOTAL_VO + 1.6, CTY, "meseta20@sunset", [cosa(caballo20, 560, 960, ME, .88, psi=72)], cam=C("wide", "pull"), top=[bt(["HISPANIA COTIDIANA"], -9, 92, 960)], gags=[("sfx", L1(250) + .1, "drums:2", .4)], name="f_fin")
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
    sheet.save(os.path.join(HERE, "qc", f"ep20_{part}.jpg"), quality=86)


def mux():
    import audio20
    lst = os.path.join(BUILD, "segs_all.txt")
    with open(lst, "w") as f:
        for s in SC: f.write(f"file '{s['id']}.mp4'\n")
    wav = os.path.join(BUILD, "mix_all.wav"); audio20.build(wav, SC, TOTAL)
    out = os.path.join(EP, "11_EXPORT", "EP020_espada_hispana_v01.mp4"); tmp = out + ".tmp.mp4"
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
