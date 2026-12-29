# -*- coding: utf-8 -*-
"""v19 of EP019 «El río del Olvido»: standards of the maniple with wolf and boar, fasces, the caetra of the north, rods, a cup of the water of oblivion, patera; acts: flog, be flogged, snatch and carry the standard,
call by name, draw back from the water, drink from the hands, pour an offering, plant the standard; props: jar and acorn bread, tomb with lamps, merchant boat, chests. Imported by cast19 and dsl19."""
import math, random
import numpy as np
import act3, gym15, gym18, roma3 as R3
from act3 import V, unit, ground, ez, seg, L3, slab, OUT, lerp
from rig3 import mixc
from fig3 import WOOD, GOLD, RED, WHITE, BLACK, STEEL, STEEL_D, BRONZE
sh_ = gym18.sh_
R3.SHIELDS.update(gk1=dict(kind="round", w=.38, h=.38, c=(120, 80, 54), c2=(214, 184, 120), lus=2), gk2=dict(kind="round", w=.38, h=.38, c=(178, 142, 92), c2=(110, 46, 40), lus=3), gk3=dict(kind="round", w=.38, h=.38, c=(84, 72, 66), c2=(196, 160, 90), lus=1),
                  est19=dict(kind="round", w=.50, h=.50, c=(108, 100, 80), c2=(130, 122, 100), lus=1))
R3.POLES = R3.POLES + ("insignia", "insignia_j", "fasces", "vara19"); _pole = R3.pole
LOBO = [(-.095, -.005), (-.082, .032), (-.060, .044), (.028, .044), (.050, .070), (.058, .094), (.070, .074), (.108, .062), (.112, .048), (.078, .038), (.064, .012), (.064, -.052), (.046, -.052), (.038, -.004), (-.046, -.004), (-.052, -.052), (-.070, -.052), (-.070, .006), (-.110, -.032)]
JABA = [(-.092, .010), (-.080, .048), (-.040, .070), (.016, .074), (.052, .058), (.074, .070), (.074, .044), (.112, .014), (.106, .000), (.068, .000), (.050, -.012), (.050, -.050), (.032, -.050), (.026, -.014), (-.044, -.014), (-.050, -.050), (-.068, -.050), (-.070, -.006)]
def pole(rig, at, d, real, t, behind=.45, C=None, wind=1):
    d = unit(d); sd = unit(np.cross(d, rig.view)); u = rig.h
    if real in ("insignia", "insignia_j"):     # before 104 BC each legion had wolf, boar, horse, ox and eagle; here the maniple's pole with wreath, disc and beast
        top = at + d * max(.55, 1.34 - float(at[1])); rig.rod(at - d * min(.55, float(at[1]) * .95), top, .0105, (150, 108, 66), parts=4); L = unit(V(1, 0, .12)); rig.begin(rig.depth(top) + .05); br = (214, 166, 84)
        rig.op_line([top - d * .015 - L * .115, top - d * .015 + L * .115], OUT, u * .026); rig.op_line([top - d * .015 - L * .115, top - d * .015 + L * .115], rig.amb(br), u * .017)
        for s in (1, -1): a = top - d * .02 + L * s * .105; rig.op_line([a, a - d * .07 + L * .012 * math.sin(t * 4 + s), a - d * .15 + L * .022 * math.sin(t * 4 + s + .8)], (176, 40, 38), u * .016)
        p = top - d * .10; [rig.op_ell(p, u * r_, u * r_, c, OUT, rig.lw) for r_, c in ((.052, rig.amb((112, 134, 70))), (.034, rig.amb(br)), (.014, rig.amb(mixc(br, WHITE, .35))))]; q = top - d * .205; rig.op_ell(q, u * .030, u * .030, rig.amb(br), OUT, rig.lw)
        c = top + d * .050; P = [c + L * x * 1.25 + d * y * 1.25 for x, y in (LOBO if real == "insignia" else JABA)]; rig.op_poly(P, rig.amb(br), OUT, rig.lw * 1.3); rig.op_line([c + L * -.09 + d * .035, c + L * .02 + d * .04], mixc(br, WHITE, .45), rig.lw * 1.6); e = c + L * (.085 if real == "insignia" else .080) + d * (.075 if real == "insignia" else .046); rig.op_ell(e, u * .005, u * .005, (50, 34, 28))
        return top
    if real == "fasces":
        a, b = at - d * .30, at + d * .42
        for x in (-.024, -.012, 0, .012, .024): rig.rod(a + sd * x, b + sd * x, .0075, sh_((196, 156, 100), .9 + 4 * abs(x)), parts=1)
        rig.begin(rig.depth(at) + .02); [rig.op_line([a + d * y - sd * .036, a + d * y + sd * .036], (168, 40, 38), u * .016) for y in (.10, .24, .48, .62)]
        # inside the city the fasces carry no axe
        return b
    if real == "vara19": b = at + d * .62; rig.rod(at - d * .05, b, .0052, (150, 112, 72), parts=2); [rig.rod(at + sd * x, b + sd * x * 3, .0040, (170, 130, 84), parts=1) for x in (-.008, .008)]; return b
    return _pole(rig, at, d, real, t, behind, C, wind)
R3.pole = pole
_thing = R3.thing
def thing(rig, fig, o, nm, d, q, k, t):
    C = o["C"]; at = o["hR"]; c2 = (o["hR"] + o["hL"]) / 2; u = rig.h
    if nm == "patera19":
        b = at + V(0, .015, 0); rig.loft([(b + V(0, y, 0), V(r, 0, 0), V(0, 0, r)) for y, r in ((0, .025), (.012, .058), (.026, .070))], (214, 174, 90), n=18, k=2, depth=rig.depth(b) + .05)
        if q.get("v", 0) > .1: rig.begin(rig.depth(b) + .07); e = b + C.f * .07; rig.op_line([e + V(0, .01, 0), e + C.f * .02 - V(0, .10, 0), e + C.f * .025 - V(0, float(e[1]) - .03, 0)], (150, 36, 50, 220), u * .012)
        return True
    if nm == "agua19":
        rig.begin(rig.depth(c2) + .07); rig.op_ell(c2 + V(0, .02, 0), u * .040, u * .016, (190, 226, 236, 235), OUT, rig.lw * .6)
        for i in range(5): v = (t * 1.3 + i / 5) % 1; rig.op_ell(c2 + V(.03 * math.sin(i * 2.4), -.02 - .30 * v * v, .02), u * .006, u * .010, (180, 220, 234, int(230 * (1 - v))))
        return True
    if nm == "insig19": gym15; R3.pole(rig, at, unit(d), q.get("real", "insignia"), t, .5, C); return True
    if nm == "fardo19": rig.loft([(c2 + V(0, y, 0), V(r, 0, 0), V(0, 0, r)) for y, r in ((-.09, .07), (-.03, .11), (.05, .10), (.10, .04))], (186, 150, 104), n=16, k=2, depth=rig.depth(c2) + .06); rig.begin(rig.depth(c2) + .08); rig.op_line([c2 + V(-.10, .0, .1), c2 + V(.10, .0, .1)], (110, 76, 50), rig.lw * 2); return True
    return _thing(rig, fig, o, nm, d, q, k, t)
R3.thing = thing


# ------------------------------------------------------------------ acts
def A_azota(k, t, s, wp):     # raises the rods and strikes, again and again
    q = (t / 1.0 + s) % 1; e = ez(seg(q, 0, .5)); f = ez(seg(q, .55, .72)); return dict(R=L3(L3((.12, -.20, .70), (-.02, -.24, 1.02), e), (.32, -.10, .58), f), fistR=True, rd=(.5, 0, .8), L=(.14, .18, .58), fistL=True, lean=-3 * e + 15 * f, twist=-14 * e + 22 * f, hip=.468, fR=(-.10, -.08, 0), fL=(.12, .08, 0), brow="angry", mouth="grit"), [("insig19", L3(L3((.3, 0, 1), (-.5, 0, .8), e), (1, .1, -.25), f), dict(real="vara19"))]
def A_azotado(k, t, s, wp):   # on his knees, hands bound, the blow runs through him
    q = (t + .05) % 1; b = math.exp(-((q - .74) / .07) ** 2); P, W = act3.ACT["kneel"](k, t, s, None); P = dict(P); P.update(R=(.24, -.035, .60), L=(.24, .035, .60), fist=True, rd=(.8, .3, 0), ld=(.8, -.3, 0), lean=22 - 12 * b, hp=22 - 30 * b, eyes="closed", mouth="shout" if b > .3 else "grit", brow="sad", dirt=True); return P, []
def A_estandarte(k, t, s, wp):   # holds the standard high, both hands
    u = .012 * math.sin(t * 2.2 + s * 4); return dict(R=(.16, -.13, .80 + u), L=(.17, -.03, .60 + u), fist=True, rd=(.7, .4, .3), ld=(.6, -.6, .3), hip=.474, fR=(-.05, -.08, 0), fL=(.10, .08, 0), brow="focused", mouth="grim", hp=-3), [("insig19", (.06, .02, 1), dict(real=k.get("real", "insignia")))]
def A_alza(k, t, s, wp):      # lifts it over his head at `at`
    a = k.get("at", .3); e = ez(seg(t, a, a + .5)); u = .02 * math.sin(t * 3); return dict(R=L3((.16, -.13, .70), (.12, -.20, .98 + u), e), L=L3((.17, -.03, .56), (.10, .20, .62), e), fistR=True, rd=(.3, 0, 1), hip=.474, mouth="shout" if e > .5 else "grim", brow="focused", hp=-6 * e), [("insig19", (.08, -.02, 1), dict(real=k.get("real", "insignia")))]
def A_arrebata(k, t, s, wp):  # reaches out and tears the standard away at `at`
    a = k.get("at", .8); e = ez(seg(t, a - .45, a)); b = ez(seg(t, a + .02, a + .5)); P = dict(R=L3(L3((.08, -.16, .58), (.40, -.06, .72), e), (.15, -.15, .78), b), L=L3(L3((.08, .16, .58), (.38, .08, .58), e), (.17, -.02, .58), b), fist=True, rd=(.8, .2, .3), ld=(.8, -.2, .3), lean=16 * e * (1 - b) - 2 * b, fL=(.18 * e, .08, 0), fR=(-.12 * e, -.08, 0), hip=.468, brow="angry", mouth="grit"); return P, ([("insig19", (.05, .02, 1), dict(real=k.get("real", "insignia")))] if t >= a else [])
def A_suelta(k, t, s, wp):    # the bearer loses it at `at`
    a = k.get("at", .8); b = ez(seg(t, a, a + .5)); P = dict(R=L3((.18, -.08, .74), (.24, -.16, .70), b), L=L3((.18, .02, .56), (.22, .18, .68), b), fistR=t < a, fistL=t < a, rd=(.7, .2, .6), ld=(.7, -.2, .6), lean=6 * b, hip=.474, brow="worried" if t < a else "raised", eyes="wide", mouth="line" if t < a else "o"); return P, ([("insig19", (.04, .02, 1), dict(real=k.get("real", "insignia")))] if t < a else [])
def A_llama(k, t, s, wp):     # hand at the mouth, the other arm calls
    u = math.sin(t * 3.4 + s * 5); op = math.sin(t * 6.5 + s) > -.2; return dict(R=(.105, -.135, .850), rd=(.2, .3, .9), L=(.16 + .05 * u, .27, .86 + .09 * u), ld=(.6 - .5 * u, .1, 1), hip=.476, lean=4, hp=-6, mouth="shout" if op else "o", mouth_open=.9, brow="raised", eyes="wide"), []
def A_recula(k, t, s, wp):    # draws back from the water
    u = math.sin(t * 2.6 + s * 6); return dict(R=(.22, -.17, .70 + .02 * u), L=(.22, .17, .68 - .02 * u), rd=(.3, -.2, 1), ld=(.3, .2, 1), lean=-9 + 2 * u, hip=.462, fR=(-.17, -.08, 0), fL=(.08, .08, .015 * max(0, u)), brow="fear", eyes="wide", mouth="o" if u > .2 else "frown", hp=8, gaze=(0, -.5)), []
def A_bebe(k, t, s, wp):      # stoops, takes water in the hands and drinks; afterwards the face is empty
    q = ((t + s * 1.7) % 3.4) / 3.4 if k.get("at") is None else min(.99, seg(t, k["at"], k["at"] + 2.6)); a = ez(seg(q, 0, .25)); b = ez(seg(q, .30, .55)); c = ez(seg(q, .80, 1)); H_ = L3(L3(L3((.16, 0, .56), (.32, 0, .16), a), (.135, 0, .80), b), (.10, 0, .56), c); o = .035 + .05 * c
    return dict(R=(H_[0], -o, H_[2]), L=(H_[0], o, H_[2]), rd=(.5, .7, .4), ld=(.5, -.7, .4), lean=46 * a * (1 - b) + 2, hip=.474 - .09 * a * (1 - b), hp=14 * a * (1 - b) - 10 * b * (1 - c), eyes="closed" if .5 < q < .8 else "half" if q >= .8 else "open", mouth="o" if .5 < q < .78 else "line", brow="sad" if q < .8 else "raised"), ([("agua19", None, {})] if .22 < q < .82 else [])
def A_liba(k, t, s, wp):      # pours an offering from the patera
    a = k.get("at", .5); e = ez(seg(t, a, a + .5)); return dict(R=L3((.16, -.12, .64), (.27, -.10, .66), e), fistR=True, rd=(.6, .2, .5), L=(.14, .19, .74), ld=(.4, 0, 1), hp=12, hip=.476, brow="sad", mouth="line", eyes="half", lean=6 * e), [("patera19", None, dict(v=e))]
def A_planta(k, t, s, wp):    # drives the standard into the ground at `at`
    a = k.get("at", .6); e = ez(seg(t, a - .5, a - .12)); f = ez(seg(t, a - .10, a)); z = lerp(lerp(.70, .94, e), .72, f); return dict(R=(.17, -.10, z), L=(.17, .02, z - .20), fist=True, rd=(.7, .4, .3), ld=(.6, -.6, .3), lean=-4 * e + 9 * f, hip=.478 - .03 * f, fR=(-.08, -.09, 0), fL=(.12, .09, 0), brow="focused", mouth="grit" if f < 1 else "grim"), [("insig19", (.02, .0, 1), dict(real=k.get("real", "insignia")))]
def A_abraza(k, t, s, wp): u = .01 * math.sin(t * 2); return dict(R=(.20, .07, .70 + u), L=(.20, -.07, .66 + u), rd=(.1, 1, 0), ld=(.1, -1, 0), fist=True, hp=14, hr=8, eyes="closed", brow="sad", mouth="line", hip=.474), [("fardo19", None, {})] if k.get("bulto", True) else []
def A_olvida(k, t, s, wp):    # the look is lost, a hand rises to the temple
    u = math.sin(t * 1.3 + s * 5); return dict(R=(.10, -.10, .90 + .006 * u), rd=(-.2, .5, .9), L=(.05, .17, .50), hr=8 + 4 * u, hp=2, eyes="half", brow="raised", mouth="o" if u > 0 else "line", gaze=(.5 * u, .4), hip=.476, roll=2 * u), []
NEW = {n[2:]: f for n, f in list(globals().items()) if n.startswith("A_")}
gym15.ACTS.update(NEW); act3.ACT.update(NEW)


# ------------------------------------------------------------------ props
def cesta19(rig, t, kind="bellota"):
    """basket of acorns with flat loaves; or a jar of butter with bowls of beer"""
    if kind == "bellota":
        rig.loft([(V(0, y, 0), V(r, 0, 0), V(0, 0, r)) for y, r in ((0, .20), (.10, .26), (.20, .28))], (176, 134, 84), n=22, k=2, depth=.1); r = random.Random(3); rig.begin(.4)
        for i in range(34): a, q = r.uniform(0, 6.28), r.uniform(0, .23); p = V(q * math.cos(a), .22 + .07 * (1 - q / .23) + .01 * r.random(), q * math.sin(a) * .6); rig.op_ell(p, rig.h * .017, rig.h * .024, sh_((150, 98, 50), r.uniform(.85, 1.2)), OUT, rig.lw * .6); rig.op_ell(p + V(0, .014, 0), rig.h * .017, rig.h * .010, (104, 82, 56))
        for i, x in enumerate((-.42, .42)): rig.begin(.5); rig.op_ell(V(x, .05, .1), rig.h * .14, rig.h * .055, (150, 108, 66), OUT, rig.lw * 1.2); rig.op_ell(V(x, .075, .1), rig.h * .11, rig.h * .034, (180, 134, 84)); [rig.op_line([V(x - .06 + j * .05, .095, .1), V(x - .03 + j * .05, .055, .1)], (110, 74, 44), rig.lw) for j in range(3)]
    else:
        rig.loft([(V(0, y, 0), V(r, 0, 0), V(0, 0, r)) for y, r in ((0, .12), (.10, .20), (.24, .21), (.34, .13), (.40, .15))], (150, 96, 66), n=22, k=2, depth=.1); rig.begin(.4); rig.op_ell(V(0, .405, 0), rig.h * .14, rig.h * .05, (244, 230, 170), OUT, rig.lw); rig.op_ell(V(-.02, .43, 0), rig.h * .08, rig.h * .034, (252, 242, 196))
        for x in (-.42, .42): rig.loft([(V(x, y, .05), V(r, 0, 0), V(0, 0, r)) for y, r in ((0, .06), (.05, .12), (.12, .14))], (120, 84, 58), n=18, k=2, depth=.3); rig.begin(.6); rig.op_ell(V(x, .125, .05), rig.h * .125, rig.h * .040, (214, 160, 70), OUT, rig.lw); [rig.op_ell(V(x + dx, .135, .05), rig.h * .03, rig.h * .014, (250, 240, 214)) for dx in (-.05, .02, .06)]
def tumba19(rig, t):
    """funeral altar with lamps and garland"""
    slab(rig, V(0, 0, 0), 1.0, .12, .6, (170, 162, 148)); slab(rig, V(0, .12, 0), .78, .74, .46, (206, 198, 182), bias=.03); slab(rig, V(0, .86, 0), .92, .10, .56, (186, 178, 162), bias=.06); rig.begin(4); [rig.op_line([V(-.24, y, .25), V(.24, y, .25)], (120, 110, 100), rig.lw * 1.3) for y in (.62, .54, .46)]
    P = [V(-.34 + .68 * i / 12, .80 - .12 * math.sin(i / 12 * math.pi), .26) for i in range(13)]; rig.op_line(P, OUT, rig.h * .05); rig.op_line(P, (98, 124, 66), rig.h * .036); [rig.op_ell(p, rig.h * .013, rig.h * .013, (190, 60, 60)) for p in P[1::3]]
    for i, x in enumerate((-.32, .32)): rig.op_ell(V(x, .985, .1), rig.h * .05, rig.h * .020, (176, 104, 64), OUT, rig.lw); f = .07 + .012 * math.sin(t * 9 + i * 2); [rig.op_poly([V(x - .022 * q, .99, .1), V(x + .008 * math.sin(t * 7 + i), .99 + f * q, .1), V(x + .022 * q, .99, .1)], c, None) for q, c in ((1, (244, 140, 50, 235)), (.55, (255, 230, 140, 240)))]
def barco19(rig, t, c=(140, 92, 58), vela=(234, 222, 192), carga=True):
    """river trader with a square sail, jars and sacks; bobs"""
    b = .012 * math.sin(t * 1.4); q = lambda x, y, z=0: V(x, y + b + .010 * x * math.sin(t * 1.1), z); rig.rod(q(.06, .20), q(.06, 1.46), .020, (112, 78, 52), parts=2, bias=-.2); sw = .05 * math.sin(t * .9); rig.begin(-.1); P = [q(-.44, 1.34), q(.56, 1.34), q(.52 + sw, .92), q(.50 + sw, .52), q(.06 + sw, .46), q(-.38 + sw, .52), q(-.42 + sw, .92)]; rig.op_poly(P, vela, OUT, rig.lw * 1.4); [rig.op_line([q(x, 1.33), q(x * .92 + sw, .50)], sh_(vela, .82), rig.lw) for x in (-.2, .06, .32)]; rig.op_line([q(-.48, 1.35), q(.60, 1.35)], OUT, rig.h * .028); rig.op_line([q(-.48, 1.35), q(.60, 1.35)], (130, 92, 60), rig.h * .018)
    if carga: [rig.op_ell(q(x, .30, .1), rig.h * .055, rig.h * .095, (196, 118, 76) if i % 2 else (190, 160, 110), OUT, rig.lw) for i, x in enumerate((-.42, -.30, -.18, .24, .36, .48))]
    H_ = [q(-.92, .42), q(-.80, .24), q(-.4, .20), q(.4, .20), q(.80, .26), q(.96, .50), q(.80, .10), q(.55, -.02), q(-.55, -.02), q(-.78, .08)]; rig.begin(.3); rig.op_poly(H_, c, OUT, rig.lw * 1.6); [rig.op_line([q(-.78 + .04 * j, .17 - .06 * j), q(.80 - .05 * j, .18 - .06 * j)], sh_(c, .72), rig.lw * 1.1) for j in range(3)]; rig.op_line([q(-.84, .26), q(-.4, .215), q(.4, .215), q(.84, .29)], sh_(c, 1.3), rig.lw * 3)
def arcones19(rig, t, n=3):
    """what Rome takes: chests of coin, sacks of grain, jars"""
    for i in range(n): x = (i - (n - 1) / 2) * .56; slab(rig, V(x, 0, 0), .46, .26, .30, (150, 100, 62), bias=i * .02); slab(rig, V(x, .26, 0), .48, .06, .32, (120, 76, 48), bias=.05 + i * .02); rig.begin(1 + i); r = random.Random(i); [rig.op_ell(V(x + r.uniform(-.18, .18), .34 + r.uniform(0, .06), .08), rig.h * .026, rig.h * .016, (226, 188, 92) if j % 3 else (206, 210, 216), OUT, rig.lw * .7) for j in range(16)]
def insignia_clavada(rig, t, real="insignia", at=None): R3.pole(rig, V(0, .55, 0), V(.02, 1, 0), real, t, .5)
