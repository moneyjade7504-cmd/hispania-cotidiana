import re
def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s): open(p, 'w', encoding='utf-8').write(s)
def sub(p, *prs):
    s = rd(p)
    for a, b in prs: assert s.count(a) == 1, (p, a[:60], s.count(a)); s = s.replace(a, b)
    wr(p, s)
sub('scenery.py', ('if mood not in ("day", "warm", "candle", "night"):', 'if mood not in ("day", "warm", "warmout", "candle", "night"):'),
 ('    elif mood == "warm":\n', '    elif mood == "warmout":   # v9: golden light in the open air (no ceiling beam, no herbs)\n        lay, x = _shaft(seed); base.alpha_composite(lay); base.alpha_composite(_cloud_shadows(t, seed)); base.alpha_composite(_birds(t, seed)); base.alpha_composite(_grass_frame(seed))\n        return _corners(base.convert("RGB"), 0.3)\n    elif mood == "warm":\n'))
sub('civil.py', ('"focused": ((0.12, -0.12), (0.31, -0.10))}[b]', '"focused": ((0.12, -0.12), (0.31, -0.10)), "worried": ((0.11, -0.19), (0.30, -0.12))}.get(b, ((0.11, -0.13), (0.31, -0.13)))'))
s = rd('world11.py'); ls = s.split('\n')
i = next(k for k, l in enumerate(ls) if 'framed Burgundy cross' in l)
ls[i] = '    pen.poly([(630, 190), (1300, 190), (1300, 570), (630, 570)], fill=(236, 226, 200), outline=(96, 68, 46), w=12)      # framed map of Europe'
del ls[i + 1]
j = next(k for k, l in enumerate(ls) if 'pen.poly([(1560, 820)' in l)
ls[j] = '    im = texture(comp(img, pen), seed=6, s=0.02); im.paste(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps", "europa43.png")).convert("RGB").resize((640, 360), Image.LANCZOS), (645, 200)); return im'
wr('world11.py', '\n'.join(ls).replace('import math, random\n', 'import math, os, random\n', 1))
m = rd('maps/italia11.json'); wr('maps/italia11.json', re.sub(r', \{"text": "REINO DE NÁPOLES".*?\}', '', m, count=1))
sub('formation.py', ('            if ez < 1: tip', '''            if erizo is not None:   # longer, splayed pikes so the hedgehog reads at once
                if view == "front": tip = (x + (u - 0.5) * hh * 4.2, g + hh * 0.42 + bob)
                elif view == "side": tip = (x + d * hh * 2.3, sh[1] - hh * 0.05 + bob)
                lw *= 1.25
            if ez < 1: tip'''))
sub('pica.py', ('    for nm in hot: r_', '    for nm in (hot if k.get("show", k.get("marks", False)) or hum.act == "guardia" else ()): r_'))
sub('build11.py', ("wr('ep11.py', out)\n", '''out = sub(out, 'img = scenery.enhance(img, t, mood, atm, seed)', 'img = scenery.enhance(img, t, "warmout" if mood == "warm" and getattr(fn, "key", "") != "interior" else mood, atm, seed)')
wr('ep11.py', out)
'''))
sub('shots11_src.py',
 ('top=[lab(1330, 620, "terraplén", w(4, "terraplén"), 60)]', 'over=[call(1180, 880, 1330, 720, "terraplén", w(4, "terraplén"), 50)]'),
 ('R_("gendarme", 1, 430, 0, 1010, 470, 1, "rear", 0, 3', 'R_("gendarme", 1, 620, 0, 1010, 400, 1, "rear", 0, 3'),
 ('top=[lab(960, 900, "¿inventores?", w(26, "inventaron"), 66), crossed(960, 900, 110, w(26, "españoles", dt=-0.1))]', 'top=[lab(1480, 420, "¿inventores?", w(26, "inventaron"), 70), crossed(1480, 420, 120, w(26, "españoles", dt=-0.1))]'),
 ('lab(1400, 560, "posición fortificada"', 'lab(1330, 440, "posición fortificada"'),
 ('rt([(960, 800), q], w(105, "todos"), 0.7, HOT)', 'rt([(960, 800), q], w(105, "todos", dt=-0.4), 0.7, HOT)'),
 ('G("coselete", 3, 260, 230, 1000, 400, 1, "hit", 136', 'G("coselete", 3, 420, 230, 1000, 400, 1, "hit", 136'),
 ('cam=C("wide", "handheld", "dutch"), over=bfx(22)', 'cam=C("wide", "handheld"), over=bfx(22)'),
 ('1, "bote", t1=w(90, "el pie izquierdo", dt=-0.1)', '1, "bote", marks=True, t1=w(90, "el pie izquierdo", dt=-0.1)'))
sub('preview.py', ('import ep10\nfrom ep10', 'import ep11\nfrom ep11'), ('ep10.HERE', 'ep11.HERE'), ('ep10.TOTAL', 'ep11.TOTAL'), ('EP010_preview_', 'EP011_preview_'), ('Pool(6)', 'Pool(11)'))
