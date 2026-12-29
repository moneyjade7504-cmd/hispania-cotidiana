# -*- coding: utf-8 -*-
"""assemble ep22.py = ep21 framework + dsl22 + shots22a/b/c/d"""
import os
def rd(p): return open(p, encoding='utf-8').read()
e = rd('ep21.py'); d = rd('dsl21.py'); i = e.index(d) + len(d); b = '\n\n'.join(rd(f'shots21{c}_src.py') for c in 'abcd') + '\n'; j = e.index(b) + len(b)
out = e[:i] + '\n\n' + rd('dsl22.py') + '\n\n' + '\n\n'.join(rd(f'shots22{c}_src.py') for c in 'abcd' if os.path.exists(f'shots22{c}_src.py')) + '\n' + e[j:]
for a, b in (('EP021 «El pilum»', 'EP022 «Los rezagados»'), ('EP021_pilum_v01', 'EP022_rezagados_v01'), ('python ep21.py', 'python ep22.py'), ('ep21_{part}', 'ep22_{part}'), ('audio21', 'audio22')): out = out.replace(a, b)
open('ep22.py', 'w', encoding='utf-8').write(out); print('built')
