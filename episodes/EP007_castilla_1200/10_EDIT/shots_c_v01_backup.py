# -*- coding: utf-8 -*-
"""EP007 shots, part C — script lines 95 (A mediodía) … 159 (Nos vemos allí)."""
import math, random
from stage import *
from b01 import wt, L0
from shots_a import S, charter
from shots_b import per_for, loom
import b01 as B1

SITP = lambda hip=0.78: dict(hip=(0, hip), legs=((0.34, 0), (0.30, 0)))

# ---------------------------------------------------------------- 95–103 meals & bread
def noon_field(t, D):   # "A mediodía, el campesino come donde esté:"
    acts = [Hum("pedro", 700, 980, 360, 1, "idle", pose=dict(armN=(150, 30)), mouth="smile",
                post=lambda pen, o, t: pen.line([o["handN"], (o["handN"][0] - 20, o["handN"][1] + 40)], (200, 160, 110), 5)),
            Hum("aldeano1", 1100, 990, 350, -1, "idle")]
    def over(pen, t, D): sun(pen, 960, 120, 70, col=(255, 244, 200))
    def under(pen, t, D): wheat_row(pen, -40, W + 40, 900, 140, t, seed=91, cut_to=1300)
    return SCN("fields_summer", acts, under=under, over=over, img_fx=lambda img, t, D: heat(img, t, 0.1), cam_=(1.1, 1.15, 0.5, 0.62))(t, D)

def tree_lunch(t, D):   # "a la sombra de un árbol, en el borde del campo."
    acts = [Hum("pedro", 820, 1000, 380, 1, "eat", item="onion"), Hum("aldeano1", 1180, 1010, 360, -1, "eat", item="bread", seed=1)]
    def under(pen, t, D):
        tree(pen, 1000, 1000, 3.0, col=(96, 116, 70), seed=11)
        pen.ellipse(1000, 1010, 420, 50, fill=(40, 50, 30, 90), outline=None, w=0)
        pen.poly([(900, 1010), (1100, 1010), (1110, 1030), (890, 1030)], fill=(230, 220, 196), outline=OUT, w=2)
    return SCN("fields_summer", acts, under=under, cam_=(1.3, 1.35, 0.52, 0.74))(t, D)

def lunch_items(t, D):   # "Pan, un trozo de queso, una cebolla, quizá unas nueces o unos higos secos."
    img = BG["parch"](t); pen = Pen()
    pen.poly([(240, 900), (1680, 900), (1560, 600), (360, 600)], fill=(232, 222, 198), outline=OUT, w=4)
    base = S(96)
    for i, (w_, x) in enumerate((("Pan", 460), ("queso", 740), ("cebolla", 1000), ("nueces", 1240), ("higos", 1480))):
        u = pop(t, wt(96, w_) - base - 0.15)
        if u <= 0: continue
        y = 740
        if i == 0: bread(pen, x, y, 2.6 * u, col=(120, 80, 50))
        if i == 1: pen.poly([(x - 90 * u, y + 30), (x + 90 * u, y + 30), (x + 60 * u, y - 50 * u), (x - 70 * u, y - 40 * u)], fill=(236, 214, 150), outline=OUT, w=3)
        if i == 2: onion(pen, x, y + 20, 2.8 * u)
        if i == 3:
            for k in range(5): pen.ellipse(x + (k - 2) * 34 * u, y + (k % 2) * 20, 22 * u, 18 * u, fill=(170, 130, 80), outline=OUT, w=2)
        if i == 4:
            for k in range(4): pen.poly([(x + (k - 1.5) * 44 * u, y - 30 * u), (x + (k - 1.5) * 44 * u + 22 * u, y + 20 * u), (x + (k - 1.5) * 44 * u - 22 * u, y + 20 * u)], fill=(120, 80, 90), outline=OUT, w=2)
        label(pen, (x, 480), w_.lower(), 50, u)
    return comp(img, pen)

def hearth_dinner(t, D):   # "La comida principal llega al final del día, alrededor del fuego."
    acts = [Hum("pedro", 560, 1010, 390, 1, "idle", pose=SITP()), Hum("mingo", 760, 1020, 270, 1, "idle", pose=SITP(), mouth="smile"),
            Hum("urraca", 1450, 1010, 330, -1, "idle", pose=SITP()), Hum("elvira", 1240, 1000, 380, -1, "stir", pot=(1000, 1000)), Hum("sancha", 1640, 1020, 220, -1, "idle", pose=SITP())]
    def under(pen, t, D):
        embers(pen, 1000, 1010, 120, t, heat=0.9); flame(pen, 1000, 1004, 110, t, 1.0)
        olla(pen, 1000, 990, 1.0, steam=1.0, t=t)
    return SCN("interior", acts, under=under, dark=0.45, img_fx=glow_fx(1000, 900, 900, a=0.5), cam_=(1.15, 1.2, 0.5, 0.72), key="ember")(t, D)

def olla_close(t, D):   # "En el centro, la olla."
    img = darken(cam(BG["interior"](t), 2.6, 0.5, 0.9), 0.5); pen = Pen()
    embers(pen, 960, 1040, 300, t, heat=1.0); flame(pen, 960, 1030, 260, t, 1.0)
    olla(pen, 960, 980, 3.6, steam=1.0, t=t)
    return glow(comp(img, pen), 960, 900, 900, col=(255, 150, 70), a=0.45)

def into_olla(t, D, words=("habas", "lentejas", "garbanzos"), line=99, start=None):
    img = darken(cam(BG["interior"](t), 2.6, 0.5, 0.9), 0.45); pen = Pen()
    embers(pen, 960, 1040, 300, t, heat=1.0)
    olla(pen, 960, 980, 3.6, steam=1.0, t=t)
    base = start if start is not None else S(line)
    cols = {"habas": (130, 160, 90), "lentejas": (170, 110, 70), "garbanzos": (220, 190, 120), "verduras": (110, 150, 80), "ajos": (240, 236, 220),
            "hierbas": (90, 130, 70), "tocino": (236, 200, 190)}
    for i, w_ in enumerate(words):
        at = wt(line, w_) - base - 0.2
        u = prog(t, at, at + 0.7)
        if 0 < u < 1:
            for k in range(10):
                r = random.Random(k + i * 10)
                x = 960 + r.uniform(-160, 160); y = lerp(150, 760, u) + r.uniform(-60, 60)
                if w_ == "tocino": pen.poly([(x - 80, y - 46), (x + 80, y - 46), (x + 80, y + 46), (x - 80, y + 46)], fill=cols[w_], outline=OUT, w=3) if k == 0 else None
                else: pen.ellipse(x, y, 30, 24, fill=cols[w_], outline=OUT, w=2.5)
        tag(pen, 300 + i * 400 if len(words) > 1 else 960, 140, w_, pop(t, at), size=46)
    return glow(comp(img, pen), 960, 900, 900, col=(255, 150, 70), a=0.4)

def olla_legumbres(t, D): return into_olla(t, D, ("habas", "lentejas", "garbanzos"), 99)
def olla_verduras(t, D): return into_olla(t, D, ("verduras", "ajos", "hierbas"), 99, start=S(99, "verduras"))
def olla_tocino(t, D): return into_olla(t, D, ("tocino",), 99, start=S(99, "y, cuando"))

def special_days(t, D):   # "La carne fresca queda para los días especiales."
    acts = [Hum("pedro", 600, 1010, 390, 1, "laugh", pose=SITP()), Hum("vecino3", 820, 1020, 370, 1, "eat", item="bread", hip=0.78),
            Hum("elvira", 1360, 1010, 380, -1, "talk", pose=SITP()), Hum("vecina3", 1560, 1020, 370, -1, "laugh", pose=SITP())]
    def under(pen, t, D):
        pen.poly([(900, 960), (1300, 960), (1300, 984), (900, 984)], fill=(120, 86, 58), outline=OUT, w=2)
        pen.ellipse(1100, 940, 110, 34, fill=(176, 110, 70), outline=OUT, w=3)
        pen.ellipse(1100, 920, 80, 30, fill=(160, 90, 60), outline=OUT, w=2)    # roast lamb
        for k in range(3): smoke(pen, 1060 + k * 40, 900, t + k, seed=k, col=(240, 236, 230), alpha=60, n=4, spread=10, size=10)
    def over(pen, t, D):
        for k in range(14):
            r = random.Random(k); x = 100 + k * 130; pen.poly([(x, 140), (x + 60, 140), (x + 30, 190)], fill=[(200, 60, 50), (230, 190, 80), (90, 120, 160)][k % 3], outline=OUT, w=2)
        pen.line([(0, 140), (W, 140)], OUT, 3)
    return SCN("street_dusk", acts, under=under, over=over, cam_=(1.1, 1.15, 0.5, 0.7), key="dusk")(t, D)

def bread_compare(t, D):   # "El pan de cada día no es el pan blanco que imaginamos."
    img = BG["parch"](t); pen = Pen()
    u = pop(t, 0.1); bread(pen, 600, 520, 4.0 * u, col=(236, 214, 170)); label(pen, (600, 760), "pan blanco", 52, u)
    v = pop(t, 0.9); bread(pen, 1320, 520, 4.0 * v, col=(110, 76, 50)); label(pen, (1320, 760), "pan de cada día", 52, v)
    cross_out(pen, 600, 520, 200, prog(t, 1.6, 2.1))
    return comp(img, pen)

def wheat_sold(t, D):   # "El mejor trigo se vende o se entrega como pago."
    acts = [Hum("pedro", 700, 1000, 380, 1, "carry", item="sack", per=1.2, stop=880, brow="sad"), Hum("mayordomo", 1400, 1000, 380, -1, "idle", pose=dict(armN=(60, 40)))]
    def under(pen, t, D):
        pen.poly([(1000, 990), (1300, 990), (1320, 920), (980, 920)], fill=(130, 96, 60), outline=OUT, w=3)
        for x in (1040, 1260): pen.ellipse(x, 1000, 40, 40, fill=(110, 80, 54), outline=OUT, w=3)
        for k in range(4): sack(pen, 1040 + k * 70, 920, 1.0)
    return SCN("street_day", acts, under=under, cam_=(1.2, 1.25, 0.55, 0.72))(t, D)

def rye_bread(t, D):   # "En casa se come muchas veces pan de centeno o de mezcla, más oscuro y más denso."
    acts = [Hum("elvira", 820, 1010, 400, 1, "idle", pose=dict(handN=(980, 900 + 20 * abs(math.sin(t * 3))), handF=(960, 920)), brow="focused"),
            Hum("mingo", 1250, 1020, 270, -1, "eat", item="bread", hip=0.78)]
    def under(pen, t, D):
        pen.poly([(900, 940), (1120, 940), (1120, 960), (900, 960)], fill=(120, 86, 58), outline=OUT, w=2)
        bread(pen, 1000, 930, 1.6, col=(96, 66, 44))
    def top(pen, t, D):
        tag(pen, 960, 160, "pan de centeno", pop(t, wt(103, "centeno") - S(103) - 0.2), size=50)
    return SCN("interior", acts, under=under, top=top, cam_=(1.45, 1.5, 0.52, 0.76), img_fx=glow_fx(900, 600, 800, col=(255, 230, 180), a=0.2, flicker=False))(t, D)

# ---------------------------------------------------------------- 104–110 matanza & table
def matanza(t, D):   # "Y en noviembre, alrededor de San Martín, llega la matanza del cerdo."
    acts = [Ani("cerdo", 960, 1000, 2.0, 1, head_down=0.3), Hum("pedro", 640, 1000, 380, 1, "idle"), Hum("vecino3", 1360, 1000, 370, -1, "talk"),
            Hum("vecina3", 1560, 1010, 360, -1, "carry_still", item="pot")]
    def over(pen, t, D):
        for k in range(10):
            u = ((t * 0.3 + k / 10) % 1); pen.ellipse(200 + k * 170 + math.sin(t + k) * 30, 100 + u * 700, 10, 6, fill=(200, 110, 60, 220), outline=OUT, w=1.5)
    def top(pen, t, D): tag(pen, 960, 150, "San Martín · noviembre", pop(t, 0.6), size=46)
    return SCN("street_dusk", acts, over=over, top=top, cam_=(1.15, 1.2, 0.5, 0.7), key="dusk")(t, D)

def matanza_help(t, D):   # "Es casi una fiesta: los vecinos se ayudan,"
    acts = [Hum("vecina3", 500, 1000, 370, 1, "knead"), Hum("elvira", 820, 1000, 370, 1, "stir", pot=(1000, 1000)), Hum("pedro", 1300, 1000, 380, -1, "laugh"),
            Hum("vecino3", 1520, 1000, 370, -1, "talk"), Hum("mingo", 1150, 1010, 260, -1, "laugh")]
    def under(pen, t, D):
        olla(pen, 1000, 1000, 1.4, steam=1.0, t=t); flame(pen, 1000, 1004, 70, t, 0.9)
    return SCN("street_dusk", acts, under=under, cam_=(1.15, 1.2, 0.5, 0.72), key="dusk")(t, D)

def sausages(t, D):   # "se preparan morcillas y embutidos, y el tocino se guarda en sal."
    img = darken(BG["interior"](t), 0.2); img = cam(img, 1.8, 0.5, 0.25); pen = Pen()
    pen.line([(200, 220), (1720, 220)], (110, 80, 54), 14)
    base = S(105, "se preparan")
    for k in range(12):
        u = pop(t, 0.1 + k * 0.08)
        if u <= 0: continue
        x = 260 + k * 120; sw = math.sin(t * 2 + k) * 4
        c = (90, 40, 40) if k % 2 else (170, 90, 70)
        pen.line([(x, 220), (x + sw, 260)], (200, 190, 170), 3)
        pen.poly([(x - 22 + sw, 260), (x + 22 + sw, 260), (x + 26 + sw, 260 + 220 * u), (x + sw, 290 + 220 * u), (x - 26 + sw, 260 + 220 * u)], fill=c, outline=OUT, w=3)
    u = pop(t, wt(105, "sal") - base - 0.3)
    if u > 0:
        pen.poly([(1300, 1000), (1700, 1000), (1700, 800), (1300, 800)], fill=(150, 110, 70), outline=OUT, w=3)
        pen.ellipse(1500, 800, 200, 40, fill=(250, 250, 248), outline=OUT, w=3)
        pen.poly([(1420, 820), (1580, 820), (1580, 760), (1420, 760)], fill=(236, 200, 190), outline=OUT, w=3)
    img = comp(img, pen); pen = Pen()
    tag(pen, 400, 900, "morcillas", pop(t, wt(105, "morcillas") - base - 0.2), size=44)
    tag(pen, 800, 900, "embutidos", pop(t, wt(105, "embutidos") - base - 0.2), size=44)
    tag(pen, 1500, 640, "tocino en sal", u, size=44)
    return comp(img, pen)

def winter_pantry(t, D):   # "Esa carne tiene que durar todo el invierno. ¿Te suena?"
    acts = [Hum("elvira", 960, 1000, 400, 1, "idle", mouth="smile")]
    def under(pen, t, D):
        pen.line([(600, 300), (1400, 300)], (110, 80, 54), 12)
        for k in range(7):
            x = 660 + k * 110; pen.poly([(x - 18, 300), (x + 18, 300), (x + 20, 470), (x, 490), (x - 20, 470)], fill=(110, 50, 44) if k % 2 else (160, 90, 70), outline=OUT, w=2)
    def over(pen, t, D):
        snow(pen, t, 60, seed=9)
        if t > D - 1.3:
            u = pop(t, D - 1.3)
            pen.text((1250, 420), "?", F("BOOKOSB.TTF", 140 * u), fill=(110, 70, 50))
    return SCN("interior", acts, under=under, over=over, cam_=(1.3, 1.35, 0.5, 0.6), img_fx=lambda img, t, D: Image.blend(img, Image.new("RGB", img.size, (190, 200, 230)), 0.12))(t, D)

def matanza_today(t, D):   # "Es una costumbre que en muchos pueblos de España ha llegado casi intacta hasta nuestros días."
    acts = [Hum("moderno", 1000, 888, 300, 1, "talk"), Hum("moderna", 1260, 888, 290, -1, "laugh"),
            Hum("nieto_hoy", 1420, 890, 200, -1, "idle", mouth="smile")]
    def under(pen, t, D):
        pen.line([(1560, 700), (1860, 700)], (110, 80, 54), 10)
        for k in range(4):
            x = 1600 + k * 80; pen.poly([(x - 16, 700), (x + 16, 700), (x + 18, 820), (x, 836), (x - 18, 820)], fill=(110, 50, 44), outline=OUT, w=2)
    def top(pen, t, D): tag(pen, 1560, 120, "Hoy", pop(t, 0.2), size=46)
    return SCN("church_today", acts, under=under, top=top, cam_=(1.2, 1.25, 0.55, 0.74))(t, D)

def utensils(t, D):   # "Se come con cuchara de madera, con cuchillo y con las manos;"
    img = BG["parch"](t); pen = Pen(); base = S(109)
    for i, (w_, x) in enumerate((("cuchara", 480), ("cuchillo", 960), ("manos", 1440))):
        u = pop(t, wt(109, w_) - base - 0.2)
        if u <= 0: continue
        if i == 0:
            pen.line([(x - 140 * u, 640), (x + 60 * u, 460)], (160, 116, 70), 18); pen.ellipse(x + 90 * u, 430, 50 * u, 34 * u, fill=(170, 124, 76), outline=OUT, w=3)
        if i == 1:
            pen.line([(x - 180, 640), (x - 50, 540)], (110, 80, 54), 26)
            pen.poly([(x - 50, 520), (x + 190 * u, 380), (x + 150 * u, 450), (x - 36, 566)], fill=(196, 196, 204), outline=OUT, w=3)
        if i == 2:
            civ(pen, "pedro", pose(handN=(x - 20, 520), eyes=blink(t)), x - 120, 1400, 1100, 1, key="paper")
            bread(pen, x + 10, 520, 1.2, col=(110, 76, 50))
        label(pen, (x, 800), w_, 56, u)
    return comp(img, pen)

def no_fork(t, D):   # "el tenedor todavía no forma parte de la mesa."
    img = BG["parch"](t); pen = Pen()
    u = pop(t, 0.1); x, y = 960, 520
    pen.line([(x, y + 260 * u), (x, y - 40 * u)], (170, 170, 178), 22)
    for k in (-1, 0, 1): pen.line([(x + k * 34 * u, y - 40 * u), (x + k * 34 * u, y - 220 * u)], (170, 170, 178), 14)
    pen.line([(x - 40 * u, y - 40 * u), (x + 40 * u, y - 40 * u)], (170, 170, 178), 18)
    cross_out(pen, x, y, 270, prog(t, 0.6, 1.1))
    label(pen, (x, 880), "tenedor", 60, u)
    return comp(img, pen)

def shared_bowl(t, D):   # "Y a menudo toda la familia comparte el mismo cuenco."
    acts = [Hum("pedro", 640, 1010, 390, 1, "eat", item="spoon", hip=0.78), Hum("mingo", 820, 1020, 270, 1, "eat", item="spoon", hip=0.78, seed=1),
            Hum("elvira", 1300, 1010, 380, -1, "eat", item="spoon", hip=0.78, seed=2), Hum("sancha", 1120, 1020, 220, -1, "eat", item="spoon", hip=0.78, seed=0.5)]
    def under(pen, t, D):
        pen.ellipse(965, 975, 110, 30, fill=(150, 110, 70), outline=OUT, w=3); pen.ellipse(965, 968, 90, 18, fill=(150, 110, 60), outline=OUT, w=2)
        smoke(pen, 965, 940, t, seed=4, col=(240, 236, 230), alpha=60, n=4, spread=10, size=10)
    return SCN("interior", acts, under=under, dark=0.3, img_fx=glow_fx(980, 880, 800, a=0.35), cam_=(1.4, 1.45, 0.5, 0.78), key="ember")(t, D)

# ---------------------------------------------------------------- 111–123 lords, taxes, concejo
def not_his_land(t, D):   # "El campesino trabaja la tierra, pero casi nunca es del todo suya."
    acts = [Hum("pedro", 760, 980, 360, 1, "hoe", per=1.3)]
    def under(pen, t, D):
        st = (170, 150, 120)
        pen.poly([(1300, 640), (1500, 640), (1500, 470), (1300, 470)], fill=st, outline=OUT, w=3)
        for k in range(4): pen.poly([(1300 + k * 56, 470), (1330 + k * 56, 470), (1330 + k * 56, 440), (1300 + k * 56, 440)], fill=st, outline=OUT, w=2)
        pen.line([(1400, 440), (1400, 340)], OUT, 4); pen.poly([(1400, 340), (1480, 356 + math.sin(t * 3) * 6), (1400, 380)], fill=(150, 40, 40), outline=OUT, w=2)
    return SCN("fields_spring", acts, under=under, cam_=(1.15, 1.2, 0.55, 0.62))(t, D)

def lords_cards(t, D):   # "Según el lugar, el señor puede ser el rey, un noble, un monasterio o un obispo."
    img = BG["parch"](t); pen = Pen(); base = S(112)
    for i, (w_, lab) in enumerate((("rey", "el rey"), ("noble", "un noble"), ("monasterio", "un monasterio"), ("obispo", "un obispo"))):
        u = pop(t, wt(112, w_) - base - 0.2); x = 300 + i * 440
        card(pen, x, 500, 360, 460, u)
        if u > 0.5:
            if i == 0: miniature(pen, "corona", x - 120, 330, 240, 300, 1.0)
            if i == 1:   # castle with banner
                pen.poly([(x - 100, 640), (x + 100, 640), (x + 100, 440), (x - 100, 440)], fill=(190, 170, 130), outline=OUT, w=3)
                for k in range(4): pen.poly([(x - 100 + k * 56, 440), (x - 72 + k * 56, 440), (x - 72 + k * 56, 410), (x - 100 + k * 56, 410)], fill=(190, 170, 130), outline=OUT, w=2)
                pen.poly([(x, 410), (x + 70, 380), (x, 350)], fill=(150, 40, 40), outline=OUT, w=2); pen.line([(x, 410), (x, 340)], OUT, 4)
            if i == 2: church(pen, x - 110, 640, 0.32, PAL["day"], lw=2)
            if i == 3:   # mitre + crosier
                pen.poly([(x - 60, 620), (x + 60, 620), (x + 50, 460), (x, 380), (x - 50, 460)], fill=(236, 230, 214), outline=OUT, w=3)
                pen.line([(x, 380), (x, 620)], (200, 160, 70), 6)
                pen.line([(x + 110, 640), (x + 110, 400)], (200, 160, 70), 8); pen.ellipse(x + 90, 390, 26, 26, fill=None, outline=(200, 160, 70), w=8)
        label(pen, (x, 800), lab, 48, u)
    return comp(img, pen)

def must_pay(t, D):   # "Y a ese señor hay que pagarle."
    acts = [Hum("pedro", 760, 1000, 390, 1, "give", item="bread", at=0.4, brow="sad"), Hum("mayordomo", 1200, 1000, 400, -1, "idle", pose=dict(armN=(70, 30)))]
    def under(pen, t, D): sack(pen, 960, 1000, 1.8)
    return SCN("portico", acts, under=under, cam_=(1.4, 1.45, 0.5, 0.78))(t, D)

def strange_names(t, D):   # "Los pagos tienen nombres que hoy suenan extraños."
    img = BG["parch"](t); pen = Pen()
    charter(pen, t, 1.0, x=960, y=540, w=1000, h=760, rows=12, seal=False)
    for i, (w_, x, y, a) in enumerate((("martiniega", 700, 380, 0.3), ("diezmo", 1220, 520, 0.8), ("pecho", 760, 700, 1.3), ("infurción", 1180, 820, 1.8))):
        stamp(pen, x, y, [w_], prog(t, a, a + 0.5), size=48)
    return comp(img, pen)

def rents_line(t, D):   # "Al señor se le pagan rentas por la tierra, muchas veces en especie:"
    v = 95
    acts = [Hum("aldeano1", 300, 990, 350, 1, "carry", item="sack", per=per_for(350, v), stop=1000), Hum("aldeana2", 0, 1000, 340, 1, "carry", item="hen", per=per_for(340, v), stop=720),
            Hum("viejo", -300, 1010, 320, 1, "carry", item="jar", per=per_for(320, v, 0.22), stride=0.22, stop=440), Hum("mayordomo", 1400, 990, 380, -1, "idle", pose=dict(armN=(60, 40)))]
    def under(pen, t, D):
        for k in range(5): sack(pen, 1560 + (k % 3) * 80, 990 - (k // 3) * 60, 1.2)
    return SCN("street_day", acts, under=under, cam_=(1.1, 1.15, 0.5, 0.7))(t, D)

def kind_items(t, D):   # "trigo, cebada, gallinas o vino."
    img = BG["parch"](t); pen = Pen(); base = S(115, "trigo")
    for i, w_ in enumerate(("trigo", "cebada", "gallinas", "vino")):
        u = pop(t, wt(115, w_) - base - 0.2); x = 330 + i * 420
        if u <= 0: continue
        if i == 0: sack(pen, x, 640, 2.6 * u)
        if i == 1: sack(pen, x, 640, 2.4 * u); pen.ellipse(x, 470, 40 * u, 12 * u, fill=(210, 190, 120), outline=OUT, w=2)
        if i == 2: hen(pen, x, 640, 4.0 * u, t, 1)
        if i == 3: jar(pen, x, 640, 4.4 * u, col=(130, 60, 70))
        label(pen, (x, 800), w_, 58, u)
    return comp(img, pen)

def martiniega(t, D):   # "Uno de los tributos se paga por San Martín, en noviembre, y por eso se llama «martiniega»."
    acts = [Hum("pedro", 700, 1000, 390, 1, "give", item="bread", at=0.6), Hum("mayordomo", 1150, 1000, 400, -1, "idle", pose=dict(armN=(70, 30)))]
    def over(pen, t, D):
        for k in range(10):
            u = ((t * 0.3 + k / 10) % 1); pen.ellipse(200 + k * 170, 100 + u * 800, 10, 6, fill=(200, 110, 60, 220), outline=OUT, w=1.5)
    def top(pen, t, D):
        stamp(pen, 960, 150, ["«martiniega»"], prog(t, wt(116, "martiniega") - S(116) - 0.4, wt(116, "martiniega") - S(116)), size=64)
        tag(pen, 1580, 300, "11 de noviembre", pop(t, wt(116, "noviembre") - S(116) - 0.2), size=38)
    return SCN("street_dusk", acts, over=over, top=top, cam_=(1.3, 1.35, 0.5, 0.76), key="dusk")(t, D)

def diezmo(t, D):   # "Y a la Iglesia se le entrega el diezmo:"
    acts = [Hum("pedro", 1300, 990, 380, -1, "carry", item="sack", per=1.2, stop=1100), Hum("clerigo", 720, 990, 380, 1, "idle", pose=dict(armN=(60, 40)))]
    def top(pen, t, D): stamp(pen, 960, 150, ["diezmo"], prog(t, wt(117, "diezmo") - S(117) - 0.4, wt(117, "diezmo") - S(117)), size=64)
    return SCN("church_1200", acts, top=top, cam_=(1.3, 1.35, 0.42, 0.76))(t, D)

def one_tenth(t, D):   # "en teoría, la décima parte de la cosecha y de las crías del ganado."
    img = BG["parch"](t); pen = Pen()
    k = ease_io(prog(t, 0.8, 2.0))
    for i in range(10):
        x = 300 + i * 140
        if i == 9: sack(pen, lerp(x, 1600, k), lerp(520, 300, k), 1.4)
        else: sack(pen, x, 520, 1.4)
    for i in range(10):
        x = 300 + i * 140
        if i == 9: quad(pen, "oveja", lerp(x, 1600, k * prog(t, 2.2, 3.2) / max(k, 1e-3) if k > 0 else 0) if False else lerp(x, 1600, ease_io(prog(t, 2.2, 3.4))), lerp(820, 640, ease_io(prog(t, 2.2, 3.4))), 0.8, t, 1, walking=False)
        else: quad(pen, "oveja", x, 820, 0.8, t, 1, walking=False, phase=i)
    label(pen, (1600, 200), "1 de cada 10", 54, prog(t, 1.0, 1.5), col=(150, 40, 34))
    church(pen, 1520, 440, 0.18, PAL["day"], lw=1.6)
    return comp(img, pen)

def pechero(t, D):   # "Quien paga estos tributos es un pechero."
    acts = [Hum("pedro", 900, 1060, 760, 1, "idle", brow="sad")]
    def top(pen, t, D): stamp(pen, 1400, 400, ["pechero"], prog(t, wt(118, "pechero") - S(118) - 0.4, wt(118, "pechero") - S(118)), size=72)
    return SCN("parch", acts, top=top, cam_=(1.0, 1.04, 0.5, 0.5))(t, D)

def exempt(t, D):   # "Los nobles y el clero, en cambio, están libres de muchos de ellos."
    acts = [Hum("mayordomo", 600, 1000, 400, 1, "idle", mouth="smile"), Hum("clerigo", 900, 1000, 390, 1, "idle", mouth="smile"), Hum("pedro", 1400, 1000, 390, -1, "carry_still", item="sack", brow="sad")]
    def top(pen, t, D):
        check(pen, 740, 300, 80, prog(t, 1.0, 1.5)); tag(pen, 740, 180, "libres", pop(t, 1.2), size=46)
    return SCN("portico", acts, top=top, cam_=(1.1, 1.15, 0.5, 0.7))(t, D)

def not_defenseless(t, D):   # "Pero los vecinos no están del todo indefensos."
    v = 100
    acts = [Hum(w_, -100 - i * 220, 1000 + (i % 2) * 14, 350, 1, "walk", per=per_for(350, v), phase=i * 0.3, brow="focused", stop=1500 - i * 220)
            for i, w_ in enumerate(("pedro", "aldeano2", "vecina3", "aldeano1", "viejo"))]
    return SCN("street_day", acts, cam_=(1.05, 1.1, 0.5, 0.68))(t, D)

def concejo_label(t, D):   # "Muchos pueblos se organizan en concejo."
    acts = [Hum(w_, 300 + i * 300, 1000, 350, 1 if i < 3 else -1, "listen" if i % 2 else "talk") for i, w_ in enumerate(("pedro", "aldeano2", "viejo", "vecina3", "aldeano1"))]
    def top(pen, t, D): stamp(pen, 960, 150, ["concejo"], prog(t, wt(121, "concejo") - S(121) - 0.4, wt(121, "concejo") - S(121)), size=72)
    return SCN("portico", acts, top=top, cam_=(1.1, 1.15, 0.5, 0.72))(t, D)

def after_mass(t, D):   # "Los domingos, después de misa, los vecinos se reúnen, a veces bajo el pórtico de la iglesia,"
    v = 90
    acts = [Hum("viejo", 300, 1000, 330, 1, "sit"), Hum("aldeano2", 540, 1000, 360, 1, "listen")] + \
           [Hum(w_, 1900 + i * 200, 1000 + (i % 2) * 10, 350, -1, "walk", per=per_for(350, v), phase=i * 0.4, stop=1000 + i * 200) for i, w_ in enumerate(("pedro", "vecina3", "aldeano1"))]
    def under(pen, t, D): pen.poly([(180, 1000), (520, 1000), (520, 940), (180, 940)], fill=(170, 156, 130), outline=OUT, w=3)
    return SCN("portico", acts, under=under, cam_=(1.05, 1.1, 0.5, 0.7))(t, D)

def debate(t, D, words=(("pastos", "pastos"), ("monte", "monte")), start_word="para decidir"):
    acts = [Hum("pedro", 700, 1000, 380, 1, "point"), Hum("aldeano2", 1050, 1000, 370, -1, "listen"), Hum("viejo", 1250, 1000, 340, -1, "listen", mouth="frown"),
            Hum("vecina3", 1450, 1000, 360, -1, "talk", seed=1)]
    base = S(122, start_word)
    def top(pen, t, D):
        for i, (w_, lab) in enumerate(words):
            tag(pen, 600 + i * 380, 180, lab, pop(t, wt(122, w_) - base - 0.2), size=46)
    return SCN("portico", acts, top=top, cam_=(1.2, 1.25, 0.55, 0.74))(t, D)

def debate1(t, D): return debate(t, D, (("pastos", "pastos"), ("monte", "monte")), "para decidir")
def debate2(t, D): return debate(t, D, (("camino", "camino"), ("agua", "turno del agua")), "el arreglo")

def vote_fine(t, D):   # "las multas a quien deja entrar su ganado en un sembrado ajeno."
    acts = [Hum("vecino3", 960, 1000, 380, 1, "worried")] + [Hum(w_, 400 + i * 260 if i < 2 else 1250 + (i - 2) * 260, 1000, 350, 1 if i < 2 else -1, "idle",
            pose=dict(armN=(160, 10)) if t > 1.2 + i * 0.15 else None) for i, w_ in enumerate(("pedro", "aldeano2", "vecina3", "viejo"))]
    for a in acts[1:]:
        if a.kw.get("pose") is None: a.kw.pop("pose")
    def top(pen, t, D):
        u = pop(t, 0.6)
        if u > 0: coin_stack(pen, 1100, 520, 5, 1.8 * u)
    return SCN("portico", acts, top=top, cam_=(1.15, 1.2, 0.5, 0.74))(t, D)

def concejo_open(t, D):   # "Es el concejo abierto, una forma de gobierno vecinal"
    acts = [Hum(w_, 300 + i * 260, 1000, 350, 1 if i < 3 else -1, "idle", pose=dict(armN=(160, 10)) if (i % 2 == 0 and t > 0.8) else dict(armN=(8, 12)), mouth="smile")
            for i, w_ in enumerate(("pedro", "aldeano2", "viejo", "vecina3", "aldeano1", "elvira"))]
    def top(pen, t, D): stamp(pen, 960, 150, ["concejo abierto"], prog(t, 0.2, 0.7), size=64)
    return SCN("portico", acts, top=top, cam_=(1.05, 1.1, 0.5, 0.72))(t, D)

def concejo_today(t, D):   # "Es el concejo abierto, una forma de gobierno vecinal que todavía hoy existe en algunos pueblos pequeños de España."
    a = lambda t, D: concejo_label(t + 2, D)
    def b(t, D):
        acts = [Hum(w_, 360 + i * 300, 1000, 340 if w_ != "nieto_hoy" else 220, 1 if i < 2 else -1, "talk" if i % 2 else "listen")
                for i, w_ in enumerate(("moderno", "moderna", "abuela_hoy", "nieto_hoy", "moderno"))]
        f = SCN("portico", acts, top=lambda pen, t, D: tag(pen, 1600, 140, "Hoy", pop(t, 0.2), size=46), cam_=(1.1, 1.15, 0.5, 0.72))
        return f(t, D)
    return wipe(a, b, 0.4, 1.4)(t, D)

# ---------------------------------------------------------------- 124–134 Sunday, feasts, market
def sunday(t, D):   # "El domingo es diferente. No se trabaja en el campo."
    def under(pen, t, D):
        for x in (500, 900, 1300):
            hoe(pen, (x, 1000), (x + 60, 820), 1.0)
        sheaf(pen, 1600, 1000, 1.2)
    img = SCN("fields_spring", [], under=under, cam_=(1.1, 1.15, 0.5, 0.66))(t, D)
    pen = Pen(); tag(pen, 960, 150, "domingo", pop(t, 0.3), size=60)
    for k in range(3):
        u = ((t * 0.8 + k / 3) % 1)
        pen.ellipse(1520, 640, 40 + u * 300, 40 + u * 300, fill=None, outline=(255, 250, 230, int(130 * (1 - u))), w=4)
    return comp(img, pen)

def mass_latin(t, D):   # "Se va a misa, en latín,"
    acts = [Hum("clerigo", 960, 760, 240, -1, "pray", pose=dict(armN=(150, 20), armF=(150, 20), eyes="closed"), shadow=False)] + \
           [Hum(w_, 300 + i * 250, 1060, 380, 1 if i < 3 else -1, "kneel_pray") for i, w_ in enumerate(("pedro", "elvira", "mingo", "vecina3", "aldeano1", "urraca"))]
    def under(pen, t, D):
        for x in (860, 1060): candle(pen, x, 640, t, 1.2, sebo=False)
    return SCN("church_int", acts, under=under, img_fx=chain(glow_fx(860, 590, 300, a=0.35), glow_fx(1060, 590, 300, a=0.35)), cam_=(1.0, 1.05, 0.5, 0.6), key="ember")(t, D)

def latin_puzzled(t, D):   # "una lengua que casi nadie entiende pero que todos reconocen."
    acts = [Hum("mingo", 760, 1100, 520, 1, "kneel_pray", eyes="open", brow="raised"), Hum("elvira", 1200, 1100, 720, 1, "kneel_pray")]
    def top(pen, t, D):
        u = pop(t, 0.4)
        if u > 0 and t < D * 0.6: pen.text((900, 360), "?", F("BOOKOSB.TTF", 140 * u), fill=(110, 70, 50))
    return SCN("church_int", acts, top=top, cam_=(1.4, 1.45, 0.52, 0.76), dark=0.2, img_fx=glow_fx(960, 500, 700, a=0.3), key="ember")(t, D)

def church_center2(t, D):   # "La iglesia no es solo un templo: es el centro del pueblo,"
    v = 95
    acts = [Hum(w_, 760 - i * 210, 1000 + (i % 2) * 14, 350 if w_ not in ("mingo", "sancha") else 240, 1, "walk",
                per=per_for(350 if w_ not in ("mingo", "sancha") else 240, v), phase=i * 0.35, mouth="smile")
            for i, w_ in enumerate(("pedro", "elvira", "mingo", "aldeana1"))]
    return SCN("church_1200", acts, cam_=(1.05, 1.1, 0.45, 0.66))(t, D)

def life_rites(t, D):   # "el lugar donde se bautiza, se casa y se entierra a los vecinos."
    img = BG["parch"](t); pen = Pen(); base = S(127, "se bautiza")
    for i, (w_, lab) in enumerate((("bautiza", "bautizo"), ("casa", "boda"), ("entierra", "entierro"))):
        u = pop(t, wt(127, w_) - base - 0.2); x = 360 + i * 600
        card(pen, x, 470, 500, 560, u, fill=(226, 214, 186))
        if u > 0.6:
            if i == 0:
                pen.poly([(x - 80, 640), (x + 80, 640), (x + 60, 540), (x - 60, 540)], fill=(176, 160, 140), outline=OUT, w=3)   # font
                civ(pen, "clerigo", pose(armN=(80, 20)), x - 140, 700, 330, 1, key="paper", shadow=False)
                pen.ellipse(x + 10, 520, 34, 20, fill=(240, 236, 226), outline=OUT, w=2)
            if i == 1:
                civ(pen, "pedro", pose(handN=(x - 6, 560), mouth="smile"), x - 90, 700, 360, 1, key="paper", shadow=False)
                civ(pen, "elvira", pose(handN=(x + 6, 560), mouth="smile"), x + 90, 700, 340, -1, key="paper", shadow=False)
            if i == 2:
                for k in range(3): pen.line([(x - 120 + k * 120, 680), (x - 120 + k * 120, 480)], (110, 80, 54), 10); pen.line([(x - 160 + k * 120, 540), (x - 80 + k * 120, 540)], (110, 80, 54), 10)
        label(pen, (x, 820), lab, 52, u)
    return comp(img, pen)

def cemetery(t, D):   # "El cementerio está justo al lado, junto a sus muros."
    def under(pen, t, D):
        for k in range(7):
            x = 1150 + k * 110; y = 960 + (k % 2) * 30
            pen.line([(x, y), (x, y - 90)], (130, 120, 110), 12); pen.line([(x - 30, y - 60), (x + 30, y - 60)], (130, 120, 110), 12)
            pen.ellipse(x, y + 4, 40, 10, fill=(150, 130, 100), outline=None, w=0)
    return SCN("church_1200", [Hum("urraca", 900, 1000, 330, 1, "pray")], under=under, cam_=(1.2, 1.25, 0.6, 0.68),
               img_fx=lambda img, t, D: Image.blend(img, Image.new("RGB", img.size, (170, 170, 190)), 0.12))(t, D)

def feast_wheel(t, D, words=(("Navidad", "Navidad"), ("Cuaresma", "Cuaresma"), ("Pascua", "Pascua"), ("San Juan", "San Juan"), ("patrón", "santo patrón"))):
    img = BG["parch"](t); pen = Pen(); cx, cy, r = 960, 560, 330
    pen.ellipse(cx, cy, r, r, fill=(236, 224, 196), outline=OUT, w=6)
    for k in range(12):
        a = k * math.pi / 6 - math.pi / 2
        pen.line([(cx + math.cos(a) * 80, cy + math.sin(a) * 80), (cx + math.cos(a) * r, cy + math.sin(a) * r)], (170, 140, 100), 3)
    base = S(129)
    pos = {"Navidad": -1.5, "Cuaresma": 0.3, "Pascua": 0.9, "San Juan": 3.4, "patrón": 5.0}
    for w_, lab in words:
        u = pop(t, wt(129, w_) - base - 0.2)
        a = pos[w_] * math.pi / 6 - math.pi / 2
        x, y = cx + math.cos(a) * (r + 100), cy + math.sin(a) * (r + 60)
        tag(pen, x, y, lab, u, size=40)
        if u > 0: pen.ellipse(cx + math.cos(a) * r * 0.8, cy + math.sin(a) * r * 0.8, 20 * u, 20 * u, fill=(176, 50, 40), outline=OUT, w=2)
    hand = (t / D) * 2 * math.pi - math.pi / 2
    pen.line([(cx, cy), (cx + math.cos(hand) * r * 0.85, cy + math.sin(hand) * r * 0.85)], OUT, 8)
    pen.text((cx, cy), "año", F("BOOKOSBI.TTF", 40), fill=OUT)
    return comp(img, pen)

def feast_wheel2(t, D):   # "…la Pascua, San Juan en pleno verano, la fiesta del santo patrón."
    img = feast_wheel(t + 3.5, D + 3.5)
    pen = Pen()
    k = pop(t, wt(129, "San Juan") - S(129, "la Pascua") - 0.2)
    if k > 0:   # midsummer bonfire vignette
        for j in range(3): flame(pen, 1560 + j * 40, 960, 120 * k, t + j, 1.0, seed=j)
    img = comp(img, pen)
    return cam(img, lerp(1.0, 1.15, ease_io(t / D)), 0.55, 0.55)

def eat_better(t, D): return special_days(t + 1.0, D)

def dance(t, D):   # "de bailar al son de la flauta y el tambor,"
    acts = [Hum("aldeano2", 300, 1000, 360, 1, "play_flute"), Hum("viejo", 520, 1000, 330, 1, "drum")] + \
           [Hum(w_, 900 + i * 210, 1000 + (i % 2) * 14, 340 if w_ not in ("mingo", "sancha") else 230, -1 if i % 2 else 1, "dance", seed=i * 0.7) for i, w_ in enumerate(("elvira", "pedro", "aldeana1", "mozo", "sancha"))]
    return SCN("street_dusk", acts, cam_=(1.1, 1.15, 0.5, 0.7), key="dusk")(t, D)

def romeria(t, D):   # "de ir en romería a una ermita cercana."
    v = 70
    acts = [Hum(w_, 300 - i * 150, 940 - i * 0, 220 if w_ not in ("mingo", "sancha") else 150, 1, "walk", per=per_for(220, v), phase=i * 0.3)
            for i, w_ in enumerate(("clerigo", "pedro", "elvira", "mingo", "aldeana2", "vecino3"))]
    def under(pen, t, D):
        x = 300 + v * t; pen.line([(x + 40, 940 - 230), (x + 40, 940 - 330)], OUT, 4)
        pen.poly([(x + 40, 940 - 330), (x + 110, 940 - 316 + math.sin(t * 3) * 5), (x + 40, 940 - 300)], fill=(200, 60, 50), outline=OUT, w=2)
    return SCN("ermita", acts, over=under, cam_=(1.05, 1.1, 0.45, 0.66))(t, D)

def bonfire_night(t, D):   # "En una vida tan dura, la fiesta es un respiro necesario."
    acts = [Hum(w_, 600 + i * 190, 1000 + (i % 2) * 14, 330 if w_ not in ("mingo", "sancha") else 220, -1 if i % 2 else 1, "dance", seed=i * 0.5, key="ember")
            for i, w_ in enumerate(("elvira", "pedro", "sancha", "aldeana1", "mingo"))]
    def under(pen, t, D):
        for k in range(5): pen.line([(1500 + k * 20, 1000), (1560 - k * 10, 930)], (90, 60, 40), 10)
        flame(pen, 1540, 990, 260, t, 1.0, seed=3); sparks(pen, 1540, 800, t, n=30, spread=120, rise=400)
    return SCN("street_night", acts, under=under, img_fx=glow_fx(1540, 860, 900, a=0.6), cam_=(1.1, 1.15, 0.55, 0.72), key="ember")(t, D)

def to_villa(t, D):   # "Algunos días, la gente camina hasta la villa más cercana para ir al mercado."
    v = 100; s_m = 1.1; per_m = ANIMALS["mula"]["L"] * 0.32 * s_m / (0.6 * v)
    acts = [Hum("pedro", 500, 1000, 340, 1, "walk", per=per_for(340, v)), Ani("mula", 260, 1000, s_m, 1, walking=True, per=per_m),
            Hum("elvira", 20, 1010, 330, 1, "carry", item="eggs", per=per_for(330, v))]
    def over(pen, t, D):
        m = 260 + v * t; sack(pen, m - 10, 1000 - 132 - 4, 1.0); pen.ellipse(m + 40, 1000 - 132, 30, 20, fill=(236, 230, 214), outline=OUT, w=2)
    return SCN("market", acts, over=over, cam_=(1.05, 1.1, 0.45, 0.7))(t, D)

def market_sell(t, D):   # "Allí vende lo que le sobra —huevos, queso, lana, un cordero—"
    acts = [Hum("elvira", 700, 980, 360, 1, "talk"), Hum("mayordomo", 1000, 990, 370, -1, "listen"), Hum("aldeana2", 1350, 990, 340, -1, "carry_still", item="wool"),
            Ani("oveja", 1600, 1000, 1.0, -1, head_down=0.2)]
    def under(pen, t, D):
        basket(pen, 560, 950, 1.4, None)
        for k in range(5): pen.ellipse(530 + k * 14, 920, 9, 12, fill=(244, 240, 226), outline=OUT, w=1.5)
        pen.poly([(760, 880), (860, 880), (840, 850), (780, 850)], fill=(236, 214, 150), outline=OUT, w=2)
    base = S(133)
    def top(pen, t, D):
        for i, (w_, x) in enumerate((("huevos", 500), ("queso", 820), ("lana", 1140), ("cordero", 1460))):
            tag(pen, x, 150, w_, pop(t, wt(133, w_) - base - 0.2), size=44)
    return SCN("market", acts, under=under, top=top, cam_=(1.1, 1.15, 0.5, 0.72))(t, D)

def market_buy(t, D):   # "y compra lo que no puede producir: sal, herramientas de hierro, alguna tela."
    acts = [Hum("pedro", 760, 990, 380, 1, "idle", pose=dict(armN=(70, 20)), post=lambda pen, o, t: sickle(pen, o["handN"], -30, 1.2)), Hum("herrero", 1150, 990, 380, -1, "talk")]
    base = S(133, "y compra")
    def top(pen, t, D):
        for i, (w_, x) in enumerate((("sal", 520), ("herramientas", 960), ("tela", 1400))):
            tag(pen, x, 150, w_ if i != 1 else "herramientas de hierro", pop(t, wt(133, w_) - base - 0.2), size=42)
    return SCN("market", acts, top=top, cam_=(1.35, 1.4, 0.5, 0.76))(t, D)

def news_kingdom(t, D):   # "Es también la ocasión de ver caras nuevas y de enterarse de lo que pasa en el reino."
    acts = [Hum("mozo", 960, 990, 360, 1, "talk", pose=dict(armN=(110 + 20 * math.sin(t * 3), 10)))] + \
           [Hum(w_, 400 + i * 200 if i < 2 else 1250 + (i - 2) * 200, 1000, 340, 1 if i < 2 else -1, "listen", mouth="o") for i, w_ in enumerate(("pedro", "elvira", "aldeano1", "vecina3"))]
    return SCN("market", acts, cam_=(1.15, 1.2, 0.5, 0.74))(t, D)

# ---------------------------------------------------------------- 135–148 night & fears
def nightfall(t, D):   # "Al anochecer, el pueblo se queda casi a oscuras."
    a = lambda t, D: cam(BG["village_dusk"](t), 1.4, 0.45, 0.66)
    b = lambda t, D: cam(BG["village_night"](t), 1.4, 0.45, 0.66)
    return dissolve(a, b, 0.6, D - 0.4)(t, D)

def light_cost(t, D):   # "La luz es cara: un candil de aceite o una vela de sebo,"
    img = darken(BG["night_room"](t), 0.35); pen = Pen(); base = S(136)
    u = pop(t, wt(136, "candil") - base - 0.2); v = pop(t, wt(136, "vela") - base - 0.2)
    if u > 0: candil(pen, 700, 800, t, 2.4 * u)
    if v > 0: candle(pen, 1200, 800, t, 2.4 * v)
    img = comp(img, pen)
    if u > 0: img = glow(img, 770, 760, 500, a=0.5 * u)
    if v > 0: img = glow(img, 1200, 680, 500, a=0.5 * v)
    pen = Pen(); tag(pen, 700, 180, "candil de aceite", u, size=42); tag(pen, 1200, 180, "vela de sebo", v, size=42)
    return comp(img, pen)

def fire_glow(t, D):   # "y poco más que el resplandor del fuego."
    acts = [Hum("pedro", 600, 1010, 390, 1, "idle", pose=SITP(), key="ember"), Hum("elvira", 1360, 1010, 380, -1, "idle", pose=dict(SITP(), armN=(40, 50), armF=(10, 120)), key="ember",
            post=lambda pen, o, t: spindle(pen, o["handN"], t, 1.0)), Hum("urraca", 1560, 1010, 320, -1, "idle", pose=SITP(), key="ember")]
    def under(pen, t, D): embers(pen, 1000, 1010, 120, t, heat=0.8); flame(pen, 1000, 1004, 90, t, 0.7)
    return SCN("interior", acts, under=under, dark=0.62, img_fx=glow_fx(1000, 940, 800, a=0.55), cam_=(1.15, 1.2, 0.5, 0.72), key="ember")(t, D)

def early_bed(t, D):   # "Lo normal es acostarse pronto y levantarse con el sol."
    img = darken(BG["interior"](t), 0.55); img = cam(img, 1.7, 0.3, 0.8); pen = Pen()
    from b01 import _family_sleeping
    k = prog(t, 0.9, 1.3)
    civ(pen, "elvira", pose(lean=8, handN=(1100, 760), eyes=blink(t), mouth="o" if 0.7 < t < 1.2 else "line"), 980, 1000, 520, 1, key="ember")
    if k < 1: candle(pen, 1180, 800, t, 1.8)
    else: pen.poly([(1166, 800), (1194, 800), (1194, 710), (1166, 710)], fill=(226, 214, 176), outline=OUT, w=2); smoke(pen, 1180, 700, t, seed=3, col=(200, 200, 200), alpha=90, n=4, spread=10, size=8)
    img = comp(img, pen)
    if k < 1: img = glow(img, 1180, 680, 700, a=0.5 * (1 - k))
    return darken(img, 0.35 * k)

def fears(t, D):   # "Y en la oscuridad aparecen los miedos."
    img = darken(BG["night_room"](t), 0.6); pen = Pen()
    for i, kind in enumerate(("lobo", "fuego", "jinete")):
        a = ease_out(prog(t, 0.2 + i * 0.6, 0.8 + i * 0.6)); x = 500 + i * 460
        if a <= 0: continue
        c = (16, 12, 14, int(170 * a)); wob = math.sin(t * 5 + i) * 6
        if kind == "lobo": quad(pen, "lobo", x + wob, 760, 2.4, t, 1, walking=False, tint=((10, 10, 12), 0.95))
        if kind == "fuego":
            for k in range(3): pen.poly([(x - 80 + k * 60, 760), (x - 50 + k * 60 + wob, 520 - k * 30), (x - 20 + k * 60, 760)], fill=c, outline=None)
        if kind == "jinete":
            quad(pen, "caballo", x + wob, 760, 1.6, t, -1, walking=False, tint=((10, 10, 12), 0.95))
            pen.poly([(x - 20, 760 - 204), (x + 20, 760 - 204), (x + 14, 760 - 330), (x - 14, 760 - 330)], fill=c, outline=None)
            pen.ellipse(x, 760 - 350, 22, 26, fill=c, outline=None, w=0)
    img = comp(img, pen)
    return glow(img, 960, 1000, 900, col=(255, 140, 70), a=0.25)

def hunger(t, D):   # "El primero, el hambre:"
    acts = [Hum("sancha", 960, 1100, 600, 1, "idle", brow="sad", mouth="frown", pose=SITP())]
    def under(pen, t, D): pen.ellipse(1180, 1040, 90, 26, fill=(150, 110, 70), outline=OUT, w=3)
    return SCN("interior", acts, under=under, dark=0.5, cam_=(1.3, 1.35, 0.5, 0.78))(t, D)

def disasters(t, D):   # "una sequía, una helada tardía o una plaga pueden arruinar la cosecha."
    base = S(139, "una sequía")
    k = 0
    for i, w_ in enumerate(("sequía", "helada", "plaga")):
        if t >= wt(139, w_) - base - 0.25: k = i
    img = BG["fields_spring"](t)
    pen = Pen()
    if k == 0:   # cracked dry earth, withered stalks
        img = Image.blend(img, Image.new("RGB", img.size, (210, 170, 110)), 0.35)
        for j in range(40):
            r = random.Random(j); x = r.uniform(0, W); y = r.uniform(760, 1060)
            pen.line([(x, y), (x + r.uniform(-60, 60), y + r.uniform(-20, 20)), (x + r.uniform(-90, 90), y + r.uniform(-30, 30))], (120, 90, 60), 3)
        sun(pen, 1500, 160, 80, col=(255, 230, 150))
    if k == 1:   # frost
        img = Image.blend(img, Image.new("RGB", img.size, (220, 230, 245)), 0.45)
        for j in range(80):
            r = random.Random(j); x = r.uniform(0, W); y = r.uniform(700, 1060)
            pen.line([(x - 8, y), (x + 8, y)], (255, 255, 255), 2); pen.line([(x, y - 8), (x, y + 8)], (255, 255, 255), 2)
    if k == 2:   # locust swarm
        for j in range(160):
            r = random.Random(j); x = (r.uniform(0, W) + t * r.uniform(200, 400)) % W; y = r.uniform(200, 900) + math.sin(t * 6 + j) * 10
            pen.ellipse(x, y, 7, 3, fill=(80, 90, 50), outline=None, w=0)
    img = comp(img, pen); pen = Pen()
    for i, w_ in enumerate(("sequía", "helada", "plaga")):
        tag(pen, 520 + i * 440, 150, w_ if w_ != "helada" else "helada tardía", pop(t, wt(139, w_) - base - 0.25), size=44)
    return cam(comp(img, pen), 1.05, 0.5, 0.55)

def sickness(t, D):   # "El segundo, la enfermedad."
    acts = [Hum("elvira", 1150, 1000, 400, -1, "worried", key="ember")]
    def under(pen, t, D):
        sp_ = CAST["sancha"]; tl = (lambda c: mix(c[:3], (120, 60, 30), 0.22))
        draw_head(pen, sp_, pose(eyes="closed", brow="sad", mouth="frown"), (760, 950), 60, 1, -88, tl, 2, True)
        pen.poly([(800, 940), (1040, 930), (1060, 980), (790, 990)], fill=(128, 98, 72), outline=OUT, w=3)
        candle(pen, 1300, 990, t, 1.4)
    return SCN("interior", acts, under=under, dark=0.55, img_fx=glow_fx(1300, 900, 600, a=0.5), cam_=(1.6, 1.65, 0.5, 0.82), key="ember")(t, D)

def remedies(t, D):   # "No hay médico en el pueblo; se recurre a remedios caseros,"
    acts = [Hum("urraca", 760, 1000, 340, 1, "stir", pot=(960, 1000)), Hum("elvira", 1300, 1000, 380, -1, "worried")]
    def under(pen, t, D):
        olla(pen, 960, 1000, 1.0, steam=1.0, t=t); flame(pen, 960, 1004, 70, t, 0.8)
        for k in range(4): pen.line([(600 + k * 30, 600), (600 + k * 30, 690)], (90, 120, 70), 4)
    return SCN("interior", acts, under=under, dark=0.45, img_fx=glow_fx(960, 930, 700, a=0.45), cam_=(1.3, 1.35, 0.5, 0.76), key="ember")(t, D)

def herbs_prayer(t, D):   # "a hierbas y a la oración."
    acts = [Hum("elvira", 1000, 1060, 520, 1, "kneel_pray", key="ember")]
    def under(pen, t, D): candle(pen, 1350, 1060, t, 1.6)
    def top(pen, t, D):
        tag(pen, 600, 180, "hierbas", pop(t, 0.0), size=44); tag(pen, 1300, 180, "oración", pop(t, wt(141, "oración") - S(141, "a hierbas") - 0.2), size=44)
    return SCN("interior", acts, under=under, top=top, dark=0.6, img_fx=glow_fx(1350, 920, 700, a=0.55), cam_=(1.4, 1.45, 0.5, 0.8), key="ember")(t, D)

def children_risk(t, D):   # "Muchos niños no llegan a la edad adulta, y una simple infección puede ser mortal."
    acts = [Hum("elvira", 960, 1060, 560, 1, "idle", brow="sad", mouth="frown", pose=dict(SITP(0.72), armN=(60, 80)), key="ember")]
    def over(pen, t, D):
        sp_ = CAST["sancha"]; tl = (lambda c: mix(c[:3], (120, 60, 30), 0.22))
        draw_head(pen, sp_, pose(eyes="closed"), (1110, 760), 64, 1, 20, tl, 2, True)
        pen.poly([(1050, 790), (1240, 800), (1220, 900), (1040, 890)], fill=(128, 98, 72), outline=OUT, w=3)
    def under(pen, t, D): candle(pen, 1500, 1060, t, 1.6)
    return SCN("interior", acts, under=under, over=over, dark=0.6, img_fx=glow_fx(1500, 920, 700, a=0.5), cam_=(1.45, 1.5, 0.55, 0.72), key="ember")(t, D)

def fire_fear(t, D):   # "Hay también miedos muy concretos: el fuego, que en casas de madera y paja se propaga en minutos;"
    img = BG["street_night"](t); pen = Pen()
    k = ease_in(prog(t, 0.5, D))
    for j in range(int(4 + 10 * k)):
        x = 1350 + j * 40 - 200 * k; flame(pen, x, 470 + (j % 3) * 10, 120 + 120 * k, t + j, 1.0, seed=j)
    sparks(pen, 1450, 400, t, n=40, spread=300, rise=500)
    for j in range(6): smoke(pen, 1400 + j * 60, 300, t + j, seed=j, col=(60, 50, 50), alpha=90, n=6, spread=80, size=60)
    img = comp(img, pen)
    img = glow(img, 1450, 450, 900, col=(255, 130, 50), a=0.6)
    acts = [Hum("vecina3", 600, 980, 350, 1, "worried", key="ember"), Hum("mingo", 820, 990, 240, 1, "idle", eyes="wide", mouth="open", key="ember")]
    pen = Pen(); [a.draw(pen, t, D) for a in acts]
    return cam(comp(img, pen), lerp(1.05, 1.15, ease_io(t / D)), 0.55, 0.62)

def wolves(t, D):   # "los lobos, que atacan al ganado en invierno;"
    v = 160
    acts = [Ani("lobo", 1900 - v * t, 990, 1.6, -1, walking=True, per=ANIMALS["lobo"]["L"] * 0.32 * 1.6 / (0.6 * v)) if False else Ani("lobo", 1900, 990, 1.6, -1, walking=True, per=ANIMALS["lobo"]["L"] * 0.32 * 1.6 / (0.6 * v))] + \
           [Ani("oveja", 300 + k * 140, 990 + (k % 2) * 30, 1.2, -1, head_down=0.0, phase=k) for k in range(4)] + [Ani("perro", 900, 1000, 1.3, 1)]
    return SCN("street_snow", acts, over=lambda pen, t, D: snow(pen, t, 100), cam_=(1.1, 1.15, 0.5, 0.7),
               img_fx=lambda img, t, D: Image.blend(img, Image.new("RGB", img.size, (150, 170, 210)), 0.25))(t, D)

def war(t, D):   # "y la guerra."
    return SCN("frontier", [], over=lambda pen, t, D: [bird(pen, 700 + t * 60 + k * 50, 300 - k * 30, 1.4, t, k) for k in range(5)], cam_=(1.2, 1.4, 0.5, 0.5),
               img_fx=lambda img, t, D: darken(img, 0.2))(t, D)

def frontier_near(t, D):   # "La frontera no está tan lejos."
    img = BG["map"](t).convert("RGBA"); L = b01_layers()
    img.alpha_composite(L["Castilla"]); img.alpha_composite(L["Al-Ándalus"])
    pen = Pen(); x, y = MP(-3.9, 41.25); fx, fy = MP(-3.8, 39.3)
    pen.ellipse(x, y - 30, 22, 22, fill=(176, 50, 40), outline=OUT, w=3)
    k = ease_out(prog(t, 0.2, 1.2))
    pen.line([(x, y), (lerp(x, fx, k), lerp(y, fy, k))], (176, 50, 40), 6)
    label(pen, (fx + 120, fy + 20), "frontera", 40, prog(t, 1.0, 1.4), col=(150, 40, 34))
    img.alpha_composite(pen.result())
    return cam(img.convert("RGB"), lerp(1.8, 2.0, ease_io(t / D)), 0.5, 0.5)

def b01_layers():
    from b01 import _kingdom_layers
    return _kingdom_layers()

def rumor(t, D):   # "El rumor de una incursión,"
    acts = [Hum("aldeano1", 800, 1000, 380, 1, "talk", brow="sad"), Hum("pedro", 1150, 1000, 390, -1, "worried"), Hum("elvira", 1350, 1000, 370, -1, "worried", seed=1)]
    return SCN("street_dusk", acts, cam_=(1.35, 1.4, 0.55, 0.76), key="dusk", img_fx=lambda img, t, D: darken(img, 0.2))(t, D)

def soldiers_pass(t, D):   # "o el paso de soldados que necesitan comida, es una amenaza real."
    v = 120
    def over(pen, t, D):
        for k in range(4):
            x = -200 - k * 260 + v * t
            quad(pen, "caballo", x, 560, 0.8, t, 1, walking=True, per=ANIMALS["caballo"]["L"] * 0.32 * 0.8 / (0.6 * v), phase=k * 0.3, tint=((20, 16, 20), 0.9))
            c = (20, 16, 20)
            pen.poly([(x - 12, 560 - 104), (x + 12, 560 - 104), (x + 8, 560 - 170), (x - 8, 560 - 170)], fill=c, outline=None)
            pen.ellipse(x, 560 - 184, 12, 14, fill=c, outline=None, w=0)
            pen.line([(x + 6, 560 - 150), (x + 60, 560 - 260)], c, 4)
    acts = [Hum("pedro", 1300, 1000, 390, -1, "carry", item="sack", per=0.8, stride=0.34, brow="sad"), Hum("elvira", 1500, 1000, 370, -1, "worried")]
    return SCN("frontier", acts, over=over, cam_=(1.0, 1.05, 0.5, 0.6), key="dusk")(t, D)

def community(t, D):   # "Por eso la comunidad importa tanto."
    acts = [Hum(w_, 380 + i * 230, 1000 + (i % 2) * 14, 350 if w_ not in ("mingo", "sancha") else 240, 1 if i < 3 else -1, "idle", mouth="smile", seed=i)
            for i, w_ in enumerate(("urraca", "pedro", "elvira", "vecina3", "aldeano2", "mingo"))]
    return SCN("street_day", acts, cam_=(1.1, 1.15, 0.5, 0.72))(t, D)

def help_siega(t, D):   # "Los vecinos se ayudan en la siega,"
    acts = [Hum(w_, 400 + i * 300, 980, 340, 1, "sickle", seed=i * 0.3) for i, w_ in enumerate(("pedro", "aldeano1", "vecino3", "aldeano2", "herrero"))]
    def under(pen, t, D): wheat_row(pen, -40, W + 40, 900, 160, t, seed=99, dens=10, cut_to=500)
    return SCN("fields_summer", acts, under=under, cam_=(1.05, 1.1, 0.5, 0.66))(t, D)

def help_fire(t, D):   # "en la matanza, en un incendio."
    img = BG["street_night"](t); pen = Pen()
    for j in range(6): flame(pen, 1500 + j * 40, 480, 140, t + j, 1.0 - 0.6 * prog(t, 0.5, D), seed=j)
    img = glow(comp(img, pen), 1550, 450, 800, col=(255, 130, 50), a=0.45)
    acts = [Hum(w_, 300 + i * 200, 1000, 340, 1, "idle", pose=dict(armN=(90, 10), armF=(80, 20)), key="ember") for i, w_ in enumerate(("mozo", "pedro", "vecina3", "elvira", "aldeano1", "vecino3"))]
    pen = Pen()
    for a in acts: a.draw(pen, t, D)
    k = ((t * 1.5) % 1.0)
    for j in range(5):   # buckets passed hand to hand
        x = lerp(300 + j * 200 + 60, 300 + (j + 1) * 200 + 60, k); pen.poly([(x - 20, 760), (x + 20, 760), (x + 16, 800), (x - 16, 800)], fill=(130, 96, 60), outline=OUT, w=2)
    return cam(comp(img, pen), 1.05, 0.5, 0.64)

def nobody_alone(t, D):   # "Nadie sobrevive solo."
    acts = [Hum(w_, 520 + i * 170, 1000 + (i % 2) * 10, 340 if w_ not in ("mingo", "sancha") else 230, 1 if i < 4 else -1, "idle", mouth="smile", seed=i, key="dawn")
            for i, w_ in enumerate(("urraca", "pedro", "mingo", "elvira", "sancha", "vecina3", "aldeano2"))]
    return SCN("street_dusk", acts, cam_=(1.2, 1.1, 0.5, 0.72), key="dawn")(t, D)

# ---------------------------------------------------------------- 149–159 today & ending
def centuries_later(t, D):   # "Ochocientos años después, el mundo de aquel pueblo parece muy lejano."
    a = lambda t, D: cam(BG["hill_day"](t), 1.2, 0.5, 0.62)
    def b(t, D):
        img = cam(BG["hill_day"](t), 1.2, 0.5, 0.62); pen = Pen()
        pen.line([(0, 820), (W, 760)], (90, 90, 96), 22); pen.line([(0, 820), (W, 760)], (236, 232, 220), 2)
        for x in (300, 900, 1500): pen.line([(x, 860), (x, 500)], (70, 70, 76), 6); pen.line([(x - 40, 520), (x + 40, 520)], (70, 70, 76), 5)
        pen.line([(300, 520), (900, 540), (1500, 520)], (40, 40, 44), 2)
        return comp(img, pen)
    img = dissolve(a, b, 1.0, 2.6)(t, D)
    pen = Pen(); tag(pen, 960, 140, "800 años después", pop(t, 0.3), size=54)
    return comp(img, pen)

def not_gone(t, D): return cam(BG["church_today"](t), lerp(1.25, 1.1, ease_io(t / D)), 0.32, 0.55)

def churches_map(t, D):   # "Siguen en pie muchas de aquellas iglesias románicas, en Soria, en Segovia, en Palencia o en Burgos."
    img = BG["map"](t); pen = Pen(); base = S(151)
    for w_, lo, la in (("Soria", -2.47, 41.77), ("Segovia", -4.12, 40.95), ("Palencia", -4.53, 42.01), ("Burgos", -3.70, 42.34)):
        u = pop(t, wt(151, w_) - base - 0.2)
        if u <= 0: continue
        x, y = MP(lo, la)
        pen.ellipse(x, y - 50 * u, 44 * u, 44 * u, fill=(240, 228, 196), outline=OUT, w=3)
        church(pen, x - 34 * u, y - 30 * u, 0.09 * u, PAL["day"], lw=1.2)
        label(pen, (x, y + 20), w_, 30, u)
    return cam(comp(img, pen), lerp(2.0, 2.2, ease_io(t / D)), 0.44, 0.3)

def today_fields(t, D):   # "Siguen los campos de cereal de la meseta,"
    def under(pen, t, D):
        for row in range(4): wheat_row(pen, -40, W + 40, 760 + row * 90, 120 + row * 30, t, seed=row + 120, dens=10 - row * 2)
        for x in (400, 1300): pen.line([(x, 700), (x, 420)], (70, 70, 76), 6)
        pen.line([(0, 440), (400, 430), (1300, 450), (W, 440)], (40, 40, 44), 2)
    def top(pen, t, D): tag(pen, 1600, 120, "Hoy", pop(t, 0.2), size=46)
    return SCN("fields_summer", [], under=under, top=top, cam_=(1.0, 1.06, 0.5, 0.6))(t, D)

def today_fiesta(t, D):   # "la matanza en noviembre, las fiestas del patrón,"
    acts = [Hum(w_, 940 + i * 200, 888, 290 if w_ != "nieto_hoy" else 200, -1 if i % 2 else 1, "dance", seed=i * 0.6) for i, w_ in enumerate(("moderna", "moderno", "nieto_hoy", "abuela_hoy", "moderna"))]
    def over(pen, t, D):
        for k in range(14):
            x = 100 + k * 130; pen.poly([(x, 140), (x + 60, 140), (x + 30, 190)], fill=[(200, 60, 50), (230, 190, 80), (90, 120, 160)][k % 3], outline=OUT, w=2)
        pen.line([(0, 140), (W, 140)], OUT, 3)
    return SCN("church_today", acts, over=over, cam_=(1.1, 1.15, 0.5, 0.7))(t, D)

def today_romeria(t, D):   # "las romerías y el concejo abierto en algunos pueblos pequeños."
    v = 70
    acts = [Hum(w_, 300 - i * 150, 940, 210 if w_ != "nieto_hoy" else 150, 1, "walk", per=per_for(210, v), phase=i * 0.3) for i, w_ in enumerate(("moderno", "moderna", "nieto_hoy", "abuela_hoy"))]
    def top(pen, t, D): tag(pen, 1600, 120, "Hoy", pop(t, 0.2), size=46)
    return SCN("ermita", acts, top=top, cam_=(1.05, 1.1, 0.45, 0.66))(t, D)

def old_words(t, D):   # "Y muchas de las palabras que usaban"
    from shots_b import gossip
    return gossip(t, D)

def words_today(t, D):   # "Y muchas de las palabras que usaban —era, trillo, barbecho, maquila, pechero— siguen en nuestro idioma."
    img = BG["parch"](t); pen = Pen(); base = b01.wt(153, "era,") - 0.15
    for i, w_ in enumerate(("era", "trillo", "barbecho", "maquila", "pechero")):
        u = pop(t, wt(153, w_) - base - 0.2)
        x = 360 + (i % 3) * 600 if i < 3 else 660 + (i - 3) * 600; y = 400 if i < 3 else 700
        stamp(pen, x, y, [w_], prog(t, wt(153, w_) - base - 0.3, wt(153, w_) - base + 0.1), size=72)
    return comp(img, pen)

def traveler(t, D):   # "La próxima vez que pases por un pueblo de Castilla y veas su iglesia de piedra, piensa en esto:"
    v = 90
    acts = [Hum("moderna", 1700, 888, 300, -1, "walk", per=per_for(300, v), stop=1100)]
    a = acts[0]
    def drw(pen, t, D, key=None):
        o = Hum.draw(a, pen, t, D, key)
        return o
    return SCN("church_today", acts, cam_=(1.05, 1.15, 0.45, 0.6))(t, D)

def callback_night(t, D):   # "hace ochocientos años, alguien se despertó allí antes del amanecer,"
    img = cam(BG["village_night"](t), lerp(1.45, 1.55, ease_io(t / D)), 0.42, 0.66)
    k = ease_out(prog(t, 0.8, 1.4))
    return glow(img, 960, 760, 80, a=0.6 * k) if k > 0 else img

def callback_blow(t, D): return B1.SC0005(min(t + 1.0, 4.7), 4.77)

def new_day(t, D):   # "y empezó un día muy parecido al que acabamos de vivir."
    v = 100
    acts = [Hum("elvira", 600, 1000, 360, 1, "walk", per=per_for(360, v), key="dawn"), Hum("mingo", 360, 1010, 250, 1, "walk", per=per_for(250, v), key="dawn", phase=0.3)]
    def under(pen, t, D): sun(pen, 1500, lerp(700, 560, t / D), 70, col=(255, 210, 150))
    return SCN("street_dusk", acts, under=under, cam_=(1.1, 1.15, 0.5, 0.7), key="dawn", img_fx=lambda img, t, D: glow(img, 1500, 600, 900, col=(255, 200, 140), a=0.3))(t, D)

def tell_us(t, D):   # "Y ahora cuéntanos tú: ¿en tu pueblo, o en el de tus abuelos, se conserva alguna de estas costumbres?"
    acts = [Hum("abuela_hoy", 800, 1000, 380, 1, "talk"), Hum("nieto_hoy", 1150, 1010, 240, -1, "listen", mouth="smile")]
    def under(pen, t, D): house(pen, 200, 1000, 1500, 600, PAL["day"], roof="teja", door=0.3, win=0.75, side=0.0, seed=501, lw=4)
    return SCN("church_today", acts, under=under, cam_=(1.2, 1.25, 0.5, 0.74))(t, D)

def comments(t, D):   # "Te leemos en los comentarios."
    img = BG["parch"](t); pen = Pen()
    for i in range(3):
        u = pop(t, 0.2 + i * 0.4); y = 300 + i * 220; x = 960 + (i - 1) * 120
        if u <= 0: continue
        pen.poly([(x - 420 * u, y - 70 * u), (x + 420 * u, y - 70 * u), (x + 420 * u, y + 70 * u), (x - 360 * u, y + 70 * u), (x - 420 * u, y + 110 * u)], fill=(250, 246, 236), outline=OUT, w=4)
        for k in range(2): pen.line([(x - 340 * u, y - 24 + k * 44), (x + (240 - k * 120) * u, y - 24 + k * 44)], (150, 130, 110), 10)
    return comp(img, pen)

def subscribe_end(t, D):   # "Si te ha gustado este viaje, suscríbete a Hispania Cotidiana."
    return B1.SC0018(min(t + 0.8, 3.1), 3.2)

def next_episode(t, D):   # "En el próximo capítulo de La España medieval…"
    img = BG["parch"](t); pen = Pen()
    u = ease_out(prog(t, 0, 0.8))
    pen.poly([(700, 860), (1220, 860), (1220, 220 + (1 - u) * 400), (700, 220 + (1 - u) * 400)], fill=(110, 46, 40), outline=OUT, w=6)
    pen.poly([(730, 830), (1190, 830), (1190, 250 + (1 - u) * 400), (730, 250 + (1 - u) * 400)], fill=None, outline=(210, 170, 80), w=4)
    if u > 0.8:
        pen.text((960, 450), "La España", F("BOOKOSB.TTF", 64), fill=(230, 200, 120))
        pen.text((960, 540), "medieval", F("BOOKOSB.TTF", 64), fill=(230, 200, 120))
        pen.text((960, 680), "próximo capítulo", F("BOOKOSBI.TTF", 34), fill=(230, 200, 120))
    return comp(img, pen)

def christmas_end(t, D):   # "…descubriremos cómo se celebraba la Navidad hace ochocientos años. Nos vemos allí."
    acts = [Hum(w_, 620 + i * 190, 1000, 340 if w_ not in ("mingo", "sancha") else 230, 1, "wave" if t > 2.6 else "idle", mouth="smile", seed=i, key="ember")
            for i, w_ in enumerate(("urraca", "pedro", "mingo", "elvira", "sancha"))]
    def under(pen, t, D):
        for x in (480, 1600): candle(pen, x, 1000, t, 1.6)
    def over(pen, t, D): snow(pen, t, 90, seed=12)
    def top(pen, t, D): tag(pen, 960, 140, "Navidad · año 1200", pop(t, 0.6), size=52)
    return SCN("street_night", acts, under=under, over=over, top=top, cam_=(1.15, 1.2, 0.5, 0.72), key="ember",
               img_fx=chain(glow_fx(480, 900, 400, a=0.4), glow_fx(1600, 900, 400, a=0.4)))(t, D)

END = B1.TL[max(B1.TL)]["voEnd"] + 1.2
SHOTS = [
    (S(95, "a la sombra"), noon_field, ("day", None)),
    (S(96), tree_lunch, ("day", None)),
    (S(97), lunch_items, ("paper", None)),
    (S(98), hearth_dinner, ("candle", "embers")),
    (S(99), olla_close, ("candle", "embers")),
    (S(99, "verduras"), olla_legumbres, ("candle", None)),
    (S(99, "y, cuando"), olla_verduras, ("candle", None)),
    (S(100), olla_tocino, ("candle", None)),
    (S(101), special_days, ("warm", "dust")),
    (S(102), bread_compare, ("paper", None)),
    (S(103), wheat_sold, ("day", None)),
    (S(104), rye_bread, ("warm", "dust")),
    (S(105), matanza, ("warm", None)),
    (S(105, "se preparan"), matanza_help, ("warm", "dust")),
    (S(106), sausages, ("warm", None)),
    (S(108), winter_pantry, ("warm", None)),
    (S(109), matanza_today, ("day", None)),
    (S(109, "el tenedor"), utensils, ("paper", None)),
    (S(110), no_fork, ("paper", None)),
    (S(111), shared_bowl, ("candle", "embers")),
    (S(112), not_his_land, ("day", None)),
    (S(113), lords_cards, ("paper", None)),
    (S(114), must_pay, ("day", None)),
    (S(115), strange_names, ("paper", None)),
    (S(115, "trigo"), rents_line, ("day", None)),
    (S(116), kind_items, ("paper", None)),
    (S(117), martiniega, ("warm", None)),
    (S(117, "en teoría"), diezmo, ("day", None)),
    (S(118), one_tenth, ("paper", None)),
    (S(119), pechero, ("paper", None)),
    (S(120), exempt, ("day", None)),
    (S(121), not_defenseless, ("day", None)),
    (S(122), concejo_label, ("day", None)),
    (S(122, "para decidir"), after_mass, ("day", None)),
    (S(122, "el arreglo"), debate1, ("day", None)),
    (S(122, "las multas"), debate2, ("day", None)),
    (S(123), vote_fine, ("day", None)),
    (S(123, "todavía"), concejo_open, ("day", None)),
    (S(124), concejo_today, ("day", None)),
    (S(126), sunday, ("day", None)),
    (S(126, "pero que"), mass_latin, ("candle", "dust")),
    (S(127), latin_puzzled, ("candle", "dust")),
    (S(127, "se bautiza"), church_center2, ("day", None)),
    (S(128), life_rites, ("paper", None)),
    (S(129), cemetery, ("day", None)),
    (S(129, "la Pascua"), feast_wheel, ("paper", None)),
    (S(130), feast_wheel2, ("paper", None)),
    (S(130, "de bailar"), eat_better, ("warm", "dust")),
    (S(130, "de ir"), dance, ("warm", "dust")),
    (S(131), romeria, ("day", None)),
    (S(132), bonfire_night, ("candle", "embers")),
    (S(133), to_villa, ("day", "dust")),
    (S(133, "y compra"), market_sell, ("day", None)),
    (S(134), market_buy, ("day", None)),
    (S(135), news_kingdom, ("day", None)),
    (S(136), nightfall, ("night", None)),
    (S(136, "y poco"), light_cost, ("candle", None)),
    (S(137), fire_glow, ("candle", "embers")),
    (S(138), early_bed, ("candle", None)),
    (S(139), fears, ("night", None)),
    (S(139, "una sequía"), hunger, ("night", None)),
    (S(140), disasters, ("day", None)),
    (S(141), sickness, ("candle", None)),
    (S(141, "a hierbas"), remedies, ("candle", None)),
    (S(142), herbs_prayer, ("candle", None)),
    (S(143), children_risk, ("candle", None)),
    (S(143, "los lobos"), fire_fear, ("candle", "embers")),
    (S(143, "y la guerra"), wolves, ("night", None)),
    (S(144), war, ("warm", None)),
    (S(145), frontier_near, ("paper", None)),
    (S(145, "o el paso"), rumor, ("warm", None)),
    (S(146), soldiers_pass, ("warm", "dust")),
    (S(147), community, ("day", None)),
    (S(147, "en la matanza"), help_siega, ("day", "dust")),
    (S(148), help_fire, ("candle", "embers")),
    (S(149), nobody_alone, ("warm", "dust")),
    (S(150), centuries_later, ("day", None)),
    (S(151), not_gone, ("day", None)),
    (S(152), churches_map, ("paper", None)),
    (S(152, "la matanza"), today_fields, ("day", None)),
    (S(152, "las romerías"), today_fiesta, ("day", "dust")),
    (S(153), today_romeria, ("day", None)),
    (S(153, "—era") if False else b01.wt(153, "era,") - 0.15, old_words, ("day", None)),
    (S(154), words_today, ("paper", None)),
    (S(154, "hace ochocientos"), traveler, ("day", None)),
    (S(154, "sopló"), callback_night, ("night", "fog")),
    (S(154, "y empezó"), callback_blow, ("candle", "embers")),
    (S(155), new_day, ("warm", "dust")),
    (S(156), tell_us, ("day", None)),
    (S(157), comments, ("paper", None)),
    (S(158), subscribe_end, ("day", None)),
    (S(158, "descubriremos"), next_episode, ("paper", None)),
    (END, christmas_end, ("candle", "dust")),
]
