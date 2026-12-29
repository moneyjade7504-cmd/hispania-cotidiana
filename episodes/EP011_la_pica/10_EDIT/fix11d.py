from fix11h import sub, rd, wr
LON, EGU = '"Sancho de Londoño, «Discurso sobre la disciplina militar»", "escrito en 1568 · Bruselas, 1589"', '"Martín de Eguíluz, «Milicia, discurso y regla militar»", "Madrid, 1592"'
DHL, DLE = '"Real Academia Española, «Diccionario histórico de la lengua española»", "s. v. «pica»"', '"Real Academia Española, «Diccionario de la lengua española»", "s. v. «pica seca»"'
d = rd('dsl11.py')
assert 'def src(' not in d
d += '''

# ------------------------------------------------------------------ real sources on screen (every text here was checked: 00_RESEARCH/fuentes.md)
def src(a, b, at, x1=1880, y=1000):
    """source strip, bottom right: a = author and work, b = date / edition"""
    def f(pen, t, D):
        u = prog(t, lo(at), lo(at) + 0.35)
        if u <= 0: return
        fa, fb = F("BOOKOSBI.TTF", 29), F("BOOKOSI.TTF", 26); w_ = max(fa.getlength(a), fb.getlength(b)) + 120; k = int(240 * u); x0 = x1 - w_ + (1 - ease_out(u)) * 60
        pen.poly([(x0, y - 48), (x1, y - 48), (x1, y + 48), (x0, y + 48)], fill=(244, 234, 208, k), outline=INKC + (k,), w=3); pen.poly([(x0, y - 48), (x0 + 12, y - 48), (x0 + 12, y + 48), (x0, y + 48)], fill=(176, 40, 36, k), outline=None)
        for sg in (-1, 1): pen.poly([(x0 + 52, y - 16), (x0 + 52 + sg * 26, y - 22), (x0 + 52 + sg * 26, y + 14), (x0 + 52, y + 20)], fill=(252, 248, 232, k), outline=INKC + (k,), w=3)
        pen.text((x0 + 96, y - 19), a, fa, fill=PAPER, alpha=k, anchor="lm"); pen.text((x0 + 96, y + 20), b, fb, fill=(130, 70, 50), alpha=k, anchor="lm")
    return f


def cite(rows, size=62, y=470):
    """verbatim quotation: rows = [(line, word time)], each line inked when the voice reaches it"""
    def f(pen, t, D):
        fnt = F("BOOKOSBI.TTF", size); w_ = max(fnt.getlength(r_[0]) for r_ in rows) / 2 + 90; h_ = len(rows) * size * 0.78 + 70
        pen.poly([(960 - w_, y - h_), (960 + w_, y - h_ - 8), (960 + w_ + 8, y + h_), (960 - w_ + 6, y + h_ + 8)], fill=(246, 238, 216), outline=OUT, w=5); pen.line([(960 - w_ + 34, y - h_ + 34), (960 - w_ + 34, y + h_ - 30)], RED_, 7)
        for i, (s, at) in enumerate(rows):
            u = prog(t, lo(at) - 0.1, lo(at) + 0.45)
            if u > 0: pen.text((960 + 12, y + (i - (len(rows) - 1) / 2) * size * 1.5), s, fnt, fill=PAPER, alpha=255 * u)
    return f


def cover(x, y, title, author, year, at, tilt=0.0, s=1.0):
    """an old title page in the style of the channel (a drawing, not a facsimile)"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + 0.45))
        if u <= 0.02: return
        hw, hh = 215 * s, 300 * s; yy = y + (1 - u) * 200; c, n = math.cos(tilt), math.sin(tilt); P = lambda a, b: (x + a * c - b * n, yy + a * n + b * c)
        pen.poly([P(-hw + 14, -hh + 14), P(hw + 14, -hh + 14), P(hw + 14, hh + 14), P(-hw + 14, hh + 14)], fill=(110, 74, 48), outline=OUT, w=5); pen.poly([P(-hw, -hh), P(hw, -hh), P(hw, hh), P(-hw, hh)], fill=(246, 236, 208), outline=OUT, w=5)
        pen.line([P(-hw + 18, -hh + 18), P(hw - 18, -hh + 18), P(hw - 18, hh - 18), P(-hw + 18, hh - 18), P(-hw + 18, -hh + 18)], (150, 110, 70), 3)
        for i, l in enumerate(title): pen.text(P(0, -hh + 74 * s + i * 46 * s), l, F("BOOKOSB.TTF", (38 if i == 0 else 30) * s), fill=(150, 40, 34) if i == 0 else PAPER)
        ren.saltire(pen, P(0, 62 * s), 52 * s, RED_, 3); pen.text(P(0, hh - 108 * s), author, F("BOOKOSBI.TTF", 27 * s), fill=PAPER); pen.text(P(0, hh - 60 * s), year, F("BOOKOSB.TTF", 36 * s), fill=PAPER)
    return f
'''
wr('dsl11.py', d)
def ins(name, extra, kw='top'):
    """append an overlay to one shot's top list"""
    s = rd('shots11_src.py'); ls = s.split('\n'); i = next(k for k, l in enumerate(ls) if f'name="{name}"' in l); l = ls[i]
    if 'top=[' in l:
        a = l.index('top=[') + 5; dep = 1; b = a
        while dep: dep += {'[': 1, ']': -1}.get(l[b], 0); b += 1
        l = l[:b - 1] + ', ' + extra + l[b - 1:]
    else:
        assert 'top=' not in l, name; l = l.replace(f'name="{name}"', f'top=[{extra}], name="{name}"')
    ls[i] = l; wr('shots11_src.py', '\n'.join(ls))
ins('q_rae', f'src({DHL}, w(13, "Diccionario"))')
ins('londono', f'src({LON}, w(16, "tratado"))')
ins('q_palmos', f'lab(960, 830, "«…si tiene 26 palmos de vara española»", w(16, "veintiséis"), 50), src({LON}, a0(16))')
ins('q_reina', f'src({EGU}, w(19, "la reina"))')
ins('t_fuerza', f'src({LON}, w(75, "porque"))')
ins('t_ordenanza', 'src("Ordenanza de Génova, dada por Carlos V", "15 de noviembre de 1536", w(68, "organizó"))')
ins('p_rae2', f'src({DLE}, w(82, "diccionario"))')
ins('m_guardia', f'src({LON}, w(87, "Londoño"))')
ins('m_contrapeso', f'src({LON}, a0(87))')
ins('m_palmos', f'src({EGU}, w(88, "aconsejaba"))')
ins('m_formacion', 'src("«Los pasos a compás y la distancia / era en los escuadrones tan medida…»", "Juan Rufo, «La Austriada», 1584", w(92, "formación"))')
ins('i_pasar', 'src("Documentada hacia 1550: Alonso de Santa Cruz, «Crónica del emperador Carlos V»", "según el Diccionario histórico de la RAE", w(117, "pasar por"))')
ins('i_seca', 'src("«…con trabajo y sin utilidad o graduación»", "Diccionario de autoridades, RAE, 1737", w(118, "trabajar"))')
s = rd('shots11_src.py'); ls = s.split('\n')
def rep(name, f):
    i = next(k for k, l in enumerate(ls) if f'name="{name}"' in l); n = f(ls[i]); assert n != ls[i], name; ls[i] = n
rep('t_fuerza', lambda l: l.replace('bt(["«la fuerza de los escuadrones»"], w(75, "la fuerza"), 60, 200)', 'cite([("«…pues ellas, entre gente de a pie,", w(75, "entre")), ("son la fuerza de los escuadrones…»", w(75, "la fuerza"))], 54, 210)'))
rep('m_cita', lambda l: l[:l.index('top=')] + f'top=[cite([("«En efecto no hay ningún bote", w(91, "no hay")), ("tan bueno y seguro,", w(91, "tan")), ("como metiendo el pie»", w(91, "como"))]), src({EGU}, w(91, "no hay"))], look=PAP, name="m_cita")')
rep('i_1626', lambda l: l[:l.index('top=')] + 'top=[cite([("«…pudiendo arrastrar una pica en Flandes", a0(116, 0.1)), ("y asaltar al más torreado castillo", a0(116, 0.7)), ("de enemigos…»", a0(116, 1.2))], 56), src("Jerónimo de Alcalá Yáñez, «El donado hablador Alonso», 2.ª parte", "1626 · citado por el Diccionario histórico de la RAE", w(116, "1626", dt=-0.5))], look=PAP, name="i_1626")')
rep('cta_fuentes', lambda l: 'S_(L1(22), NOW, "parch", top=[cover(420, 500, ["DISCURSO", "sobre la disciplina", "militar"], "Sancho de Londoño", "1568", a0(22, 0.0) if False else Ab(cut(22, "con fuentes") + 0.05), -0.05), cover(960, 480, ["MILICIA,", "discurso y regla", "militar"], "Martín de Eguíluz", "1592", w(22, "fuentes", dt=0.1), 0.02), cover(1500, 500, ["DICCIONARIO", "histórico de la", "lengua española"], "Real Academia Española", "DHLE", w(22, "reales", dt=-0.1), 0.05), lab(960, 920, "fuentes reales", w(22, "reales"), 70)], look=PAP, name="cta_fuentes")'.replace('a0(22, 0.0) if False else ', ''))
wr('shots11_src.py', '\n'.join(ls))
