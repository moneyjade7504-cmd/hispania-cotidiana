"""edit shots by name: ed(file, {name: [(old, new), ...]})"""
import re
def ed(p, M):
    s=open(p,encoding='utf-8').read().split('\n')
    for n,L in M.items():
        k=[i for i,l in enumerate(s) if f'name="{n}"' in l or l.startswith(n)]; assert len(k)>=1,(n,len(k)); i=k[0]
        for a,b in L: assert a in s[i],(n,a); s[i]=s[i].replace(a,b)
    open(p,'w',encoding='utf-8',newline='').write('\n'.join(s))
FW=[('cam=C("full"','cam=C("wide"')]
