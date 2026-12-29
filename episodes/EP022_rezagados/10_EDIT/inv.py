import sys; sys.argv=['x','list']; sys.path.insert(0,'.')
import re
src=open('ep17.py',encoding='utf-8').read(); k=src.index('S.clear(); YEARS.clear()'); g={'__name__':'t','__file__':__import__('os').path.abspath('ep17.py')}
try: exec(compile(src[:k],'h','exec'),g)
except Exception as x: print('ERR',x)
import cast12, act3, cast11
print('KIND', cast12.KERA)
print('CAST', ' '.join(f"{k}{list(cast11.ERA[k]) if k in cast11.ERA else ''}" for k in act3.CASTX if not k[-2:].isdigit()))
print('ACT', ' '.join(sorted(act3.ACT)))
import stage; print('PLATES', ' '.join(sorted(stage.BG)))
import roma3; print('SH', {k:(v.get('h'),v.get('w')) for k,v in roma3.SHIELDS.items()})
import inspect
print('DSL', ' '.join(sorted(n for n,v in g.items() if inspect.isfunction(v) and v.__module__ in('t','builtins',None))))
