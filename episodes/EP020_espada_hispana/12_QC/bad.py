import sys,os; sys.argv=['x','list']; sys.path.insert(0,'.')
from ep20 import SC,BUILD
import b01
from PIL import Image
bad=[s for s in SC if not b01.seg_ok(os.path.join(BUILD,s['id']+'.mp4'),s['f1']-s['f0'])]
print([(s['id'],s['name'],round(s['D'],2)) for s in bad])
import traceback
from ep20 import frame,FPS
for s in bad:
    for i in range(0,s['f1']-s['f0'],2):
        try: frame(s,i/FPS)
        except Exception: print(s['name'],i/FPS); traceback.print_exc(limit=-5); break
