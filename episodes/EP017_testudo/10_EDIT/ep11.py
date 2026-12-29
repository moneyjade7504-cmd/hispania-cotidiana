# -*- coding: utf-8 -*-
"""EP011 «La pica» — shot table, QC stills, render and mux (v5 system: 1525 wardrobe + armour (ren), warhorses and
riders (horse), gunpowder acts (actions3: arquebus cycle, pikes, sappers, cannon), Pavía/Mirabello/Madrid/Bidasoa plates
(world25), real-geography maps (geomap), chapter cards and name tags).
    python ep11.py list
    python ep11.py stills P0 | all            -> qc/ep9_<part>.jpg (3 frames per shot)
    python ep11.py render [--jobs N] [--part P0] [--force]
    python ep11.py mux                        -> 11_EXPORT/EP011_la_pica_v01.mp4
"""
import os, sys, json, math, random, subprocess
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image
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


WARM, DUST, WDUST, PAP, HALL, CAND = ("warm", None), ("day", "dust"), ("warm", "dust"), ("paper", None), ("hall", None), ("candle", None)
NOW = 2026

# =================================================================== 1–25  La Bicoca, 27-4-1522 / qué es una pica
S_(cut(1, "En un parque"), 1522, "bicoca@dawn", cam=C("extreme_wide", f=(0.4, 0.6)), kinds=("suizo22",), under=blk(-260, 960, 7, 4, 250, "suizo22", march=True), stamps=[(["27 de abril de 1522"], wt(1, "27"), 960, 150, 64)], look=WDUST, gags=[("sfx", 0.1, "synth:steps:5.0", 0.35)], name="h_bicoca")
S_(cut(1, "junto a una casa"), 1522, ("map", "italia11"), cam=C("medium", f=(0.42, 0.28)), top=[pls(686, 154, w(1, "Milán", dt=-0.4))], look=PAP, name="h_milan")
S_(cut(1, "miles de piqueros"), 1522, "bicoca@morning", cam=C("full", "push", None, (0.75, 0.56)), stamps=[(["La Bicoca"], wt(1, "La Bicoca"), 960, 150, 60)], name="h_villa")
S_(L1(1), 1522, "bicoca@morning", cam=C("wide", "handheld", "low"), kinds=("suizo22",), under=blk(-330, 930, 8, 4, 330, "suizo22", march=True), look=DUST, gags=[("sfx", wt(1, "miles"), "synth:steps:4.0", 0.4)], name="h_bloque")
S_(L1(2), 1522, "bicoca@morning", G("suizo22", 5, 420, 270, 1010, 470, 1, "alto", 40), cam=C("full", "push", "low", (0.5, 0.45)), stamps=[(["los suizos"], wt(2, "los suizos"), 960, 150, 56)], name="h_suizos")
S_(cut(3, "los ejércitos"), 1522, "bicoca@morning", G("suizo22", 5, 180, 150, 1000, 420, 1, "calar", 50, at=w(3, "picas bajadas", dt=-0.5), path=[(0, 0, 0), (6, 420, 0)]), cam=C("wide", "handheld"), look=DUST, name="h_calar")
S_(L1(3), 1522, "bicoca@overcast", G("suizo22", 4, -240, 130, 1000, 400, 1, "guardia", 56, path=[(0, 0, 0), (4, 900, 0)]) + G("lansquenete22", 4, 900, 190, 1000, 400, 1, "go", 60, route=[(900, 1000), (2600, 1000)], run=True, post=nopost), cam=C("wide", "handheld"), look=DUST, name="h_rompen")
S_(L1(4), 1522, "bicoca@morning", swiss(5, 60, 100, act="alto", path=[(0, 0, 0), (3, 150, 0)]), cam=C("wide", "pan_r", None, (0.56, 0.6)), over=[call(1180, 880, 1330, 720, "terraplén", w(4, "terraplén"), 50)], name="h_terraplen")
S_(L1(5), 1522, "bicoca@morning", ranks(), cam=C("medium", "push", None, (0.68, 0.65)), over=[lab(1212 + i * 92, 500, str(i + 1), w(5, "filas de cuatro", dt=i * 0.28), 56, HOT) for i in range(4)], name="h_filas")
_v = [w(6, "Las descargas", dt=0.05), w(6, "caen"), w(6, "tras"), w(6, "sobre")]
S_(L1(6), 1522, "bicoca@morning", ranks([[v] for v in _v]) + swiss(6, 60, 130, at=-2, path=[(0, 0, 0), (4, 190, 0)], hit_at={"each": [None, Ab(_v[0] + 0.15), None, Ab(_v[1] + 0.15), Ab(_v[2] + 0.15), Ab(_v[3] + 0.15)]}), cam=C("wide", "handheld", None, (0.5, 0.62)), over=[puffs(_v, 1150, 620), bfx(3, 5)], look=DUST, gags=gun(*_v) + [("shake", float(_v[0]), 0.3, 8), ("shake", float(_v[2]), 0.3, 8)], name="h_descargas")
S_(cut(7, "un muro"), 1522, "bicoca@morning", ranks([[w(7, "consiguen")], [], [w(7, "encuentran")], []]) + swiss(3, 560, 100, start=70, at=-2, path=[(0, 0, 0), (1.4, 300, -10), (2.6, 470, RAMP - 996)], hit_at={"each": [w(7, "encuentran", dt=0.1), None, None]}), cam=C("full", "handheld", None, (0.58, 0.66)), over=[puffs([w(7, "consiguen")], 1150, 620)], look=DUST, gags=gun(wt(7, "consiguen"), wt(7, "encuentran")), name="h_arriba")
S_(L1(7), 1522, "bicoca@morning", [A(K(k_, 80 + i), 1300 + i * 105, 1000 + (i % 2) * 24, 450, -1, "guardia", seed=i) for i, k_ in enumerate(("piquero22", "lansquenete22") * 3)] + G("suizo22", 2, 170, 150, 1010, 430, 1, "hit", 90, at={"each": [1.4, 2.2]}), cam=C("wide", "push", "low"), look=DUST, stamps=[(["un muro de picas"], wt(7, "un muro"), 960, 150, 56)], name="h_muro")
S_(L1(8), 1522, "bicoca@overcast", G("suizo22", 2, 420, 200, 1000, 380, 1, "mourn", 95, post=nopost), cam=C("wide", "pull", "high"), under=fallen(9, 3, 100, 800), over=smoke_field(4, 760, 5, 70), stamps=[(["más de 3.000 muertos", "ejército francés"], wt(8, "más de tres"), 960, 180, 54)], name="h_final")
S_(L1(9), 1522, "bicoca@overcast", ranks() + wall(), cam=C("full", "push", None, (0.72, 0.66)), stamps=[(["≈ 200", "lado imperial"], wt(9, "un par"), 960, 180, 54)], name="h_imperial")
S_(cut(10, "no es"), 1570, "land_meseta_2@golden", [N(K("coselete", 3), 960, 1040, 560, 1, "alto")], cam=C("full", "push", "low", (0.5, 0.5)), look=WDUST, stamps=[(["la pica"], wt(10, "pica"), 1400, 180, 70)], name="q_pica")
S_(L1(10), NOW, "parch", cam=C("wide", None), top=[pole(200, 620, 1640, 520, w(10, "palo"), 1.3, 13), lab(840, 700, "un palo muy largo", w(10, "palo"), 56), lab(1620, 420, "punta de hierro", w(10, "punta"), 50)], look=PAP, name="q_palo")
S_(cut(11, "convertirse"), NOW, "parch", cam=C("wide", None), top=[pole(200, 620, 1640, 520, None, 1, 13), bt(["¿cómo pudo…?"], w(11, "cómo"), 90, 260)], look=PAP, name="q_como")
S_(L1(11), 1570, "land_meseta_2@golden", G("coselete", 6, 260, 280, 1000, 440, 1, "alto", 1), cam=C("wide", "push", "low", (0.5, 0.5)), look=WDUST, name="q_simbolo")
host(L1(12), name="host_cuento")
S_(L1(13), NOW, "parch", cam=C("wide", "push"), top=[book("PICA", [("Diccionario histórico,", w(13, "Diccionario")), ("Real Academia Española", w(13, "Real")), ("arma de asta larga,", w(13, "un arma")), ("punta de hierro", w(13, "punta")), ("pequeña y aguda", w(13, "pequeña"))]), pole(1010, 800, 1480, 770, w(13, "un arma"), 1.4, 8), src("Real Academia Española, «Diccionario histórico de la lengua española»", "s. v. «pica»", w(13, "Diccionario"))], look=PAP, name="q_rae")
host(L1(14), "present", name="host_poca")
S_(L1(15), 1568, "patio", [N(K("coselete", 4), 330, 1000, 300, 1, "guardia", ang=0.5, ln=3.2, view="side")], cam=C("wide", "push"), top=[bt(["¡el tamaño!"], w(15, "tamaño"), 90, 200)], name="q_tamano")
S_(cut(16, "recomendaba"), 1568, "gabinete", [N("londono", 900, 1000, 540, 1, "quill")], cam=C("full", "push", None, (0.48, 0.6)), key="interior", look=CAND, tags=[("Sancho de Londoño", "maestre de campo", TL[16]["voStart"] + 0.1, wt(16, "1568") + 2.6)], stamps=[(["1568"], wt(16, "1568"), 1400, 180, 70)], top=[src("Sancho de Londoño, «Discurso sobre la disciplina militar»", "escrito en 1568 · Bruselas, 1589", w(16, "tratado"))], name="londono")
S_(L1(16), 1568, "parch", cam=C("wide", None), top=[pole(170, 540, 1700, 540, None, 1, 13, ticks=26, t_ticks=Ab(cut(16, "recomendaba") + 0.2), d_ticks=max(0.9, wt(16, "palmos") - wt(16, "recomendaba"))), lab(960, 360, "26 palmos", w(16, "veintiséis"), 84), lab(960, 830, "«…si tiene 26 palmos de vara española»", w(16, "veintiséis"), 50), src("Sancho de Londoño, «Discurso sobre la disciplina militar»", "escrito en 1568 · Bruselas, 1589", a0(16))], look=PAP, name="q_palmos")
S_(L1(17), 1568, "patio", [N(K("coselete", 4), 330, 1000, 300, 1, "guardia", ang=0.5, ln=3.2, view="side")], cam=C("wide", None), over=[grow(177, 1137, 1040, 0.2, 1.2)], top=[bt(["5,40 metros"], w(17, "cinco"), 100, 200)], name="q_metros")
S_(cut(18, "y que tienes"), NOW, "parch", cam=C("wide", None), top=[cars, pole(250, 440, 1650, 440, w(18, "un palo"), 1.0, 13)], look=PAP, name="q_coches")
S_(cut(18, "en medio"), 1570, "patio", [N(K("coselete", 6), 620, 1010, 470, 1, "guardia", show=True, t_left=w(18, "dos manos"), t_right=w(18, "dos manos"), hold=2.2)], cam=C("full", "push", None, (0.42, 0.62)), name="q_manos")
S_(L1(18), 1570, "land_valle_1@overcast", G("coselete", 4, 250, 150, 1000, 420, 1, "bote", 8, off={"each": [0, 0.5, 1.0, 1.5]}), cam=C("wide", "handheld"), over=bfx(4), look=DUST, name="q_batalla")
S_(cut(19, "llamó"), 1586, "gabinete", [N("eguiluz", 960, 1040, 580, 1, "idle", view="front34")], cam=C("medium", "push", None, (0.5, 0.5)), key="interior", look=CAND, tags=[("Martín de Eguíluz", "soldado y tratadista", wt(19, "Martín") - 0.2)], name="eguiluz")
S_(L1(19), 1586, "parch", cam=C("wide", "push"), top=[pole(960, 1000, 960, 330, None, 1, 16), crown_drop(w(19, "reina")), bt(["«la reina de las armas", "en campaña»"], w(19, "la reina", dt=-0.1), 62, 820), src("Martín de Eguíluz, «Milicia, discurso y regla militar»", "Madrid, 1592", w(19, "la reina"))], look=PAP, gags=[("sfx", wt(19, "reina"), "file:ting", 0.3)], name="q_reina")
FA(L1(20), 1586, "eguiluz", "gabinete", "nod", "close", CAND, key="interior", name="eguiluz_si")
host(L1(21), name="host_pausa")
S_(cut(22, "con fuentes"), NOW, "estudio", [N("host", 760, 1030, 560, 1, "present", view="front"), N("publica", 1290, 1030, 520, -1, "listen", view="front34")], cam=C("full", "push"), key="interior", look=HALL, name="cta_canal")
S_(L1(22), NOW, "parch", top=[cover(420, 500, ["DISCURSO", "sobre la disciplina", "militar"], "Sancho de Londoño", "1568", Ab(cut(22, "con fuentes") + 0.05), -0.05), cover(960, 480, ["MILICIA,", "discurso y regla", "militar"], "Martín de Eguíluz", "1592", w(22, "fuentes", dt=0.1), 0.02), cover(1500, 500, ["DICCIONARIO", "histórico de la", "lengua española"], "Real Academia Española", "DHLE", w(22, "reales", dt=-0.1), 0.05), lab(960, 920, "fuentes reales", w(22, "reales"), 70)], look=PAP, name="cta_fuentes")
host(cut(23, "suscríbete"), name="cta_host")
S_(L1(23), NOW, "parch", top=sub_card, look=PAP, gags=[("sun", 960, 560, wt(23, "suscríbete") + 0.2, L1(23)), ("sfx", wt(23, "campanita"), "file:ding", 0.3)], name="cta_sub")
S_(L1(24), NOW, "estudio", [N("host", 700, 1030, 560, 1, "address", view="front"), N("publico", 1200, 1030, 540, -1, "nod", view="front")], cam=C("full", "push"), key="interior", look=HALL, name="cta_gratis")
S_(L1(25), 1522, "bicoca@morning", swiss(7, 40, 115, act="alto"), cam=C("wide", "push", None, (0.4, 0.6)), gags=[("punch", wt(25, "volvamos"), 0.06)], name="volvamos")

# =================================================================== 26–32  el origen
S_(L1(26), 1536, "patio", [N(K("coselete", 12), 960, 1040, 560, 1, "idle", view="front34")], cam=C("medium", "push", None, (0.5, 0.5)), top=[lab(1480, 420, "¿inventores?", w(26, "inventaron"), 70), crossed(1480, 420, 120, w(26, "españoles", dt=-0.1))], name="o_no")
S_(cut(27, "en formaciones"), 1480, "land_sierra_2", G("suizo95", 5, 260, 270, 1000, 430, 1, "alto", 1), cam=C("wide", "pan_r", "low"), stamps=[(["siglo XV · los suizos"], wt(27, "siglo"), 960, 150, 56)], name="o_suizos")
S_(cut(27, "como las"), 1480, "land_sierra_2", cam=C("wide", "push", "high"), kinds=("suizo95",), under=blk(500, 900, 9, 5, 300, "suizo95"), name="o_cerradas")
S_(L1(27), -330, "land_meseta_1@golden", cam=C("wide", "push", "low"), kinds=("falangita",), under=blk(300, 900, 9, 5, 330, "falangita", march=True, pk=0.75), look=WDUST, stamps=[(["falange macedonia", "siglo IV a. C."], wt(27, "falanges"), 960, 180, 52)], name="o_falange")
S_(cut(28, "Durante"), 1480, "land_sierra_1", G("suizo95", 5, 260, 150, 1000, 430, 1, "calar", 10, at=0.2), cam=C("wide", "handheld"), name="o_cambio")
S_(L1(28), 1300, "land_valle_2@golden", R_("caballero_med", 3, 330, 520, 1000, 430, 1, "walk", 40, 1, weapon="lance"), cam=C("wide", "push", "low"), look=WDUST, stamps=[(["el caballero con armadura"], wt(28, "el caballero"), 960, 150, 54)], name="o_caballero")
S_(cut(29, "Pero un caballo"), 1300, "land_valle_2", R_("caballero_med", 4, -500, 380, 1000, 420, 1, "gallop", 560, 5, weapon="lance"), cam=C("wide", "handheld"), look=DUST, gags=[("sfx", TL[29]["voStart"], "synth:steps:2.4", 0.45), ("shake", wt(29, "imparable"), 0.5, 10)], name="o_carga")
S_(L1(29), 1495, "land_valle_2", R_("gendarme", 1, 620, 0, 1010, 400, 1, "rear", 0, 3, weapon="lance") + G("suizo95", 5, 1260, 130, 1000, 440, -1, "recibe", 20, ang={"each": [17, 18, 19, 18, 17]}), cam=C("wide", "push", "low"), stamps=[(["un muro de puntas"], wt(29, "muro"), 960, 150, 54)], name="o_muro")
S_(cut(30, "las cargas"), 1495, "land_valle_3", cam=C("wide", "push", "high"), kinds=("suizo95",), under=blk(1560, 880, 8, 5, 300, "suizo95", -1, pk="level"), name="o_bloque")
S_(L1(30), 1495, "land_valle_3", R_("gendarme", 3, -700, 420, 1010, 400, 1, "gallop", 420, 8, weapon="lance", fall_at={"each": [None, w(30, "inútiles", dt=-0.7), w(30, "medieval")]}) + G("suizo95", 5, 1300, 120, 1000, 430, -1, "recibe", 30), cam=C("wide", "handheld"), over=bfx(8, 5), look=DUST, gags=[("shake", wt(30, "medieval"), 0.4, 10)], name="o_inutiles")
S_(L1(31), 1503, "land_meseta_3", G("suizo95", 2, 190, 130, 1000, 430, 1, "alto", 40) + G("lansquenete22", 2, 780, 130, 1000, 430, 1, "alto", 41) + G("piquero95", 2, 1400, 130, 1000, 430, 1, "alto", 42), cam=C("wide", "push"), top=[lab(260, 200, "suizos", a0(31, 0.2), 48, box=True), lab(850, 200, "alemanes", w(31, "ejércitos"), 48, box=True), lab(1470, 200, "españoles", w(31, "Europa"), 48, box=True)], name="o_copian")
S_(cut(32, "Pero hicieron"), 1503, "land_olivar_1", G("piquero95", 4, 400, 320, 1010, 460, 1, "alto", 50), cam=C("full", "push", "low", (0.5, 0.45)), name="o_espanoles")
S_(L1(32), 1503, "land_olivar_1", G("piquero95", 2, 420, 160, 1010, 460, 1, "alto", 50) + G("arcabucero03", 2, 1000, 300, 1010, 460, 1, "descarga", 1, fires=[w(32, "copiar")]), cam=C("full", "push"), gags=gun(wt(32, "copiar")), name="o_algo_mas")

# =================================================================== 33–43  Seminara 1495, Ceriñola 1503
S_(cut(33, "un ejército"), 1495, ("map", "italia11"), cam=C("medium", "push", None, (0.6, 0.75)), over=[pls(1256, 973, w(33, "Seminara"))], stamps=[(["1495"], wt(33, "1495"), 470, 800, 70)], look=PAP, name="sem_mapa")
S_(cut(33, "derrotó"), 1495, "land_olivar_2", R_("gendarme", 2, 60, 330, 1000, 400, 1, "walk", 60, 12, weapon="lance") + G("suizo95", 4, 760, 130, 1010, 420, 1, "calar", 60, at=w(33, "suizos", dt=-0.5)), cam=C("wide", "push"), look=DUST, top=[lab(430, 240, "franceses", w(33, "francés"), 48), lab(1060, 240, "suizos", w(33, "suizos"), 48)], name="sem_franceses")
S_(L1(33), 1495, "land_olivar_2@overcast", G("suizo95", 4, 120, 120, 1010, 420, 1, "bote", 64, off={"each": [0, 0.6, 1.2, 0.3]}) + G("rodelero95", 4, 1010, 210, 1010, 420, -1, "hit", 1, at={"each": [0.5, 1.4, 0.9, 2.0]}), cam=C("wide", "handheld"), over=bfx(12), look=DUST, name="sem_derrota")
S_(cut(34, "el hombre"), 1495, "campo_imp@sunset", [N("gran_capitan", 960, 1040, 580, 1, "idle", view="front34", brow="sad")], cam=C("medium", "push", None, (0.5, 0.5)), look=WARM, tags=[("Gonzalo Fernández de Córdoba", "comandante español", wt(34, "Gonzalo"))], name="gc_tag")
FA(L1(34), 1503, "gran_capitan", "cerinola@golden", "portrait", "close", WARM, top=bt(["el Gran Capitán"], w(34, "Gran"), 84, 930), gags=[("punch", wt(34, "Gran"), 0.07)], name="gc")
FA(L1(35), 1496, "gran_capitan", "campo_imp@sunset", "nod", "close", WARM, brow="focused", mouth="line", name="gc_leccion")
S_(L1(36), 1502, "campo_imp", [N("gran_capitan", 420, 1010, 500, 1, "point")] + G("piquero95", 2, 900, 150, 1000, 430, -1, "alto", 70) + G("rodelero95", 2, 1300, 190, 1000, 430, -1, "idle", 10), cam=C("wide", "push"), name="gc_reorganiza")
S_(L1(37), 1502, "land_meseta_2", G("piquero95", 4, 190, 190, 1010, 430, 1, "alto", 74, t_in=w(37, "la mitad")) + G("rodelero95", 2, 1040, 220, 1010, 430, 1, "idle", 14, t_in=w(37, "espada")) + G("arcabucero03", 2, 1500, 210, 1010, 430, 1, "descarga", 8, t_in=w(37, "armas de fuego", dt=-0.1)), cam=C("wide", None), stamps=[(["1502"], wt(37, "1502"), 960, 130, 60)], top=[lab(470, 380, "½ picas", w(37, "picas"), 56, box=True), lab(1150, 460, "espada y rodela", w(37, "espada"), 42, box=True), lab(1640, 460, "armas de fuego", w(37, "armas de fuego"), 42, box=True)], name="gc_mitad")
S_(cut(38, "con la potencia"), 1503, "land_meseta_2", G("piquero95", 4, 360, 170, 1000, 440, 1, "recibe", 80, ang=20), cam=C("wide", "push"), stamps=[(["defensa"], wt(38, "fuerza"), 960, 150, 60)], name="gc_defensa")
S_(cut(38, "una nueva"), 1503, "land_meseta_2", G("arcabucero03", 4, 380, 260, 1000, 440, 1, "descarga", 12, fires=[w(38, "fuego", dt=-0.1)]), cam=C("wide", "handheld"), stamps=[(["fuego"], wt(38, "potencia"), 960, 150, 60)], gags=gun(wt(38, "fuego") - 0.1), name="gc_fuego")
S_(L1(38), 1503, "parch", cam=C("wide", "push"), top=[lambda pen, t, D: ren.arquebus(pen, (760, 620), 4, 1750, 1, True, t), bt(["el arcabuz"], w(38, "arcabuz"), 90, 260)], look=PAP, gags=[("punch", wt(38, "arcabuz"), 0.06)], name="gc_arcabuz")
S_(cut(39, "en Ceriñola"), 1503, "parch", top=calendar(28, "ABRIL", 0.1, "1503"), look=PAP, name="cer_fecha")
S_(L1(39), 1503, ("map", "italia11"), cam=C("medium", "push", None, (0.66, 0.6)), over=[pls(1258, 637, w(39, "Ceriñola"))], look=PAP, name="cer_mapa")
S_(cut(40, "mandó"), 1503, "cerinola@morning", [N("gran_capitan", 1330, RAMP, 330, -1, "point")], cam=C("wide", "push", None, (0.6, 0.55)), top=[lab(1500, 330, "una colina", w(40, "colina"), 56)], name="cer_colina")
S_(cut(40, "y colocó"), 1503, "cerinola@morning", G("arcabucero03", 3, 760, 130, 980, 330, 1, "dig", 20) + [N("gran_capitan", 1330, RAMP, 330, -1, "point")], cam=C("full", "push", None, (0.5, 0.72)), top=[lab(960, 260, "una zanja", w(40, "zanja"), 56)], gags=[("sfx", wt(40, "cavar"), "file:thud", 0.25)], name="cer_zanja")
S_(L1(40), 1503, "cerinola@morning", [A(K("arcabucero03", 24 + i), 1180 + i * 74, RAMP + (i % 2) * 30, 300, -1, "descarga", t_in=w(40, "arcabuceros", dt=-0.5), seed=i) for i in range(5)] + [A(K("piquero95", 90 + i), 1610 + i * 62, RAMP + (i % 2) * 26, 310, -1, "alto", t_in=w(40, "protegidos"), seed=i) for i in range(5)], cam=C("full", "push", None, (0.72, 0.68)), over=[lab(1330, 480, "arcabuceros", w(40, "arcabuceros"), 34, box=True), lab(1740, 480, "piqueros", w(40, "piqueros"), 34, box=True)], name="cer_detras")
S_(cut(41, "y con piqueros"), 1503, "cerinola", R_("gendarme", 4, -900, 330, 1000, 340, 1, "gallop", 420, 20, weapon="lance"), cam=C("wide", "handheld", None, (0.45, 0.6)), look=DUST, gags=[("sfx", TL[41]["voStart"], "synth:steps:3.0", 0.45)], name="cer_carga")
S_(L1(41), 1503, "cerinola", G("suizo95", 6, 40, 120, 996, 330, 1, "calar", 70, at=0.2, path=[(0, 0, 0), (3, 260, 0)]), cam=C("full", "handheld", None, (0.36, 0.66)), name="cer_suizos")
_c = [a0(42, 0.15), w(42, "deshicieron"), w(42, "fuego")]
S_(L1(42), 1503, "cerinola", [A(K("arcabucero03", 24 + i), 1170 + i * 80, RAMP + (i % 2) * 30, 300, -1, "descarga", fires=[_c[i % 3]], seed=i) for i in range(6)] + R_("gendarme", 3, 60, 260, 1000, 340, 1, "gallop", 130, 20, weapon="lance", fall_at={"each": [Ab(_c[1] + 0.1), Ab(_c[0] + 0.15), Ab(_c[2] + 0.1)]}), cam=C("wide", "handheld", None, (0.5, 0.62)), over=[puffs(_c, 1140, 620), bfx(14, 5)], look=DUST, gags=gun(*_c) + [("shake", float(_c[0]), 0.4, 10), ("shake", float(_c[2]), 0.4, 10)], name="cer_fuego")
host(cut(43, "el día en que"), name="host_cerinola")
S_(L1(43), 1503, "cerinola@golden", G("piquero95", 3, 1180, 130, RAMP, 330, -1, "alto", 100, dg=20) + G("arcabucero03", 3, 1560, 110, RAMP, 320, -1, "descarga", 30, dg=20) + R_("gendarme", 1, 360, 0, 1010, 360, 1, "walk", 0, 24, weapon="lance", fall_at=w(43, "desplazar")), cam=C("wide", "push"), look=WDUST, over=[crown_pass((380, 430), (1310, 440), w(43, "caballería"), w(43, "reina"), w(43, "infantería"))], name="cer_reina")

# =================================================================== 44–55  de vuelta a La Bicoca
S_(L1(44), 1522, "bicoca@morning", swiss(6, 60, 120, act="alto", start=110) + ranks(view="front34"), cam=C("extreme_wide", "push"), stamps=[(["1522"], wt(44, "1522"), 960, 150, 76)], name="b_vuelta")
host(L1(45), "present", name="host_que")
S_(L1(46), 1522, "campo_fr", G("suizo22", 5, 320, 310, 1010, 430, 1, "idle", 120, view="front34"), cam=C("wide", "push"), stamps=[(["mercenarios suizos"], wt(46, "mercenarios"), 960, 150, 54)], name="b_mercenarios")
S_(cut(47, "Y exigieron"), 1522, "campo_fr", [N(K("suizo22", 126), 760, 1030, 540, 1, "present", view="front", brow="angry", talk=False)], cam=C("full", "push"), over=coins(1290, 1000, 7, 0, 0.2, 1.2, 4.0), top=[lab(1300, 620, "sin paga", w(47, "cobrado"), 60)], name="b_paga")
S_(L1(47), 1522, "campo_fr", G("suizo22", 4, 380, 360, 1010, 450, 1, "cheer", 130), cam=C("wide", "handheld", "low"), gags=[("shake", wt(47, "combatir"), 0.4, 7)], name="b_exigen")
S_(L1(48), 1522, "campo_fr", [N("lautrec", 640, 1020, 520, 1, "argue")] + G("suizo22", 3, 1180, 220, 1010, 460, -1, "argue", 140), cam=C("full", "push"), tags=[("Lautrec", "comandante francés", wt(48, "Lautrec") - 0.15)], name="b_lautrec")
S_(cut(49, "defendida"), 1522, "bicoca", swiss(8, -120, 110, start=150, at=w(49, "se lanzaron", dt=-0.2), path=[(0, 0, 0), (6, 420, 0)]) + ranks(), cam=C("wide", "handheld", None, (0.5, 0.62)), look=DUST, top=[lab(1330, 440, "posición fortificada", w(49, "fortificada", dt=-0.4), 46)], name="b_lanzan")
S_(L1(49), 1522, "bicoca", [N("colonna", 960, 1040, 580, 1, "idle", view="front34", brow="focused")], cam=C("medium", "push", None, (0.5, 0.5)), tags=[("Próspero Colonna", "general imperial", wt(49, "Próspero") - 0.2)], name="b_colonna")
_t = [w(50, "disparar", dt=i * 0.42) for i in range(4)]
S_(cut(50, "y detrás"), 1522, "bicoca", ranks([[x] for x in _t], view="front34"), cam=C("medium", "push", None, (0.68, 0.65)), over=[lab(1212 + i * 92, 500, str(i + 1), w(50, "cuatro filas", dt=i * 0.2), 56, HOT) for i in range(4)] + [puffs(_t, 1150, 620)], gags=gun(*_t), name="b_cuatro")
S_(L1(50), 1522, "bicoca", ranks(view="front34") + wall(6, 1600, 56), cam=C("medium", "pan_r", None, (0.78, 0.68)), over=[lab(1650, 470, "picas: el apoyo", w(50, "apoyo"), 34, box=True)], name="b_detras")
host(cut(51, "los arcabuceros"), name="host_descargas")
_d = [w(51, "hicieron"), w(51, "primeros"), w(51, "descargas"), w(51, "historia")]
S_(L1(51), 1522, "bicoca", [A(K("arcabucero22", 60 + i), 360 + i * 270, 1010 + (i % 2) * 22, 470, 1, "descarga", fires=[_d[i]], seed=i) for i in range(4)], cam=C("wide", "handheld", "low"), over=[puffs([x], 700 + i * 260, 600, 1) for i, x in enumerate(_d)], look=DUST, gags=gun(*_d) + [("shake", float(_d[2]), 0.4, 8)], name="b_descarga")
_p = [w(52, "sufrieron"), w(52, "pérdidas"), w(52, "enormes")]
S_(L1(52), 1522, "bicoca@overcast", swiss(6, 160, 110, start=160, at=-2, path=[(0, 60, 0), (wt(52, "retiraron") - L0(52) - 0.6, 60, 0), (5, -240, 0)], hit_at={"each": [None, _p[0], None, _p[1], None, _p[2]]}) + ranks([[Ab(x - 0.1)] for x in _p] + [[]]), cam=C("wide", "handheld", None, (0.45, 0.62)), over=[puffs(_p, 1150, 620)], look=DUST, gags=gun(*_p), name="b_retirada")
S_(L1(53), 1522, "land_sierra_2@overcast", G("suizo22", 5, 200, 240, 1000, 400, 1, "go", 170, route=[(200, 1000), (900, 1000)], per=1.6, pose=dict(tilt=20)), cam=C("wide", "pan_r"), top=[lab(960, 220, "a sus cantones", w(53, "cantones"), 50)], name="b_cantones")
S_(L1(54), 1522, "bicoca@sunset", [N(K("suizo22", 176), 760, 1000, 440, 1, "mourn", post=nopost)], cam=C("wide", "pull"), under=fallen(7, 9, 300, 900), look=WARM, stamps=[(["fin del dominio suizo"], wt(54, "fin"), 960, 150, 56)], name="b_fin")
S_(L1(55), 1522, "bicoca@golden", G("piquero22", 5, 160, 200, 1010, 450, 1, "alto", 110), cam=C("wide", "push", "low", (0.5, 0.45)), look=WDUST, gags=[("sun", 660, 520, wt(55, "otras"), L1(55))], name="b_testigo")

# =================================================================== 56–75  pica + arcabuz, los tercios
S_(L1(56), 1550, "land_meseta_2", [N(K("coselete", 20), 760, 1010, 480, 1, "alto"), N(K("arcabucero36", 1), 1100, 1010, 480, 1, "descarga", t_in=w(56, "nunca"))], cam=C("full", "push"), stamps=[(["1.ª clave: nunca luchaba sola"], wt(56, "nunca"), 960, 150, 54)], name="k_sola")
S_(cut(57, "y un arcabucero"), 1550, "patio", [N(K("arcabucero36", 2), 800, 1020, 500, 1, "reload", per=2.4)], cam=C("full", "push"), over=[clock11(1340, 560, 130)], top=[lab(960, 200, "lento", w(57, "lento"), 70)], name="k_lento")
S_(L1(57), 1550, "land_valle_1", [N(K("arcabucero36", 3), 1000, 1010, 430, 1, "go", route=[(1000, 1010), (1700, 1010)], run=True)] + R_("gendarme", 1, -260, 0, 1000, 430, 1, "gallop", 380, 30, weapon="lance"), cam=C("wide", "handheld"), look=DUST, gags=[("sfx", wt(57, "presa"), "synth:steps:2.4", 0.45)], name="k_presa")
S_(L1(58), 1550, "land_valle_1", [N(K("coselete", 22), 420, 1010, 360, 1, "guardia", view="side")] + R_("gendarme", 1, 1660, 0, 1000, 380, -1, "stand", 0, 32, weapon="lance"), cam=C("wide", None), over=[grow(1060, 1400, 760, w(58, "no podía"), 0.6), crossed(1230, 830, 34, w(58, "distancia"))], top=[lab(1230, 420, "fuera de alcance", w(58, "distancia", dt=-0.3), 46)], name="k_distancia")
S_(L1(59), 1550, "parch", [N(K("arcabucero36", 4), 480, 1000, 430, 1, "reload"), N(K("coselete", 23), 1360, 1000, 430, 1, "alto")], cam=C("wide", None), key="paper", top=[lab(560, 220, "recarga lenta", w(59, "cada"), 48), lab(1360, 220, "sin alcance", w(59, "punto"), 48)], look=PAP, name="k_debil")
S_(L1(60), 1550, "land_meseta_2@golden", [N(K("arcabucero36", 4), 860, 1010, 480, 1, "descarga", fires=[w(60, "completaban")]), N(K("coselete", 23), 600, 1010, 480, 1, "guardia", view="front34")], cam=C("full", "push", "low", (0.45, 0.5)), look=WDUST, gags=gun(wt(60, "completaban")) + [("punch", wt(60, "Juntas"), 0.06)], name="k_juntas")
_e = [a0(61, 0.4), w(61, "enemigo"), w(61, "lejos")]
S_(L1(61), 1550, "land_meseta_1", G("arcabucero36", 4, 240, 190, 1010, 420, 1, "descarga", 10, fires={"each": [[_e[0]], [_e[1]], [_e[2]], [_e[0]]]}) + G("lansquenete22", 3, 1450, 130, 880, 230, -1, "hit", 200, at={"each": [Ab(_e[0] + 0.1), Ab(_e[1] + 0.1), Ab(_e[2] + 0.1)]}), cam=C("wide", "handheld"), over=[puffs(_e, 1000, 640, 1)], look=DUST, gags=gun(*_e), name="k_desgastan")
S_(L1(62), 1550, "land_meseta_1", R_("gendarme", 3, 1900, 260, 1000, 360, -1, "gallop", 130, 34, weapon="lance") + G("arcabucero36", 4, 1060, 120, 1030, 390, -1, "go", 14, route=[(1060, 1030), (300, 1030)], run=True), cam=C("wide", "handheld"), under=blk(120, 900, 6, 5, 330, "coselete", pk=(w(62, "refugiaban"),)), kinds=("coselete",), look=DUST, gags=[("sfx", wt(62, "caballería"), "synth:steps:4.0", 0.4)], name="k_refugio")
S_(L1(63), 1550, "land_meseta_1@golden", cam=C("wide", "push", "low"), kinds=("coselete",), under=blk(300, 880, 11, 6, 340, "coselete", pk=(w(63, "mantenía"),)), look=WDUST, stamps=[(["un bosque de hierro"], wt(63, "bosque"), 960, 150, 56)], name="k_bosque")
S_(L1(64), 1560, "land_meseta_2", cam=C("wide", "push", "high", (0.5, 0.62)), kinds=("coselete", "arcabucero36"), under=sq11(), over=[castle(w(64, "castillo"), w(64, "torres"))], look=DUST, name="k_castillo")
S_(L1(65), 1522, "land_sierra_1", cam=C("wide", "push"), kinds=("suizo22",), under=blk(420, 900, 9, 5, 320, "suizo22"), stamps=[(["solo picas"], wt(65, "solo"), 960, 150, 56)], name="k_solo_pica")
S_(L1(66), 1525, "land_sierra_1@sunset", [N(K("suizo22", 180), 860, 1010, 460, 1, "idle", brow="sad", mouth="frown")], cam=C("full", "pull"), look=WARM, stamps=[(["anticuado"], wt(66, "anticuado"), 960, 150, 56)], name="k_anticuado")
S_(L1(67), 1536, "sala", [N("carlos36", 960, 1040, 580, 1, "idle", view="front34")], cam=C("medium", "push", "low", (0.5, 0.5)), key="interior", look=WARM, tags=[("Carlos V", "emperador", wt(67, "Carlos") - 0.2)], name="t_carlos")
S_(cut(68, "organizó"), 1536, ("map", "italia11"), cam=C("medium", "push", None, (0.40, 0.32)), over=[pls(664, 275, w(68, "Génova", dt=-0.2))], stamps=[(["1536"], wt(68, "1536"), 470, 800, 70)], look=PAP, name="t_genova")
S_(cut(68, "los tercios"), 1536, "sala", [N("carlos36", 740, 1010, 500, 1, "read_letter"), N("secretario36", 1230, 1010, 480, -1, "bow")], cam=C("full", "push"), key="interior", look=WARM, top=[src("Ordenanza de Génova, dada por Carlos V", "15 de noviembre de 1536", w(68, "organizó"))], name="t_ordenanza")
S_(L1(68), 1540, "land_meseta_3@golden", cam=C("wide", "push", "low"), kinds=("coselete",), under=blk(380, 900, 10, 5, 330, "coselete"), top=[bt(["LOS TERCIOS"], w(68, "los tercios"), 110, 200)], look=WDUST, gags=[("punch", wt(68, "tercios"), 0.08), ("sfx", wt(68, "tercios"), "file:sting", 0.3)], name="t_tercios")
S_(L1(69), 1570, "patio", [N(K("coselete", 30), 480, 1020, 480, 1, "alto", t_in=w(69, "piqueros", dt=-0.2)), N(K("arcabucero36", 20), 900, 1020, 480, 1, "descarga", t_in=w(69, "arcabuceros", dt=-0.2)), N(K("mosquetero67", 1), 1390, 1020, 490, 1, "volley", fire_at=w(69, "potente"), t_in=w(69, "mosqueteros", dt=-0.2))], cam=C("wide", "push"), top=[lab(215, 250, "piquero", w(69, "piqueros"), 48), lab(920, 250, "arcabucero", w(69, "arcabuceros"), 48), lab(1440, 250, "mosquetero", w(69, "mosqueteros"), 48)], gags=gun(wt(69, "potente"), g=0.4), name="t_tipos")
S_(L1(70), 1540, "parch", top=[icons([]), bt(["la proporción"], w(70, "proporción"), 60, 130, False)], look=PAP, name="t_prop0")
S_(L1(71), 1540, "parch", top=[icons([(w(71, "tiradores"), 5)]), bt(["1/3 tiradores"], w(71, "un tercio"), 76, 130, False)], look=PAP, name="t_prop1")
S_(L1(72), 1600, "parch", top=[icons([(-9, 5), (w(72, "mitad"), 7.6), (w(72, "mayoría"), 10)]), lambda pen, t, D: bt(["la mitad"] if t < lo(w(72, "mayoría")) else ["la mayoría"], w(72, "mitad"), 76, 130, False)(pen, t, D)], look=PAP, name="t_prop2")
S_(L1(73), 1570, "land_meseta_2", cam=C("wide", "push", "high", (0.5, 0.62)), kinds=("coselete", "arcabucero36"), under=sq11(), over=[lambda pen, t, D: pen.ellipse(960, 800, 330 + 16 * math.sin(t * 7), 130 + 7 * math.sin(t * 7), fill=None, outline=RED_, w=9) if t > lo(w(73, "corazón", dt=-0.2)) else None], stamps=[(["el corazón del tercio"], wt(73, "corazón"), 960, 150, 54)], name="t_corazon")
S_(L1(74), 1570, "land_meseta_2@overcast", G("arcabucero36", 4, 620, 220, 1010, 400, 1, "look_far", 30), cam=C("wide", "pull", "high"), name="t_sin")
FA(cut(75, "dos partes"), 1568, "londono", "gabinete", "address", "medium_close", CAND, key="interior", name="t_londono")
S_(cut(75, "porque"), 1568, "parch", top=[icons([(-9, 5)]), bt(["2 de cada 3: picas"], w(75, "dos partes"), 76, 130, False)], look=PAP, name="t_dos_tercios")
S_(L1(75), 1568, "land_meseta_2@golden", cam=C("wide", "push", "low"), kinds=("coselete",), under=blk(380, 900, 10, 5, 330, "coselete"), top=[cite([("«…pues ellas, entre gente de a pie,", w(75, "entre")), ("son la fuerza de los escuadrones…»", w(75, "la fuerza"))], 54, 210), src("Sancho de Londoño, «Discurso sobre la disciplina militar»", "escrito en 1568 · Bruselas, 1589", w(75, "porque"))], look=WDUST, name="t_fuerza")

# =================================================================== 76–83  quién llevaba la pica
host(L1(76), name="host_quien")
S_(L1(77), 1570, "patio", [N(K("coselete", 34), 700, 1020, 520, 1, "idle", view="front", wp=""), N(K("pica_seca", 2), 1230, 1020, 510, 1, "idle", view="front", wp="")], cam=C("full", "push"), name="p_iguales")
S_(L1(78), 1570, "patio", [N(K("coselete", 34), 660, 1040, 760, 1, "idle", view="front", wp=""), N(K("coselete", 34), 1290, 1040, 760, 1, "idle", view="back", wp="")], cam=C("wide", None), over=[call(660, 560, 330, 470, "peto", w(78, "peto")), call(1290, 560, 1620, 470, "espaldar", w(78, "espaldar")), call(690, 672, 330, 800, "escarcelas", w(78, "escarcelas")), call(690, 296, 970, 400, "morrión", w(78, "morrión"))], top=[bt(["coselete"], w(78, "coselete"), 66, 90)], name="p_coselete")
S_(L1(79), 1570, "patio", [N(K("coselete", 34), 760, 1040, 620, 1, "portrait", view="front")], cam=C("full", "push"), over=[weight_kg(1330, 820, w(79, "doce"), w(79, "dieciocho"))], top=[bt(["12 – 18 kg"], w(79, "doce"), 90, 190)], name="p_peso")
S_(L1(80), 1570, "land_valle_1@overcast", G("coselete", 5, 820, -140, 1010, 430, 1, "bote", 36, off={"each": [0, 0.4, 0.9, 1.3, 1.7]}), cam=C("wide", "handheld"), over=bfx(16), look=DUST, gags=[("shake", wt(80, "choque"), 0.4, 10)], top=[lab(760, 260, "las primeras filas", w(80, "primeras"), 50)], name="p_primeras")
S_(L1(81), 1570, "patio", [N(K("pica_seca", 2), 960, 1040, 600, 1, "portrait", view="front")], cam=("medium", "push", None, PL.face_focus(960, 1040, 600, "medium")), stamps=[(["picas secas"], wt(81, "picas secas"), 960, 150, 64)], name="p_seca")
S_(cut(82, "y que no iba"), NOW, "parch", top=[book("PICA SECA", [("Real Academia Española", w(82, "Real", dt=-0.4)), ("«soldado que servía", w(82, "soldado")), ("con la pica,", w(82, "con la pica")), ("sin ventaja ni grado»", w(82, "sin ventaja"))]), src("Real Academia Española, «Diccionario de la lengua española»", "s. v. «pica seca»", w(82, "diccionario"))], look=PAP, name="p_rae2")
S_(L1(82), 1570, "patio", G("pica_seca", 4, 400, 330, 1020, 470, 1, "alto", 4), cam=C("wide", "push"), top=[lab(960, 230, "sin coselete", w(82, "coselete", dt=-0.4), 60, box=True)], name="p_sin")
S_(cut(83, "que había"), 1570, "patio", [N(K("pica_seca", 8), 330, 1000, 300, 1, "guardia", ang=0.5, ln=3.2, view="side")], cam=C("wide", "push"), over=[grow(177, 1137, 1040, w(83, "cinco"))], top=[lab(660, 300, "+ 5 metros", w(83, "cinco"), 70, box=True)], name="p_arma")
S_(cut(83, "por media"), 1570, "land_sierra_2@overcast", G("pica_seca", 3, -100, 200, 1000, 400, 1, "go", 10, route=[(-100, 1000), (1500, 1000)], per=1.3) + G("coselete", 3, 560, 200, 1010, 410, 1, "go", 50, route=[(560, 1010), (2100, 1010)], per=1.3), cam=C("wide", "pan_r"), name="p_marchas")
S_(L1(83), 1570, ("map", "flandes11"), cam=C("wide", "push", None, (0.5, 0.5)), over=[rt([(1334, 1060), (1359, 716), (1180, 480), (948, 270)], Ab(cut(83, "por media") + 0.1), 1.1)], look=PAP, name="p_europa")

# =================================================================== 84–97  cómo se manejaba
S_(L1(84), 1570, "patio", [N(K("pica_seca", 14), 420, 1010, 430, 1, "calar", view="front34", at=w(84, "la apuntas", dt=-0.1), mouth="smile", brow="raised")], cam=C("wide", "push"), name="m_facil")
S_(L1(85), 1570, "patio", [N(K("pica_seca", 14), 420, 1010, 430, 1, "guardia", view="front34", wobble=14, brow="worried", mouth="o")], cam=C("wide", "handheld"), gags=[("sfx", wt(85, "lejos"), "file:clank", 0.3)], name="m_lejos")
S_(L1(86), 1586, "gabinete", [N("eguiluz", 900, 1000, 520, 1, "quill")], cam=C("full", "push", None, (0.48, 0.6)), key="interior", look=CAND, name="m_tratados")
S_(cut(87, "dejando"), 1568, "patio", [N(K("coselete", 60), 820, 1030, 640, 1, "guardia", show=True, t_chest=w(87, "pecho"), t_left=w(87, "la mano izquierda"), t_right=w(87, "la mano derecha"), hold=1.9)], cam=C("wide", None, None, (0.5, 0.55)), over=[call(852, 582, 1230, 400, "contra el pecho", w(87, "pecho")), call(990, 586, 1250, 820, "mano izquierda", w(87, "la mano izquierda")), call(737, 590, 520, 820, "mano derecha", w(87, "la mano derecha"))], top=[src("Sancho de Londoño, «Discurso sobre la disciplina militar»", "escrito en 1568 · Bruselas, 1589", w(87, "Londoño"))], name="m_guardia")
S_(L1(87), 1568, "patio", [N(K("coselete", 60), 820, 1030, 640, 1, "guardia", show=True, t_butt=w(87, "dejando"), hold=3.6)], cam=C("full", "push", None, (0.40, 0.56)), over=[call(610, 594, 560, 440, "contrapeso", w(87, "contrapeso", dt=-0.3))], top=[src("Sancho de Londoño, «Discurso sobre la disciplina militar»", "escrito en 1568 · Bruselas, 1589", a0(87))], name="m_contrapeso")
S_(cut(88, "aconsejaba"), 1586, "patio", [N("eguiluz", 960, 1040, 580, 1, "address", view="front")], cam=("medium_close", "push", None, PL.face_focus(960, 1040, 580, "medium_close")), name="m_eguiluz")
S_(L1(88), 1586, "patio", [N(K("coselete", 60), 820, 1030, 640, 1, "guardia", show=True, t_butt=w(88, "aconsejaba"), hold=4.0)], cam=C("full", "push", None, (0.40, 0.56)), over=[lab(540 + i * 70, 670, str(i + 1), w(88, "tres", dt=i * 0.16), 44, HOT) for i in range(3)], top=[lab(480, 330, "3 palmos detrás", w(88, "tres"), 60), src("Martín de Eguíluz, «Milicia, discurso y regla militar»", "Madrid, 1592", w(88, "aconsejaba"))], name="m_palmos")
S_(L1(89), 1570, "patio", [N(K("coselete", 60), 420, 1030, 480, 1, "bote", view="front34", per=1.9)], cam=C("wide", "handheld"), top=[bt(["«bote»"], w(89, "bote"), 110, 200)], gags=[("shake", wt(89, "bote"), 0.3, 8)], name="m_bote")
S_(L1(90), 1570, "patio", [N(K("coselete", 60), 620, 1030, 600, 1, "bote", marks=True, t1=w(90, "el pie izquierdo", dt=-0.1), t2=w(90, "después", dt=0.2), t3=w(90, "inclinaba"), t4=w(90, "impulso", dt=0.3))], cam=C("wide", None), top=[lab(300, 230, "1  pie izquierdo", w(90, "izquierdo"), 46), lab(780, 230, "2  pie derecho", w(90, "derecho"), 46), lab(1200, 230, "3  cuerpo", w(90, "cuerpo"), 46), lab(1600, 230, "4  caderas", w(90, "caderas"), 46, HOT)], name="m_pasos")
S_(cut(91, "no hay"), 1586, "gabinete", [N("eguiluz", 900, 1000, 520, 1, "quill")], cam=C("full", "push", None, (0.48, 0.6)), key="interior", look=CAND, name="m_escrito")
S_(L1(91), 1586, "parch", top=[cite([("«En efecto no hay ningún bote", w(91, "no hay")), ("tan bueno y seguro,", w(91, "tan")), ("como metiendo el pie»", w(91, "como"))]), src("Martín de Eguíluz, «Milicia, discurso y regla militar»", "Madrid, 1592", w(91, "no hay"))], look=PAP, name="m_cita")
S_(L1(92), 1570, "land_meseta_2", cam=C("wide", "push", "high"), kinds=("coselete",), under=blk(360, 880, 9, 6, 310, "coselete", pk=(w(92, "complicaba"),)), top=[src("«Los pasos a compás y la distancia / era en los escuadrones tan medida…»", "Juan Rufo, «La Austriada», 1584", w(92, "formación"))], name="m_formacion")
def _four(): return [N(K("coselete", 70 + i), 900 - i * 210, 1020, 430, 1, "guardia", ln=2.5, view="side", ang=0.4 + i * 1.5, seed=i) for i in range(4)]
S_(L1(93), 1570, "parch", _four(), cam=C("wide", None), key="paper", top=[lab(900 - i * 210, 250, f"{i + 1}.ª", w(93, "cuarta", dt=-0.6 + i * 0.18), 50, HOT if i == 3 else PAPER) for i in range(4)] + [lambda pen, t, D: pen.line([(1010, 330), (1010, 1030)], (150, 60, 44), 5) if t > lo(w(93, "más allá")) else None, lab(1400, 330, "la 4.ª pasa de la 1.ª", w(93, "más allá"), 50)], look=PAP, name="m_cuarta")
S_(L1(94), 1570, "parch", _four(), cam=C("full", "push", None, (0.62, 0.60)), key="paper", over=[tip_ring(i, w(94, "cuatro", dt=i * 0.25)) for i in range(4)], look=PAP, name="m_puntas")
S_(L1(95), 1570, "patio", [N(K("coselete", 80 + i), 1000 - i * 290, 1020, 470, 1, "guardia", slide={"a": w(95, "medir", dt=i * 0.3), "x": -40 + i * 40}, seed=i, ang=0.5 + i * 1.6) for i in range(3)], cam=C("wide", "push"), top=[lab(1060, 330, "el de delante", w(95, "delante"), 46), lab(440, 330, "el de detrás", w(95, "detrás"), 46), bt(["«medir bien las picas»"], w(95, "medir"), 60, 170)], name="m_medir")
S_(L1(96), 1570, "patio@sunset", G("pica_seca", 3, 320, 320, 1020, 420, 1, "guardia", 20, view="front34", wobble=6), cam=C("wide", "push"), look=WARM, name="m_dia")
S_(L1(97), 1570, "patio@morning", G("coselete", 5, 160, 190, 1020, 420, 1, "bote", 90, view="front34", per=2.0, off=0.0), cam=C("wide", "push"), stamps=[(["entrenamiento"], wt(97, "entrenamiento"), 480, 150, 46), (["disciplina"], wt(97, "disciplina"), 960, 150, 46), (["experiencia"], wt(97, "experiencia"), 1440, 150, 46)], name="m_entreno")

# =================================================================== 98–111  las cuatro razones
host(L1(98), name="host_respuesta")
S_(L1(99), 1570, "land_meseta_2@golden", G("coselete", 4, 420, 340, 1010, 450, 1, "alto", 100), cam=C("wide", "push", "low", (0.5, 0.45)), top=[bt(["4 razones"], w(99, "cuatro"), 96, 200)], look=WDUST, name="r_cuatro")
S_(L1(100), 1550, "land_meseta_2", cam=C("wide", "push", "low"), kinds=("coselete",), under=blk(1640, 880, 10, 6, 330, "coselete", -1, pk=(w(100, "el muro"),)), top=[bt(["1 · el muro"], w(100, "el muro"), 84, 190)], name="r_muro")
S_(L1(101), 1550, "land_meseta_2", R_("gendarme", 2, 200, 330, 1010, 400, 1, "rear", 0, 50, weapon="lance") + G("coselete", 5, 1330, 125, 1010, 430, -1, "recibe", 110, ang={"each": [17, 18, 19, 18, 17]}), cam=C("wide", "handheld", "low"), over=bfx(18, 5), look=DUST, gags=[("shake", wt(101, "romperlo"), 0.4, 9)], name="r_caballeria")
S_(L1(102), 1570, "land_valle_1", [N(K("coselete", 120), 640, 1010, 470, 1, "alto"), N(K("arcabucero36", 40), 930, 1010, 470, 1, "descarga"), N(K("coselete", 121), 1380, 1010, 470, 1, "alto")], cam=C("full", "push"), top=[bt(["2 · nunca sola"], w(102, "nunca"), 84, 190)], name="r_sola")
_f = [w(103, "destrozaban"), w(103, "enemigo"), w(103, "antes")]
S_(L1(103), 1550, "land_valle_1", G("arcabucero36", 3, 560, 170, 1030, 420, 1, "descarga", 44, fires={"each": [[x] for x in _f]}) + R_("gendarme", 3, 1500, 260, 1000, 360, -1, "gallop", 40, 54, weapon="lance", fall_at={"each": [Ab(x + 0.1) for x in _f]}), cam=C("wide", "handheld"), under=blk(60, 900, 5, 5, 330, "coselete"), kinds=("coselete",), over=[puffs(_f, 1080, 640, 1)], look=DUST, gags=gun(*_f) + [("shake", float(_f[0]), 0.3, 8)], name="r_protegen")
S_(cut(104, "y después"), 1550, "land_valle_1", G("arcabucero36", 5, 260, 240, 1010, 440, 1, "descarga", 48, fires=[w(104, "el fuego")]), cam=C("wide", "handheld"), over=[puffs([w(104, "el fuego")], 1000, 600, 1)], look=DUST, stamps=[(["primero, el fuego"], wt(104, "primero"), 960, 150, 56)], gags=gun(wt(104, "el fuego"), wt(104, "el fuego") + 0.07, g=0.4) + [("shake", wt(104, "el fuego"), 0.4, 10)], name="r_fuego")
S_(L1(104), 1550, "land_valle_1", G("coselete", 5, 760, -130, 1010, 440, 1, "bote", 126, t1=-1, t2=-0.6, t3=0.0, t4=w(104, "el hierro", dt=-0.2)), cam=C("wide", "handheld", "low"), look=DUST, stamps=[(["después, el hierro"], wt(104, "hierro") - 0.3, 960, 150, 56)], gags=[("sfx", wt(104, "hierro"), "file:clank", 0.3)], name="r_hierro")
S_(L1(105), 1570, "land_meseta_2", cam=C("wide", "push", "high", (0.5, 0.62)), kinds=("coselete", "arcabucero36"), under=sq11(), over=[rt([(960, 800), q], w(105, "todos", dt=-0.4), 0.7, HOT) for q in ((960, 560), (960, 1040), (330, 800), (1590, 800))], top=[bt(["3 · todos los lados"], w(105, "podía"), 76, 170)], name="r_lados")
S_(L1(106), 1570, "land_meseta_2", cam=C("wide", "push", "high", (0.5, 0.62)), kinds=("coselete", "arcabucero36"), under=sq11(erizo=w(106, "cerrarse")), stamps=[(["como un erizo"], wt(106, "erizo"), 960, 150, 56)], look=DUST, name="r_erizo")
S_(L1(107), 1550, "land_meseta_2", R_("gendarme", 1, 60, 0, 1050, 280, 1, "trot", 60, 60, weapon="lance") + R_("gendarme", 1, 1860, 0, 1050, 280, -1, "trot", 60, 61, weapon="lance"), cam=C("wide", "handheld", None, (0.5, 0.6)), kinds=("coselete", "arcabucero36"), under=sq11(hold=True, fire=True, h=170, cy=780, w_=1000), look=DUST, gags=gun(TL[107]["voStart"] + 0.3, TL[107]["voStart"] + 1.1), name="r_flanco")
FA(L1(108), 1570, K("coselete", 130), "land_meseta_2@golden", "portrait", "close", WARM, top=bt(["4 · los hombres"], w(108, "los hombres"), 84, 930), gags=[("punch", wt(108, "los hombres"), 0.06)], name="r_hombres")
S_(L1(109), 1570, "campo_imp@sunset", [N(K("coselete", 130), 480, 1010, 450, 1, "drink"), N(K("arcabucero36", 52), 860, 1010, 450, -1, "idle", view="front34", wp=""), N(K("coselete", 131), 1230, 1010, 450, 1, "alto"), N(K("pica_seca", 24), 1560, 1010, 440, -1, "idle", view="front34", wp="")], cam=C("full", "drift"), look=("warm", "embers"), stamps=[(["soldados profesionales"], wt(109, "soldados"), 960, 150, 52)], name="r_veteranos")
S_(L1(110), 1570, "land_meseta_3", cam=C("wide", "push", "low"), kinds=("coselete",), under=blk(360, 880, 10, 6, 330, "coselete", pk=(w(110, "unido"),)), name="r_unido")
S_(cut(111, "Esa disciplina"), 1570, "land_meseta_3@overcast", G("coselete", 3, 420, 230, 1000, 400, 1, "hit", 136, at={"each": [0.2, 0.7, 1.1]}) + G("pica_seca", 3, 1080, 230, 1010, 400, 1, "go", 30, route=[(1080, 1010), (2300, 1010)], run=True, post=nopost), cam=C("wide", "handheld"), over=bfx(22), under=fallen(5, 4, 300, 1100), look=DUST, name="r_rompia")
S_(L1(111), 1570, "land_meseta_2@golden", [N(K("coselete", 130), 420, 1030, 520, 1, "bote", view="front34", t1=w(111, "convertía", dt=-0.6), t2=w(111, "convertía"), t3=w(111, "palo"), t4=w(111, "arma"))], cam=C("wide", "push", "low"), look=WDUST, gags=[("shake", wt(111, "temible"), 0.3, 7)], name="r_temible")

# =================================================================== 112–123  el idioma, Flandes, Rocroi
S_(L1(112), NOW, "parch", top=[book("P", [("pica", w(112, "pica")), ("pica seca", w(112, "grande")), ("…a vivir", w(112, "vivir")), ("en el idioma español", w(112, "idioma"))])], look=PAP, name="i_idioma")
S_(L1(113), NOW, "estudio", [N("publica", 700, 1030, 540, 1, "address", view="front"), N("publico", 1240, 1030, 550, -1, "nod", view="front")], cam=C("full", "push"), key="interior", look=HALL, top=[bt(["«poner una pica en Flandes»"], w(113, "poner"), 70, 150)], name="i_expresion")
S_(L1(114), 1590, "flandes", [N(K("pica_seca", 40), 900, 1000, 440, 1, "alto")], cam=C("full", "push", "low", (0.5, 0.45)), stamps=[(["algo muy difícil"], wt(114, "especial"), 960, 150, 58)], gags=[("sfx", wt(114, "conseguir"), "file:thud", 0.35)], name="i_dificil")
S_(L1(115), 1600, ("map", "flandes11"), cam=C("wide", "push"), over=[pole(948, 300, 948, 60, w(115, "Flandes"), 0.5, 10), pls(948, 300, w(115, "Flandes"))], stamps=[(["1568"], wt(115, "1568"), 620, 950, 64), (["1648"], wt(115, "1648"), 1300, 950, 64)], look=PAP, name="i_flandes")
S_(L1(116), NOW, "parch", top=[cite([("«…pudiendo arrastrar una pica en Flandes", a0(116, 0.1)), ("y asaltar al más torreado castillo", a0(116, 0.7)), ("de enemigos…»", a0(116, 1.2))], 56), src("Jerónimo de Alcalá Yáñez, «El donado hablador Alonso», 2.ª parte", "1626 · citado por el Diccionario histórico de la RAE", w(116, "1626", dt=-0.5))], look=PAP, name="i_1626")
S_(L1(117), 1580, "patio", [N(K("pica_seca", 44), 260, 1030, 420, 1, "go", route=[(260, 1030), (1700, 1030)], per=0.9, post=nopost)] + G("coselete", 5, 420, 270, 930, 360, 1, "alto", 140, dg=0), cam=C("wide", "handheld"), stamps=[(["«pasar por las picas»"], wt(117, "pasar por"), 960, 150, 58)], top=[src("Documentada hacia 1550: Alonso de Santa Cruz, «Crónica del emperador Carlos V»", "según el Diccionario histórico de la RAE", w(117, "pasar por"))], name="i_pasar")
S_(L1(118), 1580, "patio", [N(K("pica_seca", 46), 560, 1020, 470, 1, "carry_stone"), N(K("pica_seca", 47), 1200, 1020, 460, -1, "lift_stone")], cam=C("wide", "push"), stamps=[(["«a pica seca»"], wt(118, "a pica seca"), 960, 150, 58)], top=[lab(960, 330, "sin recompensa", w(118, "sin recibir"), 48), src("«…con trabajo y sin utilidad o graduación»", "Diccionario de autoridades, RAE, 1737", w(118, "trabajar"))], name="i_seca")
S_(L1(119), 1580, "land_sierra_1@overcast", G("pica_seca", 4, 80, 250, 1000, 420, 1, "go", 50, route=[(80, 1000), (900, 1000)], per=1.5), cam=C("wide", "pan_r"), name="i_duro")
S_(cut(120, "El 19"), 1643, "rocroi@sunset", cam=C("extreme_wide", "push"), under=[pole(960, 1010, 960, 330, None, 1, 10)], look=WARM, name="x_eterna")
S_(cut(120, "al norte"), 1643, "parch", top=[calendar(19, "MAYO", 0.05, "1643"), lab(960, 880, "Rocroi", w(120, "Rocroi"), 76)], look=PAP, name="x_fecha")
S_(cut(120, "un ejército"), 1643, ("map", "flandes11"), cam=C("medium", "push", None, (0.5, 0.55)), over=[pls(988, 601, Ab(cut(120, "al norte")))], look=PAP, name="x_mapa")
S_(cut(120, "derrotó"), 1643, "campo_fr", [Rider("enghien", 960, 1000, 470, 1, "stand", weapon="rapier", hcol="white", speed=0)], cam=C("full", "push", "low", (0.5, 0.48)), tags=[("Duque de Enghien", "21 años", wt(120, "duque") - 0.2)], name="x_enghien")
S_(L1(120), 1643, "rocroi_llano", R_("coracero_fr", 4, -500, 420, 1000, 390, 1, "gallop", 460, 3, weapon="pistol"), cam=C("wide", "handheld"), over=bfx(24), look=DUST, gags=[("sfx", wt(120, "derrotó"), "synth:steps:3.0", 0.4)], name="x_derrota")
S_(cut(121, "pero los tercios"), 1643, "rocroi_llano@overcast", G("valon", 5, 900, 190, 1000, 390, -1, "go", 5, route=[(900, 1000), (-700, 1000)], run=True), cam=C("wide", "pan_l"), look=DUST, name="x_huyen")
S_(cut(121, "resistiendo"), 1643, "rocroi@overcast", cam=C("wide", "push", "high", (0.5, 0.62)), kinds=("piquero43", "mosquetero", "fontaine"), under=sq(fontaine=True, h=180), look=DUST, name="x_cuadro")
S_(L1(121), 1643, "rocroi@overcast", R_("coracero_fr", 4, -700, 420, 1050, 310, 1, "gallop", 420, 8, weapon="pistol", fall_at={"each": [None, None, 1.6, None]}), cam=C("wide", "handheld", "dutch", (0.5, 0.6)), kinds=("piquero43", "mosquetero"), under=sq(h=170, cy=780), over=bfx(26), look=DUST, gags=gun(wt(121, "resistiendo"), wt(121, "carga"), wt(121, "otra")) + [("shake", wt(121, "carga"), 0.5, 10)], name="x_cargas")
S_(L1(122), 1643, "rocroi@sunset", cam=C("extreme_wide", "pull"), kinds=("piquero43", "mosquetero"), under=sq(gaps=lambda t: 0.06 * t, h=150, cy=820, w=1100, depth=250, fire=False), look=WARM, stamps=[(["más de un siglo"], wt(122, "más de un"), 960, 150, 56)], name="x_mito")
host(L1(123), name="host_rocroi")

# =================================================================== 124–130  la bayoneta, 1704
S_(cut(124, "sino"), 1695, "land_meseta_3@overcast", G("piquero99", 4, 320, 180, 1010, 430, 1, "recibe", 20, ang={"each": [17, 18, 19, 18]}), cam=C("wide", "handheld", "low"), over=bfx(30), look=DUST, name="y_golpe")
S_(L1(124), NOW, "parch", cam=C("wide", "push"), top=[bayonet_gfx(), bt(["un invento"], w(124, "invento"), 84, 260)], look=PAP, name="y_invento")
S_(cut(125, "un cuchillo"), 1695, "land_meseta_3", G("fusilero_eu", 5, 300, 320, 1010, 450, 1, "idle", 1), cam=C("wide", "push"), stamps=[(["finales del siglo XVII"], wt(125, "finales"), 960, 150, 52)], top=[lab(960, 290, "la bayoneta", w(125, "bayoneta"), 64)], name="y_ejercitos")
S_(L1(125), 1695, "parch", cam=C("wide", None), top=[bayonet_gfx((w(125, "encajaba", dt=-0.2), w(125, "boca")))], look=PAP, gags=[("sfx", wt(125, "boca") + 0.2, "file:click", 0.5)], name="y_encaja")
S_(L1(126), 1700, "land_meseta_3", G("fusilero_eu", 5, 260, 280, 1010, 450, 1, "bayoneta", 8, at=w(126, "convertirse")), cam=C("wide", "push", "low"), top=[lab(960, 230, "tirador → piquero", w(126, "piquero"), 60)], name="y_convertirse")
S_(L1(127), 1703, "land_meseta_3@overcast", [N(K("piquero99", 1), 700, 1010, 470, 1, "idle", brow="sad", wp=""), N(K("piquero99", 2), 1180, 1010, 460, -1, "look_far", post=nopost)], cam=C("full", "push"), under=fallen(5, 6, 420, 900, 1020), name="y_falta")
S_(L1(128), 1704, "sala", [N("felipe5", 960, 1040, 580, 1, "idle", view="front34")], cam=C("medium", "push", None, (0.5, 0.5)), key="interior", look=WARM, tags=[("Felipe V", "la nueva dinastía: Borbón", wt(128, "nueva") - 0.3)], name="y_felipe")
S_(cut(129, "siguiendo"), 1704, "patio", G("piquero99", 5, 340, 310, 1020, 440, 1, "idle", 6), cam=C("wide", "push"), stamps=[(["1704"], wt(129, "1704"), 960, 150, 70)], name="y_viejos")
S_(L1(129), 1704, "patio", G("fusilero04", 6, 220, 290, 1020, 440, 1, "idle", 1), cam=C("wide", "pan_r"), stamps=[(["regimientos"], wt(129, "regimientos"), 960, 150, 66)], gags=[("punch", wt(129, "regimientos"), 0.06)], name="y_regimientos")
S_(L1(130), 1704, "land_meseta_2@sunset", [N(K("piquero99", 12), 620, 1010, 450, 1, "go", route=[(620, 1010), (1500, 1010)], per=1.5, post=nopost)], cam=C("wide", "pull"), under=[fallen(4, 8, 150, 420, 1020)], look=WARM, name="y_retira")

# =================================================================== 131–139  cierre
S_(cut(131, "recuerda"), [NOW, 1570], "museo_cuadro", [N("publica", 560, 1050, 330, 1, "idle", view="back"), N("publico", 800, 1050, 340, 1, "idle", view="back"), N("host", 1370, 1050, 350, -1, "present", view="front")], cam=C("wide", "push"), key="interior", kinds=("coselete",), under=canvas, look=HALL, name="z_cuadro")
host(L1(131), name="host_recuerda")
S_(L1(132), 1570, "land_meseta_2@golden", [N(K("coselete", 150), 300, 1020, 440, 1, "alto", t_in=w(132, "hierro", dt=-0.15)), N(K("arcabucero36", 60), 700, 1020, 440, 1, "descarga", fires=[w(132, "pólvora", dt=0.15)], t_in=w(132, "pólvora", dt=-0.25)), N(K("coselete", 151), 1260, 1020, 440, 1, "portrait", view="front", t_in=w(132, "entrenamiento", dt=-0.1)), N(K("pica_seca", 60), 1600, 1020, 430, 1, "portrait", view="front", t_in=w(132, "hombres", dt=-0.2))], cam=C("wide", "push"), top=[lab(300, 230, "hierro", w(132, "hierro"), 54, box=True), lab(740, 230, "pólvora", w(132, "pólvora"), 54, box=True), lab(1220, 230, "entrenamiento", w(132, "entrenamiento"), 50, box=True), lab(1660, 230, "hombres", w(132, "hombres"), 54, box=True)], look=WDUST, gags=gun(wt(132, "pólvora") + 0.15), name="z_sistema")
S_(L1(133), 1550, "land_meseta_2", R_("gendarme", 2, 300, 340, 1010, 420, 1, "rear", 0, 70, weapon="lance") + G("coselete", 4, 1430, 130, 1010, 430, -1, "guardia", 154), cam=C("wide", "handheld", "low"), look=DUST, gags=[("shake", wt(133, "temblar"), 0.7, 10)], name="z_temblar")
host(cut(134, "conocías"), size="close", name="host_pregunto")
S_(L1(134), NOW, "estudio", [N("host", 960, 1030, 560, 1, "point_cam", view="front")], cam=("medium", "push", None, PL.face_focus(960, 1030, 560, "medium")), key="interior", look=HALL, top=[bt(["¿«poner una pica en Flandes»?"], w(134, "poner"), 64, 940)], name="z_conocias")
S_(L1(135), NOW, "estudio", [N("publico", 720, 1030, 550, 1, "address", view="front"), N("publica", 1220, 1030, 540, -1, "nod", view="front")], cam=C("full", "push"), key="interior", look=HALL, name="z_otra")
S_(L1(136), NOW, "parch", top=lambda pen, t, D: [comment(pen, 960, 360 + k * 180, prog(t, 0.1 + k * 0.35, 0.4 + k * 0.35), k) for k in range(3)], look=PAP, name="z_comentarios")
S_(L1(137), NOW, "estudio", [N("host", 700, 1030, 560, 1, "wave_cam", view="front"), N("publica", 1290, 1030, 540, -1, "wave_cam", view="front")], cam=C("full", "push"), key="interior", look=HALL, over=[heart(1000, 640, 80, w(137, "me gusta"))], name="z_gusta")
S_(cut(138, "aquí tienes"), 1525, "parque_abierto@overcast", [N("francisco_helm", 1180, 1000, 480, -1, "kneel_up"), N("urbieta", 420, 1010, 450, 1, "guardia"), N("davila", 760, 1020, 450, 1, "point")], cam=C("wide", "push", "low"), look=DUST, stamps=[(["Pavía, 1525"], wt(138, "Pavía"), 960, 150, 60)], name="z_pavia")
host(L1(138), "present", name="host_video")
S_(TOTAL_VO + 1.4, 1570, "land_meseta_2@sunset", cam=C("wide", "pull", "low"), kinds=("coselete",), under=blk(380, 900, 10, 5, 330, "coselete"), top=[bt(["LOS TERCIOS"], w(139, "Los Tercios"), 110, 220)], look=WDUST, name="fin")
SHOTS = S


# ------------------------------------------------------------------ assembly
def _wrap(fn, look, seed, gags=(), start=0.0):
    mood, atm = look
    def f(t, D):
        img = fn(t, D)
        if mood in ("day", "warm", "night", "candle"):
            img = scenery.enhance(img, t, ("warmin" if getattr(fn, "key", "") == "interior" else "warmout") if mood == "warm" else mood, atm, seed)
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
    sheet.save(os.path.join(HERE, "qc", f"ep11_{part}.jpg"), quality=86)


def mux():
    import audio9
    lst = os.path.join(BUILD, "segs_all.txt")
    with open(lst, "w") as f:
        for s in SC: f.write(f"file '{s['id']}.mp4'\n")
    wav = os.path.join(BUILD, "mix_all.wav"); audio9.build(wav, SC, TOTAL)
    out = os.path.join(EP, "11_EXPORT", "EP011_la_pica_v01.mp4"); tmp = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", "acompressor=threshold=0.25:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.8:level=false",
                    "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-shortest", tmp], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-c", "copy", "-movflags", "+faststart", out], check=True)
    os.remove(tmp); print("done", out, round(TOTAL, 2))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "list"
    bad = cast11.check(YEARS)
    if bad: print("COSTUME ERRORS:"); [print("  ", b) for b in bad]
    if mode == "check": print(len(SC), "shots;", "costume errors:", len(bad), "; shots under 0.7 s:", [(s["name"], round(s["D"], 2)) for s in SC if s["D"] < 0.7])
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
