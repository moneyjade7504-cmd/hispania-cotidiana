import re
def sub(p,L):
    s=open(p,encoding='utf-8').read()
    for a,b in L: assert s.count(a)==1,(p,a[:80],s.count(a)); s=s.replace(a,b)
    open(p,'w',encoding='utf-8',newline='').write(s)
sub('shots16a_src.py',[(''', cam=C("wide", None), name="p_tres_mil_cita") if globals().setdefault("SQ3", [squadron(400 + i * 560, 420, 9, 7, 46, 38, shot=False) for i in range(3)]) else None''',''', cam=C("wide", None), name="p_tres_mil_cita")'''),('X(L1(37), JE, "campo_alto"','SQ3 = [squadron(400 + i * 560, 420, 9, 7, 46, 38, shot=False) for i in range(3)]\nX(L1(37), JE, "campo_alto"')])
s=open('shots16c_src.py',encoding='utf-8').read()
i=s.index('top=[lambda pen, t, D: [(lab(960, 240 + i * 180'); j=s.index('[0:0] + [lab(980',i); s=s[:i]+'top='+s[j+7:]
s=s.replace('fig(K12("cabo", 0) if False else "cabo"','fig("cabo"').replace('"amberes@ember" if False else "amberes@night"','"amberes@night"').replace('((620, 820), (860, 910), (1100, 1010), (1340, 1100)) and ','')
open('shots16c_src.py','w',encoding='utf-8',newline='').write(s)
s=open('shots16d_src.py',encoding='utf-8').read()
for a in ('"maestre00" if False else ','"tambor" if False else ','"maestre" if False else ','K12("her", 6) if False else '): s=s.replace(a,'')
open('shots16d_src.py','w',encoding='utf-8',newline='').write(s)
d=open('dsl16.py',encoding='utf-8').read()
if 'def tick16' not in d:
    d=d.replace('sub_card = globals()','''def tick16(x, y, at):
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .3))
        if u > 0: P = [(x, y), (x + 34, y + 36), (x + 104, y - 48)]; n = [P[0], (lerp(P[0][0], P[1][0], min(1, u * 2)), lerp(P[0][1], P[1][1], min(1, u * 2)))] + ([(lerp(P[1][0], P[2][0], u * 2 - 1), lerp(P[1][1], P[2][1], u * 2 - 1))] if u > .5 else []); pen.line(n, OUT, 28); pen.line(n, (84, 142, 78), 17)
    return f
def poster16(x, y, a, b, at, k=0):
    """a picture of the other video of the channel: pikes on a red sky"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .4))
        if u < .05: return
        w_, h_ = 430 * u, 250 * u; pen.poly([(x - w_ + 12, y - h_ + 14), (x + w_ + 12, y - h_ + 14), (x + w_ + 12, y + h_ + 14), (x - w_ + 12, y + h_ + 14)], fill=(90, 66, 46, 120), outline=None, w=0); pen.poly([(x - w_, y - h_), (x + w_, y - h_), (x + w_, y + h_), (x - w_, y + h_)], fill=(190, 92, 66), outline=OUT, w=8); pen.poly([(x - w_ + 4, y + h_ * .25), (x + w_ - 4, y + h_ * .20), (x + w_ - 4, y + h_ - 4), (x - w_ + 4, y + h_ - 4)], fill=(96, 70, 56), outline=None, w=0)
        for i in range(34): xx = x + (i / 33 - .5) * w_ * 1.7; pen.line([(xx, y + h_ * .7), (xx + 6, y - h_ * (.35 + .12 * (i % 4)))], (52, 36, 30), 7); pen.ellipse(xx, y + h_ * .32, 17 * u, 19 * u, fill=(70, 50, 44), outline=None, w=0)
        pen.text((x, y - h_ * .66), a, F("BOOKOSB.TTF", max(8, 84 * u)), fill=(252, 240, 214), stroke=5, stroke_fill=(70, 30, 26)); pen.text((x, y + h_ * .80), b, F("BOOKOSB.TTF", max(8, 60 * u)), fill=(252, 240, 214))
    return f
sub_card = globals()''')
    open('dsl16.py','w',encoding='utf-8',newline='').write(d)
