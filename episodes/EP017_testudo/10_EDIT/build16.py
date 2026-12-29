# -*- coding: utf-8 -*-
"""assemble ep16.py = ep15 framework + dsl16 + shots16a/b/c"""
def rd(p): return open(p, encoding='utf-8').read()
e = rd('ep15.py'); d = rd('dsl15.py'); i = e.index(d) + len(d); b = '\n\n'.join(rd(f'shots15{c}_src.py') for c in 'abc') + '\n'; j = e.index(b) + len(b)
out = e[:i] + '\n\n' + rd('dsl16.py') + '\n\n' + '\n\n'.join(rd(f'shots16{c}_src.py') for c in 'abcd') + '\n' + e[j:]
for a, b in (('EP015 «Legionario en cuatro meses»', 'EP016 «¿Por qué toda Europa temía a los tercios?»'), ('EP015_legionario_cuatro_meses_v01', 'EP016_miedo_a_los_tercios_v01'), ('python ep15.py', 'python ep16.py'), ('ep15_{part}', 'ep16_{part}'), ('audio15', 'audio16')): out = out.replace(a, b)
open('ep16.py', 'w', encoding='utf-8').write(out); print('built')
