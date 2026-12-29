# -*- coding: utf-8 -*-
"""assemble ep18.py = ep17 framework + dsl18 + shots18a/b/c/d"""
import os
def rd(p): return open(p, encoding='utf-8').read()
e = rd('ep17.py'); d = rd('dsl17.py'); i = e.index(d) + len(d); b = '\n\n'.join(rd(f'shots17{c}_src.py') for c in 'abcd') + '\n'; j = e.index(b) + len(b)
out = e[:i] + '\n\n' + rd('dsl18.py') + '\n\n' + '\n\n'.join(rd(f'shots18{c}_src.py') for c in 'abcd' if os.path.exists(f'shots18{c}_src.py')) + '\n' + e[j:]
for a, b in (('EP017 «La tortuga romana (testudo)»', 'EP018 «Viriato»'), ('EP017_la_tortuga_romana_v01', 'EP018_viriato_v01'), ('python ep17.py', 'python ep18.py'), ('ep17_{part}', 'ep18_{part}'), ('audio17', 'audio18')): out = out.replace(a, b)
open('ep18.py', 'w', encoding='utf-8').write(out); print('built')
