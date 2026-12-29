# -*- coding: utf-8 -*-
"""v16 — powder smoke, fire glow and mist from soft noise sprites (no more flat ellipses)"""
import math, random
import cv2
import numpy as np
from PIL import Image
from ink import SS, W, H
_P = {}
def _noise(n, seed):
    r = np.random.default_rng(seed); a = np.zeros((n, n), np.float32)
    for k, w in ((4, 1.0), (8, .6), (16, .36), (32, .2)): a += w * cv2.resize(r.normal(0, 1, (k + 3, k + 3)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC)
    return (a - a.min()) / (a.max() - a.min())
def sprite(i, col, lit=(255, 252, 244), dark=.70):
    k = (i, col, dark)
    if k not in _P:
        n = 256; y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1; d = np.sqrt(x * x + y * y); q = _noise(n, 40 + i); a = np.clip((1.02 - d - .55 * (1 - q)) * 2.1, 0, 1) ** 1.25; g = np.clip(.62 - .45 * y - .25 * x + .35 * (q - .5), 0, 1)[..., None]; c = np.array(col, np.float32); rgb = c * dark * (1 - g) + np.array(lit, np.float32) * .35 * g + c * .65 * g; _P[k] = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8), "RGBA")
    return _P[k]
_Q = {}
def puff(pen, x, y, R, alpha, col=(226, 222, 214), i=0, squash=.8, dark=.70):
    """one cloud of smoke of radius R (px) at x, y"""
    if alpha < 4 or R < 4 or x + R < 0 or x - R > W or y + R < 0 or y - R > H: return
    w = max(8, int(R * 2 * SS / 12) * 12); al = max(1, int(alpha / 12)) * 12; k = (i % 7, col, dark, w, al, squash)
    if k not in _Q:
        if len(_Q) > 900: _Q.clear()
        s = sprite(i % 7, col, dark=dark).resize((w, max(4, int(w * squash))), Image.BILINEAR); s.putalpha(s.getchannel("A").point(lambda v: v * al // 255)); _Q[k] = s
    s = _Q[k]; bx, by = int(x * SS - s.width / 2), int(y * SS - s.height / 2); cx, cy = max(0, -bx), max(0, -by)
    if bx < pen.img.width and by < pen.img.height and cx < s.width and cy < s.height: pen.img.alpha_composite(s, (max(0, bx), max(0, by)), (cx, cy))
_L = {}
def glow(pen, x, y, R, a=150, col=(255, 178, 84)):
    """soft light of a flash or a fire"""
    w = max(16, int(R * 2 * SS / 16) * 16); k = (w, int(a / 8), col)
    if k not in _L:
        if len(_L) > 300: _L.clear()
        n = 128; y_, x_ = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1; g = np.clip(1 - np.sqrt(x_ * x_ + y_ * y_), 0, 1) ** 2.0 * a; _L[k] = Image.fromarray(np.dstack([np.full((n, n), c, np.float32) for c in col] + [g]).astype(np.uint8), "RGBA").resize((w, w), Image.BILINEAR)
    s = _L[k]; bx, by = int(x * SS - w / 2), int(y * SS - w / 2); cx, cy = max(0, -bx), max(0, -by)
    if bx < pen.img.width and by < pen.img.height and cx < w and cy < w: pen.img.alpha_composite(s, (max(0, bx), max(0, by)), (cx, cy))
def powder(pen, a, b, h, s, seed=0):
    """what an arquebus leaves: a flash, a thick jet, then a slow drifting cloud"""
    r = random.Random(seed); dx, dy = b[0] - a[0], b[1] - a[1]; L = max(1, math.hypot(dx, dy)); dx, dy = dx / L, dy / L
    if s < .10: glow(pen, a[0], a[1], h * .75, 210 * (1 - s / .10) + 30)
    for i in range(7): u = min(1, s / .45) ** .55; R = h * (.07 + .17 * u + .06 * s) * r.uniform(.75, 1.25); q = h * (.08 + .50 * u * (i + 1) / 7 + .06 * s); puff(pen, a[0] + dx * q + r.uniform(-.05, .05) * h + 16 * s, a[1] + dy * q - h * .07 * s - r.uniform(-.02, .07) * h, R, 205 * max(0, 1 - s / 2.6) ** .8, i=i + seed)
