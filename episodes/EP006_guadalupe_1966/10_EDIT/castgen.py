# -*- coding: utf-8 -*-
"""Procedural cast library: ~260 character models in groups (era / role), deterministic.
    from castgen import GROUPS, pick      # GROUPS[group] -> [cast names]; pick(group, i)
    python castgen.py sheet               # contact sheets -> qc/cast_sheet_*.png
"""
import random
from navidad import CAST

SKINS = [(214, 168, 128), (204, 156, 114), (196, 146, 104), (186, 136, 98), (176, 124, 86), (164, 114, 80), (150, 102, 70), (226, 186, 150)]
HAIRS = [(30, 24, 22), (40, 30, 26), (54, 38, 30), (70, 48, 34), (24, 20, 20), (90, 64, 44)]
GREYS = [(196, 192, 184), (220, 216, 208), (150, 146, 140), (236, 234, 228)]
EYES_F = ["mama", "vecina", "nina"]
STRIPES = [[(170, 40, 44), (230, 180, 60), (60, 120, 90), (70, 90, 160)], [(70, 100, 140), (236, 226, 200), (150, 40, 44)], [(120, 40, 60), (220, 170, 60), (240, 236, 226)],
           [(60, 110, 110), (230, 200, 120), (170, 60, 50)], [(110, 80, 60), (220, 200, 160), (60, 90, 120)], [(150, 50, 120), (240, 200, 80), (60, 120, 160)]]
SUIT = [(84, 84, 92), (100, 90, 76), (60, 70, 96), (120, 110, 96), (70, 66, 62), (130, 120, 104), (90, 60, 50)]
SHIRT = [(238, 232, 216), (226, 220, 206), (190, 210, 228), (236, 226, 190), (210, 200, 230)]
DRESS = [(176, 110, 96), (92, 120, 150), (120, 130, 88), (190, 130, 150), (214, 180, 110), (150, 70, 80), (90, 140, 140), (230, 210, 180), (120, 90, 140)]
SHOES = [(70, 50, 40), (50, 40, 36), (90, 64, 44), (40, 36, 36)]
HUARACHE = (150, 98, 58)

GROUPS = {}

def _base(rnd, female, child=False):
    hc = rnd.choice(HAIRS)
    return dict(skin=rnd.choice(SKINS), head=rnd.choice(["oval", "round", "pear", "long"] if not child else ["round", "round", "oval"]), hair=hc, hair_style="short",
                brows=hc, facial=None, hat=None, body="shirt", top=(238, 232, 216), bottom=(80, 74, 66), apron=None, shawl=None, scarf=None,
                legs_col=(80, 74, 66), shoe=rnd.choice(SHOES), shoulders=38, waist=36, belly=40, child=child, lashes=female,
                build=rnd.uniform(0.9, 1.12) if not child else rnd.uniform(0.92, 1.05), head_k=rnd.uniform(0.95, 1.05))

def _female_dress(d, rnd, top=None, bottom=None):
    d.update(body="dress", top=top or rnd.choice([(240, 234, 220), rnd.choice(DRESS)]), bottom=bottom or rnd.choice(DRESS))
    d["legs_col"] = d["skin"]

def _add(group, name, d):
    CAST[name] = d; GROUPS.setdefault(group, []).append(name)

def build():
    if GROUPS: return GROUPS
    R = random.Random(1966)
    def gen(group, n, fn):
        for i in range(n):
            rnd = random.Random(R.random()); d = fn(rnd, i); _add(group, f"{group}_{i + 1:02d}", d)

    def mx60_hombre(rnd, i):
        d = _base(rnd, False)
        suit = rnd.choice(SUIT)
        d.update(body=rnd.choice(["jacket", "jacket", "shirt", "sweater"]), top=suit if rnd.random() < 0.6 else rnd.choice(SHIRT), bottom=suit, legs_col=suit,
                 hair_style=rnd.choice(["short", "wavy", "slick", "short"]), facial=rnd.choice([None, None, "mustache", "mustache"]),
                 hat=rnd.choice([None, "fedora", "fedora", "cap", None]), hat_col=rnd.choice(SUIT), glasses=rnd.random() < 0.15, belly_k=rnd.choice([1.0, 1.0, 1.12, 1.2]))
        return d
    def mx60_mujer(rnd, i):
        d = _base(rnd, True); _female_dress(d, rnd)
        d.update(hair_style=rnd.choice(["bun", "long", "bob", "ponytail", "curly", "braids", "wavy"]), earrings=(214, 170, 60) if rnd.random() < 0.6 else None,
                 flower=rnd.choice([None, None, (200, 40, 46), (214, 90, 140)]), bow=rnd.choice([(200, 40, 46), (60, 90, 150), (214, 90, 140)]),
                 shawl=rnd.choice([None, None, rnd.choice(DRESS)]), cardigan=rnd.choice([None, None, rnd.choice(DRESS)]), glasses=rnd.random() < 0.1,
                 hat=rnd.choice([None, None, None, "rebozo"]), belly_k=rnd.choice([1.0, 1.0, 1.1]))
        if d["hat"] == "rebozo": d["shawl"] = rnd.choice([(78, 82, 104), (110, 60, 70), (60, 60, 64), (120, 100, 80)])
        return d
    def campesino(rnd, i):
        d = _base(rnd, False)
        d.update(body="shirt", top=(238, 232, 216), bottom=rnd.choice([(238, 232, 216), (70, 62, 56), (90, 84, 74)]), hat=rnd.choice(["palma", "palma", "sombrero"]),
                 sarape=rnd.choice(STRIPES) + [rnd.choice(SUIT)] if rnd.random() < 0.7 else None, facial=rnd.choice([None, "mustache", "mustache"]),
                 shoe=HUARACHE, huarache=True)
        d["legs_col"] = d["bottom"]
        if rnd.random() < 0.3: d["poncho"] = rnd.choice(STRIPES)[:3]; d["sarape"] = None
        return d
    def campesina(rnd, i):
        d = _base(rnd, True); _female_dress(d, rnd, top=(240, 234, 220), bottom=rnd.choice([(44, 40, 46), (40, 70, 130), (110, 40, 46), (60, 90, 80)]))
        d.update(hair_style=rnd.choice(["braids", "braids", "bun", "long"]), embroidery=rnd.choice([(190, 40, 46), (60, 90, 150), (200, 120, 40), (150, 50, 120)]),
                 skirt_bands=rnd.choice(STRIPES)[:3], sash=rnd.choice([(178, 40, 44), (60, 90, 150), None]), earrings=(214, 170, 60), bow=rnd.choice([(178, 40, 44), (214, 90, 140)]),
                 hat=rnd.choice([None, "rebozo", "rebozo"]), shawl=rnd.choice(DRESS), stripes=rnd.choice(STRIPES) if rnd.random() < 0.5 else None, shoe=HUARACHE, huarache=True,
                 headband=rnd.choice(STRIPES) if rnd.random() < 0.3 else None)
        if d["hat"] == "rebozo": d["stripes"] = None; d["headband"] = None
        return d
    def nino(rnd, i):
        d = _base(rnd, False, True)
        kind = i % 3
        if kind == 0:  # little Juan Diego
            d.update(top=(238, 232, 216), bottom=(238, 232, 216), legs_col=(238, 232, 216), hat="palma", facial="painted", ayate=rnd.choice([(206, 178, 126), (196, 170, 120), (214, 190, 140)]),
                     shoe=HUARACHE, huarache=True)
        else:
            c = rnd.choice(DRESS + SUIT)
            d.update(body=rnd.choice(["shirt", "sweater"]), top=rnd.choice(SHIRT + DRESS), bottom=c, legs_col=c, shorts=rnd.random() < 0.4, socks=(236, 230, 220) if rnd.random() < 0.4 else None,
                     hair_style=rnd.choice(["short", "curly", "wavy"]), hat=rnd.choice([None, None, "cap", "fedora"]), hat_col=rnd.choice(SUIT),
                     poncho=rnd.choice(STRIPES)[:3] if rnd.random() < 0.25 else None)
            if d.get("shorts"): d["legs_col"] = d["skin"]
        return d
    def nina(rnd, i):
        d = _base(rnd, True, True)
        if i % 3 == 0:  # little María
            _female_dress(d, rnd, top=(240, 234, 220), bottom=rnd.choice([(40, 70, 130), (150, 40, 60), (60, 110, 90)]))
            d.update(long_skirt=True, hair_style="braids", embroidery=rnd.choice([(200, 50, 70), (60, 90, 150)]), skirt_bands=rnd.choice(STRIPES)[:3],
                     bow=rnd.choice([(214, 60, 120), (60, 90, 170), (230, 180, 60)]), shawl=rnd.choice(DRESS), stripes=rnd.choice(STRIPES), earrings=(214, 170, 60))
        else:
            _female_dress(d, rnd)
            d.update(hair_style=rnd.choice(["braids", "ponytail", "bob", "curly", "long"]), bow=rnd.choice([(200, 40, 46), (60, 90, 150), (214, 90, 140), (230, 180, 60)]),
                     cardigan=rnd.choice([None, rnd.choice(DRESS)]), socks=(236, 230, 220) if rnd.random() < 0.5 else None)
        return d
    def anciano(rnd, i):
        female = i % 2 == 1; d = _base(rnd, female); g = rnd.choice(GREYS); d.update(hair=g, brows=g, wrinkles=True, glasses=rnd.random() < 0.4)
        if female:
            _female_dress(d, rnd, bottom=rnd.choice([(44, 40, 46), (60, 56, 62), (70, 60, 80)]))
            d.update(hair_style=rnd.choice(["bun", "braids", "grey_braid"]), hat=rnd.choice(["rebozo", "rebozo", None]), shawl=rnd.choice([(78, 82, 104), (70, 64, 70), (110, 60, 70)]),
                     earrings=(214, 170, 60), hem=96.0)
        else:
            c = rnd.choice(SUIT)
            d.update(body=rnd.choice(["jacket", "shirt", "sweater"]), top=rnd.choice(SUIT + SHIRT), bottom=c, legs_col=c, hair_style=rnd.choice(["bald_fringe", "short", "slick"]),
                     facial=rnd.choice(["white_mustache", "white_mustache", "white_beard", None]), hat=rnd.choice([None, "fedora", "palma", "sombrero"]), hat_col=rnd.choice(SUIT),
                     belly_k=rnd.choice([1.0, 1.1, 1.2]))
        return d
    def danzante(rnd, i):
        female = i % 3 == 2; d = _base(rnd, female)
        main = rnd.choice([(178, 40, 44), (40, 90, 150), (200, 150, 40), (60, 120, 90)])
        _female_dress(d, rnd, top=main, bottom=main)
        d.update(hem=80.0, hat="penacho", belt=(214, 170, 60), embroidery=(230, 190, 70), skirt_bands=[(230, 190, 70), (240, 236, 226)], shoe=HUARACHE, huarache=True,
                 hair_style="long" if female else "short", cape=rnd.choice([(150, 30, 40), (40, 60, 120), None]))
        return d
    def vendedor(rnd, i):
        female = i % 2 == 0; d = _base(rnd, female)
        if female:
            _female_dress(d, rnd); d.update(hair_style=rnd.choice(["braids", "bun"]), apron=rnd.choice([(240, 236, 226), (230, 214, 180), (200, 220, 230)]),
                                            hat=rnd.choice(["kerchief", None, "rebozo"]), hat_col=rnd.choice([(180, 40, 40), (40, 70, 150)]), shawl=rnd.choice(DRESS), earrings=(214, 170, 60))
        else:
            d.update(body="shirt", top=rnd.choice(SHIRT), bottom=rnd.choice(SUIT), apron=(240, 236, 226), hat=rnd.choice(["cap", "palma", "kerchief"]),
                     hat_col=rnd.choice([(180, 40, 40), (110, 100, 90)]), facial=rnd.choice([None, "mustache"]), belly_k=rnd.choice([1.0, 1.15, 1.25]))
            d["legs_col"] = d["bottom"]
        return d
    def clero(rnd, i):
        d = _base(rnd, False)
        kind = ["franciscano", "franciscano", "sacerdote", "sacerdote", "obispo", "monja"][i % 6]
        if kind == "franciscano":
            d.update(body="dress", top=(110, 84, 62), bottom=(110, 84, 62), hem=97.0, belt=(220, 210, 180), hair_style=rnd.choice(["bald_fringe", "short"]),
                     facial=rnd.choice(["beard", "white_beard", None]), legs_col=d["skin"], shoe=HUARACHE, huarache=True)
        elif kind == "sacerdote":
            d.update(body="dress", top=(36, 34, 40), bottom=(36, 34, 40), hem=97.0, scarf=(240, 240, 236), hair_style=rnd.choice(["slick", "short", "bald_fringe"]),
                     glasses=rnd.random() < 0.4, legs_col=(36, 34, 40))
        elif kind == "obispo":
            d.update(body="dress", top=(240, 236, 226), bottom=(240, 236, 226), hem=97.0, cape=(170, 40, 60), hat="mitre", facial=rnd.choice(["white_beard", "beard"]),
                     hair=rnd.choice(GREYS), belt=(214, 170, 60), legs_col=(240, 236, 226))
        else:
            d.update(body="dress", top=(40, 38, 44), bottom=(40, 38, 44), hem=97.0, hat="rebozo", shawl=(40, 38, 44), scarf=(240, 240, 236), lashes=True, legs_col=(40, 38, 44),
                     hair_style="bun")
        return d
    def nahua1531(rnd, i):
        female = i % 2 == 1; d = _base(rnd, female); d["skin"] = rnd.choice(SKINS[3:7])
        if female:
            _female_dress(d, rnd, top=(240, 234, 220), bottom=rnd.choice([(240, 234, 220), (200, 190, 170), (60, 90, 120)]))
            d.update(hair_style="braids", embroidery=rnd.choice([(190, 40, 46), (60, 130, 90), (230, 170, 60)]), hem=95.0, shoe=d["skin"], bow=(150, 40, 44))
        else:
            d.update(body="shirt", top=(238, 232, 216), bottom=(238, 232, 216), legs_col=(238, 232, 216), hair_style="short", ayate=rnd.choice([(206, 178, 126), (196, 170, 120)]),
                     shoe=HUARACHE, huarache=True, hat=rnd.choice([None, None, "palma"]))
        return d
    def espanol1530(rnd, i):
        d = _base(rnd, False); d["skin"] = rnd.choice(SKINS[:3] + [SKINS[7]])
        c = rnd.choice([(60, 40, 40), (40, 50, 70), (90, 30, 40), (50, 60, 50)])
        d.update(body="jacket", top=c, bottom=c, legs_col=(60, 56, 50), facial=rnd.choice(["beard", "beard", "mustache"]), hat=rnd.choice(["beret", None]), hat_col=(30, 30, 34),
                 scarf=(240, 240, 236), shoe=(40, 34, 30), cape=rnd.choice([None, (30, 30, 34), (90, 30, 40)]))
        return d
    def anos20(rnd, i):
        female = i % 2 == 1; d = _base(rnd, female)
        if female:
            _female_dress(d, rnd, top=rnd.choice(DRESS), bottom=None); d["bottom"] = d["top"]
            d.update(hair_style=rnd.choice(["bob", "bob", "wavy"]), hat=rnd.choice([None, "beret"]), hat_col=rnd.choice(DRESS), hem=88.0, earrings=(214, 170, 60))
        else:
            c = rnd.choice(SUIT)
            d.update(body="jacket", top=c, bottom=c, legs_col=c, hair_style="slick", hat=rnd.choice(["fedora", "cap", "fedora"]), hat_col=rnd.choice(SUIT), facial=rnd.choice([None, "mustache"]))
        return d
    def la1930(rnd, i):
        female = i % 2 == 1; d = _base(rnd, female)
        if female:
            _female_dress(d, rnd); d.update(hair_style=rnd.choice(["wavy", "bun", "bob", "braids"]), hat=rnd.choice([None, "rebozo"]), shawl=rnd.choice(DRESS), earrings=(214, 170, 60))
        else:
            c = rnd.choice(SUIT)
            d.update(body=rnd.choice(["jacket", "shirt"]), top=rnd.choice(SUIT + SHIRT), bottom=c, legs_col=c, hair_style=rnd.choice(["slick", "wavy"]),
                     hat=rnd.choice(["fedora", None, "cap"]), hat_col=rnd.choice(SUIT), facial=rnd.choice([None, "mustache"]))
        return d

    gen("hombre60", 30, mx60_hombre); gen("mujer60", 30, mx60_mujer); gen("campesino", 22, campesino); gen("campesina", 22, campesina)
    gen("nino", 24, nino); gen("nina", 24, nina); gen("anciano", 22, anciano); gen("danzante", 15, danzante); gen("vendedor", 16, vendedor)
    gen("clero", 12, clero); gen("nahua", 14, nahua1531); gen("espanol", 8, espanol1530); gen("anos20", 12, anos20); gen("la1930", 14, la1930)
    return GROUPS

def pick(group, i): return GROUPS[group][i % len(GROUPS[group])]

build()
ALL = [n for g in GROUPS.values() for n in g]


if __name__ == "__main__":
    import sys, os
    from PIL import Image
    from ink import Pen, composite, parchment, label, INK, W, H
    from people import draw_people
    from navidad import pose
    import polish as PL
    print(len(ALL), "models in", len(GROUPS), "groups:", {g: len(v) for g, v in GROUPS.items()})
    cols, rows = 16, 6; per = cols * rows
    os.makedirs("qc", exist_ok=True)
    for sh in range((len(ALL) + per - 1) // per):
        img = parchment(seed=3 + sh); pen = Pen(); PL.set_light("paper")
        for j, name in enumerate(ALL[sh * per:(sh + 1) * per]):
            cx = 60 + (j % cols) * 120; gy = 170 + (j // cols) * 178
            ch = CAST[name].get("child")
            PL.draw_pro(pen, name, pose(smile=0.5, t=j * 0.3), cx, gy, 112 if ch else 140)
            label(pen, (cx, gy + 10), name.replace("_", " "), 13, 255, "georgiab.ttf", INK, 0)
        composite(img, pen.result()).save(f"qc/cast_sheet_{sh + 1}.png"); print("sheet", sh + 1)
