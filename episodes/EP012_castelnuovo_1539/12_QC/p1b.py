def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:80],s.count(a)); s=s.replace(a,b)
p='fig3.py'; s=open(p,encoding='utf-8').read()
sub("ik(hj, A_, .232, .222, pole)","ik(hj, A_, .226, .213, pole)")
sub("R=(.045, -.165, .50), L=(.045, .165, .50)","R=(.040, -.150, .492), L=(.040, .150, .492)")
sub('P.get("elbow", .55)','P.get("elbow", .30)')
# skirts in front of the thighs, coats split into lining (behind the legs) and cloth (over them)
sub('''    kR, kL = knees["R"], knees["L"]; mid''','''    lg = [rig.depth(p) for p in (knees["R"], knees["L"], hipj["R"], hipj["L"])]; dS = max(dT + .002, max(lg) + .012); dI = min(dT, min(lg)) - .03
    kR, kL = knees["R"], knees["L"]; mid''')
sub('knees, feet = {}, {}','knees, feet, hipj = {}, {}, {}')
sub('knees[nm], feet[nm] = K, E;','knees[nm], feet[nm] = K, E; hipj[nm] = (hj + K) / 2;')
sub('return rig.loft(rr, col, depth=depth, n=n, k=2, caps=(False, False), open_=open_, inner=inner)','return rig.loft(rr, col, depth=depth, n=n, k=2, caps=(False, False), open_=open_, inner=inner, split=(dI, depth) if open_ else None)')
sub('c1, dT - .012, follow=.8)','c1, dS, follow=.8)'); sub('c1, dT - .006, open_=(20, 340)','c1, dS, open_=(20, 340)'); sub('c1, dT - .006, open_=(58, 302)','c1, dS, open_=(58, 302)')
sub('sp.get("c4", c1), dT - .006, follow=.8)','sp.get("c4", c1), dS, follow=.8)'); sub('LEATHER, dT - .004, rf=.080','LEATHER, dS + .001, rf=.080'); sub('c1, dT - .004, rf=.072','c1, dS, rf=.072'); sub('steel, dT + .002, rf=.078','steel, dS + .001, rf=.078')
sub('rig.begin(dT + .03 * float(np.dot(G.f, rig.view)) + .002 * s)','rig.begin(dS + .004 + .001 * s)')
sub('bt, depth=dT + .006, n=22','bt, depth=dS + .006, n=22')
sub("du = rig.depth((shd + EL) / 2); df_ = rig.depth((EL + WR) / 2); bi = .012","du = rig.depth((shd + EL) / 2); df_ = rig.depth((EL + WR) / 2); bi = .012 + (max(0.0, dS - dT + .004) if dF > -.3 else 0.0)")
# crests and combs as quads
sub("rig.op_poly([p + tw for p in P] + [p - tw for p in P][::-1], rig.tone(cc, F.u), OUT, lw)","_ridge(rig, P, tw, cc, lw)")
sub("rig.op_poly([p + tw for p in P] + [p - tw for p in P][::-1], rig.tone(st, F.u), OUT, lw * .8)","_ridge(rig, P, tw, st, lw * .8)")
sub("def _plume(","""def _ridge(rig, P, tw, col, lw):
    for a, b in zip(P, P[1:]):
        n = unit(np.cross(b - a, tw)); n = n if n[1] > 0 or abs(n[1]) < .02 else -n
        q = [a + tw, b + tw, b - tw, a - tw]; rig.op_line([q[0], q[1]], OUT, lw * 2); rig.op_line([q[2], q[3]], OUT, lw * 2); rig.op_poly(q, rig.tone(col, n))


def _plume(""")
sub("sd = unit(np.cross(up, back)) * .022 * s * k","sd = unit(np.cross(up, back)) * .050 * s * k")
sub("own=False, n=16, k=3); rig.begin(dep + (.051","own=False, n=16, k=3, caps=(False, True)); rig.begin(dep + (.051")
sub('rig.begin(dep + .004); rig.loft([ring(1.0, .40, .36, -.04)','rig.begin(dep + .004); h.patch(104, 256, _v(.22), _v(.66), sp["hair"], out=1.05, n=10); rig.loft([ring(1.0, .40, .36, -.04)')
open(p,'w',encoding='utf-8',newline='').write(s)
