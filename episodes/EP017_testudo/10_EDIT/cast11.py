# -*- coding: utf-8 -*-
"""v9 (EP011 «La pica») — ERA-AWARE cast. Every kind / named person carries the years its clothes are right for; Shot(yr=...)
is checked against ERA at load time, so a morion can never walk into 1503 again.
  4th c. BC  falangita · 12-14th c.  caballero_med · 1495-1503  *95 · 1522  *22 · 1536-1600  coselete / arcabucero36 / pica_seca /
  mosquetero67 · 1643  cast43 · 1704  fusilero04 · today  host"""
import random, zlib
from civil import CAST, SKIN
import outfits, cast25, cast43

RED = (176, 40, 36); WHITE = (240, 236, 226); BLACK = (34, 32, 36); GOLD = (214, 172, 70); BUFF = (196, 164, 112); BLUE = (44, 72, 150)
EARTH = [(150, 120, 80), (110, 60, 40), (90, 100, 70), (130, 110, 90), (120, 80, 60), (100, 90, 110), (80, 70, 60)]
BRIGHT = [(176, 40, 36), (226, 190, 96), (60, 80, 150), (40, 110, 70), (200, 110, 40), (110, 40, 90)]
HAIRS = [(40, 30, 24), (70, 50, 34), (110, 80, 50), (30, 24, 20), (150, 110, 70)]

ERA = {   # kind or person -> (first year, last year)
    "falangita": (-360, -150), "caballero_med": (1180, 1400), "suizo95": (1440, 1505), "suizo22": (1506, 1535), "rodelero95": (1490, 1515), "piquero95": (1490, 1515),
    "arcabucero03": (1495, 1515), "arcabucero22": (1516, 1535), "piquero22": (1516, 1535), "lansquenete22": (1500, 1555), "gendarme": (1485, 1560),
    "coselete": (1536, 1610), "arcabucero36": (1536, 1600), "pica_seca": (1536, 1630), "mosquetero67": (1567, 1625), "fusilero04": (1700, 1725), "fusilero_eu": (1685, 1720), "piquero99": (1690, 1704),
    "gran_capitan": (1494, 1515), "lautrec": (1515, 1528), "colonna": (1500, 1523), "carlos36": (1530, 1545), "secretario36": (1520, 1560), "londono": (1560, 1570), "eguiluz": (1580, 1596),
    "felipe5": (1700, 1730), "host": (2000, 2100), "publico": (2000, 2100), "publica": (2000, 2100), "francisco_helm": (1515, 1526), "francisco": (1515, 1526),
}
for k in ("piquero43", "mosquetero", "coracero_es", "coracero_fr", "valon", "italiano", "piquero_fr", "mosquetero_fr", "caballero_fr"): ERA[k] = (1625, 1665)
for k in ("enghien", "enghien_casco", "fontaine", "melo", "gassion"): ERA[k] = (1640, 1650)
for k in ("urbieta", "davila", "pita"): ERA[k] = (1520, 1530)

CAST.update({
    "gran_capitan": dict(sex="m", age=48, skin=SKIN[1], hair=(60, 46, 36), longhair=True, head="bonnet", cap=(120, 30, 34), dress="tunic", cloth=(120, 30, 34), armor="plate", surcoat=(150, 36, 38),
                         trim=GOLD, cloak=(120, 30, 34), belt=GOLD, sleeve="long", chain=True, shoe=(60, 46, 36), build=1.08),
    "lautrec": dict(sex="m", age=37, skin=SKIN[0], hair=(66, 46, 32), head="bonnet", cap=BLUE, plume=WHITE, beard="full", dress="tunic", cloth=BLUE, armor="plate", cross="blanca", belt=GOLD, sleeve="long",
                    cloak=BLUE, shoe=(50, 40, 34)),
    "colonna": dict(sex="m", age=70, skin=SKIN[1], hair=(214, 210, 202), head="bonnet", cap=BLACK, beard="white", dress="tunic", cloth=(96, 30, 40), armor="breast", cross="borgona", chain=True, belt=GOLD,
                    sleeve="long", cloak=(96, 30, 40), hose=(60, 50, 50), shoe=(50, 40, 34), stoop=4),
    "carlos36": dict(sex="m", age=36, skin=SKIN[0], hair=(130, 92, 52), head="bonnet", cap=BLACK, plume=WHITE, beard="full", dress="tunic", cloth=BLACK, pluder=BLACK, slashed=GOLD, cloak=(40, 34, 40),
                     trim=GOLD, chain=True, ruff=WHITE, belt=GOLD, sleeve="long", hose=WHITE, shoe=BLACK),
    "secretario36": dict(sex="m", age=50, skin=SKIN[1], hair=(90, 80, 70), head="cap", cap=BLACK, beard="short", dress="robe", cloth=(70, 50, 44), sleeve="long", shoe=BLACK),
    "londono": dict(sex="m", age=54, skin=SKIN[1], hair=(120, 108, 96), head="short", beard="full", dress="tunic", cloth=(54, 40, 40), armor="breast", cross="borgona", pluder=(120, 36, 36), slashed=(226, 190, 96),
                    ruff=WHITE, belt=(90, 60, 40), sleeve="long", hose=(120, 36, 36), shoe=BLACK),
    "eguiluz": dict(sex="m", age=46, skin=SKIN[2], hair=(44, 34, 28), head="bonnet", cap=BLACK, plume=RED, beard="short", dress="tunic", cloth=(60, 74, 60), pluder=(60, 74, 60), slashed=(220, 200, 150),
                    cross="borgona", ruff=WHITE, belt=(90, 60, 40), sleeve="long", hose=(60, 60, 54), shoe=BLACK),
    "felipe5": dict(sex="m", age=21, skin=SKIN[0], hair=(176, 140, 92), longhair=True, head="tricornio", cap=BLACK, band=GOLD, dress="tunic", cloth=(44, 60, 130), trim=GOLD, valona=WHITE, sash=(60, 110, 190),
                    belt=GOLD, sleeve="long", hose=WHITE, shoe=BLACK),
    "host": dict(sex="m", age=42, skin=SKIN[1], hair=(62, 46, 34), head="short", beard="short", dress="shirt", cloth=(62, 84, 92), belt=(80, 56, 40), sleeve="long", hose=(58, 56, 62), shoe=(70, 50, 38), patch=None),
    "publico": dict(sex="m", age=30, skin=SKIN[2], hair=(36, 28, 24), head="curly", dress="shirt", cloth=(196, 110, 60), belt=(60, 50, 44), sleeve="short", hose=(60, 72, 104), shoe=(220, 216, 206)),
    "publica": dict(sex="f", age=27, skin=SKIN[0], hair=(96, 60, 38), head="bun", dress="shirt", cloth=(90, 130, 110), belt=(60, 50, 44), sleeve="short", hose=(56, 60, 84), shoe=(220, 216, 206)),
})
KINDS = {"falangita", "caballero_med", "suizo95", "suizo22", "rodelero95", "piquero95", "arcabucero03", "arcabucero22", "piquero22", "lansquenete22", "coselete", "arcabucero36", "pica_seca", "mosquetero67",
         "fusilero04", "fusilero_eu", "piquero99"}


def make(kind, i):
    if kind not in KINDS: return cast43.make(kind, i) if kind in ERA and ERA[kind][0] == 1625 else cast25.make(kind, i)
    r = random.Random(zlib.crc32(f"v11{kind}{i}".encode())); key = f"{kind}_{i:02d}"
    sp = dict(sex="m", age=r.randint(20, 46), skin=SKIN[r.randint(0, 2)], hair=r.choice(HAIRS), beard=r.choice([None, "short", "full"]), belt=(90, 60, 40), sleeve="long", shoe=(64, 46, 34),
              dress="tunic", cloth=r.choice(EARTH), hose=r.choice(EARTH), build=r.choice([0.96, 1.0, 1.06]))
    k = (None, None)
    if kind == "falangita":      # Macedonian phalanx: conical/Phrygian helmet, bronze corselet, bare legs, sarissa
        sp.update(head="frigio", cuirass=True, cloth=(160, 44, 40), sleeve="short", hose=sp["skin"], shoe=(120, 84, 54)); k = (None, "pike")
    elif kind == "caballero_med":   # great helm, mail, heraldic surcoat
        c = r.choice(BRIGHT); sp.update(head="yelmo", mail=True, cloth=c, surcoat=c, hose=(132, 134, 138), trim=WHITE); k = (None, "lance")
    elif kind in ("suizo95", "suizo22"):   # Swiss: white cross, parti-coloured hose; big slashes only after ~1505
        a, b = r.sample(BRIGHT, 2); sp.update(head=r.choice(["cap", "kettle", "celada"]) if kind == "suizo95" else r.choice(["beret", "beret", "celada"]), cap=r.choice([(60, 40, 40), RED, (40, 40, 60)]),
                                              plume=r.choice([None, WHITE, RED]), cloth=a, hose=a, hose2=b, cross="blanca", beard=r.choice([None, "short"]))
        if kind == "suizo22": sp.update(slashed=b, pluder=a)
        k = (None, "pike")
    elif kind == "rodelero95": sp.update(head=r.choice(["celada", "kettle"]), armor="breast", cloth=r.choice([(140, 40, 38), (110, 60, 40)])); k = ("rodela", "estoque")
    elif kind == "piquero95": sp.update(head=r.choice(["celada", "kettle", "celada"]), armor=r.choice(["breast", None]), cloth=r.choice([(140, 40, 38), (120, 80, 60), (150, 120, 80)])); k = (None, "pike")
    elif kind in ("arcabucero03", "arcabucero22"):
        sp.update(head=r.choice(["cap", "celada", "bonnet"]), cap=r.choice([(120, 34, 34), BLACK, (80, 64, 48)]), cross="borgona" if kind == "arcabucero22" else None, cloth=r.choice([(140, 40, 38), (110, 60, 40), (90, 100, 70), (120, 80, 60)]))
        k = (None, "arquebus")
    elif kind == "piquero22": sp.update(head=r.choice(["celada", "kettle", "celada"]), armor="breast", cross="borgona"); k = (None, "pike")
    elif kind == "lansquenete22":
        a, b = r.sample(BRIGHT, 2); sp.update(head="beret", cap=r.choice([(60, 40, 40), BLACK]), plume=r.choice(BRIGHT), plume2=WHITE, cloth=a, slashed=b, pluder=a, hose=b, hose2=a, cross="borgona"); k = (None, "pike")
    elif kind == "coselete":     # half armour: peto, espaldar, escarcelas, morrión
        c = r.choice([(150, 44, 38), (60, 70, 90), (120, 90, 50), (80, 90, 66)]); sp.update(head="morion", plume=r.choice([None, RED, WHITE]), armor="breast", pluder=c, slashed=(226, 200, 140), cloth=c, hose=c, cross="borgona", ruff=WHITE)
        k = (None, "pike")
    elif kind == "pica_seca":    # same pike, no armour at all
        sp.update(head=r.choice(["bonnet", "cap", "short"]), cap=r.choice([BLACK, (90, 70, 50)]), cross="borgona", patch=r.random() < 0.6, cloth=r.choice(EARTH)); k = (None, "pike")
    elif kind == "arcabucero36":
        c = r.choice([(150, 44, 38), (90, 100, 70), (120, 80, 50), (70, 70, 100)]); sp.update(head=r.choice(["morion", "bonnet", "morion"]), cap=BLACK, plume=r.choice([None, RED]), cloth=c, pluder=c, slashed=(226, 200, 140), hose=r.choice(EARTH), cross="borgona")
        k = (None, "arquebus")
    elif kind == "mosquetero67":
        c = r.choice([(120, 36, 36), (70, 80, 60), (100, 74, 44)]); sp.update(head="chambergo", cap=r.choice([BLACK, (80, 60, 40)]), plume=r.choice([RED, WHITE]), cloth=c, pluder=c, slashed=(226, 200, 140), cross="borgona"); k = (None, "musket")
    elif kind in ("fusilero04", "fusilero_eu"):   # regiments: tricorne, knee-length coat with coloured cuffs, cravat, gaiters, cross-belt
        es = kind == "fusilero04"; sp.update(head="tricornio", cap=BLACK, band=WHITE if es else GOLD, cloth=(226, 218, 198) if es else (54, 74, 128), trim=RED, valona=WHITE, sash=BUFF, hose=WHITE, shoe=BLACK, longhair=True,
                                             beard=None, skin=SKIN[r.randint(0, 1)]); k = (None, "fusil")
    elif kind == "piquero99": sp.update(head="chambergo", cap=BLACK, cloth=r.choice([(150, 60, 46), (110, 96, 76)]), valona=WHITE, hose=(150, 120, 90), longhair=True); k = (None, "pike")
    CAST[key] = sp; outfits.KIT[key] = k
    return key


def era_of(who):
    if who in ERA: return ERA[who]
    k = who.rsplit("_", 1)[0]; return ERA.get(k)


def check(shots):
    """[(name, year, who, era)] costumes that do not fit the year of their shot"""
    bad = []
    for nm, yr, whos in shots:
        for w in whos:
            e = era_of(w)
            if e is None: bad.append((nm, yr, w, "no era declared"))
            elif not any(e[0] <= y <= e[1] for y in (yr if isinstance(yr, (list, tuple)) else [yr])): bad.append((nm, yr, w, e))
    return bad
