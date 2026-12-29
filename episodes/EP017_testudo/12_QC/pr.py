import sys; sys.argv=["x","list"]; sys.path.insert(0,'.')
from ep17 import *
for n,(y,z,yc,zc) in WALL17.items():
    for x in (6.5,15,20): print(n,x,[round(v) for v in at3(n,x,y,z)],round(at3(n,x,yc,zc)[1]))
import cast17
for i in range(12): K12("l36",i); print(i,cast12.CASTX["l36_%02d"%i]["hat"] if hasattr(cast12,"CASTX") else cast17.CASTX["l36_%02d"%i]["hat"])
print({k:round(v["h"],2) for k,v in R3_.SHIELDS.items() if k in("s36","s69f","franco","biz","g1","riot","s150")})
