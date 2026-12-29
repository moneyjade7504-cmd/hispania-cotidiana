import numpy as np
from multiprocessing import Pool
def j(i):
    from ep22 import SC, frame
    s=SC[i]; D=s["D"]; out=[]
    for t in (.75,1.3):
        if t<D-.1:
            a=np.asarray(frame(s,t).convert("L").resize((480,270)),float)[8:-8,8:-8]; out.append((t, float((np.abs(np.diff(a,axis=1))>14).mean()*1000)))
    return s["name"], round(D,1), out
if __name__=="__main__":
    from ep22 import SC
    import re; src=''.join(open(f'shots22{c}_src.py',encoding='utf-8').read() for c in 'abcd'); par=set(re.findall(r'"parch".*?name="(\w+)"',src))
    I=[i for i,s in enumerate(SC) if s["name"] in par]
    with Pool(7) as p: [print(r) for r in p.imap(j,I,chunksize=2) if any(v<1.2 for _,v in r[2])]
