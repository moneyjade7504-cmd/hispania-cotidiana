# -*- coding: utf-8 -*-
"""v5 (EP009 Pavía 1525) — Renaissance wardrobe, armour and weapons, hooked into both rigs (civil side view + civil8 turnaround).

Character keys (CAST entries):
  head    = "morion" | "beret" | "bonnet" | "armet" | "cabasset"     (hair underneath is drawn as "short"; armet covers the face)
  plume   = colour of the feathers (beret, armet, morion, bonnet)
  armor   = "breast" (peascod breastplate + tassets) | "plate" (full harness: + pauldrons, arm and leg plates, gauntlets)
  surcoat = colour of a short tabard over the armour;  fleur = colour of fleurs-de-lis scattered on it (or on the cloak)
  slashed = colour showing through slashes (landsknecht puffs on body + sleeves);  pluder = colour of puffed breeches
  hose2   = colour of the far leg (parti-coloured hose)
  cross   = "borgona" (red saltire, Imperial field sign) | "blanca" (white cross, French)
  ruff    = colour of a small shirt collar;  chain = gold chain over the chest (nobles)
Weapons (arms.kit names): pike, arquebus, halberd, estoque, lance, montante, banner_borgona, banner_fleur, matchcord
"""
import math
from ink import lerp, mix
from civil import limb_poly, _norm, OUT, shade

STEEL = (176, 180, 188); STEEL_D = (120, 124, 134); STEEL_H = (236, 238, 242); GOLD = (214, 172, 70)
WOOD = (130, 92, 56); DARKWOOD = (96, 66, 42)
HEADS = ("morion", "beret", "bonnet", "armet", "cabasset", "chambergo", "zischagge", "cardinal", "celada", "yelmo", "frigio", "tricornio")


def _lp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def fleur(pen, x, y, r, col, lw=1.0):
    """heraldic fleur-de-lis (three petals + band), r = half height"""
    pen.poly([(x, y - r), (x + r * 0.28, y - r * 0.35), (x + r * 0.10, y + r * 0.05), (x - r * 0.10, y + r * 0.05), (x - r * 0.28, y - r * 0.35)], fill=col, outline=None)
    for sg in (-1, 1):
        pen.poly([(x + sg * r * 0.12, y - r * 0.05), (x + sg * r * 0.62, y - r * 0.55), (x + sg * r * 0.78, y - r * 0.15), (x + sg * r * 0.45, y + r * 0.25), (x + sg * r * 0.15, y + r * 0.15)], fill=col, outline=None)
    pen.poly([(x - r * 0.42, y + r * 0.12), (x + r * 0.42, y + r * 0.12), (x + r * 0.42, y + r * 0.30), (x - r * 0.42, y + r * 0.30)], fill=col, outline=None)
    pen.poly([(x - r * 0.12, y + r * 0.30), (x + r * 0.12, y + r * 0.30), (x, y + r * 0.85)], fill=col, outline=None)


def _scatter_fleurs(pen, poly, col, r, seed=3):
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    k = 0; y = y0 + r * 1.4
    while y < y1 - r * 0.6:
        x = x0 + r * (1.2 if k % 2 else 2.6)
        while x < x1 - r:
            if _inside(poly, (x, y)): fleur(pen, x, y, r, col)
            x += r * 2.8
        y += r * 2.4; k += 1


def _inside(poly, p):
    c = False; n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1] + 1e-9) + a[0]: c = not c
    return c


def saltire(pen, c, r, col, lw):
    """ragged red Cross of Burgundy (two knotty branches)"""
    for sg in (-1, 1):
        a = (c[0] - r, c[1] - r * sg); b = (c[0] + r, c[1] + r * sg)
        pen.line([a, b], OUT, lw * 3.4); pen.line([a, b], col, lw * 2.2)
        for u in (0.25, 0.5, 0.75):
            p = _lp(a, b, u); pen.ellipse(p[0], p[1], lw * 1.3, lw * 1.3, fill=col, outline=OUT, w=lw * 0.5)


# ------------------------------------------------------------------ legs / arms (generic: screen-space joint lists)
def leg(pen, sp, pts, h, lw, tn, far):
    hp, J, calf, E = pts; k_ = 0.86 if far else 1.0
    if sp.get("armor") == "plate":
        st = shade(tn(STEEL), k_)
        pen.poly(limb_poly([hp, J], [0.07 * h, 0.05 * h]), fill=st, outline=OUT, w=lw)          # cuisse
        pen.poly(limb_poly([J, calf, E], [0.046 * h, 0.048 * h, 0.032 * h]), fill=st, outline=OUT, w=lw)   # greave
        pen.ellipse(J[0], J[1], 0.032 * h, 0.03 * h, fill=shade(tn(STEEL_H), k_), outline=OUT, w=lw * 0.9)  # poleyn
        pen.line([_lp(hp, J, 0.2), _lp(hp, J, 0.85)], shade(tn(STEEL_H), k_), lw * 1.0)
        pen.line([_lp(J, E, 0.15), _lp(J, E, 0.8)], shade(tn(STEEL_H), k_), lw * 1.0)
    if sp.get("pluder") and not sp.get("armor") == "plate":
        pc = shade(tn(sp["pluder"]), k_); sl = shade(tn(sp.get("slashed", (230, 220, 190))), k_)
        v = _norm((J[0] - hp[0], J[1] - hp[1])); n = (-v[1], v[0])
        for u, r in ((0.25, 0.075), (0.62, 0.07)):
            c = _lp(hp, J, u)
            pen.ellipse(c[0], c[1], r * h * 0.82, r * h * 0.82, fill=pc, outline=OUT, w=lw)
            for o in (-0.5, 0.0, 0.5):
                a = (c[0] + n[0] * o * r * h * 0.7 - v[0] * r * h * 0.5, c[1] + n[1] * o * r * h * 0.7 - v[1] * r * h * 0.5)
                b = (c[0] + n[0] * o * r * h * 0.7 + v[0] * r * h * 0.5, c[1] + n[1] * o * r * h * 0.7 + v[1] * r * h * 0.5)
                pen.line([a, b], sl, lw * 1.5)
        pen.line([(J[0] - n[0] * 0.04 * h, J[1] - n[1] * 0.04 * h), (J[0] + n[0] * 0.04 * h, J[1] + n[1] * 0.04 * h)], shade(pc, 0.7), lw * 2.0)   # garter


def arm(pen, sp, S0, S, Eb, Hd, h, lw, tn, k_):
    if sp.get("armor") == "plate":
        st = shade(tn(STEEL), k_)
        pen.poly(limb_poly([S, Eb], [0.048 * h, 0.040 * h]), fill=st, outline=OUT, w=lw)
        pen.poly(limb_poly([Eb, Hd], [0.038 * h, 0.032 * h]), fill=st, outline=OUT, w=lw)
        pen.ellipse(Eb[0], Eb[1], 0.026 * h, 0.026 * h, fill=shade(tn(STEEL_H), k_), outline=OUT, w=lw * 0.9)   # couter
        # pauldron: overlapping lames on the shoulder
        ps = 1.0 if S0 is not S else 0.62   # civil8 (turnaround) passes S twice: smaller lames, no face cover
        for i in range(3):
            c = _lp(S, Eb, 0.02 + i * 0.12)
            pen.ellipse(c[0], c[1], (0.066 - i * 0.008) * h * ps, (0.05 - i * 0.006) * h * ps, fill=shade(st, 1.0 - i * 0.04), outline=OUT, w=lw * 0.9)
    elif sp.get("slashed"):
        cl = shade(tn(sp["cloth"]), k_); sl = shade(tn(sp["slashed"]), k_)
        v = _norm((Eb[0] - S[0], Eb[1] - S[1])); n = (-v[1], v[0])
        for u in (0.25, 0.7):
            c = _lp(S, Eb, u); r = 0.042 * h
            pen.ellipse(c[0], c[1], r, r, fill=cl, outline=OUT, w=lw)
            for o in (-0.45, 0.0, 0.45):
                pen.line([(c[0] + n[0] * o * r - v[0] * r * 0.7, c[1] + n[1] * o * r - v[1] * r * 0.7), (c[0] + n[0] * o * r + v[0] * r * 0.7, c[1] + n[1] * o * r + v[1] * r * 0.7)], sl, lw * 1.6)


def hand_col(sp, tn, skin):
    return tn(STEEL) if sp.get("armor") == "plate" or sp.get("gauntlet") else skin


# ------------------------------------------------------------------ torso, side view (B = body frame point fn)
def torso_side(pen, sp, B, t_, bw, h, lw, tn, d):
    arm_ = sp.get("armor"); sc = sp.get("surcoat")
    if sp.get("slashed") and not arm_:
        sl = tn(sp["slashed"]); cl = tn(sp["cloth"])
        for k in range(5):
            y = t_ - 0.03 - k * 0.05
            pen.line([B(-0.03 * bw, y), B(0.035 * bw, y - 0.035)], OUT, lw * 2.6); pen.line([B(-0.028 * bw, y), B(0.033 * bw, y - 0.033)], sl, lw * 1.5)
    if arm_ in ("breast", "plate"):
        st = tn(STEEL)
        for i in range(3):   # tassets: hooped lames over the thighs
            y0 = 0.06 - i * 0.04
            pen.poly([B(-0.060 * bw, y0), B(0.064 * bw, y0), B(0.068 * bw, y0 - 0.045), B(-0.056 * bw, y0 - 0.045)], fill=shade(st, 0.94 - i * 0.03), outline=OUT, w=lw * 0.9)
        br = [B(-0.054 * bw, t_ - 0.005), B(-0.012, t_ + 0.026), B(0.044 * bw, t_ + 0.006), B(0.070 * bw, t_ - 0.11), B(0.064 * bw, 0.05), B(-0.056 * bw, 0.06)]
        pen.poly(br, fill=st, outline=OUT, w=lw)
        pen.line([B(0.045 * bw, t_ - 0.02), B(0.066 * bw, t_ - 0.12), B(0.050 * bw, 0.06)], tn(STEEL_H), lw * 1.6)   # peascod ridge highlight
        pen.line([B(-0.04 * bw, t_ - 0.04), B(-0.04 * bw, 0.07)], tn(STEEL_D), lw * 1.0)
        for k in range(4): pen.ellipse(*B(-0.046 * bw + k * 0.034 * bw, 0.056), lw * 0.9, lw * 0.9, fill=tn(STEEL_H), outline=None, w=0)   # rivets
        pen.poly([B(-0.03, t_ + 0.035), B(0.03, t_ + 0.035), B(0.034, t_ + 0.012), B(-0.034, t_ + 0.010)], fill=tn(STEEL_D), outline=OUT, w=lw * 0.8)   # gorget
    if sc:
        sco = tn(sc)
        sur = [B(-0.050 * bw, t_ + 0.0), B(-0.014, t_ + 0.024), B(0.046 * bw, t_ + 0.004), B(0.066 * bw, t_ - 0.12), B(0.074 * bw, -0.10), B(-0.066 * bw, -0.10), B(-0.058 * bw, t_ - 0.12)]
        pen.poly(sur, fill=sco, outline=OUT, w=lw)
        if sp.get("fleur"): _scatter_fleurs(pen, sur, tn(sp["fleur"]), 0.018 * h)
        pen.line([B(-0.066 * bw, -0.085), B(0.074 * bw, -0.085)], tn(sp.get("trim", GOLD)), lw * 2.2)
    if sp.get("cross") == "borgona":
        c = B(0.012, t_ - 0.10); saltire(pen, c, 0.04 * h, tn((196, 36, 30)), lw)
    elif sp.get("cross") == "blanca":
        c = B(0.012, t_ - 0.10); wc = tn((246, 244, 236))
        pen.line([(c[0], c[1] - 0.05 * h), (c[0], c[1] + 0.05 * h)], OUT, lw * 3.4); pen.line([(c[0] - 0.035 * h, c[1] - 0.01 * h), (c[0] + 0.035 * h, c[1] - 0.01 * h)], OUT, lw * 3.4)
        pen.line([(c[0], c[1] - 0.05 * h), (c[0], c[1] + 0.05 * h)], wc, lw * 2.2); pen.line([(c[0] - 0.035 * h, c[1] - 0.01 * h), (c[0] + 0.035 * h, c[1] - 0.01 * h)], wc, lw * 2.2)
    if sp.get("chain"):
        pts = [B(-0.03, t_ + 0.02), B(0.0, t_ - 0.07), B(0.04, t_ + 0.01)]
        pen.line(pts, tn(GOLD), lw * 1.6)
        for p in pts[1:2]: pen.ellipse(p[0], p[1], 0.012 * h, 0.012 * h, fill=tn(GOLD), outline=OUT, w=lw * 0.6)
    if sp.get("sash"):   # v7: silk campaign sash over the right shoulder, knot at the left hip (red = Spain, white = France)
        sc_ = tn(sp["sash"]); a_, b_ = B(0.03, t_ + 0.01), B(-0.04 * bw, 0.04)
        pen.line([a_, b_], OUT, lw * 6.4); pen.line([a_, b_], sc_, lw * 4.8)
        k_ = B(-0.05 * bw, 0.03); pen.poly([k_, B(-0.08 * bw, -0.06), B(-0.06 * bw, -0.07), B(-0.035 * bw, 0.02)], fill=sc_, outline=OUT, w=lw * 0.8)
    if sp.get("valona"):   # falling white collar spread on the shoulders
        vc = tn(sp["valona"]); pen.poly([B(-0.04, t_ + 0.04), B(0.045, t_ + 0.04), B(0.06, t_ - 0.005), B(0.0, t_ - 0.03), B(-0.05, t_ - 0.005)], fill=vc, outline=OUT, w=lw * 0.8)
        pen.line([B(0.0, t_ + 0.035), B(0.0, t_ - 0.025)], shade(vc, 0.82), lw * 0.6)
    if sp.get("golilla"):   # stiff white collar disc under the chin (Felipe IV)
        pen.poly([B(-0.03, t_ + 0.06), B(0.055, t_ + 0.06), B(0.06, t_ + 0.045), B(-0.035, t_ + 0.045)], fill=tn(sp["golilla"]), outline=OUT, w=lw * 0.8)
    if sp.get("ruff"):
        pen.poly([B(-0.022, t_ + 0.05), B(0.026, t_ + 0.05), B(0.032, t_ + 0.030), B(-0.026, t_ + 0.028)], fill=tn(sp["ruff"]), outline=OUT, w=lw * 0.8)


# ------------------------------------------------------------------ torso, turnaround view
def torso_turn(pen, sp, bx, top, sw, ww, wy, gx, hw, hipy, h, lw, tn, back, s, d):
    arm_ = sp.get("armor"); sc = sp.get("surcoat")
    if sp.get("slashed") and not arm_ and not back:
        sl = tn(sp["slashed"])
        for k in range(4):
            y = top[1] + 0.05 * h + k * 0.045 * h
            for sg in (-1, 1):
                pen.line([(bx + sg * sw * 0.2, y), (bx + sg * sw * 0.7, y + 0.03 * h)], OUT, lw * 2.6); pen.line([(bx + sg * sw * 0.2, y), (bx + sg * sw * 0.7, y + 0.03 * h)], sl, lw * 1.5)
    if arm_ in ("breast", "plate"):
        st = tn(STEEL)
        for i in range(3):
            y0 = wy + 0.01 * h + i * 0.04 * h
            pen.poly([(gx - hw * 1.05, y0), (gx + hw * 1.05, y0), (gx + hw * 1.1, y0 + 0.045 * h), (gx - hw * 1.1, y0 + 0.045 * h)], fill=shade(st, 0.94 - i * 0.03), outline=OUT, w=lw * 0.9)
        pen.poly([(bx - sw * 0.96, top[1] + 0.02 * h), (bx + sw * 0.96, top[1] + 0.02 * h), (bx + ww * 1.08, wy + 0.012 * h), (bx - ww * 1.08, wy + 0.012 * h)], fill=st, outline=OUT, w=lw)
        if not back:
            cx = bx + 0.02 * h * s * d
            pen.line([(cx, top[1] + 0.04 * h), (cx + 0.004 * h * d, wy - 0.01 * h)], tn(STEEL_H), lw * 1.8)
            pen.line([(bx - sw * 0.6, top[1] + 0.06 * h), (bx - ww * 0.7, wy - 0.01 * h)], tn(STEEL_D), lw * 0.9)
        pen.poly([(bx - 0.034 * h, top[1] - 0.012 * h), (bx + 0.034 * h, top[1] - 0.012 * h), (bx + 0.04 * h, top[1] + 0.02 * h), (bx - 0.04 * h, top[1] + 0.02 * h)], fill=tn(STEEL_D), outline=OUT, w=lw * 0.8)
    if sc:
        sco = tn(sc)
        sur = [(bx - sw * 0.9, top[1] + 0.022 * h), (bx + sw * 0.9, top[1] + 0.022 * h), (gx + hw * 1.15, hipy + 0.10 * h), (gx - hw * 1.15, hipy + 0.10 * h)]
        pen.poly(sur, fill=sco, outline=OUT, w=lw)
        if sp.get("fleur"): _scatter_fleurs(pen, sur, tn(sp["fleur"]), 0.018 * h)
        pen.line([(gx - hw * 1.12, hipy + 0.085 * h), (gx + hw * 1.12, hipy + 0.085 * h)], tn(sp.get("trim", GOLD)), lw * 2.2)
    if not back and sp.get("cross") == "borgona":
        saltire(pen, (bx + 0.01 * h * s * d, top[1] + 0.10 * h), 0.042 * h, tn((196, 36, 30)), lw)
    elif not back and sp.get("cross") == "blanca":
        c = (bx + 0.01 * h * s * d, top[1] + 0.10 * h); wc = tn((246, 244, 236))
        for a, b in (((c[0], c[1] - 0.05 * h), (c[0], c[1] + 0.05 * h)), ((c[0] - 0.035 * h, c[1] - 0.01 * h), (c[0] + 0.035 * h, c[1] - 0.01 * h))):
            pen.line([a, b], OUT, lw * 3.4); pen.line([a, b], wc, lw * 2.2)
    if not back and sp.get("chain"):
        pen.line([(bx - sw * 0.6, top[1] + 0.02 * h), (bx, top[1] + 0.10 * h), (bx + sw * 0.6, top[1] + 0.02 * h)], tn(GOLD), lw * 1.6)
        pen.ellipse(bx, top[1] + 0.10 * h, 0.012 * h, 0.012 * h, fill=tn(GOLD), outline=OUT, w=lw * 0.6)
    if sp.get("sash"):
        sc_ = tn(sp["sash"]); sg = 1 if not back else -1
        a_, b_ = (bx + sg * sw * 0.8, top[1] + 0.02 * h), (bx - sg * ww * 0.9, wy + 0.01 * h)
        pen.line([a_, b_], OUT, lw * 6.4); pen.line([a_, b_], sc_, lw * 4.8)
        pen.poly([b_, (b_[0] - sg * 0.02 * h, b_[1] + 0.08 * h), (b_[0] + sg * 0.01 * h, b_[1] + 0.085 * h), (b_[0] + sg * 0.015 * h, b_[1] + 0.01 * h)], fill=sc_, outline=OUT, w=lw * 0.8)
    if sp.get("valona") and not back:
        vc = tn(sp["valona"]); pen.poly([(bx - 0.06 * h, top[1] + 0.0), (bx + 0.06 * h, top[1] + 0.0), (bx + 0.05 * h, top[1] + 0.05 * h), (bx, top[1] + 0.035 * h), (bx - 0.05 * h, top[1] + 0.05 * h)],
                                        fill=vc, outline=OUT, w=lw * 0.8)
    if sp.get("golilla"):
        pen.poly([(bx - 0.045 * h, top[1] - 0.045 * h), (bx + 0.045 * h, top[1] - 0.045 * h), (bx + 0.05 * h, top[1] - 0.02 * h), (bx - 0.05 * h, top[1] - 0.02 * h)], fill=tn(sp["golilla"]), outline=OUT, w=lw * 0.8)
    if sp.get("ruff"):
        pen.poly([(bx - 0.034 * h, top[1] - 0.03 * h), (bx + 0.034 * h, top[1] - 0.03 * h), (bx + 0.04 * h, top[1] - 0.004 * h), (bx - 0.04 * h, top[1] - 0.004 * h)], fill=tn(sp["ruff"]), outline=OUT, w=lw * 0.8)


# ------------------------------------------------------------------ headwear (drawn last, over hair and face)
def _plume(pen, pts, col, lw, n=3, spread=0.06, u=1.0):
    for k in range(n):
        o = (k - (n - 1) / 2) * spread * u
        q = [(p[0], p[1] + o * (i / max(1, len(pts) - 1))) for i, p in enumerate(pts)]
        pen.line(q, OUT, lw * 5.2); pen.line(q, shade(col, 1.0 - 0.06 * k), lw * 3.6)


def head_side(pen, sp, Q, u, tn, lw):
    head = sp.get("head"); pl = sp.get("plume")
    if head == "morion":   # v9 redraw: tall comb + a boat-shaped brim sweeping up to a point fore and aft (no more "horns")
        st = tn(STEEL)
        if pl: _plume(pen, [Q(-0.34, -0.66), Q(-0.66, -0.96), Q(-0.98, -0.90)], tn(pl), lw, u=u)
        pen.poly([Q(-0.36, -0.60), Q(-0.30, -0.92), Q(-0.06, -1.12), Q(0.18, -1.02), Q(0.32, -0.74), Q(0.30, -0.56)], fill=shade(st, 0.88), outline=OUT, w=lw)   # comb
        pen.poly([Q(-0.46, -0.40), Q(-0.42, -0.66), Q(-0.20, -0.86), Q(0.10, -0.88), Q(0.34, -0.70), Q(0.42, -0.42)], fill=st, outline=OUT, w=lw)               # bowl
        pen.poly([Q(0.88, -0.66), Q(0.62, -0.52), Q(0.36, -0.46), Q(-0.04, -0.44), Q(-0.40, -0.46), Q(-0.66, -0.50), Q(-0.90, -0.62), Q(-0.70, -0.38), Q(-0.40, -0.26), Q(0.0, -0.22), Q(0.40, -0.28), Q(0.70, -0.42)], fill=shade(st, 0.93), outline=OUT, w=lw)   # brim
        pen.line([Q(-0.14, -0.80), Q(-0.32, -0.56)], tn(STEEL_H), lw * 1.5); pen.line([Q(-0.16, -0.98), Q(0.04, -1.04)], tn(STEEL_H), lw * 1.0)
        for k in range(5): pen.ellipse(*Q(-0.32 + k * 0.16, -0.40 + abs(k - 2) * -0.01), lw * 0.9, lw * 0.9, fill=tn(GOLD), outline=None, w=0)
    elif head == "cabasset":
        st = tn(STEEL)
        pen.poly([Q(-0.40, -0.38), Q(-0.30, -0.78), Q(0.0, -0.96), Q(0.26, -0.78), Q(0.36, -0.38)], fill=st, outline=OUT, w=lw)
        pen.poly([Q(-0.62, -0.42), Q(0.60, -0.46), Q(0.56, -0.32), Q(-0.58, -0.28)], fill=shade(st, 0.9), outline=OUT, w=lw)
        pen.line([Q(0.0, -0.96), Q(0.04, -1.06)], OUT, lw * 2.4)
        pen.line([Q(-0.18, -0.76), Q(-0.28, -0.48)], tn(STEEL_H), lw * 1.3)
    elif head == "beret":   # landsknecht Barett: wide slashed disc worn askew + ostrich plumes
        bc = tn(sp.get("cap", (60, 40, 40)))
        pen.poly([Q(-0.86, -0.42), Q(-0.60, -0.70), Q(0.0, -0.80), Q(0.58, -0.66), Q(0.70, -0.48), Q(0.40, -0.40), Q(-0.40, -0.36)], fill=bc, outline=OUT, w=lw)
        for k in range(6):
            a = Q(-0.66 + k * 0.24, -0.62 + abs(k - 2.5) * 0.02); b = Q(-0.62 + k * 0.24, -0.44)
            pen.line([a, b], tn(sp.get("slashed", (230, 214, 170))), lw * 1.4)
        if pl:
            _plume(pen, [Q(-0.10, -0.72), Q(-0.40, -1.10), Q(-0.95, -1.18), Q(-1.20, -0.95)], tn(pl), lw, n=4, spread=0.08, u=u)
            _plume(pen, [Q(0.05, -0.76), Q(-0.10, -1.16), Q(-0.50, -1.34)], tn(sp.get("plume2", pl)), lw, n=2, spread=0.08, u=u)
    elif head == "bonnet":   # flat Renaissance cap of nobles and kings, jewel + white feather lying along the brim
        bc = tn(sp.get("cap", (30, 28, 32)))
        pen.poly([Q(-0.62, -0.44), Q(-0.46, -0.66), Q(0.04, -0.74), Q(0.48, -0.62), Q(0.56, -0.46), Q(0.20, -0.40), Q(-0.30, -0.38)], fill=bc, outline=OUT, w=lw)
        pen.poly([Q(-0.66, -0.46), Q(0.60, -0.48), Q(0.62, -0.40), Q(-0.64, -0.36)], fill=shade(bc, 1.25), outline=OUT, w=lw * 0.8)
        if pl: _plume(pen, [Q(0.20, -0.70), Q(-0.20, -0.80), Q(-0.56, -0.72), Q(-0.76, -0.56)], tn(pl), lw * 0.7, n=2, spread=0.03, u=u)
        pen.ellipse(*Q(0.30, -0.58), 0.06 * u, 0.06 * u, fill=tn(GOLD), outline=OUT, w=lw * 0.7)
        pen.ellipse(*Q(0.30, -0.58), 0.025 * u, 0.025 * u, fill=tn((180, 40, 50)), outline=None, w=0)
    elif head == "armet":   # closed helm: skull, pointed visor with sight slit, bevor, gorget, plume
        st = tn(STEEL)
        if pl: _plume(pen, [Q(-0.24, -0.70), Q(-0.60, -1.02), Q(-1.06, -1.00), Q(-1.30, -0.70)], tn(pl), lw, n=4, spread=0.07, u=u)
        pen.poly([Q(-0.50, 0.50), Q(-0.56, -0.20), Q(-0.40, -0.62), Q(-0.04, -0.78), Q(0.30, -0.62), Q(0.44, -0.30), Q(0.46, 0.20), Q(0.32, 0.56), Q(-0.10, 0.66)], fill=st, outline=OUT, w=lw)
        pen.poly([Q(0.06, -0.30), Q(0.44, -0.30), Q(0.70, -0.06), Q(0.44, 0.10), Q(0.06, 0.06)], fill=shade(st, 0.94), outline=OUT, w=lw)   # visor
        pen.line([Q(0.12, -0.13), Q(0.58, -0.12)], (20, 18, 20), lw * 2.2)   # sight
        for k in range(3): pen.ellipse(*Q(0.28 + k * 0.08, 0.30), lw * 0.9, lw * 0.9, fill=(30, 28, 30), outline=None, w=0)   # breaths
        pen.line([Q(-0.30, -0.56), Q(-0.40, -0.10)], tn(STEEL_H), lw * 1.5)
        pen.line([Q(-0.04, -0.78), Q(0.02, -0.40)], tn(STEEL_D), lw * 1.0)
        pen.ellipse(*Q(-0.30, -0.02), 0.06 * u, 0.06 * u, fill=tn(STEEL_H), outline=OUT, w=lw * 0.7)   # visor pivot
        if sp.get("crown"): _crown(pen, Q, u, tn, lw, -0.72)
    elif head == "chambergo":   # v7: broad felt hat, brim cocked up on one side, ostrich plume
        hc = tn(sp.get("cap", (40, 36, 34)))
        pen.poly([Q(-0.36, -0.42), Q(-0.32, -0.80), Q(0.0, -0.88), Q(0.26, -0.80), Q(0.32, -0.42)], fill=hc, outline=OUT, w=lw)
        pen.poly([Q(-0.98, -0.40), Q(-0.60, -0.50), Q(0.40, -0.50), Q(0.86, -0.60), Q(0.90, -0.46), Q(0.40, -0.36), Q(-0.60, -0.34), Q(-0.96, -0.30)], fill=shade(hc, 0.9), outline=OUT, w=lw)
        pen.line([Q(-0.34, -0.50), Q(0.31, -0.52)], tn(sp.get("band", (150, 40, 36))), lw * 2.2)
        if pl: _plume(pen, [Q(0.20, -0.62), Q(-0.20, -0.96), Q(-0.70, -0.98), Q(-1.00, -0.70)], tn(pl), lw, n=4, spread=0.07, u=u)
    elif head == "zischagge":   # lobster-tail pot helmet of the cuirassiers: skull, peak with a nasal bar, laminated neck guard
        st = tn(STEEL)
        pen.poly([Q(-0.86, -0.08), Q(-0.70, 0.30), Q(-0.40, 0.26), Q(-0.40, -0.10)], fill=shade(st, 0.9), outline=OUT, w=lw)
        for k in range(3): pen.line([Q(-0.46 - k * 0.12, -0.04 + k * 0.10), Q(-0.42 - k * 0.12, 0.24)], tn(STEEL_D), lw * 0.9)
        pen.poly([Q(-0.44, -0.10), Q(-0.40, -0.56), Q(-0.06, -0.76), Q(0.24, -0.62), Q(0.38, -0.34), Q(0.34, -0.20), Q(-0.40, -0.12)], fill=st, outline=OUT, w=lw)
        pen.poly([Q(0.20, -0.32), Q(0.62, -0.30), Q(0.58, -0.22), Q(0.22, -0.22)], fill=shade(st, 0.92), outline=OUT, w=lw * 0.9)   # peak
        pen.line([Q(0.40, -0.30), Q(0.42, 0.24)], tn(STEEL_D), lw * 2.2)   # nasal bar
        pen.line([Q(-0.26, -0.54), Q(-0.34, -0.20)], tn(STEEL_H), lw * 1.4)
    elif head == "celada":   # v9: sallet c. 1490-1525 — smooth skull, long tail over the nape, no comb
        st = tn(STEEL); pen.poly([Q(0.40, -0.36), Q(0.36, -0.66), Q(0.10, -0.84), Q(-0.24, -0.80), Q(-0.48, -0.50), Q(-0.60, -0.10), Q(-0.86, 0.12), Q(-0.56, 0.10), Q(-0.36, -0.06), Q(-0.10, -0.30)], fill=st, outline=OUT, w=lw)
        pen.line([Q(-0.06, -0.74), Q(-0.36, -0.46)], tn(STEEL_H), lw * 1.4); pen.line([Q(0.38, -0.40), Q(-0.12, -0.34)], tn(STEEL_D), lw * 1.2)
    elif head == "yelmo":   # v9: 13th-century great helm with sight slits, breaths and a cross
        st = tn(STEEL); pen.poly([Q(0.48, 0.56), Q(0.54, -0.20), Q(0.42, -0.72), Q(-0.44, -0.72), Q(-0.54, -0.20), Q(-0.46, 0.56)], fill=st, outline=OUT, w=lw)
        pen.line([Q(0.12, -0.14), Q(0.54, -0.14)], (24, 20, 20), lw * 2.6); pen.line([Q(0.16, -0.70), Q(0.16, 0.54)], tn(GOLD), lw * 1.6); pen.line([Q(-0.40, -0.60), Q(-0.44, 0.40)], tn(STEEL_H), lw * 1.4)
        for k in range(6): pen.ellipse(*Q(0.28 + (k % 3) * 0.08, 0.14 + (k // 3) * 0.12), lw * 0.8, lw * 0.8, fill=(24, 20, 20), outline=None, w=0)
    elif head == "frigio":   # v9: Hellenistic bronze helmet, peak leaning forward, cheek piece
        bz = tn((196, 152, 72)); pen.poly([Q(0.40, -0.30), Q(0.34, -0.62), Q(0.36, -0.98), Q(0.14, -1.06), Q(-0.18, -0.86), Q(-0.44, -0.50), Q(-0.52, 0.06), Q(-0.34, 0.08), Q(-0.10, -0.26)], fill=bz, outline=OUT, w=lw)
        pen.poly([Q(-0.10, -0.26), Q(0.14, -0.28), Q(0.12, 0.16), Q(0.0, 0.28), Q(-0.12, 0.10)], fill=shade(bz, 0.9), outline=OUT, w=lw * 0.9); pen.line([Q(0.10, -0.90), Q(-0.28, -0.46)], (240, 214, 140), lw * 1.3)
    elif head == "tricornio":   # v9: cocked hat c. 1700, laced edge
        hc = tn(sp.get("cap", (34, 32, 36))); pen.poly([Q(-0.34, -0.42), Q(-0.28, -0.74), Q(0.18, -0.76), Q(0.30, -0.44)], fill=hc, outline=OUT, w=lw)
        e_ = [Q(0.86, -0.48), Q(0.30, -0.78), Q(-0.40, -0.80), Q(-0.84, -0.60), Q(-0.40, -0.40), Q(0.36, -0.36)]; pen.poly(e_, fill=shade(hc, 1.15), outline=OUT, w=lw); pen.line(e_[:4], tn(sp.get("band", (240, 236, 226))), lw * 1.5)
    elif head == "cardinal":   # red skullcap / biretta
        rc = tn((176, 30, 40))
        pen.poly([Q(-0.40, -0.40), Q(-0.30, -0.66), Q(0.0, -0.74), Q(0.28, -0.66), Q(0.36, -0.40)], fill=rc, outline=OUT, w=lw)
        pen.line([Q(-0.10, -0.74), Q(0.0, -0.84)], rc, lw * 3)
    if sp.get("crown") and head != "armet":
        _crown(pen, Q, u, tn, lw, -0.62 if head != "bonnet" else -0.70)


def _crown(pen, Q, u, tn, lw, y):
    g = tn(GOLD)
    pen.poly([Q(-0.34, y + 0.06), Q(0.30, y + 0.04), Q(0.30, y - 0.06), Q(0.20, y - 0.18), Q(0.12, y - 0.06), Q(0.0, y - 0.20), Q(-0.12, y - 0.06), Q(-0.22, y - 0.18), Q(-0.34, y - 0.06)], fill=g, outline=OUT, w=lw * 0.8)


def head_turn(pen, sp, Q, u, tn, lw, back, s, d):
    """turnaround view: Q(x, y) in head units, x to screen right; in 3/4 features already shift with Q"""
    head = sp.get("head"); pl = sp.get("plume")
    if head in ("morion", "cabasset"):
        st = tn(STEEL)
        if pl: _plume(pen, [Q(-0.30 * d, -0.74), Q(-0.56 * d, -1.00), Q(-0.86 * d, -0.92)], tn(pl), lw, u=u)
        if head == "morion": cw = 0.07 + 0.24 * s; pen.poly([Q(-cw, -0.72), Q(-cw * 0.8, -1.06), Q(0, -1.14), Q(cw * 0.8, -1.06), Q(cw, -0.72)], fill=shade(st, 0.88), outline=OUT, w=lw)
        pen.poly([Q(-0.50, -0.38), Q(-0.42, -0.70), Q(-0.18, -0.88), Q(0.18, -0.88), Q(0.42, -0.70), Q(0.50, -0.38)], fill=st, outline=OUT, w=lw)
        if head == "morion":   # front: the near point of the brim rises over the brow, the sides dip over the ears
            k_ = 0.20 * s * d; pen.poly([Q(-0.70, -0.30), Q(-0.40, -0.44), Q(k_ - 0.10, -0.60), Q(k_, -0.66), Q(k_ + 0.10, -0.60), Q(0.40, -0.44), Q(0.70, -0.30), Q(0.42, -0.26), Q(k_, -0.38), Q(-0.42, -0.26)], fill=shade(st, 0.93), outline=OUT, w=lw)
        else: pen.poly([Q(-0.70, -0.40), Q(0.70, -0.40), Q(0.66, -0.30), Q(-0.66, -0.30)], fill=shade(st, 0.9), outline=OUT, w=lw)
        pen.line([Q(-0.22, -0.78), Q(-0.36, -0.54)], tn(STEEL_H), lw * 1.3)
    elif head == "beret":
        bc = tn(sp.get("cap", (60, 40, 40)))
        pen.poly([Q(-0.90, -0.40), Q(-0.70, -0.70), Q(0.0, -0.82), Q(0.70, -0.68), Q(0.86, -0.46), Q(0.40, -0.38), Q(-0.40, -0.36)], fill=bc, outline=OUT, w=lw)
        for k in range(6): pen.line([Q(-0.70 + k * 0.28, -0.64), Q(-0.66 + k * 0.28, -0.44)], tn(sp.get("slashed", (230, 214, 170))), lw * 1.4)
        if pl:
            _plume(pen, [Q(0.30, -0.74), Q(0.60, -1.10), Q(1.05, -1.08), Q(1.20, -0.80)], tn(pl), lw, n=4, spread=0.08, u=u)
    elif head == "bonnet":
        bc = tn(sp.get("cap", (30, 28, 32)))
        pen.poly([Q(-0.66, -0.42), Q(-0.50, -0.66), Q(0.0, -0.74), Q(0.50, -0.66), Q(0.66, -0.42), Q(0.0, -0.38)], fill=bc, outline=OUT, w=lw)
        pen.poly([Q(-0.70, -0.44), Q(0.70, -0.44), Q(0.70, -0.36), Q(-0.70, -0.36)], fill=shade(bc, 1.25), outline=OUT, w=lw * 0.8)
        if pl: _plume(pen, [Q(0.30, -0.64), Q(-0.20, -0.78), Q(-0.70, -0.62)], tn(pl), lw, n=2, spread=0.05, u=u)
        if not back:
            pen.ellipse(*Q(0.36, -0.56), 0.06 * u, 0.06 * u, fill=tn(GOLD), outline=OUT, w=lw * 0.7)
    elif head == "armet":
        st = tn(STEEL)
        if pl: _plume(pen, [Q(0.0, -0.76), Q(-0.26 * d, -1.10), Q(-0.70 * d, -1.08)], tn(pl), lw, n=4, spread=0.07, u=u)
        pen.poly([Q(-0.54, 0.40), Q(-0.56, -0.30), Q(-0.36, -0.68), Q(0.0, -0.80), Q(0.36, -0.68), Q(0.56, -0.30), Q(0.54, 0.40), Q(0.26, 0.64), Q(-0.26, 0.64)], fill=st, outline=OUT, w=lw)
        if not back:
            pen.poly([Q(-0.44, -0.30), Q(0.44, -0.30), Q(0.30, 0.20), Q(0.0, 0.36), Q(-0.30, 0.20)], fill=shade(st, 0.94), outline=OUT, w=lw)
            pen.line([Q(-0.36, -0.12), Q(0.36, -0.12)], (20, 18, 20), lw * 2.2)
            pen.line([Q(0.0, -0.30), Q(0.0, 0.34)], tn(STEEL_H), lw * 1.2)
        pen.line([Q(-0.36, -0.56), Q(-0.46, -0.10)], tn(STEEL_H), lw * 1.5)
    elif head == "chambergo":
        hc = tn(sp.get("cap", (40, 36, 34)))
        pen.poly([Q(-0.40, -0.40), Q(-0.36, -0.80), Q(0.0, -0.88), Q(0.36, -0.80), Q(0.40, -0.40)], fill=hc, outline=OUT, w=lw)
        pen.poly([Q(-1.00, -0.42), Q(-0.60, -0.50), Q(0.60, -0.50), Q(0.80, -0.78), Q(0.96, -0.70), Q(0.80, -0.36), Q(-0.60, -0.32), Q(-0.98, -0.32)], fill=shade(hc, 0.9), outline=OUT, w=lw)
        pen.line([Q(-0.38, -0.50), Q(0.38, -0.50)], tn(sp.get("band", (150, 40, 36))), lw * 2.2)
        if pl: _plume(pen, [Q(0.50, -0.70), Q(0.20, -1.02), Q(-0.40, -1.04), Q(-0.80, -0.82)], tn(pl), lw, n=4, spread=0.07, u=u)
    elif head == "zischagge":
        st = tn(STEEL)
        if back: pen.poly([Q(-0.56, -0.10), Q(-0.60, 0.40), Q(0.60, 0.40), Q(0.56, -0.10)], fill=shade(st, 0.9), outline=OUT, w=lw)
        pen.poly([Q(-0.52, -0.10), Q(-0.46, -0.56), Q(0.0, -0.78), Q(0.46, -0.56), Q(0.52, -0.10)], fill=st, outline=OUT, w=lw)
        if not back:
            pen.poly([Q(-0.56, -0.28), Q(0.56, -0.28), Q(0.50, -0.18), Q(-0.50, -0.18)], fill=shade(st, 0.92), outline=OUT, w=lw * 0.9)
            pen.line([Q(0.0, -0.24), Q(0.0, 0.26)], tn(STEEL_D), lw * 2.2)
            for sg in (-1, 1): pen.poly([Q(sg * 0.50, -0.14), Q(sg * 0.56, 0.30), Q(sg * 0.40, 0.30), Q(sg * 0.40, -0.10)], fill=shade(st, 0.9), outline=OUT, w=lw * 0.9)
        pen.line([Q(-0.30, -0.56), Q(-0.40, -0.20)], tn(STEEL_H), lw * 1.4)
    elif head == "celada":
        st = tn(STEEL); pen.poly([Q(-0.58, 0.10), Q(-0.54, -0.40), Q(-0.34, -0.74), Q(0.0, -0.86), Q(0.34, -0.74), Q(0.54, -0.40), Q(0.58, 0.10)] + ([Q(0.40, -0.10), Q(0.38, -0.34), Q(-0.38, -0.34), Q(-0.40, -0.10)] if not back else [Q(0.50, 0.24), Q(-0.50, 0.24)]), fill=st, outline=OUT, w=lw)
        pen.line([Q(-0.24, -0.72), Q(-0.42, -0.38)], tn(STEEL_H), lw * 1.4)
        if back: pen.poly([Q(-0.60, -0.06), Q(0.60, -0.06), Q(0.72, 0.26), Q(0.0, 0.36), Q(-0.72, 0.26)], fill=shade(st, 0.86), outline=OUT, w=lw); pen.line([Q(0.0, -0.84), Q(0.0, -0.08)], shade(st, 0.72), lw * 1.2)   # neck guard + comb
    elif head == "yelmo":
        st = tn(STEEL); pen.poly([Q(-0.50, 0.56), Q(-0.54, -0.30), Q(-0.44, -0.74), Q(0.44, -0.74), Q(0.54, -0.30), Q(0.50, 0.56)], fill=st, outline=OUT, w=lw)
        if not back:
            for sg in (-1, 1): pen.line([Q(sg * 0.08, -0.14), Q(sg * 0.44, -0.14)], (24, 20, 20), lw * 2.6)
            pen.line([Q(0, -0.72), Q(0, 0.54)], tn(GOLD), lw * 1.8)
    elif head == "frigio":
        bz = tn((196, 152, 72)); pen.poly([Q(-0.52, 0.06), Q(-0.48, -0.46), Q(-0.22, -0.82), Q(0.0, -1.04), Q(0.22, -0.82), Q(0.48, -0.46), Q(0.52, 0.06)] + ([Q(0.36, -0.28), Q(-0.36, -0.28)] if not back else []), fill=bz, outline=OUT, w=lw)
        if not back:
            for sg in (-1, 1): pen.poly([Q(sg * 0.52, -0.10), Q(sg * 0.32, -0.16), Q(sg * 0.26, 0.24), Q(sg * 0.42, 0.28)], fill=shade(bz, 0.9), outline=OUT, w=lw * 0.9)
    elif head == "tricornio":
        hc = tn(sp.get("cap", (34, 32, 36))); pen.poly([Q(-0.36, -0.44), Q(-0.30, -0.80), Q(0.30, -0.80), Q(0.36, -0.44)], fill=hc, outline=OUT, w=lw)
        e_ = [Q(-0.92, -0.56), Q(-0.40, -0.74), Q(0.0, -0.58), Q(0.40, -0.74), Q(0.92, -0.56), Q(0.40, -0.36), Q(0.0, -0.32), Q(-0.40, -0.36)]; pen.poly(e_, fill=shade(hc, 1.15), outline=OUT, w=lw); pen.line(e_[:5], tn(sp.get("band", (240, 236, 226))), lw * 1.5)
    elif head == "cardinal":
        rc = tn((176, 30, 40)); pen.poly([Q(-0.44, -0.40), Q(-0.34, -0.66), Q(0.0, -0.74), Q(0.34, -0.66), Q(0.44, -0.40)], fill=rc, outline=OUT, w=lw)
    if sp.get("crown"):
        _crown(pen, Q, u, tn, lw, -0.72 if head in ("armet", "bonnet") else -0.62)


# ------------------------------------------------------------------ weapons (arms.kit)
def pike(pen, hand, ang, h, other=None, lw=None):
    """5 m pike: ang degrees from vertical (+ forward); passes through the far hand when given"""
    lw = lw or max(1.5, h * 0.0065); a = math.radians(ang); up = (math.sin(a), -math.cos(a)); L = h * 2.1   # v10: shortened on purpose (true scale 3.2 h only where the script speaks of its size)
    p0 = (hand[0] - up[0] * L * 0.18, hand[1] - up[1] * L * 0.18); p1 = (hand[0] + up[0] * L * 0.82, hand[1] + up[1] * L * 0.82)
    pen.line([p0, p1], OUT, lw * 2.4); pen.line([p0, p1], WOOD, lw * 1.2)
    n = (-up[1], up[0]); b = h * 0.07
    pen.poly([(p1[0] + up[0] * b, p1[1] + up[1] * b), (p1[0] + n[0] * h * 0.012, p1[1] + n[1] * h * 0.012), (p1[0] - n[0] * h * 0.012, p1[1] - n[1] * h * 0.012)], fill=STEEL, outline=OUT, w=lw * 0.7)
    return p1


def arquebus(pen, hand, ang, h, d=1, lit=True, t=0.0, lw=None):
    """matchlock arquebus held at hand (trigger hand), ang = barrel angle from horizontal (deg, + up)"""
    lw = lw or max(1.5, h * 0.0065); a = math.radians(ang)
    f = (math.cos(a) * d, -math.sin(a)); n = (-f[1], f[0])
    L = h * 0.46
    butt = (hand[0] - f[0] * L * 0.30, hand[1] - f[1] * L * 0.30)
    muzzle = (hand[0] + f[0] * L * 0.70, hand[1] + f[1] * L * 0.70)
    stock = [(butt[0] + n[0] * h * 0.018 * d, butt[1] + n[1] * h * 0.018 * d), (hand[0] + n[0] * h * 0.010 * d, hand[1] + n[1] * h * 0.010 * d),
             (hand[0] + f[0] * L * 0.40, hand[1] + f[1] * L * 0.40), (hand[0] + f[0] * L * 0.40 - n[0] * h * 0.012 * d, hand[1] + f[1] * L * 0.40 - n[1] * h * 0.012 * d),
             (hand[0] - n[0] * h * 0.012 * d, hand[1] - n[1] * h * 0.012 * d), (butt[0] - n[0] * h * 0.026 * d, butt[1] - n[1] * h * 0.026 * d)]
    pen.poly(stock, fill=DARKWOOD, outline=OUT, w=lw * 0.9)
    pen.line([(hand[0] - f[0] * L * 0.05, hand[1] - f[1] * L * 0.05), muzzle], OUT, lw * 2.6); pen.line([(hand[0] - f[0] * L * 0.05, hand[1] - f[1] * L * 0.05), muzzle], STEEL_D, lw * 1.4)
    # serpentine + smouldering match
    sp_ = (hand[0] + f[0] * h * 0.02 - n[0] * h * 0.02 * d, hand[1] + f[1] * h * 0.02 - n[1] * h * 0.02 * d)
    pen.line([(hand[0] - n[0] * h * 0.012 * d, hand[1] - n[1] * h * 0.012 * d), sp_], STEEL_D, lw * 1.0)
    if lit:
        gl = 0.6 + 0.4 * math.sin(t * 17)
        pen.ellipse(sp_[0], sp_[1], h * 0.006, h * 0.006, fill=(255, int(150 + 80 * gl), 60), outline=None, w=0)
        for k in range(3):
            yy = sp_[1] - h * (0.02 + k * 0.022) - (t * h * 0.03) % (h * 0.02)
            pen.ellipse(sp_[0] + math.sin(t * 2 + k) * h * 0.008, yy, h * (0.006 + k * 0.003), h * (0.006 + k * 0.003), fill=(210, 206, 200, 90 - k * 25), outline=None, w=0)
    return dict(muzzle=muzzle, f=f, butt=butt)


def muzzle_blast(pen, muzzle, f, h, k):
    """k: 0..1 time since the shot (0 = flash)"""
    if k < 0 or k > 1: return
    if k < 0.18:   # flash
        r = h * 0.07 * (1 - k / 0.18)
        pts = []
        for i in range(10):
            a = math.atan2(f[1], f[0]) + (i - 4.5) * 0.25; rr = r * (1.8 if i % 2 == 0 else 0.8)
            pts.append((muzzle[0] + math.cos(a) * rr, muzzle[1] + math.sin(a) * rr))
        pen.poly([muzzle] + pts, fill=(255, 230, 140, 235), outline=None)
        pen.ellipse(muzzle[0] + f[0] * r * 0.5, muzzle[1] + f[1] * r * 0.5, r * 0.6, r * 0.6, fill=(255, 250, 220, 255), outline=None, w=0)
    for i in range(6):   # smoke puff rolling forward and rising
        u = min(1.0, k * 1.6 + i * 0.05)
        cx = muzzle[0] + f[0] * h * (0.06 + 0.28 * u) * (0.6 + i * 0.1); cy = muzzle[1] + f[1] * h * 0.1 * u - h * 0.08 * u * (i % 3) * 0.6
        r = h * (0.03 + 0.09 * u) * (0.7 + 0.12 * i)
        a = int(170 * (1 - k) ** 0.7)
        pen.ellipse(cx, cy, r, r * 0.8, fill=(232, 228, 220, a), outline=None, w=0)


def halberd(pen, hand, ang, h, lw=None):
    lw = lw or max(1.5, h * 0.0065); a = math.radians(ang); up = (math.sin(a), -math.cos(a)); n = (-up[1], up[0]); L = h * 0.95
    p0 = (hand[0] - up[0] * L * 0.3, hand[1] - up[1] * L * 0.3); p1 = (hand[0] + up[0] * L * 0.7, hand[1] + up[1] * L * 0.7)
    pen.line([p0, p1], OUT, lw * 2.4); pen.line([p0, p1], WOOD, lw * 1.2)
    c = (p1[0] - up[0] * h * 0.06, p1[1] - up[1] * h * 0.06)
    pen.poly([(c[0] + n[0] * h * 0.07, c[1] + n[1] * h * 0.07 - h * 0.02), (c[0] + n[0] * h * 0.08, c[1] + n[1] * h * 0.08 + h * 0.03), (c[0], c[1] + h * 0.035), (c[0], c[1] - h * 0.04)], fill=STEEL, outline=OUT, w=lw * 0.8)
    pen.poly([(c[0] - n[0] * h * 0.05, c[1] - n[1] * h * 0.05), (c[0], c[1] - h * 0.01), (c[0], c[1] + h * 0.015)], fill=STEEL, outline=OUT, w=lw * 0.8)
    pen.poly([(p1[0] + up[0] * h * 0.08, p1[1] + up[1] * h * 0.08), (p1[0] + n[0] * h * 0.01, p1[1] + n[1] * h * 0.01), (p1[0] - n[0] * h * 0.01, p1[1] - n[1] * h * 0.01)], fill=STEEL, outline=OUT, w=lw * 0.7)


def estoque(pen, hand, ang, h, lw=None):
    """long thrusting sword with a cross guard and knuckle ring"""
    lw = lw or max(1.5, h * 0.0065); a = math.radians(ang); up = (math.sin(a), -math.cos(a)); n = (-up[1], up[0]); L = h * 0.30
    pen.line([(hand[0] - n[0] * 0.035 * h, hand[1] - n[1] * 0.035 * h), (hand[0] + n[0] * 0.035 * h, hand[1] + n[1] * 0.035 * h)], GOLD, lw * 1.8)
    pen.ellipse(hand[0] + up[0] * h * 0.01 + n[0] * h * 0.02, hand[1] + up[1] * h * 0.01 + n[1] * h * 0.02, h * 0.018, h * 0.018, fill=None, outline=GOLD, w=lw * 1.0)
    tip = (hand[0] + up[0] * L, hand[1] + up[1] * L)
    pen.line([hand, tip], OUT, lw * 2.4); pen.line([hand, tip], STEEL_H, lw * 1.2)
    pen.ellipse(hand[0] - up[0] * h * 0.03, hand[1] - up[1] * h * 0.03, h * 0.012, h * 0.012, fill=GOLD, outline=OUT, w=lw * 0.6)


def lance(pen, hand, ang, h, col=(40, 70, 150), lw=None, t=0.0):
    lw = lw or max(1.5, h * 0.0065); a = math.radians(ang); up = (math.sin(a), -math.cos(a)); n = (-up[1], up[0]); L = h * 1.6
    p0 = (hand[0] - up[0] * L * 0.2, hand[1] - up[1] * L * 0.2); p1 = (hand[0] + up[0] * L * 0.8, hand[1] + up[1] * L * 0.8)
    pen.poly(limb_poly([p0, hand, p1], [0.016 * h, 0.026 * h, 0.010 * h]), fill=shade(col, 1.25), outline=OUT, w=lw * 0.9)
    for k in range(5):   # spiral paint
        q0 = _lp(hand, p1, 0.1 + k * 0.17); q1 = _lp(hand, p1, 0.18 + k * 0.17)
        pen.line([q0, q1], col, lw * 1.6)
    pen.poly(limb_poly([(hand[0] - up[0] * h * 0.02, hand[1] - up[1] * h * 0.02), (hand[0] + up[0] * h * 0.05, hand[1] + up[1] * h * 0.05)], [0.05 * h, 0.022 * h]), fill=STEEL, outline=OUT, w=lw * 0.8)   # vamplate
    tip = (p1[0] + up[0] * h * 0.06, p1[1] + up[1] * h * 0.06)
    pen.poly([tip, (p1[0] + n[0] * h * 0.012, p1[1] + n[1] * h * 0.012), (p1[0] - n[0] * h * 0.012, p1[1] - n[1] * h * 0.012)], fill=STEEL, outline=OUT, w=lw * 0.7)
    pw = math.sin(t * 8) * h * 0.012   # pennon
    q = _lp(hand, p1, 0.86)
    pen.poly([q, (q[0] - up[0] * h * 0.05 + n[0] * (h * 0.11 + pw), q[1] - up[1] * h * 0.05 + n[1] * (h * 0.11 + pw)), (q[0] - up[0] * h * 0.10, q[1] - up[1] * h * 0.10)], fill=(240, 236, 226), outline=OUT, w=lw * 0.7)


def montante(pen, hand, ang, h, lw=None):
    """two-handed sword of the landsknecht Doppelsöldner"""
    lw = lw or max(1.5, h * 0.0065); a = math.radians(ang); up = (math.sin(a), -math.cos(a)); n = (-up[1], up[0])
    tip = (hand[0] + up[0] * h * 0.55, hand[1] + up[1] * h * 0.55); pom = (hand[0] - up[0] * h * 0.14, hand[1] - up[1] * h * 0.14)
    pen.line([pom, hand], OUT, lw * 2.6); pen.line([pom, hand], DARKWOOD, lw * 1.5)
    pen.poly([(hand[0] + n[0] * 0.016 * h, hand[1] + n[1] * 0.016 * h), (tip[0] + n[0] * 0.006 * h, tip[1] + n[1] * 0.006 * h), (tip[0] + up[0] * 0.03 * h, tip[1] + up[1] * 0.03 * h),
              (tip[0] - n[0] * 0.006 * h, tip[1] - n[1] * 0.006 * h), (hand[0] - n[0] * 0.016 * h, hand[1] - n[1] * 0.016 * h)], fill=STEEL_H, outline=OUT, w=lw * 0.8)
    pen.line([(hand[0] - n[0] * 0.07 * h, hand[1] - n[1] * 0.07 * h), (hand[0] + n[0] * 0.07 * h, hand[1] + n[1] * 0.07 * h)], STEEL_D, lw * 2.0)
    q = _lp(hand, tip, 0.18)
    for sg in (-1, 1): pen.line([q, (q[0] + n[0] * sg * 0.03 * h - up[0] * 0.02 * h, q[1] + n[1] * sg * 0.03 * h - up[1] * 0.02 * h)], STEEL_D, lw * 1.4)


def banner(pen, hand, h, t, kind="borgona", d=1, lw=None):
    lw = lw or max(1.5, h * 0.0065); top = (hand[0], hand[1] - h * 0.75); bot = (hand[0], hand[1] + h * 0.2)
    pen.line([bot, top], OUT, lw * 2.6); pen.line([bot, top], WOOD, lw * 1.4)
    W_, H_ = h * 0.34, h * 0.24
    pts = []
    for i in range(7):
        u = i / 6; wv = math.sin(t * 3.4 - u * 4) * h * 0.02 * u
        pts.append((top[0] - d * W_ * u, top[1] + h * 0.01 + wv))
    bot_ = [(p[0], p[1] + H_) for p in pts[::-1]]
    poly = pts + bot_
    if kind == "borgona":
        pen.poly(poly, fill=(240, 234, 220), outline=OUT, w=lw)
        c = (top[0] - d * W_ * 0.5, top[1] + h * 0.01 + H_ * 0.5 + math.sin(t * 3.4 - 2) * h * 0.01)
        saltire(pen, c, H_ * 0.36, (196, 36, 30), lw)
    elif kind == "blanca":   # 1640s French infantry colour: white cross on a blue-and-red field
        pen.poly(poly, fill=(40, 70, 150), outline=OUT, w=lw)
        c = (top[0] - d * W_ * 0.5, top[1] + h * 0.01 + H_ * 0.5)
        pen.line([(c[0] - d * W_ * 0.5, c[1]), (c[0] + d * W_ * 0.5, c[1])], (244, 242, 234), lw * 4)
        pen.line([(c[0], c[1] - H_ * 0.5), (c[0], c[1] + H_ * 0.5)], (244, 242, 234), lw * 4)
    else:   # France: blue with golden fleurs
        pen.poly(poly, fill=(40, 70, 150), outline=OUT, w=lw)
        for (u, v) in ((0.22, 0.3), (0.62, 0.3), (0.42, 0.68), (0.82, 0.68)):
            p = pts[min(6, int(u * 6))]; fleur(pen, top[0] - d * W_ * u, p[1] + H_ * v, H_ * 0.15, GOLD)
    pen.ellipse(top[0], top[1] - h * 0.01, h * 0.012, h * 0.012, fill=GOLD, outline=OUT, w=lw * 0.6)


def musket(pen, hand, ang, h, d=1, lit=True, t=0.0, rest=None, lw=None):
    """v7: heavy musket (longer, heavier stock than the arquebus); rest = (x, ground) plants the forked rest under the barrel"""
    g_ = arquebus(pen, hand, ang, h * 1.22, d, lit=lit, t=t, lw=lw)
    if rest:
        lw = lw or max(1.5, h * 0.0065); m = g_["muzzle"]; f = g_["f"]
        fk = (m[0] - f[0] * h * 0.18, m[1] - f[1] * h * 0.18 + h * 0.01)
        rest = (fk[0] - f[0] * h * 0.02, rest[1])   # planted straight under the fork
        pen.line([rest, fk], OUT, lw * 2.2); pen.line([rest, fk], WOOD, lw * 1.1)
        pen.line([(fk[0] - h * 0.015, fk[1] - h * 0.02), fk, (fk[0] + h * 0.015, fk[1] - h * 0.02)], STEEL_D, lw * 1.2)
    return g_


def pistol(pen, hand, ang, h, d=1, lw=None):
    lw = lw or max(1.5, h * 0.0065); a = math.radians(ang); f = (math.cos(a) * d, -math.sin(a)); n = (-f[1], f[0])
    m = (hand[0] + f[0] * h * 0.14, hand[1] + f[1] * h * 0.14)
    pen.line([hand, m], OUT, lw * 2.6); pen.line([hand, m], STEEL_D, lw * 1.4)
    pen.poly([hand, (hand[0] - f[0] * h * 0.03 + n[0] * h * 0.03 * d, hand[1] - f[1] * h * 0.03 + n[1] * h * 0.03 * d), (hand[0] - f[0] * h * 0.06 + n[0] * h * 0.05 * d, hand[1] - f[1] * h * 0.06 + n[1] * h * 0.05 * d),
              (hand[0] - f[0] * h * 0.03 + n[0] * h * 0.06 * d, hand[1] - f[1] * h * 0.03 + n[1] * h * 0.06 * d)], fill=DARKWOOD, outline=OUT, w=lw * 0.8)
    pen.ellipse(hand[0] - f[0] * h * 0.06 + n[0] * h * 0.055 * d, hand[1] - f[1] * h * 0.06 + n[1] * h * 0.055 * d, h * 0.012, h * 0.012, fill=GOLD, outline=OUT, w=lw * 0.5)
    return dict(muzzle=m, f=f)


def baston(pen, hand, ang, h, lw=None):
    """commander's baton (bastón de mando)"""
    lw = lw or max(1.5, h * 0.0065); a = math.radians(ang); up = (math.sin(a), -math.cos(a))
    p0 = (hand[0] - up[0] * h * 0.05, hand[1] - up[1] * h * 0.05); p1 = (hand[0] + up[0] * h * 0.14, hand[1] + up[1] * h * 0.14)
    pen.line([p0, p1], OUT, lw * 3.0); pen.line([p0, p1], (60, 50, 90), lw * 2.0)
    for p in (p0, p1): pen.ellipse(p[0], p[1], lw * 1.4, lw * 1.4, fill=GOLD, outline=OUT, w=lw * 0.5)


def fusil(pen, hand, ang, h, d=1, bayo=1.0, lw=None):
    """v9: flintlock c. 1700; bayo 0..1 slides the bayonet on to the muzzle"""
    g_ = arquebus(pen, hand, ang, h * 1.12, d, lit=False, lw=lw); lw = lw or max(1.5, h * 0.0065); m, f = g_["muzzle"], g_["f"]
    if bayo > 0:
        off = (1 - bayo) * h * 0.16; a = (m[0] + f[0] * off, m[1] + f[1] * off); b = (a[0] + f[0] * h * 0.24, a[1] + f[1] * h * 0.24)
        pen.line([a, b], OUT, lw * 3.0); pen.line([a, b], STEEL_H, lw * 1.6); pen.ellipse(a[0], a[1], h * 0.011, h * 0.011, fill=STEEL_D, outline=OUT, w=lw * 0.5)
    return g_


def draw_weapon(pen, weapon, o, h, d, t, ang=None):
    hn = o.get("handN")
    if weapon == "fusil": fusil(pen, hn, ang if ang is not None else 84, h, d); return True
    if weapon == "musket": musket(pen, hn, ang if ang is not None else 104, h, d, lit=True, t=t); return True
    if weapon == "pistol": pistol(pen, hn, ang if ang is not None else -60, h, d); return True
    if weapon == "baston": baston(pen, hn, ang if ang is not None else 40 * d, h); return True
    if weapon == "rapier": estoque(pen, hn, ang if ang is not None else 30 * d, h); return True
    if weapon == "pike": pike(pen, hn, ang if ang is not None else 5 * d, h); return True
    if weapon == "arquebus":   # shouldered, at rest: barrel up over the shoulder
        arquebus(pen, hn, ang if ang is not None else 104, h, d, lit=True, t=t); return True
    if weapon == "halberd": halberd(pen, hn, ang if ang is not None else 8 * d, h); return True
    if weapon == "estoque": estoque(pen, hn, ang if ang is not None else 30 * d, h); return True
    if weapon == "lance": lance(pen, hn, ang if ang is not None else 10 * d, h, t=t); return True
    if weapon == "montante": montante(pen, hn, ang if ang is not None else 10 * d, h); return True
    if weapon in ("banner_borgona", "banner_fleur", "banner_blanca"): banner(pen, hn, h, t, weapon.split("_")[1], d); return True
    return False
