# -*- coding: utf-8 -*-
"""v20 of EP020 «La espada hispana»: the whole family of swords, each with the shape and length of its time (xiphos, long Gallic sword that bends, sword of Latium, gladius hispaniensis, imperial gladius,
wooden training sword with button, dagger of a span), scabbards with metal frame, rings and baldric; helmets (Celtiberian bronze with purple crest, Phrygian, kausia); black sagum of the Celtiberians;
acts: straighten the bent sword with the foot, cut with a blade that bends, short thrust, look along the blade, clean it, forge with tongs, quench, stake the reins, hand over sword and cloak, refuse to give it up,
take a sword from the ground; props: anvil, hearth with bellows, quenching tub, buried iron, horse waiting at its stake, sword stand, biers. Imported by cast20 and dsl20."""
import math, random
import numpy as np
import act3, fig3, gym15, gym18, gym19, roma3 as R3
from act3 import V, unit, ground, ez, seg, L3, slab, OUT, lerp
from rig3 import mixc
from fig3 import WOOD, GOLD, RED, WHITE, BLACK, STEEL, STEEL_D, BRONZE, LEATHER
sh_ = gym18.sh_
IRON = (150, 154, 164); HOT = (255, 150, 60)
R3.SHIELDS.update(rh1=dict(kind="oval", w=.38, h=.70, c=(166, 52, 42), c2=(230, 214, 180), spine=True), rh2=dict(kind="oval", w=.38, h=.70, c=(196, 150, 84), c2=(120, 40, 36), spine=True), rh3=dict(kind="oval", w=.38, h=.70, c=(92, 60, 72), c2=GOLD, spine=True),
                  mk1=dict(kind="round", w=.40, h=.40, c=(196, 146, 66), c2=(150, 44, 40), lus=1), mk2=dict(kind="round", w=.40, h=.40, c=(120, 40, 60), c2=(224, 190, 110), lus=2), ct1=dict(kind="round", w=.36, h=.36, c=(74, 62, 66), c2=(206, 160, 84), lus=2), ct2=dict(kind="round", w=.36, h=.36, c=(150, 104, 62), c2=(100, 40, 92), lus=3),
                  ib1=dict(kind="flat", w=.33, h=.64, c=(226, 210, 176), c2=(120, 40, 92), spine=True, flat=True), cv1=dict(kind="round", w=.46, h=.46, c=(170, 60, 48), c2=(230, 206, 150)))

# ------------------------------------------------------------------ swords
NEWB = ("hispana", "xifos", "gala", "galad", "lacio", "imperial", "madera20", "punal20", "roja20"); R3.BLADES = R3.BLADES + NEWB; R3.DRAWN = ("gladius", "hispana", "xifos", "gala", "galad", "imperial")
SHAPE = {  # half widths along the blade: (share of the length, half width); length in man heights (1 = 1.70 m)
    "hispana": (.41, [(0, .0165), (.18, .0150), (.42, .0148), (.62, .0165), (.76, .0125), (.90, .0055), (1, 0)]),
    "xifos": (.285, [(0, .0130), (.25, .0120), (.50, .0165), (.66, .0200), (.82, .0140), (1, 0)]),
    "gala": (.47, [(0, .0165), (.5, .0165), (.88, .0150), (.97, .0100), (1, .003)]), "lacio": (.42, [(0, .0165), (.5, .0165), (.84, .0140), (.95, .0080), (1, 0)]),
    "imperial": (.275, [(0, .0185), (.5, .0180), (.78, .0185), (1, 0)]), "madera20": (.36, [(0, .0175), (.5, .0175), (.92, .0170), (1, .012)]), "roja20": (.40, [(0, .015), (.4, .015), (.72, .015), (1, 0)])}
def hoja(rig, at, d, kind, bend=0.0, col=None, bias=.006, k=1.0):
    """blade of kind K from the hand `at` towards d; bend in radians from the middle on"""
    L_, P = SHAPE[kind]; L_ *= k; d = unit(d); sd = unit(np.cross(d, rig.view)); c = at.copy(); C, N = [], []; u0 = 0.0; g = [(0, P[0][1])]
    U = sorted(set([round(i / 14, 4) for i in range(15)] + [u for u, _ in P])); a = 0.0
    for u in U:
        a = bend * max(0.0, u - .35) / .65 * 1.5; dd = d * math.cos(a) + sd * math.sin(a); nn = sd * math.cos(a) - d * math.sin(a); c = c + dd * (u - u0) * L_; u0 = u; w = float(np.interp(u, [q[0] for q in P], [q[1] for q in P])); C.append(c.copy()); N.append(nn * w * k)
    col = col or (STEEL if kind != "madera20" else (176, 128, 82)); A_ = [p + n for p, n in zip(C, N)]; B_ = [p - n for p, n in zip(C, N)]
    rig.plate(A_ + B_[::-1], col, w=.9, nrm=rig.view, bias=bias); rig.begin(rig.depth(at) + bias + .004); m = len(C); rig.op_line(C[1:int(m * .86)], sh_(col, .80 if kind != "madera20" else .74), rig.lw * .9); rig.op_poly([p + n * .82 for p, n in zip(C[1:-1], N[1:-1])] + [p + n * .30 for p, n in zip(C[1:-1], N[1:-1])][::-1], mixc(col, WHITE, .45 if kind != "madera20" else .18), None)
    if kind == "madera20":
        rig.op_line([C[int(m * .25)] + N[2] * .9, C[int(m * .25)] - N[2] * .9], (110, 72, 46), rig.lw * 2); [rig.op_line([C[i] + N[i], C[i + 1] - N[i]], (110, 72, 46), rig.lw * .9) for i in range(3, m - 2)]; rig.op_ell(C[-1], rig.h * .017, rig.h * .017, (206, 160, 100), OUT, rig.lw)
    if kind == "roja20": rig.begin(max(rig.depth(p) for p in C) + bias + .02); rig.op_poly([p + n for p, n in zip(C[m // 3:], N[m // 3:])] + [p - n for p, n in zip(C[m // 3:], N[m // 3:])][::-1], HOT, None); rig.op_poly([p + n * .6 for p, n in zip(C[m // 2:], N[m // 2:])] + [p - n * .6 for p, n in zip(C[m // 2:], N[m // 2:])][::-1], (255, 226, 130), None)
    return C
def puno(rig, at, d, kind):
    d = unit(d); sd = unit(np.cross(d, rig.view)); u = rig.h; q = rig.depth(at) + .012
    if kind == "hispana": rig.rod(at - sd * .026, at + sd * .026, .0085, IRON, bias=.008); rig.rod(at - d * .058, at, .0095, (120, 82, 54), bias=.007); rig.begin(q); [rig.op_line([at - d * y - sd * .010, at - d * y + sd * .010], (84, 56, 40), rig.lw) for y in (.018, .032, .046)]; [rig.op_ell(at - d * .066 + sd * s, u * .0085, u * .0085, IRON, OUT, rig.lw * .7) for s in (-.013, 0, .013)]
    elif kind == "xifos": rig.rod(at - sd * .036, at + sd * .036, .0080, BRONZE, bias=.008); rig.rod(at - d * .052, at, .0090, (226, 206, 170), bias=.007); rig.begin(q); rig.op_ell(at - d * .060, u * .016, u * .010, BRONZE, OUT, rig.lw * .8)
    elif kind in ("gala", "galad", "lacio"): rig.begin(q); rig.op_line([at - sd * .028 - d * .004, at + d * .012, at + sd * .028 - d * .004], OUT, u * .017); rig.op_line([at - sd * .028 - d * .004, at + d * .012, at + sd * .028 - d * .004], IRON, u * .010); rig.rod(at - d * .066, at, .0095, (110, 74, 50), bias=.007); rig.begin(q + .01); [rig.op_ell(at - d * .074 + sd * s, u * .011, u * .011, BRONZE, OUT, rig.lw * .8) for s in (-.016, .016)]
    elif kind == "imperial": rig.rod(at - sd * .024, at + sd * .024, .014, (206, 176, 130), bias=.008); rig.rod(at - d * .055, at, .0095, (232, 220, 194), bias=.007); rig.begin(q); rig.op_ell(at - d * .066, u * .017, u * .017, (206, 176, 130), OUT, rig.lw * .8)
    elif kind == "madera20": rig.rod(at - sd * .030, at + sd * .030, .010, (150, 104, 64), bias=.008); rig.rod(at - d * .060, at, .0095, (110, 72, 46), bias=.007)
    else: rig.rod(at - d * .05, at, .008, IRON, bias=.007)
_blade = R3.blade
def blade(rig, at, d, real, side=None):
    if real == "punal20":
        d = unit(d); sd = unit(np.cross(d, rig.view)); rig.plate([at + sd * .017, at + d * .05 + sd * .013, at + d * .10 + sd * .014, at + d * .15, at + d * .10 - sd * .014, at + d * .05 - sd * .013, at - sd * .017], STEEL, w=.9, nrm=rig.view, bias=.006); rig.rod(at - d * .05, at, .0075, IRON, bias=.007); rig.begin(rig.depth(at) + .014); [rig.op_ell(at - d * y, rig.h * .015, rig.h * .015, IRON, OUT, rig.lw * .8) for y in (.026, .056)]; return
    if real == "galad": hoja(rig, at, d, "gala", .95); puno(rig, at, d, "gala"); return
    if real in SHAPE: hoja(rig, at, d, real); puno(rig, at, d, real); return
    return _blade(rig, at, d, real, side)
R3.blade = blade

# ------------------------------------------------------------------ scabbards: leather between two metal gutters, cross straps, rings and baldric (Celtiberian way)
_scab = R3.scabbard
def scabbard(rig, sp, C, lw, drawn=False):
    k = sp.get("vaina")
    if k not in ("hispana", "xifos", "gala", "imperial"): return _scab(rig, sp, C, lw, drawn)
    s = 1 if k == "xifos" else -1; L_ = SHAPE[k][0] * .92; a, b = C(.015, s * .118 * sp["build"], .070), C(-.075 if k != "imperial" else -.03, s * .152 * sp["build"], .070 - L_); d = unit(b - a); sd = unit(np.cross(d, rig.view)); dz = rig.depth(a) + .02
    c = {"hispana": (112, 70, 48), "xifos": (176, 60, 46), "gala": (120, 128, 134), "imperial": (150, 44, 38)}[k]; w = .019 if k != "gala" else .018; pts = [a + sd * w, b - d * .05 + sd * w * .9, b, b - d * .05 - sd * w * .9, a - sd * w]; rig.plate(pts, c, w=1.0, nrm=rig.view, bias=.02); rig.begin(dz + .01); u = rig.h
    if k == "hispana":
        for x in (1, -1): rig.op_line([a + sd * w * x, b - d * .05 + sd * w * .9 * x, b], OUT, u * .013); rig.op_line([a + sd * w * x, b - d * .05 + sd * w * .9 * x, b], IRON, u * .0075)
        for y in (.05, .15, .26): p = a + d * y; rig.op_line([p - sd * w, p + sd * w], OUT, u * .014); rig.op_line([p - sd * w, p + sd * w], IRON, u * .009); [(rig.op_ell(p + sd * (w + .008) * x, u * .009, u * .009, None, OUT, rig.lw * 2.4), rig.op_ell(p + sd * (w + .008) * x, u * .009, u * .009, None, GOLD, rig.lw * 1.4)) for x in ((1, -1) if y < .2 else ())]
    else: rig.op_line([a - sd * w, a + sd * w], {"xifos": BRONZE, "gala": BRONZE, "imperial": GOLD}[k], u * .016); rig.op_line([b - d * .06 - sd * w * .8, b, b - d * .06 + sd * w * .8], {"xifos": BRONZE, "gala": BRONZE, "imperial": GOLD}[k], u * .010)
    if not drawn: puno(rig, a - d * .004, -(-d), k) if False else _hilt(rig, a, d, k)
def _hilt(rig, a, d, k): puno(rig, a, d, k)
R3.scabbard = scabbard

# ------------------------------------------------------------------ the smith's leather apron
_trunk, _skirts = R3.trunk, R3.skirts
def skirts(rig, sp, skirt, dS, lw, tor):
    _skirts(rig, sp, skirt, dS, lw, tor)
    if sp.get("delantal"): c = sp["delantal"]; q = skirt(.085, .225, .030, c, dS + .003, rf=.082, rl=.106, follow=.8, open_=(-84, 84)); [q.line([(a, 0), (a, .5), (a, 1)], mixc(c, BLACK, .35), lw) for a in (-50, -16, 24, 56)]
def trunk(rig, sp, T_, C, b, dT, lw, tor):
    out = _trunk(rig, sp, T_, C, b, dT, lw, tor); c = sp.get("delantal")
    g = sp.get("sago")
    if g:                     # the heavy sagum, thrown over both shoulders and pinned on the right one
        dk = mixc(g, WHITE, .16); T_.patch(-112, 112, .66, 1.0, g, out=1.10, n=16, line=lw * 1.2); T_.patch(10, 112, .30, .70, g, out=1.115, n=8, line=0); T_.line([(10, .68), (24, .52), (44, .38), (74, .30), (112, .28)], OUT, lw * 1.6, 1.125); [T_.line([(-22 + j * 9, .94), (6 + j * 16, .74), (30 + j * 20, .44 + .02 * j)], dk, lw * 1.1, 1.125) for j in range(4)]; (rig.op_ell(T_.p(-24, .90, 1.16)[0], rig.h * .017, rig.h * .017, rig.amb(GOLD), OUT, lw) if T_.face(-24, .9) > .05 else None)
    if c: T_.patch(-46, 46, .0, .70, c, out=1.05, n=8, line=lw * 1.2); [T_.line([(s * 40, .70), (s * 26, .84), (s * 18, .98)], OUT, lw * 4.4, 1.05) for s in (1, -1)]; [T_.line([(s * 40, .70), (s * 26, .84), (s * 18, .98)], mixc(c, BLACK, .2), lw * 3, 1.06) for s in (1, -1)]
    return out
R3.trunk, R3.skirts = trunk, skirts

# ------------------------------------------------------------------ helmets
_hat = R3.hat
def hat(rig, sp, hat_, F, u, ring, E, h, dep, facing, lw):
    k = hat_[0]; c = hat_[1] if len(hat_) > 1 and hat_[1] is not None else BRONZE; c2 = hat_[2] if len(hat_) > 2 else RED; _v = fig3._v; t = sp.get("_t", 0.0)
    L = lambda rs, col, **q: rig.loft(rs, col, own=False, n=24, **{"k": 3, "caps": (False, True), **q})
    if k == "ctb":          # Celtiberian: round bronze cap, cheek plates, standing brush of purple horsehair
        R3._arc(rig, E, .62, .52, 112, 248, (.50, .45), (.66, .54), c, dep + (.03 if facing < .1 else -.04)); rig.begin(dep + .004); R3._cheeks(rig, h, _v, c, lw); s_ = L([ring(.64, .53, .465, -.01), ring(.86, .52, .455, -.015), ring(1.04, .38, .34, -.02), ring(1.13, .12, .11, -.02)], c); s_.patch(0, 360, .02, .13, mixc(c, BLACK, .25), out=1.02, n=24); [s_.line([(a, .2), (a, .7)], mixc(c, BLACK, .3), lw * .8) for a in (-60, -20, 20, 60)]
        R3._crest(rig, E, F, u, c2, dep, False, .72, lw); return
    if k == "frig":         # Phrygian: the crown bends forward
        R3._arc(rig, E, .60, .50, 110, 250, (.50, .45), (.70, .56), c, dep + (.03 if facing < .1 else -.04)); rig.begin(dep + .004); R3._cheeks(rig, h, _v, c, lw, 54, 100, .0, .66); s_ = L([ring(.62, .53, .465, -.01), ring(.84, .53, .46, -.015), ring(1.08, .43, .38, -.02), ring(1.30, .26, .24, .06), ring(1.44, .15, .14, .18), ring(1.46, .06, .06, .28)], c); s_.patch(0, 360, .02, .12, mixc(c, BLACK, .25), out=1.02, n=24); return
    if k == "kaus":         # kausia: the flat felt cap of Macedonia
        rig.begin(dep + .004); L([ring(.72, .52, .46, -.01), ring(.84, .62, .56, -.01), ring(.96, .70, .64, -.015), ring(1.06, .60, .55, -.02), ring(1.10, .10, .09, -.02)], c); return
    return _hat(rig, sp, hat_, F, u, ring, E, h, dep, facing, lw)
R3.hat = hat

# ------------------------------------------------------------------ things in the hand
_thing = R3.thing
def _chispas(rig, p, t, n=14, s=1.0, seed=2):
    r = random.Random(seed); rig.begin(rig.depth(p) + .3)
    for i in range(n): a = r.uniform(.2, 2.9); v = (t * 2.2 + r.random()) % 1; e = p + V(math.cos(a) * .34 * v * s, math.sin(a) * .30 * v * s - .22 * v * v, 0); rig.op_ell(e, rig.h * .0055 * (1.2 - v), rig.h * .0055 * (1.2 - v), (255, 220 - int(90 * v), 90, int(255 * (1 - v))))
def _vapor(rig, p, t, n=8, a=150, s=1.0):
    rig.begin(rig.depth(p) + .4); [rig.op_ell(p + V(.07 * math.sin(i * 2.1 + t) * (1 + v), .06 + .5 * v * s, 0), rig.h * (.03 + .07 * v) * s, rig.h * (.026 + .055 * v) * s, (240, 242, 240, int(a * (1 - v)))) for i in range(n) for v in [(t * .7 + i / n) % 1]]
def thing(rig, fig, o, nm, d, q, k, t):
    C = o["C"]; at = o["hR"]; c2 = (o["hR"] + o["hL"]) / 2; u = rig.h
    if nm == "hoja20": d = unit(d); hoja(rig, at, d, q.get("kind", "gala"), q.get("bend", 0.0)); puno(rig, at, d, q.get("kind", "gala")); return True
    if nm == "llana20":        # the sword lies flat across both hands (with the cloak over the arm)
        l = unit(o["hL"] - o["hR"]); p = c2 + V(0, .030, 0) - l * .17
        if q.get("manto"): w = rig.depth(c2) + .02; rig.begin(w); P = [o["hL"] + V(-.10, .02, 0), o["hL"] + V(.11, .02, 0), o["hL"] + V(.13, -.24, 0), o["hL"] + V(.05, -.33, 0), o["hL"] + V(-.02, -.28, 0), o["hL"] + V(-.10, -.32, 0)]; rig.op_poly(P, rig.amb(q["manto"]), OUT, rig.lw * 1.3); [rig.op_line([o["hL"] + V(x, .0, 0), o["hL"] + V(x * 1.2, -.27, 0)], sh_(q["manto"], .7), rig.lw) for x in (-.05, 0, .05)]
        hoja(rig, p, l, q.get("kind", "hispana"), bias=.06); puno(rig, p, l, q.get("kind", "hispana")); return True
    if nm == "trapo20": rig.begin(rig.depth(o["hL"]) + .09); p = o["hL"]; rig.op_poly([p + V(-.035, .02, 0), p + V(.035, .025, 0), p + V(.045, -.05, 0), p + V(.01, -.03, 0), p + V(-.03, -.06, 0)], (226, 214, 190), OUT, rig.lw); return True
    if nm == "tenaza20": e = o["hL"] + unit(d) * .20; [rig.rod(o["hL"] - unit(d) * .06 + V(0, x, 0), e + V(0, -x * .4, 0), .0055, STEEL_D, bias=.03) for x in (-.010, .010)]; hoja(rig, e - unit(d) * .02, d, "roja20", k=.8, bias=.032); return True
    if nm == "estaca20":
        d = unit(d); rig.rod(at - d * .16, at + d * .05, .010, (150, 108, 66), bias=.02); rig.begin(rig.depth(at) + .05); rig.op_poly([at - d * .16 + V(-.012, 0, 0), at - d * .21, at - d * .16 + V(.012, 0, 0)], IRON, OUT, rig.lw)
        if q.get("rienda") is not None: a = V(*q["rienda"]); b = at + d * .04; rig.op_line([b, (a + b) / 2 - V(0, .10, 0), a], (74, 40, 30), rig.lw * 2.4)
        return True
    if nm == "lista20": rig.plate([o["hL"] + C.vec(.02, .11, -.05), o["hL"] + C.vec(.02, -.11, -.05), o["hL"] + C.vec(.08, -.11, .15), o["hL"] + C.vec(.08, .11, .15)], (206, 160, 100), bias=.05); rig.begin(rig.depth(o["hL"]) + .08); [rig.op_line([o["hL"] + C.vec(.03 + y * .3, .08, -.02 + y), o["hL"] + C.vec(.03 + y * .3, -.08, -.02 + y)], (110, 72, 46), rig.lw) for y in (0, .035, .07, .105)]; return True
    return _thing(rig, fig, o, nm, d, q, k, t)
R3.thing = thing


# ------------------------------------------------------------------ acts
def _k(wp): return "hispana"
def A_endereza(k, t, s, wp):  # sword bent: point on the ground, foot on the blade, he treads it straight
    per = k.get("per", 1.5); u = ((t + s * per * k.get("des", 1)) % per) / per; e = ez(seg(u, .15, .45)) * (1 - ez(seg(u, .70, 1))); b = k.get("bend", .9) * (1 - .75 * e)
    return dict(R=(.20, -.20, .37 + .02 * e), fistR=True, rd=(.2, .1, .8), L=(.10, .20, .52), lean=24 + 8 * e, hip=.445, fR=(-.08, -.08, 0), fL=(.17, .02, .10 * (1 - e) + .03), hp=22, brow="angry", mouth="grit" if e > .3 else "line", eyes="open", twist=6), [("hoja20", (.25, .45, -.62), dict(kind="gala", bend=b))]
def A_dobla(k, t, s, wp):     # high cut that ends against something hard: the blade is bent from then on
    a = k.get("at", .7); c = ez(seg(t, a - .55, a - .15)); e = ez(seg(t, a - .10, a + .04)); f = ez(seg(t, a, a + .10)); hi, lo, rest = (.02, -.20, .98), (.27, .02, .66), (.17, -.17, .70); r = ez(seg(t, a + .5, a + 1.0)); H_ = L3(L3(L3(rest, hi, c), lo, e), (.22, -.12, .72), r); d = L3(L3(L3((.6, .1, .8), (-.4, -.15, .9), c), (1, .35, .05), e), (.5, .2, .9), r)
    return dict(R=H_, fistR=True, rd=(.6, .1, .5), L=(.12, .18, .62), lean=-3 * c + 14 * e - 8 * r, twist=-18 * c + 40 * e - 14 * r, hip=.465, fR=(-.12, -.07, 0), fL=(.12, .06, 0), brow="angry" if t < a + .3 else "raised", eyes="open" if t < a + .3 else "wide", mouth="shout" if t < a + .3 else "o"), [("hoja20", d, dict(kind="gala", bend=.95 * f))]
def A_estoca(k, t, s, wp):    # the short thrust, straight at you
    per = k.get("per", 1.2); at = k.get("at"); u = ((t + k.get("off", s * per)) % per) / per if at is None else min(.99, max(0, (t - at + .25) / per)); c = ez(seg(u, 0, .16)); e = ez(seg(u, .18, .32)) * (1 - ez(seg(u, .50, .85))); return dict(R=L3((.10 - .06 * c, -.17, .58), (.34, -.04, .66), e), fistR=True, rd=(1, .1, .1), L=(.16, .15, .64), fistL=True, lean=4 + 12 * e, twist=-16 * c * (1 - e) + 20 * e, hip=.452 - .02 * e, fR=(-.15, -.08, 0, -20), fL=(.12 + .10 * e, .07, 0), brow="angry", mouth="shout" if e > .3 else "grim"), [(wp or "xiphos", (1, .06, .16), {})]
def A_examina(k, t, s, wp):   # holds the sword before his eyes and looks along it
    u = math.sin(t * 1.2 + s * 5); return dict(R=(.20, -.10, .70 + .01 * u), fistR=True, rd=(.7, .2, .4), L=(.18, .12, .84 + .01 * u), ld=(.4, -.5, .6), hip=.476, hp=4, hr=-4, eyes="open", brow="raised", mouth="line", gaze=(.2 * u, .1), roll=u), [(wp or "xiphos", (.12, .40 + .04 * u, .9), {})]
def A_limpia(k, t, s, wp):    # rubs the blade with a rag, up and down
    u = .5 + .5 * math.sin(t * 5 + s * 6); return dict(R=(.16, -.16, .56), fistR=True, rd=(.8, .2, .2), L=(.19, .02 + .10 * u, .60 + .11 * u), ld=(.5, -.6, .2), hip=.474, lean=6, hp=18, eyes="half", brow="focused", mouth="line"), [(wp or "xiphos", (.12, .80, .75), {}), ("trapo20", None, {})]
def A_forja(k, t, s, wp):     # tongs in the left with the glowing iron, hammer in the right
    per = k.get("per", .9); u = (t / per + s * k.get("des", 0)) % 1; e = ez(seg(u, 0, .45)) * (1 - ez(seg(u, .50, .60))); return dict(R=L3((.27, -.03, .60), (.06, -.22, .98), e), fistR=True, rd=(.8, .1, .3), L=(.18, .17, .52), fistL=True, ld=(.9, -.2, 0), lean=13 - 12 * e, twist=-14 * e, hip=.462, fR=(-.08, -.09, 0), fL=(.10, .08, 0), hp=14, brow="focused", mouth="grit"), [("hammer", L3((.35, .30, .10), (-.4, .1, 1), e), {}), ("tenaza20", (.30, -.80, -.06), {})]
def A_templa(k, t, s, wp):    # red iron goes down into the water at `at`
    a = k.get("at", .8); e = ez(seg(t, a - .4, a)); return dict(R=L3((.16, -.12, .80), (.24, -.08, .58), e), L=L3((.16, .02, .74), (.23, .03, .60), e), fist=True, rd=(.6, .4, .1), ld=(.6, -.4, .1), lean=16 * e, hp=14, hip=.470 - .01 * e, fR=(-.08, -.09, 0), fL=(.08, .09, 0), brow="focused", mouth="line", eyes="squint" if e > .7 else "open"), [("hoja20", (.12, .06, -1), dict(kind="roja20"))]
def A_estaca(k, t, s, wp):    # crouches and drives the little stake of the reins into the ground
    a = k.get("at", .7); u = .5 + .5 * math.cos((t - a) * 9) if t < a + 1.0 else 0; f = ez(seg(t, a, a + 1)); return dict(hip=.300, fR=(-.20, -.07, .03, 0, 60), fL=(.13, .08, 0), knee=.12, R=(.25, -.05, .30 - .06 * f + .05 * u), fistR=True, rd=(.6, .2, .6), L=(.12, .14, .40), lean=24, hp=16, brow="focused", mouth="line", eyes="open"), [("estaca20", (0, 0, 1), dict(rienda=k.get("rienda")))]
def A_rinde(k, t, s, wp):     # gives up his sword (and cloak) on both hands
    a = k.get("at", .4); e = ez(seg(t, a, a + .7)); return dict(R=L3((.12, -.15, .58), (.27, -.12, .64), e), L=L3((.12, .15, .58), (.27, .12, .64), e), rd=(1, .1, .1), ld=(1, -.1, .1), lean=4 + 8 * e, hp=18, eyes="half", brow="sad", mouth="line", hip=.470), [("llana20", (0, 1, 0), dict(kind=k.get("kind", "hispana"), manto=k.get("manto")))]
def A_guarda20(k, t, s, wp):  # will not give it: hugs the sword to his breast, shakes his head
    u = math.sin(t * 5 + s * 4) * (.5 + .5 * math.sin(t * .9 + s)); return dict(R=(.13, .05, .60), L=(.14, -.05, .74), fist=True, rd=(.3, .9, .2), ld=(.3, -.9, .2), hy=12 * u, hp=2, brow="angry", mouth="grim", hip=.470, lean=-3, fR=(-.08, -.09, 0), fL=(.08, .09, 0)), [(wp or "xiphos", (-.02, .05, 1), {})]
def A_recoge20(k, t, s, wp):  # stoops for a sword on the ground at `at`, rises and looks at it
    a = k.get("at", .7); d = ez(seg(t, a - .5, a)); r = ez(seg(t, a + .15, a + .8)); q = d * (1 - r); return dict(R=L3(L3((.10, -.15, .56), (.30, -.10, .10), d), (.21, -.17, .70), r), fistR=t > a - .05, rd=(.7, .1, .2), L=L3((.10, .16, .54), (.23, -.02, .60), r), lean=54 * q, hip=.476 - .13 * q, knee=.3, fR=(-.10, -.08, 0), fL=(.12, .08, 0), hp=10 * q, brow="raised" if r > .5 else "focused", eyes="wide" if r > .6 else "open", mouth="o" if .6 < r < .98 else "line"), ([("hoja20", L3((.2, .9, .05), (.1, -.2, .95), r), dict(kind=k.get("kind", "hispana")))] if t > a - .05 else [])
def A_apunta20(k, t, s, wp):  # writes names on a tablet, looks up now and then
    u = math.sin(t * 8 + s); n = .5 + .5 * math.sin(t * .9 + s * 5); return dict(R=(.21, -.02 + .015 * u, .70 + .02 * math.sin(t * 3)), fistR=True, rd=(.7, .6, .2), L=(.17, .12, .58), ld=(.8, -.4, .2), hp=18 * n, hip=.476, brow="focused", mouth="line", eyes="half" if n > .5 else "open"), [("lista20", None, {}), ("quill", (-.2, -.3, .8), {})]
def A_fuelle20(k, t, s, wp):  # works the bellows
    u = .5 + .5 * math.sin(t * 3.2 + s * 5); return dict(R=(.24, -.10, .46 + .20 * u), L=(.24, .08, .46 + .20 * u), fist=True, rd=(.9, .2, 0), ld=(.9, -.2, 0), lean=22 - 14 * u, hip=.455, fR=(-.12, -.08, 0), fL=(.10, .08, 0), hp=10, brow="focused", mouth="grit"), []
NEW = {n[2:]: f for n, f in list(globals().items()) if n.startswith("A_")}
gym15.ACTS.update(NEW); act3.ACT.update(NEW)


# ------------------------------------------------------------------ props (fn(rig, t))
def yunque20(rig, t, hierro=True, golpe=True):
    """anvil on its block, glowing blade, sparks at every blow"""
    rig.loft([(V(0, y, 0), V(r, 0, 0), V(0, 0, r)) for y, r in ((0, .17), (.18, .15), (.34, .16))], (134, 92, 60), n=20, k=2, depth=.1); slab(rig, V(0, .34, 0), .34, .05, .16, (92, 94, 104), bias=.04); slab(rig, V(0, .39, 0), .44, .09, .18, (112, 116, 128), bias=.06)
    if hierro: hoja(rig, V(-.20, .505, .10), V(1, .02, 0), "roja20", k=1.05, bias=.3)
    if golpe: _chispas(rig, V(.04, .53, .12), t, 18)
def fragua20(rig, t, w=.95):
    """stone hearth: glowing charcoal, flames, leather bellows at its side"""
    slab(rig, V(0, 0, 0), w, .42, .50, (150, 136, 118)); rig.begin(.5); r = random.Random(5); [rig.op_line([V(-w / 2, y, .25), V(w / 2, y, .25)], (104, 92, 80), rig.lw * 1.2) for y in (.14, .28)]; [rig.op_line([V(-w / 2 + (i + .5 * (j % 2)) * w / 5, .14 * j, .25), V(-w / 2 + (i + .5 * (j % 2)) * w / 5, .14 * j + .14, .25)], (104, 92, 80), rig.lw * 1.2) for j in range(3) for i in range(1, 5)]
    rig.begin(.6); g = .5 + .5 * math.sin(t * 3.2); [rig.op_ell(V(r.uniform(-.30, .30) * w, .44 + r.uniform(0, .05), .1), rig.h * .032, rig.h * .022, mixc((120, 40, 30), (255, 150, 60), min(1, r.random() * .7 + .5 * g)), OUT, rig.lw * .6) for _ in range(40)]
    for i in range(9): x = -.26 * w + i * .065 * w; f = (.13 + .09 * math.sin(i * 1.9 + 1)) * (.8 + .5 * g + .2 * math.sin(t * 11 + i * 2.3)); [rig.op_poly([V(x - .034 * q, .46, .12), V(x - .02 * q + .02 * math.sin(t * 8 + i), .46 + f * q * .6, .12), V(x + .012 * math.sin(t * 9 + i * 1.7), .46 + f * q, .12), V(x + .026 * q, .46 + f * q * .5, .12), V(x + .034 * q, .46, .12)], c, None) for q, c in ((1, (240, 120, 40, 235)), (.6, (255, 220, 120, 245)))]
    b = .10 + .05 * (.5 + .5 * math.sin(t * 3.2)); x0 = w / 2 + .06; rig.begin(.7); rig.op_poly([V(x0 - .10, .40, .2), V(x0 + .10, .40 + b, .2), V(x0 + .40, .42 + b * 1.4, .2), V(x0 + .40, .38 - b * .4, .2), V(x0 + .10, .36 - b * .3, .2)], (134, 84, 54), OUT, rig.lw * 1.4); [rig.op_line([V(x0 + .10 + j * .07, .37 - b * .3, .2), V(x0 + .10 + j * .07, .41 + b * (1 + j * .1), .2)], (92, 56, 38), rig.lw) for j in range(4)]; rig.op_line([V(x0 + .40, .42 + b * 1.4, .2), V(x0 + .52, .43 + b * 1.6, .2)], (150, 108, 66), rig.h * .018)
def pila20(rig, t, vapor=True):
    """wooden tub with cold water, steam"""
    rig.loft([(V(0, y, 0), V(r, 0, 0), V(0, 0, r)) for y, r in ((0, .20), (.18, .23), (.36, .25))], (150, 108, 68), n=22, k=2, depth=.1); rig.begin(.4); [rig.op_line([V(-.24, y, .24), V(.24, y, .24)], (96, 98, 106), rig.lw * 2.4) for y in (.08, .28)]; rig.op_ell(V(0, .365, 0), rig.h * .24, rig.h * .075, (120, 172, 190), OUT, rig.lw * 1.2); [rig.op_ell(V(0, .365, 0), rig.h * .24 * q, rig.h * .075 * q, None, (216, 236, 240, int(200 * (1 - q))), rig.lw) for i in range(2) for q in [(t * .6 + i / 2) % 1]]
    if vapor: _vapor(rig, V(0, .36, .1), t)
def hierro20(rig, t, u=0.0):
    """plates of iron in the ground, seen in section; u = time under the earth: rust eats the weak part, the core stays"""
    rig.begin(-1); P = [V(-.95, 0, 0), V(.95, 0, 0), V(.90, -.42, 0), V(-.90, -.42, 0)]; rig.op_poly([p + V(0, .46, 0) for p in P], (140, 104, 70), OUT, rig.lw * 1.6); r = random.Random(4); [rig.op_ell(V(r.uniform(-.85, .85), r.uniform(.08, .40), .01), rig.h * r.uniform(.008, .024), rig.h * r.uniform(.006, .016), sh_((160, 126, 92), r.uniform(.7, 1.15)), None) for _ in range(44)]; rig.op_line([V(-.95, .46, .01), V(.95, .46, .01)], (112, 128, 66), rig.h * .022)
    for i, x in enumerate((-.52, 0, .52)):
        w = .20 - .05 * u; q = mixc((156, 160, 170), (172, 92, 50), min(1, u * 1.4)); E = [V(x + a * w * (1 + .10 * u * math.sin(j * 2.7 + i)), .24 + b * .055 * (1 + .25 * u * math.sin(j * 3.1 + i * 2)), .05) for j, (a, b) in enumerate([(-1, -1), (-.6, -1), (-.2, -1), (.2, -1), (.6, -1), (1, -1), (1, 1), (.6, 1), (.2, 1), (-.2, 1), (-.6, 1), (-1, 1)])]; rig.op_poly(E, q, OUT, rig.lw * 1.4)
        if u > .3: rig.op_poly([V(x - .12, .22, .06), V(x + .12, .22, .06), V(x + .13, .255, .06), V(x - .12, .262, .06)], mixc(q, (196, 202, 214), min(1, (u - .3) * 1.6)), OUT, rig.lw)
        [rig.op_ell(V(x + r.uniform(-.2, .2), .24 + r.uniform(-.08, .08), .07), rig.h * .010, rig.h * .007, (190, 100, 46), None) for _ in range(int(14 * u))]
def caballo20(rig, t, psi=62, coat="bay", cloth=(70, 60, 66), estaca=True, s=0.0):
    """a horse without rider waits, its reins end in a small stake driven into the ground"""
    import things3; ho = things3.horse(rig, (0, 0, 0), psi, t, "stand", coat, cloth, (112, 40, 96), .90, 0.0, None, s); g = ground(psi)
    if estaca:
        p = g(.74, .10, 0); rig.begin(6); [rig.op_line([b, (b + p) / 2 - V(0, .10, 0), p + V(0, .10, 0)], (74, 40, 30), rig.lw * 2.0) for b in ho["bits"]]; rig.op_line([p, p + V(0, .13, 0)], OUT, rig.h * .030); rig.op_line([p, p + V(0, .13, 0)], (170, 124, 78), rig.h * .020); rig.op_ell(p + V(0, .135, 0), rig.h * .014, rig.h * .014, None, IRON, rig.lw * 2.4); rig.op_ell(p, rig.h * .035, rig.h * .010, (110, 88, 60, 160), None)
def andas20(rig, t, c=(150, 40, 60)):
    """a bier with a body under a cloak; only feet and the helmet are seen"""
    for z in (-.12, .12): rig.rod(V(-.78, .20, z), V(.78, .20, z), .016, (150, 108, 68), parts=2)
    [rig.rod(V(x, 0, z), V(x, .22, z), .014, (130, 92, 58)) for x in (-.62, .62) for z in (-.12, .12)]; slab(rig, V(0, .20, 0), 1.30, .03, .30, (170, 126, 80), bias=.02); rig.begin(.5); P = [V(-.50, .24, .12), V(-.46, .36, .1), V(-.28, .40, .1), V(-.05, .40, .1), V(.2, .36, .1), V(.42, .34, .1), V(.56, .38, .1), V(.62, .34, .12), V(.62, .12, .17), V(.30, .10, .17), V(-.10, .13, .17), V(-.46, .11, .17)]; rig.op_poly(P, rig.amb(c), OUT, rig.lw * 1.5); [rig.op_line([V(x, .37, .13), V(x + .04, .13, .18)], sh_(c, .7), rig.lw * 1.1) for x in (-.3, -.1, .1, .3, .48)]; rig.op_line([V(-.46, .125, .18), V(-.1, .145, .18), V(.3, .115, .18), V(.62, .135, .18)], GOLD, rig.lw * 2.2)
    rig.op_ell(V(-.60, .33, .1), rig.h * .085, rig.h * .075, BRONZE, OUT, rig.lw * 1.3); rig.op_poly([V(-.68, .30, .11), V(-.74, .24, .11), V(-.62, .25, .11)], BRONZE, OUT, rig.lw)
def armero20(rig, t, kinds=("hispana", "hispana", "hispana", "hispana", "hispana", "hispana"), w=1.5):
    """a rack of swords, points down"""
    [slab(rig, V(x, 0, 0), .07, .62, .10, (134, 92, 58), bias=.0) for x in (-w / 2, w / 2)]; slab(rig, V(0, .52, 0), w, .06, .12, (160, 114, 72), bias=.03); n = len(kinds)
    for i, kd in enumerate(kinds): p = V(-w / 2 + w * (i + .5) / n, .585, .10); hoja(rig, p, V(0, -1, 0), kd, bias=.25); puno(rig, p, V(0, -1, 0), kd)
def monton20(rig, t, kinds=("hispana", "gala", "falcata", "hispana", "punal20", "hispana", "gala", "hispana")):
    """arms thrown on a heap"""
    r = random.Random(7)
    for i, kd in enumerate(kinds): a = r.uniform(-.35, .35) + (0 if i % 2 else math.pi); p = V(r.uniform(-.30, .30), .05 + i * .028, .02 * i); R3.blade(rig, p, V(math.cos(a), math.sin(a) * .35, 0), kd, V(0, 1, 0))
def espadas_suelo(rig, t, kind="hispana", a=.25): R3.blade(rig, V(-.2, .03, 0), V(1, a * .2, .3), kind, V(0, 1, 0))
def jaula20(rig, t): pass
# --- EP020 second pass: sword beside the face, never across it; shown things are swords; no icon in the ground
_halla, _muestra = act3.ACT["halla"], act3.ACT["muestra"]
def A_examina(k, t, s, wp):
    u = math.sin(t * 1.2 + s * 5); return dict(R=(.21, -.17, .70 + .01 * u), fistR=True, rd=(.7, .1, .5), L=(.23, -.02, .60 + .01 * u), ld=(.5, -.8, .3), hip=.476, hp=2, hr=-3, hy=-9 + 3 * u, eyes="open", brow="raised", mouth="line", gaze=(-.5, .1), roll=u), [(wp or "xiphos", (.10, -.20 + .06 * u, .95), {})]
def A_halla(k, t, s, wp):
    P, W = _halla(k, t, s, wp); P["fist"] = bool(wp); return P, ([(wp, (.1, .95, .2), {})] if wp else [])
def A_muestra(k, t, s, wp):
    P, W = _muestra(k, t, s, wp)
    if k.get("item"): return P, [(k["item"], (.2, .9, .3), {})]
    P.update(R=(.22, -.15, .66), rd=(.7, .1, .4), L=(.24, .15, .70 + .01 * math.sin(t * 2)), ld=(.4, -.3, .8)); return P, [("hoja20", (.10, .85, .30), dict(kind=wp or "hispana"))]
for n_, f_ in (("examina", A_examina), ("halla", A_halla), ("muestra", A_muestra)): act3.ACT[n_] = f_
def A_alza20(k, t, s, wp):   # the sword goes up over the head
    e = ez(seg(t, .15, .6)); u = math.sin(t * 2.2 + s * 5); return dict(R=L3((.14, -.18, .60), (.06, -.19, 1.02 + .01 * u), e), fistR=True, rd=L3((.7, .1, .3), (.1, -.1, 1), e), L=(.05, .24, .50), hip=.478, brow="angry", mouth="shout" if (t * .7) % 1 > .3 else "grit"), [("hoja20", L3((.6, .5, .4), (.02, -.12 + .05 * u, 1), e), dict(kind=k.get("kind", "hispana")))]
act3.ACT["alza20"] = A_alza20
def A_deja20(k, t, s, wp):   # looks at the old sword, stoops, lays it on the ground at `at`, rises empty-handed
    a = k.get("at", 1.6); d = ez(seg(t, a - .7, a)); r = ez(seg(t, a + .15, a + .9)); q = d * (1 - r); return dict(R=L3(L3((.21, -.17, .70), (.30, -.10, .10), d), (.08, -.17, .50), r), fistR=t < a, rd=(.7, .1, .2), L=L3((.23, -.02, .60), (.10, .16, .50), d), lean=54 * q, hip=.476 - .13 * q, knee=.3, fR=(-.10, -.08, 0), fL=(.12, .08, 0), hp=10 * q, brow="sad", eyes="open", mouth="line"), ([("hoja20", L3((.10, -.20, .95), (.2, .9, .05), d), dict(kind=k.get("kind", "xifos")))] if t < a else [])
act3.ACT["deja20"] = A_deja20
