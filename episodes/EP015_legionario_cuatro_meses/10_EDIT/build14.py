# -*- coding: utf-8 -*-
"""assemble ep14.py = ep13 framework + dsl14 + shots14a/b"""
import re
def rd(p): return open(p, encoding='utf-8').read()
e = rd('ep13.py'); d = rd('dsl13.py'); i = e.index(d) + len(d); s13 = rd('shots13_src.py'); j = e.index(s13) + len(s13)
# the final assembly (SHOTS = S ...) stays; the shots of EP013 go out
out = e[:i] + '\n\n' + rd('dsl14.py') + '\n\n' + rd('shots14a_src.py') + '\n\n' + rd('shots14b_src.py') + e[j:]
for a, b in (('EP013 «Un tercio por dentro»', 'EP014 «Campamento romano de noche»'), ('EP013_tercio_por_dentro_v01', 'EP014_campamento_romano_v01'), ('python ep13.py', 'python ep14.py'), ('ep13_{part}', 'ep14_{part}'), ('audio13', 'audio14')): out = out.replace(a, b)
open('ep14.py', 'w', encoding='utf-8').write(out); print('built')
