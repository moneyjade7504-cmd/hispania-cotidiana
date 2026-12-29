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
# model space: ground y=0, head top y=-360, shoulders y=-226. Facing right (+x) by default.
# Attribute-based cast: body (mail | plain | cuirass | toga), helm (montefortino | crested | cone | None),
# hair style (short | long | bald | curly | braid | hood), beard (None | short | full), shield (scutum | caetra | round | None).
def _c(**k):
    base = dict(tunic=ASH, tunic_sh=STONE, body='plain', mail=ASH, cuirass=None, toga=None, stripe=None, belt=SEPIA_D,
                helm=None, helmet=STONE, crest=INK, hair=(70, 58, 48), hairstyle='short', beard=None, shield=None, shield_col=INDIGO,
                boss=SEPIA, cloak=None, cloak_style='back', legs=SKIN, shoes=SEPIA_D, skin=SKIN, weapon=None)
    base.update(k); return base

CAST = {
    'legionary': _c(tunic=INDIGO, tunic_sh=INDIGO_D, body='mail', helm='montefortino', shield='scutum', shield_col=INDIGO, weapon='pilum'),
    'legionary_b': _c(tunic=NIGHT, tunic_sh=(36, 44, 56), body='mail', helm='montefortino', crest=(30, 30, 30), shield='scutum', shield_col=NIGHT, boss=ASH, hair=(50, 44, 40)),
    'officer': _c(tunic=INDIGO, tunic_sh=INDIGO_D, body='cuirass', cuirass=ASH, helm='crested', crest=INDIGO_D, cloak=INDIGO, shield=None),
    'general': _c(tunic=INDIGO, tunic_sh=INDIGO_D, body='cuirass', cuirass=mix(ASH, SEPIA_L, .3), cloak=INDIGO, hairstyle='short'),
    'general_old': _c(tunic=INDIGO, tunic_sh=INDIGO_D, body='cuirass', cuirass=mix(ASH, SEPIA_L, .3), cloak=INDIGO, hairstyle='bald', hair=STONE),
    'cesar': _c(tunic=ASH, tunic_sh=STONE, body='cuirass', cuirass=mix(ASH, SEPIA_L, .3), cloak=INDIGO, hair=(52, 44, 38)),
    'pompeian': _c(tunic=NIGHT, tunic_sh=(36, 44, 56), body='cuirass', cuirass=STONE, cloak=NIGHT, hair=(60, 50, 42), beard='short'),
    'senator': _c(tunic=PAPER_HI, tunic_sh=ASH, body='toga', toga=mix(PAPER_HI, ASH, .3), stripe=INDIGO, hairstyle='short', hair=STONE, legs=SKIN),
    'senator_bald': _c(tunic=PAPER_HI, tunic_sh=ASH, body='toga', toga=mix(PAPER_HI, ASH, .3), stripe=INDIGO, hairstyle='bald', hair=STONE),
    'celtiberian': _c(tunic=SEPIA_L, tunic_sh=SEPIA, hair=(88, 66, 46), hairstyle='braid', beard='full', shield='caetra', shield_col=SEPIA_D, boss=INK, cloak=SEPIA, cloak_style='sagum', legs=STONE, shoes=INK, weapon='falcata'),
    'iberian': _c(tunic=PAPER_HI, tunic_sh=SEPIA_L, hair=(60, 46, 36), hairstyle='curly', beard=None, shield='caetra', shield_col=SEPIA, boss=INK, legs=SKIN, weapon='falcata'),
    'lusitanian': _c(tunic=SEPIA, tunic_sh=SEPIA_D, hair=(50, 38, 30), hairstyle='long', beard='full', shield='caetra', shield_col=SEPIA_D, cloak=SEPIA_D, cloak_style='sagum', legs=SEPIA_L, weapon='spear'),
    'viriato': _c(tunic=SEPIA_L, tunic_sh=SEPIA, hair=(46, 36, 30), hairstyle='curly', beard='full', cloak=SEPIA_D, cloak_style='sagum', legs=SEPIA_L, shoes=INK, weapon='crook'),
    'cantabrian': _c(tunic=mix(SEPIA_D, INK, .2), tunic_sh=INK, hair=(40, 32, 26), hairstyle='long', beard='full', shield='round', shield_col=SEPIA_D, boss=STONE, cloak=mix(SEPIA, STONE, .4), cloak_style='sagum', legs=STONE, weapon='spear'),
    'carthaginian': _c(tunic=CHAR, tunic_sh=INK, body='plain', helm='cone', helmet=SEPIA, hair=(30, 26, 24), beard='full', shield='round', shield_col=CHAR, boss=SEPIA, legs=SKIN, weapon='spear'),
    'hannibal': _c(tunic=CHAR, tunic_sh=INK, body='cuirass', cuirass=SEPIA, hair=(30, 26, 24), hairstyle='curly', beard='full', cloak=mix(CHAR, SEPIA, .3)),
    'peasant': _c(tunic=SEPIA_L, tunic_sh=SEPIA, hair=(70, 56, 44), hairstyle='short', beard='short', legs=SKIN),
    'civilian_f': _c(tunic=mix(SEPIA_L, PAPER_HI, .4), tunic_sh=SEPIA_L, hair=(60, 44, 34), hairstyle='long', legs=SEPIA_L, cloak=SEPIA, cloak_style='sagum'),
    'emperor': _c(tunic=INDIGO, tunic_sh=INDIGO_D, body='cuirass', cuirass=mix(ASH, SEPIA_L, .45), cloak=INDIGO_D, hair=(80, 66, 50), hairstyle='short'),
}


def pose(**k):
    p = dict(R=(36, -112), L=(-30, -116), mounted=False, rb=1, lb=-1, rhand='fist', lhand='fist', walk=None, bob=0.0, lean=0.0, tilt=0.0,
             brow=0.0, brow_in=0.0, eyes='open', gaze=(1, 0), mouth='line', age=0, pilum=None, shield=True, sword=False, silhouette=None,
             tool=None, sit=False, kneel=False, prop=None)
    p.update(k); return p


def _ik(S, T, L1, L2, bend):
    dx, dy = T[0] - S[0], T[1] - S[1]; d = max(1e-3, math.hypot(dx, dy)); dm = min(d, L1 + L2 - .5); ux, uy = dx / d, dy / d
    a = (L1 * L1 - L2 * L2 + dm * dm) / (2 * dm); h = math.sqrt(max(0, L1 * L1 - a * a))
    E = (S[0] + ux * a - uy * h * bend, S[1] + uy * a + ux * h * bend); return E, (S[0] + ux * dm, S[1] + uy * dm)


# action presets -> arm targets (model coords) ; animate with phase u in [0,1)
def act(name, u=0.0, **k):
    s = math.sin(u * 2 * math.pi)
    A = {
        'stand': dict(), 'point': dict(R=(150, -246), rhand='point'), 'point_up': dict(R=(110, -330), rhand='point'),
        'raise': dict(R=(60, -360), rhand='fist'), 'cheer': dict(R=(50, -360 + 30 * s), L=(-40, -350 - 30 * s), shield=False),
        'argue': dict(R=(110 + 30 * s, -220 - 40 * s), rhand='open', L=(-20, -170)), 'gesture': dict(R=(120, -190 + 25 * s), rhand='open'),
        'shield_up': dict(L=(30, -230), R=(40, -150)), 'throw': dict(R=(-20 + 160 * max(0, s), -330 + 60 * max(0, s)), pilum=True),
        'hammer': dict(R=(60 + 50 * s, -260 + 120 * s), tool='hammer', shield=False), 'dig': dict(R=(80, -150 + 70 * s), L=(40, -190 + 70 * s), tool='pick', shield=False, lean=10),
        'hoe': dict(R=(90, -140 + 60 * s), L=(50, -170 + 60 * s), tool='hoe', shield=False, lean=12), 'scroll': dict(R=(90, -200), L=(-10, -200), prop='scroll', shield=False),
        'bound': dict(R=(-20, -140), L=(-40, -140), shield=False), 'hands_head': dict(R=(40, -300), L=(-10, -300), rhand='open', lhand='open', shield=False),
        'offer': dict(R=(120, -170), rhand='open', shield=False), 'coins': dict(R=(110, -170), prop='bag', shield=False), 'sick': dict(R=(20, -200), L=(-20, -190), lean=-6, eyes='half', mouth='frown', shield=False),
        'crook': dict(R=(60, -200), shield=False), 'sword_up': dict(R=(80, -300), sword=True), 'sword_low': dict(R=(90, -180), sword=True), 'rest': dict(),
    }[name]
    p = dict(A); p.update(k); return pose(**p)


def figure(pen, kind, x, ground, height, P, flip=False):
    """draw a character. height = on-screen px from ground to head top."""
    C = CAST[kind]; k = height / 360.0; sx = -1 if flip else 1; sil = P['silhouette']
    lean = math.radians(P['lean'])
    def F(mx, my):
        my = my - P['bob']
        if P['sit'] and my > -120: pass
        if my < -120:
            ox, oy = mx, my + 120; mx = ox * math.cos(lean) - oy * math.sin(lean); my = ox * math.sin(lean) + oy * math.cos(lean) - 120
        if P['sit'] or P['kneel']: my += 50
        return (x + sx * mx * k, ground + my * k)
    col = (lambda c: sil if sil else c)
    w = max(1.6, 3.2 * k * 1.25)
    # cloak behind body
    if C['cloak'] and C['cloak_style'] == 'back':
        pen.poly([F(-40, -238), F(-4, -234), F(-26, -70 if not P['mounted'] else -110), F(-72, -86 if not P['mounted'] else -120)], col(C['cloak']), INK, w)
    # legs
    if P['mounted']:
        Hp = F(6, -118); Kn = F(46, -92); Ft = F(36, -30)
        pen.capsule(Hp, Kn, 12 * k, col(C['legs']), INK, w * .8); pen.capsule(Kn, Ft, 10 * k, col(C['legs']), INK, w * .8)
        pen.ellipse(Ft[0] + sx * 7 * k, Ft[1] - 4 * k, 15 * k, 7 * k, col(C['shoes']), INK, w * .7)
    else:
        feet = {'L': (-16, 0), 'R': (16, 0)}
        if P['walk'] is not None:
            ph = P['walk'] * math.pi; st = 34
            feet = {'L': (-6 + st * math.sin(ph), -max(0, math.cos(ph)) * 22), 'R': (6 - st * math.sin(ph), -max(0, -math.cos(ph)) * 22)}
        if P['sit']: feet = {'L': (40, 50), 'R': (56, 50)}
        if P['kneel']: feet = {'L': (-40, 50), 'R': (50, 50)}
        for side, hx in (('L', -12), ('R', 12)):
            Hp = F(hx, -118); T = (x + sx * feet[side][0] * k, ground + feet[side][1] * k - P['bob'] * k) if (P['sit'] or P['kneel']) else F(*feet[side])
            if P['sit'] or P['kneel']: T = (x + sx * feet[side][0] * k, ground)
            Kn, Ft = _ik(Hp, T, 60 * k, 59 * k, -sx if not P['sit'] else sx)
            pen.capsule(Hp, Kn, 11 * k, col(C['legs']), INK, w * .8); pen.capsule(Kn, Ft, 10 * k, col(C['legs']), INK, w * .8)
            if not sil and C['body'] in ('mail', 'cuirass') and C['legs'] == SKIN:
                for u in (.55, .78): q = (lerp(Kn[0], Ft[0], u), lerp(Kn[1], Ft[1], u)); pen.line([(q[0] - 9 * k, q[1]), (q[0] + 9 * k, q[1] - 3 * k)], SEPIA_D, 2.2 * k, second=False)
            pen.ellipse(Ft[0] + sx * 7 * k, Ft[1] - 4 * k, 15 * k, 7 * k, col(C['shoes']), INK, w * .7)
    S_L, S_R = F(-30, -224), F(30, -224)
    def arm(S, tgt, bend, hand):
        T = F(*tgt); E, Wr = _ik(S, T, 64 * k, 60 * k, bend * sx)
        sleeve = col(C['tunic'] if C['body'] != 'toga' else C['toga'])
        pen.capsule(S, E, 12 * k, sleeve, INK, w * .8); pen.capsule(E, Wr, 9.5 * k, col(C['skin']), INK, w * .8)
        pen.ellipse(Wr[0], Wr[1], 11 * k, 10.5 * k, col(C['skin']), INK, w * .7)
        if hand == 'point':
            d = (Wr[0] - E[0], Wr[1] - E[1]); n = math.hypot(*d) or 1; tip = (Wr[0] + d[0] / n * 20 * k, Wr[1] + d[1] / n * 20 * k)
            pen.capsule(Wr, tip, 3.6 * k, col(C['skin']), INK, w * .5)
        elif hand == 'open':
            d = (Wr[0] - E[0], Wr[1] - E[1]); n = math.hypot(*d) or 1
            pen.ellipse(Wr[0] + d[0] / n * 10 * k, Wr[1] + d[1] / n * 10 * k, 12 * k, 8 * k, col(C['skin']), INK, w * .6)
        return E, Wr
    E_L, W_L = arm(S_L, P['L'], P['lb'], P['lhand'])
    # torso
    if C['body'] == 'toga':
        pen.poly([F(-38, -228), F(38, -228), F(46, -100), F(52, -8), F(-52, -8), F(-46, -100)], col(C['toga']), INK, w)
        if not sil:
            pen.poly([F(-36, -226), F(20, -226), F(46, -120), F(30, -110)], mix(C['toga'], STONE, .25), INK, w * .6)
            pen.line([F(-34, -224), F(40, -112)], C['stripe'], 5 * k, second=False)
            for i in range(3): pen.line([F(-30 + i * 22, -100), F(-36 + i * 24, -14)], STONE, 1.6 * k, second=False)
    else:
        tun = [F(-36, -228), F(36, -228), F(40, -150), F(46, -92), F(-46, -92), F(-40, -150)]
        pen.poly(tun, col(C['tunic']), INK, w)
        if not sil: pen.poly([F(10, -226), F(36, -228), F(40, -150), F(46, -92), F(22, -92)], C['tunic_sh'] + (160,), None, 0)
        if C['body'] == 'mail' and not sil:
            m = [F(-38, -226), F(38, -226), F(41, -128), F(-41, -128)]; pen.poly(m, C['mail'], INK, w * .9); hatch(pen, m, spacing=7 * max(.6, k * 1.4), color=CHAR + (90,), w=1)
        if C['body'] == 'cuirass' and not sil:
            m = [F(-38, -228), F(38, -228), F(42, -150), F(36, -126), F(-36, -126), F(-42, -150)]; pen.poly(m, C['cuirass'], INK, w * .9)
            pen.line([F(-20, -196), F(-4, -186), F(-4, -150)], mix(C['cuirass'], INK, .35), 2 * k, second=False); pen.line([F(20, -196), F(4, -186)], mix(C['cuirass'], INK, .35), 2 * k, second=False)
            for i in range(5): pen.poly([F(-40 + i * 16, -126), F(-28 + i * 16, -126), F(-28 + i * 16, -100), F(-40 + i * 16, -100)], mix(C['cuirass'], SEPIA, .4), INK, 1.4 * k)
        if C['cloak'] and C['cloak_style'] == 'sagum':
            pen.poly([F(-44, -232), F(42, -232), F(54, -150), F(10, -132), F(-56, -142)], col(C['cloak']), INK, w)
            if not sil:
                for i in range(3): pen.line([F(-30 + i * 22, -220), F(-34 + i * 26, -146)], mix(C['cloak'], INK, .3), 1.6 * k, second=False)
                pen.ellipse(*F(30, -226), 6 * k, 6 * k, SEPIA_L, INK, 1.4 * k)
        pen.poly([F(-41, -134), F(41, -134), F(41, -120), F(-41, -120)], col(C['belt']), INK, w * .7)
    # shield
    if C['shield'] and P['shield']:
        cx, cy = W_L[0] + sx * 6 * k, W_L[1] - 18 * k
        if C['shield'] == 'scutum':
            pen.ellipse(cx, cy, 34 * k, 62 * k, col(C['shield_col']), INK, w)
            if not sil:
                pen.ellipse(cx, cy, 26 * k, 54 * k, None, mix(C['shield_col'], PAPER, .35), 2.2 * k)
                pen.line([(cx, cy - 52 * k), (cx, cy + 52 * k)], mix(C['shield_col'], INK, .3), 3 * k, second=False); pen.ellipse(cx, cy, 10 * k, 12 * k, C['boss'], INK, w * .7)
        else:
            r = 40 if C['shield'] == 'caetra' else 50
            pen.ellipse(cx, cy, r * k, r * k, col(C['shield_col']), INK, w)
            if not sil: pen.ellipse(cx, cy, r * .65 * k, r * .65 * k, None, mix(C['shield_col'], PAPER, .4), 2.2 * k); pen.ellipse(cx, cy, 8 * k, 8 * k, C['boss'], INK, 1)
    pen.capsule(F(0, -230), F(0, -248), 10 * k, col(C['skin']), INK, w * .7)
    head(pen, C, P, F, k, w, kind, sil, sx)
    E_R, W_R = arm(S_R, P['R'], P['rb'], P['rhand'])
    # weapons / tools in the front hand
    wc = sil if sil else SEPIA_D
    pil = P['pilum'] if P['pilum'] is not None else (C['weapon'] in ('pilum', 'spear') and not P['tool'] and not P['sword'] and P['prop'] is None)
    if pil:
        b = (W_R[0] + sx * 27 * k, W_R[1] - 150 * k); pen.line([(W_R[0] - sx * 10 * k, W_R[1] + 90 * k), b], wc, 5 * k)
        pen.poly([b, (b[0] - 5 * k, b[1] + 26 * k), (b[0] + 5 * k, b[1] + 26 * k)], col(STONE), INK, 1.6 * k)
    if C['weapon'] == 'crook' and not P['tool']:
        top = (W_R[0] + sx * 10 * k, W_R[1] - 160 * k); pen.line([(W_R[0] - sx * 4 * k, W_R[1] + 100 * k), top], wc, 5 * k)
        pen.line([top, (top[0] + sx * 18 * k, top[1] - 16 * k), (top[0] + sx * 30 * k, top[1] + 2 * k)], wc, 5 * k)
    if P['sword'] or (C['weapon'] == 'falcata' and P['tool'] is None and P['prop'] is None and not pil):
        a = math.atan2(W_R[1] - E_R[1], W_R[0] - E_R[0]); L = 70 * k
        tip = (W_R[0] + math.cos(a - .9 * sx) * L, W_R[1] + math.sin(a - .9 * sx) * L)
        pen.line([W_R, tip], STONE if not sil else sil, 6 * k)
    if P['tool']:
        a = math.atan2(W_R[1] - E_R[1], W_R[0] - E_R[0]); L = 120 * k
        top = (W_R[0] + math.cos(a - 1.2 * sx) * L * .3, W_R[1] - L * .9); bot = (W_R[0] - (top[0] - W_R[0]) * .6, W_R[1] + L * .4)
        pen.line([bot, top], wc, 5 * k)
        hd = {'hammer': [(-14, -6), (14, -6), (14, 10), (-14, 10)], 'pick': [(-36, 4), (0, -8), (36, 4), (0, 0)], 'hoe': [(0, -4), (30, 8), (26, 16), (0, 6)]}[P['tool']]
        pen.poly([(top[0] + sx * px * k, top[1] + py * k) for px, py in hd], col(STONE), INK, 1.8 * k)
    if P['prop'] == 'scroll':
        pen.poly([(E_L[0], W_L[1] - 40 * k), (W_R[0], W_R[1] - 40 * k), (W_R[0], W_R[1] + 30 * k), (E_L[0], W_L[1] + 30 * k)], PAPER_HI, INK, w * .7)
        for i in range(3): pen.line([(lerp(E_L[0], W_R[0], .2), W_R[1] - 20 * k + i * 14 * k), (lerp(E_L[0], W_R[0], .8), W_R[1] - 20 * k + i * 14 * k)], STONE, 1.6 * k, second=False)
    if P['prop'] == 'bag':
        pen.ellipse(W_R[0] + sx * 10 * k, W_R[1] + 26 * k, 26 * k, 30 * k, SEPIA, INK, w * .7); pen.text((W_R[0] + sx * 10 * k, W_R[1] + 30 * k), '$', font('georgiab.ttf', max(8, 22 * k)), INK)
    return {'head': F(0, -300), 'hand_R': W_R, 'top': F(0, -380)}


def head(pen, C, P, F, k, w, kind, sil, sx):
    tilt = P['tilt']; c0 = F(0, -300)
    def Hd(mx, my):
        a = math.radians(tilt) * sx; ox, oy = mx * sx * k, (my + 300) * k
        return (c0[0] + ox * math.cos(a) - oy * math.sin(a), c0[1] + ox * math.sin(a) + oy * math.cos(a))
    def E(cx, cy, rx, ry, fill, outline=INK, ww=None):
        q = Hd(cx, cy); pen.ellipse(q[0], q[1], rx * k, ry * k, fill, outline, ww if ww is not None else w)
    hs = C['hairstyle']; hc = sil if sil else C['hair']
    if hs in ('braid', 'long') and not C['helm']:
        pen.poly([Hd(-50, -330), Hd(-56, -250), Hd(-30, -236), Hd(-26, -300)], hc, INK, w * .6)
    if hs == 'braid' and not sil: pen.capsule(Hd(-40, -296), Hd(-46, -236), 9 * k, C['hair'], INK, w * .6)
    E(4, -300, 50, 58, sil if sil else C['skin'])
    age = P['age']
    if not sil:
        pen.poly([Hd(18, -258), Hd(40, -270), Hd(48, -300), Hd(42, -262)], SKIN_SH + (150,), None, 0)
        E(-30, -300, 9, 12, C['skin'], INK, w * .6)
        ex = 26; ey = -306
        if P['eyes'] == 'closed':
            for exx in (ex, ex - 30): pen.line([Hd(exx - 8, ey + 2), Hd(exx, ey + 5), Hd(exx + 7, ey + 2)], INK, 2.6 * k)
        else:
            ry = 9 if P['eyes'] != 'wide' else 12; g = P['gaze']
            for exx, sc in ((ex, 1.0), (ex - 30, .82)):
                q = Hd(exx + g[0] * 3, ey + g[1] * 3); pen.ellipse(q[0], q[1], 5.2 * k * sc, (ry * .62 if P['eyes'] != 'half' else 3) * k * sc, INK, None, 0)
                pen.ellipse(q[0] + 1.6 * k, q[1] - 2 * k, 1.6 * k * sc, 1.6 * k * sc, PAPER_HI, None, 0)
                if P['eyes'] == 'half': pen.line([Hd(exx - 9 * sc, ey - 3), Hd(exx + 8 * sc, ey - 3)], INK, 2.4 * k)
        b = P['brow'] * 6; bi = P['brow_in'] * 6; bcol = C['hair'] if age < 2 and hs != 'bald' else STONE
        pen.line([Hd(ex - 12, ey - 16 - b + bi), Hd(ex + 10, ey - 18 - b - bi * .3)], bcol, 4.2 * k)
        pen.line([Hd(ex - 40, ey - 16 - b - bi * .3), Hd(ex - 21, ey - 16 - b + bi)], bcol, 3.6 * k)
        pen.line([Hd(40, -300), Hd(50, -284), Hd(41, -280)], INK, 2.6 * k)
        beard = C['beard'] if age == 0 else 'full'
        if beard:
            bc = C['hair'] if age < 1 else (STONE if age == 1 else (206, 204, 198))
            if beard == 'full':
                pts = [Hd(-24, -286), Hd(-18, -258), Hd(6, -244), Hd(34, -250), Hd(48, -268), Hd(46, -280), Hd(38, -262), Hd(16, -258), Hd(0, -266), Hd(-12, -284)]
            else:
                pts = [Hd(-16, -280), Hd(-8, -262), Hd(14, -254), Hd(38, -258), Hd(46, -272), Hd(36, -266), Hd(14, -262), Hd(-4, -272)]
            pen.poly(pts, bc, INK, w * .6)
        if age >= 1: pen.line([Hd(10, -326), Hd(30, -330)], mix(SKIN, INK, .4), 1.6 * k, second=False)
        m = P['mouth']; mx, my = 30, -272
        if m == 'open': E(mx, my, 7, 6, (70, 40, 36), INK, 1.6 * k)
        elif m == 'frown': pen.line([Hd(mx - 9, my + 3), Hd(mx, my - 1), Hd(mx + 8, my + 3)], INK, 2.6 * k)
        elif m == 'grit': pen.poly([Hd(mx - 10, my - 3), Hd(mx + 9, my - 3), Hd(mx + 9, my + 3), Hd(mx - 10, my + 3)], PAPER_HI, INK, 1.8 * k)
        elif m == 'smile': pen.line([Hd(mx - 9, my - 2), Hd(mx, my + 3), Hd(mx + 9, my - 2)], INK, 2.6 * k)
        else: pen.line([Hd(mx - 8, my), Hd(mx + 8, my)], INK, 2.6 * k)
    hl = sil if sil else C['helmet']
    if C['helm'] in ('montefortino', 'crested'):
        pen.poly([Hd(-50, -306), Hd(-46, -340), Hd(-22, -362), Hd(10, -366), Hd(38, -356), Hd(54, -330), Hd(54, -312), Hd(-50, -306)], hl, INK, w)
        pen.poly([Hd(-50, -308), Hd(-64, -296), Hd(-58, -290), Hd(-44, -302)], hl, INK, w * .7)
        pen.poly([Hd(-34, -310), Hd(-12, -310), Hd(-14, -270), Hd(-30, -266)], hl, INK, w * .7)
        if C['helm'] == 'montefortino': pen.ellipse(*Hd(4, -372), 7 * k, 8 * k, sil if sil else C['crest'], INK, w * .6)
        else: pen.poly([Hd(-40, -350), Hd(-20, -392), Hd(30, -396), Hd(50, -360), Hd(20, -372), Hd(-10, -370)], sil if sil else C['crest'], INK, w * .6)
        if not sil: pen.line([Hd(-44, -312), Hd(52, -316)], mix(STONE, PAPER, .45), 2 * k, second=False)
    elif C['helm'] == 'cone':
        pen.poly([Hd(-52, -306), Hd(-30, -350), Hd(6, -384), Hd(40, -350), Hd(56, -310)], hl, INK, w)
    elif hs == 'bald':
        pen.poly([Hd(-50, -300), Hd(-48, -322), Hd(-36, -318), Hd(-36, -296)], hc, INK, w * .5)
    elif hs == 'curly':
        for i, (a, b) in enumerate(((-44, -330), (-26, -352), (-2, -360), (22, -356), (42, -340), (-50, -306))):
            pen.ellipse(*Hd(a, b), 16 * k, 14 * k, hc, INK, w * .5)
    else:  # short / long / braid
        pen.poly([Hd(-50, -306), Hd(-44, -346), Hd(-8, -364), Hd(36, -356), Hd(54, -330), Hd(30, -342), Hd(-6, -342), Hd(-36, -318)], hc, INK, w * .7)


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


# ---- more props (P2–P9) -----------------------------------------------------------------------
def elephant(pen, x, ground, h, phase=0.0, flip=False, color=STONE):
    k = h / 300.0; sx = -1 if flip else 1
    def F(mx, my): return (x + sx * mx * k, ground + my * k)
    ph = phase * math.pi
    for i, (hx, off) in enumerate(((-90, 0), (60, .5), (-60, .5), (90, 0))):
        a = math.sin(ph + off * math.pi) * 12
        pen.capsule(F(hx, -120), F(hx + a, -8), 22 * k, mix(color, INK, .12 if i < 2 else 0), INK, 3 * k)
    pen.ellipse(*F(0, -170), 150 * k, 100 * k, color, INK, 3.4 * k)
    pen.ellipse(*F(150, -200), 60 * k, 62 * k, color, INK, 3.2 * k)
    pen.line([F(190, -180), F(214, -120), F(206, -60), F(222, -40)], INK, 30 * k); pen.line([F(190, -180), F(214, -120), F(206, -60), F(222, -40)], color, 22 * k)
    pen.poly([F(130, -240), F(80, -230), F(72, -150), F(120, -150)], mix(color, INK, .15), INK, 2.4 * k)
    pen.line([F(176, -168), F(220, -150)], PAPER_HI, 6 * k); pen.ellipse(*F(166, -214), 4 * k, 4 * k, INK, None, 0)
    pen.line([F(-150, -180), F(-170, -120)], INK, 5 * k)
    return F(0, -270)


def wall(pen, x0, x1, y, h, color=STONE, crenel=True, blocks=True):
    pen.poly([(x0, y), (x1, y), (x1, y - h), (x0, y - h)], color, INK, 3)
    if blocks:
        r = 0
        for yy in range(int(y - h + 24), int(y), 24):
            off = 20 if r % 2 else 0; r += 1
            for xx in range(int(x0 + off), int(x1), 40): pen.line([(xx, yy - 24), (xx, yy)], mix(color, INK, .3) + (120,), 1.4, second=False)
            pen.line([(x0, yy), (x1, yy)], mix(color, INK, .3) + (120,), 1.4, second=False)
    if crenel:
        for xx in range(int(x0), int(x1) - 20, 44): pen.poly([(xx, y - h), (xx + 24, y - h), (xx + 24, y - h - 22), (xx, y - h - 22)], color, INK, 2.4)


def tower(pen, cx, y, w_, h, color=STONE):
    wall(pen, cx - w_ / 2, cx + w_ / 2, y, h, color)
    pen.poly([(cx - 10, y - h * .6), (cx + 10, y - h * .6), (cx + 10, y - h * .45), (cx - 10, y - h * .45)], INK, None, 0)


def palisade(pen, x0, x1, y, h, color=SEPIA_D):
    for xx in range(int(x0), int(x1), 16):
        hh = h * (.9 + .1 * _h(xx, y, 1)); pen.poly([(xx, y), (xx + 14, y), (xx + 14, y - hh), (xx + 7, y - hh - 12), (xx, y - hh)], color, INK, 1.8)


def tent(pen, cx, y, s=1.0, color=PAPER_HI):
    pen.poly([(cx - 70 * s, y), (cx + 70 * s, y), (cx + 40 * s, y - 70 * s), (cx - 40 * s, y - 70 * s)], color, INK, 2.6)
    pen.poly([(cx - 12 * s, y), (cx + 12 * s, y), (cx, y - 50 * s)], INK, None, 0)


def flames(pen, cx, y, s, t, color=SEPIA):
    for i in range(5):
        u = (t * 1.6 + i * .21) % 1; hh = (60 + 40 * math.sin(i * 2.1)) * s * (1 - u * .4); xx = cx + (i - 2) * 16 * s + 8 * s * math.sin(t * 9 + i)
        pen.poly([(xx - 14 * s, y), (xx + 14 * s, y), (xx + 4 * s, y - hh), (xx, y - hh - 10 * s)], mix(color, PAPER_HI, .3 + .4 * (i % 2)) + (220,), INK + (160,), 1.6)


def smoke(pen, cx, y, s, t, n=4, color=ASH):
    for kk in range(n):
        u = (t * .35 + kk / n) % 1; pen.ellipse(cx + 30 * s * u + 12 * s * math.sin(u * 6 + kk), y - 220 * s * u, (16 + 40 * u) * s, (14 + 28 * u) * s, color + (int(170 * (1 - u)),), None, 0)


def bridge(pen, x0, x1, y, n=6, color=ASH):
    pen.poly([(x0, y - 120), (x1, y - 120), (x1, y - 90), (x0, y - 90)], color, INK, 3)
    span = (x1 - x0) / n
    for i in range(n):
        a = x0 + i * span; pts = [(a, y + 40), (a, y - 90)] + [(a + span / 2 + math.cos(math.pi - j * math.pi / 10) * span * .38, y - 30 - math.sin(j * math.pi / 10) * span * .38) for j in range(11)] + [(a + span, y - 90), (a + span, y + 40)]
        pen.poly(pts, color, INK, 2.6)


def temple(pen, cx, y, s=1.0, color=PAPER_HI):
    w_ = 260 * s; pen.poly([(cx - w_ / 2 - 20 * s, y), (cx + w_ / 2 + 20 * s, y), (cx + w_ / 2 + 20 * s, y - 26 * s), (cx - w_ / 2 - 20 * s, y - 26 * s)], color, INK, 2.6)
    for i in range(6): xx = cx - w_ / 2 + i * w_ / 5; pen.poly([(xx - 9 * s, y - 26 * s), (xx + 9 * s, y - 26 * s), (xx + 9 * s, y - 170 * s), (xx - 9 * s, y - 170 * s)], color, INK, 2)
    pen.poly([(cx - w_ / 2 - 20 * s, y - 170 * s), (cx + w_ / 2 + 20 * s, y - 170 * s), (cx, y - 240 * s)], color, INK, 2.6)


def house(pen, x, y, w_, h, color=SEPIA_L, roof=SEPIA):
    pen.poly([(x, y), (x + w_, y), (x + w_, y - h), (x, y - h)], color, INK, 2.4)
    pen.poly([(x - 8, y - h), (x + w_ + 8, y - h), (x + w_ / 2, y - h - h * .45)], roof, INK, 2.4)


def scroll(pen, cx, cy, w_, h, lines=4, text=None, alpha=255):
    pen.poly([(cx - w_ / 2, cy - h / 2), (cx + w_ / 2, cy - h / 2), (cx + w_ / 2, cy + h / 2), (cx - w_ / 2, cy + h / 2)], PAPER_HI + (alpha,), INK + (alpha,), 3)
    for e in (-1, 1): pen.capsule((cx - w_ / 2 - 10, cy + e * h / 2), (cx + w_ / 2 + 10, cy + e * h / 2), 12, SEPIA_L, INK, 2.4)
    if text: pen.text((cx, cy - h * .28), text, font('georgiab.ttf', h * .13), INK + (alpha,))
    for i in range(lines): yy = cy - h * .08 + i * h * .13; pen.line([(cx - w_ * .36, yy), (cx + w_ * .36, yy)], STONE + (alpha,), 2, second=False)


def coins(pen, cx, cy, n=7, s=1.0):
    for i in range(n): pen.ellipse(cx + (i % 4 - 1.5) * 26 * s, cy - (i // 4) * 14 * s, 18 * s, 8 * s, mix(SEPIA, PAPER_HI, .3), INK, 2)


def ground_band(pen, y, color, y2=None, w=W):
    pen.poly([(-40, y), (w + 40, y2 if y2 is not None else y), (w + 40, H + 40), (-40, H + 40)], color, INK, 3)
