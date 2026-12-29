# -*- coding: utf-8 -*-
"""v22 cast of EP022 «Los rezagados»: the soldier with the broken strap and his squad (about AD 67), Vespasian, Vegetius and his recruits (about 390), the jurists of the Severan age and the soldiers of their barracks,
traders and soothsayers of the lazy camp and Aemilianus' horsemen (134 BC), Lepidus and his starving men, the Vaccaei of Palantia (136 BC), Baculus, recruits and Sugambrian riders (53 BC), Varguntinus at Carrhae, Antony's worn-out army"""
import random, zlib
from fig3 import S, STEEL, BRONZE, GOLD, WHITE, BLACK, RED, LEATHER
from act3 import CASTX, KITX, SHX
import cast11, cast12, cast21, gym22
from cast12 import SK, HR
from cast14 import CAL, OFI, TUN, SAG
from cast17 import BAR
from cast18 import lus, tr, tg, LK, LH, LIN, BD, MUJ
from cast19 import MOD, gr
from cast20 import PUR, NEG
YO = dict(age=23, skin=SK[1], hair=(92, 62, 42), beard="stubble", build=1.0)
TARDE = dict(legs="bracae", puff=False, sleeve="long", caligae=False, belt=(110, 70, 44), shoe=(96, 66, 46))
N = {
    "tu": S(**YO, hat=("gallic", STEEL, None, RED), torso="segmentata", c1=(176, 44, 40), vaina="gladius", apron=True, **CAL),
    "tu_s": S(**YO, torso="segmentata", c1=(176, 44, 40), vaina="gladius", apron=True, dirt=True, **CAL),
    "tu_t": S(**YO, torso="tunic", c1=(176, 44, 40), drop=.18, dirt=True, **BAR),
    "vespasiano": S(age=58, skin=SK[1], hair=(150, 138, 126), style="tonsure", gcol=(214, 172, 92), c1=(240, 232, 214), cloak=(150, 36, 44), cloak_trim=GOLD, cloak_len=.50, build=1.14, **{**OFI, "greaves": True}),
    "heraldo22": S(age=40, skin=SK[2], hair=(70, 52, 40), hat=("gallic", (190, 150, 84), "larga", (236, 230, 216)), torso="hamata", c1=(176, 44, 40), vaina="gladius", **CAL),
    "vegecio": S(age=60, skin=SK[0], hair=(160, 150, 140), beard="short", beard_col=(176, 168, 158), torso="robe", c1=(226, 214, 186), sl=(226, 214, 186), clavi=(110, 44, 84), trim=(110, 44, 84), cloak=(120, 84, 66), cloak_len=.50, belt=(110, 70, 44), puff=False, buttons=False, shoe=(96, 66, 46)),
    "instr390": S(age=44, skin=SK[1], hair=(110, 88, 70), beard="full", hat=("cap", (110, 78, 56)), torso="tunic", drop=.24, c1=(214, 196, 160), sl=(214, 196, 160), clavi=(110, 44, 84), c2=(120, 96, 76), cloak=(130, 70, 54), cloak_len=.42, vaina="larga", **TARDE),
    "modestino": tg(age=48, skin=SK[1], hair=(74, 58, 46), style="curly", beard="full", c=(238, 230, 210), t=(150, 44, 60)), "menandro": gr(age=58, skin=SK[2], hair=(140, 130, 120), style="curly", beard="full", beard_col=(160, 150, 140), c1=(196, 176, 140), trim=(84, 96, 120)), "paulo22": tg(age=52, skin=SK[0], hair=(110, 94, 80), beard="short", c=(228, 218, 196), t=(120, 44, 90)),
    "cent220": S(age=45, skin=SK[2], hair=(80, 62, 50), beard="full", hat=("gallic", (184, 156, 96), "trans", RED), torso="hamata", c1=(206, 190, 160), sl=(206, 190, 160), c2=(120, 96, 76), cloak=(140, 54, 46), cloak_len=.44, vaina="larga", **TARDE),
    "vuelve": S(age=26, skin=SK[1], hair=(70, 50, 38), beard="short", torso="tunic", drop=.24, c1=(206, 184, 146), sl=(206, 184, 146), clavi=(120, 60, 50), c2=(120, 96, 76), cloak=(110, 88, 66), cloak_len=.44, dirt=True, **TARDE),
    "desertor": S(age=30, skin=SK[2], hair=(54, 42, 34), beard="full", torso="tunic", drop=.24, c1=(150, 120, 92), sl=(150, 120, 92), c2=(96, 80, 66), dirt=True, **TARDE),
    "novato": S(age=17, skin=SK[0], hair=(150, 106, 66), torso="tunic", drop=.24, c1=(226, 210, 176), sl=(226, 210, 176), c2=(140, 116, 88), tall=.94, build=.92, **TARDE),
    "madre22": S(sex="f", age=50, skin=SK[1], hair=(120, 104, 92), style="long", hat=("manto", (110, 84, 76)), torso="dress", c1=(150, 100, 84), c2=(150, 100, 84), trim=(206, 184, 146), belt=(110, 70, 44), puff=False, buttons=False, shoe=(96, 66, 46), tall=.94),
    "fugitivo": S(age=28, skin=SK[2], hair=(60, 44, 36), beard="stubble", torso="tunic", drop=.16, c1=(140, 116, 84), dirt=True, **{**BAR}),
    "ladron": S(age=34, skin=SK[2], hair=(40, 32, 30), beard="full", hat=("cap", (74, 58, 50)), torso="tunic", drop=.20, c1=(96, 80, 66), sl=(96, 80, 66), c2=(74, 64, 58), cloak=(70, 60, 56), cloak_len=.46, dirt=True, **TARDE),
    "lepido": S(age=47, skin=SK[0], hair=(96, 76, 60), gcol=(206, 164, 90), c1=(236, 226, 204), cloak=(150, 34, 54), cloak_trim=GOLD, cloak_len=.50, vaina="hispana", belly=.4, **{**OFI, "greaves": True}),
    "baculo": S(age=46, skin=SK[2], hair=(96, 84, 74), beard="stubble", torso="tunic", c1=(176, 60, 50), drop=.18, bandage=True, scar=True, build=1.12, dirt=True, **BAR),
    "vargunt": S(age=39, skin=SK[1], hair=(70, 54, 42), beard="stubble", hat=("monte", (206, 164, 90), "cola", RED), gcol=(176, 180, 190), c1=(226, 210, 180), cloak=(150, 50, 44), cloak_len=.44, vaina="gladius", dirt=True, **OFI),
    "enf_a": S(age=27, skin=(206, 170, 140), hair=(84, 60, 44), beard="stubble", torso="tunic", c1=(190, 150, 110), drop=.18, cloak=(120, 92, 68), cloak_len=.44, bandage=True, dirt=True, build=.94, **BAR)}
ALTO, HOY = (45, 110), (2000, 2100); SEV = (195, 260)
ER = {"tu": ALTO, "tu_s": ALTO, "tu_t": ALTO, "vespasiano": (60, 79), "heraldo22": ALTO, "vegecio": (380, 450), "instr390": (360, 450), "modestino": (210, 250), "menandro": (195, 220), "paulo22": (195, 235), "cent220": SEV, "vuelve": SEV, "desertor": SEV, "novato": SEV, "madre22": SEV, "fugitivo": SEV, "ladron": SEV, "lepido": (-139, -134), "baculo": (-58, -50), "vargunt": (-56, -50), "enf_a": (-140, -30)}
CASTX.update(N); KITX.update({"tu": "gladius", "tu_s": None, "cent220": "vitis", "vargunt": "gladius", "ladron": "club", "baculo": None}); SHX.update({"tu": "s70", "vargunt": "s36"})
KE = {"sin36": (-60, -28), "rec390": (360, 450), "l220": SEV, "mer": (-140, -130), "adi": (-140, -130), "enf": (-220, -30), "vac": (-160, -120), "vaj": (-160, -120), "cv134": (-139, -130), "rec53": (-60, -44), "sug": (-60, -44), "aux67": ALTO, "gas": ALTO, "cv67": ALTO, "ju67": (30, 75)}
_K0 = cast21.K12


def K12(kind, i=0):
    if kind not in KE: return _K0(kind, i)
    key = f"{kind}_{i:02d}"
    if key in CASTX: return key
    r = random.Random(zlib.crc32(("v22" + key).encode())); w = sh = None; q = dict(build=r.uniform(.98, 1.10), tall=r.uniform(.96, 1.04), age=r.randint(20, 44)); rq = dict(q, skin=r.choice(SK[:3]), hair=r.choice(HR), beard=r.choice([None, None, "stubble", "short"]))
    if kind == "sin36": k0 = _K0("l36m", i); sp = dict(CASTX[k0], hat=None)      # Antony's men with the helmet in the hands
    elif kind == "rec390":    # recruits of the last centuries: long sleeves with bands, trousers, pillbox caps, oval shields
        c = r.choice([(226, 212, 180), (206, 184, 146), (190, 170, 140)]); sp = S(**dict(rq, age=r.randint(17, 26), beard=None if i % 3 else "stubble"), hat=("cap", r.choice([(110, 78, 56), (134, 92, 60)])) if i % 3 != 2 else ("spangen", (176, 180, 190)), torso="tunic", drop=.24, c1=c, sl=c, clavi=r.choice([(110, 44, 84), (120, 60, 50)]), c2=r.choice([(120, 96, 76), (96, 92, 84)]), vaina="larga" if i % 2 else None, **TARDE); w, sh = "hasta" if i % 2 else None, "late" if i % 2 else None
    elif kind == "l220":    # about 200-250: long tunic, trousers, dark cloak, ring buckle, long sword
        c = r.choice([(206, 190, 160), (226, 212, 184), (190, 164, 128)]); sp = S(**dict(rq, beard=r.choice(["short", "full", "stubble"])), hat=("gallic", (176, 180, 188)) if i % 3 == 0 else None, torso="hamata" if i % 3 == 0 else "tunic", drop=.24, c1=c, sl=c, clavi=(120, 60, 50) if i % 3 else None, c2=r.choice([(120, 96, 76), (96, 84, 72)]), cloak=r.choice([(130, 70, 54), (110, 88, 66), (92, 80, 70)]), cloak_len=.42, vaina="larga", **TARDE); w, sh = "hasta" if i % 3 == 0 else None, "dura" if i % 3 == 0 else None
    elif kind == "mer":     # traders of the camp
        c = r.choice([(196, 140, 80), (120, 134, 120), (170, 80, 90), (206, 176, 110)]); sp = S(**dict(rq, beard=r.choice(["full", "short", "long"]), belly=r.choice([0, .5, .8])), hat=r.choice([("cap", (150, 60, 56)), None, ("cinta", GOLD)]), torso="robe", c1=c, sl=c, trim=r.choice([(120, 40, 80), (84, 60, 46)]), belt=r.choice([(120, 40, 80), (110, 70, 44)]), puff=False, buttons=False, shoe=(110, 70, 48))
    elif kind == "adi":     # soothsayers
        c = r.choice([(110, 84, 120), (70, 84, 110), (90, 70, 84)]); sp = S(**dict(rq, sex="f" if i % 2 else "m", beard=None if i % 2 else "long", age=r.randint(44, 66)), style="long", hat=("manto", c) if i % 2 else ("cap", c), torso="robe", c1=c, sl=c, trim=GOLD, belt=GOLD, puff=False, buttons=False, shoe=(90, 62, 46))
    elif kind == "enf":     # sick and wounded: only the tunic, a blanket, bandages
        sp = S(**dict(rq, skin=r.choice([(206, 170, 140), (196, 160, 130), (214, 180, 150)]), beard=r.choice(["stubble", "short"]), build=r.uniform(.88, .98)), torso="tunic", c1=r.choice([(190, 150, 110), (170, 110, 90), (206, 186, 150), (150, 120, 96)]), drop=.18, cloak=r.choice([(120, 92, 68), (110, 84, 70), (134, 104, 76)]) if i % 3 else None, cloak_len=.44, bandage=i % 2 == 0, dirt=True, **BAR)
    elif kind in ("vac", "vaj"):  # Vaccaei of the Duero plains: brown sagum, small round shield, short sword, bare head or leather cap
        sp = lus(**dict(q, skin=r.choice(LK), hair=r.choice(LH), beard=r.choice(["short", "full", "stubble"])), c1=r.choice([(170, 124, 80), (190, 150, 100), (140, 96, 66)]), hat=[("nervio", (150, 118, 80)), None, ("ctb", BRONZE, (150, 50, 44)), ("cinta", r.choice(BD))][i % 4], cloak=r.choice([(110, 84, 62), (96, 76, 60), (130, 100, 72)]) if i % 3 else None, cloak_len=.46, vaina="hispana"); sp["sago"] = sp.get("cloak") if sp.get("cloak") else None; w, sh = ("hispana", "hasta", "falcata")[i % 3], None if kind == "vaj" else ("lus1", "caetra", "ct1")[i % 3]
    elif kind == "cv134": sp = S(**rq, hat=("monte", BRONZE, "cola", r.choice([(236, 230, 216), RED])), torso="hamata", c1=(190, 160, 120), cloak=(48, 42, 46), cloak_len=.40, vaina="hispana", **CAL)
    elif kind == "rec53": sp = S(**dict(rq, age=r.randint(17, 21), beard=None), hat=("monte", (206, 160, 92)), torso="hamata", c1=r.choice([(196, 90, 70), (206, 186, 146)]), vaina="gladius", **CAL); w, sh = "gladius", ("s54", "s54b")[i % 2]
    elif kind == "sug":     # Sugambri: knots, bare chests or hides, frameae
        sp = S(**dict(q, skin=r.choice([(230, 186, 150), (222, 176, 140)]), hair=r.choice([(206, 156, 90), (186, 110, 60), (226, 206, 160)]), beard=r.choice(["full", "short", "full"])), style="short" if i % 2 else "long", hat=("nudo",) if i % 2 else None, torso="bare" if i % 3 == 0 else "sayo", c1=r.choice([(104, 84, 64), (90, 92, 80), (124, 78, 56)]), c2=r.choice([(112, 92, 70), (84, 78, 72)]), legs="bracae", puff=False, sleeve="short", belt=LEATHER, shoe=(104, 76, 52), cloak=r.choice([(84, 68, 56), (104, 84, 62)]) if i % 2 else None, cloak_len=.36); w, sh = "framea", ("t1", "t2", "t3")[i % 3]
    elif kind == "aux67": sp = S(**rq, hat=("gallic", BRONZE), torso="hamata", c1=(150, 120, 84), c2=(120, 96, 70), vaina="larga", **dict(CAL, legs="bracae", caligae=True)); w, sh = "hasta", "auxr"
    elif kind == "gas": sp = S(**dict(rq, skin=SK[2], beard="full"), hat=("cap", (150, 120, 84)), torso="tunic", c1=r.choice([(150, 120, 84), (120, 110, 84)]), drop=.18, cloak=(110, 84, 62), cloak_len=.34, **CAL)
    elif kind == "cv67": sp = S(**rq, hat=("gallic", STEEL, "larga", r.choice([RED, (236, 230, 216)])), torso="hamata", c1=(176, 60, 48), c2=(120, 96, 70), cloak=(140, 54, 46), cloak_len=.34, vaina="larga", **dict(CAL, legs="bracae", caligae=True)); w = "hasta"
    elif kind == "ju67": sp = S(**dict(q, skin=SK[2], hair=(44, 34, 30), beard="full"), hat=("turban", (226, 214, 186)) if i % 2 else ("cinta", (150, 60, 50)), torso="tunic", c1=r.choice([(196, 176, 140), (150, 120, 90)]), drop=.24, cloak=(120, 96, 70), cloak_len=.44, legs="bare", puff=False, sleeve="short", belt=LEATHER, shoe=(110, 76, 50)); w = "spatha" if i % 2 else "hasta"
    CASTX[key] = sp; KITX[key] = w; SHX[key] = sh; return key


cast11.ERA.update(ER); cast11.ERA.update(KE)
for k in KE: cast12.KERA[k] = KE[k]
cast12.K12 = K12
