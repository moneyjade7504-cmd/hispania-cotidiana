# =================================================================== v23 DSL additions (spliced after dsl22 by build23.py)
import cast23, world23, gym23
from cast23 import K12
from gym23 import pira23, carro23, columna23, lapida23, olla23
world12.IND.update({"estudio23": None, "sala23": None})
def hostx(end, act="talk", size=.80, psi=84, bg="estudio23", **k): return CU(end, 2026, "host", bg, psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))
OPEN.update({"salas23": (), "puerto23": (), "norte23": ("hierba",), "pantano23": ("hierba",), "gergovia23": ("hierba",), "ladera23": ("hierba",), "fuerte23": (), "danubio23": (), "rin23": (), "lamb23": (), "obra23": ()})
BB.update({"mun23": (-13.725, 28.0, 44.725, 53.0), "gerg23": (-.823, 44.4, 8.423, 48.0), "afr23": (0.0, 32.606, 14.0, 38.994), "lim23": (-1.756, 43.0, 27.756, 54.0), "cim23": (-22.674, 36.0, 34.674, 58.0)})
HA = ("Historia Augusta, «Vida de Adriano»", "10"); TAC = lambda c: ("Tácito, «Anales»", c); MARI = ("Plutarco, «Vida de Mario»", "13"); INS = ("Inscripción de Lambaesis", "CIL VIII 18042"); GAL = lambda c: ("Julio César, «La guerra de las Galias»", c)
VERDE = (50, 120, 70); TRIGO, CEBADA = dict(grano=(236, 200, 120), grano2=(252, 230, 166)), dict(grano=(150, 124, 92), grano2=(186, 160, 120))
MIM = dict(sh="mimbre", wp="madera")
def palos23(pairs, bg="campus", start=0, act="palo", **k):
    """recruits of the year 70 at their posts: [(x of the post, g, k, side)]"""
    out = []
    for i, (x, g, q, sd) in enumerate(pairs):
        h = H12(bg, g, q); who = (k.get("who") or {}).get(i, K12("tir", start + i)); kk = {a: b for a, b in k.items() if a != "who"}; out += [Prop3(x, g - 8, h, lambda rig, t: post15(rig, t)), Fig(who, x + sd * h * .50, g + 10, h, 138 if sd > 0 else 42, act, **dict(dict(off=i * .31, per=.95 * (1 + .05 * (i % 3)), look=104 if sd > 0 else 76, **MIM), **kk))]
    return out
def muralla23(xs, kind, act="rguard", start=0, h=350, psi=None, cy=412, **kw):
    """defenders behind the palisade of the camp of Gergovia, seen from the attackers' side"""
    return [Clip(K12(kind, start + i) if kind in cast12.KERA else kind, x, cy + .52 * h, h, 78 + 24 * i / max(1, len(xs) - 1) if psi is None else psi, act, cy, look="cam", seed=.23 * i % 1, **{a: _deal(b, i) for a, b in kw.items()}) for i, x in enumerate(xs)]
def espada23(x, y, e, kind="madera", at=-9, ang=0.0, a2=None):
    """paper swords: the wooden one of the recruits (thick) or the steel gladius"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .4))
        if u < .03: return
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); P = lambda L: [(x + (a * c - b * s) * e * u, y + (a * s + b * c) * e * u) for a, b in L]; mad = kind == "madera"
        pen.poly(P([(-10, -2.4), (30, -2.4 if not mad else -3.4), (36, 0), (30, 2.4 if not mad else 3.4), (-10, 2.4)] if not mad else [(-10, -3.4), (30, -3.6), (37, 0), (30, 3.6), (-10, 3.4)]), fill=(186, 138, 88) if mad else (196, 202, 212), outline=OUT, w=6); pen.line(P([(-8, 0), (31, 0)]), (146, 102, 62) if mad else (236, 240, 246), 4); mad and [pen.line(P([(-6 + i * 7, -1.8 + i % 2), (-1 + i * 7, -1.6 + i % 2)]), (146, 102, 62), 3) for i in range(5)]
        g_ = (150, 104, 64) if mad else (206, 170, 110); pen.poly(P([(-12.5, -5.5), (-10, -5.5), (-10, 5.5), (-12.5, 5.5)]), fill=g_, outline=OUT, w=6); pen.poly(P([(-22, -1.6), (-12.5, -1.6), (-12.5, 1.6), (-22, 1.6)]), fill=mix(g_, (255, 255, 255), .2), outline=OUT, w=6); q = P([(-24, 0)])[0]; pen.ellipse(q[0], q[1], 3.0 * e * u, 3.0 * e * u, fill=g_, outline=OUT, w=6)
    return f
def balanza23(at, cae, y=300):
    """the scale: the wooden sword outweighs the real one"""
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .4)); v = ease_io(prog(t, lo(cae), lo(cae) + .7)); w_ = .03 * math.sin(t * 5) * math.exp(-max(0, t - lo(cae) - .7) * 2); a = (.20 * v + w_) * -1
        if u < .05: return
        cx = 960; pen.line([(cx, y - 40), (cx, 900)], OUT, 30); pen.line([(cx, y - 40), (cx, 900)], (176, 126, 76), 18); pen.poly([(cx - 150, 930), (cx - 100, 880), (cx + 100, 880), (cx + 150, 930)], fill=(150, 104, 64), outline=OUT, w=7); L = (cx - 520 * math.cos(a), y - 520 * math.sin(a)); R = (cx + 520 * math.cos(a), y + 520 * math.sin(a)); pen.line([L, R], OUT, 32); pen.line([L, R], (196, 150, 90), 20); pen.ellipse(cx, y, 26, 26, fill=(222, 180, 84), outline=OUT, w=6)
        for (px, py), k in ((L, "madera"), (R, "acero")):
            for q in (-190, 190): pen.line([(px, py), (px + q, py + 300)], OUT, 5)
            pen.poly([(px - 220, py + 300), (px + 220, py + 300), (px + 150, py + 356), (px - 150, py + 356)], fill=(206, 160, 90), outline=OUT, w=7); espada23(px - 40, py + 268, 9.4 if k == "madera" else 8.6, k)(pen, t, D)
        for (px, py), s in ((L, "madera"), (R, "acero")): pen.text((px, py + 420), s, F("BOOKOSB.TTF", 56), fill=PAPER, stroke=6, stroke_fill=(246, 234, 204))
    return f
ICO_ = {}
def ico23(kind, x, y, s, at, txt=None, size=50, col=None):
    """the ration and other small drawings: trigo, cebada, pan, galleta, gachas, tocino, queso, posca, medicina, mula, leon, taza, cama, corre, espada, escudo"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .4)) * s
        if u < .06 * s: return
        P = lambda L: [(x + a * u, y + b * u) for a, b in L]; pl = lambda L, c, w=6: pen.poly(P(L), fill=c, outline=OUT, w=w); ln = lambda L, c, w: pen.line(P(L), c, w); el = lambda a, b, r, q, c, w=5: pen.ellipse(x + a * u, y + b * u, r * u, q * u, fill=c, outline=OUT, w=w)
        if kind in ("trigo", "cebada"):
            c = (226, 180, 80) if kind == "trigo" else (178, 150, 104)
            for j, q in enumerate((-.34, 0, .34)):
                ln([(q * .4, .95), (q, -.1)], OUT, 13); ln([(q * .4, .95), (q, -.1)], c, 7)
                for i in range(6): [el(q + sd * .085, -.12 - i * .13, .07, .085, c, 3) for sd in (-1, 1)]; kind == "cebada" and [ln([(q + sd * .1, -.12 - i * .13), (q + sd * .30, -.62 - i * .13)], (130, 104, 66), 3) for sd in (-1, 1)]
                el(q, -.90, .06, .09, c, 3)
        elif kind == "pan": el(0, 0, .85, .62, (206, 146, 78), 7); [ln([(-.62 * math.cos(a), -.46 * math.sin(a)), (.62 * math.cos(a), .46 * math.sin(a))], (150, 96, 50), 9) for a in (0, math.pi / 4, math.pi / 2, 3 * math.pi / 4)]
        elif kind == "galleta": [(pl([(-.7 + d, -.36 + e), (.5 + d, -.42 + e), (.62 + d, .30 + e), (-.62 + d, .38 + e)], (222, 178, 112)), [el(-.42 + .24 * i + d, -.16 + .22 * j + e, .03, .03, (130, 90, 56), 2) for i in range(4) for j in range(3)]) for d, e in ((.14, -.24), (-.06, .10))]
        elif kind == "gachas": pl([(-.8, -.1), (.8, -.1), (.5, .6), (-.5, .6)], (166, 104, 66)); el(0, -.1, .80, .22, (238, 208, 140), 7); [ln([(q + .05 * math.sin(t * 3 + j), -.4 - .12 * j) for j in range(4)], (190, 176, 150), 7) for q in (-.3, 0, .3)]
        elif kind == "tocino": pl([(-.85, -.2), (.7, -.42), (.9, .2), (-.7, .45)], (222, 130, 112), 7); pl([(-.85, -.2), (.7, -.42), (.75, -.24), (-.82, -.02)], (248, 230, 210), 4); ln([(-.7, .2), (.8, -.02)], (248, 226, 206), 14)
        elif kind == "queso": pl([(-.8, .35), (-.8, -.05), (.2, -.45), (.85, -.05), (.85, .35)], (240, 206, 110), 7); pl([(-.8, -.05), (.2, -.45), (.85, -.05)], (250, 226, 150), 5); [el(a, b, r, r * .8, (214, 170, 80), 4) for a, b, r in ((-.4, .15, .09), (.1, .2, .12), (.55, .1, .08))]
        elif kind == "posca": pl([(-.42, -.6), (.42, -.6), (.34, .75), (-.34, .75)], (176, 112, 72), 7); el(0, -.6, .42, .13, (200, 116, 116), 6); ln([(.40, -.3), (.72, -.15), (.68, .3), (.36, .4)], OUT, 20); ln([(.40, -.3), (.72, -.15), (.68, .3), (.36, .4)], (176, 112, 72), 11)
        elif kind == "medicina": pl([(-.22, -.8), (.22, -.8), (.22, -.45), (.46, -.2), (.46, .8), (-.46, .8), (-.46, -.2), (-.22, -.45)], (120, 170, 150), 7); pl([(-.26, -.98), (.26, -.98), (.26, -.78), (-.26, -.78)], (150, 106, 66), 5); pl([(-.36, .1), (.36, .1), (.36, .55), (-.36, .55)], (246, 236, 206), 4); ln([(-.2, .32), (.2, .32)], (150, 34, 32), 8)
        elif kind == "corre": el(.16, -.78, .15, .16, (226, 180, 140)); ln([(.08, -.6), (-.08, -.05)], OUT, .26 * u); ln([(.08, -.6), (-.08, -.05)], (176, 44, 40), .20 * u); [ln(L, OUT, .125 * u) for L in ([(.05, -.5), (.38, -.34), (.56, -.55)], [(.05, -.5), (-.34, -.42), (-.46, -.12)], [(-.08, -.05), (.32, .16), (.20, .62), (.40, .66)], [(-.08, -.05), (-.34, .36), (-.80, .34)])]; [ln(L, (226, 180, 140), .078 * u) for L in ([(.05, -.5), (.38, -.34), (.56, -.55)], [(.05, -.5), (-.34, -.42), (-.46, -.12)], [(-.08, -.05), (.32, .16), (.20, .62), (.40, .66)], [(-.08, -.05), (-.34, .36), (-.80, .34)])]
        elif kind == "limpia": espada23(x - .1 * u, y + .1 * u, u / 44, "acero", -9, -38)(pen, t, D); pl([(.05, -.1), (.5, -.2), (.62, .2), (.15, .35)], (226, 212, 182)); [ln([(a, b - .13), (a, b + .13)], (222, 176, 70), 7) or ln([(a - .13, b), (a + .13, b)], (222, 176, 70), 7) for a, b in ((.7, -.6), (-.6, -.45))]
        elif kind == "cama": pl([(-.9, .2), (.9, .2), (.9, .42), (-.9, .42)], (150, 104, 64)); pl([(-.35, .2), (-.3, -.10), (.85, -.02), (.9, .2)], (150, 60, 54)); el(-.62, -.02, .19, .18, (226, 180, 140)); pen.text((x + .15 * u, y - .55 * u), "z z", F("BOOKOSB.TTF", max(8, int(.5 * u))), fill=PAPER)
        elif kind == "cruce": [espada23(x, y, u / 40, "madera", -9, a)(pen, t, D) for a in (-45, -135)]
        elif kind == "mula":
            c = (150, 122, 96); [pl([(a, .1), (a + .16, .1), (a + .12, .92), (a + .02, .92)], c, 5) for a in (-.62, -.38, .20, .42)]; pl([(-.78, -.30), (-.5, -.42), (.3, -.40), (.58, -.95), (.62, -1.36), (.74, -.98), (.84, -1.34), (.90, -.92), (1.22, -.52), (1.12, -.38), (.82, -.52), (.62, .02), (.5, .26), (-.6, .26), (-.84, .02)], c, 7); el(.86, -.74, .035, .045, (30, 24, 22), 2); ln([(-.80, -.2), (-.98, .1), (-.92, .5)], OUT, 12); [pl([(a, -.56), (a + .5, -.56), (a + .54, .12), (a - .04, .12)], (200, 164, 110), 6) for a in (-.52, -.02)]; ln([(-.52, -.2), (.5, -.2)], (130, 92, 58), 8)
        elif kind == "leon":
            c = (222, 172, 92); [pl([(a, .1), (a + .18, .1), (a + .16, .9), (a - .04, .9)], c, 5) for a in (-.66, -.40, .18, .44)]; pl([(-.8, -.28), (-.3, -.36), (.4, -.40), (.6, .1), (.5, .30), (-.6, .28), (-.86, .0)], c, 7); ln([(-.8, -.2), (-1.1, -.5), (-1.02, -.86)], OUT, 14); ln([(-.8, -.2), (-1.1, -.5), (-1.02, -.86)], c, 8); el(-1.02, -.9, .12, .14, (130, 76, 40)); pen.poly([(x + (.66 + (.52 + .09 * (i % 2)) * math.cos(i * math.pi / 11)) * u, y + (-.52 + (.52 + .09 * (i % 2)) * math.sin(i * math.pi / 11)) * u) for i in range(22)], fill=(150, 86, 44), outline=OUT, w=7); el(.70, -.52, .32, .34, c, 6); [el(a, -.60, .035, .045, (30, 24, 22), 2) for a in (.58, .82)]; pl([(.63, -.46), (.77, -.46), (.70, -.38)], (90, 50, 36), 3); ln([(.58, -.30), (.70, -.26), (.82, -.30)], OUT, 6)
        if txt: pen.text((x, y + s * 1.32), txt, F("BOOKOSB.TTF", max(8, int(size * u / s))), fill=col or PAPER, stroke=6, stroke_fill=(246, 234, 204))
    return f
DIAS = (("corre", "correr"), ("limpia", "limpiar"), ("cama", "descansar"), ("cruce", "combatir"), ("corre", "correr"))
def semana23(n, at=None, y=150, big=False, foco=()):
    """Scipio's programme: five boxes; the first n are filled in, the n-th pops at `at`"""
    def f(pen, t, D):
        W_, H_, dx = (262, 330, 290) if big else (146, 156, 164); x0 = 960 - 2 * dx
        for i, (k, s) in enumerate(DIAS):
            X_ = x0 + i * dx; on = i < n - 1 or (i == n - 1 and (at is None or t >= lo(at))); hi = (i == n - 1 and not big) or any(i == j and t >= lo(a) for j, a in foco); j_ = 1 + (.12 * math.exp(-max(0, t - lo(at)) * 5) if i == n - 1 and on and at is not None else 0) + (.05 if hi and big else 0); a, b = W_ / 2 * j_, H_ / 2 * j_
            pen.poly([(X_ - a + 7, y - b + 9), (X_ + a + 7, y - b + 9), (X_ + a + 7, y + b + 9), (X_ - a + 7, y + b + 9)], fill=(90, 66, 46, 90), outline=None, w=0); pen.poly([(X_ - a, y - b), (X_ + a, y - b), (X_ + a, y + b), (X_ - a, y + b)], fill=(250, 240, 212) if on else (222, 208, 178), outline=RED_ if hi and on else OUT, w=9 if hi and on else 5); pen.text((X_, y - b + (34 if big else 22)), str(i + 1), F("BOOKOSB.TTF", 50 if big else 32), fill=RED_ if on else (170, 150, 120))
            if on: ico23(k, X_, y + (.03 if big else .10) * H_, W_ * .30, -9)(pen, t, D)
            if big and on: pen.text((X_, y + b + 48), s, F("BOOKOSB.TTF", 48), fill=PAPER)
    return f
def esfuerzo23(ats, y=790):
    """effort – light work – rest – effort: the line goes up and comes down"""
    V_ = (1.0, .45, .08, 1.0)
    def f(pen, t, D):
        pen.line([(260, y), (1680, y)], OUT, 8); P = [(260, y - 40)]
        for i, (v, a) in enumerate(zip(V_, ats)):
            u = ease_out(prog(t, lo(a), lo(a) + .45)); x = 420 + i * 350; h = 470 * v * u
            if u > .02: pen.poly([(x - 110, y), (x - 110, y - h), (x + 110, y - h), (x + 110, y)], fill=((196, 60, 50), (222, 170, 80), (110, 160, 110), (196, 60, 50))[i], outline=OUT, w=7); pen.text((x, y + 60), ("esfuerzo", "suave", "descanso", "esfuerzo")[i], F("BOOKOSB.TTF", 54), fill=PAPER); P.append((x, y - h - 30))
        len(P) > 1 and pen.line(P, (150, 34, 32), 9)
    return f
def muelle23(ats, y=560):
    """he squeezed them and let them go: a spring"""
    def f(pen, t, D):
        k = 0.0
        for i, a in enumerate(ats): k += (1 if i % 2 == 0 else -1) * ease_io(prog(t, lo(a), lo(a) + .45))
        L_ = 760 - 420 * k; x0 = 960 - L_ / 2; P = [(x0 + L_ * i / 120, y + 120 * math.sin(i * 2 * math.pi / 10)) for i in range(121)]; pen.line(P, OUT, 34); pen.line(P, mix((110, 160, 110), (196, 60, 50), k), 22)
        for sd, xx in ((-1, x0 - 30), (1, x0 + L_ + 30)): pen.poly([(xx - 26, y - 190), (xx + 26, y - 190), (xx + 26, y + 190), (xx - 26, y + 190)], fill=(150, 104, 64), outline=OUT, w=7)
    return f
def relevo23(at=None, sin=False, y=560, n=9, ene=True):
    """the turn: the tired front rank (red) steps back, fresh men (green) take the place; sin=True nobody comes"""
    def f(pen, t, D):
        a = 0.0 if at is None else lo(at); ph = max(0, t - a) / 1.9; k = int(ph); u = ease_io(min(1, (ph - k) * 1.8)) if ph > 0 and not sin else 0
        if ene: [mini22(pen, 960 + (i - (n - 1) / 2) * 130 + 4 * math.sin(t * 6 + i), y - 240 + 14 * math.sin(t * 7 + i * 2), 40, (84, 110, 70)) for i in range(n)]
        pen.line([(300, y - 100), (1620, y - 100)], (170, 140, 96), 6)
        for r_ in range(1 if sin else 3):
            for i in range(n):
                X_ = 960 + (i - (n - 1) / 2) * 130; q = (r_ - k) % 3 if not sin else 0; Y0, Y1 = y + q * 150, y + ((q - 1) % 3) * 150
                if q == 0 and not sin: X2, Y_ = X_ + 65 * math.sin(math.pi * u), lerp(Y0, Y1, u)
                else: X2, Y_ = X_, lerp(Y0, Y1, u) if not sin else Y0
                c = mix((70, 140, 80), (196, 50, 44), min(1, (ph - k))) if q == 0 and not sin else (mix((70, 140, 80), (120, 40, 40), min(1, max(0, t - a) / 3)) if sin else (mix((196, 50, 44), (222, 170, 80), min(1, ph - k)) if q == 2 and k > 0 else (70, 140, 80))); sink = 24 * min(1, max(0, t - a) / 3) if sin else 0; mini22(pen, X2 + 3 * math.sin(t * 8 + i), Y_ + sink, 42, c)
    return f
def muro23(x0, x1, y, h, a, b, n=7, seed=3, wf=1.0):
    """a wall of big uneven stones goes up course by course between two word times"""
    r = random.Random(seed); B = []
    for j in range(n):
        x = x0 - r.uniform(0, 60); hh = h / n
        while x < x1: w_ = r.uniform(70, 150) * wf; B.append((x, y - j * hh, w_, hh * r.uniform(.92, 1.06), r.uniform(.86, 1.10), [r.uniform(-7, 7) for _ in range(8)])); x += w_
    def f(pen, t, D):
        m = len(B) * prog(t, lo(a), lo(b))
        for i, (x, yy, w_, hh, c, J) in enumerate(B):
            if i > m: break
            u = min(1, (m - i) / 5); d = -60 * (1 - u); xa, xb = max(x, x0), min(x + w_, x1)
            if xb - xa < 16: continue
            pen.poly([(xa + J[0] * .4, yy + d), (xa + J[1], yy - hh * .5 + d), (xa + J[2] * .5 + 5, yy - hh + d + 2), ((xa + xb) / 2, yy - hh + J[3] * .5 + d), (xb - 5 + J[4] * .5, yy - hh + d + 2), (xb + J[5] * .4, yy - hh * .5 + d), (xb + J[6] * .3, yy + d)], fill=tuple(int(min(255, q * c)) for q in (200, 184, 154)), outline=OUT, w=5); pen.line([(xa + 14, yy - hh * .78 + d), (xa + 14 + (xb - xa) * .5, yy - hh * .80 + d)], tuple(int(min(255, q * c * 1.12)) for q in (200, 184, 154)), 5)
    return f
def encias23(x, y, s, at, dedo=None):
    """an old mouth, wide open: gums and no teeth; at `dedo` a finger touches them"""
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .4)) * s
        if u < .05 * s: return
        el = lambda a, b, r, q, c, w=7: pen.ellipse(x + a * u, y + b * u, r * u, q * u, fill=c, outline=OUT, w=w); el(0, .05, 1.36, 1.12, (206, 160, 120), 9); [pen.poly([(x + a * u, y + b * u) for a, b in L], fill=(214, 208, 198), outline=OUT, w=6) for L in ([(-1.0, -.62), (-.5, -.96), (0, -.84), (.5, -.96), (1.0, -.62), (.5, -.70), (0, -.66), (-.5, -.70)],)]; el(0, .08, 1.0, .70, (184, 96, 86), 9); el(0, .08, .88, .58, (92, 34, 36), 6); el(0, .42, .50, .22, (196, 96, 92), 5)
        pen.poly([(x + .84 * u * math.cos(a), y + (.06 - .52 * math.sin(a)) * u) for a in np_lin(.12, math.pi - .12, 24)] + [(x + .72 * u * math.cos(a), y + (.02 - .34 * math.sin(a)) * u) for a in np_lin(math.pi - .12, .12, 24)], fill=(226, 134, 126), outline=OUT, w=5); pen.poly([(x + .80 * u * math.cos(a), y + (.12 + .52 * math.sin(a)) * u) for a in np_lin(.16, math.pi - .16, 24)] + [(x + .70 * u * math.cos(a), y + (.10 + .38 * math.sin(a)) * u) for a in np_lin(math.pi - .16, .16, 24)], fill=(226, 134, 126), outline=OUT, w=5); [pen.line([(x + a * .78 * u, y + (.10 + .44 * math.sqrt(max(0, 1 - a * a * .9))) * u - 8), (x + a * .76 * u, y + (.10 + .44 * math.sqrt(max(0, 1 - a * a * .9))) * u + 8)], (190, 100, 96), 5) for a in (-.7, -.45, -.2, .05, .3, .55)]
        for sd in (-1, 1): pen.line([(x + sd * 1.20 * u, y - .55 * u), (x + sd * 1.08 * u, y + .1 * u), (x + sd * 1.18 * u, y + .7 * u)], (160, 116, 84), 7)
        if dedo is not None:
            v = ease_io(prog(t, lo(dedo), lo(dedo) + .7)); X_, Y_ = x + lerp(3.2, .62, v) * u, y + lerp(1.3, .50, v) * u + 5 * math.sin(t * 4); dx, dy = 2.4 * u, .95 * u; pen.line([(X_, Y_), (X_ + dx, Y_ + dy)], OUT, .40 * u); pen.line([(X_, Y_), (X_ + dx, Y_ + dy)], (236, 192, 154), .33 * u); pen.ellipse(X_, Y_, .165 * u, .165 * u, fill=(236, 192, 154), outline=None, w=0); pen.line([(X_ - .15 * u, Y_ - .06 * u), (X_ - .10 * u, Y_ - .13 * u)], (250, 226, 206), 10); pen.line([(X_ + .55 * u, Y_ + .08 * u), (X_ + .50 * u, Y_ + .32 * u)], (196, 146, 110), 5)
    return f
def arco23(x, y, r, a0_, a1_, at, dur=.5, col=RED_, w_=16):
    """the path of a blow"""
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at) + dur))
        if u < .03: return
        P = [(x + r * math.cos(math.radians(lerp(a0_, a1_, q * u))), y + r * math.sin(math.radians(lerp(a0_, a1_, q * u)))) for q in np_lin(0, 1, 30)]; pen.line(P, (250, 240, 214), w_ + 10); pen.line(P, col, w_); (a, b), (c, d) = P[-3], P[-1]; q = math.atan2(d - b, c - a); pen.poly([(c + 40 * math.cos(q), d + 40 * math.sin(q)), (c + 30 * math.cos(q + 2.2), d + 30 * math.sin(q + 2.2)), (c + 30 * math.cos(q - 2.2), d + 30 * math.sin(q - 2.2))], fill=col, outline=(250, 240, 214), w=4)
    return f
def flecha23(x0, y0, x1, y1, at, dur=.3, col=VERDE, w_=18):
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at) + dur))
        if u < .03: return
        x, y = lerp(x0, x1, u), lerp(y0, y1, u); q = math.atan2(y1 - y0, x1 - x0); pen.line([(x0, y0), (x, y)], (250, 240, 214), w_ + 10); pen.line([(x0, y0), (x, y)], col, w_); pen.poly([(x + 44 * math.cos(q), y + 44 * math.sin(q)), (x + 34 * math.cos(q + 2.2), y + 34 * math.sin(q + 2.2)), (x + 34 * math.cos(q - 2.2), y + 34 * math.sin(q - 2.2))], fill=col, outline=(250, 240, 214), w=4)
    return f
def blanco23(x, y, h, ats):
    """the man of straw as a target: face, sides, legs are ringed when named"""
    def f(pen, t, D):
        P = lambda a, b: (x + a * h, y - b * h); pen.poly([P(-.05, 0), P(-.05, .98), P(.05, .98), P(.05, 0)], fill=(160, 114, 72), outline=OUT, w=7); [pen.line([P(-.03, z), P(.035, z - .02)], (104, 72, 46), 6) for z in (.9, .72, .55, .3)]
        for (dx, z, rx, ry), a, s in zip(((0, .88, .14, .10), (0, .58, .20, .13), (0, .18, .16, .15)), ats, ("la cara", "los costados", "las piernas")):
            if t > lo(a): u = back_out(prog(t, lo(a), lo(a) + .3)); pen.ellipse(*P(dx, z), rx * h * u, ry * h * u, fill=(196, 60, 50, 60), outline=RED_, w=11); pen.text(P(.62, z), s, F("BOOKOSB.TTF", 66), fill=RED_, stroke=6, stroke_fill=(246, 234, 204))
    return f
def fila23(n, x0, y, dx, at, dur, col=(176, 44, 40), cada=1, fin=None, e=26):
    """rows of little soldiers fill up while the voice counts"""
    def f(pen, t, D):
        k = int(n * prog(t, lo(at), lo(at) + dur)); per = int(1500 / dx); [mini22(pen, x0 + (i % per) * dx, y + (i // per) * e * 3.2, e, col) for i in range(k)]
    return f
