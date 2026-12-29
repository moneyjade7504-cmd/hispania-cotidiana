import sys,cProfile,pstats,io; n=sys.argv[1]; sys.argv=['x','list']; sys.path.insert(0,'.')
from ep16 import SC, frame
s=next(s for s in SC if s['name']==n); frame(s,s['D']*.5); p=cProfile.Profile(); p.enable()
for i in range(4): frame(s,s['D']*.4+i/24)
p.disable(); o=io.StringIO(); st=pstats.Stats(p,stream=o).sort_stats('tottime'); st.print_stats(8); st.print_callers("resize|crop|convert"); print('\n'.join(l[:170] for l in o.getvalue().split('\n') if l.strip())[:6000])
