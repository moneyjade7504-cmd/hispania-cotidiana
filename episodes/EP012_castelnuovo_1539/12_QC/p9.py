p='world12.py'; s=open(p,encoding='utf-8').read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:80],s.count(a)); s=s.replace(a,b)
sub("        y = 46;","        y = 46; S.foot = 16;")
sub("        W_ = [(-90, -34, 0)","        S.foot = 0; W_ = [(-90, -34, 0)")
sub("        for (a, b, sd) in (((-18, 150), (34, 150), 1),):","        S.foot = 16\n        for (a, b, sd) in (((-18, 150), (34, 150), 1),):")
open(p,'w',encoding='utf-8',newline='').write(s)
