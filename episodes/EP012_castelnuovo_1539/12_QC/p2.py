p='fig3.py'; s=open(p,encoding='utf-8').read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:80],s.count(a)); s=s.replace(a,b)
# mitre as a pointed volume
i=s.index("        rig.begin(dep + .004); f1 = [E(.46, -.44, .70)"); j=s.index('    elif k == "papal"')
s=s[:i]+'''        rig.begin(dep + .004); s_ = L([ring(.64, .51, .45, -.01), ring(.90, .50, .46, -.01), ring(1.18, .34, .41, -.01), ring(1.46, .15, .22, -.01), ring(1.66, .03, .03, -.01)], c); s_.patch(0, 360, .0, .14, c2 or GOLD, out=1.03, n=24); [s_.patch(a - 9, a + 9, .12, .96, c2 or GOLD, out=1.02, n=1) for a in (0, 180)]; [s_.line([(a, .1), (a, .95)], mixc(c, BLACK, .3), lw) for a in (90, 270)]
'''+s[j:]
# janissary cap: one piece when seen from behind
sub("rig.begin(dep + (.05 if bk else -.03)); rig.loft(rr[2:], c, own=False, n=16, k=3, caps=(False, True)); rig.begin(dep + (.051 if bk else .004)); rig.loft(rr[:4], c, own=False, n=18, k=3, caps=(False, False))",
    "rig.begin(dep + (.05 if bk else -.03)); rig.loft(rr if bk else rr[2:], c, own=False, n=18, k=3, caps=(False, True)); rig.begin(dep + .004); rig.loft(rr[:4], c, own=False, n=18, k=3, caps=(False, False)) if not bk else None")
# plumes lean to one side so they also read from the front
sub("if c2: _plume(rig, E(-.42, .10, .80), F.u, -F.f, c2","if c2: _plume(rig, E(-.36, .22, .80), F.u, unit(-F.f * .8 + F.l * .6), c2")
sub("if c2: _plume(rig, E(-.10, .52, .88), F.u, -F.f, c2","if c2: _plume(rig, E(-.10, .52, .88), F.u, unit(-F.f * .7 + F.l * .7), c2")
open(p,'w',encoding='utf-8',newline='').write(s)
