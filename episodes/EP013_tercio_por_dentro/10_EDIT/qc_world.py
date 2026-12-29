import sys, time, os; sys.path.insert(0,'.')
from multiprocessing import Pool
from PIL import Image
def one(n):
    import stage
    t=time.time()
    try: im=stage.BG[n](1.0).convert("RGB").resize((640,360),Image.LANCZOS); return n, im, round(time.time()-t,1)
    except Exception as e: import traceback; return n, None, traceback.format_exc()[-500:]
if __name__=="__main__":
    import world12, world13
    names=sys.argv[1].split(",") if len(sys.argv)>1 else list(world13.table())+list(world13.IND)+["estudio13"]
    with Pool(8) as p: R=p.map(one,names,chunksize=1)
    from PIL import ImageDraw
    c=3; sh=Image.new("RGB",(640*c,360*((len(R)+c-1)//c)))
    for i,(n,im,t) in enumerate(R):
        if im is None: print(n,t); continue
        ImageDraw.Draw(im).text((6,4),n,fill=(255,255,0)); sh.paste(im,(i%c*640,i//c*360))
    sh.save("qc/world.jpg",quality=86); print([(n,t) for n,_,t in R][:40])
