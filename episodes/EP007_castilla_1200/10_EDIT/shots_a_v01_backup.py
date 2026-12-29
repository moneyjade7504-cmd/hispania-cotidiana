# -*- coding: utf-8 -*-
"""EP007 shots, part A — script lines 18 (suscríbete) … 47 (Hay mucho que hacer)."""
import math, random
from stage import *
from b01 import wt, L0, KINGDOMS, ANDALUS, _kingdom_layers, giralda, dashed
H_ = Hum; A_ = Ani

def S(n, w=None, occ=1, off=-0.12):
    return (b01.wt(n, w, occ) + off) if w else b01.L0(n)

# ---------------------------------------------------------------- 18–19
def bell_shot(t, D):   # "suscríbete y activa la campanita" — the bells of the espadaña swing
    img = plate("church_1200", lambda: church_close_plate(False))
    pen = Pen(); pal = PAL["day"]
    sw = math.sin(t * 4.2) * ease_out(prog(t, 0.6, 1.2))
    church(pen, 420, 860, 1.25, pal, bell=sw, lw=3.6)
    img = comp(img, pen)
    img = cam(img, 2.3, 0.33, 0.32)
    pen = Pen()
    k = pop(t, 0.2)
    if k > 0:
        cx, cy = 1460, 560
        pen.poly([(cx - 220 * k, cy - 54 * k), (cx + 220 * k, cy - 54 * k), (cx + 220 * k, cy + 54 * k), (cx - 220 * k, cy + 54 * k)], fill=(176, 50, 40), outline=OUT, w=4)
        pen.text((cx, cy), "SUSCRÍBETE", F("BOOKOSB.TTF", 54 * k), fill=(250, 240, 226))
        pc = pop(t, 0.9)
        if pc > 0:   # the button is pressed
            pen.poly([(cx - 220, cy - 54), (cx + 220, cy - 54), (cx + 220, cy + 54), (cx - 220, cy + 54)], fill=(110, 100, 96), outline=OUT, w=4)
            pen.text((cx, cy), "SUSCRITO", F("BOOKOSB.TTF", 54), fill=(240, 236, 226))
        u = pop(t, 1.4)
        if u > 0:   # little bell icon rings
            bx, by = cx, cy + 150; a = math.sin(t * 16) * 18 * (1 - prog(t, 2.2, 3.0))
            r_ = math.radians(a)
            R = lambda px, py: (bx + px * math.cos(r_) - py * math.sin(r_), by + px * math.sin(r_) + py * math.cos(r_))
            pen.poly([R(-34 * u, 30 * u), R(34 * u, 30 * u), R(26 * u, -10 * u), R(0, -34 * u), R(-26 * u, -10 * u)], fill=(220, 180, 70), outline=OUT, w=4)
            pen.ellipse(*R(0, 38 * u), 8 * u, 8 * u, fill=(220, 180, 70), outline=OUT, w=3)
    return comp(img, pen)

def back_to_1200(t, D):   # "Y ahora sí, volvamos al año 1200." — page turns, the village at dawn
    a = BG["hill_dawn"](t)
    pen = Pen(); stamp(pen, 960, 150, ["Año 1200"], prog(t, 0.6, 1.2), size=64)
    img = comp(cam(a, lerp(1.35, 1.2, ease_io(t / D)), 0.5, 0.62), pen)
    k = 1 - ease_out(prog(t, 0.0, 0.6))
    if k > 0: img = Image.blend(img.filter(ImageFilter.BoxBlur(k * 24)), Image.new("RGB", img.size, (240, 226, 196)), k * 0.6)
    return img

# ---------------------------------------------------------------- 20–25
def king_shot(t, D):   # "En Castilla reina Alfonso octavo."
    img = BG["parch"](t); pen = Pen()
    miniature(pen, "rey", 560, 380, 250, 340, prog(t, 0.0, 0.5))
    img = cam(comp(img, pen), lerp(1.75, 1.85, ease_io(t / D)), 0.36, 0.5)
    pen = Pen()
    label(pen, (1420, 480), "Alfonso VIII", 84, prog(t, 0.4, 0.9))
    label(pen, (1420, 580), "rey de Castilla (1158–1214)", 40, prog(t, 0.7, 1.2), col=(110, 70, 50))
    return comp(img, pen)

def alarcos_shot(t, D):   # "Hace apenas cinco años, en 1195… derrota en Alarcos"
    img = BG["map"](t).convert("RGBA"); L = _kingdom_layers()
    lay = L["Castilla"].copy(); img.alpha_composite(lay)
    lay = L["Al-Ándalus"].copy(); img.alpha_composite(lay)
    pen = Pen()
    x, y = MP(-3.97, 38.94)
    u = pop(t, 0.8)
    if u > 0:   # crossed swords marker
        for s_ in (-1, 1):
            pen.line([(x - 40 * s_ * u, y - 40 * u), (x + 40 * s_ * u, y + 40 * u)], (60, 50, 50), 9)
            pen.line([(x - 26 * s_ * u - 10 * s_, y - 20 * u), (x - 26 * s_ * u + 10 * s_, y - 30 * u)], (60, 50, 50), 7)
        label(pen, (x - 30, y - 80), "Alarcos, 1195", 44, prog(t, 1.0, 1.5), col=(150, 40, 34))
    for k in range(3):   # Almohad push northwards
        a0 = MP(-5.6 + k * 1.4, 37.2); a1 = MP(-5.2 + k * 1.3, 38.5)
        e = ease_out(prog(t, 1.6 + k * 0.2, 2.6 + k * 0.2))
        if e > 0:
            p1 = (lerp(a0[0], a1[0], e), lerp(a0[1], a1[1], e))
            pen.line([a0, p1], (40, 110, 80), 12)
            pen.poly([(p1[0] - 18, p1[1] + 10), (p1[0] + 18, p1[1] + 10), (p1[0], p1[1] - 22)], fill=(40, 110, 80), outline=None)
    img.alpha_composite(pen.result())
    return cam(img.convert("RGB"), lerp(1.5, 1.7, ease_io(t / D)), 0.47, 0.64)

def frontier_shot(t, D):   # "y la frontera del sur sigue siendo un lugar peligroso."
    f = SCN("frontier", [Hum("pastor", 500, 900, 300, 1, "worried", key="dusk"),
                         Ani("oveja", 300, 910, 0.9, 1, phase=0.2), Ani("oveja", 180, 930, 0.9, 1, phase=0.5), Ani("oveja", 700, 940, 0.8, -1)],
            over=lambda pen, t, D: [bird(pen, 1100 + t * 40 + k * 60, 300 - k * 20, 1.2, t, k) for k in range(3)],
            cam_=(1.05, 1.15, 0.45, 0.6), key="dusk")
    return f(t, D)

def timeline_shot(t, D):   # "Todavía faltan doce años para la batalla de Las Navas de Tolosa."
    img = BG["parch"](t); pen = Pen()
    x0, x1, y = 260, 1660, 560
    yr = lambda Y: lerp(x0, x1, (Y - 1190) / (1216 - 1190))
    pen.line([(x0, y), (lerp(x0, x1, ease_out(prog(t, 0, 0.8))), y)], OUT, 8)
    for Y in range(1190, 1217, 2): pen.line([(yr(Y), y - 10), (yr(Y), y + 10)], OUT, 3)
    for Y, lab, at, col in ((1195, "Alarcos\n1195", 0.3, (150, 40, 34)), (1200, "nuestro día\n1200", 0.6, (60, 90, 60)), (1212, "Las Navas\nde Tolosa · 1212", 1.4, (60, 60, 120))):
        u = pop(t, at)
        if u <= 0: continue
        pen.ellipse(yr(Y), y, 26 * u, 26 * u, fill=col, outline=OUT, w=4)
        for i, l in enumerate(lab.split("\n")):
            pen.text((yr(Y), y - 190 + i * 76 if Y != 1200 else y + 90 + i * 70), l, F("BOOKOSB.TTF", 64 if i == 0 else 46), fill=col, alpha=255 * clamp(u))
    k = ease_io(prog(t, 1.4, 3.0))
    if k > 0:   # "12 años" bracket
        pen.line([(yr(1200), y + 260), (lerp(yr(1200), yr(1212), k), y + 260)], (60, 60, 120), 7)
        pen.text(((yr(1200) + yr(1212)) / 2, y + 320), "12 años", F("BOOKOSBI.TTF", 60), fill=(60, 60, 120), alpha=255 * k)
    return comp(img, pen)

def meseta_shot(t, D):   # "Nuestro pueblo está en la meseta, entre el Duero y la sierra."
    img = BG["map"](t).convert("RGBA"); pen = Pen()
    x, y = MP(-3.9, 41.25)
    label(pen, MP(-4.6, 41.95), "Duero", 40, prog(t, 0.3, 0.8), col=(50, 90, 120))
    label(pen, MP(-4.4, 40.15), "sierra", 40, prog(t, 1.0, 1.5), col=(110, 80, 60))
    u = pop(t, 1.6)
    if u > 0:
        pen.ellipse(x, y - 40 * u, 30 * u, 30 * u, fill=(176, 50, 40), outline=OUT, w=4)
        pen.poly([(x - 18 * u, y - 30 * u), (x + 18 * u, y - 30 * u), (x, y)], fill=(176, 50, 40), outline=OUT, w=3)
        label(pen, (x + 190, y - 30), "nuestro pueblo", 36, prog(t, 1.8, 2.3))
    img.alpha_composite(pen.result())
    return cam(img.convert("RGB"), lerp(2.0, 2.3, ease_io(t / D)), 0.52, 0.38)

def settlers_shot(t, D):   # "Es una tierra repoblada en los siglos anteriores"
    acts = [Hum("aldeano2", 520, 960, 360, 1, "walk", per=1.1), Ani("mula", 260, 970, 1.3, 1, walking=True),
            Hum("aldeana2", 40, 980, 340, 1, "carry", item="pot"), Hum("mingo", -120, 990, 240, 1, "walk", per=0.75)]
    # make the mule walk at the man's speed
    v = walk_speed(360, 1.1); acts[1].per = ANIMALS["mula"]["L"] * 0.32 * 1.3 / (0.6 * v)
    acts[2].kw["per"] = 0.30 * 340 / (0.6 * v); acts[3].kw["per"] = 0.30 * 240 / (0.6 * v)
    def over(pen, t, D):
        m = acts[1].pos(t)[0]
        sack(pen, m - 20, 970 - 1.3 * 120 - 10, 1.1); sack(pen, m + 30, 970 - 1.3 * 120 - 6, 0.9)
    return SCN("fields_fallow", acts, over=over, cam_=(1.3, 1.36, 0.42, 0.7))(t, D)

def lords_offer(t, D):   # "reyes y señores ofrecían tierras y privilegios a quien quisiera venir a vivir aquí."
    acts = [Hum("mayordomo", 1300, 960, 380, -1, "point", key="day"), Hum("aldeano2", 700, 970, 360, 1, "listen", mouth="smile"),
            Hum("aldeana2", 540, 980, 340, 1, "listen")]
    def under(pen, t, D):
        for k in range(4):   # boundary stakes appear
            u = pop(t, 1.0 + k * 0.35)
            if u > 0:
                x = 820 + k * 150
                pen.poly([(x - 6, 900), (x + 6, 900), (x + 6, 900 - 70 * u), (x, 900 - 80 * u), (x - 6, 900 - 70 * u)], fill=(150, 110, 70), outline=OUT, w=2)
    def over(pen, t, D):
        u = pop(t, 0.3); o = (1300 - 380 * 0.3, 960 - 380 * 0.55)
        if u > 0:
            pen.poly([(o[0] - 60 * u, o[1] - 40 * u), (o[0] + 10 * u, o[1] - 40 * u), (o[0] + 10 * u, o[1] + 40 * u), (o[0] - 60 * u, o[1] + 40 * u)], fill=(238, 226, 196), outline=OUT, w=2)
            pen.ellipse(o[0] - 25 * u, o[1] + 46 * u, 12 * u, 12 * u, fill=(170, 40, 40), outline=OUT, w=2)
    return SCN("fields_fallow", acts, under=under, over=over, cam_=(1.12, 1.16, 0.55, 0.62))(t, D)

def charter(pen, t, u, x=960, y=540, w=880, h=640, rows=10, seal=True):
    if u <= 0: return
    hh = h * ease_out(u)
    pen.poly([(x - w / 2, y - hh / 2), (x + w / 2, y - hh / 2), (x + w / 2, y + hh / 2), (x - w / 2, y + hh / 2)], fill=(238, 226, 192), outline=OUT, w=4)
    for k in range(rows):
        yy = y - hh / 2 + 120 + k * (hh - 200) / rows
        if yy < y + hh / 2 - 60:
            pen.line([(x - w / 2 + 70, yy), (x - w / 2 + 70 + (w - 140) * clamp((u - 0.3) * 3 - k * 0.15), yy)], (110, 80, 60), 4)
    if seal and u > 0.8:
        pen.line([(x, y + hh / 2), (x, y + hh / 2 + 70)], (170, 40, 40), 5)
        pen.ellipse(x, y + hh / 2 + 100, 46, 46, fill=(170, 40, 40), outline=OUT, w=4)
        pen.ellipse(x, y + hh / 2 + 100, 26, 26, fill=None, outline=(120, 30, 30), w=3)

def fuero_shot(t, D):   # "Por eso muchos pueblos y villas castellanas tienen un fuero,"
    img = BG["parch"](t); img = darken(img, 0.25); pen = Pen()
    charter(pen, t, ease_out(prog(t, 0, 1.2)), y=480, h=600)
    label(pen, (960, 230), "FUERO", 84, prog(t, wt(25, "fuero") - S(25) - 0.2, wt(25, "fuero") - S(25) + 0.3), col=(140, 40, 34))
    return cam(comp(img, pen), lerp(1.0, 1.08, ease_io(t / D)), 0.5, 0.5)

def fuero_icons(t, D):   # "…carta de derechos y obligaciones que dice cómo se reparte la tierra,"
    img = BG["parch"](t); img = darken(img, 0.2); pen = Pen()
    charter(pen, t, 1.0, x=560, y=520, w=640, h=700)
    u = pop(t, 0.5)
    if u > 0:   # land divided into plots
        for i in range(3):
            for j in range(3):
                c = [(200, 176, 110), (150, 170, 100), (176, 140, 96)][(i + j) % 3]
                x0 = 1150 + i * 180 * u; y0 = 360 + j * 130 * u
                pen.poly([(x0, y0), (x0 + 170 * u, y0), (x0 + 170 * u, y0 + 120 * u), (x0, y0 + 120 * u)], fill=c, outline=OUT, w=3)
    return comp(img, pen)

def fuero_reading(t, D):   # "qué multas se pagan y quién manda." — the fuero is read out to the vecinos
    acts = [Hum("clerigo", 760, 960, 370, 1, "read"), Hum("aldeano1", 1100, 970, 360, -1, "listen"), Hum("aldeana1", 1260, 975, 340, -1, "listen"),
            Hum("viejo", 1420, 980, 330, -1, "listen"), Hum("vecino3", 1560, 990, 350, -1, "listen", mouth="frown", brow="sad")]
    def over(pen, t, D):
        u = pop(t, wt(25, "multas") - (b01.wt(25, "que dice") - 0.1) - 0.1)
        if u > 0: coin_stack(pen, 1300, 640, 4, 1.4 * u)
    return SCN("portico", acts, over=over, cam_=(1.25, 1.3, 0.6, 0.66))(t, D)

# ---------------------------------------------------------------- 26–32
def pueblo_wide(t, D):   # "¿Y cómo es el pueblo? Pequeño."
    img = BG["hill_day"](t)
    return cam(img, lerp(1.6, 1.15, ease_io(t / D)), 0.47, 0.72)

def families_shot(t, D):   # "Quizá unas cuantas decenas de familias."
    acts = [Hum("aldeana1", 300, 960, 330, 1, "talk"), Hum("vecina3", 430, 965, 340, -1, "listen", mouth="smile"), Hum("sancha", 560, 980, 210, -1, "idle"),
            Hum("aldeano2", 1320, 960, 360, 1, "idle"), Hum("mozo", 1460, 970, 330, -1, "laugh"), Hum("viejo", 980, 1000, 320, 1, "walk", per=1.4, stride=0.22),
            Ani("perro", 1680, 1000, 1.0, -1)]
    def under(pen, t, D):
        for k in range(5): hen(pen, 760 + k * 70, 1010 + (k % 2) * 16, 1.2, t, k, d=1 if k % 2 else -1)
    return SCN("street_day", acts, under=under, cam_=(1.05, 1.1, 0.5, 0.62))(t, D)

def church_center(t, D):   # "En el centro, la iglesia románica de piedra…"
    img = BG["church_1200"](t)
    return cam(img, lerp(1.6, 1.25, ease_io(t / D)), 0.32, lerp(0.42, 0.55, ease_io(t / D)))

def corrales(t, D):   # "Alrededor, casas bajas, corrales,"
    acts = [Ani("oveja", 900, 990, 1.2, 1, head_down=0.4), Ani("oveja", 1080, 1010, 1.2, -1, head_down=0.3, phase=0.3), Ani("cabra", 1250, 1000, 1.2, 1),
            Hum("pastor", 600, 1000, 340, 1, "idle")]
    def under(pen, t, D):
        fence(pen, 760, 1500, 960, 90)
    def over(pen, t, D):
        fence(pen, 740, 1520, 1060, 100)
    return SCN("street_day", acts, under=under, over=over, cam_=(1.2, 1.25, 0.55, 0.7))(t, D)

def huertos_eras(t, D):   # "huertos y eras."
    acts = [Hum("aldeana2", 700, 900, 330, 1, "weed"), Hum("sancha", 980, 910, 210, -1, "idle", mouth="smile")]
    return SCN("huerto", acts, cam_=(1.1, 1.18, 0.5, 0.6))(t, D)

def cereal_vinas(t, D):   # "Más allá, los campos de cereal, las viñas,"
    def under(pen, t, D):
        for row in range(4):
            wheat_row(pen, -40, W + 40, 760 + row * 90, 120 + row * 30, t, seed=row, dens=10 - row * 2)
    return SCN("fields_summer", [], under=under, cam_=(1.0, 1.08, 0.5, 0.6))(t, D)

def rio_molino(t, D):   # "el monte y el río, con su molino."
    acts = [Hum("molinero", 700, 884, 300, 1, "idle", mouth="smile")]
    return SCN("rio", acts, under=lambda pen, t, D: mill_wheel(pen, 1330, 900, 120, t), cam_=(1.1, 1.18, 0.55, 0.66))(t, D)

def paisaje_goods(t, D):   # "Casi todo lo que se come, se viste y se usa sale de este paisaje."
    img = cam(BG["hill_day"](t), 1.15, 0.5, 0.6)
    pen = Pen()
    items = [("bread", 360), ("wool", 640), ("wood", 920), ("jar", 1200), ("cheese", 1480)]
    for i, (k, x) in enumerate(items):
        u = pop(t, 0.3 + i * 0.4)
        if u <= 0: continue
        y = 300
        pen.ellipse(x, y, 90 * u, 90 * u, fill=(244, 234, 210, 230), outline=OUT, w=4)
        s = 1.6 * u
        if k == "bread": bread(pen, x, y + 10, s, col=(150, 104, 62))
        if k == "wool": pen.ellipse(x, y, 50 * s, 34 * s, fill=(236, 230, 214), outline=OUT, w=2)
        if k == "wood":
            for j in range(3): pen.line([(x - 50 * s, y - 14 * s + j * 14 * s), (x + 50 * s, y - 20 * s + j * 14 * s)], (120, 86, 54), 12 * s)
        if k == "jar": jar(pen, x, y + 40 * s, s * 1.1, col=(150, 90, 70))
        if k == "cheese": pen.poly([(x - 50 * s, y + 20 * s), (x + 50 * s, y + 20 * s), (x + 34 * s, y - 24 * s), (x - 40 * s, y - 20 * s)], fill=(236, 214, 150), outline=OUT, w=2)
    return comp(img, pen)

# ---------------------------------------------------------------- 33–34 time of day
def no_clock(t, D):   # "La jornada no la marca un reloj."
    img = BG["parch"](t); pen = Pen()
    u = pop(t, 0.1); cx, cy = 960, 520
    if u > 0:
        pen.ellipse(cx, cy, 200 * u, 200 * u, fill=(244, 238, 222), outline=OUT, w=8)
        for k in range(12):
            a = k * math.pi / 6
            pen.line([(cx + math.cos(a) * 170 * u, cy + math.sin(a) * 170 * u), (cx + math.cos(a) * 190 * u, cy + math.sin(a) * 190 * u)], OUT, 5)
        a = t * 3; pen.line([(cx, cy), (cx + math.cos(a) * 140 * u, cy + math.sin(a) * 140 * u)], OUT, 8)
        pen.line([(cx, cy), (cx + math.cos(a / 12) * 90 * u, cy + math.sin(a / 12) * 90 * u)], OUT, 10)
    cross_out(pen, cx, cy, 240, prog(t, 0.9, 1.4))
    return comp(img, pen)

def sunrise_church(t, D):   # "La marcan el sol,"
    u = ease_io(t / D)
    img = vgrad(W, H, mix((70, 80, 120), (150, 170, 200), u), mix((230, 160, 120), (240, 210, 170), u), 1.3)
    pen = Pen(); sun(pen, 1300, lerp(760, 520, u), 70, col=(255, 220, 150)); img = comp(img, pen)
    img = img.convert("RGBA"); img.alpha_composite(plate("hill_dawn_A", lambda: hill_plate("dawn"))); img = img.convert("RGB")
    img = cam(glow(img, 1300, 600, 700, col=(255, 200, 140), a=0.3 * u), 1.2, 0.55, 0.6)
    pen = Pen(); fence(pen, -20, 900, 1060, 120, col=(110, 80, 54))
    crow = ease_out(prog(t, wt(34, "gallo") - S(34) - 0.4, wt(34, "gallo") - S(34)))
    beak = rooster(pen, 520, 948, 2.0, t, crow=crow, d=1)
    if crow > 0.3:
        for k in range(3):
            uu = ((t * 1.6 + k / 3) % 1.0)
            pen.ellipse(beak[0] + 30 + uu * 200, beak[1] - 10, 16 + uu * 80, 16 + uu * 80, fill=None, outline=(255, 250, 230, int(160 * (1 - uu))), w=4)
    return comp(img, pen)

def rooster_roof(t, D):   # "el canto del gallo"
    img = BG["street_day"](t); img = Image.blend(img, Image.new("RGB", img.size, (250, 200, 150)), 0.15)
    pen = Pen(); crow = ease_out(prog(t, 0.2, 0.6))
    beak = rooster(pen, 230, 470, 1.7, t, crow=crow, d=1)
    if crow > 0.3:
        for k in range(3):
            u = ((t * 1.6 + k / 3) % 1.0)
            pen.ellipse(beak[0] + 30 + u * 180, beak[1] - 10, 16 + u * 70, 16 + u * 70, fill=None, outline=(255, 250, 230, int(160 * (1 - u))), w=4)
    return cam(comp(img, pen), 1.6, 0.18, 0.42)

def bells_low(t, D):   # "y las campanas de la iglesia, que tocan a las horas de oración:"
    img = vgrad(W, H, (150, 190, 210), (236, 228, 204), 1.2)
    pen = Pen(); sw = math.sin(t * 3.6)
    church(pen, 360, 1500, 2.6, PAL["day"], bell=sw, lw=5)
    for k in range(3):   # sound rings
        u = ((t * 1.2 + k / 3) % 1.0)
        pen.ellipse(360 + 2.6 * 160 * 0.5 - 26, 1500 - 2.6 * (210 + 230) + 140 * 2.6, 60 + u * 400, 60 + u * 400, fill=None, outline=(255, 250, 230, int(150 * (1 - u))), w=5)
    for k in range(4): bird(pen, (900 + t * 160 + k * 90) % 2100, 300 + k * 40, 1.4, t, k)
    return comp(img, pen)

def horas_arc(t, D):   # "al alba, a media mañana, a mediodía, por la tarde y al anochecer."
    words = [("alba", "al alba"), ("media mañana", "media mañana"), ("mediodía", "mediodía"), ("tarde", "por la tarde"), ("anochecer", "al anochecer")]
    t0 = S(34, "al alba")
    ats = [wt(34, w) - t0 for _, w in words]
    k = 0
    for i, a in enumerate(ats):
        if t >= a - 0.1: k = i
    u = clamp(k / 4 + prog(t, ats[k], ats[k] + 0.6) * 0.25 if k < 4 else 1.0)
    mood = [("dawn", 0.0), ("day", 0.0), ("day", 0.0), ("dusk", 0.0), ("night", 0.0)][k]
    img = sky(mood[0], t).convert("RGBA")
    pen = Pen(); a = math.pi * (1 - u)
    sx, sy = 960 + math.cos(a) * 760, 640 - math.sin(a) * 440
    (moon if k == 4 else sun)(pen, sx, sy, 48)
    img = comp(img.convert("RGB"), pen).convert("RGBA")
    img.alpha_composite(plate("hill_day_A", lambda: hill_plate("day")) if k < 4 else plate("hill_dawn_A", lambda: hill_plate("dawn")))
    img = img.convert("RGB")
    if k == 4: img = darken(img, 0.45)
    if k == 3: img = Image.blend(img, Image.new("RGB", img.size, (230, 140, 90)), 0.15)
    pen = Pen()
    for i, (lab, _) in enumerate(words):
        uu = pop(t, ats[i] - 0.1)
        aa = math.pi * (1 - i / 4); x = 960 + math.cos(aa) * 760; y = 640 - math.sin(aa) * 440 + 110
        tag(pen, x, y, lab, uu, size=38)
    return comp(img, pen)

# ---------------------------------------------------------------- 35–41 the house
def house_ext(t, D):   # "La casa de una familia campesina es sencilla."
    acts = [Hum("elvira", 1120, 990, 360, -1, "carry_still", item="pot")]
    def under(pen, t, D):
        house(pen, 300, 990, 760, 460, PAL["day"], roof="paja", door=0.5, win=0.15, side=0.12, seed=401, lw=4, smoke_hole=True)
        smoke(pen, 300 + 380, 990 - 460 - 160, t, seed=4, col=(210, 206, 200), alpha=60)
        for k in range(4): hen(pen, 1300 + k * 90, 1000 + (k % 2) * 20, 1.3, t, k, d=-1 if k % 2 else 1)
    return SCN("fields_fallow", acts, under=under, cam_=(1.0, 1.06, 0.45, 0.6))(t, D)

def walls_shot(t, D):   # "Muros de piedra, de adobe o de tapial, es decir, tierra apisonada."
    img = BG["parch"](t); pen = Pen()
    names = [("piedra", "piedra"), ("adobe", "adobe"), ("tapial", "tapial")]
    for i, (lab, w_) in enumerate(names):
        at = wt(36, w_) - S(36) - 0.2
        u = pop(t, at); x = 340 + i * 620
        if u <= 0: continue
        card(pen, x, 500, 480, 520, u, fill=(220, 206, 176))
        if i == 0:
            r = random.Random(1)
            for row in range(6):
                for k in range(4):
                    xx = x - 200 + k * 100 + (row % 2) * 50 + r.uniform(-8, 8); yy = 300 + row * 70
                    pen.ellipse(xx, yy, 46 * u, 30 * u, fill=(170 + r.randint(-14, 14), 160, 140), outline=OUT, w=2)
        elif i == 1:
            for row in range(7):
                for k in range(3):
                    xx = x - 210 + k * 140 + (row % 2) * 70; yy = 280 + row * 64
                    pen.poly([(xx, yy), (xx + 130 * u, yy), (xx + 130 * u, yy + 56 * u), (xx, yy + 56 * u)], fill=(196, 160, 110), outline=OUT, w=2)
        else:   # tapial: wooden formwork, earth rammed in layers by a man with a pisón
            for k in range(4): pen.poly([(x - 220, 700 - k * 90), (x + 220, 700 - k * 90), (x + 220, 620 - k * 90), (x - 220, 620 - k * 90)], fill=(180, 140, 100), outline=OUT, w=2)
            pen.poly([(x - 230, 380), (x + 230, 380), (x + 230, 340), (x - 230, 340)], fill=(150, 110, 70), outline=OUT, w=3)
            up = abs(math.sin(t * 4))
            pen.line([(x + 40, 260 - up * 60), (x + 40, 360 - up * 60)], (140, 104, 64), 10)
            pen.poly([(x + 20, 360 - up * 60), (x + 60, 360 - up * 60), (x + 60, 380 - up * 60), (x + 20, 380 - up * 60)], fill=(120, 90, 60), outline=OUT, w=2)
        label(pen, (x, 830), lab, 54, u)
    k = prog(t, wt(36, "tierra") - S(36) - 0.2, wt(36, "tierra") - S(36) + 0.3)
    label(pen, (1580, 900), "= tierra apisonada", 34, k, col=(110, 70, 50))
    return comp(img, pen)

def roofs_shot(t, D):   # "El tejado, de teja si hay recursos, o de paja y ramas si no los hay."
    pen = Pen()
    def under(pen, t, D):
        house(pen, 180, 960, 560, 340, PAL["day"], roof="teja", door=0.5, side=0.15, seed=410, lw=3.4)
        house(pen, 1060, 960, 560, 320, PAL["day"], roof="paja", door=0.5, side=0.15, seed=411, lw=3.4)
    def top(pen, t, D):
        tag(pen, 470, 260, "teja", pop(t, wt(37, "teja") - S(37) - 0.1), size=56)
        tag(pen, 1360, 260, "paja y ramas", pop(t, wt(37, "paja") - S(37) - 0.1), size=56)
    return SCN("fields_fallow", [], under=under, top=top, cam_=(1.0, 1.04, 0.5, 0.6))(t, D)

def one_room(t, D):   # "Muchas veces hay una sola estancia principal, con el suelo de tierra y el hogar en el centro."
    acts = [Hum("elvira", 820, 1000, 380, 1, "stir", pot=(1000, 1000)), Hum("sancha", 520, 1010, 220, 1, "idle")]
    def under(pen, t, D):
        embers(pen, 1000, 1010, 120, t, heat=0.8); flame(pen, 1000, 1004, 90, t, 0.8)
        olla(pen, 1000, 990, 1.0, steam=1.0, t=t)
    return SCN("interior", acts, under=under, img_fx=glow_fx(1000, 960, 600, a=0.3), cam_=(1.35, 1.45, 0.42, 0.74))(t, D)

def smoke_roof(t, D):   # "No hay chimeneas como las de hoy: el humo busca salida por el tejado,"
    img = BG["interior"](t); img = cam(img, 1.5, 0.5, 0.2)
    pen = Pen()
    for k in range(26):
        u = ((t * 0.22 + k / 26) % 1.0)
        x = 960 + math.sin(u * 6 + k) * 160 * u + (k % 5 - 2) * 30
        y = 1150 - u * 1250
        r = 50 + u * 120
        pen.ellipse(x, y, r, r * 0.7, fill=(196, 190, 184, int(70 * math.sin(math.pi * u))), outline=None, w=0)
    img = comp(img, pen)
    # daylight beams through the thatch
    pen = Pen()
    for k in range(3):
        x = 600 + k * 300
        pen.poly([(x, 0), (x + 40, 0), (x + 260, H), (x + 160, H)], fill=(255, 240, 200, 26), outline=None)
    return comp(img, pen)

def smells(t, D):   # "y todo —la ropa, las vigas, el pelo— huele a leña."
    acts = [Hum("pedro", 820, 1300, 1000, 1, "idle", pose=dict(handN=(915, 470), lean=4), mouth="frown", brow="sad")]
    def over(pen, t, D):
        for k in range(4):
            u = ((t * 0.7 + k / 4) % 1.0)
            pen.line([(930 + k * 30 + math.sin(t * 3 + k) * 10, 480 - u * 260), (940 + k * 30 + math.sin(t * 3 + k + 1) * 12, 440 - u * 260)], (200, 196, 190, int(160 * (1 - u))), 6)
        if t > D * 0.55:
            u = pop(t, D * 0.55)
            pen.text((1180, 420), "¡uf!", F("BOOKOSBI.TTF", 60 * u), fill=(110, 70, 50))
    def eyes_fx(img, t, D): return img
    a = acts[0]
    def draw_pose(pen, t, D, key=None):
        squint = t > D * 0.5
        a.kw["eyes"] = "closed" if squint else None
        return Hum.draw(a, pen, t, D, key)
    a.draw = lambda pen, t, D, key=None: draw_pose(pen, t, D, key)
    return SCN("interior", acts, over=over, cam_=(1.0, 1.0, 0.5, 0.5), dark=0.1)(t, D)

def animals_house(t, D):   # "Junto a la vivienda, o incluso bajo el mismo techo, duermen los animales:"
    img = BG["interior"](t); img = cam(img, 1.6, 0.86, 0.5)
    pen = Pen()
    quad(pen, "mula", 1250, 1000, 2.4, t, -1, walking=False, head_down=0.15)
    for k in range(3): hen(pen, 400 + k * 160, 1030, 2.0, t, k)
    return darken(comp(img, pen), 0.15)

def oxen_mule(t, D):   # "una mula o un par de bueyes si la familia tiene suerte,"
    img = BG["interior"](t); img = darken(cam(img, 1.3, 0.6, 0.6), 0.1)
    pen = Pen()
    quad(pen, "buey", 1300, 1010, 1.9, t, -1, walking=False, head_down=0.2)
    quad(pen, "buey", 1100, 1050, 1.9, t + 1, -1, walking=False, head_down=0.35)
    quad(pen, "mula", 420, 1030, 1.7, t + 2, 1, walking=False)
    return comp(img, pen)

def hens_pig(t, D):   # "algunas gallinas, quizá un cerdo."
    img = BG["interior"](t); img = cam(img, 1.8, 0.4, 0.88)
    pen = Pen()
    for k in range(5): hen(pen, 300 + k * 230, 990 + (k % 2) * 40, 2.4, t, k, d=-1 if k % 2 else 1)
    u = pop(t, wt(40, "cerdo") - S(40, "algunas gallinas") - 0.1)
    if u > 0: quad(pen, "cerdo", 1500, 1060, 2.6 * u, t, -1, walking=False, head_down=0.5)
    return comp(img, pen)

def winter_warmth(t, D):   # "Son lo más valioso de la casa y, además, dan calor en invierno."
    img = BG["interior"](t); img = cam(img, 1.25, 0.6, 0.62)
    pen = Pen()
    quad(pen, "buey", 1350, 1000, 1.7, t, -1, walking=False, head_down=0.1, tint=((60, 70, 120), 0.3))
    quad(pen, "mula", 1650, 1020, 1.6, t + 1, -1, walking=False, tint=((60, 70, 120), 0.3))
    for k in range(4):   # warm breath clouds
        u = ((t * 0.6 + k / 4) % 1.0)
        pen.ellipse(1080 - u * 60, 860 - u * 60, 20 + u * 40, 14 + u * 30, fill=(240, 240, 250, int(90 * (1 - u))), outline=None, w=0)
    img = comp(img, pen); img = darken(img, 0.45, col=(16, 20, 40))
    pen = Pen()
    from b01 import _family_sleeping
    _family_sleeping(pen, t, "night")
    img2 = comp(img, pen)
    return glow(img2, 1400, 900, 500, col=(255, 170, 100), a=0.18)

def family_bed(t, D):   # "La familia duerme junta, en la misma cama o sobre jergones de paja."
    img = darken(BG["interior"](t), 0.4)
    pen = Pen()
    from b01 import _family_sleeping
    _family_sleeping(pen, t, "night")
    tl = (lambda c: mix(c[:3], (60, 70, 130), 0.3))
    from civil import draw_head
    sp = CAST["elvira"]; draw_head(pen, sp, pose(eyes="closed"), (130, 868 - 60), 60, 1, -88, tl, 2, False)
    img = comp(img, pen)
    return cam(glow(img, 300, 700, 700, col=(120, 140, 220), a=0.16), lerp(2.3, 2.45, ease_io(t / D)), 0.17, 0.84)

def wake_same_clothes(t, D):   # "Al levantarse no hay ducha ni cambio de ropa:"
    acts = [Hum("pedro", 760, 1000, 400, 1, "idle")]
    a = acts[0]
    def drw(pen, t, D, key=None):
        st = math.sin(math.pi * clamp(t / 1.6))      # big stretch + yawn
        a.kw["pose"] = dict(armN=(lerp(10, 170, st), 10), armF=(lerp(-6, 165, st), 14), lean=-6 * st, mouth="open" if st > 0.5 else "line", mouth_open=0.9, eyes="closed" if st > 0.5 else None)
        if st <= 0.5: a.kw["pose"].pop("eyes")
        return Hum.draw(a, pen, t, D, key)
    a.draw = drw
    return SCN("interior", acts, cam_=(1.75, 1.8, 0.42, 0.62), img_fx=lambda img, t, D: glow(img, 300, 200, 600, col=(255, 230, 180), a=0.2))(t, D)

def wash_face(t, D):   # "se lavan la cara y las manos con agua del pozo o de la fuente."
    acts = [Hum("elvira", 720, 880, 360, 1, "wash"), Hum("mingo", 1290, 890, 250, -1, "wash", seed=0.7), Hum("aldeana1", 1500, 900, 330, -1, "walk_head", t0=0, stop=1500)]
    def over(pen, t, D):
        for k in range(6):
            u = ((t * 2 + k / 6) % 1)
            pen.ellipse(975 + k * 4, 650 + u * 160, 4, 6, fill=(200, 230, 240, int(220 * (1 - u))), outline=None, w=0)
    return SCN("fuente_dawn", acts, over=over, cam_=(1.15, 1.2, 0.5, 0.66), key="dawn")(t, D)

def clothes_shot(t, D):   # "Se visten con prendas de lana y de lino: una camisa, una saya o túnica,"
    acts = [Hum("pedro", 700, 1060, 760, 1, "idle"), Hum("elvira", 1240, 1060, 720, -1, "idle")]
    def top(pen, t, D):
        base = S(44)
        for lab, w_, x, y in (("lana", "lana", 960, 140), ("lino", "lino", 960, 220), ("camisa", "camisa", 1480, 330), ("saya", "saya", 1520, 620), ("túnica", "túnica", 420, 640)):
            tag(pen, x, y, lab, pop(t, wt(44, w_) - base - 0.1), size=40)
    return SCN("parch", acts, top=top, cam_=(1.0, 1.0, 0.5, 0.5))(t, D)

def feet_shot(t, D):   # "calzas, y en los pies, abarcas de cuero."
    acts = [Hum("pedro", -200, 1040, 1500, 1, "walk", per=1.3)]
    def top(pen, t, D):
        tag(pen, 1500, 160, "calzas", pop(t, 0.1), size=46)
        tag(pen, 1500, 280, "abarcas de cuero", pop(t, wt(44, "abarcas") - S(44, "calzas") - 0.1), size=46)
    return SCN("street_day", acts, top=top, cam_=(1.0, 1.0, 0.5, 0.5))(t, D)

def winter_cloak(t, D):   # "En invierno, un manto de lana gruesa."
    acts = [Hum("pedro_manto", 300, 990, 380, 1, "walk", per=1.15, key="day")]
    return SCN("street_snow", acts, over=lambda pen, t, D: snow(pen, t), cam_=(1.1, 1.15, 0.5, 0.62),
               img_fx=lambda img, t, D: Image.blend(img, Image.new("RGB", img.size, (200, 210, 235)), 0.12))(t, D)

def breakfast_quick(t, D):   # "El desayuno, si lo hay, es rápido:" — Elvira hands out bread on the move
    acts = [Hum("elvira", 1300, 1010, 380, -1, "give", item="bread", at=0.3), Hum("mingo", 900, 1020, 260, 1, "idle", mouth="smile"),
            Hum("pedro", 500, 1000, 390, 1, "walk", per=1.0, t0=0.6)]
    return SCN("interior", acts, cam_=(1.2, 1.28, 0.55, 0.66), img_fx=glow_fx(1000, 700, 800, col=(255, 230, 180), a=0.15))(t, D)

def breakfast(t, D):   # "El desayuno, si lo hay, es rápido: un trozo de pan y quizá un poco de vino aguado…"
    acts = [Hum("pedro", 620, 1020, 400, 1, "eat", item="bread", hip=0.78), Hum("mingo", 860, 1030, 270, 1, "eat", item="bread", hip=0.78, seed=1.1),
            Hum("elvira", 1360, 1020, 380, -1, "eat", item="cup", hip=0.78, seed=2.0), Hum("sancha", 1150, 1030, 220, -1, "eat", item="bread", hip=0.78, seed=0.4)]
    def under(pen, t, D):
        pen.poly([(760, 960), (1200, 960), (1200, 980), (760, 980)], fill=(120, 86, 58), outline=OUT, w=2)
        bread(pen, 900, 950, 1.0, col=(120, 80, 50)); jar(pen, 1050, 958, 1.1, col=(150, 90, 70))
    return SCN("interior", acts, under=under, cam_=(1.15, 1.2, 0.5, 0.7), img_fx=glow_fx(980, 900, 700, a=0.2))(t, D)

def much_to_do(t, D):   # "Hay mucho que hacer."
    acts = [Hum("pedro", 1100, 990, 380, -1, "walk", per=0.85, stride=0.34, mouth="line", pose=dict(armN=(-150, 150)),
                post=lambda pen, o, t: hoe(pen, (o["handN"][0] + 60, o["handN"][1] + 30), (o["handN"][0] - 90, o["handN"][1] - 110), 1.0))]
    return SCN("interior", acts, cam_=(1.2, 1.2, 0.45, 0.62))(t, D)

# ---------------------------------------------------------------- table
END_B01 = b01.CUTS[-1]
SHOTS = [
    (S(19), bell_shot, ("day", None)),
    (S(20), back_to_1200, ("warm", None)),
    (S(21), king_shot, ("paper", None)),
    (S(21, "y la frontera"), alarcos_shot, ("paper", None)),
    (S(22), frontier_shot, ("warm", "dust")),
    (S(23), timeline_shot, ("paper", None)),
    (S(24), meseta_shot, ("paper", None)),
    (S(24, "reyes y señores"), settlers_shot, ("day", "dust")),
    (S(25), lords_offer, ("day", None)),
    (S(25, "una especie"), fuero_shot, ("paper", None)),
    (b01.wt(25, "que dice") - 0.1, fuero_icons, ("paper", None)),
    (S(26), fuero_reading, ("day", None)),
    (S(28), pueblo_wide, ("day", None)),
    (S(29), families_shot, ("day", "dust")),
    (S(30), church_center, ("day", None)),
    (S(31), dissolve(corrales, huertos_eras, wt(30, "huertos") - S(30) - 0.3, wt(30, "huertos") - S(30) + 0.2), ("day", None)),
    (S(31, "el monte"), cereal_vinas, ("day", None)),
    (S(32), rio_molino, ("day", None)),
    (S(33), paisaje_goods, ("day", None)),
    (S(34), no_clock, ("paper", None)),
    (S(34, "y las campanas"), sunrise_church, ("warm", None)),
    (S(34, "al alba"), bells_low, ("day", None)),
    (S(35), horas_arc, ("day", None)),
    (S(36), house_ext, ("day", None)),
    (S(37), walls_shot, ("paper", None)),
    (S(38), roofs_shot, ("day", None)),
    (S(39), one_room, ("warm", "dust")),
    (S(39, "y todo"), smoke_roof, ("warm", None)),
    (S(40), smells, ("warm", None)),
    (S(40, "una mula"), animals_house, ("warm", "dust")),
    (S(40, "algunas gallinas"), oxen_mule, ("warm", "dust")),
    (S(41), hens_pig, ("warm", None)),
    (S(42), winter_warmth, ("night", None)),
    (S(43), family_bed, ("night", None)),
    (S(43, "se lavan"), wake_same_clothes, ("warm", "dust")),
    (S(44), wash_face, ("warm", None)),
    (S(44, "calzas"), clothes_shot, ("paper", None)),
    (S(45), feet_shot, ("day", None)),
    (S(46), winter_cloak, ("day", None)),
    (S(46, "un trozo"), breakfast_quick, ("warm", "dust")),
    (S(47), breakfast, ("warm", "dust")),
    (S(48), much_to_do, ("warm", None)),
]
