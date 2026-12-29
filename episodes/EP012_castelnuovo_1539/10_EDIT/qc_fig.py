import sys, time; sys.path.insert(0,'.')
from PIL import Image
from ink import Pen, W, H, SS
import rig3, fig3
from fig3 import S, human, RED, WHITE, GOLD, BLACK, BRONZE, STEEL
SP = dict(
 cos=S(hat=("morion",STEEL,RED), torso="breast", cross=RED, beard="full", boot=False, collar=WHITE),
 arc=S(hat=("bonnet",(60,40,44),RED), c1=(90,100,70), c2=(120,80,50), beard="short", cross=RED, slash=True, collar=WHITE),
 jan=S(hat=("bork",WHITE), torso="dolama", legs="salwar", c1=(150,40,40), c2=(60,90,130), c3=(226,190,110), belt=(220,170,80), shoe=(200,150,60), beard="short", puff=False, hair=(34,26,22), skin=(206,158,116)),
 bar=S(hat=("turban",WHITE,(150,36,36)), torso="kaftan", legs="salwar", c1=(120,30,40), c2=(50,60,90), c3=(214,172,70), trim=GOLD, frogs=GOLD, beard="long", hair=(176,70,30), puff=False, age=62, build=1.15, belly=.5, belt=(60,110,100), skin=(212,164,122)),
 leo=S(hat=("corinthian",BRONZE,RED), torso="cuirass", legs="bare", c1=(170,44,40), greaves=True, cloak=(170,40,36), sleeve="bare", shoe=(110,76,48), beard="full"),
 obi=S(hat=("mitre",WHITE,GOLD), torso="cope", c1=(240,236,226), c2=(140,40,60), c3=GOLD, pectoral=True, age=58, hair=(190,186,180), beard="short", belt=None),
 host=S(torso="shirt", legs="jeans", c1=(62,104,112), c2=(62,66,86), beard="short", puff=False, style="short", shoe=(90,70,56)),
)
def sheet(names, psis, h=430, cw=300, ch=520, fn='qc/fig.jpg', poses=None, pitch=8, key="day"):
    im = Image.new("RGB",(cw*len(psis), ch*len(names)),(216,206,180)); t0=time.time()
    for r,n in enumerate(names):
        for c,ps in enumerate(psis):
            p=Pen((cw,ch)); rg=rig3.Rig(cw/2, ch-40, h, key=key, pitch=pitch); human(rg, SP[n], (poses or {}), psi=ps); rg.flush(p); q=p.result(); im.paste(q,(c*cw,r*ch),q)
    im.save(fn,quality=90); print(fn, im.size, round((time.time()-t0)/len(names)/len(psis)*1000),'ms each')
if __name__=="__main__":
    sheet(["cos","jan","bar","leo"], [90,60,30,0,-45,-90,180,135])
    sheet(["obi","arc","leo","jan"], [90,50,10,-60], h=430, cw=300, fn='qc/fig2.jpg')
    ims=[]
    for n,ps,po in (("cos",90,{}),("cos",55,dict(eyes="wide",brow="angry",mouth="shout")),("bar",60,dict(brow="focused")),("arc",35,dict(mouth="smile",hy=30)),("host",90,dict(mouth="talk")),("jan",100,dict(brow="angry",mouth="grit")),("obi",70,dict(eyes="sad",brow="sad",mouth="o")),("host",20,dict(mouth="smile",brow="raised"))):
        p=Pen((480,480)); rg=rig3.Rig(240, 1420, 1500); human(rg, SP[n], po, psi=ps); rg.flush(p); ims.append(p.result())
    im=Image.new("RGB",(1920,960),(216,206,180)); [im.paste(q,(i%4*480,i//4*480),q) for i,q in enumerate(ims)]; im.save('qc/faces.jpg',quality=90)
