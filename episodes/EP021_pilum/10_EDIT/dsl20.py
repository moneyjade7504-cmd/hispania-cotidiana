# =================================================================== v20 DSL additions (spliced after dsl19 by build20.py)
import cast20, world20, gym20
import espada20 as E20
from cast20 import K12
from gym20 import yunque20, fragua20, pila20, hierro20, caballo20, andas20, armero20, monton20, espadas_suelo
world12.IND.update(world20.IND); world12.IND.update({"estudio20": None})
def hostx(end, act="talk", size=.80, psi=84, bg="estudio20", **k): return CU(end, 2026, "host", bg, psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))
OPEN.update({"mace20": ("hierba",), "po20": ("hierba",), "meseta20": ("hierba",), "bilbilis20": (), "cannas20": ("hierba",), "cnova20": (), "forjas20": (), "campo20": (), "zama20": (), "numancia20": ("hierba",), "anio20": (), "smihel20": ("hierba",), "delos20": (), "alfaro20": ()})
BB.update({"ib20": (-12.965, 35.6, 6.965, 44.2), "celt20": (-5.195, 40.4, .995, 43.0), "med20": (-9, 31.47, 28, 47.53)})
RIOS.update({"Ebro": [(-4.05, 43.0), (-3.3, 42.75), (-2.45, 42.47), (-1.75, 42.18), (-1.2, 41.88), (-.88, 41.66), (-.3, 41.37), (.25, 41.25), (.52, 40.82), (.8, 40.7)], "Jalón": [(-2.42, 41.10), (-2.05, 41.28), (-1.64, 41.36), (-1.4, 41.45), (-1.15, 41.70), (-1.08, 41.80)], "DueroN": [(-2.85, 42.0), (-2.46, 41.86), (-2.40, 41.68), (-2.55, 41.50), (-3.1, 41.57), (-3.7, 41.65), (-4.9, 41.5)]})
LIV20 = ("Tito Livio, «Historia de Roma»", "31, 34"); POL = lambda c: ("Polibio, «Historias»", c); DIO = ("Diodoro, «Biblioteca»", "5, 33"); PLI = ("Plinio, «Historia natural»", "34, 144"); SUD = lambda c: ("Suda (de Polibio)", c)
def esp(x, y, e, kind="hispana", at=0.0, ang=0.0, bend=None, hot=None, gris=0.0, desde=(0, -500), out=None, hasta=None):
    """a sword of paper falls in place; bend = (time, seconds, angle); hot = (time, seconds) it cools; hasta = (time, seconds, x, y, ang) it moves"""
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .45)); v = 0 if out is None else ease_io(prog(t, lo(out), lo(out) + .4))
        if u < .02 or v > .97: return
        X_, Y_, A_ = x, y, ang
        if hasta: m = ease_io(prog(t, lo(hasta[0]), lo(hasta[0]) + hasta[1])); X_, Y_, A_ = lerp(x, hasta[2], m), lerp(y, hasta[3], m), lerp(ang, hasta[4], m)
        b = 0 if not bend else bend[2] * ease_io(prog(t, lo(bend[0]), lo(bend[0]) + bend[1])); h_ = 0 if not hot else 1 - ease_io(prog(t, lo(hot[0]), lo(hot[0]) + hot[1])); E20.espada2(pen, X_ + desde[0] * (1 - u) + 1500 * v, Y_ + desde[1] * (1 - u), e, kind, A_, b, hot=h_, gris=gris)
    return f
def vai(x, y, e, at, ang=0.0, ats=(None, None, None), kind=None):
    """the scabbard: frame, rings, baldric appear at the times `ats`; kind = a sword is in it (only its hilt is seen)"""
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .45))
        if u < .02: return
        P = tuple(1.0 if a is None else ease_io(prog(t, lo(a), lo(a) + .5)) for a in ats); y_ = y - 500 * (1 - u)
        if kind: E20.espada2(pen, x, y_, e, kind, ang, 0, k=.12, sombra=False)
        E20.vaina2(pen, x, y_, e, ang, 66, P)
    return f
def cota(x0, x1, y, s, at, size=62, col=(150, 34, 32), dy=-52):
    """a measure: line with two ends and its number"""
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at) + .5))
        if u < .02: return
        m = (x0 + x1) / 2; a, b = lerp(m, x0, u), lerp(m, x1, u); pen.line([(a, y), (b, y)], (250, 240, 214), 15); pen.line([(a, y), (b, y)], col, 7); [(pen.line([(q, y - 26), (q, y + 26)], (250, 240, 214), 15), pen.line([(q, y - 26), (q, y + 26)], col, 7)) for q in (a, b)]; pen.text((m, y + dy), s, F("BOOKOSB.TTF", max(8, int(size * u))), fill=col, stroke=8, stroke_fill=(250, 240, 214))
    return f
def ruta20(m, pts, at, dur=1.2, col=(170, 44, 40), w_=11, kind=None, e=1.6):
    """a road is drawn on the map with an arrow; kind = a small sword travels at its head"""
    q = [mp(m, *p) for p in pts]; P = []
    for a, b in zip(q, q[1:]): n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 12)); P += [(lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n) - 26 * math.sin(math.pi * i / n)) for i in range(n)]
    P.append(q[-1])
    def f(pen, t, D):
        n = int(len(P) * ease_io(prog(t, lo(at), lo(at) + dur)))
        if n < 3: return
        [pen.line(P[i:i + 4], (250, 240, 214), w_ + 8) for i in range(0, n - 3, 5)]; [pen.line(P[i:i + 4], col, w_) for i in range(0, n - 3, 5)]; x, y = P[n - 1]; a = math.atan2(y - P[n - 3][1], x - P[n - 3][0])
        if kind: E20.espada2(pen, x, y - 6, e, kind, -38 if x > P[0][0] else -142)
        else: pen.poly([(x + 30 * math.cos(a), y + 30 * math.sin(a)), (x + 22 * math.cos(a + 2.3), y + 22 * math.sin(a + 2.3)), (x + 22 * math.cos(a - 2.3), y + 22 * math.sin(a - 2.3))], fill=col, outline=(250, 240, 214), w=4)
    return f
def punto(m, lon, lat, s, at, size=50, dx=0, dy=-46, col=(150, 34, 32)):
    x, y = mp(m, lon, lat)
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .35))
        if u < .05: return
        pen.ellipse(x, y, 15 * u, 15 * u, fill=col, outline=(250, 240, 214), w=5); pen.text((x + dx, y + dy), s, F("BOOKOSB.TTF", max(8, int(size * u))), fill=PAPER, stroke=8, stroke_fill=(250, 240, 214))
    return f
def zona(m, pts, at, col=(170, 60, 60), a=90):
    P = [mp(m, *p) for p in pts]
    return lambda pen, t, D: pen.poly(P, fill=(*col, int(a * ease_io(prog(t, lo(at), lo(at) + .6)))), outline=(*col, int(230 * ease_io(prog(t, lo(at), lo(at) + .6)))), w=6) if t > lo(at) else None
def chispas(x, y, ats, n=26, s=1.0):
    """sparks fly in the picture at each time"""
    r = random.Random(6); G = [(r.uniform(-3.0, -.14), r.uniform(.4, 1.2), r.uniform(.6, 1.2)) for _ in range(n)]
    def f(pen, t, D):
        for a in ats:
            u = (t - lo(a)) / .6
            if 0 < u < 1: [pen.line([(x + 330 * s * v * u * math.cos(q), y + 260 * s * v * u * math.sin(q) + 300 * s * u * u), (x + 330 * s * v * (u + .07) * math.cos(q), y + 260 * s * v * (u + .07) * math.sin(q) + 300 * s * (u + .07) ** 2)], (255, 226 - int(110 * u), 110, int(255 * (1 - u))), 7 * z * (1 - u) + 2) for q, v, z in G]
    return f
def rejilla(n=30, x0=150, x1=1770, y0=200, y1=800, col=(80, 50, 36)): pass
def escudo2(x, y, s, at, c=(166, 52, 42), c2=(230, 214, 180), roto=None):
    """an oval shield of paper; at `roto` it is cut"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .4)); v = 0 if roto is None else ease_out(prog(t, lo(roto), lo(roto) + .3))
        if u < .05: return
        a, b = .56 * s * u, s * u; q = np_lin(0, 6.283, 40)
        if v <= 0: pen.ellipse(x, y, a, b, fill=c, outline=OUT, w=7); pen.ellipse(x, y, a * .92, b * .94, fill=None, outline=c2, w=8)
        else:
            for sd in (-1, 1): A_ = [p for p in q if (math.cos(p) - .25 * math.sin(p)) * sd >= 0]; A_.sort(key=lambda p: math.atan2(math.sin(p), math.cos(p) * sd)); pen.poly([(x + sd * 46 * v + a * math.cos(p), y + sd * 20 * v + b * math.sin(p)) for p in A_], fill=c, outline=OUT, w=7)
            return
        pen.line([(x, y - b * .8), (x, y + b * .8)], (150, 108, 70), 16); pen.ellipse(x, y, .17 * s * u, .17 * s * u, fill=(186, 190, 200), outline=OUT, w=6)
    return f
def ico20(kind, x, y, s, at):
    """small drawings on paper: casco, hueso, cuero, lanza, bolsa, mano, gota, oro, libro"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .4)) * s
        if u < .05 * s: return
        P = lambda L: [(x + a * u, y + b * u) for a, b in L]
        if kind == "casco": pen.poly(P([(-.6, .25), (-.58, -.1), (-.36, -.5), (0, -.64), (.36, -.5), (.58, -.1), (.6, .25), (.4, .32), (.34, .8), (.14, .6), (.12, .2), (-.12, .2), (-.14, .6), (-.34, .8), (-.4, .32)]), fill=(200, 148, 76), outline=OUT, w=6); pen.line(P([(-.54, .02), (.54, .02)]), (140, 96, 48), 6); pen.poly(P([(-.07, -.6), (-.07, -.98), (.07, -.98), (.07, -.6)]), fill=(122, 40, 104), outline=OUT, w=5)
        elif kind == "hueso": pen.line(P([(-.55, .3), (.55, -.3)]), OUT, .30 * u); [pen.ellipse(x + a * u, y + b * u, .17 * u, .17 * u, fill=(244, 236, 216), outline=OUT, w=5) for a, b in ((-.66, .22), (-.52, .46), (.66, -.22), (.52, -.46))]; pen.line(P([(-.58, .32), (.58, -.32)]), (244, 236, 216), .22 * u)
        elif kind == "lanza": pen.line(P([(-.9, .7), (.5, -.4)]), OUT, .13 * u); pen.line(P([(-.9, .7), (.5, -.4)]), (160, 114, 70), .08 * u); pen.poly(P([(.42, -.44), (.92, -.74), (.58, -.28)]), fill=(190, 196, 206), outline=OUT, w=5)
        elif kind == "bolsa": pen.poly(P([(-.24, -.4), (.24, -.4), (.56, .3), (.4, .7), (-.4, .7), (-.56, .3)]), fill=(150, 100, 62), outline=OUT, w=6); pen.line(P([(-.28, -.4), (.28, -.4)]), (206, 160, 84), 12); [pen.ellipse(x + a * u, y + .82 * u, .13 * u, .09 * u, fill=(226, 180, 84), outline=OUT, w=4) for a in (-.6, -.3, .5, .74)]
        elif kind == "gota": pen.poly(P([(0, -.8), (.30, -.2), (.44, .24), (.30, .6), (0, .74), (-.30, .6), (-.44, .24), (-.30, -.2)]), fill=(110, 176, 206), outline=OUT, w=6); pen.line(P([(-.22, .1), (-.24, .36), (-.10, .54)]), (226, 244, 250), 9)
        elif kind == "tierra": pen.poly(P([(-.9, .5), (-.5, -.1), (0, -.3), (.5, -.1), (.9, .5)]), fill=(150, 108, 70), outline=OUT, w=6); pen.poly(P([(-.34, .02), (.34, -.08), (.38, .10), (-.30, .2)]), fill=(150, 154, 164), outline=OUT, w=5)
        elif kind == "martillo": pen.line(P([(-.6, .7), (.3, -.3)]), OUT, .20 * u); pen.line(P([(-.6, .7), (.3, -.3)]), (160, 114, 70), .13 * u); pen.poly(P([(.0, -.62), (.62, -.02), (.44, .18), (-.20, -.42)]), fill=(120, 124, 136), outline=OUT, w=6)
        elif kind == "papiro": pen.poly(P([(-.6, -.7), (.6, -.7), (.6, .7), (-.6, .7)]), fill=(240, 224, 184), outline=OUT, w=6); [pen.line(P([(-.44, -.5 + i * .2), (.44 - .14 * (i % 2), -.5 + i * .2)]), (150, 116, 80), 6) for i in range(6)]
    return f
def sit20(*a, **k): return fc(*a, **k)
