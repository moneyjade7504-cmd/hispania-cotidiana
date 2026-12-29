import re
def sub(p, L):
    s = open(p, encoding='utf-8').read()
    for a, b in L: assert s.count(a) == 1, (p, a[:100], s.count(a)); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8', newline='').write(s)
def line(p, name, f):
    s = open(p, encoding='utf-8').read().split('\n'); k = [i for i, l in enumerate(s) if f'name="{name}"' in l]; assert len(k) == 1, (name, k); o = s[k[0]]; s[k[0]] = f(o); assert s[k[0]] != o, name; open(p, 'w', encoding='utf-8', newline='').write('\n'.join(s))
sub('dsl16.py', [('    k["under"] = [on] + u; sh = _X15(', '    if nm == "campo_alto" and (k.get("cam") or ("", 1))[1] is None: k["cam"] = C("wide", "push", None, (.5, .5)); k["amount"] = .45      # seen from the air nothing may stand still\n    k["under"] = [on] + u; sh = _X15(')])
line('shots16a_src.py', 'p_treinta_anos', lambda l: l.replace('cam=C("wide", "push")', 'cam=C("wide", None)'))
sub('shots16b_src.py', [
 ('lab(820, 300, "la pica", w(46, "la pica", dt=-.05), 64, box=True), lab(1600, 300, "el arma de fuego", w(46, "el arma"), 54, box=True)', 'lab(560, 1012, "la pica", w(46, "la pica", dt=-.05), 54, box=True), lab(1360, 1012, "el arma de fuego", w(46, "el arma"), 54, box=True)'),
 ('fc(K12("pa", 3), 560, 900, 520, 78, "manos"', 'fc(K12("pa", 3), 560, 930, 450, 78, "manos"'), ('fc("cabo", 1360, 900, 500, 102, "manos"', 'fc("cabo", 1360, 930, 440, 102, "manos"'),
 ('w(96, "fuentes", dt=-.6), -.05)', 'a0(96, .2), -.05)'), ('w(96, "mapas", dt=-.2), .02)', 'w(96, "fuentes", dt=-.4), .02)'), ('w(96, "prisas", dt=-.2), .05)', 'w(96, "mapas", dt=-.2), .05)'),
 ('fig(K12("fr57", 20 + i), x, 760, 300, 90, "idle", route=[(x, 760), (x2, 1060)]', 'fig(K12("fr57", 20 + i), x, 620, 104, 90, "idle", route=[(x, 620), (x2, 1100)]'),
 ('((620, 420), (860, 800), (1080, 1140), (1300, 1500)))], under=[mass("pa", 22', '((780, 300), (900, 760), (1020, 1200), (1140, 1640)))], under=[mass("pa", 22')])
line('shots16b_src.py', 't_primeras_filas', lambda l: re.sub(r'top=\[(lambda pen, t, D: pen\.line.*? else None), (T\(.*?\))\], over=\[razon\(2\)\]', r'top=[\2], over=[\1, razon(2)]', l))
line('shots16b_src.py', 't_mangas', lambda l: l.replace('top=[*MGA, ', 'top=[').replace('over=[razon(2)]', 'over=[*MGA, razon(2)]'))
sub('shots16c_src.py', [('w(110, "morirían", dt=-.6)', 'a0(110, .3)'), ('x, 850, 170, 90, "idle", route=[(x, 850), (x2, 1050)]', 'x, 800, 76, 90, "idle", route=[(x, 800), (x2, 1070)]')])
line('shots16d_src.py', 'f_lineas', lambda l: l.replace('top=[lineas(', 'over=[lineas(').replace('52, box=True), T(', '52, box=True)], top=[T('))
print('ok')
