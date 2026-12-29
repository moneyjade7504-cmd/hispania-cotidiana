# -*- coding: utf-8 -*-
"""v12 — acting for the volumetric people. Fig(who, x, g, h, psi, act, **kw).draw(pen, t, D, key)
psi = heading (0 right, 90 to the camera, 180 left, 270 away) or [(t, heading), ...] to turn during the shot.
kw common: look ("cam" | heading | [(t, ...)]), eyes, brow, mouth, t_in, t0, seed, wp (weapon), pitch (camera), route=[(x, g), ...], run, post(rig, o, t)"""
import math, random, zlib
import numpy as np
import rig3, fig3
from rig3 import Rig, V, Frame, ground, unit, OUT, mixc, clamp, LIGHT
from fig3 import human, STEEL, STEEL_D, BRONZE, GOLD, WOOD, LEATHER, WHITE, BLACK, RED
from ink import Pen, SS, W, H

CASTX = {}          # name -> spec (cast12 fills it)
KITX = {}           # name -> default weapon
SHX = {}            # name -> default shield (roma3.SHIELDS)
FACING = []         # (shot, heading, area) log for the direction meter


def ez(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def L3(a, b, u): return tuple(lerp(p, q, u) for p, q in zip(a, b))
def seg(t, a, b): return clamp((t - a) / max(1e-6, b - a))
def wrap(a): return (a + 180) % 360 - 180
def keyed(v, t):
    """number or [(t, v), ...] with eased changes"""
    if not isinstance(v, (list, tuple)) or not v or not isinstance(v[0], (list, tuple)): return v
    out = v[0][1]
    for (ta, a), (tb, b) in zip(v, v[1:]):
        if t >= ta: out = lerp(a, b, ez(seg(t, ta, tb))) if isinstance(a, (int, float)) and isinstance(b, (int, float)) else (b if t >= tb else a)
    return out
def seed_of(s): return zlib.crc32(str(s).encode()) % 1000 / 1000.0


# ------------------------------------------------------------------ weapons and things (anchored at a hand)
def spearhead(rig, e, d, s=1.0, col=STEEL, bias=.002):
    sd = unit(np.cross(d, rig.view)); rig.plate([e + d * .075 * s, e + sd * .014 * s + d * .02 * s, e - d * .01, e - sd * .014 * s + d * .02 * s], col, bias=bias, w=.8)
def pike(rig, at, d, ln=2.1, behind=.40, col=WOOD, flag=None, t=0.0, head=1.0, r=.0065):
    d = unit(d); a, b = at - d * behind, at + d * (ln - behind); rig.rod(a, b, r, col, parts=max(3, int(ln * 4)), taper=.75); spearhead(rig, b, d, head)
    if flag: banner(rig, b - d * .05, -d, flag, t, .50, .42)
    return b
def banner(rig, top, down, design, t, w=.62, h=.52, side=None):
    """waving cloth in real perspective; design = (field, kind, colour)"""
    field, kind, col = (tuple(design) + (None, None))[:3]; down = unit(down); side = unit(side if side is not None else V(1, 0, .25)); side = unit(side - down * float(np.dot(side, down))); nr = np.cross(side, down); n = 12; m = 6
    P = [[top + down * h * j / m + side * w * i / n * (1 - .06 * math.sin(t * 2 + i * .4)) + nr * math.sin(i * .75 - t * 5.2) * .045 * (i / n) + down * .02 * math.sin(i * .6 - t * 4) * (i / n) for i in range(n + 1)] for j in range(m + 1)]
    rig.begin(rig.depth(P[m // 2][n // 2])); edge = P[0] + [P[j][n] for j in range(m + 1)] + P[m][::-1] + [P[j][0] for j in range(m, -1, -1)]; rig.op_line(edge, OUT, rig.lw * 2.2)
    for i in range(n):
        q = P[0][i:i + 2] + [P[j][i + 1] for j in range(1, m + 1)] + [P[j][i] for j in range(m, 0, -1)]; nm = unit(np.cross(P[0][i + 1] - P[0][i], down)); nm = nm if float(np.dot(nm, rig.view)) > 0 else -nm; rig.op_poly(q, rig.tones(field)[0 if math.cos(i * .75 - t * 5.2) > .55 else 1 if math.cos(i * .75 - t * 5.2) > -.6 else 2])
    B = lambda u, v: (lambda i, j: P[min(m, int(j))][min(n, int(i))] * 1.0 + (P[min(m, int(j))][min(n, int(i) + 1)] - P[min(m, int(j))][min(n, int(i))]) * (i - int(i)) + (P[min(m, int(j) + 1)][min(n, int(i))] - P[min(m, int(j))][min(n, int(i))]) * (j - int(j)))(u * n, v * m)
    if kind == "aspa":
        for a, b in (((.06, .08), (.94, .92)), ((.06, .92), (.94, .08))): rig.op_line([B(lerp(a[0], b[0], q), lerp(a[1], b[1], q)) for q in np.linspace(0, 1, 14)], rig.amb(col or RED), rig.h * w * .085)
    elif kind == "moon":
        c = [B(.42 + .20 * math.cos(a), .5 + .27 * math.sin(a)) for a in np.linspace(.9, 2 * math.pi - .9, 14)] + [B(.49 + .15 * math.cos(a), .5 + .20 * math.sin(a)) for a in np.linspace(2 * math.pi - 1.0, 1.0, 12)]; rig.op_poly(c, rig.amb(col or WHITE)); s = [B(.68 + (.075 if i % 2 == 0 else .03) * math.cos(i * math.pi / 5), .5 + (.11 if i % 2 == 0 else .045) * math.sin(i * math.pi / 5)) for i in range(10)]; rig.op_poly(s, rig.amb(col or WHITE))
    elif kind == "lion": rig.op_poly([B(.5 + .22 * math.cos(a), .5 + .26 * math.sin(a)) for a in np.linspace(0, 6.28, 12)], rig.amb(col or GOLD), mixc(col or GOLD, BLACK, .5), rig.lw)
    elif kind == "keys": [rig.op_line([B(.3, .2 + .6 * k), B(.7, .8 - .6 * k)], rig.amb(col or GOLD), rig.h * w * .06) for k in (0, 1)]
    elif kind == "eagle": rig.op_poly([B(*q) for q in ((.5, .15), (.58, .35), (.85, .22), (.75, .6), (.58, .58), (.5, .88), (.42, .58), (.25, .6), (.15, .22), (.42, .35))], rig.amb(col or BLACK))
    elif kind == "tri": [rig.op_poly([B(q / 6, v0) for q in range(7)] + [B(q / 6, v1) for q in range(6, -1, -1)], rig.amb(c_)) for v0, v1, c_ in ((0, .34, (232, 132, 44)), (.67, 1, (58, 88, 150)))]
    elif kind == "stripe": rig.op_poly([B(0, .36), B(.5, .36), B(1, .36), B(1, .64), B(.5, .64), B(0, .64)], rig.amb(col or GOLD))
def sword(rig, at, d, ln=.50, kind="estoque", side=None):
    d = unit(d); sd = unit(np.cross(d, rig.view)); e = at + d * ln
    if kind == "kilij":
        c = unit(side if side is not None else V(0, 1, 0)); c = unit(c - d * float(np.dot(c, d))); P = [(0, 0), (.25, -.01), (.55, .0), (.8, .05), (1.0, .14)]; ed = [at + d * ln * u + c * ln * v for u, v in P]; bk = [at + d * ln * u + c * ln * (v + w_) for (u, v), w_ in zip(P, (.055, .06, .07, .065, .0))]
        rig.plate(ed + bk[::-1], STEEL, w=.9, nrm=rig.view); rig.rod(at - c * .035, at + c * .05, .006, GOLD); rig.rod(at - d * .05, at, .011, BLACK)
    else:
        w_ = .011 if kind == "estoque" else .016; rig.plate([at + sd * w_, at + d * ln * .88 + sd * w_ * .6, e, at + d * ln * .88 - sd * w_ * .6, at - sd * w_], STEEL, w=.8, nrm=rig.view); q = unit(np.cross(d, V(.2, .3, .9))); rig.rod(at - q * .055, at + q * .055, .0065, GOLD if kind != "xiphos" else BRONZE); rig.rod(at - d * .055, at, .010, LEATHER)
        if kind == "estoque": rig.begin(rig.depth(at) + .003); rig.op_line([at + q * .05, at + d * .02 + q * .03 - V(0, .03, 0), at - d * .04], STEEL_D, rig.lw * 1.6)
    return e
def shield(rig, c, n, r=.17, kind="rodela", col=STEEL, col2=RED):
    """round shield seen from any side; c centre, n = outward normal"""
    n = unit(n); a = unit(np.cross(V(0, 1, 0), n)) if abs(n[1]) < .95 else V(1, 0, 0); b = np.cross(n, a); f = float(np.dot(n, rig.view)) > 0; q = np.linspace(0, 2 * math.pi, 29)[:-1]; R = lambda k, o=0: [c + (a * math.cos(x) + b * math.sin(x)) * r * k + n * o for x in q]
    rig.begin(rig.depth(c) + .03 * float(np.dot(n, rig.view)) * 2); rig.op_poly(R(1.0, -.012), rig.tones(mixc(col, BLACK, .3))[2], OUT, rig.lw * 1.2); rig.op_poly(R(1.0), rig.tone(col if f else LEATHER, n if f else -n), OUT, rig.lw * 1.2)
    if f:
        rig.op_poly(R(.84, .012), rig.tone(col2 if kind in ("hoplon", "turk") else col, n), mixc(col, BLACK, .4), rig.lw)
        if kind == "hoplon": rig.op_line([c + n * .02 + b * r * .5, c + n * .02 - a * r * .42 - b * r * .4], BRONZE, rig.h * r * .13); rig.op_line([c + n * .02 + b * r * .5, c + n * .02 + a * r * .42 - b * r * .4], BRONZE, rig.h * r * .13)
        if kind == "turk": [rig.op_line([c + n * .02 + (a * math.cos(x) + b * math.sin(x)) * r * k for x in np.linspace(0, 6.28, 25)], GOLD, rig.lw * 1.3) for k in (.35, .62)]
        rig.op_poly(R(.16, .04), rig.tone(GOLD, n), OUT, rig.lw * .8)
def wicker(rig, c, n, up, w=.30, h=.62):   # Persian gerron
    n = unit(n); s = unit(np.cross(up, n)); rig.plate([c + s * w / 2 + up * h / 2, c - s * w / 2 + up * h / 2, c - s * w / 2 - up * h / 2, c + s * w / 2 - up * h / 2], (186, 150, 92), bias=.03, nrm=n); [rig.op_line([c + s * w / 2 + up * h * k, c - s * w / 2 + up * h * k], (140, 106, 62), rig.lw) for k in np.linspace(-.4, .4, 7)]
def gun(rig, at, d, lit=True, t=0.0, smoke=None, s=1.0):
    """arquebus: at = right hand on the stock wrist, d = barrel direction; smoke = seconds since the shot"""
    d = unit(d); u = V(0, 1, 0) - d * d[1]; u = unit(u) if np.linalg.norm(u) > .05 else V(0, 0, 1); lat = np.cross(d, u); P = lambda a, b, c=0: at + (d * a + u * b + lat * c) * s
    rig.begin(rig.depth(at) + .004); st = [P(-.16, -.075), P(-.17, -.02), P(-.05, .022), P(.50, .030), P(.50, .004), P(.03, -.012), P(-.06, -.045)]; rig.op_poly(st, rig.tones(WOOD)[1], OUT, rig.lw); rig.rod(P(-.03, .034), P(.60, .040), .0095 * s, (96, 98, 108), parts=2, bias=.005); rig.rod(P(.585, .040), P(.61, .040), .0125 * s, (96, 98, 108), bias=.006)
    rig.begin(rig.depth(at) + .02); rig.op_line([P(.02, .02), P(.05, .07), P(.015, .085)], OUT, rig.lw * 2); rig.op_line([P(.015, .085), P(-.03, .03), P(-.05, -.07 - .01 * math.sin(t * 3)), P(.0, -.12)], (196, 176, 130), rig.lw * 1.5)
    if lit: rig.op_ell(P(.018, .088), rig.lw * 1.6, rig.lw * 1.6, (255, 150, 60))
    m = P(.62, .040); rig._mz = (m, d)
    if smoke is not None and 0 <= smoke < .16: blast(rig, m, d, smoke)
    return m
def blast(rig, m, d, s, k=1.0):
    a = unit(np.cross(d, rig.view)); rig.begin(rig.depth(m) + .1); u = 1 - s / .16; L = .26 * k * (0.6 + .4 * u)
    for r, c in ((1.0, (255, 196, 90)), (.6, (255, 244, 200))): rig.op_poly([m + a * .02 * k * r, m + d * L * .35 * r + a * .07 * k * r, m + d * L * .5 * r + a * .03 * k, m + d * L * r, m + d * L * .5 * r - a * .03 * k, m + d * L * .35 * r - a * .07 * k * r, m - a * .02 * k * r], c)
def bow3(rig, at, d, pull=0.0, t=0.0):
    d = unit(d); u = unit(V(0, 1, 0) - d * d[1]); pts = [at + u * v * .34 - d * (.10 * (abs(v) ** 1.6) * (1 + pull * .9)) + d * (.03 if abs(v) > .9 else 0) for v in np.linspace(-1, 1, 11)]; rig.begin(rig.depth(at) + .01); rig.op_line(pts, OUT, rig.h * .018); rig.op_line(pts, (150, 84, 50), rig.h * .010); s = at - d * (.12 + pull * .22); rig.op_line([pts[0], s, pts[-1]], (236, 230, 214), max(1, rig.lw * .7))
    if pull > .05: rig.rod(s, at + d * .14, .0035, (190, 160, 110)); spearhead(rig, at + d * .13, d, .45)
def paper(rig, c, n, w=.15, h=.19, col=(246, 238, 214), lines=5, seal=False):
    n = unit(n); up = unit(V(0, 1, 0) - n * n[1]); s = np.cross(up, n); back = rig.plate([c + s * w / 2 + up * h / 2, c - s * w / 2 + up * h / 2, c - s * w / 2 - up * h / 2, c + s * w / 2 - up * h / 2], col, bias=.02, nrm=n)
    if not back: [rig.op_line([c - s * w * .38 + up * h * k, c + s * w * (.38 if i % 3 else .2) + up * h * k], (120, 90, 70), rig.lw * .8) for i, k in enumerate(np.linspace(.34, -.28, lines))]
    if seal and not back: rig.op_ell(c - up * h * .36, rig.h * .016, rig.h * .016, RED, OUT, rig.lw * .6)
def crossstaff(rig, at, d, big=False):
    d = unit(d); ln = .62 if big else .17; a, b = at - d * (.45 if big else .04), at + d * ln; s = unit(np.cross(d, V(.1, .1, 1))) * (.10 if big else .048); rig.rod(a, b, .010 if big else .0075, GOLD, parts=3 if big else 1, bias=.02); c = a + (b - a) * (.86 if big else .70); rig.rod(c - s, c + s, .010 if big else .0075, GOLD, bias=.021)
def torch3(rig, at, d, t):
    d = unit(d); e = at + d * .26; rig.rod(at - d * .08, e, .010, WOOD); rig.begin(rig.depth(e) + .02); f = 1 + .14 * math.sin(t * 17); P = rig.P(e); s = rig.h * .09 * f
    for k, c in ((1.0, (236, 120, 44)), (.6, (255, 206, 96))): rig.op_poly([(P[0] - s * .42 * k, P[1]), (P[0] - s * .3 * k, P[1] - s * .6 * k), (P[0] + s * .1 * math.sin(t * 11), P[1] - s * 1.6 * k), (P[0] + s * .32 * k, P[1] - s * .6 * k), (P[0] + s * .42 * k, P[1]), (P[0], P[1] + s * .2)], c)


def slab(rig, c, w, h, d, col, yaw=0.0, bias=0.0):
    """box standing on c (centre of its foot): table top, chest, plinth"""
    G = ground(90 + yaw, c); P = lambda f, l, u: G(f * d / 2, l * w / 2, u * h)
    for q, n in (([P(-1, -1, 0), P(-1, 1, 0), P(-1, 1, 1), P(-1, -1, 1)], -G.f), ([P(1, -1, 0), P(1, 1, 0), P(1, 1, 1), P(1, -1, 1)], G.f), ([P(-1, 1, 0), P(1, 1, 0), P(1, 1, 1), P(-1, 1, 1)], G.l), ([P(-1, -1, 0), P(1, -1, 0), P(1, -1, 1), P(-1, -1, 1)], -G.l), ([P(-1, -1, 1), P(1, -1, 1), P(1, 1, 1), P(-1, 1, 1)], G.u)):
        if float(np.dot(n, rig.view)) > 0: rig.plate(q, col, nrm=n, bias=bias)


# ------------------------------------------------------------------ locomotion
def stride_pose(q, st, lift=.06, run=False, armed=False):
    P = {}; sw = 2 * math.pi * q
    for nm, ph in (("fR", 0.0), ("fL", .5)):
        u = (q + ph) % 1.0; s = -1 if nm == "fR" else 1; stn = .60 if not run else .42
        if u < stn: f = st / 2 - st * u / stn; P[nm] = (f, s * .052, 0.0)
        else: w = (u - stn) / (1 - stn); P[nm] = (-st / 2 + st * ez(w), s * .052, lift * math.sin(math.pi * w) * (2.2 if run else 1), 0, -34 * math.cos(math.pi * w) * (1.2 if run else .8))
    a = math.cos(sw); P["hip"] = .474 - .016 * abs(math.sin(sw)) + (.010 * math.sin(sw * 2) if run else 0) - (.02 if run else 0); P["twist"] = a * (9 if not run else 13); P["lean"] = 3 if not run else 14; P["roll"] = math.sin(sw) * 1.5
    if not armed:
        if run: P["R"] = (.12 - .15 * a, -.15, .62 + .05 * -a); P["L"] = (.12 + .15 * a, .15, .62 + .05 * a); P["fist"] = True
        else: P["R"] = (.03 - .16 * a, -.145, .505 + .03 * abs(a)); P["L"] = (.03 + .16 * a, .145, .505 + .03 * abs(a))
    return P


_PATH = {}
def along(route, h, v, hz, tt, gr=None):
    """position, heading, scale after tt seconds; screen depth counts 2.2x; figures grow toward the camera"""
    gr = gr or route[0][1]; key = (tuple(route), round(h), round(v, 3), hz, gr)
    if key not in _PATH:
        tab = []; g0 = gr; T = 0.0
        for (x0, a), (x1, b) in zip(route, route[1:]):
            L = math.hypot(x1 - x0, (b - a) * 5.0); n = max(2, int(L / 16)); hd = math.degrees(math.atan2((b - a) * 2.2, x1 - x0))
            for i in range(n): u = i / n; g = lerp(a, b, u); sc = max(.16, (g - hz) / max(1.0, g0 - hz)); tab.append((T, lerp(x0, x1, u), g, sc, hd)); T += (L / n) / (h * sc * v)
        x, g = route[-1]; tab.append((T, x, g, max(.16, (g - hz) / max(1.0, g0 - hz)), tab[-1][4])); _PATH[key] = tab
    tab = _PATH[key]
    if tt >= tab[-1][0]: return tab[-1][1:] + (True,)
    import bisect
    i = max(0, bisect.bisect_right([q[0] for q in tab], tt) - 1); a, b = tab[i], tab[min(i + 1, len(tab) - 1)]; u = (tt - a[0]) / max(1e-6, b[0] - a[0]); c = tab[min(i + 6, len(tab) - 1)]
    return lerp(a[1], b[1], u), lerp(a[2], b[2], u), lerp(a[3], b[3], u), a[4] + wrap(c[4] - a[4]) * .5, False


# ------------------------------------------------------------------ acts: each returns (pose, weapons[(fn, hand, dir in body frame, kw)])
def A_idle(k, t, s, wp):
    q = math.sin(t * .9 + s * 6); P = dict(hip=.478 + .003 * math.sin(t * 1.7 + s * 5), roll=q * 1.2, hl=q * .006, hy=0, hp=2 * math.sin(t * .6 + s * 9)); W_ = []
    v = int(s * 9973) % 6; sd = 1 if int(s * 7919) % 2 else -1; P.update(roll=P["roll"] + sd * 1.6, hl=P["hl"] + sd * .008, fR=(.020 if sd > 0 else -.004, -.066, 0, 4), fL=(.020 if sd < 0 else -.004, .066, 0, 4), knee=.24, hr=-sd * 2)
    if wp is None and not k.get("plainarms"):
        if v == 1: P.update(R=(.055, -.130, .545), rd=(.5, .8, -.1), fistR=True, elbow=.7)
        elif v == 2: P.update(R=(.100, -.020, .598), L=(.122, .012, .570), rd=(.10, 1, .02), ld=(.10, -1, .02), fist=True, elbow=.75)
        elif v == 3: P.update(R=(.085, -.045, .555), L=(.090, .045, .555), rd=(.35, .8, -.1), ld=(.35, -.8, -.1), fist=True)
        elif v == 4: P.update(L=(.055, .130, .545), ld=(.5, -.8, -.1), fistL=True, elbow=.7)
        elif v == 5: P.update(R=(-.035, -.120, .52), L=(-.040, .120, .52), rd=(-.6, .7, -.3), ld=(-.6, -.7, -.3))
    if wp == "musket": P, W_ = A_idle(k, t, s, "arquebus"); return P, [("gun", W_[0][1], dict(s=1.25))]
    if wp in ("pike", "spear", "halberd", "lance") or (isinstance(wp, tuple) and wp[0] == "flag"):
        P.update(R=(.10, -.20, .60), fistR=True, rd=(.6, -.2, .5)); W_.append(("pole", (math.sin(t * .8 + s * 4) * .015, -.02, 1), dict(behind=.58, ln=2.1 if wp != "spear" else 1.45)))
    elif wp == "arquebus": P.update(R=(.10, -.12, .56), L=(.16, .02, .70), fist=True, rd=(.5, .3, .6)); W_.append(("gun", (.22, .42, 1), {}))
    elif wp in ("estoque", "kilij", "xiphos"): P.update(R=(.10, -.17, .50), fistR=True, rd=(.8, 0, -.3)); W_.append((wp, (.45, -.10, -.85), {}))
    return P, W_
def A_talk(k, t, s, wp):
    per = k.get("beat", 2.1); u = (t + s * 3) % per / per; b = ez(seg(u, .05, .25)) * (1 - ez(seg(u, .60, .85))); n = int((t + s * 3) / per) % 4; sh = {0: ((.22, -.17, .66), (.12, .13, .56)), 1: ((.13, -.12, .56), (.23, .18, .68)), 2: ((.24, -.20, .64), (.24, .20, .64)), 3: ((.20, -.10, .74), (.11, .12, .55))}[n]
    P = dict(R=L3((.10, -.14, .54), sh[0], b), L=L3((.10, .14, .54), sh[1], b), rd=(.8, -.25, .45), ld=(.8, .25, .45), hip=.478, roll=math.sin(t * 1.1 + s) * 1.6, hp=-3 * b + 3 * math.sin(t * 2.3), hy=5 * math.sin(t * .9 + s * 4)); m = math.sin(t * 13.0 + s) + .6 * math.sin(t * 7.7) + .3 * math.sin(t * 21); gap = (t * .37 + s) % 1 > .86
    P["mouth"] = "line" if gap or m < -.55 else ("o" if m > 1.05 else "talk"); P["mouth_open"] = clamp(.55 + .45 * m, .3, 1.25); P["brow"] = "raised" if b > .7 and n in (1, 2) else "neutral"; return P, []
def A_point(k, t, s, wp):
    e = ez(seg(t, k.get("at", .2), k.get("at", .2) + .4)); el = k.get("el", .78); return dict(R=L3((.06, -.15, .52), (.29, -.13 + k.get("side", 0), el), e), rd=(1, k.get("side", 0), (el - .74) * 2), twist=6 * e, lean=3 * e, mouth="talk" if k.get("say") and math.sin(t * 15) > 0 else "line", brow="focused"), []
def A_offer(k, t, s, wp):      # holds something out
    e = ez(seg(t, .1, .6)); return dict(R=L3((.08, -.14, .54), (.27, -.08, .68), e), L=L3((.08, .14, .54), (.25, .09, .66), e), lean=6 * e, rd=(1, .1, .1), ld=(1, -.1, .1), brow="worried"), []
def A_refuse(k, t, s, wp):     # palm out, head shakes
    a = k.get("at", .1); e = ez(seg(t, a, a + .35)); sh = math.sin((t - a) * 9) * 18 * e * (1 - ez(seg(t, a + 1.2, a + 1.8))); return dict(R=L3((.06, -.15, .52), (.27, -.13, .72), e), rd=(.12, .05, 1), hy=sh, lean=-3 * e, brow="angry", mouth="grim", L=(.02, .15, .50)), []
def A_shout(k, t, s, wp):
    u = math.sin(t * 5 + s * 4); P = dict(R=(.10, -.20, 1.02 + .03 * u), fistR=True, rd=(.1, 0, 1), L=(.12, .16, .60), lean=4 + 2 * u, hp=-10, mouth="shout", brow="angry", hip=.474 + .006 * u); return P, ([(wp, (.25, .1, 1), {})] if wp in ("estoque", "kilij", "xiphos") else [("pole", (.1, 0, 1), dict(behind=.7, ln=2.0))] if wp in ("pike", "spear") or isinstance(wp, tuple) else [])
def A_cheer(k, t, s, wp):
    u = abs(math.sin(t * 4.4 + s * 6)); return dict(R=(.08, -.19, .98 + .07 * u), L=(.08, .19, .96 + .07 * u), rd=(0, 0, 1), ld=(0, 0, 1), hip=.470 + .02 * u, lift=.03 * max(0, u - .4), mouth="laugh", eyes="happy", brow="raised", hp=-8), []
def A_guard(k, t, s, wp):      # weapon levelled against the enemy
    q = math.sin(t * 1.9 + s * 6) * .008; P = dict(hip=.455 + q * .4, lean=7, fR=(-.13, -.07, 0, -28), fL=(.12, .06, 0), brow="focused", mouth="grim", hl=-.01)
    if wp in ("pike", "spear", "halberd") or isinstance(wp, tuple):
        an = math.radians(k.get("ang", 3) + q * 60); d = (math.cos(an), .10, math.sin(an)); at = (-.02, -.115, .665 + q); P.update(R=at, L=tuple(a + b * .33 for a, b in zip(at, d)), fist=True, rd=(.8, .5, .2), ld=(.5, -.8, .2), twist=-16, elbowR=.5); return P, [("pole", d, dict(behind=.48, ln=2.1 if wp != "spear" else 1.5))]
    if wp == "arquebus": return A_aim(k, t, s, wp)
    P.update(R=(.20, -.16, .66 + q), fistR=True, rd=(.8, .1, .4), L=(.18, .16, .64), fistL=k.get("sh") is not None, twist=10); return P, [(wp or "estoque", (.75, .12, .55), {})]
def A_thrust(k, t, s, wp):
    per = k.get("per", 1.5); at = k.get("at"); u = ((t + k.get("off", s * per)) % per) / per if at is None else clamp((t - at + .3) / per); e = ez(seg(u, .12, .28)) * (1 - ez(seg(u, .45, .80))); P = dict(hip=.455 - .035 * e, lean=8 + 14 * e, fR=(-.15, -.07, 0, -28), fL=(.11 + .14 * e, .06, .03 * math.sin(math.pi * seg(u, .12, .28))), hf=.07 * e, brow="angry", mouth="shout" if .15 < u < .5 else "grim", twist=-14 + 12 * e)
    if wp in ("pike", "spear", "halberd") or isinstance(wp, tuple):
        an = math.radians(k.get("ang", 2)); d = (math.cos(an), .08, math.sin(an)); a = (-.04 + .16 * e, -.115, .66); P.update(R=a, L=tuple(p + q * (.33 - .10 * e) for p, q in zip(a, d)), fist=True, rd=(.8, .5, .2), ld=(.5, -.8, .2), elbowR=.5); return P, [("pole", d, dict(behind=.48, ln=2.1 if wp != "spear" else 1.5))]
    P.update(R=(.14 + .17 * e, -.12 + .04 * e, .66 + .04 * e), fistR=True, rd=(1, .1, .1), L=(.02, .20, .68), twist=-10 + 24 * e); return P, [(wp or "estoque", (1, .10, .10 + .2 * (1 - e)), {})]
def A_slash(k, t, s, wp):      # high cut, from over the shoulder down across
    per = k.get("per", 1.25); u = ((t + k.get("off", s * per)) % per) / per; c = ez(seg(u, .0, .35)); e = ez(seg(u, .38, .56)); r = ez(seg(u, .72, 1.0)); a = (c * (1 - e)) ; b = e * (1 - r)
    hi, lo, rest = (.02, -.20, .98), (.26, .04, .56), (.17, -.17, .68); h_ = L3(L3(rest, hi, a), lo, b); d = L3(L3((.6, .1, .8), (-.45, -.15, .85), a), (.85, .45, -.35), b)
    return dict(R=h_, fistR=True, rd=d, L=(.15 - .1 * b, .18, .64), twist=-20 * a + 26 * b, lean=2 + 12 * b, hip=.465 - .02 * b, fR=(-.12, -.07, 0, -20), fL=(.10 + .06 * b, .06, 0), brow="angry", mouth="shout" if .35 < u < .7 else "grit"), [(wp or "kilij", d, {})]
def A_parry(k, t, s, wp):
    per = k.get("per", 1.25); u = ((t + k.get("off", 0)) % per) / per; e = ez(seg(u, .34, .5)) * (1 - ez(seg(u, .66, .9))); jolt = math.exp(-max(0, u - .5) * 22) * (u > .5); return dict(R=L3((.17, -.16, .64), (.18, -.08, .86), e), fistR=True, rd=(.1, 1, .3), L=(.08, .17, .62), lean=4 - 9 * e - 4 * jolt, hip=.46 - .02 * e, fR=(-.15, -.07, 0, -20), fL=(.07, .06, 0), brow="focused", mouth="grit"), [(wp or "estoque", L3((.7, .1, .6), (.15, 1, .35), e), {})]
def A_aim(k, t, s, wp):
    """aims, shoots at every time in fires (or fire_per), then reloads with the rod"""
    fs = k.get("fires")
    if fs is None and k.get("fire_per"): p = k["fire_per"]; o = k.get("off", s * p); fs = [p * i - o for i in range(0, int((t + o) / p) + 1)]
    sh = [f for f in (fs or []) if f <= t]; ds = t - sh[-1] if sh else None; rel = k.get("reload", True) and ds is not None and .55 < ds < 3.6; rec = math.exp(-ds * 7) if ds is not None else 0.0; el = math.radians(k.get("el", 1))
    if rel:
        e = ez(seg(ds, .55, .95)) * (1 - ez(seg(ds, 3.1, 3.6))); u = math.sin((ds - .9) * 7) * .07 if 1.2 < ds < 2.8 else 0; P = dict(R=L3((.05, -.10, .76), (.15, -.06, .84 + u), e), L=L3((.30, .04, .75), (.17, .05, .62), e), fist=True, rd=(.2, .2, -1), hp=16 * e, hip=.47, mouth="grim", brow="focused", hy=0); d = L3((math.cos(el), .06, math.sin(el)), (.18, .05, 1), e); return P, [("gunL", d, dict(rod=u if e > .9 else None))]
    P = dict(R=(.05 - .03 * rec, -.085, .765), L=(.32 - .03 * rec, .02, .765 + .27 * math.sin(el)), fist=True, rd=(.7, .4, .3), ld=(.7, -.4, .5), twist=-24, hipyaw=-12, lean=5 - 9 * rec, fR=(-.12, -.07, 0, -30), fL=(.12, .06, 0), hip=.465, hy=22, hr=-7, hp=4, eyes="squint", brow="focused", mouth="grim", elbowR=.9); return P, [("gun", (math.cos(el), .05, math.sin(el) + .05 * rec), dict(smoke=ds))]
def A_kneel(k, t, s, wp): return dict(hip=.275, fR=(-.24, -.06, .03, 0, 60), fL=(.13, .07, 0), R=(.16, -.08, .60), L=(.18, .06, .58), knee=.10, lean=k.get("bend", 8), hp=k.get("bow", 10), brow=k.get("brow", "sad"), fist=False), []
def A_pray(k, t, s, wp): P, _ = A_kneel(k, t, s, wp); P.update(R=(.17, -.018, .70), L=(.17, .018, .70), rd=(.35, .1, 1), ld=(.35, -.1, 1), hp=18, eyes="closed"); return P, []
def A_bless(k, t, s, wp): u = math.sin(t * 2.2); return dict(R=(.20, -.21 + .04 * u, .86 + .03 * math.cos(t * 2.2)), fistR=True, rd=(.2, 0, 1), L=(.16, .14, .62), ld=(.8, .2, .4), hp=-4, mouth="talk" if math.sin(t * 12) > -.2 else "line", brow="worried", hip=.478), [("cross", (.1, 0, 1), {})]
def A_write(k, t, s, wp): return dict(hip=.275, fR=(.22, -.07, 0), fL=(.24, .07, 0), R=(.25 + .015 * math.sin(t * 9), -.06 + .05 * ((t * .35) % 1), .53), L=(.24, .12, .52), fistR=True, rd=(.8, .3, -.6), lean=12, hp=15, eyes="half", brow="focused"), [("quill", (-.3, -.5, 1), {})]
def A_sit(k, t, s, wp): return dict(hip=k.get("seat", .275), fR=(.22, -.08, 0), fL=(.21, .09, 0), R=(.14, -.19, .46), L=(.14, .19, .46), rd=(1, 0, -.2), ld=(1, 0, -.2), fist=k.get("grip", True), hp=2 * math.sin(t * .7), lean=-3, mouth=k.get("mouth", "grim")), []
def A_row(k, t, s, wp):       # galley bench: lean forward, then haul
    per = k.get("per", 2.6); u = (t / per + k.get("off", 0)) % 1; e = .5 - .5 * math.cos(2 * math.pi * u); return dict(hip=.30, fR=(.26, -.07, .02), fL=(.28, .07, .05), lean=30 - 44 * e, R=(.30 - .10 * e, -.09, .64), L=(.30 - .10 * e, .09, .64), fist=True, rd=(.7, .5, 0), ld=(.7, -.5, 0), hp=10 - 18 * e, brow="sad", mouth="grit" if e > .5 else "open", eyes="half"), []
def A_read(k, t, s, wp): return dict(R=(.21, -.075, .70), L=(.21, .075, .70), fist=True, rd=(.8, .3, .5), ld=(.8, -.3, .5), hp=14, hy=6 * math.sin(t * 2.4), eyes="half", brow=k.get("brow", "focused"), hip=.478), [("paper", (1, 0, .4), {})]
def A_give(k, t, s, wp): e = ez(seg(t, k.get("at", .3), k.get("at", .3) + .5)); return dict(R=L3((.10, -.12, .58), (.29, -.06, .68), e), fistR=True, rd=(1, .1, .1), lean=5 * e, hip=.476), [("scroll", (.1, 1, .2), {})]
def A_hurt(k, t, s, wp):      # wounded but standing
    u = math.sin(t * 2.1 + s * 5); P = dict(hip=.462 + .004 * u, lean=10 + 2 * u, roll=4, L=(.075, .02, .60), ld=(.1, -1, 0), R=(.05, -.17, .47), hp=10, eyes="half", brow="sad", mouth="open" if u > 0 else "grit", fR=(-.06, -.07, 0), fL=(.07, .06, 0)); return P, ([(wp, (.5, 0, -.85), {})] if wp in ("estoque", "kilij") else [("pole", (.10, .1, 1), dict(behind=.5, ln=1.2 if k.get("broken") else 2.1))] if wp in ("pike", "spear") else [])
def A_mourn(k, t, s, wp): return dict(hip=.474, lean=8, hp=26, R=(.10, -.03, .50), L=(.10, .03, .50), rd=(.2, .6, -.6), ld=(.2, -.6, -.6), eyes="closed", brow="sad", mouth="frown"), []
def A_chained(k, t, s, wp): return dict(hip=.470, lean=9, hp=18, R=(.15, -.035, .52), L=(.15, .035, .52), fist=True, rd=(.8, .3, 0), ld=(.8, -.3, 0), eyes=k.get("eyes", "sad"), brow="sad", mouth="frown"), [("chain", None, {})]
def A_dig(k, t, s, wp): u = (t / 1.5 + s) % 1; e = math.sin(2 * math.pi * u); return dict(hip=.43, lean=26 + 14 * e, R=(.14, -.08, .58 + .06 * e), L=(.27, .06, .40 + .10 * e), fist=True, fR=(-.12, -.07, 0), fL=(.14, .06, 0), brow="focused", mouth="grit", hp=14), [("shovel", (.55, .25, -.75), {})]
def A_climb(k, t, s, wp): q = t / k.get("per", .9) + s; a = math.sin(2 * math.pi * q); up = k.get("lift", 0); return dict(hip=.455, lean=12, hp=-24, R=(.22, -.08, .86 + .10 * a), L=(.22, .08, .86 - .10 * a), fist=True, fR=(.14, -.06, .09 + .09 * a, 0, -10), fL=(.14, .06, .09 - .09 * a, 0, -10), brow="angry", mouth="shout"), []
def A_fire(k, t, s, wp):      # gunner with the linstock
    a = k.get("at", 1.0); e = ez(seg(t, a - .5, a)) * (1 - ez(seg(t, a + .25, a + .7))); c = ez(seg(t, a - .1, a + .1)) * (1 - ez(seg(t, a + 1.2, a + 1.8))); return dict(hip=.46 - .03 * c, lean=10 * e - 6 * c, R=L3((.16, -.12, .66), (.30, -.08, .60), e), fistR=True, rd=(1, 0, 0), L=L3((.06, .15, .52), (.02, .13, .95), c), ld=(0, -.4, .6), eyes="closed" if c > .5 else "squint", brow="focused", mouth="grit", hr=-8 * c), [("linstock", (.95, .05, .18), {})]
def A_load(k, t, s, wp): u = (t / 1.6 + s) % 1; e = .5 - .5 * math.cos(2 * math.pi * u); return dict(hip=.45, lean=8 + 14 * e, R=(.10 + .16 * e, -.07, .62), L=(.22 + .12 * e, .05, .62), fist=True, fR=(-.14, -.07, 0), fL=(.14, .06, 0), brow="focused", mouth="grit"), [("rammer", (1, .04, .0), {})]
def A_look_far(k, t, s, wp): return dict(R=(.13, -.085, .945), rd=(.1, .9, .12), hp=-3, hy=10 * math.sin(t * .8), eyes="squint", brow="focused", lean=3, L=(.02, .15, .50), hip=.478, hand_z=.03), []
def A_rain(k, t, s, wp): u = math.sin(t * 2 + s); return dict(hip=.465, lean=8, hp=12, R=(.14, -.10, .60), L=(.16, .06, .70 + .01 * u), rd=(.5, .6, .2), ld=(.6, -.4, .4), brow="worried", mouth="frown", fistR=True), [("gun", (.25, .5, .9), dict(lit=False))]
def A_bow(k, t, s, wp): e = ez(seg(t, .2, .8)) * (1 - .6 * ez(seg(t, 1.8, 2.5))); return dict(lean=32 * e, hp=12 * e, R=L3((.04, -.15, .5), (.16, .0, .60), e), rd=(.2, 1, 0), L=(-.06, .17, .52), fL=(.10 * e, .06, 0), hip=.472), []
def A_wave(k, t, s, wp): return dict(R=(.08, -.22, .93), rd=(.0, math.sin(t * 8) * .5, 1), mouth="smile", brow="raised", L=(.04, .15, .50), hip=.478, roll=2 * math.sin(t * 2)), []
def A_thumbs(k, t, s, wp): e = ez(seg(t, .1, .5)); return dict(R=L3((.06, -.15, .52), (.22, -.12, .72 + .01 * math.sin(t * 5)), e), fistR=True, rd=(.6, .6, .4), mouth="smile", brow="raised", eyes="open", hip=.478), [("thumb", (0, 0, 1), {})]
def A_shrug(k, t, s, wp): e = ez(seg(t % 2.6, .2, .6)) * (1 - ez(seg(t % 2.6, 1.6, 2.1))); return dict(R=L3((.05, -.15, .52), (.17, -.27, .68), e), L=L3((.05, .15, .52), (.17, .27, .68), e), rd=(.6, -.6, .5), ld=(.6, .6, .5), hr=7 * e, brow="skeptic", mouth="smirk" if e < .5 else "frown"), []
def A_think(k, t, s, wp): return dict(R=(.14, .0, .80), rd=(-.1, .4, .9), fistR=True, L=(.12, -.06, .58), ld=(.2, -1, .1), hp=6, hr=6, gaze=(.6 * math.sin(t * .7), .7), brow="skeptic", mouth="line", hip=.478), []
def A_rope(k, t, s, wp): u = math.sin(t * 3); return dict(hip=.45, lean=24, R=(.24, -.07, .52 + .02 * u), L=(.26, .07, .58 - .02 * u), fist=True, brow="worried", mouth="shout", hp=16), []
def A_proud(k, t, s, wp): return dict(R=(.05, -.135, .555), L=(.05, .135, .555), rd=(.4, .8, -.2), ld=(.4, -.8, -.2), fist=True, elbow=1.1, hip=.480, hp=-4, lean=-2, brow="focused", mouth="smirk"), []
def A_shieldwall(k, t, s, wp): q = math.sin(t * 2 + s * 5) * .006; return dict(hip=.45 + q, lean=8, fR=(-.14, -.07, 0, -20), fL=(.10, .06, 0), L=(.17, .05, .62 + q), R=(.02, -.18, .76 + q), fist=True, rd=(.9, .1, .1), brow="angry", mouth="grit", twist=-12), [("pole", (1, .08, .04), dict(behind=.45, ln=1.45)), ("shieldL", (1, .10, .04), dict(r=.21))]
# ---- v13: garrison, recruiting, river, gunnery with the fork
def A_swim(k, t, s, wp):      # breast of the water, sword between the teeth
    q = 2 * math.pi * (t / 1.5 + s); a, b = math.sin(q), math.cos(q); return dict(hip=.40, lean=34, R=(.24 + .13 * a, -.10 - .08 * max(0, -b), .86 + .07 * b), L=(.24 - .13 * a, .10 + .08 * max(0, b), .86 - .07 * b), rd=(1, 0, -.2), ld=(1, 0, -.2), hp=-30, hy=7 * a, eyes="wide", brow="focused", mouth="grit"), [("bite", None, {})] if k.get("bite", True) else []
def A_drum(k, t, s, wp): q = t * k.get("bpm", 2.2) * math.pi + s; a, b = abs(math.sin(q)), abs(math.cos(q)); return dict(R=(.175, -.085, .545 + .10 * a), L=(.175, .075, .545 + .10 * b), fist=True, rd=(.8, .3, -.4 + .7 * a), ld=(.8, -.3, -.4 + .7 * b), hip=.476, hp=3 * math.sin(q), mouth=k.get("mouth", "line"), brow="focused"), [("drum", None, {})]
def A_fife(k, t, s, wp): u = math.sin(t * 7 + s * 5); return dict(R=(.125, -.175, .862), L=(.140, -.060 + .006 * u, .862), rd=(.2, .7, .1), ld=(.2, -.9, .1), elbow=.9, hip=.477 + .004 * u, hr=-5, hy=-8, mouth="o", mouth_open=.35, brow="raised"), [("fife", None, {})]
def A_musket(k, t, s, wp):    # the heavy musket lies on its fork; kw fires as in aim
    P, W_ = A_aim(dict(k, reload=False), t, s, "arquebus"); ds = W_[0][2].get("smoke"); rec = math.exp(-ds * 5) if ds is not None else 0; P.update(lean=3 - 13 * rec, hip=.474); return P, [("musket", W_[0][1], dict(smoke=ds))]
def A_drink(k, t, s, wp): u = (t / 3.4 + s) % 1; e = ez(seg(u, .10, .28)) * (1 - ez(seg(u, .55, .75))); return dict(R=L3((.21, -.10, .60), (.145, -.03, .835), e), fistR=True, rd=(.5, .5, .3), hp=-16 * e, hip=k.get("seat", .478), L=(.14, .15, .50), mouth="o" if e > .6 else "laugh" if u > .75 else "smile", eyes="happy" if u > .75 else "open", brow="raised", **(dict(fR=(.22, -.08, 0), fL=(.21, .09, 0)) if k.get("seat") else {})), [("mug", None, dict(tip=e))]
def A_toast(k, t, s, wp): u = math.sin(t * 3 + s * 5); return dict(R=(.22, -.13, .93 + .02 * u), fistR=True, rd=(.2, 0, 1), L=(.12, .16, .58), hip=.478, mouth="laugh", eyes="happy", brow="raised", hp=-6, roll=2 * u), [("mug", None, dict(tip=0))]
def A_tale(k, t, s, wp): P, W_ = A_talk(dict(k, beat=1.5), t, s, wp); P.update(brow="raised", lean=6, eyes="wide" if math.sin(t * 1.3 + s) > .3 else "open"); return P, W_
def A_eat(k, t, s, wp): u = (t / 2.4 + s) % 1; e = ez(seg(u, .1, .3)) * (1 - ez(seg(u, .5, .7))); return dict(R=L3((.20, -.07, .58), (.14, -.02, .825), e), L=(.20, .07, .57), fistR=True, hip=k.get("seat", .478), hp=6 * (1 - e), mouth="open" if e > .7 else "smile", **(dict(fR=(.22, -.08, 0), fL=(.21, .09, 0)) if k.get("seat") else {})), [("bread", None, {})]
def A_hammer(k, t, s, wp): u = (t / .9 + s) % 1; e = ez(seg(u, 0, .45)) * (1 - ez(seg(u, .5, .62))); return dict(R=L3((.26, -.06, .62), (.08, -.20, .96), e), fistR=True, rd=(.5, 0, .7), L=(.27, .06, .58), hip=.46, lean=8 - 4 * e, hp=8, brow="focused", mouth="grit"), [("hammer", L3((.9, .1, .1), (-.2, -.1, 1), e), {})]
def A_comrade(k, t, s, wp): sd = k.get("sd", 1); u = math.sin(t * 2 + s * 4); P = dict(hip=.478, roll=2 * u, mouth="laugh" if u > 0 else "smile", eyes="happy" if u > .3 else "open", brow="raised", hp=-3); P.update({"L" if sd > 0 else "R": (.03, .33 * sd, .765), "R" if sd > 0 else "L": (.15, -.13 * sd, .62 + .02 * u), "ld" if sd > 0 else "rd": (.6, .1 * sd, -.8)}); return P, []
def A_salute(k, t, s, wp): e = ez(seg(t, k.get("at", .1), k.get("at", .1) + .35)); return dict(R=L3((.04, -.150, .492), (.105, -.115, .945), e), rd=(.25, .9, .25) if e > .5 else (0, 0, -1), L=(.0, .150, .492), hip=.482, lean=-1, brow="focused", mouth="line", elbowR=.9), []
def A_baton(k, t, s, wp): P, _ = A_point(k, t, s, wp); P.update(fistR=True); return P, [("baton", (1, k.get("side", 0), (k.get("el", .78) - .74) * 2 + .05), {})]
def A_staff(k, t, s, wp): P, _ = A_proud(k, t, s, wp); P.update(R=(.15, -.15, .60), fistR=True, rd=(.8, .1, .2)); return P, [("baton", (.15, .05, 1), {})]
def A_flagfall(k, t, s, wp):  # the colours go down with the man
    e = ez(seg(t, k.get("at", 1), k.get("at", 1) + 1.0)); return dict(hip=.478 - .20 * e, knee=.1, fR=(-.04 - .18 * e, -.06, .02 * e, 0, 50 * e), fL=(.05 + .08 * e, .07, 0), R=L3((.12, -.14, .70), (.22, -.10, .50), e), L=L3((.14, .02, .58), (.04, .05, .56), e), fistR=True, lean=4 + 16 * e, hp=14 * e, brow="sad" if e > .3 else "focused", mouth="open" if e > .3 else "grim"), [("pole", (.05 + .75 * e, -.02 - .5 * e, 1 - .62 * e), dict(behind=.55, ln=2.0))]
def A_carrybox(k, t, s, wp): return dict(R=(.20, -.10, .60), L=(.20, .10, .60), fist=True, lean=-4, hip=.470, brow="focused"), [("sack", None, {})]
def A_sew(k, t, s, wp): u = math.sin(t * 4 + s); return dict(hip=k.get("seat", .275), fR=(.22, -.08, 0), fL=(.21, .09, 0), R=(.17, -.06 + .03 * u, .60 + .03 * u), L=(.17, .07, .57), fist=True, hp=22, eyes="half", mouth="smile"), []
def A_nurse(k, t, s, wp): u = math.sin(t * 1.6 + s); return dict(lean=22 + 3 * u, R=(.26, -.06, .58 + .02 * u), L=(.25, .08, .56), hp=16, brow="worried", mouth="line", hip=.470), [("cloth", None, {})]
ACT = {n[2:]: f for n, f in list(globals().items()) if n.startswith("A_")}
import sys as _sys
_sys.modules.setdefault("act3", _sys.modules[__name__])
import roma3 as R3
import gym15
ACT.update(R3.ACTS); ACT.update(gym15.ACTS)
def real_of(wp):
    """antique weapons act like the generic ones and are drawn as themselves"""
    return ("spear", wp) if wp in R3.POLES else ("xiphos", wp) if wp in R3.BLADES else (wp, None)


class Fig:
    """one actor; .who .x .g .h .kw are read by the shot framework"""
    def __init__(self, who, x, g, h, psi=60, act="idle", **kw): self.who, self.x, self.g, self.h, self.psi, self.act, self.kw = who, x, g, h, psi, act, kw; self.key = "day"

    def draw(self, pen, t, D, key=None):
        k = self.kw; ti = k.get("t_in"); to = k.get("t_out"); al = 1.0
        if ti is not None: al = min(al, seg(t, ti, ti + .3))
        if to is not None: al = min(al, 1 - seg(t, to, to + .4))
        if al <= 0: return
        sp = CASTX[self.who]; h = self.h * sp["tall"]; s = k.get("seed", seed_of(self.who + str(int(self.x)))); act = self.act; x, g = self.x, self.g; wp = k.get("wp", KITX.get(self.who)); tt = max(0.0, t - k.get("t0", 0.0)); psi = keyed(self.psi, t); done = True; W_ = []; mv = None; wp, self.real = real_of(wp) if not isinstance(wp, tuple) else (wp, None); shd = k.get("sh") if isinstance(k.get("sh"), str) else SHX.get(self.who) if "sh" not in k else None; self.bl = shd
        def swap(a_): return (R3.SWAP.get(a_) or (("rspear" if wp == "spear" else "rstab") if a_ in ("thrust", "charge") else a_)) if shd else a_
        if k.get("route"):
            run = k.get("run", False); per = k.get("per", .60 if run else 1.0) / k.get("pace", 1.0); st = k.get("stride", .56 if run else .36); v = st / ((.60 if not run else .42) * per); x, g, sc, hd, done = along(k["route"], h, v, k.get("hz", 520), tt, self.g); h *= sc; psi = hd if not (done and k.get("end") is not None) else keyed(k["end"], t)
            if not done: armed = wp in ("pike", "spear", "arquebus", "halberd") or isinstance(wp, tuple); mv = stride_pose(tt / per + s, st, run=run, armed=False); act_ = k.get("carry")
        fall = k.get("fall_at"); P = None
        if fall is not None and t >= fall: P, W_ = dict(), []
        elif mv is not None:
            P = mv; c = k.get("carry") or ("charge" if run and wp else "march")
            if c == "tortuga": q, W_ = ACT["tortuga"](k, t, s, wp); P.update({a: q[a] for a in ("R", "L", "fist", "rd", "ld", "hp", "brow", "mouth", "sn", "su", "so")}); P["twist"] *= .2; P["hip"] = P.get("hip", .47) - .012
            elif c == "chained": q, W_ = A_chained(k, t, s, wp); P.update({a: q[a] for a in ("R", "L", "fist", "rd", "ld", "hp", "eyes", "brow", "mouth")}); P["lean"] = 9; P["twist"] *= .4
            elif c == "sad": P.update(hp=24, eyes="half", brow="sad", mouth="frown"); P["lean"] = 9
            elif c in ("drum", "fife", "sack"): q, W_ = ACT[{"sack": "carrybox"}.get(c, c)](k, t, s, wp); P.update({a: q[a] for a in ("R", "L", "fist", "rd", "ld", "mouth", "brow", "hy", "hr", "mouth_open", "elbow") if a in q}); P["twist"] *= .3
            elif c == "wade": P.update(R=(.16, -.20, .86 + .03 * math.sin(tt * 5)), L=(.16, .20, .84 - .03 * math.sin(tt * 5)), fist=True, mouth="grit", brow="focused", lean=12)
            elif c == "hurt": q, W_ = A_hurt(k, t, s, wp); P.update({a: q[a] for a in ("R", "L", "ld", "hp", "eyes", "brow", "mouth")}); P["lean"] = 12; P["roll"] = 5 + 3 * math.sin(tt * 6)
            elif c == "carryR": P.update(R=(.16, -.12, .62), fistR=True, rd=(.8, 0, .4)); W_ = [(k.get("item", "scroll"), (.2, .3, 1), {})]
            elif shd and c != "march" and c not in ("sad",):
                R_ = (-.02, -.19, .90) if wp == "spear" else (.10, -.20, .70); P.update(R=R_, fist=True, rd=(.7, .1, .3), L=(.18, .06, .60), twist=-8); W_ = [("pole", (1, .06, .04), dict(behind=.55, ln=1.4))] if wp == "spear" else [(wp, (.85, .05, .5), {})] if wp else []
            elif wp in ("pike", "spear", "halberd") or isinstance(wp, tuple):
                bob = .008 * math.sin(4 * math.pi * (tt / per + s))
                if c == "charge": a = (-.02, -.12, .66 + bob); d = (1, .08, .03); P.update(R=a, L=tuple(p + q * .33 for p, q in zip(a, d)), fist=True, rd=(.8, .5, .2), ld=(.5, -.8, .2), twist=-10); W_ = [("pole", d, dict(behind=.48, ln=2.1 if wp != "spear" else 1.5))]
                else: P.update(R=(.11, -.13, .64 + bob), fistR=True, rd=(.6, .1, .6)); W_ = [("pole", (-.16, -.04, 1), dict(behind=.42, ln=2.1 if wp != "spear" else 1.45))]
            elif wp in ("arquebus", "musket"): P.update(R=(.12, -.10, .60), L=(.18, .03, .74), fist=True, rd=(.6, .3, .5), ld=(.3, -.5, .6)); W_ = [("gun", (.30, .45, 1), dict(s=1.25) if wp == "musket" else {})]
            elif wp in ("estoque", "kilij", "xiphos"):
                if c == "charge": u = math.sin(tt * 5 + s * 6); P.update(R=(.06, -.20, .95 + .04 * u), fistR=True, rd=(.1, 0, 1), mouth="shout", brow="angry"); W_ = [(wp, (.2 + .2 * u, .1, 1), {})]
                else: P.update(fistR=True); W_ = [(wp, (.4, -.1, -.9), {})] if wp != "estoque" or k.get("drawn") else []
            if run: P.setdefault("brow", "angry"); P.setdefault("mouth", "shout" if (t * .9 + s) % 1 > .4 else "grit")
        else:
            a = k.get("end_act", "idle") if k.get("route") else act
            if a == "charge": a = "thrust"
            a = swap(a); act = a; shd = shd if a in R3.SHOW else None
            P, W_ = ACT[a](k, t if not k.get("route") else t, s, wp)
        if shd and P is not None and not (fall is not None and t >= fall): (P.update(R3.CARRY, fistL=True) if "sn" not in P and act not in ("rguard", "rstab", "rspear", "throw", "lucha") and not (mv is not None and c not in ("march", "sad")) else P.update(fistL=True)); P["drawn"] = self.real in getattr(R3, "DRAWN", ("gladius",))
        drop = shd if fall is not None and t >= fall else None
        if drop: shd = None
        sa = k.get('suelta_at'); cae = None      # v21: the arm lets the shield go, the man stays on his feet
        if sa is not None and t >= sa and shd: cae, shd = shd, None
        self.bl = shd
        # mood of the shot, blink, breath
        for q in ("eyes", "brow", "mouth", "gaze", "bandage", "dirt", "hp", "hr", "lean", "mouth_open", "sweat", "fist", "twist", "R", "L", "rd", "ld", "fR", "fL", "hip", "roll", "lift"):
            if q in k and k[q] is not None: P[q] = keyed(k[q], t) if q in ("eyes", "brow", "mouth", "hp", "hr", "lean", "twist", "roll", "hip", "lift") else k[q]
        if (t + s * 3.7) % 3.4 < .13 and P.get("eyes", "open") in ("open", "wide", "half", "sad"): P["eyes"] = "closed"
        lk = k.get("look")
        if lk is not None:
            lk = [(a_, 90 if b_ == "cam" else b_) for a_, b_ in lk] if isinstance(lk, (list, tuple)) else (90 if lk == "cam" else lk); tw = P.get("twist", 0); P["hy"] = clamp(-wrap(keyed(lk, t) - psi) - tw, -78, 78) + .25 * P.get("hy", 0)
        rig = Rig(x, g + (0 if k.get("dip") is None else keyed(k["dip"], t) * h), h, key or self.key, pitch=k.get("pitch", 8), persp=k.get("persp", .10)); G = None
        if fall is not None and t >= fall:
            u = t - fall; back = k.get("fall_back", s > .5); kn = ez(seg(u, 0, .45)); dn = seg(u, .30, .85) ** 2; bo = .05 * math.sin(math.pi * seg(u, .85, 1.10)); G0 = ground(psi, (0, .010 + .030 * dn + k.get("rise", 0), 0)); G = G0.turn(pitch=(86 * dn - 86 * bo) * (-1 if back else 1), yaw=0)
            P = dict(hip=.478 - .05 * kn * (1 - dn), lean=(-14 if back else 16) * kn * (1 - dn), R=L3((.08, -.18, .62), (.02, -.24, .74 if back else .90), dn), L=L3((.08, .18, .62), (.04, .22, .56 if back else .92), dn), fR=(.02 - .03 * dn, -.07, .02 * dn, -14), fL=(.05 * (1 - dn), .08, .02 * dn, 14), eyes="closed" if u > .3 else "wide", mouth="open", brow="sad", hy=26 * dn, dirt=True)
        P["drawn"] = P.get("drawn") or any(q_[0] in ("xiphos", "hoja20", "llana20") for q_ in W_); k.get("dip") is None and pen_shadow(pen, x, g, h, psi, 1.0 if fall is None or t < fall else 1.0 + 2.4 * seg(t - fall, .3, .85)); o = human(rig, sp, P, psi=psi, t=t + s * 9, G=G); self._weapons(rig, o, W_, k, t, wp)
        rig._mano = (o['hR'], ez(seg(t, k.get('at', .15) + .1, k.get('at', .15) + .4))) if act == 'tira21' else None
        if self.bl and P.get("sn") is not None: G_ = ground(psi); R3.scutum(rig, o["wL"] + G_.vec(*P.get("so", (0, 0, .03))), G_.vec(*P["sn"]), G_.vec(*P["su"]), self.bl); R3.clavado(rig, k, t, o["wL"] + G_.vec(*P.get("so", (0, 0, .03))), G_.vec(*P["sn"]), G_.vec(*P["su"]), self.bl)
        elif self.bl: gd = act in ("rguard", "rstab", "rspear", "throw", "lucha") or (mv is not None and c not in ("march", "sad")); R3.scutum(rig, o["wL"] + o["C"].vec(.055, 0, .0), o["C"].vec(*((1, .14, .05) if gd else R3.turned(psi))), V(0, 1, 0) + o["C"].f * (.10 if gd else 0), self.bl); R3.clavado(rig, k, t, o["wL"] + o["C"].vec(.055, 0, .0), o["C"].vec(*((1, .14, .05) if gd else R3.turned(psi))), V(0, 1, 0) + o["C"].f * (.10 if gd else 0), self.bl)
        if drop: u_ = ez(seg(t - fall, .05, .55)); sd_ = 1 if math.cos(math.radians(psi)) < 0 else -1; R3.scutum(rig, V(sd_ * (.12 + .26 * u_), .46 - .43 * u_, .16 + .12 * u_), unit(V(sd_ * .25 * (1 - u_), .12 + 1.0 * u_, 1.0 - .62 * u_)), V(u_, 1 - u_, -.3 * u_), drop)
        if cae: u_ = ez(seg(t - sa, 0, .45)); sd_ = k.get("lado", 1 if math.cos(math.radians(psi)) >= 0 else -1); c_, n_, p_ = V(sd_ * (.12 + .22 * u_), .52 - .48 * u_, .16 + .10 * u_), unit(V(sd_ * .25 * (1 - u_), .10 + 1.0 * u_, 1.0 - .55 * u_)), V(.75 * u_ * sd_, 1 - u_, -.3 * u_); R3.scutum(rig, c_, n_, p_, cae); R3.clavado(rig, dict(k, _suelo=u_), t, c_, n_, p_, cae)
        if isinstance(k.get("sh"), tuple) and not any(q[0] == "shieldL" for q in W_): shield(rig, o["wL"] + o["C"].vec(.05, .03, 0), o["C"].vec(1, .35, 0), k.get("sr", .17), *k["sh"])
        if k.get("post"): k["post"](rig, o, t)
        if k.get("dip") is not None:
            p2 = Pen(); rig.flush(p2); wl = int(g * SS); im = p2.img; yl = wl / SS; bb = im.getbbox()
            if bb and bb[1] < wl:      # v19: the legs are seen dimly through the water, the body is mirrored and broken by the ripples
                from PIL import Image as _I, ImageChops as _C
                x0, y0, x1, y1 = bb; up = im.crop((x0, y0, x1, min(y1, wl))); lo_ = im.crop((x0, wl, x1, max(y1, wl + 1))) if y1 > wl else None; wc = k.get("agua", (92, 128, 128))
                if lo_ is not None: a_ = lo_.getchannel("A").point(lambda v: int(v * .30)); tint = _I.blend(lo_.convert("RGB"), _I.new("RGB", lo_.size, wc), .55).convert("RGBA"); tint.putalpha(a_); pen.img.alpha_composite(tint, (x0, wl)) if wl < pen.img.height else None
                hh = max(2, int(up.height * .42)); rf = up.transpose(_I.FLIP_TOP_BOTTOM).resize((up.width, hh), _I.BILINEAR); ar = np.asarray(rf).copy(); yy = np.arange(hh); sh_ = (np.sin(yy / (5.0 * SS) + t * 5) * (1.2 + yy / hh * 5) * SS).astype(int)
                for j in range(hh): ar[j] = np.roll(ar[j], sh_[j], 0)
                ar[..., :3] = (ar[..., :3] * .55 + np.array(wc) * .45).astype(np.uint8); ar[..., 3] = (ar[..., 3] * (.42 * (1 - yy / hh))[:, None]).astype(np.uint8); rf = _I.fromarray(ar); ch = min(hh, pen.img.height - wl)
                if ch > 0: pen.img.alpha_composite(rf.crop((0, 0, rf.width, ch)), (x0, wl))
                pen.img.alpha_composite(up, (x0, y0))
            for i in range(3): r_ = h * (.13 + .07 * ((t * .7 + i / 3 + s) % 1)); pen.ellipse(x, yl + h * .012, r_ * 1.5, r_ * .24, fill=None, outline=(232, 242, 240, int(170 * (1 - ((t * .7 + i / 3 + s) % 1)))), w=max(1.5, h * .006))
            pen.ellipse(x, yl + h * .006, h * .15, h * .022, fill=(226, 238, 236, 150), outline=None, w=0)
        else: rig.flush(pen, alpha=al, floor=None if k.get("nocast") else (g + h * .004, key or self.key))
        self.last = dict(o, rig=rig, P=rig.P, x=x, g=g, h=h, psi=psi); fs = next((q[2].get("smoke") for q in W_ if q[0] in ("gun", "musket")), None)
        if fs is not None and 0 <= fs < 2.6 and hasattr(rig, "_mz"): powder(pen, rig.P(rig._mz[0]), rig.P(rig._mz[0] + rig._mz[1] * .5), h, fs, int(x))
        return dict(hand=rig.P(o["hR"]), head=rig.P(o["head"]))

    def _weapons(self, rig, o, W_, k, t, wp):
        C = o["C"]
        for nm, d, q in W_:
            d = C.vec(*d) if d is not None else None; at = o["hR"]; q = dict(q)
            if R3.thing(rig, self, o, nm, d, q, k, t): continue
            if nm == "pole" and getattr(self, "real", None) in R3.POLES: R3.pole(rig, at, d, self.real, t, q.get("behind", .45), C); continue
            if nm == "xiphos" and getattr(self, "real", None) in R3.BLADES: R3.blade(rig, at, d, self.real, C.vec(0, 0, 1) if abs(float(unit(d)[1])) < .7 else C.vec(-1, 0, 0)); continue
            if nm == "pole":
                fl = wp[1] if isinstance(wp, tuple) else None; hb = wp == "halberd"; q.update(dict(ln=1.32) if hb else dict(ln=q.get("behind", .4) + max(.62, 1.68 - float(at[1]))) if fl else {}); b = pike(rig, at, d, col=k.get("shaft", WOOD), head=1.0 if not fl else .8, **q)
                if hb:     # axe blade and back spike of the sergeant's halberd
                    u_ = unit(d); fw = C.f * .62 - C.l * .78; fw = fw - u_ * float(np.dot(fw, u_)); fw = unit(fw) if np.linalg.norm(fw) > .2 else unit(np.cross(u_, V(0, 0, 1))); e_ = b - u_ * .10; rig.plate([e_ + fw * .012 + u_ * .035, e_ + fw * .115 + u_ * .075, e_ + fw * .135, e_ + fw * .115 - u_ * .075, e_ + fw * .012 - u_ * .035], STEEL, bias=.01); rig.plate([e_ - fw * .01 + u_ * .018, e_ - fw * .10 - u_ * .02, e_ - fw * .01 - u_ * .018], STEEL, bias=.01)
                if fl: banner(rig, b - unit(d) * .06, -unit(d), fl, t, .66, .56, side=V(1, 0, .2) if k.get("wind", 1) > 0 else V(-1, 0, .2))
            elif nm == "gun": gun(rig, at, d, t=t, **q)
            elif nm == "gunL": r_ = q.pop("rod"); gun(rig, o["hL"] - unit(d) * .10, d, lit=False, t=t); rig.rod(at - unit(d) * .12, at + unit(d) * .26, .004, (206, 180, 130), bias=.02) if r_ is not None else None
            elif nm in ("estoque", "xiphos", "kilij"): sword(rig, at, d, .56 if nm == "estoque" else .40 if nm == "xiphos" else .50, nm, side=C.vec(0, 0, 1) if abs(float(d[1])) < .7 else C.vec(-1, 0, 0))
            elif nm == "cross": crossstaff(rig, at, d, k.get("big", False))
            elif nm == "torch": torch3(rig, at, d, t)
            elif nm == "paper": paper(rig, (o["hR"] + o["hL"]) / 2 + C.vec(.02, 0, .05), C.vec(-1, 0, .35), w=.17, h=.21)
            elif nm == "scroll": d = unit(d); rig.rod(at - d * .075, at + d * .075, .014, (244, 234, 206), bias=.02); rig.rod(at - d * .012, at + d * .012, .0155, RED, bias=.022)
            elif nm == "bag": c = at - V(0, .055, 0); rig.tube([at, c, c - V(0, .03, 0)], (.016, .046, .040), (150, 110, 66), bias=.02); rig.op_line([at + V(.02, -.012, 0), at + V(-.02, -.012, 0)], GOLD, rig.lw * 2)
            elif nm == "quill": sd = unit(np.cross(d, rig.view)); rig.plate([at - unit(d) * .04, at + unit(d) * .06 + sd * .018, at + unit(d) * .16, at + unit(d) * .07 - sd * .010], (246, 242, 232), bias=.03, w=.7, nrm=rig.view)
            elif nm == "bite": h_ = o["head"]; f_ = C.f; sword(rig, h_ + f_ * .085 - V(0, .045, 0) - C.l * .10, C.l, .46, "estoque")
            elif nm == "drum":
                c = o["C"](.155, .015, -.035); ax = unit(o["C"].vec(.35, .1, 1)); a_ = unit(np.cross(ax, o["C"].l)); b_ = np.cross(ax, a_); col = k.get("drumcol", (176, 44, 40)); dz = max(rig.depth(c), rig.depth(o["hip"]) + .05) + .03; q_ = rig.loft([(c + ax * u, a_ * .098, b_ * .098) for u in (-.075, 0, .075)], col, n=20, k=1, depth=dz); [q_.patch(0, 360, a1, a2, GOLD, out=1.04, n=20) for a1, a2 in ((0, .14), (.86, 1))]; [q_.line([(a, .12), (a + 18, .88), (a + 36, .12)], (240, 230, 206), rig.lw * 1.2) for a in range(0, 360, 36)]
                rig.begin(dz + .01); (rig.op_poly([c + ax * .076 + (a_ * math.cos(x) + b_ * math.sin(x)) * .094 for x in np.linspace(0, 6.28, 20)], rig.tone((244, 236, 214), ax), OUT, rig.lw) if float(np.dot(ax, rig.view)) > 0 else None); [rig.rod(h__ , h__ + unit(o["C"].vec(.9, s_ * -.25, -.35 + .5 * abs(math.sin(t * 7 + s_)))) * .14, .0045, WOOD, bias=.05) for h__, s_ in ((o["hR"], -1), (o["hL"], 1))]; T0 = o["C"](.03, .10, .30); rig.begin(dz - .02); rig.op_line([T0, o["C"](.09, .09, .12), c + b_ * .0 + ax * .07], (90, 62, 44), rig.h * .013)
            elif nm == "fife": rig.rod(o["hL"] + C.vec(.0, .05, .004), o["hR"] - C.vec(0, .07, .0), .0075, (120, 80, 48), bias=.05)
            elif nm == "musket":
                q.pop("rod", None); gun(rig, at, d, t=t, s=1.30, **q); d = unit(d); p_ = at + d * .60; e_ = V(p_[0], 0.0, p_[2]); rig.rod(e_, p_ - V(0, .03, 0), .008, WOOD, parts=3, bias=-.01); sd = unit(np.cross(d, V(0, 1, 0))) * .03; [rig.rod(p_ - V(0, .035, 0), p_ + s_ * sd + V(0, .03, 0), .006, STEEL_D, bias=.01) for s_ in (1, -1)]
            elif nm == "mug": a_ = C.vec(.25, -.1, 1) if q.get("tip", 0) < .5 else C.vec(-.6, .1, .8); a_ = unit(a_); c = at + a_ * .012; rig.tube([c - a_ * .045, c + a_ * .045], (.034, .038), (160, 112, 66), k=1, bias=.05, round_=(False, False)); rig.begin(rig.depth(c) + .06); rig.op_ell(c + a_ * .047, rig.h * .030, rig.h * .013, (250, 240, 214), OUT, rig.lw * .7)
            elif nm == "bread": rig.tube([at - C.l * .035, at, at + C.l * .035], (.018, .028, .018), (206, 150, 84), bias=.04)
            elif nm == "hammer": d = unit(d); rig.rod(at - d * .03, at + d * .20, .008, WOOD, bias=.02); sd = unit(np.cross(d, V(.2, .3, .9))); rig.rod(at + d * .20 - sd * .045, at + d * .20 + sd * .045, .020, STEEL_D, bias=.022)
            elif nm == "baton": d = unit(d); rig.rod(at - d * .08, at + d * .46, .0085, k.get("shaft", (90, 60, 40)), parts=2, bias=.02); rig.rod(at + d * .44, at + d * .48, .011, GOLD, bias=.021)
            elif nm == "sack": c = (o["hR"] + o["hL"]) / 2 + C.vec(.04, 0, .03); rig.tube([c - C.l * .10, c, c + C.l * .10], (.05, .075, .05), k.get("sackcol", (176, 146, 98)), bias=.05)
            elif nm == "cloth": rig.plate([o["hR"] + C.vec(.02, .02, .0), o["hL"] + C.vec(.02, -.02, 0), o["hL"] + C.vec(.05, -.02, -.07), o["hR"] + C.vec(.05, .02, -.07)], (244, 240, 230), bias=.04)
            elif nm == "shovel": d = unit(d); rig.rod(at - d * .12, at + d * .42, .009, WOOD, parts=2, bias=.01); e = at + d * .42; sd = unit(np.cross(d, rig.view)); rig.plate([e - sd * .05, e + sd * .05, e + sd * .045 + d * .09, e + d * .13, e - sd * .045 + d * .09], STEEL_D, bias=.012, nrm=rig.view)
            elif nm == "linstock": d = unit(d); rig.rod(at - d * .30, at + d * .42, .008, WOOD, parts=2, bias=.01); e = rig.P(at + d * .43); rig.begin(9); rig.op_ell(e, rig.h * .010, rig.h * .010, (255, 160, 60), (150, 60, 30), rig.lw * .5)
            elif nm == "rammer": d = unit(d); rig.rod(at - d * .25, at + d * .70, .009, WOOD, parts=3, bias=.01); rig.rod(at + d * .66, at + d * .78, .024, (96, 80, 66), bias=.012)
            elif nm == "shieldL": shield(rig, o["hL"] + unit(d) * .02, d, q.get("r", .2), *(k.get("sh") or ("hoplon", BRONZE, (150, 40, 36))))
            elif nm == "thumb": rig.begin(rig.depth(at) + .05); rig.op_line([at, at + V(0, .05, 0)], OUT, .020 * rig.h + 2 * rig.lw); rig.op_line([at, at + V(0, .05, 0)], rig.tones(CASTX[self.who]["skin"])[1], .020 * rig.h)
            elif nm == "chain": a, b = o["wR"], o["wL"]; rig.begin(max(rig.depth(a), rig.depth(b)) + .04); [rig.op_ell(a + (b - a) * u - V(0, .05 * math.sin(math.pi * u), 0), rig.h * .009, rig.h * .007, None or (120, 122, 130), OUT, rig.lw * .7) for u in np.linspace(0, 1, 7)]; [rig.op_line([p - C.vec(.02, 0, 0), p + C.vec(.02, 0, 0)], (96, 98, 106), rig.h * .020) for p in (a, b)]


def pen_shadow(pen, x, g, h, psi, k=1.0):
    pen.ellipse(x + .01 * h, g + .008 * h, .12 * h * k, .020 * h, fill=(30, 22, 24, 92), outline=None, w=0)


from humo16 import powder


# ------------------------------------------------------------------ crowds: rendered once per variant, then stamped (hundreds of men)
_SPR = {}; _RS = {}; _BLK = {}; _depth = [0]
def sprite(who, psi, act, ph, n_ph, h, key, kw):
    q = (who, round(psi / 7.5), act, ph, h, key, tuple(sorted((a, str(b)) for a, b in kw.items())))
    if q not in _SPR:
        ww, hh = int(h * 2.9), int(h * 2.9); p = Pen((ww, hh)); per = kw.get("cyc", 1.0); f = Fig(who, ww / 2, hh - h * .35, h, psi, act, seed=0.0, **{a: b for a, b in kw.items() if a not in ("cyc", "march")})
        if kw.get("march"):   # walking in place, the block moves
            sp = CASTX[who]; rig = Rig(ww / 2, hh - h * .35, h * sp["tall"], key, pitch=kw.get("pitch", 8)); run = kw["march"] == "run"; P = stride_pose(ph / n_ph, .56 if run else .34, run=run); wp = kw.get("wp", KITX.get(who)); Wp = []; wp, f.real = real_of(wp) if not isinstance(wp, tuple) else (wp, None); bl = kw.get("sh", SHX.get(who))
            if wp in ("pike", "spear") or isinstance(wp, tuple): P.update(R=(.11, -.13, .64), fistR=True, rd=(.6, .1, .6)); Wp = [("pole", (-.14, -.03, 1) if not run else (1, 0, .25), dict(behind=.42, ln=2.1 if wp != "spear" else 1.45))]
            elif wp == "arquebus": P.update(R=(.12, -.10, .60), L=(.18, .03, .74), fist=True); Wp = [("gun", (.3, .45, 1), {})]
            elif wp in ("kilij", "estoque", "xiphos"): P.update(R=(.06, -.20, .95) if run else P["R"], fistR=True); Wp = [(wp, (.2, .1, 1) if run else (.4, -.1, -.9), {})]
            if run: P.update(brow="angry", mouth="shout")
            rf = kw.get("techo")
            if rf: q_, Wp = ACT["tortuga"](kw, 0.0, 0.0, wp); P.update({a_: q_[a_] for a_ in ("R", "L", "fist", "rd", "ld", "sn", "su", "so")})
            pen_shadow(p, ww / 2, hh - h * .35, h, psi); (None if P.get("sn") is not None else P.update(R3.CARRY if not run else dict(L=(.18, .06, .60)), fistL=True) if bl else None); o = human(rig, sp, P, psi=psi, t=ph); f._weapons(rig, o, Wp, kw, 0.0, wp); (R3.scutum(rig, o["wL"] + ground(psi).vec(*P["so"]), ground(psi).vec(*P["sn"]), ground(psi).vec(*P["su"]), bl) if bl and P.get("sn") is not None else R3.scutum(rig, o["wL"] + o["C"].vec(.055, 0, 0), o["C"].vec(*((1, .14, .05) if run else R3.turned(psi))), V(0, 1, 0), bl) if bl else None); rig.flush(p, floor=(hh - h * .35, key))
        else: f.draw(p, ph / n_ph * per, 10, key)
        im = p.img; bb = im.getbbox() or (0, 0, 2, 2); im = im.crop(bb); _SPR[q] = (im, (ww / 2 * SS - bb[0], (hh - h * .35) * SS - bb[1]))
    return _SPR[q]


def crowd(pen, t, men, key="day", h0=200, n_ph=6, rate=1.0):
    """men = [(who, x, g, h, psi, act, kw)]; drawn back to front"""
    if _depth[0] == 0 and len(men) > 12 and all(m[5] == "idle" and not m[6].get("march") for m in men):      # nobody moves: the whole block is one picture
        kq = (key, tuple((m[0], round(m[1], 1), round(m[2], 1), round(m[3], 1), round(m[4], 1)) for m in men), tuple(sorted((a, str(b)) for a, b in men[0][6].items())))
        if kq not in _BLK:
            if len(_BLK) > 5: _BLK.clear()
            p2 = Pen(); _depth[0] = 1; crowd(p2, t, men, key, h0, n_ph, rate); _depth[0] = 0; bb = p2.img.getbbox(); _BLK[kq] = (p2.img.crop(bb), bb[:2]) if bb else None
        if _BLK[kq]: pen.img.alpha_composite(*_BLK[kq])
        return
    for i, (who, x, g, h, psi, act, kw) in enumerate(sorted(men, key=lambda m: m[2])):
        if x < -h or x > W + h or g - h * 2.4 > H: continue
        ph = int((t * rate + (i * 37 % 17) / 17) * n_ph) % n_ph if (kw.get("march") or act not in ("idle",)) else 0; hq = max(60, int(round(min(h, 520) / 40)) * 40)
        im, (ax, ay) = sprite(who, psi, act, ph, n_ph, hq, key, kw); k = h / hq
        from PIL import Image
        if abs(k - 1) > .02:
            q_ = (id(im), round(k, 2)); k = round(k, 2)
            if q_ not in _RS:
                if len(_RS) > 1500: _RS.clear()
                _RS[q_] = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.BILINEAR)
            im = _RS[q_]; ax *= k; ay *= k
        bx, by = int(x * SS - ax), int(g * SS - ay); sx, sy = max(0, -bx), max(0, -by)
        if bx < pen.img.width and by < pen.img.height and sx < im.width and sy < im.height: pen.img.alpha_composite(im, (max(0, bx), max(0, by)), (sx, sy))
