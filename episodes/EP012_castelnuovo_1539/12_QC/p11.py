# leftovers of drafting: drop the "… if False else …" alternatives from the shot list
import re
p='shots12_src.py'; L=open(p,encoding='utf-8').read().split('\n'); out=[]
for l in L:
    if 'name="f_carga") if False else None' in l: continue
    if ' if False else X(' in l: l=l[l.index(' if False else X(')+len(' if False else '):]
    out.append(l)
s='\n'.join(out)
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:90],s.count(a)); s=s.replace(a,b)
sub('under=mass("per", 22, 1, "termopilas", 250, 640, 330, 560, 60, "idle", k=.0001, march="walk") if False else [], ','')
i=s.index('grp("piq", [(560, 1035), (860, 1050), (1160, 1050), (1440, 1035)], "muralla", [282'); j=s.index(' if False else grp("piq", [(760, 900)'); s=s[:i]+s[j+len(' if False else '):]
sub('over=[coins(960, 700, 1, 20, wt(64, "veinte") - .5 - 0, wt(64, "ducados") + .2, 3.2)] if False else None, ','')
sub('mouth={"each": 0} and "shout", ','mouth="shout", ')
i=s.index('[fig(K12("jan", 60), 960, 800, 240'); j=s.index(' if False else fig(K12("jan", 60)'); s=s[:i]+'['+s[j+len(' if False else '):]
i=s.index('[fig("tapia", 960, 1010, 560, 88, "talk", look="cam"), fig(K12("ven", 4), 520'); j=s.index(' if False else [fig(K12("civ", 10)'); s=s[:i]+s[j+len(' if False else '):]
sub("'han inflado' if False else 'inflado'","'inflado'"); sub('fig("dux", [0][0] + 560,','fig("dux", 560,'); sub('under=[lambda pen, t, D: None], ',''); sub(', lambda pen, t, D: None]',']'); sub('"idle", 2, k=1.0, route=None)','"idle", 2, k=1.0)'); sub('brow="sad", beard=None, name="p_testimonio"','brow="sad", name="p_testimonio"'); sub('"idle", wp=None, post=None)]','"idle", wp=None)]')
assert 'if False' not in s; open(p,'w',encoding='utf-8',newline='').write(s)
# marble Leonidas for the statue shot
p='cast12.py'; s=open(p,encoding='utf-8').read(); a='WP = {"sarmiento"'; assert s.count(a)==1
s=s.replace(a,'_m = (214, 210, 200); N["leonidas_b"] = S(age=40, skin=_m, hair=_m, hat=("corinthian", _m, _m), torso="cuirass", legs="bare", c1=_m, c4=_m, gcol=_m, greaves=True, cloak=_m, lining=(180, 176, 168), sleeve="bare", shoe=_m, beard=None, belt=_m, build=1.14); ER12["leonidas_b"] = (-500, 2100)\n'+a); open(p,'w',encoding='utf-8',newline='').write(s)
