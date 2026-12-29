"""Lip-sync and blinking on one-piece (flat) artwork.

The original mouth is hidden under a feathered patch sampled from the surrounding
skin/beard, then a drawn mouth shape (Rhubarb/Preston-Blair set X, A-H) is placed on
top. Eyes blink with a feathered eyelid patch and a lash line.

Face spec (all coordinates are fractions of the image the face belongs to):
  {"mouth": [x, y, w], "eyes": [[x, y, w, h], ...], "mood": -1..1 (frown..smile),
   "angle": deg, "skin": "#hex", "lid": "#hex", "patch": [pw, ph] (x mouth width),
   "speak": true | [[start, end], ...] (scene-local seconds), "blink": true, "seed": n}
"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from .util import composite

INK = (40, 26, 22, 255)
INSIDE = (74, 20, 26, 255)
TONGUE = (176, 74, 86, 255)
TEETH = (250, 246, 236, 255)

# open width, open height (x mouth width), teeth top, teeth bottom, tongue, roundness
SHAPES = {
    'A': (0.62, 0.00, 0, 0, 0, 1.0),
    'B': (0.70, 0.16, .55, .45, 0, 1.0),
    'C': (0.76, 0.32, .30, 0, .25, 0.9),
    'D': (0.86, 0.55, .22, 0, .35, 0.8),
    'E': (0.56, 0.40, .18, 0, .25, 0.5),
    'F': (0.34, 0.30, 0, 0, 0, 0.35),
    'G': (0.66, 0.20, .80, 0, 0, 1.0),
    'H': (0.72, 0.42, .20, 0, .55, 0.85),
}


def _hex(c):
    c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


@lru_cache(maxsize=1024)
def mouth_sprite(shape, w, mood=0.0):
    """Mouth image about w px wide; its centre is the mouth centre."""
    S = 4; W = max(10, int(w)) * S; H = W
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    cx, cy = W / 2, H / 2; lw = max(S * 2, round(W * 0.055))
    smile = mood * W * 0.07
    n = 24
    if shape == 'X' or SHAPES.get(shape, SHAPES['A'])[1] == 0:
        half = W * (0.40 if shape == 'X' else 0.31)
        pts = [(cx - half + 2 * half * i / n, cy + smile * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
        d.line(pts, fill=INK, width=lw + (S if shape == 'A' else 0), joint='curve')
        r = lw / 2
        for x, y in (pts[0], pts[-1]):
            d.ellipse((x - r, y - r, x + r, y + r), fill=INK)
    else:
        ow, oh, tt, tb, tg, rnd = SHAPES[shape]
        ow *= W; oh *= W
        top, bot = [], []
        for i in range(n + 1):
            u = i / n; x = cx + (u - .5) * ow; s = math.sin(math.pi * u) ** rnd
            c = smile * (1 - (2 * u - 1) ** 2)
            top.append((x, cy + c - oh * 0.32 * s)); bot.append((x, cy + c + oh * 0.68 * s))
        poly = top + bot[::-1]
        mask = Image.new('L', (W, H)); ImageDraw.Draw(mask).polygon(poly, fill=255)
        inner = Image.new('RGBA', (W, H), INSIDE); di = ImageDraw.Draw(inner)
        if tg:
            tw, th = ow * 0.48, oh * tg * 1.3
            ty = cy + oh * 0.68 - th * (0.55 if shape != 'H' else 0.95)
            di.ellipse((cx - tw / 2, ty, cx + tw / 2, ty + th), fill=TONGUE)
        if tt:
            di.polygon(top + [(x, y + oh * tt) for x, y in top[::-1]], fill=TEETH)
        if tb:
            di.polygon(bot + [(x, y - oh * tb) for x, y in bot[::-1]], fill=TEETH)
        im.paste(inner, (0, 0), mask)
        d.line(poly + [poly[0]], fill=INK, width=lw, joint='curve')
    im = im.resize((W // S, H // S), Image.Resampling.LANCZOS)
    box = im.getbbox()
    if not box:
        return im, (im.width / 2, im.height / 2)
    return im, (im.width / 2, im.height / 2)


def _sample(arr, cx, cy, rx, ry, inner=0.0, exclude_white=True):
    """Median colour of mid-tone pixels in an elliptical ring (skin, beard)."""
    h, w = arr.shape[:2]
    x0, x1 = max(0, int(cx - rx)), min(w, int(cx + rx) + 1)
    y0, y1 = max(0, int(cy - ry)), min(h, int(cy + ry) + 1)
    sub = arr[y0:y1, x0:x1, :3].astype(float)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    q = ((xx - cx) / max(rx, 1)) ** 2 + ((yy - cy) / max(ry, 1)) ** 2
    lum = sub.mean(axis=2)
    ok = (q <= 1) & (q >= inner ** 2) & (lum > 45)
    if exclude_white:
        ok &= lum < 235
    if arr.shape[2] == 4:
        ok &= arr[y0:y1, x0:x1, 3] > 200
    if ok.sum() < 5:
        ok = q <= 1
    px = sub[ok]
    return tuple(int(v) for v in np.median(px, axis=0)) + (255,)


@lru_cache(maxsize=256)
def _soft_ellipse(w, h, feather):
    pad = feather * 2 + 2
    m = Image.new('L', (w + 2 * pad, h + 2 * pad))
    ImageDraw.Draw(m).ellipse((pad, pad, pad + w, pad + h), fill=255)
    if feather > 0:
        m = m.filter(ImageFilter.GaussianBlur(feather))
    return m, pad


def _patch(dst, cx, cy, w, h, color, feather):
    w, h = max(2, round(w)), max(2, round(h))
    m, pad = _soft_ellipse(w, h, max(0, round(feather)))
    solid = Image.new('RGBA', m.size, color)
    solid.putalpha(m)
    x, y = round(cx - w / 2 - pad), round(cy - h / 2 - pad)

    composite(dst, solid, x, y)


def _inpaint_fill(arr, cx, cy, pw, ph, feather):
    """Rebuild skin/beard texture under the old mouth (OpenCV Telea). Returns (RGBA, x, y) or None."""
    try:
        import cv2
    except ImportError:
        return None
    H, W = arr.shape[:2]; pad = int(max(pw, ph)) + 4
    x0, y0 = max(0, int(cx - pw / 2 - pad)), max(0, int(cy - ph / 2 - pad))
    x1, y1 = min(W, int(cx + pw / 2 + pad)), min(H, int(cy + ph / 2 + pad))
    sub = arr[y0:y1, x0:x1]
    bgr = np.ascontiguousarray(sub[..., 2::-1])
    mask = np.zeros(sub.shape[:2], np.uint8)
    c = (round(cx - x0), round(cy - y0)); ax = (max(1, round(pw / 2)), max(1, round(ph / 2)))
    cv2.ellipse(mask, c, ax, 0, 0, 360, 255, -1)
    out = cv2.inpaint(bgr, mask, max(3, int(ph * 0.35)), cv2.INPAINT_TELEA)[..., ::-1]
    grow = np.zeros_like(mask); g = max(1, round(feather))
    cv2.ellipse(grow, c, (ax[0] + g, ax[1] + g), 0, 0, 360, 255, -1)
    alpha = cv2.GaussianBlur(grow, (0, 0), g).astype(np.float32)
    if sub.shape[2] == 4:
        alpha *= sub[..., 3].astype(np.float32) / 255
    rgba = np.dstack([out, alpha.astype(np.uint8)])
    return Image.fromarray(rgba, 'RGBA'), x0, y0


def _clone_fill(arr, cx, cy, pw, ph, feather):
    """Clone-stamp: copy the nearby patch of real skin/beard texture whose border best matches
    the area around the old mouth, colour-correct it and feather it in. Returns (RGBA, x, y) or None."""
    H, W = arr.shape[:2]; g = max(2, round(feather))
    rx, ry = pw / 2 + g * 2, ph / 2 + g * 2
    bw, bh = int(math.ceil(rx * 2)) + 2, int(math.ceil(ry * 2)) + 2
    yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
    q = ((xx - bw / 2) / (pw / 2)) ** 2 + ((yy - bh / 2) / (ph / 2)) ** 2
    inner = q <= 1.0
    ring = (q > 1.0) & (((xx - bw / 2) / rx) ** 2 + ((yy - bh / 2) / ry) ** 2 <= 1.0)
    def box(x, y):
        x0, y0 = int(round(x - bw / 2)), int(round(y - bh / 2))
        if x0 < 0 or y0 < 0 or x0 + bw > W or y0 + bh > H:
            return None
        return arr[y0:y0 + bh, x0:x0 + bw].astype(np.float32), x0, y0
    tgt = box(cx, cy)
    if tgt is None:
        return None
    T, tx0, ty0 = tgt
    tring = T[ring][:, :3]
    best = None
    for dy in np.linspace(-1.8, 1.8, 13):
        for dx in np.linspace(-1.8, 1.8, 13):
            if abs(dx) < 1.05 and abs(dy) < 1.05:
                continue  # would overlap the old mouth
            c = box(cx + dx * pw, cy + dy * ph)
            if c is None:
                continue
            P = c[0]
            if P.shape[2] == 4 and (P[..., 3] < 250).any():
                continue  # off the character
            lum = P[..., :3].mean(axis=2)
            seam = np.abs(P[ring][:, :3] - tring).mean()
            lines = (lum[inner] < 55).mean() * 120  # avoid copying outlines
            tone = abs(P[inner][:, :3].mean() - tring.mean()) * .5
            score = seam + lines + tone + (abs(dx) + abs(dy)) * 2
            if best is None or score < best[0]:
                best = (score, P)
    if best is None:
        return None
    P = best[1].copy()
    P[..., :3] += (tring.mean(axis=0) - P[ring][:, :3].mean(axis=0))  # match colour to surroundings
    m = Image.new('L', (bw, bh))
    ImageDraw.Draw(m).ellipse((bw / 2 - pw / 2 - g, bh / 2 - ph / 2 - g, bw / 2 + pw / 2 + g, bh / 2 + ph / 2 + g), fill=255)
    alpha = np.asarray(m.filter(ImageFilter.GaussianBlur(g))).astype(np.float32)
    if T.shape[2] == 4:
        alpha *= T[..., 3] / 255
    rgba = np.dstack([np.clip(P[..., :3], 0, 255), alpha]).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA'), tx0, ty0


def _texture_fill(arr, cx, cy, pw, ph, feather):
    """Inpaint the old mouth, then re-inject fine texture (beard strokes, skin grain).

    Only the zero-mean high-frequency detail of a nearby region is added, taken from the
    candidate whose average colour best matches the inpainted fill and that holds no
    outlines, so a poor pick changes grain only, never colour.
    """
    base = _inpaint_fill(arr, cx, cy, pw, ph, feather)
    if base is None:
        return None
    try:
        import cv2
    except ImportError:
        return base
    fill, x0, y0 = base
    F = np.asarray(fill).astype(np.float32); bh, bw = F.shape[:2]
    H, W = arr.shape[:2]
    yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
    inner = (((xx - (cx - x0)) / (pw / 2)) ** 2 + ((yy - (cy - y0)) / (ph / 2)) ** 2) <= 1
    target = F[inner][:, :3].mean(axis=0)
    best = None
    for dy in np.linspace(-1.6, 1.6, 17):
        for dx in np.linspace(-1.6, 1.6, 17):
            if abs(dx) < 1.0 and abs(dy) < 1.0:
                continue
            sx, sy = int(round(x0 + dx * pw)), int(round(y0 + dy * ph))
            if sx < 0 or sy < 0 or sx + bw > W or sy + bh > H:
                continue
            P = arr[sy:sy + bh, sx:sx + bw].astype(np.float32)
            if P.shape[2] == 4 and (P[..., 3][inner] < 250).any():
                continue
            pin = P[inner][:, :3]
            if (pin.max(axis=1) < 32).mean() > .03:
                continue  # contains outline strokes
            score = np.abs(pin.mean(axis=0) - target).sum() + (abs(dx) + abs(dy)) * 3
            if best is None or score < best[0]:
                best = (score, P)
    if best is None or best[0] > 60:
        return base
    P = best[1][..., :3]
    detail = P - cv2.GaussianBlur(P, (0, 0), max(1.2, ph * 0.05))
    out = F.copy()
    out[..., :3] = np.clip(F[..., :3] + detail * inner[..., None] * 0.8, 0, 255)
    return Image.fromarray(out.astype(np.uint8), 'RGBA'), x0, y0


# openness (0..1) and width factor per mouth cue for the jaw rig
JAW = {'X': (0, 1), 'A': (0, 1), 'B': (.18, 1), 'C': (.5, 1), 'D': (.9, 1), 'E': (.65, .94),
       'F': (.4, .86), 'G': (.2, 1), 'H': (.55, 1)}


def jaw_warp(img, cx, cy, w, o, k, opn=.32, chin=1.3, inner=False, tilt=0.0):
    """Lip-sync on the artwork's own mouth: the lower lip and jaw drop by o (0..1), the
    lip gap is stretched open and the mouth narrows by k for rounded vowels. No patch,
    so nothing blurs and the mouth can never drift off the face."""
    import cv2
    if o < .02 and abs(k - 1) < .01:
        return
    W, H = img.size
    x0, x1 = max(0, int(cx - w * 1.4)), min(W, int(cx + w * 1.4) + 1)
    y0, y1 = max(0, int(cy - w * .7)), min(H, int(cy + w * chin) + 1)
    if x1 - x0 < 6 or y1 - y0 < 6:
        return
    arr = np.asarray(img)[y0:y1, x0:x1].copy()
    hh, ww = arr.shape[:2]
    X = np.arange(ww, dtype=np.float32)[None, :] + x0; Y = np.arange(hh, dtype=np.float32)[:, None] + y0
    ccy = cy + (X - cx) * math.tan(math.radians(tilt))            # lip line may be tilted
    A = o * opn * w; r = max(1.5, .08 * w); bottom = cy + w * chin
    dy = Y - ccy
    ys = np.where(dy <= 0, Y,
         np.where(dy <= r + A, ccy + dy * r / (r + A),
                  Y - A * np.clip((bottom - Y) / np.maximum(1.0, bottom - (ccy + r + A)), 0, 1) ** 1.2))
    ax = np.abs(X - cx) / w
    wx = np.clip((1.25 - ax) / .7, 0, 1); wx = wx * wx * (3 - 2 * wx)
    ysw = Y + (ys - Y) * wx
    band = np.clip(1 - np.abs(Y - ccy) / (w * .55), 0, 1)
    sq = np.clip((1.0 - ax) / .5, 0, 1); sq = sq * sq * (3 - 2 * sq)          # squeeze only inside the mouth
    xs = X + ((cx + (X - cx) / max(.5, k)) - X) * band * sq
    mx = (np.broadcast_to(xs, (hh, ww)) - x0).astype(np.float32)
    my = (np.broadcast_to(ysw, (hh, ww)) - y0).astype(np.float32)
    out = cv2.remap(np.ascontiguousarray(arr), mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if inner and A > 1:
        m = Image.new('L', (ww, hh)); d = ImageDraw.Draw(m)
        ew = w * .62 * k; eh = A * .95; ecx, ecy = cx - x0, cy - y0 + r * .5 + A * .5
        d.ellipse((ecx - ew / 2, ecy - eh / 2, ecx + ew / 2, ecy + eh / 2), fill=255)
        m = np.asarray(m.filter(ImageFilter.GaussianBlur(max(.5, w * .008)))).astype(np.float32)[..., None] / 255
        col = np.array(INSIDE, np.float32)
        out = (out.astype(np.float32) * (1 - m * np.array([1, 1, 1, 0])) + col * m * np.array([1, 1, 1, 0])).astype(np.uint8)
    img.paste(Image.fromarray(out, 'RGBA'), (x0, y0))


class Face:
    """A face drawn onto an image of a known size (frame for backgrounds, sprite for layers)."""

    def __init__(self, spec, size, colour_source=None):
        self.spec = spec; self.size = size; self.seed = spec.get('seed', 0)
        self.colours = None
        if colour_source is not None:
            self.prepare(colour_source)

    def prepare(self, img):
        """Sample patch colours once from the untouched image at the same resolution."""
        W, H = img.size; arr = np.asarray(img.convert('RGBA'))
        s = self.spec; skin = lid = None
        if 'mouth' in s:
            mx, my, mw = s['mouth']; mw *= W
            skin = _hex(s['skin']) if s.get('skin') else _sample(arr, mx * W, my * H, mw * 0.9, mw * 0.6, inner=0.7)
            pw, ph = s.get('patch', [1.2, 0.7])
            mode = 'flat' if s.get('skin') else s.get('fill', 'texture')
            if s.get('lipsync', 'jaw') == 'jaw':
                mode = 'none'  # jaw rig keeps the original mouth: nothing to patch
            ox, oy = s.get("patch_offset", [0, 0])
            args = (arr, mx * W + ox * mw, my * H + oy * mw, mw * pw, mw * ph, mw * 0.06)
            self.fill = None
            if mode == 'texture':
                self.fill = _texture_fill(*args)
            elif mode == 'clone':
                self.fill = _clone_fill(*args) or _inpaint_fill(*args)
            elif mode == 'inpaint':
                self.fill = _inpaint_fill(*args)
        lids = []
        for e in s.get('eyes', []):
            ex, ey, ew, eh = e
            lids.append(_hex(s['lid']) if s.get('lid') else _sample(arr, ex * W, ey * H, ew * W * 0.95, eh * H * 1.6, inner=0.75))
        self.colours = (skin, lids)

    def speaking(self, local):
        sp = self.spec.get('speak', False)
        if sp is True:
            return True
        return any(a <= local < b for a, b in (sp or []))

    def blinking(self, local):
        if not self.spec.get('blink', True) or not self.spec.get('eyes'):
            return False
        period = 3.1 + (self.seed * 0.37) % 1.4
        ph = (local + 0.9 + self.seed * 1.7) % period
        return ph < 0.12

    def draw(self, img, local, cue):
        if self.colours is None:
            self.prepare(img)
        W, H = img.size; s = self.spec; skin, lids = self.colours
        if self.blinking(local):
            for (ex, ey, ew, eh), c in zip(s['eyes'], lids):
                cx, cy, w, h = ex * W, ey * H, ew * W, eh * H
                _patch(img, cx, cy, w * 1.2, h * 1.45, c, max(1, w * 0.06))
                d = ImageDraw.Draw(img)
                lw = max(2, round(h * 0.16))
                pts = [(cx - w * 0.55 + w * 1.1 * i / 8, cy + h * 0.1 + h * 0.18 * math.sin(math.pi * i / 8)) for i in range(9)]
                d.line(pts, fill=INK, width=lw, joint='curve')
        if 'mouth' in s and s.get('lipsync', 'jaw') == 'jaw':
            mx, my, mw = s['mouth']; cx, cy, w = mx * W, my * H, mw * W
            o, k = JAW.get(cue if self.speaking(local) else 'X', (0, 1))
            prev = getattr(self, '_o', 0.0); o = prev + (o - prev) * .7; self._o = o  # soften snaps
            jaw_warp(img, cx, cy, w, o, k, s.get('open', .32), s.get('chin', 1.3), s.get('inner', False), s.get('tilt', 0.0))
            return
        if 'mouth' in s:
            mx, my, mw = s['mouth']; cx, cy, w = mx * W, my * H, mw * W
            pw, ph = s.get('patch', [1.2, 0.7])
            if getattr(self, 'fill', None):
                fi, fx0, fy0 = self.fill; composite(img, fi, fx0, fy0)
            else:
                _patch(img, cx, cy, w * pw, w * ph, skin, max(1, w * 0.08))
            shape = cue if self.speaking(local) else 'X'
            m, (ax, ay) = mouth_sprite(shape, round(w), round(s.get('mood', 0.2), 2))
            if s.get('angle'):
                m = m.rotate(s['angle'], resample=Image.Resampling.BICUBIC, center=(ax, ay))

            composite(img, m, round(cx - ax), round(cy - ay))
