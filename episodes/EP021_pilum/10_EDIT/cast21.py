# -*- coding: utf-8 -*-
"""v21 cast of EP021 «El pilum»: the Helvetian with the javelin in his shield and his neighbour (58 BC), Helvetii in checked trousers and iron helmets, Caesar and the veterans of his legions, Popilius and his men of 350 BC,
Saguntines, Hannibal before he lost the eye and his Carthaginians in linen (219 BC), Iberians with the soliferreum, Silanus (207 BC), Pullo and Vorenus in the winter of 54 BC, Marius before Vercellae (101 BC), a smith and testers of our time"""
import random, zlib
from fig3 import S, STEEL, BRONZE, GOLD, WHITE, BLACK, RED, LEATHER
from act3 import CASTX, KITX, SHX
import cast11, cast12, cast20, gym21
from cast12 import SK, HR
from cast14 import CAL, OFI
from cast17 import BAR
from cast18 import lus, tr, tg, LK, LH, LIN, BD
from cast19 import MOD
from cast20 import PK, PUR, NEG
HB = dict(legs="bracae", puff=False, belt=LEATHER, shoe=(104, 76, 52))
N = {
    "helv": S(age=31, skin=(226, 180, 144), hair=(178, 112, 60), style="bob", beard="mustache", hat=("agen", (164, 168, 178)), torso="sayo", c1=(96, 118, 92), plaid=(206, 170, 96), c2=(134, 88, 60), torc=True, vaina="gala", build=1.08, tall=1.04, **HB),
    "helv_s": S(age=31, skin=(226, 180, 144), hair=(178, 112, 60), style="bob", beard="mustache", torso="sayo", c1=(96, 118, 92), plaid=(206, 170, 96), c2=(134, 88, 60), torc=True, vaina="gala", dirt=True, build=1.08, tall=1.04, **HB),
    "vecino": S(age=44, skin=(230, 186, 150), hair=(206, 176, 120), style="long", beard="full", torso="sayo", c1=(150, 76, 58), plaid=(70, 84, 96), c2=(96, 92, 78), cloak=(92, 74, 60), cloak_len=.38, vaina="gala", build=1.14, **HB),
    "leg58": S(age=33, skin=SK[2], hair=(60, 44, 34), beard="stubble", hat=("monte", (190, 146, 80), "cola", RED), torso="hamata", c1=(170, 48, 42), vaina="gladius", scar=True, build=1.08, **CAL),
    "popilio": S(age=52, skin=SK[1], hair=(130, 118, 106), hat=("monte", (206, 164, 90), "plumas", (236, 230, 216)), gcol=(196, 150, 84), c1=(226, 212, 180), cloak=(166, 40, 40), cloak_trim=GOLD, cloak_len=.48, vaina="xifos", **{**OFI, "greaves": True}),
    "anibal_j": S(age=28, skin=PK[0], hair=(38, 30, 28), style="curly", beard="short", torso="cuirass", hat=("cinta", GOLD), gcol=(206, 160, 84), c1=(120, 40, 60), c4=WHITE, cloak=(96, 40, 84), cloak_trim=GOLD, cloak_len=.50, legs="bare", puff=False, sleeve="bare", belt=GOLD, greaves=True, shoe=(110, 70, 48), build=1.04, tall=1.03),
    "sagunt": lus(age=33, skin=LK[1], hair=(54, 40, 32), beard="full", c1=(196, 120, 70), trim=(120, 50, 44), drop=.16, hat=("nervio", (150, 118, 80)), belt=(206, 160, 84), vaina="hispana", build=1.10),
    "sagunt_v": lus(age=58, skin=LK[0], hair=(170, 160, 150), beard="full", beard_col=(186, 178, 168), c1=(214, 190, 140), trim=(120, 50, 44), hat=("cinta", (120, 50, 44)), belt=(150, 108, 66), drop=.18),
    "ibero_s": lus(age=36, skin=LK[1], hair=(46, 34, 30), style="curly", beard="short", c1=(240, 234, 220), clavi=PUR, trim=PUR, hat=("cinta", PUR), belt=(206, 160, 84), vaina=None, torc=True, build=1.08),
    "silano": S(age=44, skin=SK[2], hair=(90, 74, 62), hat=("monte", (206, 164, 90), "cola", RED), gcol=(176, 180, 190), c1=(236, 226, 204), cloak=(150, 40, 44), cloak_trim=GOLD, cloak_len=.48, vaina="hispana", **{**OFI, "greaves": True}),
    "jefe_ctb": cast20.ctb(age=41, skin=LK[0], hair=(60, 42, 32), beard="full", c1=(150, 66, 54), torso="hamata", cloak=NEG[1], cloak_trim=(206, 160, 84), torc=True, build=1.12, hat=("ctb", (206, 158, 84), PUR)),
    "herrero_x": S(age=52, skin=SK[0], hair=(120, 110, 104), beard="short", torso="shirt", c1=(110, 124, 140), c2=(74, 78, 92), delantal=(120, 80, 54), hat=("gafas",), build=1.12, **MOD),
    "tester": S(age=34, skin=SK[2], hair=(60, 44, 36), torso="shirt", c1=(196, 110, 70), c2=(84, 92, 110), hat=None, build=1.04, **MOD), "tester_b": S(sex="f", age=29, skin=LK[1], hair=(50, 36, 30), style="bun", torso="shirt", c1=(96, 140, 130), c2=(84, 80, 96), **MOD)}
HOY = (2000, 2100)
ER = {"helv": (-62, -50), "helv_s": (-62, -50), "vecino": (-62, -50), "leg58": (-62, -44), "popilio": (-352, -345), "anibal_j": (-221, -218), "sagunt": (-230, -200), "sagunt_v": (-230, -200), "ibero_s": (-300, -200), "silano": (-211, -205), "jefe_ctb": (-220, -130), "herrero_x": HOY, "tester": HOY, "tester_b": HOY}
CASTX.update(N); KITX.update({"helv": "gala", "vecino": "gala", "leg58": "gladius", "popilio": "xifos", "sagunt": "falcata", "silano": "hispana", "jefe_ctb": "hispana"}); SHX.update({"helv": "g1", "helv_s": None, "vecino": "g3", "leg58": "s54", "sagunt": "ib1", "jefe_ctb": "ct2"})
KE = {"hel": (-62, -50), "pun": (-230, -202), "sag": (-230, -200), "l350": (-400, -300), "c101": (-112, -62)}
_K0 = cast20.K12


def K12(kind, i=0):
    if kind not in KE: return _K0(kind, i)
    key = f"{kind}_{i:02d}"
    if key in CASTX: return key
    r = random.Random(zlib.crc32(("v21" + key).encode())); w = sh = None; q = dict(build=r.uniform(.98, 1.12), tall=r.uniform(.96, 1.04), age=r.randint(20, 46)); rq = dict(q, skin=r.choice(SK[:3]), hair=r.choice(HR), beard=r.choice([None, None, "stubble", "short"]))
    if kind == "hel":       # La Tène at its end: checked wool, long trousers, iron caps, long shields
        a, b = r.choice([((96, 118, 92), (206, 170, 96)), ((150, 76, 58), (70, 84, 96)), ((120, 100, 70), (60, 60, 70)), ((84, 96, 122), (196, 150, 90)), ((168, 140, 90), (120, 60, 50))]); sp = S(**q, skin=r.choice([(226, 180, 144), (232, 190, 156), (214, 166, 130)]), hair=r.choice([(206, 156, 90), (178, 112, 60), (226, 206, 160), (120, 80, 52)]), beard=r.choice(["mustache", "mustache", "full", None]), style=("bob", "long", "short")[i % 3], hat=[None, ("agen", (164, 168, 178)), None, ("agen", BRONZE), ("cal",)][i % 5], torso="hamata" if i % 6 == 5 else "sayo", c1=a, plaid=b, c2=r.choice([(134, 88, 60), (96, 92, 78), (110, 70, 56), (84, 90, 110)]), torc=i % 4 == 0, vaina="gala", cloak=r.choice([(92, 74, 60), (70, 84, 76), (120, 80, 60)]) if i % 3 == 1 else None, cloak_len=.36, **HB); w, sh = ("gala", "jab21", "gala")[i % 3], ("g1", "g3", "g2")[i % 3]
    elif kind == "pun":     # Carthaginians before the captured Roman arms: linen cuirass, round shield, bronze cap
        sp = S(**dict(q, skin=r.choice(PK), hair=(44, 34, 30), beard=r.choice(["full", "short", "full"])), hat=[("frig", BRONZE), ("frig", (176, 180, 190)), ("nervio", (176, 146, 104))][i % 3], torso="tunic", c1=r.choice([(150, 60, 80), (120, 60, 90), (170, 90, 60)]), drop=.16, lino=LIN[i % 3], lino2=r.choice([(110, 40, 84), (150, 50, 44)]), legs="bare", puff=False, sleeve="short", belt=LEATHER, greaves=i % 2 == 0, gcol=BRONZE, shoe=(110, 70, 48), vaina="xifos"); w, sh = "xifos" if i % 3 else "hasta", f"mk{1 + i % 2}"
    elif kind == "sag":     # Saguntines: Iberian tunics in warm colours, sinew caps, small round shields
        sp = lus(**dict(q, skin=r.choice(LK), hair=r.choice(LH), beard=r.choice(["short", "full", "stubble", None])), c1=r.choice([(196, 120, 70), (226, 206, 160), (170, 80, 60), (206, 170, 110)]), trim=r.choice([(120, 50, 44), PUR]), drop=.16, hat=[("nervio", (150, 118, 80)), ("cinta", r.choice(BD)), None][i % 3], belt=(206, 160, 84), vaina="hispana"); w, sh = "falcata" if i % 2 else "hasta", ("ib1", "lus1", "caetra")[i % 3]
    elif kind == "l350":    # Livy 7, 23: early legion with the first pila, breastplate, plumes
        sp = S(**rq, hat=("monte", r.choice([BRONZE, (196, 146, 74)]), "plumas", r.choice([(236, 230, 216), (44, 40, 48), (150, 44, 40)])), torso="pectoral", c1=r.choice([(206, 176, 130), (170, 60, 50), (226, 212, 180)]), vaina="xifos", greaves=i % 3 == 0, gcol=BRONZE, **CAL); w, sh = "pilum", f"rh{1 + i % 3}"
    elif kind == "c101": sp = S(**rq, hat=("monte", BRONZE, "cola", r.choice([RED, (60, 46, 44)])), torso="hamata", c1=r.choice([(176, 52, 44), (190, 160, 120)]), vaina="gladius", **CAL); w, sh = "pilum", ("s54", "s54b")[i % 2]
    CASTX[key] = sp; KITX[key] = w; SHX[key] = sh; return key


cast11.ERA.update(ER); cast11.ERA.update(KE)
for k in KE: cast12.KERA[k] = KE[k]
cast12.K12 = K12
