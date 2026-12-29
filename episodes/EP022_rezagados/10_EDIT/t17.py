import sys, time, math
from ink import Pen, SS, W, H
import act3, gym15, gym16, gym17, things3
from things3 import Rider3, Prop3
from act3 import Fig, CASTX, KITX, SHX
import cast14, cast15, cast16
from PIL import Image
K = cast14.K12
pen = Pen(); pen.poly([(0,0),(W,0),(W,H),(0,H)], fill=(222,206,170), outline=None, w=0)
t0 = time.time()
for i,(lo,up,ps) in enumerate(((0,0,80),(0,1,80),(1,1,80),(1,0,70),(0,1,40),(1,1,130))): Fig(K("leg54",i), 180+i*310, 480, 330, ps, "tortuga", low=lo, up=up, look="cam").draw(pen, .5, 5, "day")
print('figs', time.time()-t0); t0=time.time()
gym17.Testudo(520, 960, 190, 7, 6, 62, arrows=(26,0,0)).draw(pen, 1, 5, "day"); print('T', time.time()-t0); t0=time.time()
gym17.Testudo(1450, 980, 190, 6, 6, 118, low=1, sh=("s69f",), pitch=22).draw(pen, 1, 5, "day"); print('T', time.time()-t0)
pen.img.resize((1600,900)).convert('RGB').save('qc/t17a.png')
pen = Pen(); pen.poly([(0,0),(W,0),(W,H),(0,H)], fill=(222,206,170), outline=None, w=0)
gym17.Testudo(420, 480, 150, 7, 9, 250, slope=.42, sh=("juego",)).draw(pen, 1, 5, "day")
gym17.Testudo(1300, 480, 150, 7, 6, 80, holes=[(2,3,0,9)], pitch=26, adv=1).draw(pen, 1, 5, "day")
Prop3(300, 980, 300, lambda r,t: gym17.camel17(r,t,50)).draw(pen,1,5,"day"); Prop3(760,980,300,lambda r,t: gym17.ballista17(r,t,60)).draw(pen,1,5,"day")
Rider3("cesar",1180,980,300,60,"gallop",wp="kontos",bard=(176,140,84),coat="black").draw(pen,.3,5,"day")
Rider3("cesar",1640,980,300,60,"gallop",wp=None,ract="arco",at=.5,twist=70).draw(pen,.4,5,"day")
pen.img.resize((1600,900)).convert('RGB').save('qc/t17b.png')
