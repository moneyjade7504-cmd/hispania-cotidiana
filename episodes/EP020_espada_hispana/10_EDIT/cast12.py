# -*- coding: utf-8 -*-
"""v12 cast of EP012 «Castelnuovo 1539» for the volumetric people. K12(kind, i) deals varied soldiers; named figures are fixed.
ERA says for which years the clothes are right; ep12.py check validates every shot."""
import random, zlib
from fig3 import S, STEEL, BRONZE, GOLD, WHITE, BLACK, RED, LEATHER
from act3 import CASTX, KITX
import cast11

SK = [(232, 190, 152), (222, 178, 138), (206, 160, 120), (186, 138, 100)]; HR = [(46, 34, 28), (66, 46, 34), (34, 28, 26), (96, 68, 46), (120, 84, 54)]
SPC = [((150, 44, 38), (120, 36, 36)), ((84, 94, 66), (116, 82, 52)), ((70, 78, 104), (58, 62, 84)), ((128, 88, 54), (96, 70, 48)), ((110, 60, 66), (80, 54, 60)), ((146, 120, 78), (110, 90, 62))]
OTC = [(150, 40, 40), (44, 96, 92), (60, 82, 130), (176, 110, 44), (96, 60, 100), (70, 110, 70)]
N = {
    # ---------------- Castelnuovo
    "sarmiento": S(age=41, hair=(40, 30, 26), hat=("celada", STEEL, RED), torso="breast", cross=RED, beard="full", c1=(150, 40, 36), c2=(120, 32, 34), c3=(226, 196, 130), collar=WHITE, cloak=(140, 34, 34), lining=(90, 24, 28), cloak_trim=GOLD, belt=LEATHER, hose=(80, 60, 52), boot=True, shoe=(70, 48, 36), build=1.06),
    "sarmiento_b": S(age=41, hair=(40, 30, 26), hat=("bonnet", (40, 34, 40), RED), torso="breast", cross=RED, beard="full", c1=(150, 40, 36), c2=(120, 32, 34), c3=(226, 196, 130), collar=WHITE, chain=True, cloak=(140, 34, 34), lining=(90, 24, 28), cloak_trim=GOLD, hose=(80, 60, 52), boot=True, build=1.06),
    "sarmiento_h": S(age=41, hair=(40, 30, 26), hat=None, torso="breast", cross=RED, beard="full", c1=(140, 44, 40), c2=(110, 34, 36), c3=(206, 180, 130), collar=(220, 210, 190), bandage=True, dirt=True, steel=(156, 158, 164), hose=(80, 60, 52), boot=True, build=1.06),
    "munguia": S(age=37, skin=SK[1], hair=(70, 44, 28), hat=("celada", (150, 152, 160)), torso="breast", cross=RED, beard="full", beard_col=(84, 52, 32), c1=(66, 92, 70), c2=(50, 72, 56), c3=(220, 196, 130), collar=WHITE, scar=True, hose=(70, 62, 50), boot=True, build=1.14),
    "munguia_p": S(age=37, skin=SK[1], hair=(70, 44, 28), torso="rags", beard="full", beard_col=(84, 52, 32), c1=(150, 140, 112), c2=(110, 98, 78), hose=SK[1], scar=True, bandage=True, dirt=True, puff=False, legs="breeches", belt=None, build=1.14),
    "vizcaino": S(age=50, skin=SK[2], hair=(120, 112, 104), hat=("morion", (160, 164, 172), (70, 90, 130)), torso="breast", cross=RED, beard="full", beard_col=(140, 134, 126), c1=(64, 72, 100), c2=(52, 58, 82), collar=WHITE, sash=None, hose=(60, 58, 64), boot=True, build=1.08),
    "obispo": S(age=58, skin=SK[0], hair=(150, 144, 138), style="tonsure", hat=("zucchetto", (120, 40, 70)), torso="robe", c1=(236, 230, 216), sl=(236, 230, 216), stole=(150, 40, 60), pectoral=True, beard="short", belt=None, shoe=BLACK, puff=False),
    "obispo_m": S(age=58, skin=SK[0], hair=(150, 144, 138), hat=("mitre", WHITE, GOLD), torso="cope", c1=(240, 236, 226), c2=(140, 40, 60), c3=GOLD, pectoral=True, beard="short", belt=None, puff=False),
    "alcaraz": S(age=30, skin=SK[2], hair=(44, 32, 26), hat=("bonnet", (70, 50, 44)), c1=(120, 84, 52), c2=(90, 64, 44), beard="short", cross=RED, collar=(226, 216, 196), dirt=False),
    "tapia": S(age=26, skin=SK[0], hair=(112, 76, 46), style="curly", c1=(84, 94, 66), c2=(70, 76, 56), beard="stubble", cross=RED, collar=(226, 216, 196)),
    "doria": S(age=73, skin=SK[0], hair=(214, 210, 204), hat=("bonnet", (40, 36, 42)), torso="kaftan", c1=(50, 46, 54), c2=(60, 50, 54), c3=(96, 70, 60), fur=(120, 92, 66), beard="long", chain=True, puff=False, belt=None, legs="trunk", hose=(50, 46, 52), drop=.30, buttons=False),
    "carlosV": S(age=39, skin=SK[0], hair=(134, 94, 56), hat=("bonnet", (36, 32, 38), WHITE), c1=(44, 40, 48), c2=(40, 36, 44), c3=GOLD, slash=True, beard="full", beard_col=(150, 104, 62), chain=True, collar=WHITE, cloak=(60, 44, 50), cloak_trim=GOLD, fur=(150, 118, 84), hose=(226, 220, 208), shoe=BLACK, cloak_len=.40),
    "gallego": S(age=46, skin=SK[1], hair=(60, 48, 40), hat=("bonnet", (44, 40, 46)), c1=(58, 54, 62), c2=(50, 46, 54), c3=(90, 84, 92), beard="goatee", collar=WHITE, cloak=(46, 42, 50), cloak_len=.42, hose=(60, 56, 62)),
    "paulo3": S(age=70, skin=SK[0], hair=(222, 218, 210), hat=("papal", (150, 34, 44)), torso="robe", c1=(242, 238, 228), sl=(242, 238, 228), fur=(150, 34, 44), beard="long", beard_col=(226, 222, 214), pectoral=True, belt=None, puff=False, shoe=(150, 34, 44)),
    "dux": S(age=80, skin=SK[0], hair=(226, 222, 216), hat=("doge", (190, 150, 70), WHITE), torso="robe", c1=(184, 140, 60), sl=(184, 140, 60), fur=(240, 234, 222), beard="full", beard_col=(230, 226, 220), belt=None, puff=False, shoe=(150, 34, 44), trim=GOLD),
    "barbarroja": S(age=62, skin=(212, 164, 122), hair=(176, 70, 30), hat=("turban", WHITE, (150, 36, 36), (60, 140, 110)), torso="kaftan", legs="salwar", c1=(120, 30, 40), c2=(50, 60, 90), c3=(214, 172, 70), trim=GOLD, frogs=GOLD, beard="long", beard_col=(184, 78, 34), puff=False, belt=(60, 110, 100), build=1.15, belly=.5),
    "soliman": S(age=45, skin=SK[1], hair=(60, 42, 32), hat=("great_turban", WHITE, (60, 100, 90), RED), torso="kaftan", legs="salwar", c1=(44, 90, 96), c2=(120, 36, 40), c3=(214, 172, 70), trim=GOLD, frogs=GOLD, fur=(70, 50, 40), beard="full", beard_col=(70, 46, 32), puff=False, belt=(190, 60, 50), build=1.0, tall=1.03, drop=.38),
    "renegado": S(age=34, skin=SK[1], hair=(60, 44, 34), hat=("turban", (226, 214, 190), (60, 90, 120)), torso="kaftan", legs="salwar", c1=(96, 104, 70), c2=(130, 96, 60), c3=(220, 200, 150), beard="short", puff=False, belt=(150, 60, 46), shoe=(110, 70, 44)),
    "cautivo0": S(age=33, skin=SK[2], hair=(50, 38, 30), torso="rags", c1=(160, 148, 118), c2=(120, 104, 80), hose=SK[2], legs="breeches", beard="full", dirt=True, puff=False, belt=None, barefoot=True),
    # ---------------- Thermopylae
    "leonidas": S(age=56, skin=SK[2], hair=(90, 80, 72), hat=("corinthian", BRONZE, RED), torso="cuirass", legs="bare", c1=(170, 44, 40), c4=(236, 226, 200), greaves=True, cloak=(170, 40, 36), sleeve="bare", shoe=(110, 76, 48), beard="full", build=1.14),
    "leonidas_c": S(age=56, skin=SK[2], hair=(90, 80, 72), style="long", torso="cuirass", legs="bare", c1=(170, 44, 40), c4=(236, 226, 200), greaves=True, cloak=(170, 40, 36), sleeve="bare", shoe=(110, 76, 48), beard="full", build=1.14),
    "jerjes": S(age=39, skin=SK[2], hair=(34, 26, 24), hat=("crown_tiara", GOLD), style="long", torso="robe", c1=(110, 44, 110), sl=(110, 44, 110), trim=GOLD, beard="long", chain=True, belt=GOLD, puff=False, shoe=GOLD, tall=1.05),
    # ---------------- today
    "host": S(age=38, skin=SK[1], hair=(62, 44, 32), torso="shirt", legs="jeans", c1=(62, 104, 112), c2=(62, 66, 86), beard="short", puff=False, shoe=(90, 70, 56), belt=(70, 50, 40)),
    "amiga": S(sex="f", age=30, skin=SK[0], hair=(110, 70, 42), style="long", torso="shirt", legs="jeans", c1=(196, 96, 74), c2=(70, 84, 112), puff=False, shoe=(230, 226, 216), belt=(80, 60, 46), build=.94),
    "amigo": S(age=27, skin=SK[3], hair=(34, 28, 26), style="curly", torso="shirt", legs="jeans", c1=(214, 166, 70), c2=(80, 78, 70), puff=False, shoe=(226, 222, 212), sleeve="short"),
}
ER12 = {k: (1520, 1560) for k in N}; ER12.update({k: (-500, -460) for k in ("leonidas", "leonidas_c", "jerjes")}); ER12.update({k: (2000, 2100) for k in ("host", "amiga", "amigo")})
_m = (214, 210, 200); N["leonidas_b"] = S(age=40, skin=_m, hair=_m, hat=("corinthian", _m, _m), torso="cuirass", legs="bare", c1=_m, c4=_m, gcol=_m, greaves=True, cloak=_m, lining=(180, 176, 168), sleeve="bare", shoe=_m, beard=None, belt=_m, build=1.14); ER12["leonidas_b"] = (-500, 2100)
WP = {"sarmiento": "estoque", "munguia": "estoque", "vizcaino": "estoque", "sarmiento_h": "estoque", "leonidas": "spear", "barbarroja": None}
CASTX.update(N); KITX.update(WP)
KERA = {k: (1535, 1560) for k in ("piq", "arc", "rod", "jin", "art", "est", "civ", "cle", "gal", "ven")}; KERA.update({k: (1500, 1600) for k in ("jan", "azap", "sip", "top", "lev")}); KERA.update({k: (-500, -460) for k in ("esp", "tes", "teb", "per", "inm")}); KERA["tur"] = (2000, 2100); KERA["cau"] = (1539, 1570)


def K12(kind, i=0):
    key = f"{kind}_{i:02d}"
    if key in CASTX: return key
    r = random.Random(zlib.crc32(("v12" + key).encode())); sk = r.choice(SK); hr = r.choice(HR); bd = r.choice(["short", "full", "full", "goatee", "stubble", None]); b = r.uniform(.96, 1.08); tall = r.uniform(.96, 1.04); a, c = r.choice(SPC); age = r.randint(20, 52); q = dict(skin=sk, hair=hr, beard=bd, build=b, tall=tall, age=age, dirt=r.random() < .25)
    if kind == "piq": sp, w = S(**q, hat=(r.choice(["morion", "celada", "celada"]), r.choice([STEEL, (158, 162, 172), (188, 190, 196)]), r.choice([None, None, RED, WHITE])), torso=r.choice(["breast", "breast", "doublet"]), cross=RED, c1=a, c2=c, collar=WHITE, hose=r.choice([(90, 66, 52), (70, 66, 70), (120, 100, 74)])), "pike"
    elif kind == "arc": sp, w = S(**q, hat=r.choice([("bonnet", (60, 44, 44), RED), ("bonnet", (44, 44, 52)), ("cap", (110, 60, 44)), ("celada", STEEL)]), cross=RED, c1=a, c2=c, slash=r.random() < .5, collar=WHITE, sash=r.choice([None, (110, 78, 50)]), hose=r.choice([(90, 66, 52), (110, 100, 80)])), "arquebus"
    elif kind == "rod": sp, w = S(**q, hat=("celada", STEEL), torso="breast", cross=RED, c1=a, c2=c), "estoque"
    elif kind == "jin": sp, w = S(**q, hat=("celada", STEEL, r.choice([RED, WHITE])), torso="breast", cross=RED, c1=a, c2=c, boot=True, hose=(80, 64, 54)), "lance"
    elif kind == "est": sp, w = S(**q, hat=("hat", (60, 50, 52)), torso="kaftan", c1=r.choice([(120, 50, 44), (60, 84, 80)]), c2=(90, 76, 60), c3=(210, 190, 150), legs="breeches", boot=True, puff=False, drop=.24, belt=(190, 160, 90)), "lance"
    elif kind == "art": sp, w = S(**q, hat=("cap", (90, 60, 48)), torso="buff", c1=(170, 138, 92), sl=(206, 196, 172), c2=c, puff=False), None
    elif kind == "civ": fem = i % 2 == 1; q["beard"] = None if fem else bd; sp, w = (S(**q, sex="f", hat=("coif", (230, 222, 204)), torso="dress", c1=r.choice([(120, 70, 60), (70, 90, 96), (150, 120, 76)]), puff=False, belt=LEATHER) if fem else S(**q, hat=("hat", (96, 74, 54)), torso="kaftan", c1=r.choice([(110, 80, 60), (70, 84, 70)]), c2=(80, 66, 56), c3=(150, 130, 100), puff=False, legs="breeches")), None
    elif kind == "cle": sp, w = S(**dict(q, beard=None), style="tonsure", torso="robe", c1=r.choice([(110, 82, 60), (60, 56, 58), (226, 220, 206)]), belt=(206, 190, 150), puff=False, hat=None), None
    elif kind in ("gal", "cau"): sp, w = S(**dict(q, dirt=True, beard="full"), torso="rags", c1=r.choice([(168, 154, 122), (140, 126, 104), (150, 110, 84)]), c2=r.choice([(120, 100, 78), (96, 84, 70)]), hose=sk, legs="breeches", barefoot=True, puff=False, belt=None, sleeve="short"), None
    elif kind == "ven": sp, w = S(**q, hat=("bonnet", (120, 30, 40)), torso="robe", c1=r.choice([(120, 30, 40), (40, 40, 50)]), sl=None, puff=False, belt=(60, 40, 40)), None; sp["sl"] = sp["c1"]
    elif kind == "jan": k = OTC[i % len(OTC)]; sp, w = S(**dict(q, skin=r.choice(SK[1:]), hair=(38, 30, 26), beard=r.choice(["goatee", "short", None, "stubble"])), hat=("bork", WHITE, GOLD, r.choice([None, (226, 220, 206), RED])), torso="dolama", legs="salwar", c1=k, c2=OTC[(i + 2) % 6], c3=r.choice([(226, 190, 110), (236, 224, 190)]), belt=r.choice([(220, 170, 80), (206, 196, 170), (170, 50, 46)]), shoe=r.choice([(200, 150, 60), (150, 50, 40)]), puff=False), r.choice(["kilij", "kilij", "arquebus"])
    elif kind == "azap": sp, w = S(**dict(q, skin=r.choice(SK[1:]), hair=(38, 30, 26)), hat=("turban", r.choice([(232, 224, 204), (206, 190, 150)]), r.choice(OTC)), torso="dolama", legs="salwar", c1=r.choice([(140, 110, 76), (110, 96, 70), (150, 90, 60)]), c2=(120, 106, 84), c3=(200, 180, 140), belt=(150, 60, 46), shoe=(100, 70, 46), puff=False), r.choice(["kilij", "spear"])
    elif kind == "sip": sp, w = S(**dict(q, skin=r.choice(SK[1:]), hair=(38, 30, 26), beard="full"), hat=("ottohelm", STEEL, r.choice([RED, WHITE])), torso="kaftan", legs="salwar", c1=r.choice(OTC), c2=r.choice(OTC), c3=GOLD, trim=GOLD, vamb=STEEL, belt=(200, 160, 80), puff=False, drop=.26), "kilij"
    elif kind == "top": sp, w = S(**dict(q, skin=r.choice(SK[1:]), hair=(38, 30, 26)), hat=("turban", (224, 214, 190), (120, 40, 40)), torso="dolama", legs="salwar", c1=(100, 60, 50), c2=(90, 84, 70), c3=(190, 160, 110), belt=(60, 90, 90), puff=False), None
    elif kind == "lev": sp, w = S(**dict(q, skin=r.choice(SK[1:]), hair=(38, 30, 26)), hat=("cap", (160, 40, 40)), torso="dolama", legs="salwar", c1=r.choice([(60, 90, 110), (150, 120, 70)]), c2=(200, 190, 160), c3=(220, 200, 150), belt=(170, 50, 46), puff=False, sleeve="short"), "kilij"
    elif kind in ("esp", "tes", "teb"): cc = {"esp": RED, "tes": (60, 90, 140), "teb": (226, 214, 180)}[kind]; sp, w = S(**dict(q, beard="full"), hat=("corinthian", r.choice([BRONZE, (176, 128, 62), (198, 150, 84)]), cc if i % 3 else None), torso="cuirass", legs="bare", c1={"esp": (170, 44, 40), "tes": (70, 100, 140), "teb": (200, 180, 130)}[kind], greaves=True, cloak=(170, 40, 36) if kind == "esp" else None, sleeve="bare", shoe=(110, 76, 48)), "spear"
    elif kind in ("per", "inm"): k = r.choice([(60, 110, 120), (190, 130, 50), (120, 70, 120), (80, 110, 70)]); sp, w = S(**dict(q, skin=r.choice(SK[2:]), hair=(30, 24, 22), beard="full"), hat=("persian", (186, 150, 90), k), torso="kaftan", legs="salwar", c1=k, c2=r.choice([(190, 120, 50), (150, 60, 60), (200, 180, 130)]), c3=(230, 200, 120), trim=GOLD, puff=False, belt=(150, 60, 50), drop=.22, shoe=(140, 90, 56)), "spear"
    elif kind == "tur": fem = i % 2 == 0; sp, w = S(**dict(q, beard=None if fem else bd, dirt=False, age=r.choice([24, 31, 38, 62])), sex="f" if fem else "m", style=r.choice(["long", "bun"]) if fem else r.choice(["short", "curly"]), hat=r.choice([None, ("sun", (236, 220, 180)), None]), torso="shirt", legs="jeans", c1=r.choice([(226, 120, 90), (90, 150, 170), (236, 206, 110), (240, 236, 226), (150, 180, 120)]), c2=r.choice([(90, 104, 130), (200, 186, 156), (70, 72, 80)]), sleeve="short", puff=False, shoe=(236, 232, 222), belt=(90, 70, 56)), None
    else: raise KeyError(kind)
    CASTX[key] = sp; KITX[key] = w; return key


cast11.ERA.update(ER12); cast11.ERA.update(KERA)
