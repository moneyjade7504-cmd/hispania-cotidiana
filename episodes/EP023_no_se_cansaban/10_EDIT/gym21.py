# -*- coding: utf-8 -*-
"""v21 gym of EP021 «El pilum»: a javelin that really sticks in a carried shield (key clavado=), hangs, drags on the ground, bends and burns; the pilum redrawn after the finds (block with rivets, long shank, pyramid),
the falarica with its fire, the all-iron soliferreum, the Gallic javelin; acts: pull with the hand round the rim, feel the weight, shake, tread the shield and pull with two hands, crouch and spring up, search for the hilt,
stumble, wrap with tow and pitch, look at the bent iron. Imported after gym20/cast20."""
import math, random
import numpy as np
import act3, gym15, gym16, gym20
import roma3 as R3
from act3 import ez, seg, L3, lerp
from rig3 import V, unit, mixc
from fig3 import STEEL, STEEL_D, BRONZE, GOLD, WHITE, BLACK, RED, WOOD
OUT = R3.OUT; IRON = (118, 122, 134)
R3.POLES = R3.POLES + ("falarica", "soliferreum", "jab21", "pilum_t")


def llama3(rig, p, t, s=1.0, n=5):
    """fire in the space of the figures"""
    rig.begin(rig.depth(p) + .30); u = rig.h
    for c, z in (((236, 96, 36), 1.15), ((255, 150, 54), .86), ((255, 204, 96), .56), ((255, 244, 196), .28)):
        P = []
        for i in range(n * 2 + 1): a = i / (n * 2) * 2 - 1; hi = i % 2 == 1; f = (.095 * (1 - .55 * abs(a)) * (1.25 + .35 * math.sin(t * 12 + i * 2.3)) if hi else .040 * (1 - abs(a))) * s * z; P.append(p + V(a * .062 * s * z + (.012 * math.sin(t * 8 + i) if hi else 0), f, 0))
        rig.op_poly(P + [p + V(.040 * s * z, -.022 * s * z, 0), p + V(-.040 * s * z, -.022 * s * z, 0)], c)


def asta(rig, a, d, kind, t=0.0, bend=0.0, fuego=False, punta=True, bias=0.0):
    """a javelin whose butt is at a and that flies along d; real lengths over a man of 1.70 m; returns its point"""
    d = unit(d); sd = unit(np.cross(d, rig.view))
    if kind in ("pilum", "pilum_t"):
        m = a + d * .78; rig.rod(a, m - d * .09, .0085, WOOD, parts=3, bias=bias); rig.rod(m - d * .10, m, .0150, mixc(WOOD, BLACK, .16), parts=1, bias=bias + .003); rig.begin(rig.depth(m) + .03 + bias); [rig.op_ell(m - d * q, rig.h * .0052, rig.h * .0052, (206, 210, 218), OUT, rig.lw * .5) for q in (.030, .070)]
        b = m + d * .26; e = b + d * .12
        if bend: e = b + unit(d * math.cos(bend) - V(0, 1, 0) * math.sin(bend)) * .12
        rig.rod(m, b, .0046, IRON, parts=2, bias=bias + .002); rig.rod(b, e, .0046, IRON, bias=bias + .002); k = unit(e - b); sk = unit(np.cross(k, rig.view)); (rig.plate([e + k * .048, e + sk * .0125, e - k * .010, e - sk * .0125], STEEL, w=.8, bias=bias + .005, nrm=rig.view) if punta else None); return e
    if kind == "falarica":
        m = a + d * .62; rig.rod(a, m, .0095, WOOD, parts=3, bias=bias); e = m + d * .53; rig.rod(m, e, .0052, IRON, parts=2, bias=bias + .002); [rig.rod(m + d * (.015 + .045 * i), m + d * (.055 + .045 * i), .017 + .004 * math.sin(i * 2), (206, 186, 146) if not fuego else (84, 58, 44), bias=bias + .004) for i in range(4)]; (rig.plate([e + d * .05, e + sd * .012, e - d * .012, e - sd * .012], STEEL, w=.8, bias=bias + .005, nrm=rig.view) if punta else None)
        if fuego: llama3(rig, m + d * .10, t, 1.0)
        return e
    if kind == "soliferreum":
        e = a + d * 1.08; rig.rod(a, e, .0058, IRON, parts=4, bias=bias); rig.rod(a + d * .46, a + d * .56, .0085, mixc(IRON, BLACK, .25), bias=bias + .002); (rig.plate([e + d * .055, e + sd * .016 - d * .022, e - d * .002, e - sd * .016 - d * .022], STEEL, w=.8, bias=bias + .005, nrm=rig.view) if punta else None); return e
    e = a + d * .82; rig.rod(a, e, .0072, mixc(WOOD, WHITE, .1), parts=3, bias=bias); (rig.plate([e + d * .10, e + sd * .017 + d * .03, e - d * .01, e - sd * .017 + d * .03], STEEL, w=.8, bias=bias + .005, nrm=rig.view) if punta else None); return e


_pole = R3.pole
def pole(rig, at, d, real, t, behind=.45, C=None, wind=1):
    if real in ("pilum", "pilum_t", "falarica", "soliferreum", "jab21"):
        L_ = dict(pilum=.52, pilum_t=.52, falarica=.42, soliferreum=.51, jab21=.40)[real]; d = unit(d); L_ = min(L_, float(at[1]) / max(.05, float(d[1])) - .01) if d[1] > .5 else L_; asta(rig, at - d * L_, d, real, t, .9 if real == "pilum_t" else 0.0, fuego=real == "falarica" and bool(getattr(rig, "_fuego", False))); return at
    return _pole(rig, at, d, real, t, behind, C, wind)
R3.pole = pole


def clavado(rig, k, t, c, n, up, name):
    """key clavado = dict or list of dicts: kind, p=(x, y) on the shield (-1..1), cae = droop in degrees, lado = sideways, bend, at = time of the blow, fuego"""
    q_ = k.get("clavado")
    if not q_: return
    S_ = R3.SHIELDS[name]; n = unit(n); up = unit(up - n * float(np.dot(up, n))); s = np.cross(up, n); suelo = k.get("_suelo", 0)
    for q in (q_ if isinstance(q_, (list, tuple)) else [q_]):
        a_ = q.get("at", k.get("cl_at")); u = 1.0 if a_ is None else seg(t, a_, a_ + .10)
        if a_ is not None and t < a_ - .22: continue
        kind = q.get("kind", "pilum"); px, py = q.get("p", (.12, .22)); B = c + s * px * S_["w"] / 2 + up * py * S_["h"] / 2 + n * .012; osc = q.get("osc", 1.0) * (2.5 * math.sin(t * 5.2) + (9 * math.exp(-(t - a_) * 3.5) * math.sin((t - a_) * 26) if a_ is not None and t > a_ else 0)); f = ez(seg(t, a_ + .12, a_ + .55)) if a_ is not None else 1.0; th = math.radians(lerp(8, q.get("cae", 42), f) + osc)
        d = unit(n * math.cos(th) - V(0, 1, 0) * math.sin(th) + s * q.get("lado", -.35) * (.4 + .6 * f)); mn = getattr(rig, '_mano', None); dm = unit(mn[0] - B) if mn is not None else None; dm = unit(dm + n * (max(.42, float(np.dot(dm, n))) - float(np.dot(dm, n)))) if mn is not None else None; d = unit(d * (1 - mn[1]) + dm * mn[1]) if mn is not None else d; out = dict(pilum=.98, falarica=.92, jab21=.80, soliferreum=.96)[kind]; vis = dict(pilum=.20, falarica=.20, jab21=.02, soliferreum=.0)[kind]
        if suelo: d = unit(d * (1 - suelo) + unit(n * .8 + s * q.get("lado", -.35) + V(0, .30, 0)) * suelo)
        e_ = B + d * out
        if e_[1] < .012 and not suelo: h_ = max(-1.0, (.012 - float(B[1])) / out); hor = V(d[0], 0, d[2]); hor = hor / max(1e-6, float(np.linalg.norm(hor))); d = hor * math.sqrt(max(0, 1 - h_ * h_)) + V(0, h_, 0); e_ = B + d * out
        if a_ is not None and t < a_: v = (a_ - t) / .22; e_ = e_ + (n * .8 + V(0, .55, 0)) * v * 2.4; B = B + (n * .8 + V(0, .55, 0)) * v * 2.4
        bias = .07 if float(np.dot(n, rig.view)) > 0 else -.02
        if kind == "pilum":     # only what is outside: shank, block, shaft; the iron may be bent right behind the wood
            be = q.get("bend", 0.0); be = be * (1.0 if k.get("cl_bend") is None else ez(seg(t, k["cl_bend"], k["cl_bend"] + .7))); g = B + (unit(n * (1 - .3 * be) + d * .2) * .05 if be else d * .05); m = g + d * .24; rig.rod(B - n * .01, g, .0050, IRON, bias=bias + .004); rig.rod(g, m, .0050, IRON, parts=2, bias=bias + .003); rig.rod(m, m + d * .10, .0150, mixc(WOOD, BLACK, .16), bias=bias + .005); rig.begin(rig.depth(m) + bias + .05); [rig.op_ell(m + d * z, rig.h * .0052, rig.h * .0052, (206, 210, 218), OUT, rig.lw * .5) for z in (.030, .070)]; rig.rod(m + d * .09, m + d * .76, .0088, WOOD, parts=4, bias=bias + .002)
            if q.get("sujeta"): rig._mango = m + d * .10
        elif kind == "falarica": m = B + d * .34; rig.rod(B, m, .0054, IRON, bias=bias + .003); [rig.rod(m - d * (.02 + .045 * i), m - d * (.06 + .045 * i), .018, (84, 58, 44), bias=bias + .005) for i in range(4)]; rig.rod(m, m + d * .60, .0095, WOOD, parts=3, bias=bias + .002); (llama3(rig, m - d * .10, t, 1.7, 7) if q.get("fuego", True) else None)
        elif kind == "soliferreum": rig.rod(B, B + d * .94, .0062, IRON, parts=4, bias=bias + .003)
        else: rig.rod(B, B + d * .78, .0078, mixc(WOOD, WHITE, .1), parts=3, bias=bias + .003)
        rig.begin(rig.depth(B) + bias + .02); [rig.op_line([B + s * .004, B + s * x + up * y], (74, 48, 34), rig.lw * 1.3) for x, y in ((.030, .022), (-.026, .030), (.020, -.032), (-.030, -.016))]
R3.clavado = clavado


# ------------------------------------------------------------------ things
_thing = R3.thing
def thing(rig, fig, o, nm, d, q, k, t):
    C = o["C"]; at = o["hR"]
    if nm == "asta21":     # held in both hands or in one: any javelin, any direction
        c = (at + o["hL"]) / 2 if q.get("dos") else at; d = unit(d); asta(rig, c - d * q.get("atras", .5), d, q.get("kind", "pilum"), t, q.get("bend", 0.0), q.get("fuego", False), bias=.03); return True
    if nm == "pisado21":   # the shield lies on the ground under the foot, the javelin comes up out of it into both hands
        u = q.get("u", 0); g0 = V(0, .035, 0) + C.f * .22 - V(0, float(C.f[1]) * .22, 0); g0 = V(float(C.o[0]) if hasattr(C, "o") else 0, 0, 0) * 0 + g0; f = V(float(C.f[0]), 0, float(C.f[2])); f = f / max(1e-6, float(np.linalg.norm(f))); c = V(0, .05, 0) + f * .20; R3.scutum(rig, c, V(0, 1, 0) + f * .10, unit(np.cross(V(0, 1, 0), f)) + f * .05, q.get("name", "g1")); m = (o["hR"] + o["hL"]) / 2; dd = unit(m - c); s0 = c + dd * (.02 + .10 * u); asta(rig, s0 + dd * 1.10, -dd, "pilum", t, q.get("bend", 0.0), punta=u > .5, bias=.05); return True
    if nm == "cuenco21":   # pot of pitch in the left hand
        p = o["hL"]; rig.loft([(p + V(0, y, 0), V(r, 0, 0), V(0, 0, r)) for y, r in ((-.02, .035), (.02, .055), (.06, .050))], (110, 78, 58), n=14, k=2, depth=rig.depth(p) + .06); rig.begin(rig.depth(p) + .09); rig.op_ell(p + V(0, .06, 0), rig.h * .046, rig.h * .016, (40, 32, 34), OUT, rig.lw); return True
    return _thing(rig, fig, o, nm, d, q, k, t)
R3.thing = thing


# ------------------------------------------------------------------ acts; all with the shield in sight
ESC = dict(su=(0, 0, 1), so=(.045, 0, .0), fistL=True)
def A_tira21(k, t, s, wp):    # his right hand goes round the rim, takes the shaft, pulls; from `vista` on he looks up and sees who comes
    a = k.get("at", .15); g = ez(seg(t, a, a + .35)); per = k.get("per", .95); w = ((t - a) / per + s * k.get("des", 0)) % 1; e = ez(seg(w, .05, .35)) * (1 - ez(seg(w, .55, .85))) * g; v = k.get("vista"); m = 0 if v is None else ez(seg(t, v, v + .25))
    return dict(L=(.16 + .02 * e, .09, .525 + .01 * e), R=L3((.10, -.20, .60), (.35 - .05 * e, -.13, .44 + .03 * e), g), fistR=t > a + .3, rd=(.5, .8, .1), sn=(1, .16 + .10 * e, .02 + .10 * e), **{**ESC, "so": (.105, 0, 0)}, lean=10 - 13 * e, twist=12 - 10 * e, hip=.455 - .01 * e, fR=(-.13, -.08, 0, -20), fL=(.13, .07, 0), hp=lerp(16, -3, m), brow="angry" if m < .5 else "raised", eyes="open" if m < .5 else "wide", mouth="grit" if m < .5 else "o"), []
def A_pesa21(k, t, s, wp):    # the shield is too heavy: it dips, he hauls it up, it dips again
    u = .5 + .5 * math.sin(t * 2.6 + s * 6); return dict(L=(.21, .055, .50 + .06 * u), R=(.02, -.21, .58) if wp else (.16, -.12, .56), fistR=bool(wp), rd=(.9, .1, .2), sn=(1, .14, -.34 + .26 * u), **ESC, lean=15 - 5 * u, twist=-8, roll=-4 + 3 * u, hip=.448, fR=(-.13, -.08, 0, -20), fL=(.12, .07, 0), hp=12 - 8 * u, brow="worried", eyes="open", mouth="grit"), ([(wp, (.95, .1, .14), {})] if wp and wp != "spear" else [])
def A_sacude21(k, t, s, wp):  # shakes the arm to get rid of it
    q = math.sin(t * 11 + s * 6); r = math.sin(t * 5.3 + s * 3); return dict(L=(.20, .08 + .045 * q, .60 + .03 * r), R=(.04, -.20, .62), fistR=True, rd=(.8, .1, .3), sn=(1, .12 + .42 * q, .05 + .12 * r), **ESC, lean=8, twist=10 * q, roll=3 * q, hip=.460, fR=(-.13, -.08, 0, -20), fL=(.12, .07, 0), hp=6, brow="angry", eyes="open", mouth="grit" if r > 0 else "shout"), ([(wp, (.9, .1, .35), {})] if wp and wp != "spear" else [])
def A_golpe21(k, t, s, wp):   # the blow: shield and arm go back at `at`, then he looks at it
    a = k.get("at", .8); e = math.exp(-max(0, t - a) * 3.0) if t >= a else 0; r = ez(seg(t, a + .5, a + 1.0)); return dict(L=(.19 - .10 * e, .06, .60 + .03 * e - .05 * r), R=(.02, -.20, .60), fistR=True, rd=(.9, .1, .2), sn=(1, .14 + .25 * e, .04 + .34 * e - .20 * r), **ESC, lean=8 - 20 * e + 4 * r, twist=-8 + 24 * e, hip=.455, fR=(-.14, -.08, 0, -20), fL=(.12, .06, 0), hp=-4 + 18 * r, brow="angry" if t < a else "raised", eyes="open" if t < a else "wide", mouth="grit" if t < a else "o"), ([(wp, (.95, .1, .14), {})] if wp and wp != "spear" else [])
def A_pisa21(k, t, s, wp):    # one foot on the shield, both hands on the shaft; at `sale` it comes out
    w = (t / 1.0 + s) % 1; e = ez(seg(w, .1, .45)) * (1 - ez(seg(w, .55, .9))); sa = k.get("sale"); o_ = 0 if sa is None else ez(seg(t, sa, sa + .3)); return dict(R=(.23, -.05, .50 + .04 * e + .16 * o_), L=(.23, .05, .58 + .04 * e + .16 * o_), fist=True, rd=(.6, .7, .1), ld=(.6, -.7, .1), lean=26 - 15 * e - 14 * o_, hip=.440 + .02 * e, fR=(-.12, -.09, 0, -16), fL=(.19, .06, .055), hp=14 - 10 * o_, brow="focused" if o_ < .5 else "raised", mouth="grit" if o_ < .5 else "smile"), [("pisado21", None, dict(u=o_, name=k.get("suelo", "g1"), bend=k.get("bend", 0.0)))]
def A_agacha21(k, t, s, wp):  # the whole line drops at `at`, springs up at `arriba`, throws at `lanza`
    a, b, c = k.get("at", .4), k.get("arriba", 9e9), k.get("lanza", 9e9)
    if t > b + .30: return R3.A_throw(dict(k, at=c), t, s, wp)
    e = ez(seg(t, a, a + .28)) * (1 - ez(seg(t, b, b + .30))); return dict(L=L3((.18, .08, .62), (.17, .03, .60), e), R=L3((.02, -.20, .62), (.02, -.18, .40), e), fist=True, rd=(.5, .1, .7), sn=(1, .10, .06 + .75 * e), su=(-.5 * e, 0, 1), so=(.04, 0, .02 + .05 * e), lean=6 + 30 * e, hip=.462 - .215 * e, fR=(-.20, -.08, .02 * e, -10, 40 * e), fL=(.14, .08, 0), knee=.12 * e, hp=10 * e, brow="focused", eyes="squint" if e > .5 else "open", mouth="grit"), [("pole", (.25 + .5 * e, .05, 1 - .7 * e), dict(behind=.5))] if wp == "spear" else [(wp, (.9, .1, .4), {})] if wp else []
def A_busca21(k, t, s, wp):   # his right hand looks for a hilt that is no longer where it was
    u = math.sin(t * 5 + s * 4); v = math.sin(t * 2.3); return dict(L=(.20, .06, .56), sn=(1, .14, -.10), **ESC, R=(-.02 + .05 * u, -.17 - .02 * v, .50 + .035 * v), rd=(.2, .3, -.9), lean=8, twist=-16 + 6 * u, hip=.455, fR=(-.13, -.08, 0, -20), fL=(.12, .07, 0), hp=14, hr=8, hy=-14 + 8 * u, brow="worried", eyes="wide", mouth="grit"), []
def A_tropieza21(k, t, s, wp):  # trips at `at`, falls on knee and hands; at `arriba` he is up again
    a, b = k.get("at", .6), k.get("arriba", 9e9); e = ez(seg(t, a, a + .35)) * (1 - ez(seg(t, b, b + .5))); return dict(R=L3((.10, -.19, .62), (.30, -.13, .06), e), L=L3((.18, .07, .60), (.26, .20, .10), e), fistR=True, rd=(.9, .1, 0), sn=(1 - .5 * e, .2 + .5 * e, .05 + .7 * e), su=(.1, .3 * e, 1), so=(.04, .04 * e, .02), lean=8 + 48 * e, hip=.462 - .26 * e, fR=(-.24, -.08, .02 * e, -10, 60 * e), fL=(.12, .09, 0), knee=.10 * e, hp=-14 * e, brow="fear" if e > .4 else "angry", eyes="wide" if e > .4 else "open", mouth="o" if e > .4 else "shout"), ([(wp, (1, .15, .05), {})] if wp and wp != "spear" else [])
def A_unta21(k, t, s, wp):    # the falarica lies across him; the right hand winds tow round it and smears it with pitch
    u = math.sin(t * 6 + s * 5); v = math.cos(t * 6 + s * 5); return dict(L=(.20, .16, .58), fistL=True, ld=(.9, -.3, 0), R=(.22 + .03 * v, -.06, .60 + .035 * u), fistR=True, rd=(.6, .4, .3), lean=8, hip=.470, hp=16, brow="focused", mouth="line", eyes="open"), [("asta21", (.10, -1, .06), dict(kind="falarica", atras=.34, dos=True, fuego=k.get("arde") is not None and t > k["arde"]))]
def A_mide21(k, t, s, wp):    # holds a javelin across, turns it, looks at the iron
    u = math.sin(t * 1.4 + s * 5); return dict(R=(.21, -.17, .60 + .01 * u), L=(.21, .17, .63 - .01 * u), fist=True, rd=(.9, .1, .1), ld=(.9, -.1, .1), hip=.475, hp=10, hy=14 * math.sin(t * .8), brow="raised", eyes="open", mouth="line", roll=u), [("asta21", (.06, 1, .10 + .03 * u), dict(kind=k.get("asta", "pilum"), atras=.62, dos=True, bend=k.get("bend", 0.0)))]
def A_arma21(k, t, s, wp):    # stands with the javelin upright at his side
    u = math.sin(t * 1.3 + s * 5); return dict(R=(.13, -.20, .68), fistR=True, rd=(.7, .1, .5), L=(.05, .15, .52), hip=.478, brow="focused", mouth="line", roll=u * .8), [("asta21", (.02, -.02, 1), dict(kind=k.get("asta", "pilum"), atras=.66))]
def A_lanza21(k, t, s, wp):   # one cast at `at` with any javelin (asta=)
    P, W_ = R3.A_throw(dict(k, item=None), t, s, "spear"); fig = [("asta21", (.95, .10, .34 - .3 * ez(seg(t, k.get("at", 1) - .16, k.get("at", 1)))), dict(kind=k.get("asta", "pilum"), atras=.50, fuego=k.get("fuego", False)))]; return P, (fig if W_ else [])
NEW = {n[2:]: f for n, f in list(globals().items()) if n.startswith("A_")}
gym15.ACTS.update(NEW); act3.ACT.update(NEW); R3.SHOW |= set(NEW) | {"estoca", "slash", "mira", "recula", "exige"}


# ------------------------------------------------------------------ props
def escudo_tierra(rig, t, name="g1", asta_="pilum", bend=0.0, n=1):
    """a shield left on the ground with its javelin(s)"""
    c, nn, up = V(0, .05, 0), V(.05, 1, .42), V(.8, .1, -.2); R3.scutum(rig, c, nn, up, name); [clavado(rig, dict(clavado=dict(kind=asta_, p=(.1 - .4 * i, .2 + .3 * i), lado=-.5 + .9 * i, bend=bend, osc=0), _suelo=1.0), t, c, nn, up, name) for i in range(n)]
def blanco21(rig, t, name="s54", hits=(), bend=None):
    """the test target: a wooden shield on a stand; hits = [(time, x, y)]"""
    [rig.rod(V(x, 0, -.12), V(x * .6, .95, -.05), .016, (150, 108, 68), parts=2, bias=-.05) for x in (-.26, .26)]; rig.rod(V(-.2, .34, -.10), V(.2, .34, -.10), .014, (134, 94, 60), bias=-.05); c, nn, up = V(0, .60, 0), V(.28, .04, 1), V(0, 1, 0); R3.scutum(rig, c, nn, up, name)
    clavado(rig, dict(clavado=[dict(p=(x, y), at=a, cae=10, lado=.45, osc=.3, bend=bend or 0.0) for a, x, y in hits]), t, c, nn, up, name)
def lanzas_haz(rig, t, kinds=("pilum",) * 6, w=1.0):
    """javelins leaning on a rail"""
    n = len(kinds); [rig.rod(V(x, 0, 0), V(x, .74, 0), .018, (134, 92, 58)) for x in (-w / 2, w / 2)]; rig.rod(V(-w / 2, .70, 0), V(w / 2, .70, 0), .016, (160, 114, 72), bias=.01); [asta(rig, V(-w / 2 + w * (i + .5) / n, .0, .16), V(.03 * math.sin(i * 3), 1, -.14), kd, t, bias=.05) for i, kd in enumerate(kinds)]
def tumba21(rig, t):
    """an Iberian grave: urn, falcata bent, soliferreum folded into an eight, all in a pit"""
    rig.begin(-1); P = [V(.80 * math.cos(a) * (1 + .05 * math.sin(5 * a)), .02 + .28 * math.sin(a), 0) for a in np.linspace(0, 6.28, 30)]; rig.op_poly(P, (96, 72, 54), OUT, rig.lw * 1.6); rig.op_poly([p * .9 for p in P], (118, 88, 64)); rig.loft([(V(-.42, y, .1), V(r, 0, 0), V(0, 0, r)) for y, r in ((-.06, .07), (.04, .15), (.16, .16), (.26, .09), (.30, .11))], (206, 140, 92), n=20, k=2, depth=.3); rig.begin(.6); [rig.op_line([V(-.42 - r_, y, .2), V(-.42 + r_, y, .2)], (134, 50, 40), rig.lw * 2.4) for y, r_ in ((.06, .155), (.10, .162), (.20, .13))]
    Q = [V(.24 + .34 * math.sin(a), .06 + .17 * math.sin(2 * a), .1) for a in np.linspace(.25, 6.10, 60)]; rig.begin(.8); rig.op_line(Q, OUT, rig.h * .030); rig.op_line(Q, (132, 112, 100), rig.h * .018); e = Q[-1]; rig.op_poly([e, e + V(.05, .04, 0), e + V(.10, -.02, 0), e + V(.02, -.03, 0)], (146, 122, 108), OUT, rig.lw)
def A_recogep(k, t, s, wp):  # stoops for a pilum on the ground at `at` and rises with it
    a = k.get("at", .9); d = ez(seg(t, a - .5, a)); r = ez(seg(t, a + .15, a + .8)); q = d * (1 - r); return dict(R=L3(L3((.10, -.15, .56), (.30, -.10, .10), d), (.14, -.20, .66), r), fistR=t > a - .05, rd=(.7, .1, .3), L=L3((.10, .16, .54), (.05, .15, .52), r), lean=54 * q, hip=.476 - .13 * q, fR=(-.10, -.08, 0), fL=(.12, .08, 0), hp=10 * q, brow="focused", eyes="open", mouth="line"), ([("asta21", L3((.95, .25, .05), (.02, -.05, 1), r), dict(kind="pilum", atras=lerp(.5, .62, r)))] if t > a else [])
gym15.ACTS["recogep"] = A_recogep; act3.ACT["recogep"] = A_recogep
