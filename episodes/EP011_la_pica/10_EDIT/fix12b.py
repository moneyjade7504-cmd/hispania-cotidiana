from fix11h import sub, rd, wr
s = rd('civil8.py'); assert s.count('(1 if not back else -0.3)') == 2; s = s.replace('(1 if not back else -0.3)', '(1 if not back else 0.62)')
a = '        _hair_back(pen, sp, Q, u, hair, head, tn, lw, old)\n        return\n'; assert s.count(a) == 1
s = s.replace(a, '        _hair_back(pen, sp, Q, u, hair, head, tn, lw, old)\n        if sp.get("head") in _ren.HEADS and sp.get("head") not in ("long",): _ren.head_turn(pen, sp, Q, u, tn, lw, True, s, -d)   # v10: hats and helmets seen from behind\n        return\n'); wr('civil8.py', s)
q = rd('pica.py')
for x in ('    o = civ(pen, hum.who, P, x, g, h, d, key=key or hum.key, shadow=True, view=view)',):
    assert q.count(x) == 2; q = q.replace(x, '    if view == "front34" and P.get("legs") and P["legs"][0][0] < P["legs"][1][0]: P["legs"] = (P["legs"][1], P["legs"][0])   # no crossed legs\n' + x)
wr('pica.py', q)
