from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageOps
import math,io,subprocess,sys,random
import cairosvg
import numpy as np
import cv2
P=Path(__file__).resolve().parent
W,H=1920,1080
# Art reference is 1162x694; crop without changing proportions.
base=Image.open(P/'background.jpg').convert('RGB')
# Retain full character area; source has a shallow, deliberately soft rear wall.
# Keep the original ink/texture but gently compress harsh background saturation.
bg=np.array(base.crop((0,20,1162,674)))
bg=cv2.bilateralFilter(bg,5,17,17)
base=Image.fromarray(bg).resize((W,H),Image.Resampling.LANCZOS).convert('RGBA')
# Shared grade, plus local hearth illumination for the character.
# The brighter side faces the stove at frame left; ambient shadows are warm-neutral.
xx=np.linspace(0,1162,W,dtype=np.float32)[None,:]
yy=np.linspace(20,674,H,dtype=np.float32)[:,None]
heat=np.exp(-((xx-680)/380)**2-((yy-330)/420)**2)
shadefield=np.clip((xx-790)/300,0,1)*.09
# Stable fine texture, not frame-to-frame noise.
rng=np.random.default_rng(37)
grain=rng.normal(0,1.1,(H,W)).astype(np.float32)
gain=np.stack([1+heat*.045-shadefield,1+heat*.018-shadefield,1-heat*.055-shadefield],axis=-1)
# One restrained grade for the composite; keeps skin and masonry in the same light.
grade=[]
for mul,off in [(1.015,0),(1.0,0),(.97,2)]:
 grade.extend([max(0,min(255,round((v-128)*.97*mul+128+off))) for v in range(256)])
ink='#49382c'; skin='#e8c299'; shade='#cba57f'; cloth='#9a9b80'; fold='#747965'; apron='#9d704b'; leather='#775638'; hair='#654832'

def svg(t):
 a=2*math.pi*t/1.40; b=2.4*math.sin(a); dx=3.2*math.sin(a+.5)
 # Hand follows an ellipse; spoon tip remains inside the terracotta pot.
 hx=778+15*math.sin(a); hy=302+9*math.cos(a); ex=861+9*math.sin(a+.5); ey=320+7*math.cos(a)
 sx=930+dx; sy=251+b; tipx=675+26*math.sin(a); tipy=326+3*math.cos(a)
 # Upper body drawn in one clean vector design, with a single ink palette.
 return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 20 1162 654">
 <defs><radialGradient id="sh"><stop stop-color="#493321" stop-opacity=".28"/><stop offset="1" stop-color="#493321" stop-opacity="0"/></radialGradient><linearGradient id="linen" x1="0" x2="1" y1="0" y2=".5"><stop stop-color="#b1b19a"/><stop offset="1" stop-color="#858c76"/></linearGradient><linearGradient id="fire" x1="0" x2="0" y1="1" y2="0"><stop stop-color="#f9be56" stop-opacity=".7"/><stop offset="1" stop-color="#e89539" stop-opacity=".04"/></linearGradient></defs>
 <g stroke-linecap="round" stroke-linejoin="round">
 <ellipse cx="952" cy="643" rx="105" ry="20" fill="url(#sh)"/>
 <!-- Rear and near legs: same skin palette with modest depth shading -->
 <g stroke="{ink}" stroke-width="3.1">
 <path d="M965 442 Q973 487 987 538 L1010 614 L990 620 Q977 587 960 547 Q944 503 940 446 Z" fill="{shade}"/>
 <path d="M916 443 L942 447 Q939 496 932 540 L920 619 L897 619 L904 539 Q905 490 916 443 Z" fill="{skin}"/>
 <path d="M897 615 Q888 622 876 628 L871 637 Q890 642 921 637 L923 618 Z" fill="{skin}"/>
 <path d="M989 614 Q984 622 970 628 L966 637 Q986 641 1015 636 L1014 619 Z" fill="{shade}"/>
 <path d="M871 635 Q893 639 921 634 L922 640 Q895 646 872 640Z M966 635 Q989 639 1015 634 L1015 640 Q989 645 966 640Z" fill="{leather}"/>
 <path d="M892 622 L903 636 L910 635 L899 617Z M902 612 L921 614 L920 620 L901 618Z M981 622 L991 636 L999 635 L988 618Z M990 612 L1013 615 L1013 621 L991 618Z" fill="{leather}" stroke-width="2"/>
 </g>
 <g transform="translate({dx:.3f} {b:.3f})" stroke="{ink}" stroke-width="3.1">
 <!-- far arm behind tunic -->
 <path d="M973 267 Q984 265 989 277 L1005 329 Q1009 339 1000 347 L977 370 L964 356 L985 333 L968 294Z" fill="{shade}"/>
 <path d="M977 354 Q965 351 959 357 L954 367 Q957 375 969 374 L980 366Z" fill="{skin}"/>
 <!-- neck -->
 <path d="M924 177 L951 177 L958 222 Q944 233 924 219Z" fill="{skin}"/>
 <!-- garment: coherent shape and fabric -->
 <path d="M925 218 Q940 229 958 217 Q980 226 986 242 L999 283 L979 292 L968 282 Q968 334 973 374 L988 458 Q950 468 897 458 L909 373 L911 288 L889 279 L900 242 Q908 226 925 218Z" fill="url(#linen)"/>
 <path d="M958 221 Q977 232 986 252 L997 280 L980 289 L967 277 L965 369 L982 453 L967 457 L949 369 Q953 320 951 276Z" fill="{fold}" stroke="none" opacity=".55"/>
 <path d="M925 218 Q934 233 942 234 Q951 228 958 217 M909 287 Q907 259 918 243 M967 278 Q966 253 960 242" fill="none" stroke-width="2.4"/>
 <path d="M917 389 Q918 422 909 447 M939 395 L936 448 M961 388 Q966 425 975 449" fill="none" stroke="#747965" stroke-width="1.7"/>
 <!-- Work apron: muted brown fabric, neck strap and tied waist. -->
 <path d="M922 219 Q931 224 935 232 L944 252 L936 258 L925 238 L914 229Z" fill="#886344" stroke-width="2.2"/>
 <path d="M910 252 Q928 248 946 254 L950 366 L964 442 Q934 452 899 442 L908 369Z" fill="{apron}" stroke-width="2.8"/>
 <path d="M939 254 L946 255 L950 366 L963 442 L949 445 L934 366Z" fill="#795b42" opacity=".55" stroke="none"/>
 <path d="M917 265 L941 266 M917 386 Q914 412 910 434 M934 386 L936 437 M904 438 Q933 445 960 438" stroke="#c09a70" stroke-width="1.6" fill="none" opacity=".85"/>
 <path d="M907 369 Q939 374 973 369 L975 381 Q939 386 906 380Z" fill="#806044"/>
 <path d="M968 371 Q982 360 987 366 Q990 373 974 376 Q989 376 991 385 Q984 389 971 380" fill="#9d704b" stroke-width="2"/>

 <rect x="932" y="371" width="15" height="10" rx="1.7" fill="#bca178" stroke-width="2"/><rect x="936" y="374" width="7" height="4" fill="{leather}" stroke="none"/>
 <path d="M951 381 Q952 402 947 417 L956 419 Q963 400 959 382Z" fill="{leather}" stroke-width="2"/>
 </g>
 <!-- Angular profile: vector, no low-resolution pasted head -->
 <g transform="translate({dx:.3f} {b:.3f}) rotate({1.6*math.sin(a+.2):.3f} 943 192)" stroke="{ink}" stroke-width="3.1">
 <path d="M903 114 Q915 103 943 104 Q970 104 982 122 L980 155 Q978 174 961 183 L951 183 L924 181 L898 181 L898 160 L886 157 L898 142 L900 126Z" fill="{skin}"/>
 <path d="M959 118 Q973 128 973 145 L973 164 Q967 176 955 178 L950 181 L944 181 L945 176 L951 163 L954 141Z" fill="{shade}" stroke="none"/>
 <path d="M897 132 L894 119 Q893 104 911 98 Q932 89 954 94 L970 94 L981 101 L987 101 L982 113 Q988 139 977 157 L965 164 L957 153 L957 134 L948 134 L948 117 L913 117 L910 126 L899 126Z" fill="{hair}"/>
 <path d="M901 110 Q915 101 937 103 L966 103 M952 113 L974 112" stroke="#87674b" stroke-width="2" fill="none"/>
 <path d="M956 147 Q965 140 968 148 Q970 159 961 163 L956 160Z" fill="{skin}" stroke-width="2.2"/>
 <path d="M961 150 Q965 149 964 155" fill="none" stroke-width="1.5"/>
 <path d="M904 128 L920 128" fill="none" stroke-width="2.3"/>
 {('<path d="M904 139 L916 139" stroke-width="2"/>' if (t%3.7)>3.56 else '<path d="M904 133 L918 133 L918 147 L904 147Z" fill="#eee1c9" stroke-width="1.6"/><path d="M905 134 L911 134 L911 146 L905 146Z" fill="#49362a" stroke="none"/>')}
 <path d="M900 170 Q908 169 916 170" fill="none" stroke-width="1.9"/>
 </g>
 <!-- Spoon with stable contact and no isolated joint seams -->
 <path d="M{tipx:.2f} {tipy:.2f} L{hx+13:.2f} {hy-5:.2f}" stroke="{ink}" stroke-width="8"/><path d="M{tipx:.2f} {tipy:.2f} L{hx+13:.2f} {hy-5:.2f}" stroke="#ad8053" stroke-width="4.5"/>
 <!-- Near arm, continuous outer silhouette and a subtle inner shadow -->
 <path d="M{sx:.2f} {sy+25:.2f} Q{sx-6:.2f} {sy+36:.2f} {ex:.2f} {ey:.2f} Q{ex-4:.2f} {ey+5:.2f} {ex-12:.2f} {ey+2:.2f} L{hx:.2f} {hy+10:.2f} L{hx+5:.2f} {hy-7:.2f} L{ex-2:.2f} {ey-17:.2f} L{sx-14:.2f} {sy+10:.2f}Z" fill="{skin}" stroke="{ink}" stroke-width="3.1"/>
 <path d="M{sx-4:.2f} {sy+28:.2f} L{ex-8:.2f} {ey-3:.2f} L{hx+9:.2f} {hy+6:.2f}" fill="none" stroke="{shade}" stroke-width="3.4"/>
 <path d="M{sx-13:.2f} {sy-12:.2f} Q{sx+2:.2f} {sy-12:.2f} {sx+11:.2f} {sy+6:.2f} L{sx-4:.2f} {sy+32:.2f} L{sx-28:.2f} {sy+20:.2f} Q{sx-22:.2f} {sy-2:.2f} {sx-13:.2f} {sy-12:.2f}Z" fill="{cloth}" stroke="{ink}" stroke-width="3.1"/>
 <g transform="translate({hx:.2f} {hy:.2f}) rotate(-18)" fill="{skin}" stroke="{ink}" stroke-width="2.3"><path d="M-9 -7 Q-15 -2 -11 7 Q-8 12 0 10 L9 7 Q13 4 10 -2 L6 -7 Q2 -10 -3 -6 L-5 -4Z"/><path d="M-3 -6 Q3 -1 8 0 M-5 1 L3 5" fill="none" stroke-width="1.35"/></g>
 <!-- Pot edge over spoon tip, follows source rim -->
 <path d="M604 321 Q666 341 730 321" stroke="#6e432d" stroke-width="2.8" fill="none" opacity=".82"/>
 </g></svg>'''

def frame(t):
 im=base.copy()
 # mild steam, no high-contrast white strokes
 layer=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(layer); sc=W/1162
 for x0,y0 in [(672,319),(345,270)]:
  for k in range(3):
   p=(t*.42+k/3)%1; alpha=int(48*math.sin(math.pi*p)); pts=[((x0+12*(k-1)+6*math.sin(j*.11+t*2+k))*sc,(y0-20-65*p-j)*sc) for j in range(26)]; d.line(pts,fill=(253,244,222,alpha),width=5)
 # subtle flicker in existing hearth only
 for k in range(4):
  xx=(260+38*k)*sc; yy=(425-20)*sc; hh=(7+5*math.sin(t*10+k*2))*sc
  d.ellipse((xx-7*sc,yy-hh,xx+7*sc,yy+3*sc),fill=(255,181,68,30))
 im=Image.alpha_composite(im,layer.filter(ImageFilter.GaussianBlur(4)))
 # vector draw at native 1080p; antialias supplied by Cairo
 fg=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg(t).encode()))).convert('RGBA')
 # Apply local lighting only to occupied pixels, preserving clean edges.
 bounds=fg.getbbox()
 if bounds:
  l,u,r,b=bounds; z=np.array(fg.crop(bounds)); rgb=z[:,:,:3].astype(np.float32)
  rgb=rgb*gain[u:b,l:r]+grain[u:b,l:r,None]
  z[:,:,:3]=np.clip(rgb,0,255).astype(np.uint8)
  fg.paste(Image.fromarray(z), (l,u))
 return Image.alpha_composite(im,fg).convert('RGB').point(grade)
if __name__=='__main__':
 frame(.7).save(P/'PREVIEW.png'); (P/'CHARACTER_RIG.svg').write_text(svg(.7),encoding='utf-8')
 if '--preview' in sys.argv: sys.exit(0)
 cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(P/'COOKING_DEMO_V4.mp4')]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for i in range(120): p.stdin.write(frame(i/30).tobytes())
 p.stdin.close(); assert p.wait()==0
