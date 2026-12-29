# =================================================================== v17 DSL additions (spliced after dsl16 by build17.py)
import cast17, world17, gym17
from cast17 import K12
from gym17 import Testudo, camel17, ballista17, carro17, mula17
world12.IND.update(world17.IND); world12.IND["estudio17"] = None
def hostx(end, act="talk", size=.80, psi=84, **k): return CU(end, 2026, "host", "estudio17", psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))
OPEN.update({"sierra36": ("hierba", "lanzas"), "paso36": ("hierba",), "carras": ("hierba", "lanzas"), "colina17": (), "estepa17": ("hierba",), "sentino": ("hierba", "rama"), "cremona": ("hierba", "lanzas"), "barna801": ("hierba", "lanzas"), "aquilonia": ("hierba",), "heraclea": ("hierba", "rama"), "dura17": (), "kiev14": ()})
COATS = ("bay", "white", "chestnut", "grey", "black"); CLO = ((60, 96, 120), (150, 60, 52), (84, 110, 78), (176, 130, 62)); TWI = {215: 90, 325: -120, 300: -90, 240: 90, 205: 100, 335: -110}
def _hz(bg): return world12.CAM12[bg.split("@")[0]][0]
def tes(bg, x, g, k=1.0, **kw): return Testudo(x, g, H12(bg, g, k), **kw)
def jin(i, bg, x, g, x1=None, g1=None, psi=None, arco=True, k=.92, **kw):
    """a Parthian horse archer who rides from (x, g) to (x1, g1), shooting; faces turned to us"""
    rt_ = None if x1 is None else [(x, g), (x1, g1)]; q = dict(wp=None, look="cam", coat=COATS[i % 5], cloth=CLO[i % 4], hz=_hz(bg), route=rt_, seed=i * .23 % 1); gait = kw.pop("gait", "gallop" if rt_ else "stand"); away = rt_ and g1 < g
    if arco: q.update(ract="arco", per=1.7, off=i * .43)
    if away and arco: q["twist"] = 90 if x1 < x else -110
    q.update(kw); return Rider3(kw.pop("who", None) or K12("par", i), x, g, H12(bg, g, k), psi if psi is not None else 60, gait, **{a: b for a, b in q.items() if a != "who"})
def cata(i, bg, x, g, x1=None, g1=None, psi=70, k=.95, **kw): return Rider3(K12("cata", i), x, g, H12(bg, g, k), psi, kw.pop("gait", "gallop" if x1 is not None else "stand"), **dict(dict(wp="kontos", bard=((186, 148, 86), (150, 154, 166))[i % 2], coat=COATS[(i * 3) % 5], look="cam", hz=_hz(bg), route=None if x1 is None else [(x, g), (x1, g1)], seed=i * .31 % 1), **kw))
def horda(bg, n, x0, x1, g, dx=0, dg=120, start=0, **kw): return [jin(start + i, bg, lerp(x0, x1, i / max(1, n - 1)), g + (i * 37 % 5) * 5, lerp(x0, x1, i / max(1, n - 1)) * (1 + .0) + dx + (lerp(x0, x1, i / max(1, n - 1)) - 960) * .7, g + dg + (i * 53 % 7) * 9, **kw) for i in range(n)]
def fila(kind, bg, g, n, dx, x=960, psi=88, k=1.0, start=0, **kw): return [fc(K12(kind, start + i), x + (i - (n - 1) / 2) * dx, g, H12(bg, g, k), psi + (i - (n - 1) / 2) * -1.5, "tortuga", seed=.1 * i, **{a: _deal(b, i) for a, b in kw.items()}) for i in range(n)]
def muro(bg, g, kind="l36", n=7, k=1.0, low=0, up=1, rows=3, cols=None, psi=88, start=0, dx=None, back=34, **kw):
    """front rank with the shield before the body, ranks behind with the shield overhead: (under, acts)"""
    h = H12(bg, g, k); dx = dx or h * .37; w_ = dx * n; cols = cols or int(n * 1.05); return [mass(kind, cols, rows, bg, 960 - w_ * .5, 960 + w_ * .5, g - back * rows, g - back * .8, psi, "tortuga", start=start + 2, k=world12.CAM12[bg.split("@")[0]][1] * k * 1.06, jit=.05, low=low * .8, up=up)], fila(kind, bg, g, n, dx, psi=psi, k=k, start=start, low=low, up=0, **kw)


# ------------------------------------------------------------------ arrows
def _arrow(pen, x, y, dx, dy, ln, w_=3.4):
    pen.line([(x - dx * ln, y - dy * ln), (x, y)], OUT, w_ * 2); pen.line([(x - dx * ln, y - dy * ln), (x, y)], (200, 162, 104), w_)
    for c_ in (1, -1): pen.poly([(x - dx * ln, y - dy * ln), (x - dx * ln * .78, y - dy * ln * .78), (x - dx * ln * .84 + c_ * dy * ln * .10, y - dy * ln * .84 - c_ * dx * ln * .10), (x - dx * ln * 1.04 + c_ * dy * ln * .10, y - dy * ln * 1.04 - c_ * dx * ln * .10)], fill=(238, 230, 212), outline=OUT, w=1.4)
def lluvia(te, n, t0, t1, bounce=.35, seed=5, side=-1, fl=.42):
    """arrows falling on a testudo: some glance off and tumble away, the rest strike home (the stuck ones are drawn by the testudo itself)"""
    r = random.Random(seed); L = [((i + r.random()) / n, r.uniform(-.2, (te.rows - 1) * te.DF), r.uniform(-.5, .5) * te.cols * te.DL, r.random() < bounce, r.uniform(.8, 1.2), r.choice((-1, 1))) for i in range(n)]
    def f(pen, t, D):
        a, b = lo(t0), lo(t1)
        for u0, ff, l, bn, q, sg in L:
            tt = t - lerp(a, b, u0)
            if tt < -fl or tt > (.8 if bn else .05): continue
            x, y, m = te.at(ff, l, 0, t); ln = m * .34
            if tt <= 0: u = -tt / fl; X0, Y0 = x + side * 620 * q * u, y - 640 * u * q; d = math.hypot(side * 620, -640); _arrow(pen, X0, Y0, -side * 620 / d, 640 / d, ln)
            elif bn: a_ = tt * 11 * sg + .7; _arrow(pen, x + sg * 320 * tt * q, y - 340 * tt + 620 * tt * tt, math.cos(a_), math.sin(a_), ln * .9); (star(pen, x, y, m * .10, None, 4) if tt < .12 else None)
    return f
def nube(t0, t1, n=170, seed=3, y=(20, 330), dir=1, size=46, x=(-500, 1500), dy=120):
    """a cloud of arrows crossing the sky"""
    r = random.Random(seed); L = [(r.random(), r.uniform(*y), r.uniform(*x), r.uniform(.8, 1.25)) for _ in range(n)]
    def f(pen, t, D):
        a, b = lo(t0), lo(t1)
        for u0, yy, xx, q in L:
            u = (t - lerp(a, b, u0)) / 1.5
            if not 0 < u < 1: continue
            x_ = xx + 1900 * u * q; x_ = x_ if dir > 0 else W - x_; sl = (u - .5) * .9; d = math.hypot(1, sl); y_ = yy + dy * (2 * u - 1) ** 2; s = size * q; dx_ = dir / d; pen.line([(x_ - dx_ * s, y_ - sl / d * s), (x_, y_)], (44, 32, 30), 5 * q); pen.line([(x_ - dx_ * s, y_ - sl / d * s), (x_ - dx_ * s * .7, y_ - sl / d * s * .7)], (232, 224, 206), 6 * q)
    return f
def oscurece(t0, dur=1.0, a=110): return lambda pen, t, D: dim14(pen, int(a * ease_io(prog(t, lo(t0), lo(t0) + dur))))
def polvo(specs, col=(214, 190, 146), a=150): return smoke(specs, a, col)
def bandada(t0, t1, box, n=18, seed=4, x0=(-200, 700), y0=(60, 240), fl=.9): return rain14(n, t0, t1, box, ("flecha",), seed, x0=x0, y0=y0, fl=fl)
def clavadas(pts):
    """arrows standing in the ground"""
    def f(pen, t, D):
        for i, (x, y, s) in enumerate(pts): a = 1.2 + .5 * math.sin(i * 2.3); _arrow(pen, x, y, -math.cos(a) * (1 if i % 2 else -1), math.sin(a), s)
    return f
def suelo(n, x=(60, 1860), g=(700, 1040), seed=2, s=(40, 90)): r = random.Random(seed); return clavadas(sorted([(r.uniform(*x), r.uniform(*g), r.uniform(*s)) for _ in range(n)], key=lambda q: q[1]))


# ------------------------------------------------------------------ shields as things
def Esc(name, x, y, H_, at=None, psi=90, tilt=0.0, turn=0.0, up=0.0):
    """one big shield, H_ = its height in pixels; it grows in at `at`"""
    k = R3_.SHIELDS[name]["h"]; h = H_ / k
    def fn(rig, t):
        n = ground17(psi + turn * math.sin(t * .8)); R3_.scutum(rig, V3(0, 1.0, 0), V3(n[0], .06, n[1]), V3(math.sin(tilt), math.cos(tilt), 0), name)
    p = Prop3(x, y + h * 1.0, h, fn, pitch=2, persp=.05); d0 = p.draw
    def d(pen, t, D, key=None):
        if at is None or t >= lo(at): d0(pen, t, D, key)
    p.draw = d; p.shadow = False; return p
import roma3 as R3_
from rig3 import V as V3
def ground17(psi): a = math.radians(psi); return math.cos(a), math.sin(a)
def capas(ats, cloth=None, hide=None, x=960, y=930, wx=620, dz=150, press=None):
    """the plywood of Dura: strips side by side, three layers crossed, then cloth and leather; drawn as sheets floating one over the other"""
    P = lambda a, b, z: (x + (a - b) * wx * .5, y - 210 - z + (a + b - 1) * 175)
    def sheet(pen, z, col, u, dirn=None, n=9, a_=255):
        up = (1 - u) * 260; T_ = 14; q = [P(0, 0, z + up), P(1, 0, z + up), P(1, 1, z + up), P(0, 1, z + up)]; al = int(a_ * min(1, u * 2)); pen.poly([q[3], q[2], (q[2][0], q[2][1] + T_), (q[3][0], q[3][1] + T_)], fill=sh17(col, .72) + (al,), outline=OUT + (al,), w=3); pen.poly([q[2], q[1], (q[1][0], q[1][1] + T_), (q[2][0], q[2][1] + T_)], fill=sh17(col, .60) + (al,), outline=OUT + (al,), w=3)
        if dirn is None: pen.poly(q, fill=col + (al,), outline=OUT + (al,), w=4)
        else:
            for i in range(n): c = sh17(col, 1 + .10 * math.sin(i * 2.4)); a, b = i / n, (i + 1) / n; pen.poly([P(a, 0, z + up), P(b, 0, z + up), P(b, 1, z + up), P(a, 1, z + up)] if dirn else [P(0, a, z + up), P(1, a, z + up), P(1, b, z + up), P(0, b, z + up)], fill=c + (al,), outline=OUT + (al,), w=3)
    def f(pen, t, D):
        k = 1 - (.86 * ease_io(prog(t, lo(press), lo(press) + .9)) if press is not None else 0)
        for i, at in enumerate(ats):
            u = ease_out(prog(t, lo(at), lo(at) + .5))
            if u > 0: sheet(pen, i * dz * k, ((224, 188, 132), (206, 164, 108), (232, 200, 146))[i], u, i % 2 == 0)
        for j, (at, c) in enumerate(((cloth, (240, 234, 216)), (hide, (176, 60, 50)))):
            u = ease_out(prog(t, lo(at), lo(at) + .5)) if at is not None else 0
            if u > 0: sheet(pen, (len(ats) + j) * dz * k, c, u)
    return f
def sh17(c, k): return tuple(max(0, min(255, int(v * k))) for v in c[:3])
def corte(at, hits, x=960, y=760, R=560):
    """section of the curved shield; hits = [(time, angle in degrees from the top, glance?)]"""
    P = lambda a, r: (x + math.sin(math.radians(a)) * r, y + 230 - math.cos(math.radians(a)) * r)
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .4))
        if u <= 0: return
        am = 56 * u
        for r0, r1, c in ((R - 46, R - 26, (206, 164, 108)), (R - 26, R - 8, (226, 190, 132)), (R - 8, R + 12, (206, 164, 108)), (R + 12, R + 20, (240, 234, 216)), (R + 20, R + 34, (176, 44, 38))): pen.poly([P(a, r1) for a in np_lin(-am, am, 30)] + [P(a, r0) for a in np_lin(am, -am, 30)], fill=c, outline=OUT, w=3)
        for i, (ht, a, gl) in enumerate(hits):
            tt = t - lo(ht)
            if tt < -.35: continue
            px, py = P(a, R + 34); sg = 1 if a > 0 else -1; d = (-.0, 1.0) if not gl else (sg * .72, .69); L_ = 260
            if tt < 0: k = -tt / .35; _arrow(pen, px - d[0] * 900 * k, py - d[1] * 900 * k, d[0], d[1], L_, 9)
            elif gl: q = tt * 3.0 * sg; e = (sg * math.cos(.1), -.35); _arrow(pen, px + sg * 900 * tt + e[0] * 80, py - 260 * tt + 300 * tt * tt, math.cos(q * .6) * sg, -.25 + math.sin(tt * 3), L_, 9); (star(pen, px, py, 60, None, 5) if tt < .14 else None)
            else: w_ = 5 * math.sin(tt * 40) * math.exp(-tt * 7); _arrow(pen, px + 0, py + 48, w_ / 60, 1, L_, 9); (star(pen, px, py, 40, None, 4) if tt < .12 else None)
    return f
def tejas(at, x=960, y=560, cols=9, rows=5, s=120, hole=None):
    """roof tiles that slide into place"""
    def f(pen, t, D):
        for j in range(rows - 1, -1, -1):
            for i in range(cols):
                u = ease_out(prog(t, lo(at) + (rows - 1 - j) * .10 + i * .02, lo(at) + (rows - 1 - j) * .10 + i * .02 + .3))
                if u <= 0: continue
                a = x + (i - (cols - 1) / 2 + (.5 if j % 2 else 0)) * s; b = y + (rows / 2 - j) * s * .66 - (1 - u) * 200; c = sh17((196, 98, 66), 1 + .10 * math.sin(i * 1.7 + j * 2.9)); pen.poly([(a - s * .5, b - s * .55), (a + s * .5, b - s * .55), (a + s * .5, b + s * .18)] + [(a + s * .5 * math.cos(q), b + s * .18 + s * .34 * math.sin(q)) for q in np_lin(0, 3.1416, 10)] + [(a - s * .5, b + s * .18)], fill=c, outline=OUT, w=4); pen.line([(a - s * .3, b - s * .4), (a - s * .3, b + s * .2)], sh17(c, 1.2), 5)
    return f


# ------------------------------------------------------------------ the formation from above
def plano17(shell, core, roof=None, cx=960, cy=560, cols=16, rows=9, g=74, mul=None, lig=None, cab=None, names=True):
    """Dio's rectangle: shell = the curved shields all round, core = what is inside, roof = the shields that close it"""
    def f(pen, t, D):
        w2, h2 = cols * g / 2, rows * g / 2; n = 0; per_ = []
        for i in range(cols): per_ += [(cx - w2 + (i + .5) * g, cy - h2, 0), (cx - w2 + (i + .5) * g, cy + h2, 0)]
        for j in range(rows): per_ += [(cx - w2 - g * .1, cy - h2 + (j + .5) * g, 1), (cx + w2 + g * .1, cy - h2 + (j + .5) * g, 1)]
        for at, s, box_, kind in ((mul or core, "animales de carga", (cx - w2 * .62, cx + w2 * .62, cy + g * 1.5), "m"), (lig or core, "tropas ligeras", (cx - w2 * .72, cx + w2 * .72, cy), "l"), (cab or core, "caballería", (cx - w2 * .62, cx + w2 * .62, cy - g * 1.5), "c")):
            for i in range(9 if kind == "l" else 6):
                k = 9 if kind == "l" else 6; u = back_out(prog(t, lo(at) + i * .04, lo(at) + i * .04 + .3)); x = lerp(box_[0], box_[1], i / (k - 1)); y = box_[2]
                if u < .05: continue
                if kind == "l": pen.ellipse(x, y, 17 * u, 17 * u, fill=(214, 186, 130), outline=OUT, w=3); pen.ellipse(x, y, 7 * u, 7 * u, fill=(96, 70, 54), outline=None, w=0)
                else: c = (150, 122, 96) if kind == "m" else (120, 76, 50); u *= 1.35; pen.ellipse(x, y, 36 * u, 14 * u, fill=c, outline=OUT, w=3); pen.ellipse(x + 38 * u, y, 14 * u, 8 * u, fill=c, outline=OUT, w=3); (([pen.ellipse(x - 4, y + q * 13 * u, 14 * u, 8 * u, fill=(206, 176, 116), outline=OUT, w=2) for q in (-1, 1)]) if kind == "m" else (pen.ellipse(x - 2, y, 12 * u, 14 * u, fill=(176, 50, 44), outline=OUT, w=2), pen.ellipse(x - 2, y, 6 * u, 6 * u, fill=(196, 200, 208), outline=None, w=0)))
        for i, (x, y, v) in enumerate(per_):
            u = back_out(prog(t, lo(shell) + i * .012, lo(shell) + i * .012 + .3))
            if u < .05: continue
            a, b = (12, g * .52) if v else (g * .52, 12); pen.poly([(x - a * u, y - b * u), (x + a * u, y - b * u), (x + a * u, y + b * u), (x - a * u, y + b * u)], fill=(176, 40, 36), outline=OUT, w=4); pen.ellipse(x, y, 7, 7, fill=(214, 220, 228), outline=OUT, w=2)
        if roof is not None:
            for j in range(rows):
                for i in range(cols):
                    u = back_out(prog(t, lo(roof) + (i + j) * .03, lo(roof) + (i + j) * .03 + .25))
                    if u > .05: x, y = cx - w2 + (i + .5) * g, cy - h2 + (j + .5) * g; q = g * .54 * u; pen.poly([(x - q, y - q), (x + q, y - q), (x + q, y + q), (x - q, y + q)], fill=sh17((176, 48, 42), 1 + .1 * math.sin(i * 3 + j * 5)), outline=OUT, w=3); pen.ellipse(x, y, 8 * u, 8 * u, fill=(214, 220, 228), outline=OUT, w=2)
    return f
def dilema(a1, a2, b1, b2):
    """the trap of Carrhae: closed → crushed by lances; open → shot down. Two boards side by side"""
    def f(pen, t, D):
        for k, (x, s, at, bt_, closed) in enumerate(((530, "CERRADOS", a1, a2, True), (1390, "ABIERTOS", b1, b2, False))):
            u = ease_out(prog(t, lo(at), lo(at) + .5))
            if u <= 0: continue
            pen.poly([(x - 390, 190), (x + 390, 190), (x + 390, 940), (x - 390, 940)], fill=(246, 236, 208), outline=OUT, w=6); pen.text((x, 250), s, F("BOOKOSB.TTF", 64), fill=PAPER); gp = 48 if closed else 96; n = 7 if closed else 5; sh_ = ease_io(prog(t, lo(bt_), lo(bt_) + .8)); r = random.Random(3)
            for j in range(5 if closed else 4):
                for i in range(n):
                    px, py = x + (i - (n - 1) / 2) * gp, 640 + (j - 2) * gp * (1 if closed else .8); hit = r.random()
                    if closed: d = max(0, 1 - abs(i - n // 2) / 3) * sh_; px += (i - n // 2 + .3) * 40 * sh_ * (1 if j < 4 else .5); py += 60 * d; dead = d > .55
                    else: dead = hit < .5 * sh_
                    pen.ellipse(px, py, 19, 19, fill=(150, 130, 116) if dead else (176, 48, 42), outline=OUT, w=3); (pen.line([(px - 9, py - 9), (px + 9, py + 9)], (60, 40, 36), 5) if dead else None)
            if closed:
                for i in (-1, 0, 1): yy = lerp(330, 560, sh_) + abs(i) * 26; xx = x + i * 84; pen.poly([(xx, yy + 78), (xx - 30, yy - 24), (xx + 30, yy - 24)], fill=(150, 154, 166), outline=OUT, w=4); pen.line([(xx, yy + 60), (xx, yy + 128)], (110, 76, 50), 7)
            else:
                for i in range(16): v = (t * 1.3 + i * .377) % 1; xx, yy = x - 340 + (i * 251 % 680), lerp(320, 830, v); (_arrow(pen, xx, yy, 0, 1, 60) if sh_ > .1 else None)
            if sh_ > .9: pen.text((x, 890), "arrollados" if closed else "acribillados", F("BOOKOSBI.TTF", 56), fill=(176, 40, 36))
    return f
def balanza(x, y, at, at2, s="10 kg"):
    """a steelyard with a shield on its hook"""
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at2))); a = -.16 + .16 * u + .02 * math.sin(t * 5) * (1 - u); P = lambda d, e=0: (x + d * math.cos(a) - e * math.sin(a), y + d * math.sin(a) + e * math.cos(a)); pen.line([(x, y - 190), (x, y)], OUT, 12); pen.line([P(-150), P(470)], OUT, 26); pen.line([P(-148), P(468)], (150, 130, 96), 16); [pen.line([P(60 + i * 40, -8), P(60 + i * 40, 10)], OUT, 3) for i in range(10)]; w_ = P(60 + 340 * u); pen.line([w_, (w_[0], w_[1] + 70)], OUT, 6); pen.ellipse(w_[0], w_[1] + 104, 40, 46, fill=(120, 124, 134), outline=OUT, w=5); h_ = P(-140); pen.line([h_, (h_[0], h_[1] + 60)], OUT, 8)
        if t >= lo(at2): pen.text((w_[0] + 10, w_[1] + 210), s, F("BOOKOSB.TTF", 96), fill=(176, 40, 36))
    return f
def cartel17(x, y, a, b, at, w_=640, h_=370):
    """frame of the other video, figures are set in it by the shot"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .4))
        if u < .05: return
        W_, H_ = w_ * u, h_ * u; pen.poly([(x - W_ + 14, y - H_ + 16), (x + W_ + 14, y - H_ + 16), (x + W_ + 14, y + H_ + 16), (x - W_ + 14, y + H_ + 16)], fill=(90, 66, 46, 120), outline=None, w=0); pen.poly([(x - W_, y - H_), (x + W_, y - H_), (x + W_, y + H_), (x - W_, y + H_)], fill=(150, 176, 170), outline=OUT, w=9); pen.poly([(x - W_ + 5, y + H_ * .30), (x + W_ - 5, y + H_ * .30), (x + W_ - 5, y + H_ - 5), (x - W_ + 5, y + H_ - 5)], fill=(196, 172, 116), outline=None, w=0); pen.text((x, y - H_ * .76), a, F("BOOKOSB.TTF", max(8, 78 * u)), fill=(252, 240, 214), stroke=6, stroke_fill=(70, 30, 26)); pen.text((x, y + H_ + 66), b, F("BOOKOSB.TTF", max(8, 52 * u)), fill=PAPER)
    return f
def rayos(n=5, seed=2, a=46):
    """light between the shields, seen from inside"""
    r = random.Random(seed); L = [(r.uniform(200, 1700), r.uniform(20, 60), r.uniform(-.5, .5)) for _ in range(n)]
    return lambda pen, t, D: [pen.poly([(x, -10), (x + w_, -10), (x + w_ * 3 + sl * 900, H), (x - w_ * 2 + sl * 900, H)], fill=(255, 236, 180, int(a * (.8 + .2 * math.sin(t * 1.3 + x)))), outline=None, w=0) for x, w_, sl in L]
def tapa(at=None, y=250, seed=4, name="s36", n=11):
    """the underside of the roof, close to the lens: the top of the picture is closed with shields"""
    def f(pen, t, D):
        r = random.Random(seed)
        for j in range(2):
            for i in range(n): x = (i + (.5 if j else 0)) / (n - 1) * (W + 200) - 100; yy = y - 150 + j * 90 + r.uniform(-14, 14) + 4 * math.sin(t * 2 + i); w_, h_ = 128, 84; pen.ellipse(x, yy - 60, w_, h_ + 40, fill=sh17((112, 80, 54), .86 + .10 * j + .05 * math.sin(i * 2)), outline=OUT, w=5); pen.line([(x - w_ * .8, yy - 34), (x + w_ * .8, yy - 34)], (76, 54, 38), 10)
        pen.poly([(-10, -10), (W + 10, -10), (W + 10, y - 210), (-10, y - 210)], fill=(56, 40, 34), outline=None, w=0)
    return f
def sobre(f, te): f.zs = te.g + 1; return f      # stands on the roof: painted after the shields
def encima(te, who, f, l0, l1, psi, act="idle", k=.98, **kw):
    """a man who stands or walks on the roof: placed from the testudo itself"""
    a = te.at(f, l0); b = te.at(f, l1); mv = dict(look="cam", route=[(a[0], a[1]), (b[0], b[1])], hz=-9000) if l1 != l0 else dict(look="cam"); return sobre(fig(who, a[0], a[1], a[2] * k, psi, act, **dict(mv, **kw)), te)
def rocas(L):
    """boulders let go from the wall: [(time, x0, y0, x1, y1, radius)]"""
    def f(pen, t, D):
        for i, (at, x0, y0, x1, y1, R) in enumerate(L):
            q = t - lo(at); fl = .55
            if q < 0: continue
            u = min(1, q / fl); b = max(0, q - fl); x = lerp(x0, x1, u) + 60 * b * (1 if i % 2 else -1); y = lerp(y0, y1, u * u) + min(26, 60 * b); r = random.Random(i); a0_ = q * 3 if b == 0 else fl * 3; P_ = [(x + math.cos(a0_ + k * .785) * R * (.84 + .3 * r.random()), y + math.sin(a0_ + k * .785) * R * (.74 + .24 * r.random())) for k in range(8)]; pen.poly(P_, fill=(158, 150, 140), outline=OUT, w=5); pen.poly([P_[k] for k in (5, 6, 7)] + [(x, y)], fill=(188, 180, 168), outline=None, w=0); (star(pen, x1, y1, R * 1.9, None, 6) if 0 < b < .13 else None)
    return f
def cae17(t0, x0, y0, x1, y1, h, planks=9):
    """the engine tips over the edge and takes the parapet with it"""
    p = Prop3(x0, y0, h, lambda rig, t: ballista17(rig, t, 60, p.roll)); p.roll = 0; p.shadow = False; r = random.Random(4); PL_ = [(r.uniform(-170, 170), r.uniform(-1.2, 1.2), r.uniform(.8, 1.2), r.uniform(2, 6)) for _ in range(planks)]
    def f(pen, t, D):
        q = t - lo(t0); push = clamp17(q / .7); u = clamp17((q - .7) / .75); p.x = lerp(x0, x1, push * .25 + u * .75); p.g = y0 + (y1 - y0) * u * u; p.roll = -26 * push - 120 * u
        for dx, va, m, om in PL_:
            v = max(0, q - .75); yy = min(y1 + 10, y0 + 40 + 1050 * v * v * m); a = 1.5 + (om * v if yy < y1 else om * .55); x = x0 + dx + va * 190 * min(v, .75); c, s_ = math.cos(a), math.sin(a); (pen.poly([(x + c * 62 + s_ * 11, yy + s_ * 62 - c * 11), (x + c * 62 - s_ * 11, yy + s_ * 62 + c * 11), (x - c * 62 - s_ * 11, yy - s_ * 62 + c * 11), (x - c * 62 + s_ * 11, yy - s_ * 62 - c * 11)], fill=(140, 94, 56), outline=OUT, w=4) if v > 0 else None)
        p.draw(pen, t, D, "day"); (star(pen, x1, y1 - 30, 190, None, 6) if 1.45 < q < 1.62 else None)
    return f
def clamp17(v): return max(0.0, min(1.0, v))
def sube(te, who, l, f0, f1, t0, **kw):
    """runs up over the shields toward the wall"""
    a, b = te.at(f0, l), te.at(f1, l * .9); return sobre(fig(who, a[0], a[1], a[2] * .98, 270, "idle", look=None, route=[(a[0], a[1]), (b[0], b[1])], hz=-9000, run=True, t0=t0, end_act="climb", **kw), te)
DIO = ("Casio Dion, «Historia romana»", "libro 49, 29–31"); DIO40 = ("Casio Dion, «Historia romana»", "libro 40, 21–24"); PLA = ("Plutarco, «Vida de Antonio»", "45 y 50"); PLC = ("Plutarco, «Vida de Craso»", "23–31"); LIV44 = ("Tito Livio, «Historia de Roma»", "libro 44, 9"); LIV10 = ("Tito Livio, «Historia de Roma»", "libro 10, 41"); LIVS = ("Tito Livio, «Historia de Roma»", "libro 10, 29"); TAC = ("Tácito, «Historias»", "libro 3, 27–29"); POL = ("Polibio, «Historias»", "libro 6, 23")
WALL17 = {"heraclea": (4.6, 5.6, 4.6 + .75, 5.0), "cremona": (3.6, 4.5, 3.6 + 1.0, 3.7), "cremona_r": (3.6, 4.5, 3.6 + 1.0, 3.7), "aquilonia": (5.3, 8.2, 6.0, 7.2), "aquilonia_ab": (5.3, 8.2, 6.0, 7.2), "barna801": (8.6, 5.8, 8.6 + .8, 5.2)}
_wall14 = wall
def wall(bg, xs, kind, psi=90, act="idle", start=0, big=1.55, **kw):
    """defenders on the walls of EP017: (height of the walk, its z, top edge of the parapet, z of the edge)"""
    n = bg.split("@")[0]
    if n not in WALL17: return _wall14(bg, xs, kind, psi, act, start, big, **kw)
    y, z, yc, zc = WALL17[n]; out = []
    for i, x in enumerate(xs): sx, sy, h = at3(n, x, y, z); cy = at3(n, x, yc, zc)[1]; kk = {a: _deal(v, i) for a, v in kw.items()}; kk.setdefault("seed", (i * .37) % 1); kk.setdefault("look", "cam"); out.append(Clip(K12(kind, start + i) if kind in cast12.KERA else kind, sx, sy, h * big, psi[i % len(psi)] if isinstance(psi, list) else psi, act, cy, **kk))
    return out
def snd(n, word, what, v=.4, occ=1, dt=0.0): return ("sfx", wt(n, word, occ) + dt, what, v)
def dead(kind, pts, bg, start=0, k=.95): return [Fig(K12(kind, start + i), x, g, H12(bg, g, k), 20 + (i * 67) % 320, "idle", fall_at=-9, fall_back=i % 2 == 0, wp=None) for i, (x, g) in enumerate(pts)]
def T(s, at, y=130, size=56, x=960, col=PAPER): return lab(max(x, 486 + _w16(s, size)) if y < 200 and x == 960 else x, y, s, at, size, col, box=True)
