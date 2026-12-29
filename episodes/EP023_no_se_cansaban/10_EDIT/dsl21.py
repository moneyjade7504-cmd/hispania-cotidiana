# =================================================================== v21 DSL additions (spliced after dsl20 by build21.py)
import cast21, world21, gym21
import pilum21 as P21
from cast21 import K12
from gym21 import escudo_tierra, blanco21, lanzas_haz, tumba21
world12.IND.update(world21.IND); world12.IND.update({"estudio21": None})
def hostx(end, act="talk", size=.80, psi=84, bg="estudio21", **k): return CU(end, 2026, "host", bg, psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))
OPEN.update({"ladera21": ("hierba",), "valle21": ("hierba",), "lacio21": ("hierba",), "sagunto21": (), "brecha21": (), "matorral21": ("hierba",), "cerco21": (), "fuera21": (), "vercelas21": ("hierba",), "tumbas21": (), "excava21": ("hierba",), "patio21": ("hierba",)})
BB.update({"gal21": (-7.341, 43, 16.341, 52), "ib21": (-12.965, 35.6, 6.965, 44.2), "occ21": (-16.143, 34.6, 24.143, 51.2)})
BG_ = lambda c: ("César, «La guerra de las Galias»", c); LIV = lambda c: ("Tito Livio, «Historia de Roma»", c); PLU = ("Plutarco, «Vida de Mario»", "25")
AZ = (40, 90, 130)
def val(v, t):
    """number, or (time, seconds, from, to)"""
    return v if not isinstance(v, tuple) else lerp(v[2], v[3], ease_io(prog(t, lo(v[0]), lo(v[0]) + v[1])))
def PLM(x, y, e, at=-9, ang=0.0, desde=(-1500, 0), fuego=False, **k):
    """a pilum of paper comes in; every other argument of pilum2 may be a number or (time, seconds, from, to)"""
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .5))
        if u < .02: return
        P21.pilum2(pen, x + desde[0] * (1 - u), y + desde[1] * (1 - u), e, val(ang, t), fuego=t if fuego is True or (fuego is not False and t > lo(fuego)) else None, **{a: (val(b, t) if a not in ("rem", "barbas", "sombra") else b) for a, b in k.items()})
    return f
def SLF(x, y, e, at=-9, ang=0.0, u=0.0, desde=(-1500, 0), **k):
    def f(pen, t, D):
        q = ease_out(prog(t, lo(at), lo(at) + .5)); (P21.sol2(pen, x + desde[0] * (1 - q), y + desde[1] * (1 - q), e, val(ang, t), val(u, t), **{a: val(b, t) for a, b in k.items()}) if q > .02 else None)
    return f
def fle(x0, y0, x1, y1, at, col=RED_, w_=14, s=34):
    """an arrow grows"""
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at) + .4))
        if u < .05: return
        x, y = lerp(x0, x1, u), lerp(y0, y1, u); a = math.atan2(y1 - y0, x1 - x0); pen.line([(x0, y0), (x, y)], (250, 240, 214), w_ + 9); pen.line([(x0, y0), (x, y)], col, w_); pen.poly([(x + s * math.cos(a), y + s * math.sin(a)), (x + s * .8 * math.cos(a + 2.3), y + s * .8 * math.sin(a + 2.3)), (x + s * .8 * math.cos(a - 2.3), y + s * .8 * math.sin(a - 2.3))], fill=col, outline=(250, 240, 214), w=4)
    return f
def corte21(keys, x=1010, y=520, e=10.5, hueco=None, aprieta=None, barbas=False, y0=170, y1=930, tira=None):
    """the shield in section: the point drives through; keys = [(time, cm of the point beyond the outer face)]; aprieta = time when the wood closes; tira = time from which it jerks back"""
    def f(pen, t, D):
        K = [(lo(a), b) for a, b in keys]; p = K[0][1]
        for (a, b), (c, d) in zip(K, K[1:]): p = lerp(b, d, ease_io(prog(t, a, c))) if t >= a else p
        if tira is not None and t > lo(tira): p -= 1.1 * max(0, math.sin((t - lo(tira)) * 7))
        cut = p > -1.5 or (hueco is not None and t > lo(hueco)); q = 0 if aprieta is None else 11 * ease_io(prog(t, lo(aprieta), lo(aprieta) + .5)); g = 26
        P21.tabla2(pen, x, y0, y1, g, y if cut else None, 19, aprieta=q); P21.pilum2(pen, x - g + p * e - 71 * e, y, e, barbas=barbas, sombra=False)
        [pen.poly([(x - g - 9 if s < 0 else x + g, y + z * (19 - q)), (x + s * (g + 9), y + z * (19 - q)), (x + s * (g + 9), y + z * 60), (x + s * g, y + z * 60)], fill=(150, 44, 38) if s < 0 else (196, 154, 100), outline=OUT, w=3) for s, z in ((-1, -1), (-1, 1))] if cut and p < 8 else None
        if K[0][1] < 0 and -1 < p < 9: [pen.line([(x + g + 6, y + (j - 3) * 9), (x + g + 6 + (24 + 13 * (j % 3)) * min(1, max(0, p) / 4), y + (j - 3) * 21)], (150, 108, 66), 6) for j in range(7)]
    return f
def cuenta21(n, at):
    """the seconds are counted: a big figure and five marks"""
    def f(pen, t, D):
        u = back_out(prog(t, lo(at), lo(at) + .22))
        if u < .05: return
        X0 = 270; pen.ellipse(X0, 230, 150 * u, 150 * u, fill=(250, 240, 214), outline=OUT, w=8); pen.ellipse(X0, 230, 132 * u, 132 * u, fill=None, outline=RED_, w=7); pen.text((X0, 228), str(n), F("BOOKOSB.TTF", max(8, int(190 * u))), fill=RED_); [pen.ellipse(X0 + (i - 2) * 54, 430, 17, 17, fill=RED_ if i < n else (250, 240, 214), outline=OUT, w=5) for i in range(5)]
    return f
def enlace21(a, b, bend=.25):
    """one javelin through two shields: drawn between the carried shields of two men"""
    def f(pen, t, D):
        if not (hasattr(a, "last") and hasattr(b, "last")): return
        S = [q.last["rig"].P(q.last["wL"])[:2] for q in (a, b)]; (x0, y0), (x1, y1) = S; h = a.last["h"]; e = h / 170 * .98; an = math.degrees(math.atan2(y0 - y1, x0 - x1)); d = math.hypot(x1 - x0, y1 - y0) / e; P21.pilum2(pen, x1 + math.cos(math.radians(an)) * (h * .16), y1 + math.sin(math.radians(an)) * (h * .16) - h * .10, e, an + 180 if False else an, sombra=False, punta=1.6, L=max(66, d + 10), bend=bend * .4)
    return f
def vuelo21(shots, e=1.0):
    """javelins with their iron fly and stick: [(t0, x0, y0, x1, y1, seconds, kind)], kinds pilum, falarica, jab, sol"""
    def f(pen, t, D):
        for k, (t0, x0, y0, x1, y1, fl, kd) in enumerate(shots):
            u = (t - lo(t0)) / fl
            if u < 0: continue
            raso = kd.endswith("_r"); kd = kd.replace("_r", ""); arc = 26 if raso else abs(x1 - x0) * .10 + 170 * fl; pos = lambda q: (lerp(x0, x1, q), lerp(y0, y1, q) - math.sin(math.pi * q) * arc); q = min(1, u); x, y = pos(q); a, b = pos(max(0, q - .03)), pos(min(1, q + .001)); an = math.atan2(b[1] - a[1], b[0] - a[0]) + (.10 * math.exp(-(u - 1) * 6) * math.sin((u - 1) * 40) if u > 1 else 0); s = lerp(.42, 1.0, max(0, min(1, (lerp(y0, y1, q) - 380) / 640))) * e; ln = 205 * s; c, n = math.cos(an), math.sin(an); L = lambda p, v=0: (x - c * p - n * v, y - n * p + c * v)
            if kd in ("pilum", "falarica"):
                m = 70 * s if kd == "pilum" else 96 * s; pen.line([L(ln), L(m)], OUT, 11 * s); pen.line([L(ln), L(m)], (176, 128, 80), 6.5 * s); pen.line([L(m + 20 * s), L(m)], OUT, 16 * s); pen.line([L(m + 20 * s), L(m)], (146, 102, 62), 11 * s); pen.line([L(m), L(0)], OUT, 6.4 * s); pen.line([L(m), L(0)], (140, 144, 156), 3.6 * s); pen.poly([L(-7 * s), L(5 * s, 5 * s), L(5 * s, -5 * s)], fill=(196, 202, 212), outline=OUT, w=2)
                if kd == "falarica": X_, Y_ = L(80 * s); [pen.ellipse(*(lambda P: (P[0] - c * 80 * s, P[1] - n * 80 * s))(pos(max(0, q - j * .02))), (26 - j * 3) * s, (22 - j * 3) * s, fill=(255, 160 - j * 14, 60, 130 - j * 18), outline=None, w=0) for j in range(1, 7)] if u < 1 else None; P21.llama2(pen, X_, Y_, 38 * s, t + k)
            else: col = (128, 132, 146) if kd == "sol" else (186, 142, 92); pen.line([L(ln * (.95 if kd == "sol" else .8)), L(0)], OUT, 9 * s); pen.line([L(ln * (.95 if kd == "sol" else .8)), L(0)], col, 5 * s); pen.poly([L(-12 * s), L(8 * s, 7 * s), L(8 * s, -7 * s)], fill=(196, 202, 212), outline=OUT, w=2)
    return f
def lluvia21(n, t0, t1, box, kind="pilum", seed=3, x0=(-500, 300), y0=(60, 260), fl=.9, e=1.0):
    r = random.Random(seed); T0 = float(t0); T1 = float(t1); mk = (lambda v: Ab(v)) if isinstance(t0, Ab) else (lambda v: v); return vuelo21(sorted([(mk(lerp(T0, T1, (i + r.random()) / n)), r.uniform(*x0), r.uniform(*y0), r.uniform(box[0], box[1]), r.uniform(box[2], box[3]), fl * r.uniform(.85, 1.15), kind) for i in range(n)], key=lambda q: q[4]), e)
def clav21(x, y, e, at, cambia=None, salta=None, a2=78):
    """the joint of Marius: two rivets, one is changed for a wooden peg (`cambia`); the peg snaps (`salta`) and the shaft hangs"""
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .5))
        if u < .02: return
        m = cambia is not None and t > lo(cambia); s = 0 if salta is None else back_out(prog(t, lo(salta), lo(salta) + .5)); r = ("m", "h") if m else ("h", "h"); r = ("-", "h") if s > .05 else r; P21.pilum2(pen, x - 1500 * (1 - u), y, e, 0, colgado=-a2 * s, rem=r, haft=.62)
        if m and s <= .05: q = back_out(prog(t, lo(cambia), lo(cambia) + .3)); pen.ellipse(x - 5 * e, y, e * 2.6 * q, e * 2.6 * q, fill=None, outline=RED_, w=8)
        if 0 < s: v = (t - lo(salta)); [pen.poly([(x - 5 * e + d * 300 * v, y - 170 * v + 420 * v * v), (x - 5 * e + d * 300 * v + 26, y - 170 * v + 420 * v * v + 8), (x - 5 * e + d * 300 * v + 20, y - 170 * v + 420 * v * v + 22)], fill=(222, 176, 112), outline=OUT, w=3) for d in (-1, .6)] if v < 1.6 else None
    return f
def opciones21(rows):
    """three doors, all bad: [(x, title, bad, at, at_bad)]"""
    def f(pen, t, D):
        for x, a, b, at, ab in rows:
            u = back_out(prog(t, lo(at), lo(at) + .35)); v = back_out(prog(t, lo(ab), lo(ab) + .3))
            if u < .05: continue
            w_, h_ = 236 * u, 330 * u; pen.poly([(x - w_, 520 - h_), (x + w_, 520 - h_), (x + w_, 520 + h_), (x - w_, 520 + h_)], fill=(244, 230, 196), outline=OUT, w=6); pen.text((x, 520 - h_ + 62), a, F("BOOKOSB.TTF", max(8, int(54 * u))), fill=PAPER)
            if v > .05: [pen.text((x, 760 + i * 46), s, F("BOOKOSB.TTF", max(8, int(37 * v))), fill=RED_) for i, s in enumerate(b)]
    return f
def alberca21(x0, x1, y, at, half=None):
    """an Olympic pool: 50 m; half of it fills with colour"""
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + .4)); h = 90
        if u < .05: return
        X = lerp(x0, x1, u); pen.poly([(x0, y - h), (X, y - h), (X, y + h), (x0, y + h)], fill=(120, 184, 208), outline=OUT, w=7); [pen.line([(x0 + 20, y - h + h * 2 * i / 5), (X - 20, y - h + h * 2 * i / 5)], (226, 240, 244), 5) for i in range(1, 5)]; [pen.line([(q, y - 60 + 30 * math.sin(q)), (q + 40, y - 60 + 30 * math.sin(q))], (200, 228, 238), 4) for q in range(int(x0) + 40, int(X) - 60, 120)]
        if half is not None: v = ease_io(prog(t, lo(half), lo(half) + .5)); (pen.poly([(x0, y - h), (lerp(x0, (x0 + x1) / 2, v), y - h), (lerp(x0, (x0 + x1) / 2, v), y + h), (x0, y + h)], fill=(190, 60, 50, 120), outline=RED_, w=7) if v > .03 else None)
    return f
def nieve21(n=70): return snowfx(n)
def pt(m, a, b): return mp(m, a, b)
_pj20 = pj; F21 = {"valle21": .86, "ladera21": .86, "fuera21": .91, "cerco21": .94, "lacio21": .92}
def pj(who, x, g, bg, psi=90, act="idle", k=1.05, **kw): return _pj20(who, x, g, bg, psi, act, k * F21.get(bg, 1.0), **kw)
def salen21(xs, at, y=400, step=.05): return vuelo21([(Ab(float(at) + i * step + .02), x, y, x + (x - 960) * 1.0 + 60, 1420, .62, "pilum_r") for i, x in enumerate(xs)], 1.5)
