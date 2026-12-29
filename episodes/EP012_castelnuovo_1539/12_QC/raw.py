import json,re,sys
t=None
for l in open('C:/Users/PC/.claude/projects/D--claude/29951eec-c95d-43bb-93a3-1e869bb5cb61.jsonl',encoding='utf-8'):
    if 'Jueves 7 de agosto' in l and 'pasted_content' in l:
        d=json.loads(l); c=d.get('message',{}).get('content','')
        s=c if isinstance(c,str) else ' '.join(x.get('text','') for x in c if isinstance(x,dict))
        m=re.search(r'<pasted_content[^>]*>\s*(.*?)</pasted_content',s,re.S)
        if m and len(m.group(1))>5000: t=m.group(1).strip()
open('01_SCRIPT/script_raw.txt','w',encoding='utf-8').write(t)
n=lambda s:re.sub(r'\s+',' ',s).strip()
a,b=n(t),n(open('01_SCRIPT/script.txt',encoding='utf-8').read()); print(a==b,len(a),len(b))
if a!=b:
    i=next(i for i,(x,y) in enumerate(zip(a,b)) if x!=y); print(a[i-40:i+60],'||',b[i-40:i+60])
