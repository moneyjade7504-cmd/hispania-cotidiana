import os
def patch(p, subs):
    s=open(p,encoding='utf-8').read()
    for a,b in subs: assert s.count(a)==1,(p,a[:90],s.count(a)); s=s.replace(a,b)
    t=p+'.tmp'; open(t,'w',encoding='utf-8',newline='').write(s); os.replace(t,p)
patch('fig3.py',[('full = hat[0] is None or hat[0] == "knot"','full = hat[0] is None or hat[0] in ("knot", "diadem")'),
 ('s_ = L([ring(.66, .50, .44, -.01, .02), ring(.79, .52, .46, -.01, .02)], (126, 44, 96)','rig.begin(dep + .03); s_ = L([ring(.64, .58, .51, -.02, .02), ring(.77, .58, .51, -.02, .02)], (126, 44, 96)')])
patch('dsl15.py',[('    elif kind == "corona": _crown(pen, x, y, s * .8)','    elif kind == "corona":   # Roman mural crown: a gold band with battlements\n        G_ = (222, 176, 62); top = []\n        for i in range(7): a = -.86 + i * .262; top += [(a, -.06), (a, -.42), (a + .15, -.42), (a + .15, -.06)]\n        pen.poly(P((-.86, .42), *top, (.86, -.06), (.80, .42), (-.80, .42)), fill=G_, outline=OUT, w=6); pen.line(P((-.84, .06), (.84, .06)), (150, 108, 34), 5); pen.line(P((-.81, .30), (.81, .30)), (150, 108, 34), 5); [pen.poly(P((a - .07, .28), (a - .07, .16), (a, .10), (a + .07, .16), (a + .07, .28)), fill=(150, 108, 34), outline=None, w=0) for a in (-.5, 0, .5)]')])
patch('shots15b_src.py',[('call(830, 800, 600, 480,','call(868, 800, 600, 480,')])
s=open('shots15c_src.py',encoding='utf-8').read(); L=s.split('\n')
for i,l in enumerate(L):
    if 'name="z_campamentos"' in l: assert 'cam=C("wide", "push")' in l and 'lab(1420, 200, "cientos' in l; L[i]=l.replace('cam=C("wide", "push")','cam=C("wide", None)').replace('lab(1420, 200, "cientos','lab(960, 950, "cientos')
open('shots15c_src.py','w',encoding='utf-8',newline='').write('\n'.join(L))
patch('shots15c_src.py',[('w(176, "diezma", dt=-.2), 110, 250, False)','w(176, "diezma", dt=-.2), 110, 130, False)')])
