# -*- coding: utf-8 -*-
"""v23 cast of EP023 «No se cansaban»: the recruit at the post and his instructor (about AD 70), young Marius at Numantia, Cimbri and Teutones (113-101 BC), Aeduans and Arverni before Gergovia (52 BC), the mutineers of AD 14 — grey, scarred, toothless —
with Germanicus, the camp prefect Rufus and the centurion Lucilius, Hadrian and the African army (AD 128)"""
import random, zlib
from fig3 import S, STEEL, BRONZE, GOLD, WHITE, BLACK, RED, LEATHER
from act3 import CASTX, KITX, SHX
import cast11, cast12, cast22, gym23
from cast12 import SK, HR
from cast14 import CAL, OFI, TUN, SAG
from cast17 import BAR
from cast18 import tg
from cast22 import ALTO
TI = dict(age=19, skin=SK[1], hair=(110, 72, 44), build=.98)
N = {
    "tiro": S(**TI, torso="tunic", c1=(226, 212, 182), drop=.10, **CAL), "tiro_s": S(**TI, torso="tunic", c1=(226, 212, 182), drop=.10, dirt=True, **CAL),
    "tiro_a": S(**TI, hat=("gallic", STEEL, None, RED), torso="segmentata", c1=(176, 44, 40), vaina="gladius", apron=True, **CAL),
    "inst70": S(age=47, skin=SK[2], hair=(96, 84, 74), beard="stubble", hat=("gallic", (190, 150, 84), "trans", RED), torso="hamata", c1=(176, 44, 40), scar=True, build=1.12, phal=True, vaina="gladius", **{**CAL, "greaves": True}),
    "mario_j": S(age=24, skin=SK[2], hair=(70, 50, 38), beard="stubble", hat=("monte", BRONZE, "cola", RED), torso="hamata", c1=(176, 52, 44), cloak=(120, 60, 46), cloak_len=.40, vaina="hispana", **CAL),
    "litavico": S(age=33, skin=SK[0], hair=(176, 120, 66), style="long", beard="mustache", hat=None, torso="hamata", c1=(60, 92, 120), c2=(150, 110, 60), cloak=(110, 60, 90), cloak_len=.46, vaina="larga", torc=True, legs="bracae", puff=False, sleeve="long", belt=(110, 70, 44), shoe=(96, 66, 46)),
    "eporedo": S(age=24, skin=SK[0], hair=(206, 160, 92), style="long", torso="sayo", c1=(120, 60, 50), c2=(60, 92, 120), cloak=(60, 92, 78), cloak_len=.46, torc=True, legs="bracae", puff=False, sleeve="long", belt=GOLD, shoe=(96, 66, 46)),
    "germanico": S(age=28, skin=SK[0], hair=(150, 104, 62), gcol=(206, 164, 90), c1=(240, 232, 214), cloak=(150, 34, 44), cloak_trim=GOLD, cloak_len=.50, vaina="gladius", build=1.04, tall=1.03, **{**OFI, "greaves": True}),
    "rufo23": S(age=58, skin=SK[2], hair=(150, 144, 138), beard="stubble", gcol=(170, 174, 184), c1=(206, 190, 160), cloak=(96, 78, 66), cloak_len=.44, belly=.7, build=1.10, **OFI),
    "rufo23c": S(age=58, skin=SK[2], hair=(150, 144, 138), beard="stubble", torso="tunic", c1=(206, 190, 160), drop=.14, belly=.7, build=1.10, dirt=True, **BAR),
    "lucilio": S(age=44, skin=SK[1], hair=(60, 48, 40), hat=("gallic", STEEL, "trans", (40, 36, 38)), torso="hamata", c1=(150, 40, 38), scar=True, phal=True, build=1.14, vaina="gladius", **{**CAL, "greaves": True}),
    "desdent": S(age=66, skin=SK[2], hair=(214, 210, 202), beard="short", beard_col=(222, 218, 210), torso="tunic", c1=(170, 110, 90), drop=.16, cloak=(110, 90, 72), cloak_len=.42, build=.92, scar=True, dirt=True, **BAR),
    "torcido": S(age=64, skin=SK[1], hair=(206, 202, 196), style="tonsure", beard="stubble", beard_col=(214, 210, 204), torso="tunic", c1=(196, 160, 120), drop=.16, build=.90, scar=True, bandage=True, dirt=True, **BAR),
    "augusto23": tg(age=60, skin=SK[0], hair=(190, 184, 174), c=(244, 240, 230), t=(110, 40, 100)),
    "tacito23": dict(CASTX["tacito"]),
    "adriano": S(age=52, skin=SK[1], hair=(104, 84, 68), style="curly", beard="full", beard_col=(120, 100, 84), gcol=(222, 180, 96), c1=(244, 236, 218), cloak=(110, 40, 92), cloak_trim=GOLD, cloak_len=.50, build=1.10, tall=1.03, vaina="gladius", **{**OFI, "greaves": True}),
    "adriano_m": S(age=52, skin=SK[1], hair=(104, 84, 68), style="curly", beard="full", beard_col=(120, 100, 84), torso="hamata", c1=(206, 184, 146), cloak=(120, 92, 68), cloak_len=.42, build=1.10, tall=1.03, vaina="gladius", dirt=True, **CAL),
    "catulino": S(age=43, skin=SK[1], hair=(74, 58, 46), beard="short", gcol=(180, 184, 194), c1=(240, 232, 214), cloak=(170, 40, 44), cloak_len=.50, vaina="gladius", **{**OFI, "greaves": True}),
    "cantero": S(age=36, skin=SK[3], hair=(40, 32, 28), beard="full", hat=("cap", (150, 120, 84)), torso="tunic", drop=.18, c1=(206, 176, 130), dirt=True, **CAL),
    "rey_c": S(age=45, skin=SK[0], hair=(206, 170, 104), style="long", beard="long", hat=("monte", BRONZE, "cola", (236, 230, 216)), torso="hamata", c1=(84, 92, 76), c2=(112, 92, 70), cloak=(92, 76, 62), cloak_len=.48, build=1.2, tall=1.08, vaina="larga", legs="bracae", puff=False, sleeve="long", belt=(96, 66, 44), shoe=(84, 60, 44))}
A14 = (5, 25); A128 = (98, 140); G52 = (-62, -44)
ER = {"tiro": ALTO, "tiro_s": ALTO, "tiro_a": ALTO, "inst70": ALTO, "mario_j": (-134, -130), "litavico": G52, "eporedo": G52, "germanico": (5, 19), "rufo23": A14, "rufo23c": A14, "lucilio": A14, "desdent": A14, "torcido": A14, "augusto23": (-27, 14), "tacito23": (95, 120), "adriano": (117, 138), "adriano_m": (117, 138), "catulino": A128, "cantero": (50, 420), "rey_c": (-120, -100)}
CASTX.update(N); KITX.update({"inst70": "vitis", "tiro_a": "gladius", "lucilio": "vitis", "mario_j": None}); SHX.update({"tiro_a": "s70"})
KE = {"tir": ALTO, "vt14": A14, "edu": G52, "arv": G52, "cimb": (-120, -100), "aux128": A128, "cv128": A128, "sol": A128, "leg15h": A14, "enf7": ALTO}
_K0 = cast22.K12


def K12(kind, i=0):
    if kind not in KE: return _K0(kind, i)
    key = f"{kind}_{i:02d}"
    if key in CASTX: return key
    r = random.Random(zlib.crc32(("v23" + key).encode())); w = sh = None; q = dict(build=r.uniform(.98, 1.10), tall=r.uniform(.96, 1.04), age=r.randint(20, 42)); rq = dict(q, skin=r.choice(SK[:3]), hair=r.choice(HR), beard=r.choice([None, None, "stubble"]))
    if kind == "tir": sp = S(**dict(rq, age=r.randint(17, 22), beard=None, build=r.uniform(.90, 1.02)), torso="tunic", c1=r.choice([(226, 212, 182), (206, 186, 150), (214, 200, 172), (196, 160, 124)]), drop=.10, dirt=i % 3 == 0, **CAL)
    elif kind == "vt14":      # veterans of thirty campaigns: white hair, scars, worn tunics, some still with mail
        g = r.choice([(222, 218, 210), (200, 196, 190), (182, 176, 168)]); sp = S(**dict(rq, age=r.randint(56, 68), hair=g, beard=r.choice(["short", "stubble", "full"]), build=r.uniform(.86, .98)), style=r.choice(["short", "tonsure", "short"]), beard_col=g, torso="hamata" if i % 4 == 1 else "tunic", c1=r.choice([(170, 100, 84), (190, 154, 116), (150, 116, 92), (176, 72, 60)]), drop=.16, cloak=r.choice(SAG) if i % 3 == 0 else None, cloak_len=.42, scar=True, bandage=i % 4 == 2, dirt=True, **BAR)
    elif kind in ("edu", "arv"):    # Gauls: moustaches, chequered trousers, long shields; the Aeduans in blue and brown, the Arverni in green and red
        A_ = [((60, 92, 120), (150, 110, 60)), ((84, 110, 140), (120, 84, 60)), ((110, 84, 60), (60, 92, 120))] if kind == "edu" else [((84, 110, 70), (120, 60, 46)), ((150, 60, 46), (90, 84, 70)), ((120, 100, 60), (84, 110, 78))]; c, c2 = A_[i % 3]; m = i % 3 == 1; sp = S(**dict(q, skin=r.choice(SK[:2]), hair=r.choice([(206, 160, 92), (170, 110, 60), (120, 84, 54)]), beard="mustache"), style="long", hat=("monte", BRONZE, "cola", r.choice([RED, (236, 230, 216)])) if i % 2 else None, torso="hamata" if m else "sayo", c1=c, c2=c2, cloak=r.choice([(96, 76, 60), (110, 60, 50), (60, 84, 78)]) if i % 3 else None, cloak_len=.42, torc=i % 4 == 0, vaina="larga", legs="bracae", puff=False, sleeve="long", belt=(110, 70, 44), shoe=(96, 66, 46)); k0 = _K0("hel", i); w, sh = KITX.get(k0), SHX.get(k0)
    elif kind == "cimb":      # Cimbri and Teutones: big fair men, furs and rough wool, long shields
        c = r.choice([(110, 96, 74), (92, 100, 84), (134, 104, 74), (84, 84, 92)]); sp = S(**dict(q, build=r.uniform(1.10, 1.24), tall=r.uniform(1.02, 1.09), skin=SK[0], hair=r.choice([(216, 180, 112), (190, 130, 70), (232, 210, 160)]), beard=r.choice(["full", "long", "full"])), style="long", hat=("monte", BRONZE, "cola", (236, 230, 216)) if i % 3 == 0 else None, torso="bare" if i % 5 == 4 else "sayo", c1=c, c2=r.choice([(112, 92, 70), (84, 78, 72)]), cloak=r.choice([(96, 76, 58), (120, 100, 80), (70, 62, 58)]) if i % 2 == 0 else None, cloak_len=.46, legs="bracae", puff=False, sleeve="long", belt=(96, 66, 44), shoe=(84, 60, 44)); k0 = _K0("hel", i); w, sh = KITX.get(k0), SHX.get(k0)
    elif kind == "aux128": sp = S(**dict(rq, beard=r.choice(["short", "full", "stubble"]), skin=r.choice(SK[1:])), hat=("gallic", r.choice([BRONZE, STEEL])), torso="hamata", c1=r.choice([(206, 186, 146), (150, 120, 84)]), c2=(120, 96, 70), vaina="larga", **dict(CAL, legs="bracae", caligae=True)); w, sh = "hasta", "auxr"
    elif kind == "cv128": sp = S(**dict(rq, beard=r.choice(["short", "full", "stubble"]), skin=r.choice(SK[1:])), hat=("gallic", STEEL, "larga", r.choice([RED, (236, 200, 90)])), torso="hamata", c1=(176, 90, 56), c2=(120, 96, 70), cloak=r.choice([(140, 54, 46), (206, 170, 100)]), cloak_len=.34, vaina="larga", **dict(CAL, legs="bracae", caligae=True)); w = "hasta"
    elif kind == "sol": sp = S(**dict(rq, beard=r.choice(["short", "full", "stubble"]), skin=r.choice(SK[1:])), torso="tunic", c1=r.choice([(206, 186, 146), (226, 212, 182), (176, 60, 48), (190, 150, 110)]), drop=.12, dirt=True, **CAL)      # legionaries at work, sleeves up
    elif kind == "enf7": sp = dict(CASTX[_K0("enf", i)])
    elif kind == "leg15h": k0 = _K0("leg15", i); sp = dict(CASTX[k0], hat=None)
    CASTX[key] = sp; KITX[key] = w; SHX[key] = sh; return key


cast11.ERA.update(ER); cast11.ERA.update(KE)
for k in KE: cast12.KERA[k] = KE[k]
cast12.K12 = K12
