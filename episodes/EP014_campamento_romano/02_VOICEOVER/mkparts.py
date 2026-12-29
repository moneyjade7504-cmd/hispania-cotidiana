import json
T={d['line']:d for d in json.load(open('timings.json',encoding='utf-8'))['lines']}
P=[("P0","La noche de los nervios",1,13),("P1","¿Por qué de noche?",14,29),("P2","Una ciudad de repente",30,42),("P3","Cada uno en su sitio",43,58),("P4","La guardia",59,78),("P5","El fustuario",79,92),("P6","Cecina y Arminio",93,124),("P7","Cicerón y César",125,156),("P8","Sabino, Cota y cierre",157,177)]
json.dump([dict(id=i,title=t,lines=[a,b],start=T[a]['start'],end=T[b]['end']) for i,t,a,b in P],open('parts.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
