# -*- coding: utf-8 -*-
"""Character rig v2 for EP005 — smoother, more appealing cut-out people.
Same pose API as navidad.draw_person (pose(), arms (a1, a2, hand) or {"target": ...}, legs (thigh, shin)).
style "A": round & soft, big head (~44 % of height).  style "B": slim storybook illustration (~4.2 heads).
"""
import math
from ink import *
from ink import _dir
from navidad import CAST, pose, mix, shade, ROSA

LW = 3.4  # base ink weight at 1080p for a ~500 px figure

PROPS = {
 "A": dict(hc=23.0, hrx=19.5, hry=21.5, neck=45.5, sh_y=48.5, sh_w=12.5, waist_y=66.0, waist_w=10.0, hip_y=70.0, hip_w=11.2,
           foot=99.0, arm=(11.5, 10.5), aw=(3.5, 2.9, 2.5), lw_=(4.3, 3.6, 3.0), eye=(5.2, 6.6), iris=3.5, hand=3.2),
 "B": dict(hc=12.5, hrx=9.6, hry=11.6, neck=24.6, sh_y=27.6, sh_w=10.6, waist_y=46.0, waist_w=7.2, hip_y=53.0, hip_w=9.0,
           foot=99.0, arm=(17.0, 15.5), aw=(2.9, 2.4, 1.9), lw_=(3.9, 3.1, 2.4), eye=(2.5, 2.0), iris=1.4, hand=2.3),
}
CHILD = {"A": dict(hc=24.0, hrx=21.0, hry=23.0, neck=47.5, sh_y=50.5, sh_w=11.5, waist_y=67.0, waist_w=9.6, hip_y=71.0, hip_w=10.4),
         "B": dict(hc=17.0, hrx=13.0, hry=15.0, neck=32.5, sh_y=35.0, sh_w=10.0, waist_y=53.0, waist_w=8.0, hip_y=59.0, hip_w=8.6,
                   arm=(14.0, 13.0), eye=(3.6, 3.4), iris=2.2)}
EYE_COL = {"mama": (96, 60, 40), "nino": (80, 52, 34), "nina": (90, 56, 36), "abuela": (70, 56, 46), "vecino": (70, 50, 36),
           "vecina": (100, 64, 40), "papa": (70, 50, 36), "abuelo": (80, 70, 60)}


def ell(cx, cy, rx, ry, ang=0.0, n=28):
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    return [(cx + rx * math.cos(t) * ca - ry * math.sin(t) * sa, cy + rx * math.cos(t) * sa + ry * math.sin(t) * ca)
            for t in [i / n * 2 * math.pi for i in range(n)]]


def limb(pts, ws):
    """closed outline of a tapered limb through pts (2-3 joints) with widths ws, round caps"""
    def nrm(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1e-6; return (-dy / L, dx / L)
    n = len(pts); N = []
    for i in range(n):
        if i == 0: N.append(nrm(pts[0], pts[1]))
        elif i == n - 1: N.append(nrm(pts[-2], pts[-1]))
        else:
            a, b = nrm(pts[i - 1], pts[i]), nrm(pts[i], pts[i + 1]); m = (a[0] + b[0], a[1] + b[1]); L = math.hypot(*m) or 1e-6
            cosh = max(0.5, (m[0] / L) * a[0] + (m[1] / L) * a[1]); N.append((m[0] / L / cosh, m[1] / L / cosh))
    left = [(p[0] + v[0] * w, p[1] + v[1] * w) for p, v, w in zip(pts, N, ws)]
    right = [(p[0] - v[0] * w, p[1] - v[1] * w) for p, v, w in zip(pts, N, ws)]
    def cap(p, v, w, flip):
        base = math.atan2(v[1], v[0]); out = []
        for j in range(1, 8):
            t = base + (math.pi * j / 8) * (-1 if flip else 1)
            out.append((p[0] + math.cos(t) * w, p[1] + math.sin(t) * w))
        return out
    end = cap(pts[-1], N[-1], ws[-1], True)
    start = cap(pts[0], (-N[0][0], -N[0][1]), ws[0], True)
    return left + end + right[::-1] + start


def draw_people(pen, who, P, x, ground, height, style="A", light=None):
    sp = CAST[who]; child = sp.get("child", False)
    G = dict(PROPS[style]);
    if child: G.update(CHILD[style])
    k = height / 100.0
    lw = max(1.6, LW * height / 520)
    def tint(c):
        if not light: return c
        col, s = light; return mix(c, col, s)
    skin = tint(sp["skin"]); sk_sh = shade(skin, 0.86)
    def F(u, v): return (x + u * k, ground - (100 - v) * k - P["bob"])
    hip = F(0, G["hip_y"])
    def B(u, v): return rot(F(u, v), hip, P["lean"])
    neck = B(0, G["neck"])
    def Hd(u, v): return rot(B(u, v), neck, P["tilt"])
    face = 1 if P["turn"] >= 0 else -1
    tn = P["turn"]
    out = {}
    hc = G["hc"]; rx, ry = G["hrx"], G["hry"]
    hair = tint(sp["hair"])
    female = sp.get("lashes", False)

    # ---------------- behind the body: wings, cape, tail, long hair, bun, rebozo hood
    yS0 = G["sh_y"]
    if sp.get("wings"):
        flap = math.sin(P.get("t", 0) * 3) * 3
        for s in (-1, 1):
            base = B(s * G["sh_w"] * 0.4, yS0 + 3)
            pts = [base, B(s * (G["sh_w"] * 1.6 + flap), yS0 - 14), B(s * (G["sh_w"] * 2.6 + flap), yS0 - 8), B(s * (G["sh_w"] * 2.3 + flap), yS0 + 6),
                   B(s * (G["sh_w"] * 2.0 + flap), yS0 + 14), B(s * G["sh_w"] * 1.2, yS0 + 20)]
            pen.poly(smooth(pts + [pts[0]], 4), fill=tint((246, 244, 236)), outline=INK, w=lw)
            for j in range(3): pen.line([B(s * G["sh_w"] * (1.0 + j * 0.45), yS0 + 14 - j * 4), B(s * G["sh_w"] * (1.3 + j * 0.45 + flap / 10), yS0 - 4 - j * 3)], (190, 190, 186), lw * 0.5)
    if sp.get("cape"):
        cp = tint(sp["cape"]); sw_ = math.sin(P.get("t", 0) * 2) * 1.5
        pen.poly(smooth([B(-G["sh_w"] * 1.05, yS0), B(G["sh_w"] * 1.05, yS0), F(G["hip_w"] * 1.7 + sw_, 90), F(0, 92), F(-G["hip_w"] * 1.7 + sw_, 90)], 4), fill=cp, outline=INK, w=lw)
    if sp.get("tail"):
        wag = math.sin(P.get("t", 0) * 4) * 4
        tp = [F(G["hip_w"] * 0.5, G["hip_y"] + 4), F(G["hip_w"] * 1.6, G["hip_y"] + 12), F(G["hip_w"] * 2.0 + wag, G["hip_y"] - 2), F(G["hip_w"] * 2.4 + wag, G["hip_y"] - 10)]
        pen.line(smooth(tp, 5), INK, lw * 2.6); pen.line(smooth(tp, 5), tint((186, 46, 44)), lw * 1.4)
        e = tp[-1]; pen.poly([(e[0], e[1] - 3 * k), (e[0] + 3 * k, e[1] + 1 * k), (e[0] - 2 * k, e[1] + 2 * k)], fill=tint((186, 46, 44)), outline=INK, w=lw * 0.6)
    if sp["hat"] == "rebozo":
        sh = tint(sp["shawl"])
        pen.poly(smooth([Hd(-rx * 1.25, hc), Hd(-rx * 1.1, hc - ry * 0.9), Hd(0, hc - ry * 1.28), Hd(rx * 1.1, hc - ry * 0.9), Hd(rx * 1.25, hc),
                         Hd(rx * 1.3, hc + ry * 1.3), Hd(rx * 0.9, G["sh_y"] + 10), Hd(-rx * 0.9, G["sh_y"] + 10), Hd(-rx * 1.3, hc + ry * 1.3)], 5), fill=sh, outline=INK, w=lw)
    if sp["hair_style"] == "long":
        pen.poly(smooth([Hd(-rx * 1.05, hc - ry * 0.2), Hd(-rx * 1.2, hc + ry * 0.9), Hd(-rx * 1.1, G["sh_y"] + 6), Hd(rx * 1.1, G["sh_y"] + 6),
                         Hd(rx * 1.2, hc + ry * 0.9), Hd(rx * 1.05, hc - ry * 0.2)], 5), fill=hair, outline=INK, w=lw)
    if sp["hair_style"] == "bun":
        c = Hd(rx * 0.05, hc - ry * 1.02); pen.poly(ell(c[0], c[1], rx * 0.45 * k, ry * 0.36 * k, P["tilt"]), fill=hair, outline=INK, w=lw)

    # ---------------- legs
    leg_len = G["foot"] - 3 - G["hip_y"]
    for s, key in ((-1, "legL"), (1, "legR")):
        a_th, a_sh = P[key]
        hj = F(s * G["hip_w"] * 0.5, G["hip_y"] + 2)
        L1, L2 = leg_len * 0.5 * k, leg_len * 0.5 * k
        d1 = (math.sin(math.radians(a_th)) * face, math.cos(math.radians(a_th)))
        kn = (hj[0] + d1[0] * L1, hj[1] + d1[1] * L1)
        d2 = (math.sin(math.radians(a_th - a_sh)) * face, math.cos(math.radians(a_th - a_sh)))
        an = (kn[0] + d2[0] * L2, kn[1] + d2[1] * L2)
        w0, w1, w2 = [w * k for w in G["lw_"]]
        trousers = sp["body"] in ("jacket",) or (sp["body"] == "sweater" and not sp.get("shorts"))
        col = tint(sp["bottom"]) if trousers else skin
        pen.poly(limb([hj, kn, an], [w0, w1, w2]), fill=col, outline=INK, w=lw)
        if sp.get("socks"):
            m = (lerp(kn[0], an[0], 0.5), lerp(kn[1], an[1], 0.5))
            pen.poly(limb([m, an], [w1 * 0.98, w2 * 1.02]), fill=tint(sp["socks"]), outline=INK, w=lw * 0.8)
        if sp.get("shorts"):
            m = (lerp(hj[0], kn[0], 0.62), lerp(hj[1], kn[1], 0.62))
            pen.poly(limb([hj, m], [w0 * 1.35, w1 * 1.4]), fill=tint(sp["bottom"]), outline=INK, w=lw)
        # shoe
        sc = tint(sp["shoe"])
        if abs(tn) < 0.2:
            pen.poly(ell(an[0] + s * 0.8 * k, an[1] + 1.2 * k, 3.6 * k * (1.0 if style == "A" else 0.9), 2.1 * k), fill=sc, outline=INK, w=lw)
        else:
            toe = (an[0] + face * 5.5 * k, an[1] + 1.8 * k)
            pen.poly(smooth([(an[0] - face * 2.6 * k, an[1] - 1.4 * k), (an[0] + face * 1.5 * k, an[1] - 1.6 * k), (toe[0], toe[1] - 0.6 * k), (toe[0] + face * 0.6 * k, toe[1] + 0.6 * k),
                             (an[0] - face * 2.6 * k, an[1] + 2.2 * k)], 4), fill=sc, outline=INK, w=lw)
        pen.line([(an[0] - 2.2 * k, an[1] + 2.0 * k), (an[0] + 2.2 * k, an[1] + 2.0 * k)], shade(sc, 1.5), lw * 0.4)
        out["foot" + key[-1]] = an

    # ---------------- lower garment top
    sw, ww, hw = G["sh_w"], G["waist_w"], G["hip_w"]
    yS, yW, yH = G["sh_y"], G["waist_y"], G["hip_y"]
    if sp["body"] == "dress":
        hem = {"A": 88.0, "B": 84.0}[style] if who not in ("abuela",) else {"A": 95.0, "B": 94.0}[style]
        if child: hem = {"A": 86.0, "B": 80.0}[style]
        fl = 1 + 0.05 * math.sin(P.get("t", 0) * 2.2)
        skirt = smooth([B(-ww, yW), B(ww, yW), F((hw + 2) * fl, (yW + hem) / 2), F((hw + 6.5) * fl, hem), F(0, hem + 0.8), F(-(hw + 6.5) * fl, hem), F(-(hw + 2) * fl, (yW + hem) / 2)], 5)
        pen.poly(skirt, fill=tint(sp["bottom"]), outline=INK, w=lw)
        pen.poly(smooth([B(ww * 0.4, yW + 1), B(ww, yW), F((hw + 2) * fl, (yW + hem) / 2), F((hw + 6.5) * fl, hem), F((hw + 1) * fl, hem)], 4), fill=shade(tint(sp["bottom"]), 0.86), outline=None)
        for fx_ in (-0.45, 0.15):
            pen.line([F(fx_ * hw, yW + 6), F(fx_ * (hw + 5), hem - 1)], shade(tint(sp["bottom"]), 0.75), lw * 0.45)
    else:
        pen.poly(smooth([B(-ww, yW - 1), B(ww, yW - 1), F(hw * 1.02, yH + 4), F(hw * 0.4, yH + 7), F(-hw * 0.4, yH + 7), F(-hw * 1.02, yH + 4)], 3),
                 fill=tint(sp["bottom"]), outline=INK, w=lw)

    # ---------------- neck + torso
    nk_w = rx * (0.26 if style == "A" else 0.38)
    pen.poly(limb([B(0, G["neck"] - 3), B(0, yS + 1)], [nk_w * k, nk_w * k * 1.05]), fill=sk_sh, outline=INK, w=lw)
    su = P["shoulders_up"] * 2.2
    top = tint(sp["top"])
    body = smooth([B(-nk_w * 1.5, yS - 1 - su), B(-sw * 0.8, yS - 0.6 - su), B(-sw, yS + 2.4 - su), B(-sw * 0.98, yS + (yW - yS) * 0.45), B(-ww, yW),
                   B(-ww * 1.02, yW + 1.5), B(ww * 1.02, yW + 1.5), B(ww, yW), B(sw * 0.98, yS + (yW - yS) * 0.45), B(sw, yS + 2.4 - su), B(sw * 0.8, yS - 0.6 - su),
                   B(nk_w * 1.5, yS - 1 - su)], 5)
    pen.poly(body, fill=top, outline=INK, w=lw)
    pen.poly(smooth([B(sw * 0.35, yS - 0.5), B(sw * 0.8, yS - 0.6 - su), B(sw, yS + 2.4 - su), B(sw * 0.98, yS + (yW - yS) * 0.45), B(ww, yW), B(ww * 0.55, yW),
                     B(sw * 0.62, yS + (yW - yS) * 0.4)], 4), fill=shade(top, 0.85), outline=None)
    if sp["body"] == "sweater":
        pen.poly(smooth([B(-ww * 1.02, yW - 2.2), B(ww * 1.02, yW - 2.2), B(ww * 1.02, yW + 1.5), B(-ww * 1.02, yW + 1.5)], 2), fill=shade(top, 0.8), outline=INK, w=lw * 0.7)
        for i in range(-3, 4):
            pen.line([B(i * ww * 0.28, yW - 2), B(i * ww * 0.28, yW + 1.2)], shade(top, 0.65), lw * 0.35)
        for j in range(3):
            yy = yS + 4 + j * 4
            pen.line([B(-sw * 0.55, yy), B(-sw * 0.3, yy + 1.2), B(-sw * 0.05, yy), B(sw * 0.2, yy + 1.2), B(sw * 0.45, yy)], shade(top, 1.2), lw * 0.4)
    if sp["body"] == "jacket":
        pen.poly([B(-nk_w * 1.4, yS - 1), B(nk_w * 1.4, yS - 1), B(0, yS + (yW - yS) * 0.42)], fill=tint((232, 226, 210)), outline=INK, w=lw * 0.7)
        for sgn in (-1, 1):
            pen.poly([B(sgn * nk_w * 1.4, yS - 1), B(sgn * sw * 0.55, yS + 1), B(0, yS + (yW - yS) * 0.48)], fill=shade(top, 0.9), outline=INK, w=lw * 0.6)
        pen.line([B(0, yS + (yW - yS) * 0.45), B(0, yW + 1.5)], INK, lw * 0.5)
        for f_ in (0.62, 0.82): q = B(-0.6, yS + (yW - yS) * f_); pen.ellipse(q[0], q[1], 0.6 * k, 0.6 * k, fill=INK, outline=None, w=0)
    if sp["body"] == "dress":
        pen.line(smooth([B(-nk_w * 1.5, yS - 0.8), B(0, yS + 2.6), B(nk_w * 1.5, yS - 0.8)], 4), shade(top, 0.7), lw * 0.6)
        pen.line([B(-ww, yW), B(ww, yW)], shade(top, 0.7), lw * 0.6)
    if sp.get("cardigan"):
        for sgn in (-1, 1):
            pen.poly(smooth([B(sgn * nk_w * 1.3, yS - 1), B(sgn * sw * 0.8, yS - 0.6), B(sgn * sw, yS + 2.4), B(sgn * sw * 0.98, yS + (yW - yS) * 0.45), B(sgn * ww * 1.02, yW + 1.5),
                             B(sgn * ww * 0.25, yW + 1.5), B(sgn * nk_w * 0.4, yS + 4)], 3), fill=tint(sp["cardigan"]), outline=INK, w=lw * 0.8)
        for f_ in (0.4, 0.62, 0.84): q = B(-ww * 0.2, yS + (yW - yS) * f_); pen.ellipse(q[0], q[1], 0.55 * k, 0.55 * k, fill=(240, 232, 214), outline=INK, w=lw * 0.3)
    if sp.get("belt"):
        pen.poly(smooth([B(-ww * 1.04, yW - 1.4), B(ww * 1.04, yW - 1.4), B(ww * 1.04, yW + 1.2), B(-ww * 1.04, yW + 1.2)], 2), fill=tint(sp["belt"]), outline=INK, w=lw * 0.7)
    if sp.get("apron"):
        pen.poly(smooth([B(-ww * 0.9, yW - 0.5), B(ww * 0.9, yW - 0.5), F(hw * 0.95, yW + 16), F(0, yW + 17.5), F(-hw * 0.95, yW + 16)], 4), fill=tint(sp["apron"]), outline=INK, w=lw * 0.8)
        pen.line([B(-ww * 1.02, yW), B(ww * 1.02, yW)], INK, lw * 0.7)
    if sp.get("scarf"):
        sc = tint(sp["scarf"]); sway = math.sin(P.get("t", 0) * 3) * 0.6
        pen.poly(smooth([B(-nk_w * 2.0, yS - 2.6), B(nk_w * 2.0, yS - 2.6), B(nk_w * 2.2, yS + 0.8), B(-nk_w * 2.2, yS + 0.8)], 3), fill=sc, outline=INK, w=lw * 0.8)
        pen.poly(smooth([B(nk_w * 0.6, yS - 0.4), B(nk_w * 2.0, yS), B(nk_w * 1.8 + sway, yS + 11), B(nk_w * 0.6 + sway, yS + 11.4)], 3), fill=shade(sc, 0.9), outline=INK, w=lw * 0.7)
        for j in range(3): pen.line([B(nk_w * (0.8 + j * 0.45) + sway, yS + 10.5), B(nk_w * (0.8 + j * 0.45) + sway, yS + 12.4)], shade(sc, 0.7), lw * 0.5)
    if sp.get("shawl") and sp["hat"] != "rebozo":
        sh = tint(sp["shawl"])
        pen.poly(smooth([B(-sw * 1.08, yS + 1.5), B(-sw * 0.7, yS - 1.6), B(0, yS - 1.0), B(sw * 0.7, yS - 1.6), B(sw * 1.08, yS + 1.5), B(sw * 0.98, yS + 8),
                         B(sw * 0.35, yS + 13), B(0, yS + 9.5), B(-sw * 0.35, yS + 13), B(-sw * 0.98, yS + 8)], 4), fill=sh, outline=INK, w=lw)
        for i in range(-6, 7):
            u = i / 6.0; q = B(sw * 0.35 * u * 2 if abs(u) < 0.5 else sw * (0.35 + 0.6 * (abs(u) - 0.5) * 2) * (1 if u > 0 else -1), yS + 13 - abs(u) * 5 if abs(u) > 0.5 else yS + 9.5 + 3.5 * abs(u) * 2)
            pen.line([q, (q[0], q[1] + 1.4 * k)], shade(sh, 0.7), lw * 0.4)
        pen.line(smooth([B(-sw * 0.8, yS + 1), B(-sw * 0.3, yS + 6), B(0, yS + 5)], 3), shade(sh, 1.2), lw * 0.4)
        pen.line(smooth([B(sw * 0.8, yS + 1), B(sw * 0.3, yS + 6), B(0, yS + 5)], 3), shade(sh, 1.2), lw * 0.4)
    if sp["hat"] == "rebozo":  # rebozo ends falling over the chest
        sh = tint(sp["shawl"])
        for sgn in (-1, 1):
            pen.poly(smooth([B(sgn * sw * 0.5, yS - 1.5), B(sgn * sw * 1.05, yS + 1.5), B(sgn * sw * 0.9, yS + 14), B(sgn * sw * 0.35, yS + 15), B(sgn * sw * 0.2, yS + 4)], 3),
                     fill=sh, outline=INK, w=lw * 0.9)

    # ---------------- head
    _head(pen, sp, P, Hd, k, G, style, lw, skin, tint, female, who)
    out["head"] = Hd(0, hc); out["mouth"] = Hd(tn * rx * 0.28, hc + ry * 0.62); out["top"] = Hd(0, hc - ry)

    # ---------------- arms + hands
    L1, L2 = G["arm"][0] * k, G["arm"][1] * k
    for side, key in ((-1, "armL"), (1, "armR")):
        a = P[key]; S = B(side * (sw - G["aw"][0] * 0.55), yS + 2.6 - su)
        if isinstance(a, dict):
            a1, a2 = ik(S, a["target"], L1, L2, side, a.get("bend", 1)); hand = a.get("hand", "fist"); d1 = _dir(side, a1); d2 = _dir(side, a1 + a2)
        else:
            a1, a2, hand = a; d1 = _dir(side, a1 + P["lean"] * side); d2 = _dir(side, a1 + a2 + P["lean"] * side)
        E = (S[0] + d1[0] * L1, S[1] + d1[1] * L1); Hh = (E[0] + d2[0] * L2, E[1] + d2[1] * L2)
        w0, w1, w2 = [w * k for w in G["aw"]]
        sleeve = tint(sp.get("cardigan") or sp["top"])
        long_sleeve = sp["body"] in ("sweater", "jacket") or sp.get("cardigan") or who in ("abuela",)
        cuff = (lerp(E[0], Hh[0], 0.82), lerp(E[1], Hh[1], 0.82))
        if long_sleeve:
            pen.poly(limb([S, E, cuff], [w0, w1 * 1.04, w2 * 1.12]), fill=sleeve, outline=INK, w=lw)
            pen.poly(limb([(lerp(cuff[0], E[0], 0.15), lerp(cuff[1], E[1], 0.15)), cuff], [w2 * 1.18, w2 * 1.18]), fill=shade(sleeve, 0.85), outline=INK, w=lw * 0.7)
        else:
            mid = (lerp(S[0], E[0], 0.55), lerp(S[1], E[1], 0.55))
            pen.poly(limb([S, E, Hh], [w0 * 0.9, w1, w2]), fill=skin, outline=INK, w=lw)
            pen.poly(limb([S, mid], [w0 * 1.12, w0 * 1.08]), fill=sleeve, outline=INK, w=lw)
        _hand(pen, Hh, d2, hand, k, G, skin, lw, side)
        out["hand" + key[-1]] = Hh; out["dir" + key[-1]] = d2
    return out


def _hand(pen, Hh, d, hand, k, G, skin, lw, side):
    r = G["hand"] * k
    ang = math.degrees(math.atan2(d[1], d[0]))
    c = (Hh[0] + d[0] * r * 0.55, Hh[1] + d[1] * r * 0.55)
    if hand == "point":
        tip = (c[0] + d[0] * r * 2.2, c[1] + d[1] * r * 2.2)
        pen.poly(limb([c, tip], [r * 0.36, r * 0.3]), fill=skin, outline=INK, w=lw * 0.8)
    pen.poly(ell(c[0], c[1], r * 1.08, r * 0.86, ang), fill=skin, outline=INK, w=lw * 0.85)
    # thumb on the inner side
    nx, ny = -d[1] * side * -1, d[0] * side * -1
    if hand in ("open", "palm_up"):
        t0 = (c[0] + nx * r * 0.75, c[1] + ny * r * 0.75); t1 = (t0[0] + d[0] * r * 0.7 + nx * r * 0.35, t0[1] + d[1] * r * 0.7 + ny * r * 0.35)
        pen.poly(limb([t0, t1], [r * 0.34, r * 0.28]), fill=skin, outline=INK, w=lw * 0.7)
        for j in (-0.35, 0.05, 0.42):  # finger gaps
            a0 = (c[0] + d[0] * r * 0.45 - nx * r * j, c[1] + d[1] * r * 0.45 - ny * r * j)
            pen.line([a0, (a0[0] + d[0] * r * 0.5, a0[1] + d[1] * r * 0.5)], shade(skin, 0.7), lw * 0.35)
    else:
        t0 = (c[0] + nx * r * 0.6, c[1] + ny * r * 0.6)
        pen.poly(ell(t0[0], t0[1], r * 0.42, r * 0.32, ang), fill=skin, outline=INK, w=lw * 0.6)
        pen.line([(c[0] + d[0] * r * 0.5 - nx * r * 0.5, c[1] + d[1] * r * 0.5 - ny * r * 0.5), (c[0] + d[0] * r * 0.5 + nx * r * 0.2, c[1] + d[1] * r * 0.5 + ny * r * 0.2)],
                 shade(skin, 0.7), lw * 0.35)


def _head(pen, sp, P, Hd, k, G, style, lw, skin, tint, female, who):
    hc, rx, ry = G["hc"], G["hrx"], G["hry"]; tn = P["turn"]; f = tn * rx * 0.28
    hair = tint(sp["hair"])
    def Q(u, v): return Hd(u * rx, hc + v * ry)   # head-relative units
    # ears
    for s in (-1, 1):
        far = (s == -1 and tn > 0.2) or (s == 1 and tn < -0.2)
        e = Q(s * (1.0 if not far else 0.9) + tn * 0.1, 0.12)
        pen.poly(ell(e[0], e[1], rx * 0.17 * k, ry * 0.2 * k, 0), fill=shade(skin, 0.94), outline=INK, w=lw)
        pen.line([Q(s * 0.98 + tn * 0.1, 0.06), Q(s * 0.94 + tn * 0.1, 0.18)], shade(skin, 0.75), lw * 0.5)
    # face shape
    if style == "A":
        shape = [(0, -1), (0.62, -0.92), (0.95, -0.5), (1.0, 0.05), (0.93, 0.5), (0.66, 0.86), (0.3, 1.0), (0, 1.02)]
    else:
        shape = [(0, -1), (0.66, -0.88), (0.98, -0.4), (1.0, 0.1), (0.9, 0.52), (0.62, 0.84), (0.3, 1.0), (0, 1.05)]
    if sp["head"] == "long": shape = [(u * 0.92, v * 1.04) for u, v in shape]
    if sp["head"] == "round": shape = [(u * 1.04, v) for u, v in shape]
    pts = [Q(u, v) for u, v in shape] + [Q(-u, v) for u, v in reversed(shape[1:-1])]
    pen.poly(smooth(pts + [pts[0]], 4), fill=skin, outline=INK, w=lw * 1.1)
    # soft shading on the far side
    pen.poly(smooth([Q(0.55, -0.85), Q(0.95, -0.5), Q(1.0, 0.05), Q(0.93, 0.5), Q(0.66, 0.86), Q(0.75, 0.3), Q(0.78, -0.3)], 4), fill=shade(skin, 0.92) + (180,), outline=None)
    if sp.get("wrinkles"):
        for v in (-0.62, -0.52): pen.line([Q(-0.3 + tn * 0.28, v), Q(0.3 + tn * 0.28, v)], shade(skin, 0.75), lw * 0.4)
        for s in (-1, 1): pen.line([Q(tn * 0.28 + s * 0.32, 0.42), Q(tn * 0.28 + s * 0.42, 0.62)], shade(skin, 0.75), lw * 0.4)
    # cheeks
    bl = min(1.0, P["blush"] + P["cold"] * 0.6)
    for s in (-1, 1):
        c = Q(tn * 0.28 + s * 0.56, 0.48); pen.ellipse(c[0], c[1], rx * 0.2 * k, ry * 0.11 * k, fill=(222, 120, 104, int(50 + 90 * bl)), outline=None, w=0)
    # eyes
    ew, eh = G["eye"]; ey = 0.14 if style == "A" else 0.08
    eye_col = EYE_COL.get(who, (80, 52, 34))
    for s in (-1, 1):
        far = (s == -1 and tn > 0.2) or (s == 1 and tn < -0.2)
        sq = 1 - 0.25 * abs(tn) if far else 1.0
        c = Q(tn * 0.3 + s * 0.4, ey)
        if P["eyes"] in ("closed", "happy"):
            up = -1 if P["eyes"] == "happy" else 1
            pen.line(smooth([(c[0] - ew * k * sq, c[1]), (c[0], c[1] + up * eh * 0.45 * k), (c[0] + ew * k * sq, c[1])], 4), INK, lw * 0.9)
            continue
        wide = 1.15 if P["eyes"] == "wide" else 1.0
        if style == "A":
            pen.poly(ell(c[0], c[1], ew * k * sq, eh * k * wide), fill=(252, 250, 244), outline=INK, w=lw * 0.8)
            g = P["gaze"]; ic = (c[0] + (g[0] * 1.4 + tn * 1.0) * k, c[1] + (g[1] * 1.3 + 0.6) * k)
            ir = G["iris"] * k * (0.9 if wide > 1 else 1)
            pen.ellipse(ic[0], ic[1], ir * sq, ir * 1.12, fill=eye_col, outline=None, w=0)
            pen.ellipse(ic[0], ic[1], ir * 0.55 * sq, ir * 0.62, fill=(28, 20, 18), outline=None, w=0)
            pen.ellipse(ic[0] - ir * 0.35, ic[1] - ir * 0.45, ir * 0.32, ir * 0.32, fill=(255, 255, 255), outline=None, w=0)
            pen.ellipse(ic[0] + ir * 0.35, ic[1] + ir * 0.35, ir * 0.14, ir * 0.14, fill=(255, 255, 255), outline=None, w=0)
            lidw = lw * (1.4 if female else 1.0)
            pen.line(smooth([(c[0] - ew * k * sq * 1.02, c[1] - eh * k * 0.2), (c[0], c[1] - eh * k * wide * 1.02), (c[0] + ew * k * sq * 1.02, c[1] - eh * k * 0.2)], 5), INK, lidw)
            if female:
                o = s * ew * k * sq; pen.line([(c[0] + o * 0.95, c[1] - eh * k * 0.45), (c[0] + o * 1.35, c[1] - eh * k * 0.75)], INK, lw * 0.8)
            if P["eyes"] == "half":
                pen.poly([(c[0] - ew * k * 1.1, c[1] - eh * k * 1.1), (c[0] + ew * k * 1.1, c[1] - eh * k * 1.1), (c[0] + ew * k * 1.1, c[1]), (c[0] - ew * k * 1.1, c[1])], fill=skin, outline=None)
                pen.line([(c[0] - ew * k, c[1]), (c[0] + ew * k, c[1])], INK, lw)
        else:
            al = [(c[0] - ew * k * sq, c[1]), (c[0], c[1] - eh * k * wide), (c[0] + ew * k * sq, c[1]), (c[0], c[1] + eh * k * 0.6 * wide)]
            pen.poly(smooth(al + [al[0]], 4), fill=(250, 248, 240), outline=None)
            g = P["gaze"]; ic = (c[0] + (g[0] * 0.8 + tn * 0.6) * k, c[1] + (g[1] * 0.5) * k)
            pen.ellipse(ic[0], ic[1], G["iris"] * k, G["iris"] * k * 1.1, fill=eye_col, outline=None, w=0)
            pen.ellipse(ic[0], ic[1], G["iris"] * k * 0.5, G["iris"] * k * 0.55, fill=(28, 20, 18), outline=None, w=0)
            pen.ellipse(ic[0] - G["iris"] * k * 0.35, ic[1] - G["iris"] * k * 0.4, G["iris"] * k * 0.3, G["iris"] * k * 0.3, fill=(255, 255, 255), outline=None, w=0)
            pen.line(smooth([(c[0] - ew * k * sq * 1.1, c[1] + 0.2 * k), (c[0], c[1] - eh * k * wide * 1.05), (c[0] + ew * k * sq * 1.15, c[1] - 0.1 * k)], 5), INK, lw * (1.3 if female else 1.0))
            pen.line(smooth([(c[0] - ew * k * sq * 0.8, c[1] + eh * k * 0.55), (c[0] + ew * k * sq * 0.8, c[1] + eh * k * 0.55)], 2), shade(skin, 0.7), lw * 0.5)
            if P["eyes"] == "half":
                pen.poly([(c[0] - ew * k * 1.2, c[1] - eh * k * 1.2), (c[0] + ew * k * 1.2, c[1] - eh * k * 1.2), (c[0] + ew * k * 1.2, c[1] + 0.2 * k), (c[0] - ew * k * 1.2, c[1] + 0.2 * k)], fill=skin, outline=None)
                pen.line([(c[0] - ew * k, c[1]), (c[0] + ew * k, c[1])], INK, lw)
    # brows (tapered)
    br = P["brows"]; bs = P["brow_shape"]
    for s in (-1, 1):
        c = Q(tn * 0.3 + s * 0.4, ey - (0.42 if style == "A" else 0.36) - br * 0.07)
        inner = {"concerned": -0.06, "angry": 0.06}.get(bs, 0.0)
        a0 = (c[0] - s * rx * 0.2 * k, c[1] + inner * ry * k); a1 = (c[0] + s * rx * 0.02 * k, c[1] - ry * 0.05 * k); a2 = (c[0] + s * rx * 0.24 * k, c[1] + ry * 0.03 * k)
        bw = rx * (0.065 if style == "A" else 0.08) * k * (1.2 if not female else 0.85)
        pen.poly(limb([a0, a1, a2], [bw, bw * 0.9, bw * 0.45]), fill=tint(sp["brows"]), outline=None)
    # nose
    nc = Q(tn * 0.36, 0.38 if style == "A" else 0.34)
    if style == "A":
        pen.line(smooth([(nc[0] - rx * 0.1 * k, nc[1]), (nc[0], nc[1] + ry * 0.06 * k), (nc[0] + rx * 0.1 * k, nc[1])], 4), shade(skin, 0.6), lw * 0.9)
        pen.ellipse(nc[0] - rx * 0.03 * k, nc[1] - ry * 0.05 * k, rx * 0.05 * k, rx * 0.05 * k, fill=(255, 255, 255, 90), outline=None, w=0)
    else:
        pen.line(smooth([(nc[0] + tn * 1.0 * k, nc[1] - ry * 0.32 * k), (nc[0] + rx * 0.06 * k * (1 if tn >= 0 else -1), nc[1]), (nc[0] - rx * 0.08 * k, nc[1] + ry * 0.05 * k)], 4), shade(skin, 0.55), lw * 0.8)
    # mouth
    _mouth2(pen, Q(tn * 0.3, 0.62 if style == "A" else 0.6), P, rx * k, ry * k, lw, skin)
    # facial hair
    if sp["facial"] in ("mustache", "white_mustache"):
        col = hair if sp["facial"] == "mustache" else tint((228, 224, 218))
        m = Q(tn * 0.3, 0.5)
        mw, mh = rx * 0.34 * k, ry * 0.09 * k
        pen.poly(smooth([(m[0] - mw, m[1] + mh * 0.8), (m[0] - mw * 0.5, m[1] - mh), (m[0], m[1] - mh * 0.5), (m[0] + mw * 0.5, m[1] - mh), (m[0] + mw, m[1] + mh * 0.8),
                         (m[0] + mw * 0.4, m[1] + mh * 0.4), (m[0], m[1] + mh * 0.7), (m[0] - mw * 0.4, m[1] + mh * 0.4)], 3), fill=col, outline=INK, w=lw * 0.6)
    # hair (front)
    hs = sp["hair_style"]
    if hs == "short":
        pts = [Q(-1.04, 0.05), Q(-1.02, -0.45), Q(-0.7, -0.95), Q(0, -1.14), Q(0.72, -0.95), Q(1.04, -0.42), Q(1.05, 0.05), Q(0.92, -0.2),
               Q(0.78, -0.42), Q(0.5, -0.5), Q(0.32, -0.38), Q(0.08, -0.56), Q(-0.18, -0.4), Q(-0.45, -0.55), Q(-0.7, -0.38), Q(-0.92, -0.18)]
        pen.poly(smooth(pts + [pts[0]], 3), fill=hair, outline=INK, w=lw)
        pen.line(smooth([Q(-0.35, -0.95), Q(0.1, -1.0), Q(0.45, -0.88)], 4), shade(hair, 1.9), lw * 0.7)
    elif hs in ("bun", "braids", "long", "grey_braid"):
        if sp["hat"] != "rebozo":
            pts = [Q(-1.06, 0.3), Q(-1.04, -0.4), Q(-0.72, -0.94), Q(0, -1.12), Q(0.72, -0.94), Q(1.04, -0.4), Q(1.06, 0.3), Q(0.88, 0.05),
                   Q(0.82, -0.35), Q(0.45, -0.62), Q(0.04, -0.7), Q(-0.04, -0.7), Q(-0.45, -0.62), Q(-0.82, -0.35), Q(-0.88, 0.05)]
            pen.poly(smooth(pts + [pts[0]], 3), fill=hair, outline=INK, w=lw)
            pen.line([Q(0, -1.1), Q(0, -0.7)], shade(hair, 0.6), lw * 0.5)
            pen.line(smooth([Q(-0.6, -0.86), Q(-0.3, -0.98)], 3), shade(hair, 1.9), lw * 0.7)
        else:
            pen.poly(smooth([Q(-0.8, -0.3), Q(-0.6, -0.72), Q(0, -0.86), Q(0.6, -0.72), Q(0.8, -0.3), Q(0.45, -0.55), Q(0, -0.6), Q(-0.45, -0.55)], 3), fill=hair, outline=INK, w=lw * 0.8)
        if hs == "braids":
            for s in (-1, 1):
                for i in range(5):
                    c = Q(s * (1.02 + 0.03 * math.sin(i)), 0.42 + i * 0.27); pen.poly(ell(c[0], c[1], rx * 0.17 * k, ry * 0.15 * k), fill=hair, outline=INK, w=lw * 0.7)
                c = Q(s * 1.04, 1.8); pen.poly(ell(c[0], c[1], rx * 0.22 * k, ry * 0.09 * k), fill=tint(ROSA), outline=INK, w=lw * 0.6)
    elif hs == "bald_fringe":
        for s in (-1, 1):
            pen.poly(smooth([Q(s * 1.03, 0.25), Q(s * 1.05, -0.2), Q(s * 0.9, -0.42), Q(s * 0.82, -0.1)], 3), fill=hair, outline=INK, w=lw * 0.7)
        c = Q(-0.3, -0.7); pen.ellipse(c[0], c[1], rx * 0.25 * k, ry * 0.1 * k, fill=(255, 255, 255, 80), outline=None, w=0)
    if sp["facial"] == "beard_long":
        bc = tint((240, 238, 232))
        pen.poly(smooth([Q(-0.9, 0.2), Q(-0.85, 0.9), Q(-0.4, 1.6), Q(0, 1.9), Q(0.4, 1.6), Q(0.85, 0.9), Q(0.9, 0.2), Q(0.5, 0.55), Q(0.2, 0.5), Q(-0.2, 0.5), Q(-0.5, 0.55)], 4),
                 fill=bc, outline=INK, w=lw)
        for j in (-0.3, 0, 0.3): pen.line([Q(j, 0.9), Q(j * 1.1, 1.5)], (200, 198, 192), lw * 0.5)
        pen.poly(smooth([Q(-0.45, 0.5), Q(-0.1, 0.42), Q(0, 0.5), Q(0.1, 0.42), Q(0.45, 0.5), Q(0, 0.6)], 3), fill=bc, outline=INK, w=lw * 0.6)
    if sp.get("horns"):
        for s_ in (-1, 1):
            pen.poly(smooth([Q(s_ * 0.35, -0.85), Q(s_ * 0.55, -1.35), Q(s_ * 0.65, -1.5), Q(s_ * 0.62, -1.1), Q(s_ * 0.6, -0.8)], 3), fill=tint((200, 40, 40)), outline=INK, w=lw * 0.8)
    if P.get("blindfold"):
        bc = tint((236, 230, 214)); e0 = Q(-1.05, 0.0); e1 = Q(1.05, 0.0)
        pen.poly([Q(-1.06, -0.12), Q(1.06, -0.12), Q(1.06, 0.3), Q(-1.06, 0.3)], fill=bc, outline=INK, w=lw * 0.8)
        kn = Q(1.08, 0.1); pen.poly([kn, Q(1.5, -0.2), Q(1.45, 0.1)], fill=bc, outline=INK, w=lw * 0.6); pen.poly([kn, Q(1.5, 0.5), Q(1.35, 0.45)], fill=bc, outline=INK, w=lw * 0.6)
    if sp["hat"] == "rebozo":
        sh = tint(sp["shawl"])
        pen.poly(smooth([Q(-1.18, 0.2), Q(-1.1, -0.6), Q(-0.6, -1.12), Q(0, -1.24), Q(0.6, -1.12), Q(1.1, -0.6), Q(1.18, 0.2), Q(0.95, -0.2), Q(0.7, -0.72),
                         Q(0, -0.86), Q(-0.7, -0.72), Q(-0.95, -0.2)], 3), fill=sh, outline=INK, w=lw)
        pen.line(smooth([Q(-0.8, -0.85), Q(0, -1.08), Q(0.8, -0.85)], 4), shade(sh, 1.2), lw * 0.5)
    if sp["hat"] == "sombrero":
        hc_ = tint((214, 190, 130))
        c = Q(0, -0.72)
        pen.poly(ell(c[0], c[1], rx * 1.85 * k, ry * 0.32 * k, P["tilt"]), fill=hc_, outline=INK, w=lw)
        pen.poly(smooth([Q(-0.78, -0.72), Q(-0.72, -1.3), Q(-0.3, -1.6), Q(0.3, -1.6), Q(0.72, -1.3), Q(0.78, -0.72)], 3), fill=hc_, outline=INK, w=lw)
        pen.poly(smooth([Q(-0.77, -0.95), Q(0.77, -0.95), Q(0.78, -0.75), Q(-0.78, -0.75)], 2), fill=tint((120, 70, 50)), outline=INK, w=lw * 0.7)
        pen.line(smooth([Q(-1.5, -0.62), Q(0, -0.5), Q(1.5, -0.62)], 4), shade(hc_, 0.78), lw * 0.5)


def _mouth2(pen, c, P, rx, ry, lw, skin):
    m = P["mouth"]; dark = (96, 36, 40); tongue = (214, 110, 110)
    def M(w, h, oy=0.0):
        pts = ell(c[0], c[1] + oy * ry, w * rx, h * ry, 0); pen.poly(pts, fill=dark, outline=INK, w=lw * 0.8)
        return pts
    if m == "X":
        s = P["smile"]
        pen.line(smooth([(c[0] - rx * 0.2, c[1] - s * ry * 0.06), (c[0], c[1] + s * ry * 0.09), (c[0] + rx * 0.2, c[1] - s * ry * 0.06)], 4), INK, lw * 0.85)
    elif m in ("sing", "O"):
        M(0.12, 0.14, 0.03); pen.ellipse(c[0], c[1] + ry * 0.11, rx * 0.06, ry * 0.035, fill=tongue, outline=None, w=0)
    elif m in ("sing2", "talk"):
        h = 0.07 + (0.07 * abs(math.sin(P.get("t", 0) * 13)) if m == "talk" else 0.05)
        M(0.2, h, 0.02)
        pen.poly([(c[0] - rx * 0.14, c[1] - h * ry * 0.55), (c[0] + rx * 0.14, c[1] - h * ry * 0.55), (c[0] + rx * 0.12, c[1] - h * ry * 0.2), (c[0] - rx * 0.12, c[1] - h * ry * 0.2)], fill=(250, 248, 240), outline=None)
    elif m == "grin":
        pts = [(c[0] - rx * 0.26, c[1] - ry * 0.04), (c[0] + rx * 0.26, c[1] - ry * 0.04), (c[0] + rx * 0.14, c[1] + ry * 0.12), (c[0] - rx * 0.14, c[1] + ry * 0.12)]
        pen.poly(smooth(pts + [pts[0]], 3), fill=(250, 248, 240), outline=INK, w=lw * 0.8)
        pen.line([(c[0] - rx * 0.2, c[1] + ry * 0.03), (c[0] + rx * 0.2, c[1] + ry * 0.03)], shade(skin, 0.6), lw * 0.4)
    elif m == "laugh":
        pts = [(c[0] - rx * 0.27, c[1] - ry * 0.05), (c[0] + rx * 0.27, c[1] - ry * 0.05), (c[0] + rx * 0.12, c[1] + ry * 0.2), (c[0] - rx * 0.12, c[1] + ry * 0.2)]
        pen.poly(smooth(pts + [pts[0]], 3), fill=dark, outline=INK, w=lw * 0.8)
        pen.poly([(c[0] - rx * 0.2, c[1] - ry * 0.04), (c[0] + rx * 0.2, c[1] - ry * 0.04), (c[0] + rx * 0.17, c[1] + ry * 0.02), (c[0] - rx * 0.17, c[1] + ry * 0.02)], fill=(250, 248, 240), outline=None)
        pen.ellipse(c[0], c[1] + ry * 0.14, rx * 0.1, ry * 0.05, fill=tongue, outline=None, w=0)
    elif m == "sad":
        pen.line(smooth([(c[0] - rx * 0.17, c[1] + ry * 0.06), (c[0], c[1] - ry * 0.03), (c[0] + rx * 0.17, c[1] + ry * 0.06)], 4), INK, lw * 0.85)
    elif m == "brr":
        pts = [(c[0] - rx * 0.22, c[1]), (c[0] + rx * 0.22, c[1]), (c[0] + rx * 0.2, c[1] + ry * 0.09), (c[0] - rx * 0.2, c[1] + ry * 0.09)]
        pen.poly(pts, fill=(250, 248, 240), outline=INK, w=lw * 0.7)
        for j in range(-2, 3): pen.line([(c[0] + j * rx * 0.08, c[1]), (c[0] + j * rx * 0.08, c[1] + ry * 0.09)], INK, lw * 0.35)
