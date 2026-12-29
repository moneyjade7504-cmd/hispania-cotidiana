"""contact sheets of finished segments, two moments each (.35 and .9)"""
import sys,os,subprocess; NEED=os.environ.get('NEED','').split(',') if os.environ.get('NEED') else []; out=sys.argv[1] if len(sys.argv)>1 else 'f'; sys.argv=['x','list']; sys.path.insert(0,'.')
from ep15 import SC,BUILD
import b01
from PIL import Image,ImageDraw
import io
from concurrent.futures import ThreadPoolExecutor
def get(s):
    p=os.path.join(BUILD,s['id']+'.mp4'); n=s['f1']-s['f0']
    if not (os.path.exists(p) and b01.seg_ok(p,n)): return None
    r=Image.new('RGB',(640,200),(0,0,0))
    for k,u in enumerate((.35,.93)):
        d=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',f'{min(n-2,int(n*u))/24:.3f}','-i',p,'-frames:v','1','-vf','scale=320:180','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout
        if d: r.paste(Image.open(io.BytesIO(d)),(k*320,0))
    ImageDraw.Draw(r).text((4,184),f"{s['id']} {s['name']}  {int(s['start']//60)}:{s['start']%60:04.1f}  {s['D']:.1f}s",fill=(255,235,90)); return r
with ThreadPoolExecutor(2) as ex: R=[x for x in ex.map(get,[q for q in SC if not NEED or q['id'] in NEED]) if x]
for i in range(0,len(R),27):
    sh=Image.new('RGB',(1920,1800)); [sh.paste(q,(j%3*640,j//3*200)) for j,q in enumerate(R[i:i+27])]; sh.save(f'qc/fin/{out}_{i//27:02d}.jpg',quality=88)
print(len(R))
