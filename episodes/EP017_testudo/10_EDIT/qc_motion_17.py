"""motion strips: 8 moments of each named shot. argv: names,comma  out"""
import sys; A=sys.argv[:]; sys.argv=["x","list"]; sys.path.insert(0,".")
from multiprocessing import Pool
from PIL import Image, ImageDraw
NM=A[1].split(",")
def job(a):
    from ep17 import SC, frame
    n,k=a; s=next(s for s in SC if s["name"]==n); return a, frame(s, s["D"]*(k+.15)/8.3).resize((300,169))
if __name__=="__main__":
    with Pool(3) as p: R=dict(p.map(job,[(n,k) for n in NM for k in range(8)],chunksize=8))
    im=Image.new("RGB",(2400,169*len(NM)))
    for r,n in enumerate(NM):
        for k in range(8): im.paste(R[(n,k)],(k*300,r*169))
        ImageDraw.Draw(im).text((4,r*169+3),n,fill=(255,255,0))
    im.save(f"qc/{A[2]}.jpg",quality=85)
