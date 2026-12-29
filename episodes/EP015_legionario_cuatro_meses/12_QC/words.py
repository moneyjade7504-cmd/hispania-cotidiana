import sys; sys.argv=['x','list']; sys.path.insert(0,'.')
import wordtime; o=wordtime.t_of; bad=[]
def t(n,w,occ=1):
    try: return o(n,w,occ)
    except KeyError as e: bad.append((n,w,occ)); return o(n,"",1) if False else 0.0
wordtime.t_of=t
try: import ep15
except Exception as e: import traceback; traceback.print_exc(limit=-2)
print(bad)
