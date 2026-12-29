# -*- coding: utf-8 -*-
"""v17 of EP017 «La tortuga»: the raised shield (stand, kneel, front rank, roof), the whole testudo as one volume with overlapping shields, arrows that stay
in the wood, scale armour for man and horse, the kontos, siege engine, stones, new shields and helmets. Imported by act3 after gym16."""
import math, random
import numpy as np
import act3, gym15, rig3, fig3, roma3 as R3
from act3 import V, unit, ground, ez, seg, L3, clamp, keyed, slab, OUT, lerp
from rig3 import Rig, mixc, Frame
from fig3 import WOOD, GOLD, RED, WHITE, BLACK, STEEL, STEEL_D, BRONZE, LEATHER
from ink import Pen, SS, W, H

R3.SHIELDS.update(
    dura=dict(kind="rect", w=.36, h=.60, c=(176, 40, 36), c2=(236, 214, 150), wings=True), plano=dict(kind="flat", w=.30, h=.58, c=(186, 60, 48), c2=GOLD, flat=True),
    s36=dict(kind="oval", w=.38, h=.69, c=(164, 42, 38), c2=GOLD, spine=True), s36b=dict(kind="oval", w=.38, h=.69, c=(150, 36, 38), c2=(230, 214, 180), spine=True),
    s69f=dict(kind="rect", w=.38, h=.61, c=(172, 36, 32), c2=GOLD, wings=True), s69v=dict(kind="rect", w=.38, h=.61, c=(44, 74, 110), c2=(236, 214, 150), wings=True),
    sam=dict(kind="oval", w=.36, h=.62, c=(226, 214, 184), c2=(60, 84, 110), spine=True), sam2=dict(kind="oval", w=.36, h=.62, c=(190, 150, 84), c2=(110, 44, 40), spine=True),
    juego=dict(kind="oval", w=.38, h=.66, c=(214, 176, 96), c2=(160, 44, 38), spine=True), mimbreb=dict(kind="rect", w=.34, h=.56, c=(206, 168, 104), c2=(150, 106, 60)),
    biz=dict(kind="flat", w=.40, h=.56, c=(60, 92, 140), c2=(236, 206, 110), flat=True), biz2=dict(kind="flat", w=.40, h=.56, c=(160, 50, 60), c2=(240, 226, 190), flat=True),
    franco=dict(kind="round", w=.50, h=.50, c=(70, 104, 84), c2=(230, 206, 150)), franco2=dict(kind="round", w=.50, h=.50, c=(166, 60, 48), c2=(230, 206, 150)), adarga=dict(kind="round", w=.42, h=.42, c=(214, 190, 140), c2=(90, 60, 44)),
    riot=dict(kind="rect", w=.36, h=.60, c=(150, 160, 172), c2=(196, 204, 212), liso=True))


# ------------------------------------------------------------------ the raised shield
def _tortuga(k, t, s, wp):
    """one act for the whole drill. low: 0 stands … 1 left knee on the ground; up: 0 shield before the body … 1 overhead. Both may be keyframes"""
    lo_, e = clamp(keyed(k.get("low", 0.0), t)), clamp(keyed(k.get("up", 1.0), t)); q = math.sin(t * 1.7 + s * 7) * .004 * (1 + 2 * k.get("tired", 0)); tr = k.get("tired", 0) * .012 * math.sin(t * 19 + s * 5); a = math.radians(86 * e); hz = lerp(0, .145, lo_)
    L = L3((.19, .045, .60 - .10 * lo_), (.075, .10, 1.005 - hz), e); L = (L[0], L[1], L[2] + q + tr - .05 * keyed(k.get("sag", 0.0), t)); R = L3((.05, -.17, .58 - hz * .6), (.085, -.10, .985 - hz), e if not k.get("arma") else 0); R = (R[0], R[1], R[2] + (q + tr if e > .5 else 0))
    P = dict(hip=lerp(.474, .280, lo_), fR=L3((-.03, -.075, 0), (.15, -.075, 0), lo_), fL=(lerp(.06, -.24, lo_), .065, .03 * lo_, 0, 60 * lo_), knee=.12, L=L, R=R, fist=True, rd=(.5, .2, .8) if e > .5 else (.9, .1, .2), ld=(.4, -.3, .8), lean=6 - 4 * e + 3 * lo_, hp=-4 * e + 6 * (1 - e), brow="worried" if k.get("tired") else "focused", mouth="grit" if k.get("tired") else "grim", sweat=bool(k.get("tired")))
    P["sn"] = (math.cos(a), .02, math.sin(a)); P["su"] = (-math.sin(a) * 1.0, 0, math.cos(a)); P["so"] = L3((.055, 0, 0), (.02, -.10, .035), e); return P, ([(wp or "xiphos", (.95, .10, .14), {})] if k.get("arma") else [])
def A_tortuga(k, t, s, wp):
    """atras: seen from behind the shield leans back over the shoulders, so that its face is in sight"""
    P, W_ = _tortuga(k, t, s, wp)
    if k.get("atras"): P.update(sn=(-.62, 0, .78), su=(.78, 0, .62), so=(-.10, .0, .07))
    return P, W_
def A_lucha(k, t, s, wp):      # the two men who play at fighting on the roof: hop, cut, guard
    P, W_ = R3.A_rstab(dict(k, per=k.get("per", 1.0)), t, s, wp); P["lift"] = .07 * abs(math.sin(t * 4.2 + s * 6)); return P, W_
def A_empuja(k, t, s, wp): u = math.sin(t * 5 + s * 5); return dict(hip=.43, lean=30, R=(.27, -.12, .60 + .01 * u), L=(.27, .12, .60 - .01 * u), rd=(.9, 0, .2), ld=(.9, 0, .2), fR=(-.24 + .01 * u, -.07, 0, -14), fL=(.05, .07, 0), hp=-6, brow="angry", mouth="grit"), []
def A_piedron(k, t, s, wp):    # lifts a boulder over the wall and lets it go every per seconds
    per = k.get("per", 2.2); u = ((t + k.get("off", s * per)) % per) / per; e = ez(seg(u, .10, .45)); f = seg(u, .52, .62); P = dict(R=L3(L3((.16, -.10, .56), (.10, -.11, 1.0), e), (.27, -.10, .80), f), L=L3(L3((.16, .10, .56), (.10, .11, 1.0), e), (.27, .10, .80), f), fist=False, lean=-6 * e + 22 * f, hip=.468, brow="angry", mouth="grit" if u < .5 else "shout"); return P, ([("roca", None, {})] if u < .56 else [])
def A_lanza_abajo(k, t, s, wp):    # stabs with a long spear between the shields below
    per = k.get("per", 1.2); u = ((t + k.get("off", s * per)) % per) / per; e = ez(seg(u, .2, .4)) * (1 - ez(seg(u, .55, .9))); return dict(R=(.10 + .10 * e, -.14, .86 - .22 * e), L=(.22 + .06 * e, .02, .66 - .22 * e), fist=True, rd=(.6, .2, -.6), ld=(.6, -.3, -.6), lean=16 + 10 * e, hip=.462, hp=18, brow="angry", mouth="shout" if e > .4 else "grit"), [("pole", (.75, .10, -.85), dict(behind=.55, ln=1.7))]
def A_punal(k, t, s, wp):      # sneaks forward with a dagger
    u = math.sin(t * 2.2 + s * 6); return dict(hip=.445 + .006 * u, lean=20, R=(.20, -.15, .70 + .02 * u), fistR=True, rd=(.7, .2, .4), L=(.24, .13, .62), ld=(1, -.2, .2), fR=(-.12, -.08, 0), fL=(.14, .08, 0), hp=-6, brow="angry", mouth="smirk"), [("punal", (.75, .05, .55), {})]
def A_tira(k, t, s, wp):       # throws the bow away at `at`
    a = k.get("at", .5); e = ez(seg(t, a, a + .3)); b = ez(seg(t, a + .7, a + 1.2)); return dict(R=L3((.05, -.15, .50), (.20, -.15, .70), b), fistR=True, rd=(.7, .1, .5), L=L3((.18, .15, .66), (.20, .34, .52), e), fistL=e < .3, hip=.474, brow="angry", mouth="smirk", lean=6 * b), ([("arcoL", None, {})] if e < .25 else []) + ([("punal", (.75, .05, .6), {})] if b > .5 else [])
def A_cielo(k, t, s, wp):      # looks up at the sky, a hand over the eyes
    e = ez(seg(t, k.get("at", .1) + s * .3, k.get("at", .1) + s * .3 + .5)); return dict(hp=-24 * e, hy=6 * math.sin(t * .8 + s * 7), R=L3((.05, -.19, .47), (.16, -.07, .95), e), fistR=False, rd=(.3, .9, .2), L=(.07, .19, .47), brow="fear", eyes="wide", mouth="o" if e > .5 else "line", lean=-6 * e, gaze=(0, .6)), []
def A_golpe(k, t, s, wp):      # drives the boss of the shield into a face at `at`
    a = k.get("at", 1.0); e = ez(seg(t, a - .45, a - .12)) * (1 - seg(t, a - .10, a)); f = seg(t, a - .10, a + .04) * (1 - ez(seg(t, a + .35, a + .9))); P, W_ = R3.A_rguard(k, t, s, wp); L = L3(L3((.18, .10, .62), (.10, .14, .66), e), (.40, .02, .86), f); P.update(L=L, lean=-4 * e + 22 * f, sn=(1, .0, .10 + .25 * f), su=(-.2 * f, 0, 1), so=(.05, 0, 0), brow="angry", mouth="shout" if f > .3 else "grit", fR=(-.18, -.08, 0, -16), fL=(.10 + .10 * f, .08, 0)); return P, W_
NEW = {"golpe": A_golpe, "cielo": A_cielo, "tortuga": A_tortuga, "lucha": A_lucha, "empuja": A_empuja, "piedron": A_piedron, "lanza_abajo": A_lanza_abajo, "punal": A_punal, "tira": A_tira}
gym15.ACTS.update(NEW); act3.ACT.update(NEW); R3.SHOW |= {"tortuga", "lucha", "golpe"}

_thing = R3.thing
def bowshape(rig, at, up, fw, k=.36, bias=.03):
    P = [at + up * v * k - fw * (.10 * abs(v) ** 1.6 - (.10 * max(0, abs(v) - .8) / .2 if abs(v) > .8 else 0)) for v in np.linspace(-1, 1, 15)]; rig.begin(rig.depth(at) + bias); rig.op_line(P, OUT, rig.h * .017); rig.op_line(P, (134, 78, 48), rig.h * .010); rig.op_line([P[0], P[-1]], (236, 228, 206), max(1, rig.lw * .8))
def rock(rig, c, r, bias=.05, seed=1): q = random.Random(seed); rig.tube([c - V(r * .7, 0, 0), c + V(0, r * .1, 0), c + V(r * .7, 0, 0)], (r * .55, r * q.uniform(.85, 1.0), r * .5), (150, 144, 136), bias=bias, n=9)
def thing(rig, fig, o, nm, d, q, k, t):
    C = o["C"]; at = o["hR"]; c2 = (o["hR"] + o["hL"]) / 2
    if nm == "roca": rock(rig, c2 + V(0, .06, 0), .15); return True
    if nm == "punal": d = unit(d); sd = unit(np.cross(d, rig.view)); rig.plate([at + d * .02 + sd * .013, at + d * .13 + sd * .010, at + d * .19, at + d * .13 - sd * .010, at + d * .02 - sd * .013], STEEL, w=.9, nrm=rig.view, bias=.02); rig.rod(at - sd * .028, at + sd * .028, .008, GOLD, bias=.022); rig.rod(at - d * .05, at + d * .01, .010, WOOD, bias=.021); return True
    if nm == "arcoL": bowshape(rig, o["hL"], unit(V(.1, 1, 0)), C.f); return True
    if nm == "tablilla17": return _thing(rig, fig, o, "tessera", d, q, k, t)
    if nm == "scutum_pieza": R3.scutum(rig, c2 + C.f * .06 + V(0, .06, 0), C.vec(1, 0, .05), V(0, 1, 0), k.get("pieza", "dura"), k.get("ps", 1.0)); return True
    return _thing(rig, fig, o, nm, d, q, k, t)
R3.thing = thing; R3.POLES = R3.POLES + ("kontos",)
_pole = R3.pole
def pole(rig, at, d, real, t, behind=.45, C=None, wind=1):
    if real == "kontos": d = unit(d); a, b = at - d * behind * 1.15, at + d * 1.55; rig.rod(a, b, .0115, (150, 106, 66), parts=5); sd = unit(np.cross(d, rig.view)); rig.plate([b + d * .17, b + d * .05 + sd * .022, b - d * .02, b + d * .05 - sd * .022], STEEL, w=.9, bias=.004, nrm=rig.view); rig.rod(a - d * .05, a, .009, STEEL_D); return b
    return _pole(rig, at, d, real, t, behind, C, wind)
R3.pole = pole

_hat = R3.hat
def hat(rig, sp, hat_, F, u, ring, E, h, dep, facing, lw):
    k = hat_[0]; c = hat_[1] if len(hat_) > 1 and hat_[1] is not None else STEEL; c2 = hat_[2] if len(hat_) > 2 else None; _v = fig3._v
    L = lambda rs, col, **q: rig.loft(rs, col, own=False, n=24, **{"k": 3, "caps": (False, True), **q})
    if k == "cinta":        # Parthian: a band tied round the bobbed hair, its ends behind
        rig.begin(dep + .03); L([ring(.66, .575, .50, -.02, .02), ring(.76, .575, .50, -.02, .02)], c, k=2, caps=(False, False)); b = E(-.58, 0, .70); rig.begin(dep + (.03 if facing < .1 else -.05)); [rig.op_poly([b + F.l * s * u * .03, b - F.f * u * .10 + F.l * s * u * .22 - F.u * u * .46, b - F.f * u * .06 + F.l * s * u * .10 - F.u * u * .50], rig.tone(c, -F.f), OUT, lw * .7) for s in (1, -1)]
    elif k == "cata":       # cataphract: conical helmet, face covered by a mask, curtain of scales
        rig.begin(dep - .004); L([ring(-.24, .62, .66, -.02), ring(.12, .56, .53, -.02), ring(.44, .53, .48, -.02)], mixc(c, BLACK, .12), caps=(False, False)); rig.begin(dep + .004); m = h.patch(-72, 72, _v(-.02), _v(.70), c, out=1.10, n=12, line=lw)
        if facing > -.1:
            for s in (1, -1): rig.op_poly([h.p(s * a, _v(v), 1.13)[0] for a, v in ((10, .47), (34, .50), (36, .43), (12, .40))], (30, 24, 26))
            rig.op_line([h.p(a, _v(.18), 1.13)[0] for a in (-15, 0, 15)], (40, 30, 30), lw * 2); rig.op_line([h.p(0, _v(v), 1.17)[0] for v in (.50, .34, .28)], mixc(c, WHITE, .4), lw * 1.6)
        s_ = L([ring(.62, .55, .49, -.01), ring(.86, .50, .44, -.015), ring(1.10, .30, .27, -.02), ring(1.34, .08, .07, -.02), ring(1.46, .02, .02, -.02)], c); s_.patch(0, 360, .0, .14, GOLD, out=1.03, n=24); [s_.line([(a, v) for v in (.15, .5, .9)], mixc(c, BLACK, .4), lw) for a in range(0, 360, 60)]
        if c2: fig3._plume(rig, E(-.02, 0, 1.4), F.u, -F.f, c2, dep + .01, sp.get("_t", 0), .8, 2)
    elif k == "riot":       # today: round helmet with a clear visor
        rig.begin(dep + .004); h.patch(66, 294, _v(.0), _v(.75), c, out=1.18, n=16, line=lw * .8); L([ring(.60, .60, .53, -.02, .02), ring(.84, .57, .50, -.03), ring(1.04, .42, .38, -.04), ring(1.14, .14, .13, -.05)], c)
        if facing > -.2: v_ = [h.p(a, _v(v), 1.26)[0] for a, v in [(q, .66) for q in range(-66, 67, 12)] + [(q, .04) for q in range(66, -67, -12)]]; rig.begin(dep + .05); rig.op_poly(v_, (186, 206, 218, 90), (60, 66, 76), lw * 1.2); rig.op_line([h.p(a, _v(v), 1.28)[0] for a, v in ((-44, .56), (-34, .16))], (244, 250, 252), lw * 1.6)
    elif k == "spangen":    # early medieval: ribbed cone with nasal
        rig.begin(dep + .004); h.patch(80, 280, _v(.02), _v(.70), mixc(c, BLACK, .15), out=1.12, n=14, line=lw * .7); s_ = L([ring(.64, .54, .48, -.01), ring(.88, .48, .43, -.015), ring(1.10, .27, .25, -.02), ring(1.24, .05, .05, -.02)], c); s_.patch(0, 360, .0, .15, GOLD, out=1.03, n=24); [s_.patch(a - 6, a + 6, .1, .95, GOLD, out=1.02, n=1) for a in (0, 90, 180, 270)]; (h.patch(-7, 7, _v(.34), _v(.70), c, out=1.20, n=2, line=lw * .8) if facing > -.1 else None)
    else: _hat(rig, sp, hat_, F, u, ring, E, h, dep, facing, lw)
R3.hat = hat

_trunk = R3.trunk
def trunk(rig, sp, T_, C, b, dT, lw, tor):
    """scale armour on top of the mail shape; a crossed jacket for the Parthians"""
    out = _trunk(rig, sp, T_, C, b, dT, lw, tor)
    if sp.get("escamas") and out is None: pass
    if sp.get("escamas"):
        q = rig.loft([(C(cf, 0, u), C.f * rf * b, C.l * rl * b) for u, cf, rf, rl in [(.030, 0, .082, .108), (.095, 0, .076, .096), (.185, .008, .092, .116), (.255, .005, .085, .121), (.306, -.003, .060, .094)]], sp["escamas"], depth=dT + .006, n=26, k=3, caps=(False, False)); dk = mixc(sp["escamas"], BLACK, .45)
        for j, v in enumerate(np.linspace(.08, .94, 9)): q.line([(a + (9 if j % 2 else 0), v + (.035 if i % 2 else 0)) for i, a in enumerate(range(-180, 181, 9))], dk, lw * .9, 1.012)
    if sp.get("cruzado"): [T_.line([(s * 30, .97), (0, .50)], OUT, lw * 4.4, 1.04) for s in (1, -1)]; [T_.line([(s * 30, .97), (0, .50)], sp["cruzado"], lw * 3.0, 1.045) for s in (1, -1)]; T_.patch(-8, 8, .0, .5, sp["cruzado"], out=1.035, n=1)
    return out
R3.trunk = trunk


def bard(rig, ho_B, BV, NF, Nn, hd, Hh, K, col, trim=GOLD, dn=0.0, dh=0.0):
    """a horse in scale armour: long blanket of scales, neck and head"""
    dk = mixc(col, BLACK, .42)
    s_ = rig.loft([(ho_B(f, 0, u), BV(0, 0, 1) * a * K, BV(0, 1, 0) * b * K) for f, u, a, b in ((-.60, .74, .24, .17), (-.42, .74, .29, .215), (-.15, .72, .29, .215), (.12, .72, .29, .215), (.36, .73, .28, .205), (.50, .76, .20, .15))], col, depth=rig.depth(ho_B(0, 0, .78)) + .003, n=28, k=2, open_=(-138, 138), inner=(110, 60, 46))
    for j, a in enumerate(range(-132, 133, 14)): s_.line([(a + (5 if i % 2 else 0), v) for i, v in enumerate(np.linspace(.03, .97, 23))], dk, rig.lw * .9, 1.012)
    [s_.patch(a, b, 0, 1, trim, out=1.02, n=1) for a, b in ((-138, -128), (128, 138))]; s_.patch(-138, 138, .95, 1.0, trim, out=1.02, n=16)
    nk = [(Nn(-.03, 0, -.04), NF.vec(.5, 0, .85) * .205 * K, NF.l * .140 * K), (Nn(.10, 0, .16), NF.vec(.62, 0, .78) * .170 * K, NF.l * .104 * K), (Nn(.21, 0, .36), NF.vec(.75, 0, .66) * .130 * K, NF.l * .084 * K), (Nn(.265, 0, .48), NF.vec(.8, 0, .6) * .104 * K, NF.l * .074 * K)]
    q = rig.loft([(p, unit(np.cross(unit(nk[min(3, i + 1)][0] - nk[max(0, i - 1)][0]), NF.l)) * np.linalg.norm(a_), b_) for i, (p, a_, b_) in enumerate(nk)], col, depth=dn + .035, n=20, k=3)
    for j, v in enumerate(np.linspace(.08, .92, 8)): q.line([(a + (9 if j % 2 else 0), v + (.03 if i % 2 else 0)) for i, a in enumerate(range(-180, 181, 12))], dk, rig.lw * .9, 1.012)
    h_ = rig.loft([(Hh(f, 0, u), hd.u * a * K, hd.l * b * K) for f, u, a, b in ((-.02, .015, .106, .086), (.10, .004, .108, .084), (.22, .0, .080, .062), (.31, .0, .064, .056))], mixc(col, WHITE, .12), depth=dh + .012, n=20, k=2, caps=(False, False)); e = rig.h * .019 * K
    for s in (1, -1):
        if h_.face(s * 62, .55) > .08: p = h_.p(s * 62, .50, 1.02)[0]; rig.op_ell(p, e * 1.5, e * 1.3, dk); rig.op_ell(p, e * .9, e * .8, (30, 22, 20))


# ------------------------------------------------------------------ the testudo as one body
class Testudo:
    """cols × rows men under their shields. x, g = centre of the front edge on the ground, h = height of a man, psi = heading.
    low 0..1 (kneeling), adv = march speed in men per second (feet and sway), slope = rear ranks lower (the games) , arrows = (n, t0, t1) stuck one after another,
    holes = [(row, col, t0, t1)] a roof shield drops, broken = keyframes 0..1 (shields scatter), pitch higher = more roof visible"""
    DF, DL = .46, .335
    def __init__(self, x, g, h, cols=7, rows=6, psi=70, sh=("s36", "s36b"), low=0.0, adv=0.0, slope=0.0, arrows=None, holes=(), broken=0.0, pitch=16, persp=.05, seed=3, route=None, front=True, xray=0.0, t_in=None, feet=True, tilt=.10, hot=None, sag=None, gap=0.0, tones=.09):
        self.__dict__.update(x=x, g=g, h=h, cols=cols, rows=rows, psi=psi, sh=sh, pitch=pitch, persp=persp, seed=seed, front=front, feet=feet, tilt=tilt, gap=gap, tones=tones, slope=slope, adv=adv); self._c = {}
        self.kw = dict(low=low, arrows=arrows, holes=holes, broken=broken, route=route, xray=xray, t_in=t_in, hot=hot, sag=sag)      # word times inside kw become shot-local
    def __getattr__(self, n):
        kw = self.__dict__.get("kw") or {}
        if n in kw: return kw[n]
        raise AttributeError(n)
    def lo(self, v): return v
    def pos(self, t):
        x, g, h = self.x, self.g, self.h
        if self.route: (x0, g0, h0), (x1, g1, h1), t0, t1 = self.route; u = seg(t, t0, t1); u = u * u * (3 - 2 * u) if t1 > t0 + 99 else u; x, g, h = lerp(x0, x1, u), lerp(g0, g1, u), lerp(h0, h1, u)
        return x, g, h
    def roofz(self, r_, low): return (1.055 if self.slope == 0 else 1.055 - self.slope * r_ / max(1, self.rows - 1)) - .205 * low
    def frame(self): return ground(self.psi)
    def at(self, f, l, up=0.0, t=0.0):
        """screen place and man height of a point of the roof: f ranks behind the front, l files from the middle"""
        x, g, h = self.pos(t); rig = Rig(x, g, h, "day", pitch=self.pitch, persp=self.persp); G = self.frame(); r_ = clamp(f / self.DF, 0, self.rows - 1); p = G(-f, l, self.roofz(r_, clamp(keyed(self.low, t))) + .03 + up); a = rig.P(p); return a[0], a[1], rig.scale(p)
    def cell(self, r_, c_, low): return -(r_ * self.DF * (1 - .10 * low)), (c_ - (self.cols - 1) / 2) * self.DL * (1 + self.gap)
    def draw(self, pen, t, D, key=None):
        if self.t_in is not None and t < self.t_in: return
        x, g, h = self.pos(t); low = clamp(keyed(self.low, t)); br = clamp(keyed(self.broken, t)); n_ar = 0
        if self.arrows: n_, a0_, a1_ = self.arrows; n_ar = n_ if a1_ <= a0_ else int(round(n_ * clamp((t - a0_) / (a1_ - a0_))))
        live = self.adv or br > 0 or self.holes or self.hot or self.sag or self.xray; sway = math.sin(t * 2.0 + self.seed)
        q = (round(low, 2), n_ar, round(h), key, int(t * 6) % 12 if live and not br else round(t, 2) if live else 0)
        if q not in self._c:
            if len(self._c) > 14: self._c.clear()
            ww, hh = W + 800, H + 700; p2 = Pen((ww, hh)); self._paint(p2, 900.0, 900.0, h, t, low, br, n_ar, key or "day"); bb = p2.img.getbbox() or (0, 0, 4, 4); self._c[q] = (p2.img.crop(bb), bb[0] - 900 * SS, bb[1] - 900 * SS)
        im, ox, oy = self._c[q]; bob = (h * .008 * sway if self.adv else h * .0025 * sway); bx, by = int(x * SS + ox + (h * .006 * math.sin(t * 1.3) * SS if self.adv else 0)), int(g * SS + oy + bob * SS); sx, sy = max(0, -bx), max(0, -by)
        if bx < pen.img.width and by < pen.img.height and sx < im.width and sy < im.height: pen.img.alpha_composite(im, (max(0, bx), max(0, by)), (sx, sy))
    def _paint(self, pen, x, g, h, t, low, br, n_ar, key):
        rig = Rig(x, g, h, key, pitch=self.pitch, persp=self.persp, lw=max(1.0, h * .0042)); G = self.frame(); r = random.Random(self.seed); C_, R_ = self.cols, self.rows; L_ = C_ * self.DL * (1 + self.gap) / 2; F_ = (R_ - 1) * self.DF * (1 - .10 * low); vf = float(np.dot(G.f, rig.view)); vl = float(np.dot(G.l, rig.view)); side = 1 if vl > 0 else -1
        # shadow on the ground
        q_ = [rig.P(G(a, b, 0)) for a, b in ((.20, -L_), (.20, L_), (-F_ - .24, L_), (-F_ - .24, -L_))]; pen.poly([(a + h * .10, b + h * .02) for a, b in q_], fill=(40, 30, 30, 60), outline=None, w=0)
        # the dark inside
        zt = lambda r_: self.roofz(r_, low) - .03
        if br < .6 and self.xray < .5:
            rig.begin(-99); body = (52, 38, 36)
            if vf > .05: rig.op_poly([G(.10, -L_, .06), G(.10, L_, .06), G(.10, L_, zt(0)), G(.10, -L_, zt(0))], body)
            else: rig.op_poly([G(-F_ - .1, -L_, .06), G(-F_ - .1, L_, .06), G(-F_ - .1, L_, zt(R_ - 1)), G(-F_ - .1, -L_, zt(R_ - 1))], body)
            rig.op_poly([G(.10, side * L_ * .96, .06), G(-F_ - .1, side * L_ * .96, .06), G(-F_ - .1, side * L_ * .96, zt(R_ - 1)), G(.10, side * L_ * .96, zt(0))], body)
        # legs of the men on the visible faces
        ph = t * 1.0 * (self.adv or 0)
        def leg(f, l, s_, idx):
            st = .10 * math.sin(2 * math.pi * (ph + (idx % 2) * .5 + (0 if s_ > 0 else .5))) if self.adv else (.05 * s_); up_ = max(0, .05 * math.cos(2 * math.pi * (ph + (idx % 2) * .5 + (0 if s_ > 0 else .5)))) if self.adv else 0
            sk = ((222, 176, 138), (206, 156, 118), (190, 140, 104))[idx % 3]; a, b = G(f + st, l + s_ * .055, .035 + up_), G(f + .02 + st * .4, l + s_ * .055, .44 - .20 * low); rig.tube([b, (a + b) / 2, a], (.040, .040, .026), sk, n=9, k=1); rig.tube([a - G.u * .012 - G.f * .025, a - G.u * .012 + G.f * .075], (.028, .022), (110, 74, 48), n=8, k=1)
        if self.feet and br < .9:
            cells = [(0, c) for c in range(C_)] if vf > .05 else [(R_ - 1, c) for c in range(C_)]
            if abs(vl) > .12: cells += [(i, C_ - 1 if side > 0 else 0) for i in range(R_)]
            for i, (a, c) in enumerate(dict.fromkeys(cells)): f, l = self.cell(a, c, low); [leg(f - .02, l, s_, i) for s_ in (1, -1)]
        nm = self.sh if isinstance(self.sh, (tuple, list)) else (self.sh,); faces = []; base = {}
        def tint(name, k_):
            if name not in base: base[name] = dict(R3.SHIELDS[name])
            c = base[name]["c"]; R3.SHIELDS["_t"] = dict(base[name], c=tuple(int(clamp(v * k_, 0, 255)) for v in c)); return "_t"
        def put(c0, n_, up_, idx, bi):
            k_ = 1 + r.uniform(-self.tones, self.tones); a_ = r.random(); b_ = r.random(); e_ = r.random()
            if br > 0: w_ = clamp(br * 1.5 - .5 * a_); d_ = G.l * (b_ - .5) * 1.1 * w_ + G.f * (e_ - .3) * .8 * w_ - G.u * max(0, c0[1] - .10) * .85 * w_ * (1 if a_ > .35 else .3); c0 = c0 + d_; n_ = unit(n_ * (1 - .8 * w_) + V(b_ - .5, .6, e_ - .2) * w_); up_ = unit(up_ + V(e_ - .5, 0, b_ - .5) * 1.4 * w_)
            i0 = len(rig.items); R3.scutum(rig, c0, n_, up_, tint(nm[idx % len(nm)], k_), max(1.0, .66 / R3.SHIELDS[nm[idx % len(nm)]]["h"]) if R3.SHIELDS[nm[idx % len(nm)]]["h"] < .60 else 1.0); rig.items[i0:] = [(bi + it[0] * .001, it[1], it[2]) for it in rig.items[i0:]]; faces.append((c0, unit(n_), unit(up_), bi)); return c0
        zc = .60 - .17 * low
        # rear, sides, front, roof: explicit order, so that every tile covers the one below
        far = [];
        sidez = lambda i: (zc if self.slope == 0 else min(zc, zt(i) - .36))
        rows_ = list(range(R_)) if vf < 0 else list(range(R_))[::-1]
        if abs(vl) > .10:
            for j, i in enumerate(rows_): f, l = self.cell(i, C_ - 1 if side > 0 else 0, low); put(G(f, l + side * .17, sidez(i)), G.l * side, G.u, i, 10 + j * .01)
        if self.front and vf > .05:
            for c in range(C_): f, l = self.cell(0, c, low); put(G(f + .23, l, zc + (.008 if c % 2 else 0)), G.f, G.u, c, 12 + (.01 if c % 2 else 0))
        elif vf <= .05:
            for c in range(C_): f, l = self.cell(R_ - 1, c, low); put(G(f - .23, l, sidez(R_ - 1)), -G.f, G.u, c, 12 + (.01 if c % 2 else 0))
        tl = self.tilt; up_n = unit(G.u + G.f * tl + (G.f * -self.slope * .5 if self.slope else 0))
        ropen = {(a, b): (u, v) for a, b, u, v in self.holes}
        for j, i in enumerate(range(R_ - 1, -1, -1) if self.slope == 0 else range(R_ - 1, -1, -1)):
            for c in range(C_):
                f, l = self.cell(i, c, low); z = self.roofz(i, low) + (.012 if c % 2 else 0); n_ = up_n
                if (i, c) in ropen: u, v = ropen[(i, c)]; e_ = ez(seg(t, u, u + .35)) * (1 - ez(seg(t, v, v + .35))); z -= .34 * e_; n_ = unit(up_n * (1 - .7 * e_) + G.f * .8 * e_ + G.l * .3 * e_)
                if self.sag: z -= keyed(self.sag, t) * (.5 + .5 * math.sin(i * 3 + c * 5 + t * 5)) * .10
                if (i, c) in ropen and z < self.roofz(i, low) - .05: rig.begin(13.9 + j * .1 - .001); w_ = .15; rig.op_poly([G(f + a * .22, l + b * w_, self.roofz(i, low) - .02) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (40, 28, 28))
                put(G(f + .02, l, z), n_, unit(G.f - up_n * float(np.dot(G.f, up_n))), i + c, 14 + j * .1 + (.02 if c % 2 else 0) + (-.05 if (i, c) in ropen else 0))
        # arrows in the wood, always the same ones in the same order
        q2 = random.Random(self.seed + 11); FL = [(c0, n_, up_, bi) for c0, n_, up_, bi in faces if float(np.dot(n_, rig.view)) > .08]
        for _ in range(n_ar if FL else 0):
            c0, n_, up_, bi = FL[q2.randrange(len(FL))]; s_ = np.cross(up_, n_); p = c0 + s_ * q2.uniform(-.11, .11) + up_ * q2.uniform(-.22, .22) + n_ * .02; d = unit(n_ * .8 + V(q2.uniform(-.35, .35), .55, q2.uniform(-.1, .35))); e = p + d * .30; rig.begin(20 + bi * .01); rig.op_line([p, e], OUT, rig.h * .013); rig.op_line([p, e], (200, 166, 112), rig.h * .0065); sd = unit(np.cross(d, rig.view)) * .024
            rig.op_poly([e - d * .085, e - d * .06 + sd, e + sd, e, e - sd, e - d * .06 - sd], (238, 230, 212), OUT, rig.lw * .6)
        if self.hot: a, b, tone = self.hot; c0 = G(*self.cell(a, b, low), self.roofz(a, low) + .08); rig.begin(40); rig.op_ell(c0, rig.h * .20, rig.h * .13, (0, 0, 0, 0), tone, rig.lw * 3)
        rig.flush(pen, floor=(g, key)); R3.SHIELDS.pop("_t", None)


# ------------------------------------------------------------------ things of the siege and of the road
def ballista17(rig, t, psi=70.0, roll=0.0):
    """torsion engine on its stand (the machine pushed over the wall at Cremona)"""
    G = ground(psi, (0, 0, 0)).turn(pitch=roll); B = lambda f, l, u: G(f, l, u); c = (150, 108, 68)
    for l in (1, -1): rig.rod(B(-.45, l * .26, 0), B(.10, l * .10, .62), .030, c, parts=2); rig.rod(B(.50, l * .26, 0), B(.05, l * .10, .62), .030, c, parts=2); rig.rod(B(-.45, l * .26, .04), B(.50, l * .26, .04), .026, c, parts=2)
    rig.rod(B(-.75, 0, .62), B(.72, 0, .74), .045, (164, 120, 76), parts=3, bias=.05); [slab(rig, B(.52, s * .20, .58), .10, .34, .12, (120, 84, 54), bias=.10) for s in (1, -1)]; [rig.tube([B(.52, s * .20, .60), B(.52, s * .20, .90)], (.038, .038), (214, 196, 150), k=1, bias=.16) for s in (1, -1)]; rig.rod(B(.52, -.30, .93), B(.52, .30, .93), .026, c, parts=3, bias=.12); rig.rod(B(.52, -.30, .57), B(.52, .30, .57), .026, c, parts=3, bias=.12)
    for s in (1, -1): rig.rod(B(.50, s * .20, .76), B(.18, s * .62, .78), .020, (134, 92, 58), bias=.14); rig.begin(9); rig.op_line([B(.18, s * .62, .78), B(-.30, 0, .72)], (236, 226, 200), rig.lw * 1.6)
def carro17(rig, t, psi=70.0):
    """two-wheeled baggage cart"""
    G = ground(psi); c = (160, 118, 74); [slab(rig, G(0, 0, .34), .50, .22, .60, c, yaw=psi - 90 if False else 0)] if abs(math.sin(math.radians(psi))) > .9 else rig.tube([G(-.42, 0, .44), G(.40, 0, .44)], (.20, .20), c, k=1, bias=.02)
    for s in (1, -1):
        o = G(0, s * .30, .24); P = [o + G.f * .24 * math.cos(a) + G.u * .24 * math.sin(a) for a in np.linspace(0, 6.283, 22)]; rig.begin(rig.depth(o) + (.2 if s * float(np.dot(G.l, rig.view)) > 0 else -.2)); rig.op_line(P, OUT, rig.h * .055); rig.op_line(P, (120, 82, 52), rig.h * .035); [rig.op_line([o - (G.f * math.cos(a) + G.u * math.sin(a)) * .22, o + (G.f * math.cos(a) + G.u * math.sin(a)) * .22], (120, 82, 52), rig.h * .020) for a in np.linspace(0, 3.14, 5)[:-1]]
    rig.rod(G(.40, .10, .40), G(1.0, .10, .52), .018, c, parts=2); rig.rod(G(.40, -.10, .40), G(1.0, -.10, .52), .018, c, parts=2)
def camel17(rig, t, psi=60.0, gait=True, seed=0.0, load=True):
    """a camel loaded with bundles of arrows"""
    G = ground(psi); c = (200, 160, 108); q = t / 1.25 + seed; bob = .012 * math.sin(4 * math.pi * q) if gait else 0
    for i, (f, s, ph) in enumerate(((-.34, 1, 0), (.34, 1, .25), (-.34, -1, .5), (.34, -1, .75))):
        u = (q + ph) % 1; x = (.17 - u / .6 * .34) if u < .6 else (-.17 + ez((u - .6) / .4) * .34); lf = .07 * math.sin(math.pi * (u - .6) / .4) if u >= .6 else 0
        if not gait: x = lf = 0
        a, b = G(f, s * .11, .82 + bob), G(f + x, s * .11, .04 + lf); m = (a + b) / 2 + G.f * (.05 if f > 0 else -.05); rig.tube([a, m, b + G.u * .05], (.075, .045, .034), mixc(c, BLACK, .06), n=10); rig.tube([b + G.u * .03, b - G.u * .02 + G.f * .03], (.045, .055), (150, 114, 76), n=10, k=1)
    B = lambda f, l, u: G(f, l, u + bob); rig.loft([(B(f, 0, u), G.u * a, G.l * b) for f, u, a, b in ((-.52, .92, .05, .05), (-.42, .92, .17, .14), (-.10, .94, .20, .19), (.22, .92, .20, .18), (.44, .94, .13, .11))], c, n=22, k=3); rig.tube([B(-.06, 0, 1.04), B(-.03, 0, 1.26)], (.17, .06), mixc(c, (130, 90, 56), .25), n=14, bias=.02)
    nod = .03 * math.sin(2 * math.pi * q); h_ = B(.80, 0, 1.36 + nod); rig.tube([B(.40, 0, .92), B(.62, 0, .88), B(.72, 0, 1.12), h_], (.10, .085, .062, .055), c, n=12, bias=.02); rig.tube([h_ - G.f * .03, h_ + G.f * .10 - G.u * .01, h_ + G.f * .20 - G.u * .05], (.062, .058, .036), c, n=12, bias=.05)
    for l in (1, -1):
        if l * float(np.dot(G.l, rig.view)) > -.4: rig.begin(rig.depth(h_) + .12); rig.op_ell(h_ + G.f * .05 + G.l * l * .055 + G.u * .02, rig.h * .013, rig.h * .013, (30, 22, 20))
    rig.tube([B(-.52, 0, .96), B(-.60, 0, .70)], (.022, .014), mixc(c, BLACK, .2), n=8)
    if load:
        for l in (1, -1):
            o = B(-.04, l * .26, .92); rig.tube([o - G.f * .24, o + G.f * .24], (.10, .10), (150, 90, 58), n=12, k=1, bias=.10 * l * (1 if float(np.dot(G.l, rig.view)) > 0 else -1)); rig.begin(rig.depth(o) + .16)
            for i in range(9): a = (i - 4) * .018; e = o + G.f * .24 + G.u * a + V(0, .02, 0); rig.op_line([e, e + G.f * .13 + G.u * (.03 + a * .6)], (214, 184, 130), rig.lw * 1.8); rig.op_line([e + G.f * .10 + G.u * (.02 + a * .6), e + G.f * .14 + G.u * (.03 + a * .6)], (240, 234, 216), rig.lw * 4)
def mula17(rig, t, psi=60.0): import things3; things3.horse(rig, (0, 0, 0), psi, t, "stand", (150, 122, 96), (170, 140, 96), (120, 80, 50), .72); G = ground(psi); [rig.tube([G(-.18, l * .17, .62), G(.14, l * .17, .62)], (.11, .11), (190, 158, 104), n=12, k=1, bias=.12) for l in (1, -1)]
