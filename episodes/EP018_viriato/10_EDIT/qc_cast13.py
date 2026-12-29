import sys; sys.path.insert(0,'.')
from PIL import Image
from ink import Pen
import cast13
from cast13 import *
from act3 import Fig
L=[k for k in N]+[K12(k,i) for k in KE for i in (0,1)]
def sheet(items, fn, n=13, cw=200, ch=330, h=225):
    im=Image.new("RGB",(n*cw,((len(items)+n-1)//n)*ch),(216,206,180))
    for i,(w,ps,act,t,kw) in enumerate(items):
        p=Pen((cw,ch)); Fig(w,cw/2,ch-24,h,ps,act,**kw).draw(p,t,3,"day"); q=p.result(); im.paste(q,(i%n*cw,i//n*ch),q)
    im.save(fn,quality=88)
sheet([(w,[78,55,110][i%3],"idle",1,dict(look="cam")) for i,w in enumerate(L)],"qc/cast13.jpg")
[K12(k,2) for k in ("ps","mq")]; a=[]
for w,act,t,kw in (("romero_j","swim",.6,dict(dip=.45)),("ar_00","swim",1.0,dict(dip=.45)),("tambor","drum",.6,{}),("tambor","drum",.9,{}),("pifano","fife",.6,{}),("mq_00","musket",.9,dict(fires=[1.5])),("mq_01","musket",1.03,dict(fires=[1.0])),("cabo","drink",.9,{}),("sargento","toast",1,dict(wp=None)),("mozo","eat",.6,{}),("ps_01","hammer",.4,{}),("ps_02","comrade",.8,dict(sd=1,wp=None)),("hoy_00","salute",1,{}),("smayor","baton",1,{}),("smayor","staff",1,{}),("alferez","flagfall",1.2,dict(at=.6,wp=("flag",(WHITE,"aspa",RED)))),("monja","nurse",1,{}),("sargento","idle",1,{}),("al_00","idle",1,{}),("mq_02","idle",1,{})):
    for ps in (90,50): a.append((w,ps,act,t,kw))
sheet(a,"qc/acts13.jpg",n=10,cw=260,ch=360,h=230)
