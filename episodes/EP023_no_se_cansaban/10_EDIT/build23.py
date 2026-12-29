# -*- coding: utf-8 -*-
"""assemble ep23.py = ep22 framework + dsl23 + shots23a/b/c/d"""
import os
def rd(p): return open(p, encoding='utf-8').read()
e = rd('ep22.py'); d = rd('dsl22.py'); i = e.index(d) + len(d); b = '\n\n'.join(rd(f'shots22{c}_src.py') for c in 'abcd') + '\n'; j = e.index(b) + len(b)
out = e[:i] + '\n\n' + rd('dsl23.py') + '\n\n' + '\n\n'.join(rd(f'shots23{c}_src.py') for c in 'abcd' if os.path.exists(f'shots23{c}_src.py')) + '\n' + e[j:]
for a, b in (('EP022 «Los rezagados»', 'EP023 «No se cansaban»'), ('EP022_rezagados_v01', 'EP023_no_se_cansaban_v01'), ('python ep22.py', 'python ep23.py'), ('ep22_{part}', 'ep23_{part}'), ('audio22', 'audio23')): out = out.replace(a, b)
open('ep23.py', 'w', encoding='utf-8').write(out); print('built')
