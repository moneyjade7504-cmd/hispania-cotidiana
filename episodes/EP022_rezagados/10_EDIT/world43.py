# -*- coding: utf-8 -*-
"""v7 environments for EP010 «Rocroi 1643». Exteriors are RGBA over the sky (+11 times of day each), interiors RGB."""
import math, random
from PIL import Image
from ink import Pen, W, H, lerp, mix
from civil import OUT, shade
from castilla import PAL, ridge, tree
import detail as DT
from world25 import bricks, bare_tree, hedge, mud, tower, city_wall, pavilion, ridge_tent, gabion

STONE = (190, 176, 150); EARTH = (150, 140, 96); WATER = (106, 138, 150)


def _r(s): return random.Random(s)


def star_fort(pen, cx, base, w, h, lw=3, haze=0.0, col=STONE):
    """low bastioned trace (traza italiana) seen from the plain: bastions, curtains, glacis, a church spire inside"""
    hz = lambda c: mix(c, (214, 222, 228), haze) if haze else c
    pen.poly([(cx - w * 0.62, base + h * 0.25), (cx + w * 0.62, base + h * 0.25), (cx + w * 0.5, base), (cx - w * 0.5, base)], fill=hz((150, 150, 100)), outline=OUT, w=lw)   # glacis
    for k in range(-2, 3):   # bastions as forward-pointing wedges
        bx = cx + k * w * 0.22
        pen.poly([(bx - w * 0.08, base), (bx, base - h * 0.15 + abs(k) * 2), (bx + w * 0.08, base), (bx + w * 0.06, base - h * 0.75), (bx - w * 0.06, base - h * 0.75)], fill=hz(col), outline=OUT, w=lw)
        pen.line([(bx - w * 0.06, base - h * 0.75), (bx + w * 0.06, base - h * 0.75)], hz(shade(col, 0.8)), lw * 1.2)
    pen.poly([(cx - w * 0.48, base - h * 0.2), (cx + w * 0.48, base - h * 0.2), (cx + w * 0.48, base - h * 0.62), (cx - w * 0.48, base - h * 0.62)], fill=hz(shade(col, 0.92)), outline=OUT, w=lw)
    for k in range(7):   # roofs of the town peeping over the walls
        x = cx - w * 0.38 + k * w * 0.12; pen.poly([(x, base - h * 0.62), (x + w * 0.1, base - h * 0.62), (x + w * 0.05, base - h * 0.9)], fill=hz((160, 84, 60)), outline=OUT, w=lw * 0.8)
    pen.poly([(cx - w * 0.02, base - h * 0.62), (cx + w * 0.02, base - h * 0.62), (cx + w * 0.02, base - h * 1.3), (cx, base - h * 1.6), (cx - w * 0.02, base - h * 1.3)], fill=hz((170, 160, 140)), outline=OUT, w=lw)


def windmill(pen, x, base, s, t=0.0, lw=3):
    pen.poly([(x - s * 0.3, base), (x + s * 0.3, base), (x + s * 0.2, base - s * 1.2), (x - s * 0.2, base - s * 1.2)], fill=(196, 180, 150), outline=OUT, w=lw)
    pen.poly([(x - s * 0.26, base - s * 1.2), (x + s * 0.26, base - s * 1.2), (x, base - s * 1.5)], fill=(150, 90, 64), outline=OUT, w=lw)
    hub = (x, base - s * 1.25)
    for k in range(4):
        a = t * 0.8 + k * math.pi / 2
        e = (hub[0] + math.cos(a) * s * 1.1, hub[1] + math.sin(a) * s * 1.1)
        pen.line([hub, e], (110, 80, 54), lw * 1.5)
        n = (-math.sin(a), math.cos(a))
        pen.poly([(hub[0] + math.cos(a) * s * 0.3, hub[1] + math.sin(a) * s * 0.3), e, (e[0] + n[0] * s * 0.18, e[1] + n[1] * s * 0.18),
                  (hub[0] + math.cos(a) * s * 0.3 + n[0] * s * 0.18, hub[1] + math.sin(a) * s * 0.3 + n[1] * s * 0.18)], fill=(236, 228, 206, 220), outline=OUT, w=lw * 0.6)


def reeds(pen, x0, x1, y0, y1, seed=1, n=60):
    r = _r(seed)
    for _ in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1); s = 20 + (y - y0) * 0.12
        for j in range(3):
            pen.line([(x + j * 4, y), (x + j * 4 + r.uniform(-8, 8), y - s * r.uniform(0.8, 1.4))], (96, 112, 64), 2.5)
        if r.random() < 0.3: pen.ellipse(x + 4, y - s * 1.2, 3, 8, fill=(110, 76, 50), outline=None, w=0)


def pools(pen, y0, seed=1, n=10):
    r = _r(seed)
    for _ in range(n):
        x, y = r.uniform(0, W), r.uniform(y0 + 10, H - 30); s = 30 + (y - y0) * 0.3
        pen.ellipse(x, y, s * 2.2, s * 0.35, fill=WATER + (210,), outline=(80, 96, 70), w=2)
        pen.line([(x - s * 0.8, y - s * 0.08), (x - s * 0.2, y - s * 0.08)], (190, 210, 220), 2)


# ------------------------------------------------------------------ plates
def llanura_plate(fort=True):
    """the plain of Rocroi: open ground, woods on both flanks, the small fortress on the horizon"""
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 600, 24, pal["far"], seed=4301); DT.far_layer(pen, 630, pal["far"], seed=4302)
    if fort: star_fort(pen, 960, 660, 300, 60, lw=2, haze=0.3)
    r = _r(4303)
    for k in range(10): tree(pen, r.uniform(-60, 380), 690 + r.uniform(0, 30), r.uniform(0.9, 1.3), col=(96, 112, 74), seed=4304 + k)
    for k in range(10): tree(pen, r.uniform(1540, W + 60), 690 + r.uniform(0, 30), r.uniform(0.9, 1.3), col=(96, 112, 74), seed=4320 + k)
    pen.poly([(-50, 690), (W + 50, 684), (W + 50, H + 50), (-50, H + 50)], fill=(160, 152, 100), outline=None)
    DT.ground(pen, 692, (160, 152, 100), seed=4340, kind="grass", density=0.9)
    pools(pen, 760, seed=4341, n=5)
    return pen.result()


def fuerte_plate():
    """close view of Rocroi's bastioned walls with the besiegers' trenches and gabions"""
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 560, 20, pal["far"], seed=4351)
    star_fort(pen, 960, 720, 1300, 230, lw=4)
    pen.poly([(-50, 760), (W + 50, 750), (W + 50, H + 50), (-50, H + 50)], fill=EARTH, outline=None)
    DT.ground(pen, 762, EARTH, seed=4352, kind="dirt", density=0.6)
    for k in range(11): gabion(pen, 80 + k * 170, 900, 44)
    pen.poly([(-50, 905), (W + 50, 905), (W + 50, 935), (-50, 935)], fill=(110, 88, 62), outline=OUT, w=3)
    for x in (300, 1500): DT.smoke(pen, x, 640, s=1.2, seed=x)
    return pen.result()


def pantano_plate():
    """boggy ground with reeds and standing water, woods behind (La Ferté's charge bogs down here)"""
    pal = PAL["day"]; pen = Pen()
    DT.far_layer(pen, 620, pal["far"], seed=4361)
    r = _r(4362)
    for k in range(16): tree(pen, r.uniform(-40, W + 40), 680 + r.uniform(0, 20), r.uniform(0.8, 1.2), col=(96, 108, 74), seed=4363 + k)
    pen.poly([(-50, 690), (W + 50, 686), (W + 50, H + 50), (-50, H + 50)], fill=(120, 122, 84), outline=None)
    DT.ground(pen, 692, (120, 122, 84), seed=4380, kind="grass", density=0.6)
    pools(pen, 720, seed=4381, n=14); mud(pen, 760, seed=4382, n=12)
    reeds(pen, 0, W, 740, H - 20, seed=4383, n=70)
    return pen.result()


def paso_plate():
    """the narrow defile between woods and marsh the French army filed through"""
    pal = PAL["day"]; pen = Pen()
    DT.far_layer(pen, 620, pal["far"], seed=4391)
    r = _r(4392)
    for k in range(14): tree(pen, r.uniform(-80, 640), 760 + r.uniform(-60, 120), r.uniform(1.1, 1.6), col=(84, 100, 66), seed=4393 + k)
    pen.poly([(-50, 700), (W + 50, 696), (W + 50, H + 50), (-50, H + 50)], fill=(130, 128, 88), outline=None)
    pen.poly([(820, 700), (1040, 700), (1300, H + 50), (560, H + 50)], fill=(170, 150, 110), outline=None)   # the road
    DT.ground(pen, 702, (130, 128, 88), seed=4410, kind="grass", density=0.5)
    pools(pen, 760, seed=4411, n=6); reeds(pen, 1350, W, 760, H - 20, seed=4412, n=50)
    for k in range(10): tree(pen, r.uniform(-80, 520), 900 + r.uniform(0, 160), r.uniform(1.4, 1.9), col=(78, 92, 60), seed=4420 + k)
    return pen.result()


def flandes_plate():
    """flat Flemish countryside: canals, windmills, a church tower — the Spanish Netherlands"""
    pal = PAL["day"]; pen = Pen()
    DT.far_layer(pen, 640, pal["far"], seed=4431, trees=True)
    tower(pen, 1380, 670, 50, 170, col=(176, 110, 80), seed=4432, lw=2, haze=0.3, roof=True)
    for x, s in ((300, 70), (760, 52), (1650, 64)): windmill(pen, x, 690, s, 0.4)
    pen.poly([(-50, 690), (W + 50, 686), (W + 50, H + 50), (-50, H + 50)], fill=(146, 156, 96), outline=None)
    DT.ground(pen, 692, (146, 156, 96), seed=4433, kind="grass", density=0.6)
    pen.poly([(-50, 820), (W + 50, 780), (W + 50, 820), (-50, 870)], fill=WATER, outline=OUT, w=2)   # canal
    for k in range(20):
        rr = _r(4440 + k); y = rr.uniform(790, 850); x = rr.uniform(0, W); pen.line([(x, y), (x + 60, y - 2)], (180, 204, 214), 2)
    return pen.result()


def valenciennes_plate():
    """Valenciennes: brick walls and towers on the Scheldt"""
    pal = PAL["day"]; pen = Pen()
    ridge(pen, 600, 20, pal["far"], seed=4451)
    r = _r(4452)
    for k in range(8): tower(pen, 300 + k * 170 + r.uniform(-20, 20), 680, r.uniform(36, 48), r.uniform(150, 240), col=mix((170, 100, 76), (214, 222, 228), 0.2), seed=4453 + k, lw=2, haze=0.25, roof=True)
    city_wall(pen, 120, 1800, 740, 100, col=(170, 100, 76), seed=4460, lw=3, gate=(960, 70))
    pen.poly([(-50, 760), (W + 50, 750), (W + 50, 830), (-50, 840)], fill=WATER, outline=OUT, w=3)
    pen.poly([(-50, 836), (W + 50, 826), (W + 50, H + 50), (-50, H + 50)], fill=(150, 150, 96), outline=None)
    DT.ground(pen, 840, (150, 150, 96), seed=4461, kind="grass", density=0.6)
    return pen.result()


def dunas_plate():
    """the Dunes near Dunkirk: sand hills, marram grass, the sea and ships offshore"""
    pal = PAL["day"]; pen = Pen()
    pen.poly([(-50, 620), (W + 50, 620), (W + 50, 700), (-50, 700)], fill=(96, 130, 146), outline=None)
    for k in range(3):
        x = 300 + k * 600; pen.poly([(x, 640), (x + 120, 640), (x + 100, 656), (x + 20, 656)], fill=(110, 76, 50), outline=OUT, w=2)
        pen.line([(x + 60, 640), (x + 60, 580)], OUT, 3); pen.poly([(x + 62, 584), (x + 100, 610), (x + 62, 630)], fill=(236, 228, 206), outline=OUT, w=2)
    for k, (y, c) in enumerate(((700, (220, 200, 150)), (780, (210, 188, 136)), (880, (200, 176, 124)))):
        pts = [(x, y - 40 * math.sin(x / (220 + k * 60) + k) - 20) for x in range(-50, W + 90, 40)]
        pen.poly(pts + [(W + 50, H + 50), (-50, H + 50)], fill=c, outline=OUT, w=3)
    r = _r(4471)
    for _ in range(90):
        x, y = r.uniform(0, W), r.uniform(700, H); s = 14 + (y - 700) * 0.08
        for j in range(4): pen.line([(x + j * 3, y), (x + j * 3 + r.uniform(-10, 10), y - s)], (130, 140, 80), 2)
    return pen.result()


def gazette_plate():
    """Renaudot's printing shop: a wooden hand press, sheets drying on lines, a type case"""
    pen = Pen(); pen.img.paste(Image.new("RGBA", pen.img.size, (130, 104, 80, 255)))
    pen.poly([(-50, 780), (W + 50, 780), (W + 50, H + 50), (-50, H + 50)], fill=(100, 76, 56), outline=OUT, w=3)
    for k in range(12): pen.line([(k * 180, 780), (k * 180 - 120, H)], (84, 64, 48), 3)
    for k in range(3): pen.line([(0, 160 + k * 40), (W, 150 + k * 40)], (90, 70, 50), 2)
    r = _r(4481)
    for k in range(16):   # sheets drying
        x = 60 + k * 118; y = 160 + (k % 3) * 40
        pen.poly([(x, y), (x + 90, y), (x + 92, y + 120), (x + 2, y + 120)], fill=(240, 232, 210), outline=OUT, w=2)
        for j in range(5): pen.line([(x + 10, y + 20 + j * 18), (x + 80, y + 20 + j * 18)], (130, 110, 90), 2)
    # the press
    px = 1300
    for sx in (px - 160, px + 160): pen.poly([(sx - 22, 780), (sx + 22, 780), (sx + 22, 330), (sx - 22, 330)], fill=(110, 74, 46), outline=OUT, w=4)
    pen.poly([(px - 200, 330), (px + 200, 330), (px + 200, 290), (px - 200, 290)], fill=(110, 74, 46), outline=OUT, w=4)
    pen.poly([(px - 120, 520), (px + 120, 520), (px + 120, 480), (px - 120, 480)], fill=(96, 64, 40), outline=OUT, w=4)
    pen.line([(px, 330), (px, 480)], (60, 50, 44), 12); pen.line([(px, 420), (px + 220, 380)], (80, 60, 40), 10)
    pen.poly([(px - 240, 640), (px + 240, 640), (px + 240, 600), (px - 240, 600)], fill=(120, 84, 52), outline=OUT, w=4)
    pen.poly([(px - 110, 600), (px + 110, 600), (px + 110, 586), (px - 110, 586)], fill=(240, 232, 210), outline=OUT, w=2)
    # type case
    pen.poly([(140, 520), (620, 520), (620, 780), (140, 780)], fill=(120, 84, 52), outline=OUT, w=4)
    for i in range(6):
        for j in range(4): pen.poly([(160 + i * 76, 540 + j * 56), (220 + i * 76, 540 + j * 56), (220 + i * 76, 586 + j * 56), (160 + i * 76, 586 + j * 56)], fill=(90, 64, 44), outline=OUT, w=2)
    return pen.result()


def camara_fr_plate():
    """French royal chamber: blue hangings with gold fleurs, canopy bed (Louis XIII's death)"""
    import ren
    pen = Pen(); pen.img.paste(Image.new("RGBA", pen.img.size, (60, 76, 130, 255)))
    for y in range(80, 760, 110):
        for x in range(60 + (y // 110 % 2) * 60, W, 120): ren.fleur(pen, x, y, 22, (214, 172, 70))
    pen.poly([(-50, 780), (W + 50, 780), (W + 50, H + 50), (-50, H + 50)], fill=(110, 84, 62), outline=OUT, w=3)
    for k in range(14): pen.line([(k * 150, 780), (k * 150 - 200, H)], (92, 70, 52), 3)
    pen.poly([(900, 820), (1700, 820), (1700, 700), (900, 700)], fill=(44, 60, 120), outline=OUT, w=4)
    pen.poly([(880, 700), (1720, 700), (1720, 660), (880, 660)], fill=(240, 236, 222), outline=OUT, w=3)
    for px in (890, 1710): pen.line([(px, 840), (px, 240)], (110, 80, 50), 12)
    pen.poly([(870, 240), (1730, 240), (1730, 310), (870, 310)], fill=(44, 60, 120), outline=OUT, w=4)
    for k in range(9): ren.fleur(pen, 920 + k * 96, 276, 18, (214, 172, 70))
    pen.poly([(870, 310), (960, 310), (940, 660), (890, 660)], fill=(54, 70, 136), outline=OUT, w=3)
    return pen.result()


def soria_plate():
    """today: a parade ground, the regimental colour of the Soria nº 9"""
    pal = PAL["day"]; pen = Pen()
    pen.poly([(200, 700), (1720, 700), (1720, 420), (200, 420)], fill=(214, 200, 170), outline=OUT, w=3)   # barracks facade
    for k in range(12): pen.poly([(260 + k * 122, 480), (320 + k * 122, 480), (320 + k * 122, 580), (260 + k * 122, 580)], fill=(80, 70, 64), outline=OUT, w=2)
    pen.poly([(180, 420), (1740, 420), (960, 330)], fill=(160, 84, 60), outline=OUT, w=3)
    pen.line([(960, 700), (960, 240)], (80, 80, 84), 8)
    pen.poly([(964, 250), (1180, 250), (1180, 330), (964, 330)], fill=(176, 40, 36), outline=OUT, w=3)
    pen.poly([(964, 274), (1180, 274), (1180, 306), (964, 306)], fill=(230, 190, 60), outline=None)
    pen.poly([(-50, 700), (W + 50, 700), (W + 50, H + 50), (-50, H + 50)], fill=(176, 170, 156), outline=None)
    return pen.result()


def register(BG, plate, over_sky):
    BG["rocroi"] = over_sky("day", "rocroi_A", llanura_plate)
    BG["rocroi_llano"] = over_sky("day", "rocroi_llano_A", lambda: llanura_plate(fort=False))
    BG["rocroi_fuerte"] = over_sky("day", "rocroi_fuerte_A", fuerte_plate)
    BG["pantano"] = over_sky("day", "pantano_A", pantano_plate)
    BG["paso"] = over_sky("day", "paso_A", paso_plate)
    BG["flandes"] = over_sky("day", "flandes_A", flandes_plate)
    BG["valenciennes"] = over_sky("day", "valenciennes_A", valenciennes_plate)
    BG["dunas"] = over_sky("day", "dunas_A", dunas_plate)
    BG["soria9"] = over_sky("day", "soria9_A", soria_plate)
    BG["gazette"] = lambda t: plate("gazette", gazette_plate)
    BG["camara_fr"] = lambda t: plate("camara_fr", camara_fr_plate)
