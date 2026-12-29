import sys; sys.path.insert(0,'.')
from PIL import Image
from ink import Pen
import act3
from act3 import Fig, CASTX, KITX
import qc_fig
from fig3 import *
CASTX.update(qc_fig.SP); CASTX["pers"]=S(hat=("persian",(170,120,60),(220,180,90)), torso="kaftan", legs="salwar", c1=(60,110,120), c2=(190,120,50), c3=(230,200,120), trim=GOLD, beard="full", puff=False, hair=(30,24,22), skin=(196,146,104))
def grid(rows, fn, cw=330, ch=400, h=300):
    n=max(len(r) for r in rows); im=Image.new("RGB",(cw*n,ch*len(rows)),(216,206,180))
    for j,r in enumerate(rows):
        for i,(who,psi,act,t,kw) in enumerate(r):
            p=Pen((cw,ch)); Fig(who,cw/2,ch-34,h,psi,act,**kw).draw(p,t,3,"day"); q=p.result(); im.paste(q,(i*cw,j*ch),q)
    im.save(fn,quality=88)
if __name__=="__main__":
    pk=dict(wp="pike"); ga=dict(wp="arquebus",fires=[1.0])
    grid([[("cos",90,"idle",1,pk),("cos",60,"guard",1,pk),("cos",90,"guard",1,pk),("cos",-60,"thrust",.45,pk),("arc",60,"aim",.9,ga),("arc",100,"aim",1.05,ga),("arc",60,"aim",2.6,ga)],
          [("jan",60,"slash",.45,dict(off=0)),("jan",60,"slash",.72,dict(off=0)),("cos",120,"parry",.7,dict(wp="estoque",off=0)),("jan",90,"shout",1,dict(wp="kilij")),("leo",70,"shieldwall",1,{}),("leo",90,"shieldwall",1,{}),("cos",60,"hurt",1,dict(wp="estoque",bandage=True))],
          [("host",90,"talk",1.0,{}),("host",60,"point",1.0,dict(look="cam")),("obi",80,"bless",1,{}),("bar",70,"offer",1,{}),("cos",100,"refuse",.7,{}),("host",90,"shrug",1,{}),("host",90,"think",1,{})],
          [("arc",60,"kneel",1,{}),("arc",90,"pray",1,{}),("arc",50,"row",1.3,{}),("arc",60,"write",1,{}),("arc",50,"read",1,{}),("arc",60,"dig",1,{}),("arc",40,"chained",1,dict(look="cam"))],
          [("jan",270,"climb",1,{}),("arc",60,"fire",1.,dict(at=1.)),("arc",60,"load",.8,{}),("arc",60,"look_far",1,{}),("cos",60,"x",1.5,dict(fall_at=.4)),("jan",150,"x",1.5,dict(fall_at=.4,fall_back=True)),("jan",70,"x",.85,dict(fall_at=.4,fall_back=False))]],'qc/acts.jpg')
