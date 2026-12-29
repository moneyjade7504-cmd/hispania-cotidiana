import json
T=json.load(open('../02_VOICEOVER/timings.json',encoding='utf-8')); L={d['line']:d for d in T['lines']}
P=[("El palo",1,29),("El poste",30,53),("Correr, saltar, nadar",54,85),("Cartago Nova",86,131),("Las mulas de Mario",132,155),("La ración",156,177),("Gergovia",178,226),("Lambaesis",227,256),("La mano",257,289),("Hasta una mula",290,309)]
json.dump([dict(id=f"P{i}",title=t,lines=[a,b],start=round(L[a]['start'],2),end=round(L[b]['end'],2)) for i,(t,a,b) in enumerate(P)],open('../02_VOICEOVER/parts.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for i,(t,a,b) in enumerate(P): print(i,t,round(L[a]['start'],1),round(L[b]['end'],1))
s=[d['end']-d['start'] for d in T['lines']]; print('mean',sum(s)/len(s)); print(' '.join(f"{d['line']}:{d['end']-d['start']:.1f}" for d in T['lines']))
