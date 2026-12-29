"""Original sample vector assets. Optional generator requires cairosvg."""
from pathlib import Path
import json, random
import cairosvg
ROOT=Path(__file__).resolve().parents[1]; A=ROOT/'assets'; H=A/'hero'
INK='#342e2a'; SKIN='#e9b788'; GOLD='#c6a060'; NAVY='#354f63'
def svg(name,w,h,b,folder=H):
 s=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{b}</svg>'; (folder/(name+'.svg')).write_text(s);cairosvg.svg2png(bytestring=s.encode(),write_to=str(folder/(name+'.png')))
def p(d,f,s=INK,k=3):return f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{k}" stroke-linejoin="round" stroke-linecap="round"/>'
def r(x,y,w,h,f,s='none',k=1,rx=0):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" stroke="{s}" stroke-width="{k}"/>'
def e(x,y,a,b,f,s='none',k=1):return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{f}" stroke="{s}" stroke-width="{k}"/>'
body=p('M78 260 L71 400 L115 407 L128 290 L141 407 L184 400 L175 260Z','#d4c7ae')+p('M74 384 L114 384 L115 416 L60 416 Q49 409 74 396Z','#3c3530')+p('M143 384 L182 384 L197 408 L143 416Z','#3c3530')+p('M42 59 Q67 23 99 22 L151 22 Q188 26 208 60 L190 204 L205 310 Q164 331 126 301 Q86 330 45 310 L59 202Z',NAVY)+p('M98 23 L126 53 L152 23 L163 174 L126 235 L86 175Z','#f0e2c7')+p('M86 21 L125 52 L94 79 L73 41Z','#9e483f')+p('M154 21 L126 52 L156 79 L178 41Z','#9e483f')+p('M124 57 L118 86 L131 108 L137 80Z','#343836')+r(63,198,125,22,'#6e4536',INK,2)+r(113,195,33,30,GOLD,INK,2,3)
for y in range(89,188,23):
 for x in (91,160):body+=e(x,y,4,4,GOLD,INK,1.3)
body+=p('M48 59 L75 49 L63 72 L44 76Z',GOLD)+p('M175 49 L202 59 L207 76 L188 72Z',GOLD)
svg('body',250,425,body)
for name,shade in [('arm_back','#2b4152'),('arm_front',NAVY)]:
 arm=p('M27 17 Q49 6 69 24 L78 116 L70 188 L27 188 L18 112Z',shade)+p('M26 161 L72 161 L70 193 L27 193Z','#9c483f')+r(30,166,37,4,GOLD)+p('M31 192 Q19 204 25 222 L35 235 Q46 241 59 232 L69 214 Q72 206 66 192Z',SKIN)+p('M40 220 L49 226 M51 217 L58 222','none','#b87e58',2);svg(name,100,250,arm)
head=p('M92 188 L92 216 L148 216 L148 188Z',SKIN)+e(42,117,16,23,SKIN,INK,3)+e(198,117,16,23,SKIN,INK,3)+p('M45 67 Q51 20 120 22 Q186 21 195 68 L197 126 Q189 176 155 194 Q120 207 87 194 Q52 178 43 126Z',SKIN)+p('M153 71 Q182 87 179 128 Q175 162 148 183 Q180 178 193 139 L195 83Z','#d39a6e','none')+p('M45 100 Q33 72 46 47 Q62 11 113 16 Q172 3 198 46 Q209 67 195 103 L179 70 L169 49 Q133 75 81 52 L66 81 L62 110Z','#4f4035')+p('M55 57 Q74 26 111 31 M91 37 Q126 15 161 28 M156 39 Q182 40 190 65','none','#79604a',3)+p('M122 103 Q115 121 111 129 Q120 138 131 130','none','#ae7651',3)
svg('head',240,230,head)
for kind in ['neutral','serious','surprised','closed']:
 eye=''
 for x in (30,96):
  if kind=='closed':eye+=p(f'M{x-14} 27 Q{x} 35 {x+14} 27','none',INK,3)
  else:eye+=e(x,30,15,12 if kind=='surprised' else 9,'#f8f1df',INK,2)+e(x+2,31,5,6,'#303a3b')+e(x+4,28,1.6,1.6,'white')
  eye+=p(f'M{x-16} 12 Q{x} 8 {x+16} {18 if kind=="serious" and x==30 else 12}','none','#4f4035',4)
 svg('eyes_'+kind,126,45,eye)
for m in 'XABCDEFGH':
 if m=='X':shape=p('M14 20 Q35 25 56 20','none','#684032',3)
 elif m=='A':shape=p('M17 18 Q35 12 53 18 Q35 27 17 18Z','#a76050',INK,2)
 else:
  rx,ry={'B':(18,5),'C':(18,10),'D':(20,15),'E':(13,10),'F':(8,13),'G':(19,7),'H':(13,12)}[m];shape=e(35,20,rx,ry,'#542e2a',INK,2)
  if m in 'BCDGH':shape+=r(35-rx*.65,20-ry*.72,rx*1.3,max(2,ry*.37),'#f6e8d6',rx=2)
  if m in 'CDH':shape+=e(35,20+ry*.50,rx*.6,ry*.27,'#ce8170')
 svg('mouth_'+m,70,43,shape)
rig={'size':[480,650],'images':{v.stem:v.name for v in H.glob('*.png')},'anchors':{'body':[240,230],'head':[240,233],'arm_back':[166,260],'arm_front':[314,260]},'pivots':{'body':[125,20],'head':[120,210],'arm_back':[49,22],'arm_front':[49,22]},'face':{'eyes':[57,78],'mouth':[85,142]}}
(H/'rig.json').write_text(json.dumps(rig,indent=2))
room='<defs><linearGradient id="wall" x2="0" y2="1"><stop stop-color="#6a7772"/><stop offset="1" stop-color="#3e5050"/></linearGradient></defs>'+r(0,0,1280,720,'url(#wall)')+r(0,535,1280,185,'#8f7154')
for x in (35,441,847,1253):room+=r(x-12,0,24,550,'#ae9874','#403e36',2)+r(x-19,0,38,24,'#d0b58a','#514a3e',2)+r(x-19,515,38,28,'#9c8968','#514a3e',2)
for x in (110,516,922):
 room+=p(f'M{x} 440 V170 Q{x} 58 {x+124} 58 Q{x+248} 58 {x+248} 170 V440Z','#473f37','#2c3331',5)+p(f'M{x+14} 425 V172 Q{x+14} 75 {x+124} 75 Q{x+234} 75 {x+234} 172 V425Z','#d2c9a9','#bba37f',4)+p(f'M{x+15} 350 L{x+58} 280 L{x+108} 326 L{x+160} 258 L{x+233} 339 V425 H{x+15}Z','#728e7e','none')+p(f'M{x+15} 385 L{x+79} 337 L{x+140} 379 L{x+233} 319 V425 H{x+15}Z','#506f68','none')+p(f'M{x+124} 77 V425 M{x+16} 220 H{x+232} M{x+16} 327 H{x+232}','none','#655b49',6)+r(x-8,425,264,17,'#b29b74','#50473a',2)+p(f'M{x-8} 32 Q{x+18} 130 {x+8} 258 L{x-22} 439 L{x+21} 439 Q{x+65} 228 {x+40} 42Z','#8f4a43','#583936',2)+p(f'M{x+256} 32 Q{x+230} 130 {x+240} 258 L{x+270} 439 L{x+227} 439 Q{x+183} 228 {x+208} 42Z','#8f4a43','#583936',2)
room+=r(0,472,1280,65,'#4e584e','#302d28',3)+r(0,474,1280,7,'#c3a16c')
for x in range(-450,1750,170):room+=p(f'M640 536 L{x} 720','none','#594638',2)
for y in (562,608,671):room+=p(f'M0 {y} H1280','none','#594638',2)
room+=p('M48 500 L365 500 L420 555 L20 555Z','#ad8051','#43352d',4)+r(28,555,382,29,'#775238','#43352d',3)+r(45,581,25,139,'#6b4b37','#43352d',3)+r(369,581,25,139,'#6b4b37','#43352d',3)+p('M115 510 L232 505 L263 534 L134 541Z','#efe0b8','#8c7957',2)+p('M133 516 L210 513 M140 524 L224 521 M151 531 L239 527','none','#938165',1.5)+e(225,534,10,5,'#a33f36')+r(278,490,66,20,'#84483e','#44352c',2,2)+r(283,473,57,18,'#6f8068','#44352c',2,2)
svg('council_room',1280,720,room,A)
rnd=random.Random(7);land=r(0,0,1280,720,'#a9c4bd')+e(1050,145,54,54,'#f6dd9d')
for color,y in [('#8caaa3',300),('#6d9082',380),('#557666',455)]:land+=p('M0 720 '+' '.join(f'L{x} {y+rnd.randint(-70,40)}' for x in range(0,1281,80))+' L1280 720Z',color,'none')
for x in range(40,1190,78):
 yy=390+rnd.randint(-20,30);hh=rnd.randint(43,88);ww=rnd.randint(36,66);land+=r(x,yy,ww,hh,'#ccb58b','#63594b',2)+p(f'M{x-7} {yy} L{x+ww/2} {yy-22} L{x+ww+7} {yy}Z','#9a5747','#63594b',2)+r(x+ww*.37,yy+hh*.35,9,15,'#5c6156')
land+=r(0,558,1280,162,'#b6a17f')+r(0,537,1280,23,'#d1ba91','#7a6b54',2)
for x in range(0,1280,100):land+=r(x,560,19,105,'#c9b591','#8b7b61',2)
land+=r(0,665,1280,55,'#9b8b70','#70634f',2);svg('terrace',1280,720,land,A)
