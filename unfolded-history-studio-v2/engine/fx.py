"""Procedural scenery motion for flat background paintings.

Each effect is a dict with "type" and coordinates as fractions of the frame
(before camera zoom). "front": true draws it after the character layers.

  water  box, amp, wavelength, speed, mask("blue"|None)  ripple/reflection shimmer
  sway   box, amp, speed, mask("green"|None)             wind in trees/grass/cloth (top moves most)
  glow   x, y, r, color, strength                        flickering lamp / fire light
  smoke  points, rate, size, rise, drift, color, alpha, life
  birds  count, y, speed, size, color, seed
  motes  box, count, size, color, alpha, seed            floating dust / sparkles / embers
  drift  box, speed (frame widths/s), pan (frame widths over the shot), dur, feather
         slides a band of the painting sideways: clouds drifting, or a parallax plane that
         moves more/less than the camera (pan > 0 foreground, < 0 far planes)
  ping   x, y, period, r, color, width, appear           expanding ring on a map location
  wake   path [[x0, y], [x1, y]] (the ship's waterline), dur, length (hull length, frame widths),
         ease (linear|smooth), color, strength, bow (+1 bow on the right, -1 on the left)
         ripples spreading behind a moving ship, bow foam and a foam line along the hull.
         Use twice: once behind the ship (ripples), once with "front": true, "hull": true (foam over the hull's foot).

"Alive" warps bring characters that are painted INTO a background to life. They run after
faces are drawn, so the drawn mouth moves with the head. The region fades out softly
(feather), so no seams appear:
  breathe  box, amp, speed           chest/shoulders rise (bottom of box anchored)
  bob      box, amp, speed           whole figure bounces (hammering, nodding along)
  nod      box, x, y, angle, speed   head tilts about a pivot (neck)
  legs     box, amp, speed, spacing  legs swing in alternate phase (top of box anchored)
  shake    box, amp                  nervous tremble
  flame    points [[x, y], ...], size, color   flickering candle / torch flames (box = whole image)
Common: feather (0..0.5 of box, default .3), phase (s), seed.
"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from .util import composite


def _box(fx, w, h):
    x0, y0, x1, y1 = fx.get('box', [0, 0, 1, 1])
    return max(0, round(x0 * w)), max(0, round(y0 * h)), min(w, round(x1 * w)), min(h, round(y1 * h))


def _hex(c, a=255):
    c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def _noise(t, seed=0.0):
    return (math.sin(t * 7.3 + seed) * .5 + math.sin(t * 13.1 + seed * 2.1) * .3 + math.sin(t * 2.9 + seed * .7) * .2)


class FX:
    def __init__(self, specs, w, h):
        self.specs = specs or []; self.w = w; self.h = h; self.masks = {}

    def _mask(self, i, fx, arr):
        """Per-effect colour mask, computed once from the clean background."""
        if i in self.masks:
            return self.masks[i]
        kind = fx.get('mask'); m = None
        if kind:
            x0, y0, x1, y1 = _box(fx, self.w, self.h)
            sub = arr[y0:y1, x0:x1, :3].astype(np.int16)
            r, g, b = sub[..., 0], sub[..., 1], sub[..., 2]
            if kind == 'blue':
                sel = (b > r + 8) & (b >= g - 12)
            elif kind == 'green':
                sel = (g > r + 4) & (g > b + 4)
            else:
                sel = np.ones(r.shape, bool)
            mi = Image.fromarray((sel * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(3))
            m = np.asarray(mi).astype(np.float32)[..., None] / 255
        self.masks[i] = m
        return m

    def apply(self, frame, t, front=False, alive=False):
        """frame: RGBA PIL image (modified copy returned). alive=True runs only the alive warps."""
        if alive:
            specs = [f for f in self.specs if f['type'] in ALIVE]
            if not specs:
                return frame
            arr = np.asarray(frame).copy()
            for f in specs:
                self._alive(arr, f, t)
            return Image.fromarray(arr, 'RGBA')
        specs = [(i, f) for i, f in enumerate(self.specs) if bool(f.get('front')) == front and f['type'] not in ALIVE]
        if not specs:
            return frame
        warps = [(i, f) for i, f in specs if f['type'] in ('water', 'sway', 'drift')]
        if warps:
            arr = np.asarray(frame).copy()
            for i, f in warps:
                self._warp(arr, i, f, t)
            frame = Image.fromarray(arr, 'RGBA')
        for i, f in specs:
            k = f['type']
            if k == 'glow':
                frame = self._glow(frame, f, t)
            elif k == 'smoke':
                self._smoke(frame, f, t)
            elif k == 'birds':
                self._birds(frame, f, t)
            elif k == 'motes':
                self._motes(frame, f, t)
            elif k == 'sunburst':
                frame = self._sunburst(frame, f, t)
            elif k == 'ping':
                self._ping(frame, f, t)
            elif k == 'wake':
                self._wake(frame, f, t)
        return frame

    def _wake(self, frame, f, t):
        w, h = self.w, self.h; S = 2
        (x0, y0), (x1, y1) = f['path'][0], f['path'][-1]; dur = max(1e-3, f.get('dur', 5.0))
        def pos(tt):
            u = min(1, max(0, tt / dur)); u = u if f.get('ease', 'linear') == 'linear' else u * u * (3 - 2 * u)
            return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        L = f.get('length', .3) * w; bow = f.get('bow', 1); col = _hex(f.get('color', '#EDE8DC')); k = f.get('strength', 1.0)
        lay = Image.new('RGBA', (w * S, h * S)); d = ImageDraw.Draw(lay)
        cx, cy = pos(t); cx *= w; cy *= h
        speed = abs(x1 - x0) * w / dur  # px per second
        lw = max(2, round(max(h * .0022, L * .007) * S))
        if f.get('until') is not None and t > f['until']:
            return
        if f.get('hull'):  # foam line lapping along the waterline, over the hull's foot
            n = 26
            for side in (0, 1):
                pts = []
                for i in range(n + 1):
                    u = i / n; x = cx + (u - .5) * L * .92
                    y = cy + L * .012 * math.sin(u * 19 + t * 3.1 + side * 2) - side * L * .018
                    pts.append((x * S, y * S))
                a = round(255 * min(1, k * (.95 if side == 0 else .55)))
                seg = []  # broken, hand-drawn foam: dashes that come and go along the hull
                for i, q in enumerate(pts):
                    on = math.sin(i * .9 + t * 2.3 + side * 1.4) + .45 * math.sin(i * 2.7 - t * 3.7) > -.35
                    if on: seg.append(q)
                    if (not on or i == len(pts) - 1) and len(seg) > 1:
                        d.line(seg, fill=col[:3] + (a,), width=max(1, round(lw * (1.6 if side == 0 else 1))), joint='curve')
                    if not on: seg = []
            bx = cx + bow * L * .48  # bow splash: short arcs that flicker
            for j in range(4):
                ph = t * 4 + j * 1.7; r = L * (.035 + .025 * (.5 + .5 * math.sin(ph)))
                ox = bow * (j * .03 * L); a = round(255 * k * (.8 - .18 * j) * (.6 + .4 * math.sin(ph * 1.3)))
                d.arc(((bx + ox - r * 2) * S, (cy - r) * S, (bx + ox + r * 2) * S, (cy + r) * S), 180, 360, fill=col[:3] + (max(0, a),), width=lw)
        else:  # ripples left behind: each was born at the stern some time ago and keeps spreading
            per = f.get('period', .35); life = f.get('life', 3.0)
            for m in range(int(life / per) + 1):
                born = math.floor(t / per - m) * per; age = t - born
                if age < 0 or age > life or born < -life: continue
                sx, sy = pos(born); sx = sx * w - bow * L * .45; sy *= h
                if speed < 2 and m > 3: break
                rx = L * (.06 + .35 * age / life) ; ry = rx * .18
                a = round(255 * min(1, k * .8) * (1 - age / life) ** 1.3)
                d.ellipse(((sx - rx) * S, (sy - ry) * S, (sx + rx) * S, (sy + ry) * S), outline=col[:3] + (a,), width=lw)
                if speed >= 2:  # the two arms of the V behind the stern
                    for sgn in (-1, 1):
                        ex = sx - bow * age * speed * .35; ey = sy + sgn * age * L * .05
                        d.line(((sx * S, sy * S), (ex * S, ey * S)), fill=col[:3] + (round(a * .7),), width=lw)
        frame.alpha_composite(lay.resize((w, h), Image.Resampling.LANCZOS))

    def _ping(self, frame, f, t):
        t = t - f.get('appear', 0)
        if t < 0:
            return
        w, h = self.w, self.h; cx, cy = f['x'] * w, f['y'] * h; per = f.get('period', 1.6); R = f.get('r', .06) * h
        S = 2; lay = Image.new('RGBA', (w * S, h * S)); d = ImageDraw.Draw(lay); col = _hex(f.get('color', '#596C87'))
        for k in range(2):
            u = ((t / per) + k * .5) % 1
            if t < k * per * .5:
                continue
            r = R * (.15 + u); a = round(255 * (1 - u) ** 1.5)
            d.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), outline=col[:3] + (a,), width=max(2, round(f.get('width', .004) * h * S)))
        frame.alpha_composite(lay.resize((w, h), Image.Resampling.LANCZOS))

    def _sunburst(self, frame, f, t):
        """Comic radial rays rotating behind the action: x, y, n, color, color2, alpha, speed, appear, until."""
        if t < f.get('appear', 0) or t > f.get('until', 1e9):
            return frame
        w, h = self.w, self.h; cx, cy = f.get('x', .5) * w, f.get('y', .5) * h; n = f.get('n', 18); R = math.hypot(w, h)
        lay = Image.new('RGBA', (w, h), _hex(f.get('color2', '#f3d27a'), 0)); d = ImageDraw.Draw(lay)
        a0 = math.radians(f.get('speed', 12) * (t - f.get('appear', 0)))
        k = min(1, (t - f.get('appear', 0)) / .15)
        for i in range(n):
            a = a0 + 2 * math.pi * i / n; b = a + math.pi / n
            d.polygon([(cx, cy), (cx + R * math.cos(a), cy + R * math.sin(a)), (cx + R * math.cos(b), cy + R * math.sin(b))], fill=_hex(f.get('color', '#f6b73c'), round(255 * f.get('alpha', .55) * k)))
        frame = frame.copy(); frame.alpha_composite(lay); return frame

    def _warp(self, arr, i, f, t):
        w, h = self.w, self.h
        x0, y0, x1, y1 = _box(f, w, h)
        if x1 - x0 < 4 or y1 - y0 < 4:
            return
        mask = self._mask(i, f, arr)
        sub = arr[y0:y1, x0:x1]
        hh, ww = sub.shape[:2]
        ys = np.arange(hh, dtype=np.float32)[:, None]; xs = np.arange(ww, dtype=np.float32)[None, :]
        amp = f.get('amp', .003) * h; spd = f.get('speed', 2.0)
        if f['type'] == 'drift':
            import cv2
            dur = max(1e-3, f.get('dur', 5.0)); u = min(1, max(0, t / dur)); u = u * u * (3 - 2 * u)
            off = (f.get('speed', 0) * t + f.get('pan', 0) * (u - .5)) * w
            mx = np.broadcast_to(xs - off, (hh, ww)).astype(np.float32); my = np.broadcast_to(ys, (hh, ww)).astype(np.float32)
            moved = cv2.remap(np.ascontiguousarray(sub), np.ascontiguousarray(mx), np.ascontiguousarray(my), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            fe = f.get('feather', .25) * hh  # soft top/bottom edges so the band blends into the still painting
            m = np.minimum(np.clip(ys / max(1, fe), 0, 1), np.clip((hh - 1 - ys) / max(1, fe), 0, 1)) if fe else np.ones_like(ys)
            m = m * m * (3 - 2 * m)
            if f.get('pin') == 'bottom': m = np.clip(ys / max(1, fe), 0, 1) if fe else np.ones_like(ys)
            if f.get('pin') == 'top': m = np.clip((hh - 1 - ys) / max(1, fe), 0, 1) if fe else np.ones_like(ys)
            m = np.broadcast_to(m, (hh, ww))[..., None]
            if mask is not None: m = m * mask
            arr[y0:y1, x0:x1] = (moved.astype(np.float32) * m + sub.astype(np.float32) * (1 - m)).astype(np.uint8)
            return
        if f['type'] == 'water':
            wl = max(2.0, f.get('wavelength', .025) * h)
            persp = 0.35 + 0.65 * ys / max(1, hh - 1)
            dx = amp * persp * (np.sin(ys / wl * 2 * np.pi + t * spd + xs / (wl * 9)) * .7 +
                                np.sin(ys / (wl * .43) * 2 * np.pi - t * spd * 1.7) * .3)
            dy = amp * .35 * persp * np.sin(xs / (wl * 3) * 2 * np.pi + t * spd * 1.3)
        else:  # sway: bottom anchored, top moves most
            lift = ((hh - 1 - ys) / max(1, hh - 1)) ** 1.6
            gust = 0.75 + 0.25 * math.sin(t * .7 + f.get('seed', 0))
            dx = amp * gust * lift * np.sin(t * spd + xs / max(8.0, .06 * h) * .9 + ys / max(8.0, .1 * h))
            dy = np.zeros_like(dx)
        sx = np.clip(np.rint(xs + dx), 0, ww - 1).astype(np.int32)
        sy = np.clip(np.rint(ys + dy), 0, hh - 1).astype(np.int32)
        warped = sub[sy, sx]
        if f['type'] == 'water' and f.get('shimmer', .025):
            wl = max(2.0, f.get('wavelength', .025) * h)
            sh = 1 + f.get('shimmer', .025) * (np.sin(xs / (wl * 1.7) + ys / (wl * 1.3) - t * spd * 2.2) * np.sin(xs / (wl * 5.3) - ys / (wl * 2.1) + t * spd * .9))[..., None]
            warped = warped.astype(np.float32); warped[..., :3] = np.clip(warped[..., :3] * sh, 0, 255)
        if mask is not None:
            warped = warped.astype(np.float32) * mask + sub.astype(np.float32) * (1 - mask)
        arr[y0:y1, x0:x1] = np.asarray(warped).astype(np.uint8)

    def _alive(self, arr, f, t):
        import cv2
        w, h = self.w, self.h
        x0, y0, x1, y1 = _box(f, w, h)
        if x1 - x0 < 8 or y1 - y0 < 8:
            return
        sub = arr[y0:y1, x0:x1]; hb, wb = sub.shape[:2]
        ys = np.arange(hb, dtype=np.float32)[:, None]; xs = np.arange(wb, dtype=np.float32)[None, :]
        fe = max(.05, min(.5, f.get('feather', .3)))
        def ss(u):
            u = np.clip(u / fe, 0, 1); return u * u * (3 - 2 * u)
        wgt = ss(xs / wb) * ss(1 - xs / wb) * ss(ys / hb) * ss(1 - ys / hb)
        k = f['type']; amp = f.get('amp', .004) * h; om = 2 * math.pi * f.get('speed', .35)
        tt = t + f.get('phase', 0)
        dx = np.zeros((hb, wb), np.float32); dy = np.zeros((hb, wb), np.float32)
        if k == 'breathe':
            if f.get('anchor', 'bottom') == 'bottom':
                wgt = ss(xs / wb) * ss(1 - xs / wb) * ss(ys / hb)  # bottom edge stays pinned via ramp
            ramp = np.clip((hb - ys) / hb, 0, 1)
            dy = dy + amp * (.5 + .5 * math.sin(om * tt)) * ramp
        elif k == 'bob':
            dy = dy + amp * math.sin(om * tt)
        elif k == 'shake':
            dx = dx + amp * _noise(tt * 3, f.get('seed', 0)); dy = dy + amp * .6 * _noise(tt * 3.3, f.get('seed', 0) + 4)
        elif k == 'nod':
            px, py = f['x'] * w - x0, f['y'] * h - y0
            a = math.radians(f.get('angle', 2.5) * math.sin(om * tt)); co, si = math.cos(a), math.sin(a)
            dx = dx + (co * (xs - px) - si * (ys - py) + px - xs)
            dy = dy + (si * (xs - px) + co * (ys - py) + py - ys)
        elif k == 'flame':
            self._flame(arr, f, tt); return
        elif k == 'legs':
            wgt = ss(xs / wb) * ss(1 - xs / wb) + 0 * ys  # legs: full height, fade only at the sides
            depth = np.clip(ys / hb, 0, 1)
            sp = max(4.0, f.get('spacing', .05) * w)
            dx = dx + amp * depth * np.sin(om * tt + xs / sp * math.pi)
        mx = (xs + dx * wgt).astype(np.float32); my = (ys + dy * wgt).astype(np.float32)
        mx = np.broadcast_to(mx, (hb, wb)).copy(); my = np.broadcast_to(my, (hb, wb)).copy()
        arr[y0:y1, x0:x1] = cv2.remap(np.ascontiguousarray(sub), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    def _flame(self, arr, f, t):
        """Candle flames: a warm halo plus a small bright tongue that flickers and leans."""
        w, h = self.w, self.h; size = f.get('size', .02) * h
        for i, (px, py) in enumerate(f.get('points', [])):
            fl = .8 + .2 * _noise(t * 2.2, i * 3.1); lean = _noise(t * 1.7, i * 7.7) * size * .25
            for r, col, k in ((size * 2.6 * fl, f.get('halo', '#E0B860'), .28), (size * .55 * fl, f.get('color', '#F3D58A'), .95), (size * .28, '#FFF6DA', 1.0)):
                g = np.asarray(_radial(max(2, round(r)), col)).astype(np.float32)
                gh, gw = g.shape[:2]; cx = round(px * w + (lean if r < size else 0) - gw / 2); cy = round(py * h - (r * .35 if r < size else 0) - gh / 2)
                x0, y0 = max(0, cx), max(0, cy); x1, y1 = min(w, cx + gw), min(h, cy + gh)
                if x1 <= x0 or y1 <= y0: continue
                src = g[y0 - cy:y1 - cy, x0 - cx:x1 - cx]; al = src[..., 3:4] / 255 * k
                dst = arr[y0:y1, x0:x1].astype(np.float32)
                dst[..., :3] = 255 - (255 - dst[..., :3]) * (1 - src[..., :3] / 255 * al)  # screen blend
                arr[y0:y1, x0:x1] = dst.astype(np.uint8)

    def _glow(self, frame, f, t):
        w, h = self.w, self.h
        r = max(4, round(f.get('r', .15) * h)); cx, cy = f['x'] * w, f['y'] * h
        k = f.get('strength', .35) * (0.82 + 0.18 * _noise(t, f.get('seed', 0)))
        g = _radial(r, f.get('color', '#ffb347'))
        g = g.copy(); g.putalpha(g.getchannel('A').point(lambda v: round(v * k)))
        layer = Image.new('RGBA', frame.size)
        composite(layer, g, round(cx - r), round(cy - r))
        # screen-like brighten
        a = np.asarray(frame).astype(np.float32); l = np.asarray(layer).astype(np.float32)
        al = l[..., 3:4] / 255
        a[..., :3] = 255 - (255 - a[..., :3]) * (1 - l[..., :3] / 255 * al)
        return Image.fromarray(a.astype(np.uint8), 'RGBA')

    def _smoke(self, frame, f, t):
        """Rising smoke columns. Puffs are born small and dense at each source, rise with a
        slight acceleration, widen, curl in the wind, lighten and fade. A warm-up offset makes
        the column already fully formed on the first frame of the shot."""
        w, h = self.w, self.h
        rate = f.get('rate', 6.0); life = f.get('life', 4.5); size = f.get('size', .018) * h
        rise = f.get('rise', .05) * h; drift = f.get('drift', .012) * w
        dark = _hex(f.get('color', '#6f6a66')); light = _hex(f.get('color_top', '#d8d4ce'))
        amax = f.get('alpha', .7); t = t + life  # warm-up
        layer = Image.new('RGBA', frame.size)
        for p, pt in enumerate(f.get('points', [])):
            px, py = pt[0], pt[1]; k = pt[2] if len(pt) > 2 else 1.0  # per-source scale
            n0 = math.floor((t - life) * rate); n1 = math.floor(t * rate)
            for n in range(n0, n1 + 1):
                rnd = math.sin(n * 12.9898 + p * 78.233) * 43758.5453; rnd -= math.floor(rnd)
                rnd2 = math.sin(n * 39.346 + p * 11.135) * 24634.6345; rnd2 -= math.floor(rnd2)
                born = (n + rnd * .6) / rate; age = t - born
                if age < 0 or age > life:
                    continue
                u = age / life
                y = py * h - rise * k * (age + .35 * age * age / life)
                x = px * w + drift * k * (age ** 1.4) / life ** .4 + math.sin(age * 1.6 + rnd * 6.3) * size * k * (.3 + 1.2 * u)
                r = max(2, round(size * k * (0.5 + 2.2 * u) * (0.8 + 0.4 * rnd2)))
                a = amax * min(1, age * 4) * (1 - u) ** 1.6
                c = tuple(round(dark[q] + (light[q] - dark[q]) * min(1, u * 1.6)) for q in range(3))
                d = _radial(r, '#%02x%02x%02x' % c).copy(); d.putalpha(d.getchannel('A').point(lambda v: round(v * a)))
                composite(layer, d, round(x - r), round(y - r))
        frame.alpha_composite(layer)

    def _birds(self, frame, f, t):
        w, h = self.w, self.h; d = ImageDraw.Draw(frame)
        col = _hex(f.get('color', '#2e2a28')); seed = f.get('seed', 1)
        y0, y1 = f.get('y', [.08, .25]); size = f.get('size', .012) * h; spd = f.get('speed', .06)
        for i in range(f.get('count', 3)):
            r = math.sin((i + 1) * 91.7 + seed) * 1000; r -= math.floor(r)
            span = 1.4
            x = ((r * span + t * spd * (0.8 + 0.4 * r)) % span - 0.2) * w
            if f.get('direction', 1) < 0:
                x = w - x
            y = (y0 + (y1 - y0) * r) * h + math.sin(t * 1.5 + i) * size * .8
            flap = math.sin(t * (9 + 3 * r) + i * 2)
            s = size * (0.7 + 0.6 * r); lw = max(2, round(s * .18))
            d.line([(x - s, y - s * .55 * flap), (x - s * .3, y - s * .1 * flap), (x, y + s * .12)], fill=col, width=lw, joint='curve')
            d.line([(x, y + s * .12), (x + s * .3, y - s * .1 * flap), (x + s, y - s * .55 * flap)], fill=col, width=lw, joint='curve')

    def _motes(self, frame, f, t):
        w, h = self.w, self.h
        x0, y0, x1, y1 = _box(f, w, h); col = f.get('color', '#fff2c0'); amax = f.get('alpha', .7)
        size = max(2, round(f.get('size', .004) * h)); seed = f.get('seed', 3)
        for i in range(f.get('count', 20)):
            r1 = math.sin((i + 1) * 12.9898 + seed) * 43758.5453; r1 -= math.floor(r1)
            r2 = math.sin((i + 1) * 78.233 + seed) * 43758.5453; r2 -= math.floor(r2)
            x = x0 + ((r1 + t * .015 * (r2 - .5)) % 1) * (x1 - x0) + math.sin(t * .8 + i) * size * 3
            y = y0 + ((r2 - t * .02 * (0.5 + r1)) % 1) * (y1 - y0)
            a = amax * (0.5 + 0.5 * math.sin(t * (1.5 + r1 * 2) + i))
            rr = max(1, round(size * (0.6 + r2)))
            d = _radial(rr * 2, col); d = d.copy(); d.putalpha(d.getchannel('A').point(lambda v: round(v * a)))
            composite(frame, d, round(x - rr * 2), round(y - rr * 2))


ALIVE = ('breathe', 'bob', 'nod', 'legs', 'shake', 'flame')


def _flame_im(r, color):
    return _radial(r, color)



@lru_cache(maxsize=512)
def _radial(r, color):
    """Soft round sprite of radius r (gaussian-ish falloff)."""
    size = 2 * r + 1
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    q = np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / max(1, r)
    a = np.clip(1 - q, 0, 1) ** 2
    c = _hex(color)
    arr = np.zeros((size, size, 4), np.uint8); arr[..., :3] = c[:3]; arr[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(arr, 'RGBA')
