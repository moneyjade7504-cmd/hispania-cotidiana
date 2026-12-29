# -*- coding: utf-8 -*-
"""EP007 v02 — 8-direction turnaround for the V6.2 civilian rig + full expression set.

Views (with d = +1 facing screen-right, -1 facing screen-left):
    "front"   (0°)   both eyes, nose, mouth, ears on both sides
    "front34" (45°)  three-quarter front, face turned toward d
    "side"    (90°)  the original profile model (civil.draw_civ)
    "back34"  (135°) three-quarter back, ear + cheek line only
    "back"    (180°) back of head / garment, apron ties, braid
Front + 3/4 + side, each mirrored by d, + back = 8 screen directions.

draw_turn(pen, who, P, x, ground, h, view, d) uses the same pose dict as civil.pose():
legs (walk ankles), armN/armF angles, handN/handF IK targets, lean, bob, hip, and the expression keys
    eyes:  open wide half closed happy angry sleepy look_l look_r
    brow:  neutral sad angry raised focused worried
    mouth: line smile smile_open laugh grin frown sad o open talk scream pout
    extras: tears, sweat, blush, anger, sparkle, mouth_open
civil.civ(..., view=...) lights it with the shot's key light exactly like the profile model.
"""
import math
from ink import lerp, clamp, mix
from civil import CAST, OUT, shade, limb_poly, ik2, _norm, lerp_pt
import wardrobe
import ren as _ren

YAW = {"front": 0.0, "front34": 45.0, "side": 90.0, "back34": 135.0, "back": 180.0}
VIEWS8 = [("front", 1), ("front34", 1), ("side", 1), ("back34", 1), ("back", 1), ("back34", -1), ("side", -1), ("front34", -1)]


def _limb(pen, pts, widths, fill, lw):
    pen.poly(limb_poly(pts, widths), fill=fill, outline=OUT, w=lw)


def draw_turn(pen, who, P, x, ground, h, view="front", d=1, light=None, shadow=True):
    sp = CAST[who] if isinstance(who, str) else who
    child = sp.get("age", 30) < 13
    tn = (lambda c: mix(c[:3], light[0], light[1])) if light else (lambda c: c[:3])
    lw = max(1.5, h * 0.0065)
    phi = math.radians(YAW[view]); s = math.sin(phi); k = math.cos(phi); ak = abs(k)
    back = k < -0.1
    build = sp.get("build", 1.0)
    hh = h * (0.19 if child else 0.158); leg = h * (0.43 if child else 0.47); ank = h * 0.03
    torso = h * (0.26 if child else 0.30)
    skin = tn(sp["skin"]); cloth = tn(sp["cloth"]); hose = tn(sp["hose"]) if sp.get("hose") else skin
    shoe = tn(sp.get("shoe", (110, 72, 44))); belt = tn(sp.get("belt", (90, 60, 40)))
    trim = tn(sp.get("trim", shade(sp["cloth"], 0.68)))
    dress = sp.get("dress", "tunic"); fem = sp.get("sex") == "f"
    lean = P.get("lean", 0.0) + sp.get("stoop", 0) * 0.6
    gx = x + P.get("hip", (0, 0))[0] * h * d
    hipy = ground - ank - leg * (1 - P.get("hip", (0, 0))[1]) - P.get("bob", 0.0)
    # forward lean only shows as a little drop + shift in 3/4; in front/back it shortens the torso
    shift = math.sin(math.radians(lean)) * torso * s * d
    tl = torso * (1 - 0.25 * (1 - math.cos(math.radians(lean))) * ak)
    sw = h * (0.070 * ak + 0.052 * s) * build * (0.92 if fem else 1.0)     # shoulder half-width
    ww = h * (0.054 * ak + 0.046 * s) * build                                # waist half-width
    hw = h * (0.060 * ak + 0.050 * s) * build * (1.06 if fem else 1.0)      # hip half-width
    fo = 0.16 * s * d * (-1 if back else 1)   # facial feature shift (head units)
    top = (gx + shift, hipy - tl)
    out = {}
    if shadow:
        pen.ellipse(x, ground + 0.004 * h, 0.12 * h, 0.02 * h, fill=(30, 22, 18, 70), outline=None, w=0)

    # ---------------- legs (walk: ankle forward -> screen x * s, lift)
    legs = P.get("legs") or ((0.0, 0.0), (0.0, 0.0))
    lx = h * 0.034 * (0.55 + 0.45 * ak)
    def leg_pts(i):
        ax, ay = legs[i]
        side_ = (1 if i == 0 else -1) * (d if not back else -d)   # near leg is the one toward the viewer's facing side
        if view in ("front", "back"):
            side_ = 1 if i == 0 else -1
        H0 = (gx + side_ * lx * (1 if ak > 0.3 else 0.5) + (0.0 if i == 0 else -0.012 * h * s * d), hipy + 0.01 * h)
        A = (gx + side_ * lx * 0.9 + ax * h * s * d, ground - ank - ay * h + ax * h * 0.06 * k * (1 if not back else -1))
        L1 = L2 = leg * 0.5
        D_ = math.dist(H0, A); E = A
        bend = math.sqrt(max(0.0, L1 * L1 - (min(D_, 2 * L1) / 2) ** 2))
        mid = lerp_pt(H0, A, 0.5); v_ = _norm((A[0] - H0[0], A[1] - H0[1])); n_ = (-v_[1], v_[0])
        # knee bends toward the facing direction in 3/4 (forward), slightly outward in front/back views
        sgn = (d if not back else -d) if s > 0.3 else side_ * 0.35
        if n_[0] * sgn < 0: n_ = (-n_[0], -n_[1])
        J = (mid[0] + n_[0] * bend * abs(sgn), mid[1] + n_[1] * bend * abs(sgn) - bend * (1 - abs(sgn)) * 0.4)
        return H0, J, E, side_
    def draw_leg(i, far):
        H0, J, E, side_ = leg_pts(i)
        col = shade(hose, 0.86) if far else hose
        if far and sp.get("hose2"): col = shade(tn(sp["hose2"]), 0.86)
        if sp.get("armor") == "plate": col = shade(tn(_ren.STEEL), 0.86 if far else 1.0)
        wk = 0.9 if child else 1.0
        _limb(pen, [H0, J, E], [0.062 * h * wk * build, 0.044 * h * wk, 0.032 * h * wk], col, lw)
        _ren.leg(pen, sp, (H0, J, lerp_pt(J, E, 0.33), E), h, lw, tn, far)
        sc = shade(shoe, 0.86) if far else shoe
        if s > 0.5:   # 3/4: foot points toward facing side
            f = [(E[0] - 0.02 * h * d, E[1] - 0.01 * h), (E[0] + 0.05 * h * d * (1 if not back else 0.62), E[1] + 0.004 * h),
                 (E[0] + 0.055 * h * d * (1 if not back else 0.62), E[1] + 0.03 * h), (E[0] - 0.026 * h * d, E[1] + 0.03 * h)]
        else:          # front/back: short rounded foot
            f = [(E[0] - 0.022 * h, E[1] - 0.008 * h), (E[0] + 0.022 * h, E[1] - 0.008 * h), (E[0] + 0.026 * h, E[1] + 0.03 * h), (E[0] - 0.026 * h, E[1] + 0.03 * h)]
        pen.poly(f, fill=sc, outline=OUT, w=lw * 0.9)
        if not back:
            pen.line([(E[0] - 0.016 * h, E[1] + 0.006 * h), (E[0] + 0.016 * h, E[1] + 0.006 * h)], shade(sc, 0.75), lw * 0.8)
        return E
    # far leg first (the one the body hides)
    order = (1, 0)
    draw_leg(order[0], True)

    # ---------------- arms
    def arm_pts(key, side_):
        S = (top[0] + side_ * sw * 0.92, top[1] + 0.03 * h)
        Lu, Lf = h * 0.155, h * 0.145
        tgt = P.get("handN" if key == "armN" else "handF")
        if tgt is not None:
            Eb, Hd = ik2(S, tgt, Lu, Lf, (lambda p: p[1] + p[0] * side_ * 0.25) if P.get("elbow_down") else (lambda p: p[0] * side_ + p[1] * 0.2))
            return S, Eb, Hd
        a1, a2 = P.get(key, (6, 12))
        out_ = math.radians(7)
        a = math.radians(a1); b = math.radians(a1 + a2)
        Eb = (S[0] + side_ * math.sin(out_) * Lu + math.sin(a) * Lu * s * d * (1 if not back else -1), S[1] + math.cos(a) * Lu * (0.35 + 0.65 * max(ak, abs(math.cos(a)))))
        if abs(math.cos(a)) < 0.5 and ak > 0.6: Eb = (Eb[0], S[1] + math.cos(a) * Lu)  # raised arm toward/away from camera
        Hd = (Eb[0] + side_ * math.sin(out_) * Lf * 0.5 + math.sin(b) * Lf * s * d * (1 if not back else -1), Eb[1] + math.cos(b) * Lf)
        return S, Eb, Hd
    def draw_arm(S, Eb, Hd, far):
        kk = 0.86 if far else 1.0; sl = sp.get("sleeve", "long")
        if sl == "long":
            _limb(pen, [S, Eb, Hd], [0.050 * h, 0.040 * h, 0.034 * h], shade(cloth, kk), lw)
        else:
            _limb(pen, [S, Eb, Hd], [0.044 * h, 0.034 * h, 0.026 * h], shade(skin, kk), lw)
            mid = lerp_pt(S, Eb, 0.62); _limb(pen, [S, mid], [0.054 * h, 0.050 * h], shade(cloth, kk), lw)
        _ren.arm(pen, sp, S, S, Eb, Hd, h, lw, tn, kk)
        v = _norm((Hd[0] - Eb[0], Hd[1] - Eb[1]))
        hc = (Hd[0] + v[0] * 0.022 * h, Hd[1] + v[1] * 0.022 * h)
        pen.ellipse(hc[0], hc[1], 0.019 * h, 0.024 * h, fill=shade(_ren.hand_col(sp, tn, skin), kk), outline=OUT, w=lw * 0.9)
        if sl == "long":
            n_ = (-v[1], v[0]); c0 = lerp_pt(Eb, Hd, 0.9)
            pen.line([(c0[0] + n_[0] * 0.02 * h, c0[1] + n_[1] * 0.02 * h), (c0[0] - n_[0] * 0.02 * h, c0[1] - n_[1] * 0.02 * h)], shade(trim, kk), lw * 2.0)
        return hc
    # which arm is far: in 3/4 the arm on the side away from the facing direction... the body hides the one behind
    nearSide = -d if not back else d
    if view in ("front", "back"): nearSide = 1
    aN = arm_pts("armN", nearSide); aF = arm_pts("armF", -nearSide)
    if s > 0.5:   # 3/4: far arm behind the body
        out["handF"] = draw_arm(*aF, True)
    elif P.get("arms_behind"): out["handF"] = draw_arm(*aF, True); out["handN"] = draw_arm(*aN, True)   # v10: seen from behind, working hands are hidden by the body
    draw_leg(order[1], False)

    # ---------------- garment
    hem_y = {"long": ground - ank - 0.02 * h, "robe": ground - ank - 0.01 * h, "tunic": hipy + leg * 0.48, "shirt": hipy + 0.04 * h}[dress]
    flare = {"long": 0.032, "robe": 0.03, "tunic": 0.024, "shirt": 0.0}[dress] * h
    sway = P.get("hem_sway", 0.0) * h
    bx = top[0]; wy = hipy - 0.065 * h
    body = [(bx - 0.026 * h, top[1] - 0.006 * h), (bx - sw, top[1] + 0.016 * h), (bx - ww * 1.02, wy),
            (gx - hw - flare + sway, hem_y), (gx + hw + flare + sway, hem_y), (bx + ww * 1.02, wy), (bx + sw, top[1] + 0.016 * h), (bx + 0.026 * h, top[1] - 0.006 * h)]
    if dress == "shirt":   # modern: shirt + trousers
        body = [(bx - 0.026 * h, top[1] - 0.006 * h), (bx - sw, top[1] + 0.016 * h), (bx - ww, wy), (gx - hw, hipy + 0.03 * h), (gx + hw, hipy + 0.03 * h),
                (bx + ww, wy), (bx + sw, top[1] + 0.016 * h), (bx + 0.026 * h, top[1] - 0.006 * h)]
    ck = tn(sp["cloak"]) if sp.get("cloak") else None
    if ck and not back:   # open mantle: two panels behind the body, falling from the shoulders
        cs = -1 if (s > 0.3 and d > 0) else 1   # 3/4: the mantle shows on the far side only
        if s > 0.3:
            cp_ = [(bx + cs * sw * 0.2, top[1] + 0.01 * h), (bx + cs * sw * 0.95, top[1] + 0.02 * h), (gx + cs * hw * 1.05, hipy + 0.2 * h), (gx + cs * hw * 0.3, hipy + 0.2 * h)]
            cp_[2] = (cp_[2][0] + sway * 1.8, cp_[2][1]); cp_[3] = (cp_[3][0] + sway * 1.4, cp_[3][1]); pen.poly(cp_, fill=ck, outline=OUT, w=lw); wardrobe.cloak(pen, [cp_], sp, h, lw, tn, d)
        else:
            cp_ = [(bx - sw * 0.9, top[1] + 0.01 * h), (bx + sw * 0.9, top[1] + 0.01 * h), (gx + hw * 0.95, hipy + 0.2 * h), (gx - hw * 0.95, hipy + 0.2 * h)]
            cp_[2] = (cp_[2][0] + sway * 1.8, cp_[2][1]); cp_[3] = (cp_[3][0] + sway * 1.4, cp_[3][1]); pen.poly(cp_, fill=ck, outline=OUT, w=lw); wardrobe.cloak(pen, [cp_], sp, h, lw, tn, d)
    pen.poly(body, fill=cloth, outline=OUT, w=lw)
    wardrobe.garment(pen, [body], sp, h, lw, tn, d if not back else -d, belt_y=wy, hem_y=hem_y, sway=sway)
    if ck and back:
        cp_ = [(bx - sw * 1.08, top[1] + 0.01 * h), (bx + sw * 1.08, top[1] + 0.01 * h), (gx + hw * 1.5, hipy + 0.2 * h), (gx - hw * 1.5, hipy + 0.2 * h)]
        cp_[2] = (cp_[2][0] + sway * 1.8, cp_[2][1]); cp_[3] = (cp_[3][0] + sway * 1.4, cp_[3][1]); pen.poly(cp_, fill=ck, outline=OUT, w=lw); wardrobe.cloak(pen, [cp_], sp, h, lw, tn, -d)
        for u_ in (-0.4, 0.4): pen.line([(bx + u_ * sw, top[1] + 0.05 * h), (gx + u_ * hw * 1.4, hipy + 0.18 * h)], shade(ck, 0.8), lw * 0.8)
    fold = shade(cloth, 0.78)
    if sp.get("mail"):
        mt = tn((132, 134, 138)); mc = shade(mt, 0.72)
        pen.poly([(bx - sw * 0.98, top[1] + 0.016 * h), (bx + sw * 0.98, top[1] + 0.016 * h), (bx + ww * 1.06, wy + 0.04 * h), (bx - ww * 1.06, wy + 0.04 * h)], fill=mt, outline=OUT, w=lw)
        for r_ in range(8):
            yy = top[1] + 0.03 * h + r_ * 0.034 * h
            for c_ in range(-3, 4):
                xx = bx + c_ * sw * 0.26 + (r_ % 2) * sw * 0.13
                pen.line([(xx - 0.006 * h, yy), (xx, yy + 0.008 * h), (xx + 0.006 * h, yy)], mc, lw * 0.55)
    if sp.get("cuirass") and not back:
        bz = tn((196, 152, 72))
        for k_ in range(-3, 3):
            x0 = bx + k_ * ww * 0.34
            pen.poly([(x0, wy), (x0 + ww * 0.3, wy), (x0 + ww * 0.3, wy + 0.09 * h), (x0, wy + 0.09 * h)], fill=tn((130, 86, 50)), outline=OUT, w=lw * 0.6)
        pen.poly([(bx - sw * 0.96, top[1] + 0.02 * h), (bx + sw * 0.96, top[1] + 0.02 * h), (bx + ww * 1.05, wy + 0.01 * h), (bx - ww * 1.05, wy + 0.01 * h)], fill=bz, outline=OUT, w=lw)
        for sg in (-1, 1):
            pen.line([(bx + sg * sw * 0.15, top[1] + 0.09 * h), (bx + sg * sw * 0.55, top[1] + 0.07 * h)], shade(bz, 0.75), lw * 0.9)
        pen.line([(bx, top[1] + 0.05 * h), (bx, wy - 0.02 * h)], shade(bz, 0.8), lw * 0.8)
    if sp.get("toga"):
        tg = tn(sp.get("toga_col", (236, 230, 214))); sg = -1 if not back else 1
        pen.poly([(bx + sg * sw, top[1] + 0.01 * h), (bx + sg * sw * 0.2, top[1] + 0.0), (gx - sg * hw * 1.1, hipy + 0.04 * h), (gx - sg * hw * 0.2, hipy + 0.1 * h)], fill=tg, outline=OUT, w=lw)
        for k_ in range(3):
            pen.line([(bx + sg * sw * (0.8 - k_ * 0.2), top[1] + 0.03 * h), (gx - sg * hw * (0.9 - k_ * 0.2), hipy + 0.05 * h)], shade(tg, 0.82), lw * 0.7)
        if sp.get("clavus") and not back:
            for sg2 in (-1, 1): pen.line([(bx + sg2 * ww * 0.5, top[1] + 0.04 * h), (gx + sg2 * hw * 0.6, hem_y - 0.04 * h)], tn(sp["clavus"]), lw * 1.6)
    _ren.torso_turn(pen, sp, bx, top, sw, ww, wy, gx, hw, hipy, h, lw, tn, back, s, d)
    if dress != "shirt":
        for u_ in (-0.5, 0.0, 0.5):
            pen.line([(lerp(bx, gx, 0.5) + u_ * ww, wy + 0.03 * h), (gx + u_ * (hw + flare) * 0.9 + sway, hem_y - 0.03 * h)], fold, lw * 0.7)
        pen.line([(gx - hw - flare + sway + 0.006 * h, hem_y - 0.012 * h), (gx + hw + flare + sway - 0.006 * h, hem_y - 0.012 * h)], trim, lw * 2.2)
        pen.line([(gx - hw - flare + sway + 0.008 * h, hem_y - 0.026 * h), (gx + hw + flare + sway - 0.008 * h, hem_y - 0.026 * h)], shade(trim, 0.8), lw * 0.7)
    # side shading band (away from the facing side) for volume
    if s > 0.3:
        sideb = -d if not back else d
        pen.poly([(bx + sideb * sw * 0.55, top[1] + 0.02 * h), (bx + sideb * sw, top[1] + 0.02 * h), (gx + sideb * (hw + flare) + sway, hem_y - 0.004 * h),
                  (gx + sideb * (hw + flare) * 0.6 + sway, hem_y - 0.004 * h)], fill=shade(cloth, 0.86) + (200,), outline=None)
    # neckline, apron, belt
    if not back:
        nx = bx + fo * hh * 0.5
        if dress != "shirt":
            pen.line([(nx - 0.026 * h, top[1] + 0.002 * h), (nx, top[1] + 0.03 * h), (nx + 0.026 * h, top[1] + 0.002 * h)], trim, lw * 1.6)
        if sp.get("under") and dress == "long":
            pen.poly([(nx - 0.016 * h, top[1] + 0.004 * h), (nx + 0.016 * h, top[1] + 0.004 * h), (nx, top[1] + 0.024 * h)], fill=tn(sp["under"]), outline=OUT, w=lw * 0.7)
        if sp.get("apron") and dress == "long":
            ap = tn(mix(sp["apron"], sp["cloth"], 0.35)); ac = gx + 0.03 * h * s * d
            aw = h * (0.045 * ak + 0.03 * s)
            pen.poly([(ac - aw, wy + 0.004 * h), (ac + aw, wy + 0.004 * h), (ac + aw * 1.25, hem_y - 0.05 * h), (ac - aw * 1.25, hem_y - 0.05 * h)], fill=ap, outline=OUT, w=lw * 0.9)
    pen.poly([(bx - ww * 1.04, wy - 0.012 * h), (bx + ww * 1.04, wy - 0.012 * h), (bx + ww * 1.04, wy + 0.012 * h), (bx - ww * 1.04, wy + 0.012 * h)], fill=belt, outline=OUT, w=lw * 0.9)
    if not back:
        bk = bx + 0.03 * h * s * d
        pen.poly([(bk - 0.009 * h, wy - 0.014 * h), (bk + 0.009 * h, wy - 0.014 * h), (bk + 0.009 * h, wy + 0.014 * h), (bk - 0.009 * h, wy + 0.014 * h)], fill=(196, 170, 110), outline=OUT, w=lw * 0.7)
        if sp.get("pouch") and not child:
            px_ = bx - (0.035 * h * d if s > 0.3 else 0.03 * h)
            pen.poly([(px_ - 0.016 * h, wy + 0.01 * h), (px_ + 0.016 * h, wy + 0.01 * h), (px_ + 0.014 * h, wy + 0.05 * h), (px_ - 0.014 * h, wy + 0.05 * h)], fill=shade(belt, 1.15), outline=OUT, w=lw * 0.8)
    elif sp.get("apron") and dress == "long":   # apron ties bow at the back
        pen.ellipse(bx - 0.014 * h, wy, 0.012 * h, 0.008 * h, fill=tn(sp["apron"]), outline=OUT, w=lw * 0.7)
        pen.ellipse(bx + 0.014 * h, wy, 0.012 * h, 0.008 * h, fill=tn(sp["apron"]), outline=OUT, w=lw * 0.7)
    if dress == "robe":
        pen.line([(bx + 0.01 * h, wy + 0.01 * h), (bx + 0.016 * h, wy + 0.16 * h)], belt, lw * 1.4)

    # ---------------- neck + head
    nk0 = (top[0], top[1] + 0.01 * h); nk1 = (top[0], top[1] - 0.05 * h)
    _limb(pen, [nk0, nk1], [0.036 * h, 0.032 * h] if s > 0.3 or back else [0.05 * h, 0.044 * h], shade(skin, 0.92), lw)
    if sp.get("torque"):
        pen.ellipse(top[0], top[1] - 0.004 * h, 0.03 * h, 0.012 * h, fill=None, outline=tn((214, 170, 70)), w=lw * 1.8)
    hc = (top[0] + fo * hh * 0.15, top[1] - 0.05 * h - 0.40 * hh + P.get("nod", 0.0) * hh * 0.12)
    tilt = P.get("tilt", 0.0) * 0.4 * s * d + P.get("roll", 0.0)
    head_turn(pen, sp, P, hc, hh, view, d, tilt, tn, lw, child, back)
    out["head"] = hc; out["mouth"] = (hc[0] + fo * hh, hc[1] + 0.30 * hh); out["hip"] = (gx, hipy)
    out["belt"] = (bx + 0.05 * h * d, wy); out["shoulder"] = aN[0]

    # ---------------- near arm (and, in front/back, both arms in front of the body)
    if not P.get("arms_behind"):
        if s <= 0.5: out["handF"] = draw_arm(*aF, False)
        out["handN"] = draw_arm(*aN, False)
    out["elbowN"] = aN[1]
    return out


def head_turn(pen, sp, P, c, u, view, d, tilt, tn, lw, child, back):
    phi = math.radians(YAW[view]); s = math.sin(phi)
    fo = 0.16 * s * d * (-1 if back else 1)
    a = math.radians(tilt)
    def Q(x, y):
        # 3/4: squeeze the far half of the face
        if not back and s > 0.3 and x * d > 0: x *= 0.78
        if back and s > 0.3 and x * d < 0: x *= 0.78
        x += fo if not back else 0.0
        px, py = x * u, y * u
        return (c[0] + px * math.cos(a) - py * math.sin(a), c[1] + px * math.sin(a) + py * math.cos(a))
    skin = tn(sp["skin"]); hair = tn(sp["hair"]); head = sp.get("head", "short"); old = sp.get("age", 30) >= 60
    if head in _ren.HEADS: head = ("long" if sp.get("longhair") else "short") if head not in ("armet", "zischagge", "yelmo") else "bald"
    fem = sp.get("sex") == "f"
    # ---- behind the head
    if head == "hood":
        hd = tn(sp.get("hood", (110, 96, 78)))
        pen.poly([Q(-0.64, -0.30), Q(-0.40, -0.72), Q(0.40, -0.72), Q(0.64, -0.30), Q(0.72, 0.50), Q(0.70, 0.95), Q(-0.70, 0.95), Q(-0.72, 0.50)], fill=hd, outline=OUT, w=lw)
    if head == "toca":
        tc = tn(sp["toca"])
        pen.poly([Q(-0.66, -0.30), Q(-0.40, -0.70), Q(0.40, -0.70), Q(0.66, -0.30), Q(0.74, 0.50), Q(0.62, 1.00), Q(-0.62, 1.00), Q(-0.74, 0.50)], fill=tc, outline=OUT, w=lw)
    if head == "braid" and not back:
        pen.poly(limb_poly([Q(0.40 * (d if s > 0.3 else 1), 0.10), Q(0.46 * (d if s > 0.3 else 1), 0.60), Q(0.40 * (d if s > 0.3 else 1), 1.05)], [0.16 * u, 0.13 * u, 0.09 * u]), fill=hair, outline=OUT, w=lw)
    if head == "bun" and back:
        pen.ellipse(*Q(0.0, -0.40), 0.18 * u, 0.16 * u, fill=hair, outline=OUT, w=lw)
    # ---- skull / face
    face = [Q(-0.40, -0.50), Q(0.40, -0.50), Q(0.47, -0.10), Q(0.42, 0.22), Q(0.24, 0.45), Q(0.0, 0.52), Q(-0.24, 0.45), Q(-0.42, 0.22), Q(-0.47, -0.10)]
    if child:
        face = [Q(-0.42, -0.50), Q(0.42, -0.50), Q(0.49, -0.08), Q(0.44, 0.22), Q(0.24, 0.42), Q(0.0, 0.46), Q(-0.24, 0.42), Q(-0.44, 0.22), Q(-0.49, -0.08)]
    front = (not back) and s < 0.3
    if front:   # v6: frontal face with eye contact (face8)
        import face8
        face = [Q(*p_) for p_ in face8.shape(sp, child, fem)]
        face8.neck_shadow(pen, Q, u, skin)
    pen.poly(face, fill=skin, outline=OUT, w=lw)
    # ears
    if front and head not in ("toca", "coif", "hood", "kettle", "galea", "long"):
        face8.ears(pen, Q, u, skin, lw)
    elif head not in ("toca", "coif", "hood", "kettle", "galea", "long"):
        for ex_ in ((-0.48, 0.48) if not (s > 0.3) else ((-0.46 * d,) if not back else (0.46 * d,))):
            pen.ellipse(*Q(ex_, 0.04), 0.07 * u, 0.11 * u, fill=skin, outline=OUT, w=lw * 0.9)
    if back:
        _hair_back(pen, sp, Q, u, hair, head, tn, lw, old)
        if sp.get("head") in _ren.HEADS and sp.get("head") not in ("long",): _ren.head_turn(pen, sp, Q, u, tn, lw, True, s, -d)   # v10: hats and helmets seen from behind
        return
    # jaw shade on the far side
    if s > 0.3:
        pen.line([Q(0.36 * d, 0.24), Q(0.16 * d, 0.44)], shade(skin, 0.8), lw * 0.9)
    ey = -0.03
    eyes = [(-0.19, 1.0), (0.19, 1.0)] if s < 0.3 else [(-0.15 * d, 1.0), (0.33 * d, 0.72)]
    # nose (drawn before the eyes: in 3/4 the far eye sits just past the bridge)
    if s < 0.3:
        face8.nose(pen, Q, u, skin, lw, child)
    else:
        pen.poly([Q(0.10 * d, -0.05), Q(0.27 * d, 0.14), Q(0.12 * d, 0.18)], fill=shade(skin, 1.03), outline=None)
        pen.line([Q(0.10 * d, -0.05), Q(0.27 * d, 0.14), Q(0.13 * d, 0.18)], OUT, lw * 0.9)
    e = P.get("eyes", "open"); b = P.get("brow", "neutral"); g = P.get("gaze", 0.0)
    if e == "look_l": g = -1.0; e = "open"
    if e == "look_r": g = 1.0; e = "open"
    iris = tn(sp.get("iris", (74, 52, 36)))
    if front:
        face8.eyes(pen, sp, P, Q, u, skin, hair, head, tn, lw, fem, child)
    for (exx, sc) in (eyes if not front else []):
        w_ = 0.095 * sc; hgt = 0.06 * (1.25 if e == "wide" else 1.0)
        X0, X1 = exx - w_, exx + w_
        if e in ("open", "wide", "angry", "sleepy"):
            lid = {"open": 1.0, "wide": 1.0, "angry": 0.65, "sleepy": 0.45}[e]
            alm = [Q(X0, ey), Q(lerp(X0, X1, 0.3), ey - hgt * lid), Q(lerp(X0, X1, 0.75), ey - hgt * lid), Q(X1, ey), Q(lerp(X0, X1, 0.7), ey + hgt * 0.9), Q(lerp(X0, X1, 0.3), ey + hgt * 0.9)]
            pen.poly(alm, fill=(250, 246, 236), outline=None)
            ix = exx + g * 0.035 * sc + 0.02 * s * d
            r = 0.05 * sc * (1.0 if e != "wide" else 0.85)
            pen.ellipse(*Q(ix, ey + 0.008), r * u, r * 1.1 * u, fill=iris, outline=None, w=0)
            pen.ellipse(*Q(ix, ey + 0.008), r * 0.55 * u, r * 0.6 * u, fill=(22, 16, 14), outline=None, w=0)
            pen.ellipse(*Q(ix + 0.018, ey - 0.012), r * 0.3 * u, r * 0.3 * u, fill=(255, 255, 250), outline=None, w=0)
            if lid < 1.0:   # heavy lid
                pen.poly([Q(X0, ey), Q(lerp(X0, X1, 0.3), ey - hgt * 1.1), Q(lerp(X0, X1, 0.75), ey - hgt * 1.1), Q(X1, ey), Q(lerp(X0, X1, 0.75), ey - hgt * lid), Q(lerp(X0, X1, 0.3), ey - hgt * lid)],
                         fill=shade(skin, 0.92), outline=None)
            pen.line([alm[0], Q(lerp(X0, X1, 0.3), ey - hgt * lid), Q(lerp(X0, X1, 0.75), ey - hgt * lid), alm[3]], OUT, lw * 1.25)
            pen.line([alm[3], alm[4], alm[5], alm[0]], shade(skin, 0.62), lw * 0.6)
            if fem and not child:
                pen.line([Q(X1, ey), Q(X1 + 0.03 * (1 if exx > 0 else -1) * 0 + 0.03, ey - 0.05)], OUT, lw * 0.8)
        elif e == "half":
            pen.poly([Q(X0, ey), Q(X1, ey), Q(lerp(X0, X1, 0.7), ey + 0.045), Q(lerp(X0, X1, 0.3), ey + 0.045)], fill=(40, 28, 22), outline=None)
            pen.line([Q(X0, ey), Q(X1, ey)], OUT, lw * 1.1)
        elif e == "closed":
            pen.line([Q(X0, ey + 0.01), Q(exx, ey + 0.04), Q(X1, ey + 0.01)], OUT, lw * 1.1)
        elif e == "happy":
            pen.line([Q(X0, ey + 0.03), Q(exx, ey - 0.02), Q(X1, ey + 0.03)], OUT, lw * 1.2)
        # brow
        bcol = shade(hair, 0.7) if head not in ("toca", "coif") else (90, 64, 46)
        inner = X1 if exx < 0 else X0; outer = X0 if exx < 0 else X1
        by = ey - 0.13
        di, do = {"neutral": (0.0, 0.0), "sad": (-0.05, 0.03), "angry": (0.06, -0.02), "raised": (-0.06, -0.05),
                  "focused": (0.02, 0.0), "worried": (-0.06, 0.02)}.get(b, (0.0, 0.0))
        pen.line([Q(inner, by + di), Q((inner + outer) / 2, by - 0.02 + (di + do) / 2), Q(outer, by + do)], bcol, lw * 1.5)
    # cheeks
    if (fem or child or P.get("blush")) and P.get("blush", True) is not False:
        for cx_ in ((-0.26, 0.26) if s < 0.3 else (-0.22 * d, 0.30 * d)):
            pen.ellipse(*Q(cx_, 0.16), 0.08 * u, 0.045 * u, fill=(226, 110, 96, 130 if P.get("blush") else 70), outline=None, w=0)
    # beard (drawn before the mouth so the mouth sits on it)
    bd = sp.get("beard")
    if bd:
        bc = tn((226, 222, 214)) if bd == "white" else hair
        if bd in ("full", "white"):
            pen.poly([Q(-0.44, 0.06), Q(-0.40, 0.40), Q(-0.16, 0.66), Q(0.16, 0.66), Q(0.40, 0.40), Q(0.44, 0.06), Q(0.26, 0.30), Q(0.0, 0.34), Q(-0.26, 0.30)], fill=bc, outline=OUT, w=lw)
            pen.poly([Q(-0.20, 0.25), Q(0.0, 0.21), Q(0.20, 0.25), Q(0.14, 0.29), Q(-0.14, 0.29)], fill=bc, outline=OUT, w=lw * 0.8)
        else:
            pen.poly([Q(-0.40, 0.20), Q(-0.24, 0.48), Q(0.0, 0.56), Q(0.24, 0.48), Q(0.40, 0.20), Q(0.22, 0.38), Q(0.0, 0.42), Q(-0.22, 0.38)], fill=bc, outline=OUT, w=lw * 0.9)
        for k_ in range(5):
            xx = -0.24 + k_ * 0.12
            pen.line([Q(xx, 0.40), Q(xx * 0.9, 0.56)], shade(bc, 0.72), lw * 0.6)
    _mouth(pen, P, Q, u, skin, lw, fem, child, s, d)
    if front: face8.details(pen, sp, P, Q, u, skin, lw, fem, child, old)
    if old and not front:
        for sg in (-1, 1):
            pen.line([Q(sg * 0.32, 0.02), Q(sg * 0.36, 0.08)], shade(skin, 0.68), lw * 0.7)
            pen.line([Q(sg * 0.14, 0.20), Q(sg * 0.20, 0.32)], shade(skin, 0.7), lw * 0.7)
    # extras
    if P.get("tears"):
        for (exx, _) in eyes:
            for k_ in range(2):
                yy = 0.06 + k_ * 0.13
                pen.poly([Q(exx, yy), Q(exx + 0.03, yy + 0.07), Q(exx, yy + 0.10), Q(exx - 0.03, yy + 0.07)], fill=(150, 200, 240, 220), outline=(80, 120, 170), w=lw * 0.5)
    if P.get("sweat"):
        pen.poly([Q(0.46, -0.34), Q(0.53, -0.20), Q(0.46, -0.13), Q(0.39, -0.20)], fill=(170, 215, 245, 230), outline=(80, 120, 170), w=lw * 0.5)
    if P.get("anger"):
        cx_, cy_ = Q(0.38, -0.46)
        for ang in range(4):
            aa = ang * math.pi / 2 + math.pi / 4
            pen.line([(cx_ + math.cos(aa) * 0.05 * u, cy_ + math.sin(aa) * 0.05 * u), (cx_ + math.cos(aa) * 0.13 * u, cy_ + math.sin(aa) * 0.13 * u)], (210, 50, 40), lw * 1.4)
    if P.get("sparkle"):
        for (sx_, sy_) in ((-0.62, -0.5), (0.64, -0.36)):
            cx_, cy_ = Q(sx_, sy_); r_ = 0.1 * u
            pen.poly([(cx_, cy_ - r_), (cx_ + r_ * 0.25, cy_ - r_ * 0.25), (cx_ + r_, cy_), (cx_ + r_ * 0.25, cy_ + r_ * 0.25), (cx_, cy_ + r_),
                      (cx_ - r_ * 0.25, cy_ + r_ * 0.25), (cx_ - r_, cy_), (cx_ - r_ * 0.25, cy_ - r_ * 0.25)], fill=(255, 226, 120), outline=OUT, w=lw * 0.5)
    _hair_front(pen, sp, Q, u, hair, head, tn, lw, old, s, d)
    _ren.head_turn(pen, sp, Q, u, tn, lw, back, s, d)


def _mouth(pen, P, Q, u, skin, lw, fem, child, s, d):
    m = P.get("mouth", "line"); mx = 0.06 * s * d; my = 0.30; w_ = 0.13 if s < 0.3 else 0.11
    dark = (96, 36, 32); teeth = (250, 246, 236)
    L, R_ = mx - w_, mx + w_
    if fem and not child and m in ("line", "smile", "frown", "pout"):
        pen.ellipse(*Q(mx, my + 0.035), w_ * 0.6 * u, 0.022 * u, fill=(186, 92, 80), outline=None, w=0)
    if m == "line":
        pen.line([Q(L, my), Q(R_, my)], OUT, lw * 0.9)
    elif m == "smile":
        pen.line([Q(L - 0.02, my - 0.03), Q(mx, my + 0.04), Q(R_ + 0.02, my - 0.03)], OUT, lw * 1.0)
    elif m in ("smile_open", "laugh", "grin"):
        dep = {"smile_open": 0.10, "laugh": 0.16, "grin": 0.07}[m]
        pts = [Q(L - 0.03, my - 0.03), Q(R_ + 0.03, my - 0.03), Q(R_ - 0.02, my + dep * 0.6), Q(mx, my + dep), Q(L + 0.02, my + dep * 0.6)]
        pen.poly(pts, fill=dark, outline=OUT, w=lw * 0.9)
        pen.poly([Q(L - 0.01, my - 0.022), Q(R_ + 0.01, my - 0.022), Q(R_ - 0.01, my + 0.015 + (0.03 if m == "grin" else 0)), Q(L + 0.01, my + 0.015 + (0.03 if m == "grin" else 0))], fill=teeth, outline=None)
        if m == "laugh":
            pen.ellipse(*Q(mx, my + dep * 0.7), w_ * 0.5 * u, 0.03 * u, fill=(206, 96, 96), outline=None, w=0)
    elif m == "frown":
        pen.line([Q(L, my + 0.03), Q(mx, my - 0.02), Q(R_, my + 0.03)], OUT, lw * 1.0)
    elif m == "sad":
        pen.line([Q(L, my + 0.04), Q(mx, my), Q(R_, my + 0.04)], OUT, lw * 1.0)
        pen.line([Q(L - 0.02, my + 0.07), Q(L, my + 0.04)], shade(skin, 0.6), lw * 0.7)
    elif m == "o":
        pen.ellipse(*Q(mx, my + 0.02), 0.045 * u, 0.055 * u, fill=dark, outline=OUT, w=lw * 0.8)
    elif m in ("open", "talk", "scream"):
        op = P.get("mouth_open", 0.6) if m != "scream" else 1.4
        pen.poly([Q(L, my - 0.01), Q(R_, my - 0.01), Q(mx + w_ * 0.6, my + 0.05 + 0.08 * op), Q(mx - w_ * 0.6, my + 0.05 + 0.08 * op)], fill=dark, outline=OUT, w=lw * 0.9)
        if m == "scream":
            pen.poly([Q(L + 0.01, my - 0.005), Q(R_ - 0.01, my - 0.005), Q(R_ - 0.02, my + 0.02), Q(L + 0.02, my + 0.02)], fill=teeth, outline=None)
    elif m == "pout":
        pen.ellipse(*Q(mx, my + 0.01), 0.05 * u, 0.03 * u, fill=(176, 84, 72), outline=OUT, w=lw * 0.7)


def _hair_front(pen, sp, Q, u, hair, head, tn, lw, old, s, d):
    hi = tuple(min(255, int(v * 1.35 + 30)) for v in hair) + (150,)
    if head == "hood":
        hd = tn(sp.get("hood", (110, 96, 78)))
        pen.poly([Q(-0.54, 0.40), Q(-0.56, -0.30), Q(-0.30, -0.70), Q(0.30, -0.70), Q(0.56, -0.30), Q(0.54, 0.40), Q(0.42, 0.30), Q(0.44, -0.24), Q(0.0, -0.44), Q(-0.44, -0.24), Q(-0.42, 0.30)], fill=hd, outline=OUT, w=lw)
        pen.line([Q(-0.30, -0.56), Q(0.30, -0.56)], shade(hd, 0.8), lw * 0.8)
        return
    if head == "galea":
        bz = tn((196, 152, 72)); cr = tn(sp.get("crest", (150, 34, 30)))
        pen.poly([Q(-0.52, 0.0), Q(-0.50, -0.46), Q(-0.24, -0.70), Q(0.24, -0.70), Q(0.50, -0.46), Q(0.52, 0.0), Q(0.40, -0.26), Q(-0.40, -0.26)], fill=bz, outline=OUT, w=lw)
        for sg in (-1, 1):
            pen.poly([Q(sg * 0.50, -0.20), Q(sg * 0.38, -0.20), Q(sg * 0.36, 0.22), Q(sg * 0.48, 0.26)], fill=shade(bz, 0.92), outline=OUT, w=lw * 0.9)
        pen.poly([Q(-0.12, -0.66), Q(-0.16, -1.00), Q(0.16, -1.00), Q(0.12, -0.66)], fill=cr, outline=OUT, w=lw)
        pen.line([Q(-0.30, -0.56), Q(-0.10, -0.66)], (240, 214, 140), lw * 1.2)
        return
    if head == "long":
        pen.poly([Q(-0.52, 0.0), Q(-0.50, -0.44), Q(-0.24, -0.66), Q(0.24, -0.66), Q(0.50, -0.44), Q(0.52, 0.0), Q(0.40, -0.28), Q(0.0, -0.38), Q(-0.40, -0.28)], fill=hair, outline=OUT, w=lw)
        for sg in (-1, 1):
            pen.poly([Q(sg * 0.50, -0.10), Q(sg * 0.60, 0.50), Q(sg * 0.54, 0.90), Q(sg * 0.40, 0.80), Q(sg * 0.42, 0.10)], fill=hair, outline=OUT, w=lw)
        return
    if head in ("kettle", "cap"):
        pen.poly([Q(-0.50, -0.06), Q(-0.48, -0.42), Q(0.48, -0.42), Q(0.50, -0.06), Q(0.36, -0.28), Q(-0.36, -0.28)], fill=hair, outline=OUT, w=lw)
        if head == "kettle":
            mt = tn((150, 150, 156))
            pen.poly([Q(-0.44, -0.40), Q(-0.34, -0.74), Q(0.0, -0.84), Q(0.34, -0.74), Q(0.44, -0.40)], fill=mt, outline=OUT, w=lw)
            pen.ellipse(*Q(0.0, -0.40), 0.82 * u, 0.12 * u, fill=shade(mt, 0.9), outline=OUT, w=lw)
            pen.line([Q(-0.20, -0.72), Q(-0.30, -0.48)], (220, 222, 226), lw * 1.2)
        else:
            cp = tn(sp.get("cap", (110, 80, 54)))
            pen.poly([Q(-0.52, -0.34), Q(-0.40, -0.66), Q(0.0, -0.76), Q(0.40, -0.66), Q(0.52, -0.34)], fill=cp, outline=OUT, w=lw)
            pen.line([Q(-0.50, -0.36), Q(0.50, -0.36)], shade(cp, 0.75), lw * 1.3)
        return
    if head in ("short", "bun", "braid", "curly"):
        part = -0.1 * d if s > 0.3 else 0.0
        cap = [Q(-0.50, -0.06), Q(-0.48, -0.42), Q(-0.24, -0.66), Q(0.24, -0.66), Q(0.48, -0.42), Q(0.50, -0.06), Q(0.42, -0.26), Q(0.18, -0.36),
               Q(part, -0.44), Q(-0.18, -0.36), Q(-0.42, -0.26)]
        pen.poly(cap, fill=hair, outline=OUT, w=lw)
        if head == "curly":
            for k_ in range(6):
                pen.ellipse(*Q(-0.42 + k_ * 0.17, -0.56 + abs(k_ - 2.5) * 0.04), 0.1 * u, 0.09 * u, fill=hair, outline=OUT, w=lw * 0.8)
        if head == "bun":
            pen.ellipse(*Q(0.0, -0.72), 0.16 * u, 0.12 * u, fill=hair, outline=OUT, w=lw)
        pen.line([Q(-0.30, -0.52), Q(0.0, -0.60), Q(0.26, -0.54)], hi, lw * 1.4)
    elif head == "bald":
        for sg in (-1, 1):
            pen.poly([Q(sg * 0.50, -0.20), Q(sg * 0.40, -0.30), Q(sg * 0.40, 0.10), Q(sg * 0.50, 0.12)], fill=hair, outline=OUT, w=lw * 0.8)
    elif head == "tonsure":
        pen.poly([Q(-0.50, -0.06), Q(-0.48, -0.40), Q(-0.30, -0.52), Q(0.30, -0.52), Q(0.48, -0.40), Q(0.50, -0.06), Q(0.38, -0.30), Q(-0.38, -0.30)], fill=hair, outline=OUT, w=lw)
    elif head == "coif":
        cf = tn(sp["coif"])
        pen.poly([Q(-0.52, 0.30), Q(-0.54, -0.30), Q(-0.30, -0.66), Q(0.30, -0.66), Q(0.54, -0.30), Q(0.52, 0.30), Q(0.40, 0.26), Q(0.42, -0.24), Q(0.0, -0.40), Q(-0.42, -0.24), Q(-0.40, 0.26)], fill=cf, outline=OUT, w=lw)
        pen.line([Q(-0.42, 0.28), Q(-0.10, 0.58)], shade(cf, 0.75), lw * 1.2); pen.line([Q(0.42, 0.28), Q(0.10, 0.58)], shade(cf, 0.75), lw * 1.2)
    elif head == "toca":
        tc = tn(sp["toca"])
        pen.poly([Q(-0.52, -0.06), Q(-0.50, -0.46), Q(-0.24, -0.64), Q(0.24, -0.64), Q(0.50, -0.46), Q(0.52, -0.06), Q(0.40, -0.30), Q(0.0, -0.40), Q(-0.40, -0.30)], fill=tc, outline=OUT, w=lw)
        pen.poly([Q(-0.44, 0.22), Q(-0.20, 0.52), Q(0.0, 0.60), Q(0.20, 0.52), Q(0.44, 0.22), Q(0.40, 0.34), Q(0.18, 0.60), Q(0.0, 0.68), Q(-0.18, 0.60), Q(-0.40, 0.34)], fill=tc, outline=OUT, w=lw * 0.9)
        pen.line([Q(-0.30, -0.50), Q(0.30, -0.50)], shade(tc, 0.82), lw * 0.8)
        if sp.get("hair") and not old:
            pen.poly([Q(-0.30, -0.36), Q(0.30, -0.36), Q(0.0, -0.30)], fill=hair, outline=None)
    elif head == "hat":
        ht = tn(sp["hat"])
        pen.poly([Q(-0.50, -0.06), Q(-0.48, -0.42), Q(0.48, -0.42), Q(0.50, -0.06), Q(0.30, -0.30), Q(-0.30, -0.30)], fill=hair, outline=OUT, w=lw)
        pen.poly([Q(-0.36, -0.50), Q(-0.30, -0.86), Q(0.30, -0.86), Q(0.36, -0.50)], fill=ht, outline=OUT, w=lw)
        pen.ellipse(*Q(0.0, -0.50), 0.95 * u, 0.12 * u, fill=ht, outline=OUT, w=lw)
        pen.line([Q(-0.34, -0.58), Q(0.34, -0.58)], shade(ht, 0.7), lw * 1.3)


def _hair_back(pen, sp, Q, u, hair, head, tn, lw, old):
    if head == "hood":
        hd = tn(sp.get("hood", (110, 96, 78)))
        pen.poly([Q(-0.56, -0.20), Q(-0.40, -0.70), Q(0.40, -0.70), Q(0.56, -0.20), Q(0.60, 0.60), Q(0.0, 1.10), Q(-0.60, 0.60)], fill=hd, outline=OUT, w=lw)
        pen.line([Q(0.0, -0.60), Q(0.0, 1.0)], shade(hd, 0.8), lw * 0.8)
        return
    if head == "galea":
        bz = tn((196, 152, 72)); cr = tn(sp.get("crest", (150, 34, 30)))
        pen.poly([Q(-0.52, 0.10), Q(-0.50, -0.46), Q(-0.24, -0.70), Q(0.24, -0.70), Q(0.50, -0.46), Q(0.52, 0.10), Q(0.0, 0.20)], fill=bz, outline=OUT, w=lw)
        pen.poly([Q(-0.12, -0.66), Q(-0.16, -1.00), Q(0.16, -1.00), Q(0.12, -0.66)], fill=cr, outline=OUT, w=lw)
        return
    if head == "long":
        pen.poly([Q(-0.50, -0.06), Q(-0.48, -0.44), Q(-0.24, -0.66), Q(0.24, -0.66), Q(0.48, -0.44), Q(0.50, -0.06), Q(0.58, 0.70), Q(0.0, 0.96), Q(-0.58, 0.70)], fill=hair, outline=OUT, w=lw)
        for k_ in range(5): pen.line([Q(-0.36 + k_ * 0.18, -0.40), Q(-0.42 + k_ * 0.21, 0.80)], shade(hair, 0.72), lw * 0.7)
        return
    if head in ("kettle", "cap"):
        pen.poly([Q(-0.50, -0.06), Q(-0.48, -0.44), Q(0.48, -0.44), Q(0.50, -0.06), Q(0.42, 0.30), Q(0.0, 0.40), Q(-0.42, 0.30)], fill=hair, outline=OUT, w=lw)
        col = tn((150, 150, 156)) if head == "kettle" else tn(sp.get("cap", (110, 80, 54)))
        pen.poly([Q(-0.46, -0.38), Q(-0.34, -0.74), Q(0.0, -0.84), Q(0.34, -0.74), Q(0.46, -0.38)], fill=col, outline=OUT, w=lw)
        if head == "kettle": pen.ellipse(*Q(0.0, -0.38), 0.82 * u, 0.12 * u, fill=shade(col, 0.9), outline=OUT, w=lw)
        return
    if head in ("toca",):
        tc = tn(sp["toca"])
        pen.poly([Q(-0.54, -0.10), Q(-0.50, -0.50), Q(-0.24, -0.68), Q(0.24, -0.68), Q(0.50, -0.50), Q(0.54, -0.10), Q(0.56, 0.50), Q(0.0, 0.62), Q(-0.56, 0.50)], fill=tc, outline=OUT, w=lw)
        pen.line([Q(-0.10, -0.60), Q(-0.18, 0.50)], shade(tc, 0.82), lw * 0.8); pen.line([Q(0.14, -0.60), Q(0.20, 0.50)], shade(tc, 0.82), lw * 0.8)
        return
    if head == "coif":
        cf = tn(sp["coif"])
        pen.poly([Q(-0.52, 0.20), Q(-0.54, -0.30), Q(-0.30, -0.66), Q(0.30, -0.66), Q(0.54, -0.30), Q(0.52, 0.20), Q(0.0, 0.30)], fill=cf, outline=OUT, w=lw)
        return
    if head in ("bald",):
        pen.poly([Q(-0.50, -0.10), Q(-0.40, 0.30), Q(0.0, 0.40), Q(0.40, 0.30), Q(0.50, -0.10), Q(0.30, 0.10), Q(-0.30, 0.10)], fill=hair, outline=OUT, w=lw)
        return
    if head == "tonsure":
        pen.poly([Q(-0.50, -0.30), Q(-0.40, 0.30), Q(0.0, 0.40), Q(0.40, 0.30), Q(0.50, -0.30), Q(0.0, -0.36)], fill=hair, outline=OUT, w=lw)
        pen.ellipse(*Q(0.0, -0.46), 0.26 * u, 0.12 * u, fill=tn(sp["skin"]), outline=OUT, w=lw * 0.8)
        return
    full = [Q(-0.50, -0.06), Q(-0.48, -0.44), Q(-0.24, -0.66), Q(0.24, -0.66), Q(0.48, -0.44), Q(0.50, -0.06), Q(0.42, 0.30), Q(0.0, 0.42), Q(-0.42, 0.30)]
    pen.poly(full, fill=hair, outline=OUT, w=lw)
    for k_ in range(4):
        xx = -0.30 + k_ * 0.2
        pen.line([Q(xx, -0.50), Q(xx * 1.1, 0.24)], shade(hair, 0.72), lw * 0.7)
    if head == "braid":
        pen.poly(limb_poly([Q(0.0, 0.30), Q(0.02, 0.80), Q(0.0, 1.30)], [0.18 * u, 0.15 * u, 0.10 * u]), fill=hair, outline=OUT, w=lw)
        for k_ in range(4):
            pen.line([Q(-0.07, 0.45 + k_ * 0.2), Q(0.07, 0.55 + k_ * 0.2)], shade(hair, 0.7), lw * 0.8)
    if head == "hat":
        ht = tn(sp["hat"])
        pen.poly([Q(-0.36, -0.50), Q(-0.30, -0.86), Q(0.30, -0.86), Q(0.36, -0.50)], fill=ht, outline=OUT, w=lw)
        pen.ellipse(*Q(0.0, -0.50), 0.95 * u, 0.12 * u, fill=ht, outline=OUT, w=lw)
