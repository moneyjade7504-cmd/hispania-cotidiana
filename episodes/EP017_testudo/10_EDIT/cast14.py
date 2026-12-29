# -*- coding: utf-8 -*-
"""v14 cast of EP014 «Campamento romano de noche». Negative years = before Christ. Every figure declares the years his clothes are right for.
c. -150 the army Polybius saw · -54 Caesar, the Nervii and the Eburones · 15 Caecina and Arminius · c. 70 Josephus · c. 390 Vegetius · today"""
import random, zlib
from fig3 import S, STEEL, STEEL_D, BRONZE, GOLD, WHITE, BLACK, RED, LEATHER
from act3 import CASTX, KITX, SHX
import cast11, cast12
from cast12 import SK, HR

CAL = dict(shoe=(120, 82, 52), caligae=True, legs="bare", puff=False, sleeve="short", belt=(110, 70, 44))
TUN = [(176, 52, 44), (214, 200, 172), (190, 72, 56), (206, 186, 150)]; SAG = [(120, 84, 58), (104, 70, 52), (134, 100, 70), (96, 78, 66)]; MUS = (206, 160, 92)
FAIR = [(206, 160, 92), (186, 132, 72), (150, 96, 56), (222, 186, 124)]; PALE = (236, 196, 162)
PL = [((62, 92, 78), (200, 170, 90)), ((120, 60, 50), (60, 70, 90)), ((92, 84, 120), (206, 190, 140)), ((128, 100, 60), (70, 50, 44)), ((60, 80, 110), (190, 90, 60))]
CEN = dict(CAL, torso="hamata", phal=True, greaves=True, gcol=(190, 190, 196), vaina="gladius")
OFI = dict(shoe=(96, 60, 44), boot=False, legs="bare", torso="cuirass", c4=WHITE, belt=(176, 44, 40), puff=False, sleeve="bare", greaves=False)
N = {
    # ---------------- Gaul, winter of 54 BC
    "cesar": S(age=46, skin=SK[0], hair=(96, 80, 66), gcol=(196, 170, 110), c1=(170, 40, 38), cloak=(170, 34, 36), cloak_trim=GOLD, cloak_len=.50, tall=1.04, build=.95, **OFI),
    "qcicero": S(age=48, skin=SK[0], hair=(90, 70, 56), gcol=(176, 130, 76), c1=WHITE, cloak=(140, 60, 50), cloak_len=.48, build=.92, beard="stubble", **OFI),
    "sabino": S(age=44, skin=SK[1], hair=(70, 52, 42), gcol=(184, 140, 84), c1=WHITE, cloak=(150, 52, 46), cloak_len=.46, **OFI),
    "cota": S(age=47, skin=SK[2], hair=(120, 112, 104), gcol=(150, 154, 164), c1=(170, 44, 40), cloak=(96, 70, 58), cloak_len=.46, **OFI),
    "cota_h": S(age=47, skin=SK[2], hair=(120, 112, 104), gcol=(150, 154, 164), c1=(170, 44, 40), cloak=(96, 70, 58), cloak_len=.46, bandage=True, dirt=True, **OFI),
    "pulon": S(age=36, skin=SK[2], hair=(50, 38, 30), hat=("monte", BRONZE, "trans", RED), c1=(176, 48, 42), build=1.10, scar=True, **CEN),
    "voreno": S(age=38, skin=SK[1], hair=(120, 84, 54), hat=("monte", (176, 180, 188), "trans", (240, 234, 220)), c1=(214, 200, 172), build=1.04, beard="stubble", **CEN),
    "petrosidio": S(age=34, skin=SK[1], hair=(60, 44, 34), hat=("wolf", (150, 112, 74)), torso="hamata", c1=(176, 48, 42), vaina="gladius", **CAL),
    "esclavo": S(age=24, skin=PALE, hair=(150, 96, 56), style="curly", torso="tunic", c1=(150, 128, 96), c2=(120, 100, 76), legs="bracae", puff=False, sleeve="long", shoe=(104, 76, 52), belt=LEATHER, drop=.14),
    "vertico": S(age=40, skin=PALE, hair=(186, 132, 72), style="bob", beard="mustache", torso="sayo", c1=(110, 84, 120), c2=(190, 160, 110), plaid=(206, 190, 140), legs="bracae", puff=False, torc=True, cloak=(80, 96, 80), cloak_len=.40, shoe=(104, 76, 52)),
    "ambiorix": S(age=42, skin=PALE, hair=(200, 150, 84), style="long", beard="mustache", torso="hamata", c1=(62, 100, 84), c2=(134, 72, 56), plaid=(226, 196, 110), legs="bracae", puff=False, sleeve="long", sl=(62, 100, 84), torc=True, cloak=(130, 48, 50), cloak_trim=GOLD, cloak_len=.48, vaina="larga", belt=LEATHER, shoe=(96, 66, 46), build=1.08, tall=1.06),
    "jefe_n": S(age=50, skin=PALE, hair=(170, 150, 130), style="long", hat=("agen", (170, 174, 182), "cola", (60, 50, 50)), beard="mustache", torso="hamata", c1=(130, 64, 50), c2=(90, 84, 62), plaid=(206, 180, 110), legs="bracae", puff=False, sleeve="long", sl=(130, 64, 50), torc=True, cloak=(70, 84, 96), cloak_len=.48, vaina="larga", build=1.12, tall=1.04),
    # ---------------- Germany, AD 15
    "cecina": S(age=62, skin=SK[2], hair=(196, 192, 186), gcol=(180, 184, 194), c1=(170, 40, 38), cloak=(150, 36, 36), cloak_len=.48, build=1.04, beard="stubble", scar=True, **OFI),
    "arminio": S(age=32, skin=PALE, hair=(206, 160, 92), style="long", beard="full", torso="hamata", c1=(70, 88, 96), c2=(96, 76, 60), legs="bracae", puff=False, sleeve="long", sl=(70, 88, 96), cloak=(90, 62, 46), fur=(120, 94, 70), cloak_len=.46, vaina="larga", belt=LEATHER, shoe=(96, 66, 46), build=1.08, tall=1.07),
    "inguiomero": S(age=56, skin=PALE, hair=(190, 180, 166), style="long", hat=("nudo",), beard="long", beard_col=(200, 190, 176), torso="sayo", c1=(116, 70, 52), c2=(84, 80, 70), legs="bracae", puff=False, cloak=(70, 60, 56), fur=(150, 126, 98), cloak_len=.46, vaina="larga", shoe=(96, 66, 46), build=1.2, tall=1.03),
    "inguiomero_h": S(age=56, skin=PALE, hair=(190, 180, 166), style="long", beard="long", beard_col=(200, 190, 176), torso="sayo", c1=(116, 70, 52), c2=(84, 80, 70), legs="bracae", puff=False, cloak=(70, 60, 56), fur=(150, 126, 98), cloak_len=.46, shoe=(96, 66, 46), build=1.2, tall=1.03, bandage=True, dirt=True),
    "optio15": S(age=35, skin=SK[1], hair=(60, 46, 36), hat=("gallic", STEEL, "larga", (236, 230, 216)), torso="hamata", c1=(176, 48, 42), vaina="gladius", **CAL),
    # ---------------- the witnesses
    "josefo": S(age=40, skin=SK[2], hair=(46, 34, 28), style="curly", beard="full", torso="toga", c1=(232, 222, 200), c2=WHITE, trim=(60, 84, 130), puff=False, sleeve="short", legs="bare", belt=None, shoe=(120, 82, 52)),
    "polibio": S(age=55, skin=SK[1], hair=(150, 142, 132), style="curly", beard="full", beard_col=(170, 162, 150), torso="toga", c1=(206, 190, 156), c2=WHITE, trim=(150, 52, 46), puff=False, sleeve="short", legs="bare", belt=None, shoe=(120, 82, 52)),
    "tacito": S(age=55, skin=SK[0], hair=(120, 112, 104), torso="toga", c1=(240, 236, 226), c2=WHITE, trim=(134, 44, 84), puff=False, sleeve="short", legs="bare", belt=None, shoe=(134, 50, 44)),
    "vegecio": S(age=52, skin=SK[1], hair=(110, 100, 92), beard="short", torso="tunic", c1=(226, 214, 184), c2=(110, 96, 84), clavi=(110, 50, 90), trim=(110, 50, 90), drop=.27, legs="bracae", puff=False, sleeve="long", cloak=(90, 60, 70), cloak_len=.50, belt=(110, 70, 44), shoe=(70, 52, 42)),
    # ---------------- the camp Polybius describes, about -150
    "consul": S(age=50, skin=SK[1], hair=(110, 100, 92), gcol=(196, 160, 90), c1=WHITE, cloak=(130, 40, 70), cloak_trim=GOLD, cloak_len=.50, **OFI),
    "tribuno": S(age=34, skin=SK[0], hair=(70, 52, 40), gcol=(180, 134, 76), c1=WHITE, cloak=(226, 218, 200), cloak_trim=(134, 44, 84), cloak_len=.46, **OFI),
    "tribuno_b": S(age=41, skin=SK[2], hair=(50, 40, 34), gcol=(190, 150, 90), c1=WHITE, cloak=(226, 218, 200), cloak_trim=(134, 44, 84), cloak_len=.46, **OFI),
    "cent150": S(age=42, skin=SK[2], hair=(60, 46, 38), hat=("monte", BRONZE, "trans", (44, 40, 48)), torso="hamata", c1=(196, 176, 140), vaina="gladius", scar=True, **CAL),
    "optio150": S(age=33, skin=SK[1], hair=(80, 58, 42), hat=("monte", BRONZE, "plumas", (44, 40, 48)), torso="pectoral", c1=(196, 176, 140), vaina="gladius", greaves=False, **CAL),
    "dormido": S(age=20, skin=SK[1], hair=(66, 48, 36), style="short", torso="tunic", c1=(206, 190, 156), hat=("wolf", (134, 120, 106)), vaina="gladius", **CAL),
    "dormido_s": S(age=20, skin=SK[1], hair=(66, 48, 36), style="short", torso="tunic", c1=(206, 190, 156), **CAL),
    "dormido_h": S(age=20, skin=SK[1], hair=(66, 48, 36), style="short", torso="tunic", c1=(170, 152, 122), dirt=True, bandage=True, **CAL),
    "madre": S(sex="f", age=50, skin=SK[1], hair=(120, 110, 100), style="bun", hat=("coif", (206, 190, 160)), torso="dress", c1=(150, 104, 76), puff=False, belt=(206, 190, 160), buttons=False),
    "padre": S(age=56, skin=SK[2], hair=(170, 164, 156), beard="full", beard_col=(180, 174, 164), torso="tunic", c1=(160, 132, 96), drop=.26, **CAL),
    "host": dict(CASTX["host"]), "amiga": dict(CASTX["amiga"]), "amigo": dict(CASTX["amigo"]),
}
for k in ("host", "amiga", "amigo"): N[k]["c1"] = {"host": (74, 92, 70), "amiga": (150, 84, 66), "amigo": (84, 92, 120)}[k]
G54 = (-62, -44); G15 = (5, 25); P150 = (-200, -105)
ER = {k: G54 for k in ("cesar", "qcicero", "sabino", "cota", "cota_h", "pulon", "voreno", "petrosidio", "esclavo", "vertico", "ambiorix", "jefe_n")}
ER.update({k: G15 for k in ("cecina", "arminio", "inguiomero", "inguiomero_h", "optio15")}); ER.update({k: P150 for k in ("consul", "tribuno", "tribuno_b", "cent150", "optio150", "dormido", "dormido_s", "dormido_h", "madre", "padre", "polibio")})
ER.update({"josefo": (66, 100), "tacito": (95, 120), "vegecio": (380, 450), "host": (2000, 2100), "amiga": (2000, 2100), "amigo": (2000, 2100)})
CASTX.update(N); KITX.update({"pulon": "gladius", "voreno": "gladius", "petrosidio": "aquila", "optio15": "hasta", "dormido": "hasta", "optio150": "hasta", "cent150": "vitis"})
SHX.update({"pulon": "s54", "voreno": "s54b", "dormido": None})
KE = {"leg54": G54, "leg54c": G54, "leg54t": G54, "leg54h": G54, "sig54": G54, "tub54": G54, "cav54": G54, "ner": G54, "nerb": G54, "nern": G54, "ebu": G54, "cavg": G54,
      "vel": P150, "has": P150, "tri": P150, "tun": P150, "eq": P150, "tub150": P150, "cel": (-200, -100),
      "leg15": G15, "leg15t": G15, "cen15": G15, "cor15": G15, "ger": G15, "gerb": G15, "gern": G15,
      "leg70": (45, 110), "leg70t": (45, 110), "cen70": (45, 110), "sig70": (45, 110), "dac": (80, 110), "leg390": (360, 430), "civ": (-200, 450)}
_K0 = cast12.K12


def K12(kind, i=0):
    """EP014 kinds; anything else falls back to the earlier dealers"""
    if kind not in KE: return _K0(kind, i)
    key = f"{kind}_{i:02d}"
    if key in CASTX: return key
    r = random.Random(zlib.crc32(("v14" + key).encode())); bar = kind in ("ner", "nerb", "nern", "ebu", "cavg", "ger", "gerb", "gern", "dac"); sk = r.choice([PALE, PALE, SK[0]]) if bar else r.choice(SK[:3]); hr = r.choice(FAIR) if bar else r.choice(HR)
    q = dict(skin=sk, hair=hr, beard=r.choice([None, None, "stubble"]), build=r.uniform(.97, 1.08), tall=r.uniform(.96, 1.03), age=r.randint(19, 44)); sh = None; w = None; tu = r.choice(TUN[:3]); PL_ = r.choice(PL)
    if kind in ("leg54", "leg54c", "leg54h"):
        sp = S(**q, hat=("monte", r.choice([BRONZE, (176, 126, 64), (172, 176, 184)]), r.choice(["cola", "cola", None]), r.choice([RED, (60, 46, 44), (222, 210, 190)])), torso="hamata", c1=tu, vaina="gladius", **CAL)
        if kind == "leg54c" or (kind == "leg54h" and i % 3 == 0): sp.update(cloak=r.choice(SAG), cloak_len=.40)
        if kind == "leg54h": sp.update(bandage=True, dirt=True); sp.update(hat=None) if i % 4 else None
        w, sh = ("pilum" if i % 3 else "gladius"), ("s54", "s54b")[i % 2]
    elif kind in ("leg54t", "leg15t", "leg70t", "tun"): sp = S(**q, torso="tunic", c1=r.choice(TUN), **CAL); sp["cloak"] = r.choice(SAG) if kind == "leg54t" and i % 3 == 2 else None; sp["cloak_len"] = .36
    elif kind in ("sig54", "sig70"): sp = S(**q, hat=("wolf", r.choice([(150, 112, 74), (120, 96, 76)])), torso="hamata", c1=tu, vaina="gladius", **CAL); w = ("signum", "vexil", "aquila")[i % 3]
    elif kind in ("tub54", "tub150", "cor15"): sp = S(**q, hat=("wolf", (134, 110, 86)) if kind != "tub150" else ("monte", BRONZE, "plumas", (44, 40, 48)), torso="hamata" if kind != "tub150" else "pectoral", c1=tu, vaina="gladius", **CAL)
    elif kind == "cav54": sp = S(**dict(q, beard=r.choice([None, "mustache"])), hat=("agen", STEEL, "cola", RED), torso="hamata", c1=tu, c2=(120, 96, 70), cloak=r.choice(SAG), cloak_len=.34, vaina="larga", **dict(CAL, legs="bracae", caligae=False)); w, sh = "hasta", None
    elif kind in ("ner", "ebu", "nerb"):
        lime = r.random() < .4; sp = S(**dict(q, beard=r.choice(["mustache", "mustache", "full", None]), hair=(226, 206, 160) if lime else hr), style="short" if lime else r.choice(["bob", "long", "bob"]), hat=("cal",) if lime else r.choice([None, None, ("agen", r.choice([BRONZE, (150, 154, 162)]))]), torso="bare" if kind == "nerb" else "sayo", c1=PL_[0], plaid=PL_[1], c2=r.choice([(134, 104, 72), (96, 92, 78), (120, 70, 56), (84, 90, 110)]), legs="bracae", puff=False, belt=LEATHER, shoe=(104, 76, 52), torc=r.random() < .35, vaina="larga" if i % 2 else None)
        if i % 3 == 1: sp.update(cloak=r.choice([(92, 74, 60), (70, 84, 76), (120, 80, 60)]), cloak_len=.36)
        w, sh = ("framea", "framea", "spatha")[i % 3], ("g1", "g2", "g3")[i % 3]
    elif kind in ("nern", "cavg"): sp = S(**dict(q, beard="mustache", age=r.randint(28, 52)), style=r.choice(["long", "bob"]), hat=r.choice([("agen", STEEL, "cola", (60, 50, 50)), ("agen", BRONZE), None]), torso="hamata", c1=PL_[0], sl=PL_[0], plaid=PL_[1], c2=(110, 84, 66), legs="bracae", puff=False, belt=LEATHER, torc=True, cloak=r.choice([(130, 56, 50), (70, 84, 110), (96, 100, 70)]), cloak_len=.44, vaina="larga", shoe=(96, 66, 46)); w, sh = "framea" if kind == "cavg" else "spatha", ("g3", "g1", "g2")[i % 3] if kind == "nern" else None
    elif kind == "vel": sp = S(**dict(q, age=r.randint(17, 21), beard=None), hat=("wolf", r.choice([(134, 120, 106), (110, 98, 88), (156, 138, 116)])), torso="tunic", c1=r.choice([(206, 190, 156), (190, 160, 120)]), vaina="gladius", **CAL); w, sh = "hasta", "parma"
    elif kind == "has": sp = S(**q, hat=("monte", BRONZE, "plumas", r.choice([(44, 40, 48), (110, 40, 90)])), torso="hamata" if i % 5 == 4 else "pectoral", c1=r.choice([(196, 176, 140), (176, 60, 50), (210, 196, 168)]), vaina="gladius", **CAL); w, sh = "pilum", ("s150", "s150b")[i % 2]
    elif kind == "tri": sp = S(**dict(q, age=r.randint(34, 48), beard=r.choice(["stubble", "short"])), hat=("monte", BRONZE, "plumas", (44, 40, 48)), torso="hamata", c1=(176, 60, 50), vaina="gladius", **CAL); w, sh = "hasta", ("s150b", "s150")[i % 2]
    elif kind == "eq": sp = S(**q, hat=("monte", BRONZE, "cola", (60, 46, 44)), torso="hamata", c1=(210, 196, 168), cloak=r.choice(SAG), cloak_len=.36, vaina="gladius", **CAL)
    elif kind == "cel": sp = S(**dict(q, beard="full", hair=(50, 38, 32)), style="curly", hat=r.choice([None, ("agen", BRONZE)]), torso="pectoral", c1=(60, 52, 50), cloak=(50, 44, 44), cloak_len=.36, **CAL); w, sh = r.choice(["framea", "gladius"]), "caetra"
    elif kind in ("leg15", "cen15"):
        seg = i % 2 == 0 and kind == "leg15"; sp = S(**q, hat=("gallic", r.choice([STEEL, (190, 150, 84)]), "trans" if kind == "cen15" else None, RED), torso="segmentata" if seg else "hamata", c1=(176, 48, 42), vaina="gladius", **CAL); sp["apron"] = True; w, sh = "vitis" if kind == "cen15" else ("pilum", "gladius")[i % 2], None if kind == "cen15" else "s15"
        if kind == "cen15": sp["phal"] = True
    elif kind in ("ger", "gerb"):
        kn = r.random() < .5; sp = S(**dict(q, beard=r.choice(["full", "full", "short"])), style="short" if kn else r.choice(["long", "bob"]), hat=("nudo",) if kn else None, torso="bare" if kind == "gerb" or i % 3 == 0 else "sayo", c1=r.choice([(104, 84, 64), (90, 92, 80), (124, 78, 56)]), c2=r.choice([(112, 92, 70), (84, 78, 72), (96, 100, 84)]), legs="bracae", puff=False, belt=LEATHER, shoe=(104, 76, 52), sleeve="short"); w, sh = "framea" if i % 4 else "club", ("t1", "t2", "t3")[i % 3]
        if i % 2: sp.update(cloak=r.choice([(84, 68, 56), (104, 84, 62), (70, 72, 70)]), cloak_len=.36)
    elif kind == "gern": sp = S(**dict(q, beard="full", age=r.randint(34, 58)), style="long", torso="sayo", c1=r.choice([(96, 62, 50), (70, 84, 92)]), c2=(90, 78, 64), legs="bracae", puff=False, cloak=(90, 66, 50), fur=(140, 114, 86), cloak_len=.44, vaina="larga", belt=LEATHER, shoe=(96, 66, 46)); w = None
    elif kind in ("leg70", "cen70"): sp = S(**q, hat=("gallic", STEEL, "trans" if kind == "cen70" else None, RED), torso="segmentata" if kind == "leg70" else "hamata", c1=(176, 44, 40), vaina="gladius", apron=True, **CAL); w, sh = "vitis" if kind == "cen70" else "pilum", None if kind == "cen70" else "s70"; sp["phal"] = kind == "cen70"
    elif kind == "dac": sp = S(**dict(q, beard="full", hair=(84, 60, 44)), style="bob", hat=r.choice([("cap", (110, 70, 54)), None]), torso="sayo", c1=r.choice([(120, 96, 70), (90, 80, 70)]), c2=(110, 92, 70), legs="bracae", puff=False, belt=LEATHER, shoe=(104, 76, 52)); w, sh = r.choice(["falx", "framea"]), None
    elif kind == "leg390": sp = S(**dict(q, beard=r.choice([None, "short"])), hat=("ridge", (180, 184, 192)), torso="hamata" if i % 3 == 0 else "tunic", c1=r.choice([(206, 190, 160), (160, 60, 52)]), clavi=(90, 50, 90), trim=(90, 50, 90), drop=.25, c2=(110, 96, 80), cloak=r.choice([(110, 70, 56), (90, 90, 70)]), cloak_len=.44, sl=(206, 190, 160), **dict(CAL, legs="bracae", caligae=False, sleeve="long", shoe=(80, 58, 44))); w, sh = "hasta", "late"
    elif kind == "civ": fem = i % 2 == 1; sp = S(**dict(q, beard=None if fem else r.choice(["full", "short", None])), sex="f" if fem else "m", style="bun" if fem else "short", torso="dress" if fem else "tunic", c1=r.choice([(160, 112, 84), (130, 120, 96), (190, 166, 120), (116, 92, 100)]), drop=.26, buttons=False, **(dict(puff=False, belt=LEATHER) if fem else CAL))
    CASTX[key] = sp; KITX[key] = w; SHX[key] = sh; return key


cast11.ERA.update(ER); cast11.ERA.update(KE)
for k in KE: cast12.KERA.setdefault(k, KE[k])
cast12.K12 = K12
