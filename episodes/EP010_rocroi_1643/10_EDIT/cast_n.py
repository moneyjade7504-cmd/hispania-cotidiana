# -*- coding: utf-8 -*-
"""EP008 Numancia — cast (Character Bible IDs) for the 2nd century BC.
Romans: legionarios (galea + mail + scutum/pilum), officers/consuls (bronze cuirass + red paludamentum),
senators (toga with purple clavus), Escipión Emiliano, Polibio, Cayo Mario, Yugurta, Mancino, Retógenes.
Celtiberians (arévacos of Numancia): long hair, sagum cloaks, torques, caetra + falcata; women, elders, children.
Generated extras: rom01-24 (legionaries) and num01-36 (Numantines) for crowds."""
import random
from civil import CAST, SKIN

RED = (156, 40, 34); BRONZE = (196, 152, 72); WOOL = [(124, 110, 82), (150, 120, 80), (110, 96, 78), (132, 84, 56), (98, 92, 70), (160, 130, 96)]
SAGUM = [(150, 74, 56), (98, 112, 132), (122, 128, 86), (176, 92, 64), (96, 88, 104), (140, 110, 70)]
HAIR = [(40, 30, 24), (60, 40, 28), (92, 58, 36), (120, 70, 40), (150, 96, 52), (30, 24, 20)]

CAST.update({
    # ---- Romans
    "escipion": dict(sex="m", age=50, skin=SKIN[0], hair=(90, 70, 50), head="short", dress="tunic", cloth=(170, 46, 40), trim=(214, 170, 80),
                     cuirass=True, cloak=(150, 34, 30), belt=(120, 80, 40), sleeve="short", hose=(230, 196, 160), shoe=(120, 80, 50), build=1.05, iris=(70, 80, 100)),
    "consul": dict(sex="m", age=46, skin=SKIN[1], hair=(60, 44, 34), head="galea", crest=(240, 236, 226), dress="tunic", cloth=(170, 46, 40), trim=(214, 170, 80),
                   cuirass=True, cloak=(150, 34, 30), belt=(120, 80, 40), sleeve="short", hose=(214, 168, 126), shoe=(120, 80, 50), build=1.08),
    "nobilior": dict(sex="m", age=50, skin=SKIN[0], hair=(150, 140, 130), head="galea", crest=(240, 236, 226), dress="tunic", cloth=(170, 46, 40), cuirass=True,
                     cloak=(120, 30, 40), belt=(120, 80, 40), sleeve="short", hose=(232, 190, 150), shoe=(120, 80, 50), build=1.12),
    "marcelo": dict(sex="m", age=55, skin=SKIN[0], hair=(200, 196, 188), head="short", dress="tunic", cloth=(170, 46, 40), cuirass=True, cloak=(70, 60, 110),
                    belt=(120, 80, 40), sleeve="short", hose=(232, 190, 150), shoe=(120, 80, 50)),
    "pompeyo": dict(sex="m", age=44, skin=SKIN[1], hair=(50, 36, 26), head="short", dress="tunic", cloth=(170, 46, 40), cuirass=True, cloak=(110, 90, 60),
                    belt=(120, 80, 40), sleeve="short", hose=(214, 168, 126), shoe=(120, 80, 50), build=1.15),
    "mancino": dict(sex="m", age=48, skin=SKIN[0], hair=(110, 90, 70), head="short", dress="tunic", cloth=(170, 46, 40), cuirass=True, cloak=(150, 34, 30),
                    belt=(120, 80, 40), sleeve="short", hose=(232, 190, 150), shoe=(120, 80, 50)),
    "mancino_atado": dict(sex="m", age=48, skin=SKIN[0], hair=(110, 90, 70), head="short", dress="tunic", cloth=(226, 216, 190), belt=(150, 130, 100),
                          sleeve="short", hose=(232, 190, 150), shoe=(232, 190, 150)),
    "tgraco": dict(sex="m", age=26, skin=SKIN[1], hair=(80, 56, 36), head="short", dress="tunic", cloth=(170, 46, 40), mail=True, cloak=(110, 40, 50),
                   belt=(120, 80, 40), sleeve="short", hose=(214, 168, 126), shoe=(120, 80, 50)),
    "graco_padre": dict(sex="m", age=45, skin=SKIN[1], hair=(70, 50, 36), head="short", dress="robe", cloth=(236, 230, 214), toga=True, clavus=(110, 40, 90),
                        belt=(236, 230, 214), sleeve="long", shoe=(120, 80, 50)),
    "polibio": dict(sex="m", age=66, skin=SKIN[0], hair=(214, 210, 200), head="short", beard="white", dress="robe", cloth=(196, 186, 160), toga=True,
                    toga_col=(110, 120, 150), belt=(196, 186, 160), sleeve="long", shoe=(120, 80, 50), stoop=4),
    "mario": dict(sex="m", age=23, skin=SKIN[2], hair=(40, 30, 24), head="galea", crest=(30, 24, 20), dress="tunic", cloth=(170, 46, 40), mail=True,
                  belt=(110, 80, 50), sleeve="short", hose=(196, 146, 104), shoe=(110, 72, 44), build=1.1),
    "yugurta": dict(sex="m", age=26, skin=SKIN[3], hair=(24, 20, 18), head="curly", beard="short", dress="tunic", cloth=(214, 196, 150), trim=(150, 40, 90),
                    cloak=(150, 40, 90), belt=(196, 150, 70), sleeve="short", hose=(176, 124, 88), shoe=(120, 80, 50), torque=True),
    "senador1": dict(sex="m", age=60, skin=SKIN[0], hair=(200, 196, 188), head="bald", dress="robe", cloth=(236, 230, 214), toga=True, clavus=(110, 40, 90),
                     belt=(236, 230, 214), sleeve="long", shoe=(120, 50, 40), stoop=5),
    "senador2": dict(sex="m", age=50, skin=SKIN[1], hair=(70, 50, 36), head="short", dress="robe", cloth=(236, 230, 214), toga=True, clavus=(110, 40, 90),
                     belt=(236, 230, 214), sleeve="long", shoe=(120, 50, 40), build=1.15),
    "senador3": dict(sex="m", age=56, skin=SKIN[2], hair=(120, 110, 100), head="short", beard="short", dress="robe", cloth=(230, 222, 204), toga=True, clavus=(110, 40, 90),
                     belt=(230, 222, 204), sleeve="long", shoe=(120, 50, 40)),
    "adivino": dict(sex="m", age=58, skin=SKIN[1], hair=(150, 140, 130), head="hood", hood=(90, 70, 110), beard="full", dress="robe", cloth=(90, 70, 110), belt=(160, 130, 80), sleeve="long", shoe=(100, 66, 40)),
    "comerciante": dict(sex="m", age=40, skin=SKIN[2], hair=(50, 36, 26), head="cap", cap=(150, 110, 60), dress="tunic", cloth=(176, 146, 76), belt=(110, 80, 50), sleeve="short",
                        hose=(196, 146, 104), shoe=(110, 72, 44), pouch=True, build=1.2),
    # ---- Numantines (arévacos)
    "retogenes": dict(cloak_pattern="tartan", border="zigzag", sex="m", age=34, skin=SKIN[2], hair=(60, 40, 28), head="long", beard="full", dress="tunic", cloth=(98, 92, 70), trim=(176, 50, 40),
                      cloak=(70, 60, 50), torque=True, belt=(90, 60, 40), sleeve="long", hose=(110, 90, 64), shoe=(90, 60, 40), build=1.12, iris=(90, 110, 70)),
    "guerrero": dict(pattern="check", cloak_pattern="tartan", border="double", sex="m", age=28, skin=SKIN[1], hair=(92, 58, 36), head="long", beard="short", dress="tunic", cloth=(150, 74, 56), trim=(214, 170, 80),
                     cloak=(98, 112, 132), torque=True, belt=(90, 60, 40), sleeve="short", hose=(122, 110, 82), shoe=(90, 60, 40), build=1.08),
    "anciano_n": dict(sex="m", age=70, skin=SKIN[1], hair=(214, 210, 200), head="long", beard="white", dress="long", cloth=(110, 96, 78), trim=(214, 170, 80),
                      cloak=(140, 110, 70), torque=True, belt=(90, 60, 40), sleeve="long", shoe=(90, 60, 40), stoop=10),
    "herrero_n": dict(sex="m", age=40, skin=SKIN[3], hair=(30, 24, 20), head="long", beard="full", dress="tunic", cloth=(80, 64, 56), apron=(120, 86, 56),
                      belt=(130, 90, 56), sleeve="short", hose=(70, 60, 52), shoe=(90, 60, 40), build=1.2),
    "alfarera": dict(sex="f", age=36, skin=SKIN[2], hair=(60, 40, 28), head="toca", toca=(110, 90, 70), dress="long", cloth=(176, 92, 64), trim=(214, 170, 80),
                     apron=(200, 180, 140), belt=(90, 60, 40), sleeve="long", shoe=(90, 60, 40), torque=True),
    "numantina": dict(border="meander", cloak_pattern="stripes_v", sex="f", age=28, skin=SKIN[1], hair=(92, 58, 36), head="braid", dress="long", cloth=(98, 112, 132), trim=(214, 170, 80), cloak=(150, 74, 56),
                      belt=(110, 80, 50), sleeve="long", shoe=(90, 60, 40), torque=True),
    "nino_n": dict(sex="m", age=9, skin=SKIN[1], hair=(120, 70, 40), head="long", dress="tunic", cloth=(186, 146, 76), belt=(110, 80, 50), sleeve="long", hose=(120, 100, 76), shoe=(118, 80, 50)),
    "nina_n": dict(sex="f", age=7, skin=SKIN[2], hair=(60, 40, 28), head="braid", dress="long", cloth=(122, 128, 86), belt=(120, 90, 60), sleeve="long", shoe=(118, 80, 50)),
})


def _rom(i):
    r = random.Random(500 + i * 13)
    return dict(sex="m", age=r.choice([19, 22, 25, 28, 32, 36, 40]), skin=r.choice(SKIN), hair=r.choice(HAIR), head="galea",
                crest=r.choice([(30, 24, 20), (150, 34, 30), (30, 24, 20), (230, 226, 216)]), dress="tunic", cloth=(170 + r.randint(-12, 10), 48, 40),
                mail=True, belt=(110, 80, 50), sleeve="short", hose=r.choice(SKIN), shoe=(110, 72, 44), build=r.choice([1.0, 1.06, 1.12]),
                beard=r.choice([None, None, None, "short"]), _gen=True)


def _num(i):
    r = random.Random(900 + i * 19); fem = i % 3 == 2; age = r.choice([16, 20, 24, 30, 36, 44, 52, 62, 70])
    hair = (210, 206, 200) if age > 58 else r.choice(HAIR)
    sp = dict(sex="f" if fem else "m", age=age, skin=r.choice(SKIN), hair=hair, cloth=r.choice(WOOL + SAGUM), trim=r.choice([(214, 170, 80), (176, 50, 40), (70, 100, 150), (120, 150, 90)]),
              belt=r.choice([(90, 60, 40), (110, 80, 50)]), shoe=(90, 60, 40), build=r.choice([0.95, 1.0, 1.08, 1.15]), torque=r.random() < 0.6, _gen=True)
    if age > 58: sp["stoop"] = r.choice([6, 10])
    if fem:
        sp.update(dress="long", sleeve="long", head=r.choice(["braid", "toca", "long", "bun"]))
        if sp["head"] == "toca": sp["toca"] = r.choice([(110, 90, 70), (150, 120, 80), (84, 76, 70)])
        if r.random() < 0.4: sp["cloak"] = r.choice(SAGUM)
    else:
        sp.update(dress=r.choice(["tunic", "tunic", "long"]), sleeve=r.choice(["long", "short"]), hose=r.choice(WOOL), head=r.choice(["long", "long", "curly", "short"]),
                  beard=r.choice(["short", "full", None]) if age <= 58 else "white", cloak=r.choice(SAGUM) if r.random() < 0.6 else None)
    return sp


ROMANS = []
for i in range(24):
    CAST[f"rom{i + 1:02d}"] = _rom(i); ROMANS.append(f"rom{i + 1:02d}")
NUMS = []
for i in range(36):
    CAST[f"num{i + 1:02d}"] = _num(i); NUMS.append(f"num{i + 1:02d}")
NUM_M = [n for n in NUMS if CAST[n]["sex"] == "m"]; NUM_F = [n for n in NUMS if CAST[n]["sex"] == "f"]
