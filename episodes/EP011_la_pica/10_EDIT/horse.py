# -*- coding: utf-8 -*-
"""v5 (EP009) — warhorse + mounted rider. Side view, gaits with planted hooves, heavy-cavalry barding, falls.

horse(pen, x, g, H, t, d=1, gait="walk", col=..., bard=None, fleur=None, fall=0.0)  -> anchor points
    H = height at the withers in px; gait: stand | walk | trot | gallop | rear | fall (fall: 0..1 progress)
Rider(who, x, g, h, d, gait, ...) : stage actor (draw(pen, t, D, key)) — a rider on a horse, moving along x;
    kw: speed (px/s, default from gait), x_end, fall_at (s: horse goes down, rider thrown), weapon ('lance' couched | 'estoque' | 'banner_fleur'),
        bard (caparison colour), fleur (colour of lilies on it), hcol (coat), t0, stop (x where it halts)
"""
import math
from ink import lerp, clamp, ease_io, ease_out, mix
from civil import civ, pose, OUT, shade, limb_poly, blink
from ink import Pen

COATS = {"white": (236, 232, 222), "grey": (176, 174, 170), "bay": (140, 88, 54), "black": (52, 44, 42), "chestnut": (168, 98, 56), "dun": (196, 160, 110)}
STEEL = (176, 180, 188); GOLD = (214, 172, 70)


def _rot(p, c, a):
    s, k = math.sin(a), math.cos(a); x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * k - y * s, c[1] + x * s + y * k)


GAIT = {   # period (s), stride (in H), leg phase offsets (near hind, near fore, far hind, far fore), lift, body pitch
    "walk": (1.1, 0.42, (0.0, 0.25, 0.5, 0.75), 0.10, 0.0),
    "trot": (0.62, 0.55, (0.0, 0.5, 0.5, 0.0), 0.18, 0.0),
    "gallop": (0.46, 0.95, (0.0, 0.62, 0.10, 0.72), 0.30, 0.06),
}


def speed(gait, H):
    if gait not in GAIT: return 0.0
    per, st = GAIT[gait][0], GAIT[gait][1]
    return st * H / (0.55 * per)


def _smooth(pts, n=2):
    for _ in range(n):
        q = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            q += [(a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25), (a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75)]
        pts = q
    return pts


# local template, unit = withers height, u forward, v up from the ground
BODY = [(-0.60, 0.80), (-0.56, 0.95), (-0.40, 1.02), (-0.10, 0.94), (0.18, 0.98), (0.30, 1.04), (0.46, 0.95), (0.58, 0.80), (0.56, 0.64),
        (0.40, 0.56), (0.05, 0.50), (-0.30, 0.54), (-0.50, 0.62)]
NECK = [(0.22, 1.00), (0.42, 1.22), (0.58, 1.40), (0.68, 1.36), (0.66, 1.20), (0.60, 0.98), (0.52, 0.74)]
HEAD = [(0.56, 1.42), (0.66, 1.46), (0.80, 1.26), (0.95, 1.08), (0.93, 1.00), (0.84, 0.98), (0.72, 1.10), (0.62, 1.26)]
LEGS = {   # top joint, segment lengths (upper, lower), widths (top, joint, cannon, fetlock), hind?
    "NH": ((-0.40, 0.70), (0.40, 0.40), (0.20, 0.10, 0.065, 0.07), True), "FH": ((-0.44, 0.72), (0.40, 0.40), (0.18, 0.09, 0.06, 0.065), True),
    "NF": ((0.40, 0.66), (0.34, 0.33), (0.14, 0.085, 0.06, 0.065), False), "FF": ((0.34, 0.66), (0.34, 0.33), (0.13, 0.08, 0.055, 0.06), False),
}


def horse(pen, x, g, H, t, d=1, gait="walk", col="white", bard=None, fleur=None, fall=0.0, lw=None, tint=None, head_up=0.0, chanfron=True):
    from civil import ik2
    c = COATS.get(col, col) if isinstance(col, str) else col
    if tint: c = mix(c, tint[0], tint[1])
    dk = shade(c, 0.62); lw = lw or max(1.5, H * 0.011)
    per, stride, ph, lift, pitch = GAIT.get(gait, (1.0, 0.0, (0, 0, 0, 0), 0.0, 0.0))
    moving = gait in GAIT
    q = t / per if moving else 0.0
    if moving:
        bob = (abs(math.sin(2 * math.pi * q)) * 0.05 if gait == "gallop" else abs(math.sin(4 * math.pi * q)) * 0.015)
        rot = math.sin(2 * math.pi * q) * pitch
    else:
        bob = math.sin(t * 1.6) * 0.004; rot = 0.0
    fk = ease_io(clamp(fall, 0, 1)) if gait == "fall" else 0.0
    drop = 0.0
    if gait == "rear": rot = -0.45 * ease_io(clamp((t % 3.0) / 0.8, 0, 1)); head_up = 0.5
    if gait == "fall": rot = 0.30 * math.sin(math.pi * min(1, fk * 1.2)) * (1 - fk) + 0.08 * fk; drop = 0.40 * fk
    piv = (-0.45, 0.0) if gait == "rear" else (0.45, 0.0)
    def T(u, v):   # local -> screen with pitch about the pivot
        v = v + bob - drop * (0.6 + 0.4 * (v > 0.3))
        a = rot * (1 if gait != "rear" else 1)
        du, dv = u - piv[0], v - piv[1]
        u2 = piv[0] + du * math.cos(a) + dv * math.sin(a); v2 = piv[1] - du * math.sin(a) + dv * math.cos(a)
        return (x + u2 * H * d, g - v2 * H)
    def hoof(name, hind):
        if gait == "fall":
            return (-0.18 if hind else 0.30) + (0.05 if name[0] == "F" else 0), 0.10 + 0.25 * fk
        if gait == "rear" and not hind: return (0.70, 0.70 if name == "NF" else 0.62)
        if not moving: return (LEGS[name][0][0] + (0.03 if hind else 0.0), 0.0)
        i = {"NH": 0, "NF": 1, "FH": 2, "FF": 3}[name]
        u = (q + ph[i]) % 1.0; st = stride
        base = LEGS[name][0][0] + (0.03 if hind else 0.0)
        if u < 0.55: return (base + st / 2 - u / 0.55 * st, 0.0)
        w = (u - 0.55) / 0.45; return (base - st / 2 + ease_io(w) * st, math.sin(math.pi * w) * lift)
    def leg(name, far):
        (tu, tv), (l1, l2), wd, hind = LEGS[name]
        A = T(tu, tv); fu, fv = hoof(name, hind)
        F = (x + fu * H * d, g - fv * H) if gait not in ("rear", "fall") or hind else T(fu, fv)
        if gait == "fall": F = (x + fu * H * d, g - (0.02 + 0.1 * fk * (1 if not hind else 0.5)) * H)
        # hind bends backward at the hock, foreleg's knee bends forward-down (prefer side)
        J, E = ik2(A, F, l1 * H, l2 * H, (lambda p: -p[0] * d) if hind else (lambda p: p[0] * d))
        k_ = 0.78 if far else 1.0; cc = shade(c, k_)
        cn = (lerp(J[0], E[0], 0.55), lerp(J[1], E[1], 0.55))
        pen.poly(limb_poly([A, J, cn, E], [wd[0] * H, wd[1] * H, wd[2] * H, wd[3] * H]), fill=cc, outline=OUT, w=lw)
        pen.poly([(E[0] - 0.035 * H, E[1] - 0.005 * H), (E[0] + 0.045 * H * d, E[1] - 0.005 * H), (E[0] + 0.05 * H * d, E[1] + 0.045 * H), (E[0] - 0.04 * H, E[1] + 0.045 * H)],
                 fill=shade((62, 52, 46), k_), outline=OUT, w=lw * 0.8)
        pen.line([(E[0] - 0.03 * H, E[1] - 0.02 * H), (E[0] + 0.035 * H, E[1] - 0.02 * H)], shade(c, 0.82 * k_), lw * 1.0)
    leg("FH", True); leg("FF", True)
    leg("NH", False); leg("NF", False)   # near legs too: their tops vanish inside the body drawn next
    # tail
    tb = T(-0.58, 0.92); sw = math.sin(t * 3.2) * 0.04 + (0.16 if gait == "gallop" else 0.0)
    tail = [tb, T(-0.70 - sw * 0.6, 0.82 + sw * 0.4), T(-0.74 - sw, 0.50 + sw * 0.6)]
    tc = dk if col != "white" else shade(c, 0.86)
    pen.poly(limb_poly(tail, [0.07 * H, 0.10 * H, 0.04 * H]), fill=tc, outline=OUT, w=lw)
    # neck + head (rotate about the neck base for head_up / fall)
    hu = head_up + (math.sin(2 * math.pi * q) * 0.06 if moving else math.sin(t * 0.9) * 0.02) - (0.5 * fk if gait == "fall" else 0)
    nb = (0.40, 0.90); na = -0.35 * hu
    def NT(u, v):
        du, dv = u - nb[0], v - nb[1]
        return T(nb[0] + du * math.cos(na) - dv * math.sin(na), nb[1] + du * math.sin(na) + dv * math.cos(na))
    body = [T(*p) for p in _smooth(BODY, 2)]
    neck = [NT(*p) for p in _smooth(NECK, 1)]
    head = [NT(*p) for p in _smooth(HEAD, 1)]
    pen.poly(neck, fill=c, outline=OUT, w=lw)
    pen.poly(body, fill=c, outline=OUT, w=lw)
    pen.poly(neck[: len(neck) // 2 + 2], fill=c, outline=None)   # hide the seam at the withers
    pen.poly(head, fill=c, outline=OUT, w=lw)
    pen.poly([NT(0.60, 1.40), NT(0.58, 1.54), NT(0.66, 1.44)], fill=c, outline=OUT, w=lw * 0.8)   # ear
    pen.line([T(-0.40, 0.66), T(-0.30, 0.86)], shade(c, 0.82), lw * 0.9)            # stifle
    pen.line([T(0.36, 0.70), T(0.44, 0.88)], shade(c, 0.82), lw * 0.9)              # shoulder
    eye = NT(0.70, 1.30); wide = gait in ("gallop", "rear", "fall")
    pen.ellipse(eye[0], eye[1], H * 0.02, H * 0.018, fill=(24, 18, 16), outline=None, w=0)
    if wide: pen.ellipse(eye[0] + H * 0.006 * d, eye[1] - H * 0.004, H * 0.008, H * 0.008, fill=(255, 255, 255), outline=None, w=0)
    nos = NT(0.90, 1.05); pen.ellipse(nos[0], nos[1], H * 0.018, H * 0.012, fill=shade(c, 0.5), outline=None, w=0)
    pen.line([NT(0.80, 0.99), NT(0.90, 1.0)], shade(c, 0.6), lw * 0.8)   # mouth
    mc = dk if col != "white" else (206, 200, 190)
    for k in range(7):   # mane along the crest
        p = NT(0.24 + k * 0.055, 1.02 + k * 0.058)
        fl = math.sin(t * 7 + k) * 0.015 + (0.05 if gait == "gallop" else 0.0)
        pen.poly([(p[0] + 0.03 * H * d, p[1]), (p[0] - (0.09 + fl) * H * d, p[1] + 0.025 * H), (p[0] - 0.01 * H * d, p[1] + 0.07 * H)], fill=mc, outline=OUT, w=lw * 0.6)
    # bridle
    pen.line([NT(0.64, 1.38), NT(0.80, 1.02)], (70, 40, 30), lw * 1.3)
    pen.line([NT(0.70, 1.16), NT(0.92, 1.10)], (70, 40, 30), lw * 1.1)
    bit = NT(0.82, 1.00)
    saddle = T(-0.02, 1.04)
    if bard:   # caparison: follows the back, scalloped hem at mid-cannon, slit at the chest
        top = [T(-0.62, 0.86), T(-0.50, 1.02), T(-0.30, 1.04), T(0.0, 0.98), T(0.22, 1.02), T(0.46, 0.98), T(0.62, 0.82)]
        cs = math.sin(t * 6) * 0.02 if moving else 0.0
        hem = [T(0.64 + cs, 0.36), T(0.48 + cs, 0.30), T(0.30 + cs, 0.34), T(0.10 + cs, 0.30), T(-0.10 + cs, 0.34), T(-0.30 + cs, 0.30), T(-0.50 + cs, 0.34), T(-0.66 + cs, 0.30)]
        if gait == "fall": hem = [(p[0], min(p[1], g)) for p in hem]
        cap = top + hem
        pen.poly(cap, fill=bard, outline=OUT, w=lw)
        if fleur:
            import ren
            ren._scatter_fleurs(pen, cap, fleur, H * 0.045)
        pen.line(top, GOLD, lw * 1.8)
        pen.line(hem, GOLD, lw * 1.6)
        # crinet + chanfron
        pen.poly([NT(0.26, 1.02), NT(0.56, 1.38), NT(0.62, 1.30), NT(0.36, 0.98)], fill=bard, outline=OUT, w=lw)
        if chanfron:
            pen.poly([NT(0.60, 1.42), NT(0.68, 1.42), NT(0.90, 1.10), NT(0.84, 1.04), NT(0.66, 1.24)], fill=STEEL, outline=OUT, w=lw * 0.8)
            pen.poly([NT(0.70, 1.34), NT(0.78, 1.46), NT(0.74, 1.30)], fill=STEEL, outline=OUT, w=lw * 0.6)
    else:
        pen.poly([T(-0.16, 1.0), T(0.14, 1.0), T(0.12, 0.70), T(-0.14, 0.70)], fill=(110, 50, 40), outline=OUT, w=lw)   # saddle cloth
        pen.line([T(0.0, 1.0), T(0.0, 0.56)], (80, 50, 34), lw * 1.4)   # girth
    pen.poly([T(-0.16, 1.12), T(-0.12, 1.02), T(0.12, 1.02), T(0.18, 1.14), T(0.10, 1.06), T(-0.08, 1.06)], fill=(96, 60, 40), outline=OUT, w=lw)   # war saddle bows
    if gait == "fall" and fk > 0.55:   # mud
        for k in range(8):
            a = -math.pi * (0.1 + k * 0.1); r = H * 0.3 * (fk - 0.55) / 0.45
            pen.ellipse(x + (0.2 * H + math.cos(a) * r * 2) * d, g + math.sin(a) * r * 0.7, H * 0.025, H * 0.02, fill=(96, 74, 52, 210), outline=None, w=0)
    return dict(saddle=saddle, bit=bit, head=NT(0.66, 1.4), muzzle=NT(0.92, 1.02), rot=rot, top=T(0.0, 1.0))


def lerp_pt(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


class Rider:
    """mounted figure as a stage actor. g = ground line, h = rider's standing height (horse withers ~0.92 h)."""
    def __init__(self, who, x, g, h, d=1, gait="walk", key="day", **kw):
        self.who, self.x, self.g, self.h, self.d, self.gait, self.key, self.kw = who, x, g, h, d, gait, key, kw

    def draw(self, pen, t, D, key=None):
        k = self.kw; h = self.h; d = self.d; g = self.g; H = h * 0.92
        t0 = k.get("t0", 0.0); tt = max(0.0, t - t0)
        gait = self.gait; v = k.get("speed", speed(gait, H))
        x = self.x + v * tt * d
        if k.get("stop") is not None and (k["stop"] - x) * d <= 0: x = k["stop"]; gait = "stand"
        fall = 0.0; fa = k.get("fall_at")
        if fa is not None and t >= fa:
            fall = clamp((t - fa) / 0.9, 0, 1); x = self.x + v * max(0, fa - t0) * d + v * 0.35 * (1 - (1 - fall) ** 2) * d; gait = "fall"
        lt = None
        try:
            from civil import LIGHTS
            L_ = LIGHTS[key or self.key] if isinstance(key or self.key, str) else (key or self.key); lt = L_.get("tint")
        except Exception: pass
        an = horse(pen, x, g, H, tt, d, gait if gait != "fall" else "fall", k.get("hcol", "white"), k.get("bard"), k.get("fleur"), fall=fall, tint=lt)
        sad = an["saddle"]
        thrown = fall > 0 and k.get("thrown", True); lk = 0.42   # hip lowered (seated)
        leg = h * 0.47; ank = h * 0.03
        gr = sad[1] + ank + leg * (1 - lk)
        bounce = math.sin(tt / max(0.2, GAIT.get(gait, (1,))[0]) * 4 * math.pi) * h * 0.006 if gait in GAIT else 0
        expr = dict(eyes=k.get("eyes", blink(t, 1.3)), mouth=k.get("mouth", "line"), brow=k.get("brow", "neutral"))
        P = pose(lean=k.get("lean", 6 if gait == "gallop" else 0), **expr)
        P.update(hip=(0.0, lk), bob=-bounce, legs=((0.07, (gr - sad[1] - ank) / h - 0.40), (0.03, (gr - sad[1] - ank) / h - 0.42)), toeN=-10, toeF=-10)
        P["handF"] = (an["bit"][0] - h * 0.10 * d, an["bit"][1] - h * 0.02)
        wp = k.get("weapon"); ang = None
        if wp == "lance":   # couched: under the arm, nearly level
            P["armN"] = (40, 60); ang = 78 * d
        elif wp in ("estoque", "sword"):
            sw = k.get("swing", 0.0)
            if sw: u = (tt * sw) % 1.0; P["armN"] = (lerp(150, 40, ease_io(u if u < 0.5 else 1 - u) * 1.0), 20); ang = lerp(-20, 120, u if u < 0.5 else 1 - u) * d
            else: P["armN"] = (100, 40); ang = 40 * d
        elif wp in ("banner_fleur", "banner_borgona", "banner_blanca"):
            P["armN"] = (30, 70)
        elif wp == "pistol":   # v7: caracole — pistol raised and fired every `fire_per` s
            per = k.get("fire_per", 2.2); u = ((tt + k.get("off", 0.0)) % per) / per
            up = ease_io(clamp(u / 0.25)) * (1 - ease_io(clamp((u - 0.7) / 0.3))); P["armN"] = (lerp(30, 92, up), lerp(40, 4, up)); ang = lerp(-60, 2, up)
            k["_pu"] = u
        elif wp == "baston":
            P["armN"] = (110, 30); ang = 30 * d
        if thrown:
            P.update(eyes="wide", mouth="o", brow="sad", handF=None, armF=(120, 30), armN=(140, 20)); wp = None
        tgt = Pen() if thrown else pen
        o = civ(tgt, self.who, P, sad[0] - P["hip"][0] * h * d, gr, h, d, key=key or self.key, view="side")
        if wp:
            import ren
            if wp == "pistol":
                g_ = ren.pistol(tgt, o["handN"], ang, h, d); u = k.get("_pu", 0)
                if 0.3 <= u < 0.55: ren.muzzle_blast(tgt, g_["muzzle"], g_["f"], h * 0.7, (u - 0.3) / 0.25)
            else:
                ren.draw_weapon(tgt, wp, o, h, d, t, ang)
        if thrown:   # pitched forward over the neck and down into the mud
            from PIL import Image
            from ink import SS
            u = ease_io(clamp(fall / 0.8, 0, 1))
            hip = o["hip"]; land = (x + H * 0.95 * d, g - h * 0.12)
            cx, cy = lerp(hip[0], land[0], u), lerp(hip[1], land[1], u) - math.sin(math.pi * u) * h * 0.18
            img = tgt.img.rotate(-82 * u * d, resample=Image.BICUBIC, center=(hip[0] * SS, hip[1] * SS), translate=((cx - hip[0]) * SS, (cy - hip[1]) * SS))
            pen.img.alpha_composite(img)
        return o
