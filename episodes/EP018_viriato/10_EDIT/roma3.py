# -*- coding: utf-8 -*-
"""v14 — antiquity for the volumetric people: helmets, mail, plate, shields with real curvature, pilum, eagle, horns; acts behind a shield.
Called from fig3 (hats, bodies) and act3 (weapons, acts). Sizes follow finds and Polybius: scutum 1.2 m, pilum 2 m, gladius 0.6 m (a man = 1.70 m)."""
import math
import numpy as np
from rig3 import V, unit, OUT, mixc, clamp, ground, Frame
import fig3
from fig3 import STEEL, STEEL_D, BRONZE, GOLD, WOOD, LEATHER, WHITE, BLACK, RED

MAIL = (150, 154, 164)
ROM = ("hamata", "segmentata", "pectoral", "tunic", "bare", "toga", "sayo")


# ------------------------------------------------------------------ helmets and hair
def _arc(rig, E, v0, v1, q0, q1, r0, r1, col, dep, n=14):
    """a piece of brim between the angles q0..q1 (degrees, 0 = front)"""
    A = [(E(math.cos(a) * r0[0] - .02, math.sin(a) * r0[1], v0), E(math.cos(a) * r1[0] - .02, math.sin(a) * r1[1], v1)) for a in np.radians(np.linspace(q0, q1, n + 1))]
    rig.begin(dep); rig.op_line([p[0] for p in A] + [p[1] for p in A[::-1]] + [A[0][0]], OUT, rig.lw * 1.8)
    for (a, b), (c, d) in zip(A, A[1:]): nm = unit(np.cross(b - a, c - a)); nm = nm if float(np.dot(nm, rig.view)) > 0 else -nm; rig.op_poly([a, b, d, c], rig.tone(col, nm))


def _cheeks(rig, h, _v, col, lw, p0=58, p1=98, lo=.04, hi=.66): [h.patch(s * p0, s * p1, _v(lo), _v(hi), col, out=1.12, n=4, line=lw * .9) for s in (1, -1)]


def _crest(rig, E, F, u, col, dep, trans=False, hi=.62, lw=1.0):
    a0, a1 = (.30, math.pi - .30) if trans else (.15, math.pi + .45); ax = (lambda a, r, z: E(-.03, r * math.cos(a), .74 + z * math.sin(a))) if trans else (lambda a, r, z: E(r * math.cos(a) - .05, 0, .74 + z * math.sin(a)))
    P = [ax(a, .62, hi) for a in np.linspace(a0, a1, 13)]; Q = [ax(a, .46, .36) for a in np.linspace(a0, a1, 13)]; side = F.f if trans else F.l; tw = side * u * .055; nr = side if float(np.dot(side, rig.view)) > 0 else -side
    rig.begin(dep + .008); fig3._ridge(rig, P, tw, col, lw); rig.op_poly([p + nr * u * .055 for p in P] + [q + nr * u * .055 for q in Q][::-1], rig.tone(col, nr), OUT, lw); [rig.op_line([p + nr * u * .056, q + nr * u * .056], mixc(col, BLACK, .4), lw * .6) for p, q in zip(P[1:-1], Q[1:-1])]


def hat(rig, sp, hat_, F, u, ring, E, h, dep, facing, lw):
    k = hat_[0]; c = hat_[1] if len(hat_) > 1 and hat_[1] is not None else (BRONZE if k in ("monte", "wolf") else STEEL); c2 = hat_[2] if len(hat_) > 2 else None; c3 = hat_[3] if len(hat_) > 3 else RED; _v = fig3._v
    L = lambda rs, col, **q: rig.loft(rs, col, own=False, n=24, **{"k": 3, "caps": (False, True), **q}); t = sp.get("_t", 0.0); bk = dep + (.03 if facing < .1 else -.04)
    if k == "monte":        # Montefortino / Coolus: bronze bowl, short neck guard, knob
        _arc(rig, E, .62, .52, 112, 248, (.50, .45), (.74, .58), c, bk); rig.begin(dep + .004); _cheeks(rig, h, _v, c, lw)
        s_ = L([ring(.64, .53, .465, -.01), ring(.84, .52, .455, -.015), ring(1.04, .36, .32, -.02), ring(1.14, .12, .11, -.02), ring(1.22, .07, .07, -.02)], c); s_.patch(0, 360, .02, .13, mixc(c, BLACK, .22), out=1.02, n=24)
        top = E(-.02, 0, 1.20)
        if c2 == "plumas":    # Polybius VI 23: three upright feathers, purple or black
            for i, (a, b) in enumerate(((-.13, .9), (0, 1.0), (.13, .9))):
                rig.begin(dep + .012 + i * .001); sw = math.sin(t * 2 + i) * .02; b0, b1 = top + F.l * a * .4 * u, top + (F.l * (a * 2.2 + sw) + F.u * 1.25 * b - F.f * .05) * u; m = (b0 + b1) / 2; sd = unit(np.cross(b1 - b0, rig.view)) * u * .075; rig.op_poly([b0, m + sd, b1 - (b1 - b0) * .12 + sd * .8, b1, b1 - (b1 - b0) * .12 - sd * .8, m - sd], rig.tone(c3, F.f), OUT, lw * .8); rig.op_line([b0, b1], mixc(c3, WHITE, .3), lw * .6)
        elif c2 == "cola": fig3._plume(rig, top, F.u, -F.f, c3, dep + (.02 if facing < .3 else -.005), t, 1.05, 2)
        elif c2 in ("trans", "larga"): _crest(rig, E, F, u, c3, dep, c2 == "trans", .64, lw)
    elif k == "gallic":     # early imperial: brow guard, wide neck guard, ear guards
        _arc(rig, E, .42, .34, 100, 260, (.50, .46), (.86, .68), c, bk); rig.begin(dep + .004); h.patch(98, 262, _v(.36), _v(.70), c, out=1.12, n=12, line=lw * .7); _cheeks(rig, h, _v, c, lw, 56)
        s_ = L([ring(.62, .53, .465, -.01), ring(.84, .52, .455, -.015), ring(1.02, .38, .34, -.02), ring(1.12, .12, .11, -.02)], c); s_.patch(0, 360, .0, .11, GOLD, out=1.02, n=24); _arc(rig, E, .70, .72, -72, 72, (.53, .46), (.66, .52), GOLD, dep + (.012 if facing > -.1 else -.05)); rig.begin(dep + .006); rig.op_ell(E(-.02, 0, 1.15), rig.h * u * .045, rig.h * u * .045, GOLD, OUT, lw * .6)
        if c2 in ("trans", "larga"): _crest(rig, E, F, u, c3, dep, c2 == "trans", .66, lw)
    elif k == "ridge":      # fourth century: two half bowls joined by a ridge
        _arc(rig, E, .56, .40, 108, 252, (.50, .46), (.62, .54), c, bk); rig.begin(dep + .004); _cheeks(rig, h, _v, c, lw, 52, 100, .02, .68); s_ = L([ring(.64, .53, .465, -.01), ring(.86, .52, .455, -.015), ring(1.06, .36, .32, -.02), ring(1.15, .08, .07, -.02)], c); s_.patch(0, 360, .0, .12, GOLD, out=1.02, n=24); _crest(rig, E, F, u, GOLD, dep, False, .44, lw)
    elif k == "agen":       # Gallic iron cap with cheek pieces
        _arc(rig, E, .64, .60, 0, 360, (.52, .46), (.64, .56), c, dep + .006, 28); rig.begin(dep + .004); _cheeks(rig, h, _v, c, lw); L([ring(.66, .52, .455, -.01), ring(.88, .50, .44, -.015), ring(1.06, .33, .29, -.02), ring(1.14, .10, .09, -.02)], c)
        if c2: fig3._plume(rig, E(-.02, 0, 1.1), F.u, -F.f, c3, dep + .01, t, 1.0, 2)
    elif k == "wolf":       # a pelt over the helmet: ears, muzzle above the brow, skin down the back
        rig.begin(bk - .01); rig.loft([ring(.80, .52, .46, -.06), ring(.40, .50, .56, -.18), ring(-.05, .40, .66, -.24), ring(-.50, .30, .56, -.26)], c, own=False, n=16, k=2, caps=(False, False)); rig.begin(dep + .004); h.patch(64, 296, _v(.10), _v(.70), c, out=1.12, n=14, line=lw * .7); L([ring(.64, .56, .50, -.01, .06), ring(.86, .55, .49, -.02, .03), ring(1.06, .38, .35, -.03), ring(1.14, .12, .11, -.03)], c)
        for s in (1, -1): rig.begin(dep + .02); b0 = E(-.02, s * .26, 1.02); rig.op_poly([b0 + F.l * s * u * .13, b0 + F.u * u * .30 + F.l * s * u * .10, b0 - F.l * s * u * .10], rig.tone(mixc(c, BLACK, .12), unit(F.f + F.l * s)), OUT, lw)
        if facing > -.2:
            rig.begin(dep + .03); rig.loft([(E(.44, 0, .84), F.u * .13 * u, F.l * .20 * u), (E(.66, 0, .82), F.u * .10 * u, F.l * .13 * u), (E(.80, 0, .78), F.u * .06 * u, F.l * .08 * u)], mixc(c, WHITE, .10), own=False, n=12, k=2); rig.op_ell(E(.83, 0, .80), rig.h * u * .05, rig.h * u * .04, (40, 34, 34)); [rig.op_ell(E(.55, s * .15, .93), rig.h * u * .03, rig.h * u * .022, (40, 34, 34)) for s in (1, -1)]
    elif k == "nudo":       # the Suebian knot on the right temple
        hr = sp["hair"]; rig.begin(dep + .004); L([ring(.70, .50, .435, -.02, .12), ring(.86, .48, .425, -.03, .05), ring(1.0, .33, .30, -.04), ring(1.06, .10, .09, -.05)], hr); p = E(.10, -.46, .74)
        rig.begin(dep + (.03 if float(np.dot(-F.l, rig.view)) > -.35 else -.05)); [rig.op_ell(p + F.u * u * z + F.f * u * f, rig.h * u * r, rig.h * u * r * .86, rig.tone(hr, unit(F.u * .6 - F.l)), OUT, lw * .8) for z, f, r in ((-.02, 0, .13), (.12, .03, .11), (.02, .10, .08))]
    elif k == "cal":        # hair stiffened with lime water and combed back (Diodorus)
        hr = sp["hair"]; rig.begin(dep + .004); L([ring(.70, .50, .435, -.02, .14), ring(.88, .50, .44, -.05, .06), ring(1.04, .38, .34, -.08), ring(1.12, .12, .11, -.10)], hr)
        for i in range(9):
            a = math.radians(125 + i * 13.7); b = E(math.cos(a) * .36 - .04, math.sin(a) * .34, .84 + .10 * (i % 2)); d = unit(F.f * (math.cos(a) * .25 - .95) + F.l * math.sin(a) * .22 + F.u * .42); sd = unit(np.cross(d, rig.view)) * u * .12; rig.begin(dep + (.01 if float(np.dot(d, rig.view)) > 0 else -.02)); rig.op_poly([b - sd, b + d * u * .34, b + sd], rig.tone(hr, d), OUT, lw * .8)


# ------------------------------------------------------------------ clothes and armour on the trunk
def _mail(sf, lw, n=10, v0=.05, v1=.96, col=(96, 100, 112)):
    for i, v in enumerate(np.linspace(v0, v1, n)): sf.line([(a, v + (.014 if (j + i) % 2 else -.014)) for j, a in enumerate(range(-180, 181, 9))], col, lw * .75, 1.012)


def skirts(rig, sp, skirt, dS, lw, tor):
    """what hangs from the belt; returns nothing"""
    c1 = sp["c1"]; fold = lambda q, c, aa: [q.line([(a, v) for v in (0, .5, 1)], mixc(c, BLACK, .3), lw * .8) for a in aa]; dr = sp.get("drop", .20)
    if tor == "toga":
        q = skirt(.09, .50, .060, sp["c1"], dS, follow=.8); fold(q, c1, (-62, -34, -8, 22, 52, 80, 130, 180, 230)); (q.patch(0, 360, .90, .97, sp["trim"], out=1.015, n=28) if sp.get("trim") else None); return
    if tor == "bare": q = skirt(.065, .075, .010, sp["c2"], dS, rf=.072, rl=.096, follow=.5); return
    if tor == "sayo": q = skirt(.085, sp.get("drop", .17), .030, c1, dS, follow=.7); fold(q, c1, range(0, 360, 40)); _plaid(q, sp, lw); return
    q = skirt(.07, dr, .034, c1, dS, follow=.8); fold(q, c1, range(0, 360, 30)); (q.patch(0, 360, .90, 1.0, sp["trim"], out=1.015, n=26) if sp.get("trim") else None)
    if tor == "hamata": m = skirt(.075, .115, .026, sp.get("steel", MAIL), dS + .0015, rf=.078, rl=.102, follow=.7); _mail(m, lw, 5, .1, .95)
    if tor == "segmentata": m = skirt(.07, .050, .016, sp.get("steel", STEEL), dS + .0015, rf=.080, rl=.104, follow=.5); m.line([(a, .5) for a in range(-180, 181, 12)], STEEL_D, lw)
    if tor in ("hamata", "segmentata") and sp.get("apron", tor == "segmentata"):
        for i in range(4): a = -15 + i * 8; q.patch(a, a + 5.5, .0, .74, LEATHER, out=1.10, n=1); [rig.op_ell(q.p(a + 2.7, v, 1.12)[0], lw * 1.2, lw * 1.2, rig.amb(GOLD)) for v in (.2, .4, .62) if q.face(a + 2.7, v) > .2]


def _plaid(sf, sp, lw):
    p = sp.get("plaid")
    if p: [sf.line([(a, v) for a in range(-180, 181, 15)], p, lw * 1.5, 1.01) for v in (.2, .5, .8)]; [sf.line([(a, v) for v in np.linspace(.02, .98, 5)], p, lw * 1.3, 1.01) for a in range(-180, 180, 36)]


def trunk(rig, sp, T_, C, b, dT, lw, tor):
    """armour over the breathing trunk T_"""
    dF = float(np.dot(C.f, rig.view)); c1 = sp["c1"]; ln = mixc(c1, BLACK, .38); out = None
    if tor == "hamata":
        st = sp.get("steel", MAIL); q = rig.loft([(C(cf, 0, u), C.f * rf * b, C.l * rl * b) for u, cf, rf, rl in [(.055, 0, .076, .100), (.095, 0, .070, .090), (.185, .008, .086, .110), (.255, .005, .079, .115), (.302, -.003, .054, .088)]], st, depth=dT + .003, n=26, k=3, caps=(False, False)); _mail(q, lw, 9)
        for s in (1, -1): q.patch(s * 14, s * 58, .56, .97, st, out=1.05, n=4, line=lw * .9); [q.line([(s * a, v + (.012 if j % 2 else -.012)) for j, a in enumerate(range(16, 58, 8))], (96, 100, 112), lw * .7, 1.06) for v in (.66, .76, .86)]; q.patch(s * 122, s * 180, .56, .97, st, out=1.05, n=4, line=lw * .8)
        if dF > .1: rig.op_line([q.p(-15, .62, 1.07)[0], q.p(0, .59, 1.07)[0], q.p(15, .62, 1.07)[0]], GOLD, lw * 2.2)
        out = q
    elif tor == "segmentata":
        st = sp.get("steel", STEEL); q = rig.loft([(C(cf, 0, u), C.f * rf * b, C.l * rl * b) for u, cf, rf, rl in [(.050, .0, .078, .102), (.095, .0, .074, .094), (.180, .010, .092, .112), (.250, .006, .086, .118), (.302, -.002, .058, .092)]], st, depth=dT + .003, n=26, k=3, caps=(False, False)); dk = (92, 96, 108)
        [q.line([(a, v) for a in range(-180, 181, 12)], dk, lw * 1.3) for v in (.14, .28, .42, .55)]; [q.line([(0, v) for v in np.linspace(.02, .55, 4)], dk, lw)]
        for s in (1, -1): q.patch(s * 3, s * 46, .60, .97, st, out=1.04, n=4, line=lw); q.patch(s * 46, s * 74, .62, .99, st, out=1.09, n=3, line=lw)
        [rig.op_ell(q.p(a, v, 1.05)[0], lw * 1.5, lw * 1.5, rig.amb(GOLD), OUT, lw * .3) for a, v in ((-7, .74), (7, .74), (-7, .08), (7, .08), (-7, .21), (7, .21), (-7, .35), (7, .35)) if q.face(a, v) > .2]; out = q
    elif tor == "pectoral":
        T_.line([(-60, .60), (0, .72), (60, .60)], ln, lw * .7); [T_.line([(s * 20, v) for v in (.50, .70, .96)], LEATHER, lw * 3.4, 1.03) for s in (1, -1)]; [T_.line([(a, v) for a in range(0, 361, 20)], LEATHER, lw * 2.6, 1.03) for v in (.52,)]
        T_.patch(-25, 25, .42, .72, GOLD if sp.get("rich") else BRONZE, out=1.09, n=4, line=lw * 1.1); T_.line([(16 * math.cos(a), .57 + .09 * math.sin(a)) for a in np.linspace(0, 6.28, 14)], mixc(BRONZE, BLACK, .4), lw * .9, 1.10)
    elif tor == "bare":
        dk = mixc(sp["skin"], (110, 50, 36), .5); [T_.line([(s * a, v) for a, v in ((5, .62), (24, .555), (44, .62))], dk, lw) for s in (1, -1)]; T_.line([(0, v) for v in (.20, .40, .60, .74)], dk, lw * .9); [T_.line([(-15, v), (15, v)], dk, lw * .7) for v in (.28, .38)]
    elif tor in ("tunic", "sayo"):
        T_.line([(-22, .88), (0, .80), (22, .88)], ln, lw); [T_.line([(s * 34, v) for v in np.linspace(.05, .6, 4)], ln, lw * .7) for s in (1, -1)]; (_plaid(T_, sp, lw) if tor == "sayo" else None)
        if sp.get("clavi"): [T_.patch(s * 17, s * 23, .0, .97, sp["clavi"], out=1.02, n=1) for s in (1, -1)]
    elif tor == "toga":
        for i in range(7): v0 = .02 + i * .085; P = [(-100 + 170 * q, v0 + .46 * q ** 1.1) for q in np.linspace(0, 1, 12)]; T_.line(P, OUT, lw * 7.2, 1.07 + .012 * i); T_.line(P, rig.tones(c1)[0 if i % 2 else 1], lw * 5.6, 1.08 + .012 * i)
        if sp.get("trim"): P = [(-100 + 170 * q, .02 + 6.8 * .085 + .46 * q ** 1.1) for q in np.linspace(0, 1, 12)]; T_.line(P, sp["trim"], lw * 3.4, 1.17)
    if sp.get("torc") and dF > -.2: T_.line([(a, .97 - .05 * math.cos(math.radians(a))) for a in range(-100, 101, 14)], OUT, lw * 4, 1.05); T_.line([(a, .97 - .05 * math.cos(math.radians(a))) for a in range(-100, 101, 14)], GOLD, lw * 2.6, 1.06)
    if sp.get("baldric"): P = [(-64 + 150 * q, .92 - .80 * q) for q in np.linspace(0, 1, 10)]; s_ = out or T_; s_.line([(-a, v) for a, v in P], OUT, lw * 3.8, 1.08); s_.line([(-a, v) for a, v in P], LEATHER, lw * 2.6, 1.085)
    if sp.get("phal") and dF > .1: [rig.op_ell(T_.p(a, v, 1.22)[0], rig.h * .014, rig.h * .014, rig.amb(GOLD), OUT, lw * .7) for a in (-22, 0, 22) for v in (.36, .52)]


def scabbard(rig, sp, C, lw, drawn=False):
    """gladius on the right hip (Polybius VI 23); long sword for the Gauls"""
    k = sp.get("vaina")
    if not k: return
    ln = .24 if k == "gladius" else .40; a, b = C(.015, -.118 * sp["build"], .075), C(-.045, -.135 * sp["build"], .075 - ln); rig.rod(a, b, .016 if k == "gladius" else .013, (150, 44, 38) if k == "gladius" else LEATHER, parts=2, bias=.02); rig.rod(b, b - (a - b) * .04, .012, GOLD, bias=.021)
    if not drawn: d = unit(a - b); rig.rod(a, a + d * .062, .0075, (206, 186, 150), bias=.02); rig.begin(rig.depth(a) + .025); rig.op_ell(a + d * .072, rig.h * .0125, rig.h * .0125, (170, 120, 76), OUT, lw * .7)


# ------------------------------------------------------------------ shields: kind, width, height, colours
SHIELDS = {
    "s54": dict(kind="oval", w=.37, h=.69, c=(160, 44, 38), c2=GOLD, spine=True),          # republican scutum, 1.2 m (Polybius VI 23; Fayum find)
    "s54b": dict(kind="oval", w=.37, h=.69, c=(150, 40, 36), c2=(226, 214, 190), spine=True),
    "s150": dict(kind="oval", w=.37, h=.69, c=(206, 176, 120), c2=(150, 44, 38), spine=True), "s150b": dict(kind="oval", w=.37, h=.69, c=(90, 60, 84), c2=GOLD, spine=True),
    "s15": dict(kind="cut", w=.36, h=.60, c=(168, 40, 36), c2=GOLD, wings=True), "s70": dict(kind="rect", w=.37, h=.60, c=(172, 36, 32), c2=GOLD, wings=True),
    "parma": dict(kind="round", w=.44, h=.44, c=(196, 160, 104), c2=(150, 44, 38)), "auxr": dict(kind="flat", w=.30, h=.52, c=(60, 92, 120), c2=GOLD),
    "g1": dict(kind="flat", w=.32, h=.64, c=(62, 100, 92), c2=(226, 190, 96), spine=True, flat=True), "g2": dict(kind="flat", w=.32, h=.64, c=(190, 140, 60), c2=(96, 44, 40), spine=True, flat=True), "g3": dict(kind="flat", w=.32, h=.64, c=(120, 50, 44), c2=(226, 214, 180), spine=True, flat=True),
    "t1": dict(kind="hex", w=.31, h=.58, c=(206, 192, 160), c2=(40, 50, 60), flat=True), "t2": dict(kind="flat", w=.30, h=.58, c=(44, 60, 70), c2=(206, 176, 96), flat=True), "t3": dict(kind="hex", w=.31, h=.58, c=(132, 60, 44), c2=(226, 212, 180), flat=True),
    "late": dict(kind="round", w=.54, h=.54, c=(60, 80, 120), c2=GOLD), "caetra": dict(kind="round", w=.34, h=.34, c=(120, 76, 48), c2=BRONZE)}


def _top(kind, x):
    """half height of the outline at x in [-1, 1], as a share of h/2"""
    x = abs(x)
    if kind == "rect": return 1.0 if x < .86 else 1 - .10 * ((x - .86) / .14) ** 2
    if kind == "cut": return .86 + .14 * math.sqrt(max(0, 1 - (x * .98) ** 2)) if x < .93 else .80
    if kind == "hex": return 1 - .42 * x
    if kind == "oval": return (max(0, 1 - x ** 2.7)) ** (1 / 2.3)
    return math.sqrt(max(0, 1 - x * x))


def scutum(rig, c, n, up, name, scale=1.0):
    """curved shield: c = centre of the boss, n = outward normal, up = its vertical"""
    q = SHIELDS[name]; n = unit(n); up = unit(up - n * float(np.dot(up, n))); s = np.cross(up, n); w, h = q["w"] / 2 * scale, q["h"] / 2 * scale; th = math.radians(8 if q.get("flat") else 14 if q["kind"] == "round" else 50); kd = q["kind"]; N = 12
    def P(x, y, o=0.0): a = x * th; r = w / math.sin(th); nn = n * math.cos(a) + s * math.sin(a); return c + s * r * math.sin(a) - n * r * (1 - math.cos(a)) + up * y * h + nn * o, nn
    xs = [-1 + 2 * i / N for i in range(N + 1)]; xs[0], xs[-1] = -.995, .995; f = float(np.dot(n, rig.view)); col, c2 = q["c"], q["c2"]; rig.begin(rig.depth(c) + .05 * f + (.01 if f > 0 else 0))
    edge = [P(x, _top(kd, x))[0] for x in xs] + [P(x, -_top(kd, x))[0] for x in xs[::-1]]; rig.op_line(edge + [edge[0], edge[1]], OUT, rig.lw * 3.2)
    for a, b in zip(xs, xs[1:]):
        nm = P((a + b) / 2, 0)[1]; fr = float(np.dot(nm, rig.view)) > 0; rig.op_poly([P(a, _top(kd, a))[0], P(b, _top(kd, b))[0], P(b, -_top(kd, b))[0], P(a, -_top(kd, a))[0]], rig.tone(col if fr else (150, 112, 74), nm if fr else -nm))
    if f > .02:
        vis = lambda x: float(np.dot(P(x, 0)[1], rig.view)) > .02
        for k_, cc, lw_ in ((.93, mixc(c2, BLACK, .08), 2.6),):      # painted rim
            run = []
            for x, y in [(x * k_, _top(kd, x) * k_) for x in xs] + [(x * k_, -_top(kd, x) * k_) for x in xs[::-1]] + [(xs[0] * k_, _top(kd, xs[0]) * k_)]:
                if vis(x): run.append(P(x, y, .004)[0])
                else: (rig.op_line(run, cc, rig.lw * lw_) if len(run) > 1 else None); run = []
            if len(run) > 1: rig.op_line(run, cc, rig.lw * lw_)
        if q.get("wings"):
            for sx in (1, -1):
                if not vis(sx * .5): continue
                for sy in (1, -1): rig.op_poly([P(sx * x, sy * y, .004)[0] for x, y in ((.16, .20), (.55, .34), (.80, .66), (.52, .58), (.60, .80), (.34, .60), (.20, .74), (.10, .40))], rig.amb(c2)); rig.op_line([P(sx * x, sy * y, .004)[0] for x, y in ((0, .30), (.06, .52), (-.04, .60), (.04, .88))], rig.amb(c2), rig.lw * 2.4)
        elif kd in ("flat", "hex") and not q.get("spine"): [rig.op_line([P(x * a, y * b, .004)[0] for x, y in ((.2, .25), (.55, .40), (.5, .72), (.15, .62))], rig.amb(c2), rig.lw * 3) for a in (1, -1) for b in (1, -1)]
        elif kd == "round": rig.op_line([P(.62 * math.cos(a), .62 * math.sin(a), .004)[0] for a in np.linspace(0, 6.28, 22)], rig.amb(c2), rig.lw * 2.8)
        if q.get("spine"): sp_ = [P(0, y, .014)[0] for y in (.80, .30, -.30, -.80)]; rig.op_line(sp_, OUT, rig.h * .016 + rig.lw * 1.4); rig.op_line(sp_, rig.amb(mixc(WOOD, WHITE, .25)), rig.h * .014); rig.op_poly([P(a, b, .012)[0] for a, b in ((0, .34), (.17, 0), (0, -.34), (-.17, 0))], rig.tone(mixc(WOOD, WHITE, .2), n), OUT, rig.lw)
        if q.get("liso"): return
        b0 = P(0, 0, .02)[0]; R = .036 * rig.h * scale * (1 if kd != "round" else 1.1); e = max(.45, abs(f)); pl = [P(a, b, .010)[0] for a, b in ((.46, .12), (.46, -.12), (-.46, -.12), (-.46, .12))]; (rig.op_poly(pl, rig.tone(STEEL if kd in ("flat", "hex") else GOLD, n), OUT, rig.lw * .9) if kd != "round" else None); p0 = P(0, 0, .026)[0]; rig.op_ell(b0, R * 1.15, R * 1.15, rig.tone(STEEL_D, n), OUT, rig.lw); rig.op_ell(p0, R * .85, R * .85, rig.tone(STEEL if kd != "rect" else GOLD, n)); rig.op_ell(rig.P(p0)[0:2] and (rig.P(p0)[0] - R * .25, rig.P(p0)[1] - R * .28), R * .24, R * .22, (250, 248, 240))
    else: rig.op_line([P(-.55, 0, -.02)[0], P(.55, 0, -.02)[0]], (110, 78, 50), rig.h * .014); rig.op_line([P(0, .7, -.015)[0], P(0, -.7, -.015)[0]], (124, 90, 58), rig.h * .010)


# ------------------------------------------------------------------ weapons and standards
POLES = ("pilum", "hasta", "framea", "aquila", "signum", "vexil", "stake", "carnyx"); BLADES = ("gladius", "spatha", "club", "vitis", "dolabra", "falx")


def pole(rig, at, d, real, t, behind=.45, C=None, wind=1):
    d = unit(d); sd = unit(np.cross(d, rig.view))
    if real == "pilum":       # wooden half, iron shank, small hard point
        a, m, b = at - d * .50, at + d * .28, at + d * .66; rig.rod(a, m, .0085, WOOD, parts=3); rig.rod(m - d * .035, m + d * .02, .0150, mixc(WOOD, BLACK, .2), bias=.003); rig.rod(m, b, .0042, STEEL_D, parts=2, bias=.002); rig.plate([b + d * .05, b + sd * .011, b - d * .012, b - sd * .011], STEEL, w=.7, bias=.004, nrm=rig.view); return b
    if real in ("hasta", "framea"): ln = 1.36 if real == "hasta" else 1.30; a, b = at - d * behind, at + d * (ln - behind); rig.rod(a, b, .0078, mixc(WOOD, WHITE, .12), parts=4); e = b + d * .12; rig.plate([e, b + sd * .020 + d * .035, b - d * .02, b - sd * .020 + d * .035], STEEL, w=.8, bias=.004, nrm=rig.view); return b
    if real == "stake": rig.rod(at - d * .45, at + d * .50, .017, (150, 110, 68), parts=3); rig.plate([at + d * .60, at + d * .50 + sd * .017, at + d * .50 - sd * .017], (206, 172, 118), bias=.004, nrm=rig.view); return at
    top = at + d * max(.55, 1.42 - float(at[1])) if real != "carnyx" else at + d * .72; rig.rod(at - d * min(.55, float(at[1]) * .95), top, .0105, (150, 108, 66), parts=4); L_ = unit(V(1, 0, .15)); u = rig.h
    if real == "aquila":
        rig.begin(rig.depth(top) + .05); rig.op_poly([top - L_ * .045, top + L_ * .045, top + L_ * .032 + d * .045, top - L_ * .032 + d * .045], rig.tones(GOLD)[2], OUT, rig.lw); c = top + d * .12
        for s in (1, -1): rig.op_poly([c + L_ * s * .015, c + L_ * s * .07 + d * .05, c + L_ * s * .145 + d * .20, c + L_ * s * .165 + d * .10, c + L_ * s * .15 + d * .02, c + L_ * s * .115 - d * .03, c + L_ * s * .03 - d * .045], rig.tones(GOLD)[1], OUT, rig.lw); [rig.op_line([c + L_ * s * .05 + d * .01 * k, c + L_ * s * (.12 + .012 * k) + d * (.02 + .045 * k)], mixc(GOLD, BLACK, .4), rig.lw * .8) for k in (0, 1, 2)]
        rig.op_poly([c - d * .075, c - L_ * .035, c - L_ * .026 + d * .05, c + L_ * .026 + d * .05, c + L_ * .035], rig.tones(GOLD)[0], OUT, rig.lw); rig.op_ell(c + d * .075, u * .022, u * .024, rig.tones(GOLD)[0], OUT, rig.lw); rig.op_poly([c + d * .085 + L_ * .018, c + d * .072 + L_ * .050, c + d * .062 + L_ * .018], (226, 150, 60), OUT, rig.lw * .7)
    elif real == "signum":
        rig.begin(rig.depth(top) + .05)
        for i in range(4): p = top - d * (.06 + i * .085); rig.op_ell(p, u * .034, u * .034, rig.tones(GOLD)[1], OUT, rig.lw); rig.op_ell(p, u * .016, u * .016, rig.tones(GOLD)[0], OUT, rig.lw * .6)
        rig.op_line([top - L_ * .085, top + L_ * .085], OUT, u * .020); rig.op_line([top - L_ * .085, top + L_ * .085], rig.amb(GOLD), u * .013); [rig.op_line([top + L_ * s * .08, top + L_ * (s * .08 + .012 * math.sin(t * 4 + s)) - d * .16], RED, u * .014) for s in (1, -1)]; p = top + d * .012; rig.op_poly([p - L_ * .022, p - L_ * .026 + d * .05, p - L_ * .018 + d * .10, p + L_ * .012 + d * .105, p + L_ * .022 + d * .05, p + L_ * .020], rig.tones(GOLD)[0], OUT, rig.lw)
    elif real == "vexil":
        rig.rod(top - d * .03 - L_ * .17, top - d * .03 + L_ * .17, .008, GOLD, bias=.01); n = 8; P = [[top - d * (.035 + .28 * j / 4) + L_ * (-.15 + .30 * i / n) + V(0, 0, 1) * .018 * math.sin(i * .8 + t * 3 + j * .5) + L_ * .006 * j * math.sin(t * 2) for i in range(n + 1)] for j in range(5)]; rig.begin(rig.depth(top) + .05); ed = P[0] + [P[j][n] for j in range(5)] + P[4][::-1] + [P[j][0] for j in range(4, -1, -1)]; rig.op_line(ed, OUT, rig.lw * 2.2); nm = unit(V(0, .2, 1))
        for i in range(n): rig.op_poly([P[j][i] for j in range(5)] + [P[j][i + 1] for j in range(4, -1, -1)], rig.tones((168, 36, 34))[0 if math.sin(i * .8 + t * 3) > .6 else 1 if math.sin(i * .8 + t * 3) > -.6 else 2])
        rig.op_line(P[4], rig.amb(GOLD), rig.lw * 4); c = (P[2][4] + P[1][4]) / 2; rig.op_poly([c + L_ * x + d * y for x, y in ((0, .05), (.02, .015), (.085, .045), (.06, -.02), (.02, -.02), (0, -.06), (-.02, -.02), (-.06, -.02), (-.085, .045), (-.02, .015))], rig.amb(GOLD))
    elif real == "carnyx": rig.begin(rig.depth(top) + .05); rig.op_line([top, top + d * .08 + L_ * .10, top + d * .05 + L_ * .16], OUT, u * .05); rig.op_line([top, top + d * .08 + L_ * .10, top + d * .05 + L_ * .16], rig.amb(BRONZE), u * .034); rig.op_ell(top + d * .10 + L_ * .07, u * .008, u * .008, (40, 30, 30))
    return top


def blade(rig, at, d, real, side=None):
    d = unit(d); sd = unit(np.cross(d, rig.view))
    if real == "gladius": e = at + d * .36; rig.plate([at + sd * .019, at + d * .13 + sd * .0155, at + d * .27 + sd * .019, e, at + d * .27 - sd * .019, at + d * .13 - sd * .0155, at - sd * .019], STEEL, w=.9, nrm=rig.view, bias=.006); rig.rod(at - d * .004, at + d * .010, .019, (206, 186, 150), bias=.008); rig.rod(at - d * .055, at, .0095, (226, 212, 184), bias=.007); rig.begin(rig.depth(at) + .01); rig.op_ell(at - d * .064, rig.h * .0135, rig.h * .0135, (170, 120, 76), OUT, rig.lw * .8)
    elif real in ("spatha", "falx"):
        e = at + d * .50
        if real == "falx": c = unit(side if side is not None else V(0, 1, 0)); rig.plate([at + sd * .012, at + d * .30 + sd * .016, at + d * .46 + c * -.06, at + d * .56 - c * .15, at + d * .40 - c * .03, at + d * .28 - sd * .016, at - sd * .012], STEEL, w=.9, nrm=rig.view, bias=.006); rig.rod(at - d * .18, at + d * .02, .011, WOOD, bias=.007)
        else: rig.plate([at + sd * .018, at + d * .44 + sd * .015, e, at + d * .44 - sd * .015, at - sd * .018], STEEL, w=.9, nrm=rig.view, bias=.006); rig.rod(at - sd * .032, at + sd * .032, .008, GOLD, bias=.008); rig.rod(at - d * .06, at, .010, LEATHER, bias=.007); rig.begin(rig.depth(at) + .01); rig.op_ell(at - d * .068, rig.h * .014, rig.h * .014, GOLD, OUT, rig.lw * .8)
    elif real == "club": rig.rod(at - d * .06, at + d * .36, .0135, (150, 108, 66), bias=.006, taper=1.35)
    elif real == "vitis": rig.rod(at - d * .05, at + d * .40, .0085, (134, 96, 58), bias=.006); rig.begin(rig.depth(at) + .01); rig.op_ell(at - d * .06, rig.h * .013, rig.h * .013, (134, 96, 58), OUT, rig.lw * .7)
    elif real == "dolabra":
        a, b = at - d * .12, at + d * .42; rig.rod(a, b, .0105, WOOD, parts=2, bias=.006); s = unit(side if side is not None else sd); s = unit(s - d * float(np.dot(s, d))); p = b - d * .03; rig.plate([p - d * .016, p + s * .10 - d * .040, p + s * .115 + d * .040, p + d * .016], STEEL, bias=.01, nrm=rig.view); rig.plate([p - d * .014, p - s * .13 - d * .020, p + d * .014], STEEL_D, bias=.01, nrm=rig.view)


def thing(rig, fig, o, nm, d, q, k, t):
    """objects held: returns True when drawn"""
    C = o["C"]; at = o["hR"]; u = rig.h
    if nm == "tuba":
        a, b = o["head"] + C.f * .085 - V(0, .04, 0), None; d = unit(C.vec(1, -.05, .10 + .04 * math.sin(t * 3))); b = a + d * .62; rig.rod(a, b, .0095, (206, 156, 76), parts=3, bias=.06); rig.loft([(b, unit(np.cross(d, V(0, 1, .1))) * .011, unit(np.cross(d, np.cross(d, V(0, 1, .1)))) * .011), (b + d * .05, unit(np.cross(d, V(0, 1, .1))) * .018, unit(np.cross(d, np.cross(d, V(0, 1, .1)))) * .018), (b + d * .09, unit(np.cross(d, V(0, 1, .1))) * .045, unit(np.cross(d, np.cross(d, V(0, 1, .1)))) * .045)], (206, 156, 76), n=14, k=2, depth=rig.depth(b) + .06)
    elif nm == "cornu":
        m = o["head"] + C.f * .085 - V(0, .04, 0); r = .255; c = m + C.vec(.0, -.10, 0) - V(0, r * .72, 0) - C.f * .20; P = [m] + [c + C.f * r * math.cos(a) * 1.05 + V(0, 1, 0) * r * math.sin(a) * 1.12 - C.l * .06 for a in np.linspace(.55, -5.0, 22)]; b = P[-1]; dz = rig.depth(o["chest"]); rig.begin(max(rig.depth(m), dz) + .05); rig.op_line(P, OUT, u * .026 + rig.lw * 2); rig.op_line(P, rig.amb((206, 156, 76)), u * .022); rig.op_line(P, rig.amb((240, 206, 130)), u * .007); e = unit(P[-1] - P[-2]); g = b + e * .06; rig.op_poly([b + V(0, .014, 0), g + V(0, .05, 0), g - V(0, .05, 0), b - V(0, .014, 0)], rig.amb((206, 156, 76)), OUT, rig.lw); rig.op_ell(g, u * .022, u * .050, (110, 70, 40), OUT, rig.lw); rig.rod(c + V(0, r * 1.1, 0) - C.l * .06, c - V(0, r * 1.1, 0) - C.l * .06, .008, WOOD, bias=.04)
    elif nm == "tessera": c = at + C.vec(.03, 0, .045); n = unit(C.vec(-1, 0, .3) * (1 if k.get("flip") else -1)); up = unit(V(0, 1, 0) - n * n[1]); s = np.cross(up, n); rig.plate([c + s * .045 + up * .060, c - s * .045 + up * .060, c - s * .045 - up * .060, c + s * .045 - up * .060], (206, 166, 108), bias=.05, nrm=n); [rig.op_line([c + s * .028 + up * y, c - s * x + up * y], (96, 60, 40), rig.lw * 1.2) for y, x in ((.032, .028), (.008, .020), (-.016, .028), (-.038, .006))]
    elif nm == "stone": p = at + unit(d if d is not None else V(0, 1, 0)) * .03; rig.begin(rig.depth(p) + .03); rig.op_poly([p + V(a * .036, b * .032, 0) for a, b in ((-1, -.2), (-.5, .9), (.4, 1), (1, .2), (.7, -.8), (-.4, -.9))], rig.tone((164, 156, 146), V(0, 1, 0)), OUT, rig.lw)
    elif nm == "bundle": c = (o["hR"] + o["hL"]) / 2 + C.vec(.03, 0, .02); [rig.rod(c + C.l * .26 + C.vec(a, 0, b), c - C.l * .26 + C.vec(a, 0, b), .016, (140, 104, 64) if i % 2 else (124, 130, 78), bias=.05 + i * .002) for i, (a, b) in enumerate(((0, 0), (.028, .01), (.012, .032), (-.016, .022)))]
    elif nm == "sod": c = (o["hR"] + o["hL"]) / 2 + C.vec(.04, 0, .0); G = Frame(c, C.f, C.l, V(0, 1, 0)); P = lambda f, l, w: G(f * .05, l * .10, w * .035); [rig.plate([P(*p) for p in q_], cc, bias=.05 + e) for q_, cc, e in ((((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)), (126, 92, 62), .002), (((-1, -1, 1), (-1, 1, 1), (1, 1, 1), (1, -1, 1)), (118, 134, 72), .003))]
    elif nm == "sling":
        a = t * 16 + k.get("seed", 0) * 6; p = at + V(math.cos(a) * .20, .10 + math.sin(a) * .07, math.sin(a) * .16); rig.begin(rig.depth(at) + .05); rig.op_line([at, p], (110, 78, 50), rig.lw * 1.8); rig.op_ell(p, u * .030, u * .030, (255, 150, 60, 90)) if k.get("hot") else None; rig.op_ell(p, u * .017, u * .017, (255, 110, 40) if k.get("hot") else (150, 130, 110), OUT if not k.get("hot") else (255, 214, 120), rig.lw)
    elif nm == "lamp": pass
    else: return False
    return True


# ------------------------------------------------------------------ acts behind a shield
from act3 import ez, seg, L3, lerp
def turned(psi):
    """the carried shield shows its painted face: up to 30 degrees toward the camera"""
    w = (90 - psi + 180) % 360 - 180; w = w if abs(w) < 110 else (270 - psi + 180) % 360 - 180; a = math.radians(clamp(w, -32, 32)); return (math.cos(a), -math.sin(a), .05)
CARRY = dict(L=(.115, .150, .475), ld=(.9, -.2, 0))          # shield hangs at the left side, its rim a hand above the ground
def A_rguard(k, t, s, wp): q = math.sin(t * 2 + s * 6) * .006; return dict(hip=.452 + q, lean=9, fR=(-.14, -.075, 0, -24), fL=(.12, .06, 0), L=(.19, .045, .585 + q), R=(.04, -.19, .60), fist=True, rd=(.9, .1, .2), twist=-10, brow="focused", mouth="grim"), [(wp or "xiphos", (.95, .10, .14), {})] if wp not in ("spear",) else [("pole", (.95, .06, .22), dict(behind=.45, ln=1.4))]
def A_rstab(k, t, s, wp):     # the shield opens a hand's breadth, the point goes in and out
    per = k.get("per", 1.15); u = ((t + k.get("off", s * per)) % per) / per; e = ez(seg(u, .20, .36)) * (1 - ez(seg(u, .48, .78))); b = ez(seg(u, .05, .18)) * (1 - ez(seg(u, .3, .5)))
    return dict(hip=.450 - .02 * e, lean=9 + 9 * e, fR=(-.15, -.075, 0, -26), fL=(.12 + .08 * e, .06, .02 * math.sin(math.pi * seg(u, .2, .36))), hf=.04 * e, L=(.19 + .06 * b, .06 + .05 * e, .59 + .03 * b), R=(.05 + .26 * e, -.17 + .07 * e, .60 + .04 * e), fist=True, rd=(1, .1, .1), twist=-14 + 30 * e, brow="angry", mouth="shout" if .2 < u < .55 else "grit"), [(wp or "xiphos", (1, .06, .06), {})]
def A_rspear(k, t, s, wp):    # overhand spear above the shield rim
    per = k.get("per", 1.3); u = ((t + k.get("off", s * per)) % per) / per; e = ez(seg(u, .25, .42)) * (1 - ez(seg(u, .52, .85))); return dict(hip=.455 - .02 * e, lean=7 + 10 * e, fR=(-.15, -.075, 0, -26), fL=(.12 + .05 * e, .06, 0), L=(.19, .05, .60), R=(-.02 + .22 * e, -.17, .86 - .02 * e), fist=True, rd=(.6, .1, .5), twist=-14 + 26 * e, brow="angry", mouth="shout" if .25 < u < .6 else "grit"), [("pole", (1, .06, -.10), dict(behind=.55, ln=1.4))]
def A_throw(k, t, s, wp):     # one cast at `at` (or every per seconds); the weapon leaves the hand
    a = k.get("at"); per = k.get("per", 2.6); t1 = t - a if a is not None else ((t + k.get("off", s * per)) % per) - per * .45; w = ez(seg(t1, -.75, -.22)); e = ez(seg(t1, -.16, .06)); r = ez(seg(t1, .45, 1.0)) if a is None else ez(seg(t1, .6, 1.2))
    R = L3(L3((.10, -.17, .60), (-.14, -.21, .86), w), (.27, -.10, .80), e); R = L3(R, (.06, -.18, .58), r); P = dict(R=R, fistR=t1 < 0 or r > .6, L=(.20 - .06 * e, .12, .64 - .06 * e), fistL=True, lean=-9 * w * (1 - e) + 16 * e * (1 - r), twist=-26 * w * (1 - e) + 24 * e * (1 - r), fR=(-.14, -.07, 0, -26), fL=(.12, .06, 0), hip=.462, hp=-6 * w, brow="angry", mouth="shout" if -.15 < t1 < .5 else "grit"); it = k.get("item")
    if t1 >= 0 and (a is not None or r < .6): return P, []
    return P, ([(it, (0, 0, 1), {})] if it else [("pole", L3((.35, -.05, 1), (1, .05, .22), w), dict(behind=.55, ln=1.4))])
def A_tuba(k, t, s, wp): u = math.sin(t * 6 + s); return dict(R=(.23, -.05, .835), L=(.15, .05, .815), fist=True, rd=(.2, .2, 1), ld=(.2, -.2, 1), hp=-5 + u, hip=.478, mouth="o", mouth_open=.3, brow="raised", eyes="closed" if math.sin(t * .9 + s) > .5 else "open", elbow=.8), [("tuba", None, {})]
def A_cornu(k, t, s, wp): u = math.sin(t * 6 + s); return dict(R=(.14, -.10, .84), L=(.02, -.10, .62), fist=True, rd=(.2, .2, 1), ld=(.4, -1, 0), hp=-3 + u, hip=.478, mouth="o", mouth_open=.3, brow="raised"), [("cornu", None, {})]
def A_chop(k, t, s, wp):      # axe / pick: high, then down
    per = k.get("per", 1.25); u = (t / per + s) % 1; c = ez(seg(u, 0, .42)) * (1 - ez(seg(u, .48, .62))); d = L3((.92, .1, -.42), (-.35, -.05, 1), c); return dict(hip=.452 - .015 * (1 - c), lean=16 - 14 * c, R=L3((.25, -.06, .50), (.05, -.10, .94), c), L=L3((.20, .04, .46), (.08, .05, .88), c), fist=True, fR=(-.12, -.08, 0, -16), fL=(.10, .07, 0), hp=12 - 8 * c, brow="focused", mouth="grit"), [("xiphos", d, {})]
def A_pull(k, t, s, wp): u = .5 + .5 * math.sin(t * 4.2 + s * 6); return dict(hip=.44, lean=20 - 24 * u, R=(.27 - .05 * u, -.06, .66 - .06 * u), L=(.27 - .05 * u, .06, .70 - .06 * u), fist=True, fR=(.02, -.08, 0), fL=(.12, .07, 0), brow="angry", mouth="grit", hp=4), []
def A_carry(k, t, s, wp): return dict(R=(.20, -.12, .62), L=(.20, .12, .62), fist=True, lean=-3, hip=.470, brow="focused", mouth="grim"), [(k.get("item", "bundle"), None, {})]
def A_dump(k, t, s, wp): u = (t / 2.0 + s) % 1; e = ez(seg(u, .25, .5)) * (1 - ez(seg(u, .8, 1))); return dict(R=L3((.20, -.12, .62), (.30, -.12, .44), e), L=L3((.20, .12, .62), (.30, .12, .44), e), fist=e < .9, lean=30 * e - 2, hip=.470 - .04 * e, hp=14 * e, brow="focused", mouth="grit"), ([(k.get("item", "bundle"), None, {})] if u < .52 else [])
def A_sling(k, t, s, wp): return dict(R=(.02, -.18, 1.00), fistR=True, rd=(0, 0, 1), L=(.20, .14, .74), ld=(1, 0, .3), lean=-3, hip=.465, fR=(-.12, -.07, 0, -20), fL=(.10, .06, 0), brow="angry", mouth="grit", hp=-8), [("sling", None, {})]
def A_stone(k, t, s, wp): P, W_ = A_throw(dict(k, item="stone", per=k.get("per", 1.7)), t, s, wp); P["L"] = (.16, .16, .66); P["fistL"] = False; return P, W_
def A_club(k, t, s, wp): import act3; return act3.A_slash(dict(k, per=k.get("per", .95)), t, s, "xiphos")
def A_torch(k, t, s, wp): return dict(R=(.19, -.17, .74 + .01 * math.sin(t * 2)), fistR=True, rd=(.3, 0, 1), L=(.06, .15, .52), hip=.478, hp=2 * math.sin(t * .9), hy=12 * math.sin(t * .7 + s), brow="focused"), [("torch", (.25, 0, 1), {})]
def A_tessera(k, t, s, wp): e = ez(seg(t, k.get("at", .2), k.get("at", .2) + .5)); return dict(R=L3((.10, -.12, .58), (.27, -.07, .70), e), fistR=True, rd=(.9, .1, .3), lean=4 * e, hip=.477, brow="focused"), [("tessera", None, {})]
def A_tabread(k, t, s, wp): return dict(R=(.21, -.05, .72), L=(.17, .10, .62), fistR=True, rd=(.8, .2, .4), hp=14, hy=5 * math.sin(t * 2.2), eyes="half", brow="focused", hip=.478), [("tessera", None, {})]
def A_doze(k, t, s, wp): u = .5 + .5 * math.sin(t * 1.5 + s); return dict(hip=.474 - .004 * u, hp=20 + 7 * u, hr=7, lean=3 + 2 * u, R=(.09, -.10, .62), L=(.09, -.02, .60), fist=True, rd=(.4, .5, .6), ld=(.4, -.5, .6), eyes="closed", brow="neutral", mouth="open" if u > .6 else "line"), [("pole", (.06, .05, 1), dict(behind=.62, ln=1.4))]
def A_yawn(k, t, s, wp): u = (t / 3.2 + s) % 1; e = ez(seg(u, .1, .3)) * (1 - ez(seg(u, .6, .8))); return dict(R=(.10, -.18, .60), fistR=True, rd=(.5, 0, .6), L=L3((.05, .15, .50), (.15, .02, .86), e), ld=(0, -.6, .6), hp=-9 * e, eyes="closed" if e > .4 else "half", mouth="gasp" if e > .3 else "line", brow="raised" if e > .3 else "sad", hip=.476), [("pole", (.03, 0, 1), dict(behind=.58, ln=1.4))] if wp else []
def A_tap(k, t, s, wp): a = k.get("at", 1.0); e = ez(seg(t, a - .5, a)) * (1 - ez(seg(t, a + .35, a + .9))); return dict(R=L3((.10, -.16, .56), (.29, -.07, .76), e), fistR=True, rd=(1, .1, 0), lean=5 * e, hip=.478, brow="focused", mouth="grim", L=(.0, .15, .50)), [("xiphos", L3((.5, 0, -.7), (1, .05, -.05), e), {})]
def A_block_gate(k, t, s, wp): return dict(R=(.06, -.36, .76), L=(.06, .36, .76), rd=(.2, -.8, .5), ld=(.2, .8, .5), hip=.46, lean=4, fR=(0, -.12, 0), fL=(0, .12, 0), brow="angry", mouth="shout"), []
def A_lean_wall(k, t, s, wp): return dict(hip=.46, lean=16, R=(.20, -.12, .70), L=(.20, .12, .70), rd=(.9, 0, 0), ld=(.9, 0, 0), hy=14 * math.sin(t * .9 + s * 5), eyes="squint", brow="focused", mouth="line"), []
ACTS = {n[2:]: f for n, f in list(globals().items()) if n.startswith("A_")}
SWAP = {"guard": "rguard", "parry": "rguard", "shieldwall": "rguard"}; SHOW = {"idle", "shout", "point", "hurt", "proud", "rguard", "rstab", "rspear", "throw", "slash", "salute", "refuse", "shrug", "look_far", "talk", "tabread", "tessera", "baton", "cheer"}
