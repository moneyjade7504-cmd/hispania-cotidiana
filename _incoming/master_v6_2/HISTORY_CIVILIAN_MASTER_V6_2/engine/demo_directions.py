from pathlib import Path
import subprocess
from PIL import Image,ImageDraw,ImageFont
from directional import MODELS, composite, quantize_angle, heading
ROOT=Path(__file__).resolve().parent
font=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s)
labels=['Front','Front right','Right','Back right','Back','Back left','Left','Front left']
roles=['Adult man','Adult woman','Older man','Child']
for a in range(0,360,45): assert quantize_angle(a)==a
assert [quantize_angle(heading(*p)) for p in [(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1)]]==list(range(0,360,45))
proc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pixel_format','rgb24','-video_size','1280x720','-framerate','30','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-movflags','+faststart',str(ROOT/'DEMO_8_DIRECTIONS.mp4')],stdin=subprocess.PIPE)
for i in range(8):
    im=Image.new('RGB',(1280,720),'#f8f2e8'); d=ImageDraw.Draw(im); d.text((52,42),'V5.1  /  CIVILIAN TURNAROUND',font=font(30),fill='#493527'); d.text((640,110),f'{i*45}°  —  {labels[i]}',font=font(42),fill='#493527',anchor='mt'); d.line((60,175,1220,175),fill='#d4bea0',width=2)
    for k,model in enumerate(MODELS):
        x=190+300*k; composite(im,model,i*45,(x,560),248 if k==3 else 352); d.text((x,605),roles[k],font=font(22),fill='#493527',anchor='mt')
    d.text((640,673),'Static 45° pose steps  •  Direction switching test',font=font(20),fill='#80684f',anchor='mt')
    if i==1: im.save(ROOT/'8_DIRECTION_VIDEO_PREVIEW.jpg',quality=94)
    data=im.tobytes()
    for _ in range(30): proc.stdin.write(data)
proc.stdin.close(); assert proc.wait()==0
print('PASS: 32 sprite paths; eight quantized screen headings; 240 frames.')
