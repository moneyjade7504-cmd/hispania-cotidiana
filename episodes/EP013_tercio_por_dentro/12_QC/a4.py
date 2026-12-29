import json
def patch(p, subs):
    s=open(p,encoding='utf-8').read()
    for a,b,*n in subs:
        n=n[0] if n else 1; assert s.count(a)==n,(p,a[:95],s.count(a)); s=s.replace(a,b)
    open(p,'w',encoding='utf-8',newline='').write(s)
patch('act3.py',[
 ('q.update(dict(ln=1.32) if hb else {});','q.update(dict(ln=1.32) if hb else dict(ln=q.get("behind", .4) + max(.62, 1.68 - float(at[1]))) if fl else {});'),
 ('rig = Rig(x, g, h, key or self.key, pitch=k.get("pitch", 8), persp=k.get("persp", .10)); G = None','rig = Rig(x, g + (0 if k.get("dip") is None else keyed(k["dip"], t) * h), h, key or self.key, pitch=k.get("pitch", 8), persp=k.get("persp", .10)); G = None'),
 ('wl = int((g - keyed(k["dip"], t) * h) * SS)','wl = int(g * SS)'),
 ('(-.02, .40 * sd, .83)','(.03, .33 * sd, .765)'), ('(.5, -.2 * sd, -.6)})','(.6, .1 * sd, -.8)})'),
 ('lean=14, hp=24, eyes="half", brow="focused"), [("quill"','lean=12, hp=15, eyes="half", brow="focused"), [("quill"'),
])
m=json.load(open('maps/europa13.json',encoding='utf-8')); m['labels']=[l for l in m['labels'] if l['text']!='FLANDES']; m['places']=[p for p in m['places'] if p['name']!='Rocroi']; json.dump(m,open('maps/europa13.json','w',encoding='utf-8'),ensure_ascii=False)
patch('cast13.py',[
 ('ER = {k: (1536, 1610) for k in N}','N["smayor_c"] = dict(N["smayor"], hat=None); N["carlos36c"] = dict(N["carlos36x"], hat=None)\nER = {k: (1536, 1610) for k in N}'),
 ('"carlos36x": (1530, 1546),','"carlos36x": (1530, 1546), "carlos36c": (1530, 1546),'),
 ('KE = {','KE = {"enf": (1500, 1700), '),
 ('    elif kind == "es03":','    elif kind == "enf": sp, w = S(**dict(q, beard=r.choice(["short", "full", "stubble"])), torso="rags", c1=(238, 232, 218), c2=(200, 190, 170), legs="breeches", hose=sk, barefoot=True, puff=False, belt=None, bandage=i % 2 == 0), None\n    elif kind == "es03":'),
])
patch('shots13_src.py',[
 ('lab(MU[0], MU[1] + 84, "río Elba", w(2, "Elba"), 34, box=True)','lab(MU[0] + 150, MU[1] + 40, "río Elba", w(2, "Elba"), 34, box=True)'),
 ('top=[lab(960, 130, "príncipes protestantes"','top=[lab(960, 980, "príncipes protestantes"'),
 ('[Rider3("carlos47", 960, 1020, 520, 74,','[Rider3("carlos47", 960, 1000, 420, 74,'), ('w(10, "Mühlberg", dt=-.1), 110, 150)]','w(10, "Mühlberg", dt=-.1), 100, 985)]'),
 ('[Rider3("carlos47", 960, 1020, 540, 78,','[Rider3("carlos47", 960, 1010, 430, 78,'),
 ('"parch", pyr_men(), under=[pyramid()], over=[lambda pen, t, D: route(','"parch", pyr_men(), under=[pyramid()], over=[lambda pen, t, D: route('),
 ('crossed(480, 560, 120,','crossed(480, 690, 120,'), ('crossed(960, 560, 120,','crossed(960, 690, 120,'), ('crossed(1440, 560, 120,','crossed(1440, 690, 120,'),
 ('66, "shout", wp="halberd", look="cam", mouth="talk")','66, "idle", wp="halberd", look="cam", mouth="talk")'), ('call(540, 420, 260, 330, "alabarda"','call(540, 360, 300, 250, "alabarda"'),
 ('cam=C("wide", "push", None, (.5, .45)), name="a_extiende")','cam=C("extreme_wide", None), name="a_extiende")'), ('cam=C("wide", "push", None, (.5, .45)), name="a_lenguas")','cam=C("extreme_wide", None), name="a_lenguas")'),
 ('t_in=w(67, "tres", dt=-.2)','t_in=a0(67, .2)'), ('t_in=w(67, "tres", dt=.1)','t_in=w(67, "compañía", dt=-.1)'), ('t_in=w(67, "tres", dt=.4)','t_in=w(67, "combinaba", dt=-.1)'),
 ('880, 1040, 610, 62, "musket"','820, 1040, 590, 36, "musket"'), ('call(1050, 520, 1420, 420, "mosquete"','call(1120, 575, 1440, 420, "mosquete"'),
 ('860, 1030, 600, 56, "musket"','800, 1030, 590, 34, "musket"'), ('call(1150, 760, 1480, 640, "horquilla"','call(1130, 760, 1480, 660, "horquilla"'),
 ('powderhorn(1560, 560, 110)','powderhorn(1500, 520, 100)'), ('lab(1560, 720, "la pólvora"','lab(1500, 690, "la pólvora"'),
 ('over=[lab(960, 130, "el terreno"','top=[lab(960, 130, "el terreno"'),
 ('CU(L1(81), RC, "smayor", "despacho", 80, "write"','CU(L1(81), RC, "smayor_c", "despacho", 80, "write"'),
 ('fig("smayor", 760, 1000, 600, 84, "write"','fig("smayor_c", 760, 1000, 600, 84, "write"'), ('fig("smayor", 960, 1000, 600, 88, "write"','fig("smayor_c", 960, 1000, 600, 88, "write"'),
 ('fig("carlos36x", 960, 985, 580, 90, "write"','fig("carlos36c", 960, 985, 580, 90, "write"'),
 ('520 - j * 150 + 60, 1010 - j * 16, 470, 40','880 - j * 170, 1015 - j * 16, 470, 40'), ('lab(1000 + 110 * i, 300, s_, w(98, "varias", dt=i * .25), 46, box=True)','lab(560 + 250 * i, 180, s_, w(98, "varias", dt=i * .25), 50, box=True)'),
 ('bed13(560, 1010, 480, K12("ps", 80))','bed13(560, 1010, 480, K12("enf", 0))'), ('bed13(1400, 1010, 480, K12("ar", 140)','bed13(1400, 1010, 480, K12("enf", 1)'),
 ('[Rider3(K12("fr03", 6), 1500, 1000, 470, 220','[Rider3(K12("fr03", 6), 1400, 1000, 430, 220'),
 ('for i in range(7) if t > 1.0 + i * .28]]','for i in range(7) if t > 1.0 + i * .28], lambda pen, t, D: pen.poly([(905, 985), (1045, 985), (1015, 800), (935, 800)], fill=(70, 52, 42), outline=OUT, w=4) if t > 3.0 else None]'),
])
