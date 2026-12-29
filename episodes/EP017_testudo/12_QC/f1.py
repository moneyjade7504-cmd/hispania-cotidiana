import sys; sys.path.insert(0,'../12_QC')
from ed import ed,FW
g=open('gym17.py',encoding='utf-8').read()
g=g.replace('NEW = {"tortuga"','''def A_cielo(k, t, s, wp):      # looks up at the sky, a hand over the eyes
    e = ez(seg(t, k.get("at", .1) + s * .3, k.get("at", .1) + s * .3 + .5)); return dict(hp=-24 * e, hy=6 * math.sin(t * .8 + s * 7), R=L3((.05, -.19, .47), (.16, -.07, .95), e), fistR=False, rd=(.3, .9, .2), L=(.07, .19, .47), brow="fear", eyes="wide", mouth="o" if e > .5 else "line", lean=-6 * e, gaze=(0, .6)), []
NEW = {"cielo": A_cielo, "tortuga"''',1); open('gym17.py','w',encoding='utf-8',newline='').write(g)
w=open('world17.py',encoding='utf-8').read(); w=w.replace('8.8 + (i % 2) * 1.6, 22','8.8 + (i % 2) * .7, 22'); open('world17.py','w',encoding='utf-8',newline='').write(w)
d=open('dsl17.py',encoding='utf-8').read(); d=d.replace('cols=16, rows=9, g=58, mul','cols=16, rows=9, g=74, mul').replace('pen.ellipse(x, y, 36 * u, 14 * u, fill=c','u *= 1.35; pen.ellipse(x, y, 36 * u, 14 * u, fill=c'); open('dsl17.py','w',encoding='utf-8',newline='').write(d)
ed('shots17a_src.py',{"i_cielo":[('"rain"','"cielo"'),(', brow="fear", sh=None',', sh=None')],"i_no_nubes":[('"rain"','"cielo"'),('brow="fear", eyes="wide", mouth="o", ','')],
"i_flechas":[('170, 540, box=False','170, 840')],"i_mejores":[(' 76, "arco"',' 52, "arco"')],"i_inmoviles":FW,"i_arrodillan":FW,
"i_linea":[('420, 1500, 600, 1010','420, 1500, 660, 1040'),(', .75,',', .95,')],"i_sin_armadura":[('call(700, 640, 420, 420','call(700, 640, 380, 330'),('call(1240, 640, 1560, 420','call(1240, 640, 1540, 330')]+FW,
"i_testudo":[('Testudo(960, 900, 280','Testudo(960, 960, 270'),('170, 200, box','170, 150, box')],"i_tortuga":FW,"q_que_era":FW+[('960, 920, .92','960, 840, .80')],
"q_legionarios":FW,"q_solo_escudos":FW+[('dt=-.5)], 84','dt=-.7)], 84')] if 0 else FW,"q_no_entran":FW,"q_visto_fuera":FW,"q_segura":FW,"q_caminar":FW,"q_barranco":FW,"q_sesenta":FW+[('over=[counter(330, 230','over=[counter(330, 250')],"q_lucha":FW,"q_saltan":FW,"q_rampa":FW,"q_inclinada":FW,"q_ni_cara":FW})
s=open('shots17a_src.py',encoding='utf-8').read()
def r(a,b):
    global s; assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
r('_t = tes(SR, 960, 990, 1.0, cols=10, rows=6, psi=84, pitch=20, seed=17, adv=0)','_t = tes(SR, 960, 1000, .66, cols=11, rows=6, psi=84, pitch=18, seed=17)')
r('_t = Testudo(960, 985, 330, 12, 5, 88, pitch=9, persp=.04, seed=18, feet=True)','_t = Testudo(960, 985, 366, 7, 4, 88, pitch=9, persp=.04, seed=18)')
r('300, _y, 250, 20, "walk", route=[(330, _y), (1500, _y + 6)]','300, 600, 210, 20, "walk", route=[(420, 598), (1640, 604)]'); r('-60, _y, 250, 20, "walk", route=[(20, _y), (1190, _y + 6)]','-60, 600, 210, 20, "walk", route=[(60, 598), (1280, 604)]')
s=s.replace('_t = Testudo(960, 1010, 330, 10, 7,','_t = Testudo(960, 1000, 235, 10, 7,')
r('_t = tes(PS, 960, 900, .95, cols=7','_t = tes(PS, 960, 880, .95, cols=7'); r('[tes("arena", 960, 950, .98','[tes("arena", 1040, 930, .72')
open('shots17a_src.py','w',encoding='utf-8',newline='').write(s)
