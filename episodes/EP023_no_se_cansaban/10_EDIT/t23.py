import sys; sys.path.insert(0,'.')
import act3, gym15, gym16, gym17, things3, cast17, cast18, cast19, gym19, gym18, gym20, cast20, gym21, cast21, gym22, cast22, gym23, cast23, math
from act3 import Fig
from gym15 import pack
PK=dict(post=pack("s70"),L=(.15,.13,.50),fistL=True,sh=None)
from ink import Pen, W, H, SS
from PIL import Image, ImageDraw
names=sys.argv[1].split("|"); out=sys.argv[2]
n=len(names); c=8; r=(n+c-1)//c; cw,ch=1920//c,400
sh=Image.new('RGB',(1920,ch*r),(206,196,170))
for i,nm in enumerate(names):
    a=(nm+(":idle" if ":" not in nm else "")+":").split(':'); who=a[0]; act=a[1]; psi=float(a[2]) if len(a)>2 and a[2] not in('idle','') else 76
    if who[0]=='*': k_,j=who[1:].split('/'); who=cast23.K12(k_,int(j))
    pen=Pen((960,1000)) 
    try: Fig(who,480,930,760,psi,act,**dict(dict(look="cam"),**(eval(":".join(a[3:]).strip(":")) if len(a)>4 else {}))).draw(pen,1.1,5,'day')
    except Exception as e: import traceback; print(nm,traceback.format_exc()[-400:])
    im=pen.img.resize((960,1000)).crop((190,0,790,1000)).resize((cw,ch),Image.LANCZOS); sh.paste(im,(i%c*cw,i//c*ch),im); ImageDraw.Draw(sh).text((i%c*cw+4,i//c*ch+4),nm,fill=(0,0,0))
sh.save(f'qc/{out}.jpg',quality=88)
