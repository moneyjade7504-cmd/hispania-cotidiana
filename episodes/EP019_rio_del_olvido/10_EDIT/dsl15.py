# =================================================================== v15 DSL additions (spliced after dsl14 by build15.py)
import cast15, world15, gym15, light15
from cast15 import K12
from act3 import CASTX as CASTX_
from gym15 import pack, post15, horse15, oxen15, goat15
world12.IND.update(world15.IND); world12.IND["estudio15"] = None
def hostx(end, act="talk", size=.80, psi=84, **k): return CU(end, 2026, "host", "estudio15", psi, act, size, zoom=1.12, focus=(.5, .47), **dict(dict(look="cam"), **k))
def fc(who, x, g, h, psi, act="idle", **k): return Fig(who, x, g, h, psi, act, **dict(dict(look="cam"), **k))


# ------------------------------------------------------------------ depth: a blurred thing near the lens, birds in the sky; dealt out by the shot itself
_NS = {}
def nearp(kind, seed, key="day"):
    def mk():
        f = light15._near(kind, seed); dk = {"night": .42, "bluehour": .52, "storm": .62, "sunset": .74, "dawn": .74, "overcast": .84}.get(key, 1.0); f = f.resize((f.width * SS_, f.height * SS_), Image.BILINEAR)
        if dk < 1: b = f.split(); f = Image.merge("RGBA", [c.point(lambda v: int(v * dk)) for c in b[:3]] + [b[3]])
        bb = f.getbbox(); return f.crop((0, bb[1], f.width, bb[3])), bb[1]
    def d(pen, t, D):
        k = (kind, seed, key)
        if k not in _NS: _NS[k] = mk()
        f, y = _NS[k]; u = t / max(D, .1); x = int((f.width - pen.img.width) * (.2 + .6 * (u if seed % 2 else 1 - u))); pen.img.alpha_composite(f.crop((x, 0, x + pen.img.width, f.height)), (0, y))
    return d
OPEN = {"leon": ("hierba", "lanzas"), "campus": ("hierba", "estacas"), "aldea_n": ("hierba", "rama"), "surcos": ("hierba", "rama"), "camino": ("hierba", "rama"), "rio15": ("rama", "hierba"), "zanja": ("hierba",), "llano14": ("hierba", "rama"), "cerro14": ("hierba",), "leon_in": (), "foro": (), "via": ("lona",), "tienda_rom": (), "inv_gal": ("lanzas",)}
_X14 = X; _n15 = [0]
def X(end, yr, bg, acts=(), look=None, gags=(), key=None, near=True, **k):
    nm = bg if isinstance(bg, str) else ""; base, _, md = nm.partition("@"); wide = (k.get("cam") or ("wide",))[0] in ("wide",); ov = k.get("over") or []; ov = list(ov) if isinstance(ov, (list, tuple)) else [ov]
    hud = [q for q in ov if getattr(q, "hud", False)]; ov = [q for q in ov if not getattr(q, "hud", False)]
    if hud: tp = k.get("top") or []; k["top"] = (list(tp) if isinstance(tp, (list, tuple)) else [tp]) + hud
    if base.startswith("aereo") or base in ("practica", "mini"): k.setdefault("amount", .4)
    if base in OPEN or base in ("ciudad", "leon_hoy", "practica"):
        _n15[0] += 1; n = _n15[0]; L_ = OPEN.get(base, ())
        if near is True and wide and L_ and n % 2 == 0: ov.append(nearp(L_[(n // 2) % len(L_)], n % 5 + 1, md or "day"))
        elif isinstance(near, str): ov.append(nearp(near, n % 5 + 1, md or "day"))
        if near and md in ("morning", "day", "noon", "golden") and n % 3 == 0 and base != "practica": u = k.get("under") or []; k["under"] = (list(u) if isinstance(u, (list, tuple)) else [u]) + [light15.birds(4 + n % 3, n, 120 + (n * 37) % 90)]
    k["over"] = ov or None; return _X14(end, yr, bg, acts, look, gags, key, **k)


class Vault(Fig):
    """runs to the wooden horse, hands on its back, up and astride, then down on the other side. x = horse, side = +1/-1 where he starts"""
    def __init__(self, who, x, g, h, side=1, t0=0.0, per=3.4, seat=.31, **k): super().__init__(who, x, g, h, 180 if side > 0 else 0, "idle", **k); self.hx, self.sd, self.t0, self.per, self.st = x, side, t0, per, seat
    def draw(self, pen, t, D, key=None):
        u = max(0, t - lo(self.t0)) % self.per; sd = self.sd * (1 if int(max(0, t - lo(self.t0)) / self.per) % 2 == 0 else -1); h = self.h; k = self.kw; a, b = seg_(u, 0, .9), seg_(u, .9, 1.5); d = seg_(u, 2.3, 2.9); base = dict(k)
        if u < .9: self.kw = dict(base, R=(.10 + .12 * math.sin(u * 15), -.14, .60), L=(.10 - .12 * math.sin(u * 15), .14, .60), fR=(.16 * math.sin(u * 15), -.05, max(0, .08 * math.cos(u * 15))), fL=(-.16 * math.sin(u * 15), .05, max(0, -.08 * math.cos(u * 15))), lean=14); x = self.hx + sd * h * lerp(1.15, .34, a); lift = 0
        elif u < 1.5: e = ease_io(b); self.kw = dict(base, R=(.24, -.10, .56 - .12 * e), L=(.24, .10, .56 - .12 * e), fist=True, lean=26 - 18 * e, fR=(-.05, -.10 - .10 * e, .10 + .16 * e), fL=(.10 * e, .10 + .10 * e, .10 + .16 * e)); x = self.hx + sd * h * lerp(.34, 0, e); lift = self.st * e + .20 * math.sin(math.pi * e)
        elif u < 2.3: self.kw = dict(base, R=(.16, -.12, .58), L=(.16, .12, .58), fR=(.10, -.22, .10), fL=(.10, .22, .10), lean=2, mouth="smile"); x = self.hx; lift = self.st
        else: e = ease_io(d); self.kw = dict(base, R=(.10, -.22, .70), L=(.10, .22, .70), lean=8, fR=(0, -.10, .10 * (1 - e)), fL=(.04, .10, .10 * (1 - e))); x = self.hx - sd * h * .36 * e; lift = self.st * (1 - e) + .10 * math.sin(math.pi * e)
        self.kw["lift"] = lift; self.x = x; self.psi = 90 if 1.5 <= u < 2.3 else (150 if sd > 0 else 30); Fig.draw(self, pen, t, D, key); self.kw = base
def seg_(t, a, b): return min(1.0, max(0.0, (t - a) / max(1e-6, b - a)))


def posts(pts, hits=None):
    """oak posts as props: [(x, g, h)]"""
    return [Prop3(x, g, h, lambda rig, t, i=i: post15(rig, t, hits)) for i, (x, g, h) in enumerate(pts)]
def drill(pairs, start=0, kind="recp", per=.95, who=None, act="palo", **k):
    """recruits against posts: [(x of the post, g, h, side)]; side +1 = the man stands on the right. Heading three-quarter, never flat profile"""
    out = []
    for i, (x, g, h, sd) in enumerate(pairs): out += [Prop3(x, g - 8, h, lambda rig, t: post15(rig, t))]; w_ = (who or {}).get(i, K12(kind, start + i)); out.append(Fig(w_, x + sd * h * .50, g + 10, h, 146 if sd > 0 else 34, act, **dict(dict(off=i * .31, per=per * (1 + .05 * (i % 3)), wp="madera", sh="mimbre"), **k)))
    return out
def leaps(kind, xs, g0, g1, hz, h, t0s, start=0, who=None, hop=.34, at=.45, dur=.62, **k):
    """men run toward the lens and leap the ditch"""
    out = []
    for i, (x, t_) in enumerate(zip(xs, t0s)): w_ = (who or {}).get(i, K12(kind, start + i)); rt_ = [(x, g0), (960 + (x - 960) * 1.25, g1)]; pc = k.get("pace", 1.0); v_ = .56 / (.42 * .60 / pc); hh = h * CASTX_[w_]["tall"]; tm = lambda g_: next((q * .02 for q in range(600) if along(rt_, hh, v_, hz, q * .02, g0)[1] >= g_), 9.0); T, T1 = t_ + tm(786), t_ + tm(968); out.append(Fig(w_, x, g0, h, 90, "idle", route=rt_, hz=hz, run=True, t0=t_, lift=[(0, 0), (T, 0), (T + (T1 - T) * .42, hop), (T + (T1 - T) * .58, hop), (T1, 0)], **k))
    return out


_vol14 = volley14
def volley14(shots):
    """adds the heavy training javelin: kind "pesada", thick and slow, it stays in the post"""
    hv = [q for q in shots if q[6] == "pesada"]; g_ = _vol14([q for q in shots if q[6] != "pesada"])
    def f(pen, t, D):
        g_(pen, t, D)
        for t0, x0, y0, x1, y1, fl, _ in hv:
            u = (t - lo(t0)) / fl
            if u < 0: continue
            q = min(1, u); pos = lambda v: (lerp(x0, x1, v), lerp(y0, y1, v) - math.sin(math.pi * v) * 90); x, y = pos(q); a, b = pos(max(0, q - .04)); L = max(1, math.hypot(x - a, y - b)); dx, dy = (x - a) / L, (y - b) / L; w_ = math.sin((t - lo(t0) - fl) * 38) * math.exp(-(t - lo(t0) - fl) * 5) * 16 if u > 1 else 0; e = (x - dx * 330, y - dy * 330 + w_); pen.line([e, (x, y)], OUT, 22); pen.line([e, (x, y)], (176, 130, 80), 13)
    return f


# ------------------------------------------------------------------ the thread of the story: four months
def mes(n, x=150, y=92):
    """small calendar, top left: months done, month running"""
    def f(pen, t, D):
        w_, gp = 58, 66
        pen.text((x - 70 + 8, y), "MES", F("BOOKOSB.TTF", 30), fill=PAPER, anchor="lm", stroke=4, stroke_fill=(244, 234, 206))
        for i in range(4):
            xx = x + 46 + i * gp; on = i + 1 == n; dn = i + 1 < n; c = (206, 92, 30) if on else (150, 160, 104) if dn else (244, 234, 208); s = 1 + (.06 * math.sin(t * 4) if on else 0); r_ = w_ / 2 * s; pen.poly([(xx - r_, y - r_), (xx + r_, y - r_), (xx + r_, y + r_), (xx - r_, y + r_)], fill=c, outline=OUT, w=4); pen.text((xx, y + 1), str(i + 1), F("BOOKOSB.TTF", 34), fill=(250, 244, 226) if on or dn else PAPER)
    f.hud = True; return f


# ------------------------------------------------------------------ drawings on parchment
def forearm(at, n=9, dur=2.0):
    """the mark pricked in the skin, dot by dot"""
    D_ = [(-60, -40), (-42, -10), (-24, 20), (-6, -10), (12, -40), (52, -40), (52, -15), (52, 10), (52, 34), (88, -40), (88, -15), (88, 10), (88, 34)]
    def f(pen, t, D):
        sk, dk = (226, 178, 134), (186, 136, 98); pen.poly([(-40, 690), (500, 560), (1060, 470), (1400, 440), (1430, 600), (1080, 690), (520, 800), (-40, 960)], fill=sk, outline=OUT, w=8); pen.poly([(-40, 850), (520, 735), (1080, 640), (1425, 570), (1430, 600), (1080, 690), (520, 800), (-40, 960)], fill=dk, outline=None, w=0)
        pen.poly([(1395, 436), (1560, 400), (1700, 430), (1740, 500), (1690, 590), (1560, 640), (1428, 606)], fill=sk, outline=OUT, w=8); [pen.line([(1660 + i * 8, 440 + i * 46), (1560, 452 + i * 44)], (150, 100, 76), 6) for i in range(4)]
        u = prog(t, lo(at), lo(at) + dur); k = int(len(D_) * u + .001); ox, oy = 820, 620
        for i, (a, b) in enumerate(D_[:k]): x, y = ox + a * 2.1 - b * .25, oy + b * 2.1 - a * .30; pen.ellipse(x, y, 15, 15, fill=(196, 104, 88), outline=None, w=0); pen.ellipse(x, y, 8, 8, fill=(44, 54, 80), outline=None, w=0)
        if 0 < u < 1: a, b = D_[min(k, len(D_) - 1)]; x, y = ox + a * 2.1 - b * .25, oy + b * 2.1 - a * .30 - 10 * abs(math.sin(t * 22)); pen.line([(x + 190, y - 330), (x, y)], OUT, 22); pen.line([(x + 190, y - 330), (x + 60, y - 104)], (150, 108, 66), 15); pen.line([(x + 60, y - 104), (x, y)], (176, 182, 192), 9)
    return f


def hands15(at):
    """two open hands seen from above, hard skin"""
    def hand(pen, x, sd, s):
        sk, dk = (214, 160, 116), (176, 122, 86); P = lambda a, b: (x + sd * a * s, 560 + b * s); pen.poly([P(-70, 420), P(-60, 170), P(-96, 60), P(-84, -70), P(80, -80), P(96, 60), P(60, 180), P(66, 420)], fill=sk, outline=OUT, w=8)
        for i, (a, l_) in enumerate(((-66, 190), (-24, 230), (20, 216), (62, 170))): pen.line([P(a, -60), P(a * 1.18, -60 - l_)], OUT, 48 * s); pen.line([P(a, -50), P(a * 1.18, -60 - l_)], sk, 36 * s); pen.ellipse(*P(a * 1.02, -62), 17 * s, 13 * s, fill=(232, 190, 140), outline=dk, w=4); pen.line([P(a * 1.1 - 12, -60 - l_ * .5), P(a * 1.1 + 12, -60 - l_ * .5)], dk, 4)
        pen.line([P(-80, 60), P(-190, -60)], OUT, 56 * s); pen.line([P(-74, 66), P(-188, -56)], sk, 44 * s); [pen.line([P(a, b), P(c, d)], dk, 6) for a, b, c, d in ((-60, 10, 76, -8), (-56, 60, 70, 40), (-30, -30, -44, 130))]; [pen.ellipse(*P(a, b), 9 * s, 6 * s, fill=(150, 100, 70), outline=None, w=0) for a, b in ((-10, 90), (34, 70), (10, 130))]
    def f(pen, t, D): e = ease_out(prog(t, lo(at) - .25, lo(at) + .35)); hand(pen, 960 - 270, -1, 1.15 * (.7 + .3 * e)); hand(pen, 960 + 270, 1, 1.15 * (.7 + .3 * e))
    return f


def bones(x, g, h, at, s="≈ 168 cm"):
    """an adult skeleton standing beside the measure"""
    def f(pen, t, D):
        c, u = (240, 232, 210), ease_out(prog(t, 0, .6)); P = lambda a, b: (x + a * h, g - b * h * (.9 + .1 * u)); L = lambda a, b, w_: (pen.line([P(*a), P(*b)], OUT, w_ * h + 7), pen.line([P(*a), P(*b)], c, w_ * h))
        for sg in (-1, 1): L((sg * .055, .50), (sg * .060, .27), .022); L((sg * .060, .26), (sg * .055, .04), .018); L((sg * .05, .025), (sg * .10, .02), .016); L((sg * .115, .80), (sg * .15, .62), .016); L((sg * .15, .61), (sg * .145, .45), .013); L((sg * .145, .44), (sg * .15, .39), .02); L((0, .815), (sg * .115, .805), .014)
        L((0, .84), (0, .52), .020); [L((-.075 + abs(i) * .004, .775 - i * .032), (.075 - abs(i) * .004, .775 - i * .032), .009) for i in range(6)]; pen.poly([P(-.085, .55), P(.085, .55), P(.06, .48), (P(0, .50)), P(-.06, .48)], fill=c, outline=OUT, w=4); pen.ellipse(*P(0, .925), .055 * h, .068 * h, fill=c, outline=OUT, w=5); [pen.ellipse(*P(sg * .021, .93), .014 * h, .017 * h, fill=(70, 56, 50), outline=None, w=0) for sg in (-1, 1)]; pen.line([P(-.02, .877), P(.02, .877)], OUT, 4)
    d = dim(x + h * .30, g, x + h * .30, g - h, "", at); return lambda pen, t, D: (f(pen, t, D), d(pen, t, D), lab(x + h * .30 + 210, g - h * .5, s, at, 66, RED_, box=True)(pen, t, D))


def dayhours(at, at2):
    """twelve hours from dawn to dusk: longer in summer"""
    def arc(pen, cx, cy, R, u, title, mins, hot):
        n = 12
        for i in range(n):
            if u * n <= i: break
            a0_, a1 = math.pi * (1 - i / n), math.pi * (1 - (i + 1) / n); pen.poly([(cx, cy)] + [(cx + R * math.cos(lerp(a0_, a1, q / 4)), cy - R * math.sin(lerp(a0_, a1, q / 4))) for q in range(5)], fill=((244, 206, 110), (234, 184, 84))[i % 2] if hot else ((206, 216, 222), (180, 196, 208))[i % 2], outline=OUT, w=4)
        a = math.pi * (1 - u); pen.ellipse(cx + (R + 44) * math.cos(a), cy - (R + 44) * math.sin(a), 30, 30, fill=(250, 214, 110), outline=OUT, w=4); pen.text((cx, cy + 46), title, F("BOOKOSB.TTF", 46), fill=PAPER); pen.text((cx, cy + 104), mins, F("BOOKOSBI.TTF", 40), fill=RED_ if hot else (80, 90, 110))
    def f(pen, t, D):
        arc(pen, 590, 690, 400, ease_io(prog(t, lo(at), lo(at) + 1.6)), "verano", "1 hora ≈ 75 min", True); u = ease_io(prog(t, lo(at2), lo(at2) + 1.0))
        if u > 0: arc(pen, 1420, 690, 260, u, "invierno", "1 hora ≈ 45 min", False)
    return f


def milla(rows, x0=300, x1=1620, y=400, gap=250, vmax=24):
    """marches as bars: [(miles, km, label, word time)]"""
    def f(pen, t, D):
        for i, (mi, km, s, at) in enumerate(rows):
            u = ease_io(prog(t, lo(at), lo(at) + 1.0)); yy = y + i * gap; X1 = lerp(x0, x0 + (x1 - x0) * mi / vmax, u)
            if u <= 0: continue
            pen.line([(x0, yy), (X1, yy)], OUT, 46); pen.line([(x0, yy), (X1, yy)], (206, 186, 140), 34); [pen.line([(x0 + (x1 - x0) * k / vmax, yy - 24), (x0 + (x1 - x0) * k / vmax, yy + 24)], (120, 90, 60), 4) for k in range(1, int(mi * u) + 1)]; pen.text((x0, yy - 66), s, F("BOOKOSB.TTF", 46), fill=PAPER, anchor="lm"); pen.text((x0, yy + 70), f"{int(round(mi * u))} millas en 5 horas  ≈  {km * u:.0f} km", F("BOOKOSBI.TTF", 46), fill=RED_, anchor="lm")
    return f


def icon(pen, kind, x, y, s):
    W_, ST, LE = (150, 108, 66), (176, 182, 192), (134, 86, 56); P = lambda *q: [(x + a * s, y + b * s) for a, b in q]; st = lambda a, b, w_, c: (pen.line(P(a, b), OUT, w_ * s + 8), pen.line(P(a, b), c, w_ * s))
    if kind == "sierra": st((-.9, .35), (-.5, -.35), .13, W_); st((.9, .35), (.5, -.35), .13, W_); st((-.5, -.35), (.5, -.35), .06, LE); pen.poly(P((-.86, .22), (.86, .22)) + P(*[(.86 - i * .1075, .42 if i % 2 == 0 else .32) for i in range(17)]), fill=ST, outline=OUT, w=4)
    elif kind == "cesta": pen.poly(P((-.7, -.2), (.7, -.2), (.5, .6), (-.5, .6)), fill=(206, 168, 104), outline=OUT, w=6); [pen.line(P((-.66 + k * .05, -.2 + k * .2), (.66 - k * .05, -.2 + k * .2)), (150, 106, 60), 5) for k in range(1, 4)]; [pen.line(P((a, -.2), (a * .72, .6)), (150, 106, 60), 5) for a in (-.45, -.15, .15, .45)]; pen.line(P((-.6, -.2), (-.4, -.75), (.4, -.75), (.6, -.2)), OUT, .12 * s); pen.line(P((-.6, -.2), (-.4, -.75), (.4, -.75), (.6, -.2)), (176, 130, 80), .07 * s)
    elif kind == "pico": st((-.1, .85), (.1, -.5), .12, W_); pen.poly(P((-.85, -.15), (-.5, -.55), (0, -.68), (.55, -.60), (.80, -.35), (.5, -.42), (0, -.46), (-.45, -.36)), fill=ST, outline=OUT, w=5)
    elif kind == "hacha": st((-.1, .85), (.05, -.6), .12, W_); pen.poly(P((.0, -.62), (.55, -.80), (.70, -.35), (.50, -.05), (.06, -.30)), fill=ST, outline=OUT, w=5)
    elif kind == "correa": pts = P(*[(math.cos(a) * (.2 + a * .085), math.sin(a) * (.2 + a * .085)) for a in [i * .35 for i in range(22)]]); pen.line(pts, OUT, .17 * s); pen.line(pts, LE, .11 * s)
    elif kind == "gancho": pts = P((0, -.8), (0, .1), (.06, .42), (.34, .50), (.52, .28), (.50, .02)); pen.line(pts, OUT, .18 * s); pen.line(pts, ST, .12 * s); pen.ellipse(x, y - .84 * s, .14 * s, .14 * s, fill=None, outline=OUT, w=8)
    elif kind == "comida": pen.poly(P((-.6, .6), (-.7, 0), (-.28, -.42), (.1, -.42), (.46, 0), (.40, .6)), fill=(196, 164, 110), outline=OUT, w=6); pen.line(P((-.30, -.40), (.12, -.40)), LE, .10 * s); pen.ellipse(x + .52 * s, y + .42 * s, .34 * s, .22 * s, fill=(214, 156, 86), outline=OUT, w=5); pen.line(P((.36, .36), (.50, .50)), (150, 100, 60), 5); pen.line(P((.52, .32), (.66, .46)), (150, 100, 60), 5)
    elif kind == "lanza": st((-.75, .75), (.45, -.45), .07, W_); pen.poly(P((.85, -.85), (.40, -.60), (.60, -.40)), fill=ST, outline=OUT, w=5)
    elif kind == "corona":   # Roman mural crown: a gold band with battlements
        G_ = (222, 176, 62); top = []
        for i in range(7): a = -.86 + i * .262; top += [(a, -.06), (a, -.42), (a + .15, -.42), (a + .15, -.06)]
        pen.poly(P((-.86, .42), *top, (.86, -.06), (.80, .42), (-.80, .42)), fill=G_, outline=OUT, w=6); pen.line(P((-.84, .06), (.84, .06)), (150, 108, 34), 5); pen.line(P((-.81, .30), (.81, .30)), (150, 108, 34), 5); [pen.poly(P((a - .07, .28), (a - .07, .16), (a, .10), (a + .07, .16), (a + .07, .28)), fill=(150, 108, 34), outline=None, w=0) for a in (-.5, 0, .5)]
    elif kind == "espada": st((-.1, .1), (.8, -.8), .16, ST); st((-.35, .0), (.0, .35), .12, (206, 186, 150)); st((-.22, .22), (-.6, .6), .12, W_)
    elif kind == "tunica": pen.poly(P((-.35, -.6), (.35, -.6), (.85, -.25), (.62, .08), (.42, -.08), (.5, .75), (-.5, .75), (-.42, -.08), (-.62, .08), (-.85, -.25)), fill=(206, 188, 150), outline=OUT, w=6)
    elif kind == "pan": pen.ellipse(x, y, .7 * s, .5 * s, fill=(214, 156, 86), outline=OUT, w=6); [pen.line(P((0, 0), (math.cos(a) * .62, math.sin(a) * .44)), (160, 106, 60), 6) for a in [i * math.pi / 4 for i in range(8)]]
def icons15(rows, size=110):
    """things that appear at their word: [(kind, x, y, label, word time)]"""
    def f(pen, t, D):
        for kd, x, y, s, at in rows:
            u = back_out(prog(t, lo(at) - .1, lo(at) + .28))
            if u > .05: (pen.ellipse(x, y + size * .95, size * .8 * u, size * .13 * u, fill=(120, 94, 66, 70), outline=None, w=0) if s else None); icon(pen, kd, x, y - 10 * (1 - u), size * u); (pen.text((x, y + size * 1.38), s, F("BOOKOSB.TTF", 40), fill=PAPER, alpha=255 * min(1, u)) if s else None)
    return f


def stab_cm(at, at2):
    """the point goes two inches into a stuffed leather target"""
    def f(pen, t, D):
        u = ease_io(prog(t, lo(at), lo(at) + .35)); x = 1000; pen.poly([(x, 170), (x + 560, 170), (x + 560, 900), (x, 900)], fill=(176, 126, 78), outline=OUT, w=8); pen.poly([(x, 170), (x + 46, 170), (x + 46, 900), (x, 900)], fill=(134, 86, 56), outline=OUT, w=6); r = random.Random(4); [pen.line([(a := x + r.uniform(70, 540), b := r.uniform(190, 880)), (a + r.uniform(-30, 30), b + r.uniform(-24, 24))], (222, 186, 112), 5) for _ in range(90)]
        tip = lerp(x - 190, x + 190, u); pen.poly([(tip - 800, 462), (tip - 170, 462), (tip, 530), (tip - 170, 598), (tip - 800, 598)], fill=(186, 192, 202), outline=OUT, w=7); pen.line([(tip - 790, 530), (tip - 60, 530)], (140, 146, 158), 6); pen.poly([(x, 440), (x + 46, 440), (x + 46, 478), (x, 478)], fill=(134, 86, 56), outline=None, w=0)
        dim(x, 360, x + 190, 360, "", at2)(pen, t, D); lab(x + 95, 286, "5 cm", at2, 78, RED_, box=True)(pen, t, D)
    return f


def lots(n, hi, at, at2, cx=960, cy=480, cols=10, gap=120):
    """decimation: men in a row, the lot falls on one of every ten"""
    def f(pen, t, D):
        for i in range(n):
            u = back_out(prog(t, lo(at) + i * .03, lo(at) + i * .03 + .25)); x, y = cx + (i % cols - (cols - 1) / 2) * gap, cy + (i // cols - (math.ceil(n / cols) - 1) / 2) * gap * 1.5; on = i in hi and t >= lo(at2); c = RED_ if on else (150, 130, 100); r_ = 24 * u
            if u > .05: pen.ellipse(x, y - 52, r_, r_, fill=c, outline=OUT, w=4); pen.poly([(x - 34 * u, y + 60), (x + 34 * u, y + 60), (x + 24 * u, y - 24), (x - 24 * u, y - 24)], fill=c, outline=OUT, w=4)
            if on: q = 1 + .05 * math.sin(t * 7); pen.ellipse(x, y, 62 * q, 92 * q, fill=None, outline=RED_, w=8)
    return f


def coins(x, y, n, at, r_=40, step=.15, label=None, off=None, gapx=1.35):
    """obols on the table; off = [(index, word time)] the ones deducted"""
    def f(pen, t, D):
        for i in range(n):
            u = back_out(prog(t, lo(at) + i * step, lo(at) + i * step + .25)); g_ = next((prog(t, lo(a), lo(a) + .4) for j, a in (off or []) if j == i), 0)
            if u * (1 - g_) > .05: xx, yy = x + i * r_ * 2 * gapx, y - 160 * g_; q = r_ * u * (1 - g_); pen.ellipse(xx + 4, yy + 6, q, q, fill=(90, 70, 50), outline=None, w=0); pen.ellipse(xx, yy, q, q, fill=(206, 208, 214), outline=OUT, w=5); pen.ellipse(xx, yy, q * .72, q * .72, fill=None, outline=(140, 144, 154), w=4); pen.text((xx, yy), "O", F("BOOKOSB.TTF", max(8, q * .8)), fill=(110, 114, 126))
    return f


def meses15(at, step=.32, x=960, y=500, s=1.0):
    """four calendar leaves"""
    def f(pen, t, D):
        for i in range(4):
            u = back_out(prog(t, lo(at) + i * step, lo(at) + i * step + .3)); xx = x + (i - 1.5) * 330 * s; w_, h_ = 136 * s * u, 160 * s * u
            if u > .05: pen.poly([(xx - w_ + 10, y - h_ + 12), (xx + w_ + 10, y - h_ + 12), (xx + w_ + 10, y + h_ + 12), (xx - w_ + 10, y + h_ + 12)], fill=(170, 146, 108), outline=None, w=0); pen.poly([(xx - w_, y - h_), (xx + w_, y - h_), (xx + w_, y + h_), (xx - w_, y + h_)], fill=(250, 242, 220), outline=OUT, w=6); pen.poly([(xx - w_, y - h_), (xx + w_, y - h_), (xx + w_, y - h_ * .55), (xx - w_, y - h_ * .55)], fill=(176, 44, 40), outline=OUT, w=5); pen.text((xx, y - h_ * .77), "MES", F("BOOKOSB.TTF", max(6, 40 * s * u)), fill=(250, 240, 216)); pen.text((xx, y + h_ * .18), str(i + 1), F("BOOKOSB.TTF", max(6, 150 * s * u)), fill=PAPER)
    return f


def chirho(x, y, s):
    """the Christian emperor's sign"""
    def f(pen, t, D):
        for c, w_ in ((OUT, .20), ((226, 184, 84), .13)): pen.line([(x - s * .62, y - s * .62), (x + s * .62, y + s * .62)], c, s * w_); pen.line([(x + s * .62, y - s * .62), (x - s * .62, y + s * .62)], c, s * w_); pen.line([(x, y - s), (x, y + s)], c, s * w_); pen.line([(x + s * .30 * math.sin(a) + (0 if a < 3.2 else 0), y - s * .72 - s * .28 * math.cos(a)) for a in [i * math.pi / 8 for i in range(9)]], c, s * w_)
        pen.ellipse(x, y, s * 1.22, s * 1.22, fill=None, outline=OUT, w=s * .12); pen.ellipse(x, y, s * 1.22, s * 1.22, fill=None, outline=(226, 184, 84), w=s * .06)
    return f


def growring(x, y, at, dur=1.6, R=900, col=(176, 40, 36)): return lambda pen, t, D: [pen.ellipse(x, y, R * u, R * .62 * u, fill=None, outline=col + (int(200 * (1 - u)),), w=8) for u in [((t - lo(at)) / dur + k / 3) % 1 for k in range(3)] if t > lo(at) and u > .02]
