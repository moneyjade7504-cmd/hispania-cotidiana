# -*- coding: utf-8 -*-
"""assemble ep13.py = ep12 framework + dsl13 + shots13_src"""
def rd(p): return open(p, encoding='utf-8').read()
def sub(s, a, b, n=1):
    assert s.count(a) == n, (a[:70], s.count(a)); return s.replace(a, b)
e = rd('ep12.py'); d = rd('dsl12.py'); i = e.index(d) + len(d); j = e.index('SHOTS = S\n') + len('SHOTS = S\n')
out = e[:i] + '\n\n' + rd('dsl13.py') + '\n\n' + rd('shots13_src.py') + e[j:]
out = out.replace('EP012 «Castelnuovo 1539»', 'EP013 «Un tercio por dentro»').replace('EP012_castelnuovo_v01', 'EP013_tercio_por_dentro_v01').replace('python ep12.py', 'python ep13.py').replace('ep12_{part}', 'ep13_{part}').replace('audio12', 'audio13')
open('ep13.py', 'w', encoding='utf-8').write(out); print('built')
