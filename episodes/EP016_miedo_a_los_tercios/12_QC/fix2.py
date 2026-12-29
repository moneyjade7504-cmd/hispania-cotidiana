import re
def sub(p, L):
    s = open(p, encoding='utf-8').read()
    for a, b, *n in L:
        n = n[0] if n else 1; assert s.count(a) == n, (p, a[:100], s.count(a)); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8', newline='').write(s)


s = open('../12_QC/setup16.py', encoding='utf-8').read(); s = s.replace('L("Mar del Norte",2.9,53.1,26,"sea")', 'L("Mar del Norte",2.55,52.45,24,"sea",1)'); open('../12_QC/setup16.py', 'w', encoding='utf-8').write(s)
# ---- general rules
sub('dsl16.py', [
    ('''    def on(pen, t, D): rig3.MIRROR[0] = m
''', '''    def on(pen, t, D): rig3.MIRROR[0] = m
    if isinstance(bg, tuple): ov = k.get("over") or []; k["over"] = [q for q in (ov if isinstance(ov, (list, tuple)) else [ov]) if not getattr(q, "hud", False)] or None      # no seals on maps: they zoom with them
'''),
    ('# ------------------------------------------------------------------ explaining drawings\ndef escudos', '''# ------------------------------------------------------------------ explaining drawings
def mermas(at, hits, cols=30, rows=12, gap=50, cx=960, cy=560, lost=.58):
    """a tercio on paper: its men disappear, a wave at each word"""
    n = cols * rows; o = list(range(n)); random.Random(5).shuffle(o); rank = {q: i for i, q in enumerate(o)}
    def f(pen, t, D):
        k = ease_io(prog(t, lo(at), lo(at) + .7)); g_ = sum(ease_io(prog(t, lo(a), lo(a) + .8)) for a in hits) / len(hits) * lost * n
        for i in range(int(n * k)): x, y = cx + (i % cols - (cols - 1) / 2) * gap, cy + (i // cols - (rows - 1) / 2) * gap; gone = rank[i] < g_; pen.ellipse(x, y, 15, 15, fill=(228, 212, 174) if gone else (170, 60, 50), outline=(196, 176, 140) if gone else OUT, w=2)
    return f
def hombres(kind, pts, bg, psi, act="idle", start=0, k=1.0, h=None, **kw):
    """grp with men only (even variants), at a chosen height"""
    out = []
    for i, (x, g) in enumerate(pts): kk = {a: _deal(v, i) for a, v in kw.items()}; out.append(Fig(K12(kind, start + 2 * i), x, g, h or H12(bg, g, k), psi[i % len(psi)] if isinstance(psi, list) else psi, act, **kk))
    return out
def escudos'''),
    ('def panta(', 'def _w16(s, size): return F("BOOKOSB.TTF", size).getlength(s) / 4 + 40\ndef panta('),
])
s = open('dsl16.py', encoding='utf-8').read()
if 'cx, cy - 6' not in s:      # a proper bell on the subscription card
    i = s.index('def sub_card('); s = s[:i] + '''def sub_card(pen, t, D):
    k = back_out(prog(t, .15, .5)); cx, cy = 960, 500; on = t > D * .52
    if k <= .02: return
    c = (112, 102, 98) if on else (184, 44, 38); pen.poly([(cx - 340 * k + 8, cy - 84 * k + 12), (cx + 340 * k + 8, cy - 84 * k + 12), (cx + 340 * k + 8, cy + 84 * k + 12), (cx - 340 * k + 8, cy + 84 * k + 12)], fill=(90, 66, 46, 110), outline=None, w=0); pen.poly([(cx - 340 * k, cy - 84 * k), (cx + 340 * k, cy - 84 * k), (cx + 340 * k, cy + 84 * k), (cx - 340 * k, cy + 84 * k)], fill=c, outline=OUT, w=6); pen.text((cx, cy), "SUSCRITO" if on else "SUSCRÍBETE", F("BOOKOSB.TTF", max(8, 84 * k)), fill=(252, 244, 228))
    u = back_out(prog(t, D * .52, D * .52 + .35))
    if u > .05:
        a = .28 * math.sin(t * 16) * math.exp(-max(0, t - D * .52 - .3) * 1.6); bx, by = cx, 740; R = lambda x, y: (bx + (x * math.cos(a) - y * math.sin(a)) * u, by - 90 * u + (x * math.sin(a) + y * math.cos(a)) * u); body = [R(-20, 0), R(-46, 22), R(-62, 70), R(-70, 124), R(-94, 156), R(94, 156), R(70, 124), R(62, 70), R(46, 22), R(20, 0)]; q = R(0, 172); pen.ellipse(q[0], q[1], 22 * u, 22 * u, fill=(176, 130, 44), outline=OUT, w=5); pen.poly(body, fill=(228, 180, 66), outline=OUT, w=7); pen.line([R(-34, 40), R(-46, 120)], (250, 222, 140), 10); pen.line([R(-86, 146), R(86, 146)], (176, 130, 44), 7); p_ = R(0, -8); pen.ellipse(p_[0], p_[1], 13 * u, 13 * u, fill=(228, 180, 66), outline=OUT, w=5)
        for sg in (-1, 1): [pen.line([(bx + sg * (120 + j * 34) * u, by - 30 * u), (bx + sg * (134 + j * 34) * u, by + 16 * u), (bx + sg * (120 + j * 34) * u, by + 62 * u)], (176, 40, 36), 7) for j in (0, 1)]
'''
    open('dsl16.py', 'w', encoding='utf-8', newline='').write(s)
sub('cast16.py', [('"vil": (1500, 1660)', '"vil": (1500, 1660), "mozo": (1500, 1660)')])
# ---- part a
sub('shots16a_src.py', [
    ('def T(s, at, y=130, size=56, x=960, col=PAPER): return lab(x, y, s, at, size, col, box=True)', 'def T(s, at, y=130, size=56, x=960, col=PAPER): return lab(max(x, 486 + _w16(s, size)) if y < 200 and x == 960 else x, y, s, at, size, col, box=True)'),
    ('[pen.line([(1106 + 14 * math.sin(i * .9), 150 + i * 26), (1112 + 14 * math.sin(i * .9 + .5), 164 + i * 26)], (176, 40, 36), 7) for i in range(20)]', '[pen.line([(lerp(a[0], b[0], u), lerp(a[1], b[1], u)), (lerp(a[0], b[0], u + .12), lerp(a[1], b[1], u + .12))], (176, 40, 36), 7) for a, b in zip(FR_, FR_[1:]) for u in (.05, .30, .55, .80)]'),
    ('JM = mp("fl16", 7.39, 53.27)\n', 'JM = mp("fl16", 7.39, 53.27); FR_ = [mp("fl16", *q) for q in ((7.18, 53.22), (7.20, 53.0), (7.06, 52.65), (6.72, 52.58), (7.04, 52.28), (6.76, 51.96), (6.05, 51.82))]\n'),
    (', over=[lambda pen, t, D: pen.line([(300, 505), (1300, 500)], (90, 140, 170, int(120 + 90 * math.sin(t * 5))), 20)], cam=C("full", "push", "high", (.5, .42)), name="j_espalda"', ', cam=C("wide", "push", None, (.5, .42)), name="j_espalda"'),
    ('"ems@storm", swimmers', '"ems@overcast", swimmers'), ('"jemgum@storm", [fc("nassau_d"', '"jemgum@overcast", [fc("nassau_d"'), ('"ems@storm", [Swim("nassau_n"', '"ems@overcast", [Swim("nassau_n"'),
    ('T("¿y los españoles?", w(7, "españoles", dt=-.3), 130, 60)', 'T("¿y los españoles?", w(7, "españoles", dt=-.3), 940, 60)'),
    ('top=[counter(960, 230, 0, 8, w(8, "ocho", dt=-.25)', 'top=[lambda pen, t, D: pen.text((960, 500), "?", F("BOOKOSB.TTF", 420), fill=(206, 186, 146)) if t < lo(w(8, "ocho", dt=-.3)) else None, counter(960, 230, 0, 8, w(8, "ocho", dt=-.25)'),
    ('grp("fla", [(360, 1000), (640, 1020), (930, 1030), (1240, 1020), (1560, 1000)], "amberes", [250, 262, 272, 282, 290], "idle", 0, k=1.02,', 'grp("fla", [(360, 1030), (640, 1045), (930, 1050), (1240, 1045), (1560, 1030)], "amberes", [250, 262, 272, 282, 290], "idle", 0, h=440,'),
    ('mass("mot", 13, 2, "amberes", 420, 1500, 690, 730, 90, "exige", k=.9)', 'mass("mot", 13, 2, "amberes", 420, 1500, 850, 890, 90, "exige", k=1.5)'),
    ('grp("vil", [(420, 1000), (760, 1030), (1120, 1030), (1480, 1000)], "surcos", [70, 82, 98, 110], "idle", 8, k=.92,', 'hombres("vil", [(420, 1000), (760, 1030), (1120, 1030), (1480, 1000)], "surcos", [70, 82, 98, 110], "idle", 8, k=.92,'),
    ('grp("fla", [(560, 1010), (960, 1030), (1360, 1010)], "malinas", [74, 90, 106], "idle", 4, k=1.0,', 'hombres("fla", [(560, 1010), (960, 1030), (1360, 1010)], "malinas", [74, 90, 106], "idle", 4, h=470,'),
    ('top=[grid13(960, 560, 30, 12, 50, 50, a0(39, -.6), .7, (170, 60, 50), 15), lambda pen, t, D: [pen.ellipse(960 + (i % 30 - 14.5) * 50, 560 + (i // 30 - 5.5) * 50, 19, 19, fill=(232, 216, 178), outline=None, w=0) for i in range(360) if (i * 7919 % 360) / 360 < .55 * prog(t, lo(w(39, "casi")), lo(w(39, "completos", dt=.3)))] and None, ', 'top=[mermas(a0(39, -.6), [w(39, "casi"), w(39, "nunca", dt=.2), w(39, "completos", dt=-.1)]), '),
    ('fire([(760, 1000, 60), (1160, 1000, 50)]), smoke([(760, 940, 50)], 80)', 'fire([(760, 930, 60), (1160, 930, 56)]), smoke([(760, 860, 50)], 80)'),
])
# ---- part b
sub('shots16b_src.py', [
    ('"stand", coat="black", cloth=(54, 82, 150), wp="estoque", arm="down", rear_at=w(49', '"stand", coat="black", cloth=(54, 82, 150), wp="estoque", arm="down", look="cam", rear_at=w(49'), ('900, 1010, 520, 82, "stand", coat="black", cloth=(54, 82, 150)', '900, 1010, 480, 56, "stand", coat="black", cloth=(54, 82, 150)'),
    ('call(930, 500, 440, 340, "morrión"', 'call(930, 500, 590, 430, "morrión"'), ('call(920, 500, 440, 330, "casco"', 'call(920, 500, 590, 430, "casco"'), ('call(860, 610, 440, 300, "mosquete y horquilla"', 'call(830, 600, 1010, 350, "mosquete y horquilla"'),
    ('[(560, 650), (1360, 650), (1360, 770), (560, 770), (560, 650)]', '[(560, 545), (1360, 545), (1360, 668), (560, 668), (560, 545)]'),
    ('for x in (505, 1415) for y in (410, 715)]', 'for x in (520, 1400) for y in (345, 640)]'), ('ring(x, y, 150, 95,', 'ring(x, y, 145, 118,'),
    ('stamps=[(["1567"], wt(64, "1567"), 960, 130, 84)]', 'stamps=[(["1567"], wt(64, "1567"), 1560, 160, 84)]'), ('Rider3("alba68", 960, 1010, 520, 82, "stand"', 'Rider3("alba68", 960, 1010, 470, 80, "stand"'),
    ('T("al amanecer, bajo la niebla", a0(82, .2))', 'T("al amanecer, bajo la niebla", a0(82, .2), 950)'), ('H12("elba", g, 1.35), 280', 'H12("elba", g, 1.2), 280'),
    ('lab(960, 985, "un punto = 10 hombres"', 'lab(960, 950, "un punto = 10 hombres"'), ('counter(960, 130, 0, 3000, w(77', 'counter(1080, 130, 0, 3000, w(77'),
    ('wt(75, "Jemmingen"), 640, 170, 62', 'wt(75, "Jemmingen"), 560, 235, 62'), ('wt(76, "1574"), 640, 170, 62', 'wt(76, "1574"), 520, 250, 62'),
])
# ---- part c
sub('shots16c_src.py', [
    ('X(cut(103, "se esperaba"), RC,', 'X(cut(103, "se esperaba"), 1550,'), ('wt(105, "diciembre"), 640, 170, 66', 'wt(105, "diciembre"), 540, 240, 62'),
    ('[fc("bobadilla", 960, 1040, 560, 88, "refuse", wp=None, brow="angry", mouth="talk")]', '[fc("bobadilla", 960, 1045, 640, 88, "refuse", wp=None, brow="angry", mouth="talk")]'),
    ('[fc("hallador", 960, 1035, 640, 86, "halla", at=.25)]', '[fc("hallador", 960, 960, 640, 86, "halla", at=.25)]'), ('over=[razon(4)], cam=C("full", "push"), gags=[snd(113, "tabla"', 'over=[razon(4)], cam=C("wide", "push"), gags=[snd(113, "tabla"'),
    ('((700, 360, "pike"), (880, 740, "estoque"), (1040, 1140, "estoque"), (1220, 1560, "pike"))', '((700, 360, "estoque"), (880, 740, "estoque"), (1040, 1140, "estoque"), (1220, 1560, "estoque"))'),
    ('mass("mot", 14, 3, "amberes", 420, 1500, 700, 780, 90, "idle", k=.92)', 'mass("mot", 13, 3, "amberes", 360, 1560, 860, 960, 90, "idle", k=1.5)'),
    ('grp("fla", [(360, 1000), (660, 1025), (960, 1035), (1260, 1025), (1560, 1000)], "amberes", [66, 78, 90, 102, 114], "idle", 6, k=1.02,', 'grp("fla", [(360, 1030), (660, 1045), (960, 1050), (1260, 1045), (1560, 1030)], "amberes", [66, 78, 90, 102, 114], "idle", 6, h=450,'),
    ('counter(960, 150, 1, 24, w(128, "meses", dt=-.2), w(128, "cobrar"), 100, suf=', 'counter(1090, 140, 1, 24, w(128, "meses", dt=-.2), w(128, "cobrar"), 84, suf='),
    ('wt(138, "noviembre"), 640, 170, 66', 'wt(138, "noviembre"), 540, 240, 62'),
    ('grp("fla", [(660, 1000), (930, 1030), (1210, 1010)], "amberes", [60, 90, 120], "idle", 12, k=1.02,', 'grp("fla", [(690, 1030), (950, 1050), (1210, 1035)], "amberes", [60, 90, 120], "idle", 12, h=430,'),
    ('mass("fla", 14, 2, "amberes", 480, 1440, 690, 730, 90, "idle", k=.92)', 'mass("fla", 12, 2, "amberes", 480, 1440, 850, 890, 90, "idle", k=1.5)'),
    ('x, 760, H12("amberes", 760, 1.0), 90, "idle", route=[(x, 760), (x2, 1060)]', 'x, 850, 170, 90, "idle", route=[(x, 850), (x2, 1050)]'),
    ('FUE = [(330, 640, 70), (560, 600, 46), (1120, 560, 60), (1560, 640, 80)]', 'FUE = [(150, 520, 74), (790, 520, 56), (1010, 330, 66), (1290, 505, 58), (1800, 500, 78)]'),
    ('dead("fla", [(420, 860), (760, 960), (1220, 880), (1560, 980)], "amberes", 20) + [fc(K12("fla", 7), 980, 1010, 440, 88, "kneel"', 'dead("fla", [(420, 930), (760, 1020), (1290, 960), (1600, 1030)], "amberes", 20, k=2.9) + [fc(K12("fla", 7), 1000, 1040, 460, 88, "kneel"'),
    ('for i in range(5)) if t > lo(w(147, "cuatro", dt=-.4 + (d_ - 4) * .16))] and None, ', 'for i in range(5)) if t > lo(a0(147, .1) if d_ == 4 else w(147, "cuatro", dt=-.4 + (d_ - 4) * .16))] and None, T("una consecuencia inmediata", w(147, "consecuencia", dt=-.1), 230, 56), '),
    ('grp("fla", [(420, 1000), (700, 1015), (1220, 1015), (1500, 1000)], "gante", [60, 72, 108, 120], "idle", 22, k=1.02, look={"each": [80, "cam", "cam", 100]}) + [fc("nassau", 960, 1010, 540, 88, "talk", wp=None)]', 'hombres("fla", [(420, 1005), (700, 1020), (1220, 1020), (1500, 1005)], "gante", [60, 72, 108, 120], "idle", 22, h=530, look={"each": [80, "cam", "cam", 100]}) + [fc(K12("fla", 40), 960, 1025, 550, 88, "talk", wp=None)]'),
    ('"amberes@bluehour", grp', '"amberes@sunset", grp'),
])
# ---- part d
sub('shots16d_src.py', [
    ('X(L1(154), TR, "parch"', 'X(L1(154), TR, "parch"'), ('key="paper", cam=C("wide", "push"), name="e_naciones"', 'key="paper", cam=C("wide", None), name="e_naciones"'), ('"italianos", 270, "italianos"', '"italianos", 330, "italianos"'), ('"valones", 610, "valones"', '"valones", 640, "valones"'), ('"borgoñones", 1310,', '"borgoñones", 1275,'), ('"irlandeses", 1650,', '"irlandeses", 1590,'),
    ('fc(K12("vil", 1), 1540, 990, 450, 118, "refuse", wp=None)', 'fc(K12("vil", 4), 1540, 990, 450, 118, "refuse", wp=None)'),
    ('T("el núcleo, la élite", w(162, "núcleo", dt=-.1))', 'T("el núcleo, la élite", w(162, "núcleo", dt=-.1), 950)'),
    ('CU(L1(165), TR,', 'CU(L1(165), 1630,'),
    ('squadron(400, 340, 9, 5, 40, 32, scale=.84,', 'squadron(400, 340, 9, 5, 40, 32, scale=.84, shot=False,'), ('squadron(960, 340, 9, 5, 40, 32, scale=.84,', 'squadron(960, 340, 9, 5, 40, 32, scale=.84, shot=False,'), ('squadron(1520, 340, 9, 5, 40, 32, scale=.84,', 'squadron(1520, 340, 9, 5, 40, 32, scale=.84, shot=False,'), ('squadron(680, 700, 9, 5, 40, 32, scale=.9,', 'squadron(680, 700, 9, 5, 40, 32, scale=.9, shot=False,'), ('squadron(1240, 700, 9, 5, 40, 32, scale=.9,', 'squadron(1240, 700, 9, 5, 40, 32, scale=.9, shot=False,'),
    ('(("es43", 260), ("ita", 540), ("val", 820), ("ale", 1100), ("bor", 1380), ("irl", 1660))', '(("es43", 310), ("ita", 570), ("val", 830), ("ale", 1090), ("bor", 1350), ("irl", 1610))'), ('key="paper", cam=C("wide", "push"), name="e_generaciones"', 'key="paper", cam=C("wide", None), name="e_generaciones"'),
    ('wt(170, "Nieuwpoort"), 760, 170, 66', 'wt(170, "Nieuwpoort"), 560, 300, 62'),
    ('[Prop3(960, 1010, 620, cross16)]', '[Prop3(960, 940, 640, cross16)]'),
    ('mass("mot", 12, 2, "amberes", 460, 1460, 700, 760, 90, "exige", k=.92), incendio(FUE)', 'mass("mot", 12, 2, "amberes", 460, 1460, 880, 960, 90, "exige", k=1.5), incendio(FUE)'),
    ('poster16(1240, 540, "ROCROI", "1643", w(193, "Rocroi", dt=-.3), 0)', 'poster16(1240, 540, "ROCROI", "1643", w(193, "gustado", dt=.2), 0)'),
])
print('ok')
