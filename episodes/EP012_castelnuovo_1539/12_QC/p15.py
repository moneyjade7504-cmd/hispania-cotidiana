p='shots12_src.py'; s=open(p,encoding='utf-8').read()
def sub(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
sub('lab(960, 900, "a cada soldado", w(64, "ducados"), 52)','lab(960, 900, "a cada soldado", Ab(0), 52)')
sub('[lab(960, 960, "1 punto = 10 prisioneros", w(102, "prisioneros"), 42)], name="p_cifras")','[bt(["¿cuántos sobrevivieron?"], Ab(0), 60, 120, False), lab(960, 960, "1 punto = 10 prisioneros", Ab(0), 42)], name="p_cifras")')
open(p,'w',encoding='utf-8',newline='').write(s)
