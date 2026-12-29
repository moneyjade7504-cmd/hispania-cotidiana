import sys,time,cProfile,pstats,io; names=sys.argv[1].split(','); sys.argv=['x','list']; sys.path.insert(0,'.')
from ep16 import SC, frame
for n in names:
    s=next(s for s in SC if s['name']==n); frame(s,s['D']*.5); t=time.time()
    for i in range(4): frame(s,s['D']*.5+i/24)
    print(n,round((time.time()-t)/4,2),'s/frame')
s=next(s for s in SC if s['name']==names[0]); p=cProfile.Profile(); p.enable()
for i in range(4): frame(s,s['D']*.4+i/24)
p.disable(); o=io.StringIO(); pstats.Stats(p,stream=o).sort_stats('tottime').print_stats(22); print('\n'.join(l[:150] for l in o.getvalue().split('\n')[4:]))
