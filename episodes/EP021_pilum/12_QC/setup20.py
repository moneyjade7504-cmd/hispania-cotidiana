import json
T=json.load(open('../02_VOICEOVER/timings.json',encoding='utf-8')); L={d['line']:d for d in T['lines']}
P=[("Los muertos de Filipo",1,20),("La espada que abandonaron",21,54),("Los mejores herreros",55,84),("Cannas",85,111),("La ciudad de las fraguas",112,159),("La espada de verdad",160,186),("Lo que Roma no pudo copiar",187,195),("Una espada que pide sitio",196,208),("Espadas hermanas",209,227),("El nombre",228,250)]
json.dump([dict(id=f"P{i}",title=t,lines=[a,b],start=round(L[a]['start'],2),end=round(L[b]['end'],2)) for i,(t,a,b) in enumerate(P)],open('../02_VOICEOVER/parts.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for i,(t,a,b) in enumerate(P): print(i,t,round(L[a]['start'],1),round(L[b]['end'],1))
s=[d['end']-d['start'] for d in T['lines']]; print('mean',sum(s)/len(s)); print(' '.join(f"{d['line']}:{d['end']-d['start']:.1f}" for d in T['lines']))
