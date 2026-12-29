# -*- coding: utf-8 -*-
"""v9 plates for EP011 «La pica». Section views keep attackers and defenders readable in one frame:
bicoca  sunken road + earthwork (27-4-1522): low ground g~1000 (x<900), platform g~RAMP (x>1130)
cerinola  vineyard hill with ditch and low bank (28-4-1503), same levels        patio  drill yard of a garrison, 16th c.
gabinete  a soldier-author's study, 16th c.        estudio  the presenter's room, today        sala_museo  museum wall with a painting of pikes"""
import math, os, random
from PIL import Image
from ink import Pen, W, H, lerp, mix
from civil import OUT, shade
from castilla import PAL, ridge, tree, vgrad, texture, comp
import detail as DT
from world25 import bricks, hedge, tower, bare_tree
RAMP = 846; EARTH = (138, 108, 76)


def _r(s): return random.Random(s)


def villa(pen, x, base, s):
    """the casa di campagna of the Arcimboldi park: loggia, tiled roof, small tower"""
    pen.poly([(x, base), (x + s * 3, base), (x + s * 3, base - s * 1.2), (x, base - s * 1.2)], fill=(220, 190, 150), outline=OUT, w=3); pen.poly([(x - s * 0.15, base - s * 1.2), (x + s * 3.15, base - s * 1.2), (x + s * 2.7, base - s * 1.7), (x + s * 0.3, base - s * 1.7)], fill=(176, 96, 66), outline=OUT, w=3)
    for k in range(5): ax = x + s * (0.45 + k * 0.52); pen.poly([(ax - s * 0.16, base), (ax - s * 0.16, base - s * 0.55), (ax, base - s * 0.78), (ax + s * 0.16, base - s * 0.55), (ax + s * 0.16, base)], fill=(90, 66, 50), outline=OUT, w=2)
    tower(pen, x + s * 2.2, base - s * 1.2, s * 0.6, s * 1.3, col=(206, 170, 130), seed=5, lw=2.5, roof=True, merlons=False)


def _section(seed, hill, g_low=(150, 152, 96), g_top=(146, 146, 92)):
    pen = Pen(); pal = PAL["day"]
    if hill: ridge(pen, 560, 60, pal["far"], seed=seed)
    DT.far_layer(pen, 640, pal["far"], seed=seed + 1); return pen


def _work(pen, seed, g_low, revet):
    """ground + sunken road/ditch + earthwork, cut like a stage section"""
    pen.poly([(-50, 720), (W + 50, 715), (W + 50, H + 50), (-50, H + 50)], fill=g_low, outline=None); DT.ground(pen, 722, g_low, seed=seed, kind="grass", density=0.7)
    pen.poly([(800, 930), (900, 985), (1010, 990), (1060, 930)], fill=(92, 72, 52), outline=OUT, w=3)                                   # the road / ditch
    pen.poly([(1000, 990), (1120, RAMP - 20), (1150, RAMP - 26), (W + 50, RAMP - 26), (W + 50, H + 50), (860, H + 50), (900, 985)], fill=EARTH, outline=OUT, w=4)   # earthwork mass
    pen.poly([(1112, RAMP - 10), (1150, RAMP - 30), (W + 50, RAMP - 30), (W + 50, RAMP + 40), (1150, RAMP + 40)], fill=(150, 146, 92), outline=None)
    r = _r(seed + 2)
    for _ in range(70): x, y = r.uniform(1090, W), r.uniform(RAMP + 50, H); pen.line([(x, y), (x + r.uniform(8, 26), y + r.uniform(-4, 4))], (110, 84, 58), 3)
    if revet:
        for k in range(8): xx = 1008 + k * 14; yy = 985 - k * 19; pen.line([(xx, yy), (xx + 26, yy + 46)], (112, 80, 52), 7)            # fascines on the face
    for k in range(26): x = 1150 + k * 32; pen.line([(x, RAMP - 28), (x + r.uniform(-5, 5), RAMP - 40)], (112, 130, 66), 3)


def bicoca_plate():
    pen = _section(1101, False); r = _r(1102)
    for k in range(9): tree(pen, 40 + k * 150 + r.uniform(-30, 30), 706, r.uniform(0.7, 0.95), col=(104, 130, 78), seed=1103 + k)
    villa(pen, 1330, 716, 92); hedge(pen, 1240, 1900, 740, 34, seed=1120); _work(pen, 1121, (150, 154, 96), True); return pen.result()


def cerinola_plate():
    pen = _section(1141, True); r = _r(1142)
    pen.poly([(900, 720), (1300, 560), (1700, 520), (W + 50, 500), (W + 50, 760), (900, 760)], fill=(168, 152, 96), outline=OUT, w=3)
    for row in range(6):      # vineyards on the slope
        for k in range(13): x = 1010 + k * 74 + row * 12; y = 726 - row * 30 - k * 7; pen.line([(x, y), (x, y - 24)], (100, 72, 48), 3); pen.ellipse(x, y - 24, 15, 10, fill=(104, 124, 62), outline=OUT, w=1.5)
    for k in range(4): pen.poly([(1640 + k * 50, 520), (1690 + k * 50, 520), (1690 + k * 50, 478 - k % 2 * 14), (1640 + k * 50, 478 - k % 2 * 14)], fill=(220, 204, 170), outline=OUT, w=2)
    tower(pen, 1740, 520, 34, 100, col=(206, 186, 150), seed=3, lw=2); _work(pen, 1150, (176, 158, 98), False); return pen.result()


def patio_plate():
    pen = Pen(); pen.poly([(-50, 250), (W + 50, 250), (W + 50, 800), (-50, 800)], fill=(206, 182, 144), outline=OUT, w=4); bricks(pen, 0, 250, W, 330, (190, 150, 116), seed=3, lw=2)
    pen.poly([(-50, 200), (W + 50, 200), (W + 50, 254), (-50, 254)], fill=(170, 92, 64), outline=OUT, w=4)
    for k in range(40): pen.line([(k * 50, 204), (k * 50, 250)], (140, 74, 52), 3)
    for k in range(6):
        x = 160 + k * 320; pen.poly([(x - 100, 800), (x - 100, 520)] + [(x - 100 * math.cos(math.pi * a / 10), 520 - 110 * math.sin(math.pi * a / 10)) for a in range(11)] + [(x + 100, 520), (x + 100, 800)], fill=(96, 76, 60), outline=OUT, w=4)
        pen.poly([(x + 130, 800), (x + 190, 800), (x + 190, 430), (x + 130, 430)], fill=(220, 200, 164), outline=OUT, w=3)
    for k in range(12): pen.line([(430 + k * 15, 800), (440 + k * 15, 300 + (k % 3) * 14)], (128, 92, 58), 5)     # pikes racked against the wall
    pen.poly([(-50, 800), (W + 50, 800), (W + 50, H + 50), (-50, H + 50)], fill=(186, 162, 122), outline=OUT, w=3); DT.ground(pen, 806, (186, 162, 122), seed=5, kind="dirt", density=0.5); return pen.result()


def _shelf(pen, x, y, w, n, seed, spines):
    r = _r(seed); pen.poly([(x, y), (x + w, y), (x + w, y + 16), (x, y + 16)], fill=(104, 72, 46), outline=OUT, w=3); cx = x + 8
    for _ in range(n):
        bw, bh = r.uniform(18, 34), r.uniform(70, 108)
        if cx + bw > x + w - 6: break
        pen.poly([(cx, y), (cx + bw, y), (cx + bw, y - bh), (cx, y - bh)], fill=r.choice(spines), outline=OUT, w=2); pen.line([(cx + 4, y - bh * 0.75), (cx + bw - 4, y - bh * 0.75)], (226, 196, 120), 2); cx += bw + 1


def gabinete_plate():
    pen = Pen(); img = vgrad(W, H, (150, 116, 84), (176, 140, 104), 1.0); pen.poly([(0, 800), (W, 800), (W, H), (0, H)], fill=(112, 80, 54), outline=OUT, w=3)
    for k in range(12): pen.line([(k * 180, 800), (k * 180 - 110, H)], (90, 64, 44), 3)
    pen.poly([(180, 240), (470, 240), (470, 600), (180, 600)], fill=(206, 222, 220), outline=OUT, w=8)
    for k in range(1, 4): pen.line([(180 + k * 72, 240), (180 + k * 72, 600)], (84, 62, 44), 5)
    for k in range(1, 5): pen.line([(180, 240 + k * 72), (470, 240 + k * 72)], (84, 62, 44), 5)
    for j in range(3): _shelf(pen, 1340, 320 + j * 140, 470, 22, 30 + j, [(110, 50, 40), (90, 74, 50), (60, 70, 60), (140, 110, 70)])
    pen.line([(1270, 800), (1210, -20)], OUT, 12); pen.line([(1270, 800), (1210, -20)], (136, 98, 60), 7)            # his pike, too long for the room
    pen.poly([(620, 846), (1180, 846), (1180, 876), (620, 876)], fill=(112, 70, 44), outline=OUT, w=4)
    for lx in (650, 1150): pen.line([(lx, 876), (lx, 1010)], (96, 62, 40), 14)
    pen.poly([(820, 846), (960, 840), (966, 826), (826, 832)], fill=(240, 230, 206), outline=OUT, w=2); pen.poly([(1060, 846), (1092, 846), (1088, 816), (1064, 816)], fill=(60, 50, 46), outline=OUT, w=2); pen.poly([(1124, 846), (1138, 846), (1138, 780), (1124, 780)], fill=(236, 224, 196), outline=OUT, w=2); pen.ellipse(1131, 768, 8, 14, fill=(255, 206, 110), outline=None, w=0)
    return texture(comp(img, pen), seed=4, s=0.03)


def estudio_plate():
    pen = Pen(); img = vgrad(W, H, (196, 178, 150), (214, 198, 170), 1.0); pen.poly([(0, 820), (W, 820), (W, H), (0, H)], fill=(140, 106, 76), outline=OUT, w=3)
    for j in range(4): _shelf(pen, 80, 250 + j * 150, 460, 24, 50 + j, [(150, 60, 46), (60, 90, 110), (206, 180, 130), (80, 100, 76), (40, 40, 48)]); _shelf(pen, 1390, 250 + j * 150, 450, 24, 70 + j, [(176, 110, 50), (50, 70, 100), (220, 210, 190), (110, 50, 60)])
    pen.poly([(630, 190), (1300, 190), (1300, 570), (630, 570)], fill=(236, 226, 200), outline=(96, 68, 46), w=12)      # framed map of Europe
    pen.line([(560, 660), (1370, 640)], OUT, 12); pen.line([(560, 660), (1370, 640)], (136, 98, 60), 7); pen.poly([(1370, 630), (1370, 650), (1420, 638)], fill=(180, 184, 190), outline=OUT, w=2)
    im = texture(comp(img, pen), seed=6, s=0.02); im.paste(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps", "europa43.png")).convert("RGB").resize((640, 360), Image.LANCZOS), (645, 200)); return im


def museo_cuadro_plate():
    """museum wall; the canvas (430,130)-(1490,740) is painted live by the shot"""
    pen = Pen(); img = vgrad(W, H, (120, 60, 56), (142, 76, 68), 1.0); pen.poly([(0, 850), (W, 850), (W, H), (0, H)], fill=(150, 112, 76), outline=OUT, w=3); pen.poly([(0, 826), (W, 826), (W, 852), (0, 852)], fill=(226, 214, 190), outline=OUT, w=3)
    pen.poly([(396, 96), (1524, 96), (1524, 774), (396, 774)], fill=(196, 150, 70), outline=OUT, w=6); pen.poly([(424, 124), (1496, 124), (1496, 746), (424, 746)], fill=(226, 206, 160), outline=OUT, w=4); return texture(comp(img, pen), seed=8, s=0.02)


def register(BG, plate, over_sky):
    BG["bicoca"] = over_sky("day", "bicoca_A", bicoca_plate); BG["cerinola"] = over_sky("day", "cerinola_A", cerinola_plate); BG["patio"] = over_sky("day", "patio_A", patio_plate)
    for n, f in (("gabinete", gabinete_plate), ("estudio", estudio_plate), ("museo_cuadro", museo_cuadro_plate)): BG[n] = (lambda n, f: (lambda t: plate(n, f)))(n, f)
