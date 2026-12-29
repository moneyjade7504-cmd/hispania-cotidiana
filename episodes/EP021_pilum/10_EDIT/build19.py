# -*- coding: utf-8 -*-
"""assemble ep19.py = ep18 framework + dsl19 + shots19a/b/c/d"""
import os
def rd(p): return open(p, encoding='utf-8').read()
e = rd('ep18.py'); d = rd('dsl18.py'); i = e.index(d) + len(d); b = '\n\n'.join(rd(f'shots18{c}_src.py') for c in 'abcd') + '\n'; j = e.index(b) + len(b)
out = e[:i] + '\n\n' + rd('dsl19.py') + '\n\n' + '\n\n'.join(rd(f'shots19{c}_src.py') for c in 'abcd' if os.path.exists(f'shots19{c}_src.py')) + '\n' + e[j:]
for a, b in (('EP018 «Viriato»', 'EP019 «El río del Olvido»'), ('EP018_viriato_v01', 'EP019_rio_del_olvido_v01'), ('python ep18.py', 'python ep19.py'), ('ep18_{part}', 'ep19_{part}'), ('audio18', 'audio19')): out = out.replace(a, b)
open('ep19.py', 'w', encoding='utf-8').write(out); print('built')
