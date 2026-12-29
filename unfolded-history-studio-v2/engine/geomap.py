"""Real-geography historical maps from Natural Earth (public domain).

    python -m engine.geomap spec.json -o map.png [--overlays-dir DIR]

Coastlines, islands, rivers and lakes are Natural Earth 1:10m vectors; terrain is the Natural
Earth shaded-relief raster (SR_HR, ~1.8 km per pixel), so mountains, the Meseta and valleys
sit exactly where they are. The look is an antique parchment map that matches the channel.

spec.json
  {"bbox": [lon0, lat0, lon1, lat1],        area that must be visible (fitted to 16:9)
   "size": [1920, 1080],
   "relief": 0.85,                          strength of the terrain shading
   "rivers": ["Ebro", "Duero", ...],         Natural Earth names to draw (or "all")
   "river_labels": {"Duero": [lon, lat, angle], ...},
   "places": [{"name": "Emporion", "lon": 3.12, "lat": 42.13, "kind": "city|camp|battle|port",
               "sub": "Ampurias", "dx": 0, "dy": -1}],
   "labels": [{"text": "HISPANIA", "lon": -4, "lat": 40, "size": 60, "style": "region|sea|range|people",
               "angle": 0, "spacing": 4}],
   "title": ["Hispania", "218 a. C."],      cartouche (optional)
   "note": "Costa actual; ubicaciones antiguas aproximadas",
   "compass": true}
Coordinates elsewhere in a project can be converted with `project(spec, lon, lat)` -> (x, y)
fractions of the frame, e.g. for engine `line` / `path` layers.
"""
import argparse, json, math, sys
from functools import lru_cache
from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

DATA = Path(__file__).resolve().parent.parent / 'data' / 'naturalearth'
INK = (52, 40, 32); PARCH = (226, 208, 166); PARCH_HI = (240, 226, 190)
SEA_TOP = (96, 136, 150); SEA_BOT = (62, 98, 118); WAVE = (140, 172, 180); RIVER = (70, 112, 134)
FONT_B = 'C:/Windows/Fonts/BOOKOSB.TTF'; FONT_I = 'C:/Windows/Fonts/BOOKOSBI.TTF'; FONT_R = 'C:/Windows/Fonts/BOOKOS.TTF'


# ---------- projection -------------------------------------------------------------------
def fit(spec):
    """Equirectangular projection scaled by cos(mid-latitude), bbox fitted to the frame."""
    W, H = spec.get('size', [1920, 1080]); lon0, lat0, lon1, lat1 = spec['bbox']
    k = math.cos(math.radians((lat0 + lat1) / 2))
    w, h = (lon1 - lon0) * k, (lat1 - lat0)
    if w / h < W / H:
        extra = (h * W / H - w) / k / 2; lon0, lon1 = lon0 - extra, lon1 + extra
    else:
        extra = (w * H / W - h) / 2; lat0, lat1 = lat0 - extra, lat1 + extra
    return lon0, lat0, lon1, lat1


def project(spec, lon, lat):
    lon0, lat0, lon1, lat1 = fit(spec)
    return (lon - lon0) / (lon1 - lon0), (lat1 - lat) / (lat1 - lat0)


# ---------- data -------------------------------------------------------------------------
@lru_cache(maxsize=8)
def _geo(name):
    return json.loads((DATA / f'{name}.geojson').read_text(encoding='utf-8'))['features']


def _rings(geom):
    t, c = geom['type'], geom['coordinates']
    if t == 'Polygon':
        return [c]
    if t == 'MultiPolygon':
        return list(c)
    if t == 'LineString':
        return [[c]]
    if t == 'MultiLineString':
        return [[l] for l in c]
    return []


def _clip_ok(ring, bb):
    xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
    return not (max(xs) < bb[0] or min(xs) > bb[2] or max(ys) < bb[1] or min(ys) > bb[3])


def relief_crop(bb, W, H):
    """Crop the shaded-relief raster to the bbox and resize to the frame (cached on disk)."""
    cache = DATA / 'cache'; cache.mkdir(exist_ok=True)
    key = cache / ('sr_%.3f_%.3f_%.3f_%.3f_%dx%d.png' % (*bb, W, H))
    if key.is_file():
        return np.asarray(Image.open(key)).astype(np.float32) / 255
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(DATA / 'SR_HR' / 'SR_HR.tif')
    px = lambda lon: (lon + 180) * 60; py = lambda lat: (90 - lat) * 60
    box = (px(bb[0]), py(bb[3]), px(bb[2]), py(bb[1]))
    crop = im.crop(tuple(round(v) for v in box)).resize((W, H), Image.Resampling.BICUBIC)
    crop.save(key)
    return np.asarray(crop).astype(np.float32) / 255


# ---------- drawing ----------------------------------------------------------------------
def _font(path, px):
    return ImageFont.truetype(path, max(8, round(px)))


def _smooth(pts, n=3):
    for _ in range(n):
        out = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            out += [(.75 * a[0] + .25 * b[0], .75 * a[1] + .25 * b[1]), (.25 * a[0] + .75 * b[0], .25 * a[1] + .75 * b[1])]
        pts = out
    return pts


def _partition(img, part, P, lm, bb, S, seed):
    """Fill the land with territories: every land pixel goes to its nearest seed (organic,
    noise-warped Voronoi), so neighbouring peoples share a border like on a history atlas.
    part: {"seeds": [{"group", "lon", "lat", "color", "alpha"}], "maxdist": deg, "warp": px}"""
    HH, WW = lm.shape; k = 2; h, w = HH // k, WW // k
    rng = np.random.default_rng(seed)
    def nz(sc):
        sm = rng.random((max(2, h // sc), max(2, w // sc))).astype(np.float32)
        return cv2.resize(sm, (w, h), interpolation=cv2.INTER_CUBIC) - .5
    warp = part.get('warp', 26) * S / k
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xx = xx + warp * (nz(18) * 1.4 + nz(6) * .6); yy = yy + warp * (nz(18) * 1.4 + nz(6) * .6)
    seeds = part['seeds']; best = np.full((h, w), np.inf, np.float32); owner = np.full((h, w), -1, np.int32)
    maxd = part.get('maxdist', 2.6) / (bb[2] - bb[0]) * w
    for i, sd in enumerate(seeds):
        x, y = P(sd['lon'], sd['lat']); x /= k; y /= k
        dd = np.hypot(xx - x, yy - y) / sd.get('weight', 1.0)
        m = dd < best; best[m] = dd[m]; owner[m] = i
    owner[best > maxd] = -1
    owner = cv2.medianBlur((owner + 1).astype(np.uint8), 7).astype(np.int32) - 1   # smooth jagged borders
    own = cv2.resize(owner.astype(np.float32), (WW, HH), interpolation=cv2.INTER_NEAREST).astype(np.int32)
    own[~lm] = -1
    if part.get('within'):  # keep territories inside a frame region (e.g. south of the Pyrenees)
        cm = Image.new('L', (WW, HH)); ImageDraw.Draw(cm).polygon([P(*q) for q in part['within']], fill=255)
        own[np.asarray(cm) == 0] = -1
    groups = {}
    for i, sd in enumerate(seeds):
        groups.setdefault(sd['group'], []).append(i)
    gid = np.full(own.shape, -1, np.int32)
    for g, (name, idx) in enumerate(groups.items()):
        gid[np.isin(own, idx)] = g
    lay = np.zeros((HH, WW, 4), np.float32)
    hatch = ((np.add.outer(np.arange(HH), np.arange(WW))) % (14 * S) < 2 * S)
    for g, (name, idx) in enumerate(groups.items()):
        sd = seeds[idx[0]]; c = tuple(int(sd.get('color', '#999999').lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
        m = gid == g; a = sd.get('alpha', .32)
        if a <= 0:
            continue
        lay[m, :3] = c; lay[m, 3] = 255 * np.where(hatch[m], min(1, a + .25), a)
    # soft inner edge + ink border between territories
    vis = [g for g, (n, idx) in enumerate(groups.items()) if seeds[idx[0]].get('alpha', .32) > 0]
    if len(vis) < len(groups):  # only outline the territories that are shown
        border = cv2.morphologyEx(np.isin(gid, vis).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
    else:
        border = cv2.morphologyEx((gid + 1).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
    border &= lm
    border = cv2.dilate(border.astype(np.uint8), np.ones((max(2, round(1.5 * S)),) * 2, np.uint8)) > 0
    lay[border] = (80, 52, 36, 200)
    img.alpha_composite(Image.fromarray(lay.clip(0, 255).astype(np.uint8)))


def overlay(spec):
    """Transparent layer in the same projection as the base map: regions, routes, places, labels.
    regions: [{"name", "poly": [[lon, lat], ...], "color": "#hex", "alpha": .35, "border": true, "label": {...}}]"""
    W, H = spec.get('size', [1920, 1080]); S = 2; WW, HH = W * S, H * S; bb = fit(spec)
    P = lambda lon, lat: ((lon - bb[0]) / (bb[2] - bb[0]) * WW, (bb[3] - lat) / (bb[3] - bb[1]) * HH)
    img = Image.new('RGBA', (WW, HH))
    # clip regions to land so colour never spills into the sea
    land = Image.new('L', (WW, HH)); dl = ImageDraw.Draw(land)
    for f in _geo('ne_10m_land'):
        for poly in _rings(f['geometry']):
            if _clip_ok(poly[0], bb):
                dl.polygon([P(*q) for q in poly[0]], fill=255)
    lm = np.asarray(land) > 0
    for rg in spec.get('regions', []):
        c = tuple(int(rg.get('color', '#b5533c').lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
        pts = [P(*q) for q in _smooth(rg['poly'], rg.get('smooth', 3))]
        m = Image.new('L', (WW, HH)); ImageDraw.Draw(m).polygon(pts, fill=255)
        m = np.asarray(m.filter(ImageFilter.GaussianBlur(3 * S))).astype(np.float32) / 255 * (lm if rg.get('clip', True) else 1)
        lay = np.zeros((HH, WW, 4), np.float32); lay[..., :3] = c; lay[..., 3] = m * 255 * rg.get('alpha', .35)
        if rg.get('hatch', True):
            yy, xx = np.mgrid[0:HH, 0:WW]
            hatch = ((xx + yy) % (14 * S) < 2 * S) * m * 255 * .35
            lay[..., 3] = np.maximum(lay[..., 3], hatch)
        L_ = Image.fromarray(lay.clip(0, 255).astype(np.uint8)); img.alpha_composite(L_)
        if rg.get('border', True):
            edge = cv2.morphologyEx((m > .5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
            edge = cv2.dilate(edge, np.ones((2 * S, 2 * S), np.uint8))
            e = np.zeros((HH, WW, 4), np.uint8); e[edge > 0] = (*[max(0, v - 70) for v in c], 220)
            img.alpha_composite(Image.fromarray(e))
    if spec.get('partition'):
        _partition(img, spec['partition'], P, lm, bb, S, spec.get('seed', 1))
    base = dict(spec); base.pop('regions', None)
    _decorate(img, base, P, S, overlay_only=True)
    return img.resize((W, H), Image.Resampling.LANCZOS)


def _texter(img, S):
    d = ImageDraw.Draw(img)
    def text(xy, s, size, fill, path=FONT_B, halo=None, angle=0, spacing=0, anchor='mm'):
        if spacing:
            s = (' ' * spacing).join(s)
        f = _font(path, size * S)
        if angle:
            tmp = Image.new('RGBA', (int(f.getlength(s)) + 40 * S, int(size * S * 2)))
            ImageDraw.Draw(tmp).text((tmp.width / 2, tmp.height / 2), s, font=f, fill=fill, anchor='mm',
                                     stroke_width=round(3.5 * S) if halo else 0, stroke_fill=halo)
            tmp = tmp.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
            img.alpha_composite(tmp, (round(xy[0] - tmp.width / 2), round(xy[1] - tmp.height / 2)))
        else:
            ImageDraw.Draw(img).text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=round(3.5 * S) if halo else 0, stroke_fill=halo)
    return text


def _decorate(img, spec, P, S, overlay_only=False):
    d = ImageDraw.Draw(img)
    def text(xy, s, size, fill, path=FONT_B, halo=None, angle=0, spacing=0, anchor='mm'):
        if spacing:
            s = (' ' * spacing).join(s)
        f = _font(path, size * S)
        if angle:
            tmp = Image.new('RGBA', (int(f.getlength(s)) + 40 * S, int(size * S * 2)))
            ImageDraw.Draw(tmp).text((tmp.width / 2, tmp.height / 2), s, font=f, fill=fill, anchor='mm',
                                     stroke_width=round(3.5 * S) if halo else 0, stroke_fill=halo)
            tmp = tmp.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
            img.alpha_composite(tmp, (round(xy[0] - tmp.width / 2), round(xy[1] - tmp.height / 2)))
        else:
            d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=round(3.5 * S) if halo else 0, stroke_fill=halo)
    styles = {'region': (INK + (235,), FONT_B, PARCH_HI + (200,)), 'people': ((110, 52, 40, 235), FONT_I, PARCH_HI + (210,)),
              'sea': ((236, 240, 236, 255), FONT_I, (50, 80, 98, 255)), 'range': ((92, 70, 50, 230), FONT_I, PARCH_HI + (190,)),
              'river': ((236, 242, 244, 255), FONT_I, (60, 98, 118, 255))}
    for lb in spec.get('labels', []):
        col, fp, halo = styles.get(lb.get('style', 'region'))
        text(P(lb['lon'], lb['lat']), lb['text'], lb.get('size', 30), col, fp, halo, lb.get('angle', 0), lb.get('spacing', 0))
    for name, v in spec.get('river_labels', {}).items():
        col, fp, halo = styles['river']; text(P(v[0], v[1]), name, v[3] if len(v) > 3 else 22, col, fp, halo, v[2] if len(v) > 2 else 0)
    for pl in spec.get('places', []):
        x, y = P(pl['lon'], pl['lat']); r = 7 * S; kind = pl.get('kind', 'city')
        if kind == 'battle':
            for a in (45, 135):
                t = math.radians(a); d.line([(x - math.cos(t) * r * 1.4, y - math.sin(t) * r * 1.4), (x + math.cos(t) * r * 1.4, y + math.sin(t) * r * 1.4)], fill=(150, 40, 34, 255), width=3 * S)
        elif kind == 'camp':
            d.rectangle((x - r, y - r, x + r, y + r), fill=(170, 60, 50, 255), outline=INK + (255,), width=2 * S)
        else:
            d.ellipse((x - r, y - r, x + r, y + r), fill=PARCH_HI + (255,), outline=INK + (255,), width=round(2.5 * S))
            d.ellipse((x - r * .4, y - r * .4, x + r * .4, y + r * .4), fill=INK + (255,))
        dx, dy = pl.get('dx', 0), pl.get('dy', -1)
        tx, ty = x + dx * 16 * S, y + dy * 16 * S
        anchor = ('l' if dx > 0 else 'r' if dx < 0 else 'm') + ('d' if dy < 0 else 't' if dy > 0 else 'm')
        text((tx, ty), pl['name'], pl.get('size', 24), INK + (255,), FONT_B, PARCH_HI + (230,), anchor=anchor)
        if pl.get('sub'):
            text((tx, ty + (22 if dy >= 0 else 2) * S + (24 * S if dy >= 0 else 0)), f"({pl['sub']})", pl.get('size', 24) * .7, (100, 76, 58, 255), FONT_I, PARCH_HI + (220,), anchor=anchor[0] + 't')


def render(spec):
    W, H = spec.get('size', [1920, 1080]); S = 2; WW, HH = W * S, H * S
    bb = fit(spec)
    P = lambda lon, lat: ((lon - bb[0]) / (bb[2] - bb[0]) * WW, (bb[3] - lat) / (bb[3] - bb[1]) * HH)
    # land mask from 10m land + minor islands
    land = Image.new('L', (WW, HH)); dl = ImageDraw.Draw(land)
    for name in ('ne_10m_land', 'ne_10m_minor_islands'):
        for f in _geo(name):
            for poly in _rings(f['geometry']):
                if not _clip_ok(poly[0], bb):
                    continue
                dl.polygon([P(*p) for p in poly[0]], fill=255)
                for hole in poly[1:]:
                    dl.polygon([P(*p) for p in hole], fill=0)
    lakes = Image.new('L', (WW, HH)); dk = ImageDraw.Draw(lakes)
    for f in _geo('ne_10m_lakes'):
        for poly in _rings(f['geometry']):
            if _clip_ok(poly[0], bb):
                dk.polygon([P(*p) for p in poly[0]], fill=255)
    lm = (np.asarray(land) > 0) & ~(np.asarray(lakes) > 0)
    # sea: gradient + soft noise + coastal ripple bands
    yy = np.linspace(0, 1, HH, dtype=np.float32)[:, None, None]
    arr = np.array(SEA_TOP, np.float32) * (1 - yy) + np.array(SEA_BOT, np.float32) * yy
    arr = np.broadcast_to(arr, (HH, WW, 3)).copy()
    rng = np.random.default_rng(spec.get('seed', 1))
    def noise(scale):
        small = rng.random((max(2, HH // scale), max(2, WW // scale))).astype(np.float32)
        return cv2.resize(small, (WW, HH), interpolation=cv2.INTER_CUBIC)
    arr *= (.95 + .08 * noise(120))[..., None]
    dist = cv2.distanceTransform((~lm).astype(np.uint8), cv2.DIST_L2, 5)
    for r, a in ((7, .5), (16, .34), (28, .2), (44, .1)):
        band = np.clip(1 - np.abs(dist - r * S) / (1.3 * S), 0, 1)[..., None]
        arr = arr * (1 - band * a) + np.array(WAVE, np.float32) * band * a
    # land: parchment x real terrain shading
    rel = relief_crop(bb, WW, HH)
    flat = float(np.median(rel[lm])) if lm.any() else .8
    shade = np.clip(1 + (rel - flat) * 1.6 * spec.get('relief', .85), .45, 1.25)[..., None]
    p = noise(160) * .6 + noise(40) * .4
    par = np.array(PARCH, np.float32) * (1 - p[..., None] * .3) + np.array(PARCH_HI, np.float32) * p[..., None] * .3
    # higher ground slightly browner/greener tint by local relief contrast
    rough = cv2.GaussianBlur(np.abs(rel - cv2.GaussianBlur(rel, (0, 0), 6 * S)), (0, 0), 8 * S)
    rough = np.clip(rough / (rough[lm].mean() * 3 + 1e-6), 0, 1)[..., None] if lm.any() else rough[..., None] * 0
    par = par * (1 - rough * .25) + np.array((170, 150, 110), np.float32) * rough * .25
    par = par * shade
    inner = cv2.distanceTransform(lm.astype(np.uint8), cv2.DIST_L2, 5)
    par = par * (1 - np.clip(1 - inner / (18 * S), 0, 1)[..., None] * .18)
    arr = np.where(lm[..., None], par, arr)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(img)
    # wave glyphs in open water
    for _ in range(int(WW * HH / 9e4)):
        x, y = rng.uniform(0, WW), rng.uniform(0, HH)
        if lm[int(y) % HH, int(x) % WW] or dist[int(y) % HH, int(x) % WW] < 60 * S:
            continue
        d.line([(x + u * S, y + 3 * S * math.sin(u / 5)) for u in range(0, 22, 2)], fill=WAVE + (150,), width=2 * S)
    # coastline: ink stroke from the land mask edge (exactly follows the polygons)
    edge = cv2.morphologyEx(lm.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
    edge = cv2.dilate(edge, np.ones((max(2, round(1.6 * S)),) * 2, np.uint8))
    ink = np.asarray(img).copy(); ink[edge > 0, :3] = INK
    img = Image.fromarray(ink); d = ImageDraw.Draw(img)
    # rivers
    want = spec.get('rivers', [])
    if want:
        for f in _geo('ne_10m_rivers_lake_centerlines'):
            n = f['properties'].get('name') or ''
            if want != 'all' and n not in want:
                continue
            for line in _rings(f['geometry']):
                pts = line[0]
                if len(pts) > 1 and _clip_ok(pts, bb):
                    w = max(2, round((3.2 - .2 * (f['properties'].get('scalerank') or 6)) * S))
                    d.line([P(*q) for q in pts], fill=RIVER + (255,), width=w, joint='curve')
    lk = np.asarray(lakes) > 0
    if lk.any():
        a = np.asarray(img).copy(); a[lk, :3] = np.array(SEA_TOP) * .9; img = Image.fromarray(a); d = ImageDraw.Draw(img)
    _decorate(img, spec, P, S)
    d = ImageDraw.Draw(img)
    text = _texter(img, S)
    # cartouche, compass, note, frame
    if spec.get('title'):
        t1, t2 = (spec['title'] + [''])[:2]; f1 = _font(FONT_B, 30 * S); w_ = max(f1.getlength(t1), _font(FONT_I, 22 * S).getlength(t2)) + 60 * S
        x1 = WW - 40 * S; x0 = x1 - w_; y0 = 40 * S; y1 = y0 + 92 * S
        d.rounded_rectangle((x0, y0, x1, y1), radius=14 * S, fill=PARCH_HI + (250,), outline=INK + (255,), width=3 * S)
        d.rounded_rectangle((x0 + 7 * S, y0 + 7 * S, x1 - 7 * S, y1 - 7 * S), radius=10 * S, outline=INK + (255,), width=round(1.5 * S))
        text(((x0 + x1) / 2, y0 + 36 * S), t1, 30, INK + (255,)); text(((x0 + x1) / 2, y0 + 68 * S), t2, 22, (110, 70, 50, 255), FONT_I)
    if spec.get('compass', True):
        cx, cy, r = 150 * S, HH - 130 * S, 56 * S
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=PARCH_HI + (220,), width=2 * S)
        for a, ln in ((0, 1), (90, .6), (180, .6), (270, .6)):
            t = math.radians(a - 90); tip = (cx + math.cos(t) * r * ln, cy + math.sin(t) * r * ln)
            l1 = (cx + math.cos(t + 2.6) * 11 * S, cy + math.sin(t + 2.6) * 11 * S); l2 = (cx + math.cos(t - 2.6) * 11 * S, cy + math.sin(t - 2.6) * 11 * S)
            d.polygon([tip, l1, (cx, cy), l2], fill=PARCH + (255,), outline=INK + (255,), width=round(1.5 * S))
        text((cx, cy - r - 18 * S), 'N', 26, PARCH_HI + (255,), halo=INK + (255,))
    if spec.get('note'):
        text((WW - 40 * S, HH - 34 * S), spec['note'], 19, (236, 230, 210, 255), FONT_I, (40, 64, 80, 255), anchor='rd')
    for k, w_ in ((10, 6), (22, 2)):
        d.rectangle((k * S, k * S, WW - k * S, HH - k * S), outline=INK + (255,), width=round(w_ * S))
    return img.resize((W, H), Image.Resampling.LANCZOS)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('spec'); ap.add_argument('-o', '--out', required=True); a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text(encoding='utf-8'))
    if spec.get('base'):  # overlay spec: inherit bbox/size from its base map
        b_ = json.loads((Path(a.spec).parent / spec['base']).read_text(encoding='utf-8'))
        spec = dict(spec, bbox=b_['bbox'], size=b_.get('size', [1920, 1080]))
    (overlay(spec) if spec.get('overlay') else render(spec)).save(a.out)
    print(f'map {a.out} bbox(fitted)={tuple(round(v, 3) for v in fit(spec))}')
