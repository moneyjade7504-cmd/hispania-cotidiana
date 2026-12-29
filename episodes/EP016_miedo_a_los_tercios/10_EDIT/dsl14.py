# =================================================================== v14 DSL additions (spliced after dsl13 by build14.py)
import cast14, world14, roma3
from cast14 import K12
from world14 import at3, RH
fig = Fig
world12.IND.update(world14.IND); world12.IND["estudio14"] = None
def hostx(end, act="talk", size=.80, psi=84, **k): return CU(end, 2026, "host", "estudio14", psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))


class Clip(Fig):
    """a figure cut off below a screen line: behind the stakes of the rampart, inside the ditch, behind the parapet of a tower"""
    def __init__(self, who, x, g, h, psi, act, cy, **k): k.setdefault("nocast", True); super().__init__(who, x, g, h, psi, act, **k); self.cy = cy
    def draw(self, pen, t, D, key=None):
        p2 = Pen(); super().draw(p2, t, D, key); im = p2.img; y = int(max(0, min(im.height, self.cy * SS_))); im.paste((0, 0, 0, 0), (0, y, im.width, im.height)); pen.img.alpha_composite(im)
from ink import SS as SS_


_WL = {"ext_a": 2.4, "ext_b": 2.4, "pext": 2.4, "pext_c": 2.4, "foso": 2.2}
def wall(bg, xs, kind, psi=90, act="idle", start=0, big=1.0, **kw):
    """men on the rampart walk behind the stakes, seen from outside"""
    n = bg.split("@")[0]; dz = _WL[n]; out = []
    for i, x in enumerate(xs): sx, sy, h = at3(n, x, RH, dz - .2); cy = at3(n, x, RH + (.82 if n == "foso" else 1.05), dz - 1.15)[1]; kk = {a: _deal(v, i) for a, v in kw.items()}; kk.setdefault("seed", (i * .37) % 1); out.append(Clip(K12(kind, start + i) if kind in cast12.KERA else kind, sx, sy, h * big, psi[i % len(psi)] if isinstance(psi, list) else psi, act, cy, **kk))
    return out
def walk(bg, xs, kind, psi=270, act="idle", start=0, **kw):
    """men on the walk seen from inside the camp (backs to us)"""
    n = bg.split("@")[0]; z = {"intv": 24, "puerta": 13, "puerta_ab": 13}[n]; out = []
    for i, x in enumerate(xs): sx, sy, h = at3(n, x, RH, z - .3); kk = {a: _deal(v, i) for a, v in kw.items()}; kk.setdefault("seed", (i * .37) % 1); out.append(Fig(K12(kind, start + i), sx, sy, h, psi[i % len(psi)] if isinstance(psi, list) else psi, act, **kk))
    return out
def inditch(xs, kind, act="dump", start=0, psi=270, y=-1.0, z=-3.6, **kw):
    """attackers down in the ditch of the plate foso"""
    out = []
    for i, x in enumerate(xs): sx, sy, h = at3("foso", x, y, z); kk = {a: _deal(v, i) for a, v in kw.items()}; kk.setdefault("seed", (i * .37) % 1); out.append(Clip(K12(kind, start + i), sx, sy, h, psi[i % len(psi)] if isinstance(psi, list) else psi, act[i % len(act)] if isinstance(act, list) else act, at3("foso", x, 0, -5.7)[1] if y < 0 else 2000, **kk))
    return out


def sleeper(x, g, h, who, psi=0, blanket=(130, 84, 62), **k):
    """a man asleep on the ground under his cloak"""
    Fg = Fig(who, x + h * .50 * (1 if psi == 0 else -1), g, h, psi, "idle", fall_at=-9, fall_back=True, rise=.02, **dict(dict(eyes="closed", mouth="line", brow="neutral", dirt=False, wp=None), **k)); Cv = Prop3(x, g + 3, h, lambda rig, t: rig.loft([(V3((.14 if psi == 0 else -.14) + u * (1 if psi == 0 else -1), .035, 0), V3(0, r_ * (1 + .05 * math.sin(t * 1.6 + x)), 0), V3(0, 0, r_ * 1.5)) for u, r_ in ((-.36, .07), (-.30, .105), (-.12, .115), (.08, .098), (.26, .085), (.36, .05))], blanket, n=20, k=3)); return [Fg, Cv]


# ------------------------------------------------------------------ things that fly
def volley14(shots):
    """[(t0, x0, y0, x1, y1, flight, kind)] kind: flecha | antorcha | barro | pilum | piedra; they stick or burn where they land"""
    def f(pen, t, D):
        for k, (t0, x0, y0, x1, y1, fl, kd) in enumerate(shots):
            u = (t - lo(t0)) / fl
            if u < 0: continue
            arc = abs(x1 - x0) * .10 + 190 * fl; pos = lambda q: (lerp(x0, x1, q), lerp(y0, y1, q) - math.sin(math.pi * q) * arc); q = min(1, u); x, y = pos(q); a, b = pos(max(0, q - .03)), pos(min(1, q + .001)); L = max(1, math.hypot(b[0] - a[0], b[1] - a[1])); dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; s = .55 + .45 * (y1 / H)
            if kd in ("flecha", "pilum"):
                ln = (64 if kd == "flecha" else 150) * s; pen.line([(x - dx * ln, y - dy * ln), (x, y)], OUT, 7 * s); pen.line([(x - dx * ln, y - dy * ln), (x, y)], (190, 150, 96), 3.4 * s)
                if kd == "flecha": [pen.line([(x - dx * ln * v_, y - dy * ln * v_), (x - dx * ln * (v_ + .16) + c_ * dy * 7 * s, y - dy * ln * (v_ + .16) - c_ * dx * 7 * s)], (236, 230, 214), 3) for c_ in (1, -1) for v_ in (.76, .88)]
            elif kd == "piedra": pen.ellipse(x, y, 11 * s, 10 * s, fill=(160, 152, 142), outline=OUT, w=3)
            elif kd in ("antorcha", "barro"):
                if u < 1: [pen.ellipse(*pos(max(0, q - j * .022)), (22 - j * 3.4) * s, (22 - j * 3.4) * s, fill=(255, 160 - j * 16, 60, 120 - j * 18), outline=None, w=0) for j in range(1, 6)]
                if kd == "antorcha": pen.line([(x - dx * 44 * s, y - dy * 44 * s), (x, y)], OUT, 10 * s); pen.line([(x - dx * 44 * s, y - dy * 44 * s), (x, y)], (134, 94, 58), 6 * s)
                r_ = (13 + 2 * math.sin(t * 13 + k)) * s; pen.ellipse(x, y, r_ * 2.6, r_ * 2.2, fill=(255, 150, 60, 50), outline=None, w=0); pen.ellipse(x, y, r_, r_, fill=(255, 120, 44), outline=(150, 44, 26) if kd == "barro" else None, w=2 if kd == "barro" else 0); pen.ellipse(x, y, r_ * .5, r_ * .5, fill=(255, 226, 140), outline=None, w=0)
    return f
def rain14(n, t0, t1, box, kinds=("flecha", "flecha", "antorcha"), seed=3, x0=(-100, 500), y0=(120, 320), fl=1.1):
    """n missiles between two word times, landing inside box = (x0, x1, y0, y1)"""
    r = random.Random(seed); return volley14([(Ab(lerp(float(t0), float(t1), (i + r.random()) / n)) if isinstance(t0, Ab) else lerp(t0, t1, (i + r.random()) / n), r.uniform(*x0), r.uniform(*y0), r.uniform(box[0], box[1]), r.uniform(box[2], box[3]), fl * r.uniform(.85, 1.15), kinds[i % len(kinds)]) for i in range(n)])


def torches(pts):
    """torches and fires far away: [(x, y, size)]"""
    def f(pen, t, D):
        for k, (x, y, s) in enumerate(pts): q = 1 + .16 * math.sin(t * 12 + k * 1.7); pen.ellipse(x, y, s * 3.4 * q, s * 2.8 * q, fill=(255, 150, 60, 36), outline=None, w=0); pen.poly([(x - s * .5, y + s * .6), (x - s * .4 * q, y - s * .2), (x + math.sin(t * 9 + k) * s * .2, y - s * 1.3 * q), (x + s * .4 * q, y - s * .2), (x + s * .5, y + s * .6)], fill=(255, 150, 60), outline=None, w=0); pen.ellipse(x, y + s * .1, s * .26, s * .4, fill=(255, 236, 170), outline=None, w=0)
    return f
def farfires(n=30, seed=2, y0=500, y1=600, x0=0, x1=W, s=(3, 7)): r = random.Random(seed); return torches([(r.uniform(x0, x1), (y := r.uniform(y0, y1)), lerp(s[0], s[1], (y - y0) / max(1, y1 - y0))) for _ in range(n)])
def ringfires(name="solo14", R=110, n=40, seed=4): r = random.Random(seed); return torches([(*at3(name, math.cos(a) * R * r.uniform(.96, 1.16), 0, math.sin(a) * R * r.uniform(.96, 1.1))[:2], 7) for a in [2 * math.pi * i / n for i in range(n)]])
def snowfx(n=110, seed=3):
    def f(pen, t, D):
        r = random.Random(seed)
        for _ in range(n): s = r.uniform(2, 6); x = (r.uniform(0, W) + t * 40 * s / 4 + 18 * math.sin(t + s)) % W; y = (r.uniform(0, H) + t * 70 * s / 4) % H; pen.ellipse(x, y, s, s, fill=(246, 248, 250, 210), outline=None, w=0)
    return f
def glow(x, y, r, a=60, col=(255, 160, 70)): return lambda pen, t, D: [pen.ellipse(x, y, r * k * (1 + .03 * math.sin(t * 9)), r * k * .8, fill=col + (int(a * q),), outline=None, w=0) for k, q in [(1 - j * .085, .13) for j in range(11)]]


# ------------------------------------------------------------------ the camp from above
def belt(at, name="aereo", a=.58, b=.97, col=(226, 120, 50)):
    """colours the empty belt between tents and rampart"""
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at) + .6))
        if u <= 0: return
        A = world14.A_; P = lambda k: [at3(name, sx * A * k, 0, sz * A * k)[:2] for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o, i = P(b), P(a); k = int((110 + 26 * math.sin(t * 4)) * u)
        for j in range(4): m = (j + 1) % 4; pen.poly([o[j], o[m], i[m], i[j]], fill=col + (k,), outline=None, w=0)
        for q in (o, i): pen.line(q + [q[0]], (176, 60, 36, int(230 * u)), 6)
    return f
def path14(pts, at, dur=1.0, name="aereo", col=RED_, w_=11):
    """a way through the streets: points on the ground of the model"""
    P = [at3(name, x, 0, z)[:2] for x, z in pts]; return lambda pen, t, D: route(P, 0.0, dur, col, w=w_)(pen, t - lo(at), D) if t >= lo(at) else None
def spots(pts, name="aereo", r=15, col=(255, 206, 96), at=None, step=0.0):
    P = [at3(name, x, y, z)[:2] for x, y, z in pts]
    def f(pen, t, D):
        for i, (x, y) in enumerate(P):
            u = 1.0 if at is None else back_out(prog(t, lo(at) + i * step, lo(at) + i * step + .3))
            if u > .05: q = r * u * (1 + .08 * math.sin(t * 6 + i)); pen.ellipse(x, y, q * 2, q * 2, fill=col + (60,), outline=None, w=0); pen.ellipse(x, y, q, q, fill=col, outline=OUT, w=3)
    return f
def moving(pts, t0, dur, name="aereo", n=1, gap=.08, r=13, col=(255, 206, 96)):
    """dots that travel along a path of the plan (rounds, tablets, men running to their posts)"""
    P = [at3(name, x, 0, z)[:2] for x, z in pts]; L = [0.0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + math.dist(a, b))
    def pos(u):
        s = max(0, min(1, u)) * L[-1]
        for i in range(len(P) - 1):
            if s <= L[i + 1] or i == len(P) - 2: q = (s - L[i]) / max(1e-6, L[i + 1] - L[i]); return lerp(P[i][0], P[i + 1][0], q), lerp(P[i][1], P[i + 1][1], q)
    def f(pen, t, D):
        for j in range(n):
            u = (t - lo(t0)) / dur - j * gap
            if u > 0: x, y = pos(u); pen.ellipse(x, y, r * 2, r * 2, fill=col + (70,), outline=None, w=0); pen.ellipse(x, y, r, r, fill=col, outline=OUT, w=3)
    return f
def atag(x, z, dx, dy, s, at, name="aereo", size=44): p = at3(name, x, 0, z); return call(p[0], p[1], p[0] + dx, p[1] + dy, s, at, size)


# ------------------------------------------------------------------ drawings on parchment
def profile14(dig=None, wall_=None, stakes_=None):
    """section through ditch and rampart, 1 m = 150 px"""
    m = 150; g = 690; X0 = 640
    def f(pen, t, D):
        d = 1.0 if dig is None else ease_io(prog(t, lo(dig), lo(dig) + .9)); w_ = 1.0 if wall_ is None else ease_io(prog(t, lo(wall_), lo(wall_) + .9)); s = 1.0 if stakes_ is None else prog(t, lo(stakes_), lo(stakes_) + .9); E = (176, 138, 94); top = g - 2.0 * m * w_
        pen.poly([(-20, g), (X0, g), (X0 + .9 * m, g + 1.8 * m * d), (X0 + 1.8 * m, g), (W + 20, g), (W + 20, H + 20), (-20, H + 20)], fill=E, outline=OUT, w=6); r = random.Random(3); [pen.ellipse(r.uniform(0, W), r.uniform(g + 300, H), 12, 6, fill=shade(E, r.uniform(.82, .95)), outline=None, w=0) for _ in range(50)]
        if w_ > .02:
            a, b = X0 + 2.2 * m, X0 + 5.6 * m; pen.poly([(a, g), (a + .8 * m, top), (b - 1.2 * m, top), (b, g)], fill=(138, 136, 86), outline=OUT, w=6)
            for k in range(1, 6): y = g - (g - top) * k / 6; q = k / 6; pen.line([(a + .8 * m * q, y), (b - 1.2 * m * q, y)], (108, 106, 66), 3)
        for k in range(int(6 * s)): x = X0 + 3.1 * m + k * 26; pen.poly([(x, top), (x + 22, top), (x + 22, top - 190), (x + 11, top - 222), (x, top - 190)], fill=(150, 108, 68), outline=OUT, w=4)
    return f


def nightdial(at, turn=None, hi=None, hi_at=None):
    """the night cut in four watches"""
    def f(pen, t, D):
        cx, cy, R = 960, 780, 470; u = ease_io(prog(t, lo(at), lo(at) + .9)); cs = [(52, 60, 104), (36, 42, 84), (28, 34, 74), (66, 70, 118)]
        for i in range(4):
            if u * 4 <= i: continue
            v = min(1, u * 4 - i); a0_, a1 = math.pi * (1 - i / 4), math.pi * (1 - (i + v) / 4); P = [(cx, cy)] + [(cx + R * math.cos(lerp(a0_, a1, q / 12)), cy - R * math.sin(lerp(a0_, a1, q / 12))) for q in range(13)]; on = hi is not None and i == hi and t >= lo(hi_at if hi_at is not None else at); pen.poly(P, fill=(206, 130, 60) if on else cs[i], outline=OUT, w=6); a = math.pi * (1 - (i + .5) / 4)
            if v > .8: pen.text((cx + R * .66 * math.cos(a), cy - R * .66 * math.sin(a)), ("I", "II", "III", "IV")[i], F("BOOKOSB.TTF", 92), fill=(246, 234, 200))
        r = random.Random(5); [pen.ellipse(cx + R * q * math.cos(a), cy - R * q * math.sin(a), 4, 4, fill=(250, 240, 200), outline=None, w=0) for q, a in ((r.uniform(.2, .95), r.uniform(.05, 3.09)) for _ in range(40)) if u > .95]
        if turn: v = prog(t, lo(turn[0]), lo(turn[1])); a = math.pi * (1 - v); x, y = cx + (R + 66) * math.cos(a), cy - (R + 66) * math.sin(a); pen.ellipse(x, y, 46, 46, fill=(246, 238, 206), outline=OUT, w=5); pen.ellipse(x + 16, y - 6, 34, 36, fill=(244, 234, 206), outline=None, w=0)
        pen.text((cx - R, cy + 46), "ocaso", F("BOOKOSBI.TTF", 40), fill=PAPER); pen.text((cx + R, cy + 46), "alba", F("BOOKOSBI.TTF", 40), fill=PAPER)
    return f


def tabla14(x, y, s, rows, at, tilt=-.05):
    """the tessera: a wooden tablet with writing"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .4))
        if u < .05: return
        c, n = math.cos(tilt), math.sin(tilt); P = lambda a, b: (x + (a * c - b * n) * s * u, y + (a * n + b * c) * s * u); pen.poly([P(-1, -.72), P(1, -.72), P(1, .72), P(-1, .72)], fill=(196, 150, 96), outline=OUT, w=7); pen.poly([P(-.88, -.60), P(.88, -.60), P(.88, .60), P(-.88, .60)], fill=(222, 182, 124), outline=(140, 98, 60), w=4); [pen.line([P(-.8, v), P(.8, v + .03)], (200, 158, 104), 3) for v in (-.4, -.1, .2, .45)]
        for i, r_ in enumerate(rows): pen.text(P(0, (i - (len(rows) - 1) / 2) * .42), r_, F("BOOKOSB.TTF", s * .30), fill=(80, 46, 34))
    return f


def fichas(n, x, y, gap, at, step=.12, miss=None, miss_at=None, label=True):
    """the tokens laid on the table; one may be missing"""
    def f(pen, t, D):
        for i in range(n):
            u = back_out(prog(t, lo(at) + i * step, lo(at) + i * step + .25)); xx = x + (i - (n - 1) / 2) * gap
            if miss is not None and i == miss and t >= lo(miss_at): q = 1 + .06 * math.sin(t * 7); pen.ellipse(xx, y, 58 * q, 66 * q, fill=None, outline=RED_, w=8); pen.text((xx, y), "?", F("BOOKOSB.TTF", 86), fill=RED_); continue
            if miss is not None and i == miss: continue
            if u > .05: pen.poly([(xx - 44 * u, y - 60 * u), (xx + 44 * u, y - 60 * u), (xx + 44 * u, y + 60 * u), (xx - 44 * u, y + 60 * u)], fill=(206, 162, 106), outline=OUT, w=5); (pen.text((xx, y), ("I", "II", "III", "IV", "V", "VI", "VII", "VIII")[i], F("BOOKOSB.TTF", 44 * u), fill=(80, 46, 34)) if label and u > .3 else None)
    return f


def clepsidra(x, y, s):
    """water clock: an upper jar that empties into a lower one"""
    def f(pen, t, D):
        u = (t / max(D, 1)) * .8 + .1
        for k, (yy, lv) in enumerate(((y - s * 1.1, 1 - u), (y + s * .75, u))):
            pen.poly([(x - s * .6, yy - s * .6), (x + s * .6, yy - s * .6), (x + s * .42, yy + s * .55), (x - s * .42, yy + s * .55)], fill=(206, 150, 100), outline=OUT, w=6); h_ = s * 1.0 * lv; pen.poly([(x - s * .36, yy + s * .45), (x + s * .36, yy + s * .45), (x + s * (.36 + .1 * lv), yy + s * .45 - h_ * .85), (x - s * (.36 + .1 * lv), yy + s * .45 - h_ * .85)], fill=(120, 168, 186), outline=(60, 100, 120), w=3)
        pen.line([(x, y - s * .5), (x, y + s * .6)], (120, 168, 186), 6); [pen.ellipse(x, y - s * .45 + ((t * 1.7 + i / 3) % 1) * s * 1.0, 8, 11, fill=(150, 196, 210), outline=None, w=0) for i in range(3)]
    return f


def carta14(x, y, s, rows, at, font="pala.ttf", tilt=.03):
    """a strip of papyrus with writing"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .45))
        if u < .05: return
        c, n = math.cos(tilt), math.sin(tilt); P = lambda a, b: (x + (a * c - b * n) * s * u, y + (a * n + b * c) * s * u); pen.poly([P(-1.2, -.6), P(1.2, -.6), P(1.2, .6), P(-1.2, .6)], fill=(232, 210, 158), outline=OUT, w=6); [pen.line([P(-1.15, v), P(1.15, v)], (214, 188, 132), 2) for v in [k * .1 - .5 for k in range(11)]]; [pen.line([P(q, -.62), P(q, .62)], (176, 140, 90), 22) for q in (-1.2, 1.2)]
        for i, r_ in enumerate(rows): pen.text(P(0, (i - (len(rows) - 1) / 2) * .40), r_, F(font, s * .27), fill=(70, 42, 34))
    return f


# ------------------------------------------------------------------ engines and frames
def siege14(rig, t, psi=270.0):
    """tower on wheels with hides in front"""
    G = rig3.ground(psi); r = random.Random(3)
    def lev(u0, u1, w0, w1, c):
        q = lambda f, l, u, w_: G(f * w_, l * w_, u)
        for (a, b, n) in (((1, -1), (1, 1), G.f), ((-1, -1), (-1, 1), -G.f), ((-1, 1), (1, 1), G.l), ((-1, -1), (1, -1), -G.l)):
            if float((n * rig.view).sum()) > 0: rig.plate([q(a[0], a[1], u0, w0), q(b[0], b[1], u0, w0), q(b[0], b[1], u1, w1), q(a[0], a[1], u1, w1)], c, nrm=n); [rig.op_line([q(a[0], a[1], lerp(u0, u1, k), lerp(w0, w1, k)), q(b[0], b[1], lerp(u0, u1, k), lerp(w0, w1, k))], (92, 66, 48), rig.lw) for k in (.2, .4, .6, .8)]
        if float((G.u * rig.view).sum()) > 0: rig.plate([q(a, b, u1, w1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (166, 124, 80), nrm=G.u)
    lev(.10, .42, .24, .22, (150, 108, 68)); lev(.42, .72, .21, .19, (162, 118, 74)); lev(.72, .95, .18, .17, (150, 108, 68))
    for s in (1, -1):
        for f_ in (-.16, .16): c = G(f_, s * .25, .07); rig.begin(rig.depth(c) + .02); rig.op_ell(c, rig.h * .07, rig.h * .07, (120, 84, 54), OUT, rig.lw * 1.4); rig.op_ell(c, rig.h * .02, rig.h * .02, (90, 64, 44), OUT, rig.lw)


def gateframe(pen, t, D):
    """looking into the camp from under the gate: posts and lintel in front"""
    c = (126, 88, 56)
    for s in (-1, 1): x = 960 + s * 830; pen.poly([(x - 70, -10), (x + 70, -10), (x + 70, H + 10), (x - 70, H + 10)], fill=c, outline=OUT, w=7); [pen.line([(x + k, 0), (x + k + 6, H)], shade(c, .8), 4) for k in (-34, 4, 38)]
    pen.poly([(-10, -10), (W + 10, -10), (W + 10, 74), (-10, 74)], fill=shade(c, .9), outline=OUT, w=7)


def stuck(x, y, s, at, letter=True):
    """a spear nailed in a beam with a letter tied to its strap"""
    def f(pen, t, D):
        u = prog(t, lo(at) - .25, lo(at));
        if u <= 0: return
        q = math.exp(-max(0, t - lo(at)) * 5) * math.sin((t - lo(at)) * 40) * .05 if t > lo(at) else 0; a = -.50 + q; dx, dy = math.cos(a), math.sin(a); ox, oy = (1 - u) * -900, (1 - u) * 520; p = (x + ox, y + oy); e = (p[0] - dx * s * 3.2, p[1] - dy * s * 3.2); pen.line([e, p], OUT, s * .13); pen.line([e, p], (176, 130, 80), s * .08); m = (p[0] - dx * s * .9, p[1] - dy * s * .9)
        if letter: pen.poly([(m[0] - s * .34, m[1] - s * .05), (m[0] + s * .30, m[1] - s * .16), (m[0] + s * .36, m[1] + s * .16), (m[0] - s * .28, m[1] + s * .26)], fill=(236, 216, 166), outline=OUT, w=5); pen.line([(m[0] - s * .02, m[1] - s * .14), (m[0] + s * .05, m[1] + s * .24)], RED_, s * .05)
    return f


def stepper(items, at, dt=.5):
    """words that appear one after another: [(text, x, y, word time)]"""
    return [lab(x, y, s, w_, 50, box=True) for s, x, y, w_ in items]


def dim14(pen, a=70): pen.poly([(0, 0), (W, 0), (W, H), (0, H)], fill=(16, 20, 44, a), outline=None, w=0)
def dark(a=70): return lambda pen, t, D: dim14(pen, a)


_X13 = X; _mass12 = mass; _fight12 = fight
class mass:
    """as before, but the crowd takes the light of the shot it stands in"""
    def __init__(self, *a, **k): self.a, self.k, self.mode, self.f = list(a), k, None, None
    def __call__(self, pen, t, D):
        if self.f is None:
            if self.mode and "@" not in self.a[3] and not self.k.get("key"): self.a[3] += "@" + self.mode
            self.f = _mass12(*self.a, **self.k)
        return self.f(pen, t, D)
def fight(bg, pairs, k=.95, start=0, es="piq", tr="jan", wes="estoque", wtr=None):
    out = _fight12(bg, pairs, k, start, es, tr, wes)
    for a in out[1::2]: a.kw["wp"] = wtr or wes
    return out
def X(end, yr, bg, acts=(), look=None, gags=(), key=None, **k):
    """actors given in `under` (men on the wall) join the cast in front of nobody: drawn first, with their word times"""
    u = k.get("under") or []; u = list(u) if isinstance(u, (list, tuple)) else [u]; men = [a for a in u if hasattr(a, "draw")]; fn = [a for a in u if not hasattr(a, "draw")]; k["under"] = fn or None; md = bg.split("@")[1] if isinstance(bg, str) and "@" in bg else None
    for q in fn + (list(k["over"]) if isinstance(k.get("over"), (list, tuple)) else []):
        if isinstance(q, mass): q.mode = md
    return _X13(end, yr, bg, men + list(acts), look, gags, key, **k)
