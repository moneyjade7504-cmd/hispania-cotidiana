# -*- coding: utf-8 -*-
"""Character rig v2 for EP005 — smoother, more appealing cut-out people.
Same pose API as navidad.draw_person (pose(), arms (a1, a2, hand) or {"target": ...}, legs (thigh, shin)).
style "A": round & soft, big head (~44 % of height).  style "B": slim storybook illustration (~4.2 heads).
"""
import math
from ink import *
from ink import _dir
from navidad import CAST, pose, mix, shade, ROSA
from ink import path_point, Pen, SS
import numpy as np
from PIL import Image

LW = 3.4  # base ink weight at 1080p for a ~500 px figure

PROPS = {
 "A": dict(hc=23.0, hrx=19.5, hry=21.5, neck=45.5, sh_y=48.5, sh_w=12.5, waist_y=66.0, waist_w=10.0, hip_y=70.0, hip_w=11.2,
           foot=99.0, arm=(11.5, 10.5), aw=(3.5, 2.9, 2.5), lw_=(4.3, 3.6, 3.0), eye=(5.2, 6.6), iris=3.5, hand=3.2),
 "B": dict(hc=12.5, hrx=9.6, hry=11.6, neck=24.6, sh_y=27.6, sh_w=10.6, waist_y=46.0, waist_w=7.2, hip_y=53.0, hip_w=9.0,
           foot=99.0, arm=(17.0, 15.5), aw=(2.9, 2.4, 1.9), lw_=(3.9, 3.1, 2.4), eye=(2.5, 2.0), iris=1.4, hand=2.3),
}
PROPS["C"] = dict(hc=22.0, hrx=21.0, hry=22.0, neck=44.5, sh_y=47.5, sh_w=12.6, waist_y=65.0, waist_w=10.4, hip_y=69.0, hip_w=11.6,
                  foot=99.0, arm=(11.0, 10.0), aw=(3.7, 3.1, 2.7), lw_=(4.5, 3.8, 3.2), eye=(6.0, 6.9), iris=4.2, hand=3.4)
CHILD_C = dict(hc=24.0, hrx=22.5, hry=23.5, neck=48.0, sh_y=51.0, sh_w=11.6, waist_y=67.5, waist_w=9.8, hip_y=71.0, hip_w=10.6)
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
            cosh = max(0.88, (m[0] / L) * a[0] + (m[1] / L) * a[1]); N.append((m[0] / L / cosh, m[1] / L / cosh))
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
    if sp.get("build"):
        for key_ in ("sh_w", "waist_w", "hip_w"): G[key_] *= sp["build"]
    if sp.get("belly_k"): G["waist_w"] *= sp["belly_k"]; G["hip_w"] *= (1 + (sp["belly_k"] - 1) * 0.5)
    if sp.get("head_k"):
        for key_ in ("hrx", "hry"): G[key_] *= sp["head_k"]
    k = height / 100.0
    lw = max(1.6, LW * height / 520) * (1.32 if style == "C" else 1.0)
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
    if style == "C" and not P.get("noshadow"):  # soft contact shadow
        pen.ellipse(x, ground + 1.6 * k, 15 * k, 2.8 * k, fill=(20, 16, 20, 60), outline=None, w=0)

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
    if sp.get("ayate"):  # maguey-fibre cloth tied on the shoulder, hanging down the back
        ay = tint(sp["ayate"]); sw_ = math.sin(P.get("t", 0) * 2.3) * 1.2
        apts = smooth([B(-G["sh_w"] * 1.15, yS0 - 1), B(G["sh_w"] * 1.15, yS0 - 1), F(G["hip_w"] * 1.55 + sw_, 86), F(0, 88), F(-G["hip_w"] * 1.55 + sw_, 86)], 4)
        pen.poly(apts, fill=ay, outline=INK, w=lw)
        for j in range(-4, 5):
            pen.line([B(j * G["sh_w"] * 0.24, yS0 + 2), F(j * G["hip_w"] * 0.36 + sw_ * 0.5, 85)], shade(ay, 0.88), lw * 0.35)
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
        trousers = sp["body"] in ("jacket", "shirt") or (sp["body"] == "sweater" and not sp.get("shorts"))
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
        if sp.get("huarache"):  # woven leather straps over bare feet
            for j in (-1.3, 0.0, 1.3): pen.line([(an[0] + j * k - 1.2 * k, an[1] - 0.4 * k), (an[0] + j * k + 1.2 * k, an[1] + 1.4 * k)], shade(sc, 0.55), lw * 0.55)
        out["foot" + key[-1]] = an

    # ---------------- lower garment top
    sw, ww, hw = G["sh_w"], G["waist_w"], G["hip_w"]
    yS, yW, yH = G["sh_y"], G["waist_y"], G["hip_y"]
    if sp["body"] == "dress":
        hem = {"A": 88.0, "B": 84.0, "C": 91.0}[style] if who not in ("abuela",) else {"A": 95.0, "B": 94.0, "C": 96.0}[style]
        if child: hem = {"A": 86.0, "B": 80.0, "C": 89.0}[style] if not sp.get("long_skirt") else 96.5
        if sp.get("hem"): hem = sp["hem"]
        fl = 1 + 0.05 * math.sin(P.get("t", 0) * 2.2)
        skirt = smooth([B(-ww, yW), B(ww, yW), F((hw + 2) * fl, (yW + hem) / 2), F((hw + 6.5) * fl, hem), F(0, hem + 0.8), F(-(hw + 6.5) * fl, hem), F(-(hw + 2) * fl, (yW + hem) / 2)], 5)
        pen.poly(skirt, fill=tint(sp["bottom"]), outline=INK, w=lw)
        pen.poly(smooth([B(ww * 0.4, yW + 1), B(ww, yW), F((hw + 2) * fl, (yW + hem) / 2), F((hw + 6.5) * fl, hem), F((hw + 1) * fl, hem)], 4), fill=shade(tint(sp["bottom"]), 0.86), outline=None)
        for fx_ in (-0.45, 0.15):
            pen.line([F(fx_ * hw, yW + 6), F(fx_ * (hw + 5), hem - 1)], shade(tint(sp["bottom"]), 0.75), lw * 0.45)
        if sp.get("skirt_bands"):
            nb = len(sp["skirt_bands"])
            for j, bc in enumerate(sp["skirt_bands"]):
                v0 = hem - 2.4 - (nb - j) * 1.6; v1 = v0 + 1.1
                wv0 = lerp(hw + 2, hw + 6.5, (v0 - (yW + hem) / 2) / ((hem - yW) / 2)) * fl; wv1 = lerp(hw + 2, hw + 6.5, (v1 - (yW + hem) / 2) / ((hem - yW) / 2)) * fl
                pen.poly([F(-wv0, v0), F(wv0, v0), F(wv1, v1), F(-wv1, v1)], fill=tint(bc), outline=None)
    else:
        pen.poly(smooth([B(-ww, yW - 1), B(ww, yW - 1), F(hw * 1.02, yH + 4), F(hw * 0.4, yH + 7), F(-hw * 0.4, yH + 7), F(-hw * 1.02, yH + 4)], 3),
                 fill=tint(sp["bottom"]), outline=INK, w=lw)

    # ---------------- neck + torso
    nk_w = rx * (0.26 if style in ("A", "C") else 0.38)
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
        if sp.get("stripes"):
            shp = smooth([B(-sw * 1.08, yS + 1.5), B(-sw * 0.7, yS - 1.6), B(0, yS - 1.0), B(sw * 0.7, yS - 1.6), B(sw * 1.08, yS + 1.5), B(sw * 0.98, yS + 8),
                          B(sw * 0.35, yS + 13), B(0, yS + 9.5), B(-sw * 0.35, yS + 13), B(-sw * 0.98, yS + 8)], 4)
            stripe_fill(pen, shp, [tint(c) for c in sp["stripes"]], 1.0 * k, 70); pen.poly(shp, fill=None, outline=INK, w=lw)
            fringe(pen, [B(-sw * 0.98, yS + 8), B(-sw * 0.35, yS + 13), B(0, yS + 9.5), B(sw * 0.35, yS + 13), B(sw * 0.98, yS + 8)], tint(sp["stripes"][0]), k, lw, 1.8, 0.8)
        for i in range(-6, 7):
            u = i / 6.0; q = B(sw * 0.35 * u * 2 if abs(u) < 0.5 else sw * (0.35 + 0.6 * (abs(u) - 0.5) * 2) * (1 if u > 0 else -1), yS + 13 - abs(u) * 5 if abs(u) > 0.5 else yS + 9.5 + 3.5 * abs(u) * 2)
            pen.line([q, (q[0], q[1] + 1.4 * k)], shade(sh, 0.7), lw * 0.4)
        pen.line(smooth([B(-sw * 0.8, yS + 1), B(-sw * 0.3, yS + 6), B(0, yS + 5)], 3), shade(sh, 1.2), lw * 0.4)
        pen.line(smooth([B(sw * 0.8, yS + 1), B(sw * 0.3, yS + 6), B(0, yS + 5)], 3), shade(sh, 1.2), lw * 0.4)
    if sp.get("ayate"):  # the knot on the right shoulder and the diagonal edge over the chest
        ay = tint(sp["ayate"])
        pen.poly(smooth([B(-sw * 0.95, yS - 0.5), B(-sw * 0.6, yS - 1.8), B(sw * 0.7, yS + 0.2), B(sw * 0.95, yS + 3.4), B(sw * 0.55, yS + 5.2), B(-sw * 0.3, yS + 2.4)], 3),
                 fill=ay, outline=INK, w=lw * 0.9)
        kn = B(sw * 0.72, yS + 2.6)
        pen.poly(ell(kn[0], kn[1], 2.4 * k, 2.0 * k), fill=shade(ay, 0.85), outline=INK, w=lw * 0.8)
        for sg in (-1, 1): pen.poly([kn, (kn[0] + sg * 2.6 * k, kn[1] + 4.8 * k), (kn[0] + sg * 0.6 * k, kn[1] + 5.4 * k)], fill=ay, outline=INK, w=lw * 0.6)
    if sp["hat"] == "rebozo":  # rebozo ends falling over the chest
        sh = tint(sp["shawl"])
        for sgn in (-1, 1):
            pen.poly(smooth([B(sgn * sw * 0.5, yS - 1.5), B(sgn * sw * 1.05, yS + 1.5), B(sgn * sw * 0.9, yS + 14), B(sgn * sw * 0.35, yS + 15), B(sgn * sw * 0.2, yS + 4)], 3),
                     fill=sh, outline=INK, w=lw * 0.9)

    if sp["body"] == "shirt":
        for sgn in (-1, 1):
            pen.poly([B(sgn * nk_w * 0.2, yS - 0.8), B(sgn * nk_w * 1.7, yS - 1.4), B(sgn * nk_w * 1.2, yS + 2.6)], fill=shade(top, 0.95), outline=INK, w=lw * 0.6)
        pen.line([B(0, yS + 1), B(0, yW + 1)], shade(top, 0.75), lw * 0.45)
        for f_ in (0.25, 0.5, 0.75): q = B(0.0, yS + (yW - yS) * f_); pen.ellipse(q[0], q[1], 0.55 * k, 0.55 * k, fill=shade(top, 0.6), outline=None, w=0)
    if sp.get("embroidery"):  # blusa bordada: scalloped yoke + little flowers
        ec = tint(sp["embroidery"])
        yoke = [B(-sw * 0.85, yS + 0.5), B(-sw * 0.4, yS + 4.2), B(0, yS + 5), B(sw * 0.4, yS + 4.2), B(sw * 0.85, yS + 0.5)]
        pen.line(smooth(yoke, 4), ec, lw * 0.6)
        for j in range(5):
            u = (j + 0.5) / 5; q = path_point(smooth(yoke, 4), u)[0]
            flower(pen, q[0], q[1] - 1.6 * k, 1.1 * k, ec, lw)
        for j in range(4):
            q = B(-sw * 0.6 + j * sw * 0.4, yS - 0.2); pen.ellipse(q[0], q[1], 0.5 * k, 0.5 * k, fill=ec, outline=None, w=0)
    if sp.get("sash"):
        sc_ = tint(sp["sash"])
        pen.poly(smooth([B(-ww * 1.06, yW - 2.4), B(ww * 1.06, yW - 2.4), B(ww * 1.06, yW + 1.0), B(-ww * 1.06, yW + 1.0)], 2), fill=sc_, outline=INK, w=lw * 0.7)
        pen.line([B(-ww * 1.0, yW - 0.7), B(ww * 1.0, yW - 0.7)], shade(sc_, 0.75), lw * 0.4)
    if sp.get("sarape"):  # striped blanket over the left shoulder, falling diagonally
        cols = [tint(c) for c in sp["sarape"]]
        sp_poly = smooth([B(-sw * 1.12, yS - 1.0), B(-sw * 0.3, yS - 1.6), B(ww * 0.2, yW - 6), B(-ww * 0.4, yW + 6), B(-sw * 1.05, yW + 4), B(-sw * 1.2, yS + 6)], 4)
        pen.poly(sp_poly, fill=cols[0], outline=None)
        stripe_fill(pen, sp_poly, cols, 1.5 * k, 60)
        pen.poly(sp_poly, fill=None, outline=INK, w=lw)
        fringe(pen, [B(-ww * 0.4, yW + 6), B(-sw * 1.05, yW + 4)], cols[-1], k, lw)

    # ---------------- head
    _head(pen, sp, P, Hd, k, G, style, lw, skin, tint, female, who)
    out["head"] = Hd(0, hc); out["mouth"] = Hd(tn * rx * 0.28, hc + ry * 0.62); out["top"] = Hd(0, hc - ry)

    # ---------------- arms + hands
    L1, L2 = G["arm"][0] * k, G["arm"][1] * k
    for side, key in ((-1, "armL"), (1, "armR")):
        a = P[key]; S = B(side * (sw - G["aw"][0] * 0.55), yS + 2.6 - su)
        if isinstance(a, dict):
            if "bend" in a:
                a1, a2 = ik(S, a["target"], L1, L2, side, a["bend"])
            else:  # natural: keep the elbow low
                c1 = ik(S, a["target"], L1, L2, side, 1); c2 = ik(S, a["target"], L1, L2, side, -1)
                a1, a2 = c1 if _dir(side, c1[0])[1] >= _dir(side, c2[0])[1] else c2
            hand = a.get("hand", "fist"); d1 = _dir(side, a1); d2 = _dir(side, a1 + a2)
        else:
            a1, a2, hand = a; d1 = _dir(side, a1 + P["lean"] * side); d2 = _dir(side, a1 + a2 + P["lean"] * side)
        E = (S[0] + d1[0] * L1, S[1] + d1[1] * L1); Hh = (E[0] + d2[0] * L2, E[1] + d2[1] * L2)
        w0, w1, w2 = [w * k for w in G["aw"]]
        sleeve = tint(sp.get("cardigan") or sp["top"])
        long_sleeve = sp["body"] in ("sweater", "jacket", "shirt") or sp.get("cardigan") or who in ("abuela",)
        cuff = (lerp(E[0], Hh[0], 0.82), lerp(E[1], Hh[1], 0.82))
        if long_sleeve:
            pen.poly(limb([S, E, cuff], [w0, w1 * 1.04, w2 * 1.12]), fill=sleeve, outline=INK, w=lw)
            pen.poly(limb([(lerp(cuff[0], E[0], 0.15), lerp(cuff[1], E[1], 0.15)), cuff], [w2 * 1.18, w2 * 1.18]), fill=shade(sleeve, 0.85), outline=INK, w=lw * 0.7)
        else:
            mid = (lerp(S[0], E[0], 0.55), lerp(S[1], E[1], 0.55))
            pen.poly(limb([S, E, Hh], [w0 * 0.9, w1, w2]), fill=skin, outline=INK, w=lw)
            pen.poly(limb([S, mid], [w0 * 1.12, w0 * 1.08]), fill=sleeve, outline=INK, w=lw)
        out["hand" + key[-1]] = Hh; out["dir" + key[-1]] = d2; out["_h" + key[-1]] = (Hh, d2, hand, side)
    if sp.get("poncho"):
        pc = tint(sp["poncho"][0]); band = [tint(c) for c in sp["poncho"][1:]] or [(236, 226, 200)]
        pts = [B(-nk_w * 1.6, yS - 1.6), B(nk_w * 1.6, yS - 1.6), B(sw * 1.5, yS + 8), B(sw * 1.25, yW + 2.5), B(0, yW + 6.5), B(-sw * 1.25, yW + 2.5), B(-sw * 1.5, yS + 8)]
        pen.poly(smooth(pts + [pts[0]], 3), fill=pc, outline=INK, w=lw)
        for j, bc in enumerate(band):
            off = 3.2 + j * 2.2
            zigzag(pen, B(-sw * 1.2, yW + 2.0 - off), B(0, yW + 6.0 - off), bc, k, lw * 1.2, 0.9, 5)
            zigzag(pen, B(0, yW + 6.0 - off), B(sw * 1.2, yW + 2.0 - off), bc, k, lw * 1.2, 0.9, 5)
        pen.line(smooth([B(-nk_w * 1.6, yS - 1.0), B(0, yS + 2.4), B(nk_w * 1.6, yS - 1.0)], 4), shade(pc, 0.7), lw * 0.8)
        fringe(pen, [B(-sw * 1.25, yW + 2.5), B(0, yW + 6.5), B(sw * 1.25, yW + 2.5)], shade(pc, 1.25), k, lw, 2.4, 0.9)
    if sp.get("scarf_cold") and P.get("cold", 0) > 0:  # winter scarf worn over the poncho
        sc = tint(sp["scarf_cold"]); sway = math.sin(P.get("t", 0) * 3) * 0.6
        pen.poly(smooth([B(-nk_w * 2.1, yS - 2.8), B(nk_w * 2.1, yS - 2.8), B(nk_w * 2.3, yS + 1.2), B(-nk_w * 2.3, yS + 1.2)], 3), fill=sc, outline=INK, w=lw * 0.8)
        pen.poly(smooth([B(nk_w * 0.6, yS), B(nk_w * 2.0, yS + 0.4), B(nk_w * 1.8 + sway, yS + 12), B(nk_w * 0.6 + sway, yS + 12.4)], 3), fill=shade(sc, 0.9), outline=INK, w=lw * 0.7)
        for j in range(3): pen.line([B(nk_w * (0.8 + j * 0.45) + sway, yS + 11.5), B(nk_w * (0.8 + j * 0.45) + sway, yS + 13.6)], shade(sc, 0.7), lw * 0.5)
    for key in ("armL", "armR"):
        Hh, d2, hand, side = out.pop("_h" + key[-1])
        _hand(pen, Hh, d2, hand, k, G, skin, lw, side)
    if P.get("emote"):
        emote(pen, P["emote"], Hd(rx * 1.15, hc - ry * 1.15), k * 2.6, P.get("t", 0), P.get("emote_u", 1.0))
    if P.get("sweat", 0) > 0:
        e = Hd(-rx * 0.85, hc - ry * 0.35); r = k * 2.2 * P["sweat"]
        pen.poly(smooth([(e[0], e[1] - r * 2.2), (e[0] + r, e[1]), (e[0], e[1] + r), (e[0] - r, e[1])], 4), fill=(180, 220, 245), outline=INK, w=lw * 0.5)
    return out


def emote(pen, kind, at, s, t=0.0, u=1.0):
    """little comic symbols above a character: heart, sparkle, zzz, !, ?, note"""
    if u <= 0: return
    from ink import back_out
    sc = back_out(min(1.0, u)) * s / 7; x, y = at[0], at[1] - math.sin(t * 3) * 3
    lw = max(2.0, 3.0 * sc)
    if kind == "heart":
        b = 1 + 0.08 * math.sin(t * 9)
        pts = [(x, y + 26 * sc * b), (x - 30 * sc * b, y - 2 * sc), (x - 26 * sc * b, y - 22 * sc * b), (x - 10 * sc, y - 26 * sc * b), (x, y - 14 * sc), (x + 10 * sc, y - 26 * sc * b),
               (x + 26 * sc * b, y - 22 * sc * b), (x + 30 * sc * b, y - 2 * sc)]
        pen.poly(smooth(pts + [pts[0]], 4), fill=(220, 60, 80), outline=INK, w=lw)
        pen.ellipse(x - 14 * sc, y - 12 * sc, 5 * sc, 5 * sc, fill=(255, 220, 220), outline=None, w=0)
    elif kind == "sparkle":
        for j, (dx, dy, r) in enumerate(((0, 0, 24), (34, -24, 12), (-30, -30, 10))):
            R = r * sc * (0.8 + 0.2 * math.sin(t * 6 + j)); cx, cy = x + dx * sc, y + dy * sc
            pen.poly([(cx, cy - R), (cx + R * 0.25, cy - R * 0.25), (cx + R, cy), (cx + R * 0.25, cy + R * 0.25), (cx, cy + R), (cx - R * 0.25, cy + R * 0.25), (cx - R, cy), (cx - R * 0.25, cy - R * 0.25)],
                     fill=(255, 226, 110), outline=INK, w=lw * 0.7)
    elif kind == "zzz":
        for j in range(3):
            ph = (t * 0.6 + j / 3) % 1; f = font("georgiab.ttf", int((22 + 14 * ph) * sc + 4))
            pen.text((x + 30 * ph * sc + j * 4, y - 60 * ph * sc), "z", f, fill=(250, 246, 236), stroke=2, stroke_fill=INK, alpha=int(255 * (1 - ph)))
    elif kind in ("!", "?"):
        pen.text((x, y), kind, font("georgiab.ttf", int(60 * sc + 4)), fill=(230, 60, 50) if kind == "!" else (250, 246, 236), stroke=int(3 * sc) + 1, stroke_fill=INK)
    elif kind == "note":
        pen.ellipse(x - 8 * sc, y + 14 * sc, 10 * sc, 8 * sc, fill=INK, outline=None, w=0); pen.line([(x + 1 * sc, y + 12 * sc), (x + 1 * sc, y - 24 * sc), (x + 18 * sc, y - 16 * sc)], INK, lw)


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
    if style in ("A", "C"):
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
    ew, eh = G["eye"]; ey = (0.14 if style == "A" else (0.16 if style == "C" else 0.08))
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
        if style in ("A", "C"):
            pen.poly(ell(c[0], c[1], ew * k * sq, eh * k * wide), fill=(252, 250, 244), outline=INK, w=lw * 0.8)
            g = P["gaze"]; ic = (c[0] + (g[0] * 1.4 + tn * 1.0) * k, c[1] + (g[1] * 1.3 + 0.6) * k)
            ir = G["iris"] * k * (0.9 if wide > 1 else 1)
            pen.ellipse(ic[0], ic[1], ir * sq, ir * 1.12, fill=eye_col, outline=None, w=0)
            pen.ellipse(ic[0], ic[1], ir * 0.55 * sq, ir * 0.62, fill=(28, 20, 18), outline=None, w=0)
            hl = 0.42 if style == "C" else 0.32
            pen.ellipse(ic[0] - ir * 0.32, ic[1] - ir * 0.42, ir * hl, ir * hl, fill=(255, 255, 255), outline=None, w=0)
            pen.ellipse(ic[0] + ir * 0.35, ic[1] + ir * 0.35, ir * 0.14, ir * 0.14, fill=(255, 255, 255), outline=None, w=0)
            if P.get("sparkle", 0) > 0:  # awe: star glint + warm reflected light in the iris
                sp_ = P["sparkle"]; gx_, gy_ = ic[0] + ir * 0.3, ic[1] - ir * 0.5; R = ir * 0.55 * sp_
                pen.poly([(gx_, gy_ - R), (gx_ + R * 0.22, gy_ - R * 0.22), (gx_ + R, gy_), (gx_ + R * 0.22, gy_ + R * 0.22), (gx_, gy_ + R), (gx_ - R * 0.22, gy_ + R * 0.22),
                          (gx_ - R, gy_), (gx_ - R * 0.22, gy_ - R * 0.22)], fill=(255, 255, 255), outline=None)
                pen.ellipse(ic[0], ic[1] + ir * 0.55, ir * 0.7 * sq, ir * 0.3, fill=(255, 220, 150, int(120 * sp_)), outline=None, w=0)
            if P.get("tears", 0) > 0:  # glossy water line + a drop running down the cheek
                tr = P["tears"]
                pen.line(smooth([(c[0] - ew * k * sq * 0.9, c[1] + eh * k * 0.62), (c[0], c[1] + eh * k * 0.9), (c[0] + ew * k * sq * 0.9, c[1] + eh * k * 0.62)], 4),
                         (150, 200, 240, 220), lw * 0.9)
                ph_ = (P.get("t", 0) * 0.7 + (0.5 if s > 0 else 0)) % 1.0
                dy_ = eh * k * (1.0 + 2.6 * ph_ * tr); dx_ = s * ew * k * 0.55
                rr_ = ew * k * 0.28 * (0.7 + 0.3 * tr)
                pen.poly(smooth([(c[0] + dx_, c[1] + dy_ - rr_ * 2.2), (c[0] + dx_ + rr_, c[1] + dy_), (c[0] + dx_, c[1] + dy_ + rr_), (c[0] + dx_ - rr_, c[1] + dy_)], 4),
                         fill=(170, 215, 245), outline=INK, w=lw * 0.45)
                pen.ellipse(c[0] + dx_ - rr_ * 0.3, c[1] + dy_ - rr_ * 0.2, rr_ * 0.25, rr_ * 0.25, fill=(255, 255, 255), outline=None, w=0)
            lidw = lw * ((1.4 if female else 1.0) + (0.5 if style == "C" else 0))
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
        c = Q(tn * 0.3 + s * 0.4, ey - (0.42 if style in ("A", "C") else 0.36) - br * 0.07 - (0.04 if style == "C" else 0))
        inner = {"concerned": -0.06, "angry": 0.07, "sad": -0.13, "raised": -0.03}.get(bs, 0.0)
        if bs == "raised": c = (c[0], c[1] - ry * 0.1 * k)
        a0 = (c[0] - s * rx * 0.2 * k, c[1] + inner * ry * k); a1 = (c[0] + s * rx * 0.02 * k, c[1] - ry * 0.05 * k); a2 = (c[0] + s * rx * 0.24 * k, c[1] + ry * 0.03 * k)
        bw = rx * (0.065 if style in ("A", "C") else 0.08) * k * (1.2 if not female else 0.85)
        if style == "C":
            bw *= 0.62; a0 = (a0[0], a0[1] + ry * 0.02 * k); a1 = (a1[0], a1[1] - ry * 0.035 * k)
            pen.poly(limb([a0, a1, a2], [bw * 0.55, bw, bw * 0.5]), fill=tint(sp["brows"]), outline=None)
        else:
            pen.poly(limb([a0, a1, a2], [bw, bw * 0.9, bw * 0.45]), fill=tint(sp["brows"]), outline=None)
    # nose
    nc = Q(tn * 0.36, 0.42 if style == "C" else (0.38 if style == "A" else 0.34))
    if style in ("A", "C"):
        pen.line(smooth([(nc[0] - rx * 0.1 * k, nc[1]), (nc[0], nc[1] + ry * 0.06 * k), (nc[0] + rx * 0.1 * k, nc[1])], 4), shade(skin, 0.6), lw * 0.9)
        pen.ellipse(nc[0] - rx * 0.03 * k, nc[1] - ry * 0.05 * k, rx * 0.05 * k, rx * 0.05 * k, fill=(255, 255, 255, 90), outline=None, w=0)
    else:
        pen.line(smooth([(nc[0] + tn * 1.0 * k, nc[1] - ry * 0.32 * k), (nc[0] + rx * 0.06 * k * (1 if tn >= 0 else -1), nc[1]), (nc[0] - rx * 0.08 * k, nc[1] + ry * 0.05 * k)], 4), shade(skin, 0.55), lw * 0.8)
    # mouth
    _mouth2(pen, Q(tn * 0.3, 0.66 if style == "C" else (0.62 if style == "A" else 0.6)), P, rx * k, ry * k, lw, skin)
    # facial hair
    if sp["facial"] in ("mustache", "white_mustache"):
        col = hair if sp["facial"] == "mustache" else tint((228, 224, 218))
        m = Q(tn * 0.3, 0.5)
        mw, mh = rx * 0.34 * k, ry * 0.09 * k
        pen.poly(smooth([(m[0] - mw, m[1] + mh * 0.8), (m[0] - mw * 0.5, m[1] - mh), (m[0], m[1] - mh * 0.5), (m[0] + mw * 0.5, m[1] - mh), (m[0] + mw, m[1] + mh * 0.8),
                         (m[0] + mw * 0.4, m[1] + mh * 0.4), (m[0], m[1] + mh * 0.7), (m[0] - mw * 0.4, m[1] + mh * 0.4)], 3), fill=col, outline=INK, w=lw * 0.6)
    if sp["facial"] == "painted":  # a curly little moustache drawn with an eyebrow pencil
        m = Q(tn * 0.3, 0.52); mw = rx * 0.36 * k; col = tint((40, 28, 24))
        for s_ in (-1, 1):
            pts = [(m[0] + s_ * mw * 0.08, m[1]), (m[0] + s_ * mw * 0.5, m[1] - ry * 0.05 * k), (m[0] + s_ * mw * 0.92, m[1] + ry * 0.02 * k),
                   (m[0] + s_ * mw * 1.02, m[1] - ry * 0.08 * k), (m[0] + s_ * mw * 0.86, m[1] - ry * 0.12 * k)]
            pen.line(smooth(pts, 5), col, lw * 0.95)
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
                c = Q(s * 1.04, 1.8); bc_ = tint(sp.get("bow", ROSA))
                for sg in (-1, 1): pen.poly([c, (c[0] + sg * rx * 0.17 * k, c[1] - ry * 0.08 * k), (c[0] + sg * rx * 0.17 * k, c[1] + ry * 0.08 * k)], fill=bc_, outline=INK, w=lw * 0.5)
                pen.ellipse(c[0], c[1], rx * 0.07 * k, rx * 0.07 * k, fill=bc_, outline=INK, w=lw * 0.5)
    elif hs == "curly":
        for i in range(11):
            a_ = math.pi * (1.05 + i / 10 * 0.9); c = Q(math.cos(a_) * 0.95, -0.25 + math.sin(a_) * 0.85)
            pen.ellipse(c[0], c[1], rx * 0.3 * k, ry * 0.28 * k, fill=hair, outline=INK, w=lw * 0.8)
        for i in range(5):
            c = Q(-0.6 + i * 0.3, -0.62 + 0.06 * (i % 2)); pen.ellipse(c[0], c[1], rx * 0.22 * k, ry * 0.2 * k, fill=hair, outline=None, w=0)
        pen.line(smooth([Q(-0.4, -0.95), Q(0, -1.05), Q(0.35, -0.95)], 3), shade(hair, 1.8), lw * 0.6)
    elif hs in ("ponytail", "bob"):
        pts = [Q(-1.06, 0.3 if hs == "ponytail" else 0.75), Q(-1.06, -0.4), Q(-0.72, -0.96), Q(0, -1.13), Q(0.72, -0.96), Q(1.06, -0.4), Q(1.06, 0.3 if hs == "ponytail" else 0.75),
               Q(0.9, 0.2), Q(0.86, -0.3), Q(0.4, -0.55), Q(-0.2, -0.75), Q(-0.6, -0.5), Q(-0.86, -0.3), Q(-0.9, 0.2)]
        pen.poly(smooth(pts + [pts[0]], 3), fill=hair, outline=INK, w=lw)
        pen.line(smooth([Q(-0.55, -0.88), Q(-0.2, -1.0)], 3), shade(hair, 1.9), lw * 0.7)
        if hs == "ponytail":
            c = Q(0.95, -0.55); bc_ = tint(sp.get("bow", ROSA)); pen.ellipse(c[0], c[1], rx * 0.1 * k, rx * 0.1 * k, fill=bc_, outline=INK, w=lw * 0.6)
    elif hs in ("wavy", "slick"):
        pts = [Q(-1.04, 0.0), Q(-1.02, -0.5), Q(-0.7, -0.98), Q(0, -1.16), Q(0.72, -0.98), Q(1.05, -0.45), Q(1.05, 0.0), Q(0.92, -0.32),
               Q(0.6, -0.5), Q(0.2, -0.58), Q(-0.3, -0.72) if hs == "wavy" else Q(-0.3, -0.6), Q(-0.7, -0.5), Q(-0.92, -0.3)]
        pen.poly(smooth(pts + [pts[0]], 3), fill=hair, outline=INK, w=lw)
        pen.line(smooth([Q(-0.45, -1.02), Q(-0.42, -0.62)], 2), shade(hair, 0.6), lw * 0.5)  # side parting
        pen.line(smooth([Q(-0.1, -1.05), Q(0.4, -0.98), Q(0.7, -0.8)], 3), shade(hair, 1.9 if hs == "slick" else 1.6), lw * 0.7)
    elif hs == "bald_fringe":
        for s in (-1, 1):
            pen.poly(smooth([Q(s * 1.03, 0.25), Q(s * 1.05, -0.2), Q(s * 0.9, -0.42), Q(s * 0.82, -0.1)], 3), fill=hair, outline=INK, w=lw * 0.7)
        c = Q(-0.3, -0.7); pen.ellipse(c[0], c[1], rx * 0.25 * k, ry * 0.1 * k, fill=(255, 255, 255, 80), outline=None, w=0)
    if sp["facial"] in ("beard", "white_beard"):
        bc = hair if sp["facial"] == "beard" else tint((232, 228, 220))
        pen.poly(smooth([Q(-0.95, 0.15), Q(-0.85, 0.7), Q(-0.45, 1.08), Q(0, 1.18), Q(0.45, 1.08), Q(0.85, 0.7), Q(0.95, 0.15), Q(0.6, 0.5), Q(0.3, 0.78), Q(0, 0.82),
                         Q(-0.3, 0.78), Q(-0.6, 0.5)], 4), fill=bc, outline=INK, w=lw)
        pen.poly(smooth([Q(-0.42, 0.5), Q(-0.1, 0.43), Q(0, 0.5), Q(0.1, 0.43), Q(0.42, 0.5), Q(0, 0.6)], 3), fill=bc, outline=INK, w=lw * 0.6)
    if sp.get("glasses"):
        for s_ in (-1, 1):
            c = Q(tn * 0.3 + s_ * 0.4, 0.16); pen.ellipse(c[0], c[1], rx * 0.3 * k, ry * 0.27 * k, fill=(255, 255, 255, 40), outline=INK, w=lw * 0.7)
        pen.line([Q(tn * 0.3 - 0.12, 0.12), Q(tn * 0.3 + 0.12, 0.12)], INK, lw * 0.6)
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
    if sp.get("headband"):
        cols = [tint(c) for c in sp["headband"]]
        hb = smooth([Q(-1.06, -0.2), Q(-0.9, -0.75), Q(0, -1.1), Q(0.9, -0.75), Q(1.06, -0.2), Q(0.95, -0.42), Q(0, -0.78), Q(-0.95, -0.42)], 3)
        pen.poly(hb, fill=cols[0], outline=None); stripe_fill(pen, hb, cols, 0.13 * ry * k, 80); pen.poly(hb, fill=None, outline=INK, w=lw)
    if sp.get("earrings"):
        for s_ in (-1, 1):
            far = (s_ == -1 and tn > 0.2) or (s_ == 1 and tn < -0.2)
            if far: continue
            e = Q(s_ * 1.0 + tn * 0.1, 0.42); pen.ellipse(e[0], e[1] + ry * 0.08 * k, rx * 0.1 * k, ry * 0.11 * k, fill=None, outline=tint(sp["earrings"]), w=lw * 0.9)
    if sp.get("flower"):
        e = Q(-0.82, -0.55); flower(pen, e[0], e[1], rx * 0.3 * k, tint(sp["flower"]), lw)
    if sp["hat"] == "palma":  # striped palm sombrero
        hcol = tint((236, 222, 186)); dark = tint((60, 50, 44))
        c = Q(0, -0.7)
        pen.poly(ell(c[0], c[1], rx * 1.7 * k, ry * 0.34 * k, P["tilt"]), fill=hcol, outline=INK, w=lw)
        for j, rr in enumerate((1.5, 1.25)):
            pen.poly(ell(c[0], c[1], rx * rr * k, ry * 0.28 * rr / 1.5 * k, P["tilt"]), fill=None, outline=dark, w=lw * 0.9)
        crown = smooth([Q(-0.75, -0.72), Q(-0.72, -1.25), Q(-0.35, -1.6), Q(0.35, -1.6), Q(0.72, -1.25), Q(0.75, -0.72)], 3)
        pen.poly(crown, fill=hcol, outline=INK, w=lw)
        for j in range(3):
            v = -0.85 - j * 0.24; pen.line(smooth([Q(-0.74 + j * 0.03, v), Q(0, v - 0.06), Q(0.74 - j * 0.03, v)], 3), dark, lw * 1.1)
    if sp["hat"] == "cap":  # newsboy cap
        hcol = tint(sp.get("hat_col", (110, 100, 90)))
        pen.poly(smooth([Q(-1.0, -0.42), Q(-0.92, -0.95), Q(-0.3, -1.2), Q(0.5, -1.15), Q(1.0, -0.8), Q(1.02, -0.42)], 3), fill=hcol, outline=INK, w=lw)
        pen.poly(smooth([Q(-0.6, -0.48), Q(0.9, -0.48), Q(1.25, -0.32), Q(-0.3, -0.3)], 3), fill=shade(hcol, 0.8), outline=INK, w=lw * 0.8)
        pen.ellipse(Q(0, -1.15)[0], Q(0, -1.15)[1], rx * 0.08 * k, rx * 0.08 * k, fill=shade(hcol, 0.7), outline=INK, w=lw * 0.5)
    if sp["hat"] == "kerchief":  # paliacate tied on the head
        hcol = tint(sp.get("hat_col", (180, 40, 40)))
        pts = smooth([Q(-1.06, -0.25), Q(-0.9, -0.85), Q(0, -1.16), Q(0.9, -0.85), Q(1.06, -0.25), Q(0.6, -0.55), Q(0, -0.62), Q(-0.6, -0.55)], 3)
        pen.poly(pts, fill=hcol, outline=INK, w=lw)
        for j in range(6): c = Q(-0.6 + j * 0.24, -0.85 + 0.12 * (j % 2)); pen.ellipse(c[0], c[1], rx * 0.05 * k, rx * 0.05 * k, fill=(250, 246, 236), outline=None, w=0)
        kn = Q(1.08, -0.3); pen.poly([kn, Q(1.45, -0.1), Q(1.3, 0.15)], fill=hcol, outline=INK, w=lw * 0.6)
    if sp["hat"] == "beret":
        hcol = tint(sp.get("hat_col", (50, 50, 60)))
        pen.poly(ell(Q(0.1, -0.85)[0], Q(0.1, -0.85)[1], rx * 1.1 * k, ry * 0.45 * k, P["tilt"] - 8), fill=hcol, outline=INK, w=lw)
    if sp["hat"] == "penacho":  # conchero feather headdress
        cols = [(200, 50, 50), (230, 180, 60), (60, 130, 90), (60, 90, 170), (200, 50, 50), (230, 180, 60), (60, 130, 90)]
        for i, cc in enumerate(cols):
            a_ = math.radians(-150 + i * 20); base = Q(math.cos(a_) * 0.7, -0.55 + math.sin(a_) * 0.5)
            tip = (base[0] + math.cos(a_) * rx * 1.6 * k, base[1] + math.sin(a_) * ry * 1.8 * k)
            pen.poly(limb([base, tip], [rx * 0.12 * k, rx * 0.2 * k]), fill=tint(cc), outline=INK, w=lw * 0.7)
        band = smooth([Q(-1.05, -0.45), Q(0, -0.8), Q(1.05, -0.45), Q(1.05, -0.25), Q(0, -0.6), Q(-1.05, -0.25)], 3)
        pen.poly(band, fill=tint((214, 170, 60)), outline=INK, w=lw)
        for j in range(5): c = Q(-0.7 + j * 0.35, -0.5 - 0.1 * (1 - abs(j - 2) / 2)); pen.ellipse(c[0], c[1], rx * 0.07 * k, rx * 0.07 * k, fill=tint((60, 130, 120)), outline=INK, w=lw * 0.4)
    if sp["hat"] == "mitre":  # bishop
        hcol = tint((240, 236, 226))
        pen.poly(smooth([Q(-0.8, -0.7), Q(-0.7, -1.5), Q(0, -2.0), Q(0.7, -1.5), Q(0.8, -0.7)], 3), fill=hcol, outline=INK, w=lw)
        pen.line([Q(0, -0.72), Q(0, -1.95)], tint((214, 170, 60)), lw * 1.6); pen.line([Q(-0.78, -0.85), Q(0.78, -0.85)], tint((214, 170, 60)), lw * 1.6)
    if sp["hat"] == "hood":  # friar's hood down on the shoulders is drawn in the body; here a tonsure ring
        pass
    if sp["hat"] == "fedora":
        hcol = tint((130, 100, 76)); c = Q(0, -0.74)
        pen.poly(ell(c[0], c[1], rx * 1.45 * k, ry * 0.26 * k, P["tilt"]), fill=hcol, outline=INK, w=lw)
        pen.poly(smooth([Q(-0.78, -0.74), Q(-0.74, -1.25), Q(-0.3, -1.42), Q(0, -1.3), Q(0.3, -1.42), Q(0.74, -1.25), Q(0.78, -0.74)], 3), fill=hcol, outline=INK, w=lw)
        pen.poly(smooth([Q(-0.77, -0.95), Q(0.77, -0.95), Q(0.78, -0.76), Q(-0.78, -0.76)], 2), fill=shade(hcol, 0.6), outline=INK, w=lw * 0.6)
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
    elif m == "smile_open":
        pts = [(c[0] - rx * 0.24, c[1] - ry * 0.04), (c[0] + rx * 0.24, c[1] - ry * 0.04), (c[0] + rx * 0.14, c[1] + ry * 0.15), (c[0], c[1] + ry * 0.19), (c[0] - rx * 0.14, c[1] + ry * 0.15)]
        pen.poly(smooth(pts + [pts[0]], 3), fill=dark, outline=INK, w=lw * 0.8)
        pen.poly([(c[0] - rx * 0.18, c[1] - ry * 0.03), (c[0] + rx * 0.18, c[1] - ry * 0.03), (c[0] + rx * 0.15, c[1] + ry * 0.02), (c[0] - rx * 0.15, c[1] + ry * 0.02)], fill=(250, 248, 240), outline=None)
        pen.ellipse(c[0], c[1] + ry * 0.13, rx * 0.09, ry * 0.045, fill=tongue, outline=None, w=0)
    elif m == "awe":
        M(0.075, 0.1, 0.03)
    elif m == "cry":
        wob = math.sin(P.get("t", 0) * 18) * ry * 0.015
        pts = [(c[0] - rx * 0.2, c[1] + ry * 0.08 + wob), (c[0] - rx * 0.1, c[1] - ry * 0.02), (c[0], c[1] - ry * 0.0 - wob), (c[0] + rx * 0.1, c[1] - ry * 0.02),
               (c[0] + rx * 0.2, c[1] + ry * 0.08 + wob), (c[0], c[1] + ry * 0.13)]
        pen.poly(smooth(pts + [pts[0]], 3), fill=dark, outline=INK, w=lw * 0.8)
    elif m == "sad":
        pen.line(smooth([(c[0] - rx * 0.17, c[1] + ry * 0.06), (c[0], c[1] - ry * 0.03), (c[0] + rx * 0.17, c[1] + ry * 0.06)], 4), INK, lw * 0.85)
    elif m == "brr":
        pts = [(c[0] - rx * 0.22, c[1]), (c[0] + rx * 0.22, c[1]), (c[0] + rx * 0.2, c[1] + ry * 0.09), (c[0] - rx * 0.2, c[1] + ry * 0.09)]
        pen.poly(pts, fill=(250, 248, 240), outline=INK, w=lw * 0.7)
        for j in range(-2, 3): pen.line([(c[0] + j * rx * 0.08, c[1]), (c[0] + j * rx * 0.08, c[1] + ry * 0.09)], INK, lw * 0.35)

CHILD["C"] = CHILD_C


def stripe_fill(pen, poly, colors, width, angle=35.0, alpha=255):
    """fill polygon with repeating diagonal colour stripes (bbox-cropped layer, polygon mask)"""
    from PIL import ImageDraw as _D
    P2 = [Pen.S(q) for q in poly]
    xs = [q[0] for q in P2]; ys = [q[1] for q in P2]
    x0, y0, x1, y1 = int(max(0, min(xs) - 2)), int(max(0, min(ys) - 2)), int(min(pen.img.width, max(xs) + 2)), int(min(pen.img.height, max(ys) + 2))
    if x1 <= x0 or y1 <= y0: return
    lay = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0)); d = _D.Draw(lay)
    m = Image.new("L", lay.size, 0); _D.Draw(m).polygon([(q[0] - x0, q[1] - y0) for q in P2], fill=255)
    a = math.radians(angle); ca, sa = math.cos(a), math.sin(a); Wd = width * SS
    diag = math.hypot(*lay.size); n = int(diag / Wd) + 2
    cx, cy = lay.size[0] / 2, lay.size[1] / 2
    for i in range(-n, n + 1):
        c = colors[i % len(colors)]
        ox, oy = cx + (-sa) * i * Wd, cy + ca * i * Wd
        p0 = (ox - ca * diag, oy - sa * diag); p1 = (ox + ca * diag, oy + sa * diag)
        q = [(p0[0] - sa * 0 , p0[1]), (p1[0], p1[1]), (p1[0] + (-sa) * Wd, p1[1] + ca * Wd), (p0[0] + (-sa) * Wd, p0[1] + ca * Wd)]
        d.polygon(q, fill=tuple(c) + (alpha,))
    lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.getchannel("A")), np.asarray(m))))
    pen.img.alpha_composite(lay, (x0, y0))


def fringe(pen, pts, col, k, lw, length=2.2, step=1.1):
    from ink import path_len, path_point
    L = path_len(pts)[-1]; n = max(2, int(L / (step * k)))
    for i in range(n + 1):
        p, ang = path_point(pts, i / n)
        a = math.radians(ang + 90)
        pen.line([p, (p[0] + math.cos(a) * length * k, p[1] + math.sin(a) * length * k)], col, lw * 0.55)


def zigzag(pen, a, b, col, k, lw, amp=1.2, n=10):
    pts = []
    for i in range(n * 2 + 1):
        u = i / (n * 2); x = lerp(a[0], b[0], u); y = lerp(a[1], b[1], u) + (amp * k if i % 2 else -amp * k)
        pts.append((x, y))
    pen.line(pts, col, lw * 0.8)


def flower(pen, x, y, r, col=(200, 40, 46), lw=2.0):
    for i in range(5):
        a = i / 5 * 2 * math.pi - math.pi / 2
        pen.ellipse(x + math.cos(a) * r * 0.62, y + math.sin(a) * r * 0.62, r * 0.55, r * 0.55, fill=col, outline=INK, w=lw * 0.6)
    pen.ellipse(x, y, r * 0.42, r * 0.42, fill=shade(col, 0.7), outline=INK, w=lw * 0.5)
    pen.ellipse(x - r * 0.12, y - r * 0.12, r * 0.14, r * 0.14, fill=(250, 200, 120), outline=None, w=0)


def mini_hat_back(pen, sp, F, hc, rx, ry, k, lw, tn):
    h = sp["hat"]
    if h == "rebozo":
        sh = tn(sp["shawl"]); pen.poly(smooth([F(-rx * 1.2, hc + ry * 0.2), F(-rx * 1.1, hc - ry * 0.9), F(0, hc - ry * 1.25), F(rx * 1.1, hc - ry * 0.9), F(rx * 1.2, hc + ry * 0.2),
                                               F(rx * 1.2, hc + ry * 1.6), F(-rx * 1.2, hc + ry * 1.6)], 4), fill=sh, outline=INK, w=lw)
        for j in (-0.5, 0, 0.5): pen.line([F(rx * j, hc - ry * 0.9), F(rx * j * 1.2, hc + ry * 1.5)], shade(sh, 0.8), lw * 0.5)
    elif h in ("palma", "sombrero", "fedora", "cap", "beret", "kerchief", "mitre", "penacho"):
        col = {"palma": (236, 222, 186), "sombrero": (214, 190, 130), "fedora": (130, 100, 76)}.get(h, sp.get("hat_col", (110, 100, 90)))
        col = tn(col); c = F(0, hc - ry * 0.7)
        if h in ("palma", "sombrero", "fedora"):
            bw = {"palma": 1.7, "sombrero": 1.85, "fedora": 1.45}[h]
            pen.poly(ell(c[0], c[1], rx * bw * k, ry * 0.3 * k), fill=col, outline=INK, w=lw)
            pen.poly(smooth([F(-rx * 0.75, hc - ry * 0.7), F(-rx * 0.7, hc - ry * 1.3), F(0, hc - ry * 1.55), F(rx * 0.7, hc - ry * 1.3), F(rx * 0.75, hc - ry * 0.7)], 3), fill=col, outline=INK, w=lw)
            if h == "palma":
                for j in range(3): pen.line([F(-rx * 0.73, hc - ry * (0.85 + j * 0.22)), F(rx * 0.73, hc - ry * (0.85 + j * 0.22))], tn((60, 50, 44)), lw)
        elif h == "mitre":
            pen.poly(smooth([F(-rx * 0.8, hc - ry * 0.7), F(-rx * 0.7, hc - ry * 1.5), F(0, hc - ry * 2.0), F(rx * 0.7, hc - ry * 1.5), F(rx * 0.8, hc - ry * 0.7)], 3), fill=tn((240, 236, 226)), outline=INK, w=lw)
        elif h == "penacho":
            for i, cc in enumerate([(200, 50, 50), (230, 180, 60), (60, 130, 90), (60, 90, 170), (200, 50, 50), (230, 180, 60), (60, 130, 90)]):
                a_ = math.radians(-150 + i * 20); b = F(math.cos(a_) * rx * 0.7, hc - ry * 0.55 + math.sin(a_) * ry * 0.5)
                tip = (b[0] + math.cos(a_) * rx * 1.6 * k, b[1] + math.sin(a_) * ry * 1.8 * k); pen.poly(limb([b, tip], [rx * 0.12 * k, rx * 0.2 * k]), fill=tn(cc), outline=INK, w=lw * 0.7)
        else:
            pen.poly(smooth([F(-rx * 1.02, hc - ry * 0.3), F(-rx * 0.9, hc - ry * 0.95), F(0, hc - ry * 1.18), F(rx * 0.9, hc - ry * 0.95), F(rx * 1.02, hc - ry * 0.3)], 3), fill=col, outline=INK, w=lw)
