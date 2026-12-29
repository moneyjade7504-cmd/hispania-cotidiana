"""Paint flat-cartoon historical backgrounds from a JSON recipe (no image generator needed).

    python -m engine.paint recipe.json -o background.png [--preview]

A recipe is {"size": [1920, 1080], "seed": 1, "items": [ ... ]}; items are painted in order
(back to front). All coordinates are fractions of the frame. Every item takes an optional
"color" / "seed". Item types:

  sky        top, bottom, sun:[x,y,r], sun_color, clouds:n, cloud_y:[a,b]
  hills      y, amp, color, haze(0..1), trees:n           rolling ridge (far or near)
  mountains  y, amp, color, haze, snow:bool
  city       x0, x1, y, height, domes:n, minarets:0, haze  skyline of houses, towers, domes
  sea        y, top, bottom, waves:n, sparkle:bool, reflect:[x0,x1,color]
  ground     y, color, color2, slope:dy (right edge offset), texture:bool
  path       pts:[[x,y]...], width, color                  dirt road / track
  wall       x0, x1, y_top, y_base, towers:[x...], tower_w, tower_h, crenel:bool, color, walk:bool
  tower      x, w, y_top, y_base, roof:"flat"|"cone"|"dome", color
  tents      x0, x1, y0, y1, n, colors:[...]                conical camp tents, sorted by depth
  cypress    pts:[[x,y,h]...]                               tall dark trees (y = foot, h = height)
  bushes     y0, y1, n, color
  rocks      pts:[[x,y,s]...] or y,n                        shore stones
  dome       x, y, w, color                                  church/mosque dome on a drum
  smoke      (use the engine fx "smoke" instead: it animates)
"""
import argparse, json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

INK = (52, 40, 33, 255)
PAL = {'parchment': '#E5D2AB', 'sand': '#B99464', 'forest': '#445B45', 'navy': '#263C58', 'crimson': '#AC3C35',
       'gold': '#D7AC4C', 'ivory': '#F5F0E5', 'stone': '#D9C6A0', 'stone_dark': '#B49E78', 'roof': '#B5533C'}


def C(c, a=255):
    if isinstance(c, (list, tuple)):
        return tuple(c[:3]) + (a,)
    c = PAL.get(c, c).lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def mixc(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def shade(c, k):
    return tuple(max(0, min(255, round(v * k))) for v in c[:3]) + (c[3] if len(c) > 3 else 255,)


class Painter:
    def __init__(self, size=(1920, 1080), seed=1, ss=2):
        self.W, self.H = size; self.S = ss; self.rng = np.random.default_rng(seed)
        self.img = Image.new('RGBA', (self.W * ss, self.H * ss), (0, 0, 0, 255)); self.d = ImageDraw.Draw(self.img)
        self.lw = max(2, round(2.2 * ss * self.H / 1080))

    # coordinate helpers -------------------------------------------------------------
    def P(self, x, y):
        return (x * self.W * self.S, y * self.H * self.S)

    def poly(self, pts, fill, outline=True, w=None):
        q = [self.P(*p) for p in pts]; self.d.polygon(q, fill=fill)
        if outline:
            self.d.line(q + [q[0]], fill=INK, width=w or self.lw, joint='curve')

    def ridge(self, y, amp, seed, n=7, x0=0, x1=1):
        r = np.random.default_rng(seed); xs = np.linspace(x0, x1, 200)
        v = np.zeros_like(xs)
        for k in range(1, n + 1):
            v += np.sin(xs * math.pi * (k * 1.3 + r.random()) + r.random() * 6.28) / k
        v = v / np.abs(v).max() if np.abs(v).max() else v
        return [(float(x), float(y - amp * (0.5 + 0.5 * vv))) for x, vv in zip(xs, v)]

    def haze(self, c, h):
        return mixc(c, (214, 222, 228), h) if h else c

    # items -----------------------------------------------------------------------------
    def sky(self, it):
        top, bot = C(it.get('top', '#7FB2D9')), C(it.get('bottom', '#F3E2B8'))
        H = self.H * self.S
        arr = np.zeros((H, self.W * self.S, 4), np.uint8)
        t = np.linspace(0, 1, H)[:, None] ** 1.2
        for i in range(3):
            arr[..., i] = (top[i] + (bot[i] - top[i]) * t).astype(np.uint8)
        arr[..., 3] = 255; self.img.paste(Image.fromarray(arr), (0, 0)); self.d = ImageDraw.Draw(self.img)
        if it.get('sun'):
            x, y, r = it['sun']; sc = C(it.get('sun_color', '#FFE9A8'))
            glow = Image.new('RGBA', self.img.size); g = ImageDraw.Draw(glow)
            cx, cy = self.P(x, y); R = r * self.H * self.S
            for k in range(12, 0, -1):
                g.ellipse((cx - R * k * .5, cy - R * k * .5, cx + R * k * .5, cy + R * k * .5), fill=sc[:3] + (int(14 * (13 - k) / 12),))
            self.img.alpha_composite(glow); self.d = ImageDraw.Draw(self.img)
            self.d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=sc)
        r = np.random.default_rng(it.get('seed', 3)); y0, y1 = it.get('cloud_y', [.06, .3])
        if it.get('overcast'):
            self.overcast(it, r); return
        for _ in range(it.get('clouds', 4)):
            cx, cy = r.uniform(-.05, 1.05), r.uniform(y0, y1); w = r.uniform(.08, .2)
            self.cloud(cx, cy, w, r)

    def overcast(self, it, r):
        """Soft layered storm/overcast clouds: blurred bands, lit tops, darker bellies."""
        y0, y1 = it.get('cloud_y', [.0, .4]); base = C(it.get('cloud', '#9AA3AA'))
        for band in range(it.get('overcast', 3)):
            k = band / max(1, it.get('overcast', 3) - 1); col = shade(base, .92 + .16 * k)
            lay = Image.new('RGBA', self.img.size, col[:3] + (0,)); g = ImageDraw.Draw(lay)  # coloured transparent: no dark halo when blurred
            for _ in range(40):
                x = r.uniform(-.1, 1.1); y = y0 + (y1 - y0) * (k * .8 + r.uniform(-.12, .2)); w = r.uniform(.06, .16); h = w * r.uniform(.25, .4) * self.W / self.H
                X, Y = self.P(x, y); g.ellipse((X - w * self.W * self.S, Y - h * self.H * self.S, X + w * self.W * self.S, Y + h * self.H * self.S), fill=col)
                g.ellipse((X - w * .8 * self.W * self.S, Y - h * self.H * self.S, X + w * .6 * self.W * self.S, Y - h * .2 * self.H * self.S), fill=shade(col, 1.12))
            lay = lay.filter(ImageFilter.GaussianBlur(10 * self.S))
            self.img.alpha_composite(lay)
        self.d = ImageDraw.Draw(self.img)

    def cloud(self, cx, cy, w, r):
        puffs = [(cx + r.uniform(-w / 2, w / 2), cy + r.uniform(-.012, .01), r.uniform(.25, .5) * w) for _ in range(6)]
        base = C('#FFFFFF'); sh = C('#DCE6EE')
        for x, y, rr in puffs:  # outline pass
            X, Y = self.P(x, y); R = rr * self.W * self.S * .45; Rv = R * .55
            self.d.ellipse((X - R - self.lw, Y - Rv - self.lw, X + R + self.lw, Y + Rv + self.lw), fill=shade(sh, .85))
        for x, y, rr in puffs:
            X, Y = self.P(x, y); R = rr * self.W * self.S * .45; Rv = R * .55
            self.d.ellipse((X - R, Y - Rv, X + R, Y + Rv), fill=sh)
            self.d.ellipse((X - R * .9, Y - Rv, X + R * .85, Y + Rv * .55), fill=base)

    def mountains(self, it):
        it = dict(it); it.setdefault('color', '#8FA3B5'); it.setdefault('amp', .18); it.setdefault('haze', .45); it['jag'] = True
        self.hills(it)

    def hills(self, it):
        y, amp = it.get('y', .5), it.get('amp', .06); col = self.haze(C(it.get('color', '#7E9A62')), it.get('haze', 0))
        top = self.ridge(y, amp, it.get('seed', 1), n=12 if it.get('jag') else 6)
        if it.get('jag'):
            top = [(x, yy - (abs(math.sin(x * 37)) * amp * .25)) for x, yy in top]
        self.poly(top + [(1, 1), (0, 1)], col, outline=it.get('outline', not it.get('haze')))
        if it.get('snow'):
            for x, yy in top[::3]:
                if yy < y - amp * .8:
                    self.poly([(x - .01, yy + .02), (x, yy), (x + .01, yy + .02)], C('#F4F6F8'), outline=False)
        r = np.random.default_rng(it.get('seed', 1) + 7)
        for _ in range(it.get('trees', 0)):
            x = r.uniform(0, 1); yy = np.interp(x, [p[0] for p in top], [p[1] for p in top]) + r.uniform(.005, .05)
            h = r.uniform(.03, .06) * (1 - it.get('haze', 0) * .6)
            self.tree(x, yy, h, self.haze(C('#3F5A3A'), it.get('haze', 0)), r.random() < .5)

    def tree(self, x, y, h, col, round_=True):
        if round_:
            w = h * .45
            self.poly([(x - .002, y), (x + .002, y), (x + .002, y - h * .4), (x - .002, y - h * .4)], C('#5B4330'))
            X, Y = self.P(x, y - h * .65); R = w * self.W * self.S * .5; Rv = h * .4 * self.H * self.S
            self.d.ellipse((X - R - self.lw, Y - Rv - self.lw, X + R + self.lw, Y + Rv + self.lw), fill=INK)
            self.d.ellipse((X - R, Y - Rv, X + R, Y + Rv), fill=col)
            self.d.ellipse((X - R * .7, Y - Rv * .9, X + R * .2, Y - Rv * .1), fill=shade(col, 1.18))
        else:
            self.cypress({'pts': [[x, y, h * 1.4]], 'color': col})

    def cypress(self, it):
        col = C(it.get('color', '#2F4A33'))
        for x, y, h in it['pts']:
            w = h * .16 * self.H / self.W
            pts = [(x, y - h)] + [(x + w * math.sin(math.pi * t) * (1 - .25 * t), y - h + h * t) for t in np.linspace(.05, 1, 9)]
            pts += [(x - w * math.sin(math.pi * t) * (1 - .25 * t), y - h + h * t) for t in np.linspace(1, .05, 9)]
            self.poly(pts, col)
            hi = [(x - w * .1, y - h * .9), (x - w * .55, y - h * .45), (x - w * .3, y - h * .15)]
            self.d.line([self.P(*p) for p in hi], fill=shade(col, 1.25), width=self.lw)

    def city(self, it):
        r = np.random.default_rng(it.get('seed', 5)); x0, x1, y, hh = it.get('x0', 0), it.get('x1', 1), it['y'], it.get('height', .08)
        hz = it.get('haze', .25); wall = self.haze(C('#E8D9BC'), hz); roof = self.haze(C('roof'), hz); dark = self.haze(C('#C9B48E'), hz)
        x = x0
        while x < x1:
            w = r.uniform(.012, .03); h = r.uniform(.25, 1) * hh; top = y - h
            self.poly([(x, y), (x + w, y), (x + w, top), (x, top)], wall if r.random() < .7 else dark, w=max(1, self.lw // 2))
            if r.random() < .75:
                self.poly([(x - .002, top), (x + w + .002, top), (x + w * .5, top - min(.02, w * .7))], roof, w=max(1, self.lw // 2))
            for wy in np.arange(top + .01, y - .006, .016):
                self.d.rectangle((*self.P(x + w * .3, wy), *self.P(x + w * .42, wy + .006)), fill=shade(wall, .55))
            x += w * r.uniform(.7, 1.05)
        for _ in range(it.get('domes', 2)):
            self.dome({'x': r.uniform(x0 + .05, x1 - .05), 'y': y - hh * r.uniform(.6, 1), 'w': r.uniform(.03, .06), 'haze': hz})

    def dome(self, it):
        x, y, w = it['x'], it['y'], it['w']; hz = it.get('haze', 0); col = self.haze(C(it.get('color', '#9AA6AE')), hz)
        body = self.haze(C('#E6D3B0'), hz); h = w * self.W / self.H
        self.poly([(x - w / 2, y), (x + w / 2, y), (x + w / 2, y - h * .25), (x - w / 2, y - h * .25)], body)
        X, Y = self.P(x, y - h * .25); R = w / 2 * self.W * self.S
        self.d.chord((X - R - self.lw, Y - R * .9 - self.lw, X + R + self.lw, Y + R * .9 + self.lw), 180, 360, fill=INK)
        self.d.chord((X - R, Y - R * .9, X + R, Y + R * .9), 180, 360, fill=col)
        self.d.chord((X - R * .7, Y - R * .8, X - R * .05, Y + R * .3), 190, 270, fill=shade(col, 1.2))

    def sea(self, it):
        y = it.get('y', .6); top, bot = C(it.get('top', '#5E93B3')), C(it.get('bottom', '#2F5D7E'))
        H = self.H * self.S; y0 = int(y * H); n = H - y0
        arr = np.asarray(self.img).copy(); t = np.linspace(0, 1, n)[:, None]
        for i in range(3):
            arr[y0:, :, i] = (top[i] + (bot[i] - top[i]) * t).astype(np.uint8)
        arr[y0:, :, 3] = 255
        self.img = Image.fromarray(arr); self.d = ImageDraw.Draw(self.img)
        r = np.random.default_rng(it.get('seed', 9)); wc = shade(top, 1.25)
        for _ in range(it.get('waves', 60)):
            x = r.uniform(0, 1); yy = r.uniform(y + .01, 1); s = .006 + .02 * (yy - y) / (1 - y)
            pts = [self.P(x + s * u, yy + .002 * math.sin(u * 6)) for u in np.linspace(-1, 1, 7)]
            self.d.line(pts, fill=wc[:3] + (170,), width=max(1, self.lw - 1))
        self.d.line([self.P(0, y), self.P(1, y)], fill=shade(top, .8), width=self.lw)

    def reflect(self, it):
        """Mirror the scene above the waterline into the water: rippled, tinted, fading."""
        import cv2
        y = it['y']; H = self.H * self.S; W = self.W * self.S; yw = int(y * H)
        depth = int(min(H - yw, it.get('depth', .5) * H))
        src = np.asarray(self.base_view()).astype(np.float32)
        top = src[max(0, yw - depth):yw][::-1]
        if len(top) < depth:
            top = np.concatenate([top, np.repeat(top[-1:], depth - len(top), 0)])
        ys = np.arange(depth, dtype=np.float32)[:, None]; xs = np.arange(W, dtype=np.float32)[None, :]
        amp = it.get('ripple', .004) * H * (0.3 + ys / depth)
        mx = (xs + amp * np.sin(ys / (H * .006) + xs / (W * .05))).astype(np.float32)
        my = np.broadcast_to(ys + amp * .4 * np.sin(xs / (W * .02)), (depth, W)).astype(np.float32)
        refl = cv2.remap(np.ascontiguousarray(top), np.broadcast_to(mx, (depth, W)).copy(), my.copy(), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        tint = np.array(C(it.get('tint', '#4C6576'))[:3], np.float32)
        k = it.get('strength', .55) * (1 - ys / depth) ** 1.2
        cur = np.asarray(self.img).astype(np.float32)
        reg = cur[yw:yw + depth]
        mixed = refl[..., :3] * .8 + tint * .2
        reg[..., :3] = reg[..., :3] * (1 - k[..., None]) + mixed * k[..., None]
        reg[..., 3] = np.maximum(reg[..., 3], 255 * (k > 0))
        cur[yw:yw + depth] = reg
        self.img = Image.fromarray(cur.clip(0, 255).astype(np.uint8)); self.d = ImageDraw.Draw(self.img)
        r = np.random.default_rng(it.get('seed', 12)); wc = C('#D9E2E6', 120)
        gl = Image.new('RGBA', self.img.size); gd = ImageDraw.Draw(gl)  # translucent: composite, never overwrite alpha
        for _ in range(it.get('glints', 50)):
            xx = r.uniform(0, 1); yy = r.uniform(y + .005, min(1, y + depth / H)); ln = .01 + .03 * (yy - y)
            gd.line([self.P(xx, yy), self.P(xx + ln, yy)], fill=wc, width=max(1, self.lw - 1))
        self.img.alpha_composite(gl); self.d = ImageDraw.Draw(self.img)

    def shape(self, it):
        """Free polygon (cliff, slope, hill): pts, color, optional strata lines."""
        col = C(it.get('color', '#8A7A5E')); self.poly(it['pts'], col)
        r = np.random.default_rng(it.get('seed', 13)); xs = [p[0] for p in it['pts']]; ys = [p[1] for p in it['pts']]
        for _ in range(it.get('strata', 0)):
            x = r.uniform(min(xs), max(xs)); y = r.uniform(min(ys), max(ys)); ln = r.uniform(.02, .06)
            self.d.line([self.P(x, y), self.P(x + ln, y + r.uniform(-.01, .01))], fill=shade(col, .75), width=self.lw)

    def ground(self, it):
        y = it.get('y', .7); dy = it.get('slope', 0); c1 = C(it.get('color', '#8FA65E')); c2 = C(it.get('color2', it.get('color', '#7A9150')))
        top = [(x, y + dy * x + .006 * math.sin(x * 23 + it.get('seed', 0))) for x in np.linspace(0, 1, 60)]
        self.poly(top + [(1, 1.01), (0, 1.01)], c1)
        r = np.random.default_rng(it.get('seed', 2))
        if it.get('texture', True):
            for _ in range(160):
                x = r.uniform(0, 1); yy = r.uniform(y + dy * x + .02, 1)
                self.d.line([self.P(x, yy), self.P(x + .006, yy - .008)], fill=shade(c2, .85), width=max(1, self.lw - 1))

    def path(self, it):
        w = it.get('width', .05); col = C(it.get('color', '#C9A86E')); pts = it['pts']
        left, right = [], []
        for i, (x, y) in enumerate(pts):
            a = pts[max(0, i - 1)]; b = pts[min(len(pts) - 1, i + 1)]; ang = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2
            ww = w * (.4 + .6 * y)
            left.append((x + math.cos(ang) * ww / 2 * self.H / self.W, y + math.sin(ang) * ww / 2)); right.append((x - math.cos(ang) * ww / 2 * self.H / self.W, y - math.sin(ang) * ww / 2))
        self.poly(left + right[::-1], col, outline=False)
        self.d.line([self.P(*p) for p in left], fill=shade(col, .75), width=self.lw); self.d.line([self.P(*p) for p in right], fill=shade(col, .75), width=self.lw)

    def wall(self, it):
        """Curtain wall. y_top / y_base may be [left, right] pairs for a receding wall."""
        x0, x1 = it['x0'], it['x1']; col = C(it.get('color', 'stone'))
        lerp = lambda v, x: v[0] + (v[1] - v[0]) * (x - x0) / max(1e-6, x1 - x0) if isinstance(v, list) else v
        yt = lambda x: lerp(it['y_top'], x); yb = lambda x: lerp(it['y_base'], x)
        self.poly([(x0, yb(x0)), (x1, yb(x1)), (x1, yt(x1)), (x0, yt(x0))], col)
        r = np.random.default_rng(it.get('seed', 4)); rows = max(4, int((yb(x0) - yt(x0)) / .02))
        lay = Image.new('RGBA', self.img.size); g = ImageDraw.Draw(lay)
        for k in range(rows):
            u0, u1 = k / rows, (k + 1) / rows; bw = .03 * (1 + .4 * r.random()); x = x0 - (k % 2) * bw / 2
            while x < x1:
                xa, xb = max(x0, x), min(x1, x + bw)
                if xb > xa:
                    q = [(xa, yt(xa) + (yb(xa) - yt(xa)) * u0), (xb, yt(xb) + (yb(xb) - yt(xb)) * u0),
                         (xb, yt(xb) + (yb(xb) - yt(xb)) * u1), (xa, yt(xa) + (yb(xa) - yt(xa)) * u1)]
                    f = .9 + .16 * r.random() - .14 * u0      # lighter at the top, dirtier at the base
                    g.polygon([self.P(*p) for p in q], fill=shade(col, f), outline=shade(col, .74), width=max(1, self.lw - 1))
                x += bw
        self.img.alpha_composite(lay); self.d = ImageDraw.Draw(self.img)
        grime = Image.new('RGBA', self.img.size); gd = ImageDraw.Draw(grime)
        for x in np.linspace(x0, x1, 80):
            gd.line([self.P(x, yb(x)), self.P(x, yb(x) - (yb(x) - yt(x)) * .25)], fill=(60, 70, 50, 60), width=self.lw * 3)
        self.img.alpha_composite(grime.filter(ImageFilter.GaussianBlur(6 * self.S))); self.d = ImageDraw.Draw(self.img)
        self.d.line([self.P(x0, yt(x0)), self.P(x1, yt(x1))], fill=INK, width=self.lw)
        self.d.line([self.P(x0, yb(x0)), self.P(x1, yb(x1))], fill=INK, width=self.lw)
        if it.get('crenel', True):
            mw0 = it.get('merlon', .018); x = x0
            while x < x1 - .002:
                sc_ = (yb(x) - yt(x)) / max(1e-6, yb(x0) - yt(x0)); mw = mw0 * max(.35, sc_); h = mw * .9 * self.W / self.H
                self.poly([(x, yt(x)), (x + mw, yt(x + mw)), (x + mw, yt(x + mw) - h), (x, yt(x) - h)], shade(col, 1.05))
                self.poly([(x + mw * .7, yt(x + mw)), (x + mw, yt(x + mw)), (x + mw, yt(x + mw) - h), (x + mw * .7, yt(x) - h)], shade(col, .82), outline=False)
                x += mw * 2
        for tx in it.get('towers', []):
            sc_ = (yb(tx) - yt(tx)) / max(1e-6, yb(x0) - yt(x0))
            self.tower({'x': tx, 'w': it.get('tower_w', .07) * max(.4, sc_), 'y_top': yt(tx) - it.get('tower_h', .12) * max(.4, sc_), 'y_base': yb(tx),
                        'color': it.get('color', 'stone'), 'roof': it.get('roof', 'flat')})

    def tower(self, it):
        x, w, yt, yb = it['x'], it['w'], it['y_top'], it['y_base']; col = C(it.get('color', 'stone'))
        self.poly([(x - w / 2, yb), (x + w / 2, yb), (x + w / 2, yt), (x - w / 2, yt)], col)
        self.poly([(x + w * .18, yb), (x + w / 2, yb), (x + w / 2, yt), (x + w * .18, yt)], shade(col, .86), outline=False)
        self.d.line([self.P(x - w / 2, yt), self.P(x - w / 2, yb)], fill=INK, width=self.lw)
        self.d.line([self.P(x + w / 2, yt), self.P(x + w / 2, yb)], fill=INK, width=self.lw)
        r = np.random.default_rng(int(x * 1000)); rows = max(3, int((yb - yt) / .024))
        for k in range(rows):
            y0_, y1_ = yt + (yb - yt) * k / rows, yt + (yb - yt) * (k + 1) / rows; bw = w / 3; xx = x - w / 2 - (k % 2) * bw / 2
            while xx < x + w / 2:
                xa, xb = max(x - w / 2, xx), min(x + w / 2, xx + bw)
                f = (.88 if xa > x + w * .18 else 1.0) * (.92 + .14 * r.random())
                self.d.rectangle((*self.P(xa, y0_), *self.P(xb, y1_)), fill=shade(col, f), outline=shade(col, .74), width=max(1, self.lw - 1))
                xx += bw
        self.d.line([self.P(x - w / 2, yt), self.P(x - w / 2, yb)], fill=INK, width=self.lw)
        self.d.line([self.P(x + w / 2, yt), self.P(x + w / 2, yb)], fill=INK, width=self.lw)
        for wy in (yt + (yb - yt) * .3, yt + (yb - yt) * .55):
            self.poly([(x - w * .08, wy), (x + w * .08, wy), (x + w * .08, wy + .035), (x - w * .08, wy + .035)], INK, outline=False)
        roof = it.get('roof', 'flat')
        if roof == 'flat':
            mw = w / 5; h = mw * self.W / self.H
            for k in range(3):
                xx = x - w / 2 + k * 2 * mw
                self.poly([(xx, yt), (xx + mw, yt), (xx + mw, yt - h), (xx, yt - h)], shade(col, 1.06))
        elif roof == 'cone':
            self.poly([(x - w * .6, yt), (x + w * .6, yt), (x, yt - w * 1.3 * self.W / self.H)], C('roof'))
        elif roof == 'dome':
            self.dome({'x': x, 'y': yt + .001, 'w': w * .9})

    def tents(self, it):
        r = np.random.default_rng(it.get('seed', 6)); cols = [C(c) for c in it.get('colors', ['#EFE3C8', '#B5533C', '#E8D7B0'])]
        items = sorted([(r.uniform(it['y0'], it['y1']), r.uniform(it['x0'], it['x1'])) for _ in range(it.get('n', 20))])
        for y, x in items:
            s = .03 + .09 * (y - it['y0']) / max(.01, it['y1'] - it['y0']); col = cols[r.integers(len(cols))]
            h = s * .55 * self.W / self.H
            self.poly([(x - s / 2, y), (x + s / 2, y), (x + s * .42, y - h * .45), (x, y - h), (x - s * .42, y - h * .45)], col)
            self.poly([(x, y - h), (x + s * .42, y - h * .45), (x + s / 2, y), (x + s * .1, y)], shade(col, .85), outline=False)
            self.d.line([self.P(x, y - h), self.P(x, y - h - .012)], fill=INK, width=self.lw)
            self.poly([(x - s * .07, y), (x + s * .07, y), (x, y - h * .4)], shade(col, .45), outline=False)
            band = shade(cols[(cols.index(col) + 1) % len(cols)], .95)
            self.d.line([self.P(x - s * .45, y - h * .38), self.P(x + s * .45, y - h * .38)], fill=band, width=self.lw * 2)

    def bushes(self, it):
        r = np.random.default_rng(it.get('seed', 8)); col = C(it.get('color', '#5E7F45'))
        for _ in range(it.get('n', 12)):
            x, y = r.uniform(0, 1), r.uniform(it['y0'], it['y1']); s = .015 + .03 * (y - it['y0']) / max(.01, it['y1'] - it['y0'])
            for dx in (-s * .6, 0, s * .6):
                X, Y = self.P(x + dx, y - s * .3); R = s * .55 * self.W * self.S
                self.d.ellipse((X - R - self.lw, Y - R * .8 - self.lw, X + R + self.lw, Y + R * .8 + self.lw), fill=INK)
                self.d.ellipse((X - R, Y - R * .8, X + R, Y + R * .8), fill=col)
                self.d.ellipse((X - R * .6, Y - R * .7, X + R * .1, Y - R * .1), fill=shade(col, 1.2))

    def rocks(self, it):
        r = np.random.default_rng(it.get('seed', 10)); col = C(it.get('color', '#A79C8C'))
        if it.get('line'):  # dense rubble bank along a line
            (ax, ay), (bx, by) = it['line']; n = it.get('n', 60); pts = []
            for _ in range(n):
                u = r.uniform(0, 1); s_ = r.uniform(.6, 1.4) * it.get('size', .03) * (.7 + .6 * u)
                pts.append([ax + (bx - ax) * u + r.uniform(-.006, .006), ay + (by - ay) * u + r.uniform(-.008, .012), s_])
        else:
            pts = it.get('pts') or [[r.uniform(0, 1), it['y'] + r.uniform(-.01, .02), r.uniform(.015, .035)] for _ in range(it.get('n', 25))]
        for x, y, s in sorted(pts, key=lambda p: p[1]):
            h = s * .55 * self.W / self.H; col = shade(C(it.get('color', '#A79C8C')), r.uniform(.85, 1.12))
            self.poly([(x - s / 2, y), (x - s * .4, y - h * .7), (x - s * .05, y - h), (x + s * .38, y - h * .75), (x + s / 2, y)], col)
            self.poly([(x - s * .05, y - h), (x + s * .38, y - h * .75), (x + s / 2, y), (x + s * .1, y)], shade(col, .8), outline=False)

    def palisade(self, it):
        """Row of sharpened wooden stakes: x0, x1, y (base, may be [left,right]), height, color."""
        x0, x1 = it['x0'], it['x1']; col = C(it.get('color', '#8A6440')); hh = it.get('height', .08)
        yb = lambda x: (it['y'][0] + (it['y'][1] - it['y'][0]) * (x - x0) / max(1e-6, x1 - x0)) if isinstance(it['y'], list) else it['y']
        w = it.get('stake', .012); r = np.random.default_rng(it.get('seed', 3)); x = x0
        self.poly([(x0, yb(x0) - hh * .55), (x1, yb(x1) - hh * .55), (x1, yb(x1) - hh * .48), (x0, yb(x0) - hh * .48)], shade(col, .7))
        while x < x1:
            h = hh * r.uniform(.88, 1.06); y = yb(x); c = shade(col, r.uniform(.85, 1.12))
            self.poly([(x, y), (x + w, y), (x + w, y - h), (x + w / 2, y - h - w * 1.6 * self.W / self.H), (x, y - h)], c)
            x += w * 1.05

    def furrows(self, it):
        """Ploughed field: lines from the horizon y0 fanning out to the bottom (vanishing point vx)."""
        col = C(it.get('color', '#7A5E3A')); y0 = it.get('y0', .6); vx = it.get('vx', .5)
        for k in np.linspace(-1.6, 2.6, it.get('n', 30)):
            self.d.line([self.P(vx + (k - .5) * .25, y0), self.P(vx + (k - .5) * 1.6, 1.02)], fill=col, width=self.lw * 2)

    def houses(self, it):
        """Village of steep-roofed (half-timbered) houses: pts [[x, y_base, w, h], ...]; church: [x, y, h]."""
        hz = it.get('haze', 0); wall = self.haze(C(it.get('color', '#EADCC0')), hz); roof = self.haze(C(it.get('roof', '#8E4A36')), hz)
        beam = self.haze(C('#5a3e2a'), hz); r = np.random.default_rng(it.get('seed', 4))
        if it.get('church'):
            x, y, h = it['church']; st = self.haze(C('#D8C8A8'), hz); sl = self.haze(C('#5d6a72'), hz)
            nw, nh, tw = h * .32, h * .3, h * .065  # nave to the right of a tall west tower with a spire
            self.poly([(x, y), (x + nw, y), (x + nw, y - nh), (x, y - nh)], st)
            self.poly([(x - .004, y - nh), (x + nw + .004, y - nh), (x + nw - .02, y - nh - h * .12), (x + .02, y - nh - h * .12)], sl)
            for k in range(3):
                cx = x + nw * (k + .7) / 3.4; self.d.pieslice((*self.P(cx - .008, y - nh * .75), *self.P(cx + .008, y - nh * .75 + .03)), 180, 360, fill=shade(st, .55))
                self.d.rectangle((*self.P(cx - .008, y - nh * .75 + .015), *self.P(cx + .008, y - nh * .3)), fill=shade(st, .55))
            self.poly([(x - tw, y), (x + tw, y), (x + tw, y - h * .62), (x - tw, y - h * .62)], st)
            self.d.pieslice((*self.P(x - tw * .5, y - h * .55), *self.P(x + tw * .5, y - h * .55 + .04)), 180, 360, fill=shade(st, .5))
            self.poly([(x - tw * 1.15, y - h * .62), (x + tw * 1.15, y - h * .62), (x, y - h)], sl)
        for x, y, w, h in sorted(it['pts'], key=lambda p: p[1]):
            self.poly([(x, y), (x + w, y), (x + w, y - h), (x, y - h)], wall)
            if it.get('timber', True):
                for k in range(1, 4):
                    xx = x + w * k / 4; self.d.line([self.P(xx, y - h), self.P(xx, y)], fill=beam, width=self.lw)
                self.d.line([self.P(x, y - h * .5), self.P(x + w, y - h * .5)], fill=beam, width=self.lw)
            self.poly([(x - w * .08, y - h), (x + w * 1.08, y - h), (x + w * .5, y - h - w * .75)], roof)
            self.d.rectangle((*self.P(x + w * .4, y - h * .38), *self.P(x + w * .6, y)), fill=shade(beam, .8))
            if r.random() < .6:
                self.d.rectangle((*self.P(x + w * .12, y - h * .85), *self.P(x + w * .3, y - h * .65)), fill=self.haze(C('#f2c86a'), hz) if it.get('lit') else shade(wall, .6))

    def interior(self, it):
        """Room: back wall, arched windows (n), floor (tiles), optional tapestry / table / curtain."""
        wall = C(it.get('color', '#C9B28A')); y = it.get('floor', .72)
        self.poly([(0, 0), (1, 0), (1, y), (0, y)], wall, outline=False)
        n = it.get('windows', 3)
        for i in range(n):
            cx = (i + .5) / n; w = .09; top = .16
            self.d.rectangle((*self.P(cx - w / 2, top + w * .9), *self.P(cx + w / 2, y - .14)), fill=C('#9fc3d6'))
            self.d.pieslice((*self.P(cx - w / 2, top), *self.P(cx + w / 2, top + w * 1.8 * self.W / self.H)), 180, 360, fill=C('#9fc3d6'))
            self.d.line([self.P(cx, top + .02), self.P(cx, y - .14)], fill=INK, width=self.lw * 2)
            self.d.rectangle((*self.P(cx - w / 2 - .01, y - .15), *self.P(cx + w / 2 + .01, y - .13)), fill=shade(wall, .7))
        if it.get('tapestry'):
            x0, x1 = it['tapestry']; self.poly([(x0, .12), (x1, .12), (x1, y - .1), (x0, y - .1)], C('#7a2a2a'))
            self.poly([(x0 + .015, .15), (x1 - .015, .15), (x1 - .015, y - .13), (x0 + .015, y - .13)], C('#a8462e'))
            self.d.ellipse((*self.P((x0 + x1) / 2 - .03, .3), *self.P((x0 + x1) / 2 + .03, .3 + .06 * self.W / self.H)), fill=C('#d7ac4c'))
        self.d.rectangle((*self.P(0, y - .02), *self.P(1, y)), fill=shade(wall, .6))
        f1, f2 = C(it.get('tile', '#8a6a4a')), C(it.get('tile2', '#6e5238'))
        rows = 8
        for j in range(rows):
            ya, yb = y + (1 - y) * (j / rows) ** 1.3, y + (1 - y) * ((j + 1) / rows) ** 1.3
            for i in range(-6, 18):
                xa, xb = .5 + (i / 12 - .5) * (.6 + 1.4 * j / rows), .5 + ((i + 1) / 12 - .5) * (.6 + 1.4 * j / rows)
                xa2, xb2 = .5 + (i / 12 - .5) * (.6 + 1.4 * (j + 1) / rows), .5 + ((i + 1) / 12 - .5) * (.6 + 1.4 * (j + 1) / rows)
                self.d.polygon([self.P(xa, ya), self.P(xb, ya), self.P(xb2, yb), self.P(xa2, yb)], fill=f1 if (i + j) % 2 else f2)
        if it.get('table'):
            x0, x1, ty = it['table']
            self.poly([(x0, ty), (x1, ty), (x1 + .02, ty + .05), (x0 - .02, ty + .05)], C('#6b4a2f'))
            for xx in (x0 + .01, x1 - .03):
                self.d.rectangle((*self.P(xx, ty + .05), *self.P(xx + .02, min(1, ty + .25))), fill=C('#4e3420'))
            for k in range(it.get('papers', 5)):
                px = x0 + .03 + k * (x1 - x0 - .08) / max(1, it.get('papers', 5) - 1)
                self.poly([(px, ty - .005), (px + .05, ty - .005), (px + .055, ty + .015), (px + .005, ty + .015)], C('#efe4c8'), w=max(1, self.lw // 2))
        if it.get('curtain'):
            for x0 in (0, .9):
                self.poly([(x0, 0), (x0 + .1, 0), (x0 + .07 if x0 == 0 else x0 + .03, y), (x0, y) if x0 == 0 else (x0 + .1, y)], C('#7a1f22'))

    def finish(self, grain=True, vignette=.22):
        img = self.img.resize((self.W, self.H), Image.Resampling.LANCZOS)
        if vignette:
            yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
            q = ((xx / self.W - .5) ** 2 + (yy / self.H - .5) ** 2) / .5
            a = np.asarray(img).astype(np.float32); a[..., :3] *= (1 - vignette * q ** 1.5)[..., None]; img = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        if grain:  # very light paper grain so flat fills do not look digital
            n = np.random.default_rng(0).normal(0, 3.0, (self.H, self.W, 1))
            a = np.asarray(img).astype(np.float32); a[..., :3] = np.clip(a[..., :3] + n, 0, 255); img = Image.fromarray(a.astype(np.uint8))
        return img


def paint(recipe, root=None):
    """Each item is painted on its own layer, optionally blurred (depth) and composited."""
    if isinstance(recipe, (str, Path)):
        recipe = json.loads(Path(recipe).read_text(encoding='utf-8'))
    p = Painter(tuple(recipe.get('size', [1920, 1080])), recipe.get('seed', 1))
    canvas = p.img
    p.base_view = lambda: canvas
    for it in recipe['items']:
        if it['type'] in ('sky', 'reflect'):
            p.img = canvas; p.d = ImageDraw.Draw(canvas); getattr(p, it['type'])(it); canvas = p.img
            continue
        p.img = Image.new('RGBA', canvas.size); p.d = ImageDraw.Draw(p.img)
        getattr(p, it['type'])(it)
        lay = p.img
        if it.get('blur'):  # premultiplied blur: no dark fringes
            a = np.asarray(lay).astype(np.float32); al = a[..., 3:4] / 255
            pm = Image.fromarray(np.concatenate([a[..., :3] * al, a[..., 3:4]], -1).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(it['blur'] * p.S))
            b = np.asarray(pm).astype(np.float32); al = np.maximum(b[..., 3:4], 1) / 255
            lay = Image.fromarray(np.concatenate([np.clip(b[..., :3] / al, 0, 255), b[..., 3:4]], -1).astype(np.uint8))
        canvas = canvas.copy(); canvas.alpha_composite(lay)
    p.img = canvas
    return p.finish(recipe.get('grain', True), recipe.get('vignette', .22))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('recipe'); ap.add_argument('-o', '--out', required=True); a = ap.parse_args()
    paint(a.recipe).save(a.out); print(f'painted {a.out}')
