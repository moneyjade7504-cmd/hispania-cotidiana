import re
p='dsl11.py'; s=open(p,encoding='utf-8').read()
a='''def lab(x, y, s, at, size=44, col=PAPER):
    def f(pen, t, D):
        u = prog(t, lo(at), lo(at) + 0.3)
'''
b='''def lab(x, y, s, at, size=44, col=PAPER, box=False):
    """label; box=True puts it on a small card, for places where pikes or racks pass behind the word"""
    def f(pen, t, D):
        u = prog(t, lo(at), lo(at) + 0.3)
        if box and u > 0:
            w_ = F("BOOKOSB.TTF", size).getlength(s) / 4 + size * 0.55; h_ = size * 0.72; k = int(255 * clamp(u * 2))
            pen.poly([(x - w_, y - h_), (x + w_, y - h_), (x + w_, y + h_), (x - w_, y + h_)], fill=(244, 234, 208, k), outline=INKC + (k,), w=3)
'''
assert s.count(a)==1; open(p,'w',encoding='utf-8',newline='').write(s.replace(a,b))
p='shots11_src.py'; L=open(p,encoding='utf-8').read().split('\n')
def sub(name, pairs):
    i=[k for k,l in enumerate(L) if f'name="{name}"' in l]; assert len(i)==1,name
    for a,b in pairs: assert L[i[0]].count(a)==1,(name,a); L[i[0]]=L[i[0]].replace(a,b)
bx=lambda *q:[(x,x[:-1]+', box=True)') for x in q]
sub("o_copian", bx('a0(31, 0.2), 48)','w(31, "ejércitos"), 48)','w(31, "Europa"), 48)'))
sub("sem_mapa", [('960, 150, 70','470, 800, 70')])
sub("gc_mitad", bx('w(37, "picas"), 56)','w(37, "espada"), 42)','w(37, "armas de fuego"), 42)'))
sub("cer_detras", bx('w(40, "arcabuceros"), 34)','w(40, "piqueros"), 34)'))
sub("b_detras", bx('w(50, "apoyo"), 34)'))
sub("p_sin", bx('w(82, "coselete", dt=-0.4), 60)'))
sub("p_arma", bx('w(83, "cinco"), 70)'))
sub("m_guardia", [('1010, 400, "contra','1230, 400, "contra')])
sub("z_sistema", bx('w(132, "hierro"), 54)','w(132, "pólvora"), 54)','w(132, "entrenamiento"), 50)','w(132, "hombres"), 54)'))
open(p,'w',encoding='utf-8',newline='').write('\n'.join(L))
