# -*- coding: utf-8 -*-
"""assemble ep20.py = ep19 framework + dsl20 + shots20a/b/c/d"""
import os
def rd(p): return open(p, encoding='utf-8').read()
e = rd('ep19.py'); d = rd('dsl19.py'); i = e.index(d) + len(d); b = '\n\n'.join(rd(f'shots19{c}_src.py') for c in 'abcd') + '\n'; j = e.index(b) + len(b)
out = e[:i] + '\n\n' + rd('dsl20.py') + '\n\n' + '\n\n'.join(rd(f'shots20{c}_src.py') for c in 'abcd' if os.path.exists(f'shots20{c}_src.py')) + '\n' + e[j:]
for a, b in (('EP019 «El río del Olvido»', 'EP020 «La espada hispana»'), ('EP019_rio_del_olvido_v01', 'EP020_espada_hispana_v01'), ('python ep19.py', 'python ep20.py'), ('ep19_{part}', 'ep20_{part}'), ('audio19', 'audio20')): out = out.replace(a, b)
open('ep20.py', 'w', encoding='utf-8').write(out); print('built')
