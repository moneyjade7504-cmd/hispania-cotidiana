p='shots13_src.py'; s=open(p,encoding='utf-8').read(); L=s.split('\n')
i=[k for k,l in enumerate(L) if 'name="e_calculos"' in l]; assert len(i)==1
L[i[0]]='X(L1(81), RC, "despacho", [tbl(960, 1030, 600, .9), fig("smayor_c", 960, 1000, 600, 88, "write", look=None)], cam=C("medium", "push", None, (.5, .62)), name="e_calculos")'
s='\n'.join(L)
def sub(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
sub('powderhorn(1500, 520, 100)','powderhorn(1500, 300, 110)'); sub('lab(1500, 690, "la pólvora"','lab(1500, 450, "la pólvora"')
i=s.index('name="r_no"'); j=s.rindex('cam=C("full", None, None, (.5, .5))',0,i); s=s[:j]+'under=mass("vil", 8, 2, "pueblo", 420, 1500, 690, 730, 90, "idle", k=.9), '+s[j:]
open(p,'w',encoding='utf-8',newline='').write(s); print('ok')
