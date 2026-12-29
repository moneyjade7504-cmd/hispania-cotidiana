# -*- coding: utf-8 -*-
"""EP008 — weapons, standards and war props (same warm-brown ink), plus a side-view war elephant.
kit(shield=..., weapon=..., h=...) returns a Hum `post` hook: post(pen, o, t) draws the weapon in the near hand
and the shield on the far hand, in front of the body so it reads in profile."""
import math
from ink import lerp, mix, ease_io
from civil import OUT, shade

RED = (160, 44, 36); BRONZE = (196, 152, 72); WOOD = (130, 96, 64); IRON = (150, 150, 156)


def scutum(pen, c, h, d=1, col=RED, front=False):
    """tall curved Roman shield (republican oval-oblong), boss + wings, seen at an angle"""
    w = h * (0.15 if not front else 0.22); hh = h * 0.40; x, y = c
    k = 1 if not front else 0
    pts = [(x - w / 2, y - hh / 2 + 0.02 * h), (x - w / 2 + 0.02 * h * k, y - hh / 2), (x + w / 2, y - hh / 2 + 0.01 * h), (x + w / 2 + 0.012 * h * d * k, y),
           (x + w / 2, y + hh / 2 - 0.01 * h), (x - w / 2 + 0.02 * h * k, y + hh / 2), (x - w / 2, y + hh / 2 - 0.02 * h)]
    lw = max(1.5, h * 0.0065)
    pen.poly(pts, fill=col, outline=OUT, w=lw)
    pen.line([(x - w / 2 + 0.012 * h, y - hh / 2 + 0.02 * h), (x - w / 2 + 0.012 * h, y + hh / 2 - 0.02 * h)], shade(col, 0.75), lw * 1.2)
    pen.line([(x, y - hh / 2 + 0.02 * h), (x, y + hh / 2 - 0.02 * h)], BRONZE, lw * 1.6)
    for sg in (-1, 1):
        pen.line([(x, y + sg * 0.03 * h), (x + w * 0.32, y + sg * 0.11 * h), (x + w * 0.36, y + sg * 0.17 * h)], (230, 196, 100), lw * 1.1)
        pen.line([(x, y + sg * 0.03 * h), (x - w * 0.32, y + sg * 0.11 * h), (x - w * 0.36, y + sg * 0.17 * h)], (230, 196, 100), lw * 1.1)
    pen.ellipse(x, y, w * 0.2, w * 0.2 * 1.1, fill=BRONZE, outline=OUT, w=lw * 0.8)


def caetra(pen, c, h, col=(130, 92, 58), front=False):
    """small round Celtiberian shield with bronze boss and painted rim"""
    r = h * (0.085 if not front else 0.1); x, y = c; lw = max(1.5, h * 0.0065)
    pen.ellipse(x, y, r * (0.75 if not front else 1.0), r, fill=col, outline=OUT, w=lw)
    pen.ellipse(x, y, r * (0.6 if not front else 0.8), r * 0.82, fill=None, outline=(214, 170, 80), w=lw * 0.9)
    for k in range(8):
        a = k / 8 * 2 * math.pi; pen.ellipse(x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.7, lw * 0.9, lw * 0.9, fill=(214, 170, 80), outline=None, w=0)
    pen.ellipse(x, y, r * 0.25, r * 0.28, fill=BRONZE, outline=OUT, w=lw * 0.8)


def pole_weapon(pen, hand, ang, h, kind="pilum"):
    """pilum / lanza: ang in degrees from vertical (+ forward)"""
    a = math.radians(ang); L = h * (0.62 if kind == "pilum" else 0.72); lw = max(1.5, h * 0.0065)
    up = (math.sin(a), -math.cos(a))
    p0 = (hand[0] - up[0] * L * 0.35, hand[1] - up[1] * L * 0.35); p1 = (hand[0] + up[0] * L * 0.65, hand[1] + up[1] * L * 0.65)
    pen.line([p0, p1], OUT, lw * 2.6); pen.line([p0, p1], WOOD, lw * 1.4)
    if kind == "pilum":
        tip = (p1[0] + up[0] * h * 0.16, p1[1] + up[1] * h * 0.16)
        pen.line([p1, tip], OUT, lw * 1.6); pen.line([p1, tip], IRON, lw * 0.8)
        pen.poly([(tip[0] + up[0] * h * 0.03, tip[1] + up[1] * h * 0.03), (tip[0] - up[1] * h * 0.008, tip[1] + up[0] * h * 0.008), (tip[0] + up[1] * h * 0.008, tip[1] - up[0] * h * 0.008)], fill=IRON, outline=OUT, w=lw * 0.6)
    else:
        n = (-up[1], up[0]); b = h * 0.06
        pen.poly([(p1[0] + up[0] * b, p1[1] + up[1] * b), (p1[0] + n[0] * h * 0.014, p1[1] + n[1] * h * 0.014), (p1[0] - n[0] * h * 0.014, p1[1] - n[1] * h * 0.014)], fill=IRON, outline=OUT, w=lw * 0.7)


def sword(pen, hand, ang, h, kind="gladius"):
    a = math.radians(ang); lw = max(1.5, h * 0.0065); up = (math.sin(a), -math.cos(a)); n = (-up[1], up[0])
    L = h * (0.17 if kind == "gladius" else 0.16)
    pen.line([(hand[0] - n[0] * 0.02 * h, hand[1] - n[1] * 0.02 * h), (hand[0] + n[0] * 0.02 * h, hand[1] + n[1] * 0.02 * h)], BRONZE, lw * 1.6)
    if kind == "falcata":   # forward-curved single-edged blade
        pts = [hand] + [(hand[0] + up[0] * L * u + n[0] * h * 0.03 * math.sin(math.pi * u) * 1.2, hand[1] + up[1] * L * u + n[1] * h * 0.03 * math.sin(math.pi * u) * 1.2) for u in (0.3, 0.6, 0.85, 1.0)]
        pen.line(pts, OUT, lw * 2.8); pen.line(pts, IRON, lw * 1.6)
    else:
        tip = (hand[0] + up[0] * L, hand[1] + up[1] * L)
        pen.poly([(hand[0] + n[0] * 0.012 * h, hand[1] + n[1] * 0.012 * h), (tip[0] + n[0] * 0.006 * h, tip[1] + n[1] * 0.006 * h), (tip[0] + up[0] * 0.02 * h, tip[1] + up[1] * 0.02 * h),
                  (tip[0] - n[0] * 0.006 * h, tip[1] - n[1] * 0.006 * h), (hand[0] - n[0] * 0.012 * h, hand[1] - n[1] * 0.012 * h)], fill=IRON, outline=OUT, w=lw * 0.7)


def standard(pen, hand, h, t=0.0, kind="vexillum", col=RED):
    lw = max(1.5, h * 0.0065); top = (hand[0], hand[1] - h * 0.62); bot = (hand[0], hand[1] + h * 0.25)
    pen.line([bot, top], OUT, lw * 2.6); pen.line([bot, top], WOOD, lw * 1.4)
    if kind == "vexillum":
        pen.line([(top[0] - h * 0.08, top[1] + h * 0.03), (top[0] + h * 0.08, top[1] + h * 0.03)], WOOD, lw * 1.4)
        wv = math.sin(t * 3) * h * 0.008
        pen.poly([(top[0] - h * 0.07, top[1] + h * 0.035), (top[0] + h * 0.07, top[1] + h * 0.035), (top[0] + h * 0.072 + wv, top[1] + h * 0.17), (top[0] - h * 0.068 + wv, top[1] + h * 0.17)],
                 fill=col, outline=OUT, w=lw)
        for k in range(3): pen.line([(top[0] - h * 0.06 + k * h * 0.06 + wv, top[1] + h * 0.17), (top[0] - h * 0.06 + k * h * 0.06 + wv, top[1] + h * 0.2)], (214, 170, 80), lw)
    else:   # eagle
        pen.poly([(top[0] - h * 0.05, top[1]), (top[0], top[1] - h * 0.05), (top[0] + h * 0.05, top[1]), (top[0] + h * 0.02, top[1] + h * 0.02), (top[0] - h * 0.02, top[1] + h * 0.02)], fill=BRONZE, outline=OUT, w=lw)


def signal_flag(pen, hand, h, t, col=(200, 40, 30)):
    standard(pen, hand, h, t, "vexillum", col)


def torch(pen, hand, h, t):
    lw = max(1.5, h * 0.0065); top = (hand[0] + h * 0.02, hand[1] - h * 0.16)
    pen.line([(hand[0] - h * 0.01, hand[1] + h * 0.05), top], (110, 80, 50), lw * 2.2)
    for k in range(4):
        fl = h * (0.05 + 0.02 * math.sin(t * 11 + k * 1.7))
        pen.poly([(top[0] - h * 0.018 + k * h * 0.009, top[1]), (top[0] - h * 0.006 + k * h * 0.006, top[1] - fl), (top[0] + h * 0.008 + k * h * 0.004, top[1])],
                 fill=(255, 190 - k * 25, 60, 230), outline=None)


def trumpet(pen, mouth, h, d=1, col=(176, 110, 70)):
    """Celtiberian clay war-trumpet (trompa de barro), curling forward from the mouth"""
    lw = max(1.5, h * 0.0065)
    pts = [mouth] + [(mouth[0] + d * h * (0.05 + 0.10 * u), mouth[1] - h * (0.02 + 0.12 * u * u)) for u in (0.3, 0.6, 0.85, 1.0)]
    pen.line(pts, OUT, lw * 3.2); pen.line(pts, col, lw * 2)
    e = pts[-1]; pen.ellipse(e[0] + d * h * 0.01, e[1] - h * 0.02, h * 0.03, h * 0.025, fill=col, outline=OUT, w=lw)


def kit(shield=None, weapon=None, h=380, d=1, ang=None, scol=RED, t_dep=False):
    """Hum post hook: weapon in the near hand, shield on the far hand (drawn in front)"""
    def post(pen, o, t):
        hn, hf = o.get("handN"), o.get("handF")
        import ren
        if ren.draw_weapon(pen, weapon, o, h, d, t, ang): pass
        elif weapon in ("pilum", "spear"):
            pole_weapon(pen, hn, ang if ang is not None else 14 * d, h, weapon)
        elif weapon in ("gladius", "falcata"):
            sword(pen, hn, ang if ang is not None else 40 * d, h, weapon)
        elif weapon == "vexillum":
            standard(pen, hn, h, t)
        elif weapon == "eagle":
            standard(pen, hn, h, t, "eagle")
        elif weapon == "flag":
            signal_flag(pen, hn, h, t)
        elif weapon == "torch":
            torch(pen, hn, h, t)
        elif weapon == "trumpet":
            trumpet(pen, o["mouth"], h, d)
        elif weapon == "sling":   # Balearic-style sling: two cords and a leather pouch with a stone, swinging
            sw = math.sin(t * 7.0) * 0.9; L_ = h * 0.22
            px, py = hn[0] + math.sin(sw) * L_ * d, hn[1] + math.cos(sw) * L_
            for o_ in (-1, 1): pen.line([hn, (px + o_ * h * 0.012, py)], OUT, max(2.5, h * 0.008)); pen.line([hn, (px + o_ * h * 0.012, py)], (196, 170, 120), max(1.5, h * 0.005))
            pen.ellipse(px, py + h * 0.008, h * 0.026, h * 0.017, fill=(110, 80, 54), outline=OUT, w=max(1.5, h * 0.004))
            pen.ellipse(px, py + h * 0.002, h * 0.012, h * 0.01, fill=(190, 184, 170), outline=OUT, w=max(1, h * 0.002))
        if shield == "scutum":
            scutum(pen, (hf[0] + d * h * 0.06, hf[1] - h * 0.06), h, d, scol)
        elif shield == "caetra":
            caetra(pen, (hf[0] + d * h * 0.04, hf[1] - h * 0.02), h)
    return post


def elephant(pen, x, g, s, t, d=1, walking=True, panic=0.0, tint=None):
    """side-view war elephant (North African forest elephant: small, sloping back, big ears), v2 rounded model:
    tapered legs with toenails, folded ear, ringed trunk, wrinkles, fringed saddle cloth; panic raises trunk + rears"""
    col = (148, 140, 136) if not tint else mix((148, 140, 136), tint[0], tint[1]); dk = shade(col, 0.72); lt = shade(col, 1.12)
    L, Bh, leg = 300 * s, 170 * s, 110 * s; X = lambda u: x + u * d; lw = max(2, 3 * s)
    rear = panic * 14
    ca, sa = math.cos(math.radians(rear * d)), math.sin(math.radians(rear * d))
    def R(px, py):   # rotate about the hind feet when rearing
        cx, cy = X(-L * 0.35), g; vx, vy = px - cx, py - cy
        return (cx + vx * ca - vy * sa, cy + vx * sa + vy * ca)
    per = 1.2; q = t / per
    def foot(ph):
        if not walking: return 0.0, 0.0
        u = (q + ph) % 1.0
        if u < 0.6: return (0.16 * L / 2 - u / 0.6 * 0.16 * L), 0.0
        v = (u - 0.6) / 0.4; return (-0.08 * L + ease_io(v) * 0.16 * L), math.sin(math.pi * v) * leg * 0.18
    top = g - Bh - leg * 0.55
    pen.ellipse(x, g + 4, L * 0.55, 11 * s, fill=(24, 18, 16, 70), outline=None, w=0)
    def leg_poly(hx, fx, fy, c):
        a = R(X(hx), top + Bh * 0.62); b = R(X(hx + fx), g - fy)
        vx, vy = b[0] - a[0], b[1] - a[1]; n = math.hypot(vx, vy) or 1; nx, ny = -vy / n, vx / n
        w0, w1 = 26 * s, 21 * s; kx, ky = a[0] + vx * 0.55, a[1] + vy * 0.55
        pts = [(a[0] + nx * w0, a[1] + ny * w0), (kx + nx * w1 * 0.92, ky + ny * w1 * 0.92), (b[0] + nx * w1, b[1] + ny * w1),
               (b[0] - nx * w1, b[1] - ny * w1), (kx - nx * w1 * 0.92, ky - ny * w1 * 0.92), (a[0] - nx * w0, a[1] - ny * w0)]
        pen.poly(pts, fill=c, outline=OUT, w=lw)
        for k in range(3):   # toenails
            ex = b[0] + (k - 1) * w1 * 0.55; pen.ellipse(ex, b[1] - 4 * s, 5 * s, 4 * s, fill=(226, 216, 196), outline=OUT, w=lw * 0.5)
        for k in range(2):   # knee wrinkles
            pen.line([(kx - nx * w1 * 0.6, ky - ny * w1 * 0.6 + k * 6 * s), (kx + nx * w1 * 0.6, ky + ny * w1 * 0.6 + k * 6 * s)], dk, lw * 0.6)
    for hx, ph, far in ((-L * 0.30, 0.5, True), (L * 0.28, 0.0, True)):
        fx, fy = foot(ph); leg_poly(hx, fx, fy, shade(col, 0.8))
    # tail
    tb = R(X(-L * 0.5), top + Bh * 0.42); tt = R(X(-L * 0.6), top + Bh * 0.85 + math.sin(t * 3) * 6 * s)
    pen.line([tb, tt], OUT, 7 * s); pen.line([tb, tt], col, 4 * s); pen.ellipse(tt[0], tt[1] + 6 * s, 4 * s, 9 * s, fill=(60, 54, 50), outline=None, w=0)
    # body: smooth blob, sloping back (forest elephant), belly sag
    body = []
    for k in range(28):
        a_ = 2 * math.pi * k / 28; c_, s_ = math.cos(a_), math.sin(a_)
        rx = L * 0.5; ry = Bh * (0.5 + 0.06 * c_) * (1.08 if s_ > 0 else 1.0)
        body.append(R(X(c_ * rx), top + Bh * 0.42 + (s_ * ry) - (Bh * 0.08 * c_ if s_ < 0 else 0)))
    pen.poly(body, fill=col, outline=OUT, w=lw)
    pen.poly([R(X(c_ * L * 0.44), top + Bh * 0.62 + abs(c_) * 0 + Bh * 0.28) for c_ in (-0.8, -0.4, 0.0, 0.4, 0.8)] +
             [R(X(L * 0.3), top + Bh * 0.8), R(X(-L * 0.36), top + Bh * 0.8)], fill=dk + (90,), outline=None)   # belly shadow
    for k in range(5):   # skin wrinkles on the flank
        u = -0.3 + k * 0.14; pen.line([R(X(u * L), top + Bh * 0.25), R(X((u + 0.03) * L), top + Bh * 0.55)], dk, lw * 0.55)
    # saddle cloth with fringe + border
    cloth = (170, 46, 40)
    sc = [R(X(-L * 0.2), top + Bh * 0.0), R(X(L * 0.2), top - Bh * 0.04), R(X(L * 0.18), top + Bh * 0.5), R(X(-L * 0.18), top + Bh * 0.54)]
    pen.poly(sc, fill=cloth, outline=OUT, w=lw)
    pen.line([R(X(-L * 0.17), top + Bh * 0.45), R(X(L * 0.16), top + Bh * 0.42)], (214, 170, 80), lw * 1.6)
    for k in range(12):
        u = -0.18 + k * 0.032; a = R(X(u * L), top + Bh * (0.53 - 0.04 * (u + 0.18) / 0.36)); pen.line([a, (a[0], a[1] + 9 * s)], (214, 170, 80), lw * 0.7)
    for hx, ph, far in ((-L * 0.24, 0.0, False), (L * 0.34, 0.5, False)):
        fx, fy = foot(ph); leg_poly(hx, fx, fy, col)
    # head, ear (folded), trunk (tapered, ringed), tusk, eye
    hx, hy = X(L * 0.5), top + Bh * 0.25
    head = [R(hx - d * 60 * s, hy - 46 * s), R(hx + d * 10 * s, hy - 62 * s), R(hx + d * 55 * s, hy - 24 * s), R(hx + d * 66 * s, hy + 26 * s), R(hx + d * 40 * s, hy + 66 * s), R(hx - d * 40 * s, hy + 54 * s)]
    pen.poly(head, fill=col, outline=OUT, w=lw)
    flap = math.sin(t * 1.6) * 6 * s
    ear = [R(hx - d * 46 * s, hy - 44 * s), R(hx - d * (112 + flap) * s, hy - 34 * s), R(hx - d * (122 + flap) * s, hy + 26 * s), R(hx - d * (96 + flap) * s, hy + 78 * s), R(hx - d * 54 * s, hy + 60 * s), R(hx - d * 36 * s, hy + 10 * s)]
    pen.poly(ear, fill=lt, outline=OUT, w=lw)
    for k in range(3): pen.line([R(hx - d * (56 + k * 16) * s, hy - 28 * s), R(hx - d * (60 + k * 18) * s, hy + 50 * s)], dk, lw * 0.6)
    sw = math.sin(t * 2.2) * 10 * s; up = panic
    pts = [R(hx + d * 52 * s, hy + 30 * s)]
    for k in range(1, 8):
        u = k / 7
        pts.append(R(hx + d * (60 + 40 * u - 80 * up * u * u) * s + d * sw * u, hy + (30 + 120 * u * (1 - up) - 160 * up * u * u) * s))
    for i_ in range(len(pts) - 1):   # tapered trunk
        wdt = (30 - 18 * i_ / (len(pts) - 1)) * s
        pen.line([pts[i_], pts[i_ + 1]], OUT, wdt + 6 * s); pen.line([pts[i_], pts[i_ + 1]], col, wdt)
    for i_ in range(1, len(pts) - 1):   # trunk rings
        a, b = pts[i_ - 1], pts[i_ + 1]; vx, vy = b[0] - a[0], b[1] - a[1]; n = math.hypot(vx, vy) or 1; nx, ny = -vy / n, vx / n
        w_ = (13 - 7 * i_ / len(pts)) * s; c = pts[i_]
        pen.line([(c[0] - nx * w_, c[1] - ny * w_), (c[0] + nx * w_, c[1] + ny * w_)], dk, lw * 0.5)
    tk0 = R(hx + d * 40 * s, hy + 44 * s); tk1 = R(hx + d * 86 * s, hy + 62 * s - 30 * up * s); tk2 = R(hx + d * 98 * s, hy + 46 * s - 34 * up * s)
    pen.line([tk0, tk1, tk2], OUT, 13 * s); pen.line([tk0, tk1, tk2], (240, 232, 214), 8 * s)
    ex, ey = R(hx + d * 22 * s, hy - 8 * s)
    pen.ellipse(ex, ey, 7 * s, 5 * s, fill=(240, 232, 214), outline=OUT, w=lw * 0.5); pen.ellipse(ex + d * 1.5 * s, ey, 3.5 * s, 3.5 * s, fill=(20, 16, 14), outline=None, w=0)
    pen.line([(ex - 9 * s, ey - 8 * s - 4 * s * panic), (ex + 9 * s, ey - 10 * s)], dk, lw * 0.8)   # brow (raised in panic)
