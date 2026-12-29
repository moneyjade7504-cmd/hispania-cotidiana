p='rig3.py'; s=open(p,encoding='utf-8').read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:80],s.count(a)); s=s.replace(a,b)
# smooth cel shading: base silhouette + light / shadow areas with interpolated borders
i=s.index("        fv = N @ self.view; d = N @ self.light"); j=s.index("        return Surf(self, R)\n\n    def tube")
s=s[:i]+'''        fv = N @ self.view; Q = self.PP(A); tn = self.tones(col); ti = self.tones(inner) if inner else None; base = self.depth(R[:, 0].mean(0)) if depth is None else depth
        if own and split is None: self.begin(base + bias)
        Nv = np.zeros((m, n + 1, 3))      # vertex normals
        for a_ in (0, 1):
            for b_ in (0, 1): Nv[a_:m - 1 + a_, b_:n + b_] += N
        if open_ is None: q_ = Nv[:, 0] + Nv[:, n]; Nv[:, 0] = q_; Nv[:, n] = q_
        Nv /= np.maximum(np.linalg.norm(Nv, axis=-1, keepdims=True), 1e-9); D = Nv @ self.light
        w = self.lw * 2 * lw; front, back = [], []
        for i in range(m - 1):
            j = 0
            while j < n:
                vis = fv[i, j] > 0
                if not vis and open_ is None: j += 1; continue
                j2 = j
                while j2 < n and (fv[i, j2] > 0) == vis: j2 += 1
                (front if vis else back).append((i, j, j2)); j = j2
        def area(i, j, j2, lim, sign):
            """part of strip i between columns j..j2 where sign*(D - lim) > 0, borders interpolated on both rings"""
            out = []; jj = j
            e0, e1 = sign * (D[i] - lim), sign * (D[i + 1] - lim)
            while jj < j2:
                P = [(Q[i, jj], e0[jj]), (Q[i, jj + 1], e0[jj + 1]), (Q[i + 1, jj + 1], e1[jj + 1]), (Q[i + 1, jj], e1[jj])]
                if max(p[1] for p in P) > 0:
                    if min(p[1] for p in P) > 0:
                        k0 = jj
                        while jj + 1 < j2 and min(e0[jj + 2], e1[jj + 2]) > 0: jj += 1
                        out.append([tuple(q) for q in Q[i, k0:jj + 2]] + [tuple(q) for q in Q[i + 1, k0:jj + 2][::-1]])
                    else:
                        c = []
                        for a_, b_ in zip(P, P[1:] + P[:1]):
                            if a_[1] > 0: c.append(tuple(a_[0]))
                            if (a_[1] > 0) != (b_[1] > 0): u = a_[1] / (a_[1] - b_[1]); c.append(tuple(a_[0] + (b_[0] - a_[0]) * u))
                        if len(c) > 2: out.append(c)
                jj += 1
            return out
        def emit(lst, t3, flip):
            strips = [[tuple(q) for q in Q[i, j:j2 + 1]] + [tuple(q) for q in Q[i + 1, j:j2 + 1][::-1]] for i, j, j2 in lst]
            if ink:
                for p in strips: self.cur.append(("l", p + [p[0]], OUT, w))
            extra = []
            if not flip:
                for e, ring, on in ((0, 0, caps[0]), (1, m - 1, caps[1])):
                    if not on or open_ is not None: continue
                    nm = unit(np.cross(R[ring, 1], R[ring, 2])); nm = nm if float(np.dot(nm, R[ring, 0] - R[m // 2, 0])) >= 0 else -nm
                    if float(np.dot(nm, self.view)) > 0:
                        extra.append(([tuple(q) for q in Q[ring]], self.tone(col, nm)))
                        if ink: self.cur.append(("l", extra[-1][0] + [extra[-1][0][0]], OUT, w))
            for p in strips: self.cur.append(("p", p, t3[1] if not flip else t3[2], None, 0))
            if not flip:
                for i, j, j2 in lst:
                    for a_ in area(i, j, j2, 0.04, -1): self.cur.append(("p", a_, t3[2], None, 0))
                    for a_ in area(i, j, j2, 0.80, 1): self.cur.append(("p", a_, t3[0], None, 0))
            for p, c in extra: self.cur.append(("p", p, c, None, 0))
        if split is not None: self.begin(split[0])
        if back: emit(back, ti or tn, True)
        if split is not None: self.begin(split[1])
        if front: emit(front, tn, False)
'''+s[j:]
sub("own=True, ink=True):","own=True, ink=True, split=None):")
open(p,'w',encoding='utf-8',newline='').write(s)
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
sub('depth=dT + .003, n=26, k=3, caps=(False, False)); B_.line','depth=dT + .003, n=26, k=3, caps=(False, False)); B_.line')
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
