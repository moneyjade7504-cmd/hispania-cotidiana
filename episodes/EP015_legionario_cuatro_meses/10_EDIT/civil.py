# -*- coding: utf-8 -*-
"""HISTORY CIVILIAN MASTER V6.2 — angular-profile civilian rig, drawn in code.

Model lock (reference/PRIMARY_ANGULAR_PROFILE_LOCK.webp): small head (~1/7 of height), angular
forehead / pointed nose / square chin, simple dot eye + line brow, narrow neck and torso, long slim
legs with real thickness, clear dark-brown outline, flat muted fill with light cel shading.

draw_civ(pen, who, P, x, ground, h, d)  ->  dict of joints (hands, head, ...) for props.
  who: key of CAST (or a spec dict); P: pose dict (see pose()); d: +1 faces right, -1 faces left.
Walking uses a planted-foot gait: walk_pose(t, h, period) gives the pose and walk_x() the matching
root displacement, so the stance foot does not slide (MOTION_DNA).
"""
import math, random
from PIL import Image, ImageChops, ImageFilter
from ink import Pen, SS, W, H, lerp, clamp, mix, ease_io

OUT = (66, 42, 30)          # warm dark-brown ink
def shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c[:3])

# ------------------------------------------------------------------ cast (Character Bible IDs)
SKIN = [(232, 190, 150), (214, 168, 126), (196, 146, 104), (176, 124, 88)]
CAST = {
    # main family
    "elvira":  dict(sex="f", age=30, skin=SKIN[1], hair=(92, 58, 36), head="toca", toca=(236, 228, 208),
                    dress="long", cloth=(150, 74, 56), under=(226, 214, 186), belt=(92, 64, 40), sleeve="long",
                    hose=None, shoe=(118, 78, 48), build=1.0, trim=(214, 170, 80), apron=(222, 210, 180), iris=(98, 66, 40)),
    "pedro":   dict(sex="m", age=36, skin=SKIN[2], hair=(70, 46, 30), head="short", beard="full",
                    dress="tunic", cloth=(124, 110, 82), belt=(80, 56, 36), sleeve="long", hose=(88, 74, 58),
                    shoe=(110, 72, 44), build=1.08, trim=(96, 70, 48), pouch=True, iris=(80, 58, 40)),
    "mingo":   dict(sex="m", age=9, skin=SKIN[1], hair=(110, 70, 40), head="short", dress="tunic",
                    cloth=(186, 146, 76), belt=(110, 80, 50), sleeve="long", hose=(120, 100, 76), shoe=(118, 80, 50), trim=(140, 74, 50), iris=(96, 70, 40)),
    "sancha":  dict(sex="f", age=6, skin=SKIN[0], hair=(150, 96, 52), head="braid", dress="long",
                    cloth=(108, 120, 98), belt=(120, 90, 60), sleeve="long", shoe=(118, 80, 50), trim=(200, 120, 90), iris=(90, 110, 70)),
    "urraca":  dict(sex="f", age=66, skin=SKIN[0], hair=(200, 196, 188), head="toca", toca=(84, 76, 70),
                    dress="long", cloth=(96, 88, 104), belt=(70, 60, 50), sleeve="long", shoe=(100, 70, 46),
                    stoop=9, trim=(150, 140, 120), iris=(90, 90, 100)),
    # villagers (support / background)
    "aldeano1": dict(sex="m", age=28, skin=SKIN[1], hair=(60, 40, 28), head="coif", coif=(226, 216, 190),
                     dress="tunic", cloth=(170, 160, 128), belt=(90, 60, 40), sleeve="short", hose=(110, 90, 64), shoe=(110, 72, 44)),
    "aldeana1": dict(sex="f", age=24, skin=SKIN[2], hair=(54, 36, 26), head="bun", dress="long",
                     cloth=(98, 112, 132), under=(222, 210, 184), belt=(130, 96, 60), sleeve="long", shoe=(110, 72, 44), trim=(196, 150, 70), apron=(214, 202, 172)),
    "aldeano2": dict(sex="m", age=45, skin=SKIN[3], hair=(46, 34, 26), head="hat", hat=(206, 170, 96), beard="short",
                     dress="tunic", cloth=(132, 84, 56), belt=(76, 54, 36), sleeve="short", hose=(96, 84, 70), shoe=(100, 66, 40), build=1.12, pouch=True),
    "aldeana2": dict(sex="f", age=40, skin=SKIN[1], hair=(120, 70, 40), head="toca", toca=(214, 200, 168),
                     dress="long", cloth=(122, 128, 86), belt=(96, 70, 44), sleeve="long", shoe=(110, 72, 44), build=1.1, trim=(150, 80, 60), apron=(206, 194, 164)),
    "viejo":   dict(sex="m", age=70, skin=SKIN[0], hair=(214, 210, 200), head="bald", beard="white",
                    dress="tunic", cloth=(110, 96, 78), belt=(70, 52, 36), sleeve="long", hose=(90, 80, 66), shoe=(96, 66, 42), stoop=12),
    "mozo":    dict(sex="m", age=16, skin=SKIN[2], hair=(40, 30, 24), head="curly", dress="tunic",
                    cloth=(160, 120, 86), belt=(96, 70, 44), sleeve="short", hose=(130, 110, 84), shoe=(110, 72, 44)),
    "moderna": dict(sex="f", age=34, skin=SKIN[1], hair=(70, 44, 30), head="bun", dress="shirt", cloth=(196, 90, 70), belt=(196, 90, 70),
                    sleeve="short", hose=(70, 90, 130), shoe=(230, 230, 226)),
    "moderno": dict(sex="m", age=60, skin=SKIN[2], hair=(180, 176, 170), head="short", dress="shirt", cloth=(120, 150, 170), belt=(120, 150, 170),
                    sleeve="long", hose=(90, 84, 76), shoe=(60, 50, 44)),
    "clerigo": dict(sex="m", age=50, skin=SKIN[0], hair=(90, 80, 70), head="tonsure", dress="robe",
                    cloth=(52, 46, 44), belt=(200, 190, 170), sleeve="long", shoe=(70, 50, 36)),
}


# ------------------------------------------------------------------ geometry helpers
def _norm(v):
    l = math.hypot(*v) or 1.0
    return (v[0] / l, v[1] / l)

def limb_poly(pts, widths):
    """outline polygon around a polyline with per-point widths (smooth joints, no seams)"""
    L, R = [], []
    n = len(pts)
    for i in range(n):
        a = pts[max(0, i - 1)]; b = pts[min(n - 1, i + 1)]
        tx, ty = _norm((b[0] - a[0], b[1] - a[1])); nx, ny = -ty, tx
        w = widths[i] / 2
        L.append((pts[i][0] + nx * w, pts[i][1] + ny * w)); R.append((pts[i][0] - nx * w, pts[i][1] - ny * w))
    return L + R[::-1]

def _hull(pts):
    P_ = sorted(set((round(p[0], 2), round(p[1], 2)) for p in pts))
    if len(P_) < 3: return P_
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P_:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(P_):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]

def ik2(A, T, L1, L2, prefer):
    """two-bone IK: joint position for root A reaching target T; prefer(p)->score picks the bend side"""
    dx, dy = T[0] - A[0], T[1] - A[1]; D = math.hypot(dx, dy)
    D = max(1e-3, min(D, (L1 + L2) * 0.999)); ux, uy = dx / D * 1.0, dy / D * 1.0
    ux, uy = _norm((dx, dy))
    a = math.acos(clamp((L1 * L1 + D * D - L2 * L2) / (2 * L1 * D), -1, 1))
    c1 = (A[0] + L1 * (ux * math.cos(a) - uy * math.sin(a)), A[1] + L1 * (ux * math.sin(a) + uy * math.cos(a)))
    c2 = (A[0] + L1 * (ux * math.cos(-a) - uy * math.sin(-a)), A[1] + L1 * (ux * math.sin(-a) + uy * math.cos(-a)))
    J = c1 if prefer(c1) >= prefer(c2) else c2
    # place the end exactly at reach (if target too far, extend along the line)
    v = _norm((T[0] - J[0], T[1] - J[1]))
    E = (J[0] + v[0] * L2, J[1] + v[1] * L2)
    return J, E


# ------------------------------------------------------------------ poses
def pose(**k):
    p = dict(lean=0.0, tilt=0.0, bob=0.0, hip=(0.0, 0.0),
             legs=None,            # None = standing; ((ax, ay), (ax, ay)) ankle targets (near, far) in h units rel. to root x / ground
             armN=(8, 14), armF=(-6, 12),   # (shoulder deg from down, +forward; elbow flex deg)
             handN=None, handF=None,        # absolute hand targets (frame coords) -> arm IK
             eyes="open", brow="neutral", mouth="line", gaze=0.0, cheek=False,
             toeN=0.0, toeF=0.0, hem_sway=0.0)
    p.update(k)
    return p

def walk_pose(t, h, period=1.05, phase=0.0, stride=0.30, lift=0.045, carry=False, **k):
    """planted-foot gait. ankle x (h units) relative to the hip; body moves stride/(0.6*period) h/s."""
    def foot(q):
        q %= 1.0
        if q < 0.6:   # stance: foot slides backwards relative to body = planted in world
            u = q / 0.6; return (stride / 2 - u * stride, 0.0, 0.0)
        u = (q - 0.6) / 0.4; e = ease_io(u)
        return (-stride / 2 + e * stride, math.sin(math.pi * u) * lift, math.sin(math.pi * u) * 18)
    q = t / period + phase
    fN = foot(q); fF = foot(q + 0.5)
    sw = math.sin(2 * math.pi * (q + 0.3))
    p = pose(legs=((fN[0], fN[1]), (fF[0], fF[1])), toeN=fN[2], toeF=fF[2],
             bob=-abs(math.cos(2 * math.pi * q)) * 0.010 * h + 0.006 * h,
             lean=3.0, armN=(-sw * 20 + 2, 14 + max(0, -sw) * 16), armF=(sw * 20 + 2, 14 + max(0, sw) * 16),
             hem_sway=math.sin(2 * math.pi * q) * 0.012)
    if carry: p.update(armN=(38, 70))
    p.update(k)
    return p

def walk_speed(h, period=1.05, stride=0.30):
    return stride * h / (0.6 * period)

def blink(t, seed=0.0):
    per = 3.0 + (seed * 0.37) % 1.3; ph = (t + seed * 1.9) % per
    return "closed" if ph < 0.09 else ("half" if ph < 0.15 else "open")

def breathe(t, h, seed=0.0):
    return math.sin(t * 2.1 + seed) * 0.0035 * h


# ------------------------------------------------------------------ the figure
def draw_civ(pen, who, P, x, ground, h, d=1, light=None, shadow=True):
    sp = CAST[who] if isinstance(who, str) else who
    child = sp.get("age", 30) < 13
    tn = (lambda c: mix(c[:3], light[0], light[1])) if light else (lambda c: c[:3])
    lw = max(1.5, h * 0.0065)
    build = sp.get("build", 1.0)
    hh = h * (0.19 if child else 0.158)               # head height (v02: a little bigger so faces read)
    leg = h * (0.43 if child else 0.47)               # hip height above ankle
    L1 = L2 = leg * 0.5
    ank = h * 0.03
    torso = h * (0.26 if child else 0.30)
    stoop = sp.get("stoop", 0)
    lean = P["lean"] + stoop * 0.6
    X = lambda v: v * d
    gx = x + P["hip"][0] * h * d
    hip = (gx, ground - ank - leg * (1 - P["hip"][1]) - P["bob"])
    if P["legs"] is None:
        P = dict(P); P["legs"] = ((0.045, 0.0), (-0.035, 0.0))
    up = (math.sin(math.radians(lean)) * d, -math.cos(math.radians(lean)))
    fw = (math.cos(math.radians(lean)) * d, math.sin(math.radians(lean)))
    def B(fx_, uy_, base=hip):   # body frame point: fx_ forward, uy_ up (in h units)
        return (base[0] + fw[0] * fx_ * h + up[0] * uy_ * h, base[1] + fw[1] * fx_ * h + up[1] * uy_ * h)
    skin = tn(sp["skin"]); cloth = tn(sp["cloth"]); hose = tn(sp["hose"]) if sp.get("hose") else skin
    shoe = tn(sp.get("shoe", (110, 72, 44))); belt = tn(sp.get("belt", (90, 60, 40)))
    trim = tn(sp.get("trim", shade(sp["cloth"], 0.68)))
    out = {}

    if shadow:
        pen.ellipse(x + X(0.01 * h), ground + 0.004 * h, 0.14 * h, 0.018 * h, fill=(30, 22, 18, 70), outline=None, w=0)

    # ---- legs
    legs = []
    for i, (ax, ay) in enumerate(P["legs"]):
        A = (gx + X(ax * h) + X(0.008 * h * (1 if i == 0 else -1)), ground - ank - ay * h)
        hp = B(0.0 if i == 0 else -0.012, -0.01)
        J, E = ik2(hp, A, L1, L2, lambda p: p[0] * d)
        legs.append((hp, J, E, P["toeN"] if i == 0 else P["toeF"]))
    def draw_leg(L, far):
        hp, J, E, toe = L
        col = shade(hose, 0.86) if far else hose
        if far and sp.get("hose2"): col = shade(tn(sp["hose2"]), 0.86)
        if sp.get("armor") == "plate": col = shade(tn(_ren.STEEL), 0.86 if far else 1.0)
        calf = (lerp(J[0], E[0], 0.33), lerp(J[1], E[1], 0.33))
        wk = 1.0 if not child else 0.9
        pen.poly(limb_poly([hp, J, calf, E], [0.066 * h * wk * build, 0.042 * h * wk, 0.046 * h * wk, 0.03 * h * wk]), fill=col, outline=OUT, w=lw)
        _ren.leg(pen, sp, (hp, J, calf, E), h, lw, tn, far)
        # abarca (leather sandal): sole + toe, a strap line over the instep
        a = math.radians(toe) * -1 * d
        def F(u, v): return (E[0] + (X(u) * math.cos(a) - v * math.sin(a)) * h, E[1] + (X(u) * math.sin(a) + v * math.cos(a)) * h)
        sc = shade(shoe, 0.86) if far else shoe
        foot = [F(-0.028, -0.012), F(0.012, -0.016), F(0.060, 0.004), F(0.078, 0.018), F(0.072, 0.030), F(-0.030, 0.030), F(-0.036, 0.012)]
        pen.poly(foot, fill=col, outline=OUT, w=lw)
        pen.poly([F(-0.034, 0.020), F(0.076, 0.020), F(0.078, 0.032), F(-0.032, 0.032)], fill=sc, outline=OUT, w=lw * 0.9)
        pen.line([F(-0.020, 0.0), F(0.030, 0.010)], shade(sc, 0.8), lw * 1.1)
        pen.line([F(0.020, -0.006), F(0.050, 0.014)], shade(sc, 0.8), lw * 1.0)
    draw_leg(legs[1], True)

    # ---- far arm (behind the body)

    def arm(key, hand_t, far):
        a1, a2 = P[key]
        S = B(-0.005 if far else 0.008, torso / h - 0.035)
        Lu, Lf = h * 0.155, h * 0.145
        if hand_t is not None:
            Eb, Hd = ik2(S, hand_t, Lu, Lf, lambda p: -p[0] * d * 0.3 + p[1])
        else:
            a = math.radians(a1 + lean * 0.4)
            Eb = (S[0] + math.sin(a) * Lu * d, S[1] + math.cos(a) * Lu)
            b = a + math.radians(a2)
            Hd = (Eb[0] + math.sin(b) * Lf * d, Eb[1] + math.cos(b) * Lf)
        return S, Eb, Hd
    def draw_arm(S, Eb, Hd, far):
        k_ = 0.86 if far else 1.0
        sl = sp.get("sleeve", "long")
        armw = [0.044 * h, 0.034 * h, 0.026 * h]
        v0 = _norm((Eb[0] - S[0], Eb[1] - S[1])); S0 = (S[0] - v0[0] * 0.024 * h, S[1] - v0[1] * 0.024 * h)
        if sl == "long":
            pen.poly(limb_poly([S0, S, Eb, Hd], [0.024 * h] +  [armw[0] + 0.006 * h, armw[1] + 0.006 * h, armw[2] + 0.008 * h]), fill=shade(cloth, k_), outline=OUT, w=lw)
        else:
            pen.poly(limb_poly([S0, S, Eb, Hd], [0.02 * h] + armw), fill=shade(skin, k_), outline=OUT, w=lw)
            mid = (lerp(S[0], Eb[0], 0.62), lerp(S[1], Eb[1], 0.62))
            pen.poly(limb_poly([S0, S, mid], [0.026 * h, armw[0] + 0.008 * h, armw[0] + 0.006 * h]), fill=shade(cloth, k_), outline=OUT, w=lw)
        _ren.arm(pen, sp, S0, S, Eb, Hd, h, lw, tn, k_)
        # hand: small mitten along the forearm direction with a thumb
        v = _norm((Hd[0] - Eb[0], Hd[1] - Eb[1])); n_ = (-v[1], v[0])
        hl, hw = 0.052 * h, 0.016 * h
        pts = [(Hd[0] + n_[0] * hw, Hd[1] + n_[1] * hw), (Hd[0] + v[0] * hl * 0.8 + n_[0] * hw * 0.9, Hd[1] + v[1] * hl * 0.8 + n_[1] * hw * 0.9),
               (Hd[0] + v[0] * hl, Hd[1] + v[1] * hl), (Hd[0] + v[0] * hl * 0.8 - n_[0] * hw, Hd[1] + v[1] * hl * 0.8 - n_[1] * hw),
               (Hd[0] - n_[0] * hw, Hd[1] - n_[1] * hw)]
        pen.poly(pts, fill=shade(_ren.hand_col(sp, tn, skin), k_), outline=OUT, w=lw * 0.9)
        th = d * (1 if not far else 1)
        pen.line([(Hd[0] + v[0] * hl * 0.25 + n_[0] * hw * th, Hd[1] + v[1] * hl * 0.25 + n_[1] * hw * th),
                  (Hd[0] + v[0] * hl * 0.55 + n_[0] * hw * 1.7 * th, Hd[1] + v[1] * hl * 0.55 + n_[1] * hw * 1.7 * th)], OUT, lw * 0.9)
        pen.line([(Hd[0] + v[0] * hl * 0.62, Hd[1] + v[1] * hl * 0.62), (Hd[0] + v[0] * hl * 0.92, Hd[1] + v[1] * hl * 0.92)], shade(skin, 0.62 * k_), lw * 0.6)
        if sl == "long":   # embroidered cuff just above the hand
            cw_ = (armw[2] + 0.008 * h) / 2; c0 = (Hd[0] - v[0] * 0.012 * h, Hd[1] - v[1] * 0.012 * h)
            pen.line([(c0[0] + n_[0] * cw_, c0[1] + n_[1] * cw_), (c0[0] - n_[0] * cw_, c0[1] - n_[1] * cw_)], shade(trim, k_), lw * 2.0)
        return (Hd[0] + v[0] * hl * 0.6, Hd[1] + v[1] * hl * 0.6)
    aF = arm("armF", P["handF"], True)
    out["handF"] = draw_arm(*aF, True)

    draw_leg(legs[0], False)

    # ---- body garment
    kneeN = legs[0][1]; kneeF = legs[1][1]
    def body_x(p):   # forward coordinate of a frame point in h units
        return ((p[0] - hip[0]) * fw[0] + (p[1] - hip[1]) * fw[1]) / h
    dress = sp.get("dress", "tunic")
    sway = P.get("hem_sway", 0.0) * h
    t_ = torso / h
    bw = 1.0 * build
    # skirt: hull around the real leg geometry, so it drapes in any pose (stand, walk, kneel, sit)
    sk = [B(-0.050 * bw, 0.06), B(0.050 * bw, 0.06), B(-0.060 * bw, -0.04), B(0.060 * bw, -0.04)]
    lows = []
    for (hp_, J_, E_, _) in legs:
        if dress in ("long", "robe"):
            lo = (lerp(J_[0], E_[0], 0.88), lerp(J_[1], E_[1], 0.88)); fl = 0.05 * h
            pts_ = [J_, lo]
        elif dress == "shirt":
            lo = (lerp(hp_[0], J_[0], 0.25), lerp(hp_[1], J_[1], 0.25)); fl = 0.03 * h
            pts_ = [lo]
        else:
            lo = (lerp(hp_[0], J_[0], 1.12), lerp(hp_[1], J_[1], 1.12)); fl = 0.045 * h
            pts_ = [lo]
        lows.append(lo)
        for q in pts_:
            sk += [(q[0] - fl + sway, q[1] + 0.008 * h), (q[0] + fl + sway, q[1] + 0.008 * h)]
    sk = _hull(sk)
    bod = [B(-0.022, t_ + 0.035), B(-0.050 * bw, t_ + 0.005), B(-0.060 * bw, t_ - 0.10), B(-0.050 * bw, 0.06), B(-0.058 * bw, -0.04),
           B(0.058 * bw, -0.04), B(0.050 * bw, 0.06), B(0.062 * bw + (0.006 if sp["sex"] == "f" and not child else 0), t_ - 0.11),
           B(0.046 * bw, t_ - 0.01), B(0.022, t_ + 0.035)]
    if sp.get("cloak"):   # wool mantle hanging from the shoulders behind the body
        ck = tn(sp["cloak"])
        cape = [B(0.02, t_ + 0.03), B(-0.07 * bw, t_ + 0.0), B(-0.10 * bw, t_ - 0.20), B(-0.11 * bw, -0.18 + sway / h), B(0.0, -0.20 + sway / h), B(-0.02, t_ - 0.10)]
        pen.poly(cape, fill=ck, outline=OUT, w=lw)
        import wardrobe; wardrobe.cloak(pen, [cape], sp, h, lw, tn, d)
        pen.line([B(-0.06 * bw, t_ - 0.06), B(-0.08 * bw, -0.16)], shade(ck, 0.8), lw * 0.8)
    pen.poly(sk, fill=OUT, outline=OUT, w=lw * 2); pen.poly(bod, fill=OUT, outline=OUT, w=lw * 2)
    pen.poly(sk, fill=cloth, outline=None); pen.poly(bod, fill=cloth, outline=None)
    import wardrobe; wardrobe.garment(pen, [sk, bod], sp, h, lw, tn, d, hem_y=max(p_[1] for p_ in sk), sway=sway)
    if sp.get("under") and dress == "long":   # linen undershirt showing at the neckline
        pen.poly([B(-0.012, t_ + 0.036), B(0.022, t_ + 0.036), B(0.030, t_ + 0.005), B(0.0, t_ - 0.006)], fill=tn(sp["under"]), outline=OUT, w=lw * 0.8)
    # hem trim: a band just inside the bottom edge of the garment hull
    ymax = max(p_[1] for p_ in sk)
    hem = sorted([p_ for p_ in sk if p_[1] > ymax - 0.035 * h], key=lambda p_: p_[0])
    if len(hem) >= 2 and dress != "shirt":
        pen.line([(p_[0], p_[1] - 0.012 * h) for p_ in hem], trim, lw * 2.2)
        pen.line([(p_[0], p_[1] - 0.026 * h) for p_ in hem], shade(trim, 0.8), lw * 0.7)
    # apron (women): front panel from the belt to below the knee
    if sp.get("apron") and dress == "long" and len(hem) >= 2:
        ap = tn(mix(sp["apron"], sp["cloth"], 0.35))
        fr = hem[-1] if d > 0 else hem[0]; bot = fr[1] - 0.05 * h
        apx = [B(0.004, 0.068), B(0.058 * bw, 0.068), (fr[0] - 0.006 * h * d, bot), (fr[0] - 0.085 * h * d, bot)]
        pen.poly(apx, fill=ap, outline=OUT, w=lw * 0.9)
        pen.line([lerp_pt(apx[0], apx[3], 0.25), lerp_pt(apx[0], apx[3], 0.95)], shade(ap, 0.84), lw * 0.7)
    # folds
    fold = shade(cloth, 0.78)
    if dress in ("long", "robe", "tunic"):
        for fx_, k_ in ((0.04, 0.7), (-0.045, 0.6)):
            a_ = B(fx_ * bw, 0.03); lo_ = lows[0] if fx_ > 0 else lows[1]
            pen.line([a_, (lerp(a_[0], lo_[0] + (0.02 * h * d if fx_ > 0 else -0.02 * h * d), k_), lerp(a_[1], lo_[1], k_))], fold, lw * 0.7)
        pen.line([B(-0.04 * bw, 0.10), B(-0.01, 0.085), B(0.03 * bw, 0.10)], fold, lw * 0.7)   # blouson over the belt
    if dress != "shirt":
        pen.line([B(0.015, 0.02), (lerp(B(0.015, 0.02)[0], lows[0][0], 0.92), lerp(B(0.015, 0.02)[1], lows[0][1], 0.92))], fold, lw * 0.9)
        pen.line([B(-0.025, 0.0), (lerp(B(-0.025, 0.0)[0], lows[1][0], 0.92), lerp(B(-0.025, 0.0)[1], lows[1][1], 0.92))], fold, lw * 0.9)
    pen.line([B(0.03, t_ - 0.06), B(0.01, t_ - 0.14)], fold, lw * 0.8)
    if sp.get("patch"):   # mended clothes: two darker patches with stitches
        for (px_, py_) in ((0.0, t_ - 0.12), (-0.02, -0.08)):
            q = [B(px_ - 0.022, py_ + 0.02), B(px_ + 0.022, py_ + 0.02), B(px_ + 0.022, py_ - 0.02), B(px_ - 0.022, py_ - 0.02)]
            pen.poly(q, fill=shade(cloth, 0.72), outline=OUT, w=lw * 0.6)
    if sp.get("cloak"):   # clasp at the throat
        pen.ellipse(*B(0.024, t_ + 0.02), 0.009 * h, 0.009 * h, fill=(200, 170, 90), outline=OUT, w=lw * 0.6)
    # neckline trim
    if dress != "shirt":
        pen.line([B(-0.024, t_ + 0.030), B(0.0, t_ + 0.012), B(0.026, t_ + 0.030)], trim, lw * 1.6)
    if sp.get("mail"):   # lorica hamata: iron mail shirt over the red tunic, ring rows
        mt = tn((132, 134, 138)); mc = shade(mt, 0.72)
        pen.poly([B(-0.052 * bw, t_ + 0.0), B(-0.012, t_ + 0.024), B(0.046 * bw, t_ + 0.004), B(0.064 * bw, t_ - 0.10), B(0.058 * bw, 0.02), B(-0.058 * bw, 0.02)], fill=mt, outline=OUT, w=lw)
        for r_ in range(9):
            yy = t_ - 0.01 - r_ * 0.034
            for c_ in range(5):
                xx = -0.045 * bw + c_ * 0.022 * bw + (r_ % 2) * 0.011
                pen.line([B(xx - 0.006, yy), B(xx, yy - 0.008), B(xx + 0.006, yy)], mc, lw * 0.55)
    if sp.get("cuirass"):   # bronze muscle cuirass + leather pteruges
        bz = tn((196, 152, 72))
        for k_ in range(6):
            x0 = -0.05 * bw + k_ * 0.019 * bw
            pen.poly([B(x0, 0.06), B(x0 + 0.016 * bw, 0.06), B(x0 + 0.016 * bw, -0.035), B(x0, -0.035)], fill=tn((130, 86, 50)), outline=OUT, w=lw * 0.6)
        pen.poly([B(-0.054 * bw, t_ - 0.005), B(-0.010, t_ + 0.022), B(0.040 * bw, t_ + 0.004), B(0.064 * bw, t_ - 0.10), B(0.056 * bw, 0.06), B(-0.054 * bw, 0.06)], fill=bz, outline=OUT, w=lw)
        pen.line([B(0.040 * bw, t_ - 0.06), B(0.048 * bw, t_ - 0.12), B(0.030 * bw, t_ - 0.15)], shade(bz, 0.75), lw * 0.9)
        pen.line([B(0.010, t_ - 0.02), B(0.02, t_ - 0.20)], (240, 214, 140), lw * 1.2)
    if sp.get("toga"):   # white wool toga: drape from the far shoulder across the chest to the near hip
        tg = tn(sp.get("toga_col", (236, 230, 214)))
        pen.poly([B(-0.04 * bw, t_ + 0.03), B(0.0, t_ + 0.035), B(0.065 * bw, -0.05), B(0.035 * bw, -0.08), B(-0.03 * bw, t_ - 0.05)], fill=tg, outline=OUT, w=lw)
        for k_ in range(3):
            pen.line([B(-0.02 + k_ * 0.015, t_ + 0.0), B(0.03 + k_ * 0.012, -0.04)], shade(tg, 0.82), lw * 0.7)
        if sp.get("clavus"):
            pen.line([B(0.045 * bw, t_ - 0.02), B(0.050 * bw, -0.10)], tn(sp["clavus"]), lw * 1.8)
    _ren.torso_side(pen, sp, B, t_, bw, h, lw, tn, d)
    # belt + buckle (+ leather pouch for working men)
    pen.poly([B(-0.052 * bw, 0.075), B(0.052 * bw, 0.075), B(0.052 * bw, 0.052), B(-0.052 * bw, 0.052)], fill=belt, outline=OUT, w=lw * 0.9)
    pen.poly([B(0.030 * bw, 0.079), B(0.046 * bw, 0.079), B(0.046 * bw, 0.048), B(0.030 * bw, 0.048)], fill=(196, 170, 110), outline=OUT, w=lw * 0.7)
    if sp.get("pouch") and not child:
        pen.poly([B(-0.040 * bw, 0.056), B(-0.006, 0.056), B(-0.004, 0.012), B(-0.022, 0.0), B(-0.042 * bw, 0.014)], fill=shade(belt, 1.15), outline=OUT, w=lw * 0.8)
        pen.line([B(-0.038 * bw, 0.040), B(-0.008, 0.040)], shade(belt, 0.8), lw * 0.7)
    if dress == "robe":
        pen.line([B(0.02, 0.05), B(0.03, -0.12)], belt, lw * 1.4)
    out["belt"] = B(0.06 * bw, 0.06); out["back"] = B(-0.06, t_ - 0.05); out["hip"] = hip

    # ---- neck + head
    nk0 = B(0.004, t_ + 0.02); nk1 = B(0.010, t_ + 0.07)
    pen.poly(limb_poly([nk0, nk1], [0.036 * h, 0.032 * h]), fill=skin, outline=OUT, w=lw)
    if sp.get("torque"):
        tq = B(0.006, t_ + 0.03); pen.ellipse(tq[0], tq[1], 0.026 * h, 0.008 * h, fill=None, outline=tn((214, 170, 70)), w=lw * 1.8)
    hc = B(0.014, t_ + 0.07 + 0.36 * hh / h)
    tilt = P["tilt"] + lean * 0.4 - stoop * 0.2
    draw_head(pen, sp, P, hc, hh, d, tilt, tn, lw, child)
    out["head"] = hc; out["mouth"] = _hp(hc, hh, d, tilt, 0.44, 0.27)
    out["eye"] = _hp(hc, hh, d, tilt, 0.21, -0.03)

    # ---- near arm
    aN = arm("armN", P["handN"], False)
    out["handN"] = draw_arm(*aN, False)
    out["elbowN"] = aN[1]; out["shoulder"] = aN[0]
    return out


def lerp_pt(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _hp(c, u, d, tilt, x, y):
    a = math.radians(tilt * d)
    px, py = x * u * d, y * u
    return (c[0] + px * math.cos(a) - py * math.sin(a), c[1] + px * math.sin(a) + py * math.cos(a))


def draw_head(pen, sp, P, c, u, d, tilt, tn, lw, child):
    Q = lambda x, y: _hp(c, u, d, tilt, x, y)
    skin = tn(sp["skin"]); hair = tn(sp["hair"]); head = sp.get("head", "short")
    if head in _ren.HEADS: head = ("long" if sp.get("longhair") else "short") if head not in ("armet", "zischagge", "yelmo") else "bald"
    old = sp.get("age", 30) >= 60
    # back elements
    if head == "bun":
        pen.ellipse(*Q(-0.42, -0.10), 0.14 * u, 0.14 * u, fill=hair, outline=OUT, w=lw)
    if head == "braid":
        pts = [Q(-0.30, 0.05), Q(-0.36, 0.40), Q(-0.33, 0.75), Q(-0.28, 0.95)]
        pen.poly(limb_poly(pts, [0.16 * u, 0.13 * u, 0.11 * u, 0.08 * u]), fill=hair, outline=OUT, w=lw)
        for k in range(3):
            pen.line([Q(-0.37, 0.25 + k * 0.22), Q(-0.27, 0.33 + k * 0.22)], shade(hair, 0.7), lw * 0.8)
    if head == "toca":   # linen head-cloth falling behind onto the shoulders
        tc = tn(sp["toca"])
        pen.poly([Q(0.20, -0.47), Q(-0.10, -0.58), Q(-0.42, -0.40), Q(-0.52, 0.0), Q(-0.58, 0.55), Q(-0.40, 0.95),
                  Q(-0.05, 0.85), Q(0.05, 0.55)], fill=tc, outline=OUT, w=lw)
    # face (profile, angular)
    chin = 0.48 if not old else 0.46
    face = [Q(-0.05, -0.52), Q(0.24, -0.46), Q(0.36, -0.26), Q(0.39, -0.08), Q(0.38, 0.0),
            Q(0.53 if not child else 0.47, 0.13), Q(0.40, 0.17), Q(0.41, 0.23), Q(0.39, 0.28),
            Q(0.40, 0.36 if not child else 0.33), Q(0.36, chin - 0.02), Q(0.24, chin), Q(0.02, 0.42),
            Q(-0.12, 0.30), Q(-0.36, 0.10), Q(-0.40, -0.12), Q(-0.30, -0.40)]
    if child:
        face = [Q(*((p_x, p_y))) for p_x, p_y in
                [(-0.05, -0.52), (0.24, -0.47), (0.37, -0.26), (0.40, -0.06), (0.39, 0.02), (0.47, 0.13), (0.39, 0.17),
                 (0.40, 0.24), (0.38, 0.29), (0.38, 0.35), (0.32, 0.43), (0.20, 0.45), (0.02, 0.40), (-0.12, 0.30),
                 (-0.38, 0.10), (-0.42, -0.14), (-0.30, -0.42)]]
    pen.poly(face, fill=skin, outline=OUT, w=lw)
    if P.get("cheek"):     # puffed cheek (blowing)
        pen.ellipse(*Q(0.27, 0.20), 0.12 * u, 0.10 * u, fill=skin, outline=OUT, w=lw * 0.8)
        pen.poly([Q(0.20, 0.10), Q(0.38, 0.14), Q(0.40, 0.30), Q(0.22, 0.30)], fill=skin, outline=None)
    # ear
    if head not in ("toca", "coif", "hood", "galea", "long"):
        pen.ellipse(*Q(-0.04, 0.03), 0.065 * u, 0.095 * u, fill=skin, outline=OUT, w=lw * 0.9)
        pen.line([Q(-0.05, -0.01), Q(-0.03, 0.06)], shade(skin, 0.7), lw * 0.8)
    # hair / headwear
    if head == "long":   # long hair falling behind onto the shoulders (Celtiberians)
        pen.poly([Q(0.10, -0.50), Q(-0.30, -0.56), Q(-0.56, -0.20), Q(-0.62, 0.40), Q(-0.50, 0.95), Q(-0.20, 0.90), Q(-0.14, 0.30), Q(-0.10, -0.10)], fill=hair, outline=OUT, w=lw)
        for k_ in range(3):
            pen.line([Q(-0.30 - k_ * 0.08, -0.30), Q(-0.40 - k_ * 0.06, 0.70)], shade(hair, 0.72), lw * 0.7)
    if head in ("short", "bun", "braid", "curly", "kettle", "cap", "galea", "long"):
        top = [Q(0.30, -0.36), Q(0.20, -0.53), Q(-0.10, -0.62), Q(-0.40, -0.46), Q(-0.46, -0.10),
               Q(-0.38, 0.16), Q(-0.24, 0.14), Q(-0.14, -0.02), Q(0.04, -0.20), Q(0.20, -0.26)]
        if head in ("bun", "braid"):
            top = [Q(0.32, -0.30), Q(0.22, -0.53), Q(-0.10, -0.60), Q(-0.42, -0.42), Q(-0.46, -0.05),
                   Q(-0.36, 0.20), Q(-0.20, 0.12), Q(-0.12, -0.10), Q(0.06, -0.24), Q(0.22, -0.26)]
        pen.poly(top, fill=hair, outline=OUT, w=lw)
        if head == "curly":
            for k in range(5):
                pen.ellipse(*Q(-0.30 + k * 0.13, -0.52 + abs(k - 2) * 0.04), 0.09 * u, 0.08 * u, fill=hair, outline=OUT, w=lw * 0.8)
        pen.line([Q(0.10, -0.42), Q(-0.18, -0.34)], shade(hair, 0.7), lw * 0.8)
        pen.line([Q(-0.05, -0.50), Q(-0.32, -0.20)], shade(hair, 0.7), lw * 0.8)
        pen.line([Q(0.06, -0.50), Q(-0.14, -0.54), Q(-0.30, -0.46)], tuple(min(255, int(v * 1.35 + 30)) for v in hair) + (150,), lw * 1.4)   # sheen
    elif head == "bald":
        pen.poly([Q(-0.12, -0.10), Q(-0.42, -0.12), Q(-0.40, 0.16), Q(-0.22, 0.20)], fill=hair, outline=OUT, w=lw * 0.9)
    elif head == "tonsure":
        pen.poly([Q(0.30, -0.36), Q(0.24, -0.46), Q(-0.32, -0.46), Q(-0.46, -0.10), Q(-0.38, 0.16), Q(-0.22, 0.14),
                  Q(-0.14, -0.04), Q(0.04, -0.22), Q(0.20, -0.28)], fill=hair, outline=OUT, w=lw)
    elif head == "coif":   # close linen cap tied under the chin
        cf = tn(sp["coif"])
        pen.poly([Q(0.30, -0.34), Q(0.20, -0.55), Q(-0.12, -0.64), Q(-0.44, -0.44), Q(-0.48, -0.02), Q(-0.36, 0.28),
                  Q(-0.10, 0.24), Q(-0.02, -0.02), Q(0.10, -0.22), Q(0.24, -0.26)], fill=cf, outline=OUT, w=lw)
        pen.line([Q(-0.08, 0.22), Q(0.10, 0.46)], shade(cf, 0.75), lw * 1.2)
        pen.line([Q(0.06, -0.40), Q(-0.30, -0.36)], shade(cf, 0.8), lw * 0.8)
    elif head == "toca":
        tc = tn(sp["toca"])
        pen.poly([Q(0.32, -0.30), Q(0.22, -0.50), Q(-0.06, -0.62), Q(-0.40, -0.48), Q(-0.50, -0.10), Q(-0.40, 0.26),
                  Q(-0.12, 0.30), Q(-0.06, 0.02), Q(0.08, -0.22), Q(0.24, -0.27)], fill=tc, outline=OUT, w=lw)
        # barbuquejo: band under the chin
        pen.poly([Q(-0.10, 0.26), Q(0.04, 0.44), Q(0.20, 0.53), Q(0.23, 0.48), Q(0.06, 0.38), Q(-0.04, 0.22)], fill=tc, outline=OUT, w=lw * 0.9)
        pen.line([Q(0.00, -0.46), Q(-0.36, -0.30)], shade(tc, 0.82), lw * 0.8)
        pen.line([Q(-0.30, 0.10), Q(-0.46, 0.60)], shade(tc, 0.82), lw * 0.8)
        if sp.get("hair") and not old:
            pen.poly([Q(0.30, -0.30), Q(0.24, -0.27), Q(0.12, -0.22), Q(0.20, -0.33)], fill=hair, outline=None)
    if head == "kettle":   # iron kettle hat (soldiers)
        mt = tn((150, 150, 156))
        pen.poly([Q(-0.40, -0.40), Q(-0.32, -0.70), Q(0.0, -0.80), Q(0.30, -0.70), Q(0.38, -0.40)], fill=mt, outline=OUT, w=lw)
        pen.poly([Q(-0.66, -0.36), Q(0.70, -0.44), Q(0.66, -0.30), Q(-0.62, -0.24)], fill=shade(mt, 0.9), outline=OUT, w=lw)
        pen.line([Q(-0.20, -0.70), Q(-0.30, -0.46)], (220, 222, 226), lw * 1.2)
    elif head == "cap":    # round felt cap
        cp = tn(sp.get("cap", (110, 80, 54)))
        pen.poly([Q(0.30, -0.34), Q(0.22, -0.56), Q(-0.10, -0.68), Q(-0.42, -0.52), Q(-0.48, -0.30)], fill=cp, outline=OUT, w=lw)
        pen.line([Q(-0.46, -0.32), Q(0.30, -0.36)], shade(cp, 0.75), lw * 1.3)
    elif head == "galea":   # bronze Montefortino-type helmet: knob, neck guard, cheek piece, horsehair crest
        bz = tn((196, 152, 72)); cr = tn(sp.get("crest", (150, 34, 30)))
        pen.poly([Q(-0.60, -0.10), Q(-0.66, 0.02), Q(-0.40, 0.04), Q(-0.40, -0.10)], fill=bz, outline=OUT, w=lw)
        pen.poly([Q(-0.44, -0.10), Q(-0.40, -0.52), Q(-0.10, -0.70), Q(0.22, -0.60), Q(0.36, -0.34), Q(0.32, -0.20), Q(-0.40, -0.12)], fill=bz, outline=OUT, w=lw)
        pen.poly([Q(0.04, -0.24), Q(0.20, -0.24), Q(0.18, 0.18), Q(0.06, 0.24)], fill=shade(bz, 0.92), outline=OUT, w=lw * 0.9)
        pen.poly([Q(-0.30, -0.66), Q(-0.10, -0.98), Q(0.24, -0.92), Q(0.10, -0.66)], fill=cr, outline=OUT, w=lw)
        pen.line([Q(-0.26, -0.40), Q(0.02, -0.62)], (240, 214, 140), lw * 1.2)
    elif head == "hood":   # wool hood (capirote) covering head and shoulders, point falling behind
        hd = tn(sp.get("hood", (110, 96, 78)))
        pen.poly([Q(0.32, -0.30), Q(0.22, -0.52), Q(-0.10, -0.66), Q(-0.50, -0.50), Q(-0.90, -0.30), Q(-0.60, -0.10), Q(-0.56, 0.40), Q(-0.40, 0.95),
                  Q(0.00, 0.90), Q(0.10, 0.55), Q(-0.06, 0.30), Q(-0.06, 0.02), Q(0.08, -0.22), Q(0.24, -0.27)], fill=hd, outline=OUT, w=lw)
        pen.line([Q(0.0, -0.46), Q(-0.40, -0.30)], shade(hd, 0.8), lw * 0.8)
    elif head == "hat":    # broad straw hat for the fields
        ht = tn(sp["hat"])
        pen.poly([Q(0.28, -0.34), Q(0.20, -0.52), Q(-0.10, -0.60), Q(-0.40, -0.44), Q(-0.44, -0.06), Q(-0.36, 0.14),
                  Q(-0.20, 0.12), Q(-0.10, -0.06), Q(0.10, -0.22)], fill=hair, outline=OUT, w=lw)
        pen.poly([Q(-0.30, -0.42), Q(-0.24, -0.78), Q(0.18, -0.78), Q(0.26, -0.44)], fill=ht, outline=OUT, w=lw)
        pen.poly([Q(-0.78, -0.40), Q(0.74, -0.46), Q(0.70, -0.36), Q(-0.74, -0.30)], fill=ht, outline=OUT, w=lw)
        pen.line([Q(-0.27, -0.52), Q(0.24, -0.54)], shade(ht, 0.7), lw * 1.3)
    # beard
    bd = sp.get("beard")
    if bd:
        bc = tn((226, 222, 214)) if bd == "white" else hair
        if bd in ("full", "white"):
            pen.poly([Q(-0.06, 0.06), Q(0.10, 0.24), Q(0.34, 0.31), Q(0.43, 0.36), Q(0.40, 0.52), Q(0.22, 0.62),
                      Q(0.02, 0.50), Q(-0.10, 0.28)], fill=bc, outline=OUT, w=lw)
            pen.poly([Q(0.27, 0.22), Q(0.43, 0.20), Q(0.42, 0.25), Q(0.30, 0.27)], fill=bc, outline=OUT, w=lw * 0.8)
        else:
            pen.poly([Q(-0.04, 0.10), Q(0.10, 0.30), Q(0.38, 0.36), Q(0.38, 0.47), Q(0.22, 0.50), Q(0.02, 0.42)], fill=bc, outline=OUT, w=lw * 0.9)
        for k_ in range(4):   # beard strands
            pen.line([Q(0.02 + k_ * 0.09, 0.30 + k_ * 0.02), Q(0.06 + k_ * 0.09, 0.44 + k_ * 0.03)], shade(bc, 0.72), lw * 0.6)
    # eye + brow
    e = P.get("eyes", "open"); ex, ey = 0.205 + P.get("gaze", 0.0) * 0.03, -0.03
    fem = sp.get("sex") == "f"
    if e == "open" or e == "wide":   # v02: almond eye white + iris + catch-light, upper lid, lashes
        r = 1.0 if e == "open" else 1.25
        g_ = P.get("gaze", 0.0) * 0.02
        alm = [Q(ex - 0.075 * r, ey + 0.005), Q(ex - 0.02, ey - 0.055 * r), Q(ex + 0.05 * r, ey - 0.045 * r), Q(ex + 0.08 * r, ey + 0.0),
               Q(ex + 0.04 * r, ey + 0.045 * r), Q(ex - 0.03, ey + 0.045 * r)]
        pen.poly(alm, fill=(250, 246, 236), outline=None)
        iris = tn(sp.get("iris", (74, 52, 36)))
        pen.ellipse(*Q(ex + 0.022 + g_, ey), 0.042 * u * r, 0.046 * u * r, fill=iris, outline=None, w=0)
        pen.ellipse(*Q(ex + 0.028 + g_, ey), 0.022 * u * r, 0.024 * u * r, fill=(22, 16, 14), outline=None, w=0)
        pen.ellipse(*Q(ex + 0.04 + g_, ey - 0.022), 0.012 * u * r, 0.012 * u * r, fill=(255, 255, 250), outline=None, w=0)
        pen.line([alm[0], alm[1], alm[2], alm[3]], OUT, lw * 1.25)
        pen.line([alm[3], alm[4], alm[5], alm[0]], shade(skin, 0.62), lw * 0.6)
        if fem and not child:
            pen.line([alm[2], Q(ex + 0.07 * r, ey - 0.08 * r)], OUT, lw * 0.8)
            pen.line([alm[3], Q(ex + 0.105 * r, ey - 0.035 * r)], OUT, lw * 0.8)
    elif e == "half":
        pen.poly([Q(ex - 0.05, ey), Q(ex + 0.05, ey), Q(ex + 0.04, ey + 0.05), Q(ex - 0.04, ey + 0.05)], fill=(28, 20, 16), outline=None)
        pen.line([Q(ex - 0.06, ey - 0.005), Q(ex + 0.06, ey - 0.005)], OUT, lw * 0.9)
    elif e == "closed":
        pen.line([Q(ex - 0.06, ey + 0.01), Q(ex, ey + 0.035), Q(ex + 0.06, ey + 0.01)], OUT, lw * 1.0)
    elif e == "happy":
        pen.line([Q(ex - 0.06, ey + 0.03), Q(ex, ey - 0.01), Q(ex + 0.06, ey + 0.03)], OUT, lw * 1.0)
    if old:
        pen.line([Q(ex + 0.07, ey + 0.05), Q(ex + 0.10, ey + 0.09)], shade(skin, 0.68), lw * 0.7)
        pen.line([Q(0.30, 0.20), Q(0.33, 0.32)], shade(skin, 0.68), lw * 0.7)
    b = P.get("brow", "neutral")
    bcol = shade(hair, 0.7) if sp.get("head") not in ("toca",) else (90, 64, 46)
    br = {"neutral": ((0.11, -0.13), (0.31, -0.13)), "sad": ((0.11, -0.10), (0.30, -0.17)),
          "angry": ((0.11, -0.17), (0.31, -0.09)), "raised": ((0.11, -0.17), (0.31, -0.19)),
          "focused": ((0.12, -0.12), (0.31, -0.10)), "worried": ((0.11, -0.19), (0.30, -0.12))}.get(b, ((0.11, -0.13), (0.31, -0.13)))
    pen.line([Q(*br[0]), Q((br[0][0] + br[1][0]) / 2, min(br[0][1], br[1][1]) - 0.012), Q(*br[1])], bcol, lw * 1.3)
    # nostril, jaw shade, cheeks, tears, sweat
    pen.line([Q(0.405, 0.115), Q(0.44, 0.13)], shade(skin, 0.6), lw * 0.7)
    pen.line([Q(0.05, 0.38), Q(0.20, 0.44)], shade(skin, 0.82), lw * 0.8)
    if (fem or child or P.get("blush")) and P.get("blush", True) is not False:
        pen.ellipse(*Q(0.24, 0.16), 0.075 * u, 0.045 * u, fill=(226, 110, 96, 130 if P.get("blush") else 70), outline=None, w=0)
    if P.get("tears"):
        for k_ in range(2):
            pen.poly([Q(ex + 0.02, ey + 0.08 + k_ * 0.14), Q(ex + 0.05, ey + 0.15 + k_ * 0.14), Q(ex + 0.02, ey + 0.19 + k_ * 0.14), Q(ex - 0.01, ey + 0.15 + k_ * 0.14)],
                     fill=(150, 200, 240, 220), outline=(80, 120, 170), w=lw * 0.5)
    if P.get("sweat"):
        pen.poly([Q(-0.30, -0.30), Q(-0.24, -0.18), Q(-0.30, -0.12), Q(-0.36, -0.18)], fill=(170, 215, 245, 230), outline=(80, 120, 170), w=lw * 0.5)
    # mouth
    m = P.get("mouth", "line"); lip = (176, 84, 72)
    if m in ("line", "smile", "frown") and fem and not child:   # a touch of lip colour
        pen.line([Q(0.33, 0.300), Q(0.385, 0.297)], lip, lw * 1.6)
    if m == "smile_open":
        pen.poly([Q(0.27, 0.25), Q(0.395, 0.255), Q(0.38, 0.33), Q(0.31, 0.33)], fill=(110, 40, 36), outline=OUT, w=lw * 0.8)
        pen.poly([Q(0.29, 0.258), Q(0.39, 0.262), Q(0.385, 0.282), Q(0.30, 0.28)], fill=(250, 246, 236), outline=None)
    elif m == "sad":
        pen.line([Q(0.29, 0.32), Q(0.33, 0.29), Q(0.385, 0.30)], OUT, lw * 0.9)
    elif m == "line":
        pen.line([Q(0.30, 0.29), Q(0.385, 0.285)], OUT, lw * 0.9)
    elif m == "smile":
        pen.line([Q(0.28, 0.26), Q(0.32, 0.30), Q(0.385, 0.285)], OUT, lw * 0.9)
    elif m == "frown":
        pen.line([Q(0.29, 0.31), Q(0.33, 0.285), Q(0.385, 0.29)], OUT, lw * 0.9)
    elif m == "o":
        pen.ellipse(*Q(0.41, 0.27), 0.035 * u, 0.035 * u, fill=(80, 34, 30), outline=OUT, w=lw * 0.8)
    elif m in ("open", "talk"):
        a = P.get("mouth_open", 0.6)
        pen.poly([Q(0.30, 0.27), Q(0.395, 0.26), Q(0.39, 0.27 + 0.07 * a), Q(0.33, 0.28 + 0.06 * a)], fill=(96, 40, 34), outline=OUT, w=lw * 0.8)
    _ren.head_side(pen, sp, Q, u, tn, lw)


# ------------------------------------------------------------------ light / colour sync with the background
LIGHTS = {
    "night":  dict(dir=(-0.55, -0.83), shadow=(60, 64, 120), sa=0.50, rim=(150, 175, 240), ra=0.55, tint=((60, 70, 130), 0.30)),
    "ember":  dict(dir=(0.70, 0.55), shadow=(70, 44, 50), sa=0.55, rim=(255, 170, 90), ra=0.85, tint=((120, 60, 30), 0.22)),
    "dawn":   dict(dir=(0.80, -0.40), shadow=(110, 90, 120), sa=0.40, rim=(255, 200, 150), ra=0.55, tint=((210, 160, 140), 0.10)),
    "day":    dict(dir=(-0.60, -0.80), shadow=(150, 112, 96), sa=0.34, rim=(255, 246, 220), ra=0.40, tint=None),
    "dusk":   dict(dir=(0.85, -0.30), shadow=(110, 80, 96), sa=0.45, rim=(255, 186, 120), ra=0.60, tint=((200, 130, 90), 0.14)),
    "interior": dict(dir=(0.6, -0.5), shadow=(90, 66, 60), sa=0.45, rim=(255, 196, 130), ra=0.5, tint=((110, 80, 60), 0.12)),
    "paper":  dict(dir=(-0.6, -0.8), shadow=(160, 120, 100), sa=0.30, rim=(255, 250, 236), ra=0.3, tint=None),
}

def _shift(a, dx, dy):
    """translate without wrap-around (ImageChops.offset wraps: a figure cut by the frame edge leaked stray bars into close-ups)"""
    out = Image.new(a.mode, a.size, 0); out.paste(a, (int(round(dx)), int(round(dy)))); return out

def civ(pen, who, P, x, ground, h, d=1, key="day", shadow=True, view="side"):
    """draw a civilian lit by the shot's key light: cel shadow band away from the light, rim towards it,
    colour pulled toward the ambient light so characters sit inside the background's palette."""
    L = LIGHTS[key] if isinstance(key, str) else key
    sub = Pen()
    if view == "side":
        out = draw_civ(sub, who, P, x, ground, h, d, light=L.get("tint"), shadow=False)
    else:   # v02: 8-direction turnaround (civil8)
        from civil8 import draw_turn
        out = draw_turn(sub, who, P, x, ground, h, view, d, light=L.get("tint"), shadow=False)
    lay = sub.img; bb = lay.getbbox()
    if shadow:
        pen.ellipse(x + 0.01 * h * d, ground + 0.004 * h, 0.15 * h, 0.02 * h, fill=(24, 18, 20, 80), outline=None, w=0)
    if not bb: return out
    pad = int(h * SS * 0.03) + 6
    box = (max(0, bb[0] - pad), max(0, bb[1] - pad), min(lay.width, bb[2] + pad), min(lay.height, bb[3] + pad))
    c = lay.crop(box); A = c.getchannel("A"); hs = h * SS; Lx, Ly = L["dir"]
    D = hs * 0.05
    # v6: morphological closing first, so small notches (ear/neck/hat gaps) don't cast stray shadow bars on close-ups
    q_ = 4; As = A.resize((max(1, A.width // q_), max(1, A.height // q_)), Image.BILINEAR)
    kc = max(3, int(hs * 0.035 / q_)) | 1; kc = min(kc, 31)
    Acl = As.filter(ImageFilter.MaxFilter(kc)).filter(ImageFilter.MinFilter(kc)).resize(A.size, Image.BILINEAR)
    away = _shift(Acl, Lx * D, Ly * D)
    sm = ImageChops.multiply(A, ImageChops.invert(away)).filter(ImageFilter.GaussianBlur(hs * 0.003 + 0.5))
    sm = ImageChops.multiply(sm, A).point(lambda v: int(v * L["sa"]))
    rgb = c.convert("RGB")
    rgb = Image.composite(ImageChops.multiply(rgb, Image.new("RGB", c.size, tuple(min(255, v + 40) for v in L["shadow"]))), rgb, sm)
    dr = hs * 0.010
    k_er = 2 * int(max(1.5, h * 0.0065) * SS * 0.75) + 1
    Ai = A.filter(ImageFilter.MinFilter(k_er))          # inside the ink line
    rm = ImageChops.multiply(Ai, ImageChops.invert(_shift(Ai, -Lx * dr, -Ly * dr))).point(lambda v: int(v * L["ra"]))
    rgb = Image.composite(ImageChops.screen(rgb, Image.new("RGB", c.size, L["rim"])), rgb, rm)
    lit = rgb.convert("RGBA"); lit.putalpha(A)
    k_out = 2 * int(max(1.0, h * 0.0045 * SS)) + 1   # v02: thick outer contour (pro finish)
    sil = A.filter(ImageFilter.MaxFilter(k_out))
    edge = Image.new("RGBA", c.size, OUT + (255,)); edge.putalpha(sil)
    pen.img.alpha_composite(edge, (box[0], box[1]))
    pen.img.alpha_composite(lit, (box[0], box[1]))
    return out


import ren as _ren   # v5: 1525 wardrobe hooks (imported last: ren uses civil helpers)
