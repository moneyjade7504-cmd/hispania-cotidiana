import sys; sys.path.insert(0,'.')
from multiprocessing import Pool
from PIL import Image, ImageDraw
from ink import Pen
import cast15
from cast15 import *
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
    if "a" not in sys.argv: sheet([(w,[78,55,110][i%3],"idle",1,dict(look="cam")) for i,w in enumerate(L)],"qc/cast15.jpg")
    a=[]
    import gym15
    PK=dict(post=gym15.pack(),L=(.15,.13,.50),fistL=True)
    for w,act,t,kw in [('marco', 'arar', 0.5, {}), ('marco', 'manos', 1, {}), ('marco_r', 'jura', 1, {}), ('recp_00', 'palo', 0.4, {}), ('recp_01', 'palo', 1.35, {}), ('recp_02', 'palo', 2.3, {}), ('recp_03', 'palo', 3.25, {}), ('marco_r', 'arco', 1.4, {}), ('marco_l', 'tajo', 0.8, {'wp': 'gladius', 'sh': None}), ('marco_l', 'punta', 0.7, {'wp': 'gladius', 'off': 0}), ('marco', 'frio', 1, {}), ('marco_r', 'sudor', 1.2, {}), ('instructor', 'shout', 1, {}), ('pescador', 'idle', 1, {'wp': 'cana'}), ('pajarero', 'muestra', 1, {'item': 'jaula'}), ('pastelero', 'lleva', 1, {}), ('tejedor', 'lleva', 1, {'item': 'tela'}), ('carnicero', 'chop', 0.8, {'wp': 'cuchilla'}), ('marco_v', 'muestra', 1, {'item': 'copa', 'sh': None}), ('marco_r', 'throw', 0.5, {'at': 1.0, 'wp': 'pesada', 'sh': None}), ('marco_r', 'lleva', 1, {'item': 'cebada'}), ('marco_v', 'muestra', 1, {'item': 'arreo', 'sh': None}), ('murmillo', 'thrust', 0.5, {'wp': 'gladius', 'off': 0}), ('marco_s', 'swim', 1, {'dip': 0.45, 'bite': False})]+[("marco_g","idle",1,PK),("marco_l","idle",.4,dict(PK,route=[(120,300),(130,316)],hz=100,sh=None))]:
        for ps in (85,40,270): a.append((w,ps,act,t,kw))
    sheet(a,"qc/acts15.jpg",n=12,cw=260,ch=360,h=210)
