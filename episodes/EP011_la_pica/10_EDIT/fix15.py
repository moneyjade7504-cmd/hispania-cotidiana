from fix11h import sub, rd, wr
d = rd('dsl11.py'); a = d.index('# v10: nobody stands'); b = d.index('def R_(kind')
d = d[:a] + '''# v10b: a formation has ONE direction. Men who fight, march or shoot together face the same way (toward the enemy) with parallel weapons;
# the direction changes from shot to shot. Only men standing at ease look around one by one, and never with their backs to the line.
DRILL = {"calar", "bote", "guardia", "recibe", "descarga", "bayoneta", "go", "charge"}
EASE = {"cheer": ("front34", "front", "front34"), "argue": ("front34", "side"), "mourn": ("front34", "side"), "look_far": ("front34", "side"), "dig": ("front34", "side"), "idle": ("front34", "front", "front34"), "hit": ("side", "front34")}


def look_around(i, d=1, h0=45):
    """standing men turn now and then: [(t, heading)]; from profile to facing the camera"""
    r = random.Random(i * 7 + 3); t, hd, out = 0.0, h0 + r.choice((0, 0, 45, -45)), []; out.append((0.0, hd))
    for _ in range(3): t += r.uniform(1.8, 3.4); n = h0 + r.choice((0, 45, -45)); out += [(t, hd), (t + 0.5, n)]; t += 0.5; hd = n
    return [(a, b if d > 0 else 180 - b) for a, b in out]


def face_to(act, i, start, kk, d):
    if "view" in kk or "turn" in kk: return
    if act in DRILL: kk["view"] = "front34" if (start // 4) % 3 == 1 else "side"
    elif act == "alto":
        if i % 2 == 0 and not kk.get("path"): kk["turn"] = look_around(i + start, d)
        else: kk["view"] = "front34" if i % 4 == 1 or kk.get("path") else "side"
    elif act in EASE: kk["view"] = EASE[act][i % len(EASE[act])]


def G(kind, n, x0, dx, g, h, d=1, act="alto", start=0, dg=22, **k):
    """group of one kind; a kw given as {'each': [...]} is dealt out man by man"""
    out = []
    for i in range(n):
        kk = {a: _deal(v, i) for a, v in k.items()}; kk.setdefault("seed", i * 0.53); hh = h * (1 - 0.04 * (i % 2))
        if act in ("go", "charge") and "route" in k: kk["route"] = [(p[0] + i * dx, p[1] + (i % 2) * dg) for p in k["route"]]; kk["t0"] = i * 0.06
        if kind == "rodelero95" and act in ("idle", "go"): kk.setdefault("post", rod(hh, d))
        face_to(act, i, start, kk, d); one = act in DRILL and kk.get("view") != "side"; gg = g + ((i if dx * d > 0 else n - 1 - i) * 9 if one else (i % 2) * dg)      # diagonal group: each man a step nearer than the one behind
        out.append((0 if one else i % 2, i * dx * d, A(K(kind, start + i), x0 + i * dx, gg, hh if not one else h, d, act, **kk)))
    if act in DRILL: out.sort(key=lambda q: q[:2])      # far file first; in each file rear to front: a pike passes behind the next man, never across his body
    return [q[2] for q in out]


''' + d[b:]
i = d.index('def bview('); j = d.index('\n', i); d = d[:i] + 'def bview(rr, c): return "front34"' + d[j:]
d = d.replace('    """a pike block; pk = ', '    if view is bview and pk != "up": view = lambda rr, c: "side"      # levelled pikes: one direction for the whole block\n    """a pike block; pk = ', 1)
a = d.index('    return [A(K("arcabucero22", start + r_ * 2 + j)'); b = d.index('\n', a)
d = d[:a] + '    return [A(K("arcabucero22", start + r_ * 2 + j), x0 + r_ * dx + j * 22, RAMP - 4 + j * 34, h, -1, "descarga", fires=fires[r_] if fires else [], seed=r_ * 0.4 + j, view=view) for j in range(2) for r_ in (3, 2, 1, 0)]' + d[b:]
d = d.replace('def ranks(fires=None, x0=1200, dx=92, h=292, start=0):', 'def ranks(fires=None, x0=1200, dx=92, h=292, start=0, view="side"):')
d = d.replace('("front34", "side", "front34", "front", "front34", "back34")[i % 6]', '("front34", "side", "front34", "front", "front34", "side")[i % 6]'); wr('dsl11.py', d)
sub('pica.py', ('    if view == "back": P["arms_behind"] = True\n', '    P["elbow_down"] = True\n    if view == "back": P["arms_behind"] = True\n'))
sub('civil8.py', ('ik2(S, tgt, Lu, Lf, lambda p: p[0] * side_ + p[1] * 0.2)', 'ik2(S, tgt, Lu, Lf, (lambda p: p[1] + p[0] * side_ * 0.25) if P.get("elbow_down") else (lambda p: p[0] * side_ + p[1] * 0.2))'))
s = rd('shots11_src.py')
s = s.replace('view={"each": ["front34", "front", "front34"]}', 'view="front34"').replace('ang={"each": [16, 20, 24, 18, 22]}', 'ang={"each": [17, 18, 19, 18, 17]}').replace('ang={"each": [15, 20, 24, 18, 22]}', 'ang={"each": [17, 18, 19, 18, 17]}').replace('ang={"each": [16, 20, 24, 18]}', 'ang={"each": [17, 18, 19, 18]}')
ls = s.split('\n')
for nm in ("b_cuatro", "b_detras", "b_vuelta"):
    i = next(k for k, l in enumerate(ls) if f'name="{nm}"' in l); ls[i] = ls[i].replace('ranks([[x] for x in _t])', 'ranks([[x] for x in _t], view="front34")').replace('ranks()', 'ranks(view="front34")'); assert 'view="front34"' in ls[i], nm
wr('shots11_src.py', '\n'.join(ls))
