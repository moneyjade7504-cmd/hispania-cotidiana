# -*- coding: utf-8 -*-
"""EP008 meme layer (screen space, drawn after the camera move): speech bubbles, comic symbols, sunbursts,
camera punch-in and screen shake. Gag tuples (absolute times in seconds, converted per shot):
    ("b", x, y, text, t0, t1[, tail])      speech bubble pointing down-left ("l") or down-right ("r") at (x, y)
    ("s", kind, x, y, t0, t1)              kind: ! ? sweat stars zzz anger heart spark music
    ("sun", x, y, t0, t1)                  rotating sunburst (screen blend, behind text)
    ("punch", t, k)                        quick zoom punch of strength k (0.04–0.12)
    ("shake", t, dur, amp_px)
    ("sfx", t, name, gain)                 extra sound for the mix (EP001 sfx names or synth:...)"""
import math
from PIL import Image, ImageDraw, ImageChops
from ink import Pen, W, H, clamp, back_out, ease_out
from b01 import F
OUT = (52, 36, 28)


def bubble(pen, x, y, text, u, tail="l", size=40):
    if u <= 0: return
    s = 0.6 + 0.4 * back_out(clamp(u * 1.4)); a = int(255 * clamp(u * 3))
    lines = text.split("\n"); fs = size * s
    w = max(len(l) for l in lines) * fs * 0.52 + 50 * s; hgt = len(lines) * fs * 1.18 + 34 * s
    bx = x + (20 if tail == "l" else -20 - w); by = y - hgt - 40 * s
    tx = bx + (40 * s if tail == "l" else w - 40 * s)
    pen.poly([(tx - 18 * s, by + hgt - 4), (tx + 18 * s, by + hgt - 4), (x, y)], fill=(255, 252, 240, a), outline=OUT + (a,), w=4)
    pen.poly([(bx + 14, by), (bx + w - 14, by), (bx + w, by + 14), (bx + w, by + hgt - 14), (bx + w - 14, by + hgt), (bx + 14, by + hgt), (bx, by + hgt - 14), (bx, by + 14)],
             fill=(255, 252, 240, a), outline=OUT + (a,), w=4)
    pen.poly([(tx - 14 * s, by + hgt - 8), (tx + 14 * s, by + hgt - 8), (tx, by + hgt + 6)], fill=(255, 252, 240, a), outline=None)
    for i, l in enumerate(lines):
        pen.text((bx + w / 2, by + 17 * s + fs * 0.62 + i * fs * 1.18), l, F("BOOKOSB.TTF", fs), fill=OUT, alpha=a)


def symbol(pen, kind, x, y, u, t):
    if u <= 0: return
    s = 0.5 + 0.5 * back_out(clamp(u * 1.5)); bob = math.sin(t * 9) * 4
    if kind in ("!", "?"):
        col = (220, 50, 40) if kind == "!" else (240, 180, 40)
        pen.text((x, y + bob), kind, F("BOOKOSB.TTF", 90 * s), fill=col, alpha=255)
    elif kind == "sweat":
        for k, (dx, dy, r) in enumerate(((0, 0, 14), (26, 30, 10))):
            cx, cy = x + dx, y + dy + (t * 60 % 40)
            pen.poly([(cx, cy - r * 2.2), (cx - r, cy), (cx, cy + r), (cx + r, cy)], fill=(140, 200, 246, 230), outline=(60, 100, 150), w=2)
    elif kind == "stars":
        for k in range(3):
            a = t * 4 + k * 2.1; cx, cy = x + math.cos(a) * 46, y + math.sin(a) * 14
            pen.poly([(cx + (18 if i % 2 == 0 else 8) * math.cos(-math.pi / 2 + i * math.pi / 5), cy + (18 if i % 2 == 0 else 8) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)],
                     fill=(250, 214, 70), outline=OUT, w=2)
    elif kind == "zzz":
        for k in range(3): pen.text((x + k * 24, y - k * 28 - (t * 20 % 20)), "z", F("BOOKOSB.TTF", (30 + k * 10) * s), fill=(200, 220, 255), alpha=230)
    elif kind == "anger":
        for k in range(4):
            a = k * math.pi / 2 + math.pi / 4
            pen.line([(x + math.cos(a) * 10, y + math.sin(a) * 10), (x + math.cos(a) * 28 * s, y + math.sin(a) * 28 * s)], (220, 40, 40), 7)
    elif kind == "heart":
        pen.text((x, y + bob), "♥", F("seguisym.ttf", 70 * s) if False else F("BOOKOSB.TTF", 70 * s), fill=(220, 60, 80), alpha=255)
    elif kind == "spark":
        for k in range(2):
            cx, cy = x + k * 50, y - k * 30; r = 22 * s * (0.8 + 0.2 * math.sin(t * 8 + k))
            pen.poly([(cx, cy - r), (cx + r * 0.25, cy - r * 0.25), (cx + r, cy), (cx + r * 0.25, cy + r * 0.25), (cx, cy + r), (cx - r * 0.25, cy + r * 0.25), (cx - r, cy), (cx - r * 0.25, cy - r * 0.25)],
                     fill=(255, 226, 120), outline=OUT, w=2)
    elif kind == "music":
        for k in range(2): pen.text((x + k * 40, y - k * 30 + bob), "♪", F("BOOKOSB.TTF", 60 * s), fill=OUT, alpha=230)


def sunburst(img, x, y, u, t):
    if u <= 0: return img
    lay = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(lay); R = 2400
    for i in range(18):
        a = t * 0.25 + i * math.pi / 9; b = a + math.pi / 18
        d.polygon([(x, y), (x + R * math.cos(a), y + R * math.sin(a)), (x + R * math.cos(b), y + R * math.sin(b))], fill=(int(90 * u), int(64 * u), int(20 * u)))
    return ImageChops.screen(img, lay)


def apply(img, gags, t, start):
    """camera punch / shake / sunburst on the image, then bubbles + symbols on top"""
    zoom = 1.0; sx = sy = 0.0
    for g in gags:
        if g[0] == "punch":
            u = t - (g[1] - start)
            if 0 <= u < 0.6: zoom *= 1 + g[2] * (min(1, u / 0.06) if u < 0.06 else math.exp(-(u - 0.06) / 0.16))
        elif g[0] == "shake":
            u = t - (g[1] - start)
            if 0 <= u < g[2]:
                e = g[3] * (1 - u / g[2]); sx += e * math.sin(u * 91); sy += e * math.cos(u * 73)
        elif g[0] == "sun":
            t0, t1 = g[3] - start, g[4] - start
            if t0 <= t < t1: img = sunburst(img, g[1], g[2], min(1, (t - t0) / 0.2, (t1 - t) / 0.3), t)
    if zoom != 1.0 or sx or sy:
        z = max(zoom, 1 + 2.2 * max(abs(sx), abs(sy)) / W)
        zw, zh = round(W * z), round(H * z); im2 = img.resize((zw, zh), Image.BICUBIC)
        cx = int(clamp((zw - W) / 2 + sx, 0, zw - W)); cy = int(clamp((zh - H) / 2 + sy, 0, zh - H)); img = im2.crop((cx, cy, cx + W, cy + H))
    pen = Pen(); drew = False
    for g in gags:
        if g[0] == "b":
            _, x, y, text, t0, t1 = g[:6]; tail = g[6] if len(g) > 6 else "l"
            if t0 - start <= t < t1 - start: bubble(pen, x, y, text, (t - (t0 - start)) / 0.25 if t < t1 - start - 0.15 else (t1 - start - t) / 0.15, tail); drew = True
        elif g[0] == "s":
            _, kind, x, y, t0, t1 = g
            if t0 - start <= t < t1 - start: symbol(pen, kind, x, y, (t - (t0 - start)) / 0.25, t); drew = True
    if drew:
        base = img.convert("RGBA"); base.alpha_composite(pen.result()); img = base.convert("RGB")
    return img


def sfx_of(gags):
    """sound cues implied by the gags: [(abs time, name, gain)]"""
    out = []
    for g in gags:
        if g[0] == "b": out.append((g[4], "file:pop", 0.30))
        elif g[0] == "s": out.append((g[4], {"!": "file:ding", "?": "file:boing", "sweat": "file:squelch", "stars": "file:boing", "zzz": "file:tick",
                                             "anger": "file:thud", "spark": "file:ting", "music": "file:ting", "heart": "file:ting"}.get(g[1], "file:pop"), 0.25))
        elif g[0] == "sun": out.append((g[3], "file:sting", 0.30))
        elif g[0] == "punch": out.append((g[1], "file:whoosh_hi", 0.22))
        elif g[0] == "shake": out.append((g[1], "file:boom", 0.35))
        elif g[0] == "sfx": out.append((g[1], g[2], g[3]))
    return out
