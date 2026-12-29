"""Render layered PNG characters to MP4, with sample-accurate audio timeline."""
import argparse, json, math, subprocess, tempfile, wave, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from .lipsync import Cues, rms_cues, rhubarb_cues, spectral_cues
from .util import composite
from .face import Face
from .fx import FX
from .puppet import Puppet
from .grade import make_grade
RES=Image.Resampling.LANCZOS

def bg_path(root,bg):
    """'paint:recipe.json' -> painted PNG (cached next to the recipe until the recipe changes)."""
    if not str(bg).startswith('paint:'):return root/bg
    rec=(root/bg[6:]).resolve(); out=rec.with_suffix('.painted.png')
    if not out.is_file() or out.stat().st_mtime<rec.stat().st_mtime:
        from .paint import paint
        paint(rec).save(out)
    return out

def open_rgba(p):
    with Image.open(p) as im: return im.convert('RGBA')

def place(dst,im,xy,pivot=(0,0),angle=0):
    # Pivot stays anchored after rotation: use a symmetric padded square.
    if abs(angle)<.001:
        dst.alpha_composite(im,(round(xy[0]-pivot[0]),round(xy[1]-pivot[1]))); return
    r=math.ceil(max(math.hypot(x-pivot[0],y-pivot[1]) for x in (0,im.width) for y in (0,im.height)))+2
    padded=Image.new('RGBA',(2*r,2*r)); padded.alpha_composite(im,(round(r-pivot[0]),round(r-pivot[1])))
    padded=padded.rotate(angle,resample=Image.Resampling.BICUBIC)
    dst.alpha_composite(padded,(round(xy[0]-r),round(xy[1]-r)))

def smooth(x):
    x=max(0.,min(1.,x));return x*x*(3-2*x)

def ease_out_back(x):
    x=max(0.,min(1.,x));c=1.70158;return 1+(c+1)*(x-1)**3+c*(x-1)**2

class Sprite:
    """Static cut-out layer: one-piece character pose, prop, or full-frame overlay."""
    def __init__(self,path,crop=None,key=None,tol=28,autocrop=True):
        im=open_rgba(path); self.src=im.size; ox=oy=0
        if crop:
            W,H=im.size;ox,oy=round(crop[0]*W),round(crop[1]*H);im=im.crop((ox,oy,round(crop[2]*W),round(crop[3]*H)))
        if key:im=key_background(im,tol)
        box=im.getchannel('A').getbbox() if autocrop else None
        if box:im=im.crop(box);ox+=box[0];oy+=box[1]
        self.off=(ox,oy);self.im=im;self.cache={};self.faces={}
        a=np.asarray(im.getchannel('A')).astype(np.float32); hh=a.shape[0]
        band=a[int(hh*.35):int(hh*.95)]; cols=band.sum(axis=0)
        self.cx_frac=float((cols*np.arange(len(cols))).sum()/max(cols.sum(),1))/max(1,im.width)
    def face_spec(self,spec):
        """Convert face fractions of the source image to fractions of the cropped sprite."""
        SW,SH=self.src;ox,oy=self.off;cw,ch=self.im.size;out=dict(spec)
        if 'mouth' in spec:
            x,y,mw=spec['mouth'];out['mouth']=[(x*SW-ox)/cw,(y*SH-oy)/ch,mw*SW/cw]
        out['eyes']=[[(x*SW-ox)/cw,(y*SH-oy)/ch,ew*SW/cw,eh*SH/ch] for x,y,ew,eh in spec.get('eyes',[])]
        return out
    def faced(self,height_px,specs,key,local,cue):
        base=self.scaled(height_px)
        if not specs:return base
        fk=(key,base.size)
        if fk not in self.faces:self.faces[fk]=[Face(self.face_spec(f),base.size,base) for f in specs]
        out=base.copy()
        for f in self.faces[fk]:f.draw(out,local,cue)
        return out
    def sized(self,size):
        if size not in self.cache:self.cache[size]=self.im.resize(size,RES)
        return self.cache[size]
    def scaled(self,height_px):
        return self.sized((max(1,round(self.im.width*height_px/self.im.height)),max(1,height_px)))

def key_background(im,tol=28,enclosed=True):
    """Make a plain sheet background (paper, flat colour) transparent: pixels close to the
    border colour AND connected to the border are removed, so interior light areas survive."""
    import cv2
    a=np.asarray(im).copy(); rgb=a[...,:3].astype(np.int16)
    border=np.concatenate([rgb[0],rgb[-1],rgb[:,0],rgb[:,-1]]); bg=np.median(border,axis=0)
    close=(np.abs(rgb-bg).max(axis=2)<=tol).astype(np.uint8)
    n,lab=cv2.connectedComponents(close,connectivity=4)
    edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])).tolist())-{0}
    remove=np.isin(lab,list(edge)) if edge else np.zeros(close.shape,bool)
    # also remove large enclosed pockets of background (e.g. paper between a spear and the body)
    n3,lab3,st3,_=cv2.connectedComponentsWithStats(close,connectivity=4)
    big=[i for i in range(1,n3) if st3[i,cv2.CC_STAT_AREA]>close.size*.0015] if enclosed else []
    if big:remove|=np.isin(lab3,big)
    keep=(~remove).astype(np.uint8)*255
    n2,lab2,stats,_=cv2.connectedComponentsWithStats((keep>0).astype(np.uint8),connectivity=8)
    if n2>2:
        areas=stats[1:,cv2.CC_STAT_AREA]; small=np.where(areas<areas.max()*.03)[0]+1
        keep[np.isin(lab2,small)]=0  # drop stray fragments of neighbouring poses
    keep=cv2.GaussianBlur(cv2.erode(keep,np.ones((3,3),np.uint8)),(0,0),0.8)
    a[...,3]=np.minimum(a[...,3],keep)
    return Image.fromarray(a,'RGBA')

def sprite_key(L,crop=None):
    c=crop if crop is not None else L.get('crop')
    return (L['image'],tuple(c or ()),L.get('key'),bool(L.get('full')))

def layer_keys(L):
    if L.get('line') or 'text' in L or 'counter' in L:return []
    if L.get('puppet'):return [('puppet',json.dumps(L['puppet'],sort_keys=True),json.dumps(L.get('anim'),sort_keys=True))]
    return [sprite_key(L,c) for c in L['frames']] if L.get('frames') else [sprite_key(L)]

def along(path,u):
    """Point at fraction u of a polyline's length."""
    if len(path)==1:return path[0]
    seg=[math.dist(path[i],path[i+1]) for i in range(len(path)-1)]; tot=sum(seg) or 1; d=max(0,min(1,u))*tot
    for i,l in enumerate(seg):
        if d<=l or i==len(seg)-1:
            f=0 if l==0 else min(1,d/l); a,b=path[i],path[i+1]; return (a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f)
        d-=l

def draw_line(frame,L,t):
    """Animated route: a polyline drawn progressively from appear over 'draw' seconds,
    dashed or solid, with an outline and an optional arrow head at the moving tip."""
    from PIL import ImageDraw as D
    w,h=frame.size; S=2; pts=[(x*w*S,y*h*S) for x,y in L['line']]
    seg=[math.dist(pts[i],pts[i+1]) for i in range(len(pts)-1)]; tot=sum(seg) or 1
    u=min(1,max(0,t/max(1e-3,L.get('draw',1.5)))); u=u*u*(3-2*u); goal=tot*u
    out=[pts[0]]; acc=0
    for i,l in enumerate(seg):
        if acc+l>=goal:
            f=(goal-acc)/l if l else 0; out.append((pts[i][0]+(pts[i+1][0]-pts[i][0])*f,pts[i][1]+(pts[i+1][1]-pts[i][1])*f)); break
        out.append(pts[i+1]); acc+=l
    if len(out)<2:return
    lay=Image.new('RGBA',(w*S,h*S)); d=D.Draw(lay)
    lw=round(L.get('width',.008)*h*S); col=L.get('color','#d8ac53'); ol=L.get('outline','#2b201a')
    dash=L.get('dash')
    def segs():
        if not dash:yield out;return
        on,off=dash[0]*h*S,dash[1]*h*S; pos=0; cur=[out[0]]; draw=True; nxt=on
        for i in range(len(out)-1):
            a,b=out[i],out[i+1]; l=math.dist(a,b); s0=0
            while s0<l:
                step=min(l-s0,nxt-pos); s0+=step; pos+=step
                p=(a[0]+(b[0]-a[0])*s0/l,a[1]+(b[1]-a[1])*s0/l)
                if draw:cur.append(p)
                if pos>=nxt-1e-6:
                    if draw and len(cur)>1:yield cur
                    draw=not draw; cur=[p]; nxt=pos+(off if not draw else on)
        if draw and len(cur)>1:yield cur
    for c in segs():d.line(c,fill=ol,width=lw+round(.5*lw)*2,joint='curve')
    for c in segs():d.line(c,fill=col,width=lw,joint='curve')
    if L.get('arrow',True):
        (x0,y0),(x1,y1)=out[-2],out[-1]; ang=math.atan2(y1-y0,x1-x0); a=lw*2.6
        tri=[(x1+math.cos(ang)*a,y1+math.sin(ang)*a),(x1+math.cos(ang+2.4)*a,y1+math.sin(ang+2.4)*a),(x1+math.cos(ang-2.4)*a,y1+math.sin(ang-2.4)*a)]
        d.polygon(tri,fill=col,outline=ol,width=max(1,lw//3))
    frame.alpha_composite(lay.resize((w,h),Image.Resampling.LANCZOS))

def wipe_alpha(im,direction,u):
    """Reveal an overlay from one side: u 0..1, soft edge."""
    a=np.asarray(im.getchannel('A')).astype(np.float32); hh,ww=a.shape; soft=.08
    if direction in ('down','up'):g=np.linspace(0,1,hh,dtype=np.float32)[:,None]
    else:g=np.linspace(0,1,ww,dtype=np.float32)[None,:]
    if direction in ('up','left'):g=1-g
    m=np.clip((u*(1+soft)-g)/soft,0,1)
    im=im.copy();im.putalpha(Image.fromarray((a*m).astype(np.uint8)));return im

TEXT_FONTS={'serif':'C:/Windows/Fonts/BOOKOSB.TTF','serif_i':'C:/Windows/Fonts/BOOKOSBI.TTF','sans':'C:/Windows/Fonts/arialbd.ttf'}

def draw_text(frame,L,t,dur):
    """Text / counter layer. text | counter:[a,b] + fmt + count:[t0,t1]; x,y centre; size (x frame h);
    color, stroke, box (bg colour), font serif|serif_i|sans, pop, fade, appear/disappear, align."""
    w,h=frame.size; txt=L.get('text','')
    if 'counter' in L:
        a,b=L['counter']; c0,c1=L.get('count',[0,dur]); u=min(1,max(0,(t-c0)/max(1e-3,c1-c0)))
        u=u if L.get('ease')=='linear' else u*u*(3-2*u)
        v_=round(a+(b-a)*u); sep_=L.get('sep'); txt=L.get('fmt','{}').format(f'{v_:,}'.replace(',',sep_) if sep_ and abs(v_)>=10000 else v_)
        if L.get('es_num'):txt=txt.replace(',','.')  # Spanish thousands separator
    size=L.get('size',.08)*h; s=ease_out_back(t/.28) if L.get('pop') else 1
    fade=L.get('fade',0); al=1 if fade<=0 else min(1,t/fade)
    if 'disappear' in L and L.get('fade_out'):al*=min(1,max(0,(L['disappear']-L.get('appear',0)-t)/L['fade_out']))
    fn=TEXT_FONTS.get(L.get('font','serif'),L.get('font'))
    x,y=L.get('x',.5)*w,L.get('y',.5)*h; anchor=L.get('anchor','mm')
    if L.get('rise'):u_=min(1,t/max(fade,.35));y+=L['rise']*h*(1-u_*u_*(3-2*u_))  # settles up into place as it fades in
    if not L.get('world') and not L.get('rotate'):  # shrink long lines so they (and their box) stay inside the frame
        mg=.03*w; avail={'l':w-x-mg,'r':x-mg}.get(anchor[0],2*min(x,w-x)-2*mg)
        if L.get('max_w'):avail=min(avail,L['max_w']*w)
        tw=ImageFont.truetype(fn,max(6,round(size))).getlength(txt)+(size*.7 if L.get('box') else 0)
        if tw>avail>0:size*=avail/tw
    f=ImageFont.truetype(fn,max(6,round(size*s)))
    lay=Image.new('RGBA',frame.size); d=ImageDraw.Draw(lay)
    if L.get('box'):
        bb=d.textbbox((x,y),txt,font=f,anchor=anchor); pad=size*s*.35
        d.rounded_rectangle((bb[0]-pad,bb[1]-pad*.7,bb[2]+pad,bb[3]+pad*.7),radius=pad*.6,fill=L['box'],outline=L.get('box_line'),width=max(1,round(size*.05)))
    d.text((x,y),txt,font=f,anchor=anchor,fill=L.get('color','#f5f0e5'),stroke_width=round(size*s*L.get('stroke_w',.07)),stroke_fill=L.get('stroke','#2b201a'))
    if L.get('rotate'):
        lay=lay.rotate(L['rotate'],center=(x,y),resample=Image.Resampling.BICUBIC)
    if al<1:lay.putalpha(lay.getchannel('A').point(lambda v:round(v*al)))
    frame.alpha_composite(lay)

def draw_layer(frame,sprites,L,local,dur,k,cue='X'):
    """Layer fields (local seconds): appear, disappear, fade, full, x, ground, height, flip,
    pop, bob, bob_speed, squash, wobble, move_x, move_y, move_ease(smooth|linear),
    frames (list of crops, flip-book), fps, phase, key (remove sheet background),
    path ([[x, ground], ...] polyline followed over the shot), scale_end, anchor(centroid)."""
    w,h=frame.size; appear=L.get('appear',0)
    if local<appear or local>=L.get('disappear',1e9):return
    t=local-appear; fade=L.get('fade',0); alpha=1 if fade<=0 else min(1,t/fade)
    if L.get('fade_out') and 'disappear' in L and not ('text' in L or 'counter' in L):alpha*=min(1,max(0,(L['disappear']-local)/L['fade_out']))
    if L.get('line'):draw_line(frame,L,t);return
    if 'text' in L or 'counter' in L:draw_text(frame,L,t,dur);return
    keys=layer_keys(L); spr=sprites[keys[int(t*L.get('fps',8)+L.get('phase',0))%len(keys)]]
    if L.get('full'):
        im=spr.sized((w,h))
    else:
        span=max(1e-3,L.get('disappear',dur)-appear); prog=t/span if L.get('move_ease')=='linear' else smooth(t/span)
        hp=h*L.get('height',.6)*(1+(L.get('scale_end',1)-1)*prog); hp=max(4,int(round(hp/4))*4)
        base=spr.frame(t+L.get('t_off',0),hp,local,cue) if isinstance(spr,Puppet) else spr.faced(hp,L.get('faces'),k,local,cue)
        if L.get('warps'):base=FX(L['warps'],base.width,base.height).apply(base,local,alive=True)  # e.g. legs on a prop
        s=ease_out_back(t/.3) if L.get('pop') else 1
        wave=math.sin(t*L.get('bob_speed',6)+k*1.3); sq=L.get('squash',0)*wave
        sw,sh=max(1,round(base.width*s*(1-sq))),max(1,round(base.height*s*(1+sq)))
        im=base if (sw,sh)==base.size else base.resize((sw,sh),Image.Resampling.BILINEAR)
        if L.get('flip'):im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        ang=L.get('wobble',0)*math.sin(t*L.get('bob_speed',6)*.5+k)
        if abs(ang)>.01:
            pw,ph=im.size;im=im.rotate(ang,resample=Image.Resampling.BILINEAR,expand=True,center=(pw/2,ph))
        if L.get('path'):px,py=along(L['path'],prog)
        else:px,py=L.get('x',.5)+L.get('move_x',0)*prog,L.get('ground',.95)+L.get('move_y',0)*prog
        cx=w*px; bottom=h*py-abs(wave)*L.get('bob',0)*h
        fa=getattr(spr,'cx_frac',.5) if (L.get('frames') or L.get('anchor')=='centroid') else .5
        if L.get('flip'):fa=1-fa
        x,y=round(cx-im.width*fa),round(bottom-im.height)
    if alpha<1:
        im=im.copy();im.putalpha(im.getchannel('A').point(lambda v:round(v*alpha)))
    if L.get('full'):
        if L.get('wipe'):im=wipe_alpha(im,L['wipe'],min(1,t/max(1e-3,L.get('wipe_time',.8))))
        frame.alpha_composite(im)
    else:composite(frame,im,x,y)

class Rig:
    def __init__(self, path):
        self.cfg=json.loads(path.read_text(encoding='utf-8')); root=path.parent
        self.images={k:open_rgba(root/v) for k,v in self.cfg['images'].items()}
        self.w,self.h=self.cfg['size']
    def frame(self,t,mouth,emotion='neutral',gesture=1,seed=0):
        c=self.cfg; im=self.images; out=Image.new('RGBA',(self.w,self.h))
        breath=2*math.sin(t*2.6+seed); sway=math.sin(t*2.1+seed)
        def anchor(k):
            x,y=c['anchors'][k]; return (x,y+breath)
        # Back arm, torso, front arm, then the head and all attached facial layers.
        place(out,im['arm_back'],anchor('arm_back'),c['pivots']['arm_back'],4*sway)
        place(out,im['body'],anchor('body'),c['pivots']['body'])
        pulse=(.5+.5*math.sin(t*3.4+seed))**3
        place(out,im['arm_front'],anchor('arm_front'),c['pivots']['arm_front'],-gesture*(8+28*pulse))
        head=im['head'].copy()
        phase=(t+seed)%3.7; blinking=phase<.105 and t>.15
        eye='eyes_closed' if blinking else ('eyes_'+emotion if 'eyes_'+emotion in im else 'eyes_neutral')
        place(head,im[eye],c['face']['eyes'])
        place(head,im.get('mouth_'+mouth,im['mouth_X']),c['face']['mouth'])
        place(out,head,anchor('head'),c['pivots']['head'],2.8*sway+gesture*1.2*pulse)
        return out

def font(size):
    for candidate in ['DejaVuSans-Bold.ttf','arialbd.ttf','Arial Bold.ttf','Arial.ttf','arial.ttf']:
        try:return ImageFont.truetype(candidate,size)
        except OSError:pass
    return ImageFont.load_default()

def captions(path):
    if not path:return []
    def sec(x):
        h,m,s=x.replace(',','.').split(':');return int(h)*3600+int(m)*60+float(s)
    out=[]
    for b in re.split(r'\n\s*\n',Path(path).read_text(encoding='utf-8-sig').strip()):
        lines=b.splitlines(); j=next((i for i,x in enumerate(lines) if '-->' in x),-1)
        if j>=0:
            a,z=lines[j].split('-->');out.append((sec(a.strip()),sec(z.strip().split()[0]),' '.join(lines[j+1:])))
    return out

def draw_caption(im,text,fill='white'):
    d=ImageDraw.Draw(im); w,h=im.size; f=font(round(h*.038)); words=text.split(); lines=[]; line=''
    for word in words:
        test=(line+' '+word).strip()
        if d.textlength(test,font=f)>w*.85 and line:lines.append(line);line=word
        else:line=test
    if line:lines.append(line)
    for i,l in enumerate(lines):d.text((w/2,h*.94-(len(lines)-1-i)*h*.046),l,font=f,anchor='ms',fill=fill,stroke_width=max(2,round(h*.004)),stroke_fill='#211c1c')

def render(project_path, output, lip=None, cue_path=None, rhubarb='rhubarb', width=None, height=None, fps=None, t0=None, t1=None, video_only=False):
    p=Path(project_path).resolve(); root=p.parent; cfg=json.loads(p.read_text(encoding='utf-8'))
    w,h=width or cfg.get('width',1920),height or cfg.get('height',1080); fps=fps or cfg.get('fps',30)
    if min(w,h,fps)<=0 or w%2 or h%2:raise ValueError('Positive even dimensions and positive fps required')
    audio=(root/cfg['audio']).resolve(); scenes=cfg['scenes']; rigs={}; bgs={}; sprites={}; fxs={}; faces={}
    lip=lip or cfg.get('lip','rms')
    if not scenes or abs(scenes[0]['start'])>1e-6:raise ValueError('Scenes must start at 0')
    for i,s in enumerate(scenes):
        if s['end']<=s['start'] or (i and abs(s['start']-scenes[i-1]['end'])>1e-5):raise ValueError('Scene timeline has gap/overlap')
        for f in [s['background'][6:] if s['background'].startswith('paint:') else s['background']]+[L['image'] for L in s.get('layers',[]) if L.get('image')]:
            if not (root/f).is_file():raise FileNotFoundError(f"{s.get('id',i)}: missing {f}")
    ready=set()
    def prep(i):
        """Load one scene's assets on demand; drop assets no nearby scene uses (long episodes)."""
        if i in ready:return
        s=scenes[i]; bg=s['background']
        if bg not in bgs:bgs[bg]=open_rgba(bg_path(root,bg)).resize((w,h),RES)
        for L in s.get('layers',[]):
            for key in layer_keys(L):
                if key in sprites:continue
                sprites[key]=Puppet(L['puppet'],root,L.get('anim')) if key[0]=='puppet' else Sprite(root/L['image'],list(key[1]) or None,key[2],L.get('key_tol',28),not key[3])
        fxs[i]=FX(s.get('fx'),w,h)
        faces[i]=[Face(f,(w,h),bgs[bg]) for f in s.get('faces',[])]
        for actor in s.get('actors',[]):
            key=actor['rig']
            if key not in rigs:rigs[key]=Rig(root/key)
        ready.add(i)
        keep={scenes[k]['background'] for k in range(max(0,i-1),min(len(scenes),i+3))}
        for k in [k for k in ready if k<i-1]:
            ready.discard(k);fxs.pop(k,None);faces.pop(k,None)
        for b in [b for b in bgs if b not in keep]:bgs.pop(b)
        if len(sprites)>60:
            used={key for k in range(max(0,i-1),min(len(scenes),i+3)) for L in scenes[k].get('layers',[]) for key in layer_keys(L)}
            for key in [key for key in sprites if key not in used]:sprites.pop(key)
    subs=captions(root/cfg['subtitles'] if cfg.get('subtitles') else None)
    grade=make_grade(cfg.get('grade'),w,h); capfill=cfg.get('caption_color','white')
    output=Path(output).resolve();output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        wav=Path(tmp)/'voice.wav';subprocess.run(['ffmpeg','-v','error','-y','-i',str(audio),'-ac','1','-ar','22050','-c:a','pcm_s16le',str(wav)],check=True)
        with wave.open(str(wav)) as f:duration=f.getnframes()/f.getframerate()
        if abs(scenes[-1]['end']-duration)>.12:raise ValueError(f'Scene end {scenes[-1]["end"]:.3f} differs from audio {duration:.3f}; align timeline first')
        lipwav=wav
        if cfg.get('lip_audio'):
            lipwav=Path(tmp)/'lip.wav';subprocess.run(['ffmpeg','-v','error','-y','-i',str((root/cfg['lip_audio']).resolve()),'-ac','1','-ar','22050','-c:a','pcm_s16le',str(lipwav)],check=True)
        src=(root/cfg['lip_audio']) if cfg.get('lip_audio') else audio
        cache=root/f'.cues_{lip}_{src.stem}.json'
        if lip!='cues' and cache.is_file() and cache.stat().st_mtime>src.stat().st_mtime:
            cues=Cues.load(cache)  # analysis is slow (Rhubarb): reuse until the audio changes
        else:
            cues=(Cues.load(cue_path or root/cfg['cues']) if lip=='cues' else rhubarb_cues(lipwav,Path(tmp)/'cues.json',rhubarb,cfg.get('language','es')) if lip=='rhubarb'
                  else spectral_cues(lipwav) if lip=='spectral' else rms_cues(lipwav))
            if lip!='cues':cues.save(cache)
        cues.save(output.with_suffix('.mouth.json'))
        a0=0 if t0 is None else max(0.,t0); a1=duration if t1 is None else min(duration,t1)
        first=math.ceil(a0*fps-1e-6); count=math.ceil(a1*fps-1e-6)-first
        venc=['-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p']
        if video_only:cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-']+venc+[str(output)]
        else:cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-ss',f'{first/fps:.4f}','-t',f'{count/fps:.4f}','-i',str(audio),'-map','0:v:0','-map','1:a:0']+venc+['-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',str(output)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        try:
            j=0
            for i in range(first,first+count):
                t=i/fps
                while j+1<len(scenes) and t>=scenes[j]['end']:j+=1
                def compose(j,t,text_=True):
                    prep(j); s=scenes[j]; local=t-s['start']; progress=max(0,min(1,local/(s['end']-s['start']))); p2=progress**2*(3-2*progress)
                    frame=bgs[s['background']].copy(); dur=s['end']-s['start']; cue=cues.at(t)
                    frame=fxs[j].apply(frame,local)
                    for fc in faces[j]:fc.draw(frame,local,cue)
                    frame=fxs[j].apply(frame,local,alive=True)
                    screen=[]  # text/counters stay fixed on screen (not zoomed) unless "world": true
                    for k,L in enumerate(s.get('layers',[])):
                        if ('text' in L or 'counter' in L) and not L.get('world'):screen.append((k,L));continue
                        draw_layer(frame,sprites,L,local,dur,k,cue)
                    for k,a in enumerate(s.get('actors',[])):
                        rig=rigs[a['rig']]; speaking=a.get('speaker',False) and any(x[0]<=t<x[1] for x in a.get('speak_ranges',[[s['start'],s['end']]]))
                        actor=rig.frame(local,cues.at(t) if speaking else 'X',a.get('emotion','neutral'),a.get('gesture',1),k*.74)
                        if a.get('flip'):actor=actor.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                        scale=h*a.get('height',.75)/rig.h; actor=actor.resize((max(1,round(rig.w*scale)),max(1,round(rig.h*scale))),RES)
                        x=round(w*(a.get('x',.5)+a.get('move_x',0)*p2)-actor.width/2); y=round(h*a.get('ground',.92)-actor.height)
                        composite(frame,actor,x,y)
                    frame=fxs[j].apply(frame,local,front=True)
                    # zoom eases from zoom_start to zoom; focus may pan from focus_x to focus_x_end.
                    z0=s.get('zoom_start',1); zoom=z0+(s.get('zoom',1.04)-z0)*p2
                    sx_=sy_=0.0  # comic beats: punch-in zooms and screen shake
                    for pt_,pa_ in s.get('punch',[]):
                        u_=local-pt_
                        if 0<=u_<.6:zoom*=1+pa_*(min(1,u_/.06) if u_<.06 else math.exp(-(u_-.06)/.16))
                    for st_,sd_,sa_ in s.get('shake',[]):
                        u_=local-st_
                        if 0<=u_<sd_:
                            e_=sa_*(1-u_/sd_); sx_+=e_*math.sin(u_*91.0); sy_+=e_*math.cos(u_*73.0)
                    if sx_ or sy_:zoom=max(zoom,1+2.2*max(abs(sx_),abs(sy_)))
                    if s.get('roll'):  # ship deck: the whole picture rolls gently with the swell (deg, period s)
                        ang_=s['roll'][0]*math.sin(2*math.pi*local/s['roll'][1]+s['roll'][2] if len(s['roll'])>2 else 2*math.pi*local/s['roll'][1])
                        frame=frame.rotate(ang_,resample=Image.Resampling.BICUBIC,center=(w/2,h*.8)); zoom=max(zoom,1+abs(s['roll'][0])*.035)
                    if abs(zoom-1)>1e-4:
                        zw,zh=round(w*zoom),round(h*zoom); frame=frame.resize((zw,zh),Image.Resampling.BICUBIC)
                        fx=s.get('focus_x',.5); fx+=(s.get('focus_x_end',fx)-fx)*p2
                        fy=s.get('focus_y',.5); fy+=(s.get('focus_y_end',fy)-fy)*p2
                        cx=round(min(zw-w,max(0,(zw-w)*fx+sx_*w)));cy=round(min(zh-h,max(0,(zh-h)*fy+sy_*h)));frame=frame.crop((cx,cy,cx+w,cy+h))
                    if text_:
                        for k,L in screen:draw_layer(frame,sprites,L,local,dur,k,cue)
                    if s.get('label'):
                        d=ImageDraw.Draw(frame);f=font(round(h*.034));label=s['label'];tw=d.textlength(label,font=f);d.rounded_rectangle((w*.035,h*.035,w*.035+tw+w*.035,h*.10),radius=8,fill='#263d42');d.text((w*.052,h*.066),label,font=f,fill='#f6e7c7',anchor='lm')
                    return frame
                prep(j); s=scenes[j]; local=t-s['start']; frame=compose(j,t)
                d_=s.get('dissolve',0)  # cross-dissolve from the previous shot
                if d_ and j>0 and local<d_:
                    u_=local/d_; u_=u_*u_*(3-2*u_); frame=Image.blend(compose(j-1,t,False).convert('RGBA'),frame.convert('RGBA'),u_)
                fi_,fo_=s.get('fade_in',0),s.get('fade_out',0)  # from/to black
                if fi_ and local<fi_:frame=Image.blend(Image.new('RGBA',frame.size,'black'),frame.convert('RGBA'),local/fi_)
                if fo_ and s['end']-t<fo_:frame=Image.blend(Image.new('RGBA',frame.size,'black'),frame.convert('RGBA'),max(0,(s['end']-t)/fo_))
                if grade:frame=grade.apply(frame,i)
                sub=next((v for a,b,v in subs if a<=t<b),None)
                if sub:draw_caption(frame,sub,capfill)
                proc.stdin.write(frame.convert('RGB').tobytes())
            proc.stdin.close(); rc=proc.wait()
            if rc:raise RuntimeError(f'FFmpeg exited {rc}')
        except BaseException:
            if proc.stdin and not proc.stdin.closed:proc.stdin.close()
            proc.kill();proc.wait();raise
    print(f'Rendered {output} | {count} frames | {duration:.3f}s | lip={lip}')


def render_parallel(project_path, output, jobs=6, **kw):
    """Split the timeline into chunks at scene boundaries, render them in separate processes
    (video only), then join losslessly and add the audio once. Same pixels as a serial render."""
    import concurrent.futures as cf, os, shutil, sys, time
    p=Path(project_path).resolve(); cfg=json.loads(p.read_text(encoding='utf-8')); sc=cfg['scenes']
    fps=kw.get('fps') or cfg.get('fps',30); total=sc[-1]['end']
    # warm the lip cue cache once so workers do not all run Rhubarb
    render(project_path,Path(output).with_suffix('.warm.mp4'),kw.get('lip'),kw.get('cue_path'),kw.get('rhubarb','rhubarb'),320,180,fps,0,1/fps,True)
    Path(output).with_suffix('.warm.mp4').unlink(missing_ok=True); Path(output).with_suffix('.warm.mouth.json').unlink(missing_ok=True)
    target=total/jobs; cuts=[0.0]; acc=0.0
    for s in sc[:-1]:
        if s['end']-cuts[-1]>=target*.9 and len(cuts)<jobs:cuts.append(s['end'])
    cuts.append(total)
    tmp=Path(output).resolve().parent/(Path(output).stem+'_parts'); tmp.mkdir(exist_ok=True)
    parts=[tmp/f'part{i:03d}.mp4' for i in range(len(cuts)-1)]
    args=lambda i:[sys.executable,'-m','engine.render',str(p),'-o',str(parts[i]),'--t0',repr(cuts[i]),'--t1',repr(cuts[i+1]),'--video-only']+ \
        sum([[f'--{k}',str(v)] for k,v in (('width',kw.get('width')),('height',kw.get('height')),('fps',kw.get('fps')),('lip',kw.get('lip'))) if v],[])
    t_start=time.time(); env=dict(os.environ); root=str(Path(__file__).resolve().parent.parent)
    with cf.ThreadPoolExecutor(jobs) as ex:
        futs=[ex.submit(subprocess.run,args(i),cwd=root,env=env,capture_output=True,text=True) for i in range(len(parts))]
        for i,f in enumerate(futs):
            r=f.result()
            if r.returncode:raise RuntimeError(f'chunk {i} failed:\n{r.stderr[-2000:]}')
    lst=tmp/'list.txt'; lst.write_text(''.join(f"file '{x.as_posix()}'\n" for x in parts),encoding='utf-8')
    audio=(p.parent/cfg['audio']).resolve()
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(lst),'-i',str(audio),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',str(Path(output).resolve())],check=True)
    shutil.rmtree(tmp,ignore_errors=True)
    print(f'Rendered {output} | {len(parts)} chunks in parallel | {time.time()-t_start:.0f}s')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('project');ap.add_argument('-o','--output',required=True);ap.add_argument('--lip',choices=['rms','spectral','rhubarb','cues'],default=None);ap.add_argument('--cues');ap.add_argument('--rhubarb',default='rhubarb');ap.add_argument('--width',type=int);ap.add_argument('--height',type=int);ap.add_argument('--fps',type=int);ap.add_argument('--scenes',help='comma-separated scene ids: render only these, one clip each');ap.add_argument('--jobs',type=int,default=1,help='parallel chunks (long episodes)');ap.add_argument('--t0',type=float);ap.add_argument('--t1',type=float);ap.add_argument('--video-only',action='store_true');a=ap.parse_args()
    if a.scenes:
        cfg=json.loads(Path(a.project).read_text(encoding='utf-8')); want=a.scenes.split(',')
        for s in cfg['scenes']:
            if s.get('id') in want:
                out=Path(a.output); out=out.with_name(f'{out.stem}_{s["id"]}{out.suffix}')
                render(a.project,out,a.lip,a.cues,a.rhubarb,a.width,a.height,a.fps,s['start'],s['end'])
    elif a.jobs>1:
        render_parallel(a.project,a.output,a.jobs,lip=a.lip,cue_path=a.cues,rhubarb=a.rhubarb,width=a.width,height=a.height,fps=a.fps)
    else:
        render(a.project,a.output,a.lip,a.cues,a.rhubarb,a.width,a.height,a.fps,a.t0,a.t1,a.video_only)
