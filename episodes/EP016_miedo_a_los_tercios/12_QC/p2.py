def patch(p, subs):
    s=open(p,encoding='utf-8').read()
    for a,b in subs: assert s.count(a)==1,(p,a[:100],s.count(a)); s=s.replace(a,b)
    open(p,'w',encoding='utf-8',newline='').write(s)
patch('rig3.py',[('(1 + .022 * a / a.std() + .030 * b / b.std() + .012 * c / c.std())','(1 + .010 * a / a.std() + .032 * b / b.std() + .012 * c / c.std())'),
 ('F = np.clip(1 + .13 * np.clip(q, 0, 1) - .30 * np.clip(-q, 0, 1) + .12 * np.clip(q2, 0, 1) - .22 * np.clip(-q2, 0, 1), .5, 1.4)','F = np.clip(1 + .17 * np.clip(q, 0, 1) - .34 * np.clip(-q, 0, 1) + .15 * np.clip(q2, 0, 1) - .26 * np.clip(-q2, 0, 1), .45, 1.45)')])
patch('fig3.py',[
 # a softer skull: cheekbones, narrower chin
 ('HEAD = [(0.00, .17, .10, .12), (0.07, .13, .24, .235), (0.18, .08, .35, .325), (0.34, .035, .42, .375), (0.50, .01, .455, .395)','HEAD = [(0.00, .17, .09, .10), (0.07, .135, .22, .20), (0.18, .085, .34, .295), (0.34, .035, .425, .372), (0.50, .01, .46, .398)'),
 ('ex, ey = (.092, .060) if not fem else (.092, .068)','ex, ey = (.098, .066) if not fem else (.098, .076)'),
 ('(74, 46, 30) if sp.get("eye") is None else sp["eye"])','EYES[int(sum(sk) + sum(hair) * 7 + sp["age"]) % len(EYES)] if sp.get("eye") is None else sp["eye"])'),
 ('    # nose: real volume,','''    # cheeks, lip, crease of the lid (v16)
    if facing > .1 and rig.h > 240:
        for s in (1, -1):
            if vis(s * 40, .34) > .12: rig.op_poly([wp(s * 40, .335, .085 * math.cos(a), .050 * math.sin(a), 1.012) for a in np.linspace(0, 6.28, 13)[:-1]], rig.tone(mixc(sk, (214, 92, 74), .20 if not fem else .30), at(s * 40, .34)[1]), None)
            if vis(ep * s) > .1 and op_(eyes) > .3: rig.op_line([wp(ep * s, ev, dx, ey * (1.42 - (dx / ex) ** 2 * .55)) for dx in np.linspace(-ex * .8, ex * .9, 5)], dk, lw * .6)
        if not sp.get("beard") or sp.get("beard") == "stubble": rig.op_line([wp(0, .165, dx, -.052 - .006 * math.cos(dx * 20), 1.015) for dx in (-.045, 0, .045)], mixc(sk, (120, 50, 40), .40), lw * .8)
    # nose: real volume,'''),
 ('def _head(rig, sp, P, F, dep):','EYES = [(74, 46, 30), (74, 46, 30), (96, 66, 36), (64, 88, 74), (70, 98, 124), (58, 40, 30)]\ndef op_(e): return {"closed": 0, "happy": 0, "squint": .3, "half": .5}.get(e, 1)\n\n\ndef _head(rig, sp, P, F, dep):'),
 # beard strokes
 ('            if ln > .04 and facing > -.6:\n','            if rig.h > 300: [h.line([(a, _v(.17)), (a * .96, _v(.03))], mixc(bc2, (30, 20, 18), .45), lw * .6, 1.08) for a in (-84, -66, -48, -31, 31, 48, 66, 84)]\n            if ln > .04 and facing > -.6:\n'),
 # hair sheen
 ('                if st == "curly": [rig.op_ell','                if st != "curly" and rig.h > 240: q_ = rig.loft([ring(.80, .492, .430, -.025, .06), ring(.93, .40, .355, -.035)], hair, own=False, n=18, k=2, caps=(False, False), ink=False); [q_.line([(a, .1), (a * .8, .95)], mixc(hair, (24, 16, 14), .5) if i % 2 else mixc(hair, (236, 206, 160), .28), lw * .8, 1.01) for i, a in enumerate((-78, -52, -30, -9, 12, 34, 56, 80))]\n                if st == "curly": [rig.op_ell'),
 # legs in one piece
 ('sr = (.041, .043, .032, .026) if leg != "jeans" else (.045, .043, .040, .040); sh_ = rig.tube(','sr = (.041, .043, .032, .026) if leg != "jeans" else (.045, .043, .040, .040); one = shc == (hose if leg not in ("jeans",) else c2) and abs(dl - ds) < .10 and leg != "bracae"; rig.items.pop() if one else None; rig.tube([hj, (hj + K) / 2, K - (K - hj) * .10, K + (E - K) * .08 + G.f * .004, K + (E - K) * .36 - G.f * .008, K + (E - K) * .75, E], (th[0], th[1], th[2] * 1.02, sr[0] * 1.0, sr[1] * 1.03, sr[2], sr[3]), shc, depth=max(dl, ds) - .001) if one else None; sh_ = rig.tube('),
 # arms in one piece with a crease at the elbow
 ('        elif wide: rig.tube([shd, (shd + EL) / 2, EL], (.050 * b, .054 * b, .052 * b), arm, depth=du + bi)\n        else: rig.tube([shd, (shd + EL) / 2, EL], (.046 * b, .041 * b, .032 * b) if not bare else (.042 * b, .040 * b, .030 * b), arm, depth=du + bi)',
  '        elif wide: rig.tube([shd, (shd + EL) / 2, EL], (.050 * b, .054 * b, .052 * b), arm, depth=du + bi)\n        else:\n            joined = fore == arm and abs(du - df_) < .14; rig.tube([shd, (shd + EL) / 2, EL], (.043 * b, .040 * b, .032 * b) if not bare else (.041 * b, .040 * b, .030 * b), arm, depth=du + bi) if not joined else None'),
 ('            rig.tube([EL, EL + (WR - EL) * .35, WR], (.032 * b, .034 * b, .0215), fore, depth=df_ + bi + .004)\n',
  '''            if not (sp["puff"] and tor in ("doublet", "breast") and sp["sleeve"] == "long") and joined:
                q_ = rig.tube([shd, shd + (EL - shd) * .45, shd + (EL - shd) * .88, EL + (WR - EL) * .10, EL + (WR - EL) * .38, WR], (.042 * b, .042 * b, .034 * b, .034 * b, .034 * b, .0215), arm, depth=max(du, df_) + bi + .002, n=16)
                if not bare: [q_.line([(a + d_, v), (a + 34 + d_, v + .025), (a + 62 + d_, v + .01)], mixc(arm, BLACK, .36), lw * .8, 1.01) for v, a, d_ in ((.43, -60, 0), (.49, -40, 8), (.55, -70, 14), (.25, 20, 0), (.80, -30, 0))]
            else: rig.tube([EL, EL + (WR - EL) * .35, WR], (.032 * b, .034 * b, .0215), fore, depth=df_ + bi + .004)
'''),
 ('(.046 * b, .056 * b, .043 * b, .032 * b), arm, depth=du + bi, n=16)','(.040 * b, .051 * b, .041 * b, .032 * b), arm, depth=du + bi, n=16)'),
 ('(.047 * b, .058 * b, .044 * b), arm, depth=du + bi + .001, n=16)','(.041 * b, .053 * b, .042 * b), arm, depth=du + bi + .001, n=16)'),
 ('shd + (EL - shd) * .30 + C.l * s * .010], (.040, .055, .050), steel','shd + (EL - shd) * .28 + C.l * s * .008], (.034, .048, .045), steel'),
])
# stances: weight on one leg, a hand at the belt or on the hilt, arms folded: dealt by the seed
patch('act3.py',[('    if wp == "musket": P, W_ = A_idle(k, t, s, "arquebus")','''    v = int(s * 9973) % 6; sd = 1 if int(s * 7919) % 2 else -1; P.update(roll=P["roll"] + sd * 1.6, hl=P["hl"] + sd * .008, fR=(.020 if sd > 0 else -.004, -.066, 0, 4), fL=(.020 if sd < 0 else -.004, .066, 0, 4), knee=.24, hr=-sd * 2)
    if wp is None and not k.get("plainarms"):
        if v == 1: P.update(R=(.055, -.130, .545), rd=(.5, .8, -.1), fistR=True, elbow=.7)
        elif v == 2: P.update(R=(.105, .020, .592), L=(.120, -.045, .568), rd=(.15, 1, .05), ld=(.15, -1, .05), elbow=.75)
        elif v == 3: P.update(R=(.085, -.045, .555), L=(.090, .045, .555), rd=(.35, .8, -.1), ld=(.35, -.8, -.1), fist=True)
        elif v == 4: P.update(L=(.055, .130, .545), ld=(.5, -.8, -.1), fistL=True, elbow=.7)
        elif v == 5: P.update(R=(-.035, -.120, .52), L=(-.040, .120, .52), rd=(-.6, .7, -.3), ld=(-.6, -.7, -.3))
    if wp == "musket": P, W_ = A_idle(k, t, s, "arquebus")''')])
print('ok')
