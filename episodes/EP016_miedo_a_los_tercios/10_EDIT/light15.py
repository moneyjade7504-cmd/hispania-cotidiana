# -*- coding: utf-8 -*-
"""v15 — air and depth: the sun washes the picture, blurred things stand near the lens and slide slower than the place, birds cross the sky"""
import math, random
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from ink import Pen, W, H, SS, lerp, mix
SUN = {"morning": (.20, .22, (255, 226, 168), .32), "golden": (.86, .40, (255, 190, 104), .34), "sunset": (.78, .56, (255, 140, 76), .34), "dawn": (.18, .58, (255, 178, 130), .34), "noon": (.55, .02, (255, 250, 226), .28), "day": (.12, .04, (255, 244, 214), .26), "bluehour": (.5, .62, (104, 112, 196), .22), "night": (.78, .16, (130, 150, 220), .24), "ember": (.5, .9, (255, 140, 60), .30), "interior": (.14, .22, (255, 224, 170), .30), "candle": (.5, .55, (255, 180, 96), .26), "overcast": (.5, .0, (220, 226, 234), .14)}
_W = {}
def wash(img, key, t=0.0):
    """light that spreads from the sun of the plate, plus two or three soft shafts"""
    if key not in SUN: return img
    if key not in _W:
        x, y, c, a = SUN[key]; w, h = W // 4, H // 4; X, Y = np.meshgrid(np.arange(w) / w, np.arange(h) / h); d = np.hypot((X - x) * 1.78, Y - y); g = np.exp(-(d / .62) ** 1.5) * a + np.exp(-(d / .20) ** 2) * a * .5; an = np.arctan2(Y - y, (X - x) * 1.78)
        if key in ("morning", "golden", "sunset", "dawn", "interior"): g += .16 * a * np.clip(np.sin(an * 11 + 1.3) * np.sin(an * 5 + .4), 0, 1) * np.exp(-d * 1.1)
        _W[key] = Image.fromarray(np.clip(g[..., None] * np.array(c), 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC)
    return ImageChops.screen(img, _W[key])


_F = {}
def _near(kind, seed):
    """a dark blurred cut-out wider than the frame"""
    k = (kind, seed)
    if k in _F: return _F[k]
    ww = int(W * 1.16); im = Image.new("RGBA", (ww // 2, H // 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = random.Random(seed * 7 + 1); P = lambda q: [(x / 2, y / 2) for x, y in q]
    def leaf(x, y, s, a, c): d.polygon(P([(x, y), (x + math.cos(a - .5) * s * .5, y + math.sin(a - .5) * s * .5), (x + math.cos(a) * s, y + math.sin(a) * s), (x + math.cos(a + .5) * s * .5, y + math.sin(a + .5) * s * .5)]), fill=c)
    if kind == "hierba":
        for i in range(150):
            x = r.uniform(0, ww); e = abs(x / ww - .5) * 2; h = r.uniform(30, 90) * (.35 + 1.5 * e ** 1.6); b = r.uniform(-.4, .4) * h; c = mix((56, 70, 40), (96, 104, 56), r.random()) + (235,); d.polygon(P([(x - 7, H + 8), (x + b, H - h), (x + 8, H + 8)]), fill=c)
        for i in range(9): x = r.choice([r.uniform(0, ww * .22), r.uniform(ww * .78, ww)]); h = r.uniform(110, 190); d.line(P([(x, H), (x + 14, H - h)]), fill=(90, 96, 52, 235), width=3); d.ellipse(P([(x + 2, H - h - 14), (x + 26, H - h + 12)])[0] + P([(x + 2, H - h - 14), (x + 26, H - h + 12)])[1], fill=(206, 176, 96, 235) if i % 2 else (190, 90, 70, 235))
    elif kind == "rama":
        sd = 1 if seed % 2 else -1; x0 = -20 if sd > 0 else ww + 20
        for j in range(3):
            y = r.uniform(-30, 70) + j * 34; n = 14; L = [(x0 + sd * i * 40, y + i * i * .9 + 10 * math.sin(i)) for i in range(n)]; d.line(P(L), fill=(62, 48, 40, 240), width=7 - j * 2)
            for q in L[1:]:
                for _ in range(5): leaf(q[0] + r.uniform(-18, 18), q[1] + r.uniform(-10, 26), r.uniform(34, 62), r.uniform(.2, 2.6), mix((58, 78, 44), (104, 120, 60), r.random()) + (240,))
    elif kind == "estacas":
        for sd in (0, 1):
            for i in range(4): x = (i * 62 - 40) if sd == 0 else ww - (i * 62 + 20); h = r.uniform(250, 420) * (1 - i * .17); d.polygon(P([(x, H), (x + 54, H), (x + 54, H - h + 40), (x + 27, H - h), (x, H - h + 40)]), fill=(84, 60, 42, 245))
    elif kind == "lona":
        for sd in (0, 1): a = 0 if sd == 0 else ww; s = 1 if sd == 0 else -1; d.polygon(P([(a, 0), (a + s * 420, 0), (a + s * 190, 360), (a + s * 130, H), (a, H)]), fill=(112, 78, 52, 245)); d.line(P([(a + s * 420, 0), (a + s * 190, 360), (a + s * 130, H)]), fill=(70, 48, 36, 245), width=6)
    elif kind == "lanzas":
        for i in range(7): x = r.choice([r.uniform(0, ww * .16), r.uniform(ww * .84, ww)]); h = r.uniform(520, 900); d.line(P([(x, H), (x + r.uniform(-20, 20), H - h)]), fill=(80, 58, 44, 240), width=7); d.polygon(P([(x - 12, H - h + 6), (x, H - h - 70), (x + 12, H - h + 6)]), fill=(120, 124, 134, 240))
    _F[k] = im.filter(ImageFilter.GaussianBlur(4.2)).resize((ww, H), Image.BILINEAR); return _F[k]
def near(img, kind, seed, t, D, key="day"):
    f = _near(kind, seed); dk = {"night": .42, "bluehour": .52, "storm": .62, "sunset": .74, "dawn": .74, "overcast": .84}.get(key, 1.0); u = t / max(D, .1); x = int((f.width - W) * (.15 + .7 * (u if seed % 2 else 1 - u))); c = f.crop((x, 0, x + W, H)); c = Image.merge("RGBA", [b.point(lambda v: int(v * dk)) for b in c.split()[:3]] + [c.getchannel("A")]) if dk < 1 else c; out = img.convert("RGBA"); out.alpha_composite(c); return out.convert("RGB")


def birds(n=5, seed=2, y=170, v=46):
    def f(pen, t, D):
        r = random.Random(seed); sd = 1 if seed % 2 else -1
        for i in range(n): x = (r.uniform(0, W) + sd * t * v) % (W + 200) - 100; yy = y + r.uniform(-70, 90) + 8 * math.sin(t * .8 + i); s = r.uniform(11, 19); a = math.sin(t * 8 + i * 1.7) * .6; pen.line([(x - s, yy - s * a), (x - s * .4, yy - s * .35 * (a + .5)), (x, yy), (x + s * .4, yy - s * .35 * (a + .5)), (x + s, yy - s * a)], (58, 50, 56, 200), 3.2)
    return f
def leaves(n=12, seed=3, col=(176, 130, 66)):
    def f(pen, t, D):
        r = random.Random(seed)
        for i in range(n): s = r.uniform(5, 10); x = (r.uniform(0, W) + t * r.uniform(50, 120)) % (W + 40) - 20; y = (r.uniform(0, H) + t * r.uniform(30, 70) + 26 * math.sin(t * 2 + i)) % H; a = t * 3 + i; pen.poly([(x - s * math.cos(a), y - s * math.sin(a)), (x + s * .4 * math.sin(a), y - s * .4 * math.cos(a)), (x + s * math.cos(a), y + s * math.sin(a)), (x - s * .4 * math.sin(a), y + s * .4 * math.cos(a))], fill=mix(col, (214, 170, 90), r.random()) + (220,), outline=None, w=0)
    return f


# ------------------------------------------------------------------ clouds with a lit side and a shadowed belly
_C = {}
def _cloud(mode, M, i):
    k = (mode, i)
    if k in _C: return _C[k]
    r = random.Random(i * 31 + 7); hv = M.get("heavy"); w, h = (900, 300) if hv else (620, 250); im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im); n = 15; base = h * .74
    for j in range(n): u = (j + .5) / n; e = math.sin(math.pi * u) ** .8; R = h * (.10 + .26 * e * r.uniform(.6, 1.1)); x = w * (.10 + .80 * u); d.ellipse((x - R * 1.15, base - R * 1.7 * (.5 + e * .5), x + R * 1.15, base + R * .35), fill=255)
    for j in range(7): x = w * r.uniform(.3, .7); R = h * r.uniform(.14, .24); y = base - h * r.uniform(.28, .46); d.ellipse((x - R * 1.2, y - R, x + R * 1.2, y + R), fill=255)
    d.rectangle((w * .16, base, w * .84, base + h * .06), fill=255); im = im.filter(ImageFilter.GaussianBlur(3)); A = np.asarray(im).astype(float) / 255; sx, sy, _, _ = SUN.get(mode, (.3, .1, 0, 0)); dx = -18 if sx < .5 else 18; sh_ = np.roll(np.roll(A, dx // 2, 1), -16, 0); sh2 = np.asarray(Image.fromarray((A * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(16))).astype(float) / 255
    Y = np.linspace(0, 1, h)[:, None]; c = np.array(M["cloud"], float); lit = np.clip(c * 1.10 + 14, 0, 255); dark = c * (.80 if not hv else .74) + np.array((6, 8, 20)); t_ = np.clip((Y - .22) / .60, 0, 1) * .75 + .35 * (1 - np.clip(sh2 * 1.1, 0, 1)) * 0; edge = np.clip(A - np.roll(np.roll(A, -dx // 2, 1), 12, 0), 0, 1); rgb = lit * (1 - t_)[..., None] + dark * t_[..., None]; rgb = rgb + (np.array((255, 252, 240)) - rgb) * (edge * .55)[..., None]
    o = np.dstack([np.broadcast_to(rgb, (h, w, 3)), A * (235 if hv else 214)]); _C[k] = Image.fromarray(np.clip(o, 0, 255).astype("uint8"), "RGBA"); return _C[k]
def clouds(out, mode, M, t, seed=4):
    r = random.Random(seed); hv = M.get("heavy"); n = 9 if hv else 6; dim_ = {"night": .55, "bluehour": .7}.get(mode, 1.0)
    for i in range(n):
        far = i < n // 2; k = r.uniform(.34, .55) if far else r.uniform(.75, 1.15); c = _cloud(mode, M, i % 5); y = r.uniform(250, 360) if far else r.uniform(20, 170); x = (r.uniform(0, W + 900) + t * (3 if far else 8)) % (W + 900) - 650; c = c.resize((int(c.width * k * (1.5 if hv else 1)), int(c.height * k)), Image.BILINEAR)
        if far or dim_ < 1: b = c.split(); c = Image.merge("RGBA", list(b[:3]) + [b[3].point(lambda v: int(v * (.62 if far else 1) * dim_))])
        bx, by = int(x), int(y); cx, cy = max(0, -bx), max(0, -by)
        if bx < W and cx < c.width: out.alpha_composite(c, (max(0, bx), max(0, by)), (cx, cy))
