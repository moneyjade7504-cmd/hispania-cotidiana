# -*- coding: utf-8 -*-
"""EP003 · Ink Animatic · full episode (12:32).

P0 (0–55.4 s) reuses the approved test scenes from p0.py (SC_001–SC_017). From 55.4 s on, every scene follows the
v3 cut points (aligned to real pauses in the voice) and is described as data: a template + parameters.

    python full.py stills [P2|ids|times]   -> 12_QC/full_<tag>.png
    python full.py render --jobs 8          -> 11_EXPORT/full_video.mp4
"""
import sys, json, math, subprocess
from functools import lru_cache
from multiprocessing import Pool
from anim import *
import p0

CUTS = json.loads((ROOT / '07_SCENE_MAP' / 'cuts_v3.json').read_text())
TOTAL = 752.21

# ---------------------------------------------------------------- geography
PL = {'Emporion': (3.12, 42.13), 'Cartago Nova': (-0.98, 37.6), 'Ilipa': (-5.95, 37.5), 'Itálica': (-6.04, 37.44), 'Gades': (-6.29, 36.53),
      'Numancia': (-2.44, 41.81), 'Segeda': (-1.62, 41.33), 'Cauca': (-4.52, 41.22), 'Osca': (-0.41, 42.14), 'Ilerda': (0.62, 41.62),
      'Munda': (-4.7, 37.45), 'Tarraco': (1.25, 41.12), 'León': (-5.57, 42.6), 'Emerita Augusta': (-6.34, 38.92), 'Sagunto': (-0.27, 39.68)}
CARTH_IB = [(-7.4, 37.2), (-6.3, 38.0), (-4.6, 38.4), (-2.9, 38.6), (-1.3, 39.2), (0.0, 40.2), (0.9, 40.8), (1.6, 40.5), (0.3, 38.7), (-0.6, 37.9), (-1.6, 36.9), (-2.6, 36.5), (-4.6, 36.3), (-6.0, 35.9), (-6.9, 36.6)]
CITERIOR = [(3.4, 42.5), (1.0, 42.6), (-0.5, 42.1), (-1.0, 41.0), (-1.5, 39.5), (-2.0, 38.4), (-1.3, 37.3), (0.3, 38.8), (0.7, 40.4), (1.6, 41.2), (3.4, 41.9)]
ULTERIOR = [(-1.9, 37.4), (-2.3, 38.3), (-4.0, 38.5), (-6.0, 38.1), (-7.1, 37.3), (-6.4, 36.5), (-5.3, 35.9), (-4.0, 36.5), (-2.6, 36.6)]
ALL_IB = [(-10, 44.5), (4.5, 44.5), (4.5, 35.5), (-10, 35.5)]
NORTH = [(-9.4, 43.3), (-8.0, 43.9), (-5.5, 43.7), (-3.0, 43.6), (-1.7, 43.45), (-2.4, 42.6), (-4.5, 42.4), (-6.5, 42.2), (-8.6, 41.9), (-9.4, 42.2)]
PEOPLES = [('íberos', 0.2, 40.3), ('celtíberos', -2.3, 41.3), ('lusitanos', -7.4, 39.6), ('vacceos', -4.8, 41.9), ('cántabros', -4.1, 43.05), ('astures', -6.1, 43.15)]
ROME = (12.5, 41.9); MACEDONIA = (22.4, 40.9)


def R(n): return p0.regions(n)


# ---------------------------------------------------------------- template helpers
def env_bg(name, t, pan=0.0):
    """environment backgrounds (Scene Bible). returns (frame array, pen with back layers already composited)"""
    tt = on_threes(t); pen = Pen(boil=boil_of(t))
    if name in ('ridge', 'ridge_day', 'meseta', 'plain'):
        dusk = name == 'ridge'
        fr = p0.sky(mix(NIGHT, INDIGO, .35), mix(INDIGO_L, PAPER, .45)) if dusk else p0.sky(PAPER_HI, mix(PAPER, ASH, .3))
        mountains(pen, 640, 150 if name != 'meseta' else 90, mix(INDIGO_L, ASH, .5) if dusk else mix(ASH, PAPER, .25), 3, n=8)
        mid = mix(STONE, NIGHT, .25) if dusk else (mix(SEPIA_L, ASH, .4) if name == 'meseta' else STONE)
        pts = [(-60, H + 20)] + [(-60 + i * 140 - (pan * .5) % 140, 790 - 30 * math.sin(i * .9)) for i in range(17)] + [(W + 60, H + 20)]
        pen.poly(pts, mid, INK, 3)
        ground_band(pen, 880, mix(CHAR, NIGHT, .3) if dusk else (SEPIA_L if name in ('meseta', 'plain') else mix(STONE, CHAR, .35)), 860)
    elif name == 'valley':
        fr = p0.sky(mix(ASH, PAPER, .4), PAPER_HI)
        mountains(pen, 520, 260, mix(ASH, PAPER, .2), 11, n=6, jag=1.6)
        pen.poly([(-40, -20), (560, -20), (640, 300), (700, 620), (760, 900), (-40, H + 20)], STONE, INK, 3)
        pen.poly([(W + 40, -20), (1300, -20), (1240, 320), (1170, 640), (1120, 900), (W + 40, H + 20)], mix(STONE, CHAR, .4), INK, 3)
        pen.poly([(700, 900), (1120, 900), (1300, H + 20), (520, H + 20)], SEPIA_L, INK, 3)
        for kk in range(3): x = (t * 40 * (kk + 1)) % (W + 800) - 400; pen.ellipse(x + kk * 500, 640 + kk * 120, 620, 26, PAPER_HI + (70,), None, 0, jit=0)
    elif name == 'north':
        fr = p0.sky(mix(ASH, INDIGO_L, .3), PAPER_HI)
        mountains(pen, 520, 320, mix(STONE, INDIGO_L, .3), 21, n=6, jag=1.8)
        mountains(pen, 700, 220, mix(STONE, CHAR, .3), 23, n=7, jag=1.4)
        for i in range(14): xx = i * 150 - (pan * .7) % 150; pen.poly([(xx, 900), (xx + 40, 760), (xx + 80, 900)], mix(CHAR, INDIGO_D, .3), INK, 2)
        ground_band(pen, 900, mix(STONE, CHAR, .45))
    elif name == 'river':
        fr = p0.sky(PAPER_HI, mix(PAPER, ASH, .3))
        mountains(pen, 640, 70, mix(ASH, PAPER, .3), 5, n=9)
        ground_band(pen, 700, mix(SEPIA_L, PAPER, .3)); pen.poly([(-40, 800), (W + 40, 760), (W + 40, 860), (-40, 900)], mix(INDIGO, ASH, .3), INK, 3)
        for r in range(2): pen.line([(x, 820 + r * 30 + 5 * math.sin(x / 70 + tt * 3)) for x in range(-20, W + 40, 40)], INDIGO_L, 2, second=False)
        ground_band(pen, 900, SEPIA_L, 880)
    elif name == 'senate':
        fr = np.full((H, W, 3), mix(PAPER, ASH, .35), np.uint8)
        for i in range(7): xx = 80 + i * 290; pen.poly([(xx, 900), (xx + 60, 900), (xx + 60, 120), (xx, 120)], PAPER_HI, INK, 3); pen.poly([(xx - 14, 120), (xx + 74, 120), (xx + 74, 96), (xx - 14, 96)], PAPER_HI, INK, 2.4)
        pen.poly([(-40, 96), (W + 40, 96), (W + 40, 40), (-40, 40)], ASH, INK, 3)
        for r in range(3): pen.poly([(-40, 700 + r * 70), (W + 40, 700 + r * 70), (W + 40, 740 + r * 70), (-40, 740 + r * 70)], mix(SEPIA_L, PAPER, .4), INK, 2.4)
        ground_band(pen, 900, mix(STONE, PAPER, .3))
    elif name == 'camp':
        fr = p0.sky(PAPER_HI, mix(PAPER, ASH, .3)); mountains(pen, 640, 110, mix(ASH, PAPER, .25), 8, n=8)
        ground_band(pen, 760, SEPIA_L, 740)
        for i in range(7): tent(pen, 160 + i * 260, 780, 1.0)
        palisade(pen, -40, W + 40, 860, 90)
        ground_band(pen, 900, mix(SEPIA_L, STONE, .3), 880)
    elif name == 'night':
        fr = np.full((H, W, 3), NIGHT, np.uint8)
        yy, xx = np.mgrid[0:H, 0:W]; g = np.clip(1 - np.hypot(xx - W / 2, yy - 700) / 900, 0, 1)[..., None] ** 1.5
        fr = (fr * (1 - g * .5) + np.array(mix(SEPIA, NIGHT, .3), np.float32) * g * .5).astype(np.uint8)
        ground_band(pen, 900, mix(NIGHT, INK, .4))
    elif name == 'field':
        fr = p0.sky(PAPER_HI, mix(PAPER, SEPIA_L, .3)); mountains(pen, 620, 90, mix(ASH, PAPER, .25), 13, n=8)
        ground_band(pen, 700, mix(SEPIA_L, PAPER, .2), 690)
        for i in range(9): pen.line([(-40, 720 + i * 40), (W + 40, 716 + i * 42)], SEPIA + (150,), 2, second=False)
        house(pen, 1500, 700, 140, 80); house(pen, 1680, 700, 110, 70)
    elif name == 'city':  # Roman provincial city (Mérida / Itálica)
        fr = p0.sky(PAPER_HI, mix(PAPER, SEPIA_L, .35)); mountains(pen, 600, 80, mix(ASH, PAPER, .3), 17, n=8)
        ground_band(pen, 720, mix(SEPIA_L, PAPER, .25))
        temple(pen, 1350, 700, 1.1); house(pen, 300, 700, 180, 100); house(pen, 520, 700, 150, 90); house(pen, 1700, 700, 160, 90)
        pen.poly([(-40, 820), (W + 40, 800), (W + 40, 900), (-40, 920)], mix(INDIGO, ASH, .35), INK, 3)
        bridge(pen, 140, 1240, 880, n=6)
        ground_band(pen, 960, SEPIA_L, 950)
    elif name == 'hilltown' or name == 'numancia':
        dusk = name == 'hilltown'
        fr = p0.sky(mix(SEPIA, NIGHT, .35), mix(SEPIA_L, PAPER, .4)) if dusk else p0.sky(mix(ASH, PAPER, .3), PAPER_HI)
        mountains(pen, 640, 140, mix(STONE, SEPIA, .3), 7, n=8)
        pen.poly([(-40, H + 20), (-40, 900), (500, 760), (820, 520), (1180, 500), (1500, 740), (W + 40, 860), (W + 40, H + 20)], SEPIA, INK, 3)
        pen.poly([(800, 540), (1200, 520), (1210, 440), (790, 456)], STONE, INK, 3)
        for i in range(10): pen.poly([(800 + i * 40, 456 - i * 1.6), (822 + i * 40, 456 - i * 1.6), (822 + i * 40, 436 - i * 1.6), (800 + i * 40, 436 - i * 1.6)], STONE, INK, 2)
        for i, (x, w_, h_) in enumerate(((860, 90, 60), (980, 110, 70), (1100, 80, 56))):
            pen.poly([(x, 450), (x + w_, 446), (x + w_, 446 - h_), (x, 450 - h_)], SEPIA_L, INK, 2.6)
            if dusk: smoke(pen, x + w_ / 2, 446 - h_ - 20, 1.0, t + i * .3, 3)
    elif name == 'paper':
        fr = p0.portrait_bg(t)
    elif name == 'dark':
        fr = p0.portrait_bg(t); fr = (fr.astype(np.float32) * .55 + np.array(NIGHT, np.float32) * .45).astype(np.uint8)
    else:
        raise KeyError(name)
    return fr, pen


def place_figs(pen, figs, t, d):
    tt = on_threes(t)
    for f in figs:
        kind, x, g, h = f['kind'], f['x'], f.get('g', 900), f.get('h', 340)
        if tt < f.get('t0', 0) or tt > f.get('t1', 1e9): continue
        lt = tt - f.get('t0', 0)
        x = x + f.get('vx', 0) * lt
        if f.get('enter'): x = lerp(f['enter'], x, ease_out(prog(lt, 0, .5)))
        kw = dict(f.get('kw', {}))
        if f.get('vx'): kw.setdefault('walk', lt * 1.6 + f.get('ph', 0))
        u = (lt * f.get('speed', .8) + f.get('ph', 0)) % 1
        P = act(f.get('a', 'stand'), u, **kw)
        if f.get('sil'): P['silhouette'] = f['sil']
        figure(pen, kind, x, g, h, P, flip=f.get('flip', False))


def crowd(kind, n, x0, dx, g=900, h=300, dg=0, **k):
    return [dict(kind=kind, x=x0 + i * dx, g=g + i * dg, h=h, ph=i * .37, **k) for i in range(n)]


def overlays(pen, t, spec):
    if spec.get('date'): date_card(pen, 90, 80, spec['date'], 52, int(255 * prog(t, .1, .4)))
    if spec.get('card'): label_card(pen, W / 2, 140, spec['card'], 48, int(255 * prog(t, spec.get('card_t', .4), spec.get('card_t', .4) + .3)))
    if spec.get('name'):
        nm = spec['name']; date_card(pen, 90, H - 200, nm, 50, int(255 * prog(t, .3, .6)), accent=spec.get('accent', INDIGO))
    for s in spec.get('seals', []):  # (t0, x, y, r, text, color)
        t0, x, y, r, txt = s[:5]; colr = s[5] if len(s) > 5 else INDIGO
        if t >= t0: sc = 1 + 1.3 * (1 - ease_out(prog(t, t0, t0 + .2))); seal(pen, x, y, r * sc, txt, colr, fsize=r * .55 * sc)
    for s in spec.get('texts', []):  # (t0, x, y, text, size, color)
        t0, x, y, txt, sz = s[:5]; colr = s[5] if len(s) > 5 else INK
        if t >= t0:
            light = sum(colr) > 500; sf = (INK if light else PAPER_HI) + (int(230 * prog(t, t0, t0 + .3)),)
            pen.text((x, y), txt, font('segoeuib.ttf', sz), colr + (int(255 * prog(t, t0, t0 + .3)),), stroke=5, stroke_fill=sf)


def T_env(t, d, s):
    pan = t * s.get('pan', 0)
    fr, pen = env_bg(s['env'], t, pan)
    tt = on_threes(t)
    for pr in s.get('props', []):
        kind = pr[0]
        if kind == 'elephant': elephant(pen, pr[1] + pr[4] * tt, pr[2], pr[3], phase=tt * 1.2, flip=pr[4] < 0)
        elif kind == 'wall': wall(pen, *pr[1:])
        elif kind == 'tower': tower(pen, *pr[1:])
        elif kind == 'palisade': palisade(pen, *pr[1:])
        elif kind == 'fire': flames(pen, pr[1], pr[2], pr[3], t)
        elif kind == 'smoke': smoke(pen, pr[1], pr[2], pr[3], t)
        elif kind == 'tent': tent(pen, pr[1], pr[2], pr[3])
        elif kind == 'scroll': scroll(pen, *pr[1:])
        elif kind == 'coins': coins(pen, pr[1], pr[2], 9, pr[3])
        elif kind == 'horse': sd = horse(pen, pr[1] + pr[4] * tt, pr[2], pr[3], phase=tt * 1.6, color=ASH, flip=pr[4] < 0)
        elif kind == 'galley':
            gx = pr[1] + pr[3] * tt; y = pr[2]
            for i in range(9): pen.line([(gx - 320 + i * 72, y + 60), (gx - 360 + i * 72 + 20 * math.sin(tt * 4 + i), y + 140)], SEPIA_D, 5)
            pen.poly([(gx - 400, y), (gx + 360, y), (gx + 470, y - 40), (gx + 520, y - 30), (gx + 470, y + 50), (gx + 380, y + 80), (gx - 420, y + 80)], SEPIA_D, INK, 4)
            pen.line([(gx - 410, y + 22), (gx + 440, y + 22)], INDIGO, 8); pen.ellipse(gx + 380, y + 30, 16, 11, PAPER_HI, INK, 2.4)
        elif kind == 'sea':
            pen.poly([(-20, pr[1]), (W + 20, pr[1]), (W + 20, pr[2]), (-20, pr[2])], mix(INDIGO, ASH, .25), INK, 3)
            for r in range(3): pen.line([(x, pr[1] + 30 + r * 40 + 6 * math.sin(x / 80 + tt * 3 + r)) for x in range(-20, W + 40, 40)], mix(INDIGO_L, PAPER, .3), 2.2, second=False)
        elif kind == 'calendar':
            fr2, pen2, _ = p0.desk(t, cover=0.0, reveal_stamp=1.0); fr = p0.over(fr2, pen2); pen = Pen(boil=boil_of(t))
    place_figs(pen, s.get('figs', []), t, d)
    for pr in s.get('front', []):
        if pr[0] == 'fire': flames(pen, pr[1], pr[2], pr[3], t)
        elif pr[0] == 'smoke': smoke(pen, pr[1], pr[2], pr[3], t)
        elif pr[0] == 'wall': wall(pen, *pr[1:])
    overlays(pen, t, s)
    fr = p0.over(fr, pen)
    z = s.get('zoom', 0)
    if z: fr = Cam(s.get('zx', .5), s.get('zy', .5), 1 / (1 + z * ease_io(t / d))).shoot(Image.fromarray(fr))
    return fr


def T_map(t, d, s):
    view = s.get('view', 'I'); v, img, lm = {'I': p0.MAP_I, 'M': p0.MAP_M, 'W': p0.MAP_W}[view]()
    c0 = s.get('cam', (-3.6, 40.0, 1.0)); c1 = s.get('cam1', c0)
    a = v.f(c0[0], c0[1]); b = v.f(c1[0], c1[1])
    cam = cam_lerp((a[0], a[1], c0[2]), (b[0], b[1], c1[2]), ease_io(prog(t, s.get('ct0', 0), s.get('ct1', d))))
    fr = cam.shoot(img)
    for wv in s.get('wash', []):  # (polys, color, t0, reveal_dur)
        polys, colr, t0 = wv[0], wv[1], wv[2] if len(wv) > 2 else 0
        if t >= t0:
            rv = ease_io(prog(t, t0, t0 + (wv[3] if len(wv) > 3 else .01)))
            fr = p0.wash(fr, cam, v, lm, polys, colr, .5, reveal=rv, direction=wv[4] if len(wv) > 4 else (1, 0))
    pen = Pen(boil=boil_of(t)); tt = on_threes(t)
    for ar in s.get('arrows', []):  # (pts lonlat, t0, t1, color)
        pts, t0, t1 = ar[0], ar[1], ar[2]; colr = ar[3] if len(ar) > 3 else INDIGO_D
        if t < t0: continue
        P = [cam.pt(*v.f(*q)) for q in pts]; u = ease_io(prog(t, t0, t1)); L = [0]
        for i in range(1, len(P)): L.append(L[-1] + math.dist(P[i - 1], P[i]))
        cut = L[-1] * u; Q = [P[0]]
        for i in range(1, len(P)):
            if L[i] <= cut: Q.append(P[i])
            else: f = (cut - L[i - 1]) / max(1e-3, L[i] - L[i - 1]); Q.append((lerp(P[i - 1][0], P[i][0], f), lerp(P[i - 1][1], P[i][1], f))); break
        if len(Q) > 1:
            pen.line(Q, colr, 9); e = Q[-1]; pr = Q[-2]; ang = math.atan2(e[1] - pr[1], e[0] - pr[0])
            pen.poly([(e[0] + 26 * math.cos(ang), e[1] + 26 * math.sin(ang)), (e[0] + 20 * math.cos(ang + 2.4), e[1] + 20 * math.sin(ang + 2.4)), (e[0] + 20 * math.cos(ang - 2.4), e[1] + 20 * math.sin(ang - 2.4))], colr, INK, 2)
    for p in s.get('pins', []):  # (name, t0[, kind, sub])
        name, t0 = p[0], p[1]; kind = p[2] if len(p) > 2 else 'city'
        if t < t0: continue
        lon, lat = PL.get(name, (None, None)) if len(p) < 5 else p[4]
        x, y = cam.pt(*v.f(lon, lat)); u = back_out(prog(t, t0, t0 + .3))
        if kind == 'battle':
            for sgn in (-1, 1): pen.line([(x - 16 * u, y - 16 * sgn * u), (x + 16 * u, y + 16 * sgn * u)], INK, 6)
        elif kind == 'fire': flames(pen, x, y + 10, .55, t)
        else: pen.ellipse(x, y, 13 * u, 13 * u, INDIGO if kind == 'city' else SEPIA_D, INK, 3); pen.ellipse(x, y, 4 * u, 4 * u, PAPER_HI, None, 0)
        sub = p[3] if len(p) > 3 and p[3] else None
        pen.text((x, y - 40), name, font('segoeuib.ttf', 36), INK + (int(255 * min(1, u)),), stroke=5, stroke_fill=PAPER_HI)
        if sub: pen.text((x, y + 38), sub, font('segoeui.ttf', 28), CHAR + (int(255 * min(1, u)),), stroke=4, stroke_fill=PAPER_HI)
    for lb in s.get('labels', []):  # (text, lon, lat, t0, size, color)
        txt, lon, lat, t0 = lb[:4]
        if t < t0: continue
        sz = lb[4] if len(lb) > 4 else 40; colr = lb[5] if len(lb) > 5 else SEPIA_D
        x, y = cam.pt(*v.f(lon, lat)); pen.text((x, y), txt, font('segoeuib.ttf', sz), colr + (int(255 * prog(t, t0, t0 + .3)),), stroke=5, stroke_fill=PAPER_HI + (200,))
    if s.get('counter'):
        a0, a1, t0, t1, fmt = s['counter']; val = int(round(lerp(a0, a1, ease_io(prog(t, t0, t1))))); date_card(pen, 90, 80, fmt.format(val), 60)
    overlays(pen, t, s)
    return p0.over(fr, pen)


def T_portrait(t, d, s):
    """single character, medium/close shot, with expression keys [(t, {pose kw})]"""
    fr, pen = env_bg(s.get('env', 'paper'), t)
    tt = on_threes(t); kw = {}
    for kt, kk in s.get('keys', [(0, {})]):
        if tt >= kt: kw = kk
    u = (tt * .8) % 1; P = act(s.get('a', 'stand'), u, **{**s.get('kw', {}), **kw})
    figure(pen, s['kind'], s.get('x', W * .42), s.get('g', 1500), s.get('h', 1060), P, flip=s.get('flip', False))
    if s.get('figs'): place_figs(pen, s['figs'], t, d)
    overlays(pen, t, s)
    fr = p0.over(fr, pen)
    z = s.get('zoom', .06)
    return Cam(.5, .5, 1 / (1 + z * ease_io(t / d))).shoot(Image.fromarray(fr)) if z else fr


def T_duo(t, d, s):
    fr, pen = env_bg(s.get('env', 'paper'), t); tt = on_threes(t)
    for side in ('A', 'B'):
        c = s[side]; kw = {}
        for kt, kk in c.get('keys', [(0, {})]):
            if tt >= kt: kw = kk
        P = act(c.get('a', 'stand'), (tt * .8 + (.5 if side == 'B' else 0)) % 1, **{**c.get('kw', {}), **kw})
        figure(pen, c['kind'], c.get('x', 560 if side == 'A' else 1360), c.get('g', 1420), c.get('h', 1000), P, flip=(side == 'B'))
    if s.get('mid'):
        m = s['mid']
        if m == 'scroll': scroll(pen, W / 2, 620, 300, 180, 3, 'FOEDVS')
        elif m == 'coins': coins(pen, W / 2, 760, 9, 1.4)
    overlays(pen, t, s)
    fr = p0.over(fr, pen)
    return Cam(.5, .5, 1 / (1 + .06 * ease_io(t / d))).shoot(Image.fromarray(fr))


def T_reason(t, d, s):
    fr = p0.table_iberia(t); pen = Pen(boil=boil_of(t)); tt = on_threes(t)
    sc = 1 + 1.4 * (1 - ease_out(prog(tt, .15, .4)))
    pen.ellipse(W / 2, 700, 150, 30, INK + (70,), None, 0); seal(pen, W / 2, 520, 170 * sc, s['num'], INDIGO, fsize=120 * sc)
    if t > .6:
        a = int(255 * prog(t, .6, .9)); label_card(pen, W / 2, 830, s['title'], 60, a)
    return p0.over(fr, pen)


def T_text(t, d, s):
    fr = p0.portrait_bg(t); pen = Pen(boil=boil_of(t))
    for i, (txt, sz, colr) in enumerate(s['lines']):
        t0 = s.get('t0', .2) + i * s.get('step', .6); a = int(255 * prog(t, t0, t0 + .3))
        pen.text((W / 2, s.get('y', 420) + i * s.get('dy', 130)), txt, font('segoeuib.ttf', sz), colr + (a,))
    for st in s.get('stamp', []):
        t0, txt = st
        if t >= t0:
            sc = 1 + 1.2 * (1 - ease_out(prog(t, t0, t0 + .2))); x, y = W / 2 + 330, 640
            pen.poly([(x - 210 * sc, y - 50 * sc), (x + 210 * sc, y - 50 * sc), (x + 210 * sc, y + 50 * sc), (x - 210 * sc, y + 50 * sc)], None, INDIGO, 7)
            pen.text((x, y), txt, font('segoeuib.ttf', 56 * sc), INDIGO)
    overlays(pen, t, s)
    return p0.over(fr, pen)


def T_siege(t, d, s):
    """top-down diagram of Scipio's ring around Numancia (Appian: 7 camps, ~9 km wall, towers)."""
    fr = np.asarray(paper(seed=21), np.uint8).copy(); pen = Pen(boil=boil_of(t)); tt = on_threes(t)
    cx, cy = W / 2, H / 2 + 20
    pen.poly([(-40, 300), (W + 40, 260), (W + 40, 330), (-40, 370)], mix(INDIGO, ASH, .4), INK, 3)  # Duero
    pen.text((260, 300), 'Duero', font('georgiai.ttf', 40), INDIGO_D)
    pen.ellipse(cx, cy, 230, 170, mix(SEPIA_L, PAPER, .3), INK, 3); pen.ellipse(cx, cy, 120, 90, SEPIA, INK, 3)
    pen.text((cx, cy), 'NUMANCIA', font('segoeuib.ttf', 40), INK)
    u = ease_io(prog(t, s.get('ring0', .3), s.get('ring1', 2.4)))
    if u > 0:
        n = 72; pts = [(cx + 520 * math.cos(2 * math.pi * i / n) * (1 + .05 * math.sin(i * .7)), cy + 360 * math.sin(2 * math.pi * i / n)) for i in range(int(n * u) + 1)]
        if len(pts) > 1: pen.line(pts, INDIGO, 12)
        for i in range(7):
            if u > i / 7: a = 2 * math.pi * (i + .5) / 7; x, y = cx + 600 * math.cos(a), cy + 430 * math.sin(a); pen.poly([(x - 50, y - 34), (x + 50, y - 34), (x + 50, y + 34), (x - 50, y + 34)], INDIGO_L, INK, 3); pen.text((x, y), 'castra', font('segoeui.ttf', 22), INK)
        for i in range(0, n, 6):
            if i / n < u: a = 2 * math.pi * i / n; x, y = cx + 520 * math.cos(a) * (1 + .05 * math.sin(i * .7)), cy + 360 * math.sin(a); pen.poly([(x - 8, y - 8), (x + 8, y - 8), (x + 8, y + 8), (x - 8, y + 8)], INDIGO_D, INK, 1.6)
    if s.get('river_block') and t > s['river_block']:
        for x in (cx - 560, cx + 560): pen.line([(x, 250), (x, 380)], INDIGO_D, 14)
    overlays(pen, t, s)
    return p0.over(fr, pen)


def T_p0(t, d, s):
    return p0.FUN[s['sc']](t + s.get('off', 0), s.get('d', d))


TPL = {'env': T_env, 'map': T_map, 'portrait': T_portrait, 'duo': T_duo, 'reason': T_reason, 'text': T_text, 'siege': T_siege, 'p0': T_p0}
from scenes import SCENES   # noqa: E402  (the data table)


def timeline():
    tl = [(sid, a, b, dict(tpl='p0', sc=sid)) for sid, a, b in p0.SC[:17]]
    first = True
    for cid, a, b in CUTS:
        if first: a = 55.4; first = False
        tl.append((cid, a, b, SCENES.get(cid, dict(tpl='text', lines=[(cid, 80, INK)]))))
    return tl


TL = timeline()


def frame_at(T):
    for sid, a, b, s in TL:
        if a <= T < b or sid == TL[-1][0]:
            try: fr = TPL[s['tpl']](T - a, b - a, s)
            except Exception as e: raise RuntimeError(f'{sid} @ {T:.2f}: {e}') from e
            break
    if T > TOTAL - .8: fr = (fr.astype(np.float32) * (1 - prog(T, TOTAL - .8, TOTAL))).astype(np.uint8)
    return p0.grain(p0.with_paper(fr, .25), T)


def render_chunk(args):
    i0, i1, path = args
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for i in range(i0, i1): p.stdin.write(np.ascontiguousarray(frame_at(i / FPS)).tobytes())
    p.stdin.close(); p.wait(); return path


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'stills'
    qc = ROOT / '12_QC'; ex = ROOT / '11_EXPORT'
    if mode == 'stills':
        arg = sys.argv[2] if len(sys.argv) > 2 else 'all'
        sel = [x for x in TL if x[0] >= '0']
        if ',' in arg or arg[0].isdigit():
            ts = [float(x) for x in arg.split(',')]; tag = 'check'
        else:
            lo, hi = {'P1': (55, 62), 'P2': (61, 173), 'P3': (171, 205), 'P4': (204, 288), 'P5': (287, 338), 'P6': (337, 417), 'P7': (416, 568), 'P8': (567, 672), 'P9': (672, 753)}.get(arg, (0, 753))
            ts = [round(a + (b - a) * .65, 2) for sid, a, b, s in TL if a >= lo and b <= hi + 1]; tag = arg
        ims = [Image.fromarray(frame_at(t)).resize((480, 270), Image.LANCZOS) for t in ts]
        cols = 6; rows = (len(ims) + cols - 1) // cols; sheet = Image.new('RGB', (480 * cols, 270 * rows))
        for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * 480, (i // cols) * 270))
        out = qc / f'full_{tag}.png'; sheet.save(out); print(out, len(ts)); return
    jobs = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 8
    n = int(round(TOTAL * FPS)); nchunk = jobs * 4; step = math.ceil(n / nchunk); parts = ex / '_full_parts'; parts.mkdir(exist_ok=True)
    tasks = [(i, min(n, i + step), str(parts / f'f{i:06d}.mp4')) for i in range(0, n, step)]
    with Pool(jobs) as pool: outs = pool.map(render_chunk, tasks, chunksize=1)
    (parts / 'list.txt').write_text(''.join(f"file '{o}'\n" for o in outs))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(parts / 'list.txt'), '-c', 'copy', str(ex / 'full_video.mp4')], check=True)
    print('video', ex / 'full_video.mp4', n)


if __name__ == '__main__':
    main()
