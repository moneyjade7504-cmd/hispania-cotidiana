import re
p='shots13_src.py'; L=open(p,encoding='utf-8').read().split('\n'); out=[]
for l in L:      # drop drafting alternatives
    while ' if False else X(' in l: l=l[l.index(' if False else X(')+len(' if False else '):]
    out.append(l)
s='\n'.join(out)
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:90],s.count(a)); s=s.replace(a,b)
sub('fig("londono13", 1430, 1005, 560, 128, "idle", look=140, wp=None) if False else ','')
sub('{"a": 0}["a"] + 10','10'); sub('"campo_turco@bluehour" if False else ',''); sub('"gallego" if False else ',''); sub(' + [fig("carlos36x", 1660, 985, 10, 90, "idle")][:0]','')
sub('[fig("mozo_b", 820, 1030, 530, 300, "idle", wp=None), fig("mozo_b", 1180, 1030, 10, 90, "idle")][:1]','[fig("mozo_b", 820, 1030, 530, 300, "idle", wp=None)]')
assert 'if False' not in s, [l[:120] for l in s.split('\n') if 'if False' in l]
open(p,'w',encoding='utf-8',newline='').write(s)
p='world13.py'; s=open(p,encoding='utf-8').read(); sub('60, haze=9000); fn(S, pen)','60, haze=9000); S.foot = 0.0; fn(S, pen)')
i=s.index("            P += [K(-a_[2]"); j=s.index("            for i in range(n - 1, -1, -1)"); s=s[:i]+s[j:]; open(p,'w',encoding='utf-8',newline='').write(s)
# Spanish infantry of 1525 for Pavía
p='cast13.py'; s=open(p,encoding='utf-8').read()
sub('"fr03": (1490, 1530),','"fr03": (1490, 1530), "piquero25": (1516, 1535),')
sub('    elif kind == "fr03":','    elif kind == "piquero25": sp, w = S(**q, hat=r.choice([("celada", STEEL, RED), ("celada", (158, 162, 172)), ("bonnet", (120, 40, 40), WHITE)]), torso="breast", cross=RED, c1=r.choice([(150, 44, 38), (120, 84, 54), (84, 94, 66)]), c2=(96, 70, 48), c3=(226, 200, 140), collar=WHITE, hose=hs), "pike"\n    elif kind == "fr03":')
open(p,'w',encoding='utf-8',newline='').write(s)
