s=open('shots17a_src.py',encoding='utf-8').read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
r(', under=[mass("par", 1, 1, SR, -600, -500, 560, 570)]',''); r(', rR=None',''); r(', under=[mass("cata", 1, 1, "carras", -900, -800, 560, 570)]',''); r(', under=[mass("civr", 1, 1, "arena", -900, -800, 640, 650)], over=[lambda pen, t, D: None]','')
r(', over=[lambda pen, t, D: None]',''); r('two(L1(18), 200, "scrib", ("dion", "tale", {}), ("dion", "tale", {}), name="x_tmp") if False else X(','X(')
r('[mass("l36", 14, 3, SR, 60, 1860, 600, 760, 60, "rstab", k=.85), fallen(7, 3, 200, 1700, 900)] if False else ','')
r('[T("solo se veían escudos", w(28, "solo", dt=-.1), size=62)] if False else ','')
r(', look=(q + 180 + (90 if q < 90 else 90)) / 2 if False else (118 if q < 90 else 62)',', look=118 if q < 90 else 62')
i=s.index('X(L1(49), -169'); s=s[:i]+'''X(L1(49), -169, "heraclea@day", grp("l169", [(330, 1000), (700, 1025), (1220, 1025), (1590, 1000)], "heraclea", [80, 86, 94, 100], "rguard", 0, k=1.0, wp="gladius"), under=wall("heraclea", [-15, -9, -3, 3, 9, 15], "mac", 90, "rspear", 0) + [mass("l169", 14, 2, "heraclea", 100, 1820, 800, 870, 270, "idle", k=.60)], cam=C("wide", "push"), tags=[("Heraclea", "Macedonia, junto al Olimpo", wt(49, "Heraclea") - .1)], gags=[snd(49, "asedio", "crowd:3", .4)], name="q_heraclea")
_t = Testudo(960, 850, 235, 9, 7, 266, sh=("s150",), slope=.42, pitch=24, persp=.08, seed=23)
def sube(te, who, l, f0, f1, t0, t1, **kw):
    """runs up the sloping roof toward the wall"""
    a, b = te.at(f0, l), te.at(f1, l * .9); return fig(who, a[0], a[1], a[2] * .98, 270, "idle", look=None, route=[(a[0], a[1]), (b[0], b[1])], hz=-9000, run=True, t0=t0, end_act="climb", **kw)
X(L1(50), -169, "heraclea@golden", [_t] + [sube(_t, K12("l169", 2 + i), l, 2.7, f1, w(50, "rampa", dt=-1.2 + i * .5), None, wp="gladius", seed=i * .3) for i, (l, f1) in enumerate(((-.9, .2), (.1, .1), (.95, .25)))], under=wall("heraclea", [-13, -8, 8, 13], "mac", 90, "rspear", 4), cam=C("full", "push"), top=[bt(["una rampa humana"], w(50, "rampa", dt=-.2), 84, 960), lab(960, 110, "Tito Livio, 44, 9", w(50, "murallas", dt=-.4), 40, box=True)], gags=[snd(50, "rampa", "crowd:3", .55), snd(50, "subieran", "march:2", .45)], name="q_rampa")
'''
open('shots17a_src.py','w',encoding='utf-8',newline='').write(s)
d=open('dsl17.py',encoding='utf-8').read(); d=d.replace('BB.update({}) if "BB" in globals() else None','_WL.update({"heraclea": 5.4, "cremona": 5.2, "cremona_r": 5.2, "aquilonia": 7.6, "barna801": 7.0})'); open('dsl17.py','w',encoding='utf-8',newline='').write(d)
b=open('build16.py',encoding='utf-8').read()
open('build17.py','w',encoding='utf-8').write('''# -*- coding: utf-8 -*-
"""assemble ep17.py = ep16 framework + dsl17 + shots17a/b/c/d"""
import os
def rd(p): return open(p, encoding='utf-8').read()
e = rd('ep16.py'); d = rd('dsl16.py'); i = e.index(d) + len(d); b = '\\n\\n'.join(rd(f'shots16{c}_src.py') for c in 'abcd') + '\\n'; j = e.index(b) + len(b)
out = e[:i] + '\\n\\n' + rd('dsl17.py') + '\\n\\n' + '\\n\\n'.join(rd(f'shots17{c}_src.py') for c in 'abcd' if os.path.exists(f'shots17{c}_src.py')) + '\\n' + e[j:]
for a, b in (('EP016 «¿Por qué toda Europa temía a los tercios?»', 'EP017 «La tortuga romana (testudo)»'), ('EP016_miedo_a_los_tercios_v01', 'EP017_la_tortuga_romana_v01'), ('python ep16.py', 'python ep17.py'), ('ep16_{part}', 'ep17_{part}'), ('audio16', 'audio17')): out = out.replace(a, b)
open('ep17.py', 'w', encoding='utf-8').write(out); print('built')
''')
for f in ('qc_16.py','one_16.py','qc_motion_16.py','preview_16.py'): open(f.replace('16','17'),'w',encoding='utf-8').write(open(f,encoding='utf-8').read().replace('ep16','ep17').replace('audio16','audio17').replace('EP016','EP017'))
O='../../EP016_miedo_a_los_tercios/12_QC/'
for f in ('run_full.sh','bad.py','prog.py','loop.py','sheets.py','sync.py'): open('../12_QC/'+f,'w',encoding='utf-8',newline='\n').write(open(O+f,encoding='utf-8').read().replace('EP016_miedo_a_los_tercios_v01','EP017_la_tortuga_romana_v01').replace('EP016_miedo_a_los_tercios','EP017_testudo').replace('ep16','ep17').replace('preview_16','preview_17').replace('EP016','EP017'))
a=open('audio16.py',encoding='utf-8').read().replace('EP016','EP017').replace('"P8": (90, "dorian", 0.7, 0.8, 0.7, 73.4)})','"P8": (90, "dorian", 0.7, 0.8, 0.7, 73.4)})')
a=a.replace(a[a.index('audio8.SCORE'):a.index('build =')],'''audio8.SCORE.update({"P0": (100, "phrygian", 0.9, 0.5, 0.9, 73.4), "P1": (88, "dorian", 0.6, 0.8, 0.6, 73.4), "P2": (80, "dorian", 0.5, 0.8, 0.6, 69.3), "P3": (92, "aeolian", 0.7, 0.6, 0.7, 65.4), "P4": (104, "phrygian", 0.9, 0.5, 0.9, 73.4),
                     "P5": (72, "phrygian", 0.6, 0.4, 1.0, 65.4), "P6": (108, "phrygian", 0.9, 0.6, 0.8, 69.3), "P7": (90, "dorian", 0.7, 0.9, 0.6, 82.4), "P8": (84, "dorian", 0.6, 0.8, 0.7, 73.4)})
''')
open('audio17.py','w',encoding='utf-8').write(a)
