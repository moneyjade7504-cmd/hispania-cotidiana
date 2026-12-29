import sys; sys.path.insert(0,'.')
from PIL import Image
from ink import Pen
import qc_act
from act3 import *
from things3 import *
im=Image.new("RGB",(2400,2100),(206,206,190))
def put(a,c,r,w=400,h=420,t=1.0,key="day"):
    p=Pen((w,h)); a.x,a.g=w/2+getattr(a,'dx',0),h-60; a.draw(p,t,3,key); q=p.result(); im.paste(q,(c*400,r*420),q)
for c,ps in enumerate((90,60,20,-30,-90,130)): put(Rider3("cos",0,0,230,ps,"stand",wp="estoque",coat="white",look="cam"),c,0)
for c,(ps,g) in enumerate(((90,"gallop"),(55,"gallop"),(0,"gallop"),(-50,"gallop"),(60,"rear"),(60,"fall"))):
    k=dict(wp="kilij",coat=("bay","black","chestnut","grey","dun","bay")[c],cloth=(50,100,90))
    if g=="rear": k["rear_at"]=.2
    if g=="fall": k["fall_at"]=.2; 
    put(Rider3("jan",0,0,230,ps,"gallop" if g=="gallop" else "stand",**k),c,1,t=.9)
for c,ps in enumerate((90,60,20,-20,160,250)): put(Galley(0,0,330,ps),c,2)
for c,ps in enumerate((90,50,10,-40,150)): put(Cannon(0,0,420,ps,fires=[.95]),c,3)
put(Prop3(0,0,420,lambda r,t:(tent3(r,V(0,0,0),flag=(RED,"moon",WHITE),t=t))),5,3)
put(Prop3(0,0,420,lambda r,t:(gabion(r,V(-.3,0,0)),gabion(r,V(0,0,.05)),gabion(r,V(.3,0,0)))),0,4)
put(Fig("cos",0,0,300,90,wp=("flag",(WHITE,"aspa",RED))),1,4); put(Fig("jan",0,0,300,60,"shout",wp=("flag",(RED,"moon",WHITE))),2,4)
put(Fig("cos",0,0,300,0,route=[(0,360),(1,360)],wp="pike"),3,4); put(Fig("jan",200,360,300,60,"x",fall_at=.1,fall_back=True),4,4,t=2)
put(Fig("obi",200,360,300,60,"pray"),5,4)
im.save("qc/things.jpg",quality=88)
