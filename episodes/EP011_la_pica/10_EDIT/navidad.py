# -*- coding: utf-8 -*-
"""EP005 «La Navidad de 1955» — code-drawn cast, places and props (style of the EP002 ink-cartoon test).
Builds on ink.py (Pen, parchment, easing, IK). Everything is vector-drawn on a 2x layer.
"""
import math, random, calendar
from ink import *
from ink import _dir, _angle

# ---------------------------------------------------------------- palette additions
ROSA = (196, 92, 120); VERDE = (96, 140, 92); AMAR = (222, 178, 74); AZUL = (84, 120, 168); NARAN = (214, 126, 64)
PICADO = [ROSA, VERDE, AMAR, AZUL, NARAN, (160, 92, 160)]
WARM = (255, 196, 110); NIGHT = (48, 58, 88); PLASTER = (214, 196, 160); PLASTER2 = (200, 170, 140)
CLAY = (176, 102, 64); CLAY_D = (138, 74, 46)

# ---------------------------------------------------------------- cast (one rig, many costumes)
CAST = {
 "mama":   dict(skin=(196, 146, 104), head="oval", hair=(38, 30, 28), hair_style="bun", brows=(38, 30, 28), facial=None, hat=None,
                body="dress", top=(176, 110, 96), bottom=(176, 110, 96), apron=(232, 224, 205), shawl=(88, 104, 140), scarf=None,
                legs_col=(196, 146, 104), shoe=(70, 50, 40), shoulders=36, waist=32, belly=36, skirt=268, lashes=True),
 "nino":   dict(skin=(200, 152, 110), head="round", hair=(34, 28, 26), hair_style="short", brows=(34, 28, 26), facial=None, hat=None,
                body="sweater", top=(150, 70, 60), bottom=(90, 84, 74), apron=None, shawl=None, scarf=(220, 196, 120), shorts=True,
                legs_col=(200, 152, 110), socks=(220, 214, 200), shoe=(80, 58, 40), shoulders=34, waist=32, belly=34, child=True),
 "nina":   dict(skin=(204, 156, 114), head="round", hair=(30, 24, 22), hair_style="braids", brows=(30, 24, 22), facial=None, hat=None,
                body="dress", top=(92, 120, 150), bottom=(220, 200, 150), apron=None, shawl=None, scarf=None, cardigan=(92, 120, 150),
                legs_col=(204, 156, 114), socks=(236, 230, 220), shoe=(60, 40, 34), shoulders=32, waist=30, belly=32, skirt=262, child=True, lashes=True),
 "abuela": dict(skin=(184, 136, 100), head="oval", hair=(196, 192, 184), hair_style="grey_braid", brows=(150, 146, 140), facial=None, hat="rebozo",
                body="dress", top=(70, 64, 70), bottom=(60, 56, 62), apron=None, shawl=(120, 116, 120), scarf=None,
                legs_col=(184, 136, 100), shoe=(50, 40, 36), shoulders=36, waist=38, belly=42, skirt=290, wrinkles=True, glasses=False),
 "vecino": dict(skin=(180, 128, 90), head="pear", hair=(30, 26, 24), hair_style="short", brows=(30, 26, 24), facial="mustache", hat="sombrero",
                body="jacket", top=(96, 88, 76), bottom=(70, 66, 62), apron=None, shawl=None, scarf=None,
                legs_col=(70, 66, 62), shoe=(60, 44, 34), shoulders=42, waist=38, belly=42),
 "vecina": dict(skin=(192, 140, 100), head="pear", hair=(40, 30, 28), hair_style="long", brows=(40, 30, 28), facial=None, hat=None,
                body="dress", top=(120, 130, 88), bottom=(120, 130, 88), apron=None, shawl=(150, 70, 70), scarf=None,
                legs_col=(192, 140, 100), shoe=(70, 50, 40), shoulders=38, waist=40, belly=46, skirt=270, lashes=True),
 "papa":   dict(skin=(176, 124, 86), head="long", hair=(28, 24, 22), hair_style="short", brows=(28, 24, 22), facial="mustache", hat="sombrero",
                body="jacket", top=(84, 104, 136), bottom=(92, 84, 70), apron=None, shawl=None, scarf=None,
                legs_col=(92, 84, 70), shoe=(80, 56, 40), shoulders=40, waist=34, belly=36),
 "abuelo": dict(skin=(176, 128, 92), head="pear", hair=(210, 206, 198), hair_style="bald_fringe", brows=(210, 206, 198), facial="white_mustache", hat=None,
                body="jacket", top=(110, 96, 80), bottom=(80, 74, 66), apron=None, shawl=None, scarf=None,
                legs_col=(80, 74, 66), shoe=(56, 42, 34), shoulders=40, waist=40, belly=46),
 "diablo": dict(skin=(200, 150, 108), head="round", hair=(30, 24, 22), hair_style="short", brows=(30, 24, 22), facial=None, hat=None,
                body="sweater", top=(186, 46, 44), bottom=(160, 36, 36), apron=None, shawl=None, scarf=None, legs_col=(160, 36, 36), shoe=(40, 30, 28),
                shoulders=34, waist=32, belly=34, child=True, horns=True, tail=True, cape=(120, 20, 24)),
 "miguel": dict(skin=(204, 156, 112), head="round", hair=(60, 40, 30), hair_style="short", brows=(60, 40, 30), facial=None, hat=None,
                body="dress", top=(240, 236, 226), bottom=(240, 236, 226), apron=None, shawl=None, scarf=None, legs_col=(204, 156, 112), shoe=(160, 130, 70),
                shoulders=34, waist=32, belly=34, child=True, wings=True, belt=(214, 170, 70)),
 "pastor":  dict(skin=(196, 148, 106), head="round", hair=(34, 28, 26), hair_style="short", brows=(34, 28, 26), facial=None, hat="sombrero",
                body="sweater", top=(150, 120, 90), bottom=(100, 90, 74), apron=None, shawl=None, scarf=None, shorts=True, legs_col=(196, 148, 106),
                socks=(220, 214, 200), shoe=(80, 58, 40), shoulders=34, waist=32, belly=36, child=True, cape=(110, 130, 150)),
 "pastora": dict(skin=(204, 156, 114), head="round", hair=(40, 28, 24), hair_style="braids", brows=(40, 28, 24), facial=None, hat=None,
                body="dress", top=(170, 110, 130), bottom=(150, 90, 110), apron=(236, 228, 210), shawl=(200, 160, 80), scarf=None,
                legs_col=(204, 156, 114), shoe=(60, 40, 34), shoulders=32, waist=30, belly=32, child=True, lashes=True),
 "ermitano": dict(skin=(196, 150, 112), head="round", hair=(236, 234, 228), hair_style="bald_fringe", brows=(236, 234, 228), facial="beard_long", hat=None,
                body="dress", top=(120, 96, 70), bottom=(120, 96, 70), apron=None, shawl=None, scarf=None, legs_col=(196, 150, 112), shoe=(90, 70, 50),
                shoulders=34, waist=32, belly=36, child=True, belt=(200, 180, 140)),
 "hoy_mama": dict(skin=(196, 146, 104), head="oval", hair=(40, 30, 26), hair_style="long", brows=(40, 30, 26), facial=None, hat=None,
                body="sweater", top=(70, 150, 150), bottom=(70, 90, 140), apron=None, shawl=None, scarf=None, legs_col=(70, 90, 140), shoe=(240, 240, 240),
                shoulders=36, waist=32, belly=36, lashes=True),
 "hoy_papa": dict(skin=(182, 130, 92), head="pear", hair=(30, 26, 24), hair_style="short", brows=(30, 26, 24), facial="mustache", hat=None,
                body="sweater", top=(170, 60, 60), bottom=(80, 90, 120), apron=None, shawl=None, scarf=None, legs_col=(80, 90, 120), shoe=(60, 60, 60),
                shoulders=42, waist=38, belly=42),
 "hoy_nina": dict(skin=(204, 156, 114), head="round", hair=(36, 26, 22), hair_style="braids", brows=(36, 26, 22), facial=None, hat=None,
                body="dress", top=(230, 150, 60), bottom=(230, 150, 60), apron=None, shawl=None, scarf=None, legs_col=(70, 90, 140), shoe=(240, 240, 240),
                shoulders=32, waist=30, belly=32, child=True, lashes=True),
 "tamalero": dict(skin=(176, 124, 86), head="pear", hair=(30, 26, 24), hair_style="short", brows=(30, 26, 24), facial="mustache", hat="sombrero",
                body="jacket", top=(220, 214, 200), bottom=(80, 74, 66), apron=(240, 236, 226), shawl=None, scarf=None, legs_col=(80, 74, 66), shoe=(60, 44, 34),
                shoulders=42, waist=40, belly=46),
}

# ---- style C wardrobe (user reference 2026-12-09): textiles, embroidery, sarape, poncho, palm hats
RED = (178, 40, 44); CREAM = (240, 234, 220); MANTA = (238, 232, 216)
CAST["vecino"].update(body="shirt", top=MANTA, bottom=MANTA, hat="palma", sarape=[(170, 40, 44), (120, 24, 30), (214, 170, 70), (170, 40, 44), (60, 36, 34)],
                      legs_col=MANTA, shoe=(46, 36, 32))
CAST["papa"].update(body="shirt", top=MANTA, bottom=(70, 62, 56), hat="palma", sarape=[(70, 100, 140), (230, 210, 160), (150, 40, 44), (70, 100, 140), (40, 50, 70)],
                    legs_col=(70, 62, 56))
CAST["vecina"].update(body="dress", top=CREAM, bottom=(38, 34, 40), embroidery=(190, 40, 46), sash=RED, skirt_bands=[(220, 170, 50), (60, 120, 70), (200, 60, 50)],
                      hair_style="braids", flower=(200, 40, 46), earrings=(214, 170, 60), bow=RED, shawl=None, apron=None)
CAST["mama"].update(body="dress", top=CREAM, bottom=(110, 40, 46), embroidery=(60, 90, 150), sash=(60, 90, 150), skirt_bands=[(236, 226, 200), (60, 90, 150)],
                    flower=(214, 70, 90), earrings=(214, 170, 60), shawl=(70, 100, 140), stripes=[(70, 100, 140), (236, 226, 200), (150, 40, 44), (70, 100, 140)], apron=None)
CAST["nino_frio"] = dict(CAST["nino"])  # sweater + scarf for the cold-morning lines
CAST["nino"].update(body="shirt", top=CREAM, bottom=(86, 66, 54), shorts=False, socks=None, hat="fedora", poncho=[(120, 34, 40), (236, 222, 190), (196, 150, 70)],
                    scarf=None, scarf_cold=(222, 186, 90), legs_col=(86, 66, 54))
CAST["nina"].update(body="dress", top=CREAM, bottom=(170, 50, 50), embroidery=(190, 40, 46), skirt_bands=[(236, 226, 200), (120, 30, 34)], cardigan=None,
                    bow=RED, socks=None)
CAST["abuela"].update(hat=None, hair_style="braids", hair=(40, 34, 32), brows=(70, 60, 56), headband=[(170, 40, 44), (220, 170, 50), (60, 120, 90), (70, 90, 150)],
                      top=CREAM, bottom=(44, 40, 46), shawl=(170, 60, 50), stripes=[(190, 60, 50), (230, 170, 50), (90, 140, 80), (70, 90, 160), (150, 50, 120)],
                      earrings=(214, 170, 60), bow=(150, 40, 44))
CAST["abuelo"].update(body="shirt", top=MANTA, bottom=(70, 66, 62), sarape=[(90, 70, 60), (200, 180, 140), (120, 40, 40), (90, 70, 60)], legs_col=(70, 66, 62))
CAST["tamalero"].update(hat="palma")


def pose(**k):
    p = dict(lean=0.0, tilt=0.0, armL=(10, 6, "open"), armR=(10, 6, "open"), legL=(0, 0), legR=(0, 0), brows=0.0, brow_shape="neutral",
             eyes="open", gaze=(0, 0), mouth="X", smile=0.3, turn=0.0, bob=0.0, cold=0.0, blush=0.5, shoulders_up=0.0, squash=0.0)
    p.update(k); return p


def draw_person(pen, who, P, x, ground, height, light=None):
    """Front/three-quarter cut-out rig. Returns joint positions (hands, head, mouth) for props and FX.
    light: optional (color, strength) tint for night / candle scenes."""
    sp = CAST[who]; child = sp.get("child", False)
    HSc = 1.55 if child else 1.34
    k = height / (336.0 if not child else 360.0)
    def tint(c):
        if not light: return c
        col, s = light; return mix(c, col, s)
    skin = tint(sp["skin"])
    sq = 1 - P["squash"] * 0.08
    def F(mx, my): return (x + mx * k, ground + (my - 300) * k * sq - P["bob"])
    hip = F(0, 212)
    def B(mx, my): return rot(F(mx, my), hip, P["lean"])
    neckB = B(0, 104)
    def Hd(mx, my):
        q = rot(F(mx * HSc, 104 + (my - 104) * HSc), hip, P["lean"])
        return rot(q, neckB, P["tilt"])
    w_ = max(2.0, 4.0 * k)
    out = {}
    sw, wa, be = sp["shoulders"], sp["waist"], sp["belly"]
    su = P["shoulders_up"] * 6
    # ---- back hair (braids / long hair) behind body
    if sp["hair_style"] == "long":
        pen.poly([Hd(-38, 50), Hd(-44, 110), Hd(-30, 130), Hd(30, 130), Hd(44, 110), Hd(38, 50)], fill=tint(sp["hair"]), outline=INK, w=w_ * 0.8)
    # ---- legs (screen-space swing: + = toward facing side)
    face = 1 if P["turn"] >= 0 else -1
    for s, key in ((-1, "legL"), (1, "legR")):
        a_th, a_sh = P[key]
        hj = F(s * 14, 214)
        L1, L2 = 40 * k, 38 * k
        d1 = (math.sin(math.radians(a_th)) * face, math.cos(math.radians(a_th)))
        kn = (hj[0] + d1[0] * L1, hj[1] + d1[1] * L1)
        d2 = (math.sin(math.radians(a_th - a_sh)) * face, math.cos(math.radians(a_th - a_sh)))
        an = (kn[0] + d2[0] * L2, kn[1] + d2[1] * L2)
        r = 11 * k
        shorts = sp.get("shorts")
        thigh_col = tint(sp["bottom"]) if sp["body"] != "dress" else tint(sp["legs_col"])
        shin_col = tint(sp["legs_col"]) if (shorts or sp["body"] == "dress") else tint(sp["bottom"])
        pen.capsule(hj, kn, r, thigh_col, INK, w_ * 0.8)
        pen.capsule(kn, an, r * 0.88, shin_col, INK, w_ * 0.8)
        if sp.get("socks"):
            m = (lerp(kn[0], an[0], 0.55), lerp(kn[1], an[1], 0.55)); pen.capsule(m, an, r * 0.9, tint(sp["socks"]), INK, w_ * 0.6)
        if shorts:
            pen.capsule(hj, (lerp(hj[0], kn[0], 0.6), lerp(hj[1], kn[1], 0.6)), r * 1.25, tint(sp["bottom"]), INK, w_ * 0.8)
        pen.ellipse(an[0] + face * 6 * k, an[1] + 4 * k, 15 * k, 7.5 * k, fill=tint(sp["shoe"]), outline=INK, w=w_ * 0.8)
        out["foot" + key[-1]] = an
    # ---- skirt / trousers top
    if sp["body"] == "dress":
        hem = sp.get("skirt", 268)
        flare = 1.0 + 0.08 * math.sin(P.get("swirl", 0))
        pen.poly([B(-wa, 196), B(wa, 196), F((be + 14) * flare, hem), F(-(be + 14) * flare, hem)], fill=tint(sp["bottom"]), outline=INK, w=w_)
        pen.poly([B(wa - 8, 196), B(wa, 196), F((be + 14) * flare, hem), F((be - 2) * flare, hem)], fill=shade(tint(sp["bottom"]), 0.86), outline=None)
    else:
        pen.poly([B(-wa, 198), B(wa, 198), F(wa - 2, 222), F(-wa + 2, 222)], fill=tint(sp["bottom"]), outline=INK, w=w_)
    # ---- torso
    torso = [B(-sw, 116 - su), B(-sw - 2, 132), B(-be, 168), B(-wa, 204), B(wa, 204), B(be, 168), B(sw + 2, 132), B(sw, 116 - su),
             B(sw * 0.45, 104), B(-sw * 0.45, 104)]
    pen.poly(torso, fill=tint(sp["top"]), outline=INK, w=w_)
    pen.poly([B(sw - 10, 118 - su), B(sw, 116 - su), B(sw + 2, 132), B(be, 168), B(wa, 204), B(wa - 12, 204), B(be - 12, 168)], fill=shade(tint(sp["top"]), 0.84), outline=None)
    if sp["body"] == "sweater":
        for yy in (188, 196):
            pen.line([B(-wa, yy), B(wa, yy)], shade(tint(sp["top"]), 0.7), 2.2 * k)
        for i in range(-3, 4):
            pen.line([B(i * 9, 140), B(i * 9 + 4, 146), B(i * 9 + 8, 140)], shade(tint(sp["top"]), 1.18), 1.6 * k)
    if sp["body"] == "jacket":
        pen.poly([B(-10, 106), B(10, 106), B(4, 150), B(-4, 150)], fill=tint((226, 220, 204)), outline=INK, w=w_ * 0.6)
        pen.line([B(0, 150), B(0, 204)], INK, 1.8 * k)
        for yy in (164, 182): q = B(-4, yy); pen.ellipse(q[0], q[1], 2.4 * k, 2.4 * k, fill=INK, outline=None, w=0)
    if sp.get("cardigan"):
        for s in (-1, 1):
            pen.poly([B(s * 6, 108), B(s * (sw - 2), 118 - su), B(s * (be - 1), 168), B(s * (wa - 1), 200), B(s * 6, 200)], fill=tint(sp["cardigan"]), outline=INK, w=w_ * 0.7)
        pen.poly([B(-6, 108), B(6, 108), B(6, 200), B(-6, 200)], fill=tint((236, 228, 210)), outline=None)
    if sp.get("apron"):
        pen.poly([B(-wa + 4, 176), B(wa - 4, 176), F(be - 4, 252), F(-be + 4, 252)], fill=tint(sp["apron"]), outline=INK, w=w_ * 0.7)
        pen.line([B(-wa, 176), B(wa, 176)], INK, 2 * k)
    # neck
    pen.capsule(B(0, 110), B(0, 94), 9.5 * k, skin, INK, w_ * 0.7)
    if sp.get("scarf"):
        sc = tint(sp["scarf"])
        pen.poly([B(-20, 100), B(20, 100), B(18, 116), B(-18, 116)], fill=sc, outline=INK, w=w_ * 0.8)
        sway = math.sin(P.get("t", 0) * 3) * 4
        pen.poly([B(8, 110), B(20, 112), B(22 + sway, 160), B(10 + sway, 162)], fill=shade(sc, 0.9), outline=INK, w=w_ * 0.7)
        for i in range(3):
            pen.line([B(-16 + i * 13, 102), B(-16 + i * 13, 114)], shade(sc, 0.75), 1.5 * k)
    # shawl over shoulders (rebozo)
    if sp.get("shawl"):
        sh = tint(sp["shawl"])
        pen.poly([B(-sw - 6, 112), B(-sw - 2, 150), B(-18, 176), B(18, 176), B(sw + 2, 150), B(sw + 6, 112), B(16, 100), B(-16, 100)], fill=sh, outline=INK, w=w_ * 0.8)
        for i in range(-4, 5):
            pen.line([B(i * 7, 168), B(i * 7, 178)], shade(sh, 0.7), 1.4 * k)
        for yy in (124, 140):
            pen.line([B(-sw, yy), B(-10, yy + 30)], shade(sh, 1.15), 1.6 * k); pen.line([B(sw, yy), B(10, yy + 30)], shade(sh, 1.15), 1.6 * k)
    # ---- head
    _head(pen, sp, P, Hd, k * HSc, w_, skin, tint)
    out["head"] = Hd(0, 40); out["mouth"] = Hd(P["turn"] * 9, 94); out["top"] = Hd(0, -4)
    # ---- arms
    for side, key in ((-1, "armL"), (1, "armR")):
        a = P[key]; S = B(side * (sw - 10), 124 - su)
        L1, L2 = 40 * k, 36 * k
        if isinstance(a, dict):
            a1, a2 = ik(S, a["target"], L1, L2, side, a.get("bend", 1)); hand = a.get("hand", "fist"); d1 = _dir(side, a1); d2 = _dir(side, a1 + a2)
        else:
            a1, a2, hand = a; d1 = _dir(side, a1 + P["lean"] * side); d2 = _dir(side, a1 + a2 + P["lean"] * side)
        E = (S[0] + d1[0] * L1, S[1] + d1[1] * L1); Hh = (E[0] + d2[0] * L2, E[1] + d2[1] * L2)
        sleeve = tint(sp.get("cardigan") or sp["top"])
        pen.capsule(S, E, 9 * k, sleeve, INK, w_ * 0.75)
        fore = sleeve if sp["body"] in ("sweater", "jacket") or sp.get("cardigan") else skin
        pen.capsule(E, Hh, 7.6 * k, fore, INK, w_ * 0.75)
        if sp["body"] in ("sweater",):
            c = (lerp(E[0], Hh[0], 0.85), lerp(E[1], Hh[1], 0.85)); pen.capsule(c, Hh, 8.2 * k, shade(sleeve, 0.85), INK, w_ * 0.5)
        draw_hand(pen, Hh, d2, hand, k, skin, w_)
        out["hand" + key[-1]] = Hh; out["dir" + key[-1]] = d2
    return out


def _head(pen, sp, P, Hd, k, w_, skin, tint):
    t = P["turn"]; f = t * 9
    shape = sp["head"]
    cran, jowl = {"pear": ((0, 50, 38, 40), (0, 72, 43, 31)), "long": ((0, 46, 32, 42), (0, 74, 32, 30)),
                  "round": ((0, 54, 42, 40), (0, 70, 40, 32)), "oval": ((0, 50, 36, 42), (0, 72, 36, 31))}[shape]
    hair = tint(sp["hair"])
    def E(cx, cy, rx, ry, **kw):
        c = Hd(cx, cy); pen.ellipse(c[0], c[1], rx * k, ry * k, **kw)
    # rebozo hood behind the head
    if sp["hat"] == "rebozo":
        sh = tint(sp["shawl"])
        pen.poly([Hd(-50, 40), Hd(-40, 4), Hd(0, -10), Hd(40, 4), Hd(50, 40), Hd(52, 104), Hd(30, 120), Hd(-30, 120), Hd(-52, 104)], fill=sh, outline=INK, w=w_ * 0.8)
    if sp["hair_style"] == "bun":
        E(0, 6, 20, 16, fill=hair, outline=INK, w=w_ * 0.8)
    for s in (-1, 1):
        E(s * (cran[2] + 2) + f * 0.3, 66, 6.5, 9, fill=shade(skin, 0.95), outline=INK, w=w_ * 0.7)
    for (cx, cy, rx, ry) in (cran, jowl):
        E(cx, cy, rx, ry, fill=INK, outline=INK, w=w_)
    for (cx, cy, rx, ry) in (cran, jowl):
        E(cx, cy, rx - 0.1, ry - 0.1, fill=skin, outline=None, w=0)
    # hair front
    hs = sp["hair_style"]
    if hs in ("short", "bun", "long", "braids", "grey_braid"):
        top = [Hd(-cran[2] - 1, 54), Hd(-cran[2], 34), Hd(-28, 16), Hd(-8, 9), Hd(12, 9), Hd(30, 15), Hd(cran[2], 32), Hd(cran[2] + 1, 52)]
        if hs == "short":
            inner = [Hd(cran[2] - 6, 40), Hd(22, 30), Hd(4, 27), Hd(-14, 28), Hd(-28, 34), Hd(-cran[2] + 4, 44)]
        else:  # centre parting, hair framing the face
            inner = [Hd(cran[2] - 2, 62), Hd(cran[2] - 10, 40), Hd(14, 28), Hd(0, 24), Hd(-14, 28), Hd(-cran[2] + 10, 40), Hd(-cran[2] + 2, 62)]
        if sp["hat"] != "rebozo" or hs != "grey_braid":
            pen.poly(top + inner, fill=hair, outline=INK, w=w_ * 0.7)
        if hs != "short":
            pen.line([Hd(0, 10), Hd(0, 24)], shade(hair, 0.6), 1.4 * k)
    if hs == "braids":
        for s in (-1, 1):
            pts = [Hd(s * (cran[2] - 2), 70)] + [Hd(s * (cran[2] + 2 + math.sin(i) * 2), 80 + i * 12) for i in range(5)]
            for p in pts[1:]:
                pen.ellipse(p[0], p[1], 6 * k, 7 * k, fill=hair, outline=INK, w=w_ * 0.6)
            q = Hd(s * (cran[2] + 2), 142); pen.ellipse(q[0], q[1], 7 * k, 4 * k, fill=tint(ROSA), outline=INK, w=w_ * 0.5)
    if hs == "bald_fringe":
        for s in (-1, 1):
            pen.poly([Hd(s * (cran[2] + 1), 64), Hd(s * (cran[2]), 44), Hd(s * (cran[2] - 8), 38), Hd(s * (cran[2] - 4), 56)], fill=hair, outline=INK, w=w_ * 0.5)
        q = Hd(-12, 22); pen.ellipse(q[0], q[1], 9 * k, 4 * k, fill=(255, 255, 255, 70), outline=None, w=0)
    if sp["hat"] == "rebozo":
        sh = tint(sp["shawl"])
        pen.poly([Hd(-44, 46), Hd(-38, 14), Hd(0, 2), Hd(38, 14), Hd(44, 46), Hd(30, 22), Hd(0, 16), Hd(-30, 22)], fill=sh, outline=INK, w=w_ * 0.8)
        pen.line([Hd(-30, 24), Hd(0, 18), Hd(30, 24)], shade(sh, 1.2), 1.4 * k)
    if sp.get("wrinkles"):
        for yy in (36, 40):
            pen.line([Hd(-12 + f, yy), Hd(12 + f, yy)], shade(skin, 0.78), 1.2 * k)
        for s in (-1, 1):
            pen.line([Hd(f + s * 14, 80), Hd(f + s * 18, 90)], shade(skin, 0.78), 1.2 * k)
    # cheeks
    blush = P["blush"] + P["cold"] * 0.8
    for s in (-1, 1):
        q = Hd(s * 23 + f, 80); pen.ellipse(q[0], q[1], 7 * k, 4.5 * k, fill=(214, 110, 96, int(60 + 90 * min(1, blush - 0.5))), outline=None, w=0)
    if P["cold"] > 0:  # red ears + nose tip
        for s in (-1, 1):
            E(s * (cran[2] + 2) + f * 0.3, 66, 5, 7, fill=(210, 110, 96, int(160 * P["cold"])), outline=None, w=0)
    # eyes
    ey = 60
    for s in (-1, 1):
        ex = s * 14 + f
        if P["eyes"] == "closed":
            pen.line([Hd(ex - 7, ey + 1), Hd(ex, ey + 4), Hd(ex + 7, ey + 1)], INK, 2.4 * k)
        elif P["eyes"] == "happy":
            pen.line([Hd(ex - 7, ey + 3), Hd(ex, ey - 2), Hd(ex + 7, ey + 3)], INK, 2.6 * k)
        else:
            wide = P["eyes"] == "wide"
            E(ex, ey, 7.5, 12 if wide else 10, fill=(250, 246, 236), outline=INK, w=w_ * 0.55)
            g = P["gaze"]
            E(ex + g[0] * 3 + t * 2, ey + 1 + g[1] * 3, 3.6, 4.4, fill=INK, outline=None, w=0)
            if sp.get("lashes"):
                pen.line([Hd(ex + s * 6, ey - 8), Hd(ex + s * 10, ey - 11)], INK, 1.6 * k)
            if P["eyes"] == "half":
                pen.poly([Hd(ex - 8, ey - 1), Hd(ex - 8, ey - 12), Hd(ex + 8, ey - 12), Hd(ex + 8, ey - 1)], fill=skin, outline=None)
                pen.line([Hd(ex - 8, ey - 1), Hd(ex + 8, ey - 1)], INK, 2 * k)
    # brows
    br = P["brows"]; bs = P["brow_shape"]
    for s in (-1, 1):
        ex = s * 14 + f; inner = 0; outer = 0
        if bs == "concerned": inner = 4
        elif bs == "angry": inner = -4
        lift = br * 5
        y0 = ey - 14 - lift
        pen.line([Hd(ex - s * 8, y0 - inner), Hd(ex + s * 1, y0 - 3 - inner / 2), Hd(ex + s * 9, y0 + 1 - outer)], tint(sp["brows"]), 3.6 * k)
    # nose
    E(f * 1.3, 74, 8, 7, fill=shade(skin, 0.95), outline=INK, w=w_ * 0.6)
    if P["cold"] > 0:
        E(f * 1.3, 75, 6, 5, fill=(214, 100, 90, int(150 * P["cold"])), outline=None, w=0)
    # mouth + facial hair
    _mouth(pen, Hd, f, P, k)
    if sp["facial"] in ("mustache", "white_mustache"):
        col = tint(sp["hair"]) if sp["facial"] == "mustache" else tint((214, 210, 204))
        pen.poly(smooth([Hd(f - 16, 86), Hd(f - 6, 80), Hd(f, 82), Hd(f + 6, 80), Hd(f + 16, 86), Hd(f + 10, 88), Hd(f, 85), Hd(f - 10, 88)], 3), fill=col, outline=INK, w=1.3 * k)
    # hats
    if sp["hat"] == "sombrero":
        hc = tint((214, 190, 130))
        c = Hd(0, 20)
        pen.ellipse(c[0], c[1] + 6 * k, 66 * k, 13 * k, fill=hc, outline=INK, w=w_ * 0.8)
        pen.poly([Hd(-30, 22), Hd(-26, -8), Hd(-10, -20), Hd(10, -20), Hd(26, -8), Hd(30, 22)], fill=hc, outline=INK, w=w_ * 0.8)
        pen.poly([Hd(-29, 12), Hd(29, 12), Hd(30, 22), Hd(-30, 22)], fill=tint((120, 72, 52)), outline=INK, w=w_ * 0.6)
        for i in range(-2, 3):
            pen.line([Hd(i * 22 - 8, 30), Hd(i * 22 + 8, 30)], shade(hc, 0.8), 1.2 * k)


def _mouth(pen, Hd, f, P, k):
    m = P["mouth"]; cy = 94; cx = f; dark = (90, 36, 36)
    def E(rx, ry, fill, oy=0):
        c = Hd(cx, cy + oy); pen.ellipse(c[0], c[1], rx * k, ry * k, fill=fill, outline=INK, w=1.6 * k)
    if m == "X":
        s = P["smile"]; pen.line([Hd(cx - 9, cy - s * 4), Hd(cx, cy + s * 3), Hd(cx + 9, cy - s * 4)], INK, 2.4 * k)
    elif m == "sing":
        E(7, 8, dark, 1)
    elif m == "sing2":
        E(10, 6, dark, 0)
    elif m == "O":
        E(6, 8, dark, 2)
    elif m == "grin":
        E(11, 6, (250, 246, 236)); pen.line([Hd(cx - 10, cy), Hd(cx + 10, cy)], INK, 1.1 * k)
    elif m == "laugh":
        E(12, 9, dark, 2); E(6, 3, (196, 100, 100), 7)
    elif m == "sad":
        pen.line([Hd(cx - 8, cy + 3), Hd(cx, cy - 1), Hd(cx + 8, cy + 3)], INK, 2.4 * k)
    elif m == "talk":
        E(8, 4 + 3 * abs(math.sin(P.get("t", 0) * 14)), dark, 1)
    elif m == "brr":
        pen.line([Hd(cx - 9, cy), Hd(cx - 4, cy - 2), Hd(cx, cy + 1), Hd(cx + 4, cy - 2), Hd(cx + 9, cy)], INK, 2.2 * k)


# ---------------------------------------------------------------- props
def candle(pen, x, y, s=1.0, t=0.0, seed=0, lit=True, glow=True):
    """small velita with a paper collar; (x, y) = bottom of the candle"""
    pen.ellipse(x, y + 2 * s, 20 * s, 6 * s, fill=(150, 92, 56), outline=INK, w=1.6 * s)
    pen.ellipse(x, y, 16 * s, 4 * s, fill=(176, 112, 70), outline=None, w=0)
    pen.poly([(x - 6 * s, y), (x + 6 * s, y), (x + 6 * s, y - 30 * s), (x - 6 * s, y - 30 * s)], fill=(250, 240, 200), outline=INK, w=1.8 * s)
    pen.ellipse(x, y - 30 * s, 6 * s, 2 * s, fill=(255, 246, 214), outline=INK, w=1.0 * s)
    if lit:
        fl = 1 + 0.18 * math.sin(t * 17 + seed * 2.3) + 0.1 * math.sin(t * 29 + seed)
        sway = math.sin(t * 6 + seed) * 2 * s
        if glow:
            pen.ellipse(x, y - 44 * s, 46 * s * fl, 46 * s * fl, fill=WARM + (40,), outline=None, w=0)
            pen.ellipse(x, y - 44 * s, 24 * s * fl, 24 * s * fl, fill=WARM + (60,), outline=None, w=0)
        pen.poly([(x + sway, y - (52 + 6 * fl) * s), (x + 6 * s, y - 40 * s), (x, y - 34 * s), (x - 6 * s, y - 40 * s)], fill=(255, 210, 110), outline=(150, 90, 40), w=1.2 * s)
        pen.ellipse(x, y - 40 * s, 2.5 * s, 4 * s, fill=(255, 250, 220), outline=None, w=0)


def steam(pen, x, y, t, n=5, h=260, w=40, alpha=150, seed=0):
    rnd = random.Random(seed)
    for i in range(n):
        ph = (t * 0.45 + i / n + rnd.random() * 0.1) % 1.0
        yy = y - ph * h; xx = x + math.sin(ph * 6 + i + t) * w * ph + rnd.uniform(-w, w) * 0.4
        r = 18 + 40 * ph
        a = int(alpha * math.sin(ph * math.pi))
        pen.ellipse(xx, yy, r, r * 0.8, fill=(250, 248, 240, a), outline=None, w=0)


def breath(pen, x, y, t, period=1.6, dir_=1, s=1.0):
    ph = (t % period) / period
    if ph < 0.55:
        u = ph / 0.55
        for j in range(3):
            pen.ellipse(x + dir_ * (10 + 40 * u + j * 10) * s, y - (6 * u + j * 3) * s, (8 + 14 * u) * s, (6 + 9 * u) * s,
                        fill=(250, 250, 250, int(150 * (1 - u))), outline=None, w=0)


def papel_picado(pen, a, b, t, n=11, size=58, sag=40, seed=0, light=None, alpha=255):
    """string of cut-paper flags from a to b with flutter"""
    rnd = random.Random(seed)
    pts = [(lerp(a[0], b[0], i / 40), lerp(a[1], b[1], i / 40) + math.sin(i / 40 * math.pi) * sag) for i in range(41)]
    pen.line(pts, (80, 70, 60, alpha), 2)
    for i in range(n):
        u = (i + 0.5) / n; p, _ = path_point(pts, u)
        col = PICADO[(i + seed) % len(PICADO)]
        if light: col = mix(col, light[0], light[1])
        sw = math.sin(t * 2.4 + i * 1.3 + seed) * 8
        wd = size * 0.9; hh = size * 1.1
        poly = [(p[0] - wd / 2, p[1]), (p[0] + wd / 2, p[1]), (p[0] + wd / 2 + sw, p[1] + hh), (p[0] - wd / 2 + sw, p[1] + hh)]
        # scalloped bottom
        bot = [(p[0] + wd / 2 + sw - j * wd / 6, p[1] + hh + (6 if j % 2 else 0)) for j in range(7)]
        pen.poly(poly[:3] + bot[1:-1] + poly[3:], fill=col + (alpha,), outline=None)
        # cut-out holes
        c = (p[0] + sw / 2, p[1] + hh * 0.5)
        pen.ellipse(c[0], c[1], wd * 0.14, wd * 0.14, fill=(240, 232, 214, int(alpha * 0.55)), outline=None, w=0)
        for k2 in range(4):
            ang = k2 * math.pi / 2 + 0.78
            pen.ellipse(c[0] + math.cos(ang) * wd * 0.26, c[1] + math.sin(ang) * wd * 0.26, wd * 0.06, wd * 0.06, fill=(240, 232, 214, int(alpha * 0.55)), outline=None, w=0)


def farol(pen, x, y, s=1.0, t=0.0, col=ROSA, lit=False):
    sw = math.sin(t * 1.8 + x) * 3
    pen.line([(x, y - 40 * s), (x + sw, y)], INK, 2)
    x += sw
    if lit:
        pen.ellipse(x, y + 30 * s, 70 * s, 70 * s, fill=WARM + (40,), outline=None, w=0)
    pen.ellipse(x, y + 30 * s, 26 * s, 32 * s, fill=col if not lit else mix(col, WARM, 0.4), outline=INK, w=2.5)
    for dx in (-12, 0, 12):
        pen.line([(x + dx * s, y + 2 * s), (x + dx * 1.1 * s, y + 58 * s)], shade(col, 0.7), 1.5)
    pen.poly([(x - 14 * s, y), (x + 14 * s, y), (x + 10 * s, y + 6 * s), (x - 10 * s, y + 6 * s)], fill=(60, 50, 40), outline=None)


def star_7(pen, x, y, r, col=AMAR, rot_deg=0, outline=INK, w=3, body=True):
    """seven-point piñata star; body = clay pot centre"""
    pts = []
    for i in range(14):
        a = math.radians(rot_deg + i * 360 / 14 - 90); rr = r if i % 2 == 0 else r * 0.42
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    for i in range(0, 14, 2):  # cones
        a = math.radians(rot_deg + i * 360 / 14 - 90)
        tip = (x + math.cos(a) * r, y + math.sin(a) * r)
        l = (x + math.cos(a - 0.3) * r * 0.36, y + math.sin(a - 0.3) * r * 0.36); rr2 = (x + math.cos(a + 0.3) * r * 0.36, y + math.sin(a + 0.3) * r * 0.36)
        c = PICADO[(i // 2) % len(PICADO)]
        pen.poly([tip, l, rr2], fill=c, outline=outline, w=w)
        # tassel
        pen.line([tip, (tip[0] + math.cos(a) * 18, tip[1] + math.sin(a) * 18 + 10)], c, 4)
    if body:
        pen.ellipse(x, y, r * 0.38, r * 0.36, fill=CLAY, outline=outline, w=w)
        for j in range(3):
            pen.line([(x - r * 0.3, y - r * 0.12 + j * r * 0.12), (x + r * 0.3, y - r * 0.12 + j * r * 0.12)], col, 3)


def jarrito(pen, x, y, s=1.0, steam_t=None):
    pen.poly([(x - 22 * s, y - 50 * s), (x + 22 * s, y - 50 * s), (x + 26 * s, y - 30 * s), (x + 18 * s, y), (x - 18 * s, y), (x - 26 * s, y - 30 * s)], fill=CLAY, outline=INK, w=3)
    pen.line([(x - 20 * s, y - 40 * s), (x + 20 * s, y - 40 * s)], (238, 220, 180), 3 * s)
    pen.ellipse(x + 30 * s, y - 28 * s, 10 * s, 13 * s, fill=None, outline=INK, w=4 * s)
    pen.ellipse(x, y - 50 * s, 22 * s, 6 * s, fill=(150, 80, 50), outline=INK, w=2)
    if steam_t is not None:
        steam(pen, x, y - 60 * s, steam_t, 3, 90 * s, 12 * s, 110, seed=int(x))


def gift_box(pen, x, y, s=1.0, col=ROSA):
    pen.poly([(x - 70 * s, y - 110 * s), (x + 70 * s, y - 110 * s), (x + 70 * s, y), (x - 70 * s, y)], fill=col, outline=INK, w=4)
    pen.poly([(x - 80 * s, y - 140 * s), (x + 80 * s, y - 140 * s), (x + 80 * s, y - 110 * s), (x - 80 * s, y - 110 * s)], fill=shade(col, 0.9), outline=INK, w=4)
    pen.poly([(x - 12 * s, y - 140 * s), (x + 12 * s, y - 140 * s), (x + 12 * s, y), (x - 12 * s, y)], fill=AMAR, outline=INK, w=3)
    for sgn in (-1, 1):
        pen.ellipse(x + sgn * 26 * s, y - 156 * s, 28 * s, 16 * s, fill=AMAR, outline=INK, w=3)
    # price tag
    pen.line([(x + 60 * s, y - 120 * s), (x + 110 * s, y - 80 * s)], INK, 2)
    pen.poly([(x + 100 * s, y - 92 * s), (x + 160 * s, y - 92 * s), (x + 160 * s, y - 52 * s), (x + 100 * s, y - 52 * s), (x + 88 * s, y - 72 * s)], fill=(244, 236, 216), outline=INK, w=3)
    label(pen, (x + 128 * s, y - 72 * s), "$$$", int(24 * s), 255, "georgiab.ttf", (40, 110, 60), 0)


def store_front(pen, x, y, s=1.0):
    """generic modern department store (anachronism to be crossed out)"""
    pen.poly([(x - 220 * s, y - 300 * s), (x + 220 * s, y - 300 * s), (x + 220 * s, y), (x - 220 * s, y)], fill=(190, 198, 206), outline=INK, w=4)
    pen.poly([(x - 240 * s, y - 330 * s), (x + 240 * s, y - 330 * s), (x + 240 * s, y - 290 * s), (x - 240 * s, y - 290 * s)], fill=AZUL, outline=INK, w=4)
    label(pen, (x, y - 310 * s), "CENTRO COMERCIAL", int(28 * s), 255, "georgiab.ttf", (240, 236, 226), 0)
    for i in range(3):
        xx = x - 150 * s + i * 150 * s
        pen.poly([(xx - 60 * s, y - 250 * s), (xx + 60 * s, y - 250 * s), (xx + 60 * s, y - 110 * s), (xx - 60 * s, y - 110 * s)], fill=(214, 232, 240), outline=INK, w=3)
        pen.line([(xx - 40 * s, y - 230 * s), (xx - 10 * s, y - 200 * s)], (255, 255, 255, 180), 3)
    pen.poly([(x - 50 * s, y - 100 * s), (x + 50 * s, y - 100 * s), (x + 50 * s, y), (x - 50 * s, y)], fill=(160, 180, 196), outline=INK, w=3)
    pen.line([(x, y - 100 * s), (x, y)], INK, 2)


def bell(pen, x, y, s=1.0, ang=0.0, col=AMAR):
    def T(px, py): return rot((x + px * s, y + py * s), (x, y - 70 * s), ang)
    pts = [T(-60, 40), T(-52, 0), T(-40, -50), T(0, -72), T(40, -50), T(52, 0), T(60, 40)]
    pen.poly(smooth(pts, 6) + [T(60, 40), T(-60, 40)], fill=col, outline=INK, w=5 * s)
    pen.poly([T(-66, 30), T(66, 30), T(66, 46), T(-66, 46)], fill=shade(col, 0.85), outline=INK, w=4 * s)
    c = T(0, 56); pen.ellipse(c[0], c[1], 14 * s, 14 * s, fill=shade(col, 0.7), outline=INK, w=4 * s)
    c = T(0, -80); pen.ellipse(c[0], c[1], 10 * s, 10 * s, fill=col, outline=INK, w=4 * s)
    hl = [T(-30, -30), T(-36, 10)]; pen.line(hl, (255, 250, 220, 160), 6 * s)


def sub_button(pen, x, y, s=1.0, pressed=False, text="SUSCRÍBETE"):
    col = (196, 52, 46) if not pressed else (120, 116, 110)
    off = 6 if pressed else 0
    if not pressed:
        pen.d.rounded_rectangle([(x - 260 * s + 8) * SS, (y - 60 * s + 12) * SS, (x + 260 * s + 8) * SS, (y + 60 * s + 12) * SS], radius=int(30 * s * SS), fill=(40, 30, 26, 90))
    pen.d.rounded_rectangle([(x - 260 * s) * SS, (y - 60 * s + off) * SS, (x + 260 * s) * SS, (y + 60 * s + off) * SS], radius=int(30 * s * SS),
                            fill=col + (255,), outline=INK + (255,), width=int(5 * SS))
    label(pen, (x, y + off), text if not pressed else "SUSCRITO", int(52 * s), 255, "georgiab.ttf", (250, 244, 232), 0)


# ---------------------------------------------------------------- places
VP = (960, 455); FOC = 760

def P3(X, Y, z, vp=VP, f=FOC, camh=1.6):
    return (vp[0] + X * f / z, vp[1] + (camh - Y) * f / z)


def vecindad(pen, t, mode="day", decor=False, vp=VP, rng_seed=1, people=()):
    """one-point perspective vecindad patio. mode: day|dusk|night. Returns helper to place actors."""
    night = mode == "night"; dusk = mode == "dusk"
    def C(c):
        if night: return mix(shade(c, 0.9), NIGHT, 0.58)
        if dusk: return mix(c, (200, 140, 110), 0.22)
        return c
    P = lambda X, Y, z: P3(X, Y, z, vp)
    HW = 3.2
    Z0, Z1 = 1.0, 46.0
    # sky
    sky_top = (36, 44, 74) if night else ((226, 170, 120) if dusk else (196, 212, 220))
    sky_bot = (70, 74, 110) if night else ((240, 200, 150) if dusk else (226, 230, 222))
    pen.poly([(0, 0), (W, 0), (W, H), (0, H)], fill=sky_bot, outline=None)
    for i in range(12):
        y0 = i * 60; pen.poly([(0, y0), (W, y0), (W, y0 + 62), (0, y0 + 62)], fill=mix(sky_top, sky_bot, i / 11), outline=None)
    if night:
        rnd = random.Random(5)
        for i in range(40):
            sx, sy = rnd.uniform(500, 1420), rnd.uniform(10, 300); tw = 0.5 + 0.5 * math.sin(t * 3 + i)
            pen.ellipse(sx, sy, 2 + tw, 2 + tw, fill=(250, 240, 200, int(120 + 120 * tw)), outline=None, w=0)
    # far end facade with zaguán arch
    a, b = P(-HW, 0, Z1), P(HW, 7.2, Z1)
    pen.poly([(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])], fill=C(PLASTER2), outline=INK, w=3)
    ar = [P(-1.2, 0, Z1), P(-1.2, 2.4, Z1), P(0, 3.1, Z1), P(1.2, 2.4, Z1), P(1.2, 0, Z1)]
    pen.poly(smooth(ar, 6), fill=C((70, 56, 48)) if not night else (40, 36, 40), outline=INK, w=3)
    # walls (left/right) floor-to-roof, two storeys with corridor rail
    for side in (-1, 1):
        X = HW * side
        wall = [P(X, 0, Z0), P(X, 0, Z1), P(X, 7.2, Z1), P(X, 7.2, Z0)]
        pen.poly(wall, fill=C(PLASTER if side < 0 else mix(PLASTER, PLASTER2, 0.5)), outline=INK, w=3)
        # plinth band
        pen.poly([P(X, 0, Z0), P(X, 0, Z1), P(X, 0.6, Z1), P(X, 0.6, Z0)], fill=C((168, 130, 100)), outline=INK, w=2)
        # upper floor slab + rail
        pen.poly([P(X, 3.3, Z0), P(X, 3.3, Z1), P(X - side * 1.0, 3.3, Z1), P(X - side * 1.0, 3.3, Z0)], fill=C((150, 120, 96)), outline=INK, w=2.5)
        pen.line([P(X - side * 1.0, 4.2, Z0), P(X - side * 1.0, 4.2, Z1)], C(INK), 3)
        z = Z1 - 1
        while z > Z0 + 0.5:
            pen.line([P(X - side * 1.0, 3.3, z), P(X - side * 1.0, 4.2, z)], C(INK), 1.8)
            z -= 1.0
        # doors and windows, far -> near
        z = Z1 - 3.5; i = 0
        while z > Z0 + 1:
            d0, d1 = z, z - 1.3
            door = [P(X, 0.05, d0), P(X, 2.3, d0), P(X, 2.3, d1), P(X, 0.05, d1)]
            dc = [(118, 78, 52), (90, 104, 92), (124, 92, 70), (88, 92, 118)][(i + (side > 0)) % 4]
            lit = night and (i % 3 != 1)
            pen.poly(door, fill=C(dc) if not lit else mix((255, 190, 110), C(dc), 0.35), outline=INK, w=2.5)
            if lit:
                c = P(X, 1.2, (d0 + d1) / 2); pen.ellipse(c[0], c[1], 1.1 * FOC / z, 1.3 * FOC / z, fill=WARM + (45,), outline=None, w=0)
            win = [P(X, 1.0, z - 1.8), P(X, 2.1, z - 1.8), P(X, 2.1, z - 2.6), P(X, 1.0, z - 2.6)]
            pen.poly(win, fill=C((70, 80, 96)) if not night else (230, 170, 100), outline=INK, w=2)
            # upper windows
            uw = [P(X, 4.6, z - 0.2), P(X, 6.2, z - 0.2), P(X, 6.2, z - 1.1), P(X, 4.6, z - 1.1)]
            pen.poly(uw, fill=C((80, 90, 104)) if not (night and i % 2) else (230, 170, 100), outline=INK, w=2)
            if decor and i % 2 == 0:  # paper star on a door
                c = P(X, 2.7, (d0 + d1) / 2); r = 0.35 * FOC / z
                star_7(pen, c[0], c[1], r, rot_deg=0, w=1.5, body=False)
            # potted plant
            if i % 2 == 1:
                c = P(X - side * 0.5, 0, z - 2.2); r = 0.35 * FOC / z
                pen.poly([(c[0] - r * 0.6, c[1]), (c[0] + r * 0.6, c[1]), (c[0] + r * 0.8, c[1] - r * 1.1), (c[0] - r * 0.8, c[1] - r * 1.1)], fill=C(CLAY), outline=INK, w=2)
                for j in range(5):
                    ang = -math.pi / 2 + (j - 2) * 0.45
                    pen.line([(c[0], c[1] - r), (c[0] + math.cos(ang) * r * 1.8, c[1] - r + math.sin(ang) * r * 1.8)], C(VERDE), max(2, r * 0.25))
            z -= 4.2; i += 1
        # water tank on roof
        c = P(X - side * 0.2, 7.2, 20)
    # floor
    fl = [P(-HW, 0, Z0), P(HW, 0, Z0), P(HW, 0, Z1), P(-HW, 0, Z1)]
    pen.poly(fl, fill=C((176, 160, 136)), outline=None)
    for zz in [3, 4, 5.5, 7.5, 10, 13.5, 18, 24, 32, 42]:
        pen.line([P(-HW, 0, zz), P(HW, 0, zz)], C((150, 132, 110)), 1.5)
    for xx in (-2, -1, 0, 1, 2):
        pen.line([P(xx, 0, Z0), P(xx, 0, Z1)], C((150, 132, 110)), 1.2)
    # roof tinacos (water tanks)
    for side in (-1, 1):
        for zz in (14, 30):
            c = P(side * (HW - 0.8), 7.2, zz); r = 0.6 * FOC / zz
            pen.poly([(c[0] - r, c[1]), (c[0] + r, c[1]), (c[0] + r, c[1] - r * 1.6), (c[0] - r, c[1] - r * 1.6)], fill=C((120, 120, 116)), outline=INK, w=2)
            pen.ellipse(c[0], c[1] - r * 1.6, r, r * 0.3, fill=C((140, 140, 136)), outline=INK, w=2)
    # lavaderos (central row of stone washing basins)
    for zz in (30, 22, 15, 10):
        x0, x1 = -0.7, 0.7; zf, zb = zz - 1.4, zz
        front = [P(x0, 0, zf), P(x1, 0, zf), P(x1, 0.9, zf), P(x0, 0.9, zf)]
        topf = [P(x0, 0.9, zf), P(x1, 0.9, zf), P(x1, 0.9, zb), P(x0, 0.9, zb)]
        pen.poly(topf, fill=C((196, 190, 178)), outline=INK, w=2.5)
        basin = [P(x0 + 0.2, 0.9, zf + 0.25), P(x1 - 0.2, 0.9, zf + 0.25), P(x1 - 0.2, 0.9, zb - 0.25), P(x0 + 0.2, 0.9, zb - 0.25)]
        pen.poly(basin, fill=C((120, 140, 150)) if not night else (60, 70, 96), outline=INK, w=2)
        pen.poly(front, fill=C((172, 164, 150)), outline=INK, w=2.5)
        for j in range(1, 4):
            pen.line([P(x0, 0.9 * j / 4, zf), P(x1, 0.9 * j / 4, zf)], C((140, 132, 120)), 1)
        # washboard ridges
        pen.line([P(x0 + 0.1, 0.92, zf + 0.1), P(x1 - 0.1, 0.92, zf + 0.1)], C((150, 144, 132)), 2)
    # clotheslines
    if mode != "night":
        for zz, seed in ((26, 2), (12, 3)):
            a, b = P(-HW, 2.9, zz), P(HW, 2.9, zz)
            sag = 0.5 * FOC / zz
            pts = [(lerp(a[0], b[0], u / 30), lerp(a[1], b[1], u / 30) + math.sin(u / 30 * math.pi) * sag) for u in range(31)]
            pen.line(pts, C(INK), 1.5)
            rnd = random.Random(seed)
            for j in range(6):
                u = 0.12 + j * 0.14; p, _ = path_point(pts, u)
                wd = rnd.uniform(0.5, 0.9) * FOC / zz; hh = rnd.uniform(0.6, 1.1) * FOC / zz
                sw = math.sin(t * 1.7 + j + seed) * wd * 0.12
                col = C([(236, 232, 220), (150, 170, 196), (196, 140, 130), (220, 206, 150), (160, 176, 140)][rnd.randrange(5)])
                pen.poly([(p[0] - wd / 2, p[1]), (p[0] + wd / 2, p[1]), (p[0] + wd / 2 + sw, p[1] + hh), (p[0] - wd / 2 + sw, p[1] + hh)], fill=col, outline=INK, w=1.8)
                pen.line([(p[0] - wd / 3, p[1] - 3), (p[0] - wd / 3, p[1] + 6)], INK, 2); pen.line([(p[0] + wd / 3, p[1] - 3), (p[0] + wd / 3, p[1] + 6)], INK, 2)
    # papel picado strings + faroles
    if decor:
        for zz, seed in ((34, 1), (20, 4), (8.5, 2)):
            a, b = P(-HW, 5.0, zz), P(HW, 5.0, zz)
            papel_picado(pen, a, b, t, n=int(9 + 40 / zz), size=1.5 * FOC / zz, sag=0.6 * FOC / zz, seed=seed,
                         light=((40, 40, 70), 0.45) if night else None)
        for zz, xx in ((24, -1.8), (16, 1.8)):
            c = P(xx, 4.4, zz); farol(pen, c[0], c[1], 0.9 * 40 / zz, t, ROSA if xx < 0 else AZUL, lit=night)
    def place(X, z, h_m=1.6):
        g = P(X, 0, z); return g[0], g[1], h_m * FOC / z
    return place


def skyline(pen, t, mode="dusk"):
    """Mexico City rooftops at dusk: tinacos, church dome and tower, the two volcanoes."""
    top, bot = (90, 96, 140), (236, 176, 120)
    pen.poly([(0, 0), (W, 0), (W, H), (0, H)], fill=(150, 126, 124), outline=None)
    for i in range(18):
        y0 = i * 40; pen.poly([(0, y0), (W, y0), (W, y0 + 42), (0, y0 + 42)], fill=mix(top, bot, i / 17), outline=None)
    # sun glow
    pen.ellipse(1500, 640, 260, 140, fill=(255, 214, 150, 70), outline=None, w=0)
    # volcanoes
    popo = [(980, 700), (1280, 430), (1330, 410), (1380, 432), (1700, 700)]
    pen.poly(popo, fill=(146, 134, 160), outline=(90, 80, 104), w=3)
    pen.poly([(1230, 476), (1280, 430), (1330, 410), (1380, 432), (1430, 480), (1395, 470), (1360, 492), (1320, 470), (1290, 490), (1260, 470)], fill=(238, 234, 240), outline=None)
    izta = [(1560, 700), (1660, 560), (1720, 540), (1790, 548), (1850, 530), (1920, 560), (1920, 700)]
    pen.poly(izta, fill=(160, 146, 170), outline=(90, 80, 104), w=3)
    pen.poly([(1650, 566), (1720, 540), (1790, 548), (1850, 530), (1900, 552), (1840, 556), (1780, 564), (1720, 560)], fill=(238, 234, 240), outline=None)
    # far city haze rows
    rnd = random.Random(7)
    for row, (y, col) in enumerate(((700, (170, 150, 150)), (760, (150, 126, 124)))):
        x = 0
        while x < W:
            w = rnd.uniform(40, 120); h = rnd.uniform(20, 70)
            pen.poly([(x, y), (x + w, y), (x + w, y - h), (x, y - h)], fill=col, outline=None)
            x += w
    # church: dome + tower
    cx = 560
    pen.poly([(cx - 150, 760), (cx + 150, 760), (cx + 150, 560), (cx - 150, 560)], fill=(196, 160, 132), outline=INK, w=4)
    pen.poly(smooth([(cx - 110, 560), (cx - 100, 480), (cx - 50, 430), (cx, 418), (cx + 50, 430), (cx + 100, 480), (cx + 110, 560)], 8), fill=(214, 186, 120), outline=INK, w=4)
    for k2 in range(-3, 4):
        pen.line([(cx + k2 * 28, 560), (cx + k2 * 12, 424)], (170, 140, 90), 2)
    pen.poly([(cx - 16, 418), (cx + 16, 418), (cx + 12, 380), (cx - 12, 380)], fill=(214, 186, 120), outline=INK, w=3)
    pen.line([(cx, 380), (cx, 340)], INK, 4); pen.line([(cx - 12, 356), (cx + 12, 356)], INK, 4)
    tx = cx + 210
    pen.poly([(tx - 50, 760), (tx + 50, 760), (tx + 50, 430), (tx - 50, 430)], fill=(190, 152, 124), outline=INK, w=4)
    pen.poly([(tx - 40, 430), (tx + 40, 430), (tx + 40, 340), (tx - 40, 340)], fill=(200, 164, 132), outline=INK, w=4)
    pen.poly(smooth([(tx - 22, 340), (tx - 18, 300), (tx, 286), (tx + 18, 300), (tx + 22, 340)], 5), fill=(214, 186, 120), outline=INK, w=3)
    pen.poly(smooth([(tx - 18, 410), (tx - 18, 370), (tx, 356), (tx + 18, 370), (tx + 18, 410)], 5), fill=(60, 50, 50), outline=INK, w=3)
    pen.line([(tx, 286), (tx, 260)], INK, 3); pen.line([(tx - 8, 272), (tx + 8, 272)], INK, 3)
    # near roofs with tinacos, laundry and chimney smoke
    roofs = [(-20, 800, 420), (380, 850, 360), (720, 820, 380), (1080, 870, 420), (1480, 830, 460)]
    for i, (x0, y0, w) in enumerate(roofs):
        col = [(184, 140, 112), (170, 130, 110), (190, 150, 120), (176, 136, 116), (186, 146, 118)][i]
        pen.poly([(x0, y0), (x0 + w, y0), (x0 + w, H), (x0, H)], fill=col, outline=INK, w=4)
        pen.poly([(x0 - 6, y0 - 14), (x0 + w + 6, y0 - 14), (x0 + w + 6, y0), (x0 - 6, y0)], fill=shade(col, 0.85), outline=INK, w=3)
        for j in range(int(w // 120)):
            wx = x0 + 40 + j * 120
            lit = (i + j) % 3 == 0
            pen.poly([(wx, y0 + 60), (wx + 50, y0 + 60), (wx + 50, y0 + 140), (wx, y0 + 140)], fill=(240, 190, 110) if lit else (80, 76, 90), outline=INK, w=3)
        tk = x0 + w * 0.7
        pen.poly([(tk - 36, y0 - 14), (tk + 36, y0 - 14), (tk + 36, y0 - 90), (tk - 36, y0 - 90)], fill=(130, 130, 130), outline=INK, w=3)
        pen.ellipse(tk, y0 - 90, 36, 10, fill=(150, 150, 150), outline=INK, w=3)
        if i in (1, 3):
            steam(pen, x0 + 60, y0 - 40, t + i, 4, 160, 20, 90, seed=i)
            pen.poly([(x0 + 48, y0 - 14), (x0 + 72, y0 - 14), (x0 + 72, y0 - 44), (x0 + 48, y0 - 44)], fill=(120, 96, 86), outline=INK, w=2)
    # laundry line on a roof
    a, b = (420, 800), (700, 790)
    pts = [(lerp(a[0], b[0], u / 20), lerp(a[1], b[1], u / 20) + math.sin(u / 20 * math.pi) * 18) for u in range(21)]
    pen.line(pts, INK, 1.5)
    for j, col in enumerate([(236, 232, 220), (196, 140, 130), (150, 170, 196)]):
        p, _ = path_point(pts, 0.25 + j * 0.25); sw = math.sin(t * 2 + j) * 3
        pen.poly([(p[0] - 22, p[1]), (p[0] + 22, p[1]), (p[0] + 22 + sw, p[1] + 40), (p[0] - 22 + sw, p[1] + 40)], fill=col, outline=INK, w=2)
    # birds
    for j in range(4):
        bx = (300 + j * 140 + t * 60) % 2100 - 100; by = 220 + j * 30 + math.sin(t * 2 + j) * 8
        wv = math.sin(t * 10 + j) * 8
        pen.line([(bx - 14, by - wv), (bx, by), (bx + 14, by - wv)], (60, 56, 70), 3)


def anafre_ponche(pen, x, y, t, s=1.0):
    """clay brazier with glowing coals and a clay olla of ponche (centre bottom at x, y)"""
    # anafre body
    pen.poly([(x - 230 * s, y - 200 * s), (x + 230 * s, y - 200 * s), (x + 190 * s, y), (x - 190 * s, y)], fill=CLAY_D, outline=INK, w=5)
    pen.poly([(x - 120 * s, y - 120 * s), (x + 120 * s, y - 120 * s), (x + 100 * s, y - 40 * s), (x - 100 * s, y - 40 * s)], fill=(60, 30, 20), outline=INK, w=4)
    for i in range(7):  # coals
        cx = x - 90 * s + i * 30 * s; gl = 0.5 + 0.5 * math.sin(t * 4 + i * 1.7)
        pen.ellipse(cx, y - 70 * s + (i % 2) * 14 * s, 18 * s, 13 * s, fill=mix((120, 40, 20), (255, 150, 60), gl), outline=INK, w=2)
    pen.ellipse(x, y - 80 * s, 200 * s, 90 * s, fill=(255, 140, 60, 40), outline=None, w=0)
    # olla
    o = [(x - 240 * s, y - 196 * s), (x - 290 * s, y - 380 * s), (x - 250 * s, y - 520 * s), (x - 190 * s, y - 590 * s), (x + 190 * s, y - 590 * s),
         (x + 250 * s, y - 520 * s), (x + 290 * s, y - 380 * s), (x + 240 * s, y - 196 * s)]
    pen.poly(smooth(o, 6), fill=CLAY, outline=INK, w=6)
    pen.poly(smooth([(x + 120 * s, y - 560 * s), (x + 230 * s, y - 500 * s), (x + 266 * s, y - 380 * s), (x + 230 * s, y - 250 * s), (x + 150 * s, y - 240 * s), (x + 200 * s, y - 380 * s)], 5), fill=CLAY_D, outline=None)
    for yy, col in ((-460, (238, 220, 180)), (-440, (60, 110, 90))):
        pen.line([(x - 270 * s, y + yy * s), (x + 270 * s, y + yy * s)], col, 6 * s)
    for i in range(-3, 4):  # painted dots
        pen.ellipse(x + i * 60 * s, y - 400 * s, 8 * s, 8 * s, fill=(238, 220, 180), outline=None, w=0)
    for sgn in (-1, 1):  # handles
        pen.ellipse(x + sgn * 296 * s, y - 500 * s, 30 * s, 44 * s, fill=None, outline=INK, w=14 * s)
        pen.ellipse(x + sgn * 296 * s, y - 500 * s, 30 * s, 44 * s, fill=None, outline=CLAY, w=8 * s)
    # rim + liquid
    pen.ellipse(x, y - 596 * s, 196 * s, 46 * s, fill=CLAY_D, outline=INK, w=5)
    pen.ellipse(x, y - 590 * s, 176 * s, 36 * s, fill=(150, 70, 40), outline=INK, w=3)
    # floating fruit: guavas, tejocotes, cinnamon sticks, cane
    for i, (dx, col, r) in enumerate([(-100, (210, 200, 110), 22), (-40, (226, 140, 60), 15), (30, (210, 200, 110), 22), (90, (226, 140, 60), 15), (-140, (226, 140, 60), 13)]):
        bob = math.sin(t * 2 + i) * 3
        pen.ellipse(x + dx * s, y - 592 * s + bob, r * s, r * 0.7 * s, fill=col, outline=INK, w=2.5)
    pen.line([(x + 40 * s, y - 640 * s), (x + 140 * s, y - 560 * s)], (150, 90, 50), 14 * s); pen.line([(x + 40 * s, y - 640 * s), (x + 140 * s, y - 560 * s)], INK, 2)
    pen.line([(x - 150 * s, y - 680 * s), (x - 60 * s, y - 586 * s)], (196, 180, 110), 18 * s); pen.line([(x - 150 * s, y - 680 * s), (x - 60 * s, y - 586 * s)], INK, 2)
    for j in range(3):
        pen.line([(x - 150 * s + j * 30 * s, y - 680 * s + j * 32 * s), (x - 140 * s + j * 30 * s, y - 690 * s + j * 32 * s)], INK, 2)
    # wooden ladle
    pen.line([(x + 160 * s, y - 600 * s), (x + 330 * s, y - 820 * s)], (150, 100, 60), 16 * s); pen.line([(x + 160 * s, y - 600 * s), (x + 330 * s, y - 820 * s)], INK, 2.5)
    steam(pen, x, y - 640 * s, t, 7, 420 * s, 120 * s, 150, seed=3)


def wall_calendar(pen, x, y, month, year, s=1.0, flip=0.0, nxt=None, circle=None):
    """hanging calendar: picture on top, month grid below. flip 0..1 lifts the sheet to reveal nxt=(month, year)."""
    W_, H_ = 520 * s, 700 * s
    pen.line([(x, y - 30 * s), (x - 60 * s, y + 10 * s)], INK, 3); pen.line([(x, y - 30 * s), (x + 60 * s, y + 10 * s)], INK, 3)
    pen.ellipse(x, y - 34 * s, 8 * s, 8 * s, fill=(90, 90, 90), outline=INK, w=2)
    def sheet(m, yr, lift=0.0):
        top = y + 10 * s; bottom = y + 10 * s + H_ * (1 - lift)
        if bottom - top < 4: return
        sk = lift * 60 * s
        poly = [(x - W_ / 2, top), (x + W_ / 2, top), (x + W_ / 2 + sk, bottom), (x - W_ / 2 + sk, bottom)]
        pen.poly(poly, fill=(244, 238, 222), outline=INK, w=4)
        if lift > 0.02:
            pen.poly([(x - W_ / 2 + sk, bottom), (x + W_ / 2 + sk, bottom), (x + W_ / 2 + sk * 0.6, bottom + 26 * s), (x - W_ / 2 + sk * 0.6, bottom + 26 * s)], fill=(220, 210, 190), outline=INK, w=3)
            return
        # picture: volcano landscape
        px0, py0, px1, py1 = x - W_ / 2 + 24 * s, top + 24 * s, x + W_ / 2 - 24 * s, top + 300 * s
        pen.poly([(px0, py0), (px1, py0), (px1, py1), (px0, py1)], fill=(214, 196, 170), outline=INK, w=3)
        pen.poly([(px0, py1), (px0 + 120 * s, py0 + 140 * s), (px0 + 170 * s, py0 + 120 * s), (px0 + 260 * s, py1)], fill=(150, 140, 160), outline=INK, w=2)
        pen.poly([(px0 + 200 * s, py1), (px0 + 330 * s, py0 + 170 * s), (px1, py0 + 200 * s), (px1, py1)], fill=(160, 150, 170), outline=INK, w=2)
        pen.poly([(px0 + 100 * s, py0 + 158 * s), (px0 + 120 * s, py0 + 140 * s), (px0 + 170 * s, py0 + 120 * s), (px0 + 190 * s, py0 + 150 * s)], fill=(240, 240, 244), outline=None)
        pen.poly([(px0, py1 - 40 * s), (px1, py1 - 60 * s), (px1, py1), (px0, py1)], fill=(150, 160, 110), outline=INK, w=2)
        label(pen, (x, top + 340 * s), f"{['','ENERO','FEBRERO','MARZO','ABRIL','MAYO','JUNIO','JULIO','AGOSTO','SEPTIEMBRE','OCTUBRE','NOVIEMBRE','DICIEMBRE'][m]} {yr}",
              int(40 * s), 255, "georgiab.ttf", (160, 40, 40), 0)
        days = ["L", "M", "M", "J", "V", "S", "D"]; gx0 = x - W_ / 2 + 44 * s; gy0 = top + 392 * s; cw = (W_ - 88 * s) / 7
        for i, d in enumerate(days):
            label(pen, (gx0 + cw * (i + 0.5), gy0), d, int(22 * s), 255, "georgiab.ttf", INK_SOFT, 0)
        first = calendar.weekday(yr, m, 1); nd = calendar.monthrange(yr, m)[1]
        for dd in range(1, nd + 1):
            idx = first + dd - 1; r_, c_ = divmod(idx, 7)
            cx, cy = gx0 + cw * (c_ + 0.5), gy0 + 44 * s + r_ * 44 * s
            label(pen, (cx, cy), str(dd), int(22 * s), 255, "georgia.ttf", (160, 40, 40) if c_ == 6 else INK, 0)
            if circle and dd in circle[0]:
                u = circle[1]
                if u > 0:
                    pts = [(cx + math.cos(a) * 22 * s, cy + math.sin(a) * 18 * s) for a in np.linspace(-1.5, -1.5 + 6.5 * u, 30)]
                    pen.line(pts, ACCENT, 3.5 * s)
    if nxt is not None and flip > 0:
        sheet(*nxt)
        sheet(month, year, ease_io(flip))
    else:
        sheet(month, year)


def photo_frame(pen, cx, cy, w, h, col=(120, 84, 52), oval=False):
    if oval:
        pen.ellipse(cx, cy, w / 2 + 30, h / 2 + 30, fill=col, outline=INK, w=5)
        pen.ellipse(cx, cy, w / 2 + 12, h / 2 + 12, fill=shade(col, 1.25), outline=INK, w=3)
    else:
        pen.poly([(cx - w / 2 - 34, cy - h / 2 - 34), (cx + w / 2 + 34, cy - h / 2 - 34), (cx + w / 2 + 34, cy + h / 2 + 34), (cx - w / 2 - 34, cy + h / 2 + 34)], fill=col, outline=INK, w=5)


def sepia(img, k=1.0):
    a = np.asarray(img, np.float32); g = a.mean(axis=2, keepdims=True)
    s = np.concatenate([g * 1.08 + 18, g * 0.95 + 8, g * 0.78], axis=2)
    return Image.fromarray(np.clip(a * (1 - k) + s * k, 0, 255).astype(np.uint8))
