import sys,os; sys.argv=['x','list']; sys.path.insert(0,'.')
from ep16 import SC,BUILD
import b01
ok=[s for s in SC if os.path.exists(os.path.join(BUILD,s['id']+'.mp4')) and b01.seg_ok(os.path.join(BUILD,s['id']+'.mp4'),s['f1']-s['f0'])]
print(len(ok),len(SC),sum(s['f1']-s['f0'] for s in ok),SC[-1]['f1'])
