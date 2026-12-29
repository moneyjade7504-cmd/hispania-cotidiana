from render import figure, MODELS
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
ROOT=Path(__file__).resolve().parent
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
try: f=ImageFont.truetype(fontpath,18); h=ImageFont.truetype(fontpath,30)
except OSError:f=h=ImageFont.load_default()
for page in range(4):
    im=Image.new('RGB',(1200,1000),'#f6edda');d=ImageDraw.Draw(im);d.text((30,20),f'V5 | Procedural model library | {page+1}/4',fill='#493629',font=h)
    for j,m in enumerate(list(MODELS.values())[page*16:page*16+16]):
        x=20+(j%4)*295;y=70+(j//4)*230;d.rounded_rectangle((x,y,x+280,y+215),radius=8,outline='#d2bda0',width=2,fill='#fcf5e6')
        spr,anchor,z=figure(m,1.0,0,0,'idle','neutral'); scale=m['height']*.8/z;spr=spr.resize((round(spr.width*scale),round(spr.height*scale)),Image.Resampling.LANCZOS);im.paste(spr,(round(x+140-anchor[0]*scale),round(y+183-anchor[1]*scale)),spr);d.text((x+10,y+190),m['id']+'  '+m['role'],fill='#493629',font=f)
    im.save(ROOT/f'CAST_{page+1:02}.jpg',quality=93)
