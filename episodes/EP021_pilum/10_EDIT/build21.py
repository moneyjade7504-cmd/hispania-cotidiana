# -*- coding: utf-8 -*-
"""assemble ep21.py = ep20 framework + dsl21 + shots21a/b/c/d"""
import os
def rd(p): return open(p, encoding='utf-8').read()
e = rd('ep20.py'); d = rd('dsl20.py'); i = e.index(d) + len(d); b = '\n\n'.join(rd(f'shots20{c}_src.py') for c in 'abcd') + '\n'; j = e.index(b) + len(b)
out = e[:i] + '\n\n' + rd('dsl21.py') + '\n\n' + '\n\n'.join(rd(f'shots21{c}_src.py') for c in 'abcd' if os.path.exists(f'shots21{c}_src.py')) + '\n' + e[j:]
for a, b in (('EP020 «La espada hispana»', 'EP021 «El pilum»'), ('EP020_espada_hispana_v01', 'EP021_pilum_v01'), ('python ep20.py', 'python ep21.py'), ('ep20_{part}', 'ep21_{part}'), ('audio20', 'audio21')): out = out.replace(a, b)
open('ep21.py', 'w', encoding='utf-8').write(out); print('built')
