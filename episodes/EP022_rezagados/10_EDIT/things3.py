# -*- coding: utf-8 -*-
"""v12 — horses, riders, galleys, cannon, tents, ladders… as volumes in the same rig, so they turn to any heading too.
horse(rig, spec, root, psi, t, gait) -> saddle frame ·  Rider3(...) actor ·  galley(rig, psi, t, ...) ·  Cannon(...) actor"""
import math, random
import numpy as np
import rig3
from rig3 import Rig, V, Frame, ground, unit, ik, OUT, mixc, clamp
from fig3 import human, _ridge, STEEL, STEEL_D, BRONZE, GOLD, WOOD, LEATHER, WHITE, BLACK, RED, _plume
import act3
from act3 import ez, seg, lerp, L3, keyed, along, CASTX, KITX, pen_shadow, sword, pike, wrap, seed_of, banner
from ink import Pen, SS, W, H
COAT = {"white": (232, 228, 218), "grey": (168, 168, 168), "bay": (134, 82, 50), "black": (58, 50, 50), "chestnut": (166, 96, 54), "dun": (190, 156, 108)}


def horse(rig, root=(0, 0, 0), psi=60.0, t=0.0, gait="stand", coat="bay", cloth=(150, 44, 40), trim=GOLD, K=1.0, up=0.0, fall=None, seed=0.0, bard=None):
    """K = withers height in rig units. gait stand | walk | trot | gallop | rear"""
    c = COAT.get(coat, coat); dk = mixc(c, (30, 22, 20), .45); mane = (44, 34, 30) if coat != "white" else (206, 200, 190); hoof = (70, 58, 50); G = ground(psi, root); per, st, lift, ph = {"walk": (1.1, .42, .08, (0, .25, .5, .75)), "trot": (.66, .55, .14, (0, .5, .5, 0)), "gallop": (.50, .95, .24, (0, .60, .12, .72))}.get(gait, (1, 0, 0, (0, 0, 0, 0)))
    q = t / per + seed; mv = gait in ("walk", "trot", "gallop"); pit = (math.sin(2 * math.pi * q) * 5 if gait == "gallop" else 0); bob = (abs(math.sin(2 * math.pi * q)) * .05 if gait == "gallop" else math.sin(4 * math.pi * q) * .012 if mv else math.sin(t * 1.6) * .003)
    if gait == "rear": pit = -38 * ez(seg(up, 0, 1))
    piv = G(-.42 * K, 0, 0) if gait == "rear" else G.o; B0 = Frame(piv, G.f, G.l, G.u).turn(pitch=pit); off = .42 * K if gait == "rear" else 0.0
    if fall is not None: B0 = Frame(G.o - G.u * .34 * K * fall, G.f, G.l, G.u).turn(pitch=16 * math.sin(math.pi * min(1, fall * 1.3)), roll=-38 * fall); bob = 0
    B = lambda f, l, u: B0(f * K + off, l * K, u * K + bob * K); BV = lambda f, l, u: B0.vec(f, l, u)
    # legs: hind bend back at the hock, fore bend forward at the knee
    for i, (nm, f0, s) in enumerate((("NH", -.40, -1), ("NF", .34, -1), ("FH", -.40, 1), ("FF", .34, 1))):
        hind = nm[1] == "H"; A_ = B(f0, s * .115, .62); u = (q + ph[i]) % 1.0; tp = 0
        if fall is not None: F_ = G((f0 + (.42 if not hind else -.10)) * K, s * .14 * K + .1 * fall, .05 * K + (.10 * fall if s > 0 else 0))
        elif gait == "rear" and not hind: F_ = B(f0 + .30 + .05 * math.sin(t * 6 + i), s * .10, .52 + .10 * math.sin(t * 5 + i * 2)); tp = 60
        elif not mv: F_ = G((f0 + (.02 if hind else 0)) * K, s * .115 * K, .045 * K)
        elif u < .55: F_ = G((f0 + st / 2 - u / .55 * st) * K, s * .105 * K, .045 * K)
        else: w = (u - .55) / .45; F_ = G((f0 - st / 2 + ez(w) * st) * K, s * .105 * K, (.045 + lift * math.sin(math.pi * w)) * K); tp = -50 * math.cos(math.pi * w)
        pole = BV(-1 if hind else 1, 0, .1); J, E = ik(A_, F_ + G.u * .06 * K, .292 * K, .262 * K, pole); d1 = rig.depth((A_ + J) / 2); d2 = rig.depth((J + E) / 2)
        rig.tube([A_, A_ + (J - A_) * .5, J], (.105 * K if hind else .085 * K, .072 * K if hind else .060 * K, .042 * K), c, depth=d1 - .01, n=14); low = c if coat in ("white", "grey", "dun") else dk; rig.tube([J, J + (E - J) * .6, E, F_ + G.u * .02 * K], (.041 * K, .030 * K, .031 * K, .035 * K), low, depth=d2 - .012, n=12); hf = G.f * .035 * K; rig.tube([F_ + G.u * .022 * K, F_ - G.u * .030 * K + hf * .5], (.038 * K, .050 * K), hoof, depth=rig.depth(F_) - .008, n=12, k=1, round_=(False, True))
    # barrel
    rr = [(-.60, .80, .05, .07), (-.55, .80, .15, .135), (-.40, .80, .205, .175), (-.15, .765, .205, .180), (.10, .765, .215, .180), (.32, .79, .215, .165), (.46, .80, .165, .125), (.54, .79, .07, .07)]
    body = rig.loft([(B(f, 0, u), BV(0, 0, 1) * a * K, BV(0, 1, 0) * b * K) for f, u, a, b in rr], c, depth=rig.depth(B(0, 0, .78)), n=26, k=3)
    # neck and head, the head nods with the gait
    nod = (math.sin(2 * math.pi * q) * 6 if mv else math.sin(t * .9 + seed) * 3) + (-18 if gait == "rear" else 0) + (26 * (fall or 0)); yaw = 10 * math.sin(t * .6 + seed * 5) if not mv else 0; N0 = B(.36, 0, .86); NF = Frame(N0, B0.f, B0.l, B0.u).turn(yaw=yaw, pitch=nod); Nn = lambda f, l, u: NF(f * K, l * K, u * K)
    nk = [(Nn(-.02, 0, -.04), NF.vec(.5, 0, .85) * .185 * K, NF.l * .120 * K), (Nn(.10, 0, .16), NF.vec(.62, 0, .78) * .150 * K, NF.l * .088 * K), (Nn(.21, 0, .36), NF.vec(.75, 0, .66) * .112 * K, NF.l * .070 * K), (Nn(.27, 0, .50), NF.vec(.8, 0, .6) * .085 * K, NF.l * .060 * K)]
    dn = rig.depth(Nn(.15, 0, .25)); rig.loft([(p, unit(a) * np.linalg.norm(a), b) for p, a, b in [(c_, np.cross(unit(nk[min(3, i + 1)][0] - nk[max(0, i - 1)][0]), NF.l) * np.linalg.norm(a_), b_) for i, (c_, a_, b_) in enumerate(nk)]], c, depth=dn, n=18, k=3)
    hd = Frame(Nn(.27, 0, .50), NF.f, NF.l, NF.u).turn(pitch=44); Hh = lambda f, l, u: hd(f * K, l * K, u * K); dh = rig.depth(Hh(.16, 0, 0)) + .02
    h_ = rig.loft([(Hh(f, 0, u), hd.u * a * K, hd.l * b * K) for f, u, a, b in ((-.06, .01, .05, .05), (.0, .01, .098, .076), (.10, .0, .098, .074), (.22, -.005, .070, .052), (.32, -.005, .056, .048), (.38, -.01, .030, .030))], c, depth=dh, n=20, k=3)
    muz = mixc(c, (60, 40, 40), .4) if coat not in ("white", "grey") else (150, 130, 126); h_.patch(0, 360, .84, 1.0, muz, out=1.01, n=20)
    for s in (1, -1):
        if h_.face(s * 62, .45) > .1: p = h_.p(s * 62, .42, 1.02)[0]; e = rig.h * .017 * K; rig.op_ell(p, e * 1.25, e * 1.1, (30, 22, 20)); rig.op_ell(p + V(-.004, .006, 0) * K, e * .35, e * .35, (255, 255, 255))
        if h_.face(s * 40, .93) > .1: rig.op_ell(h_.p(s * 40, .93, 1.02)[0], rig.h * .010 * K, rig.h * .008 * K, (50, 30, 30))
        rig.begin(dh - .01 if float(np.dot(hd.f, rig.view)) > 0 else dh + .01); b0 = Hh(-.03, s * .045, .075); rig.op_poly([b0 + hd.f * .035 * K, b0 + hd.u * .12 * K + hd.l * s * .02 * K - hd.f * .05 * K, b0 - hd.f * .035 * K], rig.tone(c, unit(hd.u + hd.l * s)), OUT, rig.lw)
    rig.begin(dn + .03 * (1 if abs(float(np.dot(NF.l, rig.view))) > .3 or float(np.dot(NF.f, rig.view)) < 0 else -1))      # mane: locks falling on the visible side
    sd = 1 if float(np.dot(NF.l, rig.view)) > 0 else -1
    fl = .06 if gait == "gallop" else .0; tp_, lo_ = [], []
    for i in range(11): u = i / 10; p = Nn(lerp(-.13, .23, u), 0, lerp(.10, .575, u)); tp_.append(p + NF.l * sd * .012 * K); z = (.020 if i % 2 else .0) + .010 * math.sin(t * 6 + i); lo_.append(p - NF.f * (.02 + fl) * K + NF.l * sd * .098 * K - NF.u * (.115 + z * 1.6) * K)
    rig.op_poly(tp_ + lo_[::-1], rig.tone(mane, unit(NF.l * sd + NF.u * .6)), OUT, rig.lw); [rig.op_line([a, a + (b - a) * .85], mixc(mane, BLACK if sum(mane) > 300 else (120, 100, 90), .35), rig.lw * .7) for a, b in zip(tp_[1:-1], lo_[1:-1])]; p = Nn(.25, 0, .58); rig.op_poly([p, p + NF.f * .10 * K - NF.u * .07 * K + NF.l * .02 * K, p + NF.f * .05 * K - NF.u * .09 * K - NF.l * .02 * K], rig.tone(mane, NF.f), OUT, rig.lw * .7)
    # tail
    tb = B(-.60, 0, .90); sw = math.sin(t * 2.6 + seed * 4) * .05; fl = .20 if gait == "gallop" else .06 if mv else 0; rig.tube([tb, B(-.70 - fl, sw * .4, .84), B(-.74 - fl * 1.6, sw, .58), B(-.72 - fl * 1.9, sw * 1.6, .34)], (.035 * K, .055 * K, .062 * K, .020 * K), mane, depth=rig.depth(tb) - .01, n=10)
    if bard: import gym17; gym17.bard(rig, B, BV, NF, Nn, hd, Hh, K, bard, trim, dn, dh); cloth = None
    # saddle cloth, saddle, reins
    if cloth: s_ = rig.loft([(B(f, 0, .775), BV(0, 0, 1) * .232 * K, BV(0, 1, 0) * .196 * K) for f in (-.26, -.02, .20)], cloth, depth=rig.depth(B(0, 0, .78)) + .004, n=22, k=2, open_=(-118, 118)); [s_.patch(a, b, 0, 1, trim, out=1.015, n=1) for a, b in ((-118, -106), (106, 118))]
    top = B(-.02, 0, .985); rig.tube([B(-.18, 0, 1.035), top, B(.14, 0, 1.03)], (.085 * K, .085 * K, .075 * K), LEATHER, flat=.55, ref=B0.u, depth=rig.depth(B(0, 0, .9)) + .012, n=14); bit = Hh(.30, 0, -.05)
    for s in (1, -1): h_.line([(s * 130, .10), (s * 100, .25), (s * 115, .55), (s * 90, .78)], (74, 40, 30), rig.lw * 1.8, 1.02)
    h_.line([(a, .72) for a in range(-180, 181, 20)], (74, 40, 30), rig.lw * 1.8, 1.02)
    return dict(B=B, saddle=top, bit=bit, top=B0, bits=[Hh(.28, s * .05, -.04) for s in (1, -1)], frame=B0)


class Rider3:
    """mounted person as a stage actor: h = rider's standing height. kw as Fig plus gait, coat, cloth, route, rear_at, fall_at, swing"""
    def __init__(self, who, x, g, h, psi=60, gait="stand", **kw): self.who, self.x, self.g, self.h, self.psi, self.gait, self.kw = who, x, g, h, psi, gait, kw; self.key = "day"; self.act = "ride"

    def draw(self, pen, t, D, key=None):
        k = self.kw; ti = k.get("t_in"); al = 1.0 if ti is None else seg(t, ti, ti + .3)
        if al <= 0: return
        h = self.h; x, g = self.x, self.g; psi = keyed(self.psi, t); gait = self.gait; s = k.get("seed", seed_of(str(self.who) + str(int(self.x)))); tt = max(0.0, t - k.get("t0", 0.0)); fa = k.get("fall_at"); tf = t if fa is None else min(t, fa + .35)
        if k.get("route"):
            K_ = .90; sp_ = {"walk": .42 / (.55 * 1.1), "trot": .55 / (.55 * .66), "gallop": .95 / (.55 * .50)}.get(gait, .7) * K_; x, g, sc, psi, done = along(k["route"], h, sp_ * k.get("pace", 1.0), k.get("hz", 520), max(0.0, tf - k.get("t0", 0.0)), self.g); h *= sc
            if done: gait = k.get("end_gait", "stand"); psi = keyed(k["end"], t) if k.get("end") is not None else psi
        up = 0.0; ra = k.get("rear_at")
        if ra is not None and t >= ra: u = t - ra; gait = "rear"; up = ez(seg(u, 0, .45)) * (1 - ez(seg(u, k.get("rear_for", 1.6), k.get("rear_for", 1.6) + .5)))
        fall = None
        if fa is not None and t >= fa: fall = ez(seg(t, fa, fa + .8)); gait = "stand"
        rig = Rig(x, g, h, key or self.key, pitch=k.get("pitch", 8), persp=k.get("persp", .10)); pen_shadow(pen, x, g, h, psi, 2.4 + .8 * abs(math.cos(math.radians(psi)))); K = .90; ho = horse(rig, (0, 0, 0), psi, tt, gait, k.get("coat", "bay"), k.get("cloth", (150, 44, 40)), k.get("trim", GOLD), K, up, fall, s, k.get("bard"))
        who = CASTX[self.who] if self.who else None
        if who is None: rig.flush(pen, alpha=al, floor=(g, key or self.key)); return
        if fall is not None and fall > 0 and k.get("thrown", True):      # thrown clear, lands beside the horse
            rig.flush(pen, alpha=al); act3.Fig(self.who, x + math.cos(math.radians(psi)) * h * .55 * fall, g + h * .03 + 6, self.h, psi + 20, "idle", fall_at=fa - .15, fall_back=False, wp=None).draw(pen, t, D, key); return
        B0 = ho["frame"]; G = Frame(ho["saddle"] - B0.u * .432, B0.f, B0.l, B0.u); wp = k.get("wp", KITX.get(self.who)); wp, self.real = act3.real_of(wp) if not isinstance(wp, tuple) else (wp, None); P = dict(hip=.485, fR=(.16, -.215, .085, 0, 12), fL=(.16, .215, .085, 0, 12), knee=.55, lean=4 + (8 if gait == "gallop" else 0) + (14 if gait == "rear" else 0), L=(.23, .035, .60), fistL=True, ld=(.9, -.2, 0), hip_=0, toes=10); W_ = []
        if wp in ("estoque", "kilij", "xiphos"):
            m = k.get("arm", "up"); u = math.sin(t * 5 + s * 5)
            if m == "up": P.update(R=(.10, -.20, .98 + .02 * u), fistR=True, rd=(.1, 0, 1)); W_ = [(wp, (.35 + .1 * u, .1, 1), {})]
            elif m == "slash": q, w2 = act3.A_slash(k, t, s, wp); P.update(R=q["R"], rd=q["rd"], fistR=True, twist=q["twist"]); W_ = w2
            elif m == "fwd": P.update(R=(.30, -.12, .74), fistR=True, rd=(1, 0, 0)); W_ = [(wp, (1, .02, .12), {})]
            else: P.update(R=(.12, -.20, .52), fistR=True); W_ = [(wp, (.5, -.15, -.8), {})]
        elif wp in ("lance", "spear"): P.update(R=(.06, -.17, .60), fistR=True, rd=(.8, 0, .2)); W_ = [("pole", (1, .03, .10) if k.get("couch", gait == "gallop") else (.08, -.05, 1), dict(behind=.5, ln=1.9))]; P.update(L=(.34, .04, .64), R=(.02, -.14, .60)) if self.real == "kontos" and k.get("couch", gait == "gallop") else None
        elif isinstance(wp, tuple): P.update(R=(.14, -.20, .66), fistR=True); W_ = [("pole", (.05, -.03, 1), dict(behind=.4, ln=1.9))]
        else: P.update(R=(.20, -.06, .60), fistR=True)
        a = k.get("ract")
        if a in act3.ACT: q, w2 = act3.ACT[a](k, t, s, wp); P.update({z: q[z] for z in ("R", "L", "rd", "ld", "fistR", "hy", "hp", "brow", "mouth", "eyes", "mouth_open", "twist", "hipyaw", "elbowR") if z in q}); W_ = w2
        for q in ("eyes", "brow", "mouth", "gaze", "bandage", "dirt", "hp", "lean", "roll", "R", "L", "twist", "rd", "ld"):
            if k.get(q) is not None: P[q] = keyed(k[q], t) if q in ("eyes", "brow", "mouth", "hp", "lean", "roll") else k[q]
        if (t + s * 3.7) % 3.4 < .13: P["eyes"] = "closed"
        lk = k.get("look")
        if lk is not None: lk = [(a_, 90 if b_ == "cam" else b_) for a_, b_ in lk] if isinstance(lk, (list, tuple)) else (90 if lk == "cam" else lk); P["hy"] = clamp(-wrap(keyed(lk, t) - psi) - P.get("twist", 0), -78, 78)
        P["drawn"] = any(q_[0] == "xiphos" for q_ in W_); o = human(rig, who, P, psi=psi, t=t + s * 9, G=G); act3.Fig._weapons(self, rig, o, W_, k, t, wp)
        for s_, b in zip((1, -1), ho["bits"]): m = (b + o["hL"]) / 2 - V(0, .03, 0); rig.begin(rig.depth(m) + (.02 if s_ * float(np.dot(B0.l, rig.view)) > -.2 else -.2)); rig.op_line([b, m, o["hL"]], (74, 40, 30), rig.lw * 1.7)
        if k.get("post"): k["post"](rig, o, t)
        rig.flush(pen, alpha=al, floor=(g, key or self.key)); self.last = dict(o, rig=rig, x=x, g=g, h=h, psi=psi)


# ------------------------------------------------------------------ sea
def galley(rig, psi=20.0, t=0.0, hull=(134, 84, 52), band=(176, 40, 36), sail=(236, 226, 200), flag=((176, 40, 36), "moon", WHITE), oars=13, row=True, masts=2, furled=False, turk=True, roll=0.0, seed=0.0, sink=0.0):
    """a war galley; unit = hull length. The oars sweep, the lateen sails belly, the hull lies on the water line"""
    G0 = ground(psi, (0, .006 * math.sin(t * 1.3 + seed * 5) - sink, 0)).turn(roll=roll + 1.6 * math.sin(t * 1.1 + seed * 3), pitch=1.2 * math.sin(t * .9 + seed)); G = G0; st = [(-.50, .085, .030, .050), (-.40, .060, .052, .060), (-.18, .048, .064, .062), (.10, .046, .062, .062), (.32, .050, .044, .058), (.46, .060, .014, .046), (.50, .066, .004, .030)]
    n = 12; L, R = [], []                # open hull: port and starboard skins with a deck between
    for f, top, hw, dp in st: L.append((G(f, hw, top), G(f, hw * .55, top - dp))); R.append((G(f, -hw, top), G(f, -hw * .55, top - dp)))
    def skin(S_, s):
        for (a, b), (c, d) in zip(S_, S_[1:]):
            nm = unit(np.cross(c - a, b - a)) * 1.0; nm = nm if float(np.dot(nm, G.l)) * s > 0 else -nm; vis = float(np.dot(nm, rig.view)) > 0; rig.op_line([a, c, d, b, a], OUT, rig.lw * 1.8)
        for (a, b), (c, d) in zip(S_, S_[1:]):
            nm = unit(np.cross(c - a, b - a)); nm = nm if float(np.dot(nm, G.l)) * s > 0 else -nm; vis = float(np.dot(nm, rig.view)) > 0; rig.op_poly([a, c, d, b], rig.tone(hull if vis else mixc(hull, WHITE, .12), nm if vis else -nm))
            if vis: rig.op_poly([a, c, c + (d - c) * .26, a + (b - a) * .26], rig.tone(band, nm)); rig.op_line([a + (b - a) * .6, c + (d - c) * .6], mixc(hull, BLACK, .35), rig.lw * .8)
    far = 1 if float(np.dot(G.l, rig.view)) < 0 else -1; sides = {1: L, -1: R}; dz = rig.depth(G(0, 0, .05))
    rig.begin(dz - .05); skin(sides[far], far); deck = [a for a, _ in L] + [a for a, _ in R][::-1]; rig.begin(dz - .04); rig.op_poly(deck, rig.tone((176, 134, 88), G.u), OUT, rig.lw); [rig.op_line([G(f, w_ * .9, .052), G(f, -w_ * .9, .052)], (120, 84, 54), rig.lw * .8) for f, w_ in zip(np.linspace(-.34, .30, 14), [.055] * 14)]
    rig.begin(dz + .05); skin(sides[-far], -far); rig.begin(dz + .06); rig.op_line([G(.44, 0, .062), G(.66, 0, .066)], OUT, rig.h * .014 + rig.lw * 2); rig.op_line([G(.44, 0, .062), G(.66, 0, .066)], rig.amb(GOLD if turk else (170, 120, 70)), rig.h * .014)
    # castle and awning at the stern
    aw = rig.loft([(G(f, 0, .10), G.u * .075, G.l * .060) for f in (-.50, -.40, -.30)], (190, 56, 48) if turk else (214, 176, 96), depth=dz + .02, n=12, k=2, open_=(-92, 92), inner=(110, 60, 50)); [aw.patch(-92, 92, a, a + .12, GOLD, out=1.02, n=8) for a in (.05, .45, .83)]
    for s in (1, -1):                  # oars
        for i in range(oars):
            f = lerp(-.28, .30, i / max(1, oars - 1)); ph = 2 * math.pi * (t / 2.2 + seed) + i * .05; a = math.sin(ph) * .22 if row else .1; up_ = (.035 * max(0, math.cos(ph)) if row else .07); p = G(f, s * .058, .042); e = G(f + a * .55, s * .265, -.010 + up_); rig.begin(rig.depth((p + e) / 2) + (.07 if s == -far else -.07)); rig.op_line([p, e], OUT, rig.h * .0062 + rig.lw * 1.1); rig.op_line([p, e], rig.amb((206, 168, 116)), rig.h * .0055)
            if row and up_ < .006: rig.op_ell(e, rig.h * .012, rig.h * .004, (226, 238, 240))
    for m, f in enumerate([.12, -.14][:masts]):
        ht = .50 if m == 0 else .38; a, b = G(f, 0, .05), G(f, 0, .05 + ht); rig.rod(a, b, .0075, WOOD, parts=2, bias=.0); tilt = 34; yl = .62 if m == 0 else .48; c = G(f, 0, .05 + ht * .86); d = unit(G.f * math.cos(math.radians(tilt)) * .95 - G.u * math.sin(math.radians(tilt)) + G.l * .20); y0, y1 = c + d * yl * .40, c - d * yl * .60; rig.rod(y0, y1, .0055, WOOD, parts=2, bias=.03)
        if furled: rig.tube([y0 + (y1 - y0) * .08, (y0 + y1) / 2 - V(0, .012, 0), y0 + (y1 - y0) * .92], (.006, .016, .006), sail, bias=.032, n=8)
        else:
            foot = G(f - .26 * (yl / .62), .05, .10); bel = G.l * (.10 + .012 * math.sin(t * 2 + m)); P = []
            for i in range(7): u = i / 6; top = y0 + (y1 - y0) * u; lo = y0 + (foot - y0) * u; P.append([top + (lo - top) * v + bel * math.sin(math.pi * v) * math.sin(math.pi * min(1, u * 1.0)) * .8 for v in np.linspace(0, 1, 5)])
            rig.begin(rig.depth(P[4][2]) + .03); ed = [p[0] for p in P] + P[6][1:] + [p[-1] for p in P[::-1]]; rig.op_line(ed + [ed[0]], OUT, rig.lw * 2); nm = unit(np.cross(y1 - y0, foot - y0)); nm = nm if float(np.dot(nm, rig.view)) > 0 else -nm
            for i in range(6): rig.op_poly(P[i] + P[i + 1][::-1], rig.tones(sail if i % 2 else (mixc(sail, band, .55) if turk else mixc(sail, (200, 170, 110), .25)))[0 if i in (2, 3) else 1 if i < 5 else 2])
        if flag and m == 0: banner(rig, b + G.u * .08, -G.u, flag, t + seed, .20, .11, side=V(1, 0, .2)); rig.rod(b, b + G.u * .09, .004, WOOD)
    if flag: rig.rod(G(-.49, 0, .12), G(-.49, 0, .30), .004, WOOD); banner(rig, G(-.49, 0, .30), -G.u, flag, t * 1.1 + seed, .17, .12, side=V(1, 0, .1))


class Galley:
    """x, g = water line under the hull, h = hull length on screen"""
    def __init__(self, x, g, L, psi=20, v=0.0, dg=0.0, t_in=None, fire_at=None, sink_at=None, pitch=11, **kw): self.x, self.g, self.h, self.psi, self.v, self.dg, self.t_in, self.fire_at, self.sink_at, self.pitch, self.k = x, g, L, psi, v, dg, t_in, fire_at, sink_at, pitch, kw; self.kw = {}
    def draw(self, pen, t, D, key=None):
        al = 1.0 if self.t_in is None else seg(t, self.t_in, self.t_in + .6)
        if al <= 0: return
        x, g, L = self.x + self.v * t, self.g + self.dg * t, self.h; psi = keyed(self.psi, t); sk = 0.0 if self.sink_at is None else .16 * seg(t, self.sink_at, self.sink_at + 6); rl = 0 if self.sink_at is None else 22 * ez(seg(t, self.sink_at, self.sink_at + 4)); c = math.cos(math.radians(psi))
        for i in range(7): w_ = L * (.52 - i * .03) * (abs(c) * .9 + .22); pen.ellipse(x - c * L * .06 * i + math.sin(t * 1.5 + i) * 4, g + L * (.006 + .012 * i), w_, L * .010, fill=(214, 232, 236, 60 - i * 7), outline=None, w=0)
        rig = Rig(x, g, L, key or "day", pitch=self.pitch, persp=.16, lw=max(1.0, L * .0030)); galley(rig, psi, t, roll=rl, sink=sk, **self.k); rig.flush(pen, alpha=al, contour=L > 260)
        f = G = ground(psi)
        if self.fire_at is not None:
            for fa in (self.fire_at if isinstance(self.fire_at, (list, tuple)) else [self.fire_at]):
                s = t - fa
                if 0 <= s < 3: m = rig.P(G(.52, 0, .085)); m2 = rig.P(G(.70, 0, .085)); act3.powder(pen, m, m2, L * .30, s * .85, int(x)); (star(pen, m[0], m[1], L * .07, m2) if s < .14 else None)


# ------------------------------------------------------------------ land: cannon, tents, gabions, ladders
def cannon3(rig, psi, t=0.0, fires=(), K=.42, tube=BRONZE, el=6.0):
    """bronze siege gun on its carriage; K = wheel-to-muzzle scale in rig units; returns muzzle and recoil state"""
    sh = [f for f in fires if f <= t]; ds = t - sh[-1] if sh else None; rec = (math.exp(-ds * 2.2) * (1 - math.exp(-ds * 30))) * .22 if ds is not None else 0.0; G = ground(psi); o = G(-rec * K * 2, 0, 0); F_ = Frame(o, G.f, G.l, G.u); T = Frame(F_(0, 0, K * .56), G.f, G.l, G.u).turn(pitch=-el); b = lambda f, l, u: T(f * K, l * K, u * K)
    for s in (1, -1): rig.tube([F_(K * .34, s * K * .15, K * .46), F_(-K * .10, s * K * .16, K * .42), F_(-K * .95, s * K * .13, K * .08)], (K * .07, K * .08, K * .06), WOOD, flat=1.2, n=8, k=2)
    q = rig.loft([(b(f, 0, 0), T.u * r * K, T.l * r * K) for f, r in ((-.62, .05), (-.58, .075), (-.52, .06), (-.48, .165), (-.40, .170), (-.10, .150), (-.06, .165), (-.02, .145), (.45, .118), (.50, .130), (.54, .116), (1.0, .095), (1.06, .125), (1.14, .120))], tube, n=20, k=2, depth=rig.depth(b(.25, 0, 0)) + .01)
    end = [b(1.145, math.sin(a) * .058, math.cos(a) * .058) for a in np.linspace(0, 6.28, 14)]; (rig.op_poly(end, (40, 32, 32)) if float(np.dot(T.f, rig.view)) > .02 else None)
    for s in (1, -1):
        c = F_(0, s * K * .27, K * .40); a, u = G.f * K * .40, G.u * K * .40; rot = -rec * 6; ri = lambda k, o=0: [c + (a * math.cos(x) + u * math.sin(x)) * k + G.l * s * o for x in np.linspace(0, 2 * math.pi, 25)[:-1]]; rig.begin(rig.depth(c) + .03 * (1 if s * float(np.dot(G.l, rig.view)) > 0 else -1)); rig.op_poly(ri(1, K * .05), rig.tones(mixc(WOOD, BLACK, .35))[1], OUT, rig.lw); rig.op_poly(ri(1), rig.tones(WOOD)[1], OUT, rig.lw); rig.op_poly(ri(.76), rig.tones(mixc(WOOD, BLACK, .5))[2], OUT, rig.lw * .7)
        for i in range(10): x = rot + i * math.pi / 5; rig.op_line([c, c + (a * math.cos(x) + u * math.sin(x)) * .80], OUT, rig.h * K * .075); rig.op_line([c, c + (a * math.cos(x) + u * math.sin(x)) * .80], rig.tones(WOOD)[0], rig.h * K * .045)
        rig.op_poly(ri(.20, K * .06), rig.tones(STEEL_D)[1], OUT, rig.lw)
    return b(1.16, 0, 0), T.f, ds


def star(pen, x, y, r, toward=None, seed=3):
    """muzzle flash: a ragged star pulled toward the line of fire"""
    rd = random.Random(seed + int(x)); dx, dy = (0, 0) if toward is None else (toward[0] - x, toward[1] - y); L = max(1, math.hypot(dx, dy)); dx, dy = dx / L * r * .6, dy / L * r * .6
    for k, c in ((1.0, (240, 130, 50)), (.72, (255, 206, 110)), (.40, (255, 250, 224))): pen.poly([(x + dx * k + math.cos(a) * r * k * q, y + dy * k + math.sin(a) * r * k * q * .85) for a, q in ((i * math.pi / 9, rd.uniform(.85, 1.25) if i % 2 == 0 else .48) for i in range(18))], fill=c, outline=None, w=0)


class Cannon:
    def __init__(self, x, g, h, psi=20, fires=(), **kw): self.x, self.g, self.h, self.psi, self.fires, self.k = x, g, h, psi, fires, kw; self.kw = {}
    def draw(self, pen, t, D, key=None):
        fs = [float(f) - self.__dict__.get("_st", 0) for f in self.fires]; pen.ellipse(self.x, self.g + 4, self.h * .42, self.h * .05, fill=(30, 22, 24, 84), outline=None, w=0); rig = Rig(self.x, self.g, self.h, key or "day", pitch=10); m, d, ds = cannon3(rig, self.psi, t, fs, **self.k); rig.flush(pen)
        if ds is not None and ds < 3.4:
            a, b = rig.P(m), rig.P(m + d * .5); act3.powder(pen, a, b, self.h * 1.25, ds * .75, int(self.x))
            if ds < .12: star(pen, a[0], a[1], self.h * .19, b)


def gabion(rig, c, r=.15, h=.34): q = rig.loft([(c + V(0, h * u, 0), V(r * k, 0, 0), V(0, 0, r * k)) for u, k in ((0, 1), (.5, 1.05), (1, 1))], (160, 122, 76), n=20, k=2); [q.line([(a, v) for a in range(-180, 181, 12)], (104, 74, 44), rig.lw) for v in (.15, .32, .49, .66, .83)]; rig.op_poly([c + V(math.cos(a) * r * .95, h, math.sin(a) * r * .95) for a in np.linspace(0, 6.28, 18)], rig.tone((118, 88, 58), V(0, 1, 0)), OUT, rig.lw); return q
def tent3(rig, c, r=.5, h=.62, col=(190, 60, 50), col2=(238, 226, 196), flag=None, t=0.0, n=12):
    """round pavilion with striped roof"""
    q = rig.loft([(c + V(0, h * u, 0), V(r * k, 0, 0), V(0, 0, r * k)) for u, k in ((0, 1.0), (.52, .96))], col2, n=24, k=1, caps=(False, False)); s = 360 / n
    for i in range(0, n, 2): q.patch(i * s, i * s + s, 0, 1, col, out=1.003, n=2)
    p = rig.loft([(c + V(0, h * u, 0), V(r * k, 0, 0), V(0, 0, r * k)) for u, k in ((.50, 1.08), (.62, .74), (.80, .34), (1.0, .03))], col, depth=rig.depth(c + V(0, h * .6, 0)) + .03, n=24, k=3, caps=(False, False))
    for i in range(0, n, 2): p.patch(i * s, i * s + s, 0, 1, col2, out=1.004, n=2)
    d = [q.p(a, .0, 1.01)[0] for a in (78, 102)] + [q.p(90, .92, 1.01)[0]]; rig.op_poly(d, (70, 44, 40), OUT, rig.lw)
    rig.op_ell(c + V(0, h * 1.03, 0), rig.h * .022, rig.h * .022, GOLD, OUT, rig.lw)
    if flag: rig.rod(c + V(0, h, 0), c + V(0, h * 1.42, 0), .006, WOOD); banner(rig, c + V(0, h * 1.42, 0), V(0, -1, 0), flag, t, .30, .18)


class Prop3:
    """any rig drawing as an actor: fn(rig, t)"""
    def __init__(self, x, g, h, fn, pitch=8, persp=.10, contour=True): self.x, self.g, self.h, self.fn, self.pitch, self.persp, self.c = x, g, h, fn, pitch, persp, contour; self.kw = {}
    def draw(self, pen, t, D, key=None): rig = Rig(self.x, self.g, self.h, key or "day", pitch=self.pitch, persp=self.persp); self.fn(rig, t); rig.flush(pen, contour=self.c)
