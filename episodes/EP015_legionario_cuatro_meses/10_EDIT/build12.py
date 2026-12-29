# -*- coding: utf-8 -*-
"""assemble ep12.py = ep11 framework + dsl12 + shots12_src"""
def rd(p): return open(p, encoding='utf-8').read()
def sub(s, a, b, n=1):
    assert s.count(a) == n, (a[:70], s.count(a)); return s.replace(a, b)
e = rd('ep11.py'); d = rd('dsl11.py'); i = e.index(d) + len(d); j = e.index('SHOTS = S\n') + len('SHOTS = S\n')
out = e[:i] + '\n\n' + rd('dsl12.py') + '\n\n' + rd('shots12_src.py') + e[j:]
out = out.replace('EP011 «La pica»', 'EP012 «Castelnuovo 1539»').replace('EP011_la_pica_v01', 'EP012_castelnuovo_v01').replace('python ep11.py', 'python ep12.py').replace('ep11_{part}', 'ep12_{part}')
out = sub(out, '        if atm:\n            pen = Pen()', '        if mood == "plain": img = scenery._corners(img, 0.22)      # v12: clean air, no cut-out grass\n        if atm:\n            pen = Pen()')
out = sub(out, 'if s["D"] < 0.7])\n', 'if s["D"] < 0.7]); meter()\n')
out = out.replace('audio9', 'audio12'); out = sub(out, 'from PIL import Image\n', 'from PIL import Image, ImageFilter\n')
open('ep12.py', 'w', encoding='utf-8').write(out); print('built')
