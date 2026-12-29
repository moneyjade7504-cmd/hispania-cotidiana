# =================================================================== v22 DSL additions (spliced after dsl21 by build22.py)
import cast22, world22, gym22
from cast22 import K12
from gym15 import pack
from gym22 import molino22, molinos22, cama22, paja22, camilla22, fuego22, tienda22, utiles22, Mula22
world12.IND.update({"estudio22": None})
def hostx(end, act="talk", size=.80, psi=84, bg="estudio22", **k): return CU(end, 2026, "host", bg, psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))
OPEN.update({"camino22": ("hierba",), "atras22": ("hierba",), "galilea22": ("hierba",), "cuartel22": (), "flojo22": (), "palantia22": ("hierba",), "rastrojo22": ("hierba",), "puerta22": (), "trigal22": (), "carrhae22": (), "media22": ("hierba",)})
BB.update({"mun22": (-9, 24.335, 50, 50.665), "or22": (30.961, 32, 52.039, 41.5), "gali22": (34.031, 32.2, 36.569, 33.4), "cel22": (-5.962, 40.6, -.238, 43.0)})
F21.update({"galilea22": .95, "palantia22": .98, "trigal22": .96, "media22": .96, "atras22": .98, "cuartel22": .98, "flojo22": .98, "puerta22": .98})
JOS = lambda c: ("Flavio Josefo, «La guerra de los judíos»", c); VEG = lambda c: ("Vegecio, «Compendio de técnica militar»", c); DIG = ("Digesto", "49, 16"); API = lambda c: ("Apiano, «Sobre Iberia»", c); CRA = ("Plutarco, «Vida de Craso»", "27-28"); ANT = ("Plutarco, «Vida de Antonio»", "45-47")
def PKS(s="s70"): return dict(post=pack(s), L=(.15, .13, .50), fistL=True, sh=None, wp=None)
def anda(who, x0, g0, x1, g1, bg, k=1.0, **kw): return pj(who, x1, g1, bg, 90, "idle", k, route=[(x0, g0), (x1, g1)], hz=_hz(bg), **dict(dict(look="cam"), **kw))
def columna(kind, bg, n=3, filas=3, g0=560, g1=1030, ancho=250, start=0, k=1.0, cx=960, hueco=70, s="s70", pk=True, **kw):
    """the column comes down the road toward us, rank after rank, all in step"""
    out = []
    for r_ in range(filas):
        for c in range(n):
            u = c - (n - 1) / 2; a = g0 - 0 + r_ * hueco; b = min(1075, g1 + r_ * hueco * .4); f0 = (a - _hz(bg)) / (1030 - _hz(bg)); f1 = (b - _hz(bg)) / (1030 - _hz(bg)); out.append(anda(K12(kind, start + r_ * n + c), cx + u * ancho * f0, a, cx + u * ancho * f1, b, bg, k, seed=.0, **{**(PKS(s) if pk else {}), **kw}))
    return out
def lejos(kind, bg, cols=3, rows=5, x0=880, x1=1040, g0=490, g1=560, psi=270, **kw): return mass(kind, cols, rows, bg, x0, x1, g0, g1, psi, "idle", march=True, **dict(dict(vel=8, k=.9), **kw))
def jin_e(who, x, g, bg, psi=66, k=.9, x1=None, g1=None, **kw): return Rider3(who, x if x1 is None else x1, g if g1 is None else g1, H12(bg, g if g1 is None else g1, k), psi, kw.pop("gait", "walk"), **dict(dict(wp=None, look="cam", hz=_hz(bg), coat="bay", cloth=(150, 60, 50), route=None if x1 is None else [(x, g), (x1, g1)]), **kw))
FIEBRE = dict(ract="enfermo22", lean=20, hp=24, eyes="half", brow="sad", mouth="open", dirt=True)
def mula(x, g, bg, psi=70, k=.95, x1=None, g1=None, **kw): X_, G_ = (x, g) if x1 is None else (x1, g1); return Mula22(X_, G_, H12(bg, G_, k), psi, **dict(dict(hz=_hz(bg), route=None if x1 is None else [(x, g), (x1, g1)]), **kw))
def cosas(L): return [cosa(fn, x, g, bg, k, **kw) for fn, x, g, bg, k, kw in L]
def mini22(pen, x, y, s, c=(176, 44, 40), caballo=False):
    if caballo: pen.poly([(x - s * .9, y + s * .1), (x - s * .5, y - s * .35), (x + s * .4, y - s * .35), (x + s * .7, y - s * .9), (x + s * 1.1, y - s * .7), (x + s * .8, y - s * .1), (x + s * .7, y + s * .9), (x + s * .4, y + s * .9), (x + s * .3, y + s * .2), (x - s * .4, y + s * .2), (x - s * .5, y + s * .9), (x - s * .8, y + s * .9)], fill=c, outline=OUT, w=3.4); pen.ellipse(x, y - s * .95, s * .34, s * .34, fill=(226, 180, 140), outline=OUT, w=3); return
    pen.poly([(x - s * .62, y - s), (x + s * .62, y - s), (x + s * .62, y + s), (x - s * .62, y + s)], fill=c, outline=OUT, w=3.6); pen.ellipse(x, y, s * .24, s * .24, fill=(222, 176, 84), outline=OUT, w=2.6); pen.ellipse(x, y - s * 1.32, s * .36, s * .36, fill=(176, 182, 192), outline=OUT, w=3)
def cuerda22(hueco=None, frena=None, choca=None, estira=None, y=500):
    """the column on paper: a gap opens, the next one brakes, another bumps, and it becomes a stretched rope"""
    r = random.Random(8); J = [(r.uniform(-1, 1), r.uniform(-1, 1)) for _ in range(60)]
    def f(pen, t, D):
        q = lambda a, d=.6: 0 if a is None else ease_io(prog(t, lo(a), lo(a) + d)); h, fr, ch, es = q(hueco), q(frena), q(choca, .35), q(estira, 2.2); pen.line([(60, y + 150), (1860, y + 150)], (170, 140, 96), 8)
        for c in range(15):
            x = 1560 - c * 74
            if c == 6: x -= 62 * h
            if c > 6: x -= 62 * h * (1 if c > 6 else 0) + 10 * fr
            if c == 8: x += 34 * ch * (1 - es)
            x += es * ((7 - c) * 40 + (-60 if c in (3, 4) else 0) + (70 if c in (9, 10) else 0) + (-110 if c > 12 else 0)); x += 3 * math.sin(t * 5 + c) * (1 - fr)
            for k in range(3): j = J[c * 3 + k]; mini22(pen, x + es * j[0] * 26, y - 100 + k * 92 + es * j[1] * 34, 28, (176, 44, 40) if c != 6 else (206, 140, 60))
        if ch > .3 and es < .3: [pen.line([(1560 - 8 * 74 + 10 + 40 * math.cos(a), y - 190 + 26 * math.sin(a)), (1560 - 8 * 74 + 10 + 74 * math.cos(a), y - 190 + 50 * math.sin(a))], RED_, 8) for a in np_lin(3.4, 6.0, 5)]
    return f
def orden22(ats, y=520, hi=None):
    """Vespasian's order of march on paper: four bodies, the head of the column at the right"""
    B = [(1650, "exploradores", (120, 134, 84), 6, True), (1270, "camineros", (176, 130, 74), 6, False), (820, "legiones", (176, 44, 40), 15, False), (290, "retaguardia", (60, 92, 130), 10, True)]
    def f(pen, t, D):
        pen.line([(60, y + 120), (1860, y + 120)], (170, 140, 96), 10); pen.poly([(1890, y + 120), (1850, y + 98), (1850, y + 142)], fill=(170, 140, 96), outline=None, w=0)
        for (x, s, c, n, cab), a in zip(B, ats):
            if a is None: continue
            u = ease_out(prog(t, lo(a), lo(a) + .45))
            if u < .03: continue
            cols = (n + 2) // 3
            for i in range(n): mini22(pen, x + (i // 3 - (cols - 1) / 2) * 76 - 500 * (1 - u), y - 90 + (i % 3) * 84 + 2 * math.sin(t * 5 + i), 25, c, cab and i % 3 != 1)
            pen.text((x, y + 190), s, F("BOOKOSB.TTF", 50), fill=RED_ if hi and t > lo(hi) and s == "retaguardia" else PAPER, stroke=6, stroke_fill=(246, 234, 204))
    return f
def toque22(n, at):
    """the trumpet calls counted"""
    def f(pen, t, D):
        for i in range(3):
            on = i < n - 1 or (i == n - 1 and t > lo(at)); u = 1 + (.35 * math.exp(-max(0, t - lo(at)) * 5) if i == n - 1 and on else 0); x = 170 + i * 150; pen.ellipse(x, 140, 60 * u, 60 * u, fill=(196, 60, 50) if on else (246, 238, 214), outline=OUT, w=6); pen.text((x, 140), str(i + 1), F("BOOKOSB.TTF", int(74 * u)), fill=(250, 240, 214) if on else (190, 170, 140))
    return f
def util22(kind, x, y, s, at, txt=None):
    """the tools of Josephus on paper"""
    MA, HI = (166, 118, 72), (140, 146, 158)
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .35)) * s
        if u < .06 * s: return
        P = lambda L: [(x + a * u, y + b * u) for a, b in L]; pl = lambda L, c: pen.poly(P(L), fill=c, outline=OUT, w=5)
        if kind == "sierra": pl([(-.9, -.1), (.9, -.1), (.9, .12)] + [(.9 - i * .1, .12 + (.12 if i % 2 else 0)) for i in range(1, 19)], HI); [pl([(a - .07, -.5), (a + .07, -.5), (a + .07, .2), (a - .07, .2)], MA) for a in (-.9, .9)]; pen.line(P([(-.9, -.44), (.9, -.44)]), OUT, 8)
        elif kind == "cesta": pl([(-.7, -.3), (.7, -.3), (.5, .7), (-.5, .7)], (200, 158, 96)); [pen.line(P([(-.66 + .04 * i, -.1 + .2 * i), (.66 - .04 * i, -.1 + .2 * i)]), (150, 108, 62), 5) for i in range(4)]; pen.line(P([(-.6, -.3), (-.4, -.75), (0, -.9), (.4, -.75), (.6, -.3)]), OUT, 14); pen.line(P([(-.6, -.3), (-.4, -.75), (0, -.9), (.4, -.75), (.6, -.3)]), (180, 136, 80), 8)
        elif kind == "pico": pl([(-.08, -.6), (.08, -.6), (.1, .9), (-.1, .9)], MA); pl([(-.95, -.35), (-.4, -.72), (0, -.8), (.4, -.72), (.95, -.35), (.4, -.52), (0, -.58), (-.4, -.52)], HI)
        elif kind == "hacha": pl([(-.08, -.8), (.08, -.8), (.1, .9), (-.1, .9)], MA); pl([(.06, -.7), (.6, -.86), (.74, -.45), (.6, -.05), (.06, -.25)], HI); pl([(-.06, -.62), (-.34, -.58), (-.34, -.36), (-.06, -.32)], HI)
        elif kind == "correa": Q = P([(.5 * math.cos(a) * (1 - a * .05), .5 * math.sin(a) * (1 - a * .05)) for a in np_lin(0, 11, 60)] + [(.5, .3), (.9, .6)]); pen.line(Q, OUT, .17 * u); pen.line(Q, (150, 96, 58), .10 * u)
        elif kind == "gancho": Q = P([(0, -.8), (0, .2)] + [(-.3 + .3 * math.cos(a), .2 + .35 * math.sin(a)) for a in np_lin(0, 3.6, 16)]); pen.line(Q, OUT, .24 * u); pen.line(Q, HI, .15 * u)
        elif kind == "pan": [(pen.ellipse(x + a * u, y + b * u, .42 * u, .30 * u, fill=(206, 150, 84), outline=OUT, w=5), pen.line([(x + (a - .2) * u, y + (b - .06) * u), (x + (a + .2) * u, y + (b - .06) * u)], (150, 100, 56), 6), pen.line([(x + a * u, y + (b - .2) * u), (x + a * u, y + (b + .12) * u)], (150, 100, 56), 6)) for a, b in ((-.46, .3), (.46, .3), (0, -.2))]
        if txt: pen.text((x, y + s * 1.28), txt, F("BOOKOSB.TTF", max(8, int(44 * u / s))), fill=PAPER, stroke=5, stroke_fill=(246, 234, 204))
    return f
def sandalia22(x, y, s, at=-9, rota=None):
    """a caliga seen from the side: hobnails, straps; at `rota` a strap snaps"""
    CU_, CL = (150, 96, 56), (120, 74, 44)
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .4))
        if u < .03: return
        k = 0 if rota is None else back_out(prog(t, lo(rota), lo(rota) + .3)); P = lambda L: [(x + a * s, y + b * s + 300 * (1 - u)) for a, b in L]; piel = (222, 172, 130)
        pen.poly(P([(-.62, .30), (-.70, 0), (-.60, -.30), (-.62, -1.3), (-.12, -1.3), (-.10, -.44), (.18, -.22), (.62, -.02), (.92, .12), (.96, .30)]), fill=piel, outline=OUT, w=7); [pen.line(P([(.82 - i * .07, .30), (.84 - i * .07, .18)]), (170, 120, 90), 4) for i in range(3)]; pen.poly(P([(-.72, .30), (1.0, .30), (.98, .44), (-.70, .46)]), fill=CL, outline=OUT, w=7); [pen.ellipse(x + (-.6 + i * .16) * s, y + .47 * s + 300 * (1 - u), .04 * s, .035 * s, fill=(150, 154, 164), outline=OUT, w=3) for i in range(10)]
        for i, L in enumerate(([(-.70, .28), (-.52, -.10), (-.10, -.40)], [(-.30, .30), (-.20, -.10), (-.08, -.44)], [(.10, .30), (.14, .0), (.0, -.32)], [(.44, .30), (.42, .06), (.20, -.20)], [(.74, .30), (.64, .12), (.44, -.08)])):
            if i == 3 and k > .05: L = [(.44, .30), (.42 + .06 * k, .06), (.40 + .22 * k, -.10 - .18 * k)]
            pen.line(P(L), OUT, .13 * s); pen.line(P(L), CU_, .085 * s)
        if k > .05: pen.line(P([(.14, -.26), (.06 - .10 * k, -.44 - .20 * k), (-.02 - .02 * k, -.62 - .1 * k)]), OUT, .11 * s); pen.line(P([(.14, -.26), (.06 - .10 * k, -.44 - .20 * k), (-.02 - .02 * k, -.62 - .1 * k)]), CU_, .07 * s); [pen.line(P([(.36 + .22 * math.cos(a), -.34 + .22 * math.sin(a)), (.36 + .34 * math.cos(a), -.34 + .34 * math.sin(a))]), RED_, 9) for a in np_lin(3.6, 6.2, 5)]
        [pen.line(P([(-.64, b), (-.10, b + .04)]), OUT, .10 * s) for b in (-.66, -.92)]; [pen.line(P([(-.64, b), (-.10, b + .04)]), CU_, .06 * s) for b in (-.66, -.92)]
    return f
def lista22(rows, x=560, y=250, dy=170, size=66):
    """a list: [(text, at, mark)] mark = 'si' | 'no' | None"""
    def f(pen, t, D):
        for i, (s, a, m) in enumerate(rows):
            u = ease_out(prog(t, lo(a), lo(a) + .35))
            if u < .05: continue
            Y = y + i * dy; pen.text((x + 40 * (1 - u), Y), s, F("BOOKOSB.TTF", size), fill=PAPER, anchor="lm", alpha=int(255 * u))
            if m == "si": pen.line([(x - 130, Y), (x - 100, Y + 32), (x - 40, Y - 42)], (50, 120, 70), 15)
            elif m == "no": [pen.line([(x - 120, Y - 36 * s_), (x - 48, Y + 36 * s_)], RED_, 15) for s_ in (1, -1)]
    return f
def distancia22(a, b, at0, at1, y=150):
    """how far the column is"""
    return counter(960, y, a, b, at0, at1, 92, suf=" pasos", col=RED_, box=True)
def sol22(at, h0=6, n=5, r=560, cx=960, cy=830):
    """five hours of a summer day: the sun goes up along its arc"""
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at) + 2.4)); A = [math.pi - math.pi * i / 12 for i in range(13)]; pen.line([(cx + r * math.cos(a), cy - r * .92 * math.sin(a)) for a in np_lin(math.pi, 0, 50)], (170, 140, 96), 7); pen.line([(cx - r - 80, cy), (cx + r + 80, cy)], OUT, 8)
        [pen.ellipse(cx + r * math.cos(a), cy - r * .92 * math.sin(a), 11, 11, fill=(246, 238, 214) if i > n * u else RED_, outline=OUT, w=4) for i, a in enumerate(A)]; a = math.pi - math.pi * n * u / 12; X_, Y_ = cx + r * math.cos(a), cy - r * .92 * math.sin(a); [pen.line([(X_ + 74 * math.cos(q), Y_ + 74 * math.sin(q)), (X_ + 104 * math.cos(q), Y_ + 104 * math.sin(q))], (222, 160, 50), 9) for q in np_lin(0, 5.76, 12)]; pen.ellipse(X_, Y_, 60, 60, fill=(250, 200, 80), outline=OUT, w=6)
    return f
def puesto22(act, at=None): return lambda pen, t, D: act.draw(pen, t, D, "day") if at is None or t > lo(at) else None      # an actor painted over the cards
