# -*- coding: utf-8 -*-
"""v15 — the training ground: the post, the wooden horse, the pack, the bow, oath, tattoo, trades; called from act3 after roma3"""
import math
import numpy as np
from rig3 import V, unit, OUT, mixc, clamp, ground, Frame
from fig3 import STEEL, STEEL_D, BRONZE, GOLD, WOOD, LEATHER, WHITE, BLACK, RED
import roma3 as R3
from act3 import ez, seg, L3, lerp
WK = (206, 168, 104)
R3.SHIELDS.update(mimbre=dict(kind="round", w=.56, h=.56, c=WK, c2=(150, 106, 60), weave=True), s120=dict(kind="rect", w=.38, h=.62, c=(170, 38, 34), c2=GOLD, wings=True), murm=dict(kind="rect", w=.38, h=.60, c=(40, 84, 110), c2=GOLD), tracio=dict(kind="rect", w=.30, h=.32, c=(150, 60, 44), c2=GOLD))
R3.BLADES = R3.BLADES + ("madera", "cuchilla"); R3.POLES = R3.POLES + ("cana", "pesada")


# ------------------------------------------------------------------ acts
def A_palo(k, t, s, wp):      # blows at the post: head, face, flank, legs; the shield never drops
    per = k.get("per", .95); q = t + k.get("off", 0); n = int(q / per) % 4; u = (q % per) / per; e = ez(seg(u, .22, .42)) * (1 - ez(seg(u, .55, .85))); z = (.92, .80, .58, .36)[n]; lo = n == 3; sd = n == 2
    return dict(hip=.455 - (.07 if lo else .02) * e, lean=8 + (16 if lo else 9) * e, fR=(-.15, -.075, 0, -26), fL=(.12 + .07 * e, .06, .02 * math.sin(math.pi * seg(u, .2, .42))), hf=.04 * e, L=(.18, .07, .60), R=L3((.03, -.20, .62), (.30, (-.22 if sd else -.10) + (.14 * e if sd else 0), z), e), fist=True, rd=(1, .5 if sd else .1, (z - .6) * .6), twist=-16 + 32 * e, brow="angry", mouth="shout" if .25 < u < .55 else "grit", sweat=k.get("sweat", True)), [(wp or "xiphos", (1, .55 if sd else .05, (z - .62) * .7), {})]
def A_arco(k, t, s, wp):      # draws, holds, looses every per seconds
    per = k.get("per", 2.6); at = k.get("at"); u = ((t + k.get("off", s * per)) % per) / per if at is None else clamp((t - at) / per + .62, 0, 1.2); p = ez(seg(u, .12, .45)) * (1 - seg(u, .62, .64)); return dict(hip=.468, fR=(-.12, -.07, 0, -40), fL=(.11, .06, 0), L=(.31, .07, .79), ld=(1, .1, .05), fist=True, R=L3((.20, .02, .74), (.02, -.10, .83), p), rd=(1, .3, 0), elbowR=1.0, twist=-34, hipyaw=-18, hy=30, lean=-2, eyes="squint", brow="focused", mouth="line"), [("arco", None, dict(p=p, arrow=u < .63 or u > .9))]
def A_jura(k, t, s, wp): e = ez(seg(t, k.get("at", .1), k.get("at", .1) + .5)); m = math.sin(t * 12 + s * 5) > -.2; return dict(R=L3((.04, -.15, .50), (.13, -.21, .96), e), rd=(.15, 0, 1), L=(.085, .02, .64), ld=(.2, -1, .2), hip=.480, hp=-5, brow="focused", mouth="talk" if m and e > .7 and k.get("say", True) else "line"), []
def A_manos(k, t, s, wp): e = ez(seg(t, k.get("at", .2), k.get("at", .2) + .5)); u = math.sin(t * 1.5); return dict(R=L3((.04, -.15, .50), (.26, -.085, .645 + .006 * u), e), L=L3((.04, .15, .50), (.26, .085, .645 - .006 * u), e), rd=(.9, 0, .3), ld=(.9, 0, .3), hp=16 * e, eyes="half" if k.get("down", True) else "open", hip=.477, brow="worried", mouth="line"), []
def A_mira(k, t, s, wp): u = math.sin(t * 1.4 + s); return dict(lean=14 + 2 * u, R=(.25, -.10, .62), L=(.25, .08, .60), rd=(.9, .3, -.1), ld=(.9, -.3, 0), hp=14, hip=.472, eyes="half", brow="focused", mouth="line"), []
def A_frio(k, t, s, wp): u = math.sin(t * 34) * .004; return dict(R=(.10, .09 + u, .66), L=(.11, -.09 - u, .70), rd=(.1, 1, .2), ld=(.1, -1, .2), lean=8, hp=10, roll=u * 120, hip=.462, eyes="squint", brow="worried", mouth="grit"), []
def A_sudor(k, t, s, wp): e = ez(seg((t / 3.0 + s) % 1, .1, .25)) * (1 - ez(seg((t / 3.0 + s) % 1, .6, .75))); return dict(R=L3((.08, -.15, .52), (.12, -.04 - .06 * math.sin(t * 3), .92), e), rd=(0, 1, .2), L=(.05, .15, .50), hip=.465 + .006 * math.sin(t * 5), lean=8, mouth="open", brow="worried", eyes="half", sweat=True), []
def A_arar(k, t, s, wp): u = math.sin(t * 2.4 + s); return dict(R=(.25, -.11, .56 + .01 * u), L=(.25, .11, .56 - .01 * u), fist=True, rd=(.8, 0, -.5), ld=(.8, 0, -.5), lean=22, hip=.452, fR=(-.14 + .04 * u, -.06, 0), fL=(.10 - .04 * u, .06, 0), hp=-6, brow="focused", mouth="grim"), []
def A_tajo(k, t, s, wp):      # the big cut that leaves the body open
    a = k.get("at"); per = k.get("per", 2.2); u = ((t + k.get("off", 0)) % per) / per if a is None else clamp((t - a) / per + .5); c = ez(seg(u, .05, .38)) * (1 - ez(seg(u, .46, .58))); e = ez(seg(u, .46, .60)) * (1 - ez(seg(u, .8, 1))); return dict(R=L3(L3((.14, -.18, .64), (-.03, -.20, 1.08), c), (.27, .06, .58), e), fistR=True, rd=L3((.6, .1, .8), (-.4, 0, 1), c), L=(-.06 * c + .10, .26 + .04 * c, .70 + .1 * c), lean=-12 * c + 15 * e, twist=-26 * c + 24 * e, hip=.465, fR=(-.13, -.07, 0, -20), fL=(.11, .06, 0), brow="angry", mouth="scream" if c > .5 or e > .3 else "grit", eyes="wide"), [(wp or "xiphos", L3(L3((.6, .1, .7), (-.35, 0, 1), c), (.9, .5, -.3), e), {})]
def A_punta(k, t, s, wp): return R3.A_rstab(dict(k, per=k.get("per", 2.0)), t, s, wp)
def A_sentado(k, t, s, wp): return dict(hip=.30, fR=(.22, -.10, 0), fL=(.20, .12, 0), R=(.16, -.08, .50), L=(.16, .08, .50), fist=False, hp=8, lean=6, mouth=k.get("mouth", "line")), []
def A_lleva(k, t, s, wp): return dict(R=(.23, -.09, .66), L=(.23, .09, .66), fist=True, hip=.476, hp=3 * math.sin(t * 1.1)), [(k.get("item", "bandeja"), None, {})]
def A_muestra(k, t, s, wp): e = ez(seg(t, .1, .5)); return dict(R=L3((.08, -.15, .54), (.22, -.17, .78 + .01 * math.sin(t * 2)), e), fistR=True, rd=(.4, 0, 1), L=(.04, .15, .50), hip=.478), [(k.get("item", "copa"), None, {})]
ACTS = {n[2:]: f for n, f in list(globals().items()) if n.startswith("A_")}
R3.SHOW |= {"palo", "punta", "jura", "sudor"}


_blade, _pole, _thing, _scutum = R3.blade, R3.pole, R3.thing, R3.scutum
def blade(rig, at, d, real, side=None):
    if real == "madera": d = unit(d); sd = unit(np.cross(d, rig.view)); e = at + d * .42; c = (196, 148, 92); rig.plate([at + sd * .019, at + d * .34 + sd * .020, e, at + d * .34 - sd * .020, at - sd * .019], c, w=1.0, nrm=rig.view, bias=.006); rig.begin(rig.depth(at) + .012); rig.op_line([at + d * .04, at + d * .34], mixc(c, BLACK, .3), rig.lw * .8); rig.rod(at - sd * .045, at + sd * .045, .011, (150, 106, 64), bias=.008); rig.rod(at - d * .075, at, .012, (150, 106, 64), bias=.007); return
    if real == "cuchilla": d = unit(d); sd = unit(np.cross(d, rig.view)); rig.plate([at + d * .03 + sd * .012, at + d * .22 + sd * .012, at + d * .22 - sd * .06, at + d * .05 - sd * .06], STEEL, w=.9, nrm=rig.view, bias=.006); rig.rod(at - d * .05, at + d * .04, .011, WOOD, bias=.007); return
    return _blade(rig, at, d, real, side)
def pole(rig, at, d, real, t, behind=.45, C=None, wind=1):
    if real == "cana": d = unit(d); b = at + d * .95; rig.rod(at - d * .15, b, .0075, (170, 130, 76), parts=3, taper=.5); rig.begin(rig.depth(b) + .02); e = b - V(0, .62 + .02 * math.sin(t * 2), 0); rig.op_line([b, e], (90, 80, 80), rig.lw * .9); rig.op_poly([e + V(-.03, 0, 0), e + V(0, .018, 0), e + V(.045, 0, 0), e + V(.07, .02, 0), e + V(.07, -.02, 0), e + V(.045, 0, 0), e + V(0, -.018, 0)], (150, 170, 180), OUT, rig.lw); return b
    if real == "pesada": d = unit(d); sd = unit(np.cross(d, rig.view)); a, b = at - d * .50, at + d * .62; rig.rod(a, b, .0135, (176, 130, 80), parts=4); rig.plate([b + d * .09, b + sd * .016, b - sd * .016], (150, 106, 64), w=.8, bias=.004, nrm=rig.view); return b
    return _pole(rig, at, d, real, t, behind, C, wind)
def scutum(rig, c, n, up, name, scale=1.0):
    _scutum(rig, c, n, up, name, scale); q = R3.SHIELDS[name]
    if q.get("weave"):
        n = unit(n); f = float(np.dot(n, rig.view)); 
        if abs(f) < .05: return
        up = unit(up - n * float(np.dot(up, n))); s = np.cross(up, n); r = q["w"] / 2 * scale; o = n * (.004 if f > 0 else -.02); rig.begin(rig.depth(c) + .05 * f + .012)
        for k in (.28, .44, .60, .76, .90): rig.op_line([c + o + (s * math.cos(a) + up * math.sin(a)) * r * k for a in np.linspace(0, 6.283, 26)], (150, 106, 60), rig.lw * 1.2)
        for i in range(14): a = i * math.pi / 7; rig.op_line([c + o + (s * math.cos(a) + up * math.sin(a)) * r * .20, c + o + (s * math.cos(a) + up * math.sin(a)) * r * .97], (132, 92, 52), rig.lw)
def thing(rig, fig, o, nm, d, q, k, t):
    C = o["C"]; at = o["hR"]; u = rig.h; c2 = (o["hR"] + o["hL"]) / 2 + C.vec(.04, 0, .02)
    if nm == "arco":
        L = o["hL"]; p = q.get("p", 0); up = unit(V(0, 1, 0)); fw = unit(L - o["head"] * 0 - o["chest"] + V(0, 0, 0)); fw = unit(V(fw[0], 0.0, fw[2])); pts = [L + up * v * .40 - fw * (.11 * abs(v) ** 1.7 * (1 + .9 * p)) for v in np.linspace(-1, 1, 13)]; rig.begin(rig.depth(L) + .03); rig.op_line(pts, OUT, u * .019); rig.op_line(pts, (164, 110, 62), u * .011); st = at if p > .03 else (pts[0] + pts[-1]) / 2; rig.op_line([pts[0], st, pts[-1]], (236, 228, 206), max(1, rig.lw * .8))
        if q.get("arrow", True) and p > .02: rig.rod(at, L + fw * .10, .0042, (190, 160, 110), bias=.04); e = L + fw * .13; rig.plate([e + fw * .02, e + up * .010, e - up * .010], STEEL, w=.6, bias=.045, nrm=rig.view)
        return True
    if nm == "copa": b = at + V(0, .01, 0); rig.loft([(b + V(0, y, 0), V(r, 0, 0), V(0, 0, r)) for y, r in ((-.02, .030), (0, .012), (.04, .010), (.06, .040), (.12, .052))], (226, 184, 84), n=16, k=2, depth=rig.depth(b) + .05); return True
    if nm == "jaula": b = at - V(0, .05, 0); rig.begin(rig.depth(b) + .05); R_ = .075; rig.op_line([at, b], OUT, rig.lw * 2); [rig.op_line([b + V(x * R_, 0, 0), b + V(x * R_ * 1.15, -.17, 0)], (150, 106, 60), rig.lw * 1.5) for x in (-1, -.5, 0, .5, 1)]; [rig.op_line([b + V(-R_ * 1.1, y, 0), b + V(R_ * 1.1, y, 0)], (120, 84, 50), rig.lw * 2) for y in (0, -.17)]; rig.op_ell(b - V(0, .10, 0), u * .030, u * .022, (206, 120, 60), OUT, rig.lw * .8); rig.op_ell(b - V(-.028, .080, 0), u * .015, u * .014, (206, 120, 60), OUT, rig.lw * .7); return True
    if nm == "bandeja": G = Frame(c2, C.f, C.l, V(0, 1, 0)); P = lambda f, l, w: G(f, l, w); rig.plate([P(-.08, -.16, 0), P(.10, -.16, 0), P(.10, .16, 0), P(-.08, .16, 0)], (170, 120, 74), bias=.05, nrm=V(0, 1, 0)); rig.begin(rig.depth(c2) + .07); [(rig.op_ell(P(.02 + .03 * (i % 2), -.12 + i * .06, .018), u * .030, u * .020, (222, 166, 92), OUT, rig.lw * .8), rig.op_ell(P(.02 + .03 * (i % 2), -.12 + i * .06, .030), u * .009, u * .008, (190, 50, 50))) for i in range(5)]; return True
    if nm == "tela": w_ = C.l * .20; rig.begin(rig.depth(c2) + .05); n = 8; P = [[c2 - w_ + w_ * 2 * i / n - V(0, .05 * j + .006 * math.sin(i * 1.2 + t * 2), 0) for i in range(n + 1)] for j in range(7)]; ed = P[0] + [P[j][n] for j in range(7)] + P[6][::-1] + [P[j][0] for j in range(6, -1, -1)]; rig.op_line(ed, OUT, rig.lw * 2); [rig.op_poly(P[j] + P[j + 1][::-1], rig.amb(((150, 84, 110), (226, 206, 170))[j % 2])) for j in range(6)]; return True
    if nm == "arreo": b = at - V(0, .02, 0); rig.begin(rig.depth(b) + .05); P = [b + V(-.10 + .20 * i / 8, -.10 * math.sin(math.pi * i / 8), 0) for i in range(9)]; rig.op_line(P, OUT, u * .020); rig.op_line(P, (134, 70, 44), u * .012); [rig.op_ell(p, u * .016, u * .016, rig.amb(GOLD), OUT, rig.lw * .7) for p in P[1::2]]; return True
    if nm == "cebada": rig.tube([c2 - C.l * .10, c2, c2 + C.l * .10], (.05, .078, .05), (186, 152, 96), bias=.05); rig.begin(rig.depth(c2) + .14); [rig.op_line([c2 + V(x, .05, .05), c2 + V(x * 1.6, .15, .05)], (206, 176, 96), rig.lw * 2.4) for x in (-.06, -.03, 0, .03, .06)]; return True
    return _thing(rig, fig, o, nm, d, q, k, t)
R3.blade, R3.pole, R3.thing, R3.scutum = blade, pole, thing, scutum


# ------------------------------------------------------------------ the pack of Josephus: saw, basket, pick, axe, strap, hook, three days of food
class pack:
    def __init__(self, shield="s120"): self.shield = shield
    def __call__(self, rig, o, t):
        shield = self.shield
        C = o["C"]; a, b = C(.17, .135, .06), C(-.15, .150, .66); rig.rod(a, b, .0100, WOOD, parts=3, bias=.02); d = unit(b - a); x = C.l; rig.rod(b - d * .05 - x * .13, b - d * .05 + x * .13, .009, WOOD, bias=-.01); m = b - d * .10
        rig.tube([m - V(0, .04, 0) - x * .09, m - V(0, .06, 0), m - V(0, .04, 0) + x * .09], (.045, .062, .045), (150, 108, 70), bias=-.03); rig.tube([m - V(0, .16, 0) + x * .06, m - V(0, .25, 0) + x * .06], (.050, .040), (196, 150, 92), bias=-.035, k=1); rig.begin(rig.depth(m) - .02); p = b - d * .03 - x * .12; rig.op_ell(p - V(0, .06, 0), rig.h * .040, rig.h * .040, (176, 130, 70), OUT, rig.lw)
        rig.rod(b - d * .20 + x * .05, b + d * .12 + x * .07, .008, (134, 94, 58), bias=-.03); e = b + d * .12 + x * .07; rig.plate([e, e + x * .10 - d * .03, e + x * .10 + d * .02, e + d * .02], STEEL, bias=-.025, nrm=rig.view); rig.plate([e, e - x * .09 - d * .01, e + d * .015], STEEL_D, bias=-.025, nrm=rig.view)
        if shield: scutum(rig, C(-.135, -.045, .09), -C.f + C.l * -.15, V(0, 1, 0), shield, .92)


# ------------------------------------------------------------------ equipment of the ground
def post15(rig, t, hits=None):
    """oak post, six feet above the ground (Vegetius I 11)"""
    sh = 0.0
    for h_ in (hits or []): 
        if 0 <= t - h_ < .35: sh = .012 * math.sin((t - h_) * 60) * math.exp(-(t - h_) * 9)
    rig.tube([V(0, 0, 0), V(sh * .5, .5, 0), V(sh, .985, 0)], (.055, .052, .048), (150, 108, 68), n=14, k=2); rig.begin(.06); [rig.op_line([V(-.035 + sh * y, y, .05), V(.030 + sh * y, y - .03, .05)], (96, 66, 44), rig.lw * 1.8) for y in (.90, .82, .79, .62, .58, .34, .30)]; rig.op_poly([V(math.cos(a) * .12, .012, math.sin(a) * .10) for a in np.linspace(0, 6.28, 14)], (140, 112, 78), OUT, rig.lw * .7)
def horse15(rig, t, psi=20):
    """wooden horse for vaulting (Vegetius I 18)"""
    G = ground(psi); c = (170, 124, 78)
    for f in (-.34, .34):
        for s in (1, -1): rig.rod(G(f, s * .10, .66), G(f * 1.15, s * .22, 0), .028, (134, 94, 58), parts=2)
    q = rig.tube([G(-.50, 0, .72), G(0, 0, .70), G(.48, 0, .73)], (.13, .145, .125), c, n=18, k=3); [q.line([(a, v) for a in range(-180, 181, 15)], (100, 70, 46), rig.lw * 1.4) for v in (.22, .5, .78)]; rig.tube([G(.46, 0, .78), G(.62, 0, 1.02), G(.80, 0, 1.00)], (.07, .060, .045), c, n=12); rig.begin(rig.depth(G(.7, 0, 1.05)) + .03); rig.op_ell(G(.68, .05, 1.04), rig.h * .012, rig.h * .012, (40, 30, 28))
def oxen15(rig, t, psi=60):
    """a yoke of two oxen with the plough"""
    G = ground(psi)
    for s in (1, -1):
        o = G(.30, s * .24, 0); B = Frame(o, G.f, G.l, G.u); c = (176, 120, 76) if s > 0 else (206, 180, 140); w = math.sin(t * 3.2 + s)
        for f in (-.38, .30):
            for l in (1, -1): k = .07 * math.sin(t * 3.2 + f * 5 + l * 1.6 + s); rig.tube([B(f, l * .09, .42), B(f + k * .5, l * .09, .20), B(f + k, l * .09, .01)], (.060, .040, .034), mixc(c, BLACK, .12), n=10, k=2)
        rig.loft([(B(f, 0, u_), B.u * a, B.l * b) for f, u_, a, b in ((-.50, .58, .06, .05), (-.42, .56, .17, .14), (0, .54, .19, .165), (.34, .58, .18, .14), (.46, .60, .10, .09))], c, n=20, k=3); h_ = B(.62, 0, .60 + .015 * w); rig.tube([B(.42, 0, .62), h_], (.10, .085), c, n=12); rig.tube([h_, h_ + G.f * .12 - G.u * .07], (.082, .050), c, n=12, bias=.03)
        for l in (1, -1): rig.tube([h_ + G.l * l * .05 + G.u * .05, h_ + G.l * l * .15 + G.u * .08, h_ + G.l * l * .17 + G.u * .17], (.018, .014, .004), (236, 226, 200), n=8, bias=.04); rig.begin(rig.depth(h_) + .09); rig.op_ell(h_ + G.f * .08 + G.l * l * .05 + G.u * .02, rig.h * .010, rig.h * .010, (30, 22, 20)) if float(np.dot(G.f * .6 + G.l * l, rig.view)) > .2 else None
    rig.rod(G(.80, -.40, .72), G(.80, .40, .72), .022, WOOD, parts=3, bias=.06); rig.rod(G(.80, 0, .70), G(-.62, 0, .22), .016, WOOD, parts=4); rig.rod(G(-.45, 0, .02), G(-.98, 0, .58), .016, WOOD, parts=2); rig.plate([G(-.40, 0, -.02), G(-.60, .03, .14), G(-.66, -.03, .02)], STEEL_D)
def goat15(rig, t, psi=60, c=(226, 218, 200), seed=0.0):
    G = ground(psi); nod = .05 * math.sin(t * 1.8 + seed * 7)
    for f in (-.16, .15):
        for l in (1, -1): rig.rod(G(f, l * .05, .24), G(f + .02 * math.sin(t * 3 + f * 9 + l), l * .05, 0), .016, mixc(c, BLACK, .2))
    rig.loft([(G(f, 0, u_), G.u * a, G.l * b) for f, u_, a, b in ((-.25, .33, .04, .03), (-.18, .32, .10, .08), (.05, .31, .11, .09), (.20, .34, .08, .065))], c, n=16, k=3); h = G(.30, 0, .46 - nod); rig.tube([G(.18, 0, .36), h], (.055, .042), c, n=10); rig.tube([h, h + G.f * .09 - G.u * .045], (.046, .025), c, n=10, bias=.03); [rig.tube([h + G.l * l * .02 + G.u * .03, h + G.l * l * .04 + G.u * .11 - G.f * .03, h + G.l * l * .06 + G.u * .14 - G.f * .09], (.012, .010, .003), (120, 100, 80), n=6, bias=.04) for l in (1, -1)]; rig.begin(rig.depth(h) + .07); rig.op_ell(h + G.f * .03 + G.l * .035 + G.u * .012, rig.h * .007, rig.h * .007, (30, 22, 20))
