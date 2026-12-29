# -*- coding: utf-8 -*-
"""assemble ep15.py = ep14 framework + dsl15 + shots15a/b/c"""
def rd(p): return open(p, encoding='utf-8').read()
e = rd('ep14.py'); d = rd('dsl14.py'); i = e.index(d) + len(d); b = rd('shots14b_src.py'); j = e.index(b) + len(b)
out = e[:i] + '\n\n' + rd('dsl15.py') + '\n\n' + '\n\n'.join(rd(f'shots15{c}_src.py') for c in 'abc') + '\n' + e[j:]
a = '        img = PL.grade(img, {"day"'; assert out.count(a) == 1
out = out.replace(a, '        if mood == "plain": img = light15.wash(img, getattr(fn, "key", "day"), t)      # v15: the sun of the shot\n' + a)
for a, b in (('EP014 «Campamento romano de noche»', 'EP015 «Legionario en cuatro meses»'), ('EP014_campamento_romano_v01', 'EP015_legionario_cuatro_meses_v01'), ('python ep14.py', 'python ep15.py'), ('ep14_{part}', 'ep15_{part}'), ('audio14', 'audio15')): out = out.replace(a, b)
open('ep15.py', 'w', encoding='utf-8').write(out); print('built')
