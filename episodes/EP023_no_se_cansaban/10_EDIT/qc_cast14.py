import sys; sys.path.insert(0,'.')
from multiprocessing import Pool
from PIL import Image, ImageDraw
from ink import Pen
import cast14
from cast14 import *
from act3 import Fig
def one(a):
    (w,ps,act,t,kw),cw,ch,h=a
    import re
    m=re.match(r'(.+)_(\d\d)$',w)
    if w not in CASTX and m: K12(m[1],int(m[2]))
    p=Pen((cw,ch))
    try: Fig(w,cw/2,ch-24,h,ps,act,**kw).draw(p,t,3,"day")
    except Exception as e: import traceback; print("ERR",w,act,traceback.format_exc()[-500:],flush=True)
    return p.result()
def sheet(items, fn, n=12, cw=220, ch=340, h=225):
    im=Image.new("RGB",(n*cw,((len(items)+n-1)//n)*ch),(216,206,180)); d=ImageDraw.Draw(im)
    with Pool(10) as P: R=P.map(one,[(a,cw,ch,h) for a in items],chunksize=4)
    for i,q in enumerate(R): im.paste(q,(i%n*cw,i//n*ch),q); d.text((i%n*cw+4,i//n*ch+3),items[i][0]+" "+items[i][2],fill=(90,30,20))
    im.save(fn,quality=88)
if __name__=="__main__":
    L=[k for k in N if k not in("host","amiga","amigo")]+["%s_%02d"%(k,i) for k in KE for i in (0,1)]
    if "a" not in sys.argv: sheet([(w,[78,55,110][i%3],"idle",1,dict(look="cam")) for i,w in enumerate(L)],"qc/cast14.jpg")
    a=[]
    for w,act,t,kw in (("leg54_01","rguard",.6,{}),("pulon","thrust",.40,dict(off=0)),("leg54_01","thrust",.5,dict(off=0)),("leg54_01","throw",.5,dict(at=1.0)),("leg54_01","throw",1.05,dict(at=1.0)),("ner_00","thrust",.5,dict(off=0)),("ner_02","slash",.6,{}),("tub54_00","tuba",1,{}),("cor15_00","cornu",1,{}),("leg54t_00","chop",.1,dict(wp="dolabra")),("leg54t_01","chop",.8,dict(wp="dolabra")),("leg54t_02","carry",1,{}),("leg54t_03","carry",1,dict(item="sod")),("ner_01","dump",1.0,dict(seed=0)),("ner_04","pull",1,dict(wp=None)),("ner_05","sling",1,dict(hot=True)),("tun_00","stone",.8,dict(wp=None,off=0)),("tun_01","club",.5,dict(wp="club")),("vel_00","doze",1,{}),("vel_01","yawn",1,{}),("tribuno","tap",1.0,dict(wp="vitis")),("eq_00","torch",1,{}),("optio150","tessera",1.0,{}),("tribuno","tabread",1,{}),("cecina","block_gate",1,{}),("has_00","idle",1,dict(route=[(130,300),(140,316)],hz=100)),("leg54_02","idle",.4,dict(route=[(110,300),(140,316)],run=True,hz=100)),("leg15_00","thrust",.5,dict(off=0)),("gerb_01","thrust",.5,dict(off=0)),("sig54_00","idle",1,{}),("sig54_01","idle",1,{}),("petrosidio","idle",1,{})):
        for ps in (85,40,270): a.append((w,ps,act,t,kw))
    sheet(a,"qc/acts14.jpg",n=12,cw=260,ch=360,h=210)
