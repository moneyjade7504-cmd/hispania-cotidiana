import sys; sys.path.insert(0,'.')
from PIL import Image
from ink import Pen
from cast12 import *
from act3 import Fig
L=[(k,k) for k in N]+[(K12(k,i),k) for k in KERA for i in (0,1)]
n=13; im=Image.new("RGB",(n*200,((len(L)+n-1)//n)*330),(216,206,180))
for i,(w,k) in enumerate(L):
    p=Pen((200,330)); Fig(w,100,310,230,[78,55,110][i%3],"idle",look="cam").draw(p,1,3,"day"); q=p.result(); im.paste(q,(i%n*200,i//n*330),q)
im.save("qc/cast12.jpg",quality=88); print(len(L))
