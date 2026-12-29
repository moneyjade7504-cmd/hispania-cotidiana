import sys; sys.path.insert(0,'.')
from PIL import Image
import cast15, humo16, act3
from cast13 import K12
from act3 import Fig
from ink import Pen, W, H
im=Image.new('RGB',(W,H),(150,152,110)); p=Pen()
for i in range(4): f=Fig(K12('ar',i),200+i*330,900,520,30+i*5,'aim',fires=[1.0-.0-[.05,.4,1.0,1.8][i]]); f.key='overcast'; f.draw(p,1.0,5)
f=Fig(K12('mq',2),1560,900,520,60,'musket',fires=[.9]); f.key='overcast'; f.draw(p,1.0,5)
o=im.convert('RGBA'); o.alpha_composite(p.result()); o.convert('RGB').save('qc/t1.jpg',quality=92)
