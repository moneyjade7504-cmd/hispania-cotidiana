# -*- coding: utf-8 -*-
"""v13 cast of EP013 «Un tercio por dentro»: every figure carries the years his clothes are right for (cast11.check validates each shot).
1503 Gran Capitán · 1525 Pavía · 1536-47 Carlos V and Mühlberg · c. 1550-1600 the classic tercio · 1643 Rocroi · c. 1704 regiments · today"""
import random, zlib
from fig3 import S, STEEL, BRONZE, GOLD, WHITE, BLACK, RED, LEATHER
from act3 import CASTX, KITX
import cast11, cast12
from cast12 import SK, HR, SPC

BUFF = (196, 164, 112); DARK = (66, 68, 76)
N = {
    # ---------------- Mühlberg 1547
    "carlos47": S(age=47, skin=SK[0], hair=(134, 94, 56), hat=("celada", (196, 198, 206), (190, 40, 40)), torso="breast", steel=(190, 192, 202), sash=(190, 34, 36), beard="full", beard_col=(150, 108, 70), c1=(150, 120, 60), c2=(150, 34, 36), c3=GOLD, collar=WHITE, boot=True, hose=(90, 66, 50), shoe=(60, 44, 34)),
    "carlos47_c": S(age=47, skin=SK[0], hair=(134, 94, 56), torso="breast", steel=(190, 192, 202), sash=(190, 34, 36), beard="full", beard_col=(150, 108, 70), c1=(150, 120, 60), c2=(150, 34, 36), c3=GOLD, collar=WHITE, boot=True, hose=(90, 66, 50), shoe=(60, 44, 34)),
    "alba47": S(age=40, skin=SK[0], hair=(50, 38, 32), hat=("bonnet", (34, 32, 38), RED), torso="breast", steel=(164, 168, 178), sash=RED, beard="full", beard_col=(60, 46, 38), c1=(60, 44, 46), c2=(50, 40, 44), c3=GOLD, collar=WHITE, boot=True, hose=(60, 52, 50), tall=1.05, build=.96),
    "alba67": S(age=60, skin=SK[0], hair=(168, 164, 158), hat=("bonnet", (34, 32, 38), WHITE), torso="breast", steel=(150, 154, 164), sash=RED, beard="long", beard_col=(190, 186, 180), c1=(40, 36, 42), c2=(36, 34, 40), c3=(120, 100, 60), ruff=True, boot=True, hose=(50, 46, 50), tall=1.05, build=.95),
    "juanfed": S(age=43, skin=SK[0], hair=(110, 76, 48), torso="breast", steel=(84, 86, 96), belly=1.0, build=1.28, beard="full", beard_col=(120, 82, 50), c1=(60, 56, 60), c2=(44, 42, 48), c3=(190, 160, 70), collar=WHITE, boot=True, hose=(50, 46, 48), scar=True),
    "juanfed_h": S(age=43, skin=SK[0], hair=(110, 76, 48), torso="breast", steel=(84, 86, 96), belly=1.0, build=1.28, beard="full", beard_col=(120, 82, 50), c1=(60, 56, 60), c2=(44, 42, 48), c3=(190, 160, 70), collar=WHITE, boot=True, hose=(50, 46, 48), scar=True, dirt=True, bandage=True),
    "campesino": S(age=52, skin=SK[1], hair=(150, 130, 100), hat=("hat", (120, 92, 62)), torso="kaftan", legs="breeches", c1=(112, 98, 70), c2=(90, 74, 56), c3=(150, 130, 96), drop=.18, beard="full", beard_col=(170, 150, 120), puff=False, belt=(80, 58, 42), boot=True, buttons=False),
    # ---------------- roots and names
    "granc": S(age=50, skin=SK[1], hair=(70, 56, 46), style="bob", hat=("bonnet", (120, 30, 36)), torso="breast", c1=(120, 30, 36), c2=(90, 60, 50), c3=GOLD, cloak=(120, 30, 36), cloak_trim=GOLD, chain=True, hose=(70, 60, 54), boot=True, beard=None),
    "carlos36x": S(age=36, skin=SK[0], hair=(134, 94, 56), hat=("bonnet", (36, 32, 38), WHITE), c1=(44, 40, 48), c2=(40, 36, 44), c3=GOLD, slash=True, beard="full", beard_col=(150, 104, 62), chain=True, collar=WHITE, cloak=(60, 44, 50), cloak_trim=GOLD, fur=(150, 118, 84), hose=(226, 220, 208), shoe=BLACK, cloak_len=.40),
    "londono13": S(age=53, skin=SK[1], hair=(120, 108, 96), torso="breast", cross=RED, beard="full", beard_col=(140, 126, 112), c1=(54, 40, 40), c2=(120, 36, 36), c3=(226, 190, 96), ruff=True, hose=(110, 40, 40), shoe=BLACK),
    "romero": S(age=50, skin=SK[2], hair=(70, 60, 54), hat=("morion", (170, 174, 184), RED), torso="breast", cross=RED, beard="full", beard_col=(110, 100, 92), c1=(120, 40, 36), c2=(100, 34, 34), c3=GOLD, ruff=True, sash=RED, cloak=(90, 30, 32), boot=True, hose=(70, 56, 50), scar=True, build=1.08),
    "romero_j": S(age=20, skin=SK[2], hair=(50, 40, 34), hat=("cap", (110, 84, 60)), torso="rags", c1=(140, 116, 80), c2=(100, 80, 60), legs="breeches", puff=False, beard=None, belt=LEATHER),
    # ---------------- the company, second half of the 16th century
    "maestre": S(age=52, skin=SK[0], hair=(110, 98, 88), hat=("morion", (196, 188, 160), RED), torso="breast", steel=(184, 186, 196), sash=RED, beard="full", beard_col=(140, 128, 116), c1=(130, 34, 34), c2=(110, 30, 32), c3=GOLD, ruff=True, cloak=(130, 34, 34), cloak_trim=GOLD, boot=True, hose=(70, 54, 48), chain=True),
    "smayor": S(age=44, skin=SK[1], hair=(60, 46, 38), hat=("hat", (70, 58, 50), RED), torso="breast", steel=(170, 174, 184), beard="full", c1=(70, 86, 74), c2=(60, 74, 64), c3=(220, 196, 130), ruff=True, sash=RED, boot=True, hose=(70, 62, 52)),
    "capitan": S(age=36, skin=SK[1], hair=(54, 40, 32), hat=("bonnet", (44, 38, 44), RED), torso="breast", cross=RED, beard="full", c1=(156, 46, 40), c2=(126, 36, 36), c3=(232, 204, 130), ruff=True, sash=RED, cloak=(126, 36, 36), lining=(90, 26, 28), boot=True, hose=(80, 60, 50)),
    "alferez": S(age=26, skin=SK[0], hair=(120, 84, 54), hat=("bonnet", (150, 40, 38), WHITE), cross=RED, slash=True, beard="goatee", c1=(206, 160, 70), c2=(150, 40, 38), c3=WHITE, ruff=True, hose=(206, 160, 70), shoe=(90, 60, 42)),
    "sargento": S(age=38, skin=SK[2], hair=(44, 34, 28), hat=("morion", STEEL, None), torso="breast", cross=RED, beard="full", c1=(84, 94, 66), c2=(70, 78, 56), c3=(220, 196, 130), collar=WHITE, hose=(90, 70, 54), boot=True, build=1.08),
    "cabo": S(age=33, skin=SK[1], hair=(80, 58, 42), hat=("celada", (166, 170, 180)), torso="breast", cross=RED, beard="short", c1=(128, 88, 54), c2=(96, 70, 48), c3=(226, 200, 140), collar=WHITE, hose=(96, 80, 62)),
    "tambor": S(age=19, skin=SK[0], hair=(150, 108, 66), hat=("bonnet", (60, 80, 110), WHITE), slash=True, cross=RED, c1=(70, 96, 130), c2=(200, 160, 70), c3=WHITE, collar=WHITE, hose=(70, 96, 130)),
    "pifano": S(age=17, skin=SK[1], hair=(60, 44, 34), hat=("bonnet", (150, 44, 40), (230, 200, 120)), slash=True, cross=RED, c1=(200, 160, 70), c2=(70, 96, 130), c3=WHITE, collar=WHITE, hose=(200, 160, 70)),
    "mozo": S(age=21, skin=SK[2], hair=(66, 48, 34), style="curly", torso="rags", c1=(156, 128, 86), c2=(110, 88, 64), legs="breeches", hose=(150, 130, 100), puff=False, beard=None, belt=LEATHER, shoe=(96, 70, 50)),
    "mozo_b": S(age=21, skin=SK[2], hair=(66, 48, 34), style="curly", hat=("bonnet", (70, 54, 48)), cross=RED, c1=(156, 128, 86), c2=(120, 90, 60), c3=(226, 204, 150), collar=WHITE, hose=(110, 92, 70), beard=None, puff=True),
    "alcalde": S(age=60, skin=SK[1], hair=(190, 186, 178), hat=("bonnet", (40, 36, 40)), torso="kaftan", legs="breeches", c1=(56, 48, 48), c2=(60, 52, 50), c3=(90, 76, 66), fur=(120, 96, 72), beard="full", beard_col=(200, 196, 188), puff=False, belt=None, drop=.36, buttons=False),
    "tabernero": S(age=48, skin=SK[2], hair=(80, 60, 46), style="bald", torso="shirt", legs="breeches", c1=(226, 214, 186), c2=(96, 74, 56), beard="full", belly=.8, build=1.12, puff=False, belt=(120, 80, 52)),
    "medico": S(age=55, skin=SK[0], hair=(150, 140, 128), hat=("bonnet", (40, 38, 46)), torso="robe", c1=(52, 52, 64), sl=(52, 52, 64), fur=(90, 76, 66), beard="full", beard_col=(170, 160, 150), puff=False, belt=None),
    "monja": S(sex="f", age=40, skin=SK[0], hair=(90, 70, 50), hat=("coif", (240, 236, 226)), torso="robe", c1=(70, 70, 84), sl=(70, 70, 84), puff=False, belt=(230, 224, 206), buttons=False),
    "francisco13": S(age=30, skin=SK[0], hair=(80, 56, 40), torso="breast", steel=(196, 196, 204), beard="full", c1=(44, 72, 150), c2=(44, 72, 150), c3=GOLD, hose=(60, 70, 120), boot=True, dirt=True, build=1.12, tall=1.06),
    "enghien13": S(age=21, skin=SK[0], hair=(90, 62, 42), style="long", hat=("hat", (60, 48, 44), WHITE), torso="breast", steel=(150, 154, 164), sash=(240, 236, 226), fur=WHITE, c1=(60, 80, 130), c2=(60, 80, 130), c3=GOLD, legs="breeches", boot=True, puff=False, hose=(90, 70, 54), beard="goatee"),
    "host": dict(CASTX["host"]), "amiga": dict(CASTX["amiga"]), "amigo": dict(CASTX["amigo"]),
    "coronel": S(age=50, skin=SK[1], hair=(120, 110, 100), hat=("boina", (40, 40, 44)), torso="doublet", c1=(98, 100, 70), c2=(98, 100, 70), legs="jeans", camo=True, puff=False, collar=None, belt=(80, 78, 56), boot=True, shoe=(60, 48, 38), buttons=False),
}
for k in ("host", "amiga", "amigo"): N[k]["c1"] = {"host": (120, 60, 52), "amiga": (70, 110, 130), "amigo": (96, 124, 84)}[k]
N["smayor_c"] = dict(N["smayor"], hat=None); N["carlos36c"] = dict(N["carlos36x"], hat=None)
ER = {k: (1536, 1610) for k in N}
ER.update({"carlos47": (1540, 1552), "carlos47_c": (1540, 1552), "alba47": (1540, 1552), "alba67": (1560, 1582), "juanfed": (1535, 1554), "juanfed_h": (1535, 1554), "campesino": (1500, 1600), "granc": (1495, 1515), "carlos36x": (1530, 1546), "carlos36c": (1530, 1546), "londono13": (1560, 1570), "romero": (1558, 1577), "romero_j": (1530, 1560),
           "mozo": (1500, 1620), "alcalde": (1500, 1620), "tabernero": (1500, 1650), "medico": (1530, 1640), "monja": (1500, 1700), "francisco13": (1515, 1530), "enghien13": (1640, 1650), "host": (2000, 2100), "amiga": (2000, 2100), "amigo": (2000, 2100), "coronel": (2000, 2100)})
CASTX.update(N); KITX.update({"carlos47": "lance", "alba47": "estoque", "alba67": "estoque", "maestre": None, "smayor": None, "capitan": None, "sargento": "halberd", "cabo": "arquebus", "alferez": None, "romero": "estoque"})
KE = {"enf": (1500, 1700), "pa": (1536, 1610), "ps": (1536, 1620), "ar": (1536, 1610), "mq": (1567, 1620), "al": (1530, 1640), "it": (1536, 1600), "saj": (1530, 1570), "sajc": (1530, 1570), "vil": (1500, 1640), "enc": (1540, 1620), "es03": (1495, 1515), "fr03": (1490, 1530), "piquero25": (1516, 1535), "fr57": (1540, 1600), "hol": (1560, 1620), "es43": (1625, 1665), "fr43": (1625, 1665), "reg": (1700, 1740), "bay": (1685, 1720), "hoy": (2000, 2100), "her": (1540, 1640)}
_K0 = cast12.K12


def K12(kind, i=0):
    """EP013 kinds; anything else falls back to the EP012 dealer"""
    if kind not in KE: return _K0(kind, i)
    key = f"{kind}_{i:02d}"
    if key in CASTX: return key
    r = random.Random(zlib.crc32(("v13" + key).encode())); sk = r.choice(SK[:3]); hr = r.choice(HR); bd = r.choice(["short", "full", "full", "goatee", "stubble", None]); a, c = r.choice(SPC); q = dict(skin=sk, hair=hr, beard=bd, build=r.uniform(.96, 1.08), tall=r.uniform(.96, 1.04), age=r.randint(21, 50)); hs = r.choice([(90, 66, 52), (70, 66, 70), (120, 100, 74)])
    if kind == "pa": sp, w = S(**q, hat=(r.choice(["morion", "morion", "celada"]), r.choice([STEEL, (158, 162, 172), (188, 190, 196)]), r.choice([None, RED, WHITE])), torso="breast", cross=RED, c1=a, c2=c, collar=WHITE, hose=hs), "pike"
    elif kind == "ps": sp, w = S(**q, hat=r.choice([("bonnet", (60, 46, 44)), ("cap", (110, 80, 56)), ("hat", (96, 74, 54))]), cross=RED, c1=a, c2=c, collar=WHITE, hose=hs, slash=r.random() < .3), "pike"
    elif kind == "ar": sp, w = S(**q, hat=r.choice([("bonnet", (60, 44, 44), RED), ("bonnet", (44, 44, 52)), ("morion", STEEL), ("morion", (158, 162, 172), RED)]), cross=RED, c1=a, c2=c, slash=r.random() < .5, collar=WHITE, sash=(110, 78, 50), hose=hs), "arquebus"
    elif kind == "mq": sp, w = S(**q, hat=("hat", r.choice([(60, 48, 44), (96, 74, 54), (44, 42, 48)]), r.choice([RED, WHITE, (230, 200, 120)])), cross=RED, c1=a, c2=c, slash=True, collar=WHITE, sash=(110, 78, 50), hose=hs), "musket"
    elif kind == "al": sp, w = S(**q, hat=("morion", (190, 184, 160), RED), c1=(200, 160, 60), c2=(150, 40, 38), c3=(200, 160, 60), slash=True, cross=RED, ruff=True, hose=(150, 40, 38)), "halberd"
    elif kind == "it": sp, w = S(**q, hat=r.choice([("bonnet", (60, 80, 70), WHITE), ("cap", (120, 50, 44)), ("celada", STEEL)]), sash=RED, c1=r.choice([(60, 100, 90), (180, 130, 60), (110, 60, 90)]), c2=c, slash=r.random() < .6, collar=WHITE, hose=hs), "arquebus"
    elif kind == "saj": y = r.choice([((206, 166, 60), (40, 38, 44)), ((60, 60, 66), (206, 166, 60)), ((150, 120, 60), (60, 52, 50))]); sp, w = S(**q, hat=("beret", r.choice([(40, 38, 44), (90, 60, 44)]), r.choice([(230, 200, 90), WHITE])), torso=r.choice(["doublet", "breast"]), c1=y[0], c2=y[1], c3=y[0] if y[0] != (60, 60, 66) else (206, 166, 60), slash=True, sash=(230, 200, 90), hose=y[1]), r.choice(["pike", "pike", "arquebus"])
    elif kind == "sajc": sp, w = S(**q, hat=("armet", DARK, (230, 200, 90)), torso="breast", steel=(92, 94, 104), c1=(60, 56, 60), c2=(60, 56, 60), c3=(206, 166, 60), sash=(230, 200, 90), boot=True, hose=(50, 48, 52)), "lance"
    elif kind == "her": sp, w = S(**q, hat=("morion", (90, 92, 102), RED), torso="breast", steel=(96, 98, 108), c1=(90, 60, 50), c2=(90, 60, 50), sash=RED, boot=True, hose=(60, 50, 46)), "estoque"
    elif kind == "vil":
        fem = i % 2 == 1; q["beard"] = None if fem else bd; e = r.choice([(150, 120, 80), (110, 96, 70), (128, 80, 60), (96, 104, 96)]); sp, w = (S(**q, sex="f", hat=("coif", r.choice([(236, 228, 208), (190, 150, 110)])), torso="dress", c1=e, puff=False, belt=LEATHER, buttons=False) if fem else S(**q, hat=r.choice([("hat", (130, 100, 66)), ("cap", (110, 80, 56)), None]), torso="rags", legs="breeches", c1=e, c2=(96, 78, 58), hose=(150, 134, 108), puff=False)), None
    elif kind == "enc": sp, w = S(**q, hat=r.choice([("morion", (120, 124, 136)), ("bonnet", (44, 44, 52)), ("celada", (120, 124, 136))]), torso="rags", c1=(238, 236, 228), c2=c, legs="trunk", c3=a, hose=hs, puff=False, sleeve="long", belt=LEATHER), "estoque"
    elif kind == "enf": sp, w = S(**dict(q, beard=r.choice(["short", "full", "stubble"])), torso="rags", c1=(238, 232, 218), c2=(200, 190, 170), legs="breeches", hose=sk, barefoot=True, puff=False, belt=None, bandage=i % 2 == 0), None
    elif kind == "es03": sp, w = S(**q, hat=r.choice([("celada", STEEL), ("cap", (120, 40, 40)), ("celada", (158, 162, 172))]), torso=r.choice(["breast", "doublet"]), c1=r.choice([(140, 40, 38), (120, 84, 54)]), c2=(90, 70, 54), legs="breeches", puff=False, hose=hs), r.choice(["pike", "arquebus", "estoque"])
    elif kind == "piquero25": sp, w = S(**q, hat=r.choice([("celada", STEEL, RED), ("celada", (158, 162, 172)), ("bonnet", (120, 40, 40), WHITE)]), torso="breast", cross=RED, c1=r.choice([(150, 44, 38), (120, 84, 54), (84, 94, 66)]), c2=(96, 70, 48), c3=(226, 200, 140), collar=WHITE, hose=hs), "pike"
    elif kind == "fr03": sp, w = S(**q, hat=("armet", STEEL, r.choice([WHITE, (60, 90, 160)])), torso="breast", c1=(44, 72, 150), c2=(44, 72, 150), c3=WHITE, puff=False, boot=True, hose=(120, 122, 130)), "lance"
    elif kind == "fr57": sp, w = S(**q, hat=("morion", STEEL, (70, 100, 170)), torso=r.choice(["breast", "doublet"]), c1=(54, 82, 150), c2=(60, 74, 120), c3=WHITE, sash=WHITE, collar=WHITE, hose=(70, 80, 110)), "pike"
    elif kind == "hol": sp, w = S(**q, hat=r.choice([("hat", (70, 56, 46)), ("morion", (140, 140, 146), (230, 140, 50))]), torso="doublet", c1=r.choice([(110, 84, 56), (70, 78, 80)]), c2=(90, 70, 54), c3=(230, 140, 50), sash=(230, 140, 50), collar=WHITE, hose=hs), r.choice(["pike", "arquebus"])
    elif kind in ("es43", "fr43"): es = kind == "es43"; sp, w = S(**dict(q, beard=r.choice(["goatee", None, "goatee"])), style=r.choice(["bob", "long"]), hat=r.choice([("hat", (70, 56, 46), RED if es else WHITE), ("morion", STEEL)]) if i % 3 else ("morion", STEEL), torso=r.choice(["buff", "breast"]), c1=BUFF if es else (110, 110, 130), sl=r.choice([(120, 60, 50), (96, 84, 66)]) if es else (80, 96, 140), c2=(110, 80, 56) if es else (70, 80, 110), fur=WHITE, sash=RED if es else (240, 238, 230), legs="breeches", boot=True, puff=False, hose=(96, 76, 58)), r.choice(["pike", "pike", "musket"])
    elif kind in ("reg", "bay"): es = kind == "reg"; sp, w = S(**dict(q, beard=None), style="bob", hat=("tricorn", (44, 42, 46), WHITE if es else GOLD), torso="kaftan", legs="breeches", c1=(232, 226, 208) if es else (120, 110, 100), c2=(226, 218, 198) if es else (90, 84, 78), c3=(170, 44, 40), trim=(170, 44, 40), cuff=(170, 44, 40), collar=WHITE, sash=BUFF, puff=False, belt=LEATHER, hose=(240, 236, 226), drop=.32), "arquebus"
    elif kind == "hoy": fem = i % 4 == 1; sp, w = S(**dict(q, beard=None if fem else r.choice([None, "stubble", None])), sex="f" if fem else "m", hat=("casco", (112, 108, 78)), torso="doublet", c1=(108, 106, 76), c2=(108, 106, 76), hose=(108, 106, 76), legs="jeans", camo=True, puff=False, belt=(84, 80, 58), boot=True, shoe=(70, 56, 44), buttons=False), None
    CASTX[key] = sp; KITX[key] = w; return key


cast11.ERA.update(ER); cast11.ERA.update(KE)
for k in KE: cast12.KERA.setdefault(k, KE[k])
cast12.K12 = K12
