p='fig3.py'; s=open(p,encoding='utf-8').read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:80],s.count(a)); s=s.replace(a,b)
i=s.index("            q = i / 4; kn = clamp(q * 1.15);"); j=s.index("            sf = abs(float(np.dot(kR - kL, G.f)))")
s=s[:i]+'''            q = i / 4; mv_ = mid - hip0; mv_ = mv_ - G.u * float(np.dot(mv_, G.u)); ax = top + mv_ * q * follow * min(1, drop / .24) - G.u * drop * q
'''+s[j:]
open(p,'w',encoding='utf-8',newline='').write(s)
p='act3.py'; s=open(p,encoding='utf-8').read()
sub("(0, .015 + .055 * dn, 0)","(0, .010 + .030 * dn, 0)"); sub("R=(.135, -.06, .925), rd=(.1, .9, .15)","R=(.13, -.085, .945), rd=(.1, .9, .12)"); sub("R=(.22, -.10 + .05 * u, .88 + .03","R=(.20, -.21 + .04 * u, .86 + .03")
open(p,'w',encoding='utf-8',newline='').write(s)
