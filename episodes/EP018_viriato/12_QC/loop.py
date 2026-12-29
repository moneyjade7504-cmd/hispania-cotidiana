"""find every missing word / bad call in the shot files at once: run the shot lines one by one"""
import re,sys,traceback
src=open('ep18.py',encoding='utf-8').read(); k=src.index('S.clear(); YEARS.clear()'); head=src[:k]; e=src.index('SHOTS = S\n',k); body=src[k:e]
sys.argv=['x','list']; g={'__name__':'t','__file__':__import__('os').path.abspath('ep18.py')}; exec(compile(head,'head','exec'),g)
import ast
T=ast.parse(body); n=0; L=body.split('\n')
for st in T.body:
    try: exec(compile(ast.Module([st],[]),'b','exec'),g)
    except Exception as x: n+=1; m=re.search(r'name="(\w+)"',ast.get_source_segment(body,st) or ''); print(m and m.group(1),type(x).__name__,str(x)[:150])
print('errors',n)
