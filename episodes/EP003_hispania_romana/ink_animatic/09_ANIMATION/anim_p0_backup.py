# -*- coding: utf-8 -*-
"""Historical Ink Animatic V1 — drawing library for EP003 (code-drawn, no AI images).

Look: hand-drawn ink line that "boils" (re-jitters 8x per second), flat tones, warm paper grain,
grayscale + sepia, one indigo accent. Rome = indigo, peoples of Hispania = sepia.
Pen draws on a 2x supersampled RGBA layer and is downscaled for anti-aliasing.
"""
import math, json, sys
from functools import lru_cache
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, SS, FPS = 1920, 1080, 2, 24
ROOT = Path(__file__).resolve().parent.parent          # ink_animatic/
EP = ROOT.parent                                         # EP003_hispania_romana/
NE = Path('D:/claude/unfolded-history-studio-v2/data/naturalearth')
FONTS = 'C:/Windows/Fonts/'

# ---- palette (01_MASTER_STYLE) -----------------------------------------------------------
INK = (41, 41, 41); CHAR = (80, 80, 80); STONE = (133, 133, 133); ASH = (183, 183, 183)
PAPER = (233, 229, 219); PAPER_HI = (243, 240, 233); SEPIA = (155, 128, 100); INDIGO = (89, 108, 135); NIGHT = (48, 59, 75)
SEPIA_D = (112, 90, 68); SEPIA_L = (196, 178, 152); INDIGO_D = (64, 79, 102); INDIGO_L = (150, 163, 182)
SKIN = (222, 200, 176); SKIN_SH = (196, 172, 148); WOOD = (92, 74, 58)


def mix(a, b, u): return tuple(int(x + (y - x) * u) for x, y in zip(a, b))
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def prog(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def back_out(x, s=1.6): x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def lerp(a, b, u): return a + (b - a) * u
def on_threes(t): return math.floor(t * 8) / 8.0          # limited animation: 8 drawings per second
def boil_of(t): return int(math.floor(t * 8)) % 3          # 3 line variants, cycling


@lru_cache(maxsize=64)
def font(name, size):
    f = ImageFont.truetype(FONTS + name, int(size))
    return f


def _h(x, y, b):  # small deterministic hash -> [-1, 1]
    v = math.sin(x * 12.9898 + y * 78.233 + b * 37.719) * 43758.5453
    return (v - math.floor(v)) * 2 - 1


class Pen:
    """Sketchy ink pen. amp = jitter in frame px; boil = which line variant."""
    def __init__(self, size=(W, H), boil=0, amp=1.2):
        self.w, self.h = size
        self.img = Image.new('RGBA', (size[0] * SS, size[1] * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img); self.boil = boil; self.amp = amp

    def j(self, p, k=1.0):
        if not self.amp: return p
        a = self.amp * k; qx, qy = round(p[0] / 6), round(p[1] / 6)
        return (p[0] + _h(qx, qy, self.boil) * a, p[1] + _h(qy, qx, self.boil + 5) * a)

    def S(self, p): return (p[0] * SS, p[1] * SS)

    def poly(self, pts, fill=None, outline=INK, w=3.0, jit=1.0):
        if len(pts) < 3: return
        P = [self.S(self.j(p, jit)) for p in pts]
        if fill is not None: self.d.polygon(P, fill=fill)
        if outline is not None and w > 0: self._stroke(P + [P[0]], outline, w)

    def line(self, pts, color=INK, w=3.0, jit=1.0, second=True):
        P = [self.S(self.j(p, jit)) for p in pts]
        self._stroke(P, color, w, second)

    def _stroke(self, P, color, w, second=True):
        ww = max(1, int(round(w * SS)))
        self.d.line(P, fill=color, width=ww, joint='curve')
        r = ww / 2
        if ww > 2:
            for q in (P[0], P[-1]): self.d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=color)
        if second and ww >= 3 and len(color) <= 4:  # faint second pass: hand-drawn feel
            c = tuple(color[:3]) + (int((color[3] if len(color) == 4 else 255) * .35),)
            o = SS * .9 * (1 if self.boil % 2 else -1)
            self.d.line([(x + o, y - o * .6) for x, y in P], fill=c, width=max(1, ww // 2), joint='curve')

    def ellipse(self, cx, cy, rx, ry, fill=None, outline=INK, w=3.0, n=28, rot=0.0, jit=1.0):
        c, s = math.cos(rot), math.sin(rot)
        pts = [(cx + rx * math.cos(a) * c - ry * math.sin(a) * s, cy + rx * math.cos(a) * s + ry * math.sin(a) * c)
               for a in (2 * math.pi * i / n for i in range(n))]
        self.poly(pts, fill, outline, w, jit)

    def capsule(self, a, b, r, fill, outline=INK, w=3.0):
        A, B = self.S(self.j(a)), self.S(self.j(b))
        if outline is not None:
            ww = int((2 * r + 2 * w) * SS); self.d.line([A, B], fill=outline, width=ww)
            for q in (A, B): self.d.ellipse([q[0] - ww / 2, q[1] - ww / 2, q[0] + ww / 2, q[1] + ww / 2], fill=outline)
        ww = int(2 * r * SS); self.d.line([A, B], fill=fill, width=ww)
        for q in (A, B): self.d.ellipse([q[0] - ww / 2, q[1] - ww / 2, q[0] + ww / 2, q[1] + ww / 2], fill=fill)

    def text(self, xy, s, fnt, fill=INK, anchor='mm', stroke=0, stroke_fill=PAPER):
        self.d.text(self.S(xy), s, font=fnt, fill=fill, anchor=anchor, stroke_width=int(stroke * SS), stroke_fill=stroke_fill)

    def result(self):
        return self.img.resize((self.w, self.h), Image.LANCZOS)


def comp(base, layer, alpha=1.0):
    """alpha-composite an RGBA layer over an RGB/RGBA PIL image, return RGB"""
    if alpha < 1.0:
        a = np.asarray(layer.getchannel('A'), np.float32) * alpha; layer = layer.copy(); layer.putalpha(Image.fromarray(a.astype(np.uint8)))
    out = base.convert('RGBA'); out.alpha_composite(layer); return out.convert('RGB')


# ---- paper ----------------------------------------------------------------------------------
@lru_cache(maxsize=8)
def paper(w=W, h=H, seed=3, tone=PAPER, vig=0.55):
    rng = np.random.default_rng(seed)
    low = cv2.resize(rng.random((h // 24 + 2, w // 24 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    low = cv2.GaussianBlur(low, (0, 0), 18) - .5
    fine = cv2.GaussianBlur(rng.random((h, w)).astype(np.float32), (0, 0), .7) - .5
    fib = cv2.GaussianBlur(rng.random((h // 2, w)).astype(np.float32), (0, 0), sigmaX=6, sigmaY=.6)
    fib = cv2.resize(fib, (w, h)) - .5
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = np.clip(((xx / w - .5) ** 2 * 1.3 + (yy / h - .5) ** 2 * 1.7 - .1) * 1.6, 0, 1) * vig
    base = np.array(tone, np.float32)[None, None]
    img = base * (1 - v[..., None] * .22) + (low * 16 + fine * 10 + fib * 6)[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def grain(arr, t, strength=5.0):
    """animated fine grain on a uint8 HxWx3 array (cheap: reuse 3 tiles)"""
    k = int(t * 8) % 3
    g = _grain_tiles()[k]
    return np.clip(arr.astype(np.int16) + g, 0, 255).astype(np.uint8)


@lru_cache(maxsize=1)
def _grain_tiles():
    rng = np.random.default_rng(9)
    return [(cv2.GaussianBlur(rng.random((H, W)).astype(np.float32), (0, 0), .6)[..., None] - .5).repeat(3, 2).astype(np.float32) * 9 for _ in range(3)]


# ---- hatching -------------------------------------------------------------------------------
def hatch(pen, poly, spacing=10, color=INK + (70,), w=1.2, angle=1.0):
    """diagonal hatching clipped to poly (works on the poly's bounding box only)"""
    P = [pen.S(p) for p in poly]; xs = [p[0] for p in P]; ys = [p[1] for p in P]
    x0, y0 = int(max(0, min(xs))) - 2, int(max(0, min(ys))) - 2; x1, y1 = int(min(pen.img.width, max(xs))) + 2, int(min(pen.img.height, max(ys))) + 2
    if x1 - x0 < 3 or y1 - y0 < 3: return
    bw, bh = x1 - x0, y1 - y0
    mask = Image.new('L', (bw, bh), 0); ImageDraw.Draw(mask).polygon([(x - x0, y - y0) for x, y in P], fill=255)
    lay = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); sp = spacing * SS; k = -bh * angle
    while k < bw:
        d.line([(k, bh), (k + bh * angle, 0)], fill=color, width=max(1, int(w * SS))); k += sp
    lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.getchannel('A')), np.asarray(mask))))
    pen.img.alpha_composite(lay, (x0, y0))


# ---- maps (real coastlines, Natural Earth) --------------------------------------------------
@lru_cache(maxsize=4)
def _features(name):
    return json.loads((NE / f'{name}.geojson').read_text(encoding='utf-8'))['features']


def _rings(geom):
    t, c = geom['type'], geom['coordinates']
    return [c] if t == 'Polygon' else list(c) if t == 'MultiPolygon' else [[c]] if t == 'LineString' else [[l] for l in c] if t == 'MultiLineString' else []


class MapView:
    """equirectangular, cos(midlat) corrected, bbox fitted to 16:9 world of size (ww, hh)"""
    def __init__(self, bbox, size=(3840, 2160), inset=0.045):
        self.ww, self.hh = size; lon0, lat0, lon1, lat1 = bbox
        k = math.cos(math.radians((lat0 + lat1) / 2)); w, h = (lon1 - lon0) * k, lat1 - lat0
        if w / h < self.ww / self.hh: e = (h * self.ww / self.hh - w) / k / 2; lon0, lon1 = lon0 - e, lon1 + e
        else: e = (w * self.hh / self.ww - h) / 2; lat0, lat1 = lat0 - e, lat1 + e
        self.bb = (lon0, lat0, lon1, lat1); self.inset = inset

    def f(self, lon, lat):  # -> world fraction (0..1) inside the paper sheet
        lon0, lat0, lon1, lat1 = self.bb; i = self.inset
        return (i + (1 - 2 * i) * (lon - lon0) / (lon1 - lon0), i + (1 - 2 * i) * (lat1 - lat) / (lat1 - lat0))

    def px(self, lon, lat):
        x, y = self.f(lon, lat); return (x * self.ww, y * self.hh)


def render_map(view, rivers=(), labels=(), seed=11, compass=True):
    """returns (RGB world image, land mask L) for the map-table device"""
    ww, hh = view.ww, view.hh; i = view.inset
    # wooden table + paper sheet with shadow
    rng = np.random.default_rng(seed)
    wood = np.array(WOOD, np.float32)[None, None] + (cv2.GaussianBlur(rng.random((hh // 4, ww)).astype(np.float32), (0, 0), sigmaX=40, sigmaY=1) - .5)[::1].repeat(4, 0)[:hh, :, None] * 40
    img = Image.fromarray(np.clip(wood, 0, 255).astype(np.uint8))
    x0, y0, x1, y1 = int(i * ww), int(i * hh), int((1 - i) * ww), int((1 - i) * hh)
    sh = Image.new('L', (ww, hh), 0); ImageDraw.Draw(sh).rectangle([x0 + 14, y0 + 22, x1 + 14, y1 + 22], fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(18)); img = Image.composite(Image.new('RGB', (ww, hh), (30, 24, 20)), img, sh)
    sheet = paper(x1 - x0, y1 - y0, seed=seed, vig=.35)
    # land mask
    lm = Image.new('L', (ww, hh), 0); dm = ImageDraw.Draw(lm)
    lon0, lat0, lon1, lat1 = view.bb
    for nm in ('ne_10m_land', 'ne_10m_minor_islands'):
        for ft in _features(nm):
            for poly in _rings(ft['geometry']):
                ring = poly[0]; xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
                if max(xs) < lon0 - 2 or min(xs) > lon1 + 2 or max(ys) < lat0 - 2 or min(ys) > lat1 + 2: continue
                dm.polygon([view.px(*p) for p in ring], fill=255)
                for hole in poly[1:]: dm.polygon([view.px(*p) for p in hole], fill=0)
    clip = Image.new('L', (ww, hh), 0); ImageDraw.Draw(clip).rectangle([x0, y0, x1, y1], fill=255)
    lm = Image.fromarray(np.minimum(np.asarray(lm), np.asarray(clip)))
    L = np.asarray(lm) > 127
    full = img.copy(); full.paste(sheet, (x0, y0))
    a = np.asarray(full).astype(np.float32)
    sea = ~L & (np.asarray(clip) > 0)
    a[sea] = a[sea] * .74 + np.array(mix(INDIGO_L, PAPER, .35), np.float32) * .26
    # sea hatch (horizontal ink lines, sparse) and coastal ripple
    yy = np.arange(hh)[:, None] % 26 < 2
    a[sea & yy] = a[sea & yy] * .88 + np.array(INDIGO, np.float32) * .12
    Lu = L.astype(np.uint8)
    for r, k in ((10, .5), (22, .25)):
        ring = cv2.morphologyEx(cv2.dilate(Lu, np.ones((r, r), np.uint8)), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
        ring &= sea; a[ring] = a[ring] * (1 - k) + np.array(INDIGO_D, np.float32) * k
    coast = cv2.morphologyEx(Lu, cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)) > 0
    a[coast] = np.array(INK, np.float32)
    full = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    pen = Pen((ww, hh), amp=0); d = pen  # map lines (static)
    if rivers:
        for ft in _features('ne_10m_rivers_lake_centerlines'):
            if ft['properties'].get('name') not in rivers: continue
            for poly in _rings(ft['geometry']):
                for ring in poly: d.line([view.px(*p) for p in ring], INDIGO_D + (200,), 3.2, second=False)
    full = comp(full, pen.result())
    if compass:
        c = compass_rose(300); full.paste(c, (int(x1 - 380), int(y1 - 380)), c)
    lab = Image.new('RGBA', (ww, hh)); ld = ImageDraw.Draw(lab)
    for lb in labels:
        x, y = view.px(lb['lon'], lb['lat']); f = font(lb.get('font', 'segoeuib.ttf'), lb.get('size', 46))
        txt = lb['text']
        if lb.get('spaced'): txt = ' '.join(txt)
        ld.text((x, y), txt, font=f, fill=lb.get('color', CHAR) + (lb.get('alpha', 220),), anchor='mm')
    full = comp(full, lab)
    return full, lm


def compass_rose(size=260):
    p = Pen((size, size), amp=0); c = size / 2
    for i in range(8):
        a = math.radians(i * 45); L = c * (.92 if i % 2 == 0 else .55); wd = c * (.11 if i % 2 == 0 else .08)
        tip = (c + math.sin(a) * L, c - math.cos(a) * L); l = (c + math.cos(a) * wd, c + math.sin(a) * wd); r = (c - math.cos(a) * wd, c - math.sin(a) * wd)
        p.poly([tip, l, (c, c)], fill=CHAR, outline=CHAR, w=1.5); p.poly([tip, r, (c, c)], fill=PAPER, outline=CHAR, w=1.5)
    p.ellipse(c, c, c * .5, c * .5, None, CHAR, 2); p.text((c, c * .08 + 4), 'N', font('segoeuib.ttf', size * .1), CHAR)
    return p.result()


# ---- camera -----------------------------------------------------------------------------------
class Cam:
    """view onto a world image: centre (cx, cy) in world fractions, s = fraction of world width shown"""
    def __init__(self, cx=.5, cy=.5, s=1.0): self.cx, self.cy, self.s = cx, cy, s

    def shoot(self, world):  # world: PIL RGB -> numpy HxWx3 (1920x1080)
        a = np.asarray(world); hh, ww = a.shape[:2]
        cw, ch = self.s * ww, self.s * hh
        x0, y0 = self.cx * ww - cw / 2, self.cy * hh - ch / 2
        M = np.array([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]], np.float32)
        interp = cv2.INTER_AREA if W / cw < .9 else cv2.INTER_LINEAR
        if interp == cv2.INTER_AREA:  # pre-shrink for clean downsampling, then warp
            f = W / cw; small = cv2.resize(a, (int(ww * f * 1.25), int(hh * f * 1.25)), interpolation=cv2.INTER_AREA)
            sc = small.shape[1] / ww; M2 = np.array([[W / cw / sc, 0, -x0 * W / cw], [0, H / ch / sc, -y0 * H / ch]], np.float32)
            return cv2.warpAffine(small, M2, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    def pt(self, fx, fy):  # world fraction -> screen px
        return ((fx - self.cx) / self.s * W + W / 2, (fy - self.cy) / self.s * H + H / 2)

    def mask(self, lm):
        return Cam.shoot(self, lm.convert('RGB'))[..., 0]


def cam_lerp(a, b, u):
    return Cam(lerp(a[0], b[0], u), lerp(a[1], b[1], u), math.exp(lerp(math.log(a[2]), math.log(b[2]), u)))


# ---- characters -------------------------------------------------------------------------------
# model space: ground y=0, head top y=-360. Shoulders at y=-226. Facing right (+x) by default.
CAST = {
    'legionary': dict(tunic=INDIGO, tunic_sh=INDIGO_D, mail=ASH, belt=SEPIA_D, helmet=STONE, crest=INK, shield=INDIGO, boss=SEPIA, hair=(70, 58, 48), cloak=None, legs=SKIN),
    'legionary_b': dict(tunic=NIGHT, tunic_sh=(36, 44, 56), mail=ASH, belt=SEPIA_D, helmet=STONE, crest=(30, 30, 30), shield=NIGHT, boss=ASH, hair=(50, 44, 40), cloak=None, legs=SKIN),
    'celtiberian': dict(tunic=SEPIA_L, tunic_sh=SEPIA, mail=None, belt=SEPIA_D, helmet=None, crest=None, shield=SEPIA_D, boss=INK, hair=(88, 66, 46), cloak=SEPIA, legs=STONE),
    'cesar': dict(tunic=ASH, tunic_sh=STONE, mail=None, belt=SEPIA_D, helmet=None, crest=None, shield=None, boss=None, hair=(52, 44, 38), cloak=INDIGO, legs=SKIN),
}


def pose(**k):
    p = dict(R=(36, -112), L=(-30, -116), mounted=False, rb=1, lb=-1, rhand='fist', lhand='fist', walk=None, bob=0.0, lean=0.0, tilt=0.0,
             brow=0.0, brow_in=0.0, eyes='open', gaze=(1, 0), mouth='line', age=0, pilum=False, shield=True, sword=False, silhouette=None)
    p.update(k); return p


def _ik(S, T, L1, L2, bend):
    dx, dy = T[0] - S[0], T[1] - S[1]; d = max(1e-3, math.hypot(dx, dy)); dm = min(d, L1 + L2 - .5); ux, uy = dx / d, dy / d
    a = (L1 * L1 - L2 * L2 + dm * dm) / (2 * dm); h = math.sqrt(max(0, L1 * L1 - a * a))
    E = (S[0] + ux * a - uy * h * bend, S[1] + uy * a + ux * h * bend); return E, (S[0] + ux * dm, S[1] + uy * dm)


def figure(pen, kind, x, ground, height, P, flip=False):
    """draw a character. height = on-screen px from ground to head top."""
    C = CAST[kind]; k = height / 360.0; sx = -1 if flip else 1; sil = P['silhouette']
    lean = math.radians(P['lean'])
    def F(mx, my):  # model -> screen (lean around hips)
        my = my - P['bob']
        if my < -120:
            ox, oy = mx, my + 120; mx = ox * math.cos(lean) - oy * math.sin(lean); my = ox * math.sin(lean) + oy * math.cos(lean) - 120
        return (x + sx * mx * k, ground + my * k)
    col = (lambda c: sil if sil else c)
    w = max(1.6, 3.2 * k * 1.25)
    # legs (IK, walk cycle on threes)
    feet = {'L': (-16, 0), 'R': (16, 0)}
    if P['walk'] is not None:
        ph = P['walk'] * math.pi; st = 34
        feet = {'L': (-6 + st * math.sin(ph), -max(0, math.cos(ph)) * 22), 'R': (6 - st * math.sin(ph), -max(0, -math.cos(ph)) * 22)}
    for side, hx in ((() if P['mounted'] else (('L', -12), ('R', 12)))):
        Hp = F(hx, -118); T = F(*feet[side]); Kn, Ft = _ik(Hp, T, 60 * k, 59 * k, -sx)
        pen.capsule(Hp, Kn, 11 * k, col(C['legs']), INK, w * .8); pen.capsule(Kn, Ft, 10 * k, col(C['legs']), INK, w * .8)
        if not sil and kind.startswith('legionary'):  # caligae straps
            for u in (.55, .78): q = (lerp(Kn[0], Ft[0], u), lerp(Kn[1], Ft[1], u)); pen.line([(q[0] - 9 * k, q[1]), (q[0] + 9 * k, q[1] - 3 * k)], SEPIA_D, 2.2 * k, second=False)
        pen.ellipse(Ft[0] + sx * 7 * k, Ft[1] - 4 * k, 15 * k, 7 * k, col(SEPIA_D if not kind == 'celtiberian' else INK), INK, w * .7)
    if P['mounted']:
        Hp = F(6, -118); Kn = F(46, -92); Ft = F(36, -30)
        pen.capsule(Hp, Kn, 12 * k, col(C['legs']), INK, w * .8); pen.capsule(Kn, Ft, 10 * k, col(C['legs']), INK, w * .8)
        pen.ellipse(Ft[0] + sx * 7 * k, Ft[1] - 4 * k, 15 * k, 7 * k, col(SEPIA_D), INK, w * .7)
    # back arm (shield arm = L)
    S_L, S_R = F(-30, -224), F(30, -224)
    def arm(S, tgt, bend, hand, front):
        T = F(*tgt); E, Wr = _ik(S, T, 64 * k, 60 * k, bend * sx)
        sleeve = col(C['tunic']); fore = col(SKIN)
        pen.capsule(S, E, 12 * k, sleeve, INK, w * .8); pen.capsule(E, Wr, 9.5 * k, fore, INK, w * .8)
        pen.ellipse(Wr[0], Wr[1], 11 * k, 10.5 * k, col(SKIN), INK, w * .7)
        if hand == 'point':
            d = (Wr[0] - E[0], Wr[1] - E[1]); n = math.hypot(*d) or 1; tip = (Wr[0] + d[0] / n * 20 * k, Wr[1] + d[1] / n * 20 * k)
            pen.capsule(Wr, tip, 3.6 * k, col(SKIN), INK, w * .5)
        return E, Wr
    E_L, W_L = arm(S_L, P['L'], P['lb'], P['lhand'], False)
    # body: tunic skirt, torso
    tun = [F(-36, -228), F(36, -228), F(40, -150), F(46, -92), F(-46, -92), F(-40, -150)]
    pen.poly(tun, col(C['tunic']), INK, w)
    if not sil: pen.poly([F(10, -226), F(36, -228), F(40, -150), F(46, -92), F(22, -92)], C['tunic_sh'] + (160,), None, 0)
    if C['mail'] and not sil:
        m = [F(-38, -226), F(38, -226), F(41, -128), F(-41, -128)]; pen.poly(m, C['mail'], INK, w * .9); hatch(pen, m, spacing=7 * max(.6, k * 1.4), color=CHAR + (90,), w=1)
        for i in range(3): pen.line([F(-40, -138 + i * 0), F(40, -138)], INK, 1.2 * k, second=False)
    if C['cloak']:
        if kind == 'celtiberian':
            pen.poly([F(-44, -232), F(42, -232), F(54, -128), F(10, -110), F(-56, -122)], col(C['cloak']), INK, w)
            if not sil:
                for i in range(3): pen.line([F(-30 + i * 22, -220), F(-34 + i * 26, -128)], SEPIA_D, 1.6 * k, second=False)
        else:  # paludamentum over the back shoulder
            pen.poly([F(-38, -236), F(-6, -232), F(-30, -96), F(-62, -110)], col(C['cloak']), INK, w)
    pen.poly([F(-41, -134), F(41, -134), F(41, -120), F(-41, -120)], col(C['belt']), INK, w * .7)
    # shield on the back arm
    if C['shield'] and P['shield']:
        cx, cy = W_L[0] + sx * 6 * k, W_L[1] - 18 * k
        if kind.startswith('legionary'):
            pen.ellipse(cx, cy, 34 * k, 62 * k, col(C['shield']), INK, w)
            if not sil:
                pen.ellipse(cx, cy, 26 * k, 54 * k, None, mix(C['shield'], PAPER, .35), 2.2 * k)
                pen.line([(cx, cy - 52 * k), (cx, cy + 52 * k)], mix(C['shield'], INK, .3), 3 * k, second=False)
                pen.ellipse(cx, cy, 10 * k, 12 * k, C['boss'], INK, w * .7)
        else:
            pen.ellipse(cx, cy, 40 * k, 40 * k, col(C['shield']), INK, w)
            if not sil: pen.ellipse(cx, cy, 26 * k, 26 * k, None, SEPIA_L, 2.2 * k); pen.ellipse(cx, cy, 8 * k, 8 * k, INK, INK, 1)
    # neck + head
    pen.capsule(F(0, -230), F(0, -248), 10 * k, col(SKIN), INK, w * .7)
    head(pen, C, P, F, k, w, kind, sil, sx)
    # front arm with weapon
    E_R, W_R = arm(S_R, P['R'], P['rb'], P['rhand'], True)
    if P['pilum'] and C['shield'] is not None:
        d = (sx * .18, -1); L1, L2 = 150 * k, 70 * k
        a = (W_R[0] - d[0] * L2, W_R[1] - d[1] * L2 * -1 + 60 * k); b = (W_R[0] + d[0] * L1, W_R[1] + d[1] * L1)
        pen.line([(W_R[0] - sx * 10 * k, W_R[1] + 90 * k), b], SEPIA_D if not sil else sil, 5 * k)
        pen.poly([b, (b[0] - 5 * k, b[1] + 26 * k), (b[0] + 5 * k, b[1] + 26 * k)], col(STONE), INK, 1.6 * k)
    if P['sword']:
        pen.line([W_R, (W_R[0] + sx * 18 * k, W_R[1] - 52 * k)], STONE if not sil else sil, 6 * k)
    return {'head': F(0, -300), 'hand_R': W_R}


def head(pen, C, P, F, k, w, kind, sil, sx):
    tilt = P['tilt']; c0 = F(0, -300)
    def Hd(mx, my):  # head-local (centre 0,-300) with tilt
        a = math.radians(tilt) * sx; ox, oy = mx * sx * k, (my + 300) * k
        return (c0[0] + ox * math.cos(a) - oy * math.sin(a), c0[1] + ox * math.sin(a) + oy * math.cos(a))
    def E(cx, cy, rx, ry, fill, outline=INK, ww=None):
        q = Hd(cx, cy); pen.ellipse(q[0], q[1], rx * k, ry * k, fill, outline, ww if ww is not None else w)
    fill = sil if sil else SKIN
    # hair behind (celtiberian braid)
    if kind == 'celtiberian' and not sil:
        pen.capsule(Hd(-40, -296), Hd(-46, -240), 9 * k, C['hair'], INK, w * .6)
    E(4, -300, 50, 58, fill)
    if not sil:
        pen.poly([Hd(18, -258), Hd(40, -270), Hd(48, -300), Hd(42, -262)], SKIN_SH + (150,), None, 0)
        E(-30, -300, 9, 12, SKIN, INK, w * .6)  # ear
        age = P['age']
        ex = 26; ey = -306
        # eyes
        if P['eyes'] == 'closed':
            for exx in (ex, ex - 30): pen.line([Hd(exx - 8, ey + 2), Hd(exx, ey + 5), Hd(exx + 7, ey + 2)], INK, 2.6 * k)
        else:
            ry = 9 if P['eyes'] != 'wide' else 12
            g = P['gaze']
            for exx, sc in ((ex, 1.0), (ex - 30, .82)):
                q = Hd(exx + g[0] * 3, ey + g[1] * 3); pen.ellipse(q[0], q[1], 5.2 * k * sc, (ry * .62 if P['eyes'] != 'half' else 3) * k * sc, INK, None, 0)
                pen.ellipse(q[0] + 1.6 * k, q[1] - 2 * k, 1.6 * k * sc, 1.6 * k * sc, PAPER_HI, None, 0)
                if P['eyes'] == 'half': pen.line([Hd(exx - 9 * sc, ey - 3), Hd(exx + 8 * sc, ey - 3)], INK, 2.4 * k)
        # brow
        b = P['brow'] * 6; bi = P['brow_in'] * 6
        bcol = C['hair'] if age < 2 else ASH
        pen.line([Hd(ex - 12, ey - 16 - b + bi), Hd(ex + 10, ey - 18 - b - bi * .3)], bcol, 4.2 * k)
        pen.line([Hd(ex - 40, ey - 16 - b - bi * .3), Hd(ex - 21, ey - 16 - b + bi)], bcol, 3.6 * k)
        # nose
        pen.line([Hd(40, -300), Hd(50, -284), Hd(41, -280)], INK, 2.6 * k)
        # beard by age
        if age >= 1 or kind == 'celtiberian':
            bc = C['hair'] if age < 1 else (STONE if age == 1 else (206, 204, 198))
            pts = [Hd(-24, -286), Hd(-18, -258), Hd(6, -244), Hd(34, -250), Hd(48, -268), Hd(46, -280), Hd(38, -262), Hd(16, -258), Hd(0, -266), Hd(-12, -284)]
            pen.poly(pts, bc, INK, w * .6)
        if age >= 1:
            pen.line([Hd(10, -326), Hd(30, -330)], mix(SKIN, INK, .4), 1.6 * k, second=False)
            if age >= 2: pen.line([Hd(8, -316), Hd(18, -312)], mix(SKIN, INK, .4), 1.4 * k, second=False)
        # mouth
        m = P['mouth']; mx, my = 30, -272
        if m == 'open': E(mx, my, 7, 6, (70, 40, 36), INK, 1.6 * k)
        elif m == 'frown': pen.line([Hd(mx - 9, my + 3), Hd(mx, my - 1), Hd(mx + 8, my + 3)], INK, 2.6 * k)
        elif m == 'grit': pen.poly([Hd(mx - 10, my - 3), Hd(mx + 9, my - 3), Hd(mx + 9, my + 3), Hd(mx - 10, my + 3)], PAPER_HI, INK, 1.8 * k)
        elif m == 'smile': pen.line([Hd(mx - 9, my - 2), Hd(mx, my + 3), Hd(mx + 9, my - 2)], INK, 2.6 * k)
        else: pen.line([Hd(mx - 8, my), Hd(mx + 8, my)], INK, 2.6 * k)
    # headgear
    hc = sil if sil else C.get('helmet')
    if kind.startswith('legionary'):
        pen.poly([Hd(-50, -306), Hd(-46, -340), Hd(-22, -362), Hd(10, -366), Hd(38, -356), Hd(54, -330), Hd(54, -312), Hd(-50, -306)], hc, INK, w)
        pen.poly([Hd(-50, -308), Hd(-64, -296), Hd(-58, -290), Hd(-44, -302)], hc, INK, w * .7)  # neck guard
        pen.poly([Hd(-34, -310), Hd(-12, -310), Hd(-14, -270), Hd(-30, -266)], hc, INK, w * .7)      # cheek guard
        pen.ellipse(*Hd(4, -372), 7 * k, 8 * k, sil if sil else C['crest'], INK, w * .6)          # crest knob
        if not sil: pen.line([Hd(-44, -312), Hd(52, -316)], mix(STONE, PAPER, .45), 2 * k, second=False)
    elif kind == 'cesar':
        pen.poly([Hd(-46, -320), Hd(-30, -352), Hd(8, -360), Hd(44, -346), Hd(52, -326), Hd(30, -340), Hd(-10, -340)], sil if sil else C['hair'], INK, w * .7)
    elif kind == 'celtiberian':
        pen.poly([Hd(-50, -306), Hd(-44, -346), Hd(-8, -364), Hd(36, -356), Hd(54, -330), Hd(30, -342), Hd(-6, -342), Hd(-36, -318)], sil if sil else C['hair'], INK, w * .7)


def horse(pen, x, ground, height, phase=0.0, color=ASH, flip=False):
    """side-view horse facing right; height = withers height (px). returns saddle point."""
    k = height / 160.0; sx = -1 if flip else 1
    def F(mx, my): return (x + sx * mx * k, ground + my * k)
    ph = phase * math.pi; dark = mix(color, INK, .18)
    legs = ((-80, 0, dark), (54, .5, dark), (-62, .5, color), (72, 0, color))
    def leg(hx, off, c):
        a = math.sin(ph + off * math.pi) * 16; lift = max(0, math.cos(ph + off * math.pi)) * 12
        top = F(hx, -108); kn = F(hx + a * .7, -56 - lift * .5); hoof = F(hx + a, -4 - lift)
        pen.capsule(top, kn, 9 * k, c, INK, 2.6 * k); pen.capsule(kn, hoof, 6.5 * k, c, INK, 2.6 * k)
        pen.poly([(hoof[0] - 7 * k, hoof[1] - 4 * k), (hoof[0] + 8 * k, hoof[1] - 4 * k), (hoof[0] + 9 * k, hoof[1] + 5 * k), (hoof[0] - 8 * k, hoof[1] + 5 * k)], INK, INK, 1)
    for hx, off, c in legs[:2]: leg(hx, off, c)
    body = [(-110, -128), (-104, -160), (-70, -176), (0, -170), (56, -168), (80, -184), (96, -222), (112, -246), (132, -252), (150, -238),
            (170, -214), (166, -202), (146, -204), (128, -216), (116, -194), (104, -150), (88, -112), (40, -98), (-40, -98), (-90, -106)]
    pen.poly([F(*p) for p in body], color, INK, 3.2 * k * 1.2)
    pen.poly([F(*p) for p in ((80, -184), (98, -230), (116, -254), (108, -246), (92, -222), (72, -180))], INK, INK, 1.5)
    pen.line([F(-108, -146), F(-128, -112), F(-122, -66)], INK, 7 * k)
    pen.ellipse(*F(140, -234), 3.2 * k, 3.2 * k, INK, None, 0)
    pen.line([F(154, -212), F(112, -192), F(60, -178)], SEPIA_D, 2.4 * k, second=False)  # rein
    for hx, off, c in legs[2:]: leg(hx, off, c)
    pen.poly([F(-30, -164), F(30, -164), F(34, -142), F(-34, -142)], INDIGO_D, INK, 2.2 * k)  # saddle cloth
    return F(0, -158)


# ---- props ----------------------------------------------------------------------------------
def seal(pen, cx, cy, r, text, fill=INDIGO, alpha=255, rot=0.0, fsize=None):
    pts = []
    for i in range(30):
        a = 2 * math.pi * i / 30 + rot; rr = r * (1 + .06 * math.sin(i * 2.3))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    pen.poly(pts, fill + (alpha,), INK + (alpha,), 3)
    pen.ellipse(cx, cy, r * .74, r * .74, None, mix(fill, PAPER, .5) + (alpha,), 3)
    pen.text((cx, cy), text, font('georgiab.ttf', fsize or r * .7), PAPER_HI + (alpha,))


def token(pen, cx, cy, s, fill=INDIGO):
    pen.poly([(cx - 28 * s, cy - 18 * s), (cx + 28 * s, cy - 18 * s), (cx + 28 * s, cy + 18 * s), (cx - 28 * s, cy + 18 * s)], fill, INK, 3)
    pen.poly([(cx - 28 * s, cy - 18 * s), (cx + 28 * s, cy - 18 * s), (cx + 20 * s, cy - 30 * s), (cx - 20 * s, cy - 30 * s)], mix(fill, PAPER, .35), INK, 3)
    pen.line([(cx - 10 * s, cy - 2 * s), (cx, cy + 8 * s), (cx + 10 * s, cy - 2 * s)], PAPER_HI, 3 * s)


def mountains(pen, y, amp, color, seed, n=9, w=W, jag=1.0):
    pts = [(-40, H + 40)]
    for i in range(n + 1):
        x = -40 + (w + 80) * i / n; r = _h(i, seed, 0)
        pts.append((x, y - amp * (.5 + .5 * abs(math.sin(i * 1.7 + seed))) * (1 + .3 * r * jag)))
    pts.append((w + 40, H + 40)); pen.poly(pts, color, INK, 3)
    return pts


def label_card(pen, cx, cy, text, size=46, alpha=255, fill=PAPER_HI, ink=INK):
    f = font('segoeuib.ttf', size); bw = f.getlength(text) + size * 1.1; bh = size * 1.55
    pen.poly([(cx - bw / 2, cy - bh / 2), (cx + bw / 2, cy - bh / 2), (cx + bw / 2, cy + bh / 2), (cx - bw / 2, cy + bh / 2)], fill + (alpha,), ink + (alpha,), 3)
    pen.text((cx, cy + 2), text, f, ink + (alpha,))


def date_card(pen, x, y, text, size=52, alpha=255, accent=INDIGO):
    """left-aligned date/place card with an accent bar (top-left safe area)"""
    f = font('segoeuib.ttf', size); bw = f.getlength(text) + size * 1.0; bh = size * 1.55
    pen.poly([(x, y), (x + bw, y), (x + bw, y + bh), (x, y + bh)], PAPER_HI + (int(alpha * .94),), INK + (alpha,), 3)
    pen.poly([(x, y), (x + 12, y), (x + 12, y + bh), (x, y + bh)], accent + (alpha,), None, 0)
    pen.text((x + 12 + size * .45, y + bh / 2 + 2), text, f, INK + (alpha,), anchor='lm')
