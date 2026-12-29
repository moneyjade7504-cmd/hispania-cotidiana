# -*- coding: utf-8 -*-
"""v12 — places built as small 3D models and seen through a real camera, in the ink style of the channel.
Castelnuovo (Herceg Novi) 1539: upper castle on the hill, town walls running down to the lower castle and the sea; whole or battered.
Each plate stores its camera in CAM12 (horizon y, pixels of man height per pixel under the horizon): man(plate, g) gives the right size for a figure
standing at screen line g. Units are metres: X right, Y up, Z away from the camera side (north)."""
import math, os, random
import numpy as np
from PIL import Image, ImageFilter
from ink import Pen, SS, W, H, lerp, mix
from civil import OUT
from castilla import vgrad, texture, comp, ridge
import rig3, things3
from rig3 import V, unit, Rig
from fig3 import WOOD, GOLD, RED, WHITE, BLACK

CAM12 = {}
STONE = (204, 186, 150); STONE2 = (184, 164, 130); ROOF = (184, 98, 66); GRASS = (134, 140, 88); DIRT = (178, 152, 112); SEA0, SEA1 = (126, 164, 170), (62, 108, 124); HAZE = (206, 212, 206)
SUN = unit(V(-.55, .70, -.45))


def clamp01(v): return max(0.0, min(1.0, v))
def sh(c, k): return tuple(max(0, min(255, int(v * k))) for v in c[:3])


class Scene:
    """painter-sorted polygons under a pinhole camera"""
    def __init__(self, pos, yaw=0.0, pitch=0.0, fov=52.0, haze=900.0, lw=1.0):
        self.o = V(*pos); a, b = math.radians(yaw), math.radians(pitch); self.fw = V(math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)); self.rt = V(math.cos(a), 0, -math.sin(a)); self.up = np.cross(self.fw, self.rt); self.up = self.up if self.up[1] > 0 else -self.up
        self.f = W / 2 / math.tan(math.radians(fov) / 2); self.q = []; self.foot = 4.0; self.haze = haze; self.lw = lw; self.hz = H / 2 + self.f * math.tan(b)
    def cam(self, p): d = np.asarray(p, float) - self.o; return V(float(np.dot(d, self.rt)), float(np.dot(d, self.up)), float(np.dot(d, self.fw)))
    def scr(self, c): return (W / 2 + self.f * c[0] / c[2], H / 2 - self.f * c[1] / c[2])
    def P(self, p): return self.scr(self.cam(p))
    def poly(self, pts, col, line=1.0, bias=0.0, lit=None, deco=None, flat=False, d=None):
        C = [self.cam(p) for p in pts]; out = []
        for a, b in zip(C, C[1:] + C[:1]):      # clip at the near plane
            if a[2] > .4: out.append(a)
            if (a[2] > .4) != (b[2] > .4): u = (.4 - a[2]) / (b[2] - a[2]); out.append(a + (b - a) * u)
        if len(out) < 3: return
        dist = float(np.mean([np.linalg.norm(c) for c in C])) if d is None else d
        if not flat:
            n = np.cross(np.asarray(pts[1], float) - pts[0], np.asarray(pts[2], float) - pts[0]); n = unit(n); m = np.mean([np.asarray(p, float) for p in pts], 0); n = n if float(np.dot(n, self.o - m)) > 0 else -n; k = .78 + .30 * max(0, float(np.dot(n, SUN))) if lit is None else lit; col = sh(col, k)
        h = min(.72, max(0, dist - 60) / self.haze); col = mix(col, HAZE, h); self.q.append((dist + bias, [self.scr(c) for c in out], col, line * self.lw * max(.5, min(3.2, 90 / max(8, dist))), h, deco))
    def paint(self, pen):
        for d, p, c, w, h, deco in sorted(self.q, key=lambda q: -q[0]):
            if max(a[0] for a in p) < -300 or min(a[0] for a in p) > W + 300 or min(a[1] for a in p) > H + 300: continue
            p = [(max(-4000, min(6000, x)), max(-4000, min(5000, y))) for x, y in p]; pen.poly(p, fill=c, outline=mix(OUT, HAZE, h * .8) if w > 0 else None, w=w)
            if deco: deco(pen, h)

    # ---- masonry
    def courses(self, a, b, h0, h1, seed, n, col):
        """a few stone joints on the wall a-b (bottom h0, top h1)"""
        r = random.Random(seed); L = float(np.linalg.norm(V(*b) - V(*a))); K = []
        for _ in range(n):
            u = r.random(); v = r.random(); w = min(1 - u, r.uniform(.7, 1.6) / max(1, L)); hh = h1 - h0; y = h0 + hh * v; p = V(*a) + (V(*b) - V(*a)) * u; q = V(*a) + (V(*b) - V(*a)) * (u + w); K.append((V(p[0], y, p[2]), V(q[0], y, q[2]), r.random() < .5))
        def f(pen, hz):
            for p, q, k in K:
                c0, c1 = self.cam(p), self.cam(q)
                if c0[2] < .6 or c1[2] < .6: continue
                A, B = self.scr(c0), self.scr(c1); w = max(.6, min(3, 70 / c0[2])); pen.line([A, B], mix(sh(col, .72), HAZE, hz), w)
                if k: c2 = self.cam(p - V(0, .55, 0)); pen.line([A, self.scr(c2)], mix(sh(col, .72), HAZE, hz), w)
        return f
    def wall(self, a, b, h, col=STONE, cren=True, dmg=0.0, th=1.6, seed=1, step=6.0, joints=10, base=None):
        """curtain wall from a to b (x, y, z at the foot); dmg 0..1 chews the top and opens holes"""
        a, b = V(*a), V(*b); L = float(np.linalg.norm((b - a)[[0, 2]])); n = max(1, int(L / step)); r = random.Random(seed); d = unit(V(b[0] - a[0], 0, b[2] - a[2])); nr = V(-d[2], 0, d[0]); raw = [r.uniform(0, 1) for _ in range(n * 2 + 3)]; tops = [h * (1 - dmg * (.25 * raw[i] + .5 * raw[i + 1] + .25 * raw[i + 2]) * 1.15) for i in range(n * 2 + 1)]
        for i in range(n):
            p, q = a + (b - a) * (i / n), a + (b - a) * ((i + 1) / n); m = (p + q) / 2; t0, t1, t2 = (tops[2 * i], tops[2 * i + 1], tops[2 * i + 2]) if dmg > 0 else (h, h, h); u = V(0, 1, 0)
            for s in (1, -1):
                o = nr * s * th / 2; pts = [p + o - u * self.foot, q + o - u * self.foot, q + o + u * t2, m + o + u * t1, p + o + u * t0]; mm = np.mean(pts, 0)
                if float(np.dot(nr * s, self.o - mm)) > 0: self.poly(pts, col, deco=self.courses(p + o, q + o, p[1], p[1] + min(t0, t1, t2), seed * 31 + i, joints, col))
            self.poly([p + nr * th / 2 + u * t0, m + nr * th / 2 + u * t1, q + nr * th / 2 + u * t2, q - nr * th / 2 + u * t2, m - nr * th / 2 + u * t1, p - nr * th / 2 + u * t0], sh(col, 1.06), bias=-.2)
            for e, t_ in ((p, t0), (q, t2)):
                if i == (0 if e is p else n - 1) or dmg > 0: self.poly([e + nr * th / 2 - u * self.foot / 2, e - nr * th / 2 - u * self.foot / 2, e - nr * th / 2 + u * t_, e + nr * th / 2 + u * t_], sh(col, .92))
            if cren:
                k = max(1, int(step / 3));
                for j in range(k):
                    if dmg > 0 and r.random() < dmg * 1.4: continue
                    c = p + (q - p) * ((j + .5) / k) + u * (h if dmg == 0 else min(t0, t1, t2)); self.box(c, d, nr, .85, 1.5, th * .30, col, off=nr * (th * .34) * (1 if float(np.dot(nr, self.o - c)) > 0 else -1))
    def box(self, c, d, n, w, h, t, col, off=None, line=1.0):
        c = c + (off if off is not None else 0); u = V(0, 1, 0); K = lambda a, b, e: c + d * w * a + u * h * b + n * t * e
        for f, nm in (([K(-1, 0, 1), K(1, 0, 1), K(1, 1, 1), K(-1, 1, 1)], n), ([K(-1, 0, -1), K(1, 0, -1), K(1, 1, -1), K(-1, 1, -1)], -n), ([K(1, 0, -1), K(1, 0, 1), K(1, 1, 1), K(1, 1, -1)], d), ([K(-1, 0, -1), K(-1, 0, 1), K(-1, 1, 1), K(-1, 1, -1)], -d), ([K(-1, 1, -1), K(1, 1, -1), K(1, 1, 1), K(-1, 1, 1)], u)):
            if float(np.dot(nm, self.o - np.mean(f, 0))) > 0: self.poly(f, col, line, bias=-.1)
    def tower(self, x, y, z, r, h, col=STONE2, dmg=0.0, seed=1, n=16, roof=False, cren=True, taper=.93, flag=None):
        rd = random.Random(seed); raw = [rd.random() for _ in range(n)]; ph = rd.random() * 6; tp = [h * (1 - dmg * clamp01(.22 + .55 * (.5 + .5 * math.sin(i * 6.283 / n + ph)) + .30 * (raw[i] - .5))) for i in range(n)]; c = V(x, y, z); P = lambda i, v, k=1.0: c + V(math.cos(2 * math.pi * i / n) * r * k, v, math.sin(2 * math.pi * i / n) * r * k)
        for i in range(n):
            m = P(i + .5, h / 2)
            if float(np.dot(unit(m - V(x, m[1], z)), self.o - m)) > 0:
                a, b = P(i, 0), P(i + 1, 0); self.poly([P(i, -self.foot, 1.05), P(i + 1, -self.foot, 1.05), P(i + 1, tp[(i + 1) % n], taper), P(i, tp[i], taper)], col, .55, deco=self.courses(a, b, y, y + min(tp[i], tp[(i + 1) % n]), seed * 17 + i, 3, col))
            elif dmg > .3: self.poly([P(i, 0, .9), P(i + 1, 0, .9), P(i + 1, tp[(i + 1) % n], .9), P(i, tp[i], .9)], sh(col, .6), .5)
        if dmg == 0:
            self.poly([P(i, h, taper) for i in range(n)], sh(col, 1.05), bias=-.3)
            if cren and not roof:
                for i in range(0, n, 2): a = 2 * math.pi * (i + .5) / n; o = V(math.cos(a), 0, math.sin(a)); self.box(c + o * r * .88 + V(0, h, 0), V(-o[2], 0, o[0]), o, r * .17, max(.9, r * .28), r * .08, col)
            if roof:
                for i in range(n): self.poly([P(i, h, 1.1), P(i + 1, h, 1.1), c + V(0, h + r * 1.3, 0)], ROOF, .7, bias=-.4)
            if flag:
                top = c + V(0, h, 0); self.poly([top, top + V(.12, 0, 0), top + V(.12, r * 2.4, 0), top + V(0, r * 2.4, 0)], WOOD, 1, bias=-.5); self.poly([top + V(.1, r * 2.4, 0), top + V(r * 1.3, r * 2.25, 0), top + V(r * 1.2, r * 1.6, 0), top + V(.1, r * 1.5, 0)], flag[0], 1, bias=-.6, lit=1)
                if flag[1] == "aspa": [self.poly([top + V(.2, r * a, 0), top + V(.4, r * (a - .06), 0), top + V(r * 1.15, r * b, 0), top + V(r * 1.1, r * (b + .08), 0)], RED, 0, bias=-.7, lit=1) for a, b in ((2.3, 1.7), (1.6, 2.2))]
    def house(self, x, y, z, w, d, h, rot=0.0, col=(226, 208, 172), roof=ROOF, seed=1, win=True, dmg=0.0):
        a = math.radians(rot); ex, ez = V(math.cos(a), 0, math.sin(a)), V(-math.sin(a), 0, math.cos(a)); c = V(x, y, z); u = V(0, 1, 0); r = random.Random(seed); K = lambda i, v, j: c + ex * i * w / 2 + ez * j * d / 2 + u * v; rh = d * .32
        for p, q, nm in ((K(-1, 0, -1), K(1, 0, -1), -ez), (K(1, 0, 1), K(-1, 0, 1), ez), (K(1, 0, -1), K(1, 0, 1), ex), (K(-1, 0, 1), K(-1, 0, -1), -ex)):
            m = (p + q) / 2 + u * h / 2
            if float(np.dot(nm, self.o - m)) <= 0: continue
            gable = abs(float(np.dot(nm, ex))) > .5; top = [q + u * h] + ([(p + q) / 2 + u * (h + rh)] if gable else []) + [p + u * h]
            def deco(pen, hz, p=p, q=q, gable=gable):
                fl = max(1, int(h / 3)); nw = max(1, int(np.linalg.norm(q - p) / 2.6))
                for f in range(fl):
                    for i in range(nw):
                        if not win or r.random() < .12: continue
                        b = p + (q - p) * ((i + .5) / nw) + u * (f * 3 + (1.0 if f or i != nw // 2 else 0)); e = unit(q - p) * .42; hh = 1.3 if f or i != nw // 2 else 2.1; pts = [b - e, b + e, b + e + u * hh, b - e + u * hh]; C = [self.cam(z_) for z_ in pts]
                        if min(c_[2] for c_ in C) < .6: continue
                        s_ = [self.scr(c_) for c_ in C]; pen.poly(s_, fill=mix((78, 62, 54), HAZE, hz), outline=mix(OUT, HAZE, hz * .8), w=max(.5, min(2.4, 60 / C[0][2])))
                        if C[0][2] < 45 and f: w_ = e * .85; [pen.poly([self.P(b + e * s - 0 * u), self.P(b + e * s + w_ * s), self.P(b + e * s + w_ * s + u * hh), self.P(b + e * s + u * hh)], fill=mix((92, 116, 104), HAZE, hz), outline=OUT, w=max(.5, 50 / C[0][2])) for s in (1, -1)]
            self.poly([p - u * self.foot * .75, q - u * self.foot * .75] + top, col, deco=deco)
        for s in (1, -1):
            f = [K(-1.06, h - .2, s * 1.12), K(1.06, h - .2, s * 1.12), K(1.06, h + rh, 0), K(-1.06, h + rh, 0)]; n_ = unit(ez * s * .5 + u)
            if float(np.dot(n_, self.o - np.mean(f, 0))) > 0:
                if dmg and r.random() < dmg: self.poly([f[0], f[1], f[1] * .6 + f[2] * .4, f[0] * .3 + f[3] * .7], sh(roof, .5), bias=-.3); continue
                def tiles(pen, hz, f=f):
                    for k in range(1, int(w * 1.1)):
                        g = k / max(1, int(w * 1.1)); a_, b_ = self.cam(f[0] + (f[1] - f[0]) * g), self.cam(f[3] + (f[2] - f[3]) * g)
                        if min(a_[2], b_[2]) > .6: pen.line([self.scr(a_), self.scr(b_)], mix(sh(roof, .78), HAZE, hz), max(.5, min(2, 50 / a_[2])))
                self.poly(f, roof, bias=-.3, deco=tiles)
    def rubble(self, x, y, z, w, d, n, seed=1, col=STONE2, s0=.3, s1=1.1):
        r = random.Random(seed)
        for _ in range(n):
            cx, cz, s = x + r.gauss(0, .45) * w, z + r.uniform(-.5, .5) * d, r.uniform(s0, s1); yy = y + max(0, (1 - abs(cx - x) / (w * .9 + .01))) * s * r.random() * 1.2; k = r.randint(5, 7); ph = r.random() * 6; tone = r.uniform(.82, 1.1)
            rt, up = self.rt, V(0, 1, 0); pts = [V(cx, yy, cz) + rt * math.cos(ph + i * 6.283 / k) * s * r.uniform(.75, 1.1) + up * max(0, (math.sin(ph + i * 6.283 / k) * .6 + .45)) * s * r.uniform(.75, 1.1) for i in range(k)]; self.poly(pts, sh(col, tone), .9, lit=1.0)
            self.poly([pts[0], pts[1], pts[2], np.mean(pts, 0)], sh(col, tone * 1.1), 0, bias=-.05, lit=1.0)


def sea(pen, y0, y1=H + 40, c0=SEA0, c1=SEA1, seed=4, n=170, x0=-40, x1=W + 40):
    for i in range(28): a, b = y0 + (y1 - y0) * (i / 28) ** 1.6, y0 + (y1 - y0) * ((i + 1) / 28) ** 1.6; pen.poly([(x0, a), (x1, a), (x1, b + 2), (x0, b + 2)], fill=mix(c0, c1, i / 27), outline=None, w=0)
    r = random.Random(seed)
    for _ in range(n): v = r.random() ** 1.7; y = y0 + 6 + (y1 - y0) * v; x = r.uniform(x0, x1); L = 14 + 130 * v; k = r.random(); pen.line([(x, y), (x + L * .5, y - 2 - 5 * v), (x + L, y)], mix(mix(c0, c1, v), (236, 244, 240) if k < .55 else (30, 60, 76), .34), 1 + 2.6 * v)


def land(pen, y0, y1, c0, c1, seed=3, n=150, kind="grass", x0=-40, x1=W + 40):
    for i in range(16): a, b = y0 + (y1 - y0) * (i / 16) ** 1.4, y0 + (y1 - y0) * ((i + 1) / 16) ** 1.4; pen.poly([(x0, a), (x1, a), (x1, b + 2), (x0, b + 2)], fill=mix(c0, c1, i / 15), outline=None, w=0)
    r = random.Random(seed)
    for _ in range(n):
        v = r.random() ** 1.4; x, y = r.uniform(x0, x1), y0 + 4 + (y1 - y0) * v; s = 3 + 20 * v; c = mix(c0, c1, v)
        if kind == "grass" and r.random() < .6: [pen.line([(x + k * s * .35, y), (x + k * s * .6, y - s * r.uniform(.5, 1))], sh(c, .74), 1 + 1.6 * v) for k in (-1, 0, 1)]
        elif r.random() < .5: pen.ellipse(x, y, s * .55, s * .26, fill=sh(c, r.uniform(.80, 1.12)), outline=sh(c, .6), w=1 + v)
        else: pen.line([(x, y), (x + s * 1.8, y + r.uniform(-2, 2))], sh(c, .84), 1 + 1.6 * v)


def bush(pen, x, y, s, col=(92, 112, 66), seed=1):
    r = random.Random(seed)
    for _ in range(5): pen.ellipse(x + r.uniform(-1, 1) * s, y - r.uniform(.2, .9) * s, s * r.uniform(.5, .8), s * r.uniform(.4, .6), fill=sh(col, r.uniform(.85, 1.12)), outline=OUT, w=max(1, s * .05))


def cypress(pen, x, y, s, col=(70, 92, 62)):
    pen.poly([(x, y - s * 2.6), (x + s * .34, y - s * 1.2), (x + s * .26, y - s * .1), (x - s * .26, y - s * .1), (x - s * .34, y - s * 1.2)], fill=col, outline=OUT, w=max(1, s * .05)); pen.line([(x + s * .10, y - s * 2.0), (x + s * .14, y - s * .4)], sh(col, .78), max(1, s * .06))


# ------------------------------------------------------------------ the model of Castelnuovo
def hill(x, z):
    if z < 6: return 0.0
    u = min(1.0, (z - 6) / 235.0); y = 62 * (u ** 1.15); y += 34 * max(0, (z - 290) / 260.0) ** 1.2 if z > 290 else 0; return y + 5 * math.sin(x * .021 + 1) * min(1, u * 2) + 3 * math.sin(z * .05 + x * .03) * min(1, u * 2)


def castelnuovo(S, dmg=0.0, flag=((240, 236, 226), "aspa"), near=False, back=420, sea_side=True):
    r = random.Random(77); X = np.linspace(-420, 420, 25); Z = np.concatenate([np.linspace(0, 300, 13), np.linspace(340, back, 4)])
    for i in range(len(X) - 1):
        for j in range(len(Z) - 1):
            x0, x1, z0, z1 = X[i], X[i + 1], Z[j], Z[j + 1]; inn = abs((x0 + x1) / 2) < 110 and (z0 + z1) / 2 < 240; c = mix(GRASS, DIRT, .55 if inn else r.uniform(0, .30)); c = sh(c, r.uniform(.95, 1.05)) if z0 > 5 else (206, 190, 150)
            S.poly([(x0, hill(x0, z0), z0), (x1, hill(x1, z0), z0), (x1, hill(x1, z1), z1), (x0, hill(x0, z1), z1)], c, 0, bias=26)
    G = lambda x, z: V(x, hill(x, z), z)
    def run(p, q, h, seed, k=5, d=dmg * .7):
        for i in range(k): a = G(lerp(p[0], q[0], i / k), lerp(p[1], q[1], i / k)); b = G(lerp(p[0], q[0], (i + 1) / k), lerp(p[1], q[1], (i + 1) / k)); S.wall(a, b, h, dmg=d * random.Random(seed + i).uniform(.4, 1.4), seed=seed + i, step=8, joints=5)
    run((-112, 14), (112, 14), 12, 300, 6, dmg * .35); run((-112, 14), (-34, 238), 10, 310, 6); run((112, 14), (34, 238), 10, 320, 6)
    for i, (x, z, rr, h) in enumerate(((-112, 14, 8, 18), (112, 14, 8, 17), (-84, 92, 6, 15), (84, 92, 6, 15), (-58, 168, 6, 14), (58, 168, 6, 14), (0, 14, 6, 15))): S.tower(x, hill(x, z), z, rr, h, dmg=dmg * (.7 if i in (2, 4, 5) else .2), seed=40 + i)
    for x, z, rr, h in ((-70, 6, 10, 20), (-30, 6, 10, 22)): S.tower(x, 0, z, rr, h, col=STONE, seed=int(x), dmg=0)     # lower castle on the shore
    S.wall((-70, 0, 2), (-30, 0, 2), 14, seed=9); S.box(V(-50, 0, 16), V(1, 0, 0), V(0, 0, 1), 13, 19, 9, STONE)
    hs = []
    for k in range(400):
        x, z = r.uniform(-92, 92), r.uniform(34, 205)
        if abs(x) > 98 - z * .33 or any(abs(x - a) < 13 and abs(z - b) < 12 for a, b in hs) or (abs(x) < 9): continue
        hs.append((x, z)); S.house(x, hill(x, z) - .5, z, r.uniform(8, 12), r.uniform(7, 9), r.choice([6, 6, 9]), r.uniform(-12, 12), col=r.choice([(230, 212, 176), (216, 190, 152), (236, 224, 196), (206, 176, 138)]), seed=k, dmg=dmg * .7)
        if len(hs) > 46: break
    S.house(6, hill(6, 120), 120, 13, 22, 11, 86, col=(236, 226, 200), seed=2, win=False); S.box(V(-6, hill(-6, 110), 110), V(1, 0, 0), V(0, 0, 1), 3, 26, 3, (232, 216, 184)); S.house(-6, hill(-6, 110) + 26, 110, 7.4, 7.4, .4, 0, col=STONE, win=False, seed=3)
    y = hill(0, 250)                                                                                    # upper castle
    for (a, b, sd) in (((-36, 232), (36, 232), 1), ((-36, 276), (36, 276), 2), ((-36, 232), (-36, 276), 3), ((36, 232), (36, 276), 4)): S.wall((a[0], y, a[1]), (b[0], y, b[1]), 17, dmg=dmg, seed=60 + sd, step=7)
    for i, (x, z) in enumerate(((-36, 232), (36, 232), (-36, 276), (36, 276))): S.tower(x, y, z, 8, 22, dmg=dmg * (1 if i != 1 else .5), seed=70 + i, flag=flag if i == 1 and dmg < .5 else None)
    S.box(V(4, y, 256), V(1, 0, 0), V(0, 0, 1), 9, 24 * (1 - dmg * .5), 8, STONE);
    if dmg < .5: S.house(4, y + 24, 256, 19, 17, 1.0, 0, col=STONE, seed=5, win=False)


def far_shore(pen, hz, seed=5, left=True):
    for k, (a, c) in enumerate(((150, (156, 170, 174)), (96, (134, 150, 146)), (52, (116, 132, 112)))): ridge(pen, hz - 18 + k * 6, a, c, seed=seed + k * 3, bottom=hz + 30)


def finish(pen, s=.03, seed=5):
    im = pen.result(); a = im.getchannel("A"); rgb = texture(im.convert("RGB"), seed=seed, s=s); rgb.putalpha(a); return rgb
def reg(name, hz, k): CAM12[name] = (hz, k)
def man(name, g): hz, k = CAM12[name.split("@")[0]]; return (g - hz) * k
def flatcam(S, name, floor=0.0):
    if name not in ("cn_mar", "cn_mar_rota", "cn_mar_sf", "adarve", "adarve_roto"): S.foot = 0.0
    reg(name, S.hz, 1.78 / max(.2, S.o[1] - floor))      # h px = man / camera height * (g - horizon)


def p_mar_city(dmg=0.0, name="cn_mar", flag=((240, 236, 226), "aspa")):
    def f():
        pen = Pen(); S = Scene((-20, 24, -330), 1, 1.5, 46, haze=1500); flatcam(S, name); hz = S.hz
        for k, (y, a, c) in enumerate(((hz - 330, 190, (176, 186, 190)), (hz - 250, 150, (158, 170, 168)), (hz - 150, 120, (140, 154, 136)))): ridge(pen, y, a, c, seed=21 + k, bottom=hz + 20, outline=mix(OUT, HAZE, .7), w=2)
        castelnuovo(S, dmg, back=520, flag=flag); sea(pen, S.P((0, 0, 4))[1] - 2); S.paint(pen)
        y = S.P((0, 0, 0))[1]; sea(pen, y + 4, seed=9); [pen.line([(x, y + 6 + (i % 3) * 3), (x + 90, y + 4 + (i % 3) * 3)], (232, 240, 236), 3) for i, x in enumerate(range(-20, W, 70))]; return finish(pen)
    return f


def p_monte(dmg=0.0, name="cn_monte"):
    def f():
        pen = Pen(); S = Scene((-95, 132, 420), 163, -13, 50, haze=1700); reg(name, S.hz, .0); hz = S.hz; far_shore(pen, hz, 31); sea(pen, hz + 10, 900, seed=3, n=220); S.q = []; castelnuovo(S, dmg, back=400); S.paint(pen)
        pen.poly([(-40, 905), (400, 850), (900, 880), (1400, 842), (W + 40, 890), (W + 40, H + 40), (-40, H + 40)], fill=(150, 144, 92), outline=OUT, w=4); r = random.Random(4); [bush(pen, r.uniform(0, W), r.uniform(890, 930), r.uniform(16, 30), seed=i) for i in range(14)]; reg(name, 560, .95); return finish(pen)
    return f


def p_aerea(dmg=0.0, name="cn_aerea"):
    def f():
        pen = Pen(); S = Scene((-310, 200, -190), 43, -22, 50, haze=2200); hz = S.hz; far_shore(pen, hz + 8, 41); land(pen, hz + 12, H, (150, 154, 112), (140, 142, 92), n=40); castelnuovo(S, dmg, back=700); P = [S.P((x, 0, 2)) for x in np.linspace(-600, 900, 30)]
        pen.poly([(x, y) for x, y in P if -3000 < x < 5000] + [(W + 2000, H + 60), (-2000, H + 60)], fill=SEA1, outline=None); S.paint(pen); a = max(p[1] for p in P); r = random.Random(3)
        for _ in range(150): x, y = r.uniform(-20, W), r.uniform(420, H); C = (y - P[0][1]); pen.line([(x, y), (x + 26, y - 3), (x + 52, y)], (150, 184, 188), 2) if y > np.interp(x, [p[0] for p in P], [p[1] for p in P]) + 12 else None
        reg(name, 300, .1); return finish(pen)
    return f


def p_muralla(dmg=0.0, breach=False, name="muralla", tw=36, th_=16):
    """outside the town wall: the attackers' view"""
    def f():
        pen = Pen(); S = Scene((0, 5.2, -25), 0, 1.0, 58, haze=800); flatcam(S, name); hz = S.hz; ridge(pen, hz - 260, 110, (172, 184, 184), seed=51, bottom=hz + 20, outline=mix(OUT, HAZE, .7), w=2); ridge(pen, hz - 150, 90, (150, 158, 134), seed=53, bottom=hz + 20, outline=mix(OUT, HAZE, .6), w=2)
        C = Scene((-40, 10, -40), 8, 5.5, 58, haze=900); r = random.Random(8)
        y = 46; S.foot = 16;
        for (a, b, sd) in (((20, 150), (74, 150), 1), ((20, 150), (20, 190), 3), ((74, 150), (74, 190), 4)): S.wall((a[0], y, a[1]), (b[0], y, b[1]), 15, dmg=dmg, seed=160 + sd, step=7, joints=4)
        for i, (x, z) in enumerate(((20, 150), (74, 150))): S.tower(x, y - 6, z, 7, 26, dmg=dmg * .8, seed=170 + i, flag=((240, 236, 226), "aspa") if i == 0 and dmg < .9 else None)
        S.poly([(-140, 8, 95), (140, 8, 95), (120, 44, 148), (-40, 44, 148)], (160, 152, 106), 0, bias=60)
        for k in range(22): x = r.uniform(-75, 75); z = r.uniform(52, 110); S.foot = min(16, max(0, (z - 50) * .55) / .75); S.house(x, max(0, (z - 50) * .55), z, r.uniform(8, 12), 8, r.choice([6, 9]), r.uniform(-15, 15), col=r.choice([(230, 212, 176), (216, 190, 152), (236, 224, 196)]), seed=k + 200, dmg=dmg)
        land(pen, hz - 4, H + 20, (156, 152, 102), (170, 146, 102), seed=6, n=240)
        S.foot = 0; W_ = [(-90, -34, 0), (-34, -9, dmg * .5), (-9, 9, .96 if breach else dmg * .6), (9, 36, dmg * .7), (36, 90, dmg * .3)]
        for i, (a, b, d) in enumerate(W_): S.wall((a, 0, 26), (b, 0, 26), 11.5, dmg=d, seed=180 + i, th=2.6, step=4.5, joints=16)
        S.tower(-34, 0, 25, 6, 16, dmg=0 if dmg < .9 else .25, seed=191); S.tower(tw, 0, 25, 6, th_, dmg=.85 if dmg >= .6 else 0, seed=193, flag=((240, 236, 226), "aspa") if tw < 30 and dmg < .5 else None)
        if breach: S.rubble(0, 0, 22, 10, 9, 130, 5); S.rubble(0, 0, 17, 12, 5, 40, 6, s0=.2, s1=.6)
        if dmg >= .6: S.rubble(tw, 0, 19, 8, 7, 80 if tw > 30 else 150, 7)
        elif dmg: S.rubble(12, 0, 22, 12, 3, 30, 8, s0=.2, s1=.6)
        S.paint(pen); return finish(pen)
    return f


def p_adarve(dmg=0.0, name="adarve"):
    """on the wall: the walk runs away from us, town on the left, sea on the right"""
    def f():
        pen = Pen(); y = 13.0; S = Scene((-.3, y + 2.35, -5.2), 4, -2.0, 62, haze=900); flatcam(S, name, y); hz = S.hz; far_shore(pen, hz, 61); sea(pen, hz + 8, seed=12, n=240); S.poly([(-400, 0, 20), (-2.6, 0, 20), (-2.6, 0, 400), (-400, 30, 400)], (162, 152, 108), 0, bias=400, flat=True); r = random.Random(9)
        for k in range(46): x, z = -r.uniform(10, 95), r.uniform(12, 150); S.house(x, (z * .05), z, r.uniform(8, 11), 8, r.choice([5, 6, 8]), r.uniform(-14, 14), col=r.choice([(230, 212, 176), (216, 190, 152), (236, 224, 196)]), seed=k + 300, dmg=dmg * .6)
        for i in range(26):
            z0, z1 = -8 + i * 3.0, -5 + i * 3.0; d = 70 - i; S.poly([(-2.6, y, z0), (2.4, y, z0), (2.4, y, z1), (-2.6, y, z1)], sh((198, 180, 146), 1.02 if i % 2 else .97), .6, d=None); S.poly([(-2.6, y, z0), (-2.6, y, z1), (-2.6, y - 14, z1), (-2.6, y - 14, z0)], STONE, .6); S.poly([(3.1, y + 1.0, z0), (3.1, y + 1.0, z1), (3.1, y - 14, z1), (3.1, y - 14, z0)], STONE2, .6)
            hh = 1.0 if not dmg or r.random() > dmg * .6 else r.uniform(.2, .8); S.poly([(2.4, y, z0), (2.4, y, z1), (2.4, y + hh, z1), (2.4, y + hh, z0)], STONE, .8, deco=S.courses((2.4, y, z0), (2.4, y, z1), y, y + hh, i + 400, 3, STONE)); S.poly([(2.4, y + hh, z0), (2.4, y + hh, z1), (3.1, y + hh, z1), (3.1, y + hh, z0)], sh(STONE, 1.08), .8)
            if r.random() > dmg * .8: S.box(V(2.75, y + hh, z0 + .85), V(0, 0, 1), V(1, 0, 0), .80, 1.15, .35, STONE)
        S.tower(1.0, y - 14, 74, 7, 23, seed=402, dmg=dmg * .6, flag=((240, 236, 226), "aspa") if dmg < .5 else None)
        if dmg: S.rubble(-1.6, y, 9, 1.0, 12, 26, 6, s0=.08, s1=.34); S.rubble(1.6, y, 18, .9, 14, 26, 7, s0=.08, s1=.34)
        S.paint(pen); return finish(pen)
    return f


def p_patio(dmg=0.0, name="alto"):
    """inside the upper castle"""
    def f():
        pen = Pen(); S = Scene((0, 4.2, -17), 0, 0.0, 60, haze=900); flatcam(S, name); hz = S.hz; ridge(pen, hz - 130, 100, (164, 176, 172), seed=71, bottom=hz + 20, outline=mix(OUT, HAZE, .6), w=2)
        land(pen, hz - 2, H + 20, (184, 162, 122), (190, 164, 120), seed=7, n=230, kind="dirt")
        for sd, x in ((1, -17), (2, 17)): [S.wall((x, 0, a), (x, 0, b), 9, dmg=dmg * k, seed=410 + sd * 10 + i, th=2, step=5, joints=12) for i, (a, b, k) in enumerate(((-14, 2, .2), (2, 14, .9), (14, 26, .7)))]
        for i, (a, b, d) in enumerate(((-17, -5, dmg * .6), (-5, 5, .94 if dmg > .5 else 0), (5, 17, dmg * .8))): S.wall((a, 0, 26), (b, 0, 26), 10, dmg=d, seed=440 + i, th=2, step=4, joints=14)
        S.tower(-17, 0, 26, 5, 15, dmg=dmg * .9, seed=451); S.tower(17, 0, 26, 5, 15, dmg=dmg * .5, seed=452, flag=((240, 236, 226), "aspa") if dmg < .9 else None); S.house(-11, 0, 17, 8, 7, 5, 0, col=STONE, seed=453, dmg=dmg * 1.2)
        if dmg < .5: S.poly([(-2.2, 0, 24.9), (2.2, 0, 24.9), (2.2, 4, 24.9), (1.4, 5.4, 24.9), (0, 6, 24.9), (-1.4, 5.4, 24.9), (-2.2, 4, 24.9)], (74, 54, 42), 1.6, bias=-2, lit=1)
        if dmg > .3: S.rubble(0, 0, 23, 6, 6, 90, 8); S.rubble(-15, 0, 9, 2.4, 12, 40, 9); S.rubble(15, 0, 10, 2.4, 12, 40, 10)
        S.paint(pen)
        if dmg < .5:
            for x in (-640, 660): [pen.ellipse(W / 2 + x + k * 54, 742 - (k % 2) * 0, 27, 34, fill=(126, 84, 52), outline=OUT, w=4) for k in range(3)]
        return finish(pen)
    return f


def p_plaza(dmg=0.0, name="plaza"):
    def f():
        pen = Pen(); S = Scene((0, 3.8, -15), 0, 2.0, 62, haze=700); flatcam(S, name); hz = S.hz; ridge(pen, hz - 260, 110, (168, 178, 176), seed=81, bottom=hz + 20, outline=mix(OUT, HAZE, .6), w=2); land(pen, hz - 2, H + 20, (196, 176, 138), (204, 184, 146), seed=8, n=60, kind="dirt"); r = random.Random(5)
        S.poly([(-90, 2, 60), (90, 2, 60), (60, 40, 150), (-60, 40, 150)], (158, 150, 104), 0, bias=90, flat=True)
        for i in range(15):
            for j in range(22): x0, z0 = -11 + i * 1.5, -10 + j * 1.6; S.poly([(x0, 0, z0), (x0 + 1.5, 0, z0), (x0 + 1.5, 0, z0 + 1.6), (x0, 0, z0 + 1.6)], sh((206, 188, 152), r.uniform(.93, 1.04)), .5, bias=20)
        for k, (x, z, w, h, c) in enumerate(((-15.5, -3, 9, 9, (226, 206, 166)), (-15.5, 7, 9, 7, (206, 172, 132)), (-15.5, 17, 9, 10, (234, 222, 194)), (15.5, -3, 9, 7, (214, 186, 146)), (15.5, 7, 9, 10, (232, 214, 180)), (15.5, 17, 9, 8, (212, 178, 140)))): S.house(x, 0, z, 9, 9.6, h, 90, col=c, seed=500 + k, dmg=dmg * .8)
        S.house(1.5, 0, 33, 12, 15, 10, 90, col=(238, 228, 204), seed=511, win=False); S.box(V(-7, 0, 29), V(1, 0, 0), V(0, 0, 1), 2.1, 19, 2.1, (230, 214, 182)); S.house(-7, 19, 29, 5, 5, .5, 0, col=STONE, win=False, seed=3); S.poly([(.2, 0, 25.4), (2.8, 0, 25.4), (2.8, 3.4, 25.4), (1.5, 4.6, 25.4), (.2, 3.4, 25.4)], (84, 58, 44), 1.4, bias=-3, lit=1); S.poly([(1.5 + math.cos(a) * 1.1, 7.6 + math.sin(a) * 1.1, 25.4) for a in np.linspace(0, 6.28, 14)[:-1]], (96, 110, 124), 1.4, bias=-3, lit=1)
        S.foot = 16
        for (a, b, sd) in (((-18, 150), (34, 150), 1),): S.wall((a[0], 44, a[1]), (b[0], 44, b[1]), 15, dmg=dmg, seed=520, step=7, joints=4)
        [S.tower(x, 40, 150, 7, 25, dmg=dmg * .7, seed=521 + i, flag=((240, 236, 226), "aspa") if i and dmg < .5 else None) for i, x in enumerate((-18, 34))]
        if dmg: S.rubble(-9.5, 0, 8, 1.6, 14, 50, 12, s0=.15, s1=.6); S.rubble(9.5, 0, 10, 1.6, 14, 40, 13, s0=.15, s1=.6)
        S.paint(pen); return finish(pen)
    return f


def p_bajo(dmg=.3, name="bajo"):
    """under the lower castle, by the water"""
    def f():
        pen = Pen(); S = Scene((2.2, 3.9, -13), -2, 1, 60, haze=900); flatcam(S, name); hz = S.hz; far_shore(pen, hz, 91); sea(pen, hz + 8, seed=15, n=220); G = [(-30, 0, -14), (6.5, 0, -14), (7.5, 0, 10), (5, 0, 40), (9, 0, 90), (-60, 0, 90)]; S.poly(G, (190, 166, 124), 0, bias=300, flat=True); r = random.Random(6)
        for i in range(34): z = -11 + i * 2.2; x = 7 + math.sin(i * 1.3) * .7 - (1.5 if z > 25 else 0); S.rubble(x, 0, z, 1.0, 2, 3, 600 + i, col=(168, 156, 136), s0=.3, s1=.9)
        S.wall((-8, 0, -12), (-8, 0, 12), 14, dmg=0, seed=611, th=3, step=5, joints=22); S.tower(-6, 0, 16, 5.6, 19, col=STONE, seed=612); S.wall((-4, 0, 20), (-3, 0, 48), 11, dmg=dmg, seed=613, th=2.4, joints=10); S.tower(-2, 0, 52, 5, 15, dmg=dmg, seed=614)
        for k in range(16): S.house(-r.uniform(10, 50), 10 + k * .6, 50 + k * 4, 9, 8, 7, r.uniform(-10, 10), seed=620 + k, dmg=.6 if dmg else 0)
        S.paint(pen)
        for _ in range(60): x, y = r.uniform(150, 1500), r.uniform(hz + 60, H); q = S.P((6, 0, 0)); pen.ellipse(x, y, 10 * (y - hz) / 400, 4 * (y - hz) / 400, fill=(176, 152, 112), outline=None, w=0) if x < 1150 - (H - y) * .5 else None
        return finish(pen)
    return f


def p_playa(name="playa", town=True, tower=False):
    def f():
        pen = Pen(); hz = 430; reg(name, hz, .62); far_shore(pen, hz, 101 if not tower else 131); sea(pen, hz + 6, 760, seed=17, n=240)
        if town:
            S = Scene((300, 30, -470), -42, -3.0, 46, haze=1300); castelnuovo(S, 0, back=420, flag=None); S.paint(pen)
            P = [S.P((x, 0, 1)) for x in np.linspace(-700, 420, 24)]; P = [q for q in P if -500 < q[0] < 2400]; pen.poly(P + [(max(P[-1][0], 2000), 700), (-60, 700)], fill=mix(SEA0, SEA1, .25), outline=None); sea(pen, max(q[1] for q in P) + 2, 780, c0=mix(SEA0, SEA1, .25), seed=18, n=150)
        if tower:
            S = Scene((0, 16, -120), 0, -3.06, 50, haze=800); r = random.Random(3); [S.house(-90 + k * 9 + r.uniform(-2, 2), 0, 30 + (k % 3) * 14, 9, 9, r.choice([8, 11, 14]), r.uniform(-8, 8), col=r.choice([(232, 206, 164), (220, 180, 140), (240, 226, 196)]), seed=700 + k) for k in range(15)]; S.tower(62, 0, 14, 5, 30, col=(226, 208, 172), seed=720, roof=True); S.poly([(50, 0, 8), (80, 0, 8), (80, 2.4, 8), (50, 2.4, 8)], STONE, 1); S.paint(pen); sea(pen, 560, 780, c0=mix(SEA0, SEA1, .35), seed=18, n=120)
        pts = [(x, 742 + 22 * math.sin(x * .004 + 1) + 6 * math.sin(x * .02)) for x in range(-40, W + 80, 40)]; pen.poly([(x, y - 16) for x, y in pts] + [(W + 60, H), (-40, H)], fill=(226, 236, 230), outline=None); pen.poly(pts + [(W + 60, H + 40), (-40, H + 40)], fill=(216, 196, 150), outline=mix(OUT, (216, 196, 150), .5), w=3); r = random.Random(2)
        for _ in range(130): x, y = r.uniform(0, W), r.uniform(790, H); s = 2 + 8 * (y - 780) / 300; pen.ellipse(x, y, s, s * .5, fill=sh((206, 184, 140), r.uniform(.85, 1.1)), outline=sh((206, 184, 140), .6), w=1) if r.random() < .5 else pen.line([(x, y), (x + s * 8, y + 2)], (200, 178, 132), 2)
        return finish(pen)
    return f


def p_bateria(dmg=0.0, name="bateria"):
    """the Ottoman battery: gun platform in front, the town across the valley"""
    def f():
        pen = Pen(); S = Scene((-300, 82, 210), 101, -7, 44, haze=1300); hz = S.hz; far_shore(pen, hz, 111); sea(pen, hz + 8, 800, seed=19, n=160); S2 = S; castelnuovo(S, dmg, back=420); S.paint(pen)
        pts = [(x, 790 + 14 * math.sin(x * .006)) for x in range(-40, W + 80, 40)]; pen.poly(pts + [(W + 60, H + 40), (-40, H + 40)], fill=(172, 144, 100), outline=OUT, w=4); r = random.Random(12)
        for _ in range(170): x, y = r.uniform(0, W), r.uniform(806, H); s = 3 + 10 * (y - 800) / 280; pen.ellipse(x, y, s, s * .45, fill=sh((172, 144, 100), r.uniform(.8, 1.12)), outline=sh((172, 144, 100), .6), w=1) if r.random() < .5 else pen.line([(x, y), (x + s * 5, y + 2)], (146, 120, 82), 2)
        reg(name, 470, .95); return finish(pen)
    return f


def p_campo(name="campo_turco"):
    def f():
        pen = Pen(); hz = 520; reg(name, hz, .80);
        for k, (a, c) in enumerate(((200, (170, 180, 184)), (130, (150, 160, 150)), (70, (134, 144, 112)))): ridge(pen, hz - 70 + k * 26, a, c, seed=121 + k, bottom=hz + 40, outline=mix(OUT, HAZE, .6), w=2)
        land(pen, hz, H + 20, (164, 158, 108), (176, 154, 106), seed=10, n=260); r = random.Random(14); T = [(RED, (238, 226, 196)), ((70, 100, 110), (230, 214, 170)), ((206, 166, 80), (150, 50, 46)), ((96, 116, 80), (236, 226, 196)), ((238, 230, 210), (170, 60, 50))]
        L = [(r.uniform(-40, W + 40), hz + 14 + i * 3.6, 60 + i * 5.0) for i in range(34)] + [(130, 742, 420), (1790, 752, 440), (520, 690, 300), (1380, 692, 310)]
        for i, (x, g, s) in enumerate(L): q = Rig(x, g, s, "day", pitch=7, lw=max(.8, s * .0060)); a, b = T[i % 5]; things3.tent3(q, V(0, 0, 0), col=a, col2=b, flag=(RED, "moon", WHITE) if i % 4 == 0 else None); q.flush(pen, contour=False)
        return finish(pen)
    return f


def p_termo(name="termopilas"):
    """the pass in 480 BC: mountain on the left, sea on the right, an old wall across the road"""
    def f():
        pen = Pen(); S = Scene((1, 4.0, -13), 4, .5, 60, haze=800); flatcam(S, name); hz = S.hz; far_shore(pen, hz, 141); sea(pen, hz + 8, seed=21, n=240); r = random.Random(16); X = lambda z: -7 + 2.2 * math.sin(z * .05)
        for i in range(44):
            z0, z1 = -14 + i * 4, -10 + i * 4; a0, a1 = X(z0), X(z1); b0, b1 = a0 + 13 + math.sin(z0 * .11), a1 + 13 + math.sin(z1 * .11); S.poly([(a0, 0, z0), (b0, 0, z0), (b1, 0, z1), (a1, 0, z1)], sh((196, 172, 126), r.uniform(.97, 1.03)), 0, bias=60); S.poly([(b0, 0, z0), (b1, 0, z1), (b1 + 2, -5, z1), (b0 + 2, -5, z0)], (156, 140, 112), .7, bias=40)
            py = 0.0; q0, q1 = (a0, 0.0), (a1, 0.0); rn = random.Random(i // 1 + 900); rm = random.Random(i + 901)
            for lv in range(6): f0, f1 = 5 + lv * 5 + rn.uniform(0, 4), 5 + lv * 5 + rm.uniform(0, 4); n0, n1 = (a0 - 2.0 * (lv + 1) - rn.uniform(0, 3), f0 * 1.25), (a1 - 2.0 * (lv + 1) - rm.uniform(0, 3), f1 * 1.25); rm.uniform(0, 1); S.poly([(q0[0], q0[1], z0), (q1[0], q1[1], z1), (n1[0], n1[1], z1), (n0[0], n0[1], z0)], sh(mix((178, 158, 128), (140, 146, 100), .12 * lv), rn.uniform(.86, 1.08)), .8, bias=2); q0, q1 = n0, n1
        S.wall((X(27), 0, 27), (X(27) + 6.5, 0, 27), 2.2, col=(176, 164, 140), cren=False, dmg=.5, seed=902, th=1.4, step=1.5, joints=8); S.rubble(X(27) + 7, 0, 26, 1.0, 2, 16, 903, s0=.2, s1=.5); S.paint(pen)
        for i in range(16): x, z = X(6 + i * 5) + .6, 6 + i * 5; q = S.P((x, 0, z)); bush(pen, q[0], q[1], 260 / (z + 12), (110, 120, 70), seed=i)
        return finish(pen)
    return f


def p_persia(name="persia"):
    def f():
        pen = Pen(); hz = 500; reg(name, hz, .9);
        for k, (a, c) in enumerate(((170, (190, 178, 160)), (110, (176, 160, 128)), (60, (168, 150, 108)))): ridge(pen, hz - 50 + k * 20, a, c, seed=151 + k, bottom=hz + 40, outline=mix(OUT, HAZE, .6), w=2)
        land(pen, hz, H + 20, (196, 172, 120), (206, 180, 128), seed=11, n=200, kind="dirt"); r = random.Random(17)
        for i in range(30): s = 50 + i * 2.4; q = Rig(r.uniform(-30, W + 30), hz + 8 + i * 2.6, s, "day", pitch=7, lw=1); things3.tent3(q, V(0, 0, 0), col=[(150, 60, 90), (60, 100, 120), (210, 170, 90)][i % 3], col2=(236, 222, 188), n=8); q.flush(pen, contour=False)
        return finish(pen)
    return f


# ------------------------------------------------------------------ interiors in one-point perspective
def hall(name, wall=(196, 170, 130), floor=((198, 178, 146), (150, 112, 84)), w=11.0, h=7.5, d=22.0, deco="tapestry", c1=RED, c2=GOLD, win=True, ceil=(120, 84, 58), dais=True, seed=1):
    def f():
        pen = Pen(); pen.poly([(-20, -20), (W + 20, -20), (W + 20, H + 20), (-20, H + 20)], fill=sh(wall, .8), outline=None); S = Scene((0, 2.5, -9), 0, 1.5, 60, haze=9000); flatcam(S, name); x0, x1 = -w / 2 * 1.5, w / 2 * 1.5; n = 9
        for i in range(n + 2):
            z0, z1 = -8.5 + i * d / n, -8.5 + (i + 1) * d / n
            if z0 >= d - 8.6: break
            for j in range(10): a, b = lerp(x0, x1, j / 10), lerp(x0, x1, (j + 1) / 10); S.poly([(a, 0, z0), (b, 0, z0), (b, 0, z1), (a, 0, z1)], floor[(i + j) % 2], .6, flat=True, bias=30)
            for x, s in ((x0, 1), (x1, -1)):
                S.poly([(x, 0, z0), (x, 0, z1), (x, h, z1), (x, h, z0)], wall, .8, lit=.82 if s > 0 else .96); S.poly([(x, 0, z0), (x, 0, z1), (x, .9, z1), (x, .9, z0)], sh(wall, .78), .8, lit=.9, bias=-.1)
                if i % 2 == 1: S.box(V(x + s * .22, 0, z0), V(0, 0, 1), V(1, 0, 0), .30, h, .30, sh(wall, 1.12))
                elif win and s > 0: m = (z0 + z1) / 2; S.poly([(x + .03, 2.2, m - .75), (x + .03, 2.2, m + .75), (x + .03, 5.0, m + .75), (x + .03, 5.8, m), (x + .03, 5.0, m - .75)], (206, 226, 226), 2.2, lit=1, bias=-.5); S.poly([(x + .04, 2.2, m - .04), (x + .04, 2.2, m + .04), (x + .04, 5.7, m + .04), (x + .04, 5.7, m - .04)], (90, 70, 54), 0, lit=1, bias=-.6)
                elif deco in ("tapestry", "palace"): m = (z0 + z1) / 2; S.poly([(x + s * .04, 1.8, m - .85), (x + s * .04, 1.8, m + .85), (x + s * .04, 5.6, m + .85), (x + s * .04, 5.6, m - .85)], c1, 2, lit=.95, bias=-.5); S.poly([(x + s * .05, 2.3, m), (x + s * .05, 3.7, m + .5), (x + s * .05, 5.1, m), (x + s * .05, 3.7, m - .5)], c2, 1, lit=1, bias=-.6)
            S.poly([(x0, h, z0), (x1, h, z0), (x1, h, z1), (x0, h, z1)], ceil, 0, lit=.9, bias=20); S.box(V(0, h - .5, z0), V(1, 0, 0), V(0, 0, 1), -x0, .5, .22, sh(ceil, .85))
        zb = d - 8.5; S.poly([(x0, 0, zb), (x1, 0, zb), (x1, h, zb), (x0, h, zb)], wall, 1, lit=1.02, bias=10)
        if dais: [S.box(V(0, k * .22, zb - 2.2 + k * .5), V(1, 0, 0), V(0, 0, 1), 3.6 - k * .6, .22, 2.0 - k * .5, sh((176, 60, 52), 1 - k * .06)) for k in range(2)]
        if deco in ("tapestry", "palace", "papal", "ducal"):
            S.poly([(-2.1, .4, zb - .05), (2.1, .4, zb - .05), (2.1, 5.8, zb - .05), (-2.1, 5.8, zb - .05)], c1, 2.4, lit=1, bias=8); S.poly([(-2.9, 5.5, zb - 1.3), (2.9, 5.5, zb - 1.3), (2.5, 6.4, zb - .1), (-2.5, 6.4, zb - .1)], sh(c1, .86), 2.4, lit=1, bias=-1)
            for k in range(9): S.poly([(-2.9 + k * .644, 5.5, zb - 1.31), (-2.9 + (k + 1) * .644, 5.5, zb - 1.31), (-2.9 + (k + .5) * .644, 5.05, zb - 1.31)], c2, 1.2, lit=1, bias=-1.2)
        if deco == "papal": [S.poly([(math.cos(a) * r_ + 0, 3.7 + math.sin(a) * r_, zb - .07) for a in np.linspace(0, 6.28, 18)[:-1]], c, 1.4, lit=1, bias=7 - r_) for r_, c in ((1.0, GOLD), (.82, WHITE))]; S.poly([(-.10, 3.0, zb - .1), (.10, 3.0, zb - .1), (.10, 4.4, zb - .1), (-.10, 4.4, zb - .1)], GOLD, 1, lit=1, bias=5); S.poly([(-.45, 3.85, zb - .1), (.45, 3.85, zb - .1), (.45, 4.05, zb - .1), (-.45, 4.05, zb - .1)], GOLD, 1, lit=1, bias=5)
        if deco == "ducal": S.poly([(math.cos(a) * (1.0 + .18 * math.sin(a * 3)), 3.7 + math.sin(a) * .9, zb - .07) for a in np.linspace(0, 6.28, 22)[:-1]], GOLD, 1.4, lit=1, bias=6)
        if deco == "palace": S.poly([(q[0], 2.3 + q[1] * 2.6, zb - .07) for q in ((-.1, 0), (-.3, .35), (-1.3, .25), (-1.1, .8), (-.35, .75), (-.5, 1.05), (0, .9), (.5, 1.05), (.35, .75), (1.1, .8), (1.3, .25), (.3, .35), (.1, 0))], (40, 34, 36), 1.4, lit=1, bias=6)
        S.paint(pen); return texture(pen.result().convert("RGB"), seed=seed, s=.03)
    return f


def p_tienda():
    """Barbarossa's pavilion: striped cloth, rugs, lamps; the entrance opens on the bay"""
    pen = Pen(); reg("tienda", 470, .98); c, d_ = (150, 44, 44), (214, 176, 96); ap = (960, 40); n = 26
    pen.poly([(0, 0), (W, 0), (W, H), (0, H)], fill=(120, 40, 40), outline=None)
    for i in range(n): a, b = -500 + i * (W + 1000) / n, -500 + (i + 1) * (W + 1000) / n; pen.poly([(ap[0] + (a - 960) * .10, -20), (ap[0] + (b - 960) * .10, -20), (b, 420), (a, 420)], fill=sh(c, 1.0) if i % 2 else d_, outline=OUT, w=2.5); pen.poly([(a, 420), (b, 420), (960 + (b - 960) * .93, 780), (960 + (a - 960) * .93, 780)], fill=sh(c, .82) if i % 2 else sh(d_, .84), outline=OUT, w=2.5)
    for i in range(40): x = -10 + i * 50; pen.poly([(x, 404), (x + 50, 404), (x + 25, 452)], fill=(66, 104, 104) if i % 2 else GOLD, outline=OUT, w=2.5)
    pen.poly([(720, 780), (760, 460), (960, 400), (1160, 460), (1200, 780)], fill=(190, 208, 208), outline=OUT, w=5); pen.poly([(742, 620), (1178, 620), (1200, 780), (720, 780)], fill=SEA0, outline=None); pen.poly([(748, 620), (860, 566), (960, 604), (1080, 560), (1176, 620)], fill=(140, 154, 140), outline=mix(OUT, HAZE, .5), w=2)
    for s in (1, -1): pen.poly([(960 + s * 60, 402), (960 + s * 206, 458), (960 + s * 250, 780), (960 + s * 176, 780), (960 + s * 150, 560)], fill=sh(c, .92), outline=OUT, w=4); pen.ellipse(960 + s * 170, 590, 12, 20, fill=GOLD, outline=OUT, w=3)
    pen.poly([(-20, 778), (W + 20, 778), (W + 20, H + 20), (-20, H + 20)], fill=(150, 108, 72), outline=OUT, w=3); pen.poly([(330, 800), (1590, 800), (1860, H + 20), (60, H + 20)], fill=(132, 36, 40), outline=OUT, w=4); pen.poly([(400, 822), (1520, 822), (1740, H + 20), (180, H + 20)], fill=(40, 60, 84), outline=GOLD, w=6)
    for i in range(9):
        for j in range(3): x = lerp(960 + (i - 4) * 112, 960 + (i - 4) * 158, j / 2.0); y = 862 + j * 84; s = 22 + j * 8; pen.poly([(x, y - s * .7), (x + s, y), (x, y + s * .7), (x - s, y)], fill=(178, 60, 52) if (i + j) % 2 else GOLD, outline=OUT, w=2.5)
    for x, y in ((430, 250), (1490, 250)): pen.line([(x, -10), (x, y)], (110, 84, 40), 4); pen.poly([(x - 34, y), (x + 34, y), (x + 46, y + 46), (x, y + 92), (x - 46, y + 46)], fill=(236, 176, 80), outline=OUT, w=4); pen.ellipse(x, y + 44, 15, 22, fill=(255, 240, 190), outline=None, w=0)
    return texture(pen.result().convert("RGB"), seed=22, s=.03)


def p_cubierta(name="cubierta"):
    """a galley deck from the stern: benches on both sides, mast, prow against the sea"""
    def f():
        pen = Pen(); S = Scene((0, 3.1, -9), 0, -4, 60, haze=6000); flatcam(S, name); hz = S.hz; far_shore(pen, hz, 161); sea(pen, hz + 8, seed=23, n=260); wd = lambda z: 4.6 * (1 - max(0, (z - 14) / 18) ** 1.6)
        for i in range(34):
            z0, z1 = -8 + i * 1.0, -7 + i * 1.0
            if wd(z1) <= .15: break
            a, b = wd(z0), wd(z1); S.poly([(-a, 0, z0), (a, 0, z0), (b, 0, z1), (-b, 0, z1)], (186, 142, 92) if i % 2 else (176, 132, 84), .6, flat=True, bias=20)
            for s in (1, -1): S.poly([(s * a, 0, z0), (s * b, 0, z1), (s * b, 1.0, z1), (s * a, 1.0, z0)], (140, 88, 54), .8, lit=.9 if s > 0 else 1.0); S.poly([(s * a, 1.0, z0), (s * b, 1.0, z1), (s * (b + .25), 1.0, z1), (s * (a + .25), 1.0, z0)], (176, 52, 44), .8, lit=1.0); (S.box(V(s * (a + .9) / 2, .0, z0 + .5), V(1, 0, 0), V(0, 0, 1), (a - .9) / 2, .55, .16, (150, 104, 64)) if i % 2 == 0 and 0 < i < 22 else None)
        S.box(V(0, 0, 8), V(1, 0, 0), V(0, 0, 1), .22, 14, .22, WOOD); S.paint(pen); return finish(pen)
    return f


def p_prision():
    pen = Pen(); reg("prision12", 420, .86); S = Scene((0, 2.4, -7), 0, 2, 60, haze=9000); c = (136, 126, 118)
    for i in range(7):
        z0, z1 = -6.5 + i * 2, -4.5 + i * 2; S.poly([(-5, 0, z0), (5, 0, z0), (5, 0, z1), (-5, 0, z1)], (112, 98, 84), .6, flat=True, bias=20)
        for x, s in ((-5, 1), (5, -1)): S.poly([(x, 0, z0), (x, 0, z1), (x, 2.6, z1), (x, 2.6, z0)], c, .8, lit=.8 if s > 0 else .95, deco=S.courses((x, 0, z0), (x, 0, z1), 0, 2.6, i * 3 + s, 12, c))
        P = [(-5 * math.cos(a), 2.6 + 2.2 * math.sin(a)) for a in np.linspace(0, math.pi, 11)]; [S.poly([(p[0], p[1], z0), (q[0], q[1], z0), (q[0], q[1], z1), (p[0], p[1], z1)], sh(c, .74 + .1 * math.sin(k * .6)), .5, lit=1) for k, (p, q) in enumerate(zip(P, P[1:]))]
    z = 7.5; P = [(-5 * math.cos(a), 2.6 + 2.2 * math.sin(a), z) for a in np.linspace(0, math.pi, 11)]; S.poly([(5, 0, z), (-5, 0, z)] + P, sh(c, .9), 1, lit=1, bias=5, deco=S.courses((-5, 0, z), (5, 0, z), .2, 4.0, 77, 40, c)); S.poly([(-.9, 2.5, z - .05), (.9, 2.5, z - .05), (.9, 3.6, z - .05), (0, 4.1, z - .05), (-.9, 3.6, z - .05)], (186, 206, 212), 3, lit=1, bias=4)
    for k in range(5): x = -.72 + k * .36; S.poly([(x - .04, 2.5, z - .1), (x + .04, 2.5, z - .1), (x + .04, 4.0, z - .1), (x - .04, 4.0, z - .1)], (50, 44, 46), 0, lit=1, bias=3)
    S.paint(pen); b = S.P((-.9, 3.0, z)); e = S.P((.9, 3.0, z)); pen.poly([b, e, (1180, H), (560, H)], fill=(220, 232, 226, 36), outline=None);
    for x in (200, 420, 1520, 1730): [pen.ellipse(x, 470 + k * 26, 11, 15, fill=None, outline=(70, 68, 72), w=5) for k in range(7)]
    return texture(pen.result().convert("RGB"), seed=24, s=.04)


def p_constantinopla(name="constantinopla"):
    def f():
        pen = Pen(); hz = 560; reg(name, hz, .8); ridge(pen, hz - 60, 60, (176, 180, 178), seed=171, bottom=hz + 20); r = random.Random(19)
        def dome(x, b, s, col=(150, 160, 164), k=1.0):
            pen.poly([(x - s * 1.25, b), (x + s * 1.25, b), (x + s * 1.25, b - s * .9), (x - s * 1.25, b - s * .9)], fill=(222, 204, 170), outline=OUT, w=2.5); [pen.poly([(x + q * s * .5 - s * .13, b - s * .1), (x + q * s * .5 - s * .13, b - s * .55), (x + q * s * .5, b - s * .72), (x + q * s * .5 + s * .13, b - s * .55), (x + q * s * .5 + s * .13, b - s * .1)], fill=(96, 82, 74), outline=None) for q in (-2, -1, 0, 1, 2)]
            for q in (-1, 1): pen.poly([(x + q * s * .75 + math.cos(a) * s * .5, b - s * .9 - max(0, math.sin(a)) * s * .42) for a in np.linspace(0, math.pi, 10)], fill=sh(col, .95), outline=OUT, w=2.5)
            pen.poly([(x + math.cos(a) * s * .86, b - s * 1.1 - max(0, math.sin(a)) * s * .80) for a in np.linspace(0, math.pi, 16)] + [(x - s * .86, b - s * .9), (x + s * .86, b - s * .9)], fill=col, outline=OUT, w=3); pen.line([(x, b - s * 1.9), (x, b - s * 2.2)], GOLD, 4); pen.ellipse(x + 3, b - s * 2.28, s * .06, s * .06, fill=None, outline=GOLD, w=3); [pen.line([(x + q * s * .4, b - s * 1.1), (x + q * s * .16, b - s * 1.85)], sh(col, .8), 2) for q in (-1, 0, 1)]
        def minaret(x, b, h): w_ = h * .035; pen.poly([(x - w_, b), (x + w_, b), (x + w_ * .8, b - h * .82), (x - w_ * .8, b - h * .82)], fill=(228, 214, 184), outline=OUT, w=2.5); pen.poly([(x - w_, b - h * .82), (x + w_, b - h * .82), (x, b - h)], fill=(110, 122, 132), outline=OUT, w=2.5); [pen.poly([(x - w_ * 1.5, b - h * k), (x + w_ * 1.5, b - h * k), (x + w_ * 1.2, b - h * k + h * .025), (x - w_ * 1.2, b - h * k + h * .025)], fill=(206, 188, 154), outline=OUT, w=2) for k in (.48, .68)]
        pen.poly([(-40, 600), (200, 520), (620, 470), (1000, 450), (1420, 480), (1800, 540), (W + 40, 590), (W + 40, 640), (-40, 640)], fill=(158, 158, 112), outline=None)
        for i in range(90): x = r.uniform(-20, W + 20); b = 560 + r.uniform(-60, 60) + abs(x - 960) * .03; s = r.uniform(20, 36); c = r.choice([(228, 206, 168), (210, 176, 140), (200, 190, 160)]); pen.poly([(x - s, b), (x + s, b), (x + s, b - s), (x - s, b - s)], fill=c, outline=mix(OUT, HAZE, .2), w=2); pen.poly([(x - s * 1.1, b - s), (x + s * 1.1, b - s), (x, b - s * 1.5)], fill=ROOF, outline=mix(OUT, HAZE, .2), w=2)
        for x, b, s, ms in ((330, 520, 74, 2), (960, 486, 130, 4), (1500, 530, 88, 2)): [minaret(x + q * s * 1.6, b + 6, s * 3.0) for q in ((-1, 1) if ms == 2 else (-1.35, -.95, .95, 1.35))]; dome(x, b, s)
        for i in range(60): x = -30 + i * 34; pen.poly([(x, 646), (x + 34, 646), (x + 34, 604), (x, 604)], fill=STONE, outline=OUT, w=2); (pen.poly([(x + 4, 604), (x + 18, 604), (x + 18, 592), (x + 4, 592)], fill=STONE, outline=OUT, w=2))
        [pen.poly([(x - 26, 650), (x + 26, 650), (x + 26, 570), (x - 26, 570)], fill=STONE2, outline=OUT, w=3) for x in range(60, W, 330)]; sea(pen, 646, seed=25, n=230); return finish(pen)
    return f


def p_venecia(name="venecia"):
    def f():
        pen = Pen(); hz = 560; reg(name, hz, .8); sea(pen, hz + 60, seed=26, c0=(132, 172, 166), c1=(70, 120, 122), n=220); b = 640
        pen.poly([(-40, b), (W + 40, b), (W + 40, b - 40), (-40, b - 40)], fill=(214, 200, 170), outline=OUT, w=3)
        pen.poly([(760, b - 36), (1520, b - 36), (1520, 330), (760, 330)], fill=(232, 198, 170), outline=OUT, w=4); r = random.Random(4)
        for i in range(30): [pen.poly([(772 + i * 25, 350 + j * 22), (784 + i * 25, 350 + j * 22), (778 + i * 25, 361 + j * 22)], fill=(212, 168, 146), outline=None) for j in range(7)]
        for i in range(8): x = 806 + i * 96; pen.poly([(x - 26, 470), (x - 26, 420), (x, 392), (x + 26, 420), (x + 26, 470)], fill=(96, 84, 84), outline=OUT, w=3)
        for j, (y, h_) in enumerate(((b - 36, 70), (b - 122, 62))):
            for i in range(16): x = 760 + i * 47.5; pen.poly([(x + 5, y), (x + 5, y - h_ * .6), (x + 23, y - h_), (x + 42, y - h_ * .6), (x + 42, y)], fill=(90, 78, 78), outline=OUT, w=2.5)
            pen.line([(760, y - h_ - 12), (1520, y - h_ - 12)], (240, 230, 210), 8)
        for i in range(25): pen.poly([(762 + i * 30.4, 330), (786 + i * 30.4, 330), (774 + i * 30.4, 300)], fill=(244, 236, 218), outline=OUT, w=2)
        pen.poly([(520, b - 36), (620, b - 36), (620, 190), (520, 190)], fill=(196, 112, 80), outline=OUT, w=4); [pen.line([(x, b - 40), (x, 200)], (170, 92, 66), 3) for x in (545, 570, 595)]; pen.poly([(510, 190), (630, 190), (630, 130), (510, 130)], fill=(238, 228, 206), outline=OUT, w=4); [pen.poly([(x, 186), (x, 152), (x + 10, 142), (x + 20, 152), (x + 20, 186)], fill=(84, 74, 74), outline=None) for x in (522, 548, 574, 600)]; pen.poly([(512, 130), (628, 130), (570, 10)], fill=(92, 138, 124), outline=OUT, w=4); pen.ellipse(570, 6, 7, 9, fill=GOLD, outline=OUT, w=2)
        for i in range(6): x = 30 + i * 78; h_ = 190 + (i * 53 % 90); pen.poly([(x, b - 36), (x + 78, b - 36), (x + 78, b - h_), (x, b - h_)], fill=[(228, 190, 150), (206, 140, 110), (236, 214, 176)][i % 3], outline=OUT, w=3); [pen.poly([(x + 14 + k * 28, b - h_ + 60 + j * 60), (x + 14 + k * 28, b - h_ + 32 + j * 60), (x + 22 + k * 28, b - h_ + 22 + j * 60), (x + 30 + k * 28, b - h_ + 32 + j * 60), (x + 30 + k * 28, b - h_ + 60 + j * 60)], fill=(90, 80, 80), outline=OUT, w=2) for k in range(2) for j in range(int((h_ - 80) / 60))]; pen.poly([(x - 4, b - h_), (x + 82, b - h_), (x + 70, b - h_ - 22), (x + 8, b - h_ - 22)], fill=ROOF, outline=OUT, w=3)
        for i in range(5): x = 1560 + i * 80; h_ = 170 + (i * 61 % 100); pen.poly([(x, b - 36), (x + 80, b - 36), (x + 80, b - h_), (x, b - h_)], fill=[(236, 214, 176), (214, 160, 124), (226, 196, 150)][i % 3], outline=OUT, w=3); pen.poly([(x - 4, b - h_), (x + 84, b - h_), (x + 70, b - h_ - 22), (x + 10, b - h_ - 22)], fill=ROOF, outline=OUT, w=3); [pen.poly([(x + 16 + k * 28, b - h_ + 70), (x + 16 + k * 28, b - h_ + 34), (x + 32 + k * 28, b - h_ + 34), (x + 32 + k * 28, b - h_ + 70)], fill=(90, 80, 80), outline=OUT, w=2) for k in range(2)]
        for x in range(40, W, 120): pen.poly([(x - 6, 720), (x + 6, 720), (x + 5, 600), (x - 5, 600)], fill=(236, 230, 214) if (x // 120) % 2 else RED, outline=OUT, w=2)
        pen.poly([(-40, 860), (W + 40, 846), (W + 40, H + 20), (-40, H + 20)], fill=(206, 190, 160), outline=OUT, w=4); [pen.line([(x, 852), (960 + (x - 960) * 1.5, H)], (176, 160, 132), 3) for x in range(-200, W + 300, 110)]; pen.line([(-40, 940), (W + 40, 934)], (176, 160, 132), 3); return finish(pen)
    return f


def p_hoy(name="herceg_hoy"):
    """Herceg Novi today: promenade, café umbrellas, the old tower over the sea"""
    def f():
        pen = Pen(); S = Scene((1.0, 2.9, -11), 3, 4, 60, haze=900); flatcam(S, name); hz = S.hz; far_shore(pen, hz, 181); sea(pen, hz + 8, seed=27, c0=(130, 184, 196), c1=(52, 124, 150), n=240); r = random.Random(21)
        for i in range(40): z0, z1 = -10 + i * 2, -8 + i * 2; S.poly([(-9, 0, z0), (5, 0, z0), (5, 0, z1), (-9, 0, z1)], (222, 208, 182) if i % 2 else (214, 198, 170), .5, flat=True, bias=40); S.poly([(5, 0, z0), (5, 0, z1), (5, -4, z1), (5, -4, z0)], (190, 174, 146), .6, bias=10); S.poly([(4.7, 0, z0), (4.7, .9, z0), (4.72, .9, z0 + .08), (4.72, 0, z0 + .08)], (70, 92, 104), 1.2); S.poly([(4.7, .86, z0), (4.7, .94, z0), (4.7, .94, z1), (4.7, .86, z1)], (70, 92, 104), .8)
        for k in range(8): S.house(-14, 0, -4 + k * 9.4, 9, 9.6, [10, 7, 13, 10, 8, 12, 9, 11][k], 90, col=[(240, 220, 180), (232, 186, 150), (246, 236, 214), (222, 200, 160)][k % 4], seed=800 + k)
        for k in range(26): z = 40 + k * 5; x = -22 - r.uniform(0, 70); S.house(x, 6 + (-x - 20) * .5, z, 10, 9, r.choice([7, 10]), r.uniform(-12, 12), col=r.choice([(240, 226, 196), (232, 200, 166), (248, 240, 222)]), seed=830 + k)
        S.tower(3, 0, 62, 7, 17, seed=850, col=STONE); S.wall((-9, 0, 64), (3, 0, 64), 11, seed=851); S.paint(pen)
        for i, z in enumerate((34, 24, 16, 9.5)):
            for x in (-6.6,):
                a = S.P((x, 0, z)); k = S.f / (z + 11); pen.line([a, (a[0], a[1] - 2.6 * k)], (120, 110, 100), max(2, .07 * k)); c = [(206, 70, 60), (70, 130, 150), (226, 180, 80), (206, 70, 60)][i]; pen.poly([(a[0] - 1.6 * k, a[1] - 2.2 * k), (a[0], a[1] - 3.0 * k), (a[0] + 1.6 * k, a[1] - 2.2 * k)], fill=c, outline=OUT, w=max(1.5, .04 * k)); pen.poly([(a[0] - .5 * k, a[1] - 2.2 * k), (a[0], a[1] - 3.0 * k), (a[0] + .5 * k, a[1] - 2.2 * k)], fill=WHITE, outline=OUT, w=max(1, .02 * k)); pen.ellipse(a[0], a[1] - .8 * k, .55 * k, .14 * k, fill=(240, 236, 226), outline=OUT, w=max(1.5, .03 * k)); pen.line([(a[0], a[1] - .75 * k), (a[0], a[1])], (90, 90, 96), max(2, .05 * k))
        for z in (52, 30, 13): a = S.P((3.6, 0, z)); k = S.f / (z + 11); pen.line([a, (a[0] + .2 * k, a[1] - 4.6 * k)], OUT, max(3, .34 * k)); pen.line([a, (a[0] + .2 * k, a[1] - 4.6 * k)], (150, 116, 80), max(2, .24 * k)); [pen.poly([(a[0] + .2 * k, a[1] - 4.6 * k), (a[0] + .2 * k + math.cos(q) * 1.2 * k, a[1] - 4.6 * k - math.sin(q) * .9 * k - .35 * k), (a[0] + .2 * k + math.cos(q) * 2.3 * k, a[1] - 4.6 * k - math.sin(q) * 1.0 * k + .5 * k), (a[0] + .2 * k + math.cos(q) * 1.1 * k, a[1] - 4.6 * k - math.sin(q) * .7 * k)], fill=(92, 130, 74), outline=OUT, w=max(1.2, .03 * k)) for q in np.linspace(-.3, math.pi + .3, 9)]
        return finish(pen)
    return f


def p_mar(name="mar12"):
    def f(): pen = Pen(); hz = 430; reg(name, hz, .5); far_shore(pen, hz, 191); sea(pen, hz + 4, seed=28, n=300); return finish(pen)
    return f


def p_estudio():
    """the presenter's room, rebuilt: library, window on the sea, map of the Adriatic, a model of the fortress"""
    pen = Pen(); reg("estudio12", 470, .98); pen.poly([(0, 0), (W, 0), (W, 800), (0, 800)], fill=(96, 112, 110), outline=None); r = random.Random(31)
    for i in range(24): pen.poly([(i * 80, 0), (i * 80 + 80, 0), (i * 80 + 80, 800), (i * 80, 800)], fill=sh((96, 112, 110), 1.0 + .03 * (i % 2)), outline=None)
    pen.poly([(0, 640), (W, 640), (W, 800), (0, 800)], fill=(124, 86, 58), outline=OUT, w=4); [pen.poly([(30 + i * 190, 664), (190 + i * 190, 664), (190 + i * 190, 776), (30 + i * 190, 776)], fill=(136, 96, 64), outline=sh((124, 86, 58), .7), w=3) for i in range(11)]
    for x0 in (30, 1450):
        pen.poly([(x0, 60), (x0 + 440, 60), (x0 + 440, 800), (x0, 800)], fill=(92, 62, 44), outline=OUT, w=5)
        for j in range(5):
            y = 190 + j * 138; pen.poly([(x0 + 14, y - 118), (x0 + 426, y - 118), (x0 + 426, y), (x0 + 14, y)], fill=(62, 42, 32), outline=None); x = x0 + 18
            while x < x0 + 400:
                w_, h_ = r.uniform(16, 34), r.uniform(74, 110); c = r.choice([(150, 52, 44), (56, 92, 104), (206, 176, 116), (86, 108, 76), (44, 44, 54), (176, 112, 60), (226, 214, 186)])
                if x + w_ > x0 + 424: break
                if r.random() < .08: x += 40; continue
                pen.poly([(x, y), (x + w_, y), (x + w_, y - h_), (x, y - h_)], fill=c, outline=OUT, w=2.4); pen.line([(x + 4, y - h_ * .78), (x + w_ - 4, y - h_ * .78)], mix(c, (250, 230, 170), .6), 2.4); pen.line([(x + 4, y - h_ * .2), (x + w_ - 4, y - h_ * .2)], mix(c, (250, 230, 170), .6), 2); x += w_ + 1
            pen.poly([(x0 + 8, y), (x0 + 432, y), (x0 + 432, y + 14), (x0 + 8, y + 14)], fill=(122, 84, 56), outline=OUT, w=3)
    pen.poly([(548, 78), (1372, 78), (1372, 560), (548, 560)], fill=(96, 64, 42), outline=OUT, w=5); pen.poly([(-20, 798), (W + 20, 798), (W + 20, H + 20), (-20, H + 20)], fill=(150, 112, 78), outline=OUT, w=4); [pen.line([(960 + (x - 960) * .8, 800), (960 + (x - 960) * 1.6, H)], (124, 90, 62), 3) for x in range(-300, 2300, 150)]
    pen.poly([(420, 850), (1500, 850), (1720, H + 20), (200, H + 20)], fill=(140, 48, 46), outline=OUT, w=4); pen.poly([(480, 872), (1440, 872), (1610, H + 20), (310, H + 20)], fill=None, outline=GOLD, w=6); im = texture(pen.result().convert("RGB"), seed=33, s=.02); im.paste(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps", "adriatico12.png")).convert("RGB").resize((792, 446), Image.LANCZOS), (564, 96)); return im


def table():
    return {"cn_mar": p_mar_city(), "cn_mar_rota": p_mar_city(.75, "cn_mar_rota"), "cn_mar_sf": p_mar_city(0.0, "cn_mar_sf", None), "cn_monte": p_monte(), "cn_monte_rota": p_monte(.8, "cn_monte_rota"), "cn_aerea": p_aerea(), "cn_aerea_rota": p_aerea(.8, "cn_aerea_rota"),
            "muralla": p_muralla(), "muralla_rota": p_muralla(.55, True, "muralla_rota"), "muralla_torre": p_muralla(.75, False, "muralla_torre"), "torre_a": p_muralla(.25, False, "torre_a", 13, 17), "torre_b": p_muralla(.75, False, "torre_b", 13, 17), "adarve": p_adarve(), "adarve_roto": p_adarve(.6, "adarve_roto"), "alto": p_patio(), "alto_roto": p_patio(.7, "alto_roto"),
            "plaza": p_plaza(), "plaza_rota": p_plaza(.6, "plaza_rota"), "bajo": p_bajo(), "playa": p_playa(), "mesina": p_playa("mesina", False, True), "bateria": p_bateria(), "bateria_rota": p_bateria(.7, "bateria_rota"), "campo_turco": p_campo(), "termopilas": p_termo(), "persia": p_persia(),
            "cubierta": p_cubierta(), "constantinopla": p_constantinopla(), "venecia": p_venecia(), "herceg_hoy": p_hoy(), "mar12": p_mar("mar12")}


IND = {"tienda": p_tienda, "prision12": p_prision, "estudio12": p_estudio,
       "papal": hall("papal", (214, 190, 150), ((224, 206, 170), (170, 96, 80)), deco="papal", c1=(150, 36, 46), c2=GOLD, seed=41), "ducal": hall("ducal", (120, 70, 56), ((214, 190, 150), (90, 74, 70)), deco="ducal", c1=(120, 30, 40), c2=GOLD, win=False, seed=42),
       "palacio": hall("palacio", (206, 186, 150), ((206, 188, 156), (146, 106, 80)), deco="palace", c1=(44, 60, 110), c2=GOLD, seed=43), "topkapi": hall("topkapi", (70, 120, 126), ((224, 206, 170), (70, 100, 120)), deco="tapestry", c1=(150, 44, 46), c2=GOLD, ceil=(60, 90, 96), seed=44),
       "casa_cabos": hall("casa_cabos", (190, 160, 122), ((170, 126, 86), (156, 114, 76)), w=8, h=5.2, d=16, deco="none", dais=False, seed=45)}


def register(BG, plate, over_sky):
    """plates are drawn once and kept on disk; the cameras are kept beside them"""
    import json, glob
    cd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plates")
    for q in glob.glob(os.path.join(cd, "cam_*.json")): CAM12[os.path.basename(q)[4:-5]] = tuple(json.load(open(q)))
    def keep(fn, n):
        def f(): r = fn(); json.dump(CAM12[n], open(os.path.join(cd, "cam_" + n + ".json"), "w")); return r
        return f
    for n, f in table().items(): BG[n] = over_sky("day", n + "_A", keep(f, n))
    for n, f in IND.items(): BG[n] = (lambda n, f: (lambda t: plate(n, f)))(n, keep(f, n))
