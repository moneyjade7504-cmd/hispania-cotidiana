# -*- coding: utf-8 -*-
"""v7 (EP010 Rocroi) — mass formations and the tactical battle diagram.

square(pen, t, cx, cy, w, depth, h, ...)  the tercio square seen from a raised camera: hundreds of soldiers from cached
    sprites (rendered once with the real rig, any outfit), outer ranks with pikes levelled outward, inner ranks a forest of
    upright pikes, musketeer sleeves at the four corners firing in turn (flash + smoke), banners in the centre;
    gaps=0..1 opens holes (artillery), hold=True keeps pikes down.
block(pen, t, x, y, cols, rows, h, kind, d, ...)  a rectangular unit (marching or standing) from the same sprites.
diagram(units, labels, t)  tactical map on parchment: terrain (woods, marsh, the fortress), unit symbols that move by
    keyframes, animated arrows; returns an RGB frame. units: dict(side='es'|'fr', kind='inf'|'cav'|'art', keys=[(t, x, y)],
    w, h, label, fade=(t0, t1) to vanish when routed).
"""
import math, random, functools
from PIL import Image
from ink import Pen, W, H, SS, lerp, clamp, ease_io, ease_out
from civil import civ, pose, OUT, shade
import cast43, cast11, ren

_SPR = {}


def sprite(who, view, h, d=1, act_pose=None, weapon=None, key="day"):
    """render one soldier once with the real rig and cache the cropped RGBA (at SS scale)"""
    k = (who, view, int(h), d, weapon, key, str(act_pose))
    if k in _SPR: return _SPR[k]
    p = Pen(); P = pose(**(act_pose or {}))
    o = civ(p, who, P, W / 2, H - 40, h, d, key=key, view=view)
    if weapon == "musket": ren.musket(p, o["handN"], 104, h, d, lit=False)
    im = p.img; bb = im.getbbox(); spr = im.crop(bb)
    foot = ((W / 2) * SS - bb[0], (H - 40) * SS - bb[1])   # anchor: ground point in sprite px
    _SPR[k] = (spr, foot); return _SPR[k]


def _paste(pen, spr, foot, x, g):
    pen.img.alpha_composite(spr, (int(x * SS - foot[0]), int(g * SS - foot[1]))) if 0 <= int(x * SS - foot[0]) and 0 <= int(g * SS - foot[1]) else _paste_clip(pen, spr, foot, x, g)


def _paste_clip(pen, spr, foot, x, g):
    X, Y = int(x * SS - foot[0]), int(g * SS - foot[1])
    sx, sy = max(0, -X), max(0, -Y)
    if sx >= spr.width or sy >= spr.height: return
    pen.img.alpha_composite(spr, (max(0, X), max(0, Y)), (sx, sy))


POOL_ES = [("piquero43", i) for i in range(6)]
POOL_MU = [("mosquetero", i) for i in range(6)]


def square(pen, t, cx, cy, w, depth, h, gaps=0.0, hold=True, fire=True, seed=7, side="es", banners=True, centre=None, key="day", pike_kind=None, shot_kind=None, erizo=None):
    """cx, cy: centre of the square on screen; w: front width px; depth: screen height of the square (raised view)"""
    r = random.Random(seed)
    n = 11                       # men per side of the grid
    pools = (POOL_ES if side == "es" else [("piquero_fr", i) for i in range(6)])
    if pike_kind: pools = [(pike_kind, i) for i in range(6)]
    mus = [(shot_kind, i) for i in range(6)] if shot_kind else (POOL_MU if side == "es" else [("mosquetero_fr", i) for i in range(6)])
    cells = []
    for iy in range(n):
        v = iy / (n - 1)        # 0 = far edge, 1 = near edge
        for ix in range(n):
            u = ix / (n - 1)
            corner = (ix < 3 or ix > n - 4) and (iy < 3 or iy > n - 4)
            outer = ix in (0, n - 1) or iy in (0, n - 1)
            if r.random() < gaps and not corner and 0 < ix < n - 1: continue
            cells.append((iy, ix, u, v, corner, outer))
    cells.sort(key=lambda c: c[3])
    for iy, ix, u, v, corner, outer in cells:
        s = lerp(0.72, 1.0, v); hh = h * s
        sw = w * lerp(0.82, 1.0, v)
        x = cx + (u - 0.5) * sw + r.uniform(-3, 3); g = cy + (v - 0.5) * depth
        # facing: toward the nearest edge
        dl, dr_, df, db = u, 1 - u, 1 - v, v
        m = min(dl, dr_, df, db)
        if m == df: view, d = "front", 1
        elif m == db: view, d = "back", 1
        elif m == dl: view, d = "side", -1
        else: view, d = "side", 1
        hq = round(hh / 20) * 20
        if corner:   # musketeer sleeves
            kind, i = mus[(ix * 7 + iy) % len(mus)]
            who = cast11.make(kind, i)
            spr, foot = sprite(who, view if view != "back" else "back34", hq, d, key=key)
            _paste(pen, spr, foot, x, g)
            if fire:
                ph = (t * 0.7 + (ix * 0.37 + iy * 0.61)) % 2.6
                if ph < 0.5 and r.random() < 0.6:
                    fx = x + (-1 if dl < dr_ else 1) * hh * 0.25; fy = g - hh * 0.62
                    k_ = ph / 0.5
                    pen.ellipse(fx, fy, hh * 0.08 * (1 - k_) + 2, hh * 0.06 * (1 - k_) + 2, fill=(255, 226, 140, int(230 * (1 - k_))), outline=None, w=0)
                    pen.ellipse(fx + (-1 if dl < dr_ else 1) * hh * 0.2 * k_, fy - hh * 0.1 * k_, hh * (0.10 + 0.2 * k_), hh * (0.08 + 0.15 * k_), fill=(230, 226, 218, int(160 * (1 - k_))), outline=None, w=0)
            continue
        kind, i = pools[(ix * 5 + iy * 3) % len(pools)]
        who = cast11.make(kind, i)
        spr, foot = sprite(who, view if view != "back" else "back34", hq, d, act_pose=dict(armN=(70, 40), armF=(60, 40)) if outer else dict(armN=(24, 70)), key=key)
        _paste(pen, spr, foot, x, g)
        lw = max(1.5, hh * 0.008)
        sh = (x, g - hh * 0.62)
        bob = math.sin(t * 2.0 + ix + iy) * hh * 0.01
        ez = 1.0 if erizo is None else erizo(t)   # v9: the hedgehog closing: pikes swing down from vertical
        if outer and hold:   # levelled pike pointing outward (foreshortened toward/away from camera)
            if view == "front": tip = (x + (u - 0.5) * hh * 1.6, sh[1] + hh * 0.30 + bob)   # toward the camera: splayed, foreshortened
            elif view == "back": tip = (x + (u - 0.5) * hh * 0.4, g - hh * 1.0 + bob)
            else: tip = (x + d * hh * 1.25, sh[1] + hh * 0.05 + bob)
            if erizo is not None:   # longer, splayed pikes so the hedgehog reads at once
                if view == "front": tip = (x + (u - 0.5) * hh * 3.4, g + hh * 0.34 + bob)
                elif view == "side": tip = (x + d * hh * 1.7, sh[1] - hh * 0.04 + bob)
                lw *= 1.9
            if ez < 1: tip = (lerp(x + hh * 0.04, tip[0], ez), lerp(g - hh * 1.8, tip[1], ez * ez))
            pen.line([sh, tip], OUT, lw * 2.2); pen.line([sh, tip], ren.WOOD, lw * 1.1)
            pen.ellipse(tip[0], tip[1], lw * 1.4, lw * 1.4, fill=ren.STEEL, outline=None, w=0)
        else:                # upright pike: the "forest"
            top = (x + math.sin(t * 0.8 + ix * 0.7) * hh * 0.03, g - hh * 1.75 + bob)
            pen.line([(x + hh * 0.04, g - hh * 0.4), top], OUT, lw * 2.0); pen.line([(x + hh * 0.04, g - hh * 0.4), top], ren.WOOD, lw * 1.0)
    if banners:
        for k in range(3):
            bx = cx + (k - 1) * w * 0.18; by = cy + depth * 0.02
            ren.banner(pen, (bx, by), h * 0.9, t + k, "borgona" if side == "es" else "blanca", 1 if k != 1 else -1)
    if centre: centre(pen, t, cx, cy)


def block(pen, t, x, y, cols, rows, h, kind="piquero43", d=1, view="side", spacing=None, dy=None, march=False, pikes="up", seed=3, key="day", per=1.1):
    """rectangular unit; march=True walks it (planted-foot sprites alternate two frames)"""
    sp = spacing or h * 0.30; dy_ = dy or h * 0.12
    for rr in range(rows):
        for c in range(cols):
            who = cast11.make(kind, (rr * cols + c + seed) % 7)
            s = 1.0 - (rows - 1 - rr) * 0.04; hh = round(h * s / 20) * 20
            xx = x + c * sp * d + rr * sp * 0.25 * d; gg = y + rr * dy_
            ph = 0
            if march:
                q = (t / per + c * 0.13 + rr * 0.31) % 1.0; ph = 1 if q < 0.5 else 2
            P = dict(legs=((0.10, 0.0), (-0.10, 0.0)) if ph == 1 else (((-0.06, 0.03), (0.08, 0.0)) if ph == 2 else None))
            spr, foot = sprite(who, view(rr, c) if callable(view) else view, hh, d, act_pose=P, key=key)
            _paste(pen, spr, foot, xx, gg)
            if pikes and kind.startswith("piquero"):
                lw = max(1.5, hh * 0.008); hn = (xx + d * hh * 0.05, gg - hh * 0.45)
                tip = (hn[0] + d * (hh * 2.4 if pikes == "level" else hh * 0.15), hn[1] - (hh * 0.15 if pikes == "level" else hh * 1.9))
                pen.line([hn, tip], OUT, lw * 2.0); pen.line([hn, tip], ren.WOOD, lw * 1.0)


# ------------------------------------------------------------------ tactical diagram
PARCH = (232, 218, 182)


@functools.lru_cache(maxsize=4)
def _diagram_base(seed=3):
    from b01 import F
    p = Pen(); img = Image.new("RGB", (W, H), PARCH)
    r = random.Random(seed)
    for _ in range(900):   # paper fibre
        x, y = r.uniform(0, W), r.uniform(0, H); p.line([(x, y), (x + r.uniform(-14, 14), y + r.uniform(-3, 3))], (210, 192, 150, 70), 2)
    for (x0, y0, x1, y1) in ((60, 120, 520, 330), (1500, 470, 1880, 640)):   # woods (NW; the ambush wood on the French flank)
        for _ in range(140):
            x, y = r.uniform(x0, x1), r.uniform(y0, y1); p.ellipse(x, y, 16, 14, fill=(126, 140, 96), outline=(80, 92, 60), w=2)
    for (x0, y0, x1, y1) in ((90, 640, 600, 900), (1320, 680, 1860, 940)):   # marsh
        for _ in range(80):
            x, y = r.uniform(x0, x1), r.uniform(y0, y1); p.line([(x - 18, y), (x + 18, y)], (110, 140, 160), 3); p.line([(x - 6, y - 10), (x - 4, y)], (90, 110, 70), 2)
    # Rocroi: a star fort at the top centre
    cx, cy, R_ = 960, 120, 70
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5; rr = R_ if k % 2 == 0 else R_ * 0.55; pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    p.poly(pts, fill=(196, 170, 130), outline=OUT, w=4)
    p.text((cx, cy + R_ + 30), "ROCROI", F("BOOKOSB.TTF", 34), fill=(70, 40, 28))
    p.text((W - 120, H - 50), "N ↑", F("BOOKOSB.TTF", 30), fill=(70, 40, 28))
    for i in range(1, 5): p.line([(0, i * H / 5), (W, i * H / 5)], (210, 194, 156, 60), 1)
    img = img.convert("RGBA"); img.alpha_composite(p.img.resize((W, H))); return img.convert("RGB")


def _unit(p, x, y, w, h, side, kind, a=255, ang=0.0):
    col = (176, 40, 36) if side == "es" else (44, 72, 150)
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    R = lambda px, py: (x + px * ca - py * sa, y + px * sa + py * ca)
    box = [R(-w / 2, -h / 2), R(w / 2, -h / 2), R(w / 2, h / 2), R(-w / 2, h / 2)]
    p.poly(box, fill=col + (int(a * 0.85),), outline=OUT + (a,), w=4)
    lc = (250, 244, 230, a)
    if kind == "inf": p.line([box[0], box[2]], lc, 4); p.line([box[1], box[3]], lc, 4)
    elif kind == "cav": p.line([box[3], box[1]], lc, 5)
    elif kind == "art": p.ellipse(x, y, h * 0.22, h * 0.22, fill=lc, outline=None, w=0)
    elif kind == "sq":   # the square: a hollow box
        p.poly([R(-w / 2 + 12, -h / 2 + 12), R(w / 2 - 12, -h / 2 + 12), R(w / 2 - 12, h / 2 - 12), R(-w / 2 + 12, h / 2 - 12)], fill=PARCH + (a,), outline=lc, w=3)


def _key(keys, t):
    if t <= keys[0][0]: return keys[0][1:]
    for (t0, *a), (t1, *b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            u = ease_io((t - t0) / max(1e-6, t1 - t0)); return tuple(lerp(p, q, u) for p, q in zip(a, b))
    return keys[-1][1:]


def diagram(units, t, arrows=(), labels=(), title=None):
    from b01 import F
    img = _diagram_base().convert("RGBA"); p = Pen()
    for ar in arrows:   # (pts, t0, t1, side)
        pts, t0, t1, side = ar; u = ease_io(clamp((t - t0) / max(1e-6, t1 - t0)))
        if u <= 0: continue
        col = (176, 40, 36) if side == "es" else (44, 72, 150)
        L = [0.0]
        for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        tot = L[-1] * u; seg = [pts[0]]
        for i in range(1, len(pts)):
            if L[i] <= tot: seg.append(pts[i])
            else:
                k = (tot - L[i - 1]) / max(1e-6, L[i] - L[i - 1]); seg.append((lerp(pts[i - 1][0], pts[i][0], k), lerp(pts[i - 1][1], pts[i][1], k))); break
        p.line(seg, (250, 240, 214), 16); p.line(seg, col, 9)
        if len(seg) > 1:
            e, q = seg[-1], seg[-2]; an = math.atan2(e[1] - q[1], e[0] - q[0])
            p.poly([(e[0] + math.cos(an) * 30, e[1] + math.sin(an) * 30), (e[0] + math.cos(an + 2.5) * 26, e[1] + math.sin(an + 2.5) * 26), (e[0] + math.cos(an - 2.5) * 26, e[1] + math.sin(an - 2.5) * 26)],
                   fill=col, outline=OUT, w=3)
    for un in units:
        x, y = _key(un["keys"], t)[:2]; ang = _key(un["keys"], t)[2] if len(un["keys"][0]) > 3 else 0.0
        a = 255
        if un.get("fade"): a = int(255 * (1 - clamp((t - un["fade"][0]) / max(1e-6, un["fade"][1] - un["fade"][0]))))
        if a <= 0: continue
        _unit(p, x, y, un.get("w", 150), un.get("h", 60), un["side"], un["kind"], a, ang)
        if un.get("label"):
            if un.get("lab_r"): p.text((x + un.get("w", 150) / 2 + 16, y), un["label"], F("BOOKOSB.TTF", 26), fill=(60, 40, 28), anchor="lm", alpha=a, stroke=3, stroke_fill=(240, 228, 196))
            else: p.text((x, y - un.get("h", 60) / 2 - 22), un["label"], F("BOOKOSB.TTF", 26), fill=(60, 40, 28), alpha=a, stroke=3, stroke_fill=(240, 228, 196))
    for (x, y, s, at, size) in labels:
        u = clamp((t - at) * 2.5)
        if u > 0: p.text((x, y), s, F("BOOKOSB.TTF", size), fill=(70, 40, 28), alpha=255 * u, stroke=4, stroke_fill=(240, 228, 196))
    if title: p.text((960, H - 70), title, F("BOOKOSBI.TTF", 40), fill=(90, 50, 34))
    img.alpha_composite(p.img.resize((W, H))); return img.convert("RGB")
