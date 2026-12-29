import re
def patch(p, subs):
    s = open(p, encoding='utf-8').read()
    for a, b, *n in subs:
        n = n[0] if n else 1; assert s.count(a) == n, (p, a[:90], s.count(a)); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8', newline='').write(s)


patch('rig3.py', [('ImageFilter.GaussianBlur(max(1.0, bl * h * SS / z))', 'ImageFilter.GaussianBlur(float(max(1.0, bl * h * SS / z)))')])
patch('light15.py', [('(255, 226, 168), .46)', '(255, 226, 168), .32)'), ('(255, 190, 104), .56)', '(255, 190, 104), .34)'), ('(255, 140, 76), .46)', '(255, 140, 76), .34)'), ('(255, 178, 130), .46)', '(255, 178, 130), .34)')])
patch('gym15.py', [('V(sh * .5, .5, 0), V(sh, 1.06, 0)', 'V(sh * .5, .5, 0), V(sh, .985, 0)'), ('for y in (.94, .86, .83,', 'for y in (.90, .82, .79,')])
patch('dsl15.py', [
    ('    return f\n\n\n# ------------------------------------------------------------------ drawings on parchment\ndef forearm', '    f.hud = True; return f\n\n\n# ------------------------------------------------------------------ drawings on parchment\ndef forearm'),
    ('    if base in OPEN or base in', '    hud = [q for q in ov if getattr(q, "hud", False)]; ov = [q for q in ov if not getattr(q, "hud", False)]\n    if hud: tp = k.get("top") or []; k["top"] = (list(tp) if isinstance(tp, (list, tuple)) else [tp]) + hud\n    if base.startswith("aereo") or base in ("practica", "mini"): k.setdefault("amount", .4)\n    if base in OPEN or base in'),
    ('t0=0.0, per=3.4, **k)', 't0=0.0, per=3.4, seat=.31, **k)'), ('self.hx, self.sd, self.t0, self.per = x, side, t0, per', 'self.hx, self.sd, self.t0, self.per, self.st = x, side, t0, per, seat'),
    ('lift = .40 * e + .22 * math.sin(math.pi * e)', 'lift = self.st * e + .20 * math.sin(math.pi * e)'), ('x = self.hx; lift = .40\n', 'x = self.hx; lift = self.st\n'), ('lift = .40 * (1 - e) + .10', 'lift = self.st * (1 - e) + .10'),
    ('pen.ellipse(x, y + size * .95, size * .8 * u, size * .13 * u, fill=(120, 94, 66, 70), outline=None, w=0);', '(pen.ellipse(x, y + size * .95, size * .8 * u, size * .13 * u, fill=(120, 94, 66, 70), outline=None, w=0) if s else None);')])
patch('shots15a_src.py', [
    ('X(cut(23, "y a cavar"), M2', 'X(cut(23, "y a cavar") + .22, M2'), ('X(cut(23, "a pelear"), M2', 'X(cut(23, "a pelear") - .12, M2'),
    ('hz=470, carry="sack", look="cam")], cam=C("wide", "push"), name="m_sacos"', 'hz=470, carry="sack", sackcol=(232, 214, 170), look="cam")], cam=C("wide", "push"), name="m_sacos"')])
s = open('shots15b_src.py', encoding='utf-8').read(); s = s.replace('690 + 270', '690 + 270'); open('shots15b_src.py', 'w', encoding='utf-8', newline='').write(s)
patch('shots15b_src.py', [
    ('over=[chirho(960, 250, 120)]', 'over=[chirho(960, 300, 100)]'), ('meses15(w(79, "cuatro", dt=-.5), .16)', 'meses15(a0(79, .5), .3)'),
    ('H12("rio15", 760, .86), 90, "rio15", 860,', 'H12("rio15", 820, 1.25), 90, "rio15", 930,'), ('[Swim("marco_s", 960, 760,', '[Swim("marco_s", 960, 820,'), ('"rio15", 420, 1560, 660, 780, 8, 0, .84, False)', '"rio15", 360, 1600, 680, 800, 8, 0, 1.2, False)'),
    ('860, 700, H12("rio15", 700, .86), 90, "rio15", 760,', '820, 760, H12("rio15", 760, 1.25), 90, "rio15", 840,'), ('1240, 660, H12("rio15", 660, .86), 90, "rio15", 700,', '1260, 720, H12("rio15", 720, 1.2), 90, "rio15", 780,'),
    ('call(1120, 740, 1440, 430,', 'call(1120, 740, 1360, 430,'), ('1000 - 1.06 * 560', '1000 - .985 * 560'),
    ('src(*JOS, w(106, "tres"), y=1014)]', 'src(*JOS, w(106, "tres"), y=1014), lab(960, 110, "la carga de un soldado", a0(106, .2), 56, box=True)]'),
    ('X(cut(105, "y acabó"), 67', 'X(cut(105, "y acabó") + .2, 67')])
patch('shots15c_src.py', [
    ('X(L1(136), M2, "parch", top=[cite(', 'X(cut(136, "no cortar") - .1, VE, "scrib", [tbl(960, 1030, 600, .95), fig("vegecio", 960, 1000, 590, 88, "write", look=None)], top=[lab(960, 130, "el título de un capítulo", w(136, "título", dt=-.2), 52, box=True)], cam=C("full", "push"), name="e_resume")\nX(L1(136), M2, "parch", top=[cite('),
    ('src(*VEG("I, 12"), w(136, "capítulo", dt=-.4))', 'src(*VEG("I, 12"), w(136, "no cortar"))'), ('lab(1420, 640, "¡descubierto!"', 'lab(1370, 560, "¡descubierto!"'), ('lab(1440, 560, "bien cubierto"', 'lab(1350, 420, "bien cubierto"'),
    ('Prop3(1240, 1000, 560, lambda rig, t: horse15(rig, t, 24))', 'Prop3(1200, 1000, 420, lambda rig, t: horse15(rig, t, 24))'), ('Prop3(960, 990, 560, lambda rig, t: horse15(rig, t, 62)), Vault("marco_r", 960, 1000, 520,', 'Prop3(960, 990, 430, lambda rig, t: horse15(rig, t, 62)), Vault("marco_r", 960, 1000, 470,'),
    ('Prop3(960, 990, 560, lambda rig, t: horse15(rig, t, 118)), Vault("marco_c", 960, 1000, 520,', 'Prop3(960, 990, 430, lambda rig, t: horse15(rig, t, 118)), Vault("marco_c", 960, 1000, 470,'),
    ('lab(1500, 560, "cuatro codos", w(162', 'lab(1370, 560, "cuatro codos", w(162'), ('X(cut(159, "y un lugar"), 70', 'X(cut(159, "y un lugar") + .2, 70'),
    ('[Rider3(K12("eq", 4), 960, 1000, 480, 62,', '[Rider3(K12("eq", 4), 930, 1010, 400, 60,'),
    ('X(L1(188), PO, "parch", top=[coins(790, 470, 2,', 'X(L1(188), PO, "parch", [fc(K12("has", 8), 400, 930, 580, 74, "manos", sh=None, wp=None, down=False)], top=[coins(990, 470, 2,'), ('lab(960, 740, "2 óbolos al día"', 'lab(1170, 740, "2 óbolos al día"'),
    (', chirho(960, 200, 70)], cam', '], cam'), ('fill=(240, 226, 190, 120), outline=None, w=0)], top=[lab(1330, 960', 'fill=(240, 226, 190, 96), outline=(150, 110, 70), w=8)], top=[lab(1330, 960'),
    ('"una mezcla", "s. IV", w(196, "escogidos", dt=.1), -.02, 1.05)', '"una mezcla", "s. IV", a0(196, .2), -.02, 1.05)'),
    ('top=[lab(960, 980, "se empezaba"', 'top=[lab(960, 130, "se empezaba"'),
    ('X(L1(224), NOW, "parch", [], top=[icons15([("comida", 420, 480, "la marcha", w(224, "marcha", dt=-.1)), ("espada", 960, 480, "el poste", w(224, "poste", dt=-.1)), ("pico", 1500, 480, "la pala", w(224, "pala", dt=-.1))], 190)]', 'X(L1(224), M2, "parch", [fc("marco_g", 400, 900, 520, 78, "idle", t_in=w(224, "marcha", dt=-.2), **PK), fig("marco_r", 930, 900, 520, 74, "palo", look="cam", wp="madera", sh="mimbre", t_in=w(224, "poste", dt=-.2)), fc("marco_r", 1500, 900, 520, 98, "dig", t_in=w(224, "pala", dt=-.2))], top=[lab(960, 130, "¿qué parte es más dura?", a0(224, .2), 60, box=True)] + [lab(x, 985, s_, w(224, q_), 46, box=True) for x, s_, q_ in ((400, "la marcha", "marcha"), (930, "el poste", "poste"), (1500, "la pala", "pala"))]')])
print('ok')
