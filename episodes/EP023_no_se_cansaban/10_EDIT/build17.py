# -*- coding: utf-8 -*-
"""assemble ep17.py = ep16 framework + dsl17 + shots17a/b/c/d"""
import os
def rd(p): return open(p, encoding='utf-8').read()
e = rd('ep16.py'); d = rd('dsl16.py'); i = e.index(d) + len(d); b = '\n\n'.join(rd(f'shots16{c}_src.py') for c in 'abcd') + '\n'; j = e.index(b) + len(b)
out = e[:i] + '\n\n' + rd('dsl17.py') + '\n\n' + '\n\n'.join(rd(f'shots17{c}_src.py') for c in 'abcd' if os.path.exists(f'shots17{c}_src.py')) + '\n' + e[j:]
for a, b in (('EP016 «¿Por qué toda Europa temía a los tercios?»', 'EP017 «La tortuga romana (testudo)»'), ('EP016_miedo_a_los_tercios_v01', 'EP017_la_tortuga_romana_v01'), ('python ep16.py', 'python ep17.py'), ('ep16_{part}', 'ep17_{part}'), ('audio16', 'audio17')): out = out.replace(a, b)
open('ep17.py', 'w', encoding='utf-8').write(out); print('built')
