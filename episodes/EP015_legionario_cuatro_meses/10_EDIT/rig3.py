# -*- coding: utf-8 -*-
"""v12 — volumetric ink rig. Everything (people, horses, props) is modelled in 3D and drawn as flat ink-cartoon shapes,
so a body can face ANY heading, the head turns on its own, arms and weapons foreshorten, and the camera may look down.

World axes, unit = body height: X screen right, Y up, Z toward the viewer.
Heading psi (deg): 0 faces screen right, 90 faces the camera, 180 left, 270 away.
Body frame: f forward, l toward his LEFT, u up.
A Rig collects items (depth, ops); ops are plain 2D shapes; flush() paints them back to front with an outer contour."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ink import SS, W, H

OUT = (52, 36, 30)
V = lambda *a: np.array(a, float)


def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def mixc(a, b, u): return tuple(int(p + (q - p) * u) for p, q in zip(a[:3], b[:3]))
def mul(c, s): return tuple(int(p * q / 255) for p, q in zip(c[:3], s[:3]))
def unit(v): return v / max(1e-9, float(np.linalg.norm(v)))


LIGHT = {   # direction TO the light (X, Y up, Z to viewer), shadow multiplier, highlight mix, ambient tint
    "day": dict(dir=(-0.55, 0.72, 0.45), sh=(186, 168, 178), hi=((255, 248, 224), 0.20), tint=None),
    "morning": dict(dir=(-0.70, 0.50, 0.50), sh=(180, 166, 184), hi=((255, 238, 200), 0.24), tint=((255, 226, 186), 0.06)),
    "noon": dict(dir=(-0.25, 0.90, 0.35), sh=(176, 156, 160), hi=((255, 250, 230), 0.22), tint=None),
    "golden": dict(dir=(0.80, 0.38, 0.45), sh=(172, 138, 150), hi=((255, 220, 150), 0.34), tint=((255, 196, 120), 0.12)),
    "sunset": dict(dir=(0.85, 0.22, 0.45), sh=(140, 104, 138), hi=((255, 180, 110), 0.40), tint=((226, 130, 90), 0.20)),
    "dawn": dict(dir=(-0.80, 0.30, 0.50), sh=(158, 138, 170), hi=((255, 210, 170), 0.28), tint=((220, 170, 160), 0.14)),
    "overcast": dict(dir=(-0.20, 0.95, 0.30), sh=(176, 176, 190), hi=((240, 242, 248), 0.10), tint=((170, 178, 190), 0.12)),
    "storm": dict(dir=(-0.35, 0.85, 0.40), sh=(134, 142, 166), hi=((210, 224, 244), 0.14), tint=((98, 112, 140), 0.28)),
    "fog": dict(dir=(-0.20, 0.95, 0.30), sh=(190, 190, 198), hi=((240, 242, 246), 0.10), tint=((200, 204, 208), 0.24)),
    "bluehour": dict(dir=(-0.60, 0.62, 0.50), sh=(112, 118, 168), hi=((170, 192, 244), 0.26), tint=((74, 90, 150), 0.34)),
    "night": dict(dir=(-0.60, 0.62, 0.50), sh=(98, 106, 160), hi=((166, 190, 246), 0.28), tint=((60, 76, 136), 0.40)),
    "ember": dict(dir=(0.65, -0.15, 0.75), sh=(112, 74, 84), hi=((255, 178, 96), 0.42), tint=((170, 84, 44), 0.24)),
    "interior": dict(dir=(0.55, 0.60, 0.58), sh=(160, 132, 130), hi=((255, 224, 170), 0.22), tint=((150, 110, 80), 0.08)),
    "candle": dict(dir=(0.50, 0.05, 0.86), sh=(112, 78, 80), hi=((255, 196, 112), 0.36), tint=((150, 90, 50), 0.22)),
    "paper": dict(dir=(-0.55, 0.72, 0.45), sh=(196, 178, 176), hi=((255, 250, 236), 0.16), tint=None),
}
LIGHT["dusk"] = LIGHT["sunset"]
# v15 — the silhouette of the figure thrown on the ground: (sideways per height, toward the viewer per height, darkness, softness)
SHAD = {"day": (.50, .17, 92, .010), "morning": (.78, .25, 92, .010), "noon": (.16, .11, 104, .008), "golden": (-1.05, .30, 100, .012), "sunset": (-1.15, .32, 104, .014), "dawn": (1.0, .30, 84, .014), "bluehour": (.36, .16, 84, .016), "night": (-.42, .17, 80, .016), "overcast": (.10, .085, 60, .030), "storm": (.10, .085, 56, .030), "fog": (.10, .08, 38, .035), "interior": (-.34, .13, 72, .018), "candle": (-.46, .16, 88, .020), "ember": (-.50, .18, 90, .020)}
CASTON = [True]
def cast(pen, im, x0, y0, g, key, h, alpha=1.0):
    """flattens the drawn figure on the floor, away from the sun"""
    if key not in SHAD or not CASTON[0] or h > 900: return
    sx, sy, a, bl = SHAD[key]; z = 2; A = im.getchannel("A").resize((max(1, im.width // z), max(1, im.height // z))); foot = (g * SS - y0) / z
    if foot < 6: return
    Hh = min(foot, A.height + 4); pad = int(6 + bl * h * SS / z * 2); ow, oh = int(A.width + abs(sx) * Hh) + 2 * pad, int(sy * Hh) + 2 * pad; ox = max(0.0, -sx * Hh) + pad
    S_ = A.transform((ow, oh), Image.AFFINE, (1, -sx / sy, -ox + sx * pad / sy, 0, -1 / sy, foot + pad / sy), Image.BILINEAR)
    ramp = Image.linear_gradient("L").resize((ow, oh)).point(lambda v: int((255 - v * .62) * a / 255 * alpha)); from PIL import ImageChops
    S_ = ImageChops.multiply(S_, ramp).filter(ImageFilter.GaussianBlur(float(max(1.0, bl * h * SS / z)))).resize((ow * z, oh * z), Image.BILINEAR); L_ = Image.new("RGBA", S_.size, (26, 18, 40, 255)); L_.putalpha(S_); bx, by = int(x0 - ox * z), int(y0 + (foot - pad) * z); cx, cy = max(0, -bx), max(0, -by)
    if bx < pen.img.width and by < pen.img.height and cx < L_.width and cy < L_.height: pen.img.alpha_composite(L_, (max(0, bx), max(0, by)), (cx, cy))


class Frame:
    """origin + 3 axes (f, l, u) as world vectors"""
    def __init__(self, o, f, l, u): self.o, self.f, self.l, self.u = np.array(o, float), f, l, u
    def __call__(self, f, l, u): return self.o + self.f * f + self.l * l + self.u * u
    def vec(self, f, l, u): return self.f * f + self.l * l + self.u * u
    def at(self, o): return Frame(o, self.f, self.l, self.u)

    def turn(self, yaw=0.0, pitch=0.0, roll=0.0):
        """yaw: toward his left; pitch: leaning forward; roll: toward his left shoulder (degrees)"""
        f, l, u = self.f, self.l, self.u
        if yaw: c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); f, l = f * c + l * s, l * c - f * s
        if pitch: c, s = math.cos(math.radians(pitch)), math.sin(math.radians(pitch)); f, u = f * c - u * s, u * c + f * s
        if roll: c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll)); l, u = l * c - u * s, u * c + l * s
        return Frame(self.o, f, l, u)


def ground(psi, o=(0, 0, 0)):
    a = math.radians(psi); c, s = math.cos(a), math.sin(a)
    return Frame(o, V(c, 0, s), V(s, 0, -c), V(0, 1, 0))


def ik(A, T, l1, l2, pole):
    """two bones from A toward T; pole = direction the joint prefers. Returns joint, end"""
    d = T - A; n = float(np.linalg.norm(d)); n2 = clamp(n, abs(l1 - l2) + 1e-4, (l1 + l2) * 0.9995); e = d / max(n, 1e-9); E = A + e * n2
    a = (l1 * l1 - l2 * l2 + n2 * n2) / (2 * n2); hh = math.sqrt(max(0.0, l1 * l1 - a * a)); p = pole - e * float(np.dot(pole, e)); p = unit(p) if np.linalg.norm(p) > 1e-6 else V(0, -1, 0)
    return A + e * a + p * hh, E


def smooth(R, k=3):
    """Catmull-Rom through the rings (array R x 3 x 3)"""
    R = np.asarray(R, float)
    if len(R) < 3 or k < 2: return R
    P = np.concatenate([[2 * R[0] - R[1]], R, [2 * R[-1] - R[-2]]]); out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(k): t = j / k; out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(R[-1]); return np.array(out)


class Surf:
    """a drawn loft: place decoration on it. phi in degrees (0 = front), v = 0..1 along the rings"""
    def __init__(self, rig, rings): self.rig, self.R = rig, rings; self.n = len(rings)
    def p(self, phi, v, out=1.0):
        x = clamp(v) * (self.n - 1); i = min(self.n - 2, int(x)); u = x - i; c, a, b = self.R[i] * (1 - u) + self.R[i + 1] * u; q = math.radians(phi); r = a * math.cos(q) + b * math.sin(q)
        return c + r * out, unit(r)
    def face(self, phi, v): return float(np.dot(self.p(phi, v)[1], self.rig.view))
    def patch(self, p0, p1, v0, v1, col, out=1.012, n=None, line=0, shade=True):
        """a piece of cloth / plate lying on the surface; p0, p1, v0, v1 may be functions of the other parameter"""
        n = n or max(2, int(abs(p1 - p0) / 14) + 1); m = max(2, int(abs(v1 - v0) * 9) + 1); P = [[self.p(p0 + (p1 - p0) * j / n, v0 + (v1 - v0) * i / m, out) for j in range(n + 1)] for i in range(m + 1)]
        for j in range(n):
            c = [P[i][j][0] for i in range(m + 1)] + [P[i][j + 1][0] for i in range(m, -1, -1)]; nm = unit(P[m // 2][j][1] + P[m // 2][j + 1][1])
            if float(np.dot(nm, self.rig.view)) > 0.02: self.rig.op_poly(c, self.rig.tone(col, nm) if shade else col)
        if line:
            for pts in ([(p0, v0), (p0, v1)], [(p1, v0), (p1, v1)]): self.line([(pts[0][0], v0 + (v1 - v0) * k / m) for k in range(m + 1)], OUT, line, out)
            for v in (v0, v1): self.line([(p0 + (p1 - p0) * k / n, v) for k in range(n + 1)], OUT, line, out)
    def line(self, pts, col, w, out=1.015):
        run = []
        for q in pts:
            P, n = self.p(q[0], q[1], out)
            if float(np.dot(n, self.rig.view)) > -0.02: run.append(P)
            else:
                if len(run) > 1: self.rig.op_line(run, col, w)
                run = []
        if len(run) > 1: self.rig.op_line(run, col, w)


class Rig:
    def __init__(self, x, g, h, key="day", pitch=8.0, persp=0.10, lw=None):
        self.x, self.g, self.h = x, g, h; self.L = LIGHT.get(key, LIGHT["day"]) if isinstance(key, str) else key; self.items = []; self.cur = None
        a = math.radians(pitch); self.cp, self.sp = math.cos(a), math.sin(a); self.k = persp; self.view = V(0, self.sp, self.cp); self.light = unit(V(*self.L["dir"])); self.lw = lw or max(1.0, h * 0.0052)
        self.mul, self.hi, self.tint = self.L["sh"], self.L["hi"], self.L["tint"]; self._tc = {}

    # ---- projection
    def P(self, p):
        X, Y, Z = float(p[0]), float(p[1]), float(p[2]); s = 1.0 / max(0.35, 1 - self.k * Z); return (self.x + self.h * X * s, self.g - self.h * ((Y * self.cp - Z * self.sp - 0.5) * s + 0.5))
    def PP(self, A):
        s = 1.0 / np.maximum(0.35, 1 - self.k * A[..., 2]); return np.stack([self.x + self.h * A[..., 0] * s, self.g - self.h * ((A[..., 1] * self.cp - A[..., 2] * self.sp - 0.5) * s + 0.5)], -1)
    def depth(self, p): return float(p[2]) * self.cp + float(p[1]) * self.sp * 0.5
    def scale(self, p): return self.h / max(0.35, 1 - self.k * float(p[2]))

    # ---- colour
    def amb(self, c): return mixc(c, self.tint[0], self.tint[1]) if self.tint else tuple(c[:3])
    def tones(self, c):
        c = tuple(c[:3])
        if c not in self._tc: b = self.amb(c); self._tc[c] = (mixc(b, self.hi[0], self.hi[1]), b, mul(b, self.mul))
        return self._tc[c]
    def tone(self, c, n): d = float(np.dot(n, self.light)); return self.tones(c)[0 if d > 0.72 else 1 if d > 0.02 else 2]

    # ---- items and ops
    def begin(self, depth): self.cur = []; self.items.append((depth, len(self.items), self.cur)); return self
    def op_poly(self, pts, fill, outline=None, w=0): self.cur.append(("p", [self.P(q) if len(q) == 3 else tuple(q) for q in pts], fill, outline, w))
    def op_line(self, pts, col, w): self.cur.append(("l", [self.P(q) if len(q) == 3 else tuple(q) for q in pts], col, w))
    def op_ell(self, p, rx, ry, fill, outline=None, w=0): q = self.P(p) if len(p) == 3 else p; self.cur.append(("e", q, rx, ry, fill, outline, w))

    def loft(self, rings, col, depth=None, n=18, k=3, caps=(True, True), bias=0.0, open_=None, inner=None, lw=1.0, own=True, ink=True, split=None):
        """rings: [(centre, a, b)] world vectors; point = c + a cos(phi) + b sin(phi). open_=(p0, p1): only that arc (cloak)"""
        R = smooth(np.array([[np.asarray(c), np.asarray(a), np.asarray(b)] for c, a, b in rings]), k); m = len(R)
        ph = np.radians(np.linspace(0, 360, n + 1) if open_ is None else np.linspace(open_[0], open_[1], n + 1)); C, S = np.cos(ph), np.sin(ph)
        A = R[:, None, 0] + R[:, None, 1] * C[None, :, None] + R[:, None, 2] * S[None, :, None]
        du = A[1:, :-1] - A[:-1, :-1] + A[1:, 1:] - A[:-1, 1:]; dp = A[:-1, 1:] - A[:-1, :-1] + A[1:, 1:] - A[1:, :-1]; N = np.cross(dp, du); L_ = np.linalg.norm(N, axis=-1, keepdims=True); N = N / np.maximum(L_, 1e-12)
        mid = (A[:-1, :-1] + A[1:, 1:]) / 2; ax = (R[:-1, 0] + R[1:, 0]) / 2; sg = np.sign(np.sum(N * (mid - ax[:, None]), -1)); sg[sg == 0] = 1
        if open_ is None: N = N * sg[..., None]
        else: N = N * (np.sign(np.sum(sg)) or 1)
        fv = N @ self.view; Q = self.PP(A); tn = self.tones(col); ti = self.tones(inner) if inner else None; base = self.depth(R[:, 0].mean(0)) if depth is None else depth
        if own and split is None: self.begin(base + bias)
        Nv = np.zeros((m, n + 1, 3))      # vertex normals
        for a_ in (0, 1):
            for b_ in (0, 1): Nv[a_:m - 1 + a_, b_:n + b_] += N
        if open_ is None: q_ = Nv[:, 0] + Nv[:, n]; Nv[:, 0] = q_; Nv[:, n] = q_
        Nv /= np.maximum(np.linalg.norm(Nv, axis=-1, keepdims=True), 1e-9); D = Nv @ self.light
        w = self.lw * 2 * lw; front, back = [], []
        for i in range(m - 1):
            j = 0
            while j < n:
                vis = fv[i, j] > 0
                if not vis and open_ is None: j += 1; continue
                j2 = j
                while j2 < n and (fv[i, j2] > 0) == vis: j2 += 1
                (front if vis else back).append((i, j, j2)); j = j2
        def area(i, j, j2, lim, sign):
            """part of strip i between columns j..j2 where sign*(D - lim) > 0, borders interpolated on both rings"""
            out = []; jj = j
            e0, e1 = sign * (D[i] - lim), sign * (D[i + 1] - lim)
            while jj < j2:
                P = [(Q[i, jj], e0[jj]), (Q[i, jj + 1], e0[jj + 1]), (Q[i + 1, jj + 1], e1[jj + 1]), (Q[i + 1, jj], e1[jj])]
                if max(p[1] for p in P) > 0:
                    if min(p[1] for p in P) > 0:
                        k0 = jj
                        while jj + 1 < j2 and min(e0[jj + 2], e1[jj + 2]) > 0: jj += 1
                        out.append([tuple(q) for q in Q[i, k0:jj + 2]] + [tuple(q) for q in Q[i + 1, k0:jj + 2][::-1]])
                    else:
                        c = []
                        for a_, b_ in zip(P, P[1:] + P[:1]):
                            if a_[1] > 0: c.append(tuple(a_[0]))
                            if (a_[1] > 0) != (b_[1] > 0): u = a_[1] / (a_[1] - b_[1]); c.append(tuple(a_[0] + (b_[0] - a_[0]) * u))
                        if len(c) > 2: out.append(c)
                jj += 1
            return out
        def emit(lst, t3, flip):
            strips = [[tuple(q) for q in Q[i, j:j2 + 1]] + [tuple(q) for q in Q[i + 1, j:j2 + 1][::-1]] for i, j, j2 in lst]
            if ink:
                for p in strips: self.cur.append(("l", p + [p[0]], OUT, w))
            extra = []
            if not flip:
                for e, ring, on in ((0, 0, caps[0]), (1, m - 1, caps[1])):
                    if not on or open_ is not None: continue
                    nm = unit(np.cross(R[ring, 1], R[ring, 2])); nm = nm if float(np.dot(nm, R[ring, 0] - R[m // 2, 0])) >= 0 else -nm
                    if float(np.dot(nm, self.view)) > 0:
                        extra.append(([tuple(q) for q in Q[ring]], self.tone(col, nm)))
                        if ink: self.cur.append(("l", extra[-1][0] + [extra[-1][0][0]], OUT, w))
            for p in strips: self.cur.append(("p", p, t3[1] if not flip else t3[2], None, 0))
            if not flip:
                for i, j, j2 in lst:
                    for a_ in area(i, j, j2, 0.04, -1): self.cur.append(("p", a_, t3[2], None, 0))
                    for a_ in area(i, j, j2, 0.80, 1): self.cur.append(("p", a_, t3[0], None, 0))
            for p, c in extra: self.cur.append(("p", p, c, None, 0))
        if split is not None: self.begin(split[0])
        if back: emit(back, ti or tn, True)
        if split is not None: self.begin(split[1])
        if front: emit(front, tn, False)
        return Surf(self, R)

    def tube(self, pts, rad, col, n=12, k=3, depth=None, bias=0.0, flat=1.0, ref=None, round_=(True, True), lw=1.0, own=True):
        """limb through 3D points with radii; flat < 1 squashes it along ref x axis"""
        P = [np.asarray(p, float) for p in pts]; m = len(P); rings = []; ref = V(0.13, 0.2, 0.97) if ref is None else unit(ref)
        for i in range(m):
            t = unit(P[min(m - 1, i + 1)] - P[max(0, i - 1)]); a = ref - t * float(np.dot(ref, t)); a = unit(a) if np.linalg.norm(a) > 1e-4 else unit(np.cross(t, V(1, 0, 0))); b = np.cross(t, a); r = rad[i]
            rings.append((P[i], a * r * flat, b * r))
        t0, t1 = unit(P[0] - P[1]), unit(P[-1] - P[-2])
        if round_[0]: c, a, b = rings[0]; rings = [(c + t0 * rad[0] * 0.85, a * 0.35, b * 0.35), (c + t0 * rad[0] * 0.5, a * 0.82, b * 0.82)] + rings
        if round_[1]: c, a, b = rings[-1]; rings = rings + [(c + t1 * rad[-1] * 0.5, a * 0.82, b * 0.82), (c + t1 * rad[-1] * 0.85, a * 0.35, b * 0.35)]
        return self.loft(rings, col, n=n, k=k if m > 2 or round_[0] else 1, depth=depth, bias=bias, lw=lw, own=own)

    def rod(self, a, b, r, col, parts=1, bias=0.0, taper=1.0):
        """straight shaft cut into pieces so each piece sorts by its own depth"""
        a, b = np.asarray(a, float), np.asarray(b, float); tn = self.tones(col)
        for i in range(parts):
            p, q = a + (b - a) * (i / parts), a + (b - a) * ((i + 1) / parts); self.begin(self.depth((p + q) / 2) + bias); P0, P1 = self.P(p), self.P(q); w0 = 2 * r * self.scale(p) * (1 + (taper - 1) * i / parts); w1 = 2 * r * self.scale(q) * (1 + (taper - 1) * (i + 1) / parts)
            L = max(1e-6, math.hypot(P1[0] - P0[0], P1[1] - P0[1])); n = (-(P1[1] - P0[1]) / L, (P1[0] - P0[0]) / L)
            for e, c in ((self.lw * 0.9, OUT), (0.0, tn[1])):
                h0, h1 = w0 / 2 + e, w1 / 2 + e; self.cur.append(("p", [(P0[0] + n[0] * h0, P0[1] + n[1] * h0), (P1[0] + n[0] * h1, P1[1] + n[1] * h1), (P1[0] - n[0] * h1, P1[1] - n[1] * h1), (P0[0] - n[0] * h0, P0[1] - n[1] * h0)], c, None, 0))
            if w0 > 3: self.cur.append(("l", [(P0[0] - n[0] * w0 * 0.2, P0[1] - n[1] * w0 * 0.2), (P1[0] - n[0] * w1 * 0.2, P1[1] - n[1] * w1 * 0.2)], tn[0], max(1, w0 * 0.22)))

    def plate(self, pts, col, depth=None, bias=0.0, w=1.0, two=None, nrm=None):
        """flat polygon in 3D (blade, shield face, flag, paper); colour by its normal"""
        P = [np.asarray(p, float) for p in pts]; n = unit(np.cross(P[1] - P[0], P[2] - P[0])) if nrm is None else nrm; back = float(np.dot(n, self.view)) < 0; c = two if (two is not None and back) else col; n = -n if back else n
        self.begin((self.depth(sum(P) / len(P)) if depth is None else depth) + bias); self.op_poly(P, self.tone(c, n), OUT, self.lw * w); return back

    # ---- paint
    def flush(self, pen, contour=True, alpha=1.0, mud=None, floor=None):
        ops = [o for it in sorted(self.items, key=lambda q: (q[0], q[1])) for o in it[2]]
        if not ops: return
        xs, ys = [], []
        for o in ops:
            if o[0] == "e": xs += [o[1][0] - o[2], o[1][0] + o[2]]; ys += [o[1][1] - o[3], o[1][1] + o[3]]
            else: xs += [p[0] for p in o[1]]; ys += [p[1] for p in o[1]]
        pad = 8 + self.lw * 3; WW, HH = pen.img.size; x0 = int(max(0, (min(xs) - pad) * SS)); y0 = int(max(0, (min(ys) - pad) * SS)); x1 = int(min(WW, (max(xs) + pad) * SS)); y1 = int(min(HH, (max(ys) + pad) * SS))
        if x1 <= x0 + 1 or y1 <= y0 + 1: return
        im = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0)); d = ImageDraw.Draw(im); T = lambda p: (p[0] * SS - x0, p[1] * SS - y0)
        for o in ops:
            if o[0] == "p":
                q = [T(p) for p in o[1]]; d.polygon(q, fill=o[2])
                if o[3] is not None and o[4] > 0: d.line(q + [q[0], q[1]], fill=o[3], width=max(1, round(o[4] * SS)), joint="curve")
            elif o[0] == "l":
                q = [T(p) for p in o[1]]; w = max(1, round(o[3] * SS)); d.line(q, fill=o[2], width=w, joint="curve")
                if w > 3 and math.dist(q[0], q[-1]) > 1:
                    for e in (q[0], q[-1]): d.ellipse((e[0] - w / 2, e[1] - w / 2, e[0] + w / 2, e[1] + w / 2), fill=o[2])
            else:
                c = T(o[1]); rx, ry = o[2] * SS, o[3] * SS
                if o[5] is not None and o[6] > 0: e = o[6] * SS / 2; d.ellipse((c[0] - rx - e, c[1] - ry - e, c[0] + rx + e, c[1] + ry + e), fill=o[5]); rx, ry = rx - e, ry - e
                if rx > 0.3 and ry > 0.3: d.ellipse((c[0] - rx, c[1] - ry, c[0] + rx, c[1] + ry), fill=o[4])
        if alpha < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
        if contour and self.h > 90:
            A = im.getchannel("A"); kk = 2 * max(1, int(round(self.h * 0.0032 * SS))) + 1; e = Image.new("RGBA", im.size, OUT + (255,)); e.putalpha(A.filter(ImageFilter.MaxFilter(min(kk, 15)))); e.alpha_composite(im); im = e
        if floor is not None: cast(pen, im, x0, y0, floor[0], floor[1], self.h, alpha)
        pen.img.alpha_composite(im, (x0, y0))
