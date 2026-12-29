# -*- coding: utf-8 -*-
"""v12 — the new people: a volumetric body (rig3) dressed layer by layer, face painted on a turning head.
human(rig, spec, pose, root=(X, Z), psi=heading)  adds one person to a Rig and returns the anchors (hands, head, hips)
Pose keys: hip, lean, roll, twist, hy/hp/hr (head yaw / pitch / roll), R, L (hands: forward, left+, up), fR, fL (feet), toes, eyes, brow, mouth, gaze, rd/ld (hand direction), fist"""
import math
import numpy as np
from rig3 import V, Rig, Frame, ground, ik, unit, OUT, mixc, clamp

HH = 0.162      # head height (a little larger than life: the face must read in a wide shot)
STEEL = (176, 182, 192); STEEL_D = (128, 134, 146); BRONZE = (190, 138, 70); GOLD = (214, 172, 70); WOOD = (134, 94, 58); LEATHER = (112, 74, 46); WHITE = (240, 236, 226); BLACK = (44, 40, 44)
RED = (176, 40, 36)


def S(**k):
    d = dict(sex="m", age=34, skin=(222, 178, 138), hair=(60, 42, 30), style="short", beard=None, hat=None, torso="doublet", c1=(150, 44, 38), c2=(120, 36, 36), c3=(226, 200, 140), legs="trunk", hose=(110, 60, 44), shoe=(70, 50, 38), boot=False,
             belt=LEATHER, build=1.0, tall=1.0, sleeve="long", puff=True)
    d.update(k); return d


# ------------------------------------------------------------------ head
HEAD = [(0.00, .17, .09, .10), (0.07, .135, .22, .20), (0.18, .085, .34, .295), (0.34, .035, .425, .372), (0.50, .01, .46, .398), (0.66, -.005, .47, .40), (0.80, -.015, .44, .375), (0.92, -.02, .31, .265), (1.0, -.02, .10, .09)]


EYES = [(74, 46, 30), (74, 46, 30), (96, 66, 36), (64, 88, 74), (70, 98, 124), (58, 40, 30)]
def op_(e): return {"closed": 0, "happy": 0, "squint": .3, "half": .5}.get(e, 1)


def _head(rig, sp, P, F, dep):
    u = HH * sp.get("head_k", 1.0); fem = sp["sex"] == "f"; child = sp["age"] < 14; old = sp["age"] >= 56; sk = sp["skin"]; hair = sp["hair"]; E = lambda f, l, v: F.o + (F.f * f + F.l * l + F.u * v) * u; lw = rig.lw
    ring = lambda v, rf, rl, cf=0.0, tilt=0.0, cl=0.0: (E(cf, cl, v), (F.f * rf + F.u * tilt) * u, F.l * rl * u)
    jaw = 0.90 if fem else (0.94 if child else 1.06); facing = float(np.dot(F.f, rig.view)); side = float(np.dot(F.l, rig.view)); hat = sp.get("hat"); hat = hat if isinstance(hat, (tuple, list)) else (hat,)
    hid = hat[0] in ("turban", "bork", "great_turban", "corinthian", "mitre", "tiara", "ghutra", "ottohelm", "papal", "doge", "persian", "armet", "coif", "hood")
    if sp["style"] == "long" and hat[0] not in ("armet",): rig.begin(dep - 0.05 if facing > -0.2 else dep + 0.06); rig.loft([ring(.86, .46, .43, -.06), ring(.5, .50, .50, -.10), ring(.1, .40, .50, -.16), ring(-.22, .28, .44, -.2)], hair, own=False, k=2, n=14, caps=(False, False))
    rig.begin(dep); h = rig.loft([ring(v, rf, rl * (jaw if v < 0.3 else 1.0), cf) for v, cf, rf, rl in HEAD], sk, own=False, n=24, k=3); at = lambda phi, v, out=1.0: h.p(phi, _v(v), out)
    ink = mixc(sk, (70, 30, 24), 0.75); dk = mixc(sk, (150, 70, 50), 0.35)
    # ears
    for s in (1, -1):
        if hat[0] in ("bork", "corinthian", "armet", "coif", "hood", "ottohelm") or sp["style"] == "long": break
        if side * s > -0.25:
            c = E(-.02, s * .40, .47); a = unit(F.f * 0.9 + F.l * s * 0.5) * u * .075; b = F.u * u * .125; pts = [c + a * math.cos(q) + b * math.sin(q) for q in np.linspace(0, 2 * math.pi, 12)[:-1]]; rig.op_poly(pts, rig.tone(sk, F.l * s), OUT, lw)
            rig.op_line([c + a * .4 + b * .4, c - a * .1 + b * .1, c + a * .1 - b * .5], ink, lw * .6)
    def wp(phi, v, dx, dy, out=1.012):      # point on the face, moved in its tangent plane (head units)
        p, n = at(phi, v, out); t = unit(F.l - n * float(np.dot(F.l, n))); w = np.cross(n, t) if float(np.dot(np.cross(n, t), F.u)) > 0 else -np.cross(n, t); return p + (t * dx + w * dy) * u
    vis = lambda phi, v=.5: float(np.dot(at(phi, v)[1], rig.view))
    eyes, brow, mouth = P.get("eyes", "open"), P.get("brow", "neutral"), P.get("mouth", "line"); gx, gy = P.get("gaze", (0, 0))
    ep = 27 if not child else 25; ev = .49; ex, ey = (.098, .066) if not fem else (.098, .076); ex, ey = (ex * 1.12, ey * 1.25) if child else (ex, ey); bc = mixc(hair, (40, 28, 24), 0.3) if sum(hair) < 520 else (170, 160, 150)
    for s in (1, -1):
        ph = ep * s
        if vis(ph) < 0.10: continue
        if old: rig.op_line([wp(ph, ev, dx, -.10 + abs(dx) * .3) for dx in (-.07, 0, .07)], dk, lw * .7)
        op = {"open": 1.0, "wide": 1.35, "half": 0.55, "closed": 0.0, "squint": 0.42, "happy": 0.0, "sad": 0.75}.get(eyes, 1.0)
        if op <= 0.05: cv = .035 if eyes == "happy" else -.03; rig.op_line([wp(ph, ev, dx, cv * (1 - (dx / ex) ** 2)) for dx in np.linspace(-ex, ex, 6)], (46, 28, 24), lw * 1.5)
        else:
            q = [wp(ph, ev, ex * math.cos(a), ey * op * math.sin(a) * (1.0 if math.sin(a) > 0 else .72)) for a in np.linspace(0, 2 * math.pi, 15)[:-1]]; rig.op_poly(q, rig.amb((250, 246, 238)), None); tow = clamp(side * 0.10, -.04, .04); ix = clamp(gx * .05 + tow, -.05, .05); iy = gy * .03; r = .050
            for rr, c in ((r, EYES[int(sum(sk) + sum(hair) * 7 + sp["age"]) % len(EYES)] if sp.get("eye") is None else sp["eye"]), (r * .52, (22, 14, 14))): rig.op_poly([wp(ph, ev, clamp(ix + rr * math.cos(a), -ex, ex), clamp(iy + rr * math.sin(a), -ey * op * .72, ey * op)) for a in np.linspace(0, 2 * math.pi, 11)[:-1]], c, None)
            c = wp(ph, ev, ix - .016, min(iy + .022, ey * op * .6)); rr = max(0.8, rig.h * u * .013); rig.op_ell(c, rr, rr, (255, 255, 252))
            rig.op_line([wp(ph, ev, dx, ey * op * (1 - (dx / ex) ** 2) + .004) for dx in np.linspace(-ex * 1.05, ex * 1.05, 7)], (40, 24, 20), lw * (1.5 if not fem else 1.9)); rig.op_line([wp(ph, ev, dx, -ey * op * .72 * (1 - (dx / ex) ** 2)) for dx in np.linspace(-ex * .8, ex * .8, 5)], dk, lw * .6)
        i0, o0, mid = {"neutral": (.115, .125, .155), "angry": (.065, .165, .13), "focused": (.085, .135, .125), "sad": (.185, .095, .16), "worried": (.18, .11, .16), "raised": (.18, .175, .215), "skeptic": ((.19, .19, .23) if s > 0 else (.085, .12, .12)), "fear": (.21, .15, .21)}.get(brow, (.115, .125, .155)); bw = .030 if not fem else .016
        up = [wp(ph, ev, s * -.105, i0 + bw), wp(ph, ev, 0, mid + bw), wp(ph, ev, s * .12, o0 + bw * .4)]; dn = [wp(ph, ev, s * .12, o0 - bw * .2), wp(ph, ev, 0, mid - bw), wp(ph, ev, s * -.105, i0 - bw)]; rig.op_poly(up + dn, rig.amb(bc), None)
    # cheeks, lip, crease of the lid (v16)
    if facing > .1 and rig.h > 240:
        for s in (1, -1):
            if vis(s * 40, .34) > .12: rig.op_poly([wp(s * 40, .335, .085 * math.cos(a), .050 * math.sin(a), 1.012) for a in np.linspace(0, 6.28, 13)[:-1]], rig.tone(mixc(sk, (214, 92, 74), .11 if not fem else .20), at(s * 40, .34)[1]), None)
            if vis(ep * s) > .1 and op_(eyes) > .3: rig.op_line([wp(ep * s, ev, dx, ey * (1.42 - (dx / ex) ** 2 * .55)) for dx in np.linspace(-ex * .8, ex * .9, 5)], dk, lw * .6)
        if not sp.get("beard") or sp.get("beard") == "stubble": rig.op_line([wp(0, .165, dx, -.052 - .006 * math.cos(dx * 20), 1.015) for dx in (-.045, 0, .045)], mixc(sk, (120, 50, 40), .40), lw * .8)
    # nose: real volume, so the profile and the three-quarter view both read
    if facing > -0.30:
        nb, nt, ns = E(.445, 0, .50), E(.60 if not child else .54, 0, .335), E(.45, 0, .285); al, ar = E(.455, .078, .31), E(.455, -.078, .31); far = al if side > 0 else ar; near = ar if side > 0 else al
        near, far = (al, ar) if float(np.dot(F.l, rig.view)) > 0 else (ar, al); sn = F.l if near is al else -F.l
        rig.op_poly([nb, nt, far, nb], rig.tone(sk, -sn)); rig.op_poly([nb, nt, ns, near], rig.tone(sk, unit(sn + F.f * .3)))
        pr = abs(side); rig.op_line([near, ns + (near - ns) * .3, nt + (ns - nt) * .25, nt], ink, lw * .8)
        if pr > 0.35: rig.op_line([nb + (nt - nb) * max(0, .9 - pr), nt, ns], OUT, lw * (0.6 + .6 * pr))
        else: rig.op_line([nt, ns, far], ink, lw * .7)
        rig.op_poly([near + (ns - near) * k + F.u * u * q for k, q in ((.15, .012), (.6, .018), (.65, -.004), (.2, -.006))], mixc(sk, (60, 24, 20), .6))
    if old or sp["age"] > 46:
        for s in (1, -1):
            if vis(s * 24, .3) > .15: rig.op_line([at(s * 17, .34)[0], at(s * 27, .26)[0], at(s * 29, .19)[0]], dk, lw * .7)
    # beard below the mouth, then the mouth
    bd = sp.get("beard"); bc2 = sp.get("beard_col") or hair
    if bd:
        ln = {"short": .02, "full": .10, "long": .34, "goatee": .07, "stubble": 0}.get(bd, .05)
        if bd == "goatee": h.patch(-22, 22, _v(.0), _v(.13), bc2, out=1.10)
        elif bd == "mustache": [rig.op_poly([wp(0, .25, s * .01, .03, 1.10), wp(0, .25, s * .13, .0, 1.10), wp(0, .25, s * .19, -.16, 1.08), wp(0, .25, s * .12, -.10, 1.09), wp(0, .25, s * .04, -.03, 1.10)], rig.tone(bc2, F.f), OUT, lw * .7) for s in (1, -1)]
        elif bd != "stubble":
            h.patch(-104, 104, _v(.0), _v(.205), bc2, out=1.07, n=16); [h.patch(s * 62, s * 100, _v(.18), _v(.50), bc2, out=1.04, n=4) for s in (1, -1)]
            if rig.h > 300: [h.line([(a, _v(.17)), (a * .96, _v(.03))], mixc(bc2, (30, 20, 18), .45), lw * .6, 1.08) for a in (-84, -66, -48, -31, 31, 48, 66, 84)]
            if ln > .04 and facing > -.6:
                tip = E(.22 + (.06 if bd == "long" else 0), 0, -ln); pts = [at(q, .05, 1.07)[0] for q in (-78, -50, -25, 0, 25, 50, 78)]; rig.op_line([pts[0], (pts[1] + tip) / 2 + (pts[1] - pts[3]) * .25, tip, (pts[5] + tip) / 2 + (pts[5] - pts[3]) * .25, pts[-1]], OUT, lw * 2); rig.op_poly([pts[0], (pts[1] + tip) / 2 + (pts[1] - pts[3]) * .25, tip, (pts[5] + tip) / 2 + (pts[5] - pts[3]) * .25, pts[-1]] + pts[::-1][1:-1], rig.tone(bc2, unit(F.f + F.u * .2)))
                if ln > .2: [rig.op_line([at(q, .07, 1.08)[0], at(q, .05, 1.07)[0] * .25 + tip * .75], mixc(bc2, (40, 26, 22), .4), lw * .6) for q in (-28, 0, 28)]
        else: h.patch(-95, 95, _v(.0), _v(.22), mixc(sk, hair, .30), out=1.01, n=12)
    if facing > -.12:
        mv = .165; W_ = .105 if not fem else .085; M = lambda dx, dy: wp(dx / .0072 * 1.0, mv, 0, dy, 1.02 if not bd else 1.085); n_ = np.linspace(-W_, W_, 7); dark = (92, 30, 28)
        if bd and bd not in ("goatee", "stubble"): pass
        if mouth in ("line", "smile", "frown", "smirk", "grim"):
            k = {"line": 0, "smile": .035, "frown": -.032, "smirk": .012, "grim": -.012}[mouth]; rig.op_line([M(dx, k * ((dx / W_) ** 2 - .4)) for dx in n_], dark, lw * 1.35)
        else:
            oh, sx = {"talk": (.050, .80), "o": (.062, .52), "shout": (.105, .95), "scream": (.125, 1.0), "open": (.055, .8), "laugh": (.085, 1.1), "grit": (.040, 1.05), "gasp": (.075, .6)}.get(mouth, (.05, .8)); oh *= P.get("mouth_open", 1.0)
            top = [M(dx * sx, oh * .45 * (1 - (dx / W_) ** 2) + (.02 * (dx / W_) ** 2 if mouth == "laugh" else 0)) for dx in n_]; bot = [M(dx * sx, -oh * (1 - (dx / W_) ** 2)) for dx in n_[::-1]]; rig.op_poly(top + bot, (74, 22, 24), dark, lw)
            if mouth in ("shout", "scream", "laugh", "grit"): rig.op_poly([M(dx * sx * .85, oh * .42 * (1 - (dx / W_) ** 2)) for dx in n_] + [M(dx * sx * .8, (oh * .05 if mouth != "grit" else -oh * .8) * (1 - (dx / W_) ** 2 * .6)) for dx in n_[::-1]], (244, 238, 226))
        if bd and bd not in ("stubble", "mustache"): rig.op_poly([wp(0, .235, dx, .022 - abs(dx) * .12, 1.10) for dx in np.linspace(-.15, .15, 7)] + [wp(0, .235, dx, -.026 - abs(dx) * .28, 1.10) for dx in np.linspace(.15, -.15, 7)], rig.tone(bc2, F.f))
    if sp.get("scar") and vis(38, .4) > .1: rig.op_line([at(32, .56)[0], at(40, .36)[0]], (170, 70, 60), lw * 1.1)
    if P.get("sweat"): [rig.op_ell(at(s, .72 - .03 * i, 1.03)[0], lw * 1.3, lw * 2.0, (214, 234, 246), OUT, lw * .4) for i, s in enumerate((-40, 35, 10)) if vis(s, .7) > .1]
    if P.get("dirt") or sp.get("dirt"): [h.patch(a, a + 16, _v(v), _v(v + .07), mixc(sk, (70, 54, 46), .42), out=1.011, n=2) for a, v in ((38, .30), (-52, .42), (8, .74)) if not hid or v < .6]
    # hair
    if sp["style"] != "bald" and not hid:
        st = sp["style"]; full = hat[0] is None or hat[0] in ("knot", "diadem", "cinta", "laurel", "gafas")
        if st in ("short", "curly", "bob", "bun", "long", "tonsure"):
            back = .10 if st == "bob" else .27; h.patch(96, 264, _v(back), _v(.80 if not full else .80), hair, out=1.07, n=14)
            for s in (1, -1): h.patch(s * 74, s * 98, _v(.46), _v(.80), hair, out=1.05, n=3)
            if st == "bob": [h.patch(s * 62, s * 100, _v(.12), _v(.8), hair, out=1.13, n=3) for s in (1, -1)]
            if full and st != "tonsure":
                rig.loft([ring(.70, .50, .435, -.02, .10), ring(.84, .48, .425, -.03, .05), ring(.97, .36, .32, -.04), ring(1.05, .12, .11, -.05)], hair, own=False, n=18, k=3, caps=(False, True))
                if facing > -.2 and sp["age"] < 64:      # the hair falls on the forehead in locks instead of ending like a cap
                    fz = [(-84, .60), (-70, .70), (-60, .63), (-44, .72), (-33, .655), (-14, .735), (-4, .66), (16, .74), (30, .665), (44, .73), (58, .63), (70, .70), (84, .60)]; fz = [(a + (int(sum(hair)) % 9 - 4), v + .012) for a, v in fz]; g_ = [(a, v) for a, v in fz if h.face(a, _v(v)) > -.05]
                    if len(g_) > 2: up_ = [at(a, .86, 1.10)[0] for a, v in g_[::-1]]; lo_ = [at(a, v, 1.085)[0] for a, v in g_]; rig.op_poly(lo_ + up_, rig.tone(hair, unit(F.f + F.u * .4)), None); rig.op_line(lo_, OUT, lw * 1.1)
                if st != "curly" and rig.h > 240: q_ = rig.loft([ring(.80, .492, .430, -.025, .06), ring(.93, .40, .355, -.035)], hair, own=False, n=18, k=2, caps=(False, False), ink=False); [q_.line([(a, .1), (a * .8, .95)], mixc(hair, (24, 16, 14), .5) if i % 2 else mixc(hair, (236, 206, 160), .28), lw * .8, 1.01) for i, a in enumerate((-78, -52, -30, -9, 12, 34, 56, 80))]
                if st == "curly": [rig.op_ell(E(math.cos(a) * .46, math.sin(a) * .42, .82 + .12 * math.sin(a * 3)), rig.h * u * .10, rig.h * u * .09, rig.tone(hair, F.u), OUT, lw * .6) for a in np.linspace(0, 6.28, 11) if float(np.dot(F.f * math.cos(a) + F.l * math.sin(a), rig.view)) > -.2]
            if st == "tonsure": rig.loft([ring(.66, .49, .43, -.02), ring(.80, .465, .405, -.02)], hair, own=False, n=18, k=2, caps=(False, False)); h.patch(-180, 180, _v(.80), _v(.99), sk, out=1.01, n=20)
            if st == "bun": c = E(-.50, 0, .78); rig.op_ell(c, rig.h * u * .17, rig.h * u * .16, rig.tone(hair, F.u), OUT, lw) if facing < .75 else None
    if sp.get("bandage") or P.get("bandage"): h.patch(-180, 180, _v(.62), _v(.76), (232, 224, 208), out=1.10, n=24, line=lw * .6); h.patch(18, 40, _v(.64), _v(.75), (176, 60, 52), out=1.115, n=2)
    if hat[0]: _hat(rig, sp, hat, F, u, ring, E, h, dep, facing, lw)
    return E


_VS = [q[0] for q in HEAD]
def _v(v):   # height inside the head -> loft parameter (rings are not evenly spaced)
    return float(np.interp(v, _VS, np.linspace(0, 1, len(_VS))))


def _brim(rig, inner, outer, col, dep, n=28):
    """a hat brim: inner(phi), outer(phi) -> points; the far half goes behind the head, the near half in front"""
    A = [(inner(q), outer(q)) for q in np.linspace(0, 2 * math.pi, n + 1)]; far, near = [], []
    for (a, b), (c, d) in zip(A, A[1:]):
        m = (b + d) / 2; k = sum(a) * 0; (far if rig.depth(m) < rig.depth((sum(p[0] for p in A) / len(A))) else near).append((a, b, d, c))
    for lst, e in ((far, -0.06), (near, 0.012)):
        rig.begin(dep + e)
        for q in lst: rig.op_line(list(q) + [q[0]], OUT, rig.lw * 1.9)
        for q in lst: nm = unit(np.cross(q[1] - q[0], q[3] - q[0])); nm = nm if float(np.dot(nm, rig.view)) > 0 else -nm; rig.op_poly(q, rig.tone(col, nm))


def _ridge(rig, P, tw, col, lw):
    for a, b in zip(P, P[1:]):
        n = unit(np.cross(b - a, tw)); n = n if n[1] > 0 or abs(n[1]) < .02 else -n
        q = [a + tw, b + tw, b - tw, a - tw]; rig.op_line([q[0], q[1]], OUT, lw * 2); rig.op_line([q[2], q[3]], OUT, lw * 2); rig.op_poly(q, rig.tone(col, n))


def _plume(rig, base, up, back, col, dep, t=0.0, s=1.0, n=3):
    if col is None: return
    for i in range(n):
        rig.begin(dep + .02 + i * .002); k = 1 - i * .14; sw = math.sin(t * 2.2 + i) * .03; P = [base, base + up * .07 * s * k + back * .02 * s, base + up * (.13 + sw) * s * k + back * .08 * s * k, base + up * (.11 - i * .02) * s * k + back * (.17 + sw) * s * k, base + up * (.04 - i * .03) * s * k + back * (.215 + i * .01) * s * k]
        sd = unit(np.cross(up, back)) * .050 * s * k; wd = (.35, 1.0, 1.25, 1.0, .15); nrm = unit(up + back * .2); a = [p + (up * .022 + sd * .5) * w * s for p, w in zip(P, wd)]; b = [p - (up * .022 + sd * .5) * w * s for p, w in zip(P, wd)]; rig.op_poly(a + b[::-1], rig.tone(mixc(col, (255, 255, 255), .0 + i * .08), nrm), OUT, rig.lw * .8); rig.op_line(P[1:], mixc(col, (40, 20, 20), .35), rig.lw * .6)


def _hat(rig, sp, hat, F, u, ring, E, h, dep, facing, lw):
    k = hat[0]; c = hat[1] if len(hat) > 1 else BLACK; c2 = hat[2] if len(hat) > 2 else None; L = lambda rs, col, **q: rig.loft(rs, col, own=False, n=24, **{"k": 3, "caps": (False, True), **q}); t = sp.get("_t", 0.0)
    if k in ("morion", "cabasset", "celada"):
        st = c if len(hat) > 1 and c is not None else STEEL
        if k == "celada":    # open burgonet / sallet with cheek pieces
            rig.begin(dep + .004); h.patch(98, 262, _v(.14), _v(.75), st, out=1.14, n=14, line=lw * .8); [h.patch(s * 66, s * 100, _v(.10), _v(.72), st, out=1.12, n=3, line=lw * .8) for s in (1, -1)]
            s_ = L([ring(.64, .55, .47, -.01, .03), ring(.84, .53, .455, -.02), ring(1.02, .37, .32, -.03), ring(1.12, .10, .09, -.04)], st); _brim(rig, lambda q: E(math.cos(q) * .53 - .01, math.sin(q) * .46, .68), lambda q: E(math.cos(q) * (.53 + .20 * max(0, math.cos(q)) ** 2) - .01, math.sin(q) * .48, .68 + .02 * math.cos(q)), st, dep)
        else:
            hi = 1.20 if k == "morion" else 1.28; rig.begin(dep + .004); s_ = L([ring(.66, .52, .455, -.01), ring(.82, .52, .45, -.01), ring(1.0, .43, .37, -.01), ring(hi - .06, .24, .20, -.02), ring(hi, .07, .06, -.03)], st)
            s_.patch(0, 360, .02, .12, mixc(st, GOLD, .6), out=1.02, n=24)
            if k == "morion":     # comb along the crown
                P = [E(.44 * math.cos(a) - .01, 0, .78 + .62 * math.sin(a)) for a in np.linspace(.35, math.pi - .35, 9)]; Q = [E(.40 * math.cos(a) - .01, 0, .78 + .42 * math.sin(a)) for a in np.linspace(math.pi - .35, .35, 9)]; tw = F.l * u * .035
                rig.op_poly([p + tw for p in P] + [p + tw for p in Q], rig.tone(st, F.l if float(np.dot(F.l, rig.view)) > 0 else -F.l), OUT, lw); _ridge(rig, P, tw, st, lw * .8)
            fl = .17 if k == "morion" else .05; _brim(rig, lambda q: E(math.cos(q) * .51 - .01, math.sin(q) * .45, .68), lambda q: E(math.cos(q) * (.53 + .33 * math.cos(q) ** 2) - .01, math.sin(q) * (.60 if k == "morion" else .56), .64 + fl * math.cos(q) ** 4 * 1.5), st, dep)
        if c2: _plume(rig, E(-.36, .22, .80), F.u, unit(-F.f * .8 + F.l * .6), c2, dep + (.03 if facing < .3 else -.02), t, .95)
    elif k in ("bonnet", "beret"):
        rig.begin(dep + .004); L([ring(.70, .50, .435, -.01, .05), ring(.80, .52, .455, -.02, .05)], mixc(c, BLACK, .3), caps=(False, False)); L([ring(.78, .56, .52, -.02, .06), ring(.88, .70, .66, -.04, .08), ring(.97, .60, .56, -.06, .06), ring(1.02, .20, .18, -.06)], c)
        if c2: _plume(rig, E(-.10, .52, .88), F.u, unit(-F.f * .7 + F.l * .7), c2, dep + (.03 if float(np.dot(F.l, rig.view)) > -.3 else -.04), t, .9)
    elif k == "hat": rig.begin(dep + .004); L([ring(.70, .50, .44, 0), ring(.95, .46, .40, -.02), ring(1.12, .36, .31, -.03)], c); _brim(rig, lambda q: E(math.cos(q) * .50, math.sin(q) * .44, .72), lambda q: E(math.cos(q) * .80, math.sin(q) * .76, .70), c, dep); rig.begin(dep + .02); (_plume(rig, E(-.1, .46, .80), F.u, -F.f, c2, dep + .03, t) if c2 else None)
    elif k == "cap": rig.begin(dep + .004); L([ring(.68, .50, .435, -.01, .04), ring(.86, .49, .43, -.02, .03), ring(1.0, .36, .32, -.03), ring(1.06, .10, .10, -.03)], c)
    elif k in ("turban", "great_turban"):
        big = k == "great_turban"; m = 1.35 if big else 1.0; cap = c2 or (166, 40, 40); rig.begin(dep + .004); h.patch(104, 256, _v(.22), _v(.66), sp["hair"], out=1.05, n=10); rig.loft([ring(1.0, .40, .36, -.04), ring(1.0 + .34 * m, .33, .30, -.05), ring(1.0 + .52 * m, .13, .12, -.05)], cap, own=False, n=18, caps=(False, True))
        s_ = L([ring(.60, .50, .44, -.01, .07), ring(.70, .62 * (1 + .12 * big), .56 * (1 + .12 * big), -.02, .06), ring(.70 + .22 * m, .68 * (1 + .18 * big), .62 * (1 + .18 * big), -.03, .04), ring(.70 + .42 * m, .58 * (1 + .12 * big), .53 * (1 + .12 * big), -.04), ring(.70 + .52 * m, .36, .33, -.04)], c)
        for a in range(-180, 180, 36): s_.line([(a + 60 * q, .10 + .80 * q) for q in np.linspace(0, 1, 8)], mixc(c, (110, 96, 100), .6), lw * .8, 1.01)
        if len(hat) > 3: rig.op_line([E(.60, 0, .86), E(.58, 0, 1.10 + .3 * m), E(.50, .03, 1.30 + .4 * m)], OUT, lw * 2.4); rig.op_ell(E(.64, 0, .88), rig.h * u * .07, rig.h * u * .08, hat[3], OUT, lw); _plume(rig, E(.60, 0, .98), F.u, -F.f, (236, 232, 224), dep + .03, t, 1.0, 2)
    elif k == "bork":     # janissary cap: tall white felt folding down the back, metal sheath on the brow
        pts = [E(-.02, 0, .78), E(-.02, 0, 1.25), E(-.14, 0, 1.62), E(-.46, 0, 1.70), E(-.70, 0, 1.30), E(-.74, 0, .70), E(-.72, 0, .22)]; rad = (.40, .39, .37, .34, .34, .36, .38); rr = []
        for i, p in enumerate(pts): T = unit(pts[min(6, i + 1)] - pts[max(0, i - 1)]); n_ = unit(np.cross(F.l, T)); rr.append((p, n_ * u * (.40, .36, .24, .13, .10, .09, .08)[i], F.l * u * rad[i]))
        bk = facing < .15; rig.begin(dep + (.05 if bk else -.03)); rig.loft(rr if bk else rr[2:], c, own=False, n=18, k=3, caps=(False, True)); rig.begin(dep + .004); rig.loft(rr[:4], c, own=False, n=18, k=3, caps=(False, False)) if not bk else None; rig.begin(dep + .006)
        b_ = L([ring(.60, .50, .44, -.01, .05), ring(.84, .49, .43, -.02, .04)], c2 or GOLD, caps=(False, False), k=2); b_.line([(q, .5) for q in range(-180, 181, 15)], mixc(c2 or GOLD, BLACK, .4), lw * .9); h.patch(98, 262, _v(.30), _v(.66), sp["hair"], out=1.05, n=10)
        if facing > -.2: rig.op_poly([E(.50, -.06, .66), E(.50, .06, .66), E(.47, .075, 1.22), E(.47, -.075, 1.22)], rig.tone(GOLD, F.f), OUT, lw * .8)
        if len(hat) > 3: _plume(rig, E(.48, 0, 1.15), F.u, -F.f, hat[3], dep + .04, t, 1.25, 2)
    elif k == "ottohelm":  # turban helmet: pointed bowl, nasal, mail
        rig.begin(dep + .004); h.patch(64, 296, _v(.02), _v(.62), (120, 124, 134), out=1.15, n=16, line=lw * .8); [h.line([(a, _v(v)) for a in range(66, 296, 12)], (70, 72, 82), lw * .7, 1.16) for v in (.12, .24, .36, .48)]
        s_ = L([ring(.58, .53, .46, -.01, .02), ring(.78, .53, .46, -.01), ring(1.0, .40, .35, -.02), ring(1.22, .17, .15, -.03), ring(1.46, .03, .03, -.03)], c if len(hat) > 1 else STEEL); s_.patch(0, 360, .02, .15, GOLD, out=1.02, n=24); [s_.line([(a, .2), (a, .75)], STEEL_D, lw * .7) for a in range(0, 360, 30)]
        if facing > -.1: rig.op_poly([E(.54, -.03, .74), E(.54, .03, .74), E(.60, .03, .40), E(.60, -.03, .40)], rig.tone(GOLD, F.f), OUT, lw * .7)
        if c2: _plume(rig, E(-.03, 0, 1.44), F.u, -F.f, c2, dep + .03, t, .9, 2)
    elif k == "corinthian":   # Greek hoplite: bronze bowl, cheek plates, horsehair crest
        rig.begin(dep + .004); s_ = L([ring(.02, .46, .42, .03), ring(.30, .52, .45, .02), ring(.66, .54, .47, -.01), ring(.92, .42, .37, -.03), ring(1.08, .12, .11, -.04)], c if len(hat) > 1 and c else BRONZE)
        if facing > -.15:
            for s in (1, -1): s_.patch(s * 8, s * 42, .46, .58, (40, 28, 26), out=1.015, n=3); s_.patch(0, s * 13, .0, .46, (40, 28, 26), out=1.015, n=2)
            s_.patch(-5, 5, .24, .62, c if len(hat) > 1 and c else BRONZE, out=1.05, n=2, line=lw * .7)
        cc = c2 or RED; P = [E(.50 * math.cos(a) - .05, 0, .74 + .72 * math.sin(a)) for a in np.linspace(.25, math.pi + .55, 12)]; Q = [E(.44 * math.cos(a) - .05, 0, .70 + .40 * math.sin(a)) for a in np.linspace(.25, math.pi + .55, 12)]; tw = F.l * u * .07; nr = F.l if float(np.dot(F.l, rig.view)) > 0 else -F.l
        rig.begin(dep + .006); _ridge(rig, P, tw, cc, lw); rig.op_poly([p + nr * u * .07 for p in P] + [q + nr * u * .07 for q in Q][::-1], rig.tone(cc, nr), OUT, lw); [rig.op_line([p + nr * u * .07, q + nr * u * .07], mixc(cc, BLACK, .4), lw * .6) for p, q in zip(P[1:-1], Q[1:-1])]
    elif k == "persian":   # soft felt tiara with lappets
        rig.begin(dep + .004); h.patch(70, 290, _v(.02), _v(.70), c, out=1.13, n=14, line=lw * .8); L([ring(.62, .53, .46, -.01, .04), ring(.86, .52, .45, -.02), ring(1.08, .38, .34, .02), ring(1.18, .22, .20, .14), ring(1.16, .10, .10, .30)], c)
        if c2: h.patch(-180, 180, _v(.64), _v(.74), c2, out=1.16, n=20)
    elif k == "crown_tiara":   # the Great King: fluted cylindrical crown
        rig.begin(dep + .004); s_ = L([ring(.66, .51, .45, -.01, .03), ring(1.16, .60, .53, -.02, .02)], c if c else GOLD, k=2); [s_.line([(a, .08), (a, .95)], (140, 96, 40), lw) for a in range(-180, 180, 18)]
    elif k == "mitre":
        rig.begin(dep + .004); s_ = L([ring(.64, .51, .45, -.01), ring(.90, .50, .46, -.01), ring(1.18, .34, .41, -.01), ring(1.46, .15, .22, -.01), ring(1.66, .03, .03, -.01)], c); s_.patch(0, 360, .0, .14, c2 or GOLD, out=1.03, n=24); [s_.patch(a - 9, a + 9, .12, .96, c2 or GOLD, out=1.02, n=1) for a in (0, 180)]; [s_.line([(a, .1), (a, .95)], mixc(c, BLACK, .3), lw) for a in (90, 270)]
    elif k == "papal": rig.begin(dep + .004); s_ = L([ring(.54, .50, .44, -.02, .12), ring(.74, .50, .44, -.02, .05), ring(.94, .40, .36, -.03), ring(1.04, .12, .11, -.03)], c); h.patch(80, 280, _v(.40), _v(.62), c, out=1.08, n=12); s_.patch(0, 360, .0, .16, WHITE, out=1.05, n=20)
    elif k == "doge": rig.begin(dep + .004); s_ = L([ring(.62, .51, .45, -.01, .06), ring(.82, .51, .45, -.04, .02), ring(1.04, .40, .35, -.12), ring(1.30, .18, .16, -.26), ring(1.40, .07, .06, -.32)], c); s_.patch(0, 360, .02, .20, c2 or GOLD, out=1.03, n=20)
    elif k == "zucchetto": rig.begin(dep + .004); L([ring(.78, .46, .40, -.03, .04), ring(.92, .34, .30, -.04), ring(1.03, .10, .09, -.04)], c)
    elif k == "diadem":   # late Roman emperor: purple band with pearls and a jewel in front
        rig.begin(dep + .03); s_ = L([ring(.64, .58, .51, -.02, .02), ring(.77, .58, .51, -.02, .02)], (126, 44, 96), k=2, caps=(False, False)); [s_.patch(a - 4, a + 4, .24, .76, (246, 240, 224), out=1.03, n=1) for a in range(-175, 180, 22) if abs(a) > 12]; s_.patch(-10, 10, .0, 1.0, GOLD, out=1.05, n=2)
    elif k == "crown": s_ = L([ring(.70, .51, .45, -.01, .02), ring(.86, .53, .47, -.01, .02)], GOLD, k=2, caps=(False, False)); [rig.op_poly([s_.p(a - 13, 1, 1.0)[0], s_.p(a + 13, 1, 1.0)[0], s_.p(a, 1, 1.08)[0] + F.u * u * .17], rig.tone(GOLD, s_.p(a, 1)[1]), OUT, lw * .8) for a in range(0, 360, 40) if s_.face(a, 1) > -.1]
    elif k == "armet":
        rig.begin(dep + .004); s_ = L([ring(-.02, .42, .38, .06), ring(.16, .52, .43, .06), ring(.42, .60, .45, .04), ring(.66, .54, .46, -.01), ring(.90, .45, .39, -.02), ring(1.06, .12, .11, -.03)], c if len(hat) > 1 and c else STEEL); s_.patch(-62, 62, .50, .545, (36, 28, 28), out=1.02, n=8); [s_.patch(a, a + 5, .24, .36, (36, 28, 28), out=1.02, n=1) for a in (-32, -20, 15, 27)]; s_.line([(a, .66) for a in range(-110, 111, 10)], STEEL_D, lw)
        if c2: _plume(rig, E(-.15, 0, 1.0), F.u, -F.f, c2, dep + .02, t, 1.2)
    elif k in ("coif", "hood"):
        rig.begin(dep + .004); h.patch(62, 298, _v(.0), _v(.80), c, out=1.14, n=16, line=lw * .8); L([ring(.70, .54, .47, -.02, .10), ring(.92, .44, .40, -.04), ring(1.08, .14, .13, -.10)], c)
    elif k == "tricorn":
        rig.begin(dep + .004); L([ring(.70, .50, .44, 0), ring(.96, .45, .39, -.02), ring(1.06, .30, .26, -.02)], c); _brim(rig, lambda q: E(math.cos(q) * .50, math.sin(q) * .44, .72), lambda q: E(math.cos(q) * (.62 + .22 * math.cos(1.5 * q) ** 2), math.sin(q) * (.58 + .22 * math.cos(1.5 * q) ** 2), .80 + .16 * math.sin(1.5 * q) ** 2), c, dep)
        if c2: rig.begin(dep + .02); rig.op_line([E(math.cos(q) * (.62 + .22 * math.cos(1.5 * q) ** 2), math.sin(q) * (.58 + .22 * math.cos(1.5 * q) ** 2), .80 + .16 * math.sin(1.5 * q) ** 2) for q in np.linspace(-1.5, 1.5, 24)], c2, lw * 1.8) if facing > 0 else None
    elif k == "casco":     # today's army helmet with cover
        rig.begin(dep + .004); s_ = L([ring(.44, .54, .50, -.05, .12), ring(.64, .57, .50, -.02, .05), ring(.86, .54, .47, -.02), ring(1.04, .36, .32, -.03), ring(1.10, .10, .09, -.03)], c); [s_.patch(a, a + w_, v, v + .22, (86, 70, 50) if i % 2 else (58, 70, 46), out=1.01, n=3) for i, (a, w_, v) in enumerate(((10, 40, .3), (80, 50, .5), (150, 40, .25), (210, 50, .55), (290, 46, .3), (330, 30, .6)))]; h.line([(q, .12) for q in range(-80, 81, 10)], (70, 70, 56), lw * 2.4, 1.03)
    elif k == "boina": rig.begin(dep + .004); L([ring(.70, .50, .435, -.01, .04), ring(.80, .53, .48, -.02, .05, -.02), ring(.92, .56, .56, -.05, .02, -.10), ring(.99, .20, .22, -.06, 0, -.10)], c); (rig.op_ell(E(.50, .16, .80), rig.h * u * .07, rig.h * u * .07, GOLD, OUT, lw * .7) if facing > -.2 else None)
    elif k in ("monte", "gallic", "ridge", "agen", "wolf", "nudo", "cal", "cinta", "cata", "riot", "spangen", "tres", "nervio", "gorrillo", "quico", "casco36", "sombrero", "laurel", "gafas", "manto", "ctb", "frig", "kaus"): import roma3; roma3.hat(rig, sp, hat, F, u, ring, E, h, dep, facing, lw)
    elif k == "sun": rig.begin(dep + .004); L([ring(.70, .50, .44, 0), ring(.96, .44, .38, -.02), ring(1.04, .20, .18, -.02)], c); _brim(rig, lambda q: E(math.cos(q) * .50, math.sin(q) * .44, .72), lambda q: E(math.cos(q) * .86, math.sin(q) * .82, .68), c, dep)


# ------------------------------------------------------------------ hands
def _hand(rig, W_, d, side, sk, F, fist, dep, lw):
    """W_ wrist, d forearm direction. Open hand = palm + four fingers + thumb; fist = closed around something"""
    d = unit(d); lat = F.l - d * float(np.dot(F.l, d)); lat = unit(lat) if np.linalg.norm(lat) > 1e-3 else F.u; hi = np.cross(d, lat); r = .0215; sc = rig.h
    rig.begin(dep)
    if fist:
        c = W_ + d * .022; rig.tube([W_ - d * .004, c, W_ + d * .040], (r * .85, r * 1.12, r * .95), sk, own=False, n=10, k=2)
        if sc > 260: [rig.op_line([c + d * (.004 + .006 * 0) + hi * q * .012 + lat * .020 * 0 + rig.view * .02, c + d * .022 + hi * q * .012 + rig.view * .02], mixc(sk, (90, 40, 30), .55), lw * .6) for q in (-1, 0, 1)]
    else:
        th = W_ + d * .012; tv = unit(d * .75 - F.l * side * .75 + hi * .1)
        for q0, q1, w in [(th, th + tv * .048, .0088)]: rig.op_line([q0, q1], OUT, 2 * w * sc + 2 * lw); rig.op_line([q0, q1], rig.tones(sk)[1], 2 * w * sc)
        rig.tube([W_, W_ + d * .024, W_ + d * .050], (r * .82, r * 1.18, r * 1.06), sk, own=False, n=10, k=2, flat=.75, ref=hi)
        k = [(-.0165, .040), (-.0055, .050), (.0055, .049), (.0165, .040)]
        for o, ln in k: a = W_ + d * .046 + lat * o; b = a + d * ln + lat * o * .35; rig.op_line([a, b], OUT, .0135 * sc + 2 * lw)
        for o, ln in k: a = W_ + d * .040 + lat * o; b = a + d * (ln + .006) + lat * o * .35; rig.op_line([a, b], rig.tones(sk)[1], .0135 * sc)


# ------------------------------------------------------------------ body
TORSO = [(-.050, 0, .060, .082), (.010, 0, .070, .092), (.095, 0, .062, .082), (.185, .006, .078, .104), (.255, .004, .072, .112), (.305, -.004, .050, .086), (.332, -.006, .032, .040)]
DEF = dict(hip=.485, lean=0, roll=0, twist=0, hy=0, hp=0, hr=0, R=(.040, -.150, .492), L=(.040, .150, .492), fR=(0, -.062, 0), fL=(0, .062, 0), toes=14)


def human(rig, sp, pose, root=(0.0, 0.0), psi=90.0, t=0.0, G=None):
    P = dict(DEF); P.update(pose); lw = rig.lw; b = sp["build"]; sk = sp["skin"]; fem = sp["sex"] == "f"; sp["_t"] = t; kh = sp["tall"]
    G = G or ground(psi, (root[0], P.get("lift", 0.0), root[1])); hip = P["hip"]; H_ = Frame(G(P.get("hf", 0.0), P.get("hl", 0.0), hip), G.f, G.l, G.u).turn(yaw=P.get("hipyaw", 0), pitch=P["lean"] * .25); C = Frame(H_.o, G.f, G.l, G.u).turn(yaw=P["twist"], pitch=P["lean"], roll=P["roll"]); c_ = lambda f, l, u: C(f, l, u - .485)
    tor, leg = sp["torso"], sp["legs"]; c1, c2, c3 = sp["c1"], sp["c2"], sp["c3"]; dT = rig.depth(C(0, 0, .16)); steel = sp.get("steel", STEEL)
    # ---- legs
    long_ = tor in ("robe", "kaftan", "cope", "dress"); knees, feet, hipj = {}, {}, {}
    for nm, s, ft in (("R", -1, P["fR"]), ("L", 1, P["fL"])):
        hj = H_(0, s * .050 * b, -.015); A_ = G(ft[0], ft[1], ft[2] + .040); pole = G.vec(1, s * P.get("knee", .18), .12); K, E = ik(hj, A_, .226, .213, pole); knees[nm], feet[nm] = K, E; hipj[nm] = (hj + K) / 2; yaw = -s * -P["toes"] * 1.0; yaw = s * P["toes"] + (ft[3] if len(ft) > 3 else 0); tp = ft[4] if len(ft) > 4 else (-38 if ft[2] > .05 else 0)
        fd = G.turn(yaw=yaw); fv = fd.f * math.cos(math.radians(tp)) + fd.u * math.sin(math.radians(tp)); dl = rig.depth((hj + K) / 2); ds = rig.depth((K + E) / 2); hose = sp["hose"] if not (nm == "L" and sp.get("hose2")) else sp["hose2"]
        if leg == "bare": hose = sk
        if leg == "bracae": hose = c2
        bigb = tor in ("robe", "dress", "cope")
        if not bigb:
            # foot
            sole = E - fd.u * .016; rig.tube([sole - fv * .030, sole + fv * .020, sole + fv * .070, sole + fv * .092], (.021, .026, .023, .014), sp["shoe"] if not sp.get("barefoot") else sk, depth=rig.depth(sole) - .01, flat=.8, ref=fd.u)
            if leg == "salwar":   # baggy Ottoman trousers gathered at the calf, tall boots
                rig.tube([K, (K + E) / 2, E], (.042, .036, .027), sp["shoe"], depth=ds - .005); rig.tube([hj, (hj + K) / 2 + G.f * .012, K + (E - K) * .12, K + (E - K) * .34], (.070 * b, .086 * b, .078, .044), c2, depth=dl)
            else:
                th = (.064 * b, .054 * b, .042) if leg != "jeans" else (.066, .056, .046); rig.tube([hj, (hj + K) / 2, K], th, hose if leg not in ("jeans",) else c2, depth=dl); shc = hose if leg not in ("jeans",) else c2
                sr = (.041, .043, .032, .026) if leg != "jeans" else (.045, .043, .040, .040); one = shc == (hose if leg not in ("jeans",) else c2) and abs(dl - ds) < .10 and leg != "bracae"; rig.items.pop() if one else None; rig.tube([hj, (hj + K) / 2, K - (K - hj) * .10, K + (E - K) * .08 + G.f * .004, K + (E - K) * .36 - G.f * .008, K + (E - K) * .75, E], (th[0], th[1], th[2] * 1.02, sr[0] * 1.0, sr[1] * 1.03, sr[2], sr[3]), shc, depth=max(dl, ds) - .001) if one else None; sh_ = rig.tube([K, K + (E - K) * .35 - G.f * .006, K + (E - K) * .75, E], sr if leg != "bracae" else (.045, .044, .038, .030), shc, depth=ds); (([sh_.line([(a, v) for a in range(-180, 181, 20)], sp["shoe"], lw * 2.0, 1.02) for v in (.66, .75, .84)], sh_.line([(0, .62), (0, .9)], sp["shoe"], lw * 2.0, 1.02)) if sp.get("caligae") else None); ([sh_.line([(a, v) for a in range(-180, 181, 20)], sp["plaid"], lw * 1.3, 1.01) for v in (.2, .4, .6, .8)], [sh_.line([(a, v) for v in (.1, .5, .9)], sp["plaid"], lw * 1.2, 1.01) for a in range(-180, 180, 60)]) if leg == "bracae" and sp.get("plaid") else None
                if sp.get("boot"): q = rig.tube([K + (E - K) * .22, K + (E - K) * .55, E], (.050, .043, .032), sp["shoe"], depth=ds + .004); rig.tube([K + (E - K) * .16, K + (E - K) * .28], (.054, .054), mixc(sp["shoe"], WHITE, .12), depth=ds + .006, k=1)
                if sp.get("greaves"): rig.tube([K - (E - K) * .06, K + (E - K) * .35, E + (K - E) * .08], (.045, .046, .032), sp.get("gcol", BRONZE), depth=max(dl, ds) + .004)
                if leg == "trunk":    # puffed, slashed trunk hose over the thigh
                    q = rig.tube([hj + (K - hj) * -.02, hj + (K - hj) * .30, hj + (K - hj) * .62, hj + (K - hj) * .74], (.066 * b, .084 * b, .070 * b, .046 * b), c2, depth=dl + .006, n=18)
                    for a in range(0, 360, 45): q.patch(a, a + 15, .22, .86, c3, out=1.02, n=1)
                if leg == "breeches": rig.tube([hj, hj + (K - hj) * .5, K + (E - K) * .08], (.068 * b, .070 * b, .048), c2, depth=dl + .006)
    lg = [rig.depth(p) for p in (knees["R"], knees["L"], hipj["R"], hipj["L"])]; dS = max(dT + .002, max(lg) + .012); dI = min(dT, min(lg)) - .03
    kR, kL = knees["R"], knees["L"]; mid = (kR + kL) / 2; hip0 = H_(0, 0, 0)
    def skirt(u0, drop, flare, col, depth, rf=.074, rl=.098, open_=None, inner=None, n=24, follow=1.0, hem=None):
        """cloth from the waist: the hem opens around the knees, so it follows a step, a kneel, a seat"""
        top = C(0, 0, u0); rr = []
        for i in range(5):
            q = i / 4; mv_ = mid - hip0; mv_ = mv_ - G.u * float(np.dot(mv_, G.u)); ax = top + mv_ * q * follow * min(1, drop / .24) - G.u * drop * q
            sf = abs(float(np.dot(kR - kL, G.f))) / 2 * q * min(1, drop / .24); sl = max(0.0, abs(float(np.dot(kR - kL, G.l))) / 2 - .05) * q * (.55 if hip0[1] > .7 else 1); rr.append((ax, G.f * ((rf + flare * q) * b + sf), G.l * ((rl + flare * q) * b + sl)))
        return rig.loft(rr, col, depth=depth, n=n, k=2, caps=(False, False), open_=open_, inner=inner, split=(dI, depth) if open_ else None)
    # ---- long garments
    ht = float(C(0, 0, .09)[1])
    if tor in ("robe", "dress", "cope"):
        q = skirt(.09, max(.10, ht - .02), .075 if tor != "dress" else .10, c1, dS, follow=.8); [q.line([(a, v) for v in np.linspace(.15, 1, 6)], mixc(c1, BLACK, .28), lw * .8) for a in (25, 70, 130, 180, 230, 290, 335)]
        if sp.get("trim"): q.patch(0, 360, .93, 1.0, sp["trim"], out=1.015, n=28)
        for nm in "RL": e = feet[nm]; rig.tube([e - G.u * .02 - G.f * .02, e - G.u * .02 + G.f * .085], (.022, .020), sp["shoe"], depth=rig.depth(e) - .05)
    elif tor == "kaftan":     # long open coat: you see the trousers between the fronts
        q = skirt(.09, sp.get("drop", .34), .060, c1, dS, open_=(20, 340), inner=mixc(c3, BLACK, .15), follow=.7); [q.line([(a, v) for v in (.1, .4, .7, 1)], mixc(c1, BLACK, .3), lw * .8) for a in (60, 120, 180, 240, 300)]
        if sp.get("trim"): q.patch(20, 340, .92, 1.0, sp["trim"], out=1.02, n=24); [q.patch(a, a + 9, 0, 1, sp["trim"], out=1.02, n=1) for a in (20, 331)]
    elif tor == "dolama":     # janissary coat, front corners tucked into the sash
        q = skirt(.09, .25, .055, c1, dS, open_=(58, 302), inner=c3, follow=.8); [q.line([(a, v) for v in (.1, .4, .7, 1)], mixc(c1, BLACK, .3), lw * .8) for a in (90, 135, 180, 225, 270)]
        for s in (1, -1): rig.begin(dS + .004 + .001 * s); rig.op_poly([C(.066, s * .030, .085), C(.050, s * .096, .075), C(.075, s * .118, -.085), C(.098, s * .058, -.01)], rig.tone(c3, unit(G.f + G.l * s * .5)), OUT, lw) if float(np.dot(unit(G.f + G.l * s * .5), rig.view)) > 0 else None
    elif tor in ("chiton", "cuirass"):
        q = skirt(.06, .20, .035, c1 if tor == "chiton" else sp.get("c4", c1), dS, follow=.8); [q.line([(a, v) for v in (0, .5, 1)], mixc(c1, BLACK, .3), lw * .8) for a in range(0, 360, 30)]
        if tor == "cuirass": q2 = skirt(.065, .12, .030, LEATHER, dS + .001, rf=.080, rl=.104, follow=.6); [q2.line([(a, 0), (a, 1)], mixc(LEATHER, BLACK, .5), lw) for a in range(0, 360, 20)]; q2.patch(0, 360, .90, 1.0, GOLD, out=1.02, n=24)
    elif tor in ("hamata", "segmentata", "pectoral", "tunic", "bare", "toga", "sayo"): import roma3; roma3.skirts(rig, sp, skirt, dS, lw, tor)
    elif tor == "shirt": skirt(.075, .085, .008, c1, dS, rf=.074, rl=.098, follow=.5)
    elif tor in ("doublet", "breast", "buff", "rags"):
        q = skirt(.085, .115 if tor != "rags" else .16, .022, c1, dS, rf=.072, rl=.094, follow=.6); [q.line([(a, 0), (a, 1)], mixc(c1, BLACK, .3), lw * .8) for a in (0, 45, 90, 135, 180, 225, 270, 315)]
    # ---- trunk
    fat = sp.get("belly", 0.0); rings = [(C(cf + fat * .02 * (1 if 0 < u < .2 else 0), 0, u), C.f * rf * b * (1 + fat * (.35 if .0 < u < .2 else .1)), C.l * rl * (b if not fem else b * (.90 if u > .15 else .94 if u > .05 else 1.04))) for u, cf, rf, rl in TORSO]
    base = sk if tor == "bare" else c1; T_ = rig.loft(rings, base, depth=dT, n=26, k=3); dF = float(np.dot(C.f, rig.view)); ln = mixc(base, BLACK, .38)
    if fem and tor == "dress": T_.line([(-60, .52), (-30, .46), (0, .50), (30, .46), (60, .52)], ln, lw * .8)
    if tor in ("doublet", "buff", "robe", "kaftan", "dolama", "rags"):
        T_.line([(0, v) for v in np.linspace(.18, .95, 7)], ln, lw)
        if tor in ("doublet", "kaftan", "dolama", "robe") and sp.get("buttons", True): [rig.op_ell(T_.p(3, v, 1.02)[0], lw * 1.3, lw * 1.3, rig.amb(sp.get("btn", GOLD))) for v in np.linspace(.28, .90, 7) if T_.face(3, v) > .15]
        if tor == "kaftan" and sp.get("frogs"): [T_.line([(-26, v), (0, v - .012), (26, v)], sp["frogs"], lw * 2.2, 1.02) for v in (.46, .56, .66, .76)]
        if tor == "doublet" and sp.get("slash"): [T_.patch(a, a + 5, .48, .78, c3, out=1.02, n=1) for a in (-48, -32, -16, 14, 30, 46, 150, 170, 190, 210)]
    if sp.get("cross") and tor != "breast": _aspa(T_, sp["cross"], lw)
    if tor == "breast":
        BR = [(.060, .0, .076, .100), (.095, .0, .072, .092), (.180, .012, .094, .112), (.250, .008, .088, .116), (.298, -.002, .060, .092)]; B_ = rig.loft([(C(cf, 0, u), C.f * rf * b, C.l * rl * b) for u, cf, rf, rl in BR], steel, depth=dT + .003, n=26, k=3, caps=(False, False))
        B_.line([(0, v) for v in np.linspace(.05, .95, 6)], STEEL_D, lw); B_.line([(a, .16) for a in range(-180, 181, 12)], STEEL_D, lw * .9); B_.line([(a, .94) for a in range(-180, 181, 12)], mixc(steel, GOLD, .5), lw * 1.8); [B_.line([(s * 88, v) for v in np.linspace(.1, .6, 4)], STEEL_D, lw) for s in (1, -1)]; [rig.op_ell(B_.p(a, .95, 1.01)[0], lw * 1.1, lw * 1.1, STEEL_D) for a in range(-160, 180, 40) if B_.face(a, .95) > .2]
        tq = skirt(.075, .135, .040, steel, dS + .001, rf=.078, rl=.102, follow=.6); [tq.line([(a, v) for a in range(-180, 181, 12)], STEEL_D, lw) for v in (.25, .5, .75)]
        if sp.get("cross"): _aspa(B_, sp["cross"], lw, 1.03)
    if tor in ("hamata", "segmentata", "pectoral", "tunic", "bare", "toga", "sayo"): import roma3; roma3.trunk(rig, sp, T_, C, b, dT, lw, tor)
    if tor == "cuirass":
        q = rig.loft([(C(cf, 0, u), C.f * rf * b, C.l * rl * b) for u, cf, rf, rl in [(.045, 0, .076, .100), (.095, 0, .070, .090), (.185, .010, .090, .112), (.255, .006, .082, .116), (.300, -.003, .056, .088)]], sp.get("gcol", BRONZE), depth=dT + .003, n=26, k=3, caps=(False, False)); dk = mixc(sp.get("gcol", BRONZE), BLACK, .42)
        [q.line([(s * a, v) for a, v in ((6, .66), (26, .60), (44, .68))], dk, lw) for s in (1, -1)]; q.line([(0, .12), (0, .72)], dk, lw * .9); [q.line([(-18, v), (18, v)], dk, lw * .7) for v in (.28, .40)]
    if sp.get("camo"):
        cr = [(86, 70, 50), (60, 74, 48), (150, 140, 104)]; [T_.patch(a, a + 24 + (i * 7) % 16, v, v + .13, cr[i % 3], out=1.015, n=2) for i, (a, v) in enumerate(((-60, .25), (-20, .55), (25, .30), (50, .62), (-75, .70), (100, .40), (150, .6), (200, .3), (240, .65), (290, .45)))]
    if tor == "shirt": T_.line([(0, v) for v in np.linspace(.1, .95, 5)], ln, lw * .8); T_.line([(-22, .86), (0, .78), (22, .86)], ln, lw)
    if sp.get("belt") is not None and tor not in ("dress", "cope"):
        bt = sp["belt"]; bw = .05 if tor in ("kaftan", "dolama") else .020; q = rig.loft([(C(.0, 0, .085 - bw / 2), C.f * .080 * b * (1 + fat * .3), C.l * .104 * b), (C(0, 0, .085 + bw / 2), C.f * .077 * b * (1 + fat * .3), C.l * .100 * b)], bt, depth=dS + .006, n=22, k=1, caps=(False, False))
        if tor in ("kaftan", "dolama"): [q.line([(a, .1), (a + 30, .9)], mixc(bt, BLACK, .35), lw * .7) for a in range(-180, 180, 30)]
        elif dF > .1: rig.op_poly([C(.081 * b, s * .013, .085 + o * .015) for s, o in ((-1, -1), (1, -1), (1, 1), (-1, 1))], GOLD, OUT, lw * .7)
    if sp.get("vaina"): import roma3; roma3.scabbard(rig, sp, C, lw, bool(P.get("drawn")))
    if sp.get("sash"): T_.line([(-70 + 140 * q, .86 - .62 * q) for q in np.linspace(0, 1, 10)], OUT, lw * 7.5, 1.05); T_.line([(-70 + 140 * q, .86 - .62 * q) for q in np.linspace(0, 1, 10)], rig.tones(sp["sash"])[1], lw * 5.5, 1.06)
    if sp.get("chain"): T_.line([(a, .80 - .22 * math.cos(math.radians(a * 1.3))) for a in range(-66, 67, 11)], OUT, lw * 3.2, 1.04); T_.line([(a, .80 - .22 * math.cos(math.radians(a * 1.3))) for a in range(-66, 67, 11)], GOLD, lw * 2, 1.05)
    if sp.get("pectoral") and dF > 0: q = T_.p(0, .50, 1.06)[0]; rig.op_line([q + C.u * .035, q - C.u * .030], OUT, lw * 4.4); rig.op_line([q + C.u * .016 - C.l * .018, q + C.u * .016 + C.l * .018], OUT, lw * 4.4); rig.op_line([q + C.u * .035, q - C.u * .030], GOLD, lw * 2.6); rig.op_line([q + C.u * .016 - C.l * .018, q + C.u * .016 + C.l * .018], GOLD, lw * 2.6)
    if sp.get("stole"): [T_.patch(s * 12, s * 30, .0, .92, sp["stole"], out=1.04, n=2, line=lw * .7) for s in (1, -1)]
    if tor == "cope": q = rig.loft([(C(-.004, 0, .318), C.f * .060, C.l * .070), (C(-.01, 0, .26), C.f * .095, C.l * .145), (C(-.02, 0, .10), C.f * .115, C.l * .170), (C(-.02, 0, -.12), C.f * .13, C.l * .185), (C(-.02, 0, -.36), C.f * .15, C.l * .20)], c2, depth=dT + .02 * (1 if dF < 0 else -1), n=22, k=2, open_=(28, 332), inner=c3); [q.patch(a, a + 10, 0, 1, GOLD, out=1.01, n=1) for a in (28, 322)]
    # ---- neck, collar, head
    nk = C(-.004, 0, .318); nf = Frame(nk, G.f, G.l, G.u).turn(yaw=P["twist"] + P["hy"], pitch=P["lean"] * .35 + P["hp"], roll=P["roll"] * .4 + P["hr"]); Ho = nk + C.u * .030 + nf.u * .0; dH = rig.depth(Ho + nf.u * .08 + nf.f * .01)
    rig.tube([nk - C.u * .02, Ho + nf.u * .025], (.031 * b, .030 * b), sk, depth=(dT + dH) / 2 - .002, n=14, round_=(False, False))
    if sp.get("collar"): rig.loft([(nk + C.u * .000, C.f * .040, C.l * .046), (nk + C.u * .030, C.f * .043, C.l * .047)], sp["collar"], depth=(dT + dH) / 2, n=18, k=1, caps=(False, False))
    if sp.get("ruff"): rig.loft([(nk + C.u * .010, C.f * .046, C.l * .050), (nk + C.u * .022, C.f * .064, C.l * .068), (nk + C.u * .036, C.f * .046, C.l * .050)], WHITE, depth=(dT + dH) / 2 + .001, n=20, k=2)
    if sp.get("fur"): rig.loft([(nk - C.u * .035, C.f * .080, C.l * .112), (nk - C.u * .008, C.f * .075, C.l * .095), (nk + C.u * .016, C.f * .046, C.l * .052)], sp["fur"], depth=dT + .010, n=22, k=3, caps=(False, False))
    Fh = Frame(Ho + nf.f * .002, nf.f, nf.l, nf.u); E = _head(rig, sp, P, Fh, dH + .012)
    # ---- cloak
    if sp.get("cloak"):
        sw = math.sin(t * 1.7) * .02 + P.get("sweep", 0.0); cb = sp["cloak"]; dr = sp.get("cloak_len", .52); bk = -1 if dF > 0 else 1; qq = [(C(-.004, 0, .318), .056, .070), (C(-.020, 0, .270), .088, .138), (C(-.045 - sw * .3, 0, .10), .085, .150), (C(0, 0, .10) + G.f * (-.065 - sw) - G.u * (dr * .5 - .02), .09, .165), (C(0, 0, .10) + G.f * (-.075 - sw * 2.2) - G.u * (dr - .10), .10, .185)]
        q = rig.loft([(c, G.f * a, G.l * l) for c, a, l in qq], cb, depth=dT + bk * .055, n=18, k=3, open_=(72, 288), inner=sp.get("lining", mixc(cb, BLACK, .3))); [q.line([(a, v) for v in (.3, .6, 1)], mixc(cb, BLACK, .34), lw * .9) for a in (110, 145, 180, 215, 250)]
        if sp.get("cloak_trim"): q.patch(72, 288, .94, 1.0, sp["cloak_trim"], out=1.01, n=18)
    # ---- arms
    out = dict(head=E(0, 0, .5), chest=C(.06, 0, .2), hip=H_.o, C=C, G=G, head_top=E(0, 0, 1.1), kR=kR, kL=kL)
    for nm, s in (("R", -1), ("L", 1)):
        tg = P[nm]; shd = C(0, s * .112 * b * (.94 if fem else 1), .272); T = tg if isinstance(tg, np.ndarray) else c_(*tg); pole = C.vec(-.45, s * P.get("elbow" + nm, P.get("elbow", .30)), -.75); EL, WR = ik(shd, T, .158, .150, pole); du = rig.depth((shd + EL) / 2); df_ = rig.depth((EL + WR) / 2); bi = .012 + (max(0.0, dS - dT + .004) if dF > -.3 else 0.0)
        arm = {"breast": sp.get("sl", c1), "cuirass": sk, "chiton": sk}.get(tor, sp.get("sl", c1)); bare = sp["sleeve"] in ("bare",) or tor in ("cuirass", "chiton", "bare") or (sp["sleeve"] == "short" and tor in ("hamata", "segmentata", "pectoral", "tunic", "toga", "sayo")); fore = sk if sp["sleeve"] in ("short", "bare") or bare else sp.get("fs", arm)
        if bare: arm = sk
        wide = tor in ("robe", "cope") or sp["sleeve"] == "wide"
        if sp["puff"] and tor in ("doublet", "breast") and sp["sleeve"] == "long":
            rig.tube([shd, shd + (EL - shd) * .40, shd + (EL - shd) * .80, EL], (.040 * b, .051 * b, .041 * b, .032 * b), arm, depth=du + bi, n=16); q = None
            q = rig.tube([shd + (EL - shd) * .02, shd + (EL - shd) * .40, shd + (EL - shd) * .78], (.041 * b, .053 * b, .042 * b), arm, depth=du + bi + .001, n=16); [q.patch(a, a + 16, .25, .88, c3, out=1.02, n=1) for a in range(0, 360, 45)]
        elif wide: rig.tube([shd, (shd + EL) / 2, EL], (.050 * b, .054 * b, .052 * b), arm, depth=du + bi)
        else:
            joined = fore == arm and abs(du - df_) < .14; rig.tube([shd, (shd + EL) / 2, EL], (.043 * b, .040 * b, .032 * b) if not bare else (.041 * b, .040 * b, .030 * b), arm, depth=du + bi) if not joined else None
        if sp["sleeve"] == "short" and tor != "bare": rig.tube([shd, shd + (EL - shd) * .55], (.049 * b, .050 * b), c1, depth=du + bi + .002, k=1)
        if tor in ("hamata", "segmentata"):
            st_ = sp.get("steel", STEEL if tor == "segmentata" else (150, 154, 164)); q_ = rig.tube([shd + C.u * .014, shd + (EL - shd) * .18 + C.u * .006, shd + (EL - shd) * (.46 if tor == "segmentata" else .34)], (.044 * b, .056 * b, .054 * b), st_, depth=du + bi + .004, n=16)
            [q_.line([(a, v) for a in range(-180, 181, 15)], (92, 96, 108), lw * 1.1, 1.01) for v in ((.45, .62, .79) if tor == "segmentata" else (.5, .7, .88))]
        if tor == "breast": rig.tube([shd + C.u * .018 - C.l * s * .004, shd + C.l * s * .014 + C.u * .006, shd + (EL - shd) * .28 + C.l * s * .008], (.034, .048, .045), steel, depth=du + bi + .004, n=16);
        fd = unit(WR - EL)
        if wide: rig.tube([EL, (EL + WR) / 2, WR - fd * .012], (.040, .052, .062), fore, depth=df_ + bi + .004, round_=(True, False))
        else:
            if not (sp["puff"] and tor in ("doublet", "breast") and sp["sleeve"] == "long") and joined:
                q_ = rig.tube([shd, shd + (EL - shd) * .45, shd + (EL - shd) * .88, EL + (WR - EL) * .10, EL + (WR - EL) * .38, WR], (.042 * b, .042 * b, .034 * b, .034 * b, .034 * b, .0215), arm, depth=max(du, df_) + bi + .002, n=16)
                if not bare: [q_.line([(a + d_, v), (a + 34 + d_, v + .025), (a + 62 + d_, v + .01)], mixc(arm, BLACK, .36), lw * .8, 1.01) for v, a, d_ in ((.43, -60, 0), (.49, -40, 8), (.55, -70, 14), (.25, 20, 0), (.80, -30, 0))]
            else: rig.tube([EL, EL + (WR - EL) * .35, WR], (.032 * b, .034 * b, .0215), fore, depth=df_ + bi + .004)
            if fore is not sk and tor not in ("rags",): rig.tube([WR - fd * .022, WR - fd * .004], (.0255, .0255), sp.get("cuff", mixc(fore, WHITE, .55)), depth=df_ + bi + .005, k=1, round_=(False, False))
            if sp.get("vamb"): rig.tube([EL + (WR - EL) * .25, WR - fd * .012], (.037, .027), sp["vamb"], depth=df_ + bi + .006, k=1)
        hd = P.get("rd" if nm == "R" else "ld"); hd = unit(C.vec(*hd)) if hd is not None else fd; _hand(rig, WR, hd, s, sp.get("glove", sk), C, P.get("fist" + nm, P.get("fist", False)), rig.depth(WR) + bi + .012 + P.get("hand_z", 0), lw); out["h" + nm] = WR + hd * .020; out["w" + nm] = WR
    return out


def _aspa(T_, col, lw, out=1.04):
    """St Andrew's ragged cross sewn on the chest (front and back)"""
    for c0 in (0, 180):
        for s in (1, -1): pts = [(c0 - s * 30 + s * 60 * q, .40 + .36 * q) for q in np.linspace(0, 1, 7)]; T_.line(pts, mixc(col, BLACK, .4), lw * 6.2, out); T_.line(pts, T_.rig.amb(col), lw * 4.4, out + .005)
