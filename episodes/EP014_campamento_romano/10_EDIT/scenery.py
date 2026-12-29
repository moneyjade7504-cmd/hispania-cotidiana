# -*- coding: utf-8 -*-
"""EP007 v02 — background upgrade pass, applied per shot after the plate + actors are drawn.

enhance(img, t, mood, atm, seed) adds, by light mood:
  day     aerial-perspective haze band at the horizon, drifting cloud shadows on the ground,
          foreground grass / stone framing in the bottom corners, a few birds high up
  warm    (interiors) a soft light shaft from the door/window, floating dust in the beam,
          hanging herbs + a beam as foreground framing, darker corners
  candle  warm pool of light, deep shadows, smoke haze under the ceiling
  night   moonlit cool haze on the ground, a few fireflies
'paper' (graphic cards, maps) and the special looks are left untouched.
Everything is deterministic in (t, seed) so parallel render chunks match.
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops

W, H = 1920, 1080


def _layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def _soft(lay, r):
    return lay.filter(ImageFilter.GaussianBlur(r))


_CACHE = {}


def _static(key, fn):
    if key not in _CACHE:
        _CACHE[key] = fn()
    return _CACHE[key]


def _haze_band(col, y0, y1, a):
    def mk():
        lay = _layer(); d = ImageDraw.Draw(lay)
        for y in range(int(y0 * H), int(y1 * H)):
            u = (y - y0 * H) / max(1, (y1 - y0) * H); k = math.sin(math.pi * u)
            d.line([(0, y), (W, y)], fill=col + (int(a * k),))
        return lay
    return _static(("haze", col, y0, y1, a), mk)


def _grass_frame(seed, col=(86, 104, 58)):
    def mk():
        rnd = random.Random(seed); lay = _layer(); d = ImageDraw.Draw(lay)
        dark = tuple(int(c * 0.7) for c in col)
        for side in (0, 1):
            for i in range(26):
                x = rnd.uniform(0, 300) if side == 0 else rnd.uniform(W - 300, W)
                fall = 1 - (x / 300 if side == 0 else (W - x) / 300)
                hgt = rnd.uniform(40, 120) * (0.4 + 0.6 * fall); base = H + 6
                lean = rnd.uniform(-18, 18); c = col if i % 3 else dark
                d.polygon([(x - 7, base), (x + lean, base - hgt), (x + 7, base)], fill=c + (235,), outline=(66, 42, 30, 255))
            for i in range(3):   # stones
                x = rnd.uniform(20, 260) if side == 0 else rnd.uniform(W - 260, W - 20); r = rnd.uniform(14, 26)
                d.ellipse((x - r * 1.5, H - r * 0.9, x + r * 1.5, H + r), fill=(150, 136, 112, 255), outline=(66, 42, 30, 255), width=3)
        return lay
    return _static(("grass", seed), mk)


def _cloud_shadows(t, seed):
    rnd = random.Random(seed); lay = _layer(); d = ImageDraw.Draw(lay)
    for i in range(4):
        x0 = rnd.uniform(-400, W); y = rnd.uniform(0.62, 0.95) * H; rw = rnd.uniform(260, 460); rh = rw * 0.16
        x = (x0 + t * rnd.uniform(14, 26)) % (W + 900) - 450
        d.ellipse((x - rw, y - rh, x + rw, y + rh), fill=(40, 46, 70, 34))
    return _soft(lay, 30)


def _birds(t, seed):
    rnd = random.Random(seed + 7); lay = _layer(); d = ImageDraw.Draw(lay)
    for i in range(3):
        x = (rnd.uniform(0, W) + t * rnd.uniform(40, 70)) % (W + 200) - 100; y = rnd.uniform(90, 230) + math.sin(t * 1.3 + i) * 8
        f = math.sin(t * 9 + i * 2) * 7; s = rnd.uniform(9, 14)
        d.line([(x - s, y - f), (x, y), (x + s, y - f)], fill=(60, 52, 50, 200), width=3)
    return lay


def _shaft(seed, col=(255, 214, 150)):
    def mk():
        rnd = random.Random(seed); lay = _layer(); d = ImageDraw.Draw(lay)
        x = rnd.uniform(0.15, 0.4) * W; w0, w1 = 90, 340
        d.polygon([(x, -10), (x + w0, -10), (x + w0 + 520, H), (x + 520 - w1 + w0, H)], fill=col + (34,))
        return _soft(lay, 40), x
    return _static(("shaft", seed), mk)


def _herbs_frame(seed):
    def mk():
        rnd = random.Random(seed); lay = _layer(); d = ImageDraw.Draw(lay)
        d.polygon([(-10, 0), (W + 10, 0), (W + 10, 46), (-10, 62)], fill=(70, 48, 34, 255), outline=(40, 28, 20, 255))
        for i in range(7):
            x = 40 + i * 40 + rnd.uniform(-8, 8) if i < 4 else W - 40 - (i - 4) * 46; ln = rnd.uniform(70, 130)
            d.line([(x, 50), (x, 50 + ln * 0.35)], fill=(90, 70, 50, 255), width=3)
            for k in range(6):
                yy = 50 + ln * 0.35 + k * ln * 0.11; sg = 1 if k % 2 else -1
                d.ellipse((x + sg * 2 - 10, yy - 6, x + sg * 2 + 10, yy + 6), fill=(96, 120, 66, 255) if i % 2 else (150, 110, 60, 255), outline=(50, 40, 28, 255))
        return lay
    return _static(("herbs", seed), mk)


def _motes(t, seed, box, col, n=26, a=150):
    rnd = random.Random(seed); lay = _layer(); d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = box
    for i in range(n):
        x = x0 + (rnd.uniform(0, 1) * (x1 - x0) + math.sin(t * 0.4 + i) * 30) % (x1 - x0)
        y = y0 + ((rnd.uniform(0, 1) * (y1 - y0) - t * rnd.uniform(4, 12)) % (y1 - y0))
        r = rnd.uniform(1.5, 3.2); tw = 0.6 + 0.4 * math.sin(t * 2.3 + i)
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(a * tw),))
    return lay


def _corners(img, k):
    def mk():
        m = Image.new("L", (W // 8, H // 8), 0); d = ImageDraw.Draw(m)
        for i in range(20):
            e = i * 4
            d.rectangle((e // 2, e // 3, W // 8 - e // 2, H // 8 - e // 3), outline=int(255 * (1 - i / 20)))
        return m.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)
    m = _static("corners", mk)
    return Image.composite(Image.new("RGB", (W, H), (14, 10, 12)), img, m.point(lambda v: int(v * k)))


def enhance(img, t, mood, atm=None, seed=0):
    if mood not in ("day", "warm", "warmout", "warmin", "candle", "night"):
        return img
    base = img.convert("RGBA")
    if mood == "day":
        base.alpha_composite(_haze_band((236, 236, 226), 0.36, 0.58, 46))
        base.alpha_composite(_cloud_shadows(t, seed))
        base.alpha_composite(_birds(t, seed))
        base.alpha_composite(_grass_frame(seed))
    elif mood == "warmout":   # v9: golden light in the open air (no ceiling beam, no herbs)
        lay, x = _shaft(seed); base.alpha_composite(lay); base.alpha_composite(_cloud_shadows(t, seed)); base.alpha_composite(_birds(t, seed)); base.alpha_composite(_grass_frame(seed))
        return _corners(base.convert("RGB"), 0.3)
    elif mood in ("warm", "warmin"):
        lay, x = _shaft(seed)
        base.alpha_composite(lay)
        base.alpha_composite(_motes(t, seed, (int(x), 0, int(x + 700), H), (255, 230, 180), 30, 170))
        if mood == "warm": base.alpha_composite(_herbs_frame(seed))   # cottages only; palaces use warmin
        return _corners(base.convert("RGB"), 0.45)
    elif mood == "candle":
        base.alpha_composite(_haze_band((60, 40, 30), 0.0, 0.30, 70))
        base.alpha_composite(_motes(t, seed, (0, 0, W, H), (255, 190, 120), 18, 120))
        return _corners(base.convert("RGB"), 0.6)
    elif mood == "night":
        base.alpha_composite(_haze_band((120, 140, 190), 0.62, 0.98, 50))
        base.alpha_composite(_motes(t, seed, (0, int(H * 0.5), W, H), (230, 250, 150), 14, 210))
    return base.convert("RGB")
