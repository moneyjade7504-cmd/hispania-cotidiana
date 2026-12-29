"""verify timings.json against the real pauses of the voice (no drift: exact sample positions)."""
import json, subprocess, sys, os
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
EP=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR=16000
raw=subprocess.run(['ffmpeg','-v','error','-i',os.path.join(EP,'02_VOICEOVER','voice.mp3'),'-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout
x=np.frombuffer(raw,np.int16).astype(float)/32768; hop=SR//100
n=len(x)//hop; e=np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1)); db=20*np.log10(np.convolve(e,np.ones(3)/3,'same')+1e-6)
sil=db<np.percentile(db,90)-28
P=[];i=0
while i<n:
    if sil[i]:
        j=i
        while j<n and sil[j]: j+=1
        if j-i>=12: P.append((i/100,j/100))
        i=j
    else: i+=1
T=json.load(open(os.path.join(EP,'02_VOICEOVER','timings.json'),encoding='utf-8'))['lines']
med=np.median([len(a['text'])/(a['voEnd']-a['voStart']) for a in T]); weak=[]
for a,b in zip(T,T[1:]):
    g=max([q-p for p,q in P if p-0.06<=a['end']<=q+0.06],default=0)
    if g<0.25: weak.append((a['line'],round(a['end'],2),round(g,2),a['text'][-45:]))
print('duration',round(len(x)/SR,2),'pauses',len(P),'lines',len(T),'cuts not on a pause:',len(weak)); [print(' ',w) for w in weak]
for a in T:
    r=len(a['text'])/(a['voEnd']-a['voStart'])
    if r<med*0.75 or r>med*1.3: print('  rate',a['line'],round(r/med,2),a['text'][:60])
unused=[(p,q) for p,q in P if q-p>=0.45 and not any(p-0.06<=a['end']<=q+0.06 for a in T)]
print('long pauses inside a line:',len(unused))
for p,q in unused:
    a=next((a for a in T if a['start']<=p<a['end']),None)
    if a: 
        f=(p-a['voStart'])/max(.01,a['voEnd']-a['voStart']); k=int(f*len(a['text'])); print('  ',round(p,2),round(q-p,2),'line',a['line'],'...',a['text'][max(0,k-18):k],'|',a['text'][k:k+18])
