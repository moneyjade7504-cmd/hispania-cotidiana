def patch(p, subs):
    s=open(p,encoding='utf-8').read()
    for a,b,*n in subs:
        n=n[0] if n else 1; assert s.count(a)==n,(p,a[:90],s.count(a)); s=s.replace(a,b)
    open(p,'w',encoding='utf-8',newline='').write(s)
patch('world12.py',[
 ('def p_muralla(dmg=0.0, breach=False, name="muralla"):','def p_muralla(dmg=0.0, breach=False, name="muralla", tw=36, th_=16):'),
 ('S.tower(36, 0, 25, 6, 16, dmg=.85 if dmg >= .6 else 0, seed=193)','S.tower(tw, 0, 25, 6, th_, dmg=.85 if dmg >= .6 else 0, seed=193, flag=((240, 236, 226), "aspa") if tw < 30 and dmg < .5 else None)'),
 ('S.rubble(36, 0, 20, 8, 7, 80, 7)','S.rubble(tw, 0, 19, 8, 7, 80 if tw > 30 else 150, 7)'),
 ('"muralla_torre": p_muralla(.75, False, "muralla_torre"),','"muralla_torre": p_muralla(.75, False, "muralla_torre"), "torre_a": p_muralla(.25, False, "torre_a", 13, 17), "torre_b": p_muralla(.75, False, "torre_b", 13, 17),'),
])
patch('dsl12.py',[
 ('def smoke(specs, alpha=120, col=(206, 200, 194)):','def smoke(specs, alpha=120, col=(206, 200, 194), t0=None):'),
 ('    def f(pen, t, D):\n        for k, (x, y, s) in enumerate(specs):\n            r = random.Random(k + 5)','    def f(pen, t, D):\n        gk = 1.0 if t0 is None else min(1.0, max(0.0, (t - lo(t0)) * 2.5))\n        if gk <= 0: return\n        for k, (x, y, s) in enumerate(specs):\n            r = random.Random(k + 5)'),
 ('int(alpha * (1 - u) ** .8 * min(1, u * 6))','int(alpha * gk * (1 - u) ** .8 * min(1, u * 6))'),
 ('    k.setdefault("cam", C("wide", "push")); sh = Sh12(','''    for a in acts:      # horses too: never arrive and freeze before the cut
        if isinstance(a, Rider3) and a.kw.get("route") and not k["name"].startswith("g_"):
            sp_ = {"walk": .42 / (.55 * 1.1), "trot": .55 / (.55 * .66), "gallop": .95 / (.55 * .50)}[a.gait] * .90; r_ = a.kw["route"]; along(r_, a.h, sp_, a.kw.get("hz", 520), 0, a.g); a.kw["pace"] = min(a.kw.get("pace", 1.0), act3._PATH[(tuple(r_), round(a.h), round(sp_, 3), a.kw.get("hz", 520), a.g)][-1][0] / (d_ + .15))
    k.setdefault("cam", C("wide", "push")); sh = Sh12('''),
])
s=open('shots12_src.py',encoding='utf-8').read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:90],s.count(a)); s=s.replace(a,b)
sub('smoke([(700, 720, 90), (980, 720, 120), (1260, 720, 90)], 150, (200, 186, 160))','smoke([(700, 720, 90), (980, 720, 120), (1260, 720, 90)], 150, (200, 186, 160), Ab(363.0))')
i=s.index('X(L1(80), 1539, "muralla@noon"'); j=s.index('X(L1(81), 1539,')
s=s[:i]+'''X(L1(80), 1539, "torre_a@noon", under=[lambda pen, t, D: pen.img.alpha_composite((lambda im: (im.putalpha(im.getchannel("A").point(lambda v: int(v * ease_io(prog(t, .30, .62))))), im)[1])(BG["torre_b@noon"](t).convert("RGBA").resize(pen.img.size))) if t > .30 else None], over=[balls([(Ab(391.85), -80, 200, 1330, 360, .30, 18)]), smoke([(1200, 720, 130), (1390, 690, 170), (1590, 720, 130)], 200, (206, 190, 160), Ab(392.15)), lambda pen, t, D: [pen.poly([(x - r_, y), (x - r_ * .2, y - r_), (x + r_, y - r_ * .3), (x + r_ * .4, y + r_ * .8)], fill=(188, 170, 138), outline=OUT, w=3) for i in range(22) for x, y, r_ in [(1250 + (i * 67) % 300 + ((i * 37) % 11 - 5) * 26 * max(0, t - .2), min(770 + (i * 13) % 60, 330 + (i * 41) % 260 + 900 * max(0, t - .2) ** 2), 14 + (i * 7) % 22)]] if t > .2 else None], cam=C("full", "handheld", None, (.66, .5)), gags=[("sfx", 392.12, "cannon:1", .6), ("sfx", 392.3, "rumble:2", .7), ("shake", 392.15, 1.0, 18)], name="x_torre")
'''+s[j:]
sub('X(L1(81), 1539, "muralla_torre@noon"','X(L1(81), 1539, "torre_b@noon"'); sub('X(L1(82), 1539, "muralla_torre@sunset"','X(L1(82), 1539, "torre_b@sunset"'); s=s.replace('grp("azap", [(620, 1010), (900, 1030)], "muralla_torre"','grp("azap", [(620, 1010), (900, 1030)], "torre_b"')
open('shots12_src.py','w',encoding='utf-8',newline='').write(s)
