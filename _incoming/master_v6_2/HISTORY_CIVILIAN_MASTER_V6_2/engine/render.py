#!/usr/bin/env python3
"""V5 procedural prototype. Pillow + ffmpeg. No external service."""
import argparse, json, math, subprocess, shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance
ROOT=Path(__file__).resolve().parent
MODELS={m['id']:m for m in json.loads((ROOT/'characters.json').read_text())}
INK='#4b382c'
PRESETS={m['id']:m for m in json.loads((ROOT.parent/'library/motion_presets.json').read_text())}
LOCOMOTION={k for k,v in PRESETS.items() if v['kind']=='locomotion'}
W,H=1280,720

def mix(hexstr,f):
    return tuple(max(0,min(255,round(int(hexstr[i:i+2],16)*f))) for i in (1,3,5))
def clamp(v,a,b):return min(b,max(a,v))
def gait(p,speed,period,amp=11):
    # Relative ankle offset. Stance exactly cancels linear root translation.
    stance=.62; A=speed*period*stance/2
    if p<stance:return A-speed*period*p,0
    u=(p-stance)/(1-stance); smooth=u*u*(3-2*u)
    tangent=-speed*period*(1-stance)*u*(1-u)*(1-2*u)
    return -A+2*A*smooth+tangent,amp*math.sin(math.pi*u)**2

def ik(a,b,l1,l2,sign=1):
    dx,dy=b[0]-a[0],b[1]-a[1]; d=max(.0001,math.hypot(dx,dy)); ux,uy=dx/d,dy/d
    q=clamp(d,abs(l1-l2)+.001,l1+l2-.001); c=(l1*l1-l2*l2+q*q)/(2*q); h=math.sqrt(max(0,l1*l1-c*c))
    return (a[0]+ux*c+uy*h*sign,a[1]+uy*c-ux*h*sign),(a[0]+ux*q,a[1]+uy*q)

def figure(m,t,phase,speed,action='walk',expression='neutral'):
    # Full body: a stable local foot origin, independent leg/arm chains, connected props.
    Z=2; img=Image.new('RGBA',(180*Z,260*Z)); d=ImageDraw.Draw(img); ox,oy=80,247
    def P(p):return (round((p[0]+ox)*Z),round((p[1]+oy)*Z))
    def poly(ps,fill,outline=INK,w=1.6):d.polygon([P(p) for p in ps],fill=fill);d.line([P(p) for p in ps+[ps[0]]],fill=outline,width=max(1,round(w*Z)),joint='curve')
    def line(ps,c=INK,w=1.5):d.line([P(p) for p in ps],fill=c,width=max(1,round(w*Z)),joint='curve')
    def ellipse(x,y,rx,ry,fill,outline=INK,w=1.4):d.ellipse([P((x-rx,y-ry)),P((x+rx,y+ry))],fill=fill,outline=outline,width=max(1,round(w*Z)))
    def limb(ps,c,w):line(ps,INK,w+3);line(ps,c,w)
    skin=m['skin']; cloth=m['cloth']; hair=m['hair']; build=m['build']; walk=action in LOCOMOTION; period=1.06 if m['height']<.75 else (1.42 if m['speed']<36 else 1.22)
    period*=PRESETS.get(action,{}).get('period_factor',1)*{'balanced':1,'short_step':.9,'long_step':1.1,'heavy':1.12,'light':.94}.get(m.get('gait_profile'),1); p=(t/period+phase)%1; bob=(1.8*math.cos(4*math.pi*p) if walk else .5*math.sin(t*2)); hip=(0,(-87 if walk else -91.5)+bob); shoulder=(0,-145+bob); neck=-160+bob; b=18*build
    # Far arm and legs first. Foot contact at y=-4; sole at ground y=0.
    def arm(far=False):
        q=(p+(0.5 if far else 0))%1; sx=shoulder[0]+(-3 if far else 2); sy=shoulder[1]+3
        carrying=(not far and m['prop'] not in ('none','cane'))
        if carrying:hand=(27,-118+bob); elbow=(3,-115+bob)
        elif not far and m['prop']=='cane':hand=(21,-104+bob);elbow=(6,-122+bob)
        else:
            swing=(-math.cos(q*2*math.pi)*17 if walk else 1.4*math.sin(t*2));hand=(swing,-96+bob+abs(swing)*.19);elbow=(swing*.45-3,-122+bob)
            if action=='wave' and not far:elbow=(18,-142+bob);hand=(23+4*math.sin(t*7),-167+bob)
        if not far and action=='talk':elbow=(16,-128+bob);hand=(30+5*math.sin(t*3),-135+bob+7*math.cos(t*3))
        if not far and action=='point':elbow=(21,-140+bob);hand=(49,-145+bob)
        if not far and action=='work':elbow=(12,-124+bob);hand=(25+9*math.sin(t*5),-111+bob+8*math.cos(t*5))
        if not far and action=='offer':elbow=(16,-120+bob);hand=(31+12*(.5-.5*math.cos(t*2)), -120+bob)
        if not far and action=='read':elbow=(14,-126+bob);hand=(24,-140+bob)
        if not far and action in ('drink','eat'):
            u=.5-.5*math.cos(t*2.7);elbow=(18,-126+bob-6*u);hand=(26-8*u,-118+bob-53*u)
        if not far and action=='inspect':elbow=(13,-128+bob);hand=(28,-151+bob+4*math.sin(t*2))
        if action=='pray':elbow=(10,-123+bob);hand=(19,-145+bob)
        if not far and action=='reach':elbow=(22,-128+bob);hand=(36+8*math.sin(t*2),-123+bob)
        if action=='lift':elbow=(16,-125+bob);hand=(25,-107+bob-25*(.5-.5*math.cos(t*2)))
        if action=='rest':elbow=(10,-123+bob);hand=(14,-110+bob)
        if not far and action=='sweep':elbow=(16,-121+bob);hand=(27+13*math.sin(t*3),-105+bob)
        if not far and action=='listen':elbow=(17,-133+bob);hand=(5,-164+bob)
        if not far and action=='count':elbow=(13,-122+bob);hand=(25+3*math.sin(t*6),-132+bob)
        if not far and action=='beckon':elbow=(21,-134+bob);hand=(34+6*math.sin(t*4),-152+bob)
        if action=='celebrate':elbow=(22,-150+bob);hand=(32,-185+bob+6*math.sin(t*4+(2 if far else 0)))
        if not far and action=='shelter':elbow=(21,-151+bob);hand=(20,-201+bob)
        if not far and action=='ponder':elbow=(15,-128+bob);hand=(13,-164+bob)
        if action=='bow':elbow=(12,-123+bob);hand=(17,-112+bob)
        limb([(sx,sy),elbow,hand],mix(skin,.82) if far else skin,8*build);ellipse(*hand,4.6*build,5.5,mix(skin,.87) if far else skin)
        return hand
    arm(True)
    for far in [True,False]:
        q=(p+(.5 if far else 0))%1; offset,lift=gait(q,speed,period,PRESETS.get(action,{}).get('lift',12)) if walk else ((-5 if far else 5),0)
        if m['prop']=='cane':lift*=.65
        ank=(offset+(-2 if far else 2),-4-lift); knee,ank=ik((hip[0]+(-2 if far else 2),hip[1]),ank,44,44)
        limb([(hip[0]+(-2 if far else 2),hip[1]),knee,ank],mix(skin,.78) if far else skin,9.2*build)
        ax,ay=ank; toe=11; poly([(ax-5,ay-5),(ax+4,ay-5),(ax+toe,ay-1),(ax+toe+2,ay+3),(ax-7,ay+3)],'#a17a51');line([(ax-5,ay+1),(ax+toe+1,ay+1)],'#654730',2);line([(ax,ay-4),(ax+4,ay+1)],INK,1.4);line([(ax+5,ay-3),(ax+7,ay+1)],INK,1.4)
    # Neck and tunic; overlapping joints avoid seams.
    poly([(-5,neck-5),(5,neck-5),(6,neck+16),(-6,neck+16)],skin)
    hem=(-53 if m.get('long') else -76)+bob; sway=math.sin(p*math.tau)*1.8 if walk else 0
    poly([(-8,neck+9),(-b,neck+16),(-b-4,neck+30),(-b+2,neck+35),(-b+2,-110+bob),(-b-7+sway,hem),(b+6+sway,hem),(b-1,-110+bob),(b+4,neck+35),(b+6,neck+27),(b,neck+16),(7,neck+9)],cloth)
    poly([(-b+2,-111+bob),(b-1,-111+bob),(b,-107+bob),(-b+1,-107+bob)],'#745438',w=1)
    line([(-b+4,-104+bob),(-b+1,hem-5)],mix(cloth,.72),1);line([(b-8,-104+bob),(b+2,hem-4)],mix(cloth,.78),1)
    outfit=m.get('outfit','plain')
    if outfit=='trim':line([(-b-3+sway,hem-5),(b+3+sway,hem-5)],'#8a573e',3)
    if outfit=='patched':poly([(-b+1,hem-17),(-b+10,hem-18),(-b+12,hem-7),(-b+2,hem-6)],mix(cloth,.78),w=.8)
    if outfit=='wrap':poly([(-b+1,neck+12),(b-1,neck+15),(-b-3,hem),(-b-8,hem-3)],mix(cloth,.78),w=1)
    if outfit=='vest':poly([(-b+2,neck+15),(-3,neck+12),(-1,-111+bob),(-b+1,-111+bob)],'#947052',w=1)
    if outfit=='striped':
        for qy in [hem-7,hem-13]:line([(-b-2,qy),(b+2,qy)],mix(cloth,.65),1.3)
    if outfit=='cloak':poly([(-b,neck+12),(-b-14,hem+8),(b-7,hem+10),(b-5,neck+15)],mix(cloth,.76),w=1)
    if outfit=='shawl':poly([(-b,neck+13),(b,neck+17),(b-3,-112+bob),(-b-8,-121+bob)],mix(cloth,.80),w=1)
    if outfit=='sash':poly([(-b,neck+15),(-b+6,neck+13),(b,-110+bob),(b-5,-106+bob)],'#a76a46',w=1)
    if outfit=='doubletrim':
        for delta in (4,10):line([(-b-2,hem-delta),(b+2,hem-delta)],'#795542',2)
    if outfit=='woven':
        for delta in range(9,30,6):line([(-b+4,hem-delta),(b-3,hem-delta)],mix(cloth,.76),.7)
    if outfit=='shoulderwrap':poly([(-b,neck+12),(b,neck+16),(b-6,-121+bob),(-b,-128+bob)],'#b49470',w=1)
    if outfit=='contrast':poly([(-b+4,-110+bob),(b-3,-110+bob),(b+5,hem),(-b-6,hem)],mix(cloth,.78),w=1)
    if m.get('apron') or outfit=='apron':poly([(-b+7,-136+bob),(b-5,-136+bob),(b+2,hem-3),(-b+1,hem-3)],'#95704b',w=1)
    if m['hair_style'] in ('bun','braid') and m.get('long'):poly([(-b+1,neck+12),(b-1,neck+15),(-b-2,hem+1),(-b-7,hem-4)],mix(cloth,.80),w=1)
    # Head: compact angular side profile, visible ear, pointed nose, defined chin.
    hx=1; hy=-181+bob; tilt=0
    if m['hair_style']=='bun':ellipse(hx-18,hy-9,9,10,hair)
    if m['hair_style']=='braid':ellipse(hx-15,hy+8,5,10,hair);ellipse(hx-16,hy+19,4,7,hair)
    poly([(hx-15,hy-18),(hx+10,hy-18),(hx+15,hy-9),(hx+15,hy-3),(hx+20+m.get('face_variant',0)*1.5,hy+3),(hx+15,hy+5),(hx+15,hy+15),(hx+5,hy+17),(hx-13,hy+12),(hx-18,hy-1)],skin)
    poly([(hx-15,hy-17),(hx-5,hy-22),(hx+11,hy-21),(hx+15,hy-15),(hx+10,hy-12),(hx+3,hy-14),(hx-3,hy-9),(hx-6,hy+4),(hx-13,hy+7),(hx-18,hy-1)],hair) if m['hair_style']!='bald' else poly([(hx-16,hy-14),(hx-11,hy-13),(hx-8,hy+3),(hx-12,hy+9),(hx-18,hy+3)],hair)
    if m['hair_style']=='curly':
        for xx,yy in [(-12,-17),(-5,-22),(4,-22),(11,-19)]:ellipse(hx+xx,hy+yy,5.5,4.5,hair)
    if m['hair_style']=='wavy':
        for qx,qy in [(-13,-14),(-10,-20),(-2,-23),(6,-22),(13,-17)]:ellipse(hx+qx,hy+qy,5,4,hair)
    if m['hair_style']=='shaggy':poly([(hx-17,hy-17),(hx-9,hy-25),(hx-5,hy-20),(hx+4,hy-25),(hx+14,hy-20),(hx+17,hy-12),(hx+5,hy-14),(hx-4,hy-7),(hx-9,hy+13),(hx-19,hy+9)],hair)
    if m['hair_style']=='cropped':poly([(hx-16,hy-17),(hx-8,hy-20),(hx+12,hy-19),(hx+15,hy-15),(hx-7,hy-12),(hx-12,hy+5),(hx-18,hy+2)],hair)
    if m['hair_style']=='headscarf':poly([(hx-18,hy-18),(hx-8,hy-25),(hx+13,hy-20),(hx+16,hy-13),(hx-4,hy-12),(hx-9,hy+15),(hx-6,hy+32),(hx-22,hy+28),(hx-20,hy+4)],'#d9c7a5')
    if m['hair_style']=='cap':poly([(hx-19,hy-16),(hx-12,hy-24),(hx+9,hy-23),(hx+18,hy-16),(hx+17,hy-13),(hx-19,hy-13)],'#bca17a')
    if m['hair_style']=='hat':ellipse(hx-1,hy-17,25,5,'#c8a362');poly([(hx-12,hy-18),(hx-9,hy-29),(hx+8,hy-29),(hx+13,hy-18)],'#d4b376')
    if m['hair_style']=='sidepart':line([(hx-12,hy-17),(hx+2,hy-20),(hx+13,hy-16)],mix(hair,1.45),1.4)
    if m['hair_style']=='fringe':poly([(hx-9,hy-20),(hx+15,hy-19),(hx+15,hy-6),(hx+8,hy-11),(hx+3,hy-7),(hx-5,hy-12)],hair)
    if m['hair_style']=='receding':poly([(hx-9,hy-19),(hx+8,hy-17),(hx+11,hy-10),(hx-2,hy-13)],skin,w=.6)
    if m['hair_style']=='longhair':poly([(hx-18,hy-11),(hx-7,hy-10),(hx-9,hy+28),(hx-21,hy+25)],hair)
    if m['hair_style']=='doublebun':ellipse(hx-16,hy-17,8,8,hair);ellipse(hx-17,hy-3,7,8,hair)
    if m['hair_style']=='ponytail':poly([(hx-15,hy-13),(hx-25,hy-2),(hx-20,hy+20),(hx-14,hy+14),(hx-16,hy-2)],hair)
    if m['hair_style']=='hood':poly([(hx-20,hy+16),(hx-22,hy-13),(hx-12,hy-27),(hx+7,hy-27),(hx+17,hy-14),(hx+3,hy-17),(hx-11,hy-7),(hx-9,hy+18)],mix(cloth,.76))
    if m['hair_style']=='band':line([(hx-16,hy-13),(hx+12,hy-13)],'#b39264',4)
    if m['hair_style']=='coiled':
        for xx,yy in [(-14,-17),(-7,-23),(0,-24),(8,-22),(13,-17)]:ellipse(hx+xx,hy+yy,4.3,5,hair)
    ellipse(hx-7,hy+1,3.3,4,skin);blink=(t+phase*3.1)%4.3<.12
    if blink:line([(hx+8,hy-5),(hx+12,hy-5)],INK,1.5)
    else:ellipse(hx+10,hy-5,1.5,2.5,INK,INK,1)
    line([(hx+6,hy-10),(hx+12,hy-10 if expression!='worried' else hy-7)],INK,1.4)
    if expression=='happy':line([(hx+8,hy+9),(hx+11,hy+11),(hx+15,hy+8)],INK,1.3)
    elif expression=='surprised':ellipse(hx+12,hy+10,2.5,3.5,INK)
    elif expression=='angry':line([(hx+7,hy-13),(hx+13,hy-8)],INK,2);line([(hx+8,hy+11),(hx+15,hy+9)],INK,1.5)
    elif expression=='sad':line([(hx+8,hy+12),(hx+11,hy+9),(hx+15,hy+12)],INK,1.3)
    elif expression=='worried':line([(hx+8,hy+11),(hx+12,hy+8),(hx+15,hy+10)],INK,1.3)
    elif expression=='tired':line([(hx+7,hy-3),(hx+13,hy-3)],INK,2);line([(hx+8,hy+12),(hx+15,hy+11)],INK,1.3)
    elif expression=='fear':ellipse(hx+10,hy-5,2.5,3.5,INK);ellipse(hx+12,hy+10,3,2,INK)
    elif expression=='disgust':line([(hx+8,hy+11),(hx+11,hy+7),(hx+15,hy+10)],INK,1.7)
    elif expression=='proud':line([(hx+8,hy+9),(hx+14,hy+9),(hx+16,hy+7)],INK,1.5)
    elif expression=='determined':line([(hx+6,hy-13),(hx+13,hy-8)],INK,2);line([(hx+8,hy+10),(hx+15,hy+10)],INK,2)
    elif expression=='confused':line([(hx+6,hy-13),(hx+13,hy-12)],INK,1.5);line([(hx+8,hy+11),(hx+12,hy+9),(hx+15,hy+11)],INK,1.2)
    elif expression=='laugh':ellipse(hx+11,hy+9,4,3,INK);line([(hx+7,hy-5),(hx+10,hy-7),(hx+13,hy-5)],INK,2)
    elif expression=='sleepy':line([(hx+6,hy-5),(hx+13,hy-5)],INK,2);ellipse(hx+12,hy+11,2,1.8,INK)
    else:line([(hx+9,hy+10),(hx+15,hy+10)],INK,1.2)
    if m.get('beard'):poly([(hx-6,hy+5),(hx+1,hy+11),(hx+14,hy+11),(hx+15,hy+17),(hx+8,hy+21),(hx-4,hy+17),(hx-9,hy+9)],hair,w=1)
    hand=arm(False); xx,yy=hand; prop=m['prop']
    if prop=='sack':ellipse(-b-10,-121+bob,14,23,'#ae8955');line([(-b-5,-139+bob),(xx,yy)],'#765435',3)
    elif prop in ('greens','bread','fruit'):
        for j in range(4):
            if prop=='greens':ellipse(xx-12+j*7,yy-15-(j%2)*4,4,10,'#78884b')
            elif prop=='bread':ellipse(xx-11+j*8,yy-13,7,5,'#d7a55d')
            else:ellipse(xx-10+j*7,yy-12,5,5,'#c79b3d')
        poly([(xx-19,yy-10),(xx+19,yy-10),(xx+14,yy+9),(xx-13,yy+9)],'#ad8250');line([(xx-16,yy-5),(xx+16,yy-5)],'#765635',1)
    elif prop=='jug':ellipse(xx+1,yy-5,13,16,'#b97749');poly([(xx-5,yy-26),(xx+7,yy-26),(xx+5,yy-16),(xx-4,yy-16)],'#b97749');line([(xx+8,yy-21),(xx+15,yy-18),(xx+15,yy-11),(xx+11,yy-8)],INK,2)
    elif prop=='scroll':poly([(xx-7,yy+9),(xx+3,yy+11),(xx+17,yy-22),(xx+7,yy-26)],'#e9d4aa')
    elif prop=='basket':poly([(xx-16,yy-9),(xx+16,yy-9),(xx+12,yy+9),(xx-12,yy+9)],'#b38c56');line([(xx-13,yy-9),(xx-10,yy-21),(xx+10,yy-21),(xx+13,yy-9)],INK,2)
    elif prop=='cloth':poly([(xx-12,yy-9),(xx+13,yy-10),(xx+15,yy+13),(xx-10,yy+15)],'#b87c64');line([(xx-7,yy-7),(xx-6,yy+13)],'#ead2a8',2)
    elif prop=='hammer':line([(xx,yy+10),(xx+3,yy-19)],'#79543b',5);poly([(xx-9,yy-22),(xx+13,yy-22),(xx+13,yy-14),(xx-9,yy-14)],'#85837b')
    elif prop=='staff':line([(xx,yy-38),(xx+3,yy+65)],INK,5);line([(xx,yy-38),(xx+3,yy+65)],'#9c7951',2.5)
    elif prop=='cane':line([(xx+2,yy),(xx+8,-1)],INK,5);line([(xx+2,yy),(xx+8,-1)],'#927149',2.5)
    if prop in ('book','tablet'):
        poly([(xx-14,yy-14),(xx+10,yy-17),(xx+12,yy+7),(xx-12,yy+10)],'#ac8760');line([(xx-9,yy-9),(xx+6,yy-11)],'#dfc9a0',1.3)
    elif prop in ('cup','bowl'):
        w=7 if prop=='cup' else 13;poly([(xx-w,yy-9),(xx+w,yy-9),(xx+w*.65,yy+6),(xx-w*.65,yy+6)],'#b97850');ellipse(xx,yy-9,w,2.5,'#654837')
    elif prop=='rope':
        for k in range(3):ellipse(xx+k*2,yy+3,8,12,'#be9b6c',w=1)
    elif prop=='crate':poly([(xx-17,yy-16),(xx+17,yy-16),(xx+17,yy+11),(xx-17,yy+11)],'#a87b4f');line([(xx-14,yy-11),(xx+14,yy+7)],'#6f4f36',2)
    elif prop=='lantern':poly([(xx-7,yy-6),(xx+7,yy-6),(xx+10,yy+15),(xx-10,yy+15)],'#b59158');ellipse(xx,yy+4,4,7,'#f1bb5d')
    elif prop=='flower':line([(xx,yy+10),(xx+4,yy-17)],'#6b8250',2);ellipse(xx+4,yy-17,6,5,'#b66a72')
    elif prop=='coin':ellipse(xx+5,yy-4,5,5,'#c6a153')
    elif prop=='toolbag':poly([(-b-16,-121+bob),(-b+2,-121+bob),(-b+4,-94+bob),(-b-17,-94+bob)],'#9d7750');line([(-b-5,-121+bob),(b-4,neck+13)],'#725238',2)
    elif prop=='wood':
        for k in range(3):poly([(xx-18,yy-10+k*5),(xx+18,yy-10+k*5),(xx+18,yy-5+k*5),(xx-18,yy-5+k*5)],'#a17d51')
    elif prop=='fish':ellipse(xx,yy-5,14,6,'#88969a');poly([(xx-12,yy-5),(xx-21,yy-13),(xx-21,yy+3)],'#88969a')
    if prop not in ('none','cane'):ellipse(xx,yy,4.5,5,skin)
    return img,(ox*Z,oy*Z),Z

def cart(im,x,y,scale,angle,kind='cargo'):
    d=ImageDraw.Draw(im); S=scale
    def pt(a,b):return (round(x+a*S),round(y+b*S))
    def poly(pts,c):d.polygon([pt(*q) for q in pts],fill=c,outline=INK,width=max(1,round(S*2)))
    def line(pts,c,w=2):d.line([pt(*q) for q in pts],fill=c,width=max(1,round(w*S)))
    poly([(-45,-49),(34,-49),(42,-22),(-35,-22)],'#af8051')
    for yy in (-41,-32):line([(-40,yy),(37,yy)],'#79543a')
    if kind=='covered':
        poly([(-40,-49),(-40,-77),(-15,-91),(15,-91),(35,-77),(35,-49)],'#baad88')
    if kind=='timber':
        for j in range(4):line([(-45,-52-j*5),(40,-52-j*5)],'#725236',5)
    if kind=='pottery':
        for j in range(3):
            xx=-27+j*26;d.ellipse((*pt(xx-9,-73),*pt(xx+9,-48)),fill='#b8784f',outline=INK)
    for j in range(5 if kind=='produce' else 3 if kind=='cargo' else 0):
        xx=-35+j*(15 if kind=='produce' else 23);r=8 if kind=='produce' else 12;d.ellipse((*pt(xx-r,-49-2*r),*pt(xx+r,-49)),fill='#bd963e' if kind=='produce' else '#d3b78a',outline=INK)
    line([(37,-27),(69,-35)],'#775137',5)
    for xx in (-25,25):
        R=14;d.ellipse((*pt(xx-R,-14-R),*pt(xx+R,-14+R)),fill='#c4a074',outline=INK,width=max(1,round(3*S)))
        for j in range(8):
            a=angle+j*math.tau/8;line([(xx,-14),(xx+R*math.cos(a),-14+R*math.sin(a))],'#78573e',1.4)
        d.ellipse((*pt(xx-3,-17),*pt(xx+3,-11)),fill=INK)

def frame(t,bg,scene):
    im=bg.copy(); fx=Image.new('RGBA',im.size); d=ImageDraw.Draw(fx,'RGBA')
    for e in scene.get('effects',[]):
        x,y=e['x'],e['y']; typ=e['type']
        if typ=='dust':
            for j in range(5):
                u=(t*.4+j*.2)%1;r=3+u*6;xx=x+u*35;yy=y-u*10;d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=(165,135,91,int(28*(1-u))))
        elif typ=='birds':
            for j in range(3):
                xx=x+(t*24+j*19)%190; yy=y+j*9+math.sin(t*2+j)*4; a=3+3*math.sin(t*8+j);d.line([(xx-6,yy-a),(xx,yy),(xx+6,yy-a)],fill=(74,65,52,140),width=1)
        elif typ=='flame':
            for j in range(3):
                a=3*math.sin(t*9+j*2);d.polygon([(x-6+j*4,y),(x-3+j*4+a,y-12-j*4),(x+4+j*4,y)],fill=(255,164+20*j,58,210))
        elif typ=='water':
            for j in range(3):
                r=5+((t*8+j*12)%30);d.ellipse((x-r,y-r*.3,x+r,y+r*.3),outline=(180,220,222,110),width=1)
    im.alpha_composite(fx)
    entities=[(v['y'],0,v) for v in scene.get('vehicles',[])]+[(a['y'],1,a) for a in scene['actors']]
    for _,kind,a in sorted(entities,key=lambda z:z[0]):
        if kind==0:
            speed=a.get('speed',28);scale=a.get('scale',1);cart(im,a['x']+speed*t,a['y'],scale,speed*t/(14*scale),a.get('kind','cargo'));continue
        if 'sprite_model' in a:
            from directional import composite,heading
            vx,vy=a.get('vx',0),a.get('vy',0);angle=a.get('angle',heading(vx,vy));composite(im,a['sprite_model'],angle,(a['x']+vx*t,a['y']+vy*t),a.get('height',140));continue
        m=MODELS[a['id']]; scale=a.get('scale',1)*m['height']; direction=a.get('direction',1);action=a.get('action','walk');v=a.get('speed',m['speed']*PRESETS.get(action,{}).get('speed_factor',1)) if action in LOCOMOTION else 0
        x=a['x']+v*direction*t;y=a['y'];spr,anchor,z=figure(m,t,a.get('phase',0),v/scale,action,a.get('expression','neutral')); r=scale/z; spr=spr.resize((round(spr.width*r),round(spr.height*r)),Image.Resampling.LANCZOS);ax=anchor[0]*r;ay=anchor[1]*r
        if direction==-1:spr=spr.transpose(Image.Transpose.FLIP_LEFT_RIGHT);ax=spr.width-ax
        sh=Image.new('RGBA',(max(1,round(49*scale)),max(1,round(10*scale))));ImageDraw.Draw(sh).ellipse((0,0,sh.width-1,sh.height-1),fill=(65,44,29,42));im.alpha_composite(sh,(round(x-sh.width/2),round(y-3*scale)));im.alpha_composite(spr,(round(x-ax),round(y-ay)))
    if scene.get('camera_zoom',0):
        z=1+scene['camera_zoom']*(.5-.5*math.cos(math.pi*min(t/scene['duration'],1)));cw,ch=round(W/z),round(H/z);left=round((W-cw)*scene.get('camera_anchor_x',.5));top=round((H-ch)*scene.get('camera_anchor_y',.5));im=im.crop((left,top,left+cw,top+ch)).resize((W,H),Image.Resampling.LANCZOS)
    return im.convert('RGB')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--scene',type=Path,default=ROOT/'scene.json');ap.add_argument('--output',type=Path,default=ROOT/'DEMO_V5.mp4');ap.add_argument('--preview',type=Path);ap.add_argument('--fps',type=int,default=30);ap.add_argument('--duration',type=float);ap.add_argument('--audio',type=Path);ap.add_argument('--size',choices=['720','1080'],default='720');a=ap.parse_args();scene=json.loads(a.scene.read_text());duration=a.duration or scene['duration'];scene['duration']=duration;bg=Image.open(ROOT/'assets'/scene['background']).convert('RGBA').resize((W,H));a.output.parent.mkdir(parents=True,exist_ok=True)
    if a.preview:frame(duration*.35,bg,scene).save(a.preview,quality=94)
    if not shutil.which('ffmpeg'):raise SystemExit('Install FFmpeg and add it to PATH.')
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(a.fps),'-i','-'];
    if a.audio:cmd+=['-i',str(a.audio),'-map','0:v','-map','1:a','-c:a','aac','-af','apad','-t',str(duration)]
    if a.size=='1080':cmd+=['-vf','scale=1920:1080:flags=lanczos']
    cmd+=['-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(a.output)]
    ff=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(round(duration*a.fps)):ff.stdin.write(frame(i/a.fps,bg,scene).tobytes())
    finally:ff.stdin.close();rc=ff.wait()
    if rc:raise SystemExit(rc)
if __name__=='__main__':main()
