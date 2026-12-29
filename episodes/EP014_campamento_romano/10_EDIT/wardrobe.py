# -*- coding: utf-8 -*-
"""Wardrobe v1 — costume upgrade for the civil (side) and civil8 (turnaround) rigs.

Everything is drawn INSIDE the garment polygons (clipped, slightly inset so the ink line stays clean):
  * fabric pattern   sp["pattern"]   stripes_v | stripes_h | check | tartan | dots | diamond | plain
                     sp["pattern_col"] (default: darker/lighter shade of the cloth), sp["pattern_k"] scale
  * hem border       sp["border"]    zigzag | meander | dots | double | None   (sp["border_col"])
  * volume           soft gradient: darker toward the hem and the side away from the light
  * folds            curved fold lines + highlights from the belt to the hem (seeded per character)
  * wear             sp["worn"] = 0..1 : dusty hem, frayed edge
  * cloak pattern    sp["cloak_pattern"] (same kinds) for mantles / sagum
  * auto variety     sp["pattern"] == "auto" (default for generated villagers num*/vil*): picked from the
                     character's seed with era-safe kinds (no patterns on mail, toga or armour)
WARDROBE["on"] = False turns the whole upgrade off (plain v02 look).
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ink import SS, mix

WARDROBE = {"on": True, "folds": True, "volume": True}
OUT = (66, 42, 30)


def _shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c[:3])


def _seed(sp):
    return sum(int(v) for v in sp.get("cloth", (0, 0, 0))[:3]) * 7 + int(sp.get("age", 30)) * 13 + len(str(sp.get("head", "")))


def _clip(pen, polys, draw_fn, inset=0.0, ymax=None):
    """run draw_fn(d, ox, oy, bbox) on a scratch layer and composite it, clipped to the union of polys (frame coords)."""
    P = [[(x * SS, y * SS) for x, y in poly] for poly in polys if poly and len(poly) >= 3]
    if not P: return
    xs = [p[0] for q in P for p in q]; ys = [p[1] for q in P for p in q]
    x0 = int(max(0, min(xs) - 2)); y0 = int(max(0, min(ys) - 2)); x1 = int(min(pen.img.width, max(xs) + 3)); y1 = int(min(pen.img.height, max(ys) + 3))
    if x1 - x0 < 4 or y1 - y0 < 4: return
    m = Image.new("L", (x1 - x0, y1 - y0), 0); md = ImageDraw.Draw(m)
    for q in P: md.polygon([(x - x0, y - y0) for x, y in q], fill=255)
    k = int(inset * SS) * 2 + 1
    if k >= 3: m = m.filter(ImageFilter.MinFilter(k))
    if ymax is not None:   # restrict to the part above ymax (frame px), e.g. a vest over the torso only
        cut = int(ymax * SS) - y0
        if cut < m.height: ImageDraw.Draw(m).rectangle([0, max(0, cut), m.width, m.height], fill=0)
    lay = Image.new("RGBA", m.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    draw_fn(d, -x0, -y0, (x0 / SS, y0 / SS, x1 / SS, y1 / SS))
    a = np.minimum(np.asarray(lay.getchannel("A")), np.asarray(m)); lay.putalpha(Image.fromarray(a))
    pen.img.alpha_composite(lay, (x0, y0))


def _pattern(kind, col, alt, h, k, seed):
    """returns draw_fn painting a repeating pattern over the clip box"""
    step = max(4.0, h * 0.034 * k)
    def fn(d, ox, oy, bb):
        X0, Y0, X1, Y1 = bb; S = lambda x, y: (x * SS + ox, y * SS + oy)
        a1 = col + (150,); a2 = alt + (110,)
        if kind in ("stripes_v", "stripes_h"):
            n = int(((X1 - X0) if kind == "stripes_v" else (Y1 - Y0)) / step) + 2
            for i in range(n):
                if kind == "stripes_v":
                    x = X0 + i * step; d.rectangle([*S(x, Y0), *S(x + step * 0.42, Y1)], fill=a1)
                    d.line([S(x + step * 0.7, Y0), S(x + step * 0.7, Y1)], fill=a2, width=max(1, int(SS * h * 0.003)))
                else:
                    y = Y0 + i * step; d.rectangle([*S(X0, y), *S(X1, y + step * 0.42)], fill=a1)
        elif kind in ("check", "tartan"):
            st = step * 1.5
            for i in range(int((X1 - X0) / st) + 2):
                x = X0 + i * st; d.rectangle([*S(x, Y0), *S(x + st * 0.45, Y1)], fill=col + (78,))
            for j in range(int((Y1 - Y0) / st) + 2):
                y = Y0 + j * st; d.rectangle([*S(X0, y), *S(X1, y + st * 0.45)], fill=col + (78,))
            if kind == "tartan":
                w_ = max(1, int(SS * h * 0.0028))
                for i in range(int((X1 - X0) / st) + 2): d.line([S(X0 + i * st + st * 0.72, Y0), S(X0 + i * st + st * 0.72, Y1)], fill=alt + (170,), width=w_)
                for j in range(int((Y1 - Y0) / st) + 2): d.line([S(X0, Y0 + j * st + st * 0.72), S(X1, Y0 + j * st + st * 0.72)], fill=alt + (170,), width=w_)
        elif kind == "dots":
            r = step * 0.14
            for j in range(int((Y1 - Y0) / step) + 2):
                for i in range(int((X1 - X0) / step) + 2):
                    cx = X0 + i * step + (j % 2) * step * 0.5; cy = Y0 + j * step
                    d.ellipse([*S(cx - r, cy - r), *S(cx + r, cy + r)], fill=a1)
        elif kind == "diamond":
            st = step * 1.4; w_ = max(1, int(SS * h * 0.0035)); n = int((X1 - X0 + Y1 - Y0) / st) + 2
            for i in range(-n, n):
                x = X0 + i * st
                d.line([S(x, Y0), S(x + (Y1 - Y0), Y1)], fill=a1, width=w_); d.line([S(x, Y1), S(x + (Y1 - Y0), Y0)], fill=a1, width=w_)
    return fn


def _border(kind, col, h, hem_y, band):
    def fn(d, ox, oy, bb):
        X0, Y0, X1, Y1 = bb; S = lambda x, y: (x * SS + ox, y * SS + oy)
        ya, yb = hem_y - band, hem_y - band * 0.15
        d.rectangle([*S(X0, ya), *S(X1, yb)], fill=_shade(col, 0.55) + (90,))
        w_ = max(1, int(SS * h * 0.0035)); st = band * 1.1; ym = (ya + yb) / 2; amp = (yb - ya) * 0.32
        if kind == "zigzag":
            pts = [S(X0 + i * st / 2, ym + (amp if i % 2 else -amp)) for i in range(int((X1 - X0) / (st / 2)) + 2)]
            d.line(pts, fill=col + (235,), width=w_)
        elif kind == "meander":   # simplified Greek key
            x = X0
            while x < X1:
                q = [S(x, ym + amp), S(x, ym - amp), S(x + st * 0.6, ym - amp), S(x + st * 0.6, ym + amp * 0.2), S(x + st * 0.3, ym + amp * 0.2), S(x + st * 0.3, ym - amp * 0.3)]
                d.line(q, fill=col + (235,), width=w_); d.line([S(x, ym + amp), S(x + st, ym + amp)], fill=col + (235,), width=w_); x += st
        elif kind == "dots":
            r = amp * 0.6; x = X0 + st * 0.3
            while x < X1: d.ellipse([*S(x - r, ym - r), *S(x + r, ym + r)], fill=col + (235,)); x += st * 0.6
        elif kind == "double":
            d.line([S(X0, ym - amp), S(X1, ym - amp)], fill=col + (235,), width=w_); d.line([S(X0, ym + amp), S(X1, ym + amp)], fill=col + (235,), width=w_)
    return fn


def _volume(h, light_x, cloth):
    """darker toward the hem and on the side away from the light; faint weave grain"""
    def fn(d, ox, oy, bb):
        X0, Y0, X1, Y1 = bb; dark = _shade(cloth, 0.55)
        n = 14
        for i in range(n):   # bottom darkening
            u = i / n; y = Y0 + (Y1 - Y0) * (0.55 + 0.45 * u)
            d.rectangle([X0 * SS + ox, y * SS + oy, X1 * SS + ox, (y + (Y1 - Y0) * 0.45 / n + 1) * SS + oy], fill=dark + (int(4 + 34 * u),))
        for i in range(n):   # side away from the light
            u = i / n; xw = (X1 - X0) * 0.35
            x = (X0 + u * xw) if light_x > 0 else (X1 - u * xw)
            xa, xb = sorted((x, x + (xw / n + 1) * (1 if light_x > 0 else -1)))
            d.rectangle([xa * SS + ox, Y0 * SS + oy, xb * SS + ox, Y1 * SS + oy], fill=dark + (int(40 * (1 - u)),))
    return fn


def _folds(h, cloth, seed, belt_y, hem_y, sway=0.0):
    def fn(d, ox, oy, bb):
        X0, Y0, X1, Y1 = bb; r = random.Random(seed); S = lambda x, y: (x * SS + ox, y * SS + oy)
        dk = _shade(cloth, 0.62) + (120,); lt = _shade(cloth, 1.25) + (70,); w_ = max(1, int(SS * h * 0.0032))
        cx = (X0 + X1) / 2; wd = X1 - X0; top = max(Y0, belt_y)
        for i in range(r.randint(4, 6)):
            u = (i + 0.5) / 5.5 - 0.5; xa = cx + u * wd * 0.45 + r.uniform(-1, 1) * wd * 0.03
            xb = cx + u * wd * 0.92 + sway * 0.6 + r.uniform(-1, 1) * wd * 0.04
            ya = top + (hem_y - top) * r.uniform(0.05, 0.3); yb = hem_y - h * 0.01
            m = ((xa + xb) / 2 + r.uniform(-1, 1) * wd * 0.04, (ya + yb) / 2)
            d.line([S(xa, ya), S(*m), S(xb, yb)], fill=dk, width=w_, joint="curve")
            d.line([S(xa + h * 0.006, ya + h * 0.02), S(m[0] + h * 0.006, m[1]), S(xb + h * 0.006, yb - h * 0.01)], fill=lt, width=max(1, w_ // 2), joint="curve")
        # wavy hem shadow
        pts = [S(X0 + k * wd / 16, hem_y - h * 0.006 - (h * 0.006 if k % 2 else 0)) for k in range(17)]
        d.line(pts, fill=_shade(cloth, 0.6) + (110,), width=w_)
    return fn


def _wear(h, k, hem_y):
    def fn(d, ox, oy, bb):
        X0, Y0, X1, Y1 = bb
        for i in range(10):
            u = i / 10; y = hem_y - h * 0.09 * (1 - u)
            d.rectangle([X0 * SS + ox, y * SS + oy, X1 * SS + ox, (y + h * 0.01) * SS + oy], fill=(96, 78, 56, int(70 * k * u)))
    return fn


def _vest(kind, base, h, seed):
    """upper-body layer: scale | leather | fleece | linen | quilted"""
    def fn(d, ox, oy, bb):
        X0, Y0, X1, Y1 = bb; S = lambda x, y: (x * SS + ox, y * SS + oy); r = random.Random(seed)
        d.rectangle([*S(X0, Y0), *S(X1, Y1)], fill=base + (255,))
        w_ = max(1, int(SS * h * 0.0032)); dk = _shade(base, 0.62) + (230,); lt = _shade(base, 1.3) + (180,)
        if kind == "scale":
            st = h * 0.022
            for j in range(int((Y1 - Y0) / (st * 0.7)) + 2):
                for i in range(int((X1 - X0) / st) + 2):
                    cx = X0 + i * st + (j % 2) * st * 0.5; cy = Y0 + j * st * 0.7
                    d.chord([*S(cx - st * 0.5, cy - st * 0.4), *S(cx + st * 0.5, cy + st * 0.6)], 0, 180, fill=_shade(base, r.uniform(0.9, 1.1)) + (255,), outline=dk, width=w_)
                    d.arc([*S(cx - st * 0.35, cy - st * 0.25), *S(cx + st * 0.35, cy + st * 0.4)], 20, 160, fill=lt, width=max(1, w_ // 2))
        elif kind == "leather":
            d.rectangle([*S(X0, Y0), *S(X1, Y1)], outline=dk, width=w_ * 3)
            y = Y0 + h * 0.03
            while y < Y1:
                for i in range(int((X1 - X0) / (h * 0.03))): d.ellipse([*S(X0 + h * 0.012 + i * h * 0.03, y), *S(X0 + h * 0.02 + i * h * 0.03, y + h * 0.008)], fill=(200, 176, 120, 230))
                y += h * 0.06
            for i in range(3): d.line([S(X0, Y0 + (Y1 - Y0) * (0.3 + 0.25 * i)), S(X1, Y0 + (Y1 - Y0) * (0.3 + 0.25 * i))], fill=dk, width=w_)
        elif kind == "fleece":
            for _ in range(int((X1 - X0) * (Y1 - Y0) / (h * h * 0.0004)) + 20):
                x = r.uniform(X0, X1); y = r.uniform(Y0, Y1); rr = h * r.uniform(0.006, 0.011)
                d.arc([*S(x - rr, y - rr), *S(x + rr, y + rr)], r.uniform(0, 180), r.uniform(200, 360), fill=dk if r.random() < 0.5 else lt, width=w_)
        elif kind == "linen":
            n = 6
            for i in range(n):
                y = Y0 + (Y1 - Y0) * i / n; d.line([S(X0, y), S(X1, y)], fill=dk, width=w_)
            for i in range(int((X1 - X0) / (h * 0.03))): d.line([S(X0 + i * h * 0.03, Y1 - (Y1 - Y0) * 0.22), S(X0 + i * h * 0.03, Y1)], fill=dk, width=w_)   # pteruges strips
        elif kind == "quilted":
            st = h * 0.03; n = int((X1 - X0 + Y1 - Y0) / st) + 2
            for i in range(-n, n):
                x = X0 + i * st; d.line([S(x, Y0), S(x + (Y1 - Y0), Y1)], fill=dk, width=w_); d.line([S(x, Y1), S(x + (Y1 - Y0), Y0)], fill=dk, width=w_)
    return fn


AUTO_KINDS = ["plain", "plain", "plain", "stripes_v", "check", "tartan", "dots", "diamond", "stripes_h"]
AUTO_BORDERS = [None, None, "zigzag", "double", "dots", "meander"]


def resolve(sp):
    """pattern / border actually used for this character (auto picks are stable per character)"""
    pat = sp.get("pattern", "auto" if sp.get("_gen") else "plain")
    bor = sp.get("border", "auto" if sp.get("_gen") else None)
    if sp.get("mail") or sp.get("toga") or sp.get("cuirass"): pat = "plain" if pat == "auto" else pat
    r = random.Random(_seed(sp))
    if pat == "auto": pat = r.choice(AUTO_KINDS)
    if bor == "auto": bor = r.choice(AUTO_BORDERS)
    return pat, bor


def garment(pen, polys, sp, h, lw, tn, light_x=1, belt_y=None, hem_y=None, sway=0.0):
    """call right after the garment fill. belt_y / hem_y in frame px (estimated from the polygons if missing)."""
    if not WARDROBE["on"]: return
    cloth = tn(sp["cloth"]); seed = _seed(sp); inset = lw * 0.9
    ys = [p[1] for q in polys for p in q]; top, bot = min(ys), max(ys)
    belt_y = belt_y if belt_y is not None else top + (bot - top) * 0.32
    hem_y = hem_y if hem_y is not None else bot
    pat, bor = resolve(sp)
    if pat and pat != "plain":
        pc = tn(sp["pattern_col"]) if sp.get("pattern_col") else _shade(cloth, 0.72)
        alt = tn(sp["trim"]) if sp.get("trim") else _shade(cloth, 1.3)
        _clip(pen, polys, _pattern(pat, pc, alt, h, sp.get("pattern_k", 1.0), seed), inset)
    if WARDROBE["volume"]: _clip(pen, polys, _volume(h, light_x, cloth), inset)
    if WARDROBE["folds"] and sp.get("dress", "tunic") != "shirt": _clip(pen, polys, _folds(h, cloth, seed, belt_y, hem_y, sway), inset)
    if bor and sp.get("dress", "tunic") != "shirt":
        bc = tn(sp["border_col"]) if sp.get("border_col") else (tn(sp["trim"]) if sp.get("trim") else _shade(cloth, 1.45))
        _clip(pen, polys, _border(bor, bc, h, hem_y, h * 0.035), inset)
    if sp.get("worn"): _clip(pen, polys, _wear(h, float(sp["worn"]), hem_y), inset)
    if sp.get("vest"):   # armour / jerkin / sheepskin over the torso, down to just below the belt
        vb = tn(sp.get("vest_col", {"scale": (170, 150, 110), "leather": (120, 84, 56), "fleece": (224, 214, 190), "linen": (226, 216, 190), "quilted": (176, 156, 120)}[sp["vest"]]))
        _clip(pen, polys, _vest(sp["vest"], vb, h, seed), inset, ymax=belt_y + h * 0.05)


def cloak(pen, polys, sp, h, lw, tn, light_x=1):
    if not WARDROBE["on"] or not sp.get("cloak"): return
    ck = tn(sp["cloak"]); kind = sp.get("cloak_pattern")
    if kind is None and sp.get("_gen"):
        kind = random.Random(_seed(sp) + 5).choice(["plain", "plain", "tartan", "check", "stripes_v"])
    if kind and kind != "plain":
        _clip(pen, polys, _pattern(kind, _shade(ck, 0.7), _shade(ck, 1.35), h, 1.2, _seed(sp) + 5), lw * 0.9)
    _clip(pen, polys, _volume(h, light_x, ck), lw * 0.9)
