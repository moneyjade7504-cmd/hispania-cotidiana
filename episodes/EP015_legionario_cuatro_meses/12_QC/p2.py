# drop the drafting alternatives «A if False else B» from the shot files, vary the clouds per place
import ast, re, sys
class T(ast.NodeTransformer):
    pass
for p in ('shots15a_src.py', 'shots15b_src.py', 'shots15c_src.py'):
    s = open(p, encoding='utf-8').read(); n = 0
    while True:
        tree = ast.parse(s); hit = None; L = s.split('\n'); off = [0]
        for l in L: off.append(off[-1] + len(l.encode('utf-8')) + 1)
        for q in ast.walk(tree):
            if isinstance(q, ast.IfExp) and isinstance(q.test, ast.Constant) and q.test.value is False: hit = q; break
        if hit is None: break
        b = s.encode('utf-8'); a0, a1 = off[hit.lineno - 1] + hit.col_offset, off[hit.end_lineno - 1] + hit.end_col_offset; o = hit.orelse; b0, b1 = off[o.lineno - 1] + o.col_offset, off[o.end_lineno - 1] + o.end_col_offset
        s = (b[:a0] + b[b0:b1] + b[a1:]).decode('utf-8'); n += 1
    s = s.replace('[ltent_ for ltent_ in ()] + ', '').replace('fc("josefo", 10, 10, 10, 90, "idle", t_in=99), ', ''); open(p, 'w', encoding='utf-8', newline='').write(s); print(p, n)
s = open('tod.py', encoding='utf-8').read(); i = s.index('def bg_fn('); j = s.index('\ndef ', i + 5); f = s[i:j]; print(re.findall(r'sky_tod\([^)]*\)', f))
g = re.sub(r'sky_tod\(mode, t\)', 'sky_tod(mode, t, seed=__import__("zlib").crc32((plate_name + mode).encode()) % 997)', f); s = s[:i] + g + s[j:]; open('tod.py', 'w', encoding='utf-8', newline='').write(s)
