from fix11h import sub, rd, wr
# ---------------- engine: forced view for walkers, struck man keeps his direction
sub('motion8.py', ("        view, d = view_of(head)\n        P = walk8(", "        view, d = view_of(head)\n        if k.get(\"view\"): view, d = k[\"view\"], (1 if math.cos(math.radians(head)) >= 0 else -1)   # v10: walk diagonally\n        P = walk8("))
sub('pica.py', ('"hit", at=0.0, t0=k["hit_at"])', '"hit", at=0.0, t0=k["hit_at"], view=facing(k, d, t)[0])'))
f = rd('formation.py')
f = f.replace('(u - 0.5) * hh * 4.2, g + hh * 0.42', '(u - 0.5) * hh * 3.4, g + hh * 0.34').replace('d * hh * 2.3, sh[1] - hh * 0.05', 'd * hh * 1.7, sh[1] - hh * 0.04').replace('g - hh * 2.4, tip[1]', 'g - hh * 1.8, tip[1]').replace('d * hh * 1.5, sh[1] + hh * 0.05', 'd * hh * 1.25, sh[1] + hh * 0.05').replace('g - hh * 2.2 + bob', 'g - hh * 1.75 + bob')
a = '            spr, foot = sprite(who, view, hh, d, act_pose=P, key=key)\n            _paste(pen, spr, foot, xx, gg)\n'; assert f.count(a) == 1
f = f.replace(a, '            spr, foot = sprite(who, view(rr, c) if callable(view) else view, hh, d, act_pose=P, key=key)\n            _paste(pen, spr, foot, xx, gg)\n'); wr('formation.py', f)
# ---------------- DSL
d = rd('dsl11.py')
d = d.replace('def G(kind, n,', '''# v10: nobody stands in a row of identical profiles — each man gets his own direction among the 8 (unless the shot says view=/turn=)
FIGHT = ("side", "front34", "back34", "front34", "side", "back34")
VW = {"alto": ("front34", "side", "front", "front34", "back34"), "calar": FIGHT, "bote": FIGHT, "guardia": FIGHT, "recibe": FIGHT, "descarga": ("front34", "side", "back34", "front34"), "go": ("front34", "side", "back34", "front34"),
      "hit": ("front34", "side", "back34"), "cheer": ("front34", "front", "front34", "back34"), "argue": ("front34", "side", "back34"), "mourn": ("front34", "side"), "look_far": ("front34", "side", "back34"), "dig": ("front34", "side", "back34"), "idle": ("front34", "front", "front34"), "bayoneta": ("front34", "side", "front34")}


def look_around(i, d=1, h0=45):
    """standing men turn now and then: [(t, heading)] stepping through the 8 views"""
    r = random.Random(i * 7 + 3); t, hd, out = 0.0, h0 + r.choice((0, 0, 45, -45)), []; out.append((0.0, hd))
    for _ in range(4): t += r.uniform(1.3, 2.6); n = h0 + r.choice((0, 45, -45, -90)); out += [(t, hd), (t + 0.5, n)]; t += 0.5; hd = n
    return [(a, b if d > 0 else 180 - b) for a, b in out]


def face_to(act, i, kk, d):
    if "view" in kk or "turn" in kk or act not in VW: return
    if act == "alto" and i % 2 == 0 and not kk.get("path"): kk["turn"] = look_around(i, d)
    else: kk["view"] = VW[act][i % len(VW[act])]


def G(kind, n,''')
d = d.replace('''        out.append(A(K(kind, start + i), x0 + i * dx, g + (i % 2) * dg, hh, d, act, **kk))
    return out


''', '''        face_to(act, i + start, kk, d); out.append(A(K(kind, start + i), x0 + i * dx, g + (i % 2) * dg, hh, d, act, **kk))
    return out


''', 1)
d = d.replace('def N(who, x, g, h, d=1, act="idle", **k): return A(who, x, g, h, d, act, **k)', '''def N(who, x, g, h, d=1, act="idle", **k):
    if act in ("alto", "descarga", "recibe", "go", "argue", "point", "reload", "look_far", "bow", "read_letter") and "view" not in k and "turn" not in k: k["view"] = "front34"
    return A(who, x, g, h, d, act, **k)''')
i = d.index('def _pikes('); j = d.index('def blk('); d = d[:i] + '''def bview(rr, c): return ("front34", "front34", "side", "front34", "front34")[(rr * 3 + c * 2) % 5]


def _pikes(pen, t, x, y, cols, rows, h, kind, d, pk, view=bview, ln=1.95):
    import pica
    e = pk if isinstance(pk, float) else (ease_io(prog(t, lo(pk[0]), lo(pk[0]) + 0.8)) if isinstance(pk, tuple) else (1.0 if pk == "level" else 0.0))
    for rr in range(rows):
        for c in range(cols):
            hh = h * (1.0 - (rows - 1 - rr) * 0.04); xx = x + c * h * 0.30 * d + rr * h * 0.075 * d; gg = y + rr * h * 0.12; v = view(rr, c) if callable(view) else view
            a = math.radians(lerp(87 + math.sin(t + c) * 0.8, 3 + rr * 1.5, e)); S = pica.space(xx, gg, hh, d, v, 0.10); pica.shaft3(pen, S, (0.06, pica.LAT[v] * 2, 0.52), (math.cos(a), 0.0, math.sin(a)), hh, ln, 0.40)


''' + d[j:]
a = d.index('def blk('); b = d.index('\ndef sq11'); seg = d[a:b]; print(seg)
seg = seg.replace('march=False, pk="up"):', 'march=False, pk="up", view=bview):').replace('FM.block(pen, t, xx, y, cols, rows, h, kind, d, "side", march=march, pikes=False); _pikes(pen, t, xx, y, cols, rows, h, kind, d, pk)', 'FM.block(pen, t, xx, y, cols, rows, h, kind, d, view, march=march, pikes=False); _pikes(pen, t, xx, y, cols, rows, h, kind, d, pk, view)'); assert 'cols, rows, h, kind, d, pk, view)' in seg; d = d[:a] + seg + d[b:]
d = d.replace('seed=r_ * 0.4 + j) for r_', 'seed=r_ * 0.4 + j, view=("side", "front34", "back34", "front34", "side", "front34", "front34", "side")[r_ * 2 + j]) for r_')
d = d.replace('''-1, act, seed=i * 0.3, **k) for i in range(n)]''', '''-1, act, seed=i * 0.3, **{"view": ("front34", "side", "front34", "front", "front34", "back34")[i % 6], **k}) for i in range(n)]''')
d = d.replace('math.cos(a) * 2.88 * h, 1020 - 0.69 * h - math.sin(a) * 2.88 * h', 'math.cos(a) * 2.17 * h, 1020 - 0.69 * h - math.sin(a) * 2.17 * h')
d = d.replace('kind="side", pikes=False', 'pikes=False'); wr('dsl11.py', d)
# ---------------- shots
s = rd('shots11_src.py'); ls = s.split('\n')
def rep(name, *prs):
    i = next(k for k, l in enumerate(ls) if f'name="{name}"' in l)
    for a, b in prs: assert a in ls[i], (name, a); ls[i] = ls[i].replace(a, b)
for nm in ("q_tamano", "q_metros"): rep(nm, ('"guardia", ang=0.5', '"guardia", ang=0.5, ln=3.2, view="side"'))          # true scale: here the script speaks of its length
rep("p_arma", ('"guardia", ang=0.5', '"guardia", ang=0.5, ln=3.2, view="side"'))
i = next(k for k, l in enumerate(ls) if l.startswith('def _four')); ls[i] = ls[i].replace('"guardia", ang=', '"guardia", ln=2.5, view="side", ang=')
rep("m_facil", ('1, "calar",', '1, "calar", view="front34",')); rep("m_lejos", ('1, "guardia",', '1, "guardia", view="front34",')); rep("m_bote", ('1, "bote",', '1, "bote", view="front34",')); rep("r_temible", ('1, "bote",', '1, "bote", view="front34",'))
rep("k_juntas", ('1, "guardia")', '1, "guardia", view="front34")')); rep("m_entreno", ('"bote", 90,', '"bote", 90, view="front34",')); rep("m_dia", ('"guardia", 20,', '"guardia", 20, view={"each": ["front34", "front", "front34"]},'))
rep("k_distancia", ('360, 1, "guardia")', '360, 1, "guardia", view="side")'), ('N(K("coselete", 22), 260', 'N(K("coselete", 22), 420'), ('grow(1310, 1500, 760', 'grow(1060, 1400, 760'), ('crossed(1405, 830', 'crossed(1230, 830'), ('lab(1400, 330', 'lab(1230, 420'))
wr('shots11_src.py', '\n'.join(ls))
