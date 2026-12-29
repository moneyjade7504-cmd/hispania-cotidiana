import sys; sys.path.insert(0,'../12_QC')
from ed import ed
g=open('gym17.py',encoding='utf-8').read()
a='R3.scutum(rig, c0, n_, up_, tint(nm[idx % len(nm)], k_))'; assert g.count(a)==1
g=g.replace(a,'R3.scutum(rig, c0, n_, up_, tint(nm[idx % len(nm)], k_), max(1.0, .56 / R3.SHIELDS[nm[idx % len(nm)]]["h"]) if R3.SHIELDS[nm[idx % len(nm)]]["h"] < .56 else 1.0)')
open('gym17.py','w',encoding='utf-8',newline='').write(g)
d=open('dsl17.py',encoding='utf-8').read()
d=d.replace('kk.setdefault("look", "cam"); out.append(Clip(','kk.setdefault("look", "cam"); out.append(Clip(').replace('def wall(bg, xs, kind, psi=90, act="idle", start=0, big=1.0, **kw):\n    """defenders','def wall(bg, xs, kind, psi=90, act="idle", start=0, big=1.55, **kw):\n    """defenders')
for a,b in (('((500, "CERRADOS"','((530, "CERRADOS"'),('(1420, "ABIERTOS"','(1390, "ABIERTOS"'),('(x - 420, 190), (x + 420, 190), (x + 420, 940), (x - 420, 940)','(x - 390, 190), (x + 390, 190), (x + 390, 940), (x - 390, 940)'),('v = (t * 1.3 + i * .137) % 1; xx, yy = x - 360 + (i * 97 % 720)','v = (t * 1.3 + i * .377) % 1; xx, yy = x - 340 + (i * 251 % 680)')): assert a in d,a; d=d.replace(a,b)
open('dsl17.py','w',encoding='utf-8',newline='').write(d)
ed('shots17c_src.py',{"c_surena":[('k=1.1','k=.80'),('k=.95) for','k=.78) for')],"c_sin_agotar":[('k=1.02','k=.80')],"c_catafractos":[('k=1.25','k=.88'),('100, 140)','100, 960)')],"c_cata_armadura":[('960, 1100','960, 1040'),('k=1.65','k=1.0'),('lab(430, 330','lab(440, 250'),('lab(1500, 520','lab(1430, 480'),('lab(420, 860','lab(440, 800')],"c_publio":[('1.12), 76','.80), 76')],
"c_combinar":[('lab(560, 120','lab(480, 1000'),('lab(960, 120','lab(860, 1000'),('lab(1420, 120','lab(1320, 1000')],"c_camellos":[('lab(960, 120','lab(960, 1000')],"s_69":[('560, 920','470, 930'),('1360, 920','1450, 930')]})
ed('shots17d_src.py',{"d_kiev":[('290, 1010','390, 1010'),('1660, 1010','1540, 1010')],"f_escudo":[('y=900, dz=110','y=950, dz=84')]})
ed('shots17b_src.py',{"m_piensan":[('k=1.05, brow','k=.78, brow'),('k=1.05)]','k=.78)]')],"m_27_dias":[('counter(400, 760','counter(470, 720'),('counter(400, 930','counter(470, 900'),('130, "", " días"','105, "", " días"'),('130, "", " batallas"','105, "", " batallas"')]})
