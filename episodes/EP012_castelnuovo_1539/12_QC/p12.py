def patch(p, subs):
    s=open(p,encoding='utf-8').read()
    for a,b,*n in subs:
        n=n[0] if n else 1; assert s.count(a)==n,(p,a[:90],s.count(a)); s=s.replace(a,b)
    open(p,'w',encoding='utf-8',newline='').write(s)
patch('act3.py',[
 ("def along(route, h, v, hz, tt):","def along(route, h, v, hz, tt, gr=None):"),
 ("key = (tuple(route), round(h), round(v, 3), hz)","gr = gr or route[0][1]; key = (tuple(route), round(h), round(v, 3), hz, gr)"),
 ("tab = []; g0 = route[0][1]; T = 0.0","tab = []; g0 = gr; T = 0.0"),
 ("L = math.hypot(x1 - x0, (b - a) * 2.2); n = max(2, int(L / 12))","L = math.hypot(x1 - x0, (b - a) * 5.0); n = max(2, int(L / 16))"),
 ("per = k.get(\"per\", .60 if run else 1.0);","per = k.get(\"per\", .60 if run else 1.0) / k.get(\"pace\", 1.0);"),
 ("along(k[\"route\"], h, v, k.get(\"hz\", 520), tt); h *= sc","along(k[\"route\"], h, v, k.get(\"hz\", 520), tt, self.g); h *= sc"),
 ("# ------------------------------------------------------------------ locomotion","""def slab(rig, c, w, h, d, col, yaw=0.0, bias=0.0):
    \"\"\"box standing on c (centre of its foot): table top, chest, plinth\"\"\"
    G = ground(90 + yaw, c); P = lambda f, l, u: G(f * d / 2, l * w / 2, u * h)
    for q, n in (([P(-1, -1, 0), P(-1, 1, 0), P(-1, 1, 1), P(-1, -1, 1)], -G.f), ([P(1, -1, 0), P(1, 1, 0), P(1, 1, 1), P(1, -1, 1)], G.f), ([P(-1, 1, 0), P(1, 1, 0), P(1, 1, 1), P(-1, 1, 1)], G.l), ([P(-1, -1, 0), P(1, -1, 0), P(1, -1, 1), P(-1, -1, 1)], -G.l), ([P(-1, -1, 1), P(1, -1, 1), P(1, 1, 1), P(-1, 1, 1)], G.u)):
        if float(np.dot(n, rig.view)) > 0: rig.plate(q, col, nrm=n, bias=bias)


# ------------------------------------------------------------------ locomotion"""),
 ("(.28, -.10, .74), e), rd=(.35, 0, 1), hy=sh","(.27, -.13, .72), e), rd=(.12, .05, 1), hy=sh"),
])
patch('things3.py',[("along(k[\"route\"], h, sp_ * k.get(\"pace\", 1.0), k.get(\"hz\", 520), max(0.0, tf - k.get(\"t0\", 0.0)))","along(k[\"route\"], h, sp_ * k.get(\"pace\", 1.0), k.get(\"hz\", 520), max(0.0, tf - k.get(\"t0\", 0.0)), self.g)"),
 ("star(pen, a[0], a[1], self.h * .24, b)","star(pen, a[0], a[1], self.h * .19, b)")])
patch('fig3.py',[
 ("rig.tube([W_, W_ + d * .020, W_ + d * .042], (r * .78, r * 1.05, r * .92)","rig.tube([W_, W_ + d * .024, W_ + d * .050], (r * .82, r * 1.18, r * 1.06)"),
 ("k = [(-.0135, .030), (-.0045, .037), (.0045, .036), (.0135, .030)]","k = [(-.0165, .040), (-.0055, .050), (.0055, .049), (.0165, .040)]"),
 ("a = W_ + d * .038 + lat * o; b = a + d * ln + lat * o * .35; rig.op_line([a, b], OUT, .0125 * sc + 2 * lw)","a = W_ + d * .046 + lat * o; b = a + d * ln + lat * o * .35; rig.op_line([a, b], OUT, .0135 * sc + 2 * lw)"),
 ("a = W_ + d * .034 + lat * o; b = a + d * (ln + .004) + lat * o * .35; rig.op_line([a, b], rig.tones(sk)[1 if o < 0 else 1], .0125 * sc)","a = W_ + d * .040 + lat * o; b = a + d * (ln + .006) + lat * o * .35; rig.op_line([a, b], rig.tones(sk)[1], .0135 * sc)"),
 ("[(th, th + tv * .036, .0078)]","[(th, th + tv * .048, .0088)]"),
])
patch('world12.py',[
 ("Scene((-20, 24, -330), 1, 6.0, 46, haze=1500)","Scene((-20, 24, -330), 1, 1.5, 46, haze=1500)"),
 ("def p_mar_city(dmg=0.0, name=\"cn_mar\"):","def p_mar_city(dmg=0.0, name=\"cn_mar\", flag=((240, 236, 226), \"aspa\")):"),
 ("castelnuovo(S, dmg, back=520); sea(pen, S.P((0, 0, 4))[1] - 2)","castelnuovo(S, dmg, back=520, flag=flag); sea(pen, S.P((0, 0, 4))[1] - 2)"),
 ("if name not in (\"cn_mar\", \"cn_mar_rota\",","if name not in (\"cn_mar\", \"cn_mar_rota\", \"cn_mar_sf\","),
 ("\"cn_mar_rota\": p_mar_city(.75, \"cn_mar_rota\"),","\"cn_mar_rota\": p_mar_city(.75, \"cn_mar_rota\"), \"cn_mar_sf\": p_mar_city(0.0, \"cn_mar_sf\", None),"),
 ("castelnuovo(S, 0, back=420); S.paint(pen)\n            P =","castelnuovo(S, 0, back=420, flag=None); S.paint(pen)\n            P ="),
 ("x = r.uniform(-75, 75); z = r.uniform(52, 110); S.house(","x = r.uniform(-75, 75); z = r.uniform(52, 110); S.foot = min(16, max(0, (z - 50) * .55) / .75); S.house("),
])
patch('dsl12.py',[
 ("    k.setdefault(\"cam\", C(\"wide\", \"push\")); sh = Sh12(","""    d_ = end - (S[-1][0] if S else 0.0)
    for a in acts:      # runners and walkers keep moving until the cut: cadence and length of the path follow the shot
        if isinstance(a, Fig) and a.kw.get("route") and not a.kw.get("end_act") and "pace" not in a.kw:
            r_ = a.kw["route"]; run = a.kw.get("run", False); per = a.kw.get("per", .60 if run else 1.0); v = a.kw.get("stride", .56 if run else .36) / ((.60 if not run else .42) * per); t0_ = a.kw.get("t0", 0.0); left = max(.5, d_ - (0 if isinstance(t0_, Ab) else t0_)); hz = a.kw.get("hz", 520)
            along(r_, a.h, v, hz, 0, a.g); T_ = act3._PATH[(tuple(r_), round(a.h), round(v, 3), hz, a.g)][-1][0]; pc = min(1.45, max(.72, T_ / left)); a.kw["pace"] = pc
            if T_ / pc < left: f_ = min(2.4, left * pc / max(.1, T_)) * 1.05; (x0, g0), (x1, g1) = r_[-2], r_[-1]; a.kw["route"] = list(r_[:-1]) + [(x0 + (x1 - x0) * f_, g0 + (g1 - g0) * f_)]
    k.setdefault("cam", C("wide", "push")); sh = Sh12("""),
 ("pen.text((x, y), pre + s + suf, F(\"BOOKOSB.TTF\", size), fill=col, stroke=5, stroke_fill=(244, 234, 206))","st_ = pre + s + suf; fin = pre + f\"{b:,}\".replace(\",\", \".\") + suf; w_ = F(\"BOOKOSB.TTF\", size).getlength(fin) / 4 + size * .4\n        if box: pen.poly([(x - w_, y - size * .66), (x + w_, y - size * .66), (x + w_, y + size * .66), (x - w_, y + size * .66)], fill=(244, 234, 208, 236), outline=INKC, w=3)\n        pen.text((x, y), st_, F(\"BOOKOSB.TTF\", size), fill=col, stroke=0 if box else 5, stroke_fill=(244, 234, 206))"),
 ("pre=\"\", suf=\"\", col=PAPER, sep=True):","pre=\"\", suf=\"\", col=PAPER, sep=True, box=False):"),
 ("pen.text((x + w_ * v1 / vmax + 20, yy), s,","pen.text((x + w_ * v1 / vmax * u + 20, yy), s,"),
])
patch('dsl11.py',[("        fnt = F(\"BOOKOSBI.TTF\", size); w_ = max(fnt.getlength(r_[0]) for r_ in rows) / 4 + 100;","        if t < lo(rows[0][1]) - 0.35: return\n        fnt = F(\"BOOKOSBI.TTF\", size); w_ = max(fnt.getlength(r_[0]) for r_ in rows) / 4 + 100;")])
# the framework copy of dsl11 inside ep11.py must match
d0=open('dsl11.py',encoding='utf-8').read(); e=open('ep11.py',encoding='utf-8').read()
a="        fnt = F(\"BOOKOSBI.TTF\", size); w_ = max(fnt.getlength(r_[0]) for r_ in rows) / 4 + 100;"
assert e.count(a)==1; e=e.replace(a,"        if t < lo(rows[0][1]) - 0.35: return\n"+a); open('ep11.py','w',encoding='utf-8').write(e)
L=lambda i:0
patch('shots12_src.py',[
 ('SMK = smoke([(760, 330, 60), (1010, 300, 80), (1240, 420, 50)])','SMK = smoke([(760, 250, 50), (1010, 190, 70), (1200, 300, 46)])'),
 ('Galley(330, 930, 420, 24, v=10, oars=12), Galley(1560, 985, 520, 158, v=-9, seed=.4)], cam=C("wide", "push", None, (.5, .42)), over=[SMK, waves(900, 30)]','Galley(330, 890, 420, 24, v=10, oars=12), Galley(1560, 950, 520, 158, v=-9, seed=.4)], cam=C("wide", "push", None, (.5, .5)), over=[SMK, waves(790, 40)]'),
 ('(.2,','(.2,',0) if False else ('wp=None, tags=[("Francisco de Sarmiento", "maestre de campo", wt(3, "Francisco"))], name="g_sarmiento")','wp=None, focus=(.2, .45), tags=[("Francisco de Sarmiento", "maestre de campo", wt(3, "Francisco"))], name="g_sarmiento")'),
 ('brow="focused", mouth="grit", name="f_vuelta")','brow="focused", mouth="grit", focus=(.8, .45), name="f_vuelta")'),
 ('mouth="smirk", wp=None, name="s_cualquiera")','mouth="smirk", wp=None, focus=(.2, .45), name="s_cualquiera")'),
 ('lab(820, 1000, "el paso"','lab(820, 930, "el paso"'),
 ('top=[lab(960, 150, "Herceg Novi, Montenegro", w(32, "Herceg"), 60, box=True)]','top=[lab(960, 110, "Herceg Novi, Montenegro", w(32, "Herceg"), 60, box=True)]'),
 ('fig("dux", 560, 1000, 540, [(0, 60), (.8, 200)], "idle"), fig("carlosV", 1360, 1000, 550, [(0, 120), (1.0, -20)]','fig("dux", 560, 1000, 540, [(0, 60), (.8, 232)], "idle"), fig("carlosV", 1360, 1000, 550, [(0, 120), (1.0, -54)]'),
 ('pen.ellipse(CNB[0], CNB[1], 70, 70, fill=None','pen.ellipse(CNB[0], CNB[1] - 20, 118, 96, fill=None'),
 ('lab(960, 140, "150 jinetes ligeros"','lab(960, 990, "150 jinetes ligeros"'),
 ('counter(960, 130, 1, 15, w(38, "quince"), w(38, "compañías"), 110, suf=" compañías")','counter(960, 960, 1, 15, w(38, "quince"), w(38, "compañías"), 90, suf=" compañías", box=True)'),
 ('"a Italia, sanos y salvos", w(64, "Italia"), 54','"a Italia, sanos y salvos", w(64, "Italia"), 54'),
 ('top=[lab(960, 110, "mediados de julio"','top=[lab(400, 130, "mediados de julio"'),
 ('counter(960, 130, 0, 5000, w(104, "cinco mil"), w(104, "ducados"), 100, suf=" ducados")','counter(960, 130, 0, 5000, w(104, "cinco mil"), w(104, "ducados"), 80, suf=" ducados", box=True)'),
 ('counter(960, 140, 0, 20000, w(55, "veinte mil"), w(55, "combatientes"), 100), lab(960, 235, "combatientes", w(55, "combatientes"), 46)]','counter(960, 130, 0, 20000, w(55, "veinte mil"), w(55, "combatientes"), 80, suf=" combatientes", box=True)]'),
 ('counter(960, 120, 0, 30000, w(56, "treinta mil"), w(56, "hombres"), 100), lab(960, 212, "por tierra", w(56, "tierra"), 46)]','counter(960, 130, 0, 30000, w(56, "treinta mil"), w(56, "hombres"), 80, suf=" por tierra", box=True)]'),
 ('counter(960, 140, 0, 1000, w(72, "mil defensores", dt=-.5), w(72, "defensores"), 110), lab(960, 235, "defensores muertos", w(72, "defensores"), 46)]','counter(960, 130, 0, 1000, w(72, "mil defensores", dt=-.5), w(72, "defensores"), 80, suf=" muertos en 7 días", box=True)]'),
 # surrounded: the few in the middle, the many all around
 ('grp("piq", [(760, 900), (900, 915), (1040, 912), (1170, 900)], "muralla", [80, 88, 94, 102], "guard", 100, k=.78, ang=12), over=mass("jan", 13, 3, "muralla", -60, 1980, 960, 1120, 272, "idle", k=.88, nvar=7), under=mass("piq", 9, 2, "muralla", 660, 1260, 790, 850, 90, "idle", k=.62)','[fig(K12("piq", 100 + i), x, g, 250, p, "guard", ang=12) for i, (x, g, p) in enumerate(((800, 800, 70), (900, 815, 82), (1010, 818, 94), (1120, 802, 108)))], over=mass("jan", 11, 2, "muralla", -60, 1980, 1080, 1230, 272, "idle", k=.80, nvar=7), under=mass("piq", 7, 2, "muralla", 760, 1180, 745, 775, 90, "idle", k=.9)'),
 ('grp("piq", [(420, 990), (660, 1010), (1270, 1010), (1510, 990)], "alto", [66, 76, 104, 114], "pray", 124, k=1.0, wp=None) + [fig("obispo", 960, 860, 400, 90, "bless", look="cam")]','grp("piq", [(420, 990), (660, 1010), (1270, 1010), (1510, 990)], "alto", [66, 76, 104, 114], "pray", 124, k=1.0, wp=None)'),
 ('[Cannon(1000, 1000, 760, 56, fires=[w(76, "artillería")], el=8), fig("barbarroja", 480, 1020, 520, 62, "proud", look="cam"), fig(K12("top", 3), 1500, 1030, 480, 130, "fire", at=w(76, "artillería"))]','[Cannon(1220, 985, 760, 20, fires=[w(76, "artillería")], el=8), fig("barbarroja", 430, 1030, 520, 66, "proud", look="cam"), fig(K12("top", 3), 820, 1030, 480, 48, "fire", at=w(76, "artillería"))]'),
 ('Galley(380, 960, 480, 40, fire_at=[Ab(wt(71, "y noche"))]), Galley(1580, 985, 520, 140, seed=.4','Galley(380, 900, 480, 40, fire_at=[Ab(wt(71, "y noche"))]), Galley(1580, 950, 520, 140, seed=.4'),
 ('fire([(820, 560, 26), (1130, 600, 24)]), smoke([(820, 540, 50), (1130, 580, 46)], 110, (120, 110, 130)), balls([(Ab(wt(71, "y noche")), 500, 900, 900, 470, .55, 9), (Ab(wt(71, "y noche") + .3), 1480, 920, 1060, 420, .55, 9)]), waves(900, 30)], cam=C("wide", "push", None, (.5, .42))','fire([(820, 400, 26), (1110, 440, 24)]), smoke([(820, 380, 50), (1110, 420, 46)], 110, (120, 110, 130)), balls([(Ab(wt(71, "y noche")), 500, 850, 900, 300, .55, 9), (Ab(wt(71, "y noche") + .3), 1480, 880, 1050, 260, .55, 9)]), waves(790, 40)], cam=C("wide", "push", None, (.5, .5))'),
 ('[Galley(1500, 960, 460, 168, v=-14, turk=False','[Galley(1500, 900, 460, 168, v=-14, turk=False'),
 ('cam=C("wide", "push", None, (.5, .40)), over=[waves(880, 30)]','cam=C("wide", "push", None, (.5, .5)), over=[waves(790, 40)]'),
 ('1538, "cn_mar@morning", [Galley(420, 950, 480, 30','1538, "cn_mar_sf@morning", [Galley(420, 890, 480, 30'),
 ('Galley(1560, 985, 520, 156, v=-10, turk=False','Galley(1560, 950, 520, 156, v=-10, turk=False'),
 ('fire_at=[Ab(wt(32, "costa"))])], over=[waves(900, 30)], cam=C("wide", "push", None, (.5, .42))','fire_at=[Ab(wt(32, "costa"))])], over=[waves(790, 40), tflag("turk")], cam=C("wide", "push", None, (.5, .5))'),
 ('X(L1(83), 1539, "cn_mar_rota@storm", over=[rainfx(120)','X(L1(83), 1539, "cn_mar_rota@storm", over=[waves(790, 40), rainfx(120)'),
 ('in .7 < t','in .7 < t',0) if False else ('cam=C("wide", "push", None, (.5, .42)), gags=[("sfx", wt(83, "se puso"), "thunder:1", .5)','cam=C("wide", "push", None, (.5, .5)), gags=[("sfx", wt(83, "se puso"), "thunder:1", .5)'),
 ('rush("per"','rush("per"'),
 ('[Galley(480, 950, 520, 30, v=14, turk=False','[Galley(480, 890, 520, 30, v=14, turk=False'), ('NOW, "cn_mar@morning"','1687, "cn_mar_sf@morning"'),
 ('Galley(1530, 985, 500, 152, v=-10, turk=False','Galley(1530, 950, 500, 152, v=-10, turk=False'),
 ('seed=.5)], over=[waves(900, 30)], stamps=[(["1687 · Venecia"], wt(120, "1687"), 960, 110, 62)], cam=C("wide", "push", None, (.5, .42))','seed=.5)], over=[waves(790, 40), tflag("ven")], stamps=[(["1687 · Venecia"], wt(120, "1687"), 960, 110, 62)], cam=C("wide", "push", None, (.5, .5))'),
 ('[Galley(420, 950, 480, 30, v=10, turk=False','[Galley(420, 890, 480, 30, v=10, turk=False'),
 ('over=[waves(900, 30)], top=[bt(["LOS TERCIOS"], w(142, "Los Tercios"), 110, 170)], cam=C("wide", "pull", None, (.5, .42))','over=[waves(790, 40)], top=[bt(["LOS TERCIOS"], w(142, "Los Tercios"), 110, 170)], cam=C("wide", "pull", None, (.5, .5))'),
 ('rig.loft([(V3(0, .0, 0), V3(.20, 0, 0), V3(0, 0, .13)), (V3(0, .22, 0), V3(.20, 0, 0), V3(0, 0, .13))], (120, 80, 50), n=4, k=1)','act3.slab(rig, V3(0, 0, 0), .44, .24, .28, (120, 80, 50), yaw=-24)'),
 ('rig.loft([(V3(0, .40, .0), V3(.30, 0, 0), V3(0, 0, .16)), (V3(0, .43, .0), V3(.30, 0, 0), V3(0, 0, .16))], (130, 88, 56), n=4, k=1, depth=.4)','act3.slab(rig, V3(0, .40, 0), .62, .035, .34, (130, 88, 56), bias=.3)'),
 ('rig.loft([(V3(0, 0, 0), V3(.34, 0, 0), V3(0, 0, .30)), (V3(0, .34, 0), V3(.30, 0, 0), V3(0, 0, .27))], (206, 200, 188), n=4, k=1, depth=-1)','act3.slab(rig, V3(0, 0, 0), .62, .34, .50, (206, 200, 188))'),
 ('fig("leonidas", 480, 1090, 660, 74, "guard", look="cam", wp="spear", ang=14), fig(K12("esp", 12), 250, 1060, 600, 70','fig("leonidas", 520, 1270, 960, 74, "guard", look="cam", wp="spear", ang=14), fig(K12("esp", 12), 210, 1210, 860, 70'),
 ('fig("sarmiento", 1400, 1090, 660, 106, "guard", look="cam", wp="estoque", t_in=w(132, "los soldados")), fig(K12("piq", 192), 1660, 1060, 600, 110','fig("sarmiento", 1370, 1270, 960, 106, "guard", look="cam", wp="estoque", t_in=w(132, "los soldados")), fig(K12("piq", 192), 1710, 1210, 860, 110'),
 ('route=[(900, 800), (1010, 1120)], hz=584, coat="white", arm="up", look="cam", mouth="shout", brow="angry", pace=1.2)','route=[(900, 800), (1000, 1010)], hz=584, coat="white", arm="up", look="cam", mouth="shout", brow="angry", pace=.75)'),
 ('route=[(930, 820), (1010, 1010)], hz=584, coat="white", pace=.45)','route=[(930, 820), (1010, 1010)], hz=584, coat="white", pace=1.0)'),
 ('route=[(1010, 1040), (950, 790)], coat="white", arm="up", pace=1.25)','route=[(1010, 1040), (950, 790)], hz=584, coat="white", arm="up", pace=1.1)'),
])
s=open('shots12_src.py',encoding='utf-8').read()
i=s.index('X(cut(120, "hasta que"), 1600,'); j=s.index('X(L1(120),'); s=s[:i]+'''X(cut(120, "hasta que"), 1600, "cn_mar_sf@golden", [Galley(500, 890, 480, 26, v=14), Galley(1540, 950, 480, 160, v=-10, seed=.4)], over=[waves(790, 40), tflag("turk")], top=[lab(960, 110, "en manos otomanas", w(120, "manos"), 54, box=True)], cam=C("wide", "push", None, (.5, .5)), name="v_otomanas")
'''+s[j:]
s=s.replace('# =================================================================== 1–14  gancho','''def tflag(kind):
    """the flag on the upper castle changes with its masters"""
    fl = {"turk": ((176, 40, 36), "moon", (240, 236, 226)), "ven": ((176, 40, 36), "lion", GOLD)}[kind]
    def f(pen, t, D): Prop3(FLAGX, FLAGY, 130, lambda rig, t_: (rig.rod(V3(0, 0, 0), V3(0, .62, 0), .014, WD_), act3.banner(rig, V3(0, .60, 0), V3(0, -1, 0), fl, t, .55, .34)), contour=False).draw(pen, t, D, "day")
    return f
# =================================================================== 1–14  gancho''',1)
open('shots12_src.py','w',encoding='utf-8',newline='').write(s)
