# =================================================================== v18 DSL additions (spliced after dsl17 by build18.py)
import cast18, world18, gym18
from cast18 import K12
from gym18 import pira18, oveja18, altar18, pedestal18, vajilla18, monton18
world12.IND.update(world18.IND); world12.IND.update({"estudio18": None, "tienda18": None, "plato18": None, "espacio18": None})
def hostx(end, act="talk", size=.80, psi=84, **k): return CU(end, 2026, "host", "estudio18", psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))
OPEN.update({"llanura18": ("hierba",), "castro18": ("hierba",), "sierra18": ("hierba", "rama"), "tribola18": ("hierba", "rama"), "venus18": ("hierba", "rama"), "camp18": ("hierba", "lanzas"), "erisana18": ("hierba",), "trampa18": ("hierba",), "viseu18": ("rama",), "angola18": ("hierba",), "foso18": (), "oceano18": (), "puerto18": (), "precipicio18": (), "cartago18": (), "zamora18": ("rama",), "frente18": ()})
BB = {"ib18": (-12.965, 35.6, 6.965, 44.2), "med18": (-10, 29.976, 30, 47.524), "hoy18": (-12.501, 35.8, 6.501, 44.0), "ang18": (1.952, -19, 30.048, -3.5)}
def mp(m, lon, lat): b = BB[m]; return ((lon - b[0]) / (b[2] - b[0]) * W, (b[3] - lat) / (b[3] - b[1]) * H)
def ap(c): return ("Apiano, «Sobre Iberia»", c)
DIOD = ("Diodoro de Sicilia, «Biblioteca histórica»", "libro 33 (fragmentos)"); LIV = ("Tito Livio, «Períocas»", "52 y 54"); EUT = ("Eutropio, «Breviario»", "libro 4, 16")


def pj(who, x, g, bg, psi=90, act="idle", k=1.05, **kw): return fc(who, x, g, H12(bg, g, k), psi, act, **kw)
def cosa(fn, x, g, bg, k=1.0, **kw): return Prop3(x, g, H12(bg, g, k), lambda rig, t: fn(rig, t, **kw))
def rebano(bg, pts, k=1.0): return [cosa(oveja18, x, g, bg, k, psi=(40, 150, 75, 120, 20)[i % 5], seed=i * .27 % 1, c=((232, 222, 202), (222, 208, 184), (120, 100, 88))[(i % 7) // 3], graze=i % 3 != 1) for i, (x, g) in enumerate(pts)]
def jl(i, bg, x, g, x1=None, g1=None, psi=66, k=.84, kind="lusc", who=None, **kw):
    """a rider of Lusitania (or a Roman one): stands, or rides from (x, g) to (x1, g1) with the face to us"""
    q = dict(coat=COATS[(i * 2 + (kind == "cv145")) % 5], cloth=((150, 60, 52) if kind == "cv145" else CLO[(i + 1) % 4]), look="cam", hz=_hz(bg), route=None if x1 is None else [(x, g), (x1, g1)], seed=i * .29 % 1); q.update(kw)
    return Rider3(who or K12(kind, i), x, g, H12(bg, g, k), psi, q.pop("gait", "gallop" if x1 is not None else "stand"), **q)
def galopan(bg, n, x0, x1, g, dg=170, start=0, kind="lusc", spread=.8, k=.84, **kw):
    r = random.Random(start + 5); out = []
    for i in range(n): x = lerp(x0, x1, i / max(1, n - 1)); g_ = g + r.uniform(-16, 16); out.append(jl(start + i, bg, x, g_, x + (x - 960) * spread + r.uniform(-30, 30), g_ + dg + r.uniform(-20, 30), 80, k, kind, **kw))
    return out
def lucha(bg, t0, start=0, a="l145", b="lus", ps=(38, 146, 40), k=1.05, xs=(490, 960, 1430), g=(1010, 850, 1010), step=.55, aa="rstab", ab="slash", wa="gladius", wb="falcata", cae=True):
    """close quarters in pairs: the men `a` strike, the men `b` go down one after another"""
    out = []
    for i, x in enumerate(xs):
        h = H12(bg, g[i], k); q = ps[i % len(ps)]; dx = math.cos(math.radians(q)) * h * .44; dg = math.sin(math.radians(q)) * h * .16; f = dict(fall_at=Ab(float(t0) + i * step)) if cae else {}
        out += [fig(K12(a, start + i * 2), x - dx, g[i] - dg, h, q, aa, wp=wa, look=(q + 90) / 2 + 8, per=1.3, off=i * .4, brow="angry"), fig(K12(b, start + i + 1), x + dx, g[i] + dg, h * .98, q + 180, ab, wp=wb, look=118 if q < 90 else 62, brow="fear", mouth="o", **f)]
    return out
def lanzadas(t0, t1, box, n=16, seed=4, dir=1): f = rain14(n, t0, t1, box, ("flecha",), seed, x0=(-200, 300) if dir > 0 else (1620, 2100), y0=(300, 460), fl=.7); return f


def papel(x, y, lines, at, w_=300, tilt=-.04, seal=True, size=40, out=None):
    """a letter with a wax seal drops on the table"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .35))
        if u <= .02 or (out is not None and t > lo(out)): return
        h_ = 60 + len(lines) * size * .82; yy = y - (1 - u) * 260; c, n = math.cos(tilt), math.sin(tilt); P = lambda a, b: (x + a * c - b * n, yy + a * n + b * c); pen.poly([P(-w_ + 12, -h_ + 14), P(w_ + 12, -h_ + 14), P(w_ + 12, h_ + 14), P(-w_ + 12, h_ + 14)], fill=(70, 50, 40, 90), outline=None, w=0); pen.poly([P(-w_, -h_), P(w_, -h_), P(w_ + 8, h_), P(-w_ - 6, h_)], fill=(238, 222, 184), outline=OUT, w=5)
        for i, s in enumerate(lines): pen.text(P(0, (i - (len(lines) - 1) / 2) * size * 1.5 - (14 if seal else 0)), s, F("BOOKOSB.TTF" if i == 0 else "BOOKOSI.TTF", size), fill=PAPER)
        if seal: q = P(w_ - 60, h_ - 20); pen.ellipse(q[0], q[1], 36, 36, fill=(170, 40, 36), outline=OUT, w=4); pen.ellipse(q[0], q[1], 24, 24, fill=(196, 60, 50), outline=(120, 26, 26), w=3)
    return f
def _tela(pen, x, y, w_, h_, t, bands, amp=16, n=22, ph=0.0):
    """a waving cloth: bands = [(v0, v1, colour)]"""
    q = lambda u, v: (x + w_ * u, y + h_ * v + amp * u * math.sin(u * 6.5 - t * 3.4 + ph) + 5 * math.sin(t * 2 + ph) * u)
    for v0, v1, c in bands: pen.poly([q(i / n, v0) for i in range(n + 1)] + [q(i / n, v1) for i in range(n, -1, -1)], fill=c, outline=None, w=0)
    pen.line([q(i / n, 0) for i in range(n + 1)] + [q(i / n, 1) for i in range(n, -1, -1)] + [q(0, 0)], OUT, 4); [pen.poly([q(i / n, 0), q((i + 1.6) / n, 0), q((i + 1.6) / n, 1), q(i / n, 1)], fill=(20, 14, 20, int(38 * max(0, math.sin(i / n * 6.5 - t * 3.4 + ph + 1.2)))), outline=None, w=0) for i in range(0, n - 1, 1)]; return q
def bandera18(x, y, w_, h_, kind, at=None):
    def f(pen, t, D):
        u = 1.0 if at is None else back_out(prog(t, lo(at), lo(at) + .4))
        if u < .05: return
        W_, H_ = w_ * u, h_ * u; pen.line([(x, y - 24), (x, y + H_ * 2.1)], OUT, 18); pen.line([(x, y - 24), (x, y + H_ * 2.1)], (150, 112, 72), 11); pen.ellipse(x, y - 30, 14, 14, fill=GOLD, outline=OUT, w=4)
        if kind == "es": q = _tela(pen, x, y, W_, H_, t, ((0, .25, (190, 36, 40)), (.25, .75, (240, 196, 60)), (.75, 1, (190, 36, 40)))); c = q(.32, .5); pen.poly([(c[0] - 22, c[1] - 30), (c[0] + 22, c[1] - 30), (c[0] + 22, c[1] + 12), (c[0], c[1] + 32), (c[0] - 22, c[1] + 12)], fill=(170, 50, 50), outline=OUT, w=3)
        else: q = _tela(pen, x, y, W_, H_, t, ((0, 1, (190, 40, 44)),)); n = 22; g_ = lambda u_, v: q(u_, v); pen.poly([g_(i / 20 * .4, 0) for i in range(21)] + [g_(i / 20 * .4, 1) for i in range(20, -1, -1)], fill=(40, 112, 72), outline=OUT, w=3); c = g_(.4, .5); r = H_ * .22; pen.ellipse(c[0], c[1], r, r, fill=(236, 200, 76), outline=OUT, w=3); pen.poly([(c[0] - r * .5, c[1] - r * .55), (c[0] + r * .5, c[1] - r * .55), (c[0] + r * .5, c[1] + r * .2), (c[0], c[1] + r * .7), (c[0] - r * .5, c[1] + r * .2)], fill=(238, 236, 228), outline=OUT, w=3)
    return f
def bermeja(x, y, L_, s, at, cuenta=None):
    """the Seña Bermeja of Zamora: loose strips on a pole, eight red ones and a green one on top"""
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .5))
        if u < .03: return
        pen.line([(x, y - 60), (x, y + s * 9 + 260)], OUT, 26); pen.line([(x, y - 60), (x, y + s * 9 + 260)], (150, 112, 72), 17); pen.poly([(x, y - 150), (x + 22, y - 90), (x, y - 56), (x - 22, y - 90)], fill=(206, 210, 218), outline=OUT, w=5)
        for i in range(9):
            n = 26; c = (52, 124, 74) if i == 0 else (190, 34, 40); hot = cuenta is not None and i > 0 and t >= lo(cuenta) + (i - 1) * .14; ln = L_ * u * (1 - .035 * ((i * 5) % 4)); q = lambda k, v: (x + ln * k, y + i * s + v * s * .86 + (22 + 5 * i) * k * math.sin(k * 6 - t * 3.6 + i * .5) + 40 * k * k * (i / 8 - .2)); pen.poly([q(k / n, 0) for k in range(n + 1)] + [q(k / n, 1) for k in range(n, -1, -1)], fill=sh17(c, 1.14 if hot else 1), outline=OUT, w=4); pen.line([q(k / n, .24) for k in range(1, n)], sh17(c, 1.3), 3)
            if hot: pen.text((x - 66, y + i * s + s * .44), str(i), F("BOOKOSB.TTF", 52), fill=(250, 240, 214), stroke=5, stroke_fill=(70, 30, 26))
    return f
def dispersa(t0, t1, n=120, seed=3, tri=(1560, 300), c0=(760, 600)):
    """the order of battle dissolves in every direction and gathers again in Tribola"""
    r = random.Random(seed); L = [((c0[0] + (i % 20 - 9.5) * 24, c0[1] + (i // 20 - 2.5) * 30), r.uniform(0, 6.283), r.uniform(260, 560), r.uniform(0, .5)) for i in range(n)]
    def f(pen, t, D):
        a, b = lo(t0), lo(t1)
        for j in range(3):
            for i in range(5): x, y = 170 + j * 62, 420 + i * 86; pen.poly([(x, y), (x + 48, y), (x + 48, y + 66), (x, y + 66)], fill=(176, 44, 38), outline=OUT, w=4); pen.line([(x + 6, y + 60), (x + 42, y + 6)], (236, 220, 190), 4)
        pen.text((250, 372), "romanos", F("BOOKOSB.TTF", 44), fill=(150, 36, 34)); k = back_out(prog(t, b - .2, b + .3))
        if k > .05: pen.ellipse(tri[0], tri[1], 120 * k, 88 * k, fill=(226, 204, 150), outline=OUT, w=6); pen.text((tri[0], tri[1] - 124), "TRIBOLA", F("BOOKOSB.TTF", 58), fill=PAPER)
        for (x, y), an, d, dl in L:
            u = ease_io(prog(t, a + dl, a + dl + 1.5)); v = ease_io(prog(t, b + dl * .8, b + dl * .8 + 1.6)); p = ((lambda q_: q_ if q_ > 400 else 400 + (400 - q_) * .8)(x + math.cos(an) * d * u * 1.35), max(150, min(980, y + math.sin(an) * d * u * .8))); q = (lerp(p[0], tri[0] + math.cos(an * 3) * 90 * (dl + .4), v), lerp(p[1], tri[1] + math.sin(an * 3) * 62 * (dl + .4), v))
            if 0 < u < 1: pen.line([(lerp(x, p[0], max(0, .6)), lerp(y, p[1], .6)), p], (150, 110, 70), 3)
            pen.ellipse(q[0], q[1], 11, 11, fill=(96, 120, 76), outline=OUT, w=3)
        if t < a + .4: pen.text((c0[0], c0[1] - 130), "orden de batalla", F("BOOKOSBI.TTF", 44), fill=PAPER)
    return f
def planeta(x, y, r, at, sx=560, sy=520, sr=150, nombre=None, estrella=None):
    """the orange star and its giant planet"""
    def f(pen, t, D):
        for k, a_ in ((2.1, 26), (1.6, 44), (1.25, 80)): pen.ellipse(sx, sy, sr * k * (1 + .02 * math.sin(t * 3)), sr * k * (1 + .02 * math.sin(t * 3)), fill=(255, 150, 60, a_), outline=None, w=0)
        pen.ellipse(sx, sy, sr, sr, fill=(250, 158, 66), outline=(120, 50, 30), w=5); [pen.ellipse(sx + a * sr, sy + b * sr, sr * c, sr * c * .5, fill=(255, 190, 96), outline=None, w=0) for a, b, c in ((-.3, -.4, .3), (.35, -.1, .22), (-.1, .45, .34))]
        u = back_out(prog(t, lo(at), lo(at) + .6)); R = r * u
        if u > .05:
            pen.ellipse(x, y, R, R, fill=(196, 156, 120), outline=OUT, w=7)
            for i in range(9): v = -.82 + i * .205; w_ = math.sqrt(max(0, 1 - v * v)) * .985; hh = .085; P = [(x + R * w_ * s, y + R * (v + .03 * math.sin(s * 5 + i + t * .6))) for s in np_lin(-1, 1, 18)]; pen.poly(P + [(a, b + R * hh) for a, b in P[::-1]], fill=((226, 196, 156), (168, 118, 92), (210, 172, 130))[i % 3], outline=None, w=0)
            pen.ellipse(x + R * (.3 + .1 * math.sin(t * .4)), y + R * .3, R * .20, R * .11, fill=(190, 84, 60), outline=(120, 60, 46), w=3); pen.poly([(x + R * math.cos(a), y + R * math.sin(a)) for a in np_lin(-1.45, 1.45, 24)] + [(x + R * .55 * math.cos(a), y + R * math.sin(a)) for a in np_lin(1.45, -1.45, 24)], fill=(20, 14, 34, 120), outline=None, w=0); pen.ellipse(x, y, R, R, fill=None, outline=OUT, w=7)
        for s, a, X_0, Y_0, z in ((nombre, nombre and nombre[1], x, y - r - 60, 76), (estrella, estrella and estrella[1], sx, sy + sr + 90, 52)):
            if s and t >= lo(a): pen.text((X_0, Y_0), s[0], F("BOOKOSB.TTF", z), fill=(252, 240, 214), stroke=6, stroke_fill=(30, 20, 40))
    return f
def trampa18(t0, x=960, y=600, r=300):
    """a hand-drawn ring closes"""
    return lambda pen, t, D: pen.line([(x + r * 1.7 * math.cos(a), y + r * .6 * math.sin(a)) for a in np_lin(-1.57, -1.57 + 6.283 * ease_io(prog(t, lo(t0), lo(t0) + 1.0)), 60)], RED_, 12) if t > lo(t0) + .03 else None
def estatua_z(bg, x, g, who="estatua18", act="estatua", k=1.12, ks=1.22, psi=86):
    """the bronze of Barrón on its granite: the statue stands on the pedestal"""
    P_ = cosa(pedestal18, x, g, bg, k, ariete=who == "estatua18"); f = fc(who, x, g - H12(bg, g, k) * 1.245, H12(bg, g, ks), psi, act, nocast=True); f.zs = g + 1; f.shadow = False; return [P_, f]
def bandada_g(n=5, y=(140, 330), seed=3):
    """gulls"""
    r = random.Random(seed); L = [(r.uniform(0, W), r.uniform(*y), r.uniform(26, 46), r.uniform(20, 46), r.random() * 6) for _ in range(n)]
    def f(pen, t, D):
        for x, y_, s, v, ph in L: a = math.sin(t * 5 + ph) * .5; X_0 = (x + v * t) % (W + 100) - 50; pen.line([(X_0 - s, y_ - s * a), (X_0 - s * .4, y_ - s * .25), (X_0, y_), (X_0 + s * .4, y_ - s * .25), (X_0 + s, y_ - s * a)], (60, 56, 62), 5)
    return f
def lluviafina(n=80, a=120):
    r = random.Random(9); L = [(r.uniform(0, W), r.uniform(0, H), r.uniform(.8, 1.2)) for _ in range(n)]
    return lambda pen, t, D: [pen.line([(x - 8, (y + 1500 * t * q) % (H + 60) - 60), (x - 16, (y + 1500 * t * q) % (H + 60) - 14)], (206, 216, 226, a), 3) for x, y, q in L]
def timeline(y, a, b, marks, at0, at1):
    """marks = [(year, label, word time, up?)]; years before Christ are written as such"""
    X_ = lambda yr: 260 + 1400 * (yr - a) / (b - a)
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at0), lo(at1))); pen.line([(260, y), (260 + 1400 * u, y)], OUT, 16); pen.line([(260, y), (260 + 1400 * u, y)], (190, 60, 50), 9)
        for yr, s, at, up in marks:
            k = back_out(prog(t, lo(at), lo(at) + .4))
            if k <= 0: continue
            x = X_(yr); d = -1 if up else 1; pen.ellipse(x, y, 20 * k, 20 * k, fill=GOLD, outline=OUT, w=4); pen.line([(x, y + d * 24), (x, y + d * 80)], OUT, 4); pen.text((x, y + d * 116), f"{-yr} a. C." if yr < 0 else str(yr), F("BOOKOSB.TTF", 62), fill=PAPER); pen.text((x, y + d * 178), s, F("BOOKOSI.TTF", 40), fill=(120, 70, 50))
    return f
def nieve18(n=70):
    r = random.Random(4); L = [(r.uniform(0, W), r.uniform(0, H), r.uniform(.7, 1.3), r.uniform(0, 6)) for _ in range(n)]
    return lambda pen, t, D: [pen.ellipse((x + 40 * math.sin(t * .9 + p)) % W, (y + 120 * t * q) % (H + 20) - 10, 5 * q, 5 * q, fill=(248, 250, 252, 220), outline=None, w=0) for x, y, q, p in L]
def lampara18(x, y, s=1.0):
    """a small oil lamp and its light"""
    def f(pen, t, D):
        k = 1 + .06 * math.sin(t * 11) + .04 * math.sin(t * 17 + 1)
        for r_, a in ((330, 16), (220, 26), (130, 42), (70, 70)): pen.ellipse(x, y - 40 * s, r_ * k * s, r_ * k * s, fill=(255, 190, 90, a), outline=None, w=0)
        pen.poly([(x - 60 * s, y - 18 * s), (x + 50 * s, y - 18 * s), (x + 82 * s, y - 30 * s), (x + 78 * s, y - 12 * s), (x + 36 * s, y + 20 * s), (x - 40 * s, y + 20 * s)], fill=(176, 104, 64), outline=OUT, w=4); fx, fy = x + 78 * s, y - 30 * s; [pen.poly([(fx - 12 * q * s, fy), (fx - 9 * q * s, fy - 22 * q * s), (fx + 5 * math.sin(t * 9) * s, fy - 58 * q * k * s), (fx + 10 * q * s, fy - 20 * q * s), (fx + 11 * q * s, fy)], fill=c, outline=None, w=0) for q, c in ((1, (244, 140, 50)), (.6, (255, 226, 130)))]
    return f
def destello18(at):
    """the blow is not shown: the lamp goes out in a red blink"""
    return lambda pen, t, D: pen.poly([(-10, -10), (W + 10, -10), (W + 10, H + 10), (-10, H + 10)], fill=(110, 16, 20, int(210 * math.exp(-max(0, t - lo(at)) * 1.6))) if t < lo(at) + .5 else (10, 8, 14, int(200 * min(1, (t - lo(at) - .5) * 2 + .4))), outline=None, w=0) if t >= lo(at) else None
def brasas18(x, y, n=46, seed=8):
    """sparks rising from the pyre into the night"""
    r = random.Random(seed); L = [(r.uniform(-240, 240), r.uniform(0, 1), r.uniform(.12, .26), r.uniform(3, 8), r.uniform(0, 6)) for _ in range(n)]
    def f(pen, t, D):
        for dx, p, v, s, ph in L: u = (p + t * v) % 1; pen.ellipse(x + dx * (1 - .3 * u) + 40 * math.sin(t * 1.4 + ph) * u, y + 180 - 760 * u, s * (1 - .5 * u), s * (1 - .5 * u), fill=(255, 170 + int(60 * (1 - u)), 80, int(230 * (1 - u) ** .7)), outline=None, w=0)
    return f
def marco18(x, y, a, b, at):
    """the frame of a painted portrait"""
    def f(pen, t, D):
        k = back_out(prog(t, lo(at), lo(at) + .4))
        if k < .05: return
        for q, c, w_ in ((0, OUT, 46), (0, (196, 150, 70), 34), (14, (240, 206, 120), 6), (-14, (120, 80, 40), 6)): A, B = (a - q) * k, (b - q) * k; pen.line([(x - A, y - B), (x + A, y - B), (x + A, y + B), (x - A, y + B), (x - A, y - B)], c, w_)
    return f
