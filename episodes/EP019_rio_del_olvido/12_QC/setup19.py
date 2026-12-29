import json
T=json.load(open('../02_VOICEOVER/timings.json',encoding='utf-8')); L={d['line']:d for d in T['lines']}
P=[("El ejército que no quiso cruzar",1,17),("Un cónsul en la cárcel",18,40),("Una guerra sin frente",41,74),("Hacia el borde del mundo",75,107),("¿Por qué «Olvido»?",108,163),("El estandarte",164,192),("La leyenda",193,220),("Al otro lado",221,254),("Galaico",255,268),("La Fiesta del Olvido",269,281)]
json.dump([dict(id=f"P{i}",title=t,lines=[a,b],start=round(L[a]['start'],2),end=round(L[b]['end'],2)) for i,(t,a,b) in enumerate(P)],open('../02_VOICEOVER/parts.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for i,(t,a,b) in enumerate(P): print(i,t,round(L[a]['start'],1),round(L[b]['end'],1))
s=[d['end']-d['start'] for d in T['lines']]; print('mean',sum(s)/len(s)); print(' '.join(f"{d['line']}:{d['end']-d['start']:.1f}" for d in T['lines']))
