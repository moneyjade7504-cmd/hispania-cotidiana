import re
def patch(p, subs):
    s=open(p,encoding='utf-8').read()
    for a,b,*n in subs:
        n=n[0] if n else 1; assert s.count(a)==n,(p,a[:90],s.count(a)); s=s.replace(a,b)
    open(p,'w',encoding='utf-8',newline='').write(s)
patch('tod.py',[('mult=(92, 108, 160), gain=0.56, lift=(8, 10, 24), sat=0.55','mult=(112, 130, 184), gain=0.80, lift=(12, 14, 30), sat=0.66'),('"bluehour": dict(top=(28, 38, 88), bot=(126, 112, 164), sun=None, mult=(126, 136, 196), gain=0.62','"bluehour": dict(top=(28, 38, 88), bot=(126, 112, 164), sun=None, mult=(138, 146, 200), gain=0.78')])
patch('roma3.py',[('for i in range(9):\n            a = math.radians(70 + i * 27.5); b = E(math.cos(a) * .36 - .06, math.sin(a) * .38, .86 + .10 * math.sin(i * 2))','for i in range(9):\n            a = math.radians(125 + i * 13.7); b = E(math.cos(a) * .36 - .04, math.sin(a) * .34, .84 + .10 * (i % 2))')])
patch('world14.py',[('"foso": ((0, 2.4, -15.5), 0, 2.0, 60)','"foso": ((0, 2.3, -12.4), 0, -2.2, 68)'),('"cerco": ((0, 300, -270), 0, -48, 52)}','"cerco": ((0, 300, -270), 0, -48, 52), "solo14": ((0, 300, -270), 0, -48, 52)}'),
 ('def stakes(S, a, b, y, h=1.5,','def stakes(S, a, b, y, h=1.2,'),
 ('wall_y=RH, dz=2.4):','wall_y=RH, dz=2.4, sh_=1.2):'),('wall_y, seed=seed * 3 + s)\n    for i, x in enumerate(towers): wtower(S, x, z0 + dz + .4','wall_y, sh_, seed=seed * 3 + s)\n    for i, x in enumerate(towers): wtower(S, x, z0 + dz + .4'),
 ('front(S, 0, [-15, 15], seed=5, L=40, dz=2.2)','front(S, 0, [-13, 13], seed=5, L=40, dz=2.2, sh_=.95)'),
 ('def p_cerco():\n','def p_cerco(name="cerco", ring=True):\n'),('reg("cerco", -900, .01)','reg(name, -900, .01)'),('S = cam_of("cerco")','S = cam_of(name)'),('for i in range(n):\n        t0, t1 = 2','for i in range(n if ring else 0):\n        t0, t1 = 2'),
 ('"cerco": p_cerco,','"cerco": p_cerco, "solo14": lambda: p_cerco("solo14", False),')])
patch('dsl14.py',[('cy = at3(n, x, RH + 1.32, dz - 1.15)[1]','cy = at3(n, x, RH + (.82 if n == "foso" else 1.05), dz - 1.15)[1]'),
 ('Fg = Fig(who, x - h * .48 * (1 if psi == 0 else -1), g','Fg = Fig(who, x + h * .50 * (1 if psi == 0 else -1), g'),('V3(-.10 if psi == 0 else .10, .02, 0), .62, .10','V3(.14 if psi == 0 else -.14, .02, 0), .66, .10'),
 ('[pen.line([(x - dx * ln, y - dy * ln), (x - dx * ln * .8 + c_ * dy * 8 * s, y - dy * ln * .8 - c_ * dx * 8 * s)], (236, 230, 214), 3) for c_ in (1, -1)]','[pen.line([(x - dx * ln * v_, y - dy * ln * v_), (x - dx * ln * (v_ + .16) + c_ * dy * 7 * s, y - dy * ln * (v_ + .16) - c_ * dx * 7 * s)], (236, 230, 214), 3) for c_ in (1, -1) for v_ in (.76, .88)]'),
 ('for k, q in ((1, .25), (.7, .35), (.4, .5))]','for k, q in [(1 - j * .085, .13) for j in range(11)]]'),
 ("ringfires(name=\"aereo54\", R=72","ringfires(name=\"solo14\", R=110"),(', 0, math.sin(a) * R * r.uniform(.96, 1.1))[:2], 8)',', 0, math.sin(a) * R * r.uniform(.96, 1.1))[:2], 7)'),
 ('_X13 = X\n','''_X13 = X; _mass12 = mass; _fight12 = fight
class mass:
    """as before, but the crowd takes the light of the shot it stands in"""
    def __init__(self, *a, **k): self.a, self.k, self.mode, self.f = list(a), k, None, None
    def __call__(self, pen, t, D):
        if self.f is None:
            if self.mode and "@" not in self.a[3] and not self.k.get("key"): self.a[3] += "@" + self.mode
            self.f = _mass12(*self.a, **self.k)
        return self.f(pen, t, D)
def fight(bg, pairs, k=.95, start=0, es="piq", tr="jan", wes="estoque", wtr=None):
    out = _fight12(bg, pairs, k, start, es, tr, wes)
    for a in out[1::2]: a.kw["wp"] = wtr or wes
    return out
'''),
 ('k["under"] = fn or None\n','k["under"] = fn or None; md = bg.split("@")[1] if isinstance(bg, str) and "@" in bg else None\n    for q in fn + (list(k["over"]) if isinstance(k.get("over"), (list, tuple)) else []):\n        if isinstance(q, mass): q.mode = md\n'),
])
patch('shots14a_src.py',[
 ('"aereo54@night", over=[ringfires(), ringfires(R=86, n=46, seed=7)]','"solo14@night", over=[ringfires(), ringfires(R=128, n=60, seed=7)]'),
 ('[fig(K12("sig54", 2), 960, 1035, 540, 84, "idle", look="cam")] + grp("leg54", [(420, 1020), (1480, 1020)], "adarve14", [70, 110], "guard", 1, k=.92, look="cam"), cam=C("full", "push", "low")','[fig(K12("sig54", 2), 960, 1010, 400, 84, "idle", look="cam")] + grp("leg54", [(420, 1010), (1480, 1010)], "adarve14", [70, 110], "guard", 1, k=.72, look="cam"), cam=C("wide", "push")'),
 ('sleeper(700, 1000, 520, K12("leg54t", 10), 0) + sleeper(1330, 1030, 520, K12("leg54t", 11), 180, (96, 78, 66)), over=[glow(960, 700, 260, 30)], cam=C("full", "push")','sleeper(620, 880, 500, K12("leg54t", 10), 0) + sleeper(1340, 930, 520, K12("leg54t", 11), 180, (96, 78, 66)), over=[glow(960, 700, 260, 30)], cam=C("wide", "push")'),
 ('sleeper(600, 960, 470, K12("leg54t", 12), 0) + sleeper(1330, 985, 480, K12("leg54t", 13), 180, (96, 78, 66)) + sleeper(900, 1050, 520, K12("leg54t", 14), 0, (110, 70, 56)), cam=C("full", "push")','sleeper(560, 820, 440, K12("leg54t", 12), 0) + sleeper(1360, 850, 460, K12("leg54t", 13), 180, (96, 78, 66)) + sleeper(980, 980, 540, K12("leg54t", 14), 0, (110, 70, 56)), cam=C("wide", "push")'),
 ('inditch([-4.4, -1.4, 1.6, 4.6], "ner", ["dump", "pull", "climb", "dump"], 0','inditch([-3.9, -1.4, 1.2, 3.8], "ner", ["dump", "pull", "climb", "dump"], 0'),
 ('"leg54t", "spatha")], under=mass("ger", 12, 3','"leg54t", "spatha", "gladius")], under=mass("ger", 12, 3'),
 ('fire([(1500, 640, 80), (420, 630, 70)]), sparks','fire([(1760, 640, 80), (130, 630, 70)]), sparks'),
 ('hostx(L1(42), "point", .82, 78, say=True, el=.84,','hostx(L1(42), "talk", .82, 78, brow="raised",'),('hostx(L1(47), "point", .85, 80, el=.86,','hostx(L1(47), "tale", .85, 80,'),
 ('over=[dim(560, 690, 560, 690 + 270, "casi 2 m", a0(35, .5), 58)], key="paper", cam=C("medium", "push", None, (.42, .68))','over=[dim(600, 690, 600, 690 + 270, "casi 2 m", a0(35, .5), 50)], key="paper", cam=C("medium", "push", None, (.37, .68))'),
 ('lab(x, 1046, s_, at_, 40, box=True)','lab(x, 1040, s_, at_, 40, box=True)'),
 ('(300, 1620, 690, 900), x0=(200, 1700), y0=(330, 420), fl=.9)','(300, 1620, 690, 900), x0=(100, 1800), y0=(300, 380), fl=1.0)'),
])
patch('shots14b_src.py',[
 ('over=[fichas(6, 960, 830, 120, w(68, "todas", dt=-.3), .15)], tags=[("El tribuno", "recoge las tablillas", wt(68, "tribuno"))]','over=[fichas(6, 960, 830, 110, w(68, "todas", dt=-.3), .15)], top=[lab(400, 130, "el tribuno", w(68, "tribuno"), 54, box=True)]'),
 ('clepsidra(960, 520, 230)','clepsidra(960, 520, 190)'),
 ('hostx(L1(108), "point", .88, 82, say=True, el=.84,','hostx(L1(108), "talk", .88, 82, brow="raised",'),('hostx(cut(123, "el campamento"), "point", .90, 80, el=.84, say=True,','hostx(cut(123, "el campamento"), "talk", .90, 80, brow="focused",'),('hostx(L1(172), "point", .84, 80, el=.82, say=True,','hostx(L1(172), "talk", .84, 80, brow="raised",'),
 ('[fig("dormido_s", 1130, 1000, 480, 0, "idle", fall_at=-9, fall_back=True)]','[fig("dormido_s", 1210, 930, 480, 0, "idle", fall_at=-9, fall_back=True)]'),
 ('sleeper(560, 950, 450, K12("tun", 6), 0) + sleeper(1330, 960, 450, K12("tun", 7), 180, (96, 78, 66)) + sleeper(980, 1050, 520, K12("tun", 9), 0, (110, 70, 56))','sleeper(560, 820, 440, K12("tun", 6), 0) + sleeper(1370, 840, 450, K12("tun", 7), 180, (96, 78, 66)) + sleeper(980, 980, 540, K12("tun", 9), 0, (110, 70, 56))'),
 ('sleeper(520, 940, 440, K12("tun", 12), 0) + sleeper(1400, 950, 440, K12("tun", 13), 180, (96, 78, 66)), over=[crossed(960, 620, 230','sleeper(560, 880, 480, K12("tun", 12), 0) + sleeper(1380, 900, 480, K12("tun", 13), 180, (96, 78, 66)), over=[crossed(960, 720, 230'),
 ('Rider3("cecina", 960, 1000, 480, 80, "stand"','Rider3("cecina", 930, 1000, 440, 58, "stand"'),
 ('for i, (x, x2) in enumerate(((975, 900), (1010, 1010)))], cam=C("wide", "push"), top=[lab(960, 130, "de vuelta','for i, (x, x2) in enumerate(((975, 900), (1010, 1010)))], under=[lambda pen, t, D: crowd(pen, t, [(K12("leg15", i), 990 + (i % 3 - 1) * (16 + i) - i * 2, 476 + i * 9 + t * 10, 34 + i * 5 + t * 5, 90, "idle", dict(march="walk")) for i in range(12)], "overcast")], cam=C("wide", "push"), top=[lab(960, 130, "de vuelta'),
 ('fig("cecina", 620, 1035, 560, 0, "idle", fall_at=w(103','fig("cecina", 1240, 1020, 560, 0, "idle", fall_at=w(103'),('fig("cecina", 690, 1035, 560, 0, "idle", fall_at=-9','fig("cecina", 1230, 1020, 560, 0, "idle", fall_at=-9'),
 ('inditch([-5.4, -2.6, .2, 3.0, 5.8], "ger"','inditch([-4.4, -2.2, 0, 2.2, 4.4], "ger"'),('wall("foso", [-6, 0, 6], "leg15", 90, "idle", 0, wp="pilum")','wall("foso", [-6.5, -3, 0, 3, 6.5], "leg15", 90, "idle", 0, wp="pilum")'),
 ('inditch([-5.2, -2.4, .4, 3.2, 6.0], "ger"','inditch([-4.5, -2.6, -.6, 1.6, 3.6], "ger"'),('[(380, 1070), (1000, 1080), (1580, 1070)], "foso", [286, 270, 254], "thrust", 1, k=.92','[(250, 1075), (1090, 1090), (1700, 1075)], "foso", [300, 270, 244], "thrust", 1, k=.80'),
 ('cam=C("medium", "push", None, (.42, .55)), top=[lab(760, 1000, "…te atrapa','cam=C("wide", "push", None, (.45, .5)), top=[lab(760, 1000, "…te atrapa'),
 ('inditch([-4.8, -1.6, 1.6, 4.8], "ner", ["climb", "guard", "climb", "guard"], 14)','inditch([-4.2, -1.4, 1.4, 4.2], "ner", ["climb", "guard", "climb", "guard"], 14)'),
 ('inditch([-6, -3.6, -1.2, 1.2, 3.6, 6], "ner"','inditch([-4.6, -2.8, -1, .9, 2.8, 4.6], "ner"'),
 ('"inv_gal@storm"','"inv_gal@sunset"'),('"via54@storm"','"via54@sunset"',2),('"foso@storm"','"foso@sunset"'),('GA, "puerta@storm"','GA, "puerta@sunset"'),
 ('over=[stuck(1330, 330, 110, -5)]','over=[lambda pen, t, D: ([pen.poly([(1250, 120 + i * 84), (W + 20, 120 + i * 84), (W + 20, 200 + i * 84), (1250, 200 + i * 84)], fill=shade((150, 108, 68), .92 + .1 * (i % 2)), outline=OUT, w=4) for i in range(4)], [pen.poly([(x, 100), (x + 46, 100), (x + 46, 900), (x, 900)], fill=(134, 94, 58), outline=OUT, w=5) for x in (1270, 1840)]), stuck(1560, 260, 100, -5)]'),
 ('Rider3("cesar", 960, 1000, 490, 82, "stand"','Rider3("cesar", 930, 1020, 430, 58, "stand"'),
 ('dots(520, 520, 300, 20, 11, 34, (96, 110, 70), a0(146), .5), dots(1500, 520, 35, 7, 11, 34, RED_, a0(146), .5)','dots(640, 520, 300, 20, 10, 30, (96, 110, 70), a0(146), .5), dots(1500, 520, 35, 7, 10, 30, RED_, a0(146), .5)'),('lab(520, 860, "60.000", a0(146, .1), 54), lab(1500, 320, "7.000", a0(146, .1), 54)','lab(640, 820, "60.000", a0(146, .1), 54), lab(1500, 320, "7.000", a0(146, .1), 54)'),
 ('fig("qcicero", 1010, 1015, 520, 110, "point", el=.62, side=-.3, look="cam", brow="sad")','fig("qcicero", 1010, 1015, 520, 110, "talk", look="cam", brow="sad")'),
 ('CU(L1(161), GA, "sabino", "tienda_rom", 84, "point", .80, el=.70, say=True, brow="angry", mouth="shout",','CU(L1(161), GA, "sabino", "tienda_rom", 84, "talk", .80, brow="angry", mouth="shout",'),
 ('carry="sack", t0=i * .3)','carry="sack", t0=i * .3, sh=None, wp=None)'),
 ('belt(a0(165, .4), "aereo54", .0, .97, (90, 170, 110))','belt(a0(165, .4), "aereo54", .90, 1.06, (90, 190, 110))'),
 ('150, None, None)], 1.0, 0, "leg70t", "leg70t", "club")','150, None, None)], 1.0, 0, "leg70t", "leg70t", "club")'),
 ('top=[bt(["NUMANCIA"], w(176, "Numancia", dt=-.3), 100, 930)]','top=[lab(*[q + 0 for q in (mp("imperio14", -2.44, 41.81)[0], mp("imperio14", -2.44, 41.81)[1] - 60)], "NUMANCIA", w(176, "Numancia", dt=-.4), 44, RED_, box=True)]'),
])
s=open('shots14b_src.py',encoding='utf-8').read()
s=re.sub(r'(rush\("leg(?:15|54)", \d, "pext", \d+, \d+, \d+, )10[67]0(, k=\.66)',r'\g<1>1320\2, pace=1.35',s); print(s.count('pace=1.35')); open('shots14b_src.py','w',encoding='utf-8',newline='').write(s)
