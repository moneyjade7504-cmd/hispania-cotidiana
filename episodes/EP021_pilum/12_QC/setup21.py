import json
T=json.load(open('../02_VOICEOVER/timings.json',encoding='utf-8')); L={d['line']:d for d in T['lines']}
P=[("La trampa",1,23),("Bibracte",24,54),("El pilum",55,86),("Por qué no sale",87,108),("Cinco segundos",109,149),("Sagunto",150,169),("Todo de hierro",170,197),("Pulón y Voreno",198,222),("¿Se doblaba?",223,261),("Los segundos robados",262,293)]
json.dump([dict(id=f"P{i}",title=t,lines=[a,b],start=round(L[a]['start'],2),end=round(L[b]['end'],2)) for i,(t,a,b) in enumerate(P)],open('../02_VOICEOVER/parts.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for i,(t,a,b) in enumerate(P): print(i,t,round(L[a]['start'],1),round(L[b]['end'],1))
s=[d['end']-d['start'] for d in T['lines']]; print('mean',sum(s)/len(s)); print(' '.join(f"{d['line']}:{d['end']-d['start']:.1f}" for d in T['lines']))
