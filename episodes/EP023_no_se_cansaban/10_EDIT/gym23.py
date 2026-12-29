# -*- coding: utf-8 -*-
"""v23 gym of EP023 «No se cansaban»: how a body gets tired and how it rests — panting with the hands on the knees, arms that float up after a load, the general's hand in a toothless mouth, crooked limbs, the vine-stick that breaks,
soldiers who laugh and point, sour drink, stirring the pot, big stones laid on a wall, letters cut in stone; props: shopping bags, bowls of wheat and barley, posca, chisel, the wagon of the camp prefect, the column of Lambaesis. Imported after gym22/cast22."""
import math, random
import numpy as np
import act3, gym15, gym22
import roma3 as R3
from act3 import ez, seg, L3, lerp, slab
from rig3 import V, unit, mixc, ground
from fig3 import STEEL, BRONZE, GOLD, WHITE, BLACK, RED, WOOD, LEATHER
OUT = R3.OUT; PIEDRA = (176, 164, 144)
R3.POLES = R3.POLES + ("jboton23",)

_pole = R3.pole
def pole(rig, at, d, real, t, behind=.45, C=None, wind=1):
    if real == "jboton23":      # training javelin: wood only, a leather button on the point (Polybius 10, 20)
        d = unit(d); a, b = at - d * .46, at + d * .52; rig.rod(a, b, .0105, (190, 146, 92), parts=4); rig.begin(rig.depth(b) + .02); rig.op_ell(b, rig.h * .024, rig.h * .024, (150, 92, 58), OUT, rig.lw * 1.2); return b
    return _pole(rig, at, d, real, t, behind, C, wind)
R3.pole = pole
_thing = R3.thing
def thing(rig, fig, o, nm, d, q, k, t):
    C = o["C"]; at = o["hR"]; u = rig.h; c2 = (o["hR"] + o["hL"]) / 2 + C.vec(.03, 0, .02)
    if nm == "bolsas23":        # shopping bags, one in each hand
        for h_, col in ((o["hR"], (226, 214, 190)), (o["hL"], (120, 160, 130))):
            sw = .012 * math.sin(t * 2.6 + h_[2] * 9); rig.begin(rig.depth(h_) + .04); [rig.op_line([h_ + V(a, 0, 0), h_ + V(a * 2.2 + sw, -.07, 0)], OUT, rig.lw * 2) for a in (-.02, .02)]; P = [h_ + V(-.075 + sw, -.07, 0), h_ + V(.075 + sw, -.07, 0), h_ + V(.090 + sw * 2, -.27, 0), h_ + V(-.090 + sw * 2, -.27, 0)]; rig.op_poly(P, rig.amb(col), OUT, rig.lw * 1.5); [rig.op_ell(h_ + V(a + sw, -.068, 0), u * .024, u * .020, rig.amb(c_), OUT, rig.lw) for a, c_ in ((-.045, (206, 90, 60)), (0, (236, 180, 70)), (.045, (130, 160, 70)))]
        return True
    if nm == "cuenco23":        # a bowl of porridge or grain; col = wheat or barley
        c = o["hL"] + V(0, .012, 0) + C.vec(.03, -.01, 0); rig.loft([(c + V(0, y, 0), V(r, 0, 0), V(0, 0, r)) for y, r in ((-.030, .024), (-.010, .052), (.025, .066))], (166, 104, 66), n=16, k=2, depth=rig.depth(c) + .05); rig.begin(rig.depth(c) + .09); rig.op_ell(c + V(0, .025, 0), u * .062, u * .022, rig.amb(q.get("col", (232, 196, 116))), OUT, rig.lw); [rig.op_ell(c + V(.036 * math.cos(i * 2.1), .029 + .004 * math.sin(i * 3), 0), u * .006, u * .004, rig.amb(q.get("c2", (250, 226, 160)))) for i in range(7)]
        if q.get("vapor", True): [rig.op_line([c + V(a + .010 * math.sin(t * 3 + a * 60 + j), .05 + j * .025, 0) for j in range(4)], (250, 246, 236, 120), rig.lw * 1.4) for a in (-.02, .02)]
        if q.get("cuchara", True): rig.rod(at, at + unit(c - at + V(0, .02, 0)) * .07, .006, (150, 106, 64), bias=.06)
        return True
    if nm == "copa23":          # a clay cup of posca
        b = at + V(0, .0, 0) + C.vec(.015, 0, 0); rig.loft([(b + V(0, y, 0), V(r, 0, 0), V(0, 0, r)) for y, r in ((-.040, .026), (0, .036), (.040, .034))], (176, 112, 72), n=14, k=2, depth=rig.depth(b) + .05); rig.begin(rig.depth(b) + .08); rig.op_ell(b + V(0, .04, 0), u * .030, u * .010, (190, 110, 110), OUT, rig.lw * .8); return True
    if nm == "sillar23":        # a big uneven stone in both arms
        c = c2 + C.vec(.05, 0, -.01); r = random.Random(q.get("s", 1)); rig.begin(rig.depth(c) + .12); P = [c + V(a * .165 * r.uniform(.9, 1.1), b * .115 * r.uniform(.9, 1.1), 0) for a, b in ((-1, -.6), (-.9, .5), (-.4, 1), (.5, .9), (1, .4), (.9, -.7), (.2, -1), (-.6, -.95))]; rig.op_poly(P, rig.amb(PIEDRA), OUT, rig.lw * 1.8); rig.op_poly([P[1], P[2], P[3], P[4], c + V(.05, .03, 0), c + V(-.08, .02, 0)], rig.amb((198, 188, 168))); rig.op_line([c + V(-.06, -.03, 0), c + V(.01, -.05, 0), c + V(.05, -.03, 0)], rig.amb((134, 122, 104)), rig.lw * 1.5); return True
    if nm == "cincel23":        # chisel in the left, mallet in the right
        h_ = o["hL"]; f = C.f; rig.rod(h_ - f * .05, h_ + f * .11, .008, (150, 156, 168), bias=.05); rig.rod(at - V(0, .05, 0), at + V(0, .08, 0), .010, WOOD, bias=.05); m = at + V(0, .10, 0); rig.tube([m - f * .05, m + f * .05], (.034, .034), (150, 106, 66), n=10, k=1, bias=.07); return True
    if nm == "cabo23": rig.rod(at - V(0, .05, 0), at + unit(d if d is not None else V(1, .4, 0)) * .12, .011, (120, 84, 52), bias=.04); return True
    if nm == "cazo23": e = V(o["hR"][0], o["hR"][1] - .20, o["hR"][2]); rig.rod(at + V(0, .06, 0), e, .009, WOOD, bias=.05); return True
    if nm == "tocino23": rig.begin(rig.depth(at) + .06); P = [at + V(a, b, 0) for a, b in ((-.05, -.03), (-.055, .03), (.04, .045), (.07, .01), (.05, -.035))]; rig.op_poly(P, rig.amb((226, 150, 130)), OUT, rig.lw * 1.3); rig.op_line([P[1] + V(0, -.012, 0), P[2] + V(0, -.014, 0)], rig.amb((248, 226, 206)), rig.lw * 3); return True
    if nm == "carta23": rig.begin(rig.depth(c2) + .06); w_ = C.l * .10; rig.op_poly([c2 - w_ + V(0, .10, 0), c2 + w_ + V(0, .10, 0), c2 + w_ - V(0, .10, 0), c2 - w_ - V(0, .10, 0)], rig.amb((244, 230, 194)), OUT, rig.lw * 1.4); [rig.op_line([c2 - w_ * .75 + V(0, .075 - i * .024, 0), c2 + w_ * (.75 - .2 * (i % 2)) + V(0, .075 - i * .024, 0)], (120, 90, 70), rig.lw * 1.2) for i in range(6)]; return True
    return _thing(rig, fig, o, nm, d, q, k, t)
R3.thing = thing


# ------------------------------------------------------------------ acts
SUD = dict(sweat=True)
def A_jadea23(k, t, s, wp):   # bent over, the hands on the knees, out of breath
    u = math.sin(t * 6.4 + s * 5); return dict(hip=.452, fR=(-.02, -.11, 0, -8), fL=(.03, .11, 0, 8), lean=34 + 2.5 * u, R=(.17, -.12, .335), L=(.17, .12, .335), rd=(.2, .1, -1), ld=(.2, -.1, -1), hp=-16 + 4 * u, brow="worried", eyes="half", mouth="open", mouth_open=.22 + .10 * u, sweat=True, dirt=True), []
def A_flota23(k, t, s, wp):   # two loads hang from the hands; at `at` they drop and the arms rise by themselves
    a = k.get("at", 1.5); e = ez(seg(t, a, a + 1.5)); u = .01 * math.sin(t * 2); return dict(R=L3((.03, -.21, .40), (.08, -.40, .86 + u), e), L=L3((.03, .21, .40), (.08, .40, .86 - u), e), rd=(.1, -.2 - .8 * e, -1 + 1.2 * e), ld=(.1, .2 + .8 * e, -1 + 1.2 * e), fist=e < .1, fistR=e < .1, lean=6 * (1 - e), hip=.470 + .010 * e, brow="worried" if e < .2 else "raised", eyes="half" if e < .2 else "wide", mouth="grit" if e < .2 else "smile"), ([("bolsas23", None, {})] if e <= .02 and k.get("bolsas", True) else [])
def A_encias23(k, t, s, wp):  # the veteran takes the hand as if to kiss it; at `at` he puts the fingers in his mouth
    a = k.get("at", 2.0); e = ez(seg(t, a, a + .5)); b = ez(seg(t, .2, .8)); z = lerp(.60, .725, b); return dict(R=(lerp(.30, .25, e), -.06, lerp(z, .80, e)), L=(lerp(.30, .25, e), .02, lerp(z, .785, e) - .02), rd=(.5, .5, .2), ld=(.5, -.5, .2), fist=True, fistR=True, lean=lerp(14 * b, 7, e), hp=lerp(18 * b, -8, e), hip=.462, brow="sad", eyes="half" if e < .5 else "open", mouth="line" if e < .4 else "o", mouth_open=.3, dirt=True), []
def A_cede23(k, t, s, wp):    # the general's hand is taken; at `at` he understands
    a = k.get("at", 2.0); e = ez(seg(t, a + .3, a + .8)); return dict(R=(.37, -.02, lerp(.70, .80, ez(seg(t, a, a + .5)))), rd=(1, 0, .1), L=L3((.05, .16, .50), (.12, .10, .70), e), ld=(.2, -.6, .6), hip=.476, lean=4 - 9 * e, hp=8 - 6 * e, brow="neutral" if e < .3 else "fear", eyes="open" if e < .3 else "wide", mouth="line" if e < .5 else "open"), []
def A_torcido23(k, t, s, wp):  # shows an arm bent by age
    u = .008 * math.sin(t * 2.2 + s * 4); return dict(R=(.20, -.17, .80 + u), rd=(-.3, .5, 1), fistR=False, L=(.16, -.06, .66), ld=(.3, -1, .2), hip=.452, lean=12, roll=-5, fR=(-.04, -.05, 0, 30), fL=(.10, .11, 0, -18), hp=2, hr=-6, brow="sad", eyes="half", mouth="open" if math.sin(t * 5 + s) > 0 else "line", dirt=True), []
def A_vara23(k, t, s, wp):    # strikes with the vine-stick until it breaks at `rompe`; then holds out the hand: another!
    a = k.get("rompe", 2.0); per = .8
    if t < a: u = (t % per) / per; e = ez(seg(u, 0, .45)) * (1 - ez(seg(u, .50, .64))); return dict(R=L3((.27, -.04, .60), (.02, -.20, 1.00), e), fistR=True, L=(.10, .17, .58), lean=16 - 18 * e, twist=14 - 26 * e, hip=.462, brow="angry", eyes="open", mouth="grit", fR=(-.12, -.08, 0, -18), fL=(.12, .06, 0)), [("xiphos", L3((1, .1, -.3), (-.3, 0, 1), e), {})]
    u = math.sin(t * 7); return dict(R=(.06, -.20, .60), fistR=True, L=(.27, .10, .74 + .01 * u), ld=(.9, 0, .3), fistL=False, hip=.474, lean=8, hp=-6, brow="angry", eyes="wide", mouth="shout" if u > -.4 else "open", fR=(-.10, -.08, 0, -18), fL=(.10, .06, 0)), [("cabo23", (1, 0, .5), {})]
def A_rie23(k, t, s, wp):     # laughs aloud and points to one side (lado)
    l = k.get("lado", 1); u = math.sin(t * 11 + s * 7); P = dict(hip=.468 + .004 * u, lean=-4 + 3 * u, hp=-10 + 3 * u, brow="raised", eyes="happy", mouth="laugh", roll=3 * l); a, b = (.16, l * .30, .74 + .01 * u), (.12, -l * .05, .56); P.update(dict(L=a, ld=(.4, l, .1), R=b, rd=(.2, .8, .1)) if l > 0 else dict(R=a, rd=(.4, l, .1), L=b, ld=(.2, -.8, .1))); return P, []
def A_bebe23(k, t, s, wp):    # drinks the posca at `at` and pulls a face
    a = k.get("at", .8); e = ez(seg(t, a - .5, a)) * (1 - ez(seg(t, a + .8, a + 1.2))); g_ = ez(seg(t, a + .9, a + 1.2)) * (1 - ez(seg(t, a + 2.6, a + 3))); return dict(R=L3((.20, -.10, .62), (.145, -.025, .825), e), fistR=True, rd=(.5, .5, .3), L=(.08, .15, .52), hp=-16 * e + 8 * g_, hr=10 * g_, hip=.476, brow="neutral" if g_ < .3 else "worried", eyes="closed" if g_ > .3 or e > .7 else "open", mouth="grit" if g_ > .3 else "o" if e > .6 else "line"), [("copa23", None, {})]
def A_remueve23(k, t, s, wp):  # stirs the pot
    a = t * 3.2 + s * 6; return dict(hip=k.get("seat", .40), R=(.25 + .025 * math.cos(a), .02 + .05 * math.sin(a), .50), fistR=True, rd=(.3, .2, -.9), L=(.14, .15, .44), lean=16, hp=14, fR=(-.08, -.09, 0), fL=(.12, .08, 0), brow=k.get("br", "focused"), eyes="half", mouth="line"), [("cazo23", None, {})]
def A_sillar23(k, t, s, wp):   # carries a heavy stone; with per it bends, lifts and sets it down
    per = k.get("per"); u = math.sin(t * 4 + s * 5)
    if not per: return dict(hip=.450, R=(.20, -.12, .52 + .006 * u), L=(.20, .12, .52 + .006 * u), rd=(.6, .4, .3), ld=(.6, -.4, .3), lean=-3 + u, hp=6, brow="angry", eyes="squint", mouth="grit", sweat=True, fR=(-.06, -.10, 0), fL=(.06, .10, 0)), [("sillar23", None, dict(s=int(s * 50)))]
    q = ((t + s * per) % per) / per; e = ez(seg(q, .05, .40)) * (1 - ez(seg(q, .70, .95))); return dict(hip=lerp(.36, .455, e), R=L3((.24, -.12, .20), (.23, -.12, .64), e), L=L3((.24, .12, .20), (.23, .12, .64), e), rd=(.6, .4, -.2), ld=(.6, -.4, -.2), lean=lerp(40, 4, e), hp=lerp(10, 0, e), brow="angry", eyes="squint", mouth="grit", sweat=True, fR=(-.08, -.11, 0), fL=(.08, .11, 0)), [("sillar23", None, dict(s=int(s * 50)))]
def A_cincela23(k, t, s, wp):  # cuts letters
    u = (t * 2.2 + s) % 1; e = ez(seg(u, 0, .55)) * (1 - ez(seg(u, .60, .75))); return dict(L=(.30, .02, .74), fistL=True, ld=(.8, -.2, .1), R=L3((.24, -.05, .75), (.10, -.18, .84), e), fistR=True, rd=(.3, .1, 1), hip=.472, lean=5, hp=4, brow="focused", eyes="squint", mouth="line"), [("cincel23", None, {})]
def A_come23(k, t, s, wp):    # eats from the bowl; animo "bien" | "mal"
    m = k.get("animo", "bien"); per = 2.4 if m == "bien" else 4.4; u = (t / per + s) % 1; e = ez(seg(u, .1, .3)) * (1 - ez(seg(u, .5, .7))); g_ = m == "bien"; return dict(R=L3((.21, .02, .60), (.145, -.02, .82), e), fistR=True, rd=(.3, .8, .2), L=(.20, .08, .56), ld=(.6, -.4, .3), hip=k.get("seat", .476), hp=(4 if g_ else 18) * (1 - e), brow="raised" if g_ else "sad", eyes="happy" if g_ and e < .3 else "half", mouth="open" if e > .7 else ("smile" if g_ else "frown"), **(dict(fR=(.22, -.08, 0), fL=(.21, .09, 0)) if k.get("seat", 1) < .35 else {})), [("cuenco23", None, dict(col=k.get("grano", (232, 196, 116)), c2=k.get("grano2", (250, 226, 160))))]
def A_cruza23(k, t, s, wp):   # arms folded: no
    u = math.sin(t * 2.6 + s * 5); return dict(R=(.15, .085, .665), L=(.17, -.075, .645), rd=(-.1, 1, .1), ld=(.1, -1, .1), fist=True, hip=.478, hy=k.get("no", 9) * u, lean=-3, fR=(-.03, -.09, 0, -14), fL=(.05, .09, 0, 14), brow="angry", eyes="open", mouth="grim"), []
def A_lee23(k, t, s, wp): return dict(R=(.22, -.10, .68), L=(.22, .10, .68), rd=(.5, .3, .8), ld=(.5, -.3, .8), hip=.476, hp=4, brow="focused", eyes="open", mouth="open" if math.sin(t * 9) > -.1 else "line"), [("carta23", None, {})]
def A_huelga23(k, t, s, wp):  # raises the fist and shouts, off the beat of the others
    u = math.sin(t * (4.6 + s) + s * 9); return dict(R=(.10, -.22, .98 + .04 * u), fistR=True, rd=(.1, -.1, 1), L=(.12, .17, .60), fistL=True, hip=.474, lean=3, hp=-6, brow="angry", eyes="open", mouth="shout" if u > -.3 else "grit", fR=(-.10, -.08, 0, -18), fL=(.09, .07, 0)), []
def A_tocino23(k, t, s, wp): u = (t / 2.6 + s) % 1; e = ez(seg(u, .1, .3)) * (1 - ez(seg(u, .5, .7))); return dict(R=L3((.21, -.08, .60), (.15, -.02, .815), e), fistR=True, rd=(.4, .5, .4), L=(.12, .15, .52), hip=.476, brow="raised", eyes="happy", mouth="open" if e > .7 else "smile"), [("tocino23", None, {})]
def A_agarrado23(k, t, s, wp):  # pulled down from the wagon by both arms
    u = math.sin(t * 7 + s * 4); return dict(R=(.10, -.34, .70 + .02 * u), L=(.10, .34, .70 - .02 * u), rd=(.1, -1, .2), ld=(.1, 1, .2), fist=False, hip=.462, lean=-6 + 3 * u, roll=5 * u, hp=-8, brow="fear", eyes="wide", mouth="shout", fR=(-.10, -.08, .02), fL=(.10, .08, .02 * u if u > 0 else 0)), []
def A_alza23(k, t, s, wp):    # holds up whatever he has in the hand (or the open hand)
    e = ez(seg(t, .1, .6)); u = .01 * math.sin(t * 2.4 + s); return dict(R=L3((.12, -.16, .58), (.14, -.20, .96 + u), e), fistR=bool(wp), rd=(.1, 0, 1), L=(.10, .16, .56), hip=.476, hp=-3 * e, brow="raised", eyes="open", mouth=k.get("mouth", "line")), ([(wp, L3((1, .1, .1), (.25, 0, 1), e), {})] if wp else [])
NEW = {n[2:]: f for n, f in list(globals().items()) if n.startswith("A_")}
gym15.ACTS.update(NEW); act3.ACT.update(NEW)


# ------------------------------------------------------------------ props
def carro23(rig, t, psi=70):
    """the wagon of the camp prefect: four wheels, a seat, bags"""
    G = ground(psi); c = (164, 116, 72)
    for f in (-.55, .55):
        for l in (.36, -.36): p = G(f, l, .22); rig.begin(rig.depth(p) + (.05 if l > 0 else -.2)); ax, ay = V(*G.f), V(0, 1, 0); P = [p + ax * .22 * math.cos(a) + ay * .22 * math.sin(a) for a in np.linspace(0, 6.283, 28)]; rig.op_poly(P, rig.amb((206, 170, 120)), OUT, rig.lw * 2); rig.op_line(P, rig.amb((126, 84, 50)), rig.lw * 5); [rig.op_line([p, p + ax * .20 * math.cos(a) + ay * .20 * math.sin(a)], rig.amb((126, 84, 50)), rig.lw * 2.6) for a in np.linspace(0, 6.283, 9)[:-1]]
    slab(rig, G(0, 0, .34), .0 + 1.0, .06, .62, c, bias=.02) if psi in (0, 180) else rig.plate([G(-.80, .32, .36), G(.80, .32, .36), G(.80, -.32, .36), G(-.80, -.32, .36)], c, bias=.0, nrm=V(0, 1, 0))
    for l in (-.32, .32): rig.plate([G(-.80, l, .36), G(.80, l, .36), G(.80, l, .58), G(-.80, l, .58)], mixc(c, WHITE, .10) if l > 0 else mixc(c, BLACK, .2), bias=.12 if l > 0 else -.10, nrm=G.l * (1 if l > 0 else -1))
    rig.plate([G(-.80, -.32, .36), G(-.80, .32, .36), G(-.80, .32, .58), G(-.80, -.32, .58)], mixc(c, BLACK, .12), bias=-.05); rig.plate([G(.80, -.32, .36), G(.80, .32, .36), G(.80, .32, .58), G(.80, -.32, .58)], mixc(c, WHITE, .05), bias=.10); [rig.tube([G(f, -.18, .62), G(f, .18, .62)], (.10, .10), (196, 162, 110), n=12, k=1, bias=.03) for f in (-.55, -.32)]; rig.rod(G(.80, 0, .34), G(1.45, 0, .30), .02, WOOD, parts=2)
def columna23(rig, t, escribe=1.0):
    """the monument of the exercise ground of Lambaesis: square base covered with letters, a column on it"""
    c = (222, 208, 176); slab(rig, V(0, 0, 0), .98, .10, .5, mixc(c, BLACK, .08), bias=.0); slab(rig, V(0, .10, 0), .82, .70, .42, c, bias=.02); slab(rig, V(0, .80, 0), .94, .08, .48, mixc(c, WHITE, .2), bias=.04); rig.loft([(V(0, y, 0), V(r, 0, 0), V(0, 0, r)) for y, r in ((.88, .24), (.93, .20), (1.75, .175))], mixc(c, WHITE, .15), n=24, k=3, depth=.05); slab(rig, V(0, 1.75, 0), .52, .09, .4, c, bias=.05); rig.begin(.9); r = random.Random(4); n = int(8 * 15 * escribe)
    for i in range(n): x, y = -.35 + (i % 15) * .05, .73 - (i // 15) * .078; k_ = r.randrange(4); rig.op_line([[V(x, y, .22), V(x, y - .045, .22)], [V(x - .014, y - .045, .22), V(x, y, .22), V(x + .014, y - .045, .22)], [V(x - .012, y, .22), V(x - .012, y - .045, .22), V(x + .014, y - .045, .22)], [V(x - .014, y, .22), V(x + .014, y, .22), V(x, y, .22), V(x, y - .045, .22)]][k_], (150, 60, 44), rig.lw * 1.8)
def lapida23(rig, t):
    """the fragment that has come down to us"""
    c = (226, 214, 186); rig.begin(.2); P = [V(-.42, .0, 0), V(-.46, .30, 0), V(-.36, .62, 0), V(-.12, .70, 0), V(.06, .60, 0), V(.30, .74, 0), V(.45, .52, 0), V(.40, .22, 0), V(.48, .02, 0), V(.10, -.02, 0)]; rig.op_poly([p + V(.03, -.03, -.05) for p in P], mixc(c, BLACK, .35), OUT, rig.lw * 2); rig.op_poly(P, c, OUT, rig.lw * 2); r = random.Random(6)
    for j in range(7):
        for i in range(13):
            x, y = -.36 + i * .058, .56 - j * .075
            if (x > .25 and j == 0) or (x < -.28 and j < 1): continue
            rig.op_line([V(x, y, .02), V(x + r.uniform(-.014, .014), y - .045, .02)], (140, 62, 48), rig.lw * 2); r.random() < .5 and rig.op_line([V(x - .012, y - (.0 if i % 2 else .045), .02), V(x + .016, y - (.0 if i % 2 else .045), .02)], (140, 62, 48), rig.lw * 2)
def olla23(rig, t, c=(232, 196, 116)):
    """a squad's pot over the fire, with what they boil in it"""
    gym22.fuego22(rig, t, True); rig.begin(1.2); rig.op_ell(V(0, .37, .02), rig.h * .082, rig.h * .022, c, OUT, rig.lw); [rig.op_ell(V(.05 * math.cos(i * 2 + t), .372, .02), rig.h * .010, rig.h * .005, mixc(c, WHITE, .4)) for i in range(4)]
def pira23(rig, t):
    """the pyre of Augustus: tiers of logs under purple cloth, garlands, an eagle of gold on top"""
    for i, (y, w_, h_) in enumerate(((0, 1.30, .26), (.26, 1.0, .24), (.50, .72, .22))): slab(rig, V(0, y, 0), w_, h_, w_ * .6, ((150, 106, 66), (120, 50, 96), (150, 106, 66))[i], bias=.02 * i); rig.begin(.6 + .1 * i); [rig.op_line([V(-w_ * .5 + w_ * j / 6, y + h_ - .02, w_ * .3)] + [V(-w_ * .5 + w_ * (j + q / 6) / 6, y + h_ - .02 - .06 * math.sin(math.pi * q / 6), w_ * .3) for q in range(1, 7)], (222, 180, 84), rig.lw * 3) for j in range(6)]
    rig.begin(1.2); c = V(0, .72, .1); rig.op_poly([c + V(a, b, 0) for a, b in ((-.05, 0), (-.06, .12), (-.26, .26), (-.20, .10), (-.05, .02))], (222, 180, 84), OUT, rig.lw * 1.6); rig.op_poly([c + V(a, b, 0) for a, b in ((.05, 0), (.06, .12), (.26, .26), (.20, .10), (.05, .02))], (222, 180, 84), OUT, rig.lw * 1.6); rig.op_poly([c + V(a, b, 0) for a, b in ((-.06, 0), (-.05, .14), (-.02, .20), (.05, .20), (.09, .17), (.05, .13), (.06, 0))], (236, 200, 110), OUT, rig.lw * 1.6); gym22.gym21.llama3(rig, V(-.45, .05, .5), t, 1.6, 6); gym22.gym21.llama3(rig, V(.45, .05, .5), t + 1, 1.6, 6); gym22.gym21.llama3(rig, V(0, .02, .55), t + 2, 1.9, 7)
