# -*- coding: utf-8 -*-
"""v18 cast of EP018 «Viriato»: Lusitanians and Romans of 155–139 BC, Hannibal's war, the writers (Polybius' century to Eutropius), Camões 1572, Pessoa 1934, the dictatorships,
Spain 1936, Angola 1961, sculptors, a television crew, astronomers. Every figure carries the years his clothes are right for."""
import random, zlib
from fig3 import S, STEEL, BRONZE, GOLD, WHITE, BLACK, RED, LEATHER
from act3 import CASTX, KITX, SHX
import cast11, cast12, cast14, cast17, gym18
from cast12 import SK, HR
from cast14 import CAL, OFI
from cast17 import BAR
LK = [(214, 168, 126), (202, 154, 112), (222, 178, 138), (190, 142, 102)]; LH = [(52, 38, 30), (40, 30, 28), (74, 50, 36), (96, 66, 44)]
LIN = [(228, 216, 186), (214, 198, 160), (236, 228, 206)]; SGM = [(56, 48, 50), (70, 58, 54), (48, 46, 56), (84, 66, 54)]          # linen; the black sagum
TL = [(150, 104, 66), (120, 92, 70), (170, 132, 88), (104, 84, 76), (140, 70, 52)]; BD = [(176, 52, 44), (226, 206, 160), (60, 90, 110), (206, 160, 70)]
LUS = dict(shoe=(110, 78, 52), caligae=False, legs="bare", puff=False, sleeve="short", belt=(96, 62, 42), style="long")
MUJ = [((176, 70, 54), (232, 190, 96)), ((70, 104, 126), (230, 200, 130)), ((196, 146, 66), (130, 46, 50)), ((110, 74, 116), (226, 190, 120)), ((86, 116, 86), (226, 196, 130)), ((206, 110, 70), (70, 60, 90))]
BRZ = (106, 124, 104)
def lus(**k): return S(**{**dict(torso="tunic", drop=.18), **LUS, **k})
def tr(c1, sh=(240, 236, 226), ti=(60, 50, 70), c2=None, **k): return S(**{**dict(torso="tunic", c1=c1, c2=c2 or c1, traje=(sh, ti), legs="jeans", puff=False, sleeve="long", belt=None, shoe=(44, 38, 40), drop=.14, boot=False), **k})
def tg(c=(240, 234, 218), t=(134, 44, 84), **k): return S(**{**dict(torso="toga", c1=c, c2=WHITE, trim=t, puff=False, sleeve="short", legs="bare", belt=None, shoe=(134, 50, 44)), **k})
V_ = dict(skin=LK[0], hair=(58, 40, 30), build=1.12, tall=1.05)
N = {
    # --- Viriato: shepherd · survivor · hunter · chief · in armour · at the wedding · dead man · bronze
    "viriato_j": lus(**{**V_, "build": 1.02}, age=24, c1=(170, 136, 92), piel=(226, 212, 184), hat=("cinta", (150, 104, 66))),
    "viriato_s": lus(**{**V_, "build": 1.02}, age=24, c1=(150, 120, 84), dirt=True, bandage=False, beard="stubble"),
    "viriato_c": lus(**V_, age=27, c1=(120, 92, 66), beard="stubble", hat=("cinta", (110, 72, 50)), cloak=(84, 66, 52), cloak_len=.34),
    "viriato": lus(**V_, age=33, beard="full", c1=(150, 52, 44), hat=("cinta", (214, 172, 84)), lino=(232, 220, 190), lino2=(60, 84, 92), cloak=(52, 46, 52), cloak_trim=(206, 164, 84), cloak_len=.46, greaves=True, gcol=BRONZE, torc=True, vaina="gladius"),
    "viriato_y": lus(**V_, age=33, beard="full", c1=(150, 52, 44), hat=("tres", BRONZE, (150, 40, 38)), lino=(232, 220, 190), lino2=(60, 84, 92), cloak=(52, 46, 52), cloak_trim=(206, 164, 84), cloak_len=.42, greaves=True, gcol=BRONZE, vaina="gladius"),
    "viriato_v": lus(**V_, age=42, beard="full", c1=(120, 50, 46), hat=("cinta", (170, 130, 74)), lino=(212, 198, 166), lino2=(60, 76, 84), cloak=(52, 46, 52), cloak_len=.46, greaves=True, gcol=BRONZE, scar=True, vaina="gladius"),
    "viriato_d": lus(**V_, age=42, beard="full", c1=(120, 50, 46), lino=(212, 198, 166), lino2=(60, 76, 84), greaves=True, gcol=BRONZE, scar=True),
    "viriato_b": lus(**V_, age=36, beard="full", c1=(206, 186, 146), hat=("cinta", (176, 52, 44)), cloak=(60, 50, 54), cloak_len=.46, vaina="gladius"),
    # --- Lusitanians
    "punico": lus(age=48, skin=LK[1], hair=(110, 96, 86), beard="full", c1=(110, 60, 60), hat=("tres", (176, 180, 188), (60, 60, 72)), torso="hamata", cloak=SGM[0], cloak_len=.46, greaves=True, gcol=BRONZE, build=1.12, torc=True, vaina="gladius"),
    "tantalo": lus(age=40, skin=LK[1], hair=(44, 34, 30), beard="full", c1=(84, 100, 84), hat=("cinta", (226, 206, 160)), lino=LIN[1], lino2=(120, 46, 44), cloak=SGM[3], cloak_len=.44, greaves=True, gcol=(150, 154, 164), vaina="gladius"),
    "audax": lus(age=38, skin=LK[1], hair=(40, 30, 28), beard="goatee", c1=(100, 76, 96), hat=("cinta", (120, 50, 90)), lino=LIN[1], lino2=(110, 60, 96), cloak=SGM[2], cloak_len=.44, torc=True),
    "ditalcon": lus(age=45, skin=LK[2], hair=(134, 92, 56), beard="mustache", c1=(84, 104, 96), hat=("cinta", (60, 96, 90)), lino=LIN[0], lino2=(60, 100, 90), cloak=SGM[3], cloak_len=.42, build=1.10),
    "minuro": lus(age=32, skin=LK[3], hair=(34, 28, 28), beard="stubble", c1=(166, 128, 70), hat=("cinta", (196, 150, 60)), lino=LIN[1], lino2=(170, 120, 50), cloak=SGM[1], cloak_len=.42, tall=.97, build=.98),
    "astolpas": S(age=60, skin=LK[2], hair=(176, 168, 158), beard="full", torso="robe", c1=(150, 50, 70), sl=(150, 50, 70), trim=GOLD, belt=GOLD, puff=False, torc=True, cloak=(70, 86, 120), cloak_trim=GOLD, cloak_len=.5, belly=.5, build=1.08, hat=("cinta", GOLD), buttons=False),
    "novia": S(sex="f", age=22, skin=LK[2], hair=(66, 44, 32), style="long", hat=("cinta", GOLD), torso="dress", c1=(206, 120, 70), c2=(206, 120, 70), trim=(240, 206, 120), belt=GOLD, puff=False, buttons=False, torc=True),
    "anciano": lus(age=68, skin=LK[1], hair=(206, 200, 192), beard="long", c1=(150, 128, 100), cloak=SGM[0], cloak_len=.5, drop=.30),
    "madre18": S(sex="f", age=30, skin=LK[1], hair=(56, 40, 32), style="long", hat=("manto", (120, 60, 56)), torso="dress", c1=(176, 90, 60), c2=(176, 90, 60), trim=(232, 196, 110), belt=LEATHER, puff=False, buttons=False),
    "nino18": S(age=8, skin=LK[0], hair=(74, 50, 36), style="bob", torso="tunic", c1=(190, 150, 100), drop=.20, tall=.66, **{**BAR}), "nina18": S(sex="f", age=9, skin=LK[2], hair=(96, 66, 44), style="bob", torso="dress", c1=(200, 130, 80), c2=(200, 130, 80), trim=(232, 206, 140), belt=LEATHER, puff=False, buttons=False, tall=.70),
    # --- Romans of the war
    "galba18": S(age=43, skin=SK[0], hair=(96, 70, 50), gcol=(206, 164, 84), c1=(230, 218, 190), cloak=(160, 34, 38), cloak_trim=GOLD, cloak_len=.50, build=1.04, **OFI),
    "lucullo": S(age=48, skin=SK[1], hair=(130, 116, 104), gcol=(180, 150, 96), c1=(222, 208, 180), cloak=(110, 40, 70), cloak_len=.50, build=1.10, **OFI),
    "vetilio": S(age=62, skin=SK[0], hair=(196, 190, 182), gcol=(196, 146, 76), c1=(222, 208, 180), cloak=(150, 40, 40), cloak_len=.46, build=1.20, belly=1.0, tall=.94, **OFI),
    "vetilio_p": S(age=62, skin=SK[0], hair=(196, 190, 182), torso="tunic", c1=(214, 198, 166), drop=.24, dirt=True, build=1.22, belly=1.1, tall=.94, **BAR),
    "plaucio": S(age=41, skin=SK[2], hair=(60, 46, 38), gcol=(170, 176, 188), c1=(214, 196, 160), cloak=(164, 50, 40), cloak_len=.46, beard=None, **OFI),
    "unimano": S(age=50, skin=SK[1], hair=(110, 96, 84), gcol=(186, 140, 74), c1=(222, 206, 176), cloak=(120, 44, 60), cloak_len=.46, **OFI), "nigidio": S(age=37, skin=SK[2], hair=(48, 36, 30), gcol=(150, 130, 100), c1=(206, 190, 158), cloak=(150, 80, 40), cloak_len=.46, **OFI),
    "quincio": S(age=44, skin=SK[0], hair=(140, 98, 60), gcol=(190, 150, 86), c1=(226, 212, 184), cloak=(150, 36, 44), cloak_len=.48, build=1.06, **OFI),
    "fabio": S(age=41, skin=SK[1], hair=(70, 52, 40), gcol=(214, 170, 90), c1=(236, 226, 204), cloak=(166, 34, 40), cloak_trim=GOLD, cloak_len=.50, tall=1.04, build=1.06, **OFI),
    "serviliano": S(age=45, skin=SK[0], hair=(150, 130, 108), gcol=(200, 160, 90), c1=(230, 216, 188), cloak=(140, 36, 50), cloak_len=.50, **OFI),
    "cepion": S(age=42, skin=SK[2], hair=(44, 34, 30), gcol=(168, 150, 120), c1=(212, 196, 166), cloak=(96, 30, 44), cloak_trim=GOLD, cloak_len=.50, tall=1.03, **OFI),
    "paulo_e": S(age=60, skin=SK[1], hair=(190, 184, 176), gcol=(214, 170, 90), c1=(236, 226, 204), cloak=(150, 40, 80), cloak_trim=GOLD, cloak_len=.5, **OFI),
    "cuestor": S(age=28, skin=SK[1], hair=(80, 58, 42), gcol=(150, 154, 166), c1=(216, 200, 170), cloak=(170, 90, 50), cloak_len=.42, **OFI),
    "heraldo": S(age=34, skin=SK[2], hair=(60, 44, 34), torso="tunic", c1=(214, 196, 160), drop=.24, cloak=(130, 60, 50), cloak_len=.40, **BAR),
    "senador": tg(age=62, skin=SK[0], hair=(196, 190, 182)), "senador_b": tg(age=55, skin=SK[1], hair=(110, 96, 86), c=(234, 226, 206), t=(150, 50, 60)), "senador_c": tg(age=70, skin=SK[0], hair=(224, 220, 212), style="tonsure"),
    "anibal": S(age=30, skin=(190, 142, 104), hair=(38, 30, 28), beard="full", hat=("monte", BRONZE, "cola", RED), torso="cuirass", gcol=(206, 160, 84), c1=(120, 40, 60), c4=WHITE, cloak=(120, 36, 60), cloak_len=.48, legs="bare", puff=False, sleeve="bare", belt=GOLD, shoe=(110, 70, 48)),
    # --- those who wrote
    "apiano": S(age=60, skin=LK[1], hair=(150, 138, 126), style="curly", beard="full", beard_col=(166, 156, 146), torso="toga", c1=(214, 204, 180), c2=WHITE, trim=(60, 96, 110), puff=False, sleeve="short", legs="bare", belt=None, shoe=(120, 82, 52)),
    "diodoro": S(age=52, skin=LK[2], hair=(84, 66, 52), style="curly", beard="full", torso="toga", c1=(150, 164, 140), c2=WHITE, trim=(196, 160, 80), puff=False, sleeve="short", legs="bare", belt=None, shoe=(120, 82, 52)),
    "eutropio": S(age=55, skin=SK[1], hair=(120, 104, 92), beard="short", torso="tunic", drop=.36, c1=(196, 176, 140), clavi=(110, 44, 84), trim=(110, 44, 84), cloak=(110, 84, 70), cloak_len=.50, puff=False, sleeve="long", sl=(196, 176, 140), legs="bracae", c2=(120, 100, 84), belt=LEATHER, shoe=(96, 66, 46)),
    "camoes": S(age=48, skin=SK[0], hair=(150, 84, 46), beard="full", beard_col=(166, 92, 50), hat=("laurel",), tuerto=True, c1=(48, 44, 54), c2=(44, 40, 50), c3=GOLD, ruff=True, collar=WHITE, hose=(50, 46, 54), cloak=(60, 48, 54), cloak_len=.40),
    "pessoa": tr((44, 44, 52), ti=(36, 34, 40), age=46, skin=SK[0], hair=(44, 36, 34), beard="mustache", hat=("sombrero", (38, 36, 42), None, "gafas"), tall=1.0, build=.92),
    "salazar": tr((52, 54, 62), ti=(60, 60, 74), age=48, skin=SK[0], hair=(120, 114, 110), build=.96), "franco18": S(age=46, skin=SK[1], hair=(60, 48, 42), beard="mustache", hat=("gorrillo", (134, 128, 92), (176, 44, 40)), torso="tunic", drop=.14, traje=((134, 128, 92), (110, 104, 74)), c1=(134, 128, 92), c2=(120, 114, 82), legs="jeans", puff=False, sleeve="long", belt=(96, 62, 42), boot=True, shoe=(60, 42, 34), tall=.94, build=1.08),
    "barron": tr((90, 70, 56), ti=(130, 50, 50), age=30, skin=SK[1], hair=(60, 44, 34), beard="full", hat=None), "benlliure": tr((214, 206, 188), ti=(70, 70, 90), age=74, skin=SK[0], hair=(214, 208, 200), beard="full", beard_col=(220, 214, 206)),
    "maestro36": tr((96, 88, 80), ti=(90, 40, 44), age=50, skin=SK[0], hair=(130, 120, 110), hat=("gafas",)),
    "directora": S(sex="f", age=41, skin=SK[1], hair=(84, 56, 40), style="bun", torso="shirt", c1=(60, 66, 84), c2=(50, 54, 70), legs="jeans", puff=False, boot=True, shoe=(60, 50, 46), belt=(50, 44, 46)), "camara_h": S(age=36, skin=SK[2], hair=(44, 34, 30), beard="short", hat=("cap", (60, 70, 90)), torso="shirt", c1=(96, 100, 110), c2=(60, 64, 80), legs="jeans", puff=False, boot=True, shoe=(60, 50, 46), belt=(50, 44, 46)),
    "actor": lus(age=30, skin=SK[1], hair=(80, 56, 40), beard="short", c1=(120, 80, 56), hat=("cinta", (96, 66, 46)), cloak=(70, 56, 52), cloak_len=.42), "astronoma": S(sex="f", age=36, skin=SK[2], hair=(50, 38, 32), style="bun", hat=("gafas",), torso="shirt", c1=(110, 130, 150), c2=(60, 64, 84), legs="jeans", puff=False, boot=True, shoe=(60, 50, 46), belt=(50, 44, 46)),
    "estatua18": S(age=36, skin=BRZ, hair=(84, 100, 84), style="long", beard="full", beard_col=(88, 104, 86), torso="bare", c1=BRZ, c2=(92, 110, 92), legs="bare", puff=False, sleeve="bare", belt=(84, 100, 84), shoe=(84, 100, 84), barefoot=True, build=1.16, eye=(80, 96, 80), cloak=(90, 108, 90), cloak_len=.40),
    "estatua_v": S(age=36, skin=BRZ, hair=(84, 100, 84), style="long", beard="full", beard_col=(88, 104, 86), torso="tunic", c1=(98, 116, 98), drop=.18, legs="bare", puff=False, sleeve="short", belt=(84, 100, 84), shoe=(84, 100, 84), build=1.14, eye=(80, 96, 80), cloak=(86, 104, 88), cloak_len=.46),
    "host": dict(CASTX["host"]), "amiga": dict(CASTX["amiga"]), "amigo": dict(CASTX["amigo"])}
for k, c in (("host", (112, 62, 52)), ("amiga", (70, 104, 96)), ("amigo", (150, 116, 60))): N[k]["c1"] = c
W0 = (-155, -139); HOY = (2000, 2100); AN = (-300, -100)
ER = {k: W0 for k in N}
ER.update({"viriato_j": (-165, -148), "viriato_s": (-151, -147), "viriato_c": (-160, -147), "viriato": (-148, -139), "viriato_y": (-148, -139), "viriato_v": (-143, -139), "viriato_d": (-143, -139), "viriato_b": (-148, -139), "punico": (-156, -153), "tantalo": (-150, -138), "galba18": (-151, -144), "lucullo": (-152, -149), "vetilio": (-148, -146), "vetilio_p": (-148, -146), "paulo_e": (-172, -160), "anibal": (-221, -202),
           "madre18": AN, "nino18": AN, "nina18": AN, "anciano": AN, "senador": (-250, 60), "senador_b": (-250, 60), "senador_c": (-250, 60), "heraldo": (-250, 60), "apiano": (110, 165), "diodoro": (-60, -20), "eutropio": (350, 390), "camoes": (1560, 1580), "pessoa": (1915, 1936), "salazar": (1930, 1965), "franco18": (1936, 1950), "barron": (1880, 1905), "benlliure": (1920, 1945), "maestro36": (1925, 1965), "directora": HOY, "camara_h": HOY, "actor": HOY, "astronoma": HOY, "estatua18": (1883, 2100), "estatua_v": (1940, 2100), "host": HOY, "amiga": HOY, "amigo": HOY})
CASTX.update(N)
KITX.update({"viriato_j": "cayado", "viriato_c": "jabalina", "viriato": "falcata", "viriato_y": "falcata", "viriato_v": "falcata", "punico": "falcata", "tantalo": "falcata", "anibal": "falcata", "actor": "falcata"})
SHX.update({"viriato": "viri", "viriato_y": "viri", "punico": "lus2", "tantalo": "lus3"})
KE = {"lus": (-220, -120), "lusp": (-220, -120), "lusc": (-220, -120), "lusm": (-220, -120), "luse": (-220, -120), "lusj": (-220, -120), "l145": (-200, -130), "l145s": (-200, -130), "vel145": (-200, -130), "cv145": (-200, -130), "ali": (-200, -120), "sen": (-250, 60), "carp": (-200, -120), "turd": (-200, -120), "viri36": (1936, 1939), "ang": (1960, 1975), "civ30": (1920, 1955), "nino30": (1925, 1960), "zam": HOY, "cart": (-240, -146), "sac": (-220, -120)}
_K0 = cast17.K12


def K12(kind, i=0):
    if kind not in KE: return _K0(kind, i)
    key = f"{kind}_{i:02d}"
    if key in CASTX: return key
    r = random.Random(zlib.crc32(("v18" + key).encode())); sk = r.choice(LK); hr = r.choice(LH); w = sh = None
    q = dict(skin=sk, hair=hr, beard=r.choice(["stubble", "short", "full", None]), build=r.uniform(.97, 1.10), tall=r.uniform(.96, 1.04), age=r.randint(19, 46)); rq = dict(q, skin=r.choice(SK[:3]), hair=r.choice(HR), beard=r.choice([None, None, "stubble", "short"]))
    if kind == "lus":          # warrior on foot
        h = [("cinta", r.choice(BD)), ("cinta", r.choice(BD)), ("nervio", (176, 146, 100)), ("cinta", r.choice(BD)), ("tres", BRONZE, r.choice([RED, (60, 56, 64)])), ("nervio", (150, 118, 80))][i % 6]
        sp = lus(**q, c1=r.choice(TL), hat=h, cloak=r.choice(SGM) if i % 3 != 1 else None, cloak_len=.38, greaves=i % 4 == 2, gcol=r.choice([BRONZE, (150, 140, 120)]), vaina=None)
        if i % 5 == 4: sp.update(torso="hamata", hat=("tres", BRONZE, RED))
        elif i % 5 in (0, 2, 3): sp.update(lino=r.choice(LIN), lino2=r.choice([(170, 60, 48), (70, 90, 100), (130, 90, 50), (90, 60, 90)]))
        w, sh = ("falcata", "jabalina", "hasta")[i % 3], f"lus{1 + i % 4}"
    elif kind == "lusp": sp = lus(**q, c1=r.choice(TL), cloak=r.choice(SGM), cloak_len=.42, dirt=i % 3 == 0, hat=None if i % 3 else ("cinta", (150, 104, 66)))                       # come in peace / wounded / fugitive
    elif kind == "lusc": sp = lus(**q, c1=r.choice(TL), hat=("cinta", r.choice(BD)), lino=r.choice(LIN) if i % 2 == 0 else None, lino2=r.choice([(170, 60, 48), (70, 90, 100)]), cloak=r.choice(SGM), cloak_len=.36); w = "jabalina"
    elif kind == "lusm": a, b = MUJ[i % 6]; sp = S(**{**q, "beard": None, "build": .98, "tall": r.uniform(.92, .98)}, sex="f", style="long", hat=("manto", r.choice([(120, 60, 56), (84, 78, 96), (190, 150, 96)])) if i % 2 else ("cinta", b), torso="dress", c1=a, c2=a, trim=b, belt=LEATHER, puff=False, buttons=False, cloak=r.choice(SGM) if i % 3 == 0 else None, cloak_len=.4)
    elif kind == "luse": sp = lus(**{**q, "age": r.randint(60, 74), "beard": "long", "hair": r.choice([(206, 200, 192), (170, 162, 152)])}, c1=r.choice(TL), drop=.30, cloak=r.choice(SGM), cloak_len=.5); w = None
    elif kind == "lusj": f = i % 2; sp = dict(CASTX["nina18" if f else "nino18"]); sp.update(skin=sk, hair=hr, c1=r.choice(TL) if not f else MUJ[i % 6][0], tall=r.uniform(.58, .78))
    elif kind == "sac": sp = S(**{**q, "age": 60, "beard": "long", "hair": (214, 208, 200)}, style="long", torso="robe", c1=(232, 226, 210), sl=(232, 226, 210), belt=LEATHER, puff=False, buttons=False, hat=("laurel",))
    elif kind in ("l145", "l145s"):
        sp = S(**rq, hat=("monte", r.choice([BRONZE, (176, 126, 64)]), "plumas", r.choice([(44, 40, 48), (110, 40, 90)])), torso="hamata" if i % 3 == 2 else "pectoral", c1=r.choice([(176, 60, 50), (206, 186, 150), (166, 50, 44)]), vaina="gladius", greaves=i % 4 == 0, gcol=BRONZE, **CAL); w, sh = ("gladius", "pilum")[i % 2], ("s150", "s54b", "s150b")[i % 3]
        if kind == "l145s": sp.update(hat=None, dirt=True, bandage=i % 3 == 0); w = sh = None
    elif kind == "vel145": sp = S(**dict(rq, age=r.randint(17, 24)), hat=("wolf", r.choice([(150, 112, 74), (120, 96, 76)])), torso="tunic", c1=r.choice([(206, 186, 150), (180, 120, 80)]), **CAL); w, sh = "jabalina", "parma"
    elif kind == "cv145": sp = S(**rq, hat=("monte", BRONZE, "cola", RED), torso="hamata", c1=(176, 52, 44), cloak=(150, 60, 48), cloak_len=.34, vaina="gladius", **CAL); w, sh = "hasta", "parma"
    elif kind == "ali": sp = lus(**q, c1=r.choice([(214, 200, 170), (170, 90, 60)]), hat=("agen", BRONZE), torso="sayo", plaid=(120, 60, 50), cloak=(120, 84, 58), cloak_len=.40); w, sh = ("hasta", "gladius")[i % 2], ("caetra", "g2")[i % 2]
    elif kind == "sen": sp = tg(age=r.randint(44, 74), skin=r.choice(SK[:3]), hair=r.choice([(196, 190, 182), (150, 140, 130), (96, 78, 64), (224, 220, 212)]), beard=None, c=r.choice([(240, 234, 218), (232, 224, 204)]), build=r.uniform(.96, 1.12), style=r.choice(["short", "short", "tonsure"]))
    elif kind in ("carp", "turd"): f = i % 2; sp = S(**{**q, "beard": None if f else q["beard"]}, sex="f" if f else "m", style="long" if f else "short", torso="dress" if f else "tunic", c1=r.choice([(214, 196, 160), (190, 110, 74), (130, 140, 120)]), drop=.24, trim=(150, 60, 50), buttons=False, **(dict(puff=False, belt=LEATHER) if f else BAR))
    elif kind == "viri36": sp = S(**{**rq, "beard": r.choice([None, "mustache", "stubble"])}, hat=("gorrillo", (128, 124, 88), RED) if i % 3 else ("casco36", (104, 104, 82)), torso="shirt", c1=(134, 128, 92), c2=(120, 114, 82), legs="breeches", hose=(120, 114, 82), puff=False, sleeve="long", boot=True, shoe=(70, 48, 36), belt=(96, 62, 42), sash=None)
    elif kind == "ang": sp = S(**{**rq, "beard": r.choice([None, "stubble"])}, hat=("quico", (112, 116, 76)), torso="doublet", c1=(116, 120, 80), c2=(116, 120, 80), hose=(116, 120, 80), legs="jeans", camo=True, puff=False, belt=(96, 88, 60), boot=True, shoe=(60, 46, 38), buttons=False)
    elif kind == "civ30": f = i % 2; sp = S(**{**rq, "beard": None}, sex="f", style="bob", hat=("sombrero", r.choice([(130, 60, 70), (90, 100, 120)])) if i % 4 == 1 else None, torso="dress", c1=r.choice([(110, 130, 150), (170, 90, 80), (120, 140, 110)]), c2=(90, 90, 100), belt=LEATHER, puff=False, buttons=True) if f else tr(r.choice([(84, 76, 72), (70, 76, 90), (110, 96, 78)]), ti=r.choice([(130, 50, 50), (50, 60, 90)]), **{**rq, "beard": r.choice([None, "mustache"])}, hat=("sombrero", r.choice([(70, 62, 60), (110, 98, 84)])) if i % 4 else ("beret", (50, 46, 54)))
    elif kind == "nino30": sp = S(age=9, skin=r.choice(SK[:3]), hair=r.choice(HR), style="bob" if i % 2 else "short", sex="f" if i % 2 else "m", torso="shirt" if not i % 2 else "dress", c1=(232, 228, 216) if not i % 2 else (190, 200, 214), c2=(80, 84, 104), legs="breeches", hose=SK[1], puff=False, tall=r.uniform(.64, .74), belt=LEATHER, shoe=(70, 50, 44))
    elif kind == "zam": f = i % 2; sp = S(**{**rq, "beard": None if f else rq["beard"]}, sex="f" if f else "m", style="bob" if f else "short", torso="shirt", c1=r.choice([(176, 60, 56), (70, 110, 130), (206, 170, 90), (96, 120, 90), (230, 224, 212)]), c2=(60, 70, 96), legs="jeans", puff=False, sleeve="long", boot=True, shoe=(70, 56, 50), belt=(60, 48, 44))
    elif kind == "cart": sp = S(**{**q, "beard": "full"}, hat=("monte", BRONZE), torso="cuirass", gcol=(196, 186, 160), c1=(150, 50, 70), c4=WHITE, legs="bare", puff=False, sleeve="bare", belt=LEATHER, shoe=(110, 70, 48)); w, sh = "hasta", "late"
    CASTX[key] = sp; KITX[key] = w; SHX[key] = sh; return key


cast11.ERA.update(ER); cast11.ERA.update(KE)
for k in KE: cast12.KERA[k] = KE[k]
cast12.K12 = K12
