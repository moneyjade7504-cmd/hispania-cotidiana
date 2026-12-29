import json,re,glob,os
t=None
fs=sorted(glob.glob('C:/Users/PC/.claude/projects/D--claude/*.jsonl'),key=os.path.getmtime)[-3:]
for f in fs:
  for l in open(f,encoding='utf-8'):
    if 'Tienes una lanza romana clavada en el escudo' in l and 'voice19k68' in l:
        d=json.loads(l); c=d.get('message',{}).get('content','') or d.get('content','')
        s=c if isinstance(c,str) else ' '.join(x.get('text','') for x in c if isinstance(x,dict))
        m=re.search(r'<pasted_content[^>]*>\s*(.*?)</pasted_content',s,re.S)
        if m and len(m.group(1))>5000 and t is None: t=m.group(1).split("làm cho tôi video")[0].strip()
open('01_SCRIPT/script_raw.txt','w',encoding='utf-8').write(t)
L=[]
for p in t.split('\n'):
    for q in re.split(r'(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑ¿¡"«])',p.strip()):
        if q.strip(): L.append(q.strip())
open('01_SCRIPT/script.txt','w',encoding='utf-8').write('\n'.join(L)+'\n')
n=lambda s:re.sub(r'\s+',' ',s).strip(); print(n(t)==n(' '.join(L)),len(L))
