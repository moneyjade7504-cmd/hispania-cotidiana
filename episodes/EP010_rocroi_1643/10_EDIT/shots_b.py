# -*- coding: utf-8 -*-
"""EP007 shots, part B — script lines 48 (el día transcurre en el campo) … 94 (oficios / campesinos)."""
import math, random
from stage import *
from b01 import wt, L0
from shots_a import S, charter

def sp(h, per, stride=0.30): return walk_speed(h, per, stride)
def per_for(h, v, stride=0.30): return stride * h / (0.6 * v)

# ---------------------------------------------------------------- 48–52 cereal
def to_fields(t, D):   # "Para la mayoría de los hombres, y también para muchas mujeres, el día transcurre en el campo."
    v = 120
    acts = [Hum("pedro", 640, 940, 340, 1, "walk", per=per_for(340, v), pose=dict(armN=(-150, 150)),
                post=lambda pen, o, t: hoe(pen, (o["handN"][0] - 70, o["handN"][1] + 30), (o["handN"][0] + 80, o["handN"][1] - 110), 0.9)),
            Hum("aldeana2", 380, 950, 320, 1, "walk", per=per_for(320, v), phase=0.4), Hum("aldeano1", 120, 960, 340, 1, "carry", per=per_for(340, v), item="sack", phase=0.2),
            Hum("vecina3", -150, 970, 330, 1, "walk", per=per_for(330, v), phase=0.7)]
    return SCN("fields_spring", acts, cam_=(1.1, 1.14, 0.45, 0.66))(t, D)

def wheat_wide(t, D):   # "Y en la Castilla de 1200, el campo significa sobre todo cereal:"
    def under(pen, t, D):
        for row in range(5): wheat_row(pen, -40, W + 40, 720 + row * 80, 110 + row * 40, t, seed=row + 10, dens=12 - row * 2, wind=1.4)
    return SCN("fields_summer", [], under=under, cam_=(1.0, 1.1, 0.5, 0.65))(t, D)

def ears(pen, x, y, kind, u, s=1.0):
    if u <= 0: return
    s *= u
    pen.line([(x, y + 260 * s), (x, y)], (170, 150, 90), 6 * s)
    for k in range(9):
        yy = y + k * 22 * s
        for side in (-1, 1):
            if kind == "trigo": pen.ellipse(x + side * 13 * s, yy, 12 * s, 18 * s, fill=(220, 180, 90), outline=OUT, w=2)
            if kind == "cebada":
                pen.ellipse(x + side * 11 * s, yy, 9 * s, 15 * s, fill=(206, 186, 110), outline=OUT, w=2)
                pen.line([(x + side * 11 * s, yy - 12 * s), (x + side * 40 * s, yy - 110 * s)], (190, 170, 100), 2)
            if kind == "centeno": pen.ellipse(x + side * 9 * s, yy, 8 * s, 16 * s, fill=(170, 150, 110), outline=OUT, w=2)

def three_cereals(t, D):   # "trigo, cebada y centeno."
    img = BG["parch"](t); pen = Pen()
    base = S(49, "trigo")
    for i, w_ in enumerate(("trigo", "cebada", "centeno")):
        u = pop(t, wt(49, w_) - base - 0.15)
        x = 480 + i * 480
        ears(pen, x, 180, w_, u, 2.4)
        label(pen, (x, 900), w_, 80, u)
    return comp(img, pen)

def bread_base(t, D):   # "Con ellos se hace el pan, la base de todo."
    img = BG["parch"](t); pen = Pen()
    steps = [(420, "grano"), (960, "harina"), (1500, "pan")]
    for i, (x, lab) in enumerate(steps):
        u = pop(t, i * 0.7)
        if u <= 0: continue
        if i == 0:
            for k in range(18): pen.ellipse(x + (k % 6 - 3) * 30 * u, 520 + (k // 6 - 1) * 30 * u, 12 * u, 18 * u, fill=(214, 176, 90), outline=OUT, w=2)
        if i == 1: sack(pen, x, 620, 2.6 * u); pen.ellipse(x, 455, 60 * u, 16 * u, fill=(248, 244, 236), outline=OUT, w=2)
        if i == 2: bread(pen, x, 540, 3.4 * u, col=(176, 120, 70))
        label(pen, (x, 760), lab, 56, u)
        if i < 2 and prog(t, i * 0.7 + 0.35, i * 0.7 + 0.7) > 0:
            k = ease_out(prog(t, i * 0.7 + 0.35, i * 0.7 + 0.7))
            pen.line([(x + 140, 540), (x + 140 + 260 * k, 540)], OUT, 8)
            pen.poly([(x + 140 + 260 * k, 520), (x + 170 + 260 * k, 540), (x + 140 + 260 * k, 560)], fill=OUT, outline=None)
    return comp(img, pen)

def ano_y_vez(t, D):   # "Se cultiva con el sistema de «año y vez»:"
    def under(pen, t, D):
        for row in range(3): wheat_row(pen, -40, 900, 760 + row * 100, 120 + row * 30, t, seed=row + 30, dens=12 - row * 3)
    def top(pen, t, D):
        tag(pen, 960, 160, "«año y vez»", pop(t, 0.3), size=70)
    return SCN("fields_fallow", [], under=under, top=top, cam_=(1.0, 1.06, 0.5, 0.6))(t, D)

def parcels(t, D):   # "cada parcela se siembra un año y descansa al siguiente,"
    img = BG["parch"](t); pen = Pen()
    sw = prog(t, D * 0.45, D * 0.6)
    for i in range(2):
        x0 = 260 + i * 740; on = (i == 0) if sw < 0.5 else (i == 1)
        pen.poly([(x0, 300), (x0 + 660, 300), (x0 + 660, 760), (x0, 760)], fill=(214, 190, 120) if on else (176, 150, 110), outline=OUT, w=5)
        if on: wheat_row(pen, x0 + 20, x0 + 640, 740, 380, t, seed=i, dens=10)
        else:
            for k in range(8): pen.line([(x0 + 20, 340 + k * 52), (x0 + 640, 344 + k * 52)], (150, 126, 90), 3)
        label(pen, (x0 + 330, 860), "siembra" if on else "descansa", 56, 1.0, col=(60, 90, 50) if on else (130, 80, 50))
    label(pen, (960, 200), "año 1" if sw < 0.5 else "año 2", 60, 1.0)
    return comp(img, pen)

def barbecho(t, D):   # "en barbecho, para que la tierra recupere fuerzas."
    acts = [Ani("oveja", 500 + k * 170, 920 + (k % 3) * 40, 1.1, 1 if k % 2 else -1, head_down=0.45, phase=k * 0.3) for k in range(6)] + [Hum("pastor", 1500, 940, 320, -1, "idle")]
    def top(pen, t, D): tag(pen, 960, 150, "barbecho", pop(t, 0.3), size=60)
    return SCN("fields_fallow", acts, top=top, cam_=(1.08, 1.14, 0.5, 0.66))(t, D)

def manure(t, D):   # "No hay abonos químicos; solo el estiércol de los animales."
    acts = [Hum("aldeano1", 780, 960, 360, 1, "winnow", per=1.6)]
    def under(pen, t, D):
        pen.poly([(300, 960), (620, 960), (640, 880), (280, 880)], fill=(120, 86, 56), outline=OUT, w=3)   # cart box
        for x in (340, 560): pen.ellipse(x, 970, 46, 46, fill=(110, 80, 54), outline=OUT, w=3)
        pen.ellipse(460, 880, 170, 40, fill=(96, 72, 50), outline=OUT, w=2)
        for k in range(14):
            u = ((t * 0.8 + k / 14) % 1)
            pen.ellipse(900 + u * 300, 760 + u * u * 220, 8, 6, fill=(96, 72, 50, int(255 * (1 - u))), outline=None, w=0)
    return SCN("fields_fallow", acts, under=under, cam_=(1.25, 1.3, 0.45, 0.68))(t, D)

# ---------------------------------------------------------------- 53–58 plough / seasons
def autumn_sow(t, D):   # "El trabajo cambia con las estaciones. En otoño se ara y se siembra."
    acts = [Hum("pedro", 300, 960, 360, 1, "sow", per=1.2, key="dusk")]
    def over(pen, t, D):
        r = random.Random(3)
        for k in range(16):
            u = ((t * 0.25 + k / 16) % 1)
            x = 200 + k * 110 + math.sin(t * 2 + k) * 30; y = 200 + u * 800
            pen.ellipse(x, y, 10, 6, fill=(200, 120, 60, 220), outline=OUT, w=1.5)
    return SCN("fields_autumn", acts, over=over, cam_=(1.15, 1.2, 0.4, 0.66), key="dusk")(t, D)

def plow_insert(t, D):   # "Se usa el arado romano, de madera,"
    img = BG["parch"](t); pen = Pen()
    u = ease_out(prog(t, 0, 0.6))
    plow(pen, (560, 760), 2.6 * u)
    label(pen, (1300, 380), "arado romano", 70, prog(t, 0.4, 0.9))
    label(pen, (1300, 470), "de madera", 46, prog(t, 0.9, 1.3), col=(110, 70, 50))
    k = pop(t, wt(55, "punta") - S(55) - 0.2) if False else 0
    return comp(img, pen)

def oxen_plow(t, D, d=1, x0=None):   # "…a veces con la punta de hierro, tirado por bueyes o por mulas."
    v = 85.0; s_ox = 1.25
    per_ox = ANIMALS["buey"]["L"] * 0.32 * s_ox / (0.6 * v)
    hx = (x0 if x0 is not None else (200 if d == 1 else 1700)) + v * t * d
    def under(pen, t, D):
        # furrows already ploughed behind
        for k in range(6): pen.line([(0, 880 + k * 30), (W, 876 + k * 30)], (120, 86, 64), 3)
        pen.line([(hx - 900 * d, 946), (hx + 20 * d, 946)], (90, 64, 48), 7)
    def drw(pen, t, D, key=None):
        quad(pen, "buey", hx + 400 * d, 925, s_ox, t, d, True, per_ox, 0.0, tint=None)
        yoke(pen, hx + 470 * d, 925 - 118 * s_ox - 6, s_ox, d)
        quad(pen, "buey", hx + 420 * d, 950, s_ox, t, d, True, per_ox, 0.5)
        handle = plow(pen, (hx, 950), 1.2, d)
        pen.line([(hx + 20 * d, 940), (hx + 470 * d, 925 - 118 * s_ox)], (130, 96, 60), 9)   # pole (timón) up to the yoke
    class Team:
        g = 940
        def draw(self, pen, t, D, key=None): drw(pen, t, D, key)
    h = 340; per_h = per_for(h, v)
    pedro = Hum("pedro", hx - 150 * d - v * t * d, 960, h, d, "walk", per=per_h, pose=dict(handN=(hx - 72 * d, 950 - 110), lean=14), key="dusk")
    return SCN("fields_autumn", [Team(), pedro], under=under, cam_=(1.2, 1.2, 0.5 if d == 1 else 0.5, 0.66), key="dusk")(t, D)

def oxen_plow_back(t, D): return oxen_plow(t, D, d=-1, x0=1750)

def soil_section(t, D):   # "No voltea la tierra en profundidad, solo la araña."
    img = BG["parch"](t); pen = Pen()
    pen.poly([(200, 420), (1720, 420), (1720, 900), (200, 900)], fill=(130, 96, 70), outline=OUT, w=4)
    for k in range(5): pen.line([(200, 500 + k * 80), (1720, 500 + k * 80)], (116, 84, 60), 2)
    k = ease_io(prog(t, 0.3, 2.4))
    x = lerp(200, 1720, k)
    pen.line([(200, 440), (x, 440)], (90, 60, 44), 14)          # only a shallow scratch
    pen.poly([(x - 10, 470), (x + 50, 446), (x + 40, 420), (x - 20, 420)], fill=(150, 150, 156), outline=OUT, w=3)
    pen.line([(x - 20, 420), (x - 160, 220)], (130, 96, 60), 12)
    label(pen, (960, 300), "solo «araña» la tierra", 54, prog(t, 0.8, 1.3))
    return comp(img, pen)

# ---------------------------------------------------------------- 58–62 spring / summer / threshing
def weeding(t, D):   # "En primavera se escarda, es decir, se arrancan las malas hierbas a mano,"
    acts = [Hum("elvira", 500, 940, 340, 1, "weed"), Hum("mingo", 900, 960, 240, 1, "weed", seed=0.8), Hum("aldeana1", 1300, 950, 330, -1, "weed", seed=0.3)]
    def under(pen, t, D):
        r = random.Random(5)
        for k in range(60):
            x = r.uniform(0, W); y = r.uniform(820, 1060)
            pen.line([(x, y), (x + r.uniform(-4, 4), y - r.uniform(14, 30))], (100, 140, 70), 3)
    return SCN("fields_spring", acts, under=under, cam_=(1.15, 1.2, 0.5, 0.7))(t, D)

def vines_care(t, D):   # "y se cuidan las viñas."
    acts = [Hum("pedro", 900, 1000, 380, 1, "hoe", per=1.3)]
    return SCN("vina", acts, cam_=(1.2, 1.25, 0.5, 0.72))(t, D)

def summer_arrive(t, D):   # "Y en verano llega el momento más duro y más importante: la siega."
    def under(pen, t, D):
        for row in range(5): wheat_row(pen, -40, W + 40, 720 + row * 80, 120 + row * 40, t, seed=row + 40, dens=12 - row * 2)
    def over(pen, t, D):
        sun(pen, 1500, 140, 70, col=(255, 240, 190))
        tag(pen, 960, 980, "la siega", pop(t, wt(59, "siega") - S(59) - 0.15), size=64)
    return SCN("fields_summer", [], under=under, over=over, img_fx=lambda img, t, D: heat(img, t, 0.1), cam_=(1.0, 1.08, 0.5, 0.6))(t, D)

def sickle_close(t, D):   # "Con la hoz, bajo un sol abrasador,"
    acts = [Hum("pedro", 760, 1100, 900, 1, "sickle", per=1.0, mouth="line", brow="focused")]
    def under(pen, t, D):
        wheat_row(pen, -40, W + 40, 1080, 500, t, seed=50, dens=14, cut_to=lerp(700, 1100, t / D))
    def over(pen, t, D):
        for k in range(3):   # sweat drops
            u = ((t * 0.8 + k / 3) % 1)
            pen.ellipse(870 + k * 10, 300 + u * 120, 5, 8, fill=(200, 230, 255, int(220 * (1 - u))), outline=None, w=0)
    return SCN("fields_summer", acts, under=under, over=over, img_fx=lambda img, t, D: heat(img, t, 0.12), cam_=(1.0, 1.0, 0.5, 0.5))(t, D)

def family_harvest(t, D):   # "toda la familia trabaja de sol a sol."
    acts = [Hum("pedro", 500, 960, 340, 1, "sickle", seed=0.1), Hum("aldeano1", 850, 970, 340, 1, "sickle", seed=0.6),
            Hum("elvira", 1200, 960, 330, -1, "weed", seed=0.2), Hum("mingo", 1500, 980, 240, -1, "carry_still", item="jar")]
    def under(pen, t, D):
        wheat_row(pen, -40, W + 40, 900, 160, t, seed=60, dens=10, cut_to=700)
        for x in (1000, 1320): sheaf(pen, x, 980, 1.0)
    def over(pen, t, D): sun(pen, 1650, 150, 60, col=(255, 240, 190))
    return SCN("fields_summer", acts, under=under, over=over, img_fx=lambda img, t, D: heat(img, t, 0.1), cam_=(1.05, 1.1, 0.5, 0.64))(t, D)

def era_wide(t, D):   # "Después, en la era, se trilla:"
    def under(pen, t, D):
        r = random.Random(8)
        for k in range(120):   # mies spread on the threshing floor
            a = r.uniform(0, 6.28); rr = r.uniform(0, 0.9)
            x = 960 + math.cos(a) * 700 * rr; y = 880 + math.sin(a) * 150 * rr
            pen.line([(x, y), (x + r.uniform(-30, 30), y + r.uniform(-6, 6))], (226, 196, 120), 4)
    return SCN("era", [Hum("viejo", 1600, 960, 300, -1, "idle")], under=under, cam_=(1.0, 1.06, 0.5, 0.62))(t, D)

def trillo(t, D):   # "los animales arrastran el trillo sobre la mies para separar el grano de la paja."
    v = 140.0; s_m = 1.2; per_m = ANIMALS["mula"]["L"] * 0.32 * s_m / (0.6 * v)
    mx = -100 + v * t
    def under(pen, t, D):
        r = random.Random(8)
        for k in range(140):
            a = r.uniform(0, 6.28); rr = r.uniform(0, 0.9)
            x = 960 + math.cos(a) * 700 * rr; y = 880 + math.sin(a) * 150 * rr
            pen.line([(x, y), (x + r.uniform(-30, 30), y + r.uniform(-6, 6))], (226, 196, 120), 4)
        for k in range(10):   # chaff puffs behind the sledge
            u = ((t * 1.5 + k / 10) % 1)
            pen.ellipse(mx - 340 - u * 120, 900 - u * 60, 20 + u * 30, 14 + u * 20, fill=(236, 220, 170, int(120 * (1 - u))), outline=None, w=0)
    class Team:
        g = 905
        def draw(self, pen, t, D, key=None):
            quad(pen, "mula", mx, 905, s_m, t, 1, True, per_m)
            pen.line([(mx - 100, 905 - 70), (mx - 250, 920)], (110, 80, 54), 5)
            pen.poly([(mx - 420, 930), (mx - 240, 930), (mx - 230, 910), (mx - 430, 910)], fill=(150, 112, 70), outline=OUT, w=3)   # trillo (flint sledge)
            civ(pen, "mingo", pose(hip=(0, 0.75), legs=((0.3, 0.02), (0.28, 0)), armN=(60, 40), mouth="smile", eyes=blink(t)), mx - 340, 912, 220, 1, key="day")
    return SCN("era", [Team()], under=under, cam_=(1.2, 1.25, 0.45, 0.72))(t, D)

def winnow(t, D):   # "Luego se aventa, lanzando todo al aire"
    acts = [Hum("pedro", 760, 980, 380, 1, "winnow", per=1.4)]
    def over(pen, t, D):
        u = ((t % 1.4) / 1.4)
        if u > 0.25:
            k = (u - 0.25) / 0.75
            for j in range(30):
                r = random.Random(j)
                x = 1000 + r.uniform(-60, 60) + k * r.uniform(80, 400); y = 560 - math.sin(math.pi * min(1, k * 1.3)) * 160 + k * r.uniform(0, 260)
                pen.ellipse(x, y, 6, 3, fill=(236, 220, 170, int(230 * (1 - k))), outline=None, w=0)
    return SCN("era", acts, over=over, cam_=(1.4, 1.45, 0.45, 0.76))(t, D)

def chaff_wind(t, D):   # "para que el viento se lleve la paja y el grano caiga limpio."
    img = BG["era"](t); img = cam(img, 2.0, 0.5, 0.75)
    pen = Pen()
    for j in range(80):
        r = random.Random(j); u = ((t * 0.6 + r.random()) % 1)
        if j % 3:   # light chaff drifts away with the wind
            pen.ellipse(700 + u * 1300 + r.uniform(-80, 80), 300 + r.uniform(-120, 120) + math.sin(u * 8 + j) * 30, 10, 4, fill=(236, 222, 176, int(220 * (1 - u))), outline=None, w=0)
        else:       # heavy grain falls straight down
            pen.ellipse(820 + r.uniform(-60, 60), 300 + u * 560, 6, 8, fill=(200, 150, 70), outline=OUT, w=1)
    pen.ellipse(820, 880, 200, 50, fill=(200, 150, 70), outline=OUT, w=3)
    for k in range(4): PL_wind = pen.line([(200 + k * 60, 200 + k * 140), (500 + k * 60, 190 + k * 140)], (255, 255, 255, 120), 4)
    return comp(img, pen)

# ---------------------------------------------------------------- 63–67 harvest / huerto / wine
def granary(t, D):   # "De esa cosecha depende el año entero."
    acts = [Hum("pedro", 700, 1000, 380, 1, "carry", item="sack", per=1.2, stop=980), Hum("elvira", 1350, 1000, 360, -1, "idle", mouth="smile")]
    def under(pen, t, D):
        for k in range(6): sack(pen, 1000 + (k % 3) * 90, 1000 - (k // 3) * 70, 1.5)
        for k in range(3): jar(pen, 1600 + k * 110, 1000, 2.4, col=(170, 110, 70))
    return SCN("despensa", acts, under=under, cam_=(1.25, 1.3, 0.55, 0.72))(t, D)

def good_harvest(t, D):   # "Una buena cosecha significa pan hasta el verano siguiente."
    acts = [Hum("pedro", 640, 1020, 390, 1, "eat", item="bread", hip=0.78), Hum("mingo", 860, 1030, 270, 1, "laugh", pose=dict(hip=(0, 0.78), legs=((0.34, 0), (0.30, 0)))),
            Hum("elvira", 1320, 1020, 380, -1, "eat", item="bread", hip=0.78, seed=2), Hum("sancha", 1110, 1030, 220, -1, "eat", item="bread", hip=0.78, seed=1)]
    def under(pen, t, D):
        pen.poly([(760, 960), (1200, 960), (1200, 980), (760, 980)], fill=(120, 86, 58), outline=OUT, w=2)
        for k in range(3): bread(pen, 860 + k * 120, 948, 1.0, col=(150, 100, 60))
    return SCN("despensa", acts, under=under, img_fx=glow_fx(980, 880, 800, a=0.25), cam_=(1.2, 1.25, 0.5, 0.72))(t, D)

def bad_harvest(t, D):   # "Una mala significa hambre."
    acts = [Hum("elvira", 1000, 1020, 380, -1, "worried", pose=dict(hip=(0, 0.78), legs=((0.34, 0), (0.30, 0)))),
            Hum("sancha", 760, 1030, 220, 1, "idle", brow="sad", mouth="frown", pose=dict(hip=(0, 0.78), legs=((0.34, 0), (0.30, 0))))]
    def under(pen, t, D):
        pen.poly([(820, 970), (940, 970), (920, 990), (840, 990)], fill=(150, 110, 70), outline=OUT, w=2)   # empty bowl
    return SCN("despensa", acts, under=under, dark=0.4, cam_=(1.6, 1.7, 0.47, 0.8),
               img_fx=lambda img, t, D: Image.blend(img, Image.new("RGB", img.size, (60, 70, 90)), 0.2))(t, D)

def huerto_wide(t, D):   # "Además del cereal, casi todas las familias tienen un huerto cerca de casa,"
    acts = [Hum("elvira", 700, 860, 300, 1, "weed"), Hum("sancha", 1000, 870, 200, -1, "carry_still", item="basket")]
    return SCN("huerto", acts, cam_=(1.0, 1.08, 0.5, 0.6))(t, D)

def huerto_labels(t, D):   # "con coles, ajos, cebollas, puerros y habas,"
    img = cam(BG["huerto"](t), 1.4, lerp(0.35, 0.6, ease_io(t / D)), 0.78)
    pen = Pen(); base = S(66, "con coles")
    for i, (w_, x, y) in enumerate((("coles", 300, 560), ("ajos", 650, 680), ("cebollas", 1000, 580), ("puerros", 1350, 700), ("habas", 1640, 600))):
        tag(pen, x, y, w_, pop(t, wt(66, w_) - base - 0.15), size=46)
    return comp(img, pen)

def small_vina(t, D):   # "y, si pueden, una pequeña viña."
    acts = [Hum("aldeana2", 800, 1000, 380, 1, "weed"), Hum("mingo", 1200, 1010, 260, -1, "carry_still", item="basket")]
    return SCN("vina", acts, cam_=(1.15, 1.2, 0.5, 0.72))(t, D)

def wine_water(t, D):   # "El vino no es un lujo: es una bebida diaria, normalmente rebajada con agua."
    img = BG["interior"](t); img = darken(cam(img, 2.2, 0.62, 0.86), 0.1); pen = Pen()
    pen.poly([(200, 1080), (1720, 1080), (1640, 640), (280, 640)], fill=(120, 86, 58), outline=OUT, w=4)
    cup = (960, 860)
    pen.poly([(cup[0] - 110, cup[1] - 200), (cup[0] + 110, cup[1] - 200), (cup[0] + 80, cup[1]), (cup[0] - 80, cup[1])], fill=(176, 110, 70), outline=OUT, w=4)
    lev = ease_io(prog(t, 0.3, D - 0.8))
    col = mix((120, 40, 50), (170, 80, 90), prog(t, D * 0.5, D))
    pen.poly([(cup[0] - 104 + 30 * (1 - lev * 0.8), cup[1] - 20 - 160 * lev), (cup[0] + 104 - 30 * (1 - lev * 0.8), cup[1] - 20 - 160 * lev), (cup[0] + 78, cup[1] - 6), (cup[0] - 78, cup[1] - 6)], fill=col, outline=None)
    a = prog(t, 0.2, D * 0.5); b = prog(t, D * 0.5, D - 0.3)
    if 0 < a < 1: pen.line([(cup[0] - 200, cup[1] - 420), (cup[0] - 20, cup[1] - 220)], (120, 40, 50), 14); jar(pen, cup[0] - 260, cup[1] - 380, 3.0, col=(150, 90, 70))
    if 0 < b < 1: pen.line([(cup[0] + 200, cup[1] - 420), (cup[0] + 20, cup[1] - 220)], (170, 210, 230), 14); jar(pen, cup[0] + 260, cup[1] - 380, 3.0, col=(196, 170, 140))
    img = comp(img, pen); pen = Pen()
    tag(pen, 480, 200, "vino", pop(t, 0.3), size=54); tag(pen, 1440, 200, "+ agua", pop(t, wt(67, "agua") - S(67) - 0.3), size=54)
    return comp(img, pen)

# ---------------------------------------------------------------- 68–73 monte
def monte_wide(t, D):   # "Y luego está el monte."
    return cam(BG["monte"](t), lerp(1.3, 1.05, ease_io(t / D)), 0.5, 0.6)

def monte_common(t, D):   # "Los bosques y pastos que rodean el pueblo suelen ser de uso común, y son vitales."
    acts = [Hum("pastor", 400, 860, 300, 1, "idle"), Ani("perro", 560, 870, 0.9, 1)] + [Ani("oveja", 700 + k * 140, 860 + (k % 3) * 30, 0.9, -1 if k % 2 else 1, head_down=0.4, phase=k * 0.2) for k in range(5)] + \
           [Ani("cerdo", 1500, 900, 1.1, -1, head_down=0.6), Ani("cerdo", 1700, 930, 1.1, 1, head_down=0.5, phase=0.5)]
    return SCN("monte", acts, cam_=(1.08, 1.12, 0.5, 0.64))(t, D)

def firewood(t, D):   # "De allí sale la leña para cocinar y calentarse,"
    acts = [Hum("pedro", 760, 980, 380, 1, "chop", per=1.1), Hum("mingo", 1300, 1000, 260, -1, "carry_still", item="wood")]
    def under(pen, t, D):
        pen.poly([(900, 990), (1100, 990), (1090, 950), (910, 950)], fill=(130, 96, 60), outline=OUT, w=3)
        for k in range(5):
            u = ((t * 0.9 + k / 5) % 1)
            if (t % 1.1) / 1.1 > 0.6: pen.ellipse(1000 + k * 20 + u * 80, 930 - u * 60, 8, 4, fill=(200, 160, 110), outline=None, w=0)
    return SCN("monte", acts, under=under, cam_=(1.3, 1.35, 0.5, 0.74))(t, D)

def log_carry(t, D):   # "la madera para las vigas y los aperos,"
    v = 110
    a = Hum("aldeano1", 400, 980, 350, 1, "walk", per=per_for(350, v), pose=dict(armN=(-160, 160)))
    b = Hum("vecino3", 0, 990, 350, 1, "walk", per=per_for(350, v), phase=0.5, pose=dict(armN=(-160, 160)))
    def over(pen, t, D):
        x1 = 400 + v * t; x0 = 0 + v * t
        pen.line([(x0 - 120, 990 - 350 * 0.86), (x1 + 160, 980 - 350 * 0.86)], (120, 86, 54), 34)
        pen.line([(x0 - 120, 990 - 350 * 0.86), (x1 + 160, 980 - 350 * 0.86)], OUT, 3)
    return SCN("monte", [a, b], over=over, cam_=(1.15, 1.2, 0.45, 0.7))(t, D)

def acorns(t, D):   # "las bellotas con las que engordan los cerdos en otoño"
    acts = [Ani("cerdo", 700 + k * 260, 960 + (k % 2) * 40, 1.6, 1 if k % 2 else -1, head_down=0.7, phase=k * 0.4) for k in range(4)] + \
           [Hum("pastor", 360, 960, 360, 1, "idle", pose=dict(armN=(150, 10)), post=lambda pen, o, t: pen.line([o["handN"], (o["handN"][0] + 150, o["handN"][1] - 200 + math.sin(t * 6) * 40)], (130, 96, 60), 9))]
    def over(pen, t, D):
        for k in range(12):
            u = ((t * 0.9 + k / 12) % 1)
            pen.ellipse(520 + k * 40, 380 + u * 600, 9, 12, fill=(150, 110, 60), outline=OUT, w=1.5)
    return SCN("monte", acts, over=over, cam_=(1.25, 1.3, 0.45, 0.72), img_fx=lambda img, t, D: Image.blend(img, Image.new("RGB", img.size, (210, 140, 80)), 0.12))(t, D)

def sheep_grass(t, D):   # "y la hierba para las ovejas."
    acts = [Ani("oveja", 300 + k * 230, 980 + (k % 3) * 30, 1.4, -1 if k % 2 else 1, head_down=0.5, phase=k * 0.25) for k in range(7)] + [Ani("perro", 1700, 1000, 1.2, -1)]
    return SCN("monte", acts, cam_=(1.2, 1.25, 0.5, 0.74))(t, D)

def regulated(t, D):   # "Pero su uso está muy regulado: quién puede cortar, cuánto y cuándo."
    img = BG["parch"](t); pen = Pen()
    base = S(71)
    for i, (w_, lab) in enumerate((("quién", "¿quién?"), ("cuánto", "¿cuánto?"), ("cuándo", "¿cuándo?"))):
        u = pop(t, wt(71, w_) - base - 0.15); x = 420 + i * 540
        card(pen, x, 520, 380, 420, u)
        if u > 0.5:
            if i == 0: civ(pen, "aldeano1", pose(), x, 660, 260, 1, key="paper")
            if i == 1:
                for k in range(3): pen.line([(x - 100, 560 - k * 50), (x + 100, 550 - k * 50)], (120, 86, 54), 24)
            if i == 2:
                for k in range(4): pen.ellipse(x - 90 + k * 60, 520, 24, 24, fill=[(150, 180, 100), (230, 200, 90), (200, 120, 60), (220, 230, 240)][k], outline=OUT, w=2)
        label(pen, (x, 790), lab, 52, u)
    return comp(img, pen)

def illegal_cut(t, D):   # "El vecino que tala un árbol sin permiso,"
    look = (t % 2.4) > 1.6   # he stops and looks round guiltily
    acts = [Hum("vecino3", 900, 990, 380, -1 if look else 1, "idle" if look else "chop", per=0.9, brow="sad" if look else "angry", eyes="wide" if look else None)]
    return SCN("monte", acts, cam_=(1.3, 1.35, 0.5, 0.74))(t, D)

def fine_shot(t, D):   # "o que mete su ganado donde no debe, puede acabar pagando una multa."
    acts = [Ani("oveja", 500 + k * 150, 980 + (k % 2) * 30, 1.1, 1, head_down=0.5, phase=k * 0.3) for k in range(3)] + \
           [Hum("vecino3", 1100, 990, 360, -1, "worried"), Hum("mayordomo", 1450, 990, 370, -1, "point", brow="angry")]
    def under(pen, t, D):
        for row in range(3): wheat_row(pen, -40, W + 40, 900 + row * 60, 70, t, seed=row + 70, dens=12, col=(140, 170, 90))
    def over(pen, t, D):
        u = pop(t, wt(72, "multa") - S(72, "o que mete") - 0.2)
        if u > 0: coin_stack(pen, 1260, 560, 5, 1.6 * u)
    return SCN("fields_spring", acts, under=under, over=over, cam_=(1.12, 1.18, 0.55, 0.7))(t, D)

def fuero_detail(t, D):   # "Los fueros lo detallan con mucho cuidado."
    img = BG["parch"](t); img = darken(img, 0.15); pen = Pen()
    charter(pen, t, 0.3 + 0.7 * ease_out(prog(t, 0, 2.5)), y=540, h=760, w=1100, rows=14, seal=False)
    k = ease_io(prog(t, 0.3, 2.6))
    x = lerp(560, 1360, (k * 7) % 1); y = 300 + int(k * 7) * 52
    pen.line([(x, y), (x + 120, y - 220)], (230, 220, 200), 6)   # quill
    pen.poly([(x + 120, y - 220), (x + 170, y - 300), (x + 150, y - 200)], fill=(240, 236, 226), outline=OUT, w=2)
    return cam(comp(img, pen), lerp(1.2, 1.3, ease_io(t / D)), 0.5, 0.45)

# ---------------------------------------------------------------- 74–81 women's work
def busy_street(t, D):   # "Mientras tanto, en el pueblo nadie se queda quieto."
    v = 110
    acts = [Hum("aldeana1", -80, 980, 330, 1, "walk_head", per=per_for(330, v)), Hum("mozo", 1900, 990, 330, -1, "carry", item="wood", per=per_for(330, v)),
            Hum("vecina3", 600, 960, 330, 1, "knead"), Hum("herrero", 1200, 960, 360, -1, "hammer"),
            Hum("sancha", 300, 1000, 210, 1, "run", per=0.45, stride=0.42)]
    def under(pen, t, D):
        for k in range(4): hen(pen, 820 + k * 70, 1000 + (k % 2) * 14, 1.2, t, k, d=1 if k % 2 else -1)
        pen.poly([(1250, 960), (1330, 960), (1320, 900), (1260, 900)], fill=(110, 80, 56), outline=OUT, w=2)
        pen.poly([(540, 960), (720, 960), (710, 900), (550, 900)], fill=(130, 96, 64), outline=OUT, w=2)
    return SCN("plaza", acts, under=under, cam_=(1.05, 1.1, 0.5, 0.64))(t, D)

def women_economy(t, D):   # "Las mujeres sostienen buena parte de la economía familiar."
    acts = [Hum("elvira", 600, 990, 370, 1, "spin_walk", per=1.2, stop=600), Hum("vecina3", 960, 1000, 360, 1, "carry_still", item="cheese"),
            Hum("aldeana1", 1320, 1000, 340, -1, "carry_still", item="eggs"), Hum("tejedora", 1600, 1010, 350, -1, "talk")]
    return SCN("street_b", acts, cam_=(1.2, 1.25, 0.55, 0.72))(t, D)

def water_walk(t, D):   # "Van a por agua a la fuente o al río,"
    v = 100
    acts = [Hum("elvira", 1900, 900, 340, -1, "walk_head", per=per_for(340, v)), Hum("aldeana1", 2250, 910, 330, -1, "walk_head", per=per_for(330, v), phase=0.4)]
    return SCN("fuente", acts, cam_=(1.1, 1.15, 0.5, 0.66))(t, D)

def hens_feed(t, D):   # "cuidan de los niños, del huerto, de las gallinas y del cerdo."
    acts = [Hum("elvira", 700, 940, 340, 1, "sow", per=1.2, t0=0, stop=700, stop_act=None), Hum("sancha", 520, 950, 200, 1, "idle", mouth="smile")]
    acts[0].act = "idle"; acts[0].kw["pose"] = dict(armN=(lerp(20, 100, abs(math.sin(t * 2.4))), 20))
    def under(pen, t, D):
        for k in range(7): hen(pen, 900 + k * 90, 950 + (k % 3) * 20, 1.4, t, k, d=-1 if k % 2 else 1)
        fence(pen, 1450, 1900, 960, 90)
        quad(pen, "cerdo", 1680, 960, 1.3, t, -1, walking=False, head_down=0.5)
    def over(pen, t, D): _ = None
    return SCN("huerto", acts, under=under, cam_=(1.2, 1.25, 0.55, 0.7))(t, D)

def milking(t, D):   # "Ordeñan las cabras o las ovejas y hacen queso."
    acts = [Hum("vecina3", 900, 1000, 380, 1, "milk"), Ani("cabra", 1240, 990, 1.7, 1, head_down=0.2)]
    def under(pen, t, D):
        pen.poly([(1050, 1000), (1130, 1000), (1120, 950), (1060, 950)], fill=(170, 130, 90), outline=OUT, w=2)   # bucket
        for k in range(4): pen.ellipse(400 + k * 90, 980, 40, 16, fill=(236, 216, 160), outline=OUT, w=2)    # cheeses on a board
        pen.poly([(340, 990), (700, 990), (700, 1004), (340, 1004)], fill=(120, 86, 56), outline=OUT, w=2)
    return SCN("corral", acts, under=under, cam_=(1.4, 1.45, 0.45, 0.78))(t, D)

def spin_close(t, D):   # "Y hay una tarea que nunca se acaba: hilar."
    img = BG["parch"](t); img = darken(img, 0.25); pen = Pen()
    x, y = 960, 300
    pen.line([(x - 250, y + 300), (x - 160, y - 200)], (140, 100, 60), 14)
    pen.ellipse(x - 150, y - 220, 70, 110, fill=(236, 228, 210), outline=OUT, w=3)
    yy = y + 380 + math.sin(t * 2) * 20
    pen.line([(x - 160, y - 140), (x + 40, yy - 120)], (236, 230, 214), 3)
    pen.line([(x + 40, yy - 140), (x + 40, yy + 140)], (140, 100, 60), 10)
    a = t * 12
    pen.ellipse(x + 40, yy + 60, 40 * abs(math.cos(a)) + 10, 16, fill=(160, 120, 80), outline=OUT, w=2)
    civ(pen, "elvira", pose(handN=(x + 40, yy - 130), handF=(x - 180, y + 160), eyes=blink(t), brow="focused"), x + 420, 1700, 1400, -1, key="paper")
    k = pop(t, wt(78, "hilar") - S(78) - 0.2)
    pen2 = Pen(); tag(pen2, 1500, 150, "hilar", k, size=64)
    return comp(comp(img, pen), pen2)

def spin_door(t, D):   # "Con la rueca y el huso, en cualquier momento libre,"
    acts = [Hum("elvira", 900, 1000, 380, 1, "idle", pose=dict(hip=(0, 0.75), legs=((0.34, 0), (0.30, 0)), armN=(40, 50), armF=(10, 120)),
                post=lambda pen, o, t: spindle(pen, o["handN"], t, 1.0))]
    def under(pen, t, D):
        pen.poly([(780, 1000), (1000, 1000), (1000, 920), (780, 920)], fill=(150, 130, 110), outline=OUT, w=3)   # stone bench
    def over(pen, t, D):
        pen.line([(870, 760), (900, 520)], (140, 100, 60), 7); pen.ellipse(905, 500, 26, 42, fill=(236, 228, 210), outline=OUT, w=2)
    return SCN("street_b", acts, under=under, over=over, cam_=(1.55, 1.6, 0.45, 0.78))(t, D)

def spin_walking(t, D):   # "incluso caminando, las mujeres convierten la lana y el lino en hilo."
    v = 100
    acts = [Hum("elvira", 300, 980, 360, 1, "spin_walk", per=per_for(360, v)), Hum("aldeana2", -50, 990, 350, 1, "spin_walk", per=per_for(350, v), phase=0.4)]
    def over(pen, t, D):
        for a in acts:
            x = a.x + v * t
            pen.line([(x - 0.02 * a.h, 980 - 0.55 * a.h), (x + 0.02 * a.h, 980 - 0.98 * a.h)], (140, 100, 60), 5)
            pen.ellipse(x + 0.025 * a.h, 980 - 0.98 * a.h, 0.035 * a.h, 0.06 * a.h, fill=(236, 228, 210), outline=OUT, w=2)
    return SCN("street_day", acts, under=over, cam_=(1.2, 1.25, 0.45, 0.72))(t, D)

def loom(pen, x, g, s, t):
    pen.poly([(x - 160 * s, g), (x - 140 * s, g), (x - 140 * s, g - 360 * s), (x - 160 * s, g - 360 * s)], fill=(130, 96, 60), outline=OUT, w=2)
    pen.poly([(x + 140 * s, g), (x + 160 * s, g), (x + 160 * s, g - 360 * s), (x + 140 * s, g - 360 * s)], fill=(130, 96, 60), outline=OUT, w=2)
    pen.poly([(x - 140 * s, g - 340 * s), (x + 140 * s, g - 340 * s), (x + 140 * s, g - 140 * s), (x - 140 * s, g - 140 * s)], fill=(200, 160, 110), outline=OUT, w=2)
    for k in range(14): pen.line([(x - 130 * s + k * 20 * s, g - 340 * s), (x - 130 * s + k * 20 * s, g - 140 * s)], (170, 130, 86), 2)
    rows = int((t * 3) % 10)
    for k in range(rows): pen.line([(x - 140 * s, g - 150 * s - k * 18 * s), (x + 140 * s, g - 150 * s - k * 18 * s)], (150, 70, 60), 6 * s)

def weaving(t, D):   # "De ese hilo saldrá la tela de toda la familia."
    acts = [Hum("tejedora", 700, 1000, 380, 1, "knead", per=0.8)]
    return SCN("telar_int", acts, under=lambda pen, t, D: loom(pen, 1000, 1000, 1.2, t), cam_=(1.4, 1.45, 0.45, 0.74), img_fx=glow_fx(900, 600, 800, col=(255, 230, 180), a=0.2, flicker=False))(t, D)

def mending(t, D):   # "Por eso la ropa se remienda una y otra vez, y se hereda."
    acts = [Hum("elvira", 700, 1000, 380, 1, "idle", pose=dict(hip=(0, 0.75), legs=((0.34, 0), (0.30, 0)), handN=(820 + math.sin(t * 6) * 20, 760), handF=(800, 790)), brow="focused"),
            Hum("mingo_patch", 1150, 1010, 270, -1, "idle", mouth="smile")]
    def over(pen, t, D):
        pen.poly([(760, 800), (900, 800), (910, 880), (750, 880)], fill=(186, 146, 76), outline=OUT, w=2)
        pen.line([(820 + math.sin(t * 6) * 20, 760), (830, 800)], (236, 230, 214), 2)
    return SCN("telar_int", acts, over=over, cam_=(1.45, 1.5, 0.45, 0.76), img_fx=glow_fx(900, 600, 800, col=(255, 230, 180), a=0.2, flicker=False))(t, D)

# ---------------------------------------------------------------- 82–88 oven / mill / gossip
def kneading(t, D):   # "Cada pocos días se amasa el pan."
    acts = [Hum("elvira", 820, 1000, 400, 1, "knead")]
    def under(pen, t, D):
        pen.poly([(980, 1000), (1320, 1000), (1300, 900), (1000, 900)], fill=(130, 96, 60), outline=OUT, w=3)   # artesa (kneading trough)
        sq = 1 + 0.08 * math.sin(t * 7)
        pen.ellipse(1150, 895, 110 * sq, 30 / sq, fill=(236, 220, 186), outline=OUT, w=2)
    return SCN("interior", acts, under=under, cam_=(1.45, 1.5, 0.52, 0.74), img_fx=glow_fx(900, 600, 800, col=(255, 230, 180), a=0.2, flicker=False))(t, D)

def no_oven(t, D):   # "Pero cocerlo en casa no siempre es posible."
    acts = [Hum("elvira", 900, 1000, 400, -1, "carry_still", item="bread_basket", brow="sad", mouth="frown")]
    def top(pen, t, D):
        pen.text((1100, 400), "?", F("BOOKOSB.TTF", 120 * pop(t, 0.4)), fill=(110, 70, 50))
    return SCN("interior", acts, top=top, cam_=(1.4, 1.45, 0.47, 0.74))(t, D)

def horno_comun(t, D):   # "En muchos pueblos hay un horno común, del señor o del concejo,"
    v = 100
    acts = [Hum("elvira", -60, 990, 340, 1, "carry", item="bread_basket", per=per_for(340, v), stop=420), Hum("aldeana2", -340, 1000, 330, 1, "carry", item="bread_basket", per=per_for(330, v), stop=180),
            Hum("molinero", 1250, 990, 360, -1, "idle")]
    def under(pen, t, D):
        flame(pen, 660, 860, 70, t, 0.9); flame(pen, 720, 860, 60, t + 1, 0.8)
        smoke(pen, 660, 520, t, seed=6, col=(210, 206, 200), alpha=60)
    return SCN("horno", acts, under=under, img_fx=glow_fx(660, 820, 400, a=0.35), cam_=(1.0, 1.05, 0.5, 0.62))(t, D)

def pay_bread(t, D):   # "y por usarlo hay que pagar, normalmente con una parte del pan."
    acts = [Hum("elvira", 760, 1000, 380, 1, "carry_still", item="bread_basket"), Hum("molinero", 1160, 1000, 380, -1, "give", item="bread", at=0.8)]
    def top(pen, t, D): tag(pen, 960, 160, "una parte del pan", pop(t, 1.2), size=48)
    return SCN("horno", acts, top=top, cam_=(1.5, 1.55, 0.5, 0.76))(t, D)

def to_mill(t, D):   # "Algo parecido ocurre con el molino:"
    v = 90; s_m = 1.0
    per_m = ANIMALS["mula"]["L"] * 0.32 * s_m / (0.6 * v)
    acts = [Hum("pedro", 100, 886, 300, 1, "walk", per=per_for(300, v)), Ani("mula", -150, 890, s_m, 1, walking=True, per=per_m)]
    def over(pen, t, D):
        m = -150 + v * t
        sack(pen, m - 10, 890 - 120 - 6, 0.9)
    return SCN("rio", acts, under=lambda pen, t, D: mill_wheel(pen, 1330, 900, 120, t), over=over, cam_=(1.05, 1.1, 0.45, 0.66))(t, D)

def maquila(t, D):   # "el molinero se queda con una porción de la harina, la maquila, como pago por moler el grano."
    acts = [Hum("molinero", 860, 1000, 400, 1, "idle", pose=dict(handN=(1060, 860 - 40 * abs(math.sin(t * 2)))), mouth="smile"), Hum("pedro", 1400, 1000, 380, -1, "idle", brow="sad")]
    def under(pen, t, D):
        sack(pen, 1150, 1000, 2.2)
        pen.poly([(900, 1000), (1060, 1000), (1060, 920), (900, 920)], fill=(150, 110, 70), outline=OUT, w=3)   # the miller's box
        pen.ellipse(980, 920, 70, 14, fill=(244, 240, 230), outline=OUT, w=2)
    def top(pen, t, D): tag(pen, 960, 160, "maquila", pop(t, wt(85, "maquila") - S(85, "el molinero") - 0.15), size=60)
    return SCN("molino_int", acts, under=under, top=top, cam_=(1.4, 1.45, 0.55, 0.76),
               img_fx=lambda img, t, D: Image.blend(img, Image.new("RGB", img.size, (236, 230, 214)), 0.08))(t, D)

def meeting_oven(t, D):   # "El molino y el horno son también lugares de encuentro."
    acts = [Hum("aldeana1", 300, 1000, 330, 1, "talk"), Hum("vecina3", 470, 1000, 340, -1, "laugh"), Hum("aldeana2", 1250, 1000, 340, 1, "listen"),
            Hum("elvira", 1420, 1000, 340, -1, "talk", seed=1.3)]
    def under(pen, t, D): flame(pen, 660, 860, 70, t, 0.9)
    return SCN("horno", acts, under=under, cam_=(1.08, 1.12, 0.5, 0.66))(t, D)

def gossip(t, D):   # "Allí se esperan turnos, se cuentan noticias,"
    acts = [Hum("vecina3", 760, 1000, 400, 1, "talk"), Hum("aldeana1", 1150, 1000, 380, -1, "listen", mouth="o")]
    return SCN("horno", acts, cam_=(1.55, 1.6, 0.5, 0.76))(t, D)

def gossip_icons(t, D):   # "se habla de bodas, de deudas y de quién ha discutido con quién."
    acts = [Hum("vecina3", 760, 1000, 400, 1, "talk"), Hum("aldeana1", 1150, 1000, 380, -1, "laugh")]
    base = S(87, "de bodas")
    def top(pen, t, D):
        for i, (w_, x) in enumerate((("bodas", 640), ("deudas", 960), ("discutido", 1280))):
            u = pop(t, wt(87, w_) - base - 0.15)
            if u <= 0: continue
            pen.ellipse(x, 230, 110 * u, 90 * u, fill=(250, 244, 230), outline=OUT, w=4)
            pen.poly([(x - 20, 300), (x + 10, 300), (x - 40, 350)], fill=(250, 244, 230), outline=OUT, w=3)
            if i == 0:
                pen.ellipse(x - 20, 230, 30 * u, 30 * u, fill=None, outline=(200, 160, 70), w=8); pen.ellipse(x + 20, 230, 30 * u, 30 * u, fill=None, outline=(200, 160, 70), w=8)
            if i == 1: coin_stack(pen, x, 260, 4, 1.6 * u)
            if i == 2:
                for s_ in (-1, 1): pen.text((x + s_ * 30, 230), "!" if s_ < 0 else "?", F("BOOKOSB.TTF", 70 * u), fill=(170, 50, 40))
    return SCN("horno", acts, top=top, cam_=(1.55, 1.6, 0.5, 0.76))(t, D)

def whisper_chain(t, D):   # "En un mundo sin periódicos, las noticias viajan de boca en boca."
    who = ["aldeano1", "vecina3", "viejo", "aldeana1", "mozo"]
    acts = []
    for i, w_ in enumerate(who):
        talking = (t / D) * 5 >= i and (t / D) * 5 < i + 1
        acts.append(Hum(w_, 300 + i * 330, 1000, 340, 1, "talk" if talking else "listen", mouth="smile"))
    def top(pen, t, D):
        k = (t / D) * 5; i = int(k)
        if i < 4:
            u = k - i; x = 300 + i * 330 + 60 + u * 270
            pen.ellipse(x, 640 - math.sin(math.pi * u) * 80, 26, 20, fill=(250, 244, 230), outline=OUT, w=3)
    return SCN("plaza", acts, top=top, cam_=(1.15, 1.2, 0.5, 0.72))(t, D)

# ---------------------------------------------------------------- 89–94 children / crafts
def no_school(t, D):   # "Los niños no van a la escuela."
    acts = [Hum("mingo", 760, 980, 280, 1, "idle", pose=dict(armN=(40, 10)), post=lambda pen, o, t: pen.line([o["handN"], (o["handN"][0] + 40, o["handN"][1] + 120)], (130, 96, 60), 6)),
            Ani("oveja", 1000, 990, 1.2, 1, head_down=0.4), Ani("oveja", 1200, 1010, 1.2, -1, head_down=0.5, phase=0.5)]
    return SCN("fields_spring", acts, cam_=(1.3, 1.35, 0.48, 0.74))(t, D)

def only_cleric(t, D):   # "Casi nadie en el pueblo sabe leer, salvo el clérigo."
    acts = [Hum("clerigo", 700, 1000, 380, 1, "read"), Hum("aldeano2", 1150, 1000, 370, -1, "listen", mouth="o"), Hum("mingo", 1350, 1010, 260, -1, "listen")]
    return SCN("church_1200", acts, cam_=(1.3, 1.35, 0.45, 0.74))(t, D)

def herding(t, D):   # "Desde muy pequeños ayudan: cuidan del ganado,"
    v = 90
    acts = [Hum("mingo", 200, 1000, 260, 1, "walk", per=per_for(260, v, 0.34), stride=0.34)] + \
           [Ani("cabra", 500 + k * 160, 990 + (k % 2) * 30, 1.1, 1, walking=True, per=ANIMALS["cabra"]["L"] * 0.32 * 1.1 / (0.6 * v), phase=k * 0.3) for k in range(4)]
    return SCN("monte", acts, cam_=(1.1, 1.15, 0.45, 0.7))(t, D)

def scare_birds(t, D):   # "espantan a los pájaros de los sembrados,"
    v = 100
    acts = [Hum("sancha", 760, 990, 230, 1, "scare"),
            Hum("mingo", -200, 1040, 270, 1, "carry", item="wood", per=per_for(270, v, 0.32), stride=0.32, t0=wt(91, "recogen") - S(91, "espantan") - 1.0)]
    def under(pen, t, D):
        for row in range(3): wheat_row(pen, -40, W + 40, 900 + row * 60, 100, t, seed=row + 80, dens=12, col=(150, 176, 96))
    def over(pen, t, D):
        for k in range(8):
            u = prog(t, 0.2 + k * 0.08, 2.0 + k * 0.08)
            bird(pen, 1100 + k * 50 + u * 700, 800 - k * 20 - u * 600, 1.6, t, k)
    return SCN("fields_spring", acts, under=under, over=over, cam_=(1.25, 1.3, 0.5, 0.72))(t, D)

def gather_wood(t, D):   # "recogen leña."
    v = 100
    acts = [Hum("mingo", 300, 1000, 270, 1, "carry", item="wood", per=per_for(270, v, 0.32), stride=0.32)]
    return SCN("monte", acts, cam_=(1.4, 1.45, 0.4, 0.76))(t, D)

def learn_trade(t, D):   # "Aprenden el oficio de sus padres trabajando a su lado."
    acts = [Hum("pedro", 700, 980, 380, 1, "hoe", per=1.3), Hum("mingo", 1050, 990, 270, 1, "hoe", per=1.3, seed=0.2)]
    return SCN("fields_spring", acts, cam_=(1.3, 1.35, 0.48, 0.74))(t, D)

def forge_close(t, D): return forge(t, D, close=True)

def forge(t, D, close=False):   # "el herrero, que arregla las rejas del arado, las hoces y las herraduras;"
    acts = [Hum("herrero", 640, 900, 420, 1, "hammer", per=0.7)]
    def under(pen, t, D):
        flame(pen, 1400, 600, 120, t, 1.0)
    def over(pen, t, D):
        u = (t % 0.7) / 0.7
        if u > 0.68 or u < 0.05: sparks(pen, 800, 700, t * 3, n=18, seed=int(t / 0.7), spread=120, rise=200)
        pen.poly([(760, 704), (860, 700), (850, 690), (770, 694)], fill=mix((200, 80, 40), (255, 200, 120), 0.5 + 0.5 * math.sin(t * 5)), outline=OUT, w=2)
    def top(pen, t, D):
        base = S(93, "las hoces") if close else S(93)
        words = (("hoces", 760), ("herraduras", 1160)) if close else (("herrero", 760), ("rejas", 1160))
        for i, (w_, x) in enumerate(words):
            tag(pen, x, 150, w_, pop(t, max(0.1, wt(93, w_) - base - 0.15)), size=46)
    cm = (1.9, 2.0, 0.42, 0.62) if close else (1.1, 1.15, 0.5, 0.6)
    return SCN("forge", acts, under=under, over=over, top=top, img_fx=glow_fx(1400, 560, 700, a=0.4), cam_=cm)(t, D)

def carpenter_weaver(t, D):   # "el carpintero; quizá un tejedor."
    acts = [Hum("carpintero", 500, 1000, 380, 1, "chop", per=1.0, keep_who=True), Hum("tejedor", 1300, 1000, 370, 1, "knead", per=0.8, keep_who=True)]
    def under(pen, t, D):
        pen.poly([(620, 990), (1000, 990), (1000, 950), (620, 950)], fill=(170, 130, 86), outline=OUT, w=3)
        loom(pen, 1580, 1000, 1.0, t)
    def top(pen, t, D):
        tag(pen, 600, 170, "carpintero", pop(t, 0.1), size=44); tag(pen, 1450, 170, "tejedor", pop(t, wt(93, "tejedor") - S(93, "el carpintero") - 0.15), size=44)
    return SCN("street_b", acts, under=under, top=top, cam_=(1.1, 1.15, 0.5, 0.72))(t, D)

def smith_to_field(t, D):   # "Pero casi todos ellos son también campesinos, y trabajan en su oficio cuando el campo se lo permite."
    v = 120
    acts = [Hum("herrero", -60, 960, 360, 1, "walk", per=per_for(360, v), pose=dict(armN=(-150, 150)),
                post=lambda pen, o, t: hoe(pen, (o["handN"][0] - 70, o["handN"][1] + 30), (o["handN"][0] + 80, o["handN"][1] - 110), 0.9)),
            Hum("aldeano2", -380, 970, 360, 1, "walk", per=per_for(360, v), phase=0.5)]
    return SCN("fields_spring", acts, cam_=(1.15, 1.2, 0.42, 0.68))(t, D)

def smith_hoeing(t, D):   # "y trabajan en su oficio cuando el campo se lo permite."
    acts = [Hum("herrero", 800, 990, 380, 1, "hoe", per=1.2), Hum("aldeano2", 1250, 1000, 370, 1, "hoe", per=1.25, seed=0.4)]
    return SCN("fields_spring", acts, cam_=(1.3, 1.35, 0.5, 0.74))(t, D)

SHOTS = [
    (S(49), to_fields, ("day", "dust")),
    (S(49, "trigo"), wheat_wide, ("day", None)),
    (S(50), three_cereals, ("paper", None)),
    (S(51), bread_base, ("paper", None)),
    (S(51, "cada parcela"), ano_y_vez, ("day", None)),
    (S(51, "en barbecho"), parcels, ("paper", None)),
    (S(52), barbecho, ("day", None)),
    (S(53), manure, ("day", None)),
    (S(55), autumn_sow, ("warm", "dust")),
    (S(55, "a veces"), plow_insert, ("paper", None)),
    (S(56), oxen_plow, ("warm", "dust")),
    (S(57), soil_section, ("paper", None)),
    (S(58), oxen_plow_back, ("warm", "dust")),
    (S(58, "y se cuidan"), weeding, ("day", None)),
    (S(59), vines_care, ("day", None)),
    (S(60), summer_arrive, ("day", None)),
    (S(60, "toda la familia"), sickle_close, ("day", None)),
    (S(61), family_harvest, ("day", "dust")),
    (S(61, "los animales"), era_wide, ("day", None)),
    (S(62), trillo, ("day", "dust")),
    (S(62, "para que"), winnow, ("day", "dust")),
    (S(63), chaff_wind, ("day", None)),
    (S(64), granary, ("warm", "dust")),
    (S(65), good_harvest, ("warm", "dust")),
    (S(66), bad_harvest, ("night", None)),
    (S(66, "con coles"), huerto_wide, ("day", None)),
    (S(66, "y, si pueden"), huerto_labels, ("day", None)),
    (S(67), small_vina, ("day", None)),
    (S(68), wine_water, ("warm", None)),
    (S(69), monte_wide, ("day", None)),
    (S(70), monte_common, ("day", None)),
    (S(70, "la madera"), firewood, ("day", None)),
    (S(70, "las bellotas"), log_carry, ("day", None)),
    (S(70, "y la hierba"), acorns, ("warm", None)),
    (S(71), sheep_grass, ("day", None)),
    (S(72), regulated, ("paper", None)),
    (S(72, "o que mete"), illegal_cut, ("day", None)),
    (S(73), fine_shot, ("day", None)),
    (S(74), fuero_detail, ("paper", None)),
    (S(75), busy_street, ("day", "dust")),
    (S(76), women_economy, ("day", None)),
    (S(76, "cuidan"), water_walk, ("day", None)),
    (S(77), hens_feed, ("day", None)),
    (S(78), milking, ("day", None)),
    (S(79), spin_close, ("warm", None)),
    (S(79, "incluso caminando"), spin_door, ("day", None)),
    (S(80), spin_walking, ("day", None)),
    (S(81), weaving, ("warm", "dust")),
    (S(82), mending, ("warm", "dust")),
    (S(83), kneading, ("warm", "dust")),
    (S(84), no_oven, ("warm", None)),
    (S(84, "y por usarlo"), horno_comun, ("day", None)),
    (S(85), pay_bread, ("day", None)),
    (S(85, "el molinero"), to_mill, ("day", None)),
    (S(86), maquila, ("warm", "dust")),
    (S(87), meeting_oven, ("day", None)),
    (S(87, "de bodas"), gossip, ("day", None)),
    (S(88), gossip_icons, ("day", None)),
    (S(89), whisper_chain, ("day", None)),
    (S(90), no_school, ("day", None)),
    (S(91), only_cleric, ("day", None)),
    (S(91, "espantan"), herding, ("day", None)),
    (S(92), scare_birds, ("day", None)),
    (S(93), learn_trade, ("day", None)),
    (S(93, "las hoces"), forge, ("warm", "embers")),
    (S(93, "el carpintero"), forge_close, ("warm", "embers")),
    (S(94), carpenter_weaver, ("day", None)),
    (S(94, "y trabajan"), smith_to_field, ("day", None)),
    (S(95), smith_hoeing, ("day", None)),
]
