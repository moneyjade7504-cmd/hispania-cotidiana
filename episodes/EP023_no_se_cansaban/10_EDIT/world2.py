# -*- coding: utf-8 -*-
"""EP007 v02 — new environments built for script beats that reused one plate too often.
Interiors keep the floor line of interior_plate (~690-760) so existing actor placements still stand on the floor;
exteriors keep the street ground line (~760). Registered into stage.BG by register()."""
import math, random
import numpy as np
from PIL import Image
from ink import Pen, W, H, lerp, mix
from civil import OUT, shade
from castilla import PAL, vgrad, texture, comp, house, church, tree, fence, jar, ridge, cloud
import props2 as P2


def _stone_wall(pen, y_floor, wall, seed=3, rows=14, bw=96, bh=52):
    r = random.Random(seed)
    pen.poly([(0, 0), (W, 0), (W, y_floor), (0, y_floor)], fill=wall, outline=None)
    for row in range(rows):
        y = y_floor - row * bh
        for k in range(W // bw + 2):
            x = (k + (row % 2) * 0.5) * bw + r.uniform(-8, 8)
            pen.poly([(x, y), (x + bw - 8, y + r.uniform(-3, 3)), (x + bw - 10, y - bh + 6), (x + 2, y - bh + 4)], fill=shade(wall, r.uniform(0.86, 1.06)), outline=shade(wall, 0.7), w=1.6)


def _earth_floor(pen, y, col=(104, 82, 62), seed=1):
    pen.poly([(0, y), (W, y), (W, H), (0, H)], fill=col, outline=None)
    for k in range(40):
        r = random.Random(k + seed); pen.ellipse(r.uniform(0, W), r.uniform(y + 20, H - 10), r.uniform(6, 20), r.uniform(2, 5), fill=shade(col, 0.85), outline=None, w=0)


def _beams(pen, xs=(380, 1100, 1700), y1=700, col=(76, 54, 38)):
    for x in xs:
        pen.poly([(x - 20, 0), (x + 20, 0), (x + 20, y1), (x - 20, y1)], fill=col, outline=OUT, w=3)
    pen.poly([(0, 60), (W, 40), (W, 90), (0, 110)], fill=shade(col, 0.92), outline=OUT, w=3)


def _herbs(pen, x0, n, y=110, ln=90):
    for k in range(n):
        x = x0 + k * 60
        pen.line([(x, y), (x, y + ln)], (150, 130, 100), 2)
        for j in range(5):
            pen.ellipse(x + (j % 2 - 0.5) * 14, y + ln + j * 14, 10, 7, fill=(110, 120, 70) if k % 2 else (176, 120, 70), outline=OUT, w=1.5)


def _straw_bed(pen, x, y, w_, blanket=None):
    pen.poly([(x, y), (x + w_, y - 10), (x + w_ + 30, y + 50), (x - 20, y + 60)], fill=(196, 168, 106), outline=OUT, w=3)
    for k in range(16):
        xx = x + k * w_ / 16; pen.line([(xx, y + 4), (xx + 24, y + 50)], (170, 140, 80), 2)
    if blanket:
        pen.poly([(x + w_ * 0.35, y - 6), (x + w_ + 10, y - 12), (x + w_ + 34, y + 44), (x + w_ * 0.4, y + 52)], fill=blanket, outline=OUT, w=3)
        for k in range(4):
            pen.line([(x + w_ * (0.42 + k * 0.15), y - 6), (x + w_ * (0.46 + k * 0.15), y + 50)], shade(blanket, 0.8), 3)


def _wattle(pen, x0, x1, y0, y1):
    pen.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill=(120, 96, 64), outline=OUT, w=3)
    for k in range(int((y1 - y0) / 28)):
        y = y0 + 20 + k * 28; pen.line([(x0, y), (x1, y + 4)], (92, 70, 46), 4)
    for x in range(int(x0) + 10, int(x1), 60):
        pen.line([(x, y0 - 5), (x, y1 + 5)], (84, 62, 40), 7)


def _ox_head(pen, x, y, s=1.0, col=(176, 140, 104)):
    pen.poly([(x - 60 * s, y + 70 * s), (x - 50 * s, y), (x + 50 * s, y - 10 * s), (x + 110 * s, y + 40 * s), (x + 120 * s, y + 90 * s), (x + 60 * s, y + 100 * s)], fill=col, outline=OUT, w=3)
    for e in (-1, 1):
        pen.line([(x + 10 * s + e * 30 * s, y), (x + e * 70 * s, y - 50 * s), (x + e * 80 * s, y - 70 * s)], (236, 226, 200), 8 * s)
    pen.ellipse(x + 50 * s, y + 30 * s, 7 * s, 7 * s, fill=(20, 16, 14), outline=None, w=0)
    pen.ellipse(x + 110 * s, y + 84 * s, 18 * s, 12 * s, fill=shade(col, 0.7), outline=OUT, w=2)


def _pig(pen, x, y, s=1.0, col=(214, 160, 150)):
    pen.ellipse(x, y, 90 * s, 50 * s, fill=col, outline=OUT, w=3)
    pen.ellipse(x + 92 * s, y + 6 * s, 26 * s, 20 * s, fill=shade(col, 1.03), outline=OUT, w=3)
    pen.ellipse(x + 110 * s, y + 10 * s, 9 * s, 7 * s, fill=shade(col, 0.8), outline=OUT, w=2)
    pen.poly([(x + 70 * s, y - 34 * s), (x + 84 * s, y - 60 * s), (x + 92 * s, y - 30 * s)], fill=shade(col, 0.9), outline=OUT, w=2)
    for dx in (-50, -20, 30, 56):
        pen.line([(x + dx * s, y + 40 * s), (x + dx * s, y + 70 * s)], shade(col, 0.8), 12 * s)


# =================================================================== interiors (RGB)
def alcoba_plate():
    """sleeping corner: straw pallets + blankets, clothes on pegs, high window at dawn, oxen and a pig behind the wattle"""
    pen = Pen(); img = vgrad(W, H, (66, 50, 42), (92, 70, 54), 1.0)
    _stone_wall(pen, 690, (116, 92, 72), seed=11)
    pen.poly([(1180, 180), (1300, 180), (1300, 320), (1180, 320)], fill=(200, 196, 190), outline=OUT, w=4)   # high window, dawn light
    pen.line([(1240, 180), (1240, 320)], OUT, 5)
    _beams(pen, (260, 900, 1560))
    _earth_floor(pen, 690, seed=21)
    _wattle(pen, 0, 560, 470, 760)
    _ox_head(pen, 140, 360, 1.0); _ox_head(pen, 330, 380, 0.9, col=(150, 116, 86))
    for x in (760, 860, 960):   # pegs with clothes
        pen.ellipse(x, 300, 8, 8, fill=(80, 60, 40), outline=OUT, w=2)
    pen.poly([(740, 300), (790, 300), (800, 460), (730, 470)], fill=(150, 74, 56), outline=OUT, w=3)
    pen.poly([(840, 300), (880, 300), (900, 430), (830, 440)], fill=(124, 110, 82), outline=OUT, w=3)
    pen.poly([(944, 300), (976, 300), (990, 400), (930, 410)], fill=(186, 146, 76), outline=OUT, w=3)
    _straw_bed(pen, 820, 820, 620, blanket=(130, 110, 90)); _straw_bed(pen, 1160, 930, 600, blanket=(150, 90, 70))
    P2.arca(pen, 1760, 760, 1.6)
    return texture(comp(img, pen), seed=6, s=0.06)


def hogar_plate():
    """the hearth up close: stone ring, pot on a chain, smoke to the roof hole, sausages and herbs on the beams, bench and jugs"""
    pen = Pen(); img = vgrad(W, H, (54, 40, 34), (84, 62, 48), 1.0)
    _stone_wall(pen, 700, (104, 82, 64), seed=13)
    _beams(pen, (300, 1620), col=(56, 40, 30))
    pen.poly([(820, 0), (1100, 0), (1060, 40), (860, 40)], fill=(150, 160, 170), outline=OUT, w=3)   # roof hole (daylight)
    for k in range(9):   # sausages on a pole
        x = 420 + k * 36; pen.line([(x, 140), (x + 4, 230)], (150, 60, 46), 14); pen.line([(x, 140), (x + 4, 230)], OUT, 2)
    pen.line([(380, 140), (760, 140)], (90, 64, 44), 8)
    _herbs(pen, 1240, 5)
    _earth_floor(pen, 700, (96, 74, 56), seed=31)
    pen.poly([(1380, 560), (1840, 560), (1840, 580), (1380, 580)], fill=(110, 80, 54), outline=OUT, w=2.5)   # shelf + bowls
    for k in range(4): P2.cuenco(pen, 1430 + k * 110, 560, 0.9)
    P2.banco(pen, 300, 900, 1.4, w=240); P2.cantaro(pen, 1650, 900, 1.3); P2.cantaro(pen, 1760, 910, 1.0, col=(170, 104, 66))
    pen.ellipse(960, 880, 260, 60, fill=(120, 110, 100), outline=OUT, w=4)   # hearth ring
    for k in range(12):
        a = k / 12 * 2 * math.pi; pen.ellipse(960 + math.cos(a) * 240, 880 + math.sin(a) * 52, 34, 20, fill=(140, 130, 120), outline=OUT, w=2)
    pen.ellipse(960, 880, 200, 36, fill=(60, 40, 30), outline=None, w=0)
    pen.line([(960, 40), (960, 620)], (60, 56, 54), 5)   # chain
    P2.caldero(pen, 960, 880, 1.7, t=0.3, fire=False)
    return texture(comp(img, pen), seed=7, s=0.06)


def despensa_plate():
    """storeroom: grain sacks, big tinajas, chest, garlic/onion ropes, flour bin"""
    pen = Pen(); img = vgrad(W, H, (62, 48, 40), (88, 68, 52), 1.0)
    _stone_wall(pen, 700, (112, 90, 70), seed=17)
    _beams(pen, (520, 1400))
    for k in range(6):   # garlic and onion ropes
        x = 620 + k * 110; pen.line([(x, 100), (x, 320)], (170, 150, 110), 3)
        for j in range(7): pen.ellipse(x + (j % 2 - 0.5) * 16, 140 + j * 26, 16, 14, fill=(236, 226, 206) if k % 2 else (190, 120, 70), outline=OUT, w=1.6)
    _earth_floor(pen, 700, seed=41)
    for k in range(4):   # tinajas
        x = 160 + k * 190; s = 2.6 - (k % 2) * 0.4
        pen.poly([(x - 40 * s, 900), (x - 60 * s, 900 - 90 * s), (x - 30 * s, 900 - 150 * s), (x + 30 * s, 900 - 150 * s), (x + 60 * s, 900 - 90 * s), (x + 40 * s, 900)],
                 fill=(186, 116, 72) if k % 2 else (166, 104, 66), outline=OUT, w=3)
        pen.ellipse(x, 900 - 150 * s, 32 * s, 9 * s, fill=(90, 60, 40), outline=OUT, w=2)
    for k in range(7):   # sacks
        x = 1180 + (k % 4) * 150 + (k // 4) * 70; y = 960 - (k // 4) * 110
        pen.poly([(x - 66, y), (x + 66, y), (x + 60, y - 120), (x + 20, y - 150), (x - 20, y - 150), (x - 60, y - 120)], fill=(206, 186, 140), outline=OUT, w=3)
        pen.line([(x - 22, y - 140), (x + 22, y - 140)], (150, 120, 80), 4)
    P2.arca(pen, 1000, 980, 1.7)
    return texture(comp(img, pen), seed=8, s=0.06)


def telar_plate():
    """weaving corner by the window: loom, distaff, wool baskets, folded cloth, patched clothes"""
    pen = Pen(); img = vgrad(W, H, (70, 54, 44), (98, 76, 60), 1.0)
    _stone_wall(pen, 700, (124, 100, 78), seed=19)
    pen.poly([(240, 200), (520, 200), (520, 460), (240, 460)], fill=(210, 214, 206), outline=OUT, w=4)   # window
    pen.line([(380, 200), (380, 460)], OUT, 5); pen.line([(240, 330), (520, 330)], OUT, 5)
    _beams(pen, (760, 1500))
    _earth_floor(pen, 700, seed=51)
    P2.telar(pen, 1180, 900, 2.6, t=0.2, cloth=(150, 74, 56))
    for k in range(3):   # wool baskets
        x = 1640 + k * 90; pen.poly([(x - 40, 900), (x + 40, 900), (x + 50, 840), (x - 50, 840)], fill=(160, 120, 70), outline=OUT, w=3)
        for j in range(3): pen.ellipse(x - 24 + j * 24, 836, 18, 14, fill=(236, 230, 214), outline=OUT, w=1.6)
    for k in range(4):   # folded cloth on a bench
        pen.poly([(140, 820 - k * 24), (420, 820 - k * 24), (420, 800 - k * 24), (140, 800 - k * 24)], fill=[(150, 74, 56), (110, 120, 98), (98, 112, 132), (226, 214, 186)][k], outline=OUT, w=2)
    P2.banco(pen, 280, 900, 1.5, w=330)
    return texture(comp(img, pen), seed=9, s=0.06)


def molino_plate():
    """water-mill interior: millstones under the hopper, wooden gear, flour sacks, the maquila measure on a ledge"""
    pen = Pen(); img = vgrad(W, H, (78, 66, 56), (110, 92, 76), 1.0)
    _stone_wall(pen, 720, (140, 126, 106), seed=23)
    _beams(pen, (200, 1720))
    pen.poly([(0, 720), (W, 720), (W, H), (0, H)], fill=(170, 156, 136), outline=None)   # floury floor
    for k in range(60):
        r = random.Random(k); pen.ellipse(r.uniform(0, W), r.uniform(730, 1070), r.uniform(4, 14), r.uniform(2, 4), fill=(206, 196, 180), outline=None, w=0)
    # wooden case + two millstones + hopper (tolva)
    pen.poly([(620, 860), (1300, 860), (1300, 700), (620, 700)], fill=(130, 96, 64), outline=OUT, w=3)
    pen.ellipse(960, 690, 320, 50, fill=(170, 166, 160), outline=OUT, w=4)
    pen.ellipse(960, 670, 300, 44, fill=(190, 186, 180), outline=OUT, w=3)
    for k in range(10):
        a = k / 10 * math.pi; pen.line([(960, 670), (960 + math.cos(a) * 280, 670 - math.sin(a) * 40)], (150, 146, 140), 2)
    for x in (820, 1100): pen.line([(x, 660), (x, 360)], (110, 80, 54), 14)
    pen.poly([(820, 360), (1100, 360), (1010, 520), (910, 520)], fill=(150, 112, 74), outline=OUT, w=3)   # hopper
    pen.poly([(920, 520), (1000, 520), (980, 600), (940, 600)], fill=(130, 96, 64), outline=OUT, w=3)
    # big gear wheel on the wall
    gx, gy, R = 1560, 420, 220
    pen.ellipse(gx, gy, R, R, fill=None, outline=(110, 80, 54), w=22)
    for k in range(8):
        a = k / 8 * 2 * math.pi; pen.line([(gx, gy), (gx + math.cos(a) * R, gy + math.sin(a) * R)], (110, 80, 54), 14)
    for k in range(24):
        a = k / 24 * 2 * math.pi; pen.line([(gx + math.cos(a) * R, gy + math.sin(a) * R), (gx + math.cos(a) * (R + 26), gy + math.sin(a) * (R + 26))], (96, 70, 46), 12)
    pen.ellipse(gx, gy, 30, 30, fill=(70, 60, 50), outline=OUT, w=3)
    # flour sacks + the maquila measure (wooden box) on a ledge
    for k in range(5):
        x = 140 + k * 120 + (k // 3) * 40; y = 960 - (k // 3) * 110
        pen.poly([(x - 60, y), (x + 60, y), (x + 54, y - 120), (x - 54, y - 120)], fill=(236, 230, 218), outline=OUT, w=3)
    pen.poly([(1380, 740), (1700, 740), (1700, 760), (1380, 760)], fill=(110, 80, 54), outline=OUT, w=3)
    pen.poly([(1480, 740), (1600, 740), (1590, 680), (1490, 680)], fill=(160, 120, 76), outline=OUT, w=3)
    pen.ellipse(1540, 684, 46, 10, fill=(240, 236, 226), outline=OUT, w=2)
    return texture(comp(img, pen), seed=10, s=0.05)


def enfermo_plate():
    """night room with a sickbed: pallet + blanket, candil in a wall niche, drying herbs, a small cross, bowl and jug"""
    pen = Pen(); img = vgrad(W, H, (34, 26, 26), (54, 40, 34), 1.0)
    _stone_wall(pen, 720, (66, 52, 44), seed=29)
    pen.poly([(1380, 300), (1520, 300), (1520, 420), (1380, 420)], fill=(30, 22, 20), outline=OUT, w=3)   # niche
    pen.ellipse(1450, 400, 60, 50, fill=(255, 200, 120, 90), outline=None, w=0)
    pen.poly([(1430, 410), (1470, 410), (1478, 396), (1422, 396)], fill=(160, 120, 80), outline=OUT, w=2)
    pen.poly([(1446, 396), (1450, 370), (1454, 396)], fill=(255, 210, 120), outline=None)
    pen.line([(960, 180), (960, 300)], (120, 96, 70), 8); pen.line([(920, 220), (1000, 220)], (120, 96, 70), 8)   # cross
    _herbs(pen, 300, 6, y=100, ln=70)
    _earth_floor(pen, 720, (66, 50, 40), seed=61)
    _straw_bed(pen, 520, 860, 760, blanket=(120, 96, 80))
    P2.cuenco(pen, 1420, 940, 1.2); P2.cantaro(pen, 1560, 950, 1.1)
    return texture(comp(img, pen), seed=11, s=0.06)


# =================================================================== exteriors (RGBA, drawn over the sky)
def plaza_pozo_plate():
    """village square: great elm, stone well with a pulley, church tower behind, houses round, stone bench"""
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 560, 34, pal["far"], seed=61)
    church(pen, 1000, 700, 0.8, pal, lw=3)
    house(pen, -60, 770, 460, 320, pal, roof="teja", door=0.6, win=0.25, side=0.1, seed=41, lw=3)
    house(pen, 380, 760, 360, 260, pal, roof="paja", door=0.5, side=0.0, seed=42, lw=3)
    house(pen, 1420, 770, 540, 330, pal, roof="teja", door=0.35, win=0.75, side=0.0, seed=43, lw=3)
    pen.poly([(-50, 760), (W + 50, 760), (W + 50, H + 50), (-50, H + 50)], fill=pal["ground"], outline=None)
    for k in range(20):
        r = random.Random(k + 7); pen.ellipse(r.uniform(0, W), r.uniform(800, 1060), r.uniform(8, 18), r.uniform(4, 8), fill=shade(pal["ground"], 0.88), outline=OUT, w=1.5)
    tree(pen, 300, 820, 2.3, col=(96, 116, 70), seed=9)   # the olmo
    # well
    wx, wy = 1240, 860
    pen.poly([(wx - 110, wy), (wx + 110, wy), (wx + 110, wy - 100), (wx - 110, wy - 100)], fill=pal["stone"], outline=OUT, w=3)
    pen.ellipse(wx, wy - 100, 110, 22, fill=(70, 60, 56), outline=OUT, w=3)
    for x in (wx - 90, wx + 90): pen.line([(x, wy - 100), (x, wy - 260)], (110, 80, 54), 12)
    pen.line([(wx - 100, wy - 250), (wx + 100, wy - 250)], (110, 80, 54), 10)
    pen.ellipse(wx, wy - 240, 22, 22, fill=(130, 96, 64), outline=OUT, w=2)
    pen.line([(wx, wy - 240), (wx + 6, wy - 140)], (180, 160, 120), 3)
    pen.poly([(wx - 14, wy - 140), (wx + 26, wy - 140), (wx + 22, wy - 110), (wx - 10, wy - 110)], fill=(130, 96, 64), outline=OUT, w=2)
    pen.poly([(560, 900), (860, 900), (860, 880), (560, 880)], fill=pal["stone"], outline=OUT, w=3)   # bench
    for x in (580, 820): pen.poly([(x, 900), (x + 20, 900), (x + 20, 930), (x, 930)], fill=shade(pal["stone"], 0.85), outline=OUT, w=2)
    return pen.result()


def plaza_fiesta_plate():
    """the same square dressed for the patron's feast: garlands, pennants, ribbons on the elm, a platform for the musicians"""
    pen = Pen(); base = plaza_pozo_plate()
    cols = [(176, 50, 40), (214, 170, 70), (70, 110, 150), (240, 236, 226), (90, 130, 80)]
    for (x0, y0, x1, y1) in ((0, 300, 980, 360), (980, 360, W, 290), (200, 440, 1500, 420)):
        pts = [(lerp(x0, x1, u), lerp(y0, y1, u) + math.sin(math.pi * u) * 70) for u in np.linspace(0, 1, 22)]
        pen.line(pts, (90, 70, 50), 3)
        for i, p in enumerate(pts[1:-1]):
            pen.poly([(p[0] - 14, p[1]), (p[0] + 14, p[1]), (p[0], p[1] + 34)], fill=cols[i % 5], outline=OUT, w=1.6)
    for k in range(6):   # ribbons on the elm
        x = 220 + k * 32; pen.line([(x, 380), (x + 8, 520)], cols[k % 5], 6)
    pen.poly([(1500, 900), (1820, 900), (1820, 860), (1500, 860)], fill=(140, 100, 64), outline=OUT, w=3)
    for x in (1520, 1790): pen.poly([(x, 900), (x + 14, 900), (x + 14, 960), (x, 960)], fill=(110, 80, 54), outline=OUT, w=2)
    lay = pen.result(); base.alpha_composite(lay); return base


def corral_plate():
    """farmyard pen: wattle fence, goats and sheep, a hay stack, trough and milking stool"""
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 560, 30, pal["far"], seed=71)
    house(pen, 1180, 760, 640, 330, pal, roof="paja", door=0.3, side=0.0, seed=51, lw=3)
    pen.poly([(-50, 760), (W + 50, 760), (W + 50, H + 50), (-50, H + 50)], fill=mix(pal["ground"], (150, 150, 100), 0.25), outline=None)
    pen.poly([(80, 760), (420, 760), (360, 560), (140, 560)], fill=(214, 186, 110), outline=OUT, w=3)   # hay stack
    for k in range(10): pen.line([(140 + k * 22, 566), (110 + k * 32, 756)], (190, 160, 90), 2)
    fence(pen, 0, W, 800, 110)
    pen.poly([(1400, 900), (1740, 900), (1720, 950), (1420, 950)], fill=(120, 90, 60), outline=OUT, w=3)   # trough
    pen.poly([(1420, 905), (1720, 905), (1712, 920), (1428, 920)], fill=(120, 150, 160), outline=None)
    pen.ellipse(780, 960, 50, 12, fill=(130, 96, 64), outline=OUT, w=3)   # stool
    for dx in (-30, 0, 30): pen.line([(780 + dx, 966), (780 + dx * 1.4, 1010)], (110, 80, 54), 6)
    return pen.result()


def street_b_plate():
    """a second street: arcaded houses with wooden posts (soportales), a cart, jugs at a door"""
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 560, 40, pal["far"], seed=81)
    for i, (x, w_, rf) in enumerate(((-40, 520, "teja"), (480, 460, "paja"), (940, 520, "teja"), (1460, 520, "teja"))):
        house(pen, x, 770, w_, 360 + (i % 2) * 30, pal, roof=rf, door=0.5, win=0.3 + 0.4 * (i % 2), side=0.0, seed=60 + i, lw=3)
        pen.poly([(x + 10, 560), (x + w_ - 10, 560), (x + w_ - 10, 590), (x + 10, 590)], fill=(120, 88, 58), outline=OUT, w=3)   # gallery beam
        for k in range(4):
            px = x + 30 + k * (w_ - 60) / 3; pen.poly([(px - 9, 590), (px + 9, 590), (px + 9, 770), (px - 9, 770)], fill=(130, 96, 64), outline=OUT, w=2.5)
    pen.poly([(-50, 760), (W + 50, 760), (W + 50, H + 50), (-50, H + 50)], fill=pal["ground"], outline=None)
    for k in range(10): pen.line([(k * 220 - 100, 770), (k * 260 - 400, H)], shade(pal["ground"], 0.9), 2)
    P2.cantaro(pen, 640, 780, 1.1); P2.cantaro(pen, 700, 782, 0.9, col=(170, 104, 66))
    return pen.result()


def matanza_plate():
    """November yard for the matanza: grey morning, bare tree, cauldron on the fire, troughs, a bench, ropes on a beam"""
    pen = Pen(); img = vgrad(W, H, (150, 156, 160), (206, 204, 196), 1.2)
    ridge(pen, 520, 30, (150, 150, 146), seed=91)
    house(pen, 900, 770, 700, 360, PAL["day"], roof="teja", door=0.6, win=0.2, side=0.0, seed=71, lw=3)
    pen.poly([(-50, 760), (W + 50, 760), (W + 50, H + 50), (-50, H + 50)], fill=(170, 156, 130), outline=None)
    for k in range(5):   # bare tree branches
        a = -1.2 + k * 0.5; pen.line([(260, 560), (260 + math.cos(a) * 200, 560 - abs(math.sin(a)) * 220 - 40)], (80, 64, 52), 10 - k)
    pen.poly([(240, 770), (280, 770), (276, 540), (244, 540)], fill=(84, 66, 52), outline=OUT, w=3)
    P2.caldero(pen, 1500, 900, 1.8, t=0.0)
    pen.poly([(420, 930), (860, 930), (840, 880), (440, 880)], fill=(140, 104, 68), outline=OUT, w=3)   # wooden bench (banco de matar)
    for x in (460, 800): pen.poly([(x, 930), (x + 20, 930), (x + 20, 1000), (x, 1000)], fill=(110, 80, 54), outline=OUT, w=2)
    pen.poly([(1000, 960), (1240, 960), (1220, 1010), (1020, 1010)], fill=(120, 90, 60), outline=OUT, w=3)   # trough
    pen.line([(0, 420), (900, 400)], (90, 64, 44), 12)
    for x in (300, 420, 540): pen.line([(x, 412), (x + 4, 520)], (180, 160, 120), 3)
    return texture(comp(img, pen), seed=12, s=0.05)


def tercia_plate():
    """the lord's tithe barn (tercia): big door, stacked sacks and barrels, a table with the steward's ledger and scale"""
    pen = Pen(); img = vgrad(W, H, (150, 170, 176), (224, 220, 200), 1.2)
    st = PAL["day"]["stone"]
    pen.poly([(-20, 160), (W + 20, 160), (W + 20, 780), (-20, 780)], fill=shade(st, 0.9), outline=OUT, w=3)
    for row in range(12): pen.line([(0, 780 - row * 52), (W, 780 - row * 52)], shade(st, 0.8), 2)
    pen.poly([(-20, 160), (W + 20, 160), (W + 20, 100), (-20, 100)], fill=PAL["day"]["roof"], outline=OUT, w=3)
    pts = [(760, 780)] + [(960 - 200 * math.cos(a), 560 - 200 * math.sin(a)) for a in np.linspace(0, math.pi, 20)] + [(1160, 780)]
    pen.poly(pts, fill=(60, 48, 40), outline=OUT, w=4)
    pen.poly([(-50, 780), (W + 50, 780), (W + 50, H + 50), (-50, H + 50)], fill=(196, 178, 140), outline=None)
    for k in range(6):   # sacks
        x = 120 + (k % 3) * 140 + (k // 3) * 70; y = 900 - (k // 3) * 110
        pen.poly([(x - 66, y), (x + 66, y), (x + 60, y - 120), (x - 60, y - 120)], fill=(206, 186, 140), outline=OUT, w=3)
    for k in range(3):   # barrels
        x = 1380 + k * 150
        pen.poly([(x - 60, 900), (x + 60, 900), (x + 70, 820), (x + 60, 740), (x - 60, 740), (x - 70, 820)], fill=(140, 96, 60), outline=OUT, w=3)
        for y in (770, 870): pen.line([(x - 66, y), (x + 66, y)], (70, 66, 64), 5)
    pen.poly([(1100, 880), (1340, 880), (1340, 900), (1100, 900)], fill=(120, 86, 56), outline=OUT, w=3)   # table
    for x in (1120, 1310): pen.poly([(x, 900), (x + 14, 900), (x + 14, 990), (x, 990)], fill=(100, 72, 48), outline=OUT, w=2)
    pen.poly([(1130, 878), (1210, 878), (1214, 866), (1126, 866)], fill=(236, 226, 200), outline=OUT, w=2)   # ledger
    pen.line([(1290, 880), (1290, 790)], (90, 80, 70), 5); pen.line([(1250, 800), (1330, 800)], (90, 80, 70), 4)   # scale
    for x in (1250, 1330): pen.line([(x, 800), (x, 830)], (90, 80, 70), 2); pen.ellipse(x, 834, 20, 6, fill=(180, 150, 90), outline=OUT, w=2)
    return texture(comp(img, pen), seed=13, s=0.05)


def register(BG, plate, over_sky):
    BG["alcoba"] = lambda t: plate("alcoba", alcoba_plate)
    BG["hogar"] = lambda t: plate("hogar", hogar_plate)
    BG["despensa"] = lambda t: plate("despensa", despensa_plate)
    BG["telar_int"] = lambda t: plate("telar_int", telar_plate)
    BG["molino_int"] = lambda t: plate("molino_int", molino_plate)
    BG["enfermo"] = lambda t: plate("enfermo", enfermo_plate)
    BG["matanza_yard"] = lambda t: plate("matanza_yard", matanza_plate)
    BG["tercia"] = lambda t: plate("tercia", tercia_plate)
    BG["plaza"] = over_sky("day", "plaza_A", plaza_pozo_plate)
    BG["plaza_dusk"] = over_sky("dusk", "plaza_dusk_A", plaza_pozo_plate)
    BG["plaza_fiesta"] = over_sky("dusk", "plaza_fiesta_A", plaza_fiesta_plate)
    BG["corral"] = over_sky("day", "corral_A", corral_plate)
    BG["street_b"] = over_sky("day", "street_b_A", street_b_plate)
