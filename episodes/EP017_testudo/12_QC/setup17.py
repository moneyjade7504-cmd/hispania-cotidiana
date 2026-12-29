import json
T=json.load(open('../02_VOICEOVER/timings.json',encoding='utf-8')); L={d['line']:d for d in T['lines']}
P=[("La lluvia de flechas",1,21),("Qué era",22,50),("El escudo",51,81),("¿Rebotaban?",82,107),("Marco Antonio, 36 a. C.",108,138),("Carras, 53 a. C.",139,164),("Los asedios",165,187),("Después de Roma",188,200),("La respuesta",201,212)]
json.dump([dict(id=f"P{i}",title=t,lines=[a,b],start=round(L[a]['start'],2),end=round(L[b]['end'],2)) for i,(t,a,b) in enumerate(P)],open('../02_VOICEOVER/parts.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
s=open('stage.py',encoding='utf-8').read()
if 'world17' not in s: a='_w16.register(BG, plate, over_sky)'; i=s.index(a); j=s.index('\n',i)+1; s=s[:j]+'import world17 as _w17\n_w17.register(BG, plate, over_sky)   # v17: EP017\n'+s[j:]; open('stage.py','w',encoding='utf-8',newline='').write(s)
open('qc_world17.py','w',encoding='utf-8').write(open('qc_world16.py',encoding='utf-8').read().replace('world16','world17').replace('estudio16','estudio17'))
s=open('roma3.py',encoding='utf-8').read(); a='        b0 = P(0, 0, .02)[0]; R = '
if 'liso' not in s: assert s.count(a)==1; s=s.replace(a,'        if q.get("liso"): return\n'+a); open('roma3.py','w',encoding='utf-8',newline='').write(s)
s=open('act3.py',encoding='utf-8').read()
if 'import gym17' not in s: print('act3 imports gym16 at:', [i for i,l in enumerate(s.split('\n')) if 'gym16' in l or 'import gym15' in l])
