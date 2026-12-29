p='shots11_src.py'; s=open(p,encoding='utf-8').read()
for a,b in [('(["1536"], wt(68, "1536"), 960, 150, 70)','(["1536"], wt(68, "1536"), 470, 800, 70)'),
            ('lab(480, 250, "piquero", w(69, "piqueros"), 48)','lab(215, 250, "piquero", w(69, "piqueros"), 48)')]:
    assert s.count(a)==1,a; s=s.replace(a,b)
open(p,'w',encoding='utf-8',newline='').write(s)
