# -*- coding: utf-8 -*-
"""EP009 cast (Pavía 1525): named figures + generated troop types. Colours stay inside the ink palette family."""
import random, zlib
from civil import CAST, SKIN
import outfits

BLUE_FR = (44, 72, 150); GOLDC = (214, 172, 70); RED_IMP = (176, 40, 36); BLACK = (34, 32, 36)
CAST.update({
    # Francisco I: tall, long nose, dark beard; armour under a blue surcoat with golden fleurs-de-lis; armet with white plumes in battle
    "francisco": dict(sex="m", age=30, skin=SKIN[0], hair=(52, 36, 26), head="bonnet", cap=BLACK, plume=(246, 244, 236), beard="short", dress="tunic",
                      cloth=BLUE_FR, armor="plate", surcoat=BLUE_FR, fleur=GOLDC, trim=GOLDC, cloak=BLUE_FR, cloak_fleur=True, belt=GOLDC, sleeve="long", shoe=(60, 50, 44), build=1.12, chain=True),
    "francisco_helm": dict(sex="m", age=30, skin=SKIN[0], hair=(52, 36, 26), head="armet", plume=(246, 244, 236), crown=True, beard="short", dress="tunic",
                           cloth=BLUE_FR, armor="plate", surcoat=BLUE_FR, fleur=GOLDC, trim=GOLDC, belt=GOLDC, sleeve="long", build=1.12),
    "francisco_preso": dict(sex="m", age=31, skin=SKIN[0], hair=(52, 36, 26), head="short", beard="short", dress="robe", cloth=(70, 64, 84), trim=GOLDC, sleeve="long",
                            shoe=(60, 50, 44), build=1.08, ruff=(240, 236, 226)),
    # Carlos V at 25: prominent jaw, fair hair, black bonnet, Golden Fleece chain
    "carlos": dict(sex="m", age=25, skin=SKIN[0], hair=(170, 130, 70), head="bonnet", cap=BLACK, dress="robe", cloth=BLACK, trim=GOLDC, cloak=(30, 28, 34), belt=GOLDC,
                   sleeve="long", shoe=(40, 36, 34), chain=True, ruff=(240, 236, 226)),
    "leyva": dict(sex="m", age=45, skin=SKIN[1], hair=(60, 50, 44), head="bonnet", cap=(80, 30, 30), beard="full", dress="tunic", cloth=(120, 40, 36), armor="breast",
                  cross="borgona", belt=(90, 60, 40), sleeve="long", hose=(70, 50, 40), shoe=(60, 44, 34), stoop=4),
    "pescara": dict(sex="m", age=35, skin=SKIN[1], hair=(40, 30, 26), head="morion", plume=(196, 36, 30), beard="short", dress="tunic", cloth=(130, 40, 40), armor="breast",
                    cross="borgona", belt=(110, 80, 50), sleeve="long", hose=(150, 40, 36), shoe=(60, 44, 34), cloak=(150, 40, 36)),
    "lannoy": dict(sex="m", age=38, skin=SKIN[0], hair=(120, 90, 60), head="bonnet", cap=(30, 30, 40), beard="full", dress="tunic", cloth=(60, 60, 80), armor="plate",
                   cross="borgona", belt=GOLDC, sleeve="long", chain=True),
    "borbon": dict(sex="m", age=35, skin=SKIN[0], hair=(70, 50, 34), head="bonnet", cap=(40, 30, 60), beard="short", dress="tunic", cloth=(90, 50, 110), armor="breast",
                   cross="borgona", belt=GOLDC, sleeve="long", cloak=(90, 50, 110)),
    "frundsberg": dict(sex="m", age=52, skin=SKIN[0], hair=(200, 190, 170), head="beret", cap=(70, 40, 30), plume=(196, 36, 30), plume2=(240, 236, 226), beard="white", dress="tunic",
                       cloth=(150, 40, 36), slashed=(236, 214, 150), pluder=(150, 40, 36), hose=(236, 214, 150), hose2=(150, 40, 36), belt=(90, 60, 40), sleeve="long", build=1.25),
    "urbieta": dict(sex="m", age=28, skin=SKIN[1], hair=(40, 30, 24), head="morion", beard="short", dress="tunic", cloth=(150, 120, 80), armor="breast", cross="borgona",
                    belt=(90, 60, 40), sleeve="long", hose=(120, 90, 60), shoe=(70, 50, 36)),
    "davila": dict(sex="m", age=30, skin=SKIN[2], hair=(30, 24, 20), head="cabasset", beard="full", dress="tunic", cloth=(110, 60, 40), cross="borgona",
                   belt=(90, 60, 40), sleeve="long", hose=(90, 70, 50), shoe=(70, 50, 36)),
    "pita": dict(sex="m", age=26, skin=SKIN[1], hair=(110, 70, 40), head="morion", dress="tunic", cloth=(90, 100, 70), armor="breast", cross="borgona",
                 belt=(90, 60, 40), sleeve="long", hose=(110, 100, 80), shoe=(70, 50, 36)),
    "margarita": dict(sex="f", age=33, skin=SKIN[0], hair=(90, 60, 40), head="toca", toca=(30, 28, 34), dress="long", cloth=(50, 40, 70), trim=GOLDC, sleeve="long",
                      under=(240, 236, 226), cloak=(40, 34, 50), chain=True),
    "luisa": dict(sex="f", age=48, skin=SKIN[0], hair=(150, 140, 130), head="toca", toca=(240, 236, 226), dress="long", cloth=(30, 28, 34), sleeve="long", under=(240, 236, 226)),
    "principe1": dict(sex="m", age=8, skin=SKIN[0], hair=(90, 60, 40), head="bonnet", cap=BLACK, plume=(246, 244, 236), dress="tunic", cloth=BLUE_FR, trim=GOLDC, sleeve="long",
                      hose=(240, 236, 226), shoe=(60, 50, 44)),
    "principe2": dict(sex="m", age=7, skin=SKIN[0], hair=(70, 50, 34), head="bonnet", cap=BLACK, dress="tunic", cloth=(110, 40, 60), trim=GOLDC, sleeve="long",
                      hose=(240, 236, 226), shoe=(60, 50, 44)),
    "cronista": dict(sex="m", age=55, skin=SKIN[0], hair=(150, 140, 130), head="cap", cap=(40, 36, 40), dress="robe", cloth=(60, 50, 44), sleeve="long", shoe=(60, 44, 34)),
})

# ---- troop generators (each call -> a new individual, same uniform logic)
def _base(r, sex="m"):
    return dict(sex=sex, age=r.randint(19, 45), skin=SKIN[r.randint(0, 2)], hair=r.choice([(40, 30, 24), (70, 50, 34), (110, 80, 50), (30, 24, 20), (150, 110, 70)]),
                beard=r.choice([None, "short", "short", "full"]), belt=(90, 60, 40), sleeve="long", shoe=(70, 50, 36))

EARTH = [(150, 120, 80), (110, 60, 40), (90, 100, 70), (130, 110, 90), (120, 80, 60), (100, 90, 110), (160, 140, 100)]
BRIGHT = [(176, 40, 36), (230, 200, 120), (60, 80, 150), (40, 110, 70), (200, 110, 40), (236, 230, 214), (110, 40, 90)]


def make(kind, i):
    """kind: arcabucero | piquero_es | lansquenete | gendarme | suizo | artillero_fr | zapador | rodelero | caballero_fr_pie"""
    r = random.Random(zlib.crc32(f"{kind}{i}".encode())); sp = _base(r); key = f"{kind}_{i:02d}"
    c = r.choice(EARTH)
    if kind in ("arcabucero", "piquero_es", "zapador", "rodelero"):
        sp.update(head=r.choice(["morion", "morion", "cabasset", "kettle"]) if kind != "zapador" else r.choice(["cap", "kettle", "short"]),
                  dress="tunic", cloth=c, hose=r.choice(EARTH), cross="borgona", plume=r.choice([None, None, (196, 36, 30)]))
        if kind == "piquero_es": sp["armor"] = "breast"
        if kind == "rodelero": sp["armor"] = "breast"
        if kind == "zapador": sp.update(cross=None, sleeve="short")
        kit = {"arcabucero": (None, "arquebus"), "piquero_es": (None, "pike"), "zapador": (None, "pick"), "rodelero": ("rodela", "estoque")}[kind]
    elif kind in ("lansquenete", "suizo"):
        a, b = r.sample(BRIGHT, 2)
        sp.update(head=r.choice(["beret", "beret", "morion"]), cap=r.choice([(60, 40, 40), (40, 40, 60), (110, 40, 40), (30, 30, 30)]), plume=r.choice(BRIGHT), plume2=r.choice(BRIGHT),
                  dress="tunic", cloth=a, slashed=b, pluder=a, hose=b, hose2=a, build=r.choice([1.0, 1.1, 1.2]))
        if kind == "lansquenete": sp["cross"] = "borgona"
        else: sp["cross"] = "blanca"
        kit = (None, r.choice(["pike", "pike", "pike", "halberd", "montante"]))
    elif kind == "gendarme":
        sp.update(head="armet", plume=r.choice([(246, 244, 236), (44, 72, 150), (196, 160, 60)]), dress="tunic", cloth=BLUE_FR, armor="plate",
                  surcoat=r.choice([BLUE_FR, (150, 40, 40), (240, 236, 226)]), cross="blanca")
        kit = (None, "lance")
    elif kind == "caballero_fr_pie":
        sp.update(head="armet", plume=(246, 244, 236), dress="tunic", cloth=BLUE_FR, armor="plate", surcoat=BLUE_FR, cross="blanca")
        kit = (None, "estoque")
    elif kind == "artillero_fr":
        sp.update(head=r.choice(["cap", "kettle"]), cap=(60, 50, 44), dress="tunic", cloth=r.choice(EARTH), hose=r.choice(EARTH), cross="blanca", sleeve="short")
        kit = (None, "rammer")
    else:
        raise KeyError(kind)
    CAST[key] = sp; outfits.KIT[key] = kit
    return key


def squad(kind, n, start=0): return [make(kind, start + k) for k in range(n)]
