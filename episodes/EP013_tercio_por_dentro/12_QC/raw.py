import json,re
t=None
for l in open('C:/Users/PC/.claude/projects/D--claude/29951eec-c95d-43bb-93a3-1e869bb5cb61.jsonl',encoding='utf-8'):
    if 'Amanecer del 24 de abril de 1547' in l and 'pasted_content' in l:
        d=json.loads(l); c=d.get('message',{}).get('content','')
        s=c if isinstance(c,str) else ' '.join(x.get('text','') for x in c if isinstance(x,dict))
        m=re.search(r'<pasted_content[^>]*>\s*(.*?)</pasted_content',s,re.S)
        if m and len(m.group(1))>5000: t=m.group(1).strip()
open('01_SCRIPT/script_raw.txt','w',encoding='utf-8').write(t)
L=[]
for p in t.split('\n'):
    for q in re.split(r'(?<=[.!?…])\s+(?=[A-ZÁÉÍÓÚÑ¿¡"«])',p.strip()):
        if q.strip(): L.append(q.strip())
open('01_SCRIPT/script.txt','w',encoding='utf-8').write('\n'.join(L)+'\n')
n=lambda s:re.sub(r'\s+',' ',s).strip(); print(n(t)==n(' '.join(L)),len(L))
