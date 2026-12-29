# -*- coding: utf-8 -*-
"""EP010 cast (Rocroi 1643): named figures + 1640s troop generators (red sash = Spain, white sash = France)."""
import random, zlib
from civil import CAST, SKIN
import outfits

RED = (176, 40, 36); WHITE = (244, 242, 234); BLACK = (34, 32, 36); BUFF = (196, 164, 112); BLUE_FR = (44, 72, 150); GOLD = (214, 172, 70)
CAST.update({
    "fontaine": dict(sex="m", age=67, skin=SKIN[0], hair=(220, 216, 208), head="chambergo", cap=BLACK, plume=WHITE, beard="white", dress="tunic", cloth=(60, 56, 64),
                     armor="breast", sash=RED, valona=WHITE, belt=(90, 60, 40), sleeve="long", hose=(60, 56, 64), shoe=(50, 40, 34), stoop=6),
    "melo": dict(sex="m", age=46, skin=SKIN[1], hair=(40, 32, 26), head="chambergo", cap=BLACK, plume=RED, beard="short", dress="tunic", cloth=(50, 44, 50), armor="breast",
                 sash=RED, golilla=WHITE, belt=GOLD, sleeve="long", hose=(50, 44, 50), shoe=(40, 34, 30), chain=True),
    "enghien": dict(sex="m", age=21, skin=SKIN[0], hair=(100, 70, 44), longhair=True, head="chambergo", cap=(60, 50, 40), plume=WHITE, dress="tunic", cloth=BUFF, armor="breast",
                    sash=WHITE, valona=WHITE, belt=(90, 60, 40), sleeve="long", hose=(150, 120, 80), shoe=(70, 50, 36)),
    "enghien_casco": dict(sex="m", age=21, skin=SKIN[0], hair=(100, 70, 44), longhair=True, head="zischagge", dress="tunic", cloth=BUFF, armor="breast", sash=WHITE,
                          belt=(90, 60, 40), sleeve="long", hose=(150, 120, 80), shoe=(70, 50, 36)),
    "conde_es": dict(sex="m", age=35, skin=SKIN[0], hair=(90, 64, 40), longhair=True, head="chambergo", cap=BLACK, plume=RED, dress="tunic", cloth=BUFF, armor="breast",
                     sash=RED, valona=WHITE, belt=(90, 60, 40), sleeve="long", hose=(150, 120, 80), shoe=(70, 50, 36)),
    "gassion": dict(sex="m", age=34, skin=SKIN[1], hair=(50, 36, 28), longhair=True, head="chambergo", cap=(50, 40, 34), plume=BLUE_FR, beard="short", dress="tunic", cloth=BUFF,
                    armor="breast", sash=WHITE, belt=(90, 60, 40), sleeve="long", hose=(120, 90, 60), shoe=(60, 44, 34)),
    "ferte": dict(sex="m", age=43, skin=SKIN[0], hair=(90, 70, 50), longhair=True, head="zischagge", beard="short", dress="tunic", cloth=BUFF, armor="breast", sash=WHITE, sleeve="long",
                  hose=(120, 90, 60), shoe=(60, 44, 34)),
    "isenburg": dict(sex="m", age=45, skin=SKIN[0], hair=(150, 120, 80), head="zischagge", beard="full", dress="tunic", cloth=(110, 90, 60), armor="breast", sash=RED, sleeve="long",
                     hose=(90, 70, 50), shoe=(50, 40, 34)),
    "alburquerque": dict(sex="m", age=24, skin=SKIN[1], hair=(40, 30, 24), longhair=True, head="chambergo", cap=BLACK, plume=RED, beard="short", dress="tunic", cloth=(120, 40, 40),
                         armor="breast", sash=RED, valona=WHITE, sleeve="long", hose=(60, 50, 44), shoe=(40, 34, 30)),
    "felipe4": dict(sex="m", age=38, skin=SKIN[0], hair=(180, 140, 80), longhair=True, head="short", beard="short", dress="robe", cloth=BLACK, golilla=WHITE, chain=True, sleeve="long",
                    shoe=(30, 28, 30), trim=(60, 56, 64)),
    "luis13": dict(sex="m", age=41, skin=SKIN[0], hair=(40, 30, 26), longhair=True, head="short", beard="short", dress="robe", cloth=BLUE_FR, fleur=GOLD, trim=GOLD, valona=WHITE,
                   sleeve="long", shoe=(40, 34, 30), weak_=True),
    "luis14": dict(sex="m", age=4, skin=SKIN[0], hair=(150, 110, 70), longhair=True, head="short", dress="robe", cloth=BLUE_FR, trim=GOLD, valona=WHITE, sleeve="long", shoe=(40, 34, 30)),
    "ana": dict(sex="f", age=41, skin=SKIN[0], hair=(150, 110, 70), head="bun", dress="long", cloth=(30, 28, 34), trim=GOLD, valona=WHITE, sleeve="long", chain=True),
    "mazarino": dict(sex="m", age=41, skin=SKIN[1], hair=(40, 32, 26), head="cardinal", beard="short", dress="robe", cloth=(176, 30, 40), trim=(240, 236, 226), sleeve="long", shoe=(110, 30, 40)),
    "beck": dict(sex="m", age=55, skin=SKIN[0], hair=(150, 140, 130), head="chambergo", cap=BLACK, plume=RED, beard="full", dress="tunic", cloth=(80, 70, 60), armor="breast", sash=RED,
                 sleeve="long", hose=(70, 60, 50), shoe=(50, 40, 34)),
    "renaudot": dict(sex="m", age=57, skin=SKIN[0], hair=(160, 150, 140), longhair=True, head="cap", cap=BLACK, beard="short", dress="robe", cloth=(40, 36, 40), valona=WHITE, sleeve="long",
                     shoe=(40, 34, 30)),
    "desertor": dict(sex="m", age=26, skin=SKIN[1], hair=(60, 44, 30), head="chambergo", cap=(90, 80, 60), dress="tunic", cloth=(110, 96, 70), sleeve="long", hose=(90, 70, 50),
                     shoe=(60, 44, 34), patch=True),
    "soldado_hoy": dict(sex="m", age=24, skin=SKIN[1], hair=(40, 30, 24), head="cap", cap=(80, 90, 60), dress="shirt", cloth=(96, 104, 70), belt=(60, 56, 40), sleeve="long",
                        hose=(96, 104, 70), shoe=(40, 36, 30)),
})

EARTH = [(150, 120, 80), (110, 60, 40), (90, 100, 70), (130, 110, 90), (120, 80, 60), (100, 90, 110), (160, 140, 100), (80, 70, 60)]
HATS = [(40, 36, 34), (70, 56, 40), (90, 76, 56), (50, 44, 40)]


def _base(r):
    return dict(sex="m", age=r.randint(20, 48), skin=SKIN[r.randint(0, 2)], hair=r.choice([(40, 30, 24), (70, 50, 34), (110, 80, 50), (30, 24, 20), (150, 110, 70)]),
                beard=r.choice([None, "short", "short", "full"]), belt=(90, 60, 40), sleeve="long", shoe=(60, 44, 34))


def make(kind, i):
    """mosquetero | piquero43 | coracero_es | coracero_fr | mosquetero_fr | piquero_fr | artillero43 | valon | italiano | caballero_fr"""
    r = random.Random(zlib.crc32(f"{kind}{i}".encode())); sp = _base(r); key = f"{kind}_{i:02d}"
    if kind in ("mosquetero", "mosquetero_fr", "valon", "italiano"):
        fr = kind.endswith("_fr")
        sp.update(head=r.choice(["chambergo", "chambergo", "morion"]), cap=r.choice(HATS), plume=r.choice([None, RED if not fr else WHITE]), dress="tunic", cloth=r.choice(EARTH),
                  hose=r.choice(EARTH), sash=WHITE if fr else RED, valona=r.choice([None, WHITE]), longhair=r.random() < 0.5)
        kit = (None, "musket")
    elif kind in ("piquero43", "piquero_fr"):
        fr = kind.endswith("_fr")
        sp.update(head="morion", plume=r.choice([None, RED if not fr else WHITE]), dress="tunic", cloth=r.choice(EARTH), hose=r.choice(EARTH), armor="breast", sash=WHITE if fr else RED)
        kit = (None, "pike")
    elif kind in ("coracero_es", "coracero_fr", "caballero_fr"):
        fr = kind != "coracero_es"
        sp.update(head="zischagge" if r.random() < 0.7 else "chambergo", cap=r.choice(HATS), plume=WHITE if fr else RED, dress="tunic", cloth=BUFF, armor="breast",
                  sash=WHITE if fr else RED, hose=(120, 90, 60), longhair=r.random() < 0.6, shoe=(70, 50, 36))
        kit = (None, "pistol")
    elif kind == "artillero43":
        sp.update(head=r.choice(["cap", "chambergo"]), cap=r.choice(HATS), dress="tunic", cloth=r.choice(EARTH), hose=r.choice(EARTH), sleeve="short", sash=RED)
        kit = (None, None)
    else:
        raise KeyError(kind)
    CAST[key] = sp; outfits.KIT[key] = kit
    return key


def ensure(key):
    if key in CAST: return key
    kind, _, nn = key.rpartition("_")
    if nn.isdigit(): make(kind, int(nn))
    return key
