"""contact sheets of finished segments, two moments each; argv: prefix; env SKIP = file with ids already seen; writes every sheet at once"""
import sys,os,time; out=sys.argv[1]; sys.argv=['x','list']; sys.path.insert(0,'.')
import json,re,cv2,numpy as np
cv2.setNumThreads(1); B='build'; SK=set(open('../12_QC/seen.txt').read().split()) if os.path.exists('../12_QC/seen.txt') and os.environ.get('NEW') else set(); need=os.environ.get('NEED','').split()
nm=json.load(open('../12_QC/shots.json')); L=[f[:-4] for f in sorted(os.listdir(B)) if re.match(r'S\d+\.mp4$',f) and time.time()-os.path.getmtime(os.path.join(B,f))>20 and f[:-4] not in SK and (not need or f[:-4] in need)]
T=[]; ok=[]; t0=time.time()
for i in L:
    c=cv2.VideoCapture(os.path.join(B,i+'.mp4')); n=int(c.get(7))
    if n<2: continue
    r=np.zeros((200,640,3),np.uint8)
    for k,u in enumerate((.35,.93)):
        c.set(1,min(n-2,int(n*u))); g,f=c.read()
        if g: r[:180,k*320:(k+1)*320]=cv2.resize(f,(320,180),interpolation=cv2.INTER_AREA)
    s=nm[i]; cv2.putText(r,f"{i} {s[0]} {int(s[1]//60)}:{s[1]%60:04.1f} {s[2]:.1f}s",(4,195),0,.42,(90,235,255),1); T.append(r); ok.append(i)
    if len(T)%27==0 or i==L[-1]: q=T[(len(T)-1)//27*27:]; sh=np.zeros((1800,1920,3),np.uint8); [sh.__setitem__((slice(j//3*200,j//3*200+200),slice(j%3*640,j%3*640+640)),x) for j,x in enumerate(q)]; cv2.imwrite(f'qc/fin/{out}_{(len(T)-1)//27:02d}.jpg',sh[:((len(q)+2)//3)*200],[1,88])
    if time.time()-t0>100: print('time, stopped at',i); q=T[(len(T)-1)//27*27:]; sh=np.zeros((1800,1920,3),np.uint8); [sh.__setitem__((slice(j//3*200,j//3*200+200),slice(j%3*640,j%3*640+640)),x) for j,x in enumerate(q)]; cv2.imwrite(f'qc/fin/{out}_{(len(T)-1)//27:02d}.jpg',sh,[1,88]); break
open('../12_QC/seen.txt','a').write(' '.join(ok)+' '); print(len(ok))
