# -*- coding: utf-8 -*-
"""EP008 Numancia — environments (same warm-brown ink look as castilla/world).
Exterior plates are RGBA (drawn over a sky by stage.over_sky); interiors are RGB.
Ground lines: exteriors ~760-800, interiors ~700, like the EP007 plates, so Hum placements carry over."""
import math, random
import numpy as np
from PIL import Image
from ink import Pen, W, H, lerp, mix
from civil import OUT, shade
from castilla import PAL, vgrad, texture, comp, ridge, tree, cloud
import detail as DT

ADOBE = (196, 166, 124); STONE = (176, 160, 134); THATCH = (176, 146, 86); ROMAN = (222, 212, 192)


def _r(seed): return random.Random(seed)


def celt_house(pen, x, base, w, h, seed=0, side=0.22, door=0.35, lw=3, haze=0.0, snow=False):
    """rectangular Celtiberian house: stone socle, adobe wall, steep thatch roof, low door; shared walls in rows"""
    r = _r(seed); hz = lambda c: mix(c, (214, 222, 228), haze) if haze else c
    pen.poly([(x, base), (x + w, base), (x + w, base - h * 0.28), (x, base - h * 0.28)], fill=hz(STONE), outline=OUT, w=lw)
    if w > 90: DT.stones(pen, x + lw, base - h * 0.28 + lw, x + w - lw, base - lw, hz(STONE), seed=seed + 3, lw=lw)
    else:
        for k in range(int(w / 26)):
            pen.line([(x + 6 + k * 26, base - h * 0.14 + r.uniform(-4, 4)), (x + 20 + k * 26, base - h * 0.14 + r.uniform(-4, 4))], hz(shade(STONE, 0.8)), lw * 0.6)
    pen.poly([(x, base - h * 0.28), (x + w, base - h * 0.28), (x + w, base - h), (x, base - h)], fill=hz(ADOBE), outline=OUT, w=lw)
    if w > 60: DT.adobe(pen, x + lw, base - h + lw, x + w - lw, base - h * 0.28 - lw, hz(ADOBE), seed=seed + 5, lw=lw, door=(x + w * door, w * 0.18) if door else None)
    if side:
        sw = w * side
        pen.poly([(x + w, base), (x + w + sw, base - sw * 0.35), (x + w + sw, base - h - sw * 0.35), (x + w, base - h)], fill=hz(shade(ADOBE, 0.82)), outline=OUT, w=lw)
    rc = (236, 236, 236) if snow else hz(THATCH)
    pen.poly([(x - 14, base - h), (x + w + 14 + (w * side if side else 0), base - h - (w * side * 0.35 if side else 0)), (x + w * 0.62 + (w * side * 0.5 if side else 0), base - h - h * 0.55), (x + w * 0.38, base - h - h * 0.6)],
             fill=rc, outline=OUT, w=lw)
    if not snow:
        rf = [(x - 14, base - h), (x + w + 14 + (w * side if side else 0), base - h - (w * side * 0.35 if side else 0)), (x + w * 0.62 + (w * side * 0.5 if side else 0), base - h - h * 0.55), (x + w * 0.38, base - h - h * 0.6)]
        if w > 60: DT.thatch(pen, rf, hz(THATCH), seed=seed + 7, lw=lw)
        else:
            for k in range(6): pen.line([(x + w * (0.1 + k * 0.15), base - h - 4), (x + w * (0.3 + k * 0.1), base - h - h * 0.5)], hz(shade(THATCH, 0.8)), lw * 0.6)
    if door:
        dx = x + w * door
        pen.poly([(dx, base), (dx + w * 0.18, base), (dx + w * 0.18, base - h * 0.62), (dx, base - h * 0.62)], fill=hz((70, 50, 38)), outline=OUT, w=lw)
        if w > 90:   # timber lintel + plank lines
            pen.poly([(dx - w * 0.03, base - h * 0.62), (dx + w * 0.21, base - h * 0.62), (dx + w * 0.21, base - h * 0.68), (dx - w * 0.03, base - h * 0.68)], fill=hz((120, 86, 56)), outline=OUT, w=lw * 0.8)
            for k in (1, 2): pen.line([(dx + w * 0.06 * k, base - h * 0.6), (dx + w * 0.06 * k, base - 2)], hz((52, 38, 30)), lw * 0.5)


def celt_wall(pen, x0, x1, base, h, lw=3, haze=0.0, gate=None, merlon=False):
    hz = lambda c: mix(c, (214, 222, 228), haze) if haze else c
    pen.poly([(x0, base), (x1, base), (x1, base - h), (x0, base - h)], fill=hz(STONE), outline=OUT, w=lw)
    r = _r(int(x0) + 7)
    if h > 60: DT.stones(pen, x0 + lw, base - h + lw, x1 - lw, base - lw, hz(STONE), seed=int(x0) + 7, lw=lw)
    else:
        for row in range(int(h / 26)):
            y = base - 10 - row * 26
            for k in range(int((x1 - x0) / 44) + 1):
                xx = x0 + k * 44 + (row % 2) * 22 + r.uniform(-4, 4)
                if xx < x1 - 10: pen.line([(xx, y), (min(x1 - 4, xx + 36), y + r.uniform(-3, 3))], hz(shade(STONE, 0.78)), lw * 0.6)
    pen.poly([(x0 - 4, base - h), (x1 + 4, base - h), (x1 + 4, base - h - 16), (x0 - 4, base - h - 16)], fill=hz((150, 116, 80)), outline=OUT, w=lw)   # timber parapet
    for k in range(int((x1 - x0) / 34)):
        pen.line([(x0 + 10 + k * 34, base - h - 16), (x0 + 10 + k * 34, base - h - 46)], hz((140, 104, 70)), lw * 1.6)
    pen.line([(x0, base - h - 36), (x1, base - h - 36)], hz((140, 104, 70)), lw * 1.2)
    if gate:
        gx, gw = gate
        pen.poly([(gx, base), (gx + gw, base), (gx + gw, base - h * 0.75), (gx, base - h * 0.75)], fill=hz((60, 44, 34)), outline=OUT, w=lw)


def _river(pen, pts, w, col=(110, 146, 160)):
    pen.line(pts, shade(col, 0.8), w + 8); pen.line(pts, col, w); pen.line(pts, (170, 196, 206), max(2, w // 4))


# ======================================================================== exteriors (RGBA)
def numancia_hill_plate(snow=False, burnt=False):
    """the cerro de la Muela: walled hilltop town of rectangular houses in rows; Duero and Merdancho below; the plain"""
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 520, 40, pal["far"], seed=811)
    ridge(pen, 600, 26, mix(pal["far"], pal["mid"], 0.5), seed=812)
    DT.far_layer(pen, 600, pal["far"], seed=813)
    gcol = (236, 236, 234) if snow else (184, 170, 116)
    pen.poly([(-50, 640), (W + 50, 620), (W + 50, H + 50), (-50, H + 50)], fill=gcol, outline=None)
    DT.ground(pen, 640, gcol, seed=814, kind="snow" if snow else "grass", density=0.7)
    hill = [(120, 900)] + [(960 + 840 * math.cos(a), 720 - 330 * math.sin(a) ** 0.7) for a in np.linspace(math.pi, 0, 36)] + [(1800, 900)]
    pen.poly(hill, fill=(236, 236, 230) if snow else (170, 150, 96), outline=OUT, w=3)
    for k in range(8):   # terraces / slope texture
        pen.line([(420 + k * 140, 760), (480 + k * 140, 820)], (236, 236, 230) if snow else shade((170, 150, 96), 0.86), 3)
    _river(pen, [(-40, 960), (300, 930), (700, 960), (1200, 940), (1600, 980), (2000, 960)], 28)
    _river(pen, [(1640, 640), (1700, 760), (1740, 880), (1750, 950)], 16)
    # houses in rows on the crest, the wall ring below them
    for row in range(4):
        y = 470 + row * 46; n = 8 - abs(row - 1)
        for k in range(n):
            x = 960 - n * 85 + k * 170 + (row % 2) * 40
            celt_house(pen, x, y, 140, 66, seed=row * 20 + k, side=0.0, door=0.4 if row == 3 else None, lw=2.2, snow=snow)
    celt_wall(pen, 360, 1560, 690, 90, lw=3, gate=(900, 110))
    if not snow and not burnt:
        for k, (sx, sy) in enumerate(((700, 400), (1080, 440), (1300, 400))): DT.smoke(pen, sx, sy, 0.6, seed=k)
    if burnt:
        for k in range(14):
            r = _r(k); x = r.uniform(420, 1500); y = r.uniform(420, 600)
            pen.poly([(x - 30, y), (x, y - 70), (x + 30, y)], fill=(60, 50, 44), outline=None)
    return pen.result()


def llanura_plate(snow=False):
    """open meseta plain with distant sierra and a road — for marching legions"""
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 560, 60, pal["far"], seed=821); ridge(pen, 640, 24, mix(pal["far"], pal["mid"], 0.4), seed=822)
    DT.far_layer(pen, 640, pal["far"], seed=823)
    pen.poly([(-50, 700), (W + 50, 690), (W + 50, H + 50), (-50, H + 50)], fill=(236, 236, 234) if snow else (196, 176, 116), outline=None)
    for k in range(9): pen.line([(0, 720 + k * 40), (W, 712 + k * 42)], (220, 220, 222) if snow else (182, 160, 104), 2)
    DT.ground(pen, 700, (236, 236, 234) if snow else (196, 176, 116), seed=824, kind="snow" if snow else "grass")
    pen.poly([(-50, 900), (W + 50, 880), (W + 50, 960), (-50, 990)], fill=(206, 196, 180) if snow else (170, 150, 106), outline=None)
    DT.ground(pen, 885, (206, 196, 180) if snow else (170, 150, 106), seed=825, kind="snow" if snow else "dirt", y1=990, density=0.35)
    for x in (120, 1700): tree(pen, x, 760, 0.9, col=(110, 116, 80) if not snow else (200, 206, 210), seed=x)
    # foreground framing grass comes from scenery.enhance (not baked into the plate)
    return pen.result()


def muralla_plate(snow=False, night=False):
    """close view of the Numantine wall from inside: parapet walk, houses behind the defenders"""
    pal = PAL["day"]; pen = Pen()
    for k in range(5): celt_house(pen, -60 + k * 420, 600, 360, 220, seed=40 + k, side=0.0, door=0.4, snow=snow)
    celt_wall(pen, -40, W + 40, 860, 230, lw=4, gate=None)
    pen.poly([(-50, 860), (W + 50, 860), (W + 50, H + 50), (-50, H + 50)], fill=(230, 230, 228) if snow else (160, 134, 96), outline=None)
    DT.ground(pen, 862, (230, 230, 228) if snow else (160, 134, 96), seed=831, kind="snow" if snow else "dirt", density=0.6)
    pen.poly([(-50, 620), (W + 50, 620), (W + 50, 640), (-50, 640)], fill=(150, 116, 80), outline=OUT, w=3)   # wall-walk
    for k in range(40): pen.line([(k * 50, 622), (k * 50 + 4, 638)], (110, 80, 54), 2)
    return pen.result()


def calle_numancia_plate(snow=False):
    """inside Numancia: a straight cobbled street between rows of rectangular houses with shared walls"""
    pen = Pen()
    for k in range(6):
        celt_house(pen, -80 + k * 340, 760, 330, 300 + (k % 2) * 20, seed=60 + k, side=0.0, door=0.3 + 0.1 * (k % 2), snow=snow)
    pen.poly([(-50, 760), (W + 50, 760), (W + 50, H + 50), (-50, H + 50)], fill=(236, 236, 234) if snow else (170, 150, 116), outline=None)
    DT.ground(pen, 762, (236, 236, 234) if snow else (170, 150, 116), seed=841, kind="snow" if snow else "dirt", ruts=not snow, density=0.5)
    for k in range(24):
        r = _r(k + 300); pen.ellipse(r.uniform(0, W), r.uniform(790, 1060), r.uniform(20, 40), r.uniform(8, 14), fill=(196, 186, 170) if snow else (150, 132, 104), outline=OUT, w=1.5)
    return pen.result()


def campamento_plate(winter=False):
    """Roman camp: leather tents (papiliones) in rows, palisade + ditch, eagle standard, command tent"""
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 560, 50, pal["far"], seed=831)
    g = (236, 236, 234) if winter else (190, 170, 116)
    DT.far_layer(pen, 610, pal["far"], seed=832)
    pen.poly([(-50, 640), (W + 50, 630), (W + 50, H + 50), (-50, H + 50)], fill=g, outline=None)
    DT.ground(pen, 640, g, seed=833, kind="snow" if winter else "grass", density=0.6)
    for row in range(3):
        for k in range(10):
            x = 60 + k * 190 + (row % 2) * 80; y = 680 + row * 50; s = 0.7 + row * 0.15
            pen.poly([(x, y), (x + 120 * s, y), (x + 60 * s, y - 80 * s)], fill=(196, 170, 120) if not winter else (220, 214, 200), outline=OUT, w=2.5)
            pen.line([(x + 60 * s, y), (x + 60 * s, y - 46 * s)], (120, 90, 60), 3)
    pen.poly([(1640, 760), (1880, 760), (1856, 660), (1760, 624), (1664, 660)], fill=(176, 50, 40), outline=OUT, w=3)   # praetorium (far right, behind)
    pen.line([(1760, 624), (1760, 560)], (110, 80, 54), 5)
    pen.poly([(1746, 560), (1760, 546), (1774, 560), (1760, 568)], fill=(196, 152, 72), outline=OUT, w=2)
    for k in range(40):   # palisade in the foreground
        x = k * 50 - 10
        pen.poly([(x, 1000), (x + 30, 1000), (x + 30, 880), (x + 15, 860), (x, 880)], fill=(140, 104, 70), outline=OUT, w=2.5)
    pen.line([(-10, 930), (W + 10, 930)], (110, 80, 54), 8)
    return pen.result()


def circunvalacion_plate(snow=False, night=False):
    """the siege works: ditch, stone-and-turf wall with timber towers every ~30 m, Numancia on its hill beyond"""
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 520, 40, pal["far"], seed=841)
    g = (236, 236, 234) if snow else (184, 170, 116)
    DT.far_layer(pen, 580, pal["far"], seed=842)
    pen.poly([(-50, 600), (W + 50, 590), (W + 50, H + 50), (-50, H + 50)], fill=g, outline=None)
    DT.ground(pen, 600, g, seed=843, kind="snow" if snow else "grass", y1=820, density=0.5)
    hill = [(540, 640)] + [(960 + 420 * math.cos(a), 610 - 130 * math.sin(a) ** 0.8) for a in np.linspace(math.pi, 0, 20)] + [(1380, 640)]
    pen.poly(hill, fill=(230, 230, 228) if snow else (166, 146, 94), outline=OUT, w=2.5)
    for k in range(7): celt_house(pen, 800 + k * 46, 520 - abs(k - 3) * 8, 40, 22, seed=k, side=0.0, door=None, lw=1.5, haze=0.3, snow=snow)
    celt_wall(pen, 760, 1160, 540, 22, lw=1.5, haze=0.3)
    # the Roman wall across the foreground, towers
    pen.poly([(-50, 820), (W + 50, 810), (W + 50, 900), (-50, 910)], fill=(150, 136, 112), outline=OUT, w=3)
    DT.stones(pen, -40, 822, W + 40, 900, (150, 136, 112), seed=844, lw=2.5, size=26)
    for x in (200, 760, 1320, 1840):
        pen.poly([(x - 50, 820), (x + 50, 820), (x + 46, 640), (x - 46, 640)], fill=(150, 112, 74), outline=OUT, w=3)
        pen.poly([(x - 62, 640), (x + 62, 640), (x + 50, 600), (x - 50, 600)], fill=(130, 96, 64), outline=OUT, w=3)
        for k in range(3): pen.line([(x - 40, 680 + k * 46), (x + 40, 690 + k * 46)], (110, 80, 54), 3)
        if night: pen.ellipse(x, 590, 16, 24, fill=(255, 170, 60, 220), outline=None, w=0)
    pen.poly([(-50, 910), (W + 50, 900), (W + 50, 980), (-50, 990)], fill=(110, 96, 80), outline=OUT, w=3)   # ditch (fossa)
    return pen.result()


def rio_cerrado_plate():
    """the Duero closed with beams studded with blades and spikes, a tower on each bank"""
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 520, 40, pal["far"], seed=851)
    DT.far_layer(pen, 580, pal["far"], seed=852)
    pen.poly([(-50, 600), (W + 50, 590), (W + 50, H + 50), (-50, H + 50)], fill=(184, 170, 116), outline=None)
    DT.ground(pen, 600, (184, 170, 116), seed=853, kind="grass", y1=750, density=0.5)
    pen.poly([(-50, 760), (W + 50, 740), (W + 50, 1000), (-50, 1020)], fill=(110, 146, 160), outline=OUT, w=3)
    for k in range(10): pen.line([(k * 210, 800 + (k % 3) * 40), (k * 210 + 120, 802 + (k % 3) * 40)], (170, 196, 206), 3)
    for x, s in ((160, 1.0), (1760, 1.0)):
        pen.poly([(x - 60, 760), (x + 60, 760), (x + 54, 520), (x - 54, 520)], fill=(150, 112, 74), outline=OUT, w=3)
        pen.poly([(x - 72, 520), (x + 72, 520), (x + 58, 476), (x - 58, 476)], fill=(130, 96, 64), outline=OUT, w=3)
    for k in range(4):   # floating beams with blades
        y = 800 + k * 50; x0, x1 = 210, 1710
        pen.poly([(x0, y), (x1, y - 14), (x1, y + 6), (x0, y + 20)], fill=(120, 86, 56), outline=OUT, w=3)
        for j in range(26):
            xx = x0 + 30 + j * 56; yy = y - (xx - x0) / (x1 - x0) * 14
            pen.poly([(xx - 5, yy), (xx + 5, yy), (xx, yy - 26)], fill=(170, 172, 178), outline=OUT, w=1.6)
        pen.line([(x0 - 40, y + 6), (x0, y + 6)], (90, 80, 60), 4); pen.line([(x1, y - 4), (x1 + 40, y - 4)], (90, 80, 60), 4)
    return pen.result()


def segeda_plate():
    """Segeda enlarging its walls: new wall courses, scaffolds and ramps, stones being hauled"""
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 560, 40, pal["far"], seed=861)
    for k in range(5): celt_house(pen, 260 + k * 260, 640, 220, 140, seed=80 + k, side=0.15)
    pen.poly([(-50, 760), (W + 50, 760), (W + 50, H + 50), (-50, H + 50)], fill=(190, 170, 116), outline=None)
    DT.ground(pen, 780, (190, 170, 116), seed=862, kind="dirt", density=0.6)
    celt_wall(pen, -40, 900, 780, 150, lw=3)
    pen.poly([(900, 780), (1500, 780), (1500, 720), (1200, 700), (900, 690)], fill=(196, 180, 150), outline=OUT, w=3)   # new courses (lighter)
    for x in range(940, 1480, 110):
        pen.line([(x, 780), (x, 560)], (130, 96, 64), 7)
    for y in (620, 680): pen.line([(920, y), (1480, y)], (130, 96, 64), 6)
    pen.poly([(1500, 780), (1760, 900), (1720, 920), (1480, 800)], fill=(160, 130, 90), outline=OUT, w=3)   # ramp
    for k in range(6):
        r = _r(k + 70); pen.ellipse(1560 + r.uniform(0, 300), 930 + r.uniform(0, 80), r.uniform(18, 30), r.uniform(12, 20), fill=STONE, outline=OUT, w=2)
    return pen.result()


def roma_foro_plate():
    """Rome: temple front with columns and steps, a portico, the street for the triumph"""
    pal = PAL["day"]; pen = Pen()
    pen.poly([(300, 760), (1620, 760), (1620, 700), (300, 700)], fill=ROMAN, outline=OUT, w=3)
    for k in range(4): pen.poly([(340 + k * 20, 760 + k * 14), (1580 - k * 20, 760 + k * 14), (1580 - k * 20, 774 + k * 14), (340 + k * 20, 774 + k * 14)], fill=shade(ROMAN, 0.96), outline=OUT, w=2)
    for k in range(8):
        x = 400 + k * 160
        pen.poly([(x - 26, 700), (x + 26, 700), (x + 22, 330), (x - 22, 330)], fill=ROMAN, outline=OUT, w=3)
        for j in range(3): pen.line([(x - 12 + j * 12, 690), (x - 10 + j * 10, 340)], shade(ROMAN, 0.85), 2)
        pen.poly([(x - 36, 330), (x + 36, 330), (x + 30, 310), (x - 30, 310)], fill=shade(ROMAN, 1.02), outline=OUT, w=2.5)
    pen.poly([(330, 310), (1590, 310), (1590, 270), (330, 270)], fill=ROMAN, outline=OUT, w=3)
    pen.poly([(330, 270), (1590, 270), (960, 120)], fill=shade(ROMAN, 0.95), outline=OUT, w=3)
    pen.poly([(-50, 800), (W + 50, 800), (W + 50, H + 50), (-50, H + 50)], fill=(206, 196, 176), outline=None)
    for k in range(12): pen.line([(k * 180, 800), (k * 200 - 300, H)], (190, 180, 160), 2)
    for j in range(7): pen.line([(-50, 820 + j * j * 6 + j * 14), (W + 50, 820 + j * j * 6 + j * 14)], (186, 176, 156), 2)   # paving courses
    for k in range(3):   # marble veins on the columns
        x = 400 + k * 480; pen.line([(x - 8, 420), (x + 4, 520), (x - 6, 640)], (196, 188, 172, 170), 2)
    return pen.result()


def yacimiento_plate():
    """Numancia today: low stone foundations of the street grid, one reconstructed house, an info panel, the Duero valley"""
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 520, 40, pal["far"], seed=871); ridge(pen, 600, 20, mix(pal["far"], pal["mid"], 0.5), seed=872)
    pen.poly([(-50, 640), (W + 50, 630), (W + 50, H + 50), (-50, H + 50)], fill=(150, 160, 96), outline=None)
    DT.ground(pen, 640, (150, 160, 96), seed=873, kind="grass", density=0.8)
    for row in range(5):
        for k in range(7):
            x = 60 + k * 250 + (row % 2) * 60; y = 700 + row * 70
            pen.poly([(x, y), (x + 200, y), (x + 200, y - 14), (x, y - 14)], fill=STONE, outline=OUT, w=2)
            pen.poly([(x, y), (x + 14, y), (x + 14, y + 40), (x, y + 40)], fill=STONE, outline=OUT, w=2)
    celt_house(pen, 1240, 760, 360, 200, seed=99, side=0.18, door=0.4)
    pen.poly([(300, 900), (520, 900), (520, 780), (300, 780)], fill=(90, 70, 50), outline=OUT, w=3)   # info panel
    pen.poly([(316, 884), (504, 884), (504, 796), (316, 796)], fill=(232, 220, 190), outline=None)
    for k in range(4): pen.line([(330, 812 + k * 18), (480, 812 + k * 18)], (120, 100, 80), 3)
    pen.line([(400, 900), (400, 980)], (90, 70, 50), 8); pen.line([(440, 900), (440, 980)], (90, 70, 50), 8)
    return pen.result()


# ======================================================================== interiors (RGB)
def casa_celt_plate():
    """inside a Numantine house: stone-and-adobe walls, central hearth, loom weights, pots on a bench, a cellar hatch"""
    pen = Pen(); img = vgrad(W, H, (70, 52, 42), (96, 72, 56), 1.0)
    pen.poly([(0, 0), (W, 0), (W, 700), (0, 700)], fill=ADOBE, outline=None)
    DT.adobe(pen, 0, 0, W, 560, ADOBE, seed=901, lw=3, eave=False)
    pen.poly([(0, 560), (W, 560), (W, 700), (0, 700)], fill=STONE, outline=OUT, w=3)
    DT.stones(pen, 2, 562, W - 2, 698, STONE, seed=902, lw=3, size=34)
    for x in (360, 1100, 1700): pen.poly([(x - 18, 0), (x + 18, 0), (x + 18, 700), (x - 18, 700)], fill=(76, 54, 38), outline=OUT, w=3)
    pen.poly([(0, 700), (W, 700), (W, H), (0, H)], fill=(104, 82, 62), outline=None)
    DT.ground(pen, 702, (104, 82, 62), seed=903, kind="dirt", density=0.4)
    for k in range(5):   # hanging loom weights + herbs on a beam
        x = 200 + k * 40; pen.line([(x, 80), (x, 150 + (k % 2) * 20)], (90, 70, 50), 2); pen.ellipse(x, 160 + (k % 2) * 20, 12, 15, fill=(170, 130, 96), outline=OUT, w=2)
    pen.poly([(1300, 640), (1760, 640), (1760, 660), (1300, 660)], fill=(110, 80, 54), outline=OUT, w=2.5)   # bench with painted pots
    for k in range(4):
        x = 1360 + k * 110
        pen.poly([(x - 34, 640), (x + 34, 640), (x + 40, 590), (x + 24, 560), (x - 24, 560), (x - 40, 590)], fill=(214, 176, 130), outline=OUT, w=2.5)
        pen.line([(x - 38, 600), (x + 38, 600)], (150, 60, 40), 4); pen.line([(x - 30, 585), (x - 10, 575), (x + 10, 585), (x + 30, 575)], (90, 60, 40), 3)
    pen.ellipse(960, 880, 240, 56, fill=(120, 110, 100), outline=OUT, w=4)
    pen.ellipse(960, 880, 190, 34, fill=(60, 40, 30), outline=None, w=0)
    return texture(comp(img, pen), seed=8, s=0.06)


def senado_plate():
    """the Roman Senate house: marble walls, columns, tiered wooden benches, the presiding curule chair"""
    pen = Pen(); img = vgrad(W, H, (150, 136, 118), (190, 176, 156), 1.0)
    for k in range(9):
        x = 120 + k * 210; pen.poly([(x - 24, 760), (x + 24, 760), (x + 20, 120), (x - 20, 120)], fill=ROMAN, outline=OUT, w=3)
        pen.poly([(x - 34, 120), (x + 34, 120), (x + 28, 96), (x - 28, 96)], fill=shade(ROMAN, 1.02), outline=OUT, w=2.5)
    pen.poly([(0, 96), (W, 96), (W, 60), (0, 60)], fill=shade(ROMAN, 0.95), outline=OUT, w=3)
    for k in range(8):   # marble wall panels between the columns
        x = 225 + k * 210; pen.poly([(x - 60, 300), (x + 60, 300), (x + 60, 640), (x - 60, 640)], fill=(206, 192, 170), outline=(150, 136, 118), w=2)
        pen.line([(x - 40, 340), (x - 10, 450), (x + 30, 600)], (184, 170, 150, 180), 2)
    for k in range(3):   # benches
        y = 820 + k * 70
        pen.poly([(0, y), (W, y), (W, y + 40), (0, y + 40)], fill=(130, 96, 64), outline=OUT, w=3)
    pen.poly([(0, 760), (W, 760), (W, 820), (0, 820)], fill=(200, 190, 170), outline=None)
    for k in range(10): pen.line([(k * 200, 760), (k * 200 + 100, 820)], (180, 170, 150), 2)
    pen.poly([(1700, 760), (1820, 760), (1810, 640), (1710, 640)], fill=(196, 152, 72), outline=OUT, w=3)   # sella curulis
    return texture(comp(img, pen), seed=9, s=0.05)


def museo_plate():
    """Museo Numantino today: white walls, glass cases with painted vases and a bronze tessera, spot lights"""
    pen = Pen(); img = vgrad(W, H, (226, 224, 218), (244, 242, 236), 1.0)
    pen.poly([(0, 760), (W, 760), (W, H), (0, H)], fill=(170, 150, 120), outline=None)
    for k in range(3):
        x = 240 + k * 600
        pen.poly([(x, 760), (x + 360, 760), (x + 360, 600), (x, 600)], fill=(120, 110, 100), outline=OUT, w=3)
        pen.poly([(x, 600), (x + 360, 600), (x + 360, 300), (x, 300)], fill=(210, 230, 236, 120), outline=OUT, w=3)
        for j in range(2):
            vx = x + 110 + j * 140
            pen.poly([(vx - 40, 600), (vx + 40, 600), (vx + 50, 520), (vx + 30, 470), (vx - 30, 470), (vx - 50, 520)], fill=(214, 176, 130), outline=OUT, w=2.5)
            pen.line([(vx - 46, 530), (vx + 46, 530)], (150, 60, 40), 4)
            pen.poly([(vx - 20, 520), (vx + 10, 500), (vx + 20, 520), (vx, 515)], fill=(90, 60, 40), outline=None)
        pen.ellipse(x + 180, 200, 60, 20, fill=(255, 250, 220, 120), outline=None, w=0)
    return texture(comp(img, pen), seed=10, s=0.03)


def teatro_plate():
    """a Golden-Age corral de comedias stage: curtain, wooden boards, painted backdrop of a wall (Cervantes' play)"""
    pen = Pen(); img = vgrad(W, H, (60, 40, 34), (90, 60, 46), 1.0)
    pen.poly([(240, 160), (1680, 160), (1680, 760), (240, 760)], fill=(176, 160, 130), outline=OUT, w=4)   # backdrop
    celt_wall(pen, 260, 1660, 700, 220, lw=3)
    for x0, x1 in ((0, 300), (1620, W)):
        pen.poly([(x0, 0), (x1, 0), (x1, 820), (x0, 820)], fill=(130, 30, 34), outline=OUT, w=4)
        for k in range(5): pen.line([(x0 + 20 + k * (x1 - x0) / 5, 0), (x0 + 30 + k * (x1 - x0) / 5, 820)], (100, 22, 26), 5)
    pen.poly([(0, 0), (W, 0), (W, 100), (0, 120)], fill=(130, 30, 34), outline=OUT, w=4)
    pen.poly([(0, 760), (W, 760), (W, H), (0, H)], fill=(150, 110, 70), outline=None)
    for k in range(10): pen.line([(0, 780 + k * 32), (W, 780 + k * 32)], (120, 86, 54), 2)
    return texture(comp(img, pen), seed=11, s=0.05)


def register(BG, plate, over_sky):
    BG["numancia"] = over_sky("day", "numancia_A", numancia_hill_plate)
    BG["numancia_dusk"] = over_sky("dusk", "numancia_dusk_A", numancia_hill_plate)
    BG["numancia_snow"] = over_sky("day", "numancia_snow_A", lambda: numancia_hill_plate(snow=True))
    BG["numancia_night"] = over_sky("night", "numancia_night_A", numancia_hill_plate)
    BG["numancia_burnt"] = over_sky("dusk", "numancia_burnt_A", lambda: numancia_hill_plate(burnt=True))
    BG["llanura"] = over_sky("day", "llanura_A", llanura_plate)
    BG["llanura_dusk"] = over_sky("dusk", "llanura_dusk_A", llanura_plate)
    BG["llanura_snow"] = over_sky("day", "llanura_snow_A", lambda: llanura_plate(True))
    BG["muralla"] = over_sky("day", "muralla_A", muralla_plate)
    BG["muralla_dusk"] = over_sky("dusk", "muralla_dusk_A", muralla_plate)
    BG["muralla_night"] = over_sky("night", "muralla_night_A", muralla_plate)
    BG["calle_n"] = over_sky("day", "calle_n_A", calle_numancia_plate)
    BG["calle_n_snow"] = over_sky("day", "calle_n_snow_A", lambda: calle_numancia_plate(True))
    BG["calle_n_dusk"] = over_sky("dusk", "calle_n_dusk_A", calle_numancia_plate)
    BG["campamento"] = over_sky("day", "campamento_A", campamento_plate)
    BG["campamento_snow"] = over_sky("day", "campamento_snow_A", lambda: campamento_plate(True))
    BG["circun"] = over_sky("day", "circun_A", circunvalacion_plate)
    BG["circun_snow"] = over_sky("day", "circun_snow_A", lambda: circunvalacion_plate(snow=True))
    BG["circun_night"] = over_sky("night", "circun_night_A", lambda: circunvalacion_plate(night=True))
    BG["rio_cerrado"] = over_sky("day", "rio_cerrado_A", rio_cerrado_plate)
    BG["segeda"] = over_sky("day", "segeda_A", segeda_plate)
    BG["roma"] = over_sky("day", "roma_A", roma_foro_plate)
    BG["yacimiento"] = over_sky("day", "yacimiento_A", yacimiento_plate)
    BG["casa_celt"] = lambda t: plate("casa_celt", casa_celt_plate)
    BG["senado"] = lambda t: plate("senado", senado_plate)
    BG["museo"] = lambda t: plate("museo", museo_plate)
    BG["teatro"] = lambda t: plate("teatro", teatro_plate)
