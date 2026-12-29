import re
def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s): open(p, 'w', encoding='utf-8').write(s)
def sub(p, *prs):
    s = rd(p)
    for a, b in prs: assert s.count(a) == 1, (p, a[:60], s.count(a)); s = s.replace(a, b)
    wr(p, s)
