# -*- coding: utf-8 -*-
"""EP003 · Ink Animatic · test block P0+P1 (0:00–1:01.65), scenes SC_001–SC_018 (07_SCENE_MAP/SCENE_MAP_P0_P1.md).

    python p0.py stills [t1,t2,...]     -> 12_QC/p0_stills.png (contact sheet)
    python p0.py render [--jobs 8]      -> 11_EXPORT/EP003_INK_test_P0_P1_1080p.mp4 (video only, then mix)
"""
import sys, os, json, subprocess, math
from functools import lru_cache
from multiprocessing import Pool
from anim import *

EPMAPS = EP / 'maps'
SC = [('SC_001', 0.0, 2.5), ('SC_002', 2.5, 5.4), ('SC_003', 5.4, 8.6), ('SC_004', 8.6, 11.0), ('SC_005', 11.0, 15.1), ('SC_006', 15.1, 19.2),
      ('SC_007', 19.2, 21.1), ('SC_008', 21.1, 23.7), ('SC_009', 23.7, 32.0), ('SC_010', 32.0, 35.3), ('SC_011', 35.3, 38.7), ('SC_012', 38.7, 41.6),
      ('SC_013', 41.6, 45.0), ('SC_014', 45.0, 47.3), ('SC_015', 47.3, 49.5), ('SC_016', 49.5, 51.3), ('SC_017', 51.3, 55.4), ('SC_018', 55.4, 61.65)]
TOTAL = 61.65


def regions(name):
    return [r['poly'] for r in json.loads((EPMAPS / name).read_text(encoding='utf-8'))['regions']]


# ---------------- maps (cached per process) ----------------
@lru_cache(maxsize=1)
def MAP_W():
    v = MapView((-11, 35.2, 12.5, 52.6))
    img, lm = render_map(v, rivers=('Loire', 'Seine', 'Rhône', 'Garonne', 'Ebro', 'Duero', 'Tajo', 'Guadalquivir', 'Rhine'),
                         labels=[dict(text='GALIA', lon=2.4, lat=46.9, size=92, spaced=True, color=CHAR), dict(text='HISPANIA', lon=-4.2, lat=39.9, size=92, spaced=True, color=CHAR),
                                 dict(text='Océano Atlántico', lon=-8.8, lat=46.2, size=46, color=INDIGO_D, font='georgiai.ttf'),
                                 dict(text='Mar Mediterráneo', lon=6.5, lat=39.6, size=46, color=INDIGO_D, font='georgiai.ttf')])
    return v, img, lm


@lru_cache(maxsize=1)
def MAP_I():
    v = MapView((-10.2, 35.6, 4.6, 44.2))
    img, lm = render_map(v, rivers=('Ebro', 'Duero', 'Tajo', 'Guadalquivir', 'Guadiana'),
                         labels=[dict(text='Océano Atlántico', lon=-9.6, lat=37.4, size=50, color=INDIGO_D, font='georgiai.ttf'),
                                 dict(text='Mar Mediterráneo', lon=2.4, lat=38.6, size=50, color=INDIGO_D, font='georgiai.ttf')])
    return v, img, lm


@lru_cache(maxsize=1)
def MAP_M():
    v = MapView((-10.5, 27.5, 37.5, 47.5))
    img, lm = render_map(v, labels=[dict(text='Mare Nostrum', lon=17.5, lat=34.6, size=60, color=INDIGO_D, font='georgiai.ttf')])
    return v, img, lm


GREECE = [(19.4, 41.9), (22.6, 42.3), (26.6, 41.3), (26.1, 40.4), (24.0, 40.2), (23.9, 38.2), (23.2, 36.3), (21.5, 36.7), (21.0, 38.4), (19.6, 39.8)]


def wash(frame, cam, view, lm, polys, color, alpha=.55, reveal=1.0, direction=(1, 0), edge=True):
    """indigo/sepia ink wash: union of polygons, clipped to land, optional directional reveal"""
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for poly in polys:
        d.polygon([cam.pt(*view.f(lon, lat)) for lon, lat in poly], fill=255)
    M = np.asarray(m, np.float32) / 255 * (cam.mask(lm).astype(np.float32) / 255)
    if reveal < 1:
        ys, xs = np.nonzero(M > .5)
        if len(xs):
            proj = (xs * direction[0] + ys * direction[1]); lo, hi = proj.min(), proj.max()
            yy, xx = np.mgrid[0:H, 0:W]; P = (xx * direction[0] + yy * direction[1] - lo) / max(1, hi - lo)
            M *= np.clip((reveal * 1.15 - P) / .15, 0, 1)
    hat = ((np.add.outer(np.arange(H), np.arange(W)) % 14) < 2).astype(np.float32)
    A = M * (alpha + hat * .18)
    out = frame.astype(np.float32) * (1 - A[..., None]) + np.array(color, np.float32) * A[..., None]
    if edge:
        e = cv2.morphologyEx((M > .5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)).astype(np.float32)
        out = out * (1 - e[..., None] * .6) + np.array(mix(color, INK, .5), np.float32) * e[..., None] * .6
    return out.clip(0, 255).astype(np.uint8)


def over(frame, pen):
    lay = np.asarray(pen.result(), np.float32); a = lay[..., 3:4] / 255
    return (frame.astype(np.float32) * (1 - a) + lay[..., :3] * a).clip(0, 255).astype(np.uint8)


def sky(top, bottom, h=H):
    g = np.linspace(0, 1, h)[:, None, None]
    return (np.array(top, np.float32) * (1 - g) + np.array(bottom, np.float32) * g).repeat(W, 1).astype(np.uint8)


def with_paper(arr, k=.35):
    p = np.asarray(paper(), np.float32); m = p.mean(2, keepdims=True)
    return (arr.astype(np.float32) * (1 - k) + arr.astype(np.float32) * (m / 228) * k).clip(0, 255).astype(np.uint8)


# ---------------- scenes ----------------
def sc_001(t, d):
    v, img, lm = MAP_W(); g = v.f(2.4, 47.0)
    cam = cam_lerp((g[0], g[1], .52), (g[0], g[1], .46), ease_io(t / d)); fr = cam.shoot(img)
    pen = Pen(boil=boil_of(t)); tt = on_threes(t)
    x, y = cam.pt(*v.f(3.6, 46.4)); u = prog(tt, .35, .75); drop = (1 - ease_out(u)) * -260
    if tt >= .35:
        pen.ellipse(x, y + 22, 44 * (.6 + .4 * u), 12, INK + (int(90 * u),), None, 0); token(pen, x, y + drop, 1.6)
    date_card(pen, 90, 80, '58 a. C.', 64, int(255 * prog(t, .1, .4)))
    return over(fr, pen)


def ridge_scene(t, d, light=False, walkers=True):
    tt = on_threes(t); pan = t * 30
    fr = sky(mix(NIGHT, INDIGO, .35), mix(INDIGO_L, PAPER, .45)) if not light else sky(PAPER_HI, mix(PAPER, ASH, .35))
    pen = Pen(boil=boil_of(t))
    far = mix(INDIGO_L, ASH, .5) if not light else mix(ASH, PAPER, .3)
    mountains(pen, 640 + 0 * pan, 160, far, 3, n=7); fr = over(fr, pen); pen = Pen(boil=boil_of(t))
    mid = mix(STONE, NIGHT, .25) if not light else STONE
    pts = [(-60, H + 20)] + [(-60 + i * 140 - (pan * .5) % 140, 760 - 40 * math.sin(i * .9)) for i in range(17)] + [(W + 60, H + 20)]
    pen.poly(pts, mid, INK, 3)
    ridge = mix(CHAR, NIGHT, .3) if not light else mix(STONE, CHAR, .4)
    pen.poly([(-60, H + 20), (-60, 880), (W * .5, 850), (W + 60, 870), (W + 60, H + 20)], ridge, INK, 3)
    return fr, pen, tt


def sc_002(t, d):
    fr, pen, tt = ridge_scene(t, d)
    for i in range(14):  # column of silhouettes, left -> right
        x = -120 + i * 120 + tt * 70 - 300
        if -100 < x < W + 100:
            figure(pen, 'legionary', x, 862, 190, pose(silhouette=NIGHT, walk=tt * 1.6 + i * .5, pilum=(i % 2 == 0)))
    hx = 1180 + tt * 70; sd = horse(pen, hx, 872, 150, phase=tt * 1.6, color=ASH)
    figure(pen, 'cesar', sd[0], sd[1] + 118 * 205 / 360, 205, pose(shield=False, mounted=True, R=(70, -160), L=(46, -150), gaze=(1, 0), brow=-.2))
    pen.line([(hx - 260, 860), (hx - 262, 640)], SEPIA_D, 5); seal(pen, hx - 262, 640, 34, 'SPQR', INDIGO, fsize=18)  # standard
    date_card(pen, 90, 80, 'Julio César · Galia', 50)
    return over(fr, pen)


def sc_003(t, d):
    v, img, lm = MAP_W(); g = v.f(2.4, 47.0)
    cam = cam_lerp((g[0], g[1], .46), (g[0], g[1], .42), ease_io(t / d)); fr = cam.shoot(img)
    fr = wash(fr, cam, v, lm, regions('galia_roma.json'), INDIGO, .5, reveal=ease_io(prog(t, .3, 2.6)), direction=(-.7, .7))
    pen = Pen(boil=boil_of(t)); tt = on_threes(t)
    for (lon, lat) in ((3.6, 46.4), (0.5, 48.6), (5.2, 44.4), (2.3, 49.6), (-1.2, 46.5)):
        x, y = cam.pt(*v.f(lon, lat)); token(pen, x, y, 1.3)
    yr = int(round(58 - 8 * ease_io(prog(t, .3, 2.6))))
    date_card(pen, 90, 80, f'{yr} a. C.', 64); label_card(pen, W / 2, H - 120, '8 años', 54, int(255 * prog(t, 2.6, 2.9)))
    return over(fr, pen)


def sc_004(t, d):
    v, img, lm = MAP_W(); a = v.f(2.4, 47.0); b = v.f(-3.8, 40.0)
    cam = cam_lerp((a[0], a[1], .42), (b[0], b[1], .5), ease_io(prog(t, 0, 1.6))); fr = cam.shoot(img)
    fr = wash(fr, cam, v, lm, regions('galia_roma.json'), INDIGO, .5)
    pen = Pen(boil=boil_of(t)); x, y = cam.pt(*v.f(-3.8, 40.0))
    pen.ellipse(x, y, 420, 330, None, SEPIA_D + (int(200 * prog(t, 1.5, 1.9)),), 4)
    return over(fr, pen)


def sc_005(t, d):
    tt = on_threes(t)
    fr = sky(mix(ASH, PAPER, .5), PAPER_HI, 620)
    fr = np.concatenate([fr, np.zeros((H - 620, W, 3), np.uint8)], 0)
    pen = Pen(boil=boil_of(t))
    pen.poly([(-20, 540), (W + 20, 540), (W + 20, 760), (-20, 760)], mix(INDIGO, ASH, .25), INK, 3)  # sea
    for r in range(4):
        y = 580 + r * 44; pen.line([(x, y + 6 * math.sin(x / 80 + tt * 3 + r)) for x in range(-20, W + 40, 40)], mix(INDIGO_L, PAPER, .3), 2.4, second=False)
    pen.poly([(1380, 560), (1500, 470), (1720, 440), (W + 20, 430), (W + 20, 640), (1460, 640)], STONE, INK, 3)   # headland
    for i in range(6): pen.poly([(1520 + i * 64, 470 - i * 4), (1576 + i * 64, 470 - i * 4), (1576 + i * 64, 420 - i * 4), (1520 + i * 64, 420 - i * 4)], ASH, INK, 2.4)
    pen.poly([(1700, 420), (1830, 420), (1765, 384)], ASH, INK, 2.4)  # temple pediment (Greek town)
    pen.poly([(-20, 740), (W + 20, 700), (W + 20, H + 20), (-20, H + 20)], SEPIA_L, INK, 3)  # beach
    gx = lerp(-700, 160, ease_out(prog(tt, 0, 1.6)))  # galley prow (facing right)
    hull = [(gx - 400, 640), (gx + 360, 640), (gx + 470, 600), (gx + 520, 610), (gx + 470, 690), (gx + 380, 720), (gx - 420, 720)]
    for i in range(9): pen.line([(gx - 320 + i * 72, 700), (gx - 360 + i * 72, 790)], SEPIA_D, 5)
    pen.poly(hull, SEPIA_D, INK, 4); pen.line([(gx - 410, 662), (gx + 440, 662)], INDIGO, 8)
    pen.ellipse(gx + 380, 670, 16, 11, PAPER_HI, INK, 2.4); pen.ellipse(gx + 384, 670, 6, 6, INK, None, 0)
    for i, t0 in enumerate((1.7, 2.3, 2.9)):  # legionaries jump onto the sand
        sx0, sy0 = gx + 120 - i * 150, 640; ex, ey = 760 + i * 260, 900
        u = prog(tt, t0, t0 + .7)
        if tt < t0: figure(pen, 'legionary', sx0, sy0, 260, pose(R=(40, -160), pilum=True))
        else:
            x = lerp(sx0, ex, u); y = lerp(sy0, ey, u) - math.sin(math.pi * u) * 160
            figure(pen, 'legionary', x, y, 330 if u >= 1 else 290, pose(pilum=True, R=(40, -160), lean=8 if u < 1 else 0, brow=-.3, mouth='grit' if u < 1 else 'line'))
            if u >= 1 and tt < t0 + 1.2: pen.ellipse(ex, ey + 6, 80 * prog(tt, t0 + .7, t0 + 1.2) + 20, 14, SEPIA + (120,), None, 0)
    date_card(pen, 90, 80, '218 a. C. · Emporion (Ampurias)', 50)
    return over(fr, pen)


def sc_006(t, d):
    v, img, lm = MAP_I(); c = v.f(-3.6, 40.0)
    cam = cam_lerp((c[0], c[1], 1.0), (c[0], c[1], .9), ease_io(t / d)); fr = cam.shoot(img)
    st = ['hisp_st1.json', 'hisp_st2.json', 'hisp_st3.json', 'hisp_st4.json']; T = [.2, 1.0, 1.9, 2.8, 3.7]
    polys = []
    for i, n in enumerate(st):
        if t >= T[i]: polys += regions(n)
    rv = prog(t, T[max(0, sum(t >= x for x in T[:4]) - 1)], T[max(0, sum(t >= x for x in T[:4]) - 1)] + .7)
    if polys: fr = wash(fr, cam, v, lm, polys, INDIGO, .5)
    pen = Pen(boil=boil_of(t))
    yr = int(round(218 - 199 * ease_io(prog(t, .2, 3.8))))
    date_card(pen, 90, 80, f'{yr} a. C.', 64)
    return over(fr, pen)


def portrait_bg(t, top=PAPER_HI):
    fr = np.asarray(paper(seed=7), np.uint8).copy()
    yy, xx = np.mgrid[0:H, 0:W]; v = np.clip(((xx / W - .5) ** 2 * 1.6 + (yy / H - .5) ** 2 * 2.2) * 1.5, 0, 1)[..., None]
    return (fr * (1 - v * .55) + np.array(NIGHT, np.float32) * v * .55).astype(np.uint8)


def sc_007(t, d):
    fr = portrait_bg(t); pen = Pen(boil=boil_of(t)); tt = on_threes(t)
    age = 0 if tt < .6 else 1 if tt < 1.25 else 2
    figure(pen, 'legionary', W / 2 - 40, 1930, 1720, pose(age=age, shield=False, eyes='open' if age < 2 else 'half', brow=-.2 * age, mouth='line' if age < 2 else 'frown', gaze=(1, 0)))
    label_card(pen, 1500, 900, ['joven', '+ 30 años', '+ 60 años'][age], 44)
    return over(fr, pen)


def sc_008(t, d):
    fr, pen, tt = ridge_scene(t, d, light=True)
    for i in range(6):
        t0 = .15 + i * .32
        if tt >= t0:
            x = 260 + i * 280; figure(pen, 'legionary', x, 900, 300 * (.85 + .15 * back_out(prog(tt, t0, t0 + .25))), pose(pilum=True, R=(40, -160), age=0, gaze=(1, 0)))
            pen.text((x, 560), ['I', 'II', 'III', 'IV', 'V', 'VI'][i], font('georgiab.ttf', 54), INDIGO_D)
    label_card(pen, W / 2, 120, '6 generaciones', 54, int(255 * prog(t, 2.0, 2.3)))
    return over(fr, pen)


def sc_009(t, d):
    v, img, lm = MAP_M(); a = v.f(13.0, 37.5); b = v.f(-3.8, 40.0)
    cam = cam_lerp((a[0], a[1], 1.0), (b[0], b[1], .55), ease_io(prog(t, 5.0, 7.6))); fr = cam.shoot(img)
    stamps = [(1.5, regions('med_cartago.json'), (10.2, 36.0), 'CARTAGO'), (2.9, [GREECE], (22.2, 39.4), 'GRECIA'), (3.7, regions('med_egipto.json'), (30.0, 28.6), 'EGIPTO')]
    for t0, P, _, _ in stamps:
        if t >= t0: fr = wash(fr, cam, v, lm, P, INDIGO, .5)
    pen = Pen(boil=boil_of(t)); tt = on_threes(t)
    for t0, P, (lon, lat), name in stamps:
        if tt >= t0:
            x, y = cam.pt(*v.f(lon, lat)); s = 1 + 1.2 * (1 - ease_out(prog(tt, t0, t0 + .25)))
            seal(pen, x, y, 52 * s, '✓' if False else 'R', INDIGO, fsize=40 * s); pen.text((x, y + 86), name, font('segoeuib.ttf', 34), INK, stroke=4)
    if t > 4.8:
        x, y = cam.pt(*v.f(-3.8, 40.0)); u = prog(t, 4.8, 5.4)
        pen.ellipse(x, y, 330 / cam.s * .55, 270 / cam.s * .55, None, SEPIA_D + (int(230 * u),), 5)
        pen.text((x, y), '?', font('georgiab.ttf', int(150 / cam.s * .55)), SEPIA_D + (int(230 * u),))
    return over(fr, pen)


def desk(t, cover=1.0, flame=1.0, reveal_stamp=0.0):
    """ENV_CALENDAR_DESK_01. cover: 1 = cloth fully over the tablet, 0 = pulled away to the right"""
    fr = np.full((H, W, 3), NIGHT, np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot(xx - 1420, yy - 430) / 900
    glow = np.clip(1 - r, 0, 1)[..., None] ** 1.6 * flame
    fr = (fr * (1 - glow * .75) + np.array(mix(SEPIA, PAPER, .3), np.float32) * glow * .75).astype(np.uint8)
    pen = Pen(boil=boil_of(t)); tt = on_threes(t)
    pen.poly([(-20, 760), (W + 20, 740), (W + 20, H + 20), (-20, H + 20)], WOOD, INK, 3)
    for i in range(5): pen.line([(-20, 800 + i * 50), (W + 20, 790 + i * 52)], mix(WOOD, INK, .25), 2, second=False)
    # tablet: wooden frame + parchment page
    pen.poly([(560, 300), (1260, 300), (1260, 830), (560, 830)], SEPIA_D, INK, 4)
    pen.poly([(600, 340), (1220, 340), (1220, 790), (600, 790)], PAPER_HI, INK, 3)
    pen.text((910, 410), 'IANVARIVS', font('georgiab.ttf', 62), INK)
    pen.text((910, 560), 'I', font('georgiab.ttf', 190), INDIGO_D)
    pen.text((910, 700), 'KAL · IAN', font('georgia.ttf', 46), CHAR)
    if reveal_stamp > 0:
        s = 1 + 1.5 * (1 - ease_out(reveal_stamp)); seal(pen, 1180, 760, 92 * s, '1 ENE', INDIGO, fsize=34 * s)
    # cloth
    if cover > 0:
        off = (1 - cover) * 1100
        cl = [(520 + off, 260), (1300 + off, 250), (1340 + off, 600), (1320 + off, 870), (1240 + off, 880), (1150 + off, 840), (1020 + off, 880), (880 + off, 850), (720 + off, 885), (560 + off, 860), (500 + off, 600)]
        pen.poly(cl, ASH, INK, 4)
        for i in range(5): pen.line([(600 + off + i * 140, 280), (620 + off + i * 150 + 20 * math.sin(tt * 2 + i), 860)], STONE, 2.2, second=False)
    # candle
    pen.poly([(1400, 520), (1450, 520), (1450, 760), (1400, 760)], PAPER_HI, INK, 3)
    pen.ellipse(1425, 762, 70, 16, SEPIA_D, INK, 3)
    if flame > 0.02:
        fl = 1 + .12 * math.sin(tt * 19)
        pen.poly([(1425, 520 - 70 * flame * fl), (1442, 492), (1425, 520), (1408, 492)], mix(SEPIA, PAPER_HI, .55), INK, 2)
    return fr, pen, tt


def sc_010(t, d):
    fr, pen, tt = desk(t, cover=1.0); label_card(pen, W / 2, 150, 'algo que usas cada año', 46, int(255 * prog(t, .6, .9)))
    return over(fr, pen)


def sc_011(t, d):
    tt = on_threes(t); fr = sky(mix(SEPIA, NIGHT, .35), mix(SEPIA_L, PAPER, .4))
    pen = Pen(boil=boil_of(t))
    mountains(pen, 640, 140, mix(STONE, SEPIA, .3), 7, n=8)
    pen.poly([(-40, H + 20), (-40, 900), (500, 760), (820, 520), (1180, 500), (1500, 740), (W + 40, 860), (W + 40, H + 20)], SEPIA, INK, 3)  # hill
    pen.poly([(800, 540), (1200, 520), (1210, 440), (790, 456)], STONE, INK, 3)  # wall ring
    for i in range(10): pen.poly([(800 + i * 40, 456 - i * 1.6), (822 + i * 40, 456 - i * 1.6), (822 + i * 40, 436 - i * 1.6), (800 + i * 40, 436 - i * 1.6)], STONE, INK, 2)
    for i, (x, w_, h_) in enumerate(((860, 90, 60), (980, 110, 70), (1100, 80, 56))):  # flat-roof houses
        pen.poly([(x, 450), (x + w_, 446), (x + w_, 446 - h_), (x, 450 - h_)], SEPIA_L, INK, 2.6)
        for k in range(4):  # smoke
            u = ((tt * .5 + k * .25 + i * .3) % 1); pen.ellipse(x + w_ / 2 + 30 * u + 10 * math.sin(u * 6), 446 - h_ - 30 - 200 * u, 18 + 30 * u, 14 + 20 * u, ASH + (int(150 * (1 - u)),), None, 0)
    for i in range(4): figure(pen, 'celtiberian', 830 + i * 100, 446, 70, pose(silhouette=mix(NIGHT, SEPIA_D, .4), shield=True), flip=True)
    label_card(pen, W / 2, 150, 'una ciudad celtíbera', 46, int(255 * prog(t, .4, .7)))
    return over(fr, pen)


def sc_012(t, d):
    tt = on_threes(t); fr, pen, tt = desk(t, cover=1 - ease_io(prog(tt, .25, .9)), reveal_stamp=prog(tt, 1.3, 1.55))
    date_card(pen, 90, 80, '1 de enero', 60, int(255 * prog(t, 1.5, 1.8)))
    return over(fr, pen)


def sc_013(t, d):
    tt = on_threes(t); fr, pen, tt = desk(t, cover=ease_out(prog(tt, .3, .9)), flame=1 - prog(tt, 1.7, 2.0), reveal_stamp=1.0)
    if tt > 1.9:
        for k in range(3):
            u = prog(tt, 1.9 + k * .2, 3.2 + k * .2); pen.ellipse(1425 + 20 * math.sin(u * 7 + k), 440 - 260 * u, 10 + 22 * u, 10 + 18 * u, ASH + (int(160 * (1 - u)),), None, 0)
    return over(fr, pen)


def sc_014(t, d):
    tt = on_threes(t); z = 1 + .06 * ease_io(t / d)
    fr = sky(mix(ASH, PAPER, .4), PAPER_HI)
    pen = Pen(boil=boil_of(t))
    mountains(pen, 520, 260, mix(ASH, PAPER, .2), 11, n=6, jag=1.6)
    pen.poly([(-40, -20), (560, -20), (640, 300), (700, 620), (760, 900), (-40, H + 20)], STONE, INK, 3)   # left cliff
    pen.poly([(W + 40, -20), (1300, -20), (1240, 320), (1170, 640), (1120, 900), (W + 40, H + 20)], mix(STONE, CHAR, .4), INK, 3)
    pen.poly([(700, 900), (1120, 900), (1300, H + 20), (520, H + 20)], SEPIA_L, INK, 3)  # path
    for i in range(9): figure(pen, 'legionary', 640 + i * 52 - i * 9, 900 + i * 18, 110 + i * 14, pose(silhouette=mix(NIGHT, CHAR, .3), bob=4 * math.sin(tt * 3 + i)))
    for k in range(3):  # fog bands drift
        x = (t * 40 * (k + 1)) % (W + 800) - 400; pen.ellipse(x + k * 500, 640 + k * 120, 620, 26, PAPER_HI + (70,), None, 0, jit=0)
    fr = over(fr, pen)
    if z > 1: fr = Cam(.5, .5, 1 / z).shoot(Image.fromarray(fr))
    return fr


def table_iberia(t, s=.95):
    v, img, lm = MAP_I(); c = v.f(-3.6, 40.0); cam = Cam(c[0], c[1], s); return cam.shoot(img)


def sc_015(t, d):
    fr = table_iberia(t); pen = Pen(boil=boil_of(t)); tt = on_threes(t)
    sh = math.sin(tt * 14) * 60 * prog(tt, .5, .8) * (1 - prog(tt, 1.6, 2.0))
    pen.ellipse(W / 2 + sh, 640, 90, 20, INK + (70,), None, 0); seal(pen, W / 2 + sh, 520, 100, '1', INDIGO, fsize=80)
    return over(fr, pen)


def sc_016(t, d):
    fr = table_iberia(t); pen = Pen(boil=boil_of(t)); tt = on_threes(t)
    for i, n in enumerate(['I', 'II', 'III', 'IV', 'V']):
        t0 = .1 + i * .28
        if tt >= t0:
            s = 1 + 1.3 * (1 - ease_out(prog(tt, t0, t0 + .2))); x = 360 + i * 300
            pen.ellipse(x, 640, 90, 18, INK + (80,), None, 0); seal(pen, x, 540, 100 * s, n, INDIGO, fsize=70 * s)
    return over(fr, pen)


def sc_017(t, d):
    fr = portrait_bg(t); tt = on_threes(t); z = 1 + .08 * ease_io(t / d)
    pen = Pen(boil=boil_of(t))
    seal(pen, W / 2, 170, 86, 'SPQR', INDIGO, fsize=34); pen.text((W / 2, 290), 'V', font('georgiab.ttf', 60), INDIGO_D)
    drawn = tt > 2.6
    figure(pen, 'legionary', 560, 1420, 1100, pose(shield=False, R=(48, -126) if not drawn else (90, -200), sword=drawn, brow=-.5, brow_in=1, mouth='grit', gaze=(1, 0)))
    figure(pen, 'legionary_b', 1360, 1420, 1100, pose(shield=False, R=(48, -126) if not drawn else (90, -200), sword=drawn, brow=-.5, brow_in=1, mouth='grit', gaze=(1, 0)), flip=True)
    fr = over(fr, pen)
    return Cam(.5, .5, 1 / z).shoot(Image.fromarray(fr))


def sc_018(t, d):
    fr = sky(PAPER_HI, mix(PAPER, SEPIA_L, .35)); tt = on_threes(t)
    pen = Pen(boil=boil_of(t))
    sy = lerp(760, 470, ease_out(prog(t, 0, 4))); pen.ellipse(W * .62, sy, 150, 150, mix(SEPIA, PAPER_HI, .35), SEPIA_D, 3)
    fr = over(fr, pen); pen = Pen(boil=boil_of(t))
    for i, (y, a, c, sp) in enumerate(((640, 150, mix(ASH, PAPER, .3), 6), (730, 140, ASH, 12), (830, 120, STONE, 22), (930, 90, CHAR, 36))):
        pts = [(-80, H + 20)] + [(-80 + j * 160 - (t * sp) % 160, y - a * (.45 + .55 * abs(math.sin(j * .9 + i * 1.7)))) for j in range(15)] + [(W + 80, H + 20)]
        pen.poly(pts, c, INK, 3)
    u = prog(t, .6, 1.1); f = font('segoeuib.ttf', 120)
    pen.text((W / 2, 300), 'HISPANIA COTIDIANA', f, INK + (int(255 * u),))
    pen.line([(W / 2 - 520 * u, 380), (W / 2 + 520 * u, 380)], INDIGO, 8)
    pen.text((W / 2, 450), 'hace más de 2.000 años', font('segoeuib.ttf', 52), CHAR + (int(255 * prog(t, 2.5, 2.9)),))
    return over(fr, pen)


FUN = {sid: globals()['sc_' + sid[3:]] for sid, _, _ in SC}


def frame_at(T):
    for sid, a, b in SC:
        if a <= T < b or sid == SC[-1][0]:
            fr = FUN[sid](T - a, b - a); break
    fr = grain(with_paper(fr, .25), T)
    if T > TOTAL - .4: fr = (fr * (1 - prog(T, TOTAL - .4, TOTAL) * .0)).astype(np.uint8)
    return fr


def render_chunk(args):
    i0, i1, path = args
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        p.stdin.write(np.ascontiguousarray(frame_at(i / FPS)).tobytes())
    p.stdin.close(); p.wait(); return path


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'stills'
    qc = ROOT / '12_QC'; qc.mkdir(exist_ok=True); ex = ROOT / '11_EXPORT'; ex.mkdir(exist_ok=True)
    if mode == 'stills':
        ts = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [round(a + (b - a) * .6, 2) for _, a, b in SC]
        ims = [Image.fromarray(frame_at(t)).resize((480, 270), Image.LANCZOS) for t in ts]
        cols = 6; rows = (len(ims) + cols - 1) // cols; sheet = Image.new('RGB', (480 * cols, 270 * rows), (0, 0, 0))
        for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * 480, (i // cols) * 270))
        out = qc / ('p0_stills.png' if len(sys.argv) <= 2 else 'p0_check.png'); sheet.save(out); print(out); return
    jobs = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 8
    n = int(round(TOTAL * FPS)); step = math.ceil(n / jobs); parts = ex / '_parts'; parts.mkdir(exist_ok=True)
    tasks = [(i, min(n, i + step), str(parts / f'p{i:05d}.mp4')) for i in range(0, n, step)]
    with Pool(jobs) as pool: outs = pool.map(render_chunk, tasks)
    (parts / 'list.txt').write_text(''.join(f"file '{o}'\n" for o in outs))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(parts / 'list.txt'), '-c', 'copy', str(ex / 'p0_video.mp4')], check=True)
    print('video', ex / 'p0_video.mp4', n, 'frames')


if __name__ == '__main__':
    main()
