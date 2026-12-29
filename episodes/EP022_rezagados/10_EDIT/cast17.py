# -*- coding: utf-8 -*-
"""v17 cast of EP017 «La tortuga romana»: -295 Sentinum · -293 Aquilonia · -169 Heracleum · -53 Carrhae · -36 Antony · 69 Cremona · Dio, Plutarch, Livy, Tacitus ·
Byzantium c. 600 · Barcelona 800-801 · 1930s Dura · Kiev 2014 · today. Every figure carries the years his clothes are right for."""
import random, zlib
from fig3 import S, STEEL, BRONZE, GOLD, WHITE, BLACK, RED, LEATHER
from act3 import CASTX, KITX, SHX
import cast11, cast12, cast14, cast15, cast16
from cast12 import SK, HR
from cast14 import CAL, CEN, OFI, TUN, SAG, PALE, FAIR
BAR = dict(shoe=(120, 82, 52), legs="bare", puff=False, sleeve="short", belt=(110, 70, 44))
PS = [(206, 156, 112), (190, 140, 98), SK[2]]; PH = [(44, 34, 30), (60, 44, 34), (34, 28, 28)]
PT = dict(legs="salwar", puff=False, sleeve="long", belt=(96, 60, 44), shoe=(110, 66, 46), style="bob")
PA_ = [((62, 96, 120), (206, 176, 96)), ((150, 60, 52), (226, 196, 130)), ((84, 110, 78), (214, 190, 130)), ((176, 130, 62), (110, 44, 48)), ((110, 74, 116), (222, 196, 120)), ((196, 172, 130), (60, 86, 110))]
BRZ = (186, 148, 86); IRN = (150, 154, 166)
def par(c1, tr, c2, **k): return S(**{**dict(torso="tunic", c1=c1, cruzado=tr, trim=tr, c2=c2, drop=.23), **PT, **k})
N = {
    "antonio": S(age=46, skin=SK[1], hair=(74, 54, 40), style="curly", gcol=(200, 166, 96), c1=(170, 40, 38), cloak=(128, 34, 62), cloak_trim=GOLD, cloak_len=.50, tall=1.05, build=1.12, **OFI),
    "antonio_h": S(age=46, skin=SK[1], hair=(74, 54, 40), style="curly", beard="full", gcol=(170, 140, 90), c1=(150, 44, 42), cloak=(104, 40, 56), cloak_len=.48, tall=1.05, build=1.10, dirt=True, **OFI),
    "antonio_e": S(age=50, skin=SK[1], hair=(84, 62, 48), style="curly", hat=("cinta", (236, 230, 214)), torso="tunic", c1=(236, 228, 206), clavi=(128, 34, 62), trim=GOLD, drop=.24, cloak=(128, 34, 62), cloak_trim=GOLD, cloak_len=.50, tall=1.05, build=1.14, **BAR),
    "cleopatra": S(sex="f", age=36, skin=(206, 156, 116), hair=(40, 30, 30), style="bun", hat=("cinta", (240, 236, 222)), torso="dress", c1=(236, 230, 214), c2=(236, 230, 214), belt=GOLD, puff=False, buttons=False, trim=GOLD, torc=True, cloak=(60, 110, 130), cloak_trim=GOLD, cloak_len=.48),
    "craso": S(age=61, skin=SK[1], hair=(190, 186, 180), gcol=(190, 160, 96), c1=(220, 206, 180), cloak=(60, 48, 54), cloak_trim=GOLD, cloak_len=.50, tall=.99, build=1.04, **OFI),
    "publio": S(age=29, skin=SK[1], hair=(90, 62, 44), gcol=(180, 184, 194), c1=(170, 44, 40), cloak=(160, 40, 40), cloak_len=.42, tall=1.02, **OFI),
    "publio_h": S(age=29, skin=SK[1], hair=(90, 62, 44), gcol=(160, 160, 170), c1=(170, 44, 40), cloak=(140, 44, 42), cloak_len=.40, tall=1.02, bandage=True, dirt=True, **OFI),
    "escudero": S(age=26, skin=SK[2], hair=(50, 38, 30), hat=("monte", BRONZE, "cola", (60, 46, 44)), torso="hamata", c1=(190, 160, 120), vaina="gladius", dirt=True, **CAL),
    "surena": par((128, 40, 60), GOLD, (72, 58, 96), age=29, skin=(214, 166, 124), hair=(52, 38, 32), beard="short", hat=("cinta", GOLD), torc=True, tall=1.07, build=1.06, cloak=(60, 84, 120), cloak_trim=GOLD, cloak_len=.46),
    "jefe_p": par((70, 92, 124), GOLD, (150, 60, 52), age=44, skin=PS[0], hair=(60, 48, 42), beard="full", hat=("persian", (206, 180, 130), GOLD), torc=True, build=1.08),
    "cent36": S(age=41, skin=SK[2], hair=(60, 46, 38), hat=("monte", (176, 180, 188), "trans", RED), c1=(176, 48, 42), build=1.08, scar=True, beard="stubble", **CEN),
    "leg_h": S(age=27, skin=SK[1], hair=(76, 54, 40), hat=("monte", BRONZE, "cola", RED), torso="hamata", c1=(176, 48, 42), vaina="gladius", beard="stubble", **CAL),
    "dion": S(age=60, skin=SK[1], hair=(150, 142, 134), style="curly", beard="full", beard_col=(168, 160, 150), torso="toga", c1=(238, 232, 216), c2=WHITE, trim=(134, 44, 84), puff=False, sleeve="short", legs="bare", belt=None, shoe=(134, 50, 44)),
    "plutarco": S(age=57, skin=SK[2], hair=(120, 108, 98), style="curly", beard="full", beard_col=(140, 128, 118), torso="toga", c1=(120, 134, 120), c2=WHITE, trim=(206, 176, 110), puff=False, sleeve="short", legs="bare", belt=None, shoe=(120, 82, 52)),
    "livio": S(age=54, skin=SK[0], hair=(176, 168, 158), torso="toga", c1=(240, 234, 220), c2=WHITE, trim=(150, 60, 50), puff=False, sleeve="short", legs="bare", belt=None, shoe=(120, 82, 52)),
    "escipion": S(age=38, skin=SK[1], hair=(80, 58, 42), hat=("monte", BRONZE, "plumas", (236, 230, 216)), torso="pectoral", rich=True, c1=(170, 44, 40), cloak=(150, 40, 40), cloak_len=.42, vaina="gladius", greaves=True, gcol=BRONZE, build=1.06, **CAL),
    "jefe_g": S(age=46, skin=PALE, hair=(200, 150, 84), style="long", hat=("agen", BRONZE, "cola", (60, 50, 50)), beard="mustache", torso="sayo", c1=(96, 60, 100), c2=(134, 104, 72), plaid=(214, 180, 96), legs="bracae", puff=False, torc=True, cloak=(60, 90, 84), cloak_len=.46, belt=LEATHER, shoe=(96, 66, 46), vaina="larga", build=1.12, tall=1.05),
    "luchador_a": S(age=24, skin=SK[2], hair=(50, 38, 30), hat=("monte", BRONZE, "cola", RED), torso="pectoral", c1=(170, 44, 40), vaina="gladius", **CAL),
    "luchador_b": S(age=25, skin=SK[1], hair=(90, 62, 42), hat=("monte", (176, 180, 188), "cola", (236, 230, 216)), torso="pectoral", c1=(60, 84, 120), vaina="gladius", **CAL),
    "carpint": S(age=46, skin=SK[2], hair=(90, 76, 66), beard="short", torso="tunic", c1=(176, 140, 96), drop=.24, **BAR), "aprendiz": S(age=18, skin=SK[1], hair=(110, 76, 48), style="curly", torso="tunic", c1=(206, 190, 156), drop=.23, **BAR),
    "cent69": S(age=43, skin=SK[1], hair=(80, 62, 48), hat=("gallic", STEEL, "trans", RED), torso="hamata", c1=(176, 44, 40), vaina="gladius", phal=True, greaves=True, gcol=(190, 190, 196), scar=True, **CAL),
    "cent69v": S(age=45, skin=SK[2], hair=(60, 48, 40), hat=("gallic", (180, 150, 90), "trans", (60, 84, 120)), torso="hamata", c1=(60, 84, 120), vaina="gladius", phal=True, **CAL),
    "volusio": S(age=30, skin=SK[2], hair=(54, 40, 32), hat=("gallic", STEEL), torso="segmentata", c1=(176, 44, 40), vaina="gladius", apron=True, dirt=True, build=1.08, **CAL),
    "arq30": S(age=44, skin=SK[0], hair=(120, 88, 56), beard="mustache", hat=("sun", (226, 210, 170)), torso="shirt", c1=(226, 214, 184), c2=(160, 138, 100), legs="breeches", hose=(190, 170, 130), puff=False, boot=True, shoe=(110, 76, 50), belt=(110, 74, 48)),
    "arq30b": S(sex="f", age=32, skin=SK[0], hair=(130, 84, 52), style="bob", hat=("sun", (236, 226, 200)), torso="shirt", c1=(196, 206, 196), c2=(150, 126, 92), legs="breeches", hose=(180, 160, 124), puff=False, boot=True, shoe=(110, 76, 50), belt=(110, 74, 48)),
    "obrero30": S(age=30, skin=PS[1], hair=(36, 28, 28), beard="mustache", hat=("turban", (236, 230, 212)), torso="tunic", c1=(150, 160, 170), drop=.30, legs="salwar", puff=False, sleeve="long", belt=(130, 50, 46), shoe=(110, 76, 50)),
    "carlo_l": S(age=22, skin=SK[0], hair=(170, 120, 70), hat=("spangen", (190, 194, 202)), torso="hamata", c1=(60, 84, 130), beard="short", cloak=(60, 84, 130), cloak_trim=GOLD, cloak_len=.50, legs="bracae", c2=(150, 60, 50), puff=False, sleeve="long", sl=(60, 84, 130), belt=GOLD, shoe=(110, 70, 46), vaina="larga"),
    "sadun": S(age=44, skin=PS[1], hair=(40, 30, 28), beard="full", hat=("turban", (238, 232, 216)), torso="kaftan", legs="salwar", c1=(70, 110, 96), c2=(206, 190, 150), c3=GOLD, trim=GOLD, puff=False, belt=(150, 60, 48), shoe=(120, 70, 46), sash=None),
    "maur": S(age=50, skin=SK[1], hair=(110, 94, 80), beard="short", hat=("spangen", GOLD, None), torso="hamata", c1=(150, 40, 60), cloak=(128, 36, 80), cloak_trim=GOLD, cloak_len=.52, legs="bracae", c2=(206, 190, 150), puff=False, sleeve="long", sl=(150, 40, 60), belt=GOLD, shoe=(130, 50, 46), vaina="larga"),
    "host": dict(CASTX["host"]), "amiga": dict(CASTX["amiga"]), "amigo": dict(CASTX["amigo"])}
for k in ("host", "amiga", "amigo"): N[k]["c1"] = {"host": (52, 92, 96), "amiga": (166, 74, 62), "amigo": (92, 96, 140)}[k]
A36, C53 = (-44, -28), (-58, -46); HOY = (2000, 2100)
ER = {k: A36 for k in ("antonio", "antonio_h", "antonio_e", "cleopatra", "cent36", "jefe_p", "leg_h")}; ER.update({k: C53 for k in ("craso", "publio", "publio_h", "escudero", "surena")})
ER["leg_h"] = (-60, -28); ER["cent36"] = (-60, -28); ER["jefe_p"] = (-60, -28)
ER.update({"dion": (195, 235), "plutarco": (70, 122), "livio": (-30, 17), "escipion": (-300, -280), "jefe_g": (-320, -50), "luchador_a": (-200, 17), "luchador_b": (-200, 17), "carpint": (-200, 260), "aprendiz": (-200, 260), "cent69": (45, 110), "cent69v": (60, 75), "volusio": (45, 110), "arq30": (1920, 1945), "arq30b": (1920, 1945), "obrero30": (1880, 1950), "carlo_l": (780, 820), "sadun": (750, 1000), "maur": (560, 640), "host": HOY, "amiga": HOY, "amigo": HOY})
CASTX.update(N); KITX.update({"antonio": None, "cent36": "vitis", "escudero": "gladius", "leg_h": "pilum", "escipion": "gladius", "jefe_g": "spatha", "luchador_a": "gladius", "luchador_b": "gladius", "cent69": "vitis", "cent69v": "vitis", "volusio": "gladius", "carlo_l": "spatha", "sadun": "kilij", "maur": "spatha"})
SHX.update({"luchador_a": "juego", "luchador_b": "juego", "leg_h": "s36", "volusio": "s69f", "escipion": "s150"})
KE = {"l36": (-60, -28), "l36m": (-60, -28), "sg36": (-60, -28), "cr": (-60, -28), "cv36": (-60, -28), "par": (-60, 100), "cata": (-60, 100), "l69": (45, 110), "l69v": (60, 75), "l293": (-320, -200), "sam": (-340, -280), "gal": (-320, -50), "gald": (-320, -50), "mac": (-220, -160), "l169": (-200, -140), "juv": (-200, 17), "biz": (560, 660), "per": (500, 650), "fra": (770, 830), "and": (750, 1000), "pol": HOY, "man": HOY, "civr": (-300, 300), "l230": (195, 270)}
_K0 = cast16.K12


def K12(kind, i=0):
    """EP017 kinds; anything else falls back to the earlier dealers"""
    if kind not in KE: return _K0(kind, i)
    key = f"{kind}_{i:02d}"
    if key in CASTX: return key
    r = random.Random(zlib.crc32(("v17" + key).encode())); sk = r.choice(SK[:3]); hr = r.choice(HR); w = sh = None; tu = r.choice(TUN[:3])
    q = dict(skin=sk, hair=hr, beard=r.choice([None, None, "stubble", "short"]), build=r.uniform(.97, 1.08), tall=r.uniform(.97, 1.03), age=r.randint(20, 42))
    if kind in ("l36", "l36m"):
        sp = S(**q, hat=("monte", r.choice([BRONZE, (176, 126, 64), (172, 176, 184)]), r.choice(["cola", None, "cola"]), r.choice([RED, (60, 46, 44), (222, 210, 190)])), torso="hamata", c1=tu, vaina="gladius", **CAL); w, sh = ("gladius", "pilum")[i % 2], ("s36", "s36b")[i % 2]
        if kind == "l36m": sp.update(dirt=True, bandage=i % 3 == 0, cloak=r.choice(SAG), cloak_len=.38)
    elif kind == "sg36": sp = S(**q, hat=("wolf", r.choice([(150, 112, 74), (120, 96, 76)])), torso="hamata", c1=tu, vaina="gladius", **CAL); w = ("signum", "aquila", "vexil")[i % 3]
    elif kind == "cr": sp = S(**dict(q, age=r.randint(17, 24)), hat=r.choice([None, ("cap", (134, 92, 60))]), torso="tunic", c1=r.choice([(206, 190, 156), (190, 160, 120)]), **CAL); w = ("hasta", None)[i % 2]
    elif kind == "cv36": sp = S(**dict(q, skin=PALE, hair=r.choice(FAIR), beard="mustache"), hat=("agen", STEEL, "cola", RED), torso="sayo", c1=r.choice([(104, 84, 120), (70, 100, 90), (150, 90, 60)]), plaid=(214, 190, 130), c2=(120, 96, 70), legs="bracae", puff=False, belt=LEATHER, shoe=(104, 76, 52), cloak=r.choice(SAG), cloak_len=.32); w = "hasta"
    elif kind == "par":
        a, b = PA_[i % 6]; sp = par(a, b, r.choice([(206, 186, 146), (120, 84, 60), (84, 78, 96), (150, 110, 70)]), **{**q, "skin": r.choice(PS), "hair": r.choice(PH), "beard": r.choice(["short", "full", "mustache"])}, hat=[("cinta", b), ("persian", (206, 180, 130), b), ("cinta", (236, 228, 208))][i % 3])
    elif kind == "cata": m = (BRZ, IRN)[i % 2]; sp = S(**{**q, "skin": r.choice(PS), "hair": r.choice(PH), "beard": "short", "build": 1.12}, style="bob", hat=("cata", m, r.choice([RED, None, (60, 84, 120)])), torso="hamata", steel=m, escamas=m, c1=(120, 44, 50), sl=m, c2=m, legs="bracae", puff=False, sleeve="long", vamb=m, greaves=True, gcol=m, belt=(110, 60, 44), shoe=mixd(m)); w = "kontos"
    elif kind in ("l69", "l69v"): v = kind == "l69v"; sp = S(**q, hat=("gallic", (184, 156, 96) if v and i % 2 else STEEL), torso="hamata" if i % 3 == 2 else "segmentata", c1=(60, 84, 120) if v else (176, 44, 40), vaina="gladius", apron=True, **CAL); w, sh = ("gladius", "pilum")[i % 2], "s69v" if v else "s69f"
    elif kind in ("l293", "l169"): sp = S(**q, hat=("monte", BRONZE, "plumas", r.choice([(44, 40, 48), (110, 40, 90)])), torso="hamata" if kind == "l169" and i % 4 == 3 else "pectoral", c1=r.choice([(196, 176, 140), (176, 60, 50), (210, 196, 168)]), vaina="gladius", **CAL); w, sh = ("gladius", "pilum")[i % 2], ("s150", "s150b")[i % 2]
    elif kind == "sam": sp = S(**{**q, "skin": r.choice(SK[1:3])}, hat=("monte", BRONZE, "plumas", r.choice([(236, 230, 214), (60, 84, 120)])), torso="pectoral", c1=r.choice([(232, 226, 210), (84, 104, 130)]), belt=GOLD, greaves=True, gcol=BRONZE, **{a: b for a, b in CAL.items() if a != "belt"}); w, sh = "hasta", ("sam", "sam2")[i % 2]
    elif kind in ("gal", "gald"):
        lime = r.random() < .4; a, b = r.choice(cast14.PL); sp = S(**dict(q, skin=PALE, beard=r.choice(["mustache", "mustache", None]), hair=(226, 206, 160) if lime else r.choice(FAIR)), style="short" if lime else "bob", hat=("cal",) if lime else r.choice([None, ("agen", BRONZE)]), torso="bare" if kind == "gald" and i % 2 else "sayo", c1=a, plaid=b, c2=r.choice([(134, 104, 72), (96, 92, 78), (120, 70, 56)]), legs="bracae", puff=False, belt=LEATHER, shoe=(104, 76, 52), torc=r.random() < .4); w, sh = ("spatha", "framea")[i % 2], ("g1", "g2", "g3")[i % 3]
    elif kind == "mac": sp = S(**{**q, "beard": r.choice(["short", None])}, hat=("corinthian", BRONZE, RED) if i % 2 else ("cap", (150, 60, 50)), torso="pectoral", c1=r.choice([(150, 50, 60), (90, 70, 110)]), greaves=True, gcol=BRONZE, **CAL); w, sh = "hasta", "caetra"
    elif kind == "juv": sp = S(**{**q, "beard": None, "age": r.randint(17, 21)}, hat=("monte", (206, 160, 80)), torso="tunic", c1=((226, 210, 176), (176, 52, 44))[i % 2], vaina=None, **CAL); w, sh = None, "juego"
    elif kind == "l230": sp = S(**{**q, "beard": r.choice(["short", "full"])}, hat=("gallic", (176, 180, 188)), torso="hamata", c1=(206, 190, 160), c2=(120, 96, 76), cloak=r.choice(SAG), cloak_len=.42, vaina="larga", sl=(206, 190, 160), **dict(CAL, legs="bracae", caligae=False, sleeve="long")); w, sh = "hasta", "dura"
    elif kind == "biz": sp = S(**{**q, "beard": r.choice(["short", "full"])}, hat=("spangen", (180, 184, 194)), torso="hamata", c1=r.choice([(150, 50, 60), (60, 84, 130)]), sl=(206, 190, 150), c2=(150, 110, 70), legs="bracae", puff=False, sleeve="long", belt=(110, 70, 44), shoe=(96, 66, 46), vaina="larga"); w, sh = "hasta", ("biz", "biz2")[i % 2]
    elif kind == "per": sp = S(**{**q, "skin": r.choice(PS), "hair": r.choice(PH), "beard": "full"}, style="long", hat=("spangen", (190, 150, 84)), torso="kaftan", legs="salwar", c1=r.choice([(150, 60, 90), (60, 110, 110), (190, 140, 60)]), c2=(214, 196, 150), c3=GOLD, trim=GOLD, puff=False, belt=(110, 60, 44), shoe=(110, 66, 46)); w = "hasta"
    elif kind == "fra": sp = S(**{**q, "hair": r.choice(FAIR + HR[:2]), "beard": r.choice(["mustache", "short", None])}, hat=("spangen", (176, 180, 190)), torso="hamata", c1=r.choice([(70, 100, 80), (150, 60, 50), (90, 80, 110)]), sl=(180, 160, 120), c2=r.choice([(150, 110, 70), (110, 60, 50)]), legs="bracae", puff=False, sleeve="long", belt=(110, 70, 44), shoe=(96, 66, 46), vaina="larga"); w, sh = ("spatha", "hasta")[i % 2], ("franco", "franco2")[i % 2]
    elif kind == "and": sp = S(**{**q, "skin": r.choice(PS), "hair": r.choice(PH), "beard": "full"}, hat=("turban", r.choice([(238, 232, 216), (206, 176, 110), (120, 150, 140)])), torso="hamata" if i % 3 == 0 else "tunic", drop=.30, c1=r.choice([(214, 200, 166), (90, 124, 110), (160, 90, 60)]), sl=(226, 214, 186), c2=(206, 190, 150), legs="salwar", puff=False, sleeve="long", belt=(150, 60, 48), shoe=(120, 70, 46)); w, sh = "hasta", "adarga"
    elif kind == "pol": sp = S(**{**q, "beard": None}, hat=("riot", (52, 58, 70)), torso="shirt", c1=(66, 74, 92), c2=(56, 62, 78), legs="jeans", puff=False, sleeve="long", boot=True, shoe=(36, 36, 42), belt=(30, 30, 36), vamb=(44, 48, 58)); w, sh = None, "riot"
    elif kind == "man": sp = S(**{**q, "beard": r.choice([None, "short"])}, hat=r.choice([("cap", (170, 60, 50)), ("cap", (70, 90, 120)), ("cap", (90, 96, 90))]), torso="shirt", c1=r.choice([(110, 80, 60), (70, 90, 110), (90, 100, 80), (130, 60, 60)]), c2=(60, 70, 90), legs="jeans", puff=False, sleeve="long", boot=True, shoe=(60, 50, 46))
    elif kind == "civr": fem = i % 2 == 1; sp = S(**dict(q, beard=None if fem else r.choice(["short", None])), sex="f" if fem else "m", style="bun" if fem else "short", torso="dress" if fem else "tunic", c1=r.choice([(206, 176, 130), (150, 104, 76), (110, 130, 120), (190, 90, 70), (226, 214, 184)]), drop=.24, buttons=False, **(dict(puff=False, belt=LEATHER) if fem else BAR))
    CASTX[key] = sp; KITX[key] = w; SHX[key] = sh; return key
def mixd(c): return tuple(int(v * .7) for v in c)


cast11.ERA.update(ER); cast11.ERA.update(KE)
for k in KE: cast12.KERA[k] = KE[k]
cast12.K12 = K12
