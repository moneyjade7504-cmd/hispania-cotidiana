import sys; sys.path.insert(0,'.')
from multiprocessing import Pool
from PIL import Image, ImageDraw
def one(a):
    import cast16, gym16
    from act3 import Fig
    from cast16 import K12
    from ink import Pen
    i,(w,act,t,kw)=a; w=K12(*w) if isinstance(w,tuple) else w; p=Pen((300,430)); f=Fig(w,150,400,310,84,act,**dict(dict(look='cam'),**kw)); f.key='day'; f.draw(p,t,6); im=Image.new('RGBA',(300,430),(206,190,150,255)); im.alpha_composite(p.result()); ImageDraw.Draw(im).text((6,4),w+' '+act,fill=(90,20,20)); return i,im.convert('RGB')
if __name__=='__main__':
    import cast16
    L=[(n,'idle',1.0,{}) for n in cast16.N]+[((k,i),'idle',1.0,{}) for k in ('lan','holc','fla','mot','sit','del','ita','val','ale','bor','irl','h00','inf92','agot') for i in (0,1)]+[('hallador','halla',2.4,{}),('hallador','halla',.7,{}),(('mot',2),'exige',1,{}),(('mot',4),'lleva',1,dict(item='arcon')),(('mot',5),'lleva',1,dict(item='rollo')),('bobadilla','talk',1,{}),('fraile','lleva',1,dict(item='tabla16')),(('sit',4),'frio',1,{})]
    with Pool(8) as p: R=dict(p.map(one,list(enumerate(L)),chunksize=4))
    c=13; sh=Image.new('RGB',(300*c,430*((len(L)+c-1)//c)))
    for i,im in R.items(): sh.paste(im,(i%c*300,i//c*430))
    sh.resize((sh.width//2,sh.height//2),Image.LANCZOS).save('qc/cast16.jpg',quality=88)
