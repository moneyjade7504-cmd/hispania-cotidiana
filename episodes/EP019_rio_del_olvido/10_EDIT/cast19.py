# -*- coding: utf-8 -*-
"""v19 cast of EP019 «El río del Olvido»: Decimus Junius Brutus in every state of his life (consul 138 BC, general 138–136, triumph, old man of the December offerings), his standard-bearer
with the wolf of the maniple (no eagle before Marius), lictors, tribunes of the plebs, recruits of 138, the flogged deserter; Callaeci and Bracari with torc and caetra, their armed women,
the Celtici and Turduli of the migration, Numantines and Mancinus; Plato, Er and the souls; Strabo, Florus, Silius, Macrobius, Orosius, Cicero; scholars, Almada, the August festival, the bronzes of Ponte de Lima."""
import random, zlib
from fig3 import S, STEEL, BRONZE, GOLD, WHITE, BLACK, RED, LEATHER
from act3 import CASTX, KITX, SHX
import cast11, cast12, cast18, gym19
from cast12 import SK, HR
from cast14 import CAL, OFI
from cast17 import BAR
from cast18 import lus, tr, tg, LK, LH, LIN, SGM, TL, BD, MUJ
B_ = dict(skin=SK[1], hair=(66, 46, 34), build=1.06, tall=1.04)
GKC = [((206, 190, 150), (150, 52, 44)), ((150, 62, 48), (232, 206, 150)), ((92, 108, 88), (226, 200, 130)), ((178, 138, 84), (84, 56, 44)), ((96, 84, 104), (224, 190, 120)), ((196, 172, 132), (60, 88, 96))]
BR = (112, 104, 84); PIC = (112, 34, 88)
MOD = dict(legs="jeans", puff=False, sleeve="long", boot=True, shoe=(60, 50, 46), belt=(50, 44, 46))
def gr(**k): return S(**{**dict(torso="toga", c2=WHITE, puff=False, sleeve="short", legs="bare", belt=None, shoe=(120, 82, 52)), **k})
N = {
    # --- Brutus: consul · in armour on the march · without cloak pin in the river · triumph · years later
    "bruto_c": tg(age=42, c=(240, 234, 218), t=(134, 44, 84), **B_),
    "bruto": S(**B_, age=43, beard="stubble", gcol=(206, 164, 90), c1=(232, 220, 194), cloak=(168, 32, 38), cloak_trim=GOLD, cloak_len=.50, **{**OFI, "greaves": True}),
    "bruto_h": S(**B_, age=43, beard="stubble", hat=("monte", (206, 164, 90), "cola", RED), gcol=(206, 164, 90), c1=(232, 220, 194), cloak=(168, 32, 38), cloak_trim=GOLD, cloak_len=.50, **{**OFI, "greaves": True}),
    "bruto_t": S(**{**B_, "age": 46}, torso="toga", c1=PIC, c2=(236, 226, 204), trim=GOLD, hat=("laurel",), puff=False, sleeve="short", legs="bare", belt=None, shoe=(170, 50, 46)),
    "bruto_v": tg(**{**B_, "hair": (170, 160, 150)}, age=62, c=(120, 108, 104), t=(96, 40, 66)),
    "cesar_t": tg(age=55, skin=SK[0], hair=(120, 110, 100), hat=("laurel",), c=(150, 52, 84), t=(214, 170, 84), build=.96, tall=1.0),
    "nasica": tg(age=47, skin=SK[0], hair=(120, 104, 92), build=1.10, tall=.98), "signif": S(age=33, skin=SK[1], hair=(60, 44, 34), beard="stubble", hat=("wolf", (150, 116, 80)), torso="hamata", c1=(176, 52, 44), vaina="gladius", **CAL),
    "matieno": S(age=31, skin=SK[1], hair=(80, 58, 42), beard="full", torso="tunic", c1=(186, 160, 122), drop=.20, dirt=True, **BAR), "matieno_p": S(age=31, skin=SK[1], hair=(80, 58, 42), beard="full", torso="bare", c1=(186, 160, 122), c2=(186, 160, 122), legs="bare", puff=False, sleeve="bare", belt=(150, 120, 84), shoe=SK[1], barefoot=True, dirt=True),
    "tribuno_p": tg(age=36, skin=SK[2], hair=(44, 34, 30), beard="short", c=(226, 214, 186), t=(226, 214, 186)), "tribuno_q": tg(age=44, skin=SK[0], hair=(150, 104, 66), c=(216, 202, 172), t=(216, 202, 172)),
    "verdugo": S(age=40, skin=SK[2], hair=(50, 40, 34), beard="stubble", torso="tunic", c1=(120, 60, 50), drop=.22, build=1.16, **BAR), "comprador": S(age=52, skin=SK[1], hair=(120, 104, 90), beard="full", torso="tunic", c1=(96, 116, 96), drop=.30, cloak=(120, 90, 60), cloak_len=.44, belly=.7, build=1.1, **BAR),
    "mancino": S(age=45, skin=SK[2], hair=(96, 76, 60), gcol=(176, 142, 90), c1=(214, 200, 170), cloak=(140, 50, 50), cloak_len=.46, dirt=True, **OFI), "bruto_m": tg(age=41, skin=SK[0], hair=(70, 54, 42), c=(236, 230, 214), t=(134, 44, 84)),
    "madre_it": S(sex="f", age=52, skin=SK[1], hair=(150, 138, 128), style="bun", torso="dress", c1=(206, 176, 130), c2=(206, 176, 130), trim=(150, 70, 60), belt=LEATHER, puff=False, buttons=False), "hijo_it": S(age=8, skin=SK[0], hair=(90, 62, 42), torso="tunic", c1=(214, 196, 156), drop=.20, tall=.64, **BAR), "hija_it": S(sex="f", age=6, skin=SK[0], hair=(110, 76, 50), style="bob", torso="dress", c1=(206, 140, 110), c2=(206, 140, 110), trim=(236, 220, 180), belt=LEATHER, puff=False, buttons=False, tall=.56),
    "soldado19": S(age=27, skin=SK[1], hair=(70, 50, 36), beard="stubble", hat=("monte", BRONZE, "plumas", (44, 40, 48)), torso="pectoral", c1=(176, 60, 50), vaina="gladius", **CAL), "soldado19_s": S(age=27, skin=SK[1], hair=(70, 50, 36), beard="stubble", torso="pectoral", c1=(176, 60, 50), vaina="gladius", **CAL),
    # --- the north
    "jefe_c": lus(age=52, skin=LK[2], hair=(170, 120, 74), beard="mustache", c1=(130, 60, 52), torso="hamata", hat=("cinta", GOLD), cloak=(60, 74, 84), cloak_trim=GOLD, cloak_len=.48, torc=True, build=1.12, vaina="gladius"),
    "jefe_t": lus(age=46, skin=LK[1], hair=(44, 34, 30), beard="full", c1=(196, 150, 80), hat=("cinta", (150, 50, 44)), lino=LIN[0], lino2=(150, 50, 44), cloak=SGM[3], cloak_len=.44, vaina="gladius"),
    "guerrera": lus(sex="f", age=29, skin=LK[0], hair=(96, 62, 40), c1=(150, 58, 48), trim=(232, 200, 120), hat=("cinta", GOLD), lino=LIN[1], lino2=(150, 58, 48), cloak=SGM[0], cloak_len=.36, torc=True, build=1.0, tall=.99, greaves=True, gcol=BRONZE),
    "jefe_g": dict(CASTX["jefe_g"]) if "jefe_g" in CASTX else None,
    "jefe_n19": lus(age=50, skin=LK[1], hair=(120, 104, 92), beard="full", c1=(84, 70, 64), torso="hamata", hat=("agen", BRONZE), cloak=(70, 58, 54), cloak_len=.46, torc=True, build=1.1, vaina="gladius"),
    # --- Greek myth
    "platon": gr(age=66, skin=LK[0], hair=(214, 208, 200), style="curly", beard="long", beard_col=(226, 222, 214), c1=(238, 232, 218), trim=(60, 90, 130), tall=1.02, build=1.1),
    "er": S(age=30, skin=LK[0], hair=(66, 46, 34), style="curly", beard="short", torso="tunic", c1=(200, 186, 156), drop=.16, lino=(236, 230, 212), lino2=(60, 90, 130), legs="bare", puff=False, sleeve="short", belt=LEATHER, shoe=(120, 82, 52), greaves=True, gcol=BRONZE, bandage=True),
    # --- those who wrote
    "griego19": gr(age=44, skin=LK[1], hair=(60, 44, 36), style="curly", beard="short", c1=(214, 196, 160), trim=(60, 96, 120)),
    "estrabon": gr(age=64, skin=LK[1], hair=(176, 166, 154), style="curly", beard="full", beard_col=(190, 182, 172), c1=(196, 176, 140), trim=(120, 60, 50)), "floro": tg(age=45, skin=SK[1], hair=(70, 54, 42), beard="short", c=(224, 208, 180), t=(90, 60, 100)),
    "silio": tg(age=70, skin=SK[0], hair=(222, 218, 210), style="tonsure", c=(236, 230, 216), t=(134, 44, 84)), "macrobio": S(age=54, skin=SK[2], hair=(90, 76, 66), beard="short", torso="tunic", drop=.36, c1=(206, 190, 156), clavi=(110, 44, 84), trim=(110, 44, 84), cloak=(70, 84, 100), cloak_len=.52, puff=False, sleeve="long", sl=(206, 190, 156), legs="bracae", c2=(120, 100, 84), belt=LEATHER, shoe=(96, 66, 46)),
    "orosio": S(age=36, skin=SK[1], hair=(60, 48, 40), style="tonsure", beard="short", torso="robe", c1=(104, 84, 68), sl=(104, 84, 68), belt=(150, 120, 80), puff=False, buttons=False, shoe=(90, 64, 46)), "ciceron": tg(age=60, skin=SK[0], hair=(150, 144, 138), style="tonsure", c=(240, 236, 224), t=(134, 44, 84)),
    "inv_a": tr((92, 84, 76), ti=(60, 84, 96), age=52, skin=SK[0], hair=(120, 110, 104), hat=("gafas",)), "inv_b": S(age=58, skin=SK[1], hair=(150, 144, 140), beard="short", beard_col=(170, 164, 160), torso="shirt", c1=(76, 96, 116), c2=(70, 64, 60), **MOD), "linguista": S(sex="f", age=44, skin=SK[0], hair=(110, 66, 44), style="bob", hat=("gafas",), torso="shirt", c1=(150, 70, 80), c2=(60, 60, 76), **MOD),
    "almada": tr((60, 60, 70), ti=(150, 50, 44), age=38, skin=SK[2], hair=(34, 30, 30), build=.96), "lectora": S(sex="f", age=30, skin=SK[2], hair=(60, 42, 34), style="long", torso="shirt", c1=(214, 170, 90), c2=(60, 70, 96), **MOD), "guia19": S(sex="f", age=34, skin=SK[1], hair=(140, 92, 56), style="bun", hat=("cap", (170, 50, 46)), torso="shirt", c1=(236, 230, 216), c2=(80, 80, 90), **MOD),
    # --- the festival: people of today in costume (glasses, trainers)
    "bruto_f": S(age=48, skin=SK[0], hair=(130, 122, 116), beard="short", hat=("gafas",), gcol=(222, 178, 84), c1=(170, 40, 40), cloak=(190, 40, 44), cloak_trim=GOLD, cloak_len=.50, build=1.1, **OFI),
    "est_b": S(age=44, skin=BR, hair=(90, 84, 68), gcol=(120, 112, 92), c1=(112, 104, 86), cloak=(100, 92, 76), cloak_len=.46, eye=(88, 82, 68), **{**OFI, "c4": BR, "belt": (92, 84, 70), "shoe": (90, 82, 68)})}
N.pop("jefe_g"); N["signif_v"] = N["signif"]; N["sac19"] = tg(age=60, skin=SK[0], hair=(206, 200, 192), hat=("laurel",), c=(240, 234, 220), t=(134, 44, 84))
CAM = (-139, -130); HOY = (2000, 2100); MITO = (-600, -300); AN = (-300, -100)
ER = {k: CAM for k in N}
ER.update({"bruto_t": (-137, -130), "bruto_v": (-130, -110), "bruto_m": (-50, -42), "cesar_t": (-50, -44), "madre_it": AN, "hijo_it": AN, "hija_it": AN, "soldado19": (-200, -130), "soldado19_s": (-200, -130), "jefe_c": (-200, -120), "jefe_t": (-200, -120), "guerrera": (-200, -100), "platon": (-400, -347), "er": MITO, "estrabon": (-25, 24), "griego19": (-400, -50), "floro": (95, 145), "silio": (60, 102), "macrobio": (390, 440), "orosio": (400, 425), "ciceron": (-63, -43),
           "inv_a": HOY, "inv_b": HOY, "linguista": HOY, "lectora": HOY, "guia19": HOY, "almada": (1913, 1970), "bruto_f": (2001, 2100), "est_b": (2009, 2100)})
CASTX.update(N); KITX.update({"signif": "insignia", "guerrera": "falcata", "jefe_c": "gladius", "jefe_t": "falcata", "jefe_n19": "gladius"}); SHX.update({"soldado19": "s150", "guerrera": "gk2", "jefe_c": "g2", "jefe_t": "lus3", "jefe_n19": "gk1"})
KE = {"gko": (-220, -20), "gkp": (-220, -20), "gkm": (-220, -20), "gkw": (-220, -20), "clt": (-200, -100), "tdl": (-200, -100), "num": (-160, -130), "lict": (-250, 60), "recl": (-200, -100), "pleb": (-200, -100), "plem": (-200, -100), "alma": (-900, 200), "fro": (2001, 2100), "fga": (2001, 2100), "est19": (2009, 2100), "sg138": (-200, -105), "trf": (-200, -105)}
_K0 = cast18.K12


def K12(kind, i=0):
    if kind not in KE: return _K0(kind, i)
    key = f"{kind}_{i:02d}"
    if key in CASTX: return key
    r = random.Random(zlib.crc32(("v19" + key).encode())); w = sh = None; f = i % 2
    q = dict(skin=r.choice(LK), hair=r.choice(LH), beard=r.choice(["stubble", "short", "full", "mustache"]), build=r.uniform(.98, 1.12), tall=r.uniform(.96, 1.04), age=r.randint(20, 46)); rq = dict(q, skin=r.choice(SK[:3]), hair=r.choice(HR), beard=r.choice([None, None, "stubble", "short"])); c, c2 = GKC[i % 6]
    if kind == "gko":          # as the stone warriors of the north-west: short patterned tunic, wide belt, torc, bracelets, small round shield
        sp = lus(**q, c1=c, trim=c2, torc=True, hat=[("cinta", c2), None, ("nervio", (150, 118, 80)), ("cinta", r.choice(BD)), None, ("nervio", (176, 146, 100))][i % 6], cloak=r.choice(SGM[:3]) if i % 3 != 2 else None, cloak_len=.38, greaves=i % 4 == 1, gcol=BRONZE)
        if i % 4 == 0: sp.update(lino=r.choice(LIN), lino2=c2)
        w, sh = ("gladius", "jabalina", "hasta", "falcata")[i % 4], f"gk{1 + i % 3}"
    elif kind == "gkp": sp = lus(**q, c1=c, trim=c2, cloak=r.choice(SGM[:3]), cloak_len=.44, torc=i % 3 == 0)
    elif kind == "gkm": a, b = MUJ[(i * 5 + 2) % 6]; sp = S(**{**q, "beard": None, "build": .98, "tall": r.uniform(.92, .98)}, sex="f", style="long", hat=("manto", r.choice([(70, 62, 66), (120, 60, 56), (150, 130, 96)])) if i % 3 == 0 else ("cinta", b), torso="dress", c1=a, c2=a, trim=b, belt=b, puff=False, buttons=False, cloak=r.choice(SGM) if i % 2 else None, cloak_len=.42, torc=i % 4 == 1)
    elif kind == "gkw": sp = lus(**{**q, "beard": None, "build": .99, "tall": r.uniform(.94, 1.0)}, sex="f", c1=MUJ[i % 6][0], trim=MUJ[i % 6][1], hat=("cinta", r.choice(BD)), lino=r.choice(LIN) if i % 2 else None, lino2=MUJ[i % 6][0], cloak=r.choice(SGM) if i % 3 == 0 else None, cloak_len=.36, torc=i % 2 == 0); w, sh = ("falcata", "hasta", "jabalina")[i % 3], f"gk{1 + (i + 1) % 3}"
    elif kind == "clt": sp = lus(**q, c1=r.choice([(170, 90, 60), (96, 110, 120), (196, 170, 120)]), torso="sayo", plaid=(120, 60, 50), hat=[("cinta", r.choice(BD)), ("agen", BRONZE), None][i % 3], legs="bracae" if i % 2 else "bare", c2=(130, 110, 90), torc=i % 2 == 0, cloak=(84, 96, 110) if i % 3 else (120, 84, 58), cloak_len=.42) if i % 2 == 0 else lus(**{**q, "beard": "mustache"}, c1=(150, 96, 62), trim=(60, 80, 90), cloak=(84, 96, 110), cloak_len=.42, torc=True); w, sh = ("gladius", "hasta")[i % 2], ("g2", "caetra")[i % 2]
    elif kind == "tdl": sp = lus(**q, c1=r.choice([(226, 206, 160), (206, 150, 80), (214, 196, 170)]), trim=(150, 50, 44), hat=("cinta", (150, 50, 44)), lino=LIN[0] if i % 3 == 0 else None, lino2=(150, 50, 44), cloak=(150, 90, 60) if i % 2 else None, cloak_len=.36); w, sh = ("falcata", "jabalina")[i % 2], ("lus3", "lus4")[i % 2]
    elif kind == "num": sp = lus(**q, c1=r.choice([(84, 70, 64), (110, 86, 66), (70, 74, 82)]), torso=("sayo", "hamata")[i % 4 == 3], plaid=(60, 48, 48), hat=[("agen", BRONZE), ("nervio", (120, 96, 72)), ("cinta", (150, 60, 50))][i % 3], cloak=(64, 54, 52), cloak_len=.46, greaves=i % 2 == 0, gcol=(150, 130, 100)); w, sh = ("gladius", "hasta")[i % 2], ("gk1", "g2")[i % 3 == 2]
    elif kind == "lict": sp = S(**rq, torso="tunic", c1=(168, 44, 40) if False else (206, 186, 150), drop=.26, cloak=(150, 40, 40), cloak_len=.42, **BAR); w = "fasces"
    elif kind == "recl": sp = S(**dict(rq, age=r.randint(18, 28)), torso="tunic", c1=r.choice([(214, 196, 156), (190, 150, 104), (170, 176, 150), (206, 170, 130), (150, 120, 96)]), drop=.20, cloak=(120, 92, 66) if i % 3 == 0 else None, cloak_len=.36, **BAR)
    elif kind == "pleb": sp = S(**dict(rq, age=r.randint(28, 62)), torso="tunic", c1=r.choice([(206, 180, 136), (150, 104, 80), (120, 128, 110), (190, 120, 84)]), drop=.24, cloak=r.choice([None, (110, 84, 62)]), cloak_len=.42, **BAR)
    elif kind == "plem": sp = S(**{**rq, "beard": None, "build": .98, "tall": r.uniform(.92, .98)}, sex="f", style="bun" if i % 2 else "long", hat=("manto", (206, 186, 150)) if i % 3 == 0 else None, torso="dress", c1=r.choice([(190, 100, 80), (96, 120, 130), (206, 170, 110), (140, 110, 130)]), c2=(200, 170, 130), trim=(240, 226, 190), belt=LEATHER, puff=False, buttons=False)
    elif kind == "alma": sp = S(**{**q, "beard": None if f else "short", "skin": (206, 214, 218), "hair": (170, 180, 190)}, sex="f" if f else "m", style="long" if f else "curly", torso="robe", c1=(216, 224, 228), sl=(216, 224, 228), belt=(180, 190, 198), puff=False, buttons=False, barefoot=True, shoe=(196, 204, 210), eye=(110, 130, 150))
    elif kind == "fro": sp = S(**{**rq, "beard": r.choice([None, "short"])}, hat=("gal", (206, 170, 90), RED) if False else ("monte", (214, 178, 90), "cola", RED), torso="segm" if False else "pectoral", c1=(180, 40, 40), cloak=(180, 44, 44) if i % 2 else None, cloak_len=.40, legs="bare", puff=False, sleeve="short", belt=(110, 70, 44), caligae=i % 3 != 0, shoe=(120, 82, 52) if i % 3 else (236, 236, 240)); w, sh = ("gladius", "pilum")[i % 2], ("s150", "s54b")[i % 2]
    elif kind == "fga": sp = S(**{**rq, "beard": None if f else "short"}, sex="f" if f else "m", style="long" if f else "short", torso="dress" if f else "tunic", c1=r.choice([(150, 60, 50), (90, 116, 90), (196, 160, 96)]), c2=(196, 160, 96), trim=(236, 210, 140), hat=("cinta", GOLD) if i % 3 else ("gafas",), cloak=(84, 72, 66), cloak_len=.40, belt=LEATHER, puff=False, buttons=False, sleeve="short", legs="bare", torc=True, shoe=(120, 82, 52)); w = None if f else "hasta"
    elif kind == "est19": sp = S(age=30, skin=BR, hair=(90, 84, 68), hat=("monte", (118, 110, 90), "cola", (104, 96, 78)), torso="pectoral", c1=(112, 104, 86), c4=BR, gcol=(120, 112, 92), cloak=(100, 92, 76), cloak_len=.36, eye=(88, 82, 68), **{**CAL, "shoe": (90, 82, 68), "belt": (92, 84, 70)}); w, sh = "pilum", "est19"
    elif kind == "sg138": sp = S(**rq, hat=("wolf", r.choice([(150, 112, 74), (120, 96, 76)])), torso="hamata", c1=(176, 52, 44), vaina="gladius", **CAL); w = ("insignia", "insignia_j", "vexil")[i % 3]
    elif kind == "trf": sp = S(**rq, hat=("laurel",), torso="tunic", c1=(214, 60, 50) if i % 2 else (236, 226, 204), drop=.20, **CAL); w = "insignia_j" if i % 4 == 0 else None
    CASTX[key] = sp; KITX[key] = w; SHX[key] = sh; return key


cast11.ERA.update(ER); cast11.ERA.update(KE)
for k in KE: cast12.KERA[k] = KE[k]
cast12.K12 = K12
