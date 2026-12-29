def patch(p, subs):
    s=open(p,encoding='utf-8').read()
    for a,b in subs: assert s.count(a)==1,(p,a[:100],s.count(a)); s=s.replace(a,b)
    open(p,'w',encoding='utf-8',newline='').write(s)
patch('rig3.py',[('r = np.random.default_rng(16); n = 2400; a = cv2.GaussianBlur(r.normal(0, 1, (n, n)).astype(np.float32), (0, 0), sigmaX=9, sigmaY=1.6); b = cv2.GaussianBlur(r.normal(0, 1, (n, n)).astype(np.float32), (0, 0), 26); c = cv2.GaussianBlur(r.normal(0, 1, (n, n)).astype(np.float32), (0, 0), 1.3)',
 'r = np.random.default_rng(16); n = 1536; bl_ = lambda sx, sy: cv2.GaussianBlur(np.pad(r.normal(0, 1, (n, n)).astype(np.float32), 90, mode="wrap"), (0, 0), sigmaX=sx, sigmaY=sy)[90:-90, 90:-90]; a, b, c = bl_(9, 1.6), bl_(26, 26), bl_(1.3, 1.3)'),
 ('        if hh <= G.shape[0] and ww <= G.shape[1]: G = np.roll(np.roll(G, -oy, 0), -ox, 1)[:hh, :ww] if False else np.take(np.take(G, (np.arange(hh) + oy) % G.shape[0], 0), (np.arange(ww) + ox) % G.shape[1], 1); F = F * G\n','        F = F * np.take(np.take(G, (np.arange(hh) + oy) % G.shape[0], 0), (np.arange(ww) + ox) % G.shape[1], 1)\n')])
patch('fig3.py',[('(214, 92, 74), .20 if not fem else .30)','(214, 92, 74), .11 if not fem else .20)'),
 ('ring(.97, .36, .32, -.04), ring(1.05, .12, .11, -.05)], hair, own=False, n=18, k=3, caps=(False, True))\n                if st != "curly"','''ring(.97, .36, .32, -.04), ring(1.05, .12, .11, -.05)], hair, own=False, n=18, k=3, caps=(False, True))
                if facing > -.2 and sp["age"] < 64:      # the hair falls on the forehead in locks instead of ending like a cap
                    fz = [(-84, .60), (-70, .70), (-60, .63), (-44, .72), (-33, .655), (-14, .735), (-4, .66), (16, .74), (30, .665), (44, .73), (58, .63), (70, .70), (84, .60)]; fz = [(a + (int(sum(hair)) % 9 - 4), v + .012) for a, v in fz]; g_ = [(a, v) for a, v in fz if h.face(a, _v(v)) > -.05]
                    if len(g_) > 2: up_ = [at(a, .86, 1.10)[0] for a, v in g_[::-1]]; lo_ = [at(a, v, 1.085)[0] for a, v in g_]; rig.op_poly(lo_ + up_, rig.tone(hair, unit(F.f + F.u * .4)), None); rig.op_line(lo_, OUT, lw * 1.1)
                if st != "curly"''')])
patch('act3.py',[('P.update(R=(.105, .020, .592), L=(.120, -.045, .568), rd=(.15, 1, .05), ld=(.15, -1, .05), elbow=.75)','P.update(R=(.100, -.020, .598), L=(.122, .012, .570), rd=(.10, 1, .02), ld=(.10, -1, .02), fist=True, elbow=.75)')])
# soft smoke made of real noise
open('humo16.py','w',encoding='utf-8').write('''# -*- coding: utf-8 -*-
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
''')
s=open('act3.py',encoding='utf-8').read(); i=s.index('def powder(pen, a, b, h, s, seed=0):'); j=s.index('# ----',i); s=s[:i]+'from humo16 import powder\n\n\n'+s[j:]; open('act3.py','w',encoding='utf-8',newline='').write(s)
print('ok')
