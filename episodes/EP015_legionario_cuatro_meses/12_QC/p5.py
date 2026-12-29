import os
def patch(p, subs):
    s=open(p,encoding='utf-8').read()
    for a,b in subs: assert s.count(a)==1,(p,a[:90],s.count(a)); s=s.replace(a,b)
    t=p+'.tmp'; open(t,'w',encoding='utf-8',newline='').write(s); os.replace(t,p)
patch('fig3.py',[('    elif k == "crown": s_ =','    elif k == "diadem":   # late Roman emperor: purple band with pearls and a jewel in front\n        s_ = L([ring(.66, .50, .44, -.01, .02), ring(.79, .52, .46, -.01, .02)], (126, 44, 96), k=2, caps=(False, False)); [s_.patch(a - 4, a + 4, .24, .76, (246, 240, 224), out=1.03, n=1) for a in range(-175, 180, 22) if abs(a) > 12]; s_.patch(-10, 10, .0, 1.0, GOLD, out=1.05, n=2)\n    elif k == "crown": s_ =')])
patch('cast15.py',[('style="bob", hat=("crown",), torso="tunic", c1=(226, 206, 160)','style="bob", hat=("diadem",), torso="tunic", c1=(226, 206, 160)')])
patch('world15.py',[('seed=95, deco="none", dais=False), f_barraca)}','seed=95, deco="none", dais=False), f_barraca),\n       "aula": room("aula", hall("aula", (222, 204, 176), ((214, 196, 168), (150, 92, 84)), w=11, h=7, d=20, ceil=(130, 92, 62), seed=96, deco="tapestry", c1=(112, 44, 92), c2=GOLD), lambda S, pen: None)}')])
patch('shots15a_src.py',[
 ('X(L1(34), VE, "palacio"','X(L1(34), VE, "aula"'),
 ('[fc("marco", 960, 985, 640, 88, "wave", mouth="smile")], top=[lab(960, 1030,','[fc("marco", 960, 900, 590, 88, "wave", mouth="smile")], top=[lab(960, 985,')])
patch('shots15b_src.py',[
 ('104, "cheer")], cam=C("full", "push"), name="j_aceptado"','104, "cheer")], cam=C("full", "push"), name="j_aceptado"'),
 ('62, "point", say=True, el=.86, look=50, mouth="talk")','62, "talk", look=50)'),
 ('X(cut(77, "nos dice"), NOW, "parch", top=[bt(["recuérdalo"], w(77, "recordar", dt=-.2), 96, 520)], key="paper", cam=C("wide", "push"), gags=','hostx(cut(77, "nos dice"), "talk", .80, 84, top=[lab(960, 130, "¡recuérdalo!", w(77, "recordar", dt=-.2), 72, RED_, box=True)], gags='),
 ('86, "point", el=.92, say=True)], cam=C("full", "push"), top=[lab(960, 130, "la cifra','86, "talk")], cam=C("full", "push"), top=[lab(960, 130, "la cifra'),
 ('X(L1(88), M2, "parch", top=[milla(','X(L1(88), M2, "parch", [fc(w_, x, 1000, 400, p_, "idle") for w_, x, p_ in (("marco_g", 700, 80), (K12("recg", 1), 960, 90), (K12("recg", 2), 1220, 100))], top=[lab(960, 170, "la marcha de los reclutas", a0(88, .2), 56, box=True), milla('),
 ('paso militar", w(88, "veinte", dt=-.5))], y=430)','paso militar", w(88, "militar", dt=-.2))], y=400)'),
 ('call(830, 800, 470, 480,','call(830, 800, 600, 480,')])
patch('shots15c_src.py',[
 ('"point", .80, el=.9, say=True, brow="focused", name="e_leccion"','"talk", .80, name="e_leccion"'),
 ('X(L1(176), PO, "parch", top=[bt(["LA DIEZMA"], w(176, "diezma", dt=-.2), 120, 520, False)]','X(L1(176), PO, "parch", [fc(K12("has", i), x, 900, 440, p_, "mourn", sh=None, wp=None) for i, (x, p_) in enumerate(((380, 72), (670, 80), (960, 90), (1250, 100), (1540, 108)))], top=[bt(["LA DIEZMA"], w(176, "diezma", dt=-.2), 110, 250, False)]'),
 ('620, 930, 600, 80, "idle", wp="hasta"','620, 930, 540, 80, "idle", wp="hasta"'),
 ('960, 930, 620, 86, "muestra", item="copa"','960, 930, 530, 86, "muestra", item="copa"'),
 ('top=[lab(960, 970, "cientos de campamentos"','top=[lab(1420, 200, "cientos de campamentos"'),
 ('"idle", t_in=w(224, "marcha", dt=-.2), **PK)','"idle", **PK)'),('sh="mimbre", t_in=w(224, "poste", dt=-.2))','sh="mimbre")'),('98, "dig", t_in=w(224, "pala", dt=-.2))','98, "dig")')])
print('ok')
