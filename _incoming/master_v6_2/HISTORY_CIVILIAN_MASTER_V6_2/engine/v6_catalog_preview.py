from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,math
from render import MODELS,PRESETS,figure,cart
ROOT=Path(__file__).resolve().parent; L=ROOT.parent/'library'; O=ROOT/'previews_v6';O.mkdir(exist_ok=True)
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
font=lambda n:ImageFont.truetype(F,n)
ink='#4b382c'; bg='#f6edda'; white='#fff8e9'
def canvas(title,sub,size=(1440,1000)):
    im=Image.new('RGB',size,bg);d=ImageDraw.Draw(im);d.text((30,20),title,font=font(30),fill=ink);d.text((30,60),sub,font=font(17),fill='#806b56');return im,d
def tile(d,x,y,w,h):d.rounded_rectangle((x,y,x+w-8,y+h-8),radius=8,fill=white,outline='#d8c5a9',width=1)
def stamp(im,m,x,y,scale,action='idle',expression='neutral',t=.8):
    sp,a,z=figure(m,t,.2,42 if action in PRESETS and PRESETS[action]['kind']=='locomotion' else 0,action,expression);r=scale/z;sp=sp.resize((round(sp.width*r),round(sp.height*r)),Image.Resampling.LANCZOS);im.paste(sp,(round(x-a[0]*r),round(y-a[1]*r)),sp)
models=list(MODELS.values())
for page in range(10):
    im,d=canvas(f'V6 / CIVILIAN CAST  {page+1:02}/10','Procedural rig configurations • full-body • distinct identity IDs')
    for j,m in enumerate(models[page*16:page*16+16]):
        x=24+j%4*350;y=98+j//4*223;tile(d,x,y,350,223);stamp(im,m,x+176,y+178,.77*m['height']);d.text((x+12,y+180),m['id']+'  '+m['role'],font=font(17),fill=ink);d.text((x+12,y+199),m['cast_tier']+' / '+m['hair_style']+' / '+m['outfit'],font=font(12),fill='#806b56')
    im.save(O/f'CAST_{page+1:02}.jpg',quality=92)
# Color palettes
im,d=canvas('V6 / COLOR LIBRARY','16 art-direction palettes; not filters baked into every scene',(1440,1000))
for i,p in enumerate(json.loads((L/'palettes.json').read_text())):
    x=30+i%4*350;y=100+i//4*221;tile(d,x,y,350,221);d.text((x+14,y+14),p['id'].replace('_',' ').upper(),font=font(22),fill=ink)
    for j,c in enumerate(p['colors']):
        xx=x+15+j*64;d.rectangle((xx,y+60,xx+60,y+152),fill=c);d.text((xx,y+160),c,font=font(11),fill=ink)
im.save(O/'PALETTES.jpg',quality=95)
base=dict(models[3],prop='none',beard=False,hair_style='short',outfit='plain',long=False,apron=False)
for filename,attr,items,cols,rows in [('HAIR','hair_style',json.loads((L/'hair.json').read_text()),5,4),('CLOTHING','outfit',json.loads((L/'clothing.json').read_text()),7,2),('EXPRESSIONS','expression',json.loads((L/'expressions.json').read_text()),7,2),('PROPS','prop',[x for x in json.loads((L/'props.json').read_text()) if x['id']!='none'],6,4),('MOTIONS','action',list(PRESETS.values()),6,6)]:
    h=100+rows*230;im,d=canvas('V6 / '+filename,'Rendered procedural tests • artwork production reference is separate',(1440,h));cw=1390//cols
    for j,v in enumerate(items):
        x=24+j%cols*cw;y=98+j//cols*230;tile(d,x,y,cw,230);m=dict(base);action='idle';ex='neutral'
        if attr=='action':action=v['id']
        elif attr=='expression':ex=v['id']
        else:m[attr]=v['id']
        if attr=='expression':
            sp,_,_=figure(m,.8,0,0,'idle',ex);sp=sp.crop((100,67,226,184)).resize((140,130),Image.Resampling.LANCZOS);im.paste(sp,(x+(cw-140)//2,y+30),sp)
        else:stamp(im,m,x+cw//2,y+190,.79,action,ex)
        d.text((x+10,y+200),v['id'],font=font(16),fill=ink)
    im.save(O/(filename+'.jpg'),quality=93)
im,d=canvas('V6 / VEHICLE PROTOTYPES','Five cart bodies; wheel rotation supported; animals / harnesses remain design specs',(1440,520))
for i,k in enumerate(['cargo','produce','covered','timber','pottery']):
    x=30+i*280;tile(d,x,105,275,380);cart(im,x+125,400,1.85,.4,k);d.text((x+15,430),k,font=font(22),fill=ink)
im.save(O/'VEHICLES.jpg',quality=93)
print('Rendered',len(list(O.glob('*.jpg'))),'catalog previews')
