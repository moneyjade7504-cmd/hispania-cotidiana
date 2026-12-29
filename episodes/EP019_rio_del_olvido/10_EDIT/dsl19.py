# =================================================================== v19 DSL additions (spliced after dsl18 by build19.py)
import cast19, world19, gym19
from cast19 import K12
from gym19 import cesta19, tumba19, barco19, arcones19, insignia_clavada
world12.IND.update(world19.IND); world12.IND.update({"estudio19": None, "hades19": None})
def hostx(end, act="talk", size=.80, psi=84, bg="estudio19", **k): return CU(end, 2026, "host", bg, psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))
OPEN.update({"limia19": (), "limian19": (), "camino19": ("hierba", "rama"), "foro19": (), "templo19": (), "moron19": (), "olisipo19": (), "duero19": (), "mino19": (), "castro19": ("hierba",), "talabriga19": ("hierba",), "casa19": ("hierba", "rama"), "academia19": ("rama",), "ocaso19": (), "tumbas19": ("rama",), "puente19": (), "xinzo19": ()})
BB.update({"ib19": (-12.965, 35.6, 6.965, 44.2), "norte19": (-13.606, 38.3, -0.394, 43.9), "hoy19": (-9.835, 41.3, -6.365, 42.75)})
LIV19 = ("Tito Livio, «Períocas»", "55"); EST19 = lambda c: ("Estrabón, «Geografía»", c); FLO = ("Floro, «Epítome»", "1, 33"); PLU = ("Plutarco, «Cuestiones romanas»", "34")
RIOS = {"Tajo": [(-4.03, 39.86), (-5.2, 39.8), (-6.9, 39.7), (-7.5, 39.66), (-8.2, 39.46), (-8.5, 39.38), (-8.75, 39.15), (-9.0, 38.85), (-9.3, 38.68)], "Duero": [(-3.6, 41.65), (-4.9, 41.5), (-5.75, 41.5), (-6.25, 41.52), (-6.93, 41.03), (-7.2, 41.16), (-7.79, 41.16), (-8.2, 41.07), (-8.67, 41.14)],
        "Limia": [(-7.62, 42.12), (-7.73, 42.05), (-7.92, 41.97), (-8.05, 41.92), (-8.2, 41.87), (-8.42, 41.81), (-8.58, 41.77), (-8.72, 41.72), (-8.84, 41.69)], "Miño": [(-7.54, 43.02), (-7.72, 42.66), (-7.87, 42.34), (-8.12, 42.27), (-8.33, 42.10), (-8.65, 42.05), (-8.76, 41.95), (-8.87, 41.87)],
        "Raya": [(-8.87, 41.87), (-8.65, 42.05), (-8.33, 42.10), (-8.2, 42.13), (-8.18, 41.98), (-8.17, 41.86), (-8.06, 41.81), (-7.92, 41.88), (-7.88, 41.93), (-7.6, 41.84), (-7.42, 41.82), (-7.2, 41.88), (-6.98, 41.96), (-6.6, 41.95), (-6.55, 41.70), (-6.4, 41.67)]}
def rio19(m, name, at, dur=1.2, w_=12, label=None, dx=0, dy=-46, size=52, col=(56, 128, 168), dash=False):
    """a river runs on the map from its source to the sea; a border is drawn in dashes"""
    q = [mp(m, *p) for p in RIOS[name]]; P = []; r = random.Random(len(name))
    for a, b in zip(q, q[1:]): n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 14)); P += [(lerp(a[0], b[0], i / n) + r.uniform(-3, 3), lerp(a[1], b[1], i / n) + r.uniform(-3, 3)) for i in range(n)]
    P.append(q[-1]); amp = 0 if dash else 7; P = [(x, y + amp * math.sin(i * .62) + amp * .7 * math.sin(i * .27 + 1)) if 0 < i < len(P) - 1 else (x, y) for i, (x, y) in enumerate(P)]; mid = P[len(P) // 2]
    def f(pen, t, D):
        k = 1.0 if at is None else ease_io(prog(t, lo(at), lo(at) + dur)); n = int(len(P) * k)
        if n < 2: return
        if dash: [pen.line(P[i:i + 2], col, w_) for i in range(0, n - 1, 3)]
        else:
            pen.line(P[:n], (30, 60, 84), w_ + 7); pen.line(P[:n], col, w_); s = int(t * 26) % 9; [pen.line(P[i:i + 2], (196, 226, 236), w_ * .4) for i in range(s, n - 2, 9)]
        if label and k > .5: pen.text((mid[0] + dx, mid[1] + dy), label, F("BOOKOSBI.TTF", size), fill=(24, 66, 96), stroke=6, stroke_fill=(244, 234, 206), alpha=int(255 * min(1, (k - .5) * 4)))
    return f
def moj(who, x, g, bg, psi, act="idle", k=1.05, hondo=.30, **kw): return pj(who, x, g, bg, psi, act, k, dip=hondo, **kw)
def vadean(kind, bg, pts, x1=None, g1=None, start=0, k=1.0, hondo=.30, who=None, **kw):
    """men who wade towards us (or stand in the river): [(x, g, x1, g1)] or [(x, g)]"""
    out = []
    for i, p in enumerate(pts):
        w_ = (who or {}).get(i) or K12(kind, start + i); x, g = p[:2]; h = H12(bg, g, k)
        if len(p) == 4: out.append(fc(w_, x, g, h, 90, "idle", dip=hondo, route=[(x, g), (p[2], p[3])], hz=_hz(bg), pace=kw.get("pace", .55), end=90, **{a: b for a, b in kw.items() if a != "pace"}))
        else: out.append(fc(w_, x, g, h, 74 + (i * 11) % 34, kw.get("act", "idle"), dip=hondo, **{a: b for a, b in kw.items() if a != "act"}))
    return out
def brillos(y0, y1, n=70, seed=5, col=(255, 240, 196), v=30):
    """the light of the sky dances on the water"""
    r = random.Random(seed); L = [(r.uniform(0, W), r.random(), r.uniform(0, 6)) for _ in range(n)]
    def f(pen, t, D):
        for x, u, p in L:
            a = math.sin(t * 2.4 + p * 3)
            if a > 0: y = lerp(y0, y1, u ** 1.4); L_ = (12 + 60 * u) * a; xx = (x + v * t * (.4 + u)) % (W + 80) - 40; pen.line([(xx - L_, y), (xx + L_, y)], (*col, int(170 * a)), 2 + 3 * u)
    return f
def velo19(at, dur=1.0, col=(214, 230, 236), a=150):
    """everything pales: memory goes"""
    return lambda pen, t, D: pen.poly([(-10, -10), (W + 10, -10), (W + 10, H + 10), (-10, H + 10)], fill=(*col, int(a * ease_io(prog(t, lo(at), lo(at) + dur)))), outline=None, w=0) if t > lo(at) else None
def _ico19(pen, kind, x, y, s, a=255):
    q = lambda c: (*c, a); P = lambda L: [(x + u * s, y + v * s) for u, v in L]
    if kind == "madre": pen.ellipse(x, y - .10 * s, .34 * s, .40 * s, fill=q((222, 176, 136)), outline=q(OUT), w=4); pen.poly(P([(-.40, -.02), (-.36, -.42), (0, -.62), (.36, -.42), (.40, -.02), (.26, -.30), (0, -.38), (-.26, -.30)]), fill=q((150, 138, 128)), outline=q(OUT), w=4); [pen.line(P([(d - .06, -.10), (d + .06, -.10)]), q(OUT), 4) for d in (-.14, .14)]; pen.line(P([(-.10, .10), (0, .15), (.10, .10)]), q((150, 60, 50)), 5); pen.poly(P([(-.52, .62), (-.34, .32), (.34, .32), (.52, .62)]), fill=q((206, 150, 104)), outline=q(OUT), w=4)
    elif kind == "hijos":
        for d, z, c, h_ in ((-.26, 1, (90, 62, 42), 0), (.28, .86, (120, 80, 50), .10)): pen.ellipse(x + d * s, y + (-.06 + h_) * s, .22 * z * s, .26 * z * s, fill=q((232, 188, 148)), outline=q(OUT), w=4); pen.poly([(x + (d + u * z) * s, y + (h_ + v * z) * s) for u, v in ((-.25, -.06), (-.20, -.34), (0, -.42), (.20, -.34), (.25, -.06), (.12, -.20), (-.12, -.20))], fill=q(c), outline=q(OUT), w=4); [pen.ellipse(x + (d + e * z) * s, y + (-.04 + h_) * s, 4, 6, fill=q(OUT), outline=None, w=0) for e in (-.09, .09)]; pen.line([(x + (d - .07) * s, y + (.08 + h_) * s), (x + d * s, y + (.12 + h_) * s), (x + (d + .07) * s, y + (.08 + h_) * s)], q((150, 60, 50)), 4); pen.poly([(x + (d + u * z) * s, y + (.24 + h_ + v) * s) for u, v in ((-.26, .40), (-.18, 0), (.18, 0), (.26, .40))], fill=q(((214, 196, 156), (206, 130, 100))[d > 0]), outline=q(OUT), w=4)
    elif kind == "camino": pen.poly(P([(-.8, .2), (-.3, -.10), (.3, -.16), (.8, .1), (.8, .7), (-.8, .7)]), fill=q((170, 164, 96)), outline=q(OUT), w=3); pen.poly(P([(.20, -.13), (.26, -.13), (.10, .14), (.36, .70), (-.30, .70), (-.06, .16)]), fill=q((236, 218, 172)), outline=q(OUT), w=3); pen.poly(P([(.02, -.10), (.02, -.34), (.40, -.34), (.40, -.10)]), fill=q((240, 220, 180)), outline=q(OUT), w=3); pen.poly(P([(-.03, -.32), (.06, -.50), (.36, -.50), (.45, -.32)]), fill=q((200, 108, 72)), outline=q(OUT), w=3); pen.poly(P([(-.52, .10), (-.42, -.56), (-.32, .10)]), fill=q((76, 102, 66)), outline=q(OUT), w=3)
    elif kind == "nombre": pen.poly(P([(-.72, -.30), (.72, -.30), (.72, .34), (-.72, .34)]), fill=q((226, 196, 140)), outline=q(OUT), w=5); pen.text((x, y + .02 * s), "CAYO", F("BOOKOSB.TTF", max(8, .42 * s)), fill=(72, 44, 30), alpha=a)
def recuerdo(x, y, s, kind, at, borra=None, dur=1.1, seed=1):
    """a memory in a cloud of light; at `borra` the water takes it: it breaks into drops and pales"""
    r = random.Random(seed); G = [(r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(.5, 1.3)) for _ in range(34)]
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .45)); v = 0 if borra is None else ease_io(prog(t, lo(borra), lo(borra) + dur))
        if u < .05: return
        z = s * u; yy = y + 8 * math.sin(t * 1.6 + seed); a = int(255 * (1 - v))
        if a > 8:
            for k, al in ((1.28, 40), (1.14, 80)): pen.ellipse(x, yy, z * k, z * .92 * k, fill=(255, 246, 214, int(al * (1 - v))), outline=None, w=0)
            pen.ellipse(x, yy, z, z * .92, fill=(250, 240, 212, a), outline=(*OUT, a), w=5); _ico19(pen, kind, x, yy, z * .86, a)
        if 0 < v < 1:
            for gx, gy, q in G: pen.ellipse(x + gx * z * (.8 + .3 * v), yy + gy * z * .7 + 340 * v * v * q, 13 * q * (1 - v * .5), 18 * q * (1 - v * .5), fill=(150, 200, 220, int(230 * math.sin(math.pi * v))), outline=None, w=0)
    return f
def palabra(x, y, s, at, borra=None, size=150, col=(250, 240, 214), st=(40, 60, 76), dur=1.3):
    """a word written on the water; the current takes its letters one by one"""
    fnt = F("BOOKOSB.TTF", size); wd = [fnt.getlength(c) / SS if fnt.getlength("M") > size * 1.4 else fnt.getlength(c) for c in s]; tot = sum(wd)
    def f(pen, t, D):
        k = ease_out(prog(t, lo(at), lo(at) + .5))
        if k < .03: return
        xx = x - tot / 2
        for i, c in enumerate(s):
            v = 0 if borra is None else ease_io(prog(t, lo(borra) + i * .09, lo(borra) + i * .09 + dur)); cx = xx + wd[i] / 2; xx += wd[i]; a = int(255 * k * (1 - v))
            if a > 4 and c != " ": pen.text((cx + 260 * v * v, y + 7 * math.sin(t * 2.2 + i * .7) + 60 * v), c, fnt, fill=col, stroke=7, stroke_fill=st, alpha=a)
    return f
def nombres(L_, x0=960, y0=300, size=74):
    """names that fly over the water: [(name, word time, x of the man, y of the man)]"""
    def f(pen, t, D):
        for i, (s, at, x, y) in enumerate(L_):
            u = prog(t, lo(at), lo(at) + 1.1)
            if u <= 0: continue
            e = ease_io(u); a = int(255 * min(1, u * 5) * (1 - max(0, (t - lo(at) - 1.9)) * 2 if t - lo(at) > 1.9 else 1))
            if a > 5: pen.text((lerp(x0, x, e), lerp(y0, y, e) - 90 * math.sin(math.pi * e)), s, F("BOOKOSB.TTF", max(10, int(size * (.5 + .5 * e)))), fill=(250, 240, 214), stroke=7, stroke_fill=(120, 34, 32), alpha=a)
    return f
def sestercio(x, y, r, at, giro=.9, out=None):
    """one coin: spins down and lies there. 138 BC: a small silver piece with Roma and the Twins, mark IIS"""
    def f(pen, t, D):
        u = prog(t, lo(at), lo(at) + giro)
        if u <= 0: return
        e = ease_out(u); c = abs(math.cos((1 - e) * 14)); w_ = max(.06, c) * r; yy = lerp(y - 700, y, e); pen.ellipse(x + 12, yy + 16, w_ * 1.02, r, fill=(40, 28, 24, 90), outline=None, w=0); pen.ellipse(x, yy, w_, r, fill=(206, 208, 212), outline=OUT, w=8); pen.ellipse(x, yy, w_ * .88, r * .88, fill=(224, 226, 228), outline=(136, 138, 146), w=4)
        if c > .55:
            q = lambda L: [(x + a * w_, yy + b * r) for a, b in L]; g1, g2, g3 = (176, 178, 188), (198, 200, 208), (92, 94, 106)
            pen.poly(q([(-.24, .58), (-.14, .30), (-.18, .08), (-.16, -.12), (.10, -.22), (.30, -.16), (.36, -.04), (.47, .09), (.38, .13), (.40, .20), (.36, .24), (.38, .30), (.30, .39), (.14, .38), (.10, .44), (.20, .62)]), fill=g1, outline=g3, w=5); pen.poly(q([(-.40, .20), (-.38, -.20), (-.20, -.48), (.08, -.56), (.32, -.40), (.44, -.14), (.30, -.17), (.10, -.20), (-.04, -.02), (-.10, .14), (-.24, .28)]), fill=g2, outline=g3, w=5)
            pen.poly(q([(.10, -.56), (.02, -.76), (-.24, -.74), (-.46, -.52), (-.54, -.20), (-.38, -.30), (-.18, -.50)]), fill=g1, outline=g3, w=4); [pen.line(q([(-.12 - .05 * k_, -.10 + .05 * k_), (-.32 - .03 * k_, -.32 + .08 * k_)]), g3, 5) for k_ in range(4)]; pen.line(q([(.20, -.05), (.30, -.05)]), g3, 6); pen.line(q([(.26, .24), (.36, .24)]), g3, 5); pen.ellipse(x + .02 * w_, yy + .20 * r, .03 * w_, .04 * r, fill=g3, outline=None, w=0)
            pen.text((x - w_ * .62, yy + r * .12), "IIS", F("BOOKOSB.TTF", max(8, int(r * .26))), fill=(96, 98, 108))
    return f
def sol19(t0, t1, x=960, y=500, r=120, y0=260):
    """the sun goes down into the ocean and is put out: red disc, broken road of light, a breath of steam"""
    def f(pen, t, D):
        u = prog(t, lo(t0), lo(t1)); cy = lerp(y0, y + r * 1.06, u); up = min(1.0, max(0.0, (y - (cy - r)) / (2 * r)))
        for k, a in ((3.4, 26), (2.4, 40), (1.6, 66)):
            n = 40; P = [(x + r * k * math.cos(q), min(y, cy + r * k * math.sin(q))) for q in np_lin(0, 6.283, n)]; pen.poly(P, fill=(255, 170, 80, int(a * (.35 + .65 * up))), outline=None, w=0)
        if up > .01: pen.poly([(x + r * math.cos(q), min(y, cy + r * math.sin(q))) for q in np_lin(0, 6.283, 60)], fill=(250, 128, 58), outline=(150, 50, 36), w=4); pen.poly([(x + r * .8 * math.cos(q), min(y, cy + r * .8 * math.sin(q))) for q in np_lin(0, 6.283, 60)], fill=(255, 170, 84), outline=None, w=0)
        for i in range(22): v = i / 21; yy = y + 8 + 300 * v; w_ = r * (.9 + .9 * v) * (.55 + .45 * math.sin(t * 2.6 + i * 1.9)) * (.25 + .75 * up); pen.line([(x - w_ + 24 * math.sin(i * 2.1), yy), (x + w_ + 24 * math.sin(i * 2.1), yy)], (255, 186, 100, int(200 * (1 - .6 * v) * (.3 + .7 * up))), 4 + 5 * v)
        if u > .45:
            for i in range(9): v = (t * .32 + i / 9) % 1; humo16.puff(pen, x + (i - 4) * r * .34 + 20 * math.sin(i + t), y - 150 * v, 26 + 60 * v, 120 * (1 - v) * min(1, (u - .45) * 4), col=(250, 226, 206), i=i, dark=.9)
    return f
def pantalla(x, y, w_, h_, at, lines, col=(52, 84, 110)):
    """the page of a newspaper or of a web, today"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .4))
        if u < .05: return
        a, b = w_ * u / 2, h_ * u / 2; pen.poly([(x - a + 10, y - b + 12), (x + a + 10, y - b + 12), (x + a + 10, y + b + 12), (x - a + 10, y + b + 12)], fill=(40, 30, 26, 90), outline=None, w=0); pen.poly([(x - a, y - b), (x + a, y - b), (x + a, y + b), (x - a, y + b)], fill=(250, 246, 236), outline=OUT, w=5); pen.poly([(x - a, y - b), (x + a, y - b), (x + a, y - b + 58 * u), (x - a, y - b + 58 * u)], fill=col, outline=OUT, w=4)
        if u > .8:
            pen.text((x, y - b + 29), lines[0], F("BOOKOSB.TTF", 34), fill=(250, 244, 226)); [pen.text((x, y - b + 104 + i * 50), s, F("BOOKOSB.TTF" if i == 0 else "BOOKOSI.TTF", 40), fill=PAPER) for i, s in enumerate(lines[1:])]; q = y - b + 104 + 50 * (len(lines) - 1); [pen.line([(x - a + 30, q + i * 22), (x + a - 30 - (i % 3) * 40, q + i * 22)], (186, 176, 160), 5) for i in range(int(max(0, (y + b - q - 14) // 22)))]
    return f
def aguaborra(pen, t, D): pass
def confeti(n=80, seed=3):
    r = random.Random(seed); L = [(r.uniform(0, W), r.uniform(0, H), r.uniform(.6, 1.3), r.uniform(0, 6), r.choice(((206, 50, 44), (238, 198, 80), (70, 130, 160), (244, 238, 224)))) for _ in range(n)]
    return lambda pen, t, D: [pen.poly([(X_ + 8 * math.cos(t * 5 * q + p), Y_), (X_ + 5, Y_ + 9), (X_ - 8 * math.cos(t * 5 * q + p), Y_ + 5)], fill=c, outline=None, w=0) for x, y, q, p, c in L for X_, Y_ in [((x + 30 * math.sin(t + p)) % W, (y + 110 * t * q) % (H + 20) - 10)]]
def petalos(n=60, seed=4):
    r = random.Random(seed); L = [(r.uniform(0, W), r.uniform(0, H), r.uniform(.6, 1.3), r.uniform(0, 6)) for _ in range(n)]
    return lambda pen, t, D: [pen.ellipse((x + 50 * math.sin(t * .8 + p)) % W, (y + 90 * t * q) % (H + 20) - 10, 9 * q * abs(math.cos(t * 2 + p)) + 2, 6 * q, fill=(206, 60, 70) if i % 3 else (244, 214, 200), outline=(110, 30, 40), w=1.2) for i, (x, y, q, p) in enumerate(L)]
def carro19(x, g, h, who="bruto_t", psi=80, act="proud"):
    """the triumphal car: four white horses seen a little from the side are too much for one frame; the car stands towards us and he stands in it"""
    def car(rig, t):
        import gym18 as g8; from rig3 import V as V3; rr = rig.rod
        for s in (-1, 1):
            for q in range(8): a = q * .785 + t * 1.5; rr(V3(s * .62, .30, .1), V3(s * .62 + .05 * math.cos(a), .30 + .28 * math.sin(a), .1 + .28 * math.cos(a)), .012, (196, 150, 70))
            rig.begin(.2); rig.op_ell(V3(s * .62, .30, .1), rig.h * .09, rig.h * .30, None, OUT, rig.lw * 6); rig.op_ell(V3(s * .62, .30, .1), rig.h * .09, rig.h * .30, None, (206, 160, 76), rig.lw * 3)
        P = [V3(.50 * math.sin(a), .24, .42 * math.cos(a)) for a in np_lin(-1.6, 1.6, 14)]; Q = [V3(.54 * math.sin(a), .78 + .10 * math.cos(a), .44 * math.cos(a)) for a in np_lin(-1.6, 1.6, 14)]; rig.begin(5); rig.op_poly(P + Q[::-1], (150, 36, 60), OUT, rig.lw * 1.6); rig.op_line(Q, (226, 180, 84), rig.lw * 5); rig.op_line(P, (226, 180, 84), rig.lw * 5); [rig.op_ell(V3(.52 * math.sin(a), .52, .45 * math.cos(a)), rig.h * .045, rig.h * .060, (226, 180, 84), OUT, rig.lw) for a in (-1.15, 1.15)]; z_ = .45
        for s in (-1, 1): L_ = [V3(s * (.05 + .13 * math.sin(q)), .52 - .17 * math.cos(q), z_) for q in np_lin(.15, 2.9, 10)]; rig.op_line(L_, OUT, rig.lw * 7); rig.op_line(L_, (236, 194, 96), rig.lw * 4.4); [rig.op_ell(p, rig.h * .020, rig.h * .013, (246, 212, 120), OUT, rig.lw * .7) for p in L_[1:]]
        rig.op_poly([V3(0, .66, z_), V3(.045, .52, z_), V3(0, .38, z_), V3(-.045, .52, z_)], (236, 194, 96), OUT, rig.lw * 1.2)
    c = Prop3(x, g, h, car); f = fc(who, x, g - h * .30, h, psi, act, nocast=True); f.zs = g - 1; f.shadow = False; return [f, c]
