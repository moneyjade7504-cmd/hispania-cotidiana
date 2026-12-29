# -*- coding: utf-8 -*-
"""v10 — all acts in 8 directions (view= / turn=), pike 2.1 body heights on screen (ln=3.2 = true scale, 26 palmos).
v9 — handling the pike as the manuals describe it (Londoño 1568, Eguíluz): side view, both hands really on the shaft.
guardia   pike against the chest, left hand forward, right hand back, a stretch of shaft left behind as counterweight
          kw show=True with t_chest, t_left, t_right, t_butt (s in the shot): each part lights up as it is named
bote      the thrust: left foot (t1), right foot (t2), body leans (t3), hips drive (t4); without times it loops (per)
calar     pikes swing down from upright to level at `at` (s), kw dur        alto   upright, standing
recibe    braced to receive a charge: butt against the back foot, point low
"""
import math
from ink import lerp, clamp, ease_io
from civil import CAST, civ, pose, blink, breathe, OUT
import ren
ACTS = {"guardia", "bote", "calar", "alto", "recibe", "descarga", "bayoneta"}
LEN = 2.1; HOT = (236, 120, 40)


def _h(t, t0, dur): return ease_io(clamp((t - t0) / max(dur, 1e-3)))


TILT = 0.26          # raised camera: one h of depth toward the viewer drops this much on screen
YAW = {"side": 0.0, "front34": 45.0, "front": 90.0, "back34": -45.0, "back": -90.0}      # mirrored by d -> 8 directions
LAT = {"side": 0.0, "front34": 0.04, "front": 0.13, "back34": 0.05, "back": 0.13}          # right hand, out from the spine
SPLAY = {"side": 0.0, "front34": -4.0, "front": -24.0, "back34": -4.0, "back": -22.0}


def facing(k, d, t):
    """view among the 8 directions: view="front34" | turn=[(t, heading), ...] (0 = right, 90 = to the camera, 180 = left, 270 = away)"""
    if k.get("turn"):
        import motion8
        hd = k["turn"][0][1]
        for (ta, u), (tb, v) in zip(k["turn"], k["turn"][1:]):
            if t >= ta: hd = lerp(u, v, ease_io(clamp((t - ta) / max(tb - ta, 1e-3))))
        return motion8.view_of(hd)
    return k.get("view", "side"), d


def space(x, g, h, d, view, tilt=TILT):
    """body frame -> screen. f = forward, l = toward his right hand, u = up (all in body heights)"""
    c, s = math.cos(math.radians(YAW[view])), math.sin(math.radians(YAW[view]))
    P = lambda f, l, u: (x + d * (f * c - l * s) * h, g - u * h + (f * s + l * c) * h * tilt)
    P.depth = lambda f, l: f * s + l * c
    return P


def hands(P, view, d, right, left):
    """the rig names arms by side of the screen: give each one the hand that belongs to it"""
    if view in ("front", "back") and (d > 0) == (view == "front"): P["handN"], P["handF"] = left, right
    else: P["handN"], P["handF"] = right, left
    P["elbow_down"] = True
    if view == "back": P["arms_behind"] = True


def shaft3(pen, S, o, dr, h, ln, behind, hot=()):
    """pike through point o (body frame) along unit vector dr; thicker toward the camera; returns butt, right hand, tip"""
    at = lambda u: S(o[0] + dr[0] * u, o[1] + dr[1] * u, o[2] + dr[2] * u); wd = lambda u: max(1.5, h * 0.0065) * (1 + 0.30 * S.depth(o[0] + dr[0] * u, o[1] + dr[1] * u)); b, r, e = at(-behind), at(0), at(ln - behind)
    L_ = max(1e-6, math.hypot(e[0] - b[0], e[1] - b[1])); f = ((e[0] - b[0]) / L_, (e[1] - b[1]) / L_); n = (-f[1], f[0]); w0, w1 = max(1.2, wd(-behind)), max(1.2, wd(ln - behind))
    for k, c in ((1.5, OUT), (0.85, ren.WOOD)): pen.poly([(b[0] + n[0] * w0 * k, b[1] + n[1] * w0 * k), (e[0] + n[0] * w1 * k, e[1] + n[1] * w1 * k), (e[0] - n[0] * w1 * k, e[1] - n[1] * w1 * k), (b[0] - n[0] * w0 * k, b[1] - n[1] * w0 * k)], fill=c, outline=None)
    if "butt" in hot: pen.line([b, r], HOT, w0 * 2.4)
    z = w1 / max(1.5, h * 0.0065); hl = h * 0.10 * max(0.55, min(1.0, L_ / (ln * h))) * z; hw_ = h * 0.017 * z
    pen.poly([(e[0] + f[0] * hl, e[1] + f[1] * hl), (e[0] + n[0] * hw_, e[1] + n[1] * hw_), (e[0] - f[0] * hl * 0.45, e[1] - f[1] * hl * 0.45), (e[0] - n[0] * hw_, e[1] - n[1] * hw_)], fill=ren.STEEL, outline=OUT, w=max(1.2, w1 * 0.8))
    return b, r, e


def draw(hum, pen, t, D, key):
    if hum.act in ("descarga", "bayoneta"): return _gunner(hum, pen, t, key)
    k = hum.kw; h, d, g, a = hum.h, hum.d, hum.g, hum.act; x = hum.x; mov = 0.0
    if k.get("path"): dx, dy, mov = _along(k["path"], t); x += dx; g += dy      # [(t, dx, dy)] relative to the actor's place
    if k.get("slide"): x += k["slide"]["x"] * _h(t, k["slide"]["a"], 0.7)
    if k.get("hit_at") is not None and t >= k["hit_at"]:                          # struck on the word: drops the pike, goes down
        dx, dy, _ = _along(k["path"], k["hit_at"]) if k.get("path") else (0, 0, 0); x1, g1 = hum.x + dx, hum.g + dy
        from acts import Hum
        yy = g1 + h * 0.02
        for c_, w_ in ((OUT, 0.02), (ren.WOOD, 0.011)): pen.line([(x1 - d * h * 0.4, yy), (x1 + d * h * 1.5, yy - h * 0.05)], c_, h * w_)
        return Hum(hum.who, x1, g1, h, d, "hit", at=0.0, t0=k["hit_at"], view=facing(k, d, t)[0]).draw(pen, t, D, key)
    view, d = facing(k, d, t); yaw = math.radians(YAW[view]); ln = k.get("ln", LEN)
    sd = k.get("seed", 0.4); tt = max(0.0, t - k.get("t0", 0.0)); hot = set(); behind = k.get("behind", 0.38)
    P = pose(bob=breathe(t, h, sd), eyes=blink(t, sd), brow=k.get("brow", "focused"), mouth=k.get("mouth", "line")); ang = k.get("ang", 2.0); fwd = 0.0; lean = 4.0; y = 0.69; gap = 0.40; legs = [(-0.10, 0.0), (0.13, 0.0)]   # near = right foot back, far = left foot ahead
    if a == "guardia" and k.get("show"):
        for nm in ("chest", "left", "right", "butt"):
            t0 = k.get("t_" + nm)
            if t0 is not None and t0 <= t < t0 + k.get("hold", 1.5): hot.add(nm)
        behind = lerp(0.20, behind, _h(t, k.get("t_butt", 0), 0.5)) if k.get("t_butt") is not None else behind
    elif a == "bote":
        if "t1" in k: e1, e2, e3, e4 = (_h(t, k["t%d" % i], 0.45) for i in (1, 2, 3, 4)); r = _h(t, k["t_rec"], 0.6) if "t_rec" in k else 0.0
        else:
            per = k.get("per", 2.2); u = ((tt + k.get("off", 0.0)) % per) / per; e1, e2, e3, e4 = (_h(u, v, 0.14) for v in (0.05, 0.17, 0.27, 0.33)); r = _h(u, 0.72, 0.25)
        e1, e2, e3, e4 = (v * (1 - r) for v in (e1, e2, e3, e4)); s1 = math.sin(math.pi * clamp(e1)) * 0.05; s2 = math.sin(math.pi * clamp(e2)) * 0.05
        st = 0.10 * e1 + 0.14 * e2; x += d * h * st * math.cos(yaw); g += h * st * math.sin(yaw) * TILT; legs = [(-0.10 - 0.10 * e1 + 0.07 * e2, s2), (0.13 + 0.16 * e1 - 0.08 * e2, s1)]; lean = 4 + 15 * e3; fwd = 0.08 * e3 + 0.20 * e4; gap = 0.40 - 0.03 * e3 - 0.15 * e4; P["hip"] = (0.05 * e4, 0.05 * e3); y -= 0.03 * e3
        P["mouth"] = "scream" if e4 > 0.7 else "line"; P["brow"] = "angry" if e3 > 0.5 else "focused"
        for nm, t0 in (("foot_l", "t1"), ("foot_r", "t2"), ("hips", "t4")):
            if t0 in k and k[t0] <= t < k[t0] + 1.0: hot.add(nm)
    elif a == "calar": e = _h(t, k.get("at", 0.5), k.get("dur", 0.7)); ang = lerp(86, k.get("ang", 1.0), e); y = lerp(0.50, 0.69, e); gap = lerp(0.24, 0.40, e); behind = lerp(0.46, 0.38, e); lean = 6 * e
    elif a == "alto": ang = 87 + math.sin(t * 0.9 + sd) * 0.7; y = 0.50; gap = 0.24; behind = 0.46; lean = 0; legs = [(-0.04, 0.0), (0.05, 0.0)]
    elif a == "recibe": ang = k.get("ang", 22); y = 0.42; gap = 0.42; behind = 0.40; lean = 12; legs = [(-0.22, 0.0), (0.20, 0.0)]; P["hip"] = (0.0, 0.16)
    if k.get("wobble"): ang += k["wobble"] * (math.sin(t * 3.1 + sd) + 0.5 * math.sin(t * 5.3)); lean += 3 * math.sin(t * 2.3)
    if mov > 1: ph = x / (h * 0.26) * math.pi / 2 + sd; legs = [(0.16 * math.sin(ph), 0.05 * max(0, math.cos(ph))), (-0.16 * math.sin(ph), 0.05 * max(0, -math.cos(ph)))]
    S = space(x, g, h, d, view); up = ang > 60; face = view in ("front", "back"); rx = (-0.13 if not up else 0.09) + fwd
    if face: rx = max(rx, 0.02 + fwd)
    elif up and a != "bote" and view in ("front34", "back34"): rx = 0.19   # upright shaft stands clear of the face
    lat = LAT[view] + (0.04 if up and face else 0.0); sp = math.radians(SPLAY[view]) if not up else 0.0; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); dr = (ca * math.cos(sp), ca * math.sin(sp), sa)
    one = a == "alto" and view != "side" and view != "back34"; yy = y + (0.08 if one else 0.0); og = (rx, lat, yy); rear = S(*og); lead = S(rx + dr[0] * gap, lat + dr[1] * gap, yy + dr[2] * gap)
    P.update(lean=lean, legs=tuple(legs)); hands(P, view, d, rear, None if one else lead); P.update(k.get("pose") or {})
    away = view in ("back", "back34") and not up
    if away: b, _, e = shaft3(pen, S, og, dr, h, ln, behind, hot)
    if view == "front34" and P.get("legs") and P["legs"][0][0] < P["legs"][1][0]: P["legs"] = (P["legs"][1], P["legs"][0])   # no crossed legs
    o = civ(pen, hum.who, P, x, g, h, d, key=key or hum.key, shadow=True, view=view); lw = max(1.5, h * 0.0065)
    if not away: b, _, e = shaft3(pen, S, og, dr, h, ln, behind, hot)
    for p in (() if away else ((rear,) if one else (rear, lead))): pen.ellipse(p[0], p[1], h * 0.024, h * 0.020, fill=CAST[hum.who]["skin"], outline=OUT, w=lw * 0.9)
    ring = {"left": lead, "right": rear, "chest": S(0.05, 0, 0.70), "butt": ((b[0] + rear[0]) / 2, (b[1] + rear[1]) / 2), "foot_l": (x + d * h * (legs[1][0] + 0.03), g - h * 0.03), "foot_r": (x + d * h * (legs[0][0] + 0.03), g - h * 0.03), "hips": (x + d * h * 0.05, g - h * 0.45)}
    for nm in (hot if k.get("show", k.get("marks", False)) or hum.act == "guardia" else ()): r_ = h * (0.075 + 0.012 * math.sin(t * 8)); pen.ellipse(*ring[nm], r_, r_, fill=None, outline=HOT, w=lw * 2.2)
    if k.get("post"): k["post"](pen, o, t)
    o.update(butt=b, tip=e, rear=rear, lead=lead); hum.last = o; return o


def _along(pt, t):
    if t <= pt[0][0]: return pt[0][1], pt[0][2], 0.0
    for p, r in zip(pt, pt[1:]):
        if t <= r[0]: u = (t - p[0]) / max(1e-6, r[0] - p[0]); return lerp(p[1], r[1], u), lerp(p[2], r[2], u), abs(r[1] - p[1]) / max(1e-6, r[0] - p[0])
    return pt[-1][1], pt[-1][2], 0.0


def _gunner(hum, pen, t, key):
    """descarga: rank fire as at La Bicoca — aim, shoot at each time in `fires`, kneel to clear the line and reload, rise
    bayoneta: fusilier at rest; at `at` the piece comes down level, bayonet forward, like a short pike"""
    k = hum.kw; h, d, g, x = hum.h, hum.d, hum.g, hum.x; sd = k.get("seed", 0.3); P = pose(bob=breathe(t, h, sd), eyes=blink(t, sd), brow="focused"); view, d = facing(k, d, t); S = space(x, g, h, d, view, 0.14); face = view in ("front", "back"); lt = LAT[view]; lw = max(1.5, h * 0.0065); s = None
    if hum.act == "bayoneta":
        e = _h(t, k.get("at", 0.5), 0.6); a_ = math.radians(lerp(84, 3, e)); sp = math.radians(SPLAY[view]) * e; rr = (lerp(0.08, 0.03 if face else -0.10, e), lt, lerp(0.50, 0.60, e)); ll = (rr[0] + math.cos(a_) * math.cos(sp) * 0.30, rr[1] + math.cos(a_) * math.sin(sp) * 0.30, rr[2] + math.sin(a_) * 0.30)
        P.update(lean=10 * e, legs=((-0.04 - 0.10 * e, 0), (0.05 + 0.12 * e, 0)), brow="angry" if e > 0.8 else "focused")
    else:
        last = max([f for f in (k.get("fires") or []) if f <= t], default=None); s = None if last is None else t - last
        kn = 0.0 if s is None else _h(s, 0.35, 0.35) * (1 - _h(s, 2.6, 0.5)); rec = math.exp(-s * 8) if s is not None else 0.0; sy = 0.79 - 0.20 * kn
        rr = (lerp(0.06, 0.12, kn), lt * 0.7, lerp(sy - 0.07, 0.42, kn)); ll = (lerp(0.29, 0.20, kn), lt * 0.7 - (0.12 if face else 0.0), lerp(sy - 0.05, 0.62, kn))
        P.update(lean=6 - rec * 12, hip=(0, 0.42 * kn), legs=((0.10, 0), (-0.10 - 0.12 * kn, 0)), tilt=8 * (1 - kn))
    R, L = S(*rr), S(*ll); hands(P, view, d, R, L); true = math.dist(rr, ll) * h; vx, vy = L[0] - R[0], L[1] - R[1]; k_ = clamp(math.hypot(vx, vy) / true, 0.5, 1.0); an = math.degrees(math.atan2(-vy, vx * d))
    gun_ = (lambda: ren.fusil(pen, R, an, h * k_, d, bayo=1.0, lw=lw)) if hum.act == "bayoneta" else (lambda: ren.arquebus(pen, R, an, h * k_, d, lit=True, t=t, lw=lw))
    away = view in ("back", "back34")
    if away: g_ = gun_()
    if view == "front34" and P.get("legs") and P["legs"][0][0] < P["legs"][1][0]: P["legs"] = (P["legs"][1], P["legs"][0])   # no crossed legs
    o = civ(pen, hum.who, P, x, g, h, d, key=key or hum.key, shadow=True, view=view)
    if not away:
        g_ = gun_()
        if face: [pen.ellipse(p[0], p[1], h * 0.022, h * 0.019, fill=CAST[hum.who]["skin"], outline=OUT, w=lw * 0.9) for p in (R, L)]
    if s is not None and s < 0.5: ren.muzzle_blast(pen, g_["muzzle"], g_["f"], h * 1.1, s / 0.5)
    if k.get("post"): k["post"](pen, o, t)
    return o

