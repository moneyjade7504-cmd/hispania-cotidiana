# -*- coding: utf-8 -*-
"""EP007 v02 — bigger, more varied cast.

* Named roles for script beats: carpintero, tejedor, monje, senor (lord), soldado1-3, mercader, pastora, moza,
  anciana, nino2/3, nina2/3, juglar (flute player), tamborilero.
* vil01-vil44: villagers generated from period-plausible options (natural dyes, headwear, builds, ages, beards).
* diversify(who, x, g, h): generic background villagers (aldeano1, aldeana1, ...) become a stable, different
  villager per position, so crowds are never a row of twins.
New look options understood by civil/civil8: head = "hood" | "kettle" | "cap" ; cloak=(r,g,b).
"""
import random
from civil import CAST, SKIN

DYES = [(150, 74, 56), (176, 92, 64), (124, 110, 82), (98, 112, 132), (70, 92, 128), (186, 146, 76), (122, 128, 86), (96, 88, 104),
        (132, 84, 56), (170, 160, 128), (108, 120, 98), (140, 120, 100), (110, 96, 78), (150, 120, 70), (84, 100, 110), (160, 130, 110)]
LINEN = [(226, 216, 190), (214, 200, 168), (236, 228, 208), (200, 190, 160)]
HAIR = [(40, 30, 24), (60, 40, 28), (92, 58, 36), (120, 70, 40), (150, 96, 52), (30, 24, 20), (110, 80, 50)]
TRIMS = [(214, 170, 80), (176, 50, 40), (70, 100, 150), (200, 120, 90), (96, 70, 48), (150, 140, 120), (120, 150, 90)]

CAST.update({
    "carpintero": dict(sex="m", age=42, skin=SKIN[1], hair=(80, 56, 36), head="cap", cap=(110, 80, 54), beard="short", dress="tunic",
                       cloth=(150, 120, 80), apron=(170, 140, 100), belt=(90, 60, 40), sleeve="short", hose=(110, 90, 64), shoe=(100, 66, 40), build=1.1, pouch=True),
    "tejedor": dict(sex="m", age=38, skin=SKIN[0], hair=(120, 80, 50), head="short", dress="tunic", cloth=(70, 92, 128), trim=(214, 170, 80),
                    belt=(110, 80, 50), sleeve="long", hose=(96, 84, 70), shoe=(100, 66, 40)),
    "monje": dict(sex="m", age=46, skin=SKIN[0], hair=(90, 80, 70), head="hood", hood=(60, 52, 48), dress="robe", cloth=(60, 52, 48),
                  belt=(200, 190, 170), sleeve="long", shoe=(70, 50, 36)),
    "senor": dict(sex="m", age=44, skin=SKIN[0], hair=(60, 40, 28), head="short", beard="short", dress="long", cloth=(140, 36, 44), trim=(214, 170, 80),
                  cloak=(52, 64, 110), belt=(200, 170, 80), sleeve="long", hose=(60, 50, 60), shoe=(60, 40, 30), build=1.12),
    "mercader": dict(sex="m", age=40, skin=SKIN[2], hair=(50, 34, 26), head="cap", cap=(150, 40, 40), dress="long", cloth=(70, 100, 150), trim=(214, 170, 80),
                     cloak=(120, 90, 60), belt=(140, 100, 60), sleeve="long", hose=(90, 80, 66), shoe=(80, 56, 40), pouch=True),
    "pastora": dict(sex="f", age=19, skin=SKIN[2], hair=(60, 40, 28), head="hood", hood=(150, 120, 80), dress="long", cloth=(122, 128, 86),
                    belt=(96, 70, 44), sleeve="long", shoe=(110, 72, 44)),
    "moza": dict(sex="f", age=17, skin=SKIN[0], hair=(150, 96, 52), head="braid", dress="long", cloth=(176, 92, 64), trim=(214, 170, 80),
                 belt=(110, 80, 50), sleeve="long", shoe=(110, 72, 44)),
    "anciana": dict(sex="f", age=74, skin=SKIN[1], hair=(210, 206, 200), head="toca", toca=(60, 56, 54), dress="long", cloth=(70, 66, 70),
                    belt=(60, 50, 44), sleeve="long", shoe=(90, 64, 44), stoop=14),
    "juglar": dict(sex="m", age=26, skin=SKIN[1], hair=(150, 96, 52), head="cap", cap=(60, 120, 80), dress="tunic", cloth=(186, 146, 76), trim=(176, 50, 40),
                   belt=(110, 80, 50), sleeve="long", hose=(176, 50, 40), shoe=(100, 66, 40)),
    "tamborilero": dict(sex="m", age=34, skin=SKIN[2], hair=(40, 30, 24), head="curly", beard="short", dress="tunic", cloth=(96, 112, 132), trim=(214, 170, 80),
                        belt=(90, 60, 40), sleeve="short", hose=(120, 100, 76), shoe=(100, 66, 40)),
    "nino2": dict(sex="m", age=7, skin=SKIN[2], hair=(40, 30, 24), head="curly", dress="tunic", cloth=(122, 128, 86), belt=(110, 80, 50), sleeve="long", hose=(120, 100, 76), shoe=(118, 80, 50)),
    "nino3": dict(sex="m", age=10, skin=SKIN[0], hair=(170, 120, 70), head="short", dress="tunic", cloth=(98, 112, 132), belt=(110, 80, 50), sleeve="short", hose=(130, 110, 84), shoe=(118, 80, 50)),
    "nina2": dict(sex="f", age=8, skin=SKIN[1], hair=(60, 40, 28), head="bun", dress="long", cloth=(176, 92, 64), belt=(120, 90, 60), sleeve="long", shoe=(118, 80, 50)),
    "nina3": dict(sex="f", age=5, skin=SKIN[3], hair=(30, 24, 20), head="braid", dress="long", cloth=(186, 146, 76), belt=(120, 90, 60), sleeve="long", shoe=(118, 80, 50)),
})
for i, (gamb, cl) in enumerate((((176, 160, 120), (150, 40, 40)), ((150, 140, 110), (70, 92, 128)), ((166, 150, 116), (186, 146, 76)))):
    CAST[f"soldado{i + 1}"] = dict(sex="m", age=24 + i * 6, skin=SKIN[i % 4], hair=HAIR[i], head="kettle", beard="short" if i != 1 else None, dress="tunic",
                                   cloth=gamb, trim=cl, belt=(80, 56, 36), sleeve="long", hose=(90, 80, 66), shoe=(80, 56, 40), build=1.1, pouch=True)


def _gen(i):
    r = random.Random(1200 + i * 17); fem = i % 2 == 1
    age = r.choice([18, 22, 26, 30, 34, 38, 44, 50, 56, 62, 68])
    hair = (196, 192, 184) if age > 58 else r.choice(HAIR)
    sp = dict(sex="f" if fem else "m", age=age, skin=r.choice(SKIN), hair=hair, cloth=r.choice(DYES), trim=r.choice(TRIMS),
              belt=r.choice([(90, 60, 40), (110, 80, 50), (70, 52, 36), (130, 96, 60)]), shoe=r.choice([(110, 72, 44), (100, 66, 40), (90, 60, 40)]),
              build=r.choice([0.92, 1.0, 1.0, 1.06, 1.12, 1.18]), iris=r.choice([(74, 52, 36), (90, 110, 70), (80, 96, 120), (60, 44, 32)]))
    if age > 58: sp["stoop"] = r.choice([6, 9, 12])
    if fem:
        sp.update(dress="long", sleeve="long", head=r.choice(["toca", "toca", "bun", "braid", "hood", "coif"]))
        if sp["head"] == "toca": sp["toca"] = r.choice(LINEN + [(150, 110, 90), (84, 76, 70)])
        if sp["head"] == "coif": sp["coif"] = r.choice(LINEN)
        if sp["head"] == "hood": sp["hood"] = r.choice(DYES)
        if r.random() < 0.5: sp["apron"] = r.choice(LINEN)
        if r.random() < 0.4: sp["under"] = r.choice(LINEN)
    else:
        sp.update(dress=r.choice(["tunic", "tunic", "tunic", "long"]), sleeve=r.choice(["long", "short"]), hose=r.choice([(110, 90, 64), (96, 84, 70), (88, 74, 58), (120, 100, 76)]),
                  head=r.choice(["short", "curly", "coif", "cap", "hat", "hood", "bald", "short"]))
        if sp["head"] == "bald" and age < 40: sp["head"] = "short"
        if sp["head"] == "coif": sp["coif"] = r.choice(LINEN)
        if sp["head"] == "cap": sp["cap"] = r.choice(DYES)
        if sp["head"] == "hat": sp["hat"] = r.choice([(206, 170, 96), (190, 156, 90), (150, 120, 80)])
        if sp["head"] == "hood": sp["hood"] = r.choice(DYES)
        sp["beard"] = r.choice([None, "short", "full", None]) if age < 58 else r.choice(["white", "short", None])
        if sp["beard"] == "short" and age > 58: sp["hair"] = (196, 192, 184)
        if r.random() < 0.4: sp["pouch"] = True
    if r.random() < 0.15: sp["cloak"] = r.choice(DYES)
    return sp


VILLAGERS = []
for i in range(44):
    n = f"vil{i + 1:02d}"; CAST[n] = _gen(i); VILLAGERS.append(n)
POOL = {"m": [n for n in VILLAGERS if CAST[n]["sex"] == "m"] + ["carpintero", "tejedor", "tamborilero"],
        "f": [n for n in VILLAGERS if CAST[n]["sex"] == "f"] + ["moza", "pastora", "anciana"]}
GENERIC = {"aldeano1", "aldeana1", "aldeano2", "aldeana2", "vecino3", "vecina3", "mozo", "viejo"}


def diversify(who, x, g, h):
    if who not in GENERIC: return who
    sx = CAST[who]["sex"]; pool = POOL[sx]
    k = (int(x // 40) * 7 + int(g // 20) * 13 + sum(map(ord, who)) * 3) % len(pool)   # stable across processes
    cand = pool[k]
    if (CAST[who].get("age", 30) >= 60) != (CAST[cand].get("age", 30) >= 60):   # keep old/young roles
        for j in range(len(pool)):
            c2 = pool[(k + j) % len(pool)]
            if (CAST[c2].get("age", 30) >= 60) == (CAST[who].get("age", 30) >= 60): return c2
    return cand
