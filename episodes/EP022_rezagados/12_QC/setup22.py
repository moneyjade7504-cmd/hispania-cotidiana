import json
T=json.load(open('../02_VOICEOVER/timings.json',encoding='utf-8')); L={d['line']:d for d in T['lines']}
P=[("Has perdido la fila",1,24),("La marcha",25,50),("Tres toques",51,77),("El castigo",78,108),("Las excusas",109,132),("Numancia",133,163),("Palantia",164,192),("La puerta",193,215),("Carras",216,246),("El pan y los heridos",247,279)]
json.dump([dict(id=f"P{i}",title=t,lines=[a,b],start=round(L[a]['start'],2),end=round(L[b]['end'],2)) for i,(t,a,b) in enumerate(P)],open('../02_VOICEOVER/parts.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for i,(t,a,b) in enumerate(P): print(i,t,round(L[a]['start'],1),round(L[b]['end'],1))
s=[d['end']-d['start'] for d in T['lines']]; print('mean',sum(s)/len(s)); print(' '.join(f"{d['line']}:{d['end']-d['start']:.1f}" for d in T['lines']))
