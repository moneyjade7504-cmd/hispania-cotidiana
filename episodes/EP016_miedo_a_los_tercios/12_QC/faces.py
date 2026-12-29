import sys,time; out=sys.argv[1]; sys.path.insert(0,'.')
from PIL import Image
import cast15, act3
from cast13 import K12
from act3 import Fig
from ink import Pen, W, H
im=Image.new('RGB',(W,H),(206,190,150)); p=Pen(); t0=time.time()
row=[('capitan',300,'idle',{}),(K12('ar',3),660,'idle',{}),(K12('vil',1),1010,'idle',{}),('host',1330,'talk',{}),(K12('mq',2),1660,'idle',{})]
for w,x,a,k in row: f=Fig(w,x,1010,820,84,a,look='cam',**k); f.key='day'; f.draw(p,1.2,5)
t1=time.time(); o=im.convert('RGBA'); o.alpha_composite(p.result()); o.convert('RGB').save(f'qc/{out}_a.jpg',quality=92)
p=Pen()
for i,(w,a,k) in enumerate(((K12('pa',1),'idle',{}),('londono13','talk',{}),(K12('vil',0),'idle',{}))): f=Fig(w,360+i*600,1900,1800,(80,60,100)[i],a,look='cam',**dict(dict(wp=None),**k)); f.key='golden'; f.draw(p,1.2,5)
o=im.convert('RGBA'); o.alpha_composite(p.result()); o.convert('RGB').save(f'qc/{out}_b.jpg',quality=92); print('5 figures',round(t1-t0,2),'s')
