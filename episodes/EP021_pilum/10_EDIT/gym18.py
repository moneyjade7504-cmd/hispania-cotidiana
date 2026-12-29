# -*- coding: utf-8 -*-
"""v18 of EP018 «Viriato»: linen cuirass, three-crested and sinew helmets, the small round shield on its straps, falcata, crook, javelins in the left hand, olive branch,
dagger at the throat, purse, dance, song, the statue; jackets, glasses, side caps of the XX century; pyre, hut, ditch, statue, camera. Imported by dsl18."""
import math, random
import numpy as np
import act3, gym15, gym17, rig3, fig3, roma3 as R3
from act3 import V, unit, ground, ez, seg, L3, clamp, keyed, slab, OUT, lerp
from rig3 import Rig, mixc, Frame
from fig3 import WOOD, GOLD, RED, WHITE, BLACK, STEEL, STEEL_D, BRONZE, LEATHER

R3.SHIELDS.update(
    lus1=dict(kind="round", w=.36, h=.36, c=(150, 96, 58), c2=(226, 196, 140), lus=1), lus2=dict(kind="round", w=.36, h=.36, c=(104, 66, 50), c2=(206, 150, 76), lus=2),
    lus3=dict(kind="round", w=.36, h=.36, c=(166, 60, 46), c2=(236, 214, 168), lus=3), lus4=dict(kind="round", w=.36, h=.36, c=(196, 160, 104), c2=(96, 60, 44), lus=1),
    viri=dict(kind="round", w=.38, h=.38, c=(60, 78, 84), c2=(226, 182, 92), lus=3))
_scutum = R3.scutum
def scutum(rig, c, n, up, name, scale=1.0):
    _scutum(rig, c, n, up, name, scale); q = R3.SHIELDS[name]; m = q.get("lus")
    if not m: return
    n = unit(n); f = float(np.dot(n, rig.view))
    if f < .06: return
    up = unit(up - n * float(np.dot(up, n))); s = np.cross(up, n); r = q["w"] / 2 * scale; o = n * .006; P = lambda a, k: c + o + (s * math.cos(a) + up * math.sin(a)) * r * k; rig.begin(rig.depth(c) + .05 * f + .012); c2 = rig.amb(q["c2"]); w = rig.lw
    if m == 1: [rig.op_ell(P(a, .78), rig.h * r * .075, rig.h * r * .075, c2, OUT, w * .6) for a in np.linspace(0, 6.283, 13)[:-1]]; [rig.op_line([P(a, .30), P(a, .60)], c2, w * 2.4) for a in np.linspace(0, 6.283, 9)[:-1]]
    if m == 2: [rig.op_poly([P(a - .24, .32), P(a, .60), P(a + .24, .32)], c2, OUT, w * .6) for a in np.linspace(0, 6.283, 7)[:-1]]; [rig.op_ell(P(a, .80), rig.h * r * .06, rig.h * r * .06, c2) for a in np.linspace(0, 6.283, 19)[:-1]]
    if m == 3:
        for j in range(3): a0 = j * 2.094; rig.op_line([P(a0 + 1.9 * u, .22 + .36 * u) for u in np.linspace(0, 1, 9)], c2, w * 3.4)
        [rig.op_ell(P(a, .80), rig.h * r * .06, rig.h * r * .06, c2) for a in np.linspace(0, 6.283, 13)[:-1]]
R3.scutum = scutum


# ------------------------------------------------------------------ helmets, hair, glasses
_hat = R3.hat
def hat(rig, sp, hat_, F, u, ring, E, h, dep, facing, lw):
    k = hat_[0]; c = hat_[1] if len(hat_) > 1 and hat_[1] is not None else BRONZE; c2 = hat_[2] if len(hat_) > 2 else None; _v = fig3._v; t = sp.get("_t", 0.0)
    L = lambda rs, col, **q: rig.loft(rs, col, own=False, n=24, **{"k": 3, "caps": (False, True), **q})
    if k in ("tres", "nervio"):      # Strabo III 3, 6: few wear a helmet with three crests, the others one of sinew
        rig.begin(dep + .004); R3._cheeks(rig, h, _v, c, lw); s_ = L([ring(.62, .54, .475, -.01), ring(.84, .52, .455, -.015), ring(1.02, .37, .33, -.02), ring(1.12, .10, .09, -.02)], c)
        if k == "nervio": [s_.line([(a + (10 if j % 2 else -10) * 1.0, v) for j, v in enumerate(np.linspace(.05, .92, 6))], mixc(c, BLACK, .38), lw * 1.1, 1.01) for a in range(-180, 180, 24)]; s_.patch(0, 360, .0, .14, mixc(c, BLACK, .3), out=1.03, n=24)
        else:
            s_.patch(0, 360, .0, .14, GOLD, out=1.03, n=24); cc = c2 or RED
            for i, a in ((1, .30), (-1, .30), (0, 0)): b = E(-.04, i * .24, 1.02 if i else 1.12); fig3._plume(rig, b, unit(F.u + F.l * i * .45), unit(-F.f + F.l * i * .3), cc, dep + (.02 if facing < .3 else -.004) + (.004 if i == 0 else 0), t + i, .82, 2)
    elif k == "gorrillo":     # side cap of the 1930s with its tassel
        rig.begin(dep + .004); L([ring(.66, .52, .44, 0, .02), ring(.86, .52, .40, 0), ring(1.10, .44, .16, 0), ring(1.16, .38, .04, 0)], c); L([ring(.66, .535, .455, 0, .02), ring(.82, .535, .43, 0)], mixc(c, BLACK, .18), k=2, caps=(False, False))
        if c2: p = E(.50, 0, 1.12); q = E(.58, .05 + .03 * math.sin(t * 3), .84); rig.begin(dep + .03); rig.op_line([p, q], c2, lw * 1.6); rig.op_ell(q, rig.h * u * .05, rig.h * u * .07, c2, OUT, lw * .5)
    elif k == "quico":        # soft field cap with a visor and neck flap (Angola)
        rig.begin(dep + .004); h.patch(100, 260, _v(.10), _v(.70), c, out=1.14, n=12, line=lw * .7); L([ring(.66, .52, .455, -.01), ring(.90, .50, .44, -.02), ring(1.04, .42, .38, -.02), ring(1.06, .10, .10, -.02)], c); fig3._brim(rig, lambda q: E(math.cos(q) * .50, math.sin(q) * .44, .70), lambda q: E(math.cos(q) * (.52 + .34 * max(0, math.cos(q)) ** 1.5), math.sin(q) * .47, .66), mixc(c, BLACK, .12), dep)
    elif k == "casco36":        # colonial/modern steel helmet
        rig.begin(dep + .004); L([ring(.60, .60, .53, -.01, .02), ring(.70, .55, .48, -.015), ring(.92, .47, .42, -.02), ring(1.10, .18, .17, -.02)], c)
    elif k == "sombrero":     # 1930s felt hat; third item True = round glasses
        rig.begin(dep + .004); s_ = L([ring(.70, .50, .44, 0), ring(.95, .46, .40, -.01), ring(1.12, .38, .26, -.02), ring(1.10, .10, .06, -.02)], c); s_.patch(0, 360, .02, .22, mixc(c, BLACK, .5), out=1.02, n=24); fig3._brim(rig, lambda q: E(math.cos(q) * .50, math.sin(q) * .44, .72), lambda q: E(math.cos(q) * .80, math.sin(q) * .72, .70 - .05 * math.cos(q) ** 2 + .05 * abs(math.sin(q))), c, dep)
    elif k == "laurel":
        rig.begin(dep + .03)
        for i, a in enumerate(range(-165, 166, 15)): p = h.p(a, _v(.80), 1.16)[0]; q = unit(F.f * -math.sin(math.radians(a)) + F.l * math.cos(math.radians(a))) * (1 if a < 0 else -1); (rig.op_poly([p - q * u * .05, p + F.u * u * .10 + q * u * .05, p + q * u * .16, p - F.u * u * .05 + q * u * .05], (112, 140, 74) if i % 2 else (90, 118, 62), OUT, lw * .6) if float(np.dot(h.p(a, _v(.8))[1], rig.view)) > -.1 else None)
    elif k in ("gafas", "nada"): pass
    elif k == "manto":        # shawl drawn over the hair (Lusitanian women)
        rig.begin(dep - .03 if facing > -.2 else dep + .05); L([ring(.95, .50, .46, -.10), ring(.4, .54, .56, -.14), ring(-.15, .46, .66, -.14)], c, caps=(False, False)); rig.begin(dep + .004); h.patch(78, 282, _v(.05), _v(.70), c, out=1.13, n=14, line=lw * .7); L([ring(.72, .54, .48, -.04, .12), ring(.92, .46, .42, -.06, .04), ring(1.06, .16, .15, -.08)], c)
    else: _hat(rig, sp, hat_, F, u, ring, E, h, dep, facing, lw)
    if (k == "gafas" or (len(hat_) > 3 and hat_[3] == "gafas")) and facing > -.05:
        rig.begin(dep + .06); Q = {}
        for s in (1, -1):
            c0 = h.p(26 * s, _v(.49), 1.10)[0]; Q[s] = c0; w_ = (F.l * s * .9 - F.f * .35); w_ = unit(w_)
            if float(np.dot(h.p(26 * s, _v(.49))[1], rig.view)) > .05: ln = [c0 + (w_ * math.cos(a) + F.u * math.sin(a)) * u * .125 for a in np.linspace(0, 6.283, 17)]; rig.op_line(ln, (40, 34, 34), lw * 1.6)
        rig.op_line([Q[1] - F.l * u * .10, Q[-1] + F.l * u * .10], (40, 34, 34), lw * 1.4)
    if sp.get("tuerto") and facing > -.1:       # Camões lost his right eye
        rig.begin(dep + .055); h.patch(-42, -12, _v(.38), _v(.60), sp["skin"], out=1.035, n=4); rig.op_line([h.p(a, _v(v), 1.045)[0] for a, v in ((-38, .49), (-27, .455), (-16, .48))], (70, 34, 28), lw * 1.6)
R3.hat = hat

# ------------------------------------------------------------------ linen cuirass, fleece, jacket and tie
_trunk, _skirts = R3.trunk, R3.skirts
def skirts(rig, sp, skirt, dS, lw, tor):
    _skirts(rig, sp, skirt, dS, lw, tor)
    if sp.get("lino"):
        c = sp["lino"]; q = skirt(.075, .105, .026, c, dS + .0015, rf=.080, rl=.104, follow=.7); [q.line([(a, 0), (a, .55), (a, 1)], mixc(c, BLACK, .50), lw * 1.3) for a in range(-180, 180, 18)]; q.patch(0, 360, .86, 1.0, sp.get("lino2", (170, 60, 48)), out=1.02, n=26)
def trunk(rig, sp, T_, C, b, dT, lw, tor):
    out = _trunk(rig, sp, T_, C, b, dT, lw, tor); c = sp.get("lino")
    if c:
        c2 = sp.get("lino2", (170, 60, 48)); q = rig.loft([(C(cf, 0, u), C.f * rf * b, C.l * rl * b) for u, cf, rf, rl in [(.045, 0, .080, .104), (.095, 0, .073, .093), (.185, .008, .089, .112), (.255, .005, .082, .117), (.302, -.003, .056, .090)]], c, depth=dT + .004, n=26, k=3, caps=(False, False)); dk = mixc(c, BLACK, .34)
        [q.line([(a, v) for a in range(-180, 181, 12)], dk, lw * .8) for v in (.22, .36, .50, .64)]; q.patch(0, 360, .02, .12, c2, out=1.02, n=26); [q.line([(a, v) for v in (.12, .4, .64)], dk, lw * .6) for a in range(-160, 181, 20)]
        for s in (1, -1): q.patch(s * 12, s * 50, .60, .98, c, out=1.06, n=4, line=lw); q.line([(s * 14, .62), (s * 48, .62)], c2, lw * 2.6, 1.08); (rig.op_ell(q.p(s * 30, .57, 1.06)[0], lw * 1.8, lw * 1.8, rig.amb(GOLD), OUT, lw * .5) if q.face(s * 30, .57) > .1 else None)
    if sp.get("piel"):        # shepherd's fleece over one shoulder
        p = sp["piel"]; q = rig.loft([(C(cf, 0, u), C.f * rf * b, C.l * rl * b) for u, cf, rf, rl in [(.10, 0, .078, .098), (.185, .008, .096, .120), (.255, .005, .090, .126), (.310, -.003, .062, .092)]], p, depth=dT + .005, n=26, k=3, caps=(False, False), open_=None); dk = mixc(p, BLACK, .30)
        r = random.Random(4)
        for i in range(60): a, v = r.uniform(-180, 180), r.uniform(.05, .95); q.line([(a, v), (a + 5, v - .05), (a + 9, v)], dk, lw * .9, 1.02)
    if sp.get("traje"):       # jacket open on shirt and tie
        sh_, ti = sp["traje"]; j = sp["c1"]; dk = mixc(j, BLACK, .35); T_.patch(-24, 24, .50, .99, sh_, out=1.03, n=4); T_.line([(0, .95), (0, .54)], OUT, lw * 5, 1.035); T_.line([(0, .95), (0, .54)], ti, lw * 3.6, 1.04)
        for s in (1, -1): rig.op_poly([T_.p(s * a, v, 1.06)[0] for a, v in ((26, .99), (44, .90), (40, .72), (50, .68), (4, .46))], rig.tone(mixc(j, WHITE, .12), C.f), OUT, lw); T_.line([(s * 30, .96), (s * 34, .74), (s * 3, .50)], dk, lw * 1.3, 1.05)
        T_.line([(0, .02), (0, .50)], dk, lw * 1.4, 1.03); [rig.op_ell(T_.p(3, v, 1.03)[0], lw * 1.5, lw * 1.5, rig.amb(dk)) for v in (.18, .36) if T_.face(3, v) > .1]
    if sp.get("banda"): T_.line([(-60 + 125 * q, .92 - .80 * q) for q in np.linspace(0, 1, 10)], OUT, lw * 9, 1.06); T_.line([(-60 + 125 * q, .92 - .80 * q) for q in np.linspace(0, 1, 10)], sp["banda"], lw * 7, 1.07)
    return out
R3.trunk, R3.skirts = trunk, skirts

# ------------------------------------------------------------------ weapons
R3.POLES = R3.POLES + ("cayado", "jabalina", "antorcha18"); R3.BLADES = R3.BLADES + ("falcata", "daga")
_pole, _blade = R3.pole, R3.blade
def pole(rig, at, d, real, t, behind=.45, C=None, wind=1):
    d = unit(d); sd = unit(np.cross(d, rig.view))
    if real == "cayado":
        a, b = at - d * min(.60, float(at[1]) * .97), at + d * .40; rig.rod(a, b, .0100, (150, 108, 66), parts=4); P = [b + d * (.07 * math.sin(q)) + sd * (.05 - .05 * math.cos(q)) for q in np.linspace(0, 4.0, 11)]; rig.begin(rig.depth(b) + .02); rig.op_line(P, OUT, rig.h * .026); rig.op_line(P, rig.amb((150, 108, 66)), rig.h * .017); return b
    if real == "jabalina": a, b = at - d * .52, at + d * .56; rig.rod(a, b, .0066, (166, 122, 76), parts=3); rig.plate([b + d * .10, b + sd * .014 + d * .03, b - d * .02, b - sd * .014 + d * .03], (206, 150, 80), w=.8, bias=.004, nrm=rig.view); return b
    return _pole(rig, at, d, real, t, behind, C, wind)
def blade(rig, at, d, real, side=None):
    d = unit(d); sd = unit(np.cross(d, rig.view))
    if real == "falcata":     # the curved Iberian sword
        P = [at + sd * .017, at + d * .10 + sd * .014, at + d * .22 + sd * .030, at + d * .31 + sd * .034, at + d * .385 + sd * .004, at + d * .33 - sd * .014, at + d * .20 - sd * .020, at + d * .08 - sd * .017, at - sd * .015]; rig.plate(P, STEEL, w=.9, nrm=rig.view, bias=.006); rig.begin(rig.depth(at) + .01); rig.op_line([at + d * .06 - sd * .008, at + d * .20 - sd * .010, at + d * .31 - sd * .004], STEEL_D, rig.lw * .8); rig.op_line([at, at - d * .055, at - d * .070 + sd * .030], OUT, rig.h * .022); rig.op_line([at, at - d * .055, at - d * .070 + sd * .030], (120, 82, 54), rig.h * .014); return
    if real == "daga": rig.plate([at + sd * .014, at + d * .13 + sd * .013, at + d * .20, at + d * .13 - sd * .013, at - sd * .014], STEEL, w=.9, nrm=rig.view, bias=.006); rig.rod(at - d * .045, at, .009, BRONZE, bias=.008); rig.begin(rig.depth(at) + .012); [rig.op_ell(at - d * .055 + sd * s * .012, rig.h * .010, rig.h * .010, BRONZE, OUT, rig.lw * .6) for s in (1, -1)]; return
    return _blade(rig, at, d, real, side)
R3.pole, R3.blade = pole, blade

_thing = R3.thing
def ramo(rig, b, d, ln=.26, seed=1, n=7, bias=.05):
    """an olive branch"""
    d = unit(d); sd = unit(np.cross(d, rig.view)); rig.begin(rig.depth(b) + bias); P = [b + d * ln * u + sd * .03 * math.sin(u * 3 + seed) for u in np.linspace(0, 1, 8)]; rig.op_line(P, OUT, rig.h * .013); rig.op_line(P, (120, 92, 60), rig.h * .008)
    for i in range(n):
        p = P[min(7, 1 + i)] if i < 7 else P[-1]
        for s in (1, -1): e = unit(d * .6 + sd * s); q = unit(np.cross(e, rig.view)); rig.op_poly([p, p + e * .035 + q * .012, p + e * .075, p + e * .035 - q * .012], ((134, 152, 96), (160, 172, 120), (112, 132, 84))[(i + s) % 3], OUT, rig.lw * .6)
def thing(rig, fig, o, nm, d, q, k, t):
    C = o["C"]; at = o["hR"]; c2 = (o["hR"] + o["hL"]) / 2; u = rig.h
    if nm == "rama": ramo(rig, at, d, .28, 1); return True
    if nm == "jabL":          # spare javelins in the left hand
        for i, x in enumerate((-.012, .0, .012)): p = o["hL"] + V(x, 0, 0); dd = unit(V(.10 * (i - 1), 1, .05)); rig.rod(p - dd * .42, p + dd * .52, .0056, (166, 122, 76), parts=3, bias=.03); e = p + dd * .52; sd = unit(np.cross(dd, rig.view)); rig.plate([e + dd * .08, e + sd * .012, e - sd * .012], (206, 150, 80), w=.7, bias=.034, nrm=rig.view)
        return True
    if nm == "tabla18":       # the bronze tablet of the treaty; cracks at rompe
        e = k.get("rompe"); g = 0 if e is None else ez(seg(t, e, e + .25)); n_ = C.vec(1, 0, .12)
        for s in (1, -1):
            c = c2 + V(0, .05, 0) + C.l * s * (.07 + .10 * g) - V(0, .05 * g, 0); a = .5 * g * s; r_ = unit(C.l * math.cos(a) + V(0, 1, 0) * math.sin(a)); up = unit(np.cross(n_, r_)); up = up if up[1] > 0 else -up
            P = [c - r_ * s * .07 + up * .12, c + r_ * s * .075 + up * .12, c + r_ * s * .075 - up * .12, c - r_ * s * .07 - up * .12] if g == 0 else [c - r_ * s * .05 + up * .12, c + r_ * s * .075 + up * .12, c + r_ * s * .075 - up * .12, c - r_ * s * .07 - up * .12, c - r_ * s * .035 - up * .03, c - r_ * s * .085 + up * .03]
            rig.plate(P, (190, 140, 74), bias=.05, nrm=unit(n_)); rig.begin(rig.depth(c) + .056); [rig.op_line([c - r_ * .05 + up * y, c + r_ * .05 + up * y], (104, 68, 36), rig.lw * 1.3) for y in (.085, .055, .025, -.005, -.035, -.065)]
        return True
    if nm == "botin":         # a cup and a torc held out
        rig.loft([(at + V(0, y, 0), V(r, 0, 0), V(0, 0, r)) for y, r in ((-.01, .026), (.01, .010), (.03, .012), (.05, .036), (.10, .044))], (226, 184, 84), n=16, k=2, depth=rig.depth(at) + .05); return True
    if nm == "pan18": b = at + V(0, .02, 0); rig.begin(rig.depth(b) + .06); rig.op_ell(b, u * .050, u * .030, (206, 150, 88), OUT, rig.lw); [rig.op_line([b + V(x - .012, .010, 0), b + V(x + .010, -.012, 0)], (150, 98, 54), rig.lw) for x in (-.022, 0, .022)]; return True
    if nm == "envainada":     # the statue's sword, sheathed, in the left hand
        L = o["hL"]; dd = unit(C.vec(.25, .15, -1)); rig.rod(L + dd * .02, L + dd * .42, .016, mixc((96, 120, 100), BLACK, .15), parts=2, bias=.03); rig.rod(L - dd * .07, L + dd * .02, .010, (96, 120, 100), bias=.03); return True
    if nm == "flauta": h = o["head"] + C.f * .085 - V(0, .045, 0); e = h + C.vec(.24, .02, -.14); rig.rod(h, e, .0085, (206, 170, 110), parts=2, bias=.06); return True
    if nm == "camara18":
        c = o["head"] + C.vec(.10, -.12, .04); slab(rig, c, .20, .11, .11, (52, 54, 62), yaw=0, bias=.08); p = c + C.f * .14; rig.begin(rig.depth(p) + .10); rig.op_ell(p + V(0, .05, 0), u * .042, u * .042, (30, 30, 36), OUT, rig.lw); rig.op_ell(p + V(0, .05, 0), u * .026, u * .026, (96, 130, 160)); return True
    if nm == "claqueta": e = ez(seg(t % 2.4, .5, .62)); b = c2 + V(0, .02, 0); rig.plate([b + V(x, y, 0) for x, y in ((-.11, .06), (.11, .06), (.11, -.09), (-.11, -.09))], (44, 44, 52), bias=.05, nrm=rig.view); a = .5 * (1 - e); q0 = b + V(-.11, .06, 0); r_ = V(math.cos(a), math.sin(a), 0); w_ = V(-math.sin(a), math.cos(a), 0); rig.plate([q0, q0 + r_ * .22, q0 + r_ * .22 + w_ * .03, q0 + w_ * .03], WHITE, bias=.052, nrm=rig.view); return True
    if nm == "rifle18": d = unit(C.vec(.3, .55, .8)); rig.rod(c2 - d * .28, c2 + d * .02, .018, (120, 80, 50), bias=.05); rig.rod(c2, c2 + d * .40, .008, STEEL_D, bias=.052); return True
    return _thing(rig, fig, o, nm, d, q, k, t)
R3.thing = thing

# ------------------------------------------------------------------ acts
def A_rama(k, t, s, wp): e = ez(seg(t, k.get("at", .1), k.get("at", .1) + .5)); u = math.sin(t * 2 + s * 4); return dict(R=L3((.10, -.15, .56), (.23, -.15, .84 + .01 * u), e), fistR=True, rd=(.4, 0, 1), L=(.16, .16, .60), ld=(1, .2, .2), brow="worried", mouth="talk" if math.sin(t * 9 + s * 4) > .2 else "line", hip=.472, lean=4), [("rama", (.15, .0, 1), {})]
def A_canta(k, t, s, wp):     # sings, weapon beating time
    u = abs(math.sin(t * 2.6 + s * .6)); P = dict(R=(.10, -.19, .82 + .09 * u), fistR=True, rd=(.1, 0, 1), L=(.12, .16, .62), hp=-12, mouth="o" if math.sin(t * 5.2 + s) > 0 else "shout", mouth_open=.8, brow="sad", hip=.474, eyes="half"); return P, ([("pole", (.06, 0, 1), dict(behind=.55, ln=1.4))] if wp == "spear" else [(wp, (.1, .05, 1), {})] if wp else [])
def A_danza(k, t, s, wp): q = t * 3.2 + s * 6; a, b = math.sin(q), math.cos(q); return dict(hip=.45 + .03 * abs(a), lift=.05 * max(0, a), R=(.06, -.24, .92 + .05 * b), L=(.06, .24, .92 - .05 * b), rd=(0, -.4, 1), ld=(0, .4, 1), fR=(.10 * a, -.08, .07 * max(0, a), 0), fL=(-.10 * a, .08, .07 * max(0, -a), 0), roll=6 * a, mouth="laugh", eyes="happy", brow="raised"), []
def A_apunala(k, t, s, wp):   # leans over a sleeper: raises the dagger and drives it down at `at`
    a = k.get("at", 1.0); e = ez(seg(t, a - .8, a - .25)); f = seg(t, a - .10, a); P = dict(R=L3(L3((.16, -.12, .62), (.14, -.16, .96), e), (.32, -.04, .50), f), fistR=True, rd=(.3, .1, -1), L=L3((.18, .14, .60), (.30, .12, .56), e), lean=10 + 24 * f, hip=.455 - .03 * f, fR=(-.12, -.08, 0, -16), fL=(.14, .08, 0), brow="angry" if e > .4 else "fear", mouth="grit", hp=10); return P, [("daga", L3((.3, .1, -.9), (.45, .15, -.9), f), {})]
def A_soborno(k, t, s, wp):   # holds out a heavy purse and weighs it
    e = ez(seg(t, k.get("at", .2), k.get("at", .2) + .5)); u = .012 * math.sin(t * 5); return dict(R=L3((.08, -.14, .54), (.27, -.09, .68 + u), e), fistR=True, rd=(1, .1, .1), L=(.06, .15, .52), lean=5 * e, brow="raised", mouth="smirk", hip=.478), [("bolsa", None, {})]
def A_reparte(k, t, s, wp):   # hands out: item to the right, to the left, in front
    q = (t / 1.5 + s) % 3; i = int(q); e = math.sin(math.pi * (q - i)); y = (-.16, .10, -.04)[i]; return dict(R=L3((.12, -.12, .60), (.31, y, .70), e), fistR=True, rd=(1, y, .1), L=(.16, .13, .58), hy=(18, -18, 0)[i], twist=(-10, 12, 0)[i], lean=5 * e, mouth="smile", brow="raised", hip=.476), [(k.get("item", "pan18"), None, {})]
def A_tratado(k, t, s, wp):
    e = k.get("rompe"); g = 0 if e is None else ez(seg(t, e, e + .25)); return dict(R=(.20, -.14 - .09 * g, .66), L=(.20, .14 + .09 * g, .66), fist=True, rd=(.8, .2, .4), ld=(.8, -.2, .4), brow="angry" if e is not None else "focused", mouth="grit" if g else "line", hip=.476, lean=3 + 5 * g), [("tabla18", None, {})]
def A_escucha(k, t, s, wp): u = math.sin(t * 1.1 + s * 6); return dict(R=(.09, -.10, .60), L=(.10, .10, .62), rd=(.2, 1, .1), ld=(.2, -1, .1), hp=-2 + 2 * u, hr=5 * u, brow="focused", mouth="line", hip=.478, gaze=(.3 * u, .1)), []
def A_estatua(k, t, s, wp): return dict(R=(.22, -.30, .84), rd=(.7, -.6, .25), L=(.05, .17, .55), fistL=True, fR=(-.05, -.08, 0), fL=(.12, .07, 0), hip=.476, hp=-4, hy=14, brow="focused", mouth="grim", twist=-6), [("envainada", None, {})]
def A_flauta(k, t, s, wp): u = math.sin(t * 6 + s * 5); return dict(R=(.20, -.05, .77 + .004 * u), L=(.25, .03, .735), rd=(.4, .6, .3), ld=(.4, -.6, .3), fist=True, mouth="o", mouth_open=.3, brow="raised", eyes="half", roll=2 * math.sin(t * 2), hip=.477), [("flauta", None, {})]
def A_graba(k, t, s, wp): return dict(R=(.16, -.14, .80), L=(.20, -.02, .82), fist=True, rd=(.6, 0, .4), ld=(.6, 0, .4), hy=0, lean=3, hip=.474, brow="focused", hr=-5), [("camara18", None, {})]
def A_claqueta(k, t, s, wp): return dict(R=(.23, -.10, .70), L=(.23, .10, .70), fist=True, mouth="shout" if t % 2.4 < .7 else "smile", hip=.478), [("claqueta", None, {})]
def A_rifle(k, t, s, wp): u = math.sin(t * 1.4 + s * 5) * .008; return dict(R=(.13, -.09, .54 + u), L=(.17, .08, .68 + u), fist=True, rd=(.6, .4, .3), ld=(.5, -.5, .5), hip=.470, lean=5, brow="focused", mouth="grim", hy=10 * math.sin(t * .8 + s * 3)), [("rifle18", None, {})]
def A_entrega(k, t, s, wp):   # lays the weapon down at his feet at `at`
    a = k.get("at", .6); e = ez(seg(t, a - .5, a)); b = ez(seg(t, a + .25, a + .9)); P = dict(R=L3(L3((.12, -.13, .66), (.28, -.10, .22), e), (.05, -.17, .50), b), fistR=e < .98, rd=(1, 0, .2), L=L3(L3((.12, .14, .60), (.24, .08, .30), e), (.05, .17, .50), b), lean=lerp(lerp(2, 44, e), 3, b), hip=lerp(lerp(.474, .40, e), .474, b), hp=12 * e, brow="worried", mouth="line"); return P, ([("pole", L3((.1, .1, 1), (.35, 1, .02), e), dict(behind=.5, ln=1.4))] if wp == "spear" and t < a else [(wp, L3((.4, .1, .8), (.3, 1, .02), e), {})] if wp and t < a else [])
def A_huye(k, t, s, wp): u = math.sin(t * 7 + s * 6); return dict(R=(.16, -.17, .80 + .03 * u), L=(.14, .18, .78 - .03 * u), rd=(.6, -.3, .8), ld=(.6, .3, .8), brow="fear", eyes="wide", mouth="shout" if u > 0 else "o", lean=-6, hy=12 * math.sin(t * 3 + s), hip=.462, fR=(-.13, -.08, 0, -20), fL=(.08, .08, 0)), []
def A_protege(k, t, s, wp): return dict(hip=.44, lean=22, R=(.22, .03, .62), L=(.20, .10, .54), rd=(.3, 1, 0), ld=(.3, -1, 0), hp=16, brow="fear", eyes="closed", mouth="grit", fR=(-.10, -.07, 0), fL=(.10, .07, 0)), []
def A_jabalina(k, t, s, wp): P, W_ = R3.ACTS["throw"](k, t, s, wp); P["L"] = (.17, .16, .64); P["fistL"] = True; return P, W_
NEW = {n[2:]: f for n, f in list(globals().items()) if n.startswith("A_")}
gym15.ACTS.update(NEW); act3.ACT.update(NEW)


# ------------------------------------------------------------------ things
def pira18(rig, t, fire=1.0, body=True, seed=2):
    """high pyre of crossed logs; on top the dead man on his cloak with shield and sword. fire 0..1"""
    r = random.Random(seed); c = (134, 94, 58)
    for j in range(7):
        y = .09 + j * .155; w = .86 - .045 * j
        for i in range(5):
            u = -.5 + i / 4; q = sh_(c, .84 + .3 * r.random())
            if j % 2: rig.rod(V(u * w * 1.7, y, -.55), V(u * w * 1.7, y, .55), .062, q, bias=j * .012, parts=2)
            else: rig.rod(V(-w, y, u * 1.0), V(w, y, u * 1.0), .062, q, bias=j * .012, parts=3)
    top = 1.17; rig.plate([V(-.62, top, .34), V(.62, top, .34), V(.62, top, -.34), V(-.62, top, -.34)], (70, 54, 56), nrm=V(0, 1, .2), bias=.12)
    if body: rig.tube([V(-.44, top + .10, .05), V(-.15, top + .13, .05), V(.12, top + .11, .05), V(.52, top + .06, .05)], (.055, .115, .10, .05), (226, 216, 190), bias=.16); rig.tube([V(-.60, top + .10, .05), V(-.52, top + .11, .05)], (.055, .062), (206, 160, 120), bias=.18); rig.tube([V(-.67, top + .09, .05), V(-.60, top + .12, .05)], (.05, .06), (60, 42, 32), bias=.17); R3.scutum(rig, V(-.06, top + .24, .20), V(0, .55, .85), V(0, 1, 0), "viri", 1.0)
    rig.begin(6); fr = random.Random(7)
    if fire > .02:
        for i in range(26):
            x, y0 = fr.uniform(-.95, .95), fr.uniform(.0, 1.05); ph = fr.random() * 6; hh = fire * (.40 + .45 * fr.random()) * (1 + .22 * math.sin(t * 8 + ph)); sw = .06 * math.sin(t * 5 + ph)
            for k_, col in ((1.0, (214, 84, 34, 205)), (.66, (246, 158, 48, 225)), (.34, (255, 234, 150, 235))): w = .12 * k_ * (.5 + fire * .7); b = V(x, y0, .5); rig.op_poly([b + V(-w, 0, 0), b + V(-w * .7, hh * .35 * k_, 0), b + V(sw * k_, hh * k_, 0), b + V(w * .75, hh * .32 * k_, 0), b + V(w, 0, 0)], col, None)
def sh_(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)
def oveja18(rig, t, psi=60.0, c=(232, 222, 202), seed=0.0, graze=True):
    G = ground(psi); u = .5 + .5 * math.sin(t * .9 + seed * 6); dk = (84, 66, 58)
    for f in (-.13, .12):
        for l in (1, -1): rig.tube([G(f, l * .055, .20), G(f + .01, l * .055, .02)], (.024, .016), dk, n=8)
    rig.tube([G(-.23, 0, .28), G(-.10, 0, .32), G(.08, 0, .32), G(.20, 0, .30)], (.07, .135, .13, .075), c, n=16); [rig.op_ell(G(f, l, z), rig.h * .045, rig.h * .040, rig.tone(c, V(0, 1, .4)), sh_(c, .7), rig.lw * .7) for f, l, z in ((-.16, .06, .38), (-.05, -.03, .42), (.06, .05, .41), (.14, -.02, .37), (-.10, .09, .29), (.05, .11, .30), (-.10, -.09, .29), (.05, -.11, .30))]
    z = lerp(.36, .10, u if graze else 0); h = G(.30, 0, z); rig.tube([G(.18, 0, .32), h], (.06, .045), c, n=10, bias=.02); rig.tube([h - G.f * .02, h + G.f * .10 - V(0, .03, 0)], (.045, .028), dk, n=10, bias=.05); [rig.op_ell(h + G.l * s * .05 + V(0, .02, 0), rig.h * .022, rig.h * .011, dk, OUT, rig.lw * .5) for s in (1, -1)]
def altar18(rig, t, fire=True):
    slab(rig, V(0, 0, 0), .40, .62, .34, (176, 166, 150)); slab(rig, V(0, .62, 0), .48, .10, .40, (190, 180, 162), bias=.05); rig.begin(5)
    if fire: [rig.op_poly([V(x - .06 * k, .72, .1), V(x + .02 * math.sin(t * 7 + i), .72 + (.26 + .06 * math.sin(t * 9 + i * 2)) * k, .1), V(x + .06 * k, .72, .1)], c, None) for i, x in enumerate((-.10, 0, .10)) for k, c in ((1, (224, 96, 36, 220)), (.6, (250, 190, 70, 235)))]
def pedestal18(rig, t, H_=1.3, ariete=True):
    slab(rig, V(0, 0, 0), 1.10, .16, 1.0, (170, 166, 162)); r = random.Random(5)
    for j in range(4): slab(rig, V(r.uniform(-.03, .03), .16 + j * (H_ - .16) / 4, 0), .84 - .05 * j, (H_ - .16) / 4, .74 - .04 * j, sh_((172, 164, 154), r.uniform(.92, 1.06)), bias=.02 + j * .01)
    if ariete: rig.rod(V(-.50, .62, .44), V(.50, .74, .44), .055, (110, 128, 108), bias=.3); rig.rod(V(.50, .74, .44), V(.62, .755, .44), .075, (96, 114, 96), bias=.32)
def vajilla18(rig, t, n=7, seed=1):
    """long low table with gold and silver plate"""
    slab(rig, V(0, .34, 0), 2.1, .05, .56, (150, 100, 60)); [slab(rig, V(x, 0, z), .08, .34, .08, (120, 78, 48), bias=-.05) for x in (-.9, .9) for z in (-.2, .2)]; rig.plate([V(-1.0, .392, .29), V(1.0, .392, .29), V(1.0, .20, .30), V(-1.0, .20, .30)], (156, 50, 70), bias=.12, nrm=V(0, 0, 1)); r = random.Random(seed)
    for i in range(n):
        x = -.88 + 1.76 * i / (n - 1); c = ((226, 184, 84), (206, 210, 218))[i % 2]; b = V(x, .39, .05 * (-1) ** i)
        if i % 3 == 0: rig.loft([(b + V(0, y, 0), V(q, 0, 0), V(0, 0, q)) for y, q in ((0, .05), (.03, .018), (.10, .020), (.14, .060), (.24, .070))], c, n=16, k=2, depth=.5)
        elif i % 3 == 1: rig.loft([(b + V(0, y, 0), V(q, 0, 0), V(0, 0, q)) for y, q in ((0, .05), (.02, .10), (.05, .13))], c, n=18, k=2, depth=.5); [rig.op_ell(b + V(z, .075, .03), rig.h * .035, rig.h * .028, (176, 60, 60) if j % 2 else (150, 166, 80), OUT, rig.lw * .7) for j, z in enumerate((-.06, 0, .06))]
        else: rig.loft([(b + V(0, y, 0), V(q, 0, 0), V(0, 0, q)) for y, q in ((0, .05), (.08, .085), (.17, .055), (.23, .030), (.30, .042))], c, n=16, k=2, depth=.5)
def monton18(rig, t, n=14, seed=3):
    """heap of surrendered arms"""
    r = random.Random(seed)
    for i in range(n): a = r.uniform(-1, 1); y = .05 + .10 * (1 - abs(a)) * r.random() * 2; p = V(a * .55, y, r.uniform(-.25, .25)); d = unit(V(r.uniform(-1, 1), r.uniform(-.05, .22), r.uniform(-.4, .4))); (rig.rod(p - d * .45, p + d * .45, .009, (156, 112, 70), bias=i * .01), rig.plate([p + d * .55, p + d * .45 + V(0, .016, 0), p + d * .45 - V(0, .016, 0)], STEEL, bias=i * .01, nrm=rig.view)) if i % 3 else R3.scutum(rig, p + V(0, .05, .1), V(r.uniform(-.4, .4), .7, .7), V(0, 1, 0), f"lus{1 + i % 4}", .95)
