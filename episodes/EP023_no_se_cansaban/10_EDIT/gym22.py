# -*- coding: utf-8 -*-
"""v22 gym of EP022 «Los rezagados»: the road and what falls behind — ties the broken strap, holds up a comrade, leans on him, begs, clings to a cloak, turns the hand mill, eats roots, moves stones out of his wits, water in the helmet,
the touch of the tribune's stick; props: hand mill, camp bed, stretcher, cooking fire, tools of Josephus, heap of mills, a mule that walks with its load. Imported after gym21/cast21."""
import math, random
import numpy as np
import act3, gym15, gym20, gym21, things3
import roma3 as R3
from act3 import ez, seg, L3, lerp, slab, along, keyed, pen_shadow
from rig3 import V, unit, mixc, Rig, ground
from fig3 import STEEL, STEEL_D, BRONZE, GOLD, WHITE, BLACK, RED, WOOD, LEATHER
OUT = R3.OUT; IRON = (118, 122, 134); PIEDRA = (150, 146, 140)

_thing = R3.thing
def thing(rig, fig, o, nm, d, q, k, t):
    C = o["C"]; at = o["hR"]; u = rig.h
    if nm == "casco22":     # the helmet upside down, full of water, in both hands
        c = (at + o["hL"]) / 2 + V(0, .015, 0) + C.vec(.02, 0, 0); col = q.get("col", STEEL); rig.loft([(c + V(0, y, 0), V(r, 0, 0), V(0, 0, r)) for y, r in ((-.055, .020), (-.040, .055), (-.010, .072), (.025, .076))], col, n=18, k=2, depth=rig.depth(c) + .06); rig.begin(rig.depth(c) + .10); rig.op_ell(c + V(0, .025, 0), u * .072, u * .022, (120, 180, 206), OUT, rig.lw)
        for i in range(3): v = (t * 1.5 + i / 3) % 1; rig.op_ell(c + V(.06 * math.sin(i * 2.6), .02 - .30 * v * v, .05), u * .006, u * .010, (150, 200, 220, int(255 * (1 - v))))
        return True
    if nm == "raiz22": p = at; rig.begin(rig.depth(p) + .06); rig.op_line([p, p + V(.02, -.05, 0), p + V(-.01, -.10, 0)], OUT, u * .026); rig.op_line([p, p + V(.02, -.05, 0), p + V(-.01, -.10, 0)], (206, 176, 120), u * .016); [rig.op_line([p, p + V(a, .09, 0)], (96, 130, 66), u * .010) for a in (-.05, -.015, .02, .05)]; return True
    if nm == "piedra22": c = (at + o["hL"]) / 2 + C.vec(.03, 0, .02); rig.begin(rig.depth(c) + .07); rig.op_poly([c + V(a * .095, b * .075, 0) for a, b in ((-1, -.3), (-.6, .8), (.2, 1), (.9, .4), (1, -.5), (.1, -1), (-.7, -.9))], PIEDRA, OUT, rig.lw * 1.4); rig.op_line([c + V(-.05, .03, 0), c + V(.03, .045, 0)], (190, 186, 178), rig.lw * 1.6); return True
    if nm == "tablilla22": p = at + C.vec(.02, .03, .04); rig.plate([p + C.vec(0, -.07, -.05), p + C.vec(0, .07, -.05), p + C.vec(-.02, .07, .07), p + C.vec(-.02, -.07, .07)], (206, 160, 100), bias=.05); return True
    if nm == "soga22": e = q["a"]; e = V(*e); rig.begin(rig.depth(at) + .05); rig.op_line([at, (at + e) / 2 - V(0, .05, 0), e], OUT, rig.lw * 4.4); rig.op_line([at, (at + e) / 2 - V(0, .05, 0), e], (196, 160, 104), rig.lw * 2.8); return True
    return _thing(rig, fig, o, nm, d, q, k, t)
R3.thing = thing


# ------------------------------------------------------------------ acts
def A_ata22(k, t, s, wp):     # on one knee, both hands at the strap; at `levanta` the head comes up
    a = k.get("levanta", 9e9); e = ez(seg(t, a, a + .4)); u = math.sin(t * 6 + s * 4) * (1 - e); return dict(hip=.275, fR=(-.24, -.06, .03, 0, 60), fL=(.15, .07, 0), knee=.10, R=(.25 + .012 * u, .02, .10 + .16 * e), L=(.25 - .012 * u, .13, .10 + .16 * e), fist=True, rd=(.5, .3, -.6), ld=(.5, -.3, -.6), lean=lerp(38, 14, e), hp=lerp(22, -6, e), brow="focused" if e < .5 else "raised", eyes="half" if e < .5 else "wide", mouth="line" if e < .5 else "o"), []
def A_sostiene22(k, t, s, wp):  # his arm holds up the man at his left (lado=1) or right (-1)
    l = k.get("lado", 1); u = math.sin(t * 2.6 + s * 5); a, b = (.05, l * .27, .74 + .01 * u), (.13, l * .16, .60); P = dict(hip=.468 + .004 * u, lean=6, roll=-4 * l + 1.5 * u, hp=6, brow="worried", eyes="open", mouth="grit", fR=(-.06, -.08, 0), fL=(.08, .08, 0)); P.update(dict(L=a, R=b, ld=(.1, 1, .1), rd=(.4, .8, .1)) if l > 0 else dict(R=a, L=b, rd=(.1, -1, .1), ld=(.4, -.8, .1))); return P, []
def A_apoyado22(k, t, s, wp):  # hangs on the neighbour; the legs give way
    l = k.get("lado", -1); u = math.sin(t * 2.6 + s * 5); a = (.02, l * .25, .80 + .01 * u); b = (.10, -l * .06, .56); P = dict(hip=.448 + .006 * u, lean=14, roll=9 * l * -1 * -1, hp=22 + 3 * u, hr=8 * l, brow="sad", eyes="half", mouth="open", fR=(-.10, -.07, 0, -14), fL=(.05, .06, 0, 10), dirt=True); P.update(dict(R=a, L=b, rd=(.1, -1, .2)) if l < 0 else dict(L=a, R=b, ld=(.1, 1, .2))); return P, []
def A_suplica22(k, t, s, wp):  # on his knees, both arms reach out
    u = math.sin(t * 3.2 + s * 6); return dict(hip=.275, fR=(-.24, -.07, .03, 0, 60), fL=(-.20, .08, .03, 0, 60), knee=.05, R=(.27 + .02 * u, -.12, .66 + .03 * u), L=(.27 - .02 * u, .12, .68 - .03 * u), rd=(.7, 0, .6), ld=(.7, 0, .6), lean=12 + 3 * u, hp=-10, brow="sad", eyes="wide", mouth="shout" if u > -.3 else "open", dirt=True), []
def A_agarra22(k, t, s, wp):  # clings to the man beside him (lado) and will not let go
    l = k.get("lado", 1); u = math.sin(t * 4 + s * 5); return dict(hip=.275, fR=(-.24, -.07, .03, 0, 60), fL=(-.18, .08, .03, 0, 60), knee=.05, R=(.12 + .01 * u, l * .24 - .05, .62), L=(.12 - .01 * u, l * .24 + .05, .70), fist=True, rd=(.3, l, .4), ld=(.3, l, .4), lean=8, roll=6 * l + 2 * u, hy=-26 * l, hp=-14, brow="sad", eyes="wide", mouth="shout" if u > -.4 else "open", dirt=True), []
def A_zafa22(k, t, s, wp):    # pulls himself free, does not look down
    u = math.sin(t * 4 + s * 5); return dict(hip=.465, R=(.10, -.22, .66 + .02 * u), L=(.10, .22, .66 - .02 * u), rd=(.3, -.6, .6), ld=(.3, .6, .6), lean=6 + 2 * u, twist=8 * u, fR=(-.13, -.08, 0, -20), fL=(.12, .06, 0), hp=12, hy=10 * u, brow="sad", eyes="half", mouth="grit"), []
def A_muele22(k, t, s, wp):   # kneels at the hand mill; the right hand goes round with the handle
    a = t * 4.4 + s * 6; return dict(hip=.275, fR=(-.24, -.08, .03, 0, 60), fL=(-.22, .08, .03, 0, 60), knee=.05, R=(.27 + .05 * math.cos(a), -.02 + .07 * math.sin(a), .31), fistR=True, rd=(.2, .1, -.9), L=(.22, .15, .27), ld=(.5, -.4, -.6), lean=24 + 2 * math.cos(a), hp=16, brow="focused", eyes="half", mouth="line"), []
def A_raices22(k, t, s, wp):  # digs with his fingers, pulls a root, eats
    w = (t / 3.2 + s) % 1; e = ez(seg(w, .40, .58)) * (1 - ez(seg(w, .88, 1))); u = math.sin(t * 9) * (1 - e); return dict(hip=.275, fR=(-.24, -.07, .03, 0, 60), fL=(.13, .08, 0), knee=.08, R=L3((.27 + .02 * u, -.05, .07), (.145, -.03, .79), e), L=(.24 - .02 * u, .11, .08), fistR=True, rd=L3((.4, .1, -.9), (-.2, .5, .8), e), lean=lerp(38, 12, e), hp=lerp(18, 4, e), brow="worried", eyes="half", mouth="chew" if False else ("open" if e > .6 and math.sin(t * 9) > 0 else "line"), dirt=True), ([("raiz22", None, {})] if e > .1 else [])
def A_loco22(k, t, s, wp):    # out of his wits: carries a stone from one place to the other (Plutarch)
    u = math.sin(t * 2.2 + s * 6); return dict(hip=.462, R=(.20, -.09, .56 + .02 * u), L=(.20, .09, .56 + .02 * u), rd=(.6, .6, .2), ld=(.6, -.6, .2), lean=10 + 5 * u, roll=6 * math.sin(t * 1.3 + s), hr=14 * math.sin(t * 1.7 + s * 3), hy=20 * math.sin(t * .9 + s), hp=6, brow="raised", eyes="wide", mouth="laugh" if u > 0 else "open", gaze=(.6 * math.sin(t * 2.4), .3), dirt=True), [("piedra22", None, {})]
def A_agua22(k, t, s, wp):    # carries water in the helmet; drinks at `bebe`
    b = k.get("bebe"); e = 0 if b is None else ez(seg(t, b, b + .4)) * (1 - ez(seg(t, b + 1.4, b + 1.9))); u = math.sin(t * 2.4 + s * 5) * .008; return dict(hip=.472, R=L3((.23, -.075, .60 + u), (.17, -.075, .795), e), L=L3((.23, .075, .60 + u), (.17, .075, .795), e), rd=(.5, .7, .1), ld=(.5, -.7, .1), lean=4 - 6 * e, hp=lerp(14, -12, e), brow="focused", eyes="open" if e < .5 else "closed", mouth="line" if e < .5 else "open"), [("casco22", None, dict(col=k.get("casco", STEEL)))]
def A_toca22(k, t, s, wp):    # the tribune's stick barely touches: at `at`
    a = k.get("at", 1.0); e = ez(seg(t, a - .7, a)) * (1 - ez(seg(t, a + .5, a + 1.2))); return dict(R=L3((.10, -.16, .60), (.30, -.05, .70), e), fistR=True, rd=(.9, .1, .1), L=(.05, .15, .53), fistL=True, hip=.474, lean=5 * e, hp=6, brow="focused", eyes="open", mouth="grim" if False else "line"), [("xiphos", L3((.35, .1, .9), (1, .22, -.10), e), {})] if wp else []
def A_palos22(k, t, s, wp):   # cudgel over the head, down, again
    per = k.get("per", .85); u = ((t + s * per * 1.7) % per) / per; e = ez(seg(u, 0, .45)) * (1 - ez(seg(u, .50, .62))); return dict(R=L3((.25, -.06, .62), (.00, -.18, 1.00), e), fistR=True, rd=L3((1, .1, -.3), (-.3, 0, 1), e), L=(.16, .16, .66), lean=20 - 24 * e, twist=16 - 30 * e, hip=.455, fR=(-.13, -.08, 0, -20), fL=(.13, .06, 0), hp=10, brow="angry", eyes="open", mouth="shout" if e < .5 else "grit"), [("xiphos", L3((1, .1, -.4), (-.4, 0, 1), e), {})] if wp else []
def A_encoge22(k, t, s, wp):  # curls up on his knees, arms over the head
    u = math.sin(t * 9 + s * 5); return dict(hip=.255, fR=(-.24, -.07, .03, 0, 60), fL=(-.20, .08, .03, 0, 60), knee=.05, R=(.12, -.05, .80 + .008 * u), L=(.12, .05, .80 - .008 * u), rd=(-.4, .7, .5), ld=(-.4, -.7, .5), lean=34 + 2 * u, hp=22, brow="fear", eyes="closed", mouth="grit"), []
def A_carga22(k, t, s, wp):   # under the pack: a hand on the pole, bent by the weight
    u = math.sin(t * 2.4 + s * 5); return dict(L=(.15, .13, .50), fistL=True, R=(.04, -.17, .50 + .01 * u), lean=9 + u, hp=10, hip=.468, brow=k.get("br", "worried"), eyes="half", mouth="open" if u > .3 else "grit", fR=(-.06, -.08, 0), fL=(.07, .08, 0)), []
def A_tabla22(k, t, s, wp):   # holds out a written tablet: his excuse, his leave
    e = ez(seg(t, k.get("at", .2), k.get("at", .2) + .5)); u = math.sin(t * 3 + s) * .006; return dict(R=L3((.10, -.14, .58), (.27, -.08, .68 + u), e), rd=(.6, .3, .5), L=(.10, .16, .60 + .02 * math.sin(t * 2.6)), ld=(.5, .1, .7), hip=.474, brow="worried", eyes="open", mouth="open" if math.sin(t * 7) > 0 else "line"), [("tablilla22", None, {})]
def A_guia22(k, t, s, wp):    # leads the horse by the bridle, on foot
    u = math.sin(t * 2.2 + s * 5); return dict(R=(.08, -.16, .52), L=(.10, .23, .70 + .008 * u), fistL=True, ld=(.2, .8, .4), hip=.474, lean=4, hp=8, brow="focused", eyes="open", mouth="line", fR=(-.07, -.08, 0), fL=(.08, .08, 0)), []
def A_enfermo22(k, t, s, wp):  # on the saddle or standing: fever, the head falls, holds on with both hands
    u = math.sin(t * 1.5 + s * 5); return dict(R=(.20, -.07, .54), L=(.20, .07, .54), fist=True, fistR=True, lean=20 + 3 * u, roll=6 * u, hp=26 + 5 * u, hr=8 * u, hy=6, brow="sad", eyes="half" if u > -.6 else "closed", mouth="open", dirt=True), []
def A_reparte22(k, t, s, wp): u = math.sin(t * 2 + s * 5); return dict(R=(.24, -.12, .62 + .01 * u), L=(.24, .12, .62 + .01 * u), rd=(.6, .4, .3), ld=(.6, -.4, .3), hip=.472, lean=6, hp=8, brow="focused", mouth="line"), [("saco22", None, {})]
NEW = {n[2:]: f for n, f in list(globals().items()) if n.startswith("A_")}
gym15.ACTS.update(NEW); act3.ACT.update(NEW)
_thing2 = R3.thing
def thing(rig, fig, o, nm, d, q, k, t):
    if nm == "saco22": c = (o["hR"] + o["hL"]) / 2 + o["C"].vec(.02, 0, .03); rig.tube([c - o["C"].l * .13, c + V(0, .012, 0), c + o["C"].l * .13], (.050, .085, .050), (196, 162, 110), bias=.06); rig.begin(rig.depth(c) + .15); [rig.op_line([c + o["C"].l * a - V(0, .06, 0), c + o["C"].l * a + V(0, .07, 0)], (150, 116, 74), rig.lw * 1.4) for a in (-.07, .07)]; return True
    return _thing2(rig, fig, o, nm, d, q, k, t)
R3.thing = thing


# ------------------------------------------------------------------ props
def molino22(rig, t, gira=False, s=1.0):
    """the hand mill of a squad: two round stones, the handle, a little flour"""
    rig.loft([(V(0, y, 0), V(r, 0, 0), V(0, 0, r)) for y, r in ((0, .20 * s), (.09 * s, .19 * s))], (140, 136, 130), n=24, k=2, depth=.1); rig.loft([(V(0, y, 0), V(r, 0, 0), V(0, 0, r)) for y, r in ((.10 * s, .175 * s), (.19 * s, .160 * s))], (166, 162, 154), n=24, k=2, depth=.2); rig.begin(.5); rig.op_ell(V(0, .19 * s, 0), rig.h * .034 * s, rig.h * .012 * s, (60, 52, 48), OUT, rig.lw); a = t * 4.4 if gira else .7; p = V(.12 * s * math.cos(a), .19 * s, .12 * s * math.sin(a)); rig.rod(p, p + V(0, .11 * s, 0), .011, (150, 106, 64), bias=.4)
    r = random.Random(3); rig.begin(.6); [rig.op_ell(V(r.uniform(-.26, .26) * s, r.uniform(-.01, .03), .22 * s), rig.h * .014, rig.h * .006, (240, 232, 210)) for _ in range(12 if gira else 5)]
def molinos22(rig, t, n=7, seed=2):
    r = random.Random(seed)
    for i in range(n): x, y = -.62 + 1.24 * i / max(1, n - 1) + r.uniform(-.05, .05), r.uniform(-.02, .03) + (.10 if i % 3 == 1 else 0); [rig.loft([(V(x, y + z, -.1 * (i % 2)), V(q, 0, 0), V(0, 0, q)) for z, q in ((a, .13), (a + .06, .125))], c, n=20, k=2, depth=.1 + .05 * i + a) for a, c in ((0, (140, 136, 130)), (.065, (168, 164, 156)))]; rig.begin(.3 + .05 * i); rig.op_ell(V(x, y + .125, 0), rig.h * .022, rig.h * .008, (60, 52, 48), OUT, rig.lw)
def cama22(rig, t, c=(150, 50, 60)):
    """a comfortable camp bed: turned legs, mattress, cushions"""
    slab(rig, V(0, .20, 0), 1.10, .05, .40, (150, 102, 62), bias=.02); [rig.loft([(V(x, y, z), V(r, 0, 0), V(0, 0, r)) for y, r in ((0, .030), (.06, .018), (.12, .034), (.20, .022))], (176, 126, 76), n=12, k=2) for x in (-.50, .50) for z in (-.16, .16)]; slab(rig, V(0, .25, 0), 1.04, .08, .38, c, bias=.05); slab(rig, V(-.40, .33, 0), .22, .09, .30, (236, 224, 196), bias=.08); slab(rig, V(.20, .33, 0), .50, .025, .39, GOLD, bias=.07)
def paja22(rig, t):
    r = random.Random(5); rig.begin(.1); rig.op_poly([V(.60 * math.cos(a) * (1 + .06 * math.sin(7 * a)), .05 + .075 * math.sin(a), 0) for a in np.linspace(0, 6.28, 40)], rig.amb((214, 184, 110)), OUT, rig.lw * 1.4); [rig.op_line([V(x, y, .05), V(x + r.uniform(-.12, .12), y + r.uniform(-.03, .05), .05)], rig.amb(r.choice([(236, 210, 140), (176, 144, 80)])), rig.lw * 1.4) for x, y in [(r.uniform(-.54, .54), r.uniform(.0, .10)) for _ in range(70)]]
def camilla22(rig, t, who=None, manta=(120, 90, 66)):
    """a stretcher with a man under his cloak, held at hip height"""
    manta = rig.amb(manta)[:3]; piel, pelo = rig.amb((206, 160, 124)), rig.amb((84, 60, 44)); [rig.rod(V(-.95, .40, z), V(.95, .40, z), .016, (150, 108, 68), parts=2, bias=.02) for z in (-.14, .14)]; slab(rig, V(0, .385, 0), 1.24, .02, .28, (206, 184, 144), bias=.03); rig.begin(.5); P = [V(-.44, .42, .15), V(-.40, .52, .13), V(-.20, .56, .12), V(.10, .53, .12), V(.40, .55, .12), V(.56, .52, .12), V(.60, .42, .15)]; rig.op_poly(P, manta, OUT, rig.lw * 1.4); [rig.op_line([V(x, .43, .16), V(x + .02, .53, .14)], mixc(manta, BLACK, .3), rig.lw * 1.2) for x in (-.25, .0, .22, .45)]; c = V(-.54, .485 + .004 * math.sin(t * 1.6), .13); rig.op_ell(c, rig.h * .066, rig.h * .060, piel, OUT, rig.lw * 1.3); rig.op_poly([c + V(-.066, .0, 0), c + V(-.05, .055, 0), c + V(.02, .066, 0), c + V(.03, .03, 0), c + V(-.03, .02, 0)], pelo, OUT, rig.lw); rig.op_line([c + V(.0, .008, .01), c + V(.026, .004, .01)], OUT, rig.lw * 1.6)
def fuego22(rig, t, olla=True):
    [rig.rod(V(-.16 + .06 * i, .02, .05), V(.12 - .05 * i, .06, -.05), .020, (110, 76, 50), bias=.01 * i) for i in range(5)]; gym21.llama3(rig, V(0, .06, .05), t, 1.3, 6)
    if olla: [rig.rod(V(x, 0, .02), V(0, .55, .02), .010, (96, 70, 50)) for x in (-.24, .24)]; rig.op_line([V(0, .55, .02), V(0, .36, .02)], OUT, rig.lw * 1.6); rig.loft([(V(0, y, .02), V(r, 0, 0), V(0, 0, r)) for y, r in ((.22, .06), (.27, .10), (.34, .105), (.37, .085))], (150, 104, 60), n=18, k=2, depth=.8)
def tienda22(rig, t, c=(206, 178, 132), baja=0.0):
    """a leather tent of eight men; baja 0..1 it comes down"""
    c = rig.amb(c)[:3]; h = .60 * (1 - .82 * baja); w = .46 * (1 + .18 * baja); rig.begin(0); rig.op_poly([V(-w, 0, .1), V(-.05 * baja, h, .1), V(w, 0, .1)], c, OUT, rig.lw * 1.8); rig.op_poly([V(-.05 * baja, h, .1), V(w, 0, .1), V(w + .26, .07, -.4), V(.26, h * 1.02 + .035, -.4)], mixc(c, BLACK, .18), OUT, rig.lw * 1.8)
    if baja < .4: rig.op_poly([V(-.17, 0, .12), V(0, h * .72, .12), V(.17, 0, .12)], (84, 62, 48), OUT, rig.lw * 1.2)
    [rig.op_line([V(-w * a, h * (1 - a) * .98, .11), V(w * a * .0 - w * a + .02, h * (1 - a) * .90, .11)], mixc(c, BLACK, .3), rig.lw) for a in (.3, .6)]
def utiles22(rig, t):
    """what the lazy army carried: jars, a mirror, a folding table, a cage"""
    [rig.loft([(V(x, y, 0), V(r, 0, 0), V(0, 0, r)) for y, r in ((0, .03), (.10, .085), (.26, .10), (.36, .045), (.42, .06))], c, n=18, k=2) for x, c in ((-.52, (196, 120, 78)), (-.30, (206, 140, 92)))]; slab(rig, V(.12, .30, 0), .40, .04, .28, (170, 122, 78), bias=.02); [rig.rod(V(.12 + a * .16, 0, 0), V(.12 - a * .16, .30, 0), .012, (130, 90, 56)) for a in (-1, 1)]; rig.begin(.6); rig.op_ell(V(.10, .43, .05), rig.h * .075, rig.h * .085, (196, 206, 214), (150, 106, 50), rig.lw * 4); [rig.op_line([V(.46 + i * .05, 0, .05), V(.46 + i * .05, .26, .05)], (120, 84, 54), rig.lw * 2) for i in range(5)]; rig.op_line([V(.44, .26, .05), V(.68, .26, .05)], (120, 84, 54), rig.lw * 3); rig.op_line([V(.44, .0, .05), V(.68, .0, .05)], (120, 84, 54), rig.lw * 3); rig.op_ell(V(.56, .08, .04), rig.h * .05, rig.h * .04, (214, 180, 120), OUT, rig.lw)


class Mula22:
    """a pack mule that walks: kw route, gait, hz, carga (bags | molinos | enfermo | None), cae = time it breaks down"""
    def __init__(self, x, g, h, psi=70, **kw): self.x, self.g, self.h, self.psi, self.kw = x, g, h, psi, kw; self.key = "day"
    def draw(self, pen, t, D, key=None):
        k = self.kw; x, g, h, psi = self.x, self.g, self.h, self.psi; gait = k.get("gait", "stand"); ca = k.get("cae"); tm = t if ca is None else min(t, ca)
        if k.get("route"): x, g, sc, psi, done = along(k["route"], h, .72 * k.get("pace", 1.0), k.get("hz", 520), tm, self.g); h *= sc; gait = "stand" if done or (ca is not None and t > ca) else "walk"
        f = None if ca is None or t < ca else ez(seg(t, ca, ca + .9)); rig = Rig(x, g, h, key or self.key, pitch=8, persp=.10); pen_shadow(pen, x, g, h, psi, 2.2); C_ = k.get("coat", (150, 122, 96)); ho = things3.horse(rig, (0, 0, 0), psi, t, gait, C_, (170, 140, 96), (120, 80, 50), .74, 0.0, f, k.get("seed", x * .01 % 1)); G = ground(psi); c = k.get("carga", "bags")
        if f is None and c in ("bags", "molinos"):
            b = .010 * math.sin(t * 7) if gait == "walk" else 0; [rig.tube([G(-.18, l * .17, .62 + b), G(.14, l * .17, .62 + b)], (.11, .11), (190, 158, 104) if c == "bags" else (160, 132, 96), n=12, k=1, bias=.12) for l in (1, -1)]; rig.tube([G(-.16, 0, .80 + b), G(.12, 0, .80 + b)], (.09, .08), (150, 108, 70), n=12, k=1, bias=.14)
            if c == "molinos": rig.begin(rig.depth(G(0, 0, .9)) + .4); [rig.op_ell(G(q, .16, .72 + b), rig.h * .085, rig.h * .080, (166, 162, 154), OUT, rig.lw * 1.4) for q in (-.10, .10)]; [rig.op_ell(G(q, .16, .72 + b), rig.h * .018, rig.h * .017, (60, 52, 48)) for q in (-.10, .10)]
        rig.flush(pen, floor=(g, key or self.key))
