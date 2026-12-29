# -*- coding: utf-8 -*-
"""v16 props of EP016: the Dutch flat ships of 1585, the painted panel, chests and bolts of cloth, crosses, a printing press; two new acts"""
import math
import numpy as np
import act3, gym15, rig3, roma3 as R3
from act3 import V, unit, ground, ez, seg, L3, clamp, keyed, slab, OUT
from rig3 import Rig, mixc
from fig3 import WOOD, GOLD, RED, WHITE, BLACK, STEEL, STEEL_D
from ink import W, H


def A_halla(k, t, s, wp):
    """on his knees in the trench: digs with his hands, stops, lifts the panel out of the earth"""
    a = k.get("at", 1.2); e = ez(seg(t, a, a + .7)); u = math.sin(t * 7) * (1 - e); return dict(hip=.275, fR=(-.24, -.06, .03, 0, 60), fL=(.13, .07, 0), knee=.10, lean=lerp(34, 4, e), hp=lerp(26, 0, e), R=L3((.26 + .03 * u, -.10, .26 + .03 * u), (.23, -.115, .60), e), L=L3((.26 - .03 * u, .10, .26 - .03 * u), (.23, .115, .60), e), fist=True, eyes="wide" if e > .3 else "half", brow="raised" if e > .3 else "focused", mouth="o" if e > .5 else "line"), ([("tabla16", None, dict(u=e))] if e > .02 else [])
def A_exige(k, t, s, wp):
    """a mutineer: fist up, open hand asking for his pay"""
    u = math.sin(t * 6 + s * 6); return dict(R=(.10, -.18, .97 + .025 * u), fistR=True, rd=(.2, 0, 1), L=(.27, .10, .64 + .01 * u), ld=(1, -.2, .1), brow="angry", mouth="shout" if (t * 1.1 + s) % 1 > .35 else "grit", lean=7 + 2 * u, hip=.476), []
def lerp(a, b, u): return a + (b - a) * u
gym15.ACTS.update(halla=A_halla, exige=A_exige); act3.ACT.update(halla=A_halla, exige=A_exige)

_thing = R3.thing
def panel(rig, c, n, w=.20, h=.27, glow=0.0):
    """the Immaculate on a wooden panel: blue mantle, moon, rays"""
    n = unit(n); u = unit(V(0, 1, 0) - n * float(np.dot(V(0, 1, 0), n))); r = np.cross(u, n); P = lambda a, b: c + r * a * w + u * b * h; rig.plate([P(-.5, -.5), P(.5, -.5), P(.5, .5), P(-.5, .5)], (134, 92, 56), bias=.05, nrm=n)
    if float(np.dot(n, rig.view)) < .05: return
    rig.begin(rig.depth(c) + .06); rig.op_poly([P(-.42, -.44), P(.42, -.44), P(.42, .44), P(-.42, .44)], (222, 178, 88)); [rig.op_line([P(0, .02), P(.40 * math.cos(a), .02 + .40 * math.sin(a))], (246, 220, 140), rig.lw * 1.3) for a in np.linspace(0, 6.28, 17)[:-1]]
    rig.op_poly([P(-.12, .22), P(.12, .22), P(.26, -.34), (P(0, -.40)), P(-.26, -.34)], (62, 96, 160), OUT, rig.lw * .7); rig.op_poly([P(-.06, .18), P(.06, .18), P(.10, -.34), P(-.10, -.34)], (240, 234, 220)); rig.op_poly([P(.10 * math.cos(a), .28 + .075 * math.sin(a)) for a in np.linspace(0, 6.28, 14)], (236, 196, 156), OUT, rig.lw * .6); rig.op_line([P(-.18, -.36), P(0, -.42), P(.18, -.36)], (246, 240, 220), rig.lw * 2.4)
def thing(rig, fig, o, nm, d, q, k, t):
    C = o["C"]; c2 = (o["hR"] + o["hL"]) / 2 + C.vec(.04, 0, .02)
    if nm == "tabla16": panel(rig, c2 + V(0, .02, 0), C.vec(1, 0, .10)); return True
    if nm == "arcon": G = C; a = lambda f, l, u_: c2 + C.f * f + C.l * l + V(0, u_, 0); slab(rig, c2 + V(0, -.02, 0), .26, .15, .16, (134, 88, 54), yaw=0, bias=.05); rig.begin(rig.depth(c2) + .16); [rig.op_line([c2 + V(x, -.03, .09), c2 + V(x, .13, .09)], (206, 170, 90), rig.lw * 2) for x in (-.08, .08)]; return True
    if nm == "rollo":   # bolts of cloth on the shoulder / in the arms
        for i, c in enumerate(((170, 50, 48), (70, 100, 150), (214, 180, 90))): rig.tube([c2 - C.l * .17 + V(0, .05 * i - .02, .01 * i), c2 + C.l * .17 + V(0, .05 * i - .02, .01 * i)], (.032, .032), c, bias=.05 + .01 * i, k=1)
        return True
    if nm == "bolsa": b = o["hR"] - V(0, .06, 0); rig.tube([b + V(0, .05, 0), b, b - V(0, .035, 0)], (.016, .046, .040), (150, 110, 66), bias=.05); return True
    if nm == "plancha": rig.plate([c2 + C.l * .13 + V(0, .09, 0), c2 - C.l * .13 + V(0, .09, 0), c2 - C.l * .13 - V(0, .09, 0), c2 + C.l * .13 - V(0, .09, 0)], (206, 140, 86), bias=.05); return True
    return _thing(rig, fig, o, nm, d, q, k, t)
R3.thing = thing


# ------------------------------------------------------------------ ships
def boat(rig, psi=20.0, t=0.0, hull=(126, 84, 54), sail=(214, 186, 140), flag=True, seed=0.0, men=4, furled=False, ice=False, big=False):
    """a flat-bottomed Dutch ship: round bow, leeboard, sprit sail, the Prince's flag (orange, white, blue). unit = hull length"""
    m = 0 if ice else 1; G = ground(psi, (0, m * .008 * math.sin(t * 1.4 + seed * 5), 0)).turn(roll=(1.8 * math.sin(t * 1.1 + seed * 3)) * m + (5 if ice else 0), pitch=1.0 * m * math.sin(t * .9 + seed)); k = 1.25 if big else 1.0
    st = [(-.50, .175, .045, .10), (-.44, .150, .095, .125), (-.25, .118, .125, .115), (.05, .108, .130, .108), (.30, .125, .118, .115), (.44, .160, .080, .12), (.50, .190, .030, .09)]; L, R = [], []
    for f, top, hw, dp in st: L.append((G(f, hw, top * k), G(f, hw * .80, top * k - dp * k))); R.append((G(f, -hw, top * k), G(f, -hw * .80, top * k - dp * k)))
    far = 1 if float(np.dot(G.l, rig.view)) < 0 else -1; sd = {1: L, -1: R}; dz = rig.depth(G(0, 0, .05))
    def skin(S_, s):
        for (a, b), (c, d) in zip(S_, S_[1:]): rig.op_line([a, c, d, b, a], OUT, rig.lw * 1.8)
        for (a, b), (c, d) in zip(S_, S_[1:]):
            n = unit(np.cross(c - a, b - a)); n = n if float(np.dot(n, G.l)) * s > 0 else -n; vis = float(np.dot(n, rig.view)) > 0; rig.op_poly([a, c, d, b], rig.tone(hull if vis else mixc(hull, WHITE, .10), n if vis else -n))
            if vis: rig.op_poly([a, c, c + (d - c) * .16, a + (b - a) * .16], rig.tone((206, 156, 80), n)); [rig.op_line([a + (b - a) * q, c + (d - c) * q], mixc(hull, BLACK, .40), rig.lw * .8) for q in (.38, .60, .82)]
    rig.begin(dz - .05); skin(sd[far], far); rig.begin(dz - .04); rig.op_poly([a for a, _ in L] + [a for a, _ in R][::-1], rig.tone((170, 130, 88), G.u), OUT, rig.lw)
    for i in range(men):
        f = -.36 + .70 * (i + .5) / men; c = G(f, (-1) ** i * .05, .12 * k); col = ((90, 76, 60), (70, 84, 96), (120, 86, 54), (60, 58, 66))[i % 4]; rig.tube([c, c + G.u * .085], (.026, .024), col, k=1); h_ = c + G.u * .118; rig.begin(rig.depth(h_) + .01); rig.op_ell(h_, rig.h * .017, rig.h * .019, rig.amb((222, 178, 140)), OUT, rig.lw * .7); rig.op_line([h_ + V(-.024, .008, 0), h_ + V(.024, .008, 0)], (60, 50, 48), rig.h * .010); (rig.rod(c + G.l * .02, c + G.l * .02 + G.u * .30, .003, WOOD) if i % 2 else None)
    rig.begin(dz + .05); skin(sd[-far], -far); c = G(.02, -far * .135, .06 * k); rig.begin(dz + .06); rig.op_poly([c + G.f * .02 + G.u * .05, c - G.f * .06 - G.u * .05, c + G.f * .02 - G.u * .075, c + G.f * .08 - G.u * .04], rig.tone(mixc(hull, WHITE, .16), G.l * -far), OUT, rig.lw)
    a, b = G(.08, 0, .10), G(.08, 0, .82 * k); rig.rod(a, b, .009, WOOD, parts=3); top = G(-.34, .02, .74 * k)
    if furled or ice: rig.tube([a + G.u * .08 - G.f * .02, G(-.10, 0, .42 * k), top], (.010, .024, .008), sail, bias=.02, n=8); rig.rod(a + G.u * .06, top, .005, WOOD, parts=2)
    else:
        rig.rod(a + G.u * .05, top, .0055, WOOD, parts=2, bias=.03); bel = G.l * (.07 + .010 * math.sin(t * 2 + seed)) * -far; q0, q1, q2, q3 = G(.07, 0, .80 * k), top, G(-.40, .03, .22 * k), G(.07, 0, .22 * k); P = [[(q0 + (q1 - q0) * u) * (1 - v) + (q3 + (q2 - q3) * u) * v + bel * math.sin(math.pi * u) * math.sin(math.pi * v) for v in np.linspace(0, 1, 5)] for u in np.linspace(0, 1, 7)]; n = unit(np.cross(q1 - q0, q3 - q0)); n = n if float(np.dot(n, rig.view)) > 0 else -n
        rig.begin(rig.depth((q0 + q2) / 2) + .02); ed = [p[0] for p in P] + P[6][1:] + [p[-1] for p in P[::-1]]; rig.op_line(ed + [ed[0]], OUT, rig.lw * 2); [rig.op_poly(P[i] + P[i + 1][::-1], rig.tones(sail)[(0, 0, 1, 1, 1, 2)[i]]) for i in range(6)]; [rig.op_line(P[i], mixc(sail, BLACK, .22), rig.lw * .7) for i in (2, 4)]
        j0, j1, j2 = G(.09, 0, .74 * k), G(.50, 0, .19 * k), G(.10, 0, .22 * k); rig.plate([j0, j1, j2], mixc(sail, WHITE, .2), bias=.01)
    if flag:
        f0 = b + G.u * .02; rig.rod(b, b + G.u * .14, .004, WOOD); wv = lambda x: V(0, .012 * math.sin(t * 5 + x * 26 + seed), 0); s_ = V(1, 0, .15)
        for i, c in enumerate(((232, 132, 44), (242, 238, 226), (60, 90, 150))): y0, y1 = .14 - i * .036, .14 - (i + 1) * .036; ps = [b + G.u * y0 + s_ * x + wv(x) for x in np.linspace(0, .19, 6)] + [b + G.u * y1 + s_ * x + wv(x) for x in np.linspace(.19, 0, 6)]; rig.begin(rig.depth(b) + .03); rig.op_poly(ps, rig.amb(c), OUT, rig.lw * .7)


class Barco:
    """x, g = water line, L = hull length on screen; v, dg = drift in px/s; fire_at = guns; ice = stuck in the ice"""
    def __init__(self, x, g, L, psi=20, v=0.0, dg=0.0, t_in=None, fire_at=None, pitch=9, **kw): self.x, self.g, self.h, self.psi, self.v, self.dg, self.t_in, self.fire_at, self.pitch, self.k = x, g, L, psi, v, dg, t_in, fire_at, pitch, kw; self.kw = {}
    def draw(self, pen, t, D, key=None):
        al = 1.0 if self.t_in is None else seg(t, self.t_in, self.t_in + .6)
        if al <= 0: return
        x, g, L = self.x + self.v * t, self.g + self.dg * t, self.h; psi = keyed(self.psi, t); c = math.cos(math.radians(psi)); ice = self.k.get("ice")
        rig = Rig(x, g, L, key or "day", pitch=self.pitch, persp=.14, lw=max(.9, L * .0032)); boat(rig, psi, t, seed=(x * .013) % 1, **self.k); old = rig3.MIRROR[0]; rig3.MIRROR[0] = (.62, (190, 208, 224)) if ice else (.50, (112, 134, 142)); rig.flush(pen, alpha=al, contour=L > 200, floor=(g, "none")); rig3.MIRROR[0] = old
        if not ice:
            for i in range(6): w_ = L * (.50 - i * .035) * (abs(c) * .9 + .24); pen.ellipse(x - c * L * .06 * i + math.sin(t * 1.5 + i) * 4, g + L * (.004 + .012 * i), w_, L * .009, fill=(224, 234, 236, int((70 - i * 9) * al)), outline=None, w=0)
        for fa in (self.fire_at if isinstance(self.fire_at, (list, tuple)) else [self.fire_at] if self.fire_at is not None else []):
            s = t - fa
            if 0 <= s < 3: m = (x + c * L * .30, g - L * .13); act3.powder(pen, m, (m[0] + (1 if c > 0 else -1) * 60, m[1] - 6), L * .34, s * .85, int(x) % 97)


def cross16(rig, t):
    """a wooden cross on a low mound"""
    rig.tube([V(-.20, .0, 0), V(0, .055, 0), V(.20, .0, 0)], (.03, .07, .03), (124, 106, 74), k=2); rig.rod(V(0, .02, 0), V(.02, .62, 0), .017, (140, 104, 70), parts=2, bias=.02); rig.rod(V(-.15, .44, .01), V(.18, .47, .01), .015, (140, 104, 70), bias=.03)
def press16(rig, t):
    """the printer's press"""
    for s in (-1, 1): slab(rig, V(s * .36, 0, 0), .10, .98, .12, (134, 92, 58))
    slab(rig, V(0, .94, 0), .86, .10, .14, (120, 80, 50)); slab(rig, V(0, .30, .04), .80, .08, .42, (150, 106, 68), bias=.1); u = .5 + .5 * math.sin(t * 1.6); rig.rod(V(0, .60, .05), V(0, .92, .02), .035, STEEL_D, bias=.12); slab(rig, V(0, .44 + .05 * u, .05), .46, .05, .30, (110, 76, 50), bias=.13); rig.rod(V(0, .72, .06), V(.42 * math.cos(u * 1.2), .72, .20 + .25 * u), .014, WOOD, bias=.2); rig.plate([V(-.2, .385, .24), V(.2, .385, .24), V(.2, .385, -.04), V(-.2, .385, -.04)], (244, 236, 212), bias=.12, nrm=V(0, 1, 0))
def stall16(rig, t):
    """a cloth stall of the Antwerp market"""
    slab(rig, V(0, .0, 0), 1.0, .34, .40, (150, 108, 70)); [rig.rod(V(s * .48, 0, -.2), V(s * .48, .95, -.2), .016, WOOD) for s in (-1, 1)]; rig.plate([V(-.56, .96, -.22), V(.56, .96, -.22), V(.58, .80, .24), V(-.58, .80, .24)], (190, 60, 52), bias=.3, nrm=V(0, .8, .6))
    for i, c in enumerate(((60, 96, 150), (206, 170, 80), (170, 50, 50), (90, 130, 90), (222, 214, 196), (120, 70, 120))): x = -.40 + i * .16; rig.tube([V(x, .39, -.10), V(x, .39, .18)], (.055, .055), c, k=1, bias=.1); (rig.plate([V(x - .05, .36, .21), V(x + .05, .36, .21), V(x + .055, .10, .22), V(x - .055, .10, .22)], c, bias=.12, nrm=V(0, 0, 1)) if i % 2 else None)
