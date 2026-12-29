import sys, math
from ink import Pen, SS, W, H
import act3, gym15, gym16, gym17, things3, cast17
from things3 import Rider3
from act3 import Fig
K = cast17.K12
def page(rows, out, h=240):
    pen = Pen(); pen.poly([(0,0),(W,0),(W,H),(0,H)], fill=(222,206,170), outline=None, w=0)
    for r,row in enumerate(rows):
        for i,(w,ps,a) in enumerate(row): Fig(w, 90+i*(1800/max(1,len(row)-1+.01)) if len(row)>1 else 900, 300+r*345, h, ps, a, look="cam").draw(pen,.6,5,"day")
    pen.img.resize((1600,900)).convert('RGB').save(out)
n=list(cast17.N); page([[(w,86,"idle") for w in n[a:a+13]] for a in (0,13,26)],'qc/c17a.png')
page([[(K(k,i),86,"idle") for k in ks for i in range(3)] for ks in (("l36","l36m","par","cata"),("l69","l69v","l293","sam"),("gal","mac","l230","biz"))],'qc/c17b.png')
page([[(K(k,i),80,"idle") for k in ks for i in range(3)] for ks in (("per","fra","and","pol"),("man","civr","juv","cv36"))],'qc/c17c.png',300)
pen = Pen(); pen.poly([(0,0),(W,0),(W,H),(0,H)], fill=(222,206,170), outline=None, w=0)
Rider3(K("cata",0),300,520,330,60,"gallop",bard=(186,148,86),coat="bay",look="cam").draw(pen,.3,5,"day")
Rider3(K("cata",1),900,520,330,84,"gallop",bard=(150,154,166),coat="black",look="cam").draw(pen,.4,5,"day")
Rider3(K("par",0),1500,520,330,60,"gallop",wp=None,ract="arco",at=.5,look="cam",cloth=(60,96,120)).draw(pen,.4,5,"day")
for i,tw in enumerate((90,130,-120,-90)): Rider3(K("par",1+i),260+i*460,1040,320,(215,215,325,300)[i],"gallop",wp=None,ract="arco",at=.5,twist=tw,look="cam",coat=("bay","white","chestnut","grey")[i]).draw(pen,.4,5,"day")
pen.img.resize((1600,900)).convert('RGB').save('qc/c17d.png')
