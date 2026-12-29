def sub(p, L):
    s = open(p, encoding='utf-8').read()
    for a, b in L: assert s.count(a) == 1, (p, a[:90], s.count(a)); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8', newline='').write(s)
sub('act3.py', [
 ('        if shd and P is not None and not (fall is not None and t >= fall): (P.update(R3.CARRY, fistL=True) if act not in ("rguard", "rstab", "rspear", "throw") and', '        if shd and P is not None and not (fall is not None and t >= fall): (P.update(R3.CARRY, fistL=True) if "sn" not in P and act not in ("rguard", "rstab", "rspear", "throw", "lucha") and'),
 ('            if c == "chained":', '            if c == "tortuga": q, W_ = ACT["tortuga"](k, t, s, wp); P.update({a: q[a] for a in ("R", "L", "fist", "rd", "ld", "hp", "brow", "mouth", "sn", "su", "so")}); P["twist"] *= .2; P["hip"] = P.get("hip", .47) - .012\n            elif c == "chained":'),
 ('        if self.bl: gd = act in', '        if self.bl and P.get("sn") is not None: G_ = ground(psi); R3.scutum(rig, o["wL"] + G_.vec(*P.get("so", (0, 0, .03))), G_.vec(*P["sn"]), G_.vec(*P["su"]), self.bl)\n        elif self.bl: gd = act in'),
 ('act in ("rguard", "rstab", "rspear", "throw") or (mv is not None and c not in ("march", "sad")); R3', 'act in ("rguard", "rstab", "rspear", "throw", "lucha") or (mv is not None and c not in ("march", "sad")); R3'),
 ('            if run: P.update(brow="angry", mouth="shout")\n', '            if run: P.update(brow="angry", mouth="shout")\n            rf = kw.get("techo")\n            if rf: q_, Wp = ACT["tortuga"](kw, 0.0, 0.0, wp); P.update({a_: q_[a_] for a_ in ("R", "L", "fist", "rd", "ld", "sn", "su", "so")})\n'),
 ('(P.update(R3.CARRY if not run else', '(None if P.get("sn") is not None else P.update(R3.CARRY if not run else'),
 ('(R3.scutum(rig, o["wL"] + o["C"].vec(.055, 0, 0),', '(R3.scutum(rig, o["wL"] + ground(psi).vec(*P["so"]), ground(psi).vec(*P["sn"]), ground(psi).vec(*P["su"]), bl) if bl and P.get("sn") is not None else R3.scutum(rig, o["wL"] + o["C"].vec(.055, 0, 0),'),
])
s = open('act3.py', encoding='utf-8').read(); open('act3.py', 'w', encoding='utf-8', newline='').write(s.rstrip() + '\n')
sub('fig3.py', [('elif k in ("monte", "gallic", "ridge", "agen", "wolf", "nudo", "cal"):', 'elif k in ("monte", "gallic", "ridge", "agen", "wolf", "nudo", "cal", "cinta", "cata", "riot", "spangen"):'),
 ('full = hat[0] is None or hat[0] in ("knot", "diadem")', 'full = hat[0] is None or hat[0] in ("knot", "diadem", "cinta")')])
sub('things3.py', [
 ('cloth=(150, 44, 40), trim=GOLD, K=1.0,', 'cloth=(150, 44, 40), trim=GOLD, K=1.0, bard=None,' ) if False else ('up=0.0, fall=None, seed=0.0):\n    """K = withers', 'up=0.0, fall=None, seed=0.0, bard=None):\n    """K = withers'),
 ('    # saddle cloth, saddle, reins\n', '    if bard: import gym17; gym17.bard(rig, B, BV, NF, Nn, hd, Hh, K, bard, trim, dn, dh); cloth = None\n    # saddle cloth, saddle, reins\n'),
 ('K, up, fall, s)\n', 'K, up, fall, s, k.get("bard"))\n'),
 ('"eyes", "mouth_open") if z in q}); W_ = w2', '"eyes", "mouth_open", "twist", "hipyaw", "elbowR") if z in q}); W_ = w2'),
 ('for q in ("eyes", "brow", "mouth", "gaze", "bandage", "dirt", "hp", "lean", "roll", "R", "L"):', 'for q in ("eyes", "brow", "mouth", "gaze", "bandage", "dirt", "hp", "lean", "roll", "R", "L", "twist", "rd", "ld"):'),
 ('dict(behind=.5, ln=1.9))]\n        elif isinstance(wp, tuple)', 'dict(behind=.5, ln=1.9))]; P.update(L=(.34, .04, .64), R=(.02, -.14, .60)) if self.real == "kontos" and k.get("couch", gait == "gallop") else None\n        elif isinstance(wp, tuple)'),
])
