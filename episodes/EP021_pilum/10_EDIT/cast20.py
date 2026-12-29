# -*- coding: utf-8 -*-
"""v20 cast of EP020 «La espada hispana»: five centuries of swordsmen, each with the sword, helmet, shield and cloth of his years — early Romans with the xiphos (361, 225 BC), Gauls bare to the waist,
Celtiberians in the black sagum with purple crests, Iberians in white linen with purple stripes, Hannibal (one eye after 217) and his Libyans, Scipio at 26, 33 and his grandson of 133 BC, the smiths of New Carthage,
Philip V and his Macedonians, veterans, the monk of the Suda, Pliny, Martial, Quadrigarius, a giant Gaul and the young Manlius."""
import random, zlib
from fig3 import S, STEEL, BRONZE, GOLD, WHITE, BLACK, RED, LEATHER
from act3 import CASTX, KITX, SHX
import cast11, cast12, cast14, cast17, cast19, gym20
from cast12 import SK, HR
from cast14 import CAL, OFI
from cast17 import BAR
from cast18 import lus, tr, tg, LK, LH, LIN, SGM, BD, MUJ
from cast19 import gr, MOD
PUR = (122, 40, 104); NEG = [(48, 42, 46), (58, 48, 48), (42, 40, 48), (66, 54, 50)]; PELO = (150, 120, 88)
PK = [(186, 138, 100), (174, 126, 90), (198, 150, 112), (160, 114, 80)]
ESC = dict(skin=SK[1], hair=(92, 64, 44), style="curly", build=1.02, tall=1.04)
def ctb(**k): return lus(**{**dict(torso="tunic", c1=(120, 88, 66), hat=("ctb", BRONZE, PUR), cloak=NEG[0], cloak_len=.50, greaves=True, gcol=PELO, vaina="hispana", torc=False), **k})
ART = dict(legs="bare", puff=False, sleeve="bare", belt=LEATHER, shoe=(110, 78, 52), caligae=False)
N = {
    # --- Macedonia, 200 BC
    "filipo": S(age=38, skin=LK[0], hair=(70, 48, 34), style="curly", beard="short", hat=("cinta", (244, 238, 224)), torso="cuirass", gcol=(206, 164, 90), c1=(110, 40, 84), c4=WHITE, cloak=(116, 36, 88), cloak_trim=GOLD, cloak_len=.50, legs="bare", puff=False, sleeve="bare", belt=GOLD, greaves=True, shoe=(130, 86, 54), build=1.08, tall=1.04),
    "oficial_m": S(age=45, skin=LK[1], hair=(90, 72, 58), beard="full", hat=("kaus", (196, 172, 132)), torso="tunic", c1=(190, 150, 90), lino=(232, 222, 196), lino2=(110, 40, 84), cloak=(150, 110, 60), cloak_trim=(110, 40, 84), cloak_len=.48, legs="bare", puff=False, sleeve="short", belt=LEATHER, greaves=True, gcol=BRONZE, shoe=(120, 82, 52)),
    # --- Scipio: New Carthage (26, clean-shaven, Greek taste) · Zama · his grandson at Numantia
    "escipion_j": S(**ESC, age=26, gcol=(214, 172, 92), c1=(236, 226, 204), cloak=(168, 34, 40), cloak_trim=GOLD, cloak_len=.50, vaina="hispana", **{**OFI, "greaves": True}),
    "escipion_t": S(**ESC, age=26, torso="tunic", c1=(240, 232, 214), clavi=(134, 40, 80), drop=.20, cloak=(168, 34, 40), cloak_len=.46, **BAR),
    "escipion_z": S(**ESC, age=33, hat=("monte", (206, 164, 90), "cola", RED), gcol=(206, 164, 90), c1=(236, 226, 204), cloak=(168, 34, 40), cloak_trim=GOLD, cloak_len=.50, vaina="hispana", **{**OFI, "greaves": True}),
    "emiliano": S(age=51, skin=SK[0], hair=(120, 104, 90), build=1.0, tall=1.02, torso="tunic", c1=(206, 190, 158), drop=.20, cloak=(44, 40, 46), cloak_len=.54, vaina="hispana", **BAR),
    "lelio": S(age=27, skin=SK[2], hair=(48, 36, 30), gcol=(168, 172, 184), c1=(214, 198, 168), cloak=(150, 90, 50), cloak_len=.44, vaina="hispana", **OFI),
    # --- Carthage
    "anibal_c": S(age=31, skin=PK[0], hair=(38, 30, 28), style="curly", beard="full", tuerto=True, torso="cuirass", hat=("cinta", GOLD), gcol=(206, 160, 84), c1=(120, 40, 60), c4=WHITE, cloak=(96, 40, 84), cloak_trim=GOLD, cloak_len=.50, legs="bare", puff=False, sleeve="bare", belt=GOLD, greaves=True, shoe=(110, 70, 48), build=1.06, tall=1.03),
    "asdrubal": S(age=38, skin=PK[2], hair=(50, 38, 32), beard="full", hat=("frig", BRONZE), torso="cuirass", gcol=(190, 150, 90), c1=(150, 60, 50), c4=WHITE, cloak=(60, 84, 110), cloak_trim=GOLD, cloak_len=.48, legs="bare", puff=False, sleeve="bare", belt=GOLD, greaves=True, shoe=(110, 70, 48)),
    "cartagines": S(age=50, skin=PK[1], hair=(60, 48, 42), style="curly", beard="long", hat=("cap", (150, 50, 60)), torso="robe", c1=(214, 190, 140), sl=(214, 190, 140), trim=(120, 40, 80), belt=(120, 40, 80), puff=False, buttons=False, shoe=(110, 70, 48)),
    "embajador": tg(age=49, skin=SK[1], hair=(110, 98, 90), build=1.06),
    # --- Rome before the change
    "romano_x": S(age=30, skin=SK[1], hair=(76, 54, 40), hat=("monte", BRONZE, "plumas", (44, 40, 48)), torso="pectoral", c1=(206, 176, 130), vaina="xifos", greaves=True, gcol=BRONZE, **CAL),
    "manlio": S(age=22, skin=SK[0], hair=(84, 58, 40), hat=("monte", (196, 146, 74), "plumas", (236, 230, 216)), torso="pectoral", c1=(166, 50, 44), vaina="xifos", tall=.98, **CAL),
    "manlio_t": S(age=22, skin=SK[0], hair=(84, 58, 40), torso="pectoral", c1=(166, 50, 44), vaina="xifos", torc=True, tall=.98, **CAL),
    "galo_g": S(age=34, skin=(230, 186, 150), hair=(214, 160, 90), beard="mustache", hat=("cal",), torso="bare", c1=(230, 186, 150), c2=(90, 110, 96), legs="bracae", puff=False, sleeve="bare", belt=GOLD, shoe=(104, 76, 52), torc=True, build=1.28, tall=1.30, vaina="gala"),
    "rico20": S(age=41, skin=SK[0], hair=(110, 86, 66), hat=("monte", (206, 160, 84), "cola", (236, 230, 216)), torso="hamata", c1=(150, 44, 60), cloak=(130, 40, 60), cloak_len=.40, vaina="xifos", greaves=True, gcol=(206, 160, 84), **CAL),
    # --- Celtiberia
    "noble": ctb(age=38, skin=LK[0], hair=(64, 44, 32), beard="full", c1=(150, 60, 50), torso="hamata", cloak=NEG[0], cloak_trim=(206, 160, 84), torc=True, build=1.12, tall=1.04, hat=("ctb", (206, 158, 84), PUR)),
    "noble_v": ctb(age=38, skin=LK[0], hair=(64, 44, 32), beard="full", c1=(150, 60, 50), torso="hamata", cloak=None, torc=True, build=1.12, tall=1.04, hat=("cinta", (206, 160, 84)), vaina=None, dirt=True),
    "herrero_c": S(age=54, skin=LK[1], hair=(150, 138, 126), style="long", beard="full", beard_col=(170, 158, 148), hat=("cinta", (110, 72, 50)), torso="bare", c1=(120, 80, 54), c2=(120, 80, 54), delantal=(134, 86, 54), build=1.20, dirt=True, **{**ART, "sleeve": "bare"}),
    "aprendiz_c": lus(age=15, skin=LK[0], hair=(84, 58, 40), c1=(170, 136, 92), tall=.86, build=.92, dirt=True),
    "occio": S(age=33, skin=SK[2], hair=(50, 38, 32), beard="stubble", hat=("monte", BRONZE, "cola", RED), torso="hamata", c1=(176, 52, 44), vaina="hispana", scar=True, build=1.10, **CAL),
    "occio_m": S(age=33, skin=SK[2], hair=(50, 38, 32), beard="stubble", torso="hamata", c1=(176, 52, 44), vaina="hispana", scar=True, build=1.10, cloak=NEG[0], cloak_len=.50, cloak_trim=(206, 160, 84), **CAL),
    # --- smiths of New Carthage
    "maestro_a": S(age=48, skin=PK[0], hair=(60, 50, 44), style="curly", beard="full", hat=("cinta", (196, 150, 84)), torso="tunic", c1=(196, 160, 104), drop=.18, build=1.12, dirt=True, delantal=(140, 92, 58), **ART),
    # --- soldiers with a face
    "veterano": S(age=39, skin=SK[2], hair=(96, 80, 68), beard="stubble", torso="tunic", c1=(176, 60, 50), drop=.18, cloak=(130, 96, 66), cloak_len=.44, vaina="hispana", scar=True, **BAR),
    "curioso": S(age=24, skin=SK[1], hair=(80, 56, 40), hat=("monte", BRONZE, "plumas", (110, 40, 90)), torso="pectoral", c1=(176, 60, 50), vaina="xifos", **CAL),
    "curioso_h": S(age=24, skin=SK[1], hair=(80, 56, 40), hat=("monte", BRONZE, "plumas", (110, 40, 90)), torso="pectoral", c1=(176, 60, 50), vaina="hispana", dirt=True, **CAL),
    "legionario": S(age=29, skin=SK[1], hair=(70, 50, 36), beard="stubble", hat=("monte", BRONZE, "plumas", (44, 40, 48)), torso="hamata", c1=(176, 56, 46), vaina="hispana", **CAL),
    "imperial": S(age=31, skin=SK[1], hair=(64, 46, 36), hat=("gallic", STEEL, None, RED), torso="segmentata", c1=(176, 44, 40), vaina="imperial", apron=True, **CAL),
    "cesar_g": dict(CASTX["cesar"], vaina="hispana"),
    # --- those who wrote
    "polibio20": gr(age=58, skin=SK[1], hair=(150, 142, 132), style="curly", beard="full", beard_col=(170, 162, 150), c1=(206, 190, 156), trim=(150, 52, 46)), "plinio": tg(age=54, skin=SK[0], hair=(150, 140, 130), style="tonsure", belly=.8, build=1.16, t=(150, 50, 60)),
    "marcial": tg(age=48, skin=LK[1], hair=(52, 40, 34), style="curly", beard="short", c=(226, 214, 186), t=(96, 110, 84)), "cuadrigario": tg(age=50, skin=SK[2], hair=(90, 74, 62), c=(232, 222, 200), t=(90, 60, 100)),
    "suda": S(age=52, skin=SK[1], hair=(70, 58, 50), beard="long", torso="robe", c1=(54, 48, 56), sl=(54, 48, 56), belt=(110, 80, 54), hat=("cap", (48, 42, 50)), puff=False, buttons=False, shoe=(70, 52, 42)),
    "suda_b": S(age=30, skin=SK[2], hair=(50, 40, 34), beard="full", torso="robe", c1=(96, 74, 62), sl=(96, 74, 62), belt=(150, 116, 74), puff=False, buttons=False, shoe=(70, 52, 42)),
    # --- today
    "arq20": S(age=57, skin=SK[1], hair=(150, 144, 138), beard="short", beard_col=(170, 164, 158), hat=("sombrero", (196, 176, 134)), torso="shirt", c1=(120, 130, 110), c2=(110, 96, 78), **MOD), "arq20b": S(sex="f", age=33, skin=SK[0], hair=(120, 70, 44), style="bun", torso="shirt", c1=(206, 170, 110), c2=(84, 92, 110), **MOD),
    "inv20": tr((70, 84, 96), ti=(150, 60, 50), age=41, skin=SK[0], hair=(96, 70, 50), hat=("gafas",))}
HOY = (2000, 2100); PUN = (-216, -200)
ER = {"filipo": (-221, -179), "oficial_m": (-221, -168), "escipion_j": (-211, -205), "escipion_t": (-211, -205), "escipion_z": (-206, -200), "emiliano": (-134, -132), "lelio": (-211, -200), "anibal_c": (-217, -201), "asdrubal": (-218, -207), "cartagines": (-300, -146), "embajador": (-300, -100), "romano_x": (-400, -209), "manlio": (-365, -355), "manlio_t": (-365, -355), "galo_g": (-400, -200), "rico20": (-300, -209),
      "noble": (-220, -130), "noble_v": (-220, -130), "herrero_c": (-300, -130), "aprendiz_c": (-300, -100), "occio": (-150, -138), "occio_m": (-150, -138), "maestro_a": (-215, -200), "veterano": (-207, -150), "curioso": (-218, -200), "curioso_h": (-218, -200), "legionario": (-209, -130), "imperial": (30, 110), "cesar_g": (-60, -44), "polibio20": (-160, -118), "plinio": (60, 79), "marcial": (80, 104), "cuadrigario": (-90, -60), "suda": (950, 1010), "suda_b": (950, 1010), "arq20": HOY, "arq20b": HOY, "inv20": HOY}
CASTX.update(N)
KITX.update({"romano_x": "xifos", "manlio": "xifos", "manlio_t": None, "galo_g": "gala", "rico20": "xifos", "noble": "hispana", "occio": "hispana", "curioso": "hasta", "curioso_h": "hispana", "legionario": "hispana", "imperial": "imperial", "escipion_z": "hispana", "asdrubal": "falcata", "cesar_g": None})
SHX.update({"romano_x": "rh1", "manlio": "rh1", "galo_g": "g3", "rico20": "rh3", "noble": "ct2", "occio": "s150", "curioso": "rh1", "curioso_h": "rh1", "legionario": "s150", "imperial": "s70", "escipion_z": "s150b"})
KE = {"mac20": (-221, -168), "mcv": (-221, -168), "x225": (-400, -209), "tr225": (-400, -200), "h200": (-209, -130), "cv20": (-215, -130), "glc": (-400, -100), "ctb": (-300, -130), "ctj": (-300, -130), "ctp": (-300, -100), "ctm": (-300, -100), "ibr": (-300, -200), "lib": (-217, -201), "arn": (-215, -200), "vig": (-211, -200), "ent": (-211, -200), "vet": (-207, -150), "r133": (-134, -132), "aux20": (-211, -180), "h133": (-155, -130), "civ20": (2000, 2100)}
_K0 = cast19.K12


def K12(kind, i=0):
    if kind not in KE: return _K0(kind, i)
    key = f"{kind}_{i:02d}"
    if key in CASTX: return key
    r = random.Random(zlib.crc32(("v20" + key).encode())); w = sh = None; f = i % 2
    q = dict(skin=r.choice(LK), hair=r.choice(LH), beard=r.choice(["stubble", "short", "full", "mustache"]), build=r.uniform(.98, 1.12), tall=r.uniform(.96, 1.04), age=r.randint(20, 46)); rq = dict(q, skin=r.choice(SK[:3]), hair=r.choice(HR), beard=r.choice([None, None, "stubble", "short"]))
    if kind == "mac20": sp = S(**{**q, "beard": r.choice([None, "short", "stubble"])}, hat=[("frig", BRONZE), ("kaus", (190, 166, 126)), ("cap", (150, 60, 50)), ("frig", (170, 174, 184))][i % 4], torso="tunic", c1=r.choice([(150, 60, 54), (190, 150, 90), (110, 60, 90)]), drop=.16, lino=r.choice(LIN) if i % 4 != 1 else None, lino2=r.choice([(110, 40, 84), (150, 50, 44)]), cloak=(150, 110, 70) if i % 4 == 1 else None, cloak_len=.44, greaves=i % 2 == 0, gcol=BRONZE, legs="bare", puff=False, sleeve="short", belt=LEATHER, shoe=(120, 82, 52)); w, sh = "hasta", f"mk{1 + i % 2}"
    elif kind == "mcv": sp = S(**{**q, "beard": r.choice([None, "short"])}, hat=("kaus", (200, 176, 134)) if i % 2 else ("frig", (196, 150, 80)), torso="tunic", c1=(190, 150, 90), drop=.16, lino=LIN[i % 3], lino2=(110, 40, 84), cloak=(196, 156, 80) if i % 2 else (120, 44, 84), cloak_trim=(110, 40, 84), cloak_len=.42, legs="bare", puff=False, sleeve="short", belt=LEATHER, shoe=(120, 82, 52)); w = "xifos" if i % 3 == 0 else "hasta"
    elif kind == "x225": sp = S(**rq, hat=("monte", r.choice([BRONZE, (196, 146, 74)]), r.choice(["plumas", "cola"]), r.choice([(44, 40, 48), (236, 230, 216), (110, 40, 90)])), torso="pectoral", c1=r.choice([(206, 176, 130), (170, 60, 50), (190, 150, 100), (226, 212, 180)]), vaina="xifos", greaves=i % 3 == 0, gcol=BRONZE, **CAL); w, sh = "xifos", f"rh{1 + i % 3}"
    elif kind == "tr225": sp = S(**dict(rq, age=r.randint(34, 48), beard=r.choice(["short", "stubble"])), hat=("monte", BRONZE, "plumas", (44, 40, 48)), torso="hamata" if i % 3 == 0 else "pectoral", c1=(170, 60, 50), greaves=True, gcol=BRONZE, **CAL); w, sh = "hasta", f"rh{1 + i % 3}"
    elif kind in ("h200", "h133"): sp = S(**rq, hat=("monte", r.choice([BRONZE, (176, 126, 64)]), "plumas" if kind == "h200" or i % 2 else "cola", r.choice([(44, 40, 48), (110, 40, 90), RED])), torso="hamata" if i % (4 if kind == "h200" else 2) == 1 else "pectoral", c1=r.choice([(176, 60, 50), (206, 186, 150), (166, 50, 44), (190, 160, 110)]), vaina="hispana", greaves=i % 4 == 0, gcol=BRONZE, **CAL); w, sh = "hispana", ("s150", "s150b", "rh1")[i % 3]
    elif kind == "cv20": sp = S(**rq, hat=("monte", BRONZE, "cola", RED), torso="pectoral" if i % 2 else "hamata", c1=(196, 176, 140), cloak=(150, 60, 48), cloak_len=.34, vaina="hispana", **CAL); w = "hispana"
    elif kind == "glc":      # Cannae, Telamon, the Po: bare to the waist, checked trousers, torc, long sword
        c, d = r.choice([((96, 116, 100), (176, 60, 50)), ((150, 90, 54), (60, 80, 96)), ((90, 84, 110), (206, 170, 90)), ((170, 140, 84), (96, 60, 48))]); sk = (228, 184, 148); sp = S(**dict(q, skin=sk, beard=r.choice(["mustache", "mustache", "full", None]), hair=r.choice([(206, 156, 90), (186, 110, 60), (226, 206, 160), (150, 96, 56)])), style=("bob", "long")[i % 2], hat=[None, ("cal",), ("agen", BRONZE), None][i % 4], torso="bare", c1=sk, c2=c, plaid=d, legs="bracae", puff=False, sleeve="bare", belt=(150, 108, 60), shoe=(104, 76, 52), torc=i % 3 != 2, vaina="gala"); w, sh = "gala", f"g{1 + i % 3}"
    elif kind in ("ctb", "ctj"):
        sp = ctb(**q, c1=r.choice([(120, 88, 66), (150, 110, 74), (96, 84, 76), (150, 66, 54)]), hat=("ctb", r.choice([BRONZE, (196, 146, 74), (170, 118, 62)]), PUR), cloak=NEG[i % 4], torso="hamata" if i % 5 == 4 else "tunic", torc=i % 4 == 0); w, sh = "hispana", ("ct1", "ct2", "g2")[i % 3]
        if kind == "ctj": sh = None
    elif kind == "ctp": sp = lus(**q, c1=r.choice([(150, 110, 74), (120, 88, 66), (176, 140, 96), (130, 70, 56)]), cloak=NEG[i % 4] if i % 3 else None, cloak_len=.48, hat=("cinta", r.choice(BD)) if i % 2 else None, legs="bare")
    elif kind == "ctm": a, b = MUJ[(i * 5 + 1) % 6]; sp = S(**{**q, "beard": None, "build": .98, "tall": r.uniform(.92, .98)}, sex="f", style="long", hat=("manto", r.choice([(54, 46, 50), (110, 60, 56), (140, 116, 84)])) if i % 2 else ("cinta", b), torso="dress", c1=a, c2=a, trim=b, belt=b, puff=False, buttons=False, cloak=NEG[i % 4] if i % 3 == 0 else None, cloak_len=.46)
    elif kind == "ibr":      # short linen tunics edged with purple (Polybius 3, 114)
        sp = lus(**{**q, "beard": r.choice([None, "short", "stubble"])}, c1=(240, 234, 220), drop=.15, clavi=PUR, trim=PUR, hat=[("nervio", (176, 146, 104)), ("cinta", PUR), ("nervio", (150, 118, 80))][i % 3], belt=(206, 160, 84), vaina="hispana"); w, sh = "hispana" if i % 3 else "falcata", "ib1" if i % 3 else "lus1"
    elif kind == "lib": sp = S(**{**q, "skin": r.choice(PK), "beard": "full"}, hat=("monte", BRONZE, "cola" if i % 2 else None, (60, 46, 44)), torso="hamata" if i % 2 else "pectoral", c1=r.choice([(150, 60, 80), (206, 186, 146), (96, 110, 96)]), legs="bare", puff=False, sleeve="short", belt=LEATHER, shoe=(110, 70, 48), vaina="xifos"); w, sh = "hasta" if i % 3 else "xifos", f"rh{1 + i % 3}"
    elif kind == "arn":      # craftsmen of New Carthage
        sp = S(**{**q, "skin": r.choice(PK + LK), "beard": r.choice(["full", "short", "full", "stubble"])}, style=r.choice(["short", "curly"]), hat=[None, ("cinta", (196, 150, 84)), ("cap", (150, 70, 56)), None][i % 4], torso="bare" if i % 3 == 0 else "tunic", c1=r.choice([(196, 160, 104), (150, 104, 76), (120, 120, 100), (206, 186, 146)]), c2=(150, 110, 74), drop=.16, dirt=True, **ART)
        if i % 3 == 0: sp["c1"] = sp["c2"] = (150, 104, 70)
        if i % 3 != 2: sp["delantal"] = [(134, 86, 54), (110, 76, 56), (150, 104, 66)][i % 3 if i % 2 else 2]
    elif kind == "vig": sp = S(**rq, hat=("monte", BRONZE, "cola", RED), torso="hamata", c1=(176, 56, 46), vaina="hispana", **CAL); w = "vitis"
    elif kind == "ent": sp = S(**dict(rq, age=r.randint(18, 34)), torso="tunic", c1=r.choice([(196, 90, 70), (206, 186, 146), (190, 150, 100), (150, 120, 96)]), drop=.18, hat=("monte", BRONZE) if i % 2 else None, **CAL); w, sh = "madera20", "mimbre"
    elif kind == "vet": sp = S(**dict(rq, age=r.randint(30, 46), beard=r.choice(["stubble", "short"])), torso="tunic", c1=r.choice([(176, 60, 50), (190, 150, 100), (150, 104, 80)]), drop=.18, cloak=r.choice([(130, 96, 66), (110, 84, 70), (150, 110, 74)]), cloak_len=.44, vaina="hispana", scar=i % 3 == 0, **BAR)
    elif kind == "r133":     # Numantia 133 BC: the army in the sagum of the Celtiberians
        sp = S(**rq, torso="tunic", c1=r.choice([(150, 110, 84), (170, 70, 56), (130, 100, 80)]), drop=.18, hat=("monte", BRONZE, None) if i % 2 else None, cloak=NEG[i % 4], cloak_len=.52, vaina="hispana", **{**BAR, "greaves": i % 2 == 0, "gcol": PELO}); w, sh = "hispana" if i % 2 else None, "s150" if i % 4 == 1 else None
    elif kind == "aux20": sp = ctb(**q, c1=(150, 66, 54) if i % 2 else (196, 170, 126), cloak=NEG[i % 4], hat=("ctb", BRONZE, PUR) if i % 2 else ("nervio", (150, 118, 80))); w, sh = "hispana", ("ct2", "ct1")[i % 2]
    elif kind == "civ20": sp = S(**{**rq, "beard": None if f else r.choice([None, "short"])}, sex="f" if f else "m", style="long" if f else "short", hat=("gafas",) if i % 3 == 0 else None, torso="shirt", c1=r.choice([(96, 120, 140), (196, 90, 70), (120, 140, 96), (214, 180, 110), (110, 96, 130)]), c2=r.choice([(60, 70, 96), (90, 80, 70)]), **MOD)
    if kind in ("ctb", "ctj", "ctp", "r133", "aux20") and sp.get("cloak"): sp["sago"] = sp["cloak"]
    CASTX[key] = sp; KITX[key] = w; SHX[key] = sh; return key


for _k in ("noble", "occio_m", "emiliano"): CASTX[_k]["sago"] = CASTX[_k]["cloak"]
cast11.ERA.update(ER); cast11.ERA.update(KE)
for k in KE: cast12.KERA[k] = KE[k]
cast12.K12 = K12
# the same dress a little earlier (first war with Carthage, years before Cannae)
for k, v in (("cart", (-264, -146)), ("pleb", (-220, -100)), ("tribuno", (-220, -105))): cast11.ERA[k] = v; (cast12.KERA.__setitem__(k, v) if k in cast12.KERA else None)
