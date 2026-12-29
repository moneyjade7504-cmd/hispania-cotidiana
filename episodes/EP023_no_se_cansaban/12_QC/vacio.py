import sys,subprocess,numpy as np; sys.argv=['x','list']; sys.path.insert(0,'.')
from ep23 import SC,FPS
W,H=192,108
from concurrent.futures import ThreadPoolExecutor
def f(s):
    r=subprocess.run(['ffmpeg','-v','error','-threads','1','-i',f"build/{s['id']}.mp4",'-vf',f'fps=8,scale={W}:{H},format=gray','-f','rawvideo','-'],capture_output=True).stdout
    a=np.frombuffer(r,np.uint8).reshape(-1,H,W).astype(float)
    # nearly no edges in the centre = empty
    e=[(np.abs(np.diff(x[6:-6,8:-8],axis=1))>14).mean() for x in a]
    b=[i/8 for i,v in enumerate(e) if v<.0015]
    return s,len(b)/8,b[:1],s['D']
with ThreadPoolExecutor(6) as p:
    for s,n,b,D in p.map(f,SC):
        if n>=.8: print(s['id'],s['name'],'empty',n,'s of',round(D,2),'from',b)
