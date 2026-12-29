# =================================================================== v9 DSL: every time below is a WORD of the voice
# (spliced into ep11.py by build11.py, after the ep10 helpers)
import cast11, wordtime
from world11 import RAMP
YEARS = []; CUR = 0.0
PAPER = (70, 40, 28); HOT = (206, 92, 30); RED_ = (176, 40, 36)


class Ab(float):
    """an absolute time of the voice; becomes shot-local when the shot starts"""


def wt(n, word, occ=1): return wordtime.t_of(n, word, occ)
def w(n, word, occ=1, dt=0.0): return Ab(wordtime.t_of(n, word, occ) + dt)
def a0(n, dt=0.0): return Ab(TL[n]["voStart"] + dt)
def lo(v): return float(v) - CUR if isinstance(v, Ab) else v
def cut(n, word, occ=1): return wt(n, word, occ) - 0.06


def _loc(v, st):
    if isinstance(v, Ab): return float(v) - st
    if isinstance(v, (list, tuple)): return type(v)(_loc(x, st) for x in v)
    if isinstance(v, dict): return {k: _loc(x, st) for k, x in v.items()}
    return v


class Sh(Shot):
    """Shot with a year: costumes are validated against it; Ab times in actor kwargs turn shot-local on first use"""
    def __init__(self, yr, bg, acts=(), **k):
        self.extra = list(k.pop("kinds", ())); super().__init__(bg, list(acts), **k); self.yr = yr; self._ready = False
    def __call__(self, t, D):
        global CUR
        CUR = self.start
        if not self._ready:
            for a in self.acts: a.kw = {k: _loc(v, self.start) for k, v in a.kw.items()}
            self._ready = True
        return super().__call__(t, D)


N_ = [0]
def S_(end, yr, bg, acts=(), look=("day", None), gags=(), **k):
    N_[0] += 1; k.setdefault("name", "s%03d" % N_[0]); sh = Sh(yr, bg, acts, **k)
    YEARS.append((sh.__name__, yr, [a.who for a in sh.acts if hasattr(a, "who")] + sh.extra)); add(end, sh, look, gags)


def gun(*ts, g=0.30): return [("sfx", float(t), "gun:%d" % i, g) for i, t in enumerate(ts)]
def C(size="wide", move="push", angle=None, f=(0.5, 0.55)): return (size, move, angle, f)
def K(kind, i=1): return cast11.make(kind, i)
def nopost(pen, o, t): return None


def rod(h, d):
    """sword and round shield (espada y rodela)"""
    def post(pen, o, t):
        ren.estoque(pen, o["handN"], 30 * d, h); c = o["handF"]; r = h * 0.13; x, y = c[0] + d * h * 0.04, c[1]
        pen.ellipse(x, y, r, r, fill=(150, 120, 84), outline=OUT, w=4); pen.ellipse(x, y, r * 0.72, r * 0.72, fill=None, outline=ren.STEEL, w=5); pen.ellipse(x, y, r * 0.2, r * 0.2, fill=ren.STEEL, outline=OUT, w=3)
    return post


def _deal(v, i): return v["each"][i % len(v["each"])] if isinstance(v, dict) and "each" in v else v


# v10b: a formation has ONE direction. Men who fight, march or shoot together face the same way (toward the enemy) with parallel weapons;
# the direction changes from shot to shot. Only men standing at ease look around one by one, and never with their backs to the line.
DRILL = {"calar", "bote", "guardia", "recibe", "descarga", "bayoneta", "go", "charge"}
EASE = {"cheer": ("front34", "front", "front34"), "argue": ("front34", "side"), "mourn": ("front34", "side"), "look_far": ("front34", "side"), "dig": ("front34", "side"), "idle": ("front34", "front", "front34"), "hit": ("side", "front34")}


def look_around(i, d=1, h0=45):
    """standing men turn now and then: [(t, heading)]; from profile to facing the camera"""
    r = random.Random(i * 7 + 3); t, hd, out = 0.0, h0 + r.choice((0, 0, 45, -45)), []; out.append((0.0, hd))
    for _ in range(3): t += r.uniform(1.8, 3.4); n = h0 + r.choice((0, 45, -45)); out += [(t, hd), (t + 0.5, n)]; t += 0.5; hd = n
    return [(a, b if d > 0 else 180 - b) for a, b in out]


def face_to(act, i, start, kk, d):
    if "view" in kk or "turn" in kk: return
    if act in DRILL: kk["view"] = "front34" if (start // 4) % 3 == 1 else "side"
    elif act == "alto":
        if i % 2 == 0 and not kk.get("path"): kk["turn"] = look_around(i + start, d)
        else: kk["view"] = "front34" if i % 4 == 1 or kk.get("path") else "side"
    elif act in EASE: kk["view"] = EASE[act][i % len(EASE[act])]


def G(kind, n, x0, dx, g, h, d=1, act="alto", start=0, dg=22, **k):
    """group of one kind; a kw given as {'each': [...]} is dealt out man by man"""
    out = []
    for i in range(n):
        kk = {a: _deal(v, i) for a, v in k.items()}; kk.setdefault("seed", i * 0.53); hh = h * (1 - 0.04 * (i % 2))
        if act in ("go", "charge") and "route" in k: kk["route"] = [(p[0] + i * dx, p[1] + (i % 2) * dg) for p in k["route"]]; kk["t0"] = i * 0.06
        if kind == "rodelero95" and act in ("idle", "go"): kk.setdefault("post", rod(hh, d))
        face_to(act, i, start, kk, d); one = act in DRILL and kk.get("view") != "side"; gg = g + ((i if dx * d > 0 else n - 1 - i) * 9 if one else (i % 2) * dg)      # diagonal group: each man a step nearer than the one behind
        out.append((0 if one else i % 2, i * dx * d, A(K(kind, start + i), x0 + i * dx, gg, hh if not one else h, d, act, **kk)))
    if act in DRILL: out.sort(key=lambda q: q[:2])      # far file first; in each file rear to front: a pike passes behind the next man, never across his body
    return [q[2] for q in out]


def R_(kind, n, x0, dx, g, h, d, gait, speed=None, start=0, **kw):
    out = []; coats = ("bay", "black", "grey", "chestnut", "white")
    for i in range(n):
        kk = {a: _deal(v, i) for a, v in kw.items()}
        if speed is not None: kk["speed"] = speed
        if kind in ("gendarme", "caballero_med") and i % 2 == 0: kk.setdefault("bard", [(44, 72, 150), (150, 44, 40), (196, 160, 80)][(i + start) % 3])
        out.append(Rider(K(kind, start + i), x0 + i * dx, g + (i % 2) * 26, h, d, gait, hcol=coats[(i + start) % 5], **kk))
    return out


def N(who, x, g, h, d=1, act="idle", **k):
    if act in ("alto", "descarga", "recibe", "go", "argue", "reload", "look_far", "bow", "read_letter") and "view" not in k and "turn" not in k: k["view"] = "front34"
    return A(who, x, g, h, d, act, **k)


def FA(end, yr, who, bg, act="address", size="close", look=("day", None), gags=(), key="day", x=960, g=1050, h=600, tags=(), stamps=(), top=None, name=None, **k):
    """one person square to the camera"""
    S_(end, yr, bg, [A(who, x, g, h, 1, act, view="front", **k)], look, gags, cam=(size, "push", None, PL.face_focus(x, g, h, size)), key=key, tags=tags, stamps=stamps, top=top, **({"name": name} if name else {}))


def host(end, act="address", size="medium_close", **k): FA(end, 2026, "host", "estudio", act, size, ("hall", None), key="interior", **k)


def bview(rr, c): return "front34"


def _pikes(pen, t, x, y, cols, rows, h, kind, d, pk, view=bview, ln=1.95):
    import pica
    e = pk if isinstance(pk, float) else (ease_io(prog(t, lo(pk[0]), lo(pk[0]) + 0.8)) if isinstance(pk, tuple) else (1.0 if pk == "level" else 0.0))
    for rr in range(rows):
        for c in range(cols):
            hh = h * (1.0 - (rows - 1 - rr) * 0.04); xx = x + c * h * 0.30 * d + rr * h * 0.075 * d; gg = y + rr * h * 0.12; v = view(rr, c) if callable(view) else view
            a = math.radians(lerp(87 + math.sin(t + c) * 0.8, 3 + rr * 1.5, e)); S = pica.space(xx, gg, hh, d, v, 0.10); pica.shaft3(pen, S, (0.06, pica.LAT[v] * 2, 0.52), (math.cos(a), 0.0, math.sin(a)), hh, ln, 0.40)


def blk(x, y, cols, rows, h, kind, d=1, march=False, pk="up", view=bview):
    if view is bview and pk != "up": view = lambda rr, c: "side"      # levelled pikes: one direction for the whole block
    """a pike block; pk = 'up' | 'level' | 0..1 | (Ab,) -> the pikes come down at that word"""
    def f(pen, t, D):
        xx = x + (t * 46 * d if march else 0)
        FM.block(pen, t, xx, y, cols, rows, h, kind, d, view, march=march, pikes=False); _pikes(pen, t, xx, y, cols, rows, h, kind, d, pk, view)
    return f


def sq11(cx=960, cy=800, w_=1250, depth=320, h=190, fire=False, hold=False, gaps=0.0, erizo=None):
    """the 16th-century squadron: coseletes inside, arquebusier sleeves at the corners"""
    ez = (lambda t: ease_io(prog(t, lo(erizo), lo(erizo) + 1.3))) if erizo is not None else None
    return lambda pen, t, D: FM.square(pen, t, cx, cy, w_, depth, h, gaps=gaps, fire=fire, hold=hold or ez is not None, pike_kind="coselete", shot_kind="arcabucero36", erizo=ez)


# ------------------------------------------------------------------ lettering on the word
def lab(x, y, s, at, size=44, col=PAPER, box=False):
    """label; box=True puts it on a small card, for places where pikes or racks pass behind the word"""
    def f(pen, t, D):
        u = prog(t, lo(at), lo(at) + 0.3)
        if box and u > 0:
            w_ = F("BOOKOSB.TTF", size).getlength(s) / 4 + size * 0.55; h_ = size * 0.72; k = int(255 * clamp(u * 2))
            pen.poly([(x - w_, y - h_), (x + w_, y - h_), (x + w_, y + h_), (x - w_, y + h_)], fill=(244, 234, 208, k), outline=INKC + (k,), w=3)
        if u > 0: pen.text((x, y), s, F("BOOKOSB.TTF", size * (0.85 + 0.15 * back_out(u))), fill=col, alpha=255 * clamp(u * 2), stroke=4, stroke_fill=(244, 234, 206))
    return f


def call(x, y, tx, ty, s, at, size=42):
    """callout: a line from the thing to its name, at the word that names it"""
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at), lo(at) + 0.35))
        if u <= 0: return
        pen.line([(x, y), (lerp(x, tx, u), lerp(y, ty, u))], HOT, 5); pen.ellipse(x, y, 12, 12, fill=HOT, outline=OUT, w=3)
        if u > 0.9: lab(tx, ty - 30, s, at, size)(pen, t, D)
    return f


def bt(lines, at, size=80, y=200, box=True):
    g_ = big_text(lines, 0.0, size, y, box=box); return lambda pen, t, D: g_(pen, t - lo(at), D) if t >= lo(at) else None
def crossed(x, y, r, at): return lambda pen, t, D: cross_out(pen, x, y, r, prog(t, lo(at), lo(at) + 0.4))
def pls(x, y, at, col=RED_, r=26): return lambda pen, t, D: pulse(x, y, 0.0, col, r)(pen, t - lo(at), D) if t >= lo(at) else None
def rt(pts, at, dur=1.2, col=RED_): return lambda pen, t, D: route(pts, 0.0, dur, col)(pen, t - lo(at), D) if t >= lo(at) else None
def grow(x0, x1, y, at, dur=1.0): return lambda pen, t, D: pen.line([(x0, y), (lerp(x0, x1, ease_out(prog(t, lo(at), lo(at) + dur))), y)], HOT, 8) if t > lo(at) else None


# ------------------------------------------------------------------ objects and graphics
def pole(x0, y0, x1, y1, at=None, dur=0.8, lw=9, ticks=0, t_ticks=None, d_ticks=1.5):
    """the pike as an object: grows from butt to point; ticks = palms counted along it"""
    def f(pen, t, D):
        u = 1.0 if at is None else ease_io(prog(t, lo(at), lo(at) + dur))
        if u <= 0: return
        L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; e = (lerp(x0, x1, u), lerp(y0, y1, u)); pen.line([(x0, y0), e], OUT, lw * 1.9); pen.line([(x0, y0), e], ren.WOOD, lw)
        if u > 0.98: n = (-uy, ux); s = lw * 1.5; pen.poly([(e[0] + ux * s * 5, e[1] + uy * s * 5), (e[0] + ux * s + n[0] * s, e[1] + uy * s + n[1] * s), (e[0] - ux * s, e[1] - uy * s), (e[0] + ux * s - n[0] * s, e[1] + uy * s - n[1] * s)], fill=ren.STEEL, outline=OUT, w=3)
        if ticks:
            k = int(ticks * prog(t, lo(t_ticks), lo(t_ticks) + d_ticks))
            for i in range(k + 1): q = (x0 + ux * L * i / ticks, y0 + uy * L * i / ticks); pen.line([(q[0], q[1] + 22), (q[0], q[1] + 50)], HOT, 5)
            if k > 0: pen.text((x0 + ux * L * k / ticks, y0 + uy * L * k / ticks + 92), str(k), F("BOOKOSB.TTF", 50), fill=HOT)
    return f


def book(title, rows, x=960, y=560, w_=1240, h_=680):
    """open dictionary: the headword + the lines of the definition, each written at its own word"""
    def f(pen, t, D):
        for sg in (-1, 1): pen.poly([(x, y - h_ / 2 + 20), (x + sg * w_ / 2, y - h_ / 2), (x + sg * w_ / 2, y + h_ / 2 - 20), (x, y + h_ / 2)], fill=(246, 238, 216), outline=OUT, w=5)
        pen.line([(x, y - h_ / 2 + 20), (x, y + h_ / 2)], (170, 150, 120), 5); pen.text((x - w_ / 4, y - h_ / 2 + 100), title, F("BOOKOSB.TTF", 74), fill=(150, 40, 34))
        for i in range(9): pen.line([(x - w_ / 2 + 50, y - 120 + i * 42), (x - 50 - (i % 3) * 60, y - 116 + i * 42)], (196, 180, 150), 5)
        for i, (s, at) in enumerate(rows):
            u = prog(t, lo(at), lo(at) + 0.5)
            if u > 0: pen.text((x + w_ / 4, y - h_ / 2 + 120 + i * 84), s, F("BOOKOSBI.TTF", min(48, 900 / max(8, len(s)))), fill=PAPER, alpha=255 * u)
    return f


def car(pen, x, g, s, col):
    P = lambda *q: [(x + s * a, g - s * b) for a, b in q]
    pen.poly(P((0, .22), (.05, .40), (.26, .44), (.38, .66), (.74, .66), (.88, .42), (1, .38), (1, .16), (0, .16)), fill=col, outline=OUT, w=5)
    for q in (P((.33, .43), (.42, .61), (.56, .61), (.56, .43)), P((.60, .43), (.60, .61), (.71, .61), (.81, .43))): pen.poly(q, fill=(206, 226, 232), outline=OUT, w=4)
    for k in (0.22, 0.78): pen.ellipse(x + s * k, g - s * 0.12, s * 0.12, s * 0.12, fill=(50, 46, 46), outline=OUT, w=4); pen.ellipse(x + s * k, g - s * 0.12, s * 0.055, s * 0.055, fill=(196, 196, 196), outline=None, w=0)


def cars(pen, t, D): car(pen, 330, 900, 620, (176, 70, 56)); car(pen, 980, 900, 620, (70, 110, 130))


def icons(stages, n=15, y=640):
    """a company of n men; stages = [(time, shooters)]: pikes turn into guns as the years pass"""
    def f(pen, t, D):
        cur = 0.0
        for at, k in stages: cur = lerp(cur, k, ease_io(prog(t, lo(at), lo(at) + 0.7)))
        blue = (70, 92, 130)
        for i in range(n):
            x = 960 + (i - (n - 1) / 2) * 112; s = i < round(cur); col = blue if s else RED_
            pen.ellipse(x, y - 100, 26, 26, fill=col, outline=OUT, w=4); pen.poly([(x - 34, y + 60), (x + 34, y + 60), (x + 24, y - 66), (x - 24, y - 66)], fill=col, outline=OUT, w=4)
            a, b, c = ((x - 30, y + 20), (x + 52, y - 60), (150, 154, 162)) if s else ((x + 34, y + 70), (x + 34, y - 330), ren.WOOD); pen.line([a, b], OUT, 12); pen.line([a, b], c, 6)
        for xx, c, s in ((620, RED_, "picas"), (1080, blue, "tiradores")): pen.ellipse(xx, 850, 18, 18, fill=c, outline=OUT, w=3); pen.text((xx + 30, 850), s, F("BOOKOSB.TTF", 40), fill=PAPER, anchor="lm")
    return f


def fallen(n=6, seed=1, x0=200, x1=1000, g=1000):
    """pikes left on the ground (no bodies)"""
    def f(pen, t, D):
        r = random.Random(seed)
        for _ in range(n): x, y, a = r.uniform(x0, x1), r.uniform(g - 60, g + 50), r.uniform(-0.12, 0.12); L = r.uniform(420, 700); q = (x + math.cos(a) * L, y + math.sin(a) * L); pen.line([(x, y), q], OUT, 9); pen.line([(x, y), q], ren.WOOD, 5)
    return f


def puffs(fires, x, y, d=-1):
    """powder cloud of each rank, born at its shot"""
    def f(pen, t, D):
        for at in fires:
            k = t - lo(at)
            if 0 <= k < 3.4:
                for i in range(5): r = 34 + 60 * min(1, k / 1.2) + i * 7; pen.ellipse(x + d * (60 + 130 * min(1, k) + i * 34), y - 20 * k - (i % 2) * 30 - i * 6, r, r * 0.6, fill=(232, 228, 220, int(110 * (1 - k / 3.4))), outline=None, w=0)
    return f


def ranks(fires=None, x0=1200, dx=92, h=292, start=0, view="side"):
    """La Bicoca: four ranks of arquebusiers on the earthwork; each rank fires at its time, then kneels to reload"""
    return [A(K("arcabucero22", start + r_ * 2 + j), x0 + r_ * dx + j * 22, RAMP - 4 + j * 34, h, -1, "descarga", fires=fires[r_] if fires else [], seed=r_ * 0.4 + j, view=view) for j in range(2) for r_ in (3, 2, 1, 0)]


def wall(n=5, x0=1580, dx=64, h=300, act="alto", start=0, **k): return [A(K(("piquero22", "lansquenete22")[i % 2], start + i), x0 + i * dx, RAMP + (i % 2) * 26, h, -1, act, seed=i * 0.3, **{"view": ("front34", "side", "front34", "front", "front34", "side")[i % 6], **k}) for i in range(n)]
def swiss(n=6, x0=120, dx=110, h=318, start=20, act="calar", **k): return G("suizo22", n, x0, dx, 996, h, 1, act, start, dg=26, **k)


def _crown(pen, x, y, r):
    if r < 2: return
    pen.poly([(x - r, y + r * 0.5), (x - r, y - r * 0.4), (x - r * 0.5, y), (x, y - r * 0.7), (x + r * 0.5, y), (x + r, y - r * 0.4), (x + r, y + r * 0.5)], fill=GOLD, outline=OUT, w=5)
    for k in (-1, 0, 1): pen.ellipse(x + k * r * 0.55, y + r * 0.28, r * 0.09, r * 0.09, fill=RED_, outline=OUT, w=2)


def crown_drop(at):
    def f(pen, t, D):
        u = prog(t, lo(at) - 0.2, lo(at) + 0.3)
        if u > 0: _crown(pen, 960, 225 - 120 * (1 - back_out(u)), 80)
    return f


def crown_pass(a, b, n_at, e_at, show, r=46):
    """the crown of the battlefield leaves one arm and settles on another"""
    def f(pen, t, D):
        if t > lo(show): u = ease_io(prog(t, lo(n_at), lo(e_at) + 0.4)); _crown(pen, lerp(a[0], b[0], u), lerp(a[1], b[1], u) - 110 * math.sin(math.pi * u), r)
    return f


def clock11(x, y, r):
    def f(pen, t, D):
        pen.ellipse(x, y, r, r, fill=(246, 238, 216), outline=OUT, w=8); a = t * 2.6
        for k in range(12): b = k * math.pi / 6; pen.line([(x + math.cos(b) * r * 0.82, y + math.sin(b) * r * 0.82), (x + math.cos(b) * r * 0.93, y + math.sin(b) * r * 0.93)], OUT, 5)
        pen.line([(x, y), (x + math.sin(a) * r * 0.75, y - math.cos(a) * r * 0.75)], RED_, 8); pen.line([(x, y), (x + math.sin(a / 12) * r * 0.5, y - math.cos(a / 12) * r * 0.5)], OUT, 10)
    return f


def castle(at, at2):
    """the squadron seen as a walking castle: curtain wall at `at`, corner towers at `at2`"""
    def f(pen, t, D):
        u, v = ease_io(prog(t, lo(at) - 0.2, lo(at) + 0.9)), ease_io(prog(t, lo(at2) - 0.2, lo(at2) + 0.6))
        if u <= 0: return
        a = int(235 * u); ln = (150, 60, 44, a); c = (240, 228, 196, int(110 * u)); x0, x1, y0, y1 = 400, 1520, 560, 1010
        pen.poly([(x0, y1), (x0, y0 + 60), (x1, y0 + 60), (x1, y1)], fill=c, outline=ln, w=7)
        for k in range(12): xx = x0 + 60 + k * 88; pen.poly([(xx, y0 + 60), (xx, y0 + 20), (xx + 44, y0 + 20), (xx + 44, y0 + 60)], fill=c, outline=ln, w=5)
        if v > 0:
            top_ = y0 - 120 * v
            for x in (x0 - 70, x1 - 70):
                pen.poly([(x, y1 + 20), (x, top_), (x + 140, top_), (x + 140, y1 + 20)], fill=(226, 170, 120, int(130 * v)), outline=ln, w=8)
                for j in range(3): pen.poly([(x + j * 54, top_), (x + j * 54, top_ - 40), (x + j * 54 + 30, top_ - 40), (x + j * 54 + 30, top_)], fill=(226, 170, 120, int(200 * v)), outline=ln, w=5)
            if v > 0.8: [pen.text((x, y0 - 200), "torre", F("BOOKOSB.TTF", 44), fill=PAPER, stroke=4, stroke_fill=(244, 234, 206)) for x in (x0, x1)]
    return f


def weight_kg(x, y, at, at2):
    def f(pen, t, D):
        u = ease_out(prog(t, lo(at) - 0.3, lo(at2) + 0.3))
        if u <= 0: return
        r = 130 * (0.7 + 0.3 * u); pen.ellipse(x, y - r * 0.62, r * 0.28, r * 0.28, fill=None, outline=OUT, w=14); pen.poly([(x - r, y + r), (x - r * 0.7, y - r * 0.4), (x + r * 0.7, y - r * 0.4), (x + r, y + r)], fill=(90, 92, 100), outline=OUT, w=7)
        pen.text((x, y + r * 0.35), f"{int(round(18 * u))} kg", F("BOOKOSB.TTF", 72), fill=(240, 232, 210))
    return f


def tip_of(i, h=430):   # point of the pike of rank i in the four-rank drawing
    a = math.radians(0.4 + i * 1.5); return (900 - i * 210 - 0.13 * h + math.cos(a) * 2.17 * h, 1020 - 0.69 * h - math.sin(a) * 2.17 * h)


def tip_ring(i, at): return lambda pen, t, D: pen.ellipse(*tip_of(i), 28 + 5 * math.sin(t * 8), 28 + 5 * math.sin(t * 8), fill=None, outline=HOT, w=7) if t > lo(at) else None


def bayonet_gfx(slide=None):
    """close drawing: the plug bayonet goes into the muzzle between two words"""
    def f(pen, t, D):
        u = 0.0 if slide is None else ease_io(prog(t, lo(slide[0]), lo(slide[1]) + 0.3))
        g_ = ren.arquebus(pen, (560, 620), 2, 1900, 1, False); m = g_["muzzle"]; o = (1 - u) * 300; a = (m[0] + o, m[1] - o * 0.035)
        pen.poly([(a[0] + 40, a[1] - 15), (a[0] + 330, a[1] - 12), (a[0] + 40, a[1] + 15)], fill=ren.STEEL_H, outline=OUT, w=5); pen.poly([(a[0] - 60, a[1] - 17), (a[0] + 44, a[1] - 19), (a[0] + 44, a[1] + 19), (a[0] - 60, a[1] + 17)], fill=ren.DARKWOOD, outline=OUT, w=5)
    return f


def heart(x, y, r, at):
    def f(pen, t, D):
        u = prog(t, lo(at), lo(at) + 0.4)
        if u > 0: s = r * back_out(u); pen.poly([(x + s * math.sin(a) ** 3, y - s * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16) for a in [i * math.pi / 20 for i in range(40)]], fill=(200, 50, 50), outline=OUT, w=5)
    return f


def canvas(pen, t, D):
    """the painting on the museum wall: raised pikes against a burning sky (our own composition), perfectly still"""
    for i in range(12): y0 = 128 + i * 51; pen.poly([(428, y0), (1492, y0), (1492, y0 + 52), (428, y0 + 52)], fill=mix((206, 120, 80), (236, 206, 150), i / 11) if i < 8 else (140, 112, 70), outline=None)
    FM.block(pen, 0.0, 560, 600, 13, 5, 170, "coselete", 1, "side", pikes=False); _pikes(pen, 0.0, 560, 600, 13, 5, 170, "coselete", 1, 0.0)
    for y0, y1 in ((96, 124), (746, 774)): pen.poly([(396, y0), (1524, y0), (1524, y1), (396, y1)], fill=(196, 150, 70), outline=OUT, w=4)


# ------------------------------------------------------------------ real sources on screen (every text here was checked: 00_RESEARCH/fuentes.md)
def src(a, b, at, x1=1836, y=985):
    """source strip, bottom right: a = author and work, b = date / edition"""
    def f(pen, t, D):
        u = prog(t, lo(at), lo(at) + 0.35)
        if u <= 0: return
        fa, fb = F("BOOKOSBI.TTF", 29), F("BOOKOSI.TTF", 26); w_ = max(fa.getlength(a), fb.getlength(b)) / 2 + 130; k = int(240 * u); x0 = x1 - w_ + (1 - ease_out(u)) * 60
        pen.poly([(x0, y - 48), (x1, y - 48), (x1, y + 48), (x0, y + 48)], fill=(244, 234, 208, k), outline=INKC + (k,), w=3); pen.poly([(x0, y - 48), (x0 + 12, y - 48), (x0 + 12, y + 48), (x0, y + 48)], fill=(176, 40, 36, k), outline=None)
        for sg in (-1, 1): pen.poly([(x0 + 52, y - 16), (x0 + 52 + sg * 26, y - 22), (x0 + 52 + sg * 26, y + 14), (x0 + 52, y + 20)], fill=(252, 248, 232, k), outline=INKC + (k,), w=3)
        pen.text((x0 + 96, y - 19), a, fa, fill=PAPER, alpha=k, anchor="lm"); pen.text((x0 + 96, y + 20), b, fb, fill=(130, 70, 50), alpha=k, anchor="lm")
    return f


def cite(rows, size=62, y=470):
    """verbatim quotation: rows = [(line, word time)], each line inked when the voice reaches it"""
    def f(pen, t, D):
        if t < lo(rows[0][1]) - 0.35: return
        fnt = F("BOOKOSBI.TTF", size); w_ = max(fnt.getlength(r_[0]) for r_ in rows) / 4 + 100; h_ = len(rows) * size * 0.78 + 70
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
        ox, oy = P(0, 62 * s); r = 44 * s; pen.poly([(ox, oy - r), (ox + r * 1.5, oy), (ox, oy + r), (ox - r * 1.5, oy)], fill=(214, 176, 104), outline=OUT, w=3); pen.ellipse(ox, oy, r * 0.42, r * 0.42, fill=(150, 40, 34), outline=OUT, w=3); pen.text(P(0, hh - 108 * s), author, F("BOOKOSBI.TTF", 27 * s), fill=PAPER); pen.text(P(0, hh - 60 * s), year, F("BOOKOSB.TTF", 36 * s), fill=PAPER)
    return f
