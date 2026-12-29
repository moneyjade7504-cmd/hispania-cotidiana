import re,subprocess,sys,os
names=['p_su_tienda']
for p in ('shots14a_src.py','shots14b_src.py'):
    L=open(p,encoding='utf-8').read().split('\n')
    for i,l in enumerate(L):
        if re.search(r'"(aereo\w*|mini|cerco|solo14)@',l) and 'cam=C("wide", None)' in l: L[i]=l.replace('cam=C("wide", None)','cam=C("wide", "push")'); names.append(re.search(r'name="(\w+)"\)\s*$',l)[1])
    s='\n'.join(L).replace(', hz=584, end_act=None)',', hz=584)'); open(p,'w',encoding='utf-8',newline='').write(s)
subprocess.run([sys.executable,'build14.py'],check=True)
sys.argv=['x','list']; sys.path.insert(0,'.')
from ep14 import SC,BUILD,frame
for s in SC:
    if s['name'] in names: os.path.exists(f:=os.path.join(BUILD,s['id']+'.mp4')) and os.remove(f); frame(s,s['D']*.99)
print(len(names),names)
