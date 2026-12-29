# -*- coding: utf-8 -*-
"""v16 cast of EP016 «¿Por qué toda Europa temía a los tercios?»: every figure carries the years its clothes are right for.
1503 · 1525 · 1547 · 1568 Jemmingen · 1574 Mook · 1576 Antwerp · 1585 Empel · 1600 Nieuwpoort · 1621-1643 · 1704 · 1892 · today"""
import random, zlib
from fig3 import S, STEEL, GOLD, WHITE, BLACK, RED, LEATHER
from act3 import CASTX, KITX
import cast11, cast12, cast13, cast14, cast15
from cast12 import SK, HR, SPC
OR = (232, 132, 44); DK = (78, 80, 90)
N = {
    "nassau": S(age=30, skin=SK[0], hair=(150, 96, 52), hat=("hat", (54, 46, 48), OR), torso="breast", steel=(120, 124, 136), sash=OR, beard="full", beard_col=(164, 104, 56), c1=(70, 62, 66), c2=(60, 54, 58), c3=OR, ruff=True, boot=True, hose=(60, 52, 50), shoe=(60, 44, 34)),
    "nassau_d": S(age=30, skin=SK[0], hair=(150, 96, 52), hat=("hat", (120, 96, 66)), torso="rags", beard="full", beard_col=(164, 104, 56), c1=(134, 116, 84), c2=(100, 82, 60), legs="breeches", hose=(140, 124, 98), puff=False, cloak=(98, 84, 64), cloak_len=.42, dirt=True),
    "nassau_n": S(age=30, skin=SK[0], hair=(150, 96, 52), torso="rags", beard="full", beard_col=(164, 104, 56), c1=(214, 206, 186), c2=(100, 82, 60), legs="breeches", hose=SK[0], puff=False, barefoot=True),
    "enrique_n": S(age=23, skin=SK[0], hair=(170, 118, 66), hat=("morion", (140, 144, 156), OR), torso="breast", steel=(130, 134, 146), sash=OR, beard="mustache", c1=(60, 72, 100), c2=(54, 60, 84), c3=OR, ruff=True, boot=True, hose=(60, 56, 60)),
    "alba68": dict(CASTX["alba67"]),
    "bobadilla": S(age=48, skin=SK[1], hair=(74, 58, 48), hat=("morion", (150, 152, 162), RED), torso="breast", steel=(140, 142, 152), cross=RED, sash=RED, beard="full", beard_col=(112, 96, 84), c1=(96, 36, 36), c2=(80, 32, 34), c3=(214, 180, 110), ruff=True, cloak=(84, 34, 38), lining=(60, 26, 30), boot=True, hose=(70, 56, 50), dirt=True, build=1.06),
    "hohenlohe": S(age=35, skin=SK[0], hair=(196, 150, 84), hat=("hat", (44, 42, 50), OR), torso="breast", steel=(98, 100, 112), sash=OR, beard="goatee", beard_col=(196, 150, 84), c1=(48, 46, 56), c2=(44, 42, 50), c3=OR, ruff=True, cloak=(52, 60, 84), cloak_trim=OR, boot=True, hose=(56, 52, 56), build=1.10),
    "emisario": S(age=29, skin=SK[0], hair=(170, 126, 78), hat=("bonnet", (50, 56, 70), WHITE), sash=OR, beard="mustache", c1=(80, 84, 96), c2=(66, 66, 78), c3=OR, collar=WHITE, hose=(70, 66, 70), boot=True),
    "fraile": S(age=52, skin=SK[1], hair=(120, 104, 90), style="tonsure", hat=None, torso="robe", c1=(112, 88, 66), sl=(112, 88, 66), belt=(214, 200, 166), beard="short", puff=False, buttons=False),
    "hallador": S(age=24, skin=SK[2], hair=(46, 36, 30), hat=("cap", (96, 70, 52)), torso="rags", cross=RED, c1=(130, 104, 74), c2=(92, 74, 56), c3=(196, 170, 120), beard="stubble", hose=(96, 80, 64), dirt=True, puff=False, legs="trunk"),
    "mauricio": S(age=33, skin=SK[0], hair=(134, 92, 54), hat=("hat", (52, 44, 46), OR), torso="breast", steel=(112, 116, 128), sash=OR, beard="full", beard_col=(140, 98, 58), c1=(84, 74, 60), c2=(110, 84, 54), c3=OR, ruff=True, legs="breeches", boot=True, puff=False, hose=(80, 64, 52)),
    "felipe2": S(age=49, skin=SK[0], hair=(176, 152, 112), hat=("hat", (34, 32, 38)), torso="doublet", c1=(38, 36, 42), c2=(34, 32, 38), c3=(60, 56, 64), chain=True, ruff=True, beard="full", beard_col=(196, 176, 140), cloak=(36, 34, 40), cloak_len=.36, hose=(40, 38, 44), shoe=BLACK, belt=(60, 54, 56), eye=(84, 112, 138)),
    "felipe2_c": S(age=49, skin=SK[0], hair=(176, 152, 112), torso="doublet", c1=(38, 36, 42), c2=(34, 32, 38), c3=(60, 56, 64), chain=True, ruff=True, beard="full", beard_col=(196, 176, 140), hose=(40, 38, 44), shoe=BLACK, belt=(60, 54, 56), eye=(84, 112, 138)),
    "banquero": S(age=50, skin=SK[1], hair=(110, 100, 92), hat=("bonnet", (90, 34, 44)), torso="kaftan", legs="breeches", c1=(90, 34, 44), c2=(60, 44, 46), c3=(150, 110, 60), fur=(140, 110, 80), beard="full", puff=False, belly=.8, build=1.12, buttons=False, belt=None),
    "gascoigne": S(age=41, skin=SK[0], hair=(140, 96, 58), hat=("hat", (70, 56, 48), WHITE), c1=(66, 90, 78), c2=(54, 72, 64), c3=(214, 190, 130), ruff=True, beard="full", beard_col=(150, 104, 62), hose=(80, 70, 60), cloak=(62, 54, 52), cloak_len=.36, slash=True),
    "grabador": S(age=54, skin=SK[0], hair=(150, 142, 132), hat=("cap", (74, 84, 96)), torso="shirt", legs="breeches", c1=(230, 222, 200), c2=(96, 80, 62), beard="full", beard_col=(170, 160, 150), puff=False, belt=(120, 84, 56), hose=(150, 140, 120)),
    "tallador": S(age=28, skin=SK[1], hair=(90, 62, 42), style="curly", torso="shirt", legs="breeches", c1=(206, 190, 156), c2=(84, 92, 84), beard="stubble", puff=False, belt=(90, 64, 46), hose=(150, 140, 120)),
    "felipe5": S(age=21, skin=SK[0], hair=(150, 116, 76), style="long", torso="kaftan", legs="breeches", c1=(52, 74, 136), c2=(52, 64, 110), c3=(214, 176, 84), trim=GOLD, frogs=GOLD, collar=WHITE, sash=(80, 130, 200), beard=None, puff=False, belt=None, hose=(238, 232, 220), shoe=(150, 40, 40), drop=.34, cuff=(214, 176, 84)),
    "coronel04": S(age=46, skin=SK[1], hair=(214, 208, 196), style="bob", hat=("tricorn", (40, 38, 42), GOLD), torso="kaftan", legs="breeches", c1=(236, 230, 212), c2=(170, 44, 40), c3=(170, 44, 40), trim=GOLD, cuff=(170, 44, 40), collar=WHITE, sash=RED, beard=None, puff=False, belt=LEATHER, hose=(240, 236, 226), boot=True, drop=.32),
    "maestre00": S(age=54, skin=SK[1], hair=(130, 118, 106), style="long", hat=("hat", (74, 60, 50), RED), torso="buff", c1=(196, 164, 112), sl=(120, 60, 50), c2=(110, 80, 56), sash=RED, collar=WHITE, beard="goatee", legs="breeches", boot=True, puff=False, hose=(96, 76, 58)),
    "regente": S(sex="f", age=34, skin=SK[0], hair=(96, 66, 44), style="bun", torso="dress", c1=(44, 40, 48), c2=(44, 40, 48), collar=(230, 226, 220), puff=False, belt=None, chain=True, buttons=False),
    "general92": S(age=58, skin=SK[0], hair=(196, 190, 182), hat=("cap", (70, 80, 120)), torso="kaftan", legs="breeches", c1=(52, 60, 96), c2=(170, 50, 44), c3=GOLD, trim=GOLD, frogs=GOLD, sash=(176, 40, 60), beard="mustache", puff=False, boot=True, belt=LEATHER, drop=.22, hose=(170, 50, 44)),
    "obispo92": dict(CASTX["obispo"]),
    "guia": S(sex="f", age=36, skin=SK[1], hair=(70, 48, 36), style="bob", torso="shirt", legs="jeans", c1=(120, 50, 60), c2=(60, 58, 66), puff=False, shoe=(60, 50, 50), belt=(60, 48, 44), build=.95),
    "nieto": S(age=11, skin=SK[0], hair=(110, 78, 50), torso="shirt", legs="jeans", c1=(226, 170, 80), c2=(80, 98, 126), puff=False, sleeve="short", shoe=(230, 226, 216), belt=None, build=.86, tall=.74),
    "abuelo": S(age=70, skin=SK[1], hair=(214, 210, 204), torso="shirt", legs="jeans", c1=(96, 116, 92), c2=(110, 98, 80), beard="mustache", puff=False, shoe=(90, 70, 56), belt=(80, 60, 46)),
}
ER = {k: (1560, 1582) for k in N}
ER.update({"enrique_n": (1568, 1576), "alba68": (1560, 1582), "bobadilla": (1575, 1600), "hohenlohe": (1575, 1605), "emisario": (1570, 1605), "fraile": (1500, 1700), "hallador": (1575, 1600), "mauricio": (1590, 1620), "felipe2": (1565, 1598), "felipe2_c": (1565, 1598), "banquero": (1540, 1620), "gascoigne": (1565, 1600), "grabador": (1550, 1650), "tallador": (1550, 1650),
           "felipe5": (1700, 1725), "coronel04": (1700, 1740), "maestre00": (1660, 1704), "regente": (1885, 1905), "general92": (1880, 1905), "obispo92": (1880, 1905), "guia": (2000, 2100), "nieto": (2000, 2100), "abuelo": (2000, 2100)})
CASTX.update(N); KITX.update({"alba68": "estoque", "bobadilla": "estoque", "mauricio": "estoque", "nassau": "estoque", "enrique_n": "estoque", "maestre00": None})
KE = {"lan": (1495, 1560), "holc": (1560, 1610), "fla": (1555, 1625), "mot": (1565, 1605), "sit": (1575, 1600), "del": (1570, 1605), "ita": (1590, 1665), "val": (1590, 1665), "ale": (1590, 1665), "bor": (1590, 1665), "irl": (1590, 1665), "esp": (-500, -460), "h00": (1590, 1625), "inf92": (1880, 1905), "rec": (2000, 2100), "fr40": (1625, 1665), "lomb": (1520, 1550), "agot": (1625, 1700)}
_K0 = cast13.K12


def K12(kind, i=0):
    if kind not in KE or kind == "esp": return cast15.K12(kind, i)
    key = f"{kind}16_{i:02d}"
    if key in CASTX: return key
    r = random.Random(zlib.crc32(("v16" + key).encode())); sk = r.choice(SK[:3]); hr = r.choice(HR); bd = r.choice(["short", "full", "full", "goatee", "mustache", "stubble", None]); a, c = r.choice(SPC); q = dict(skin=sk, hair=hr, beard=bd, build=r.uniform(.96, 1.08), tall=r.uniform(.96, 1.04), age=r.randint(21, 50)); hs = r.choice([(90, 66, 52), (70, 66, 70), (120, 100, 74)]); w = None; fem = i % 2 == 1
    if kind == "lan": y = r.choice([((206, 166, 60), (150, 40, 38)), ((60, 90, 140), (226, 200, 120)), ((90, 130, 80), (226, 214, 180)), ((190, 90, 40), (70, 70, 84)), ((130, 60, 110), (226, 190, 80))]); sp, w = S(**q, hat=("beret", r.choice([(150, 40, 40), (60, 60, 70), (190, 150, 70)]), r.choice([WHITE, (230, 190, 80), RED])), torso=r.choice(["doublet", "doublet", "breast"]), c1=y[0], c2=y[1], c3=y[1], slash=True, hose=y[1], hose2=y[0]), r.choice(["pike", "pike", "halberd", "estoque"])
    elif kind == "holc": sp, w = S(**q, hat=("morion", DK, OR), torso="breast", steel=(90, 92, 102), c1=(56, 52, 58), c2=(56, 52, 58), c3=OR, sash=OR, boot=True, hose=(50, 48, 52)), "estoque"
    elif kind == "fla": sp = S(**dict(q, beard=None), sex="f", hat=("coif", (242, 238, 228)), torso="dress", c1=r.choice([(110, 50, 54), (60, 78, 92), (92, 84, 60), (54, 50, 60), (140, 98, 60)]), ruff=r.random() < .5, puff=False, belt=(230, 224, 206), buttons=False) if fem else S(**q, hat=r.choice([("hat", (50, 46, 50)), ("bonnet", (54, 48, 52)), ("cap", (96, 70, 56))]), torso=r.choice(["doublet", "kaftan"]), legs="breeches", c1=r.choice([(54, 50, 58), (92, 66, 50), (70, 84, 76), (110, 80, 54)]), c2=(66, 58, 56), c3=(150, 130, 100), ruff=r.random() < .6, puff=False, hose=(120, 112, 98), drop=.26)
    elif kind == "mot": sp, w = S(**dict(q, beard=r.choice(["full", "stubble", "full", "short"])), hat=r.choice([("morion", (140, 142, 150)), None, ("bonnet", (70, 50, 44)), ("celada", (130, 134, 144)), ("hat", (90, 70, 52))]), torso=r.choice(["rags", "breast", "rags"]), c1=r.choice([(150, 130, 98), (120, 84, 60), (206, 196, 172)]), c2=c, c3=a, legs=r.choice(["trunk", "breeches"]), hose=hs, dirt=True, puff=False, bandage=i % 5 == 0), r.choice(["estoque", "estoque", "halberd", "arquebus"])
    elif kind == "sit": sp, w = S(**dict(q, beard=r.choice(["full", "stubble", "full"])), hat=r.choice([("morion", (150, 152, 160)), ("bonnet", (60, 48, 46)), ("cap", (96, 72, 54)), ("hat", (80, 64, 50))]), torso=r.choice(["breast", "rags", "doublet"]), steel=(150, 152, 160), cross=RED, c1=mixd(a), c2=mixd(c), c3=(200, 178, 130), hose=mixd(hs), dirt=True, cloak=r.choice([None, (92, 74, 60), (74, 66, 66)]), cloak_len=.40), r.choice(["pike", "arquebus", "estoque", "musket"])
    elif kind == "del": sp = S(**dict(q, beard=r.choice(["full", "stubble"])), torso="rags", c1=r.choice([(150, 134, 104), (120, 104, 84), (104, 92, 80)]), c2=(96, 78, 60), legs="breeches", hose=sk, barefoot=i % 2 == 0, puff=False, belt=None, dirt=True, hat=None)
    elif kind in ("ita", "val", "ale", "bor", "irl"):
        P = {"ita": ((70, 104, 78), (206, 190, 150), WHITE), "val": ((74, 86, 120), (150, 130, 96), (230, 200, 90)), "ale": ((190, 146, 60), (60, 54, 58), (230, 200, 90)), "bor": ((130, 60, 44), (150, 120, 80), WHITE), "irl": ((96, 84, 56), (120, 100, 70), (90, 150, 90))}[kind]; sp, w = S(**dict(q, hair=(156, 84, 44) if kind == "irl" else hr), style=r.choice(["bob", "short", "long"]) if kind != "ale" else "short", hat=r.choice([("hat", (74, 60, 50), P[2]), ("morion", STEEL, P[2])]), torso=r.choice(["doublet", "buff"]) if kind != "val" else "breast", c1=P[0], sl=P[0], c2=P[1], c3=P[1], sash=RED, fur=WHITE if kind in ("ita", "bor") else None, collar=WHITE, legs="breeches", boot=i % 2 == 0, puff=False, hose=hs), r.choice(["pike", "musket", "arquebus"])
    elif kind == "h00": sp, w = S(**q, hat=r.choice([("hat", (84, 66, 52), OR), ("morion", (140, 142, 150), OR)]), torso=r.choice(["doublet", "buff"]), c1=r.choice([(110, 84, 56), (74, 84, 90), (150, 120, 80)]), c2=(100, 78, 58), c3=OR, sash=OR, collar=WHITE, legs="breeches", puff=False, hose=hs), "musket" if i % 3 else "pike"
    elif kind == "inf92": sp, w = S(**dict(q, beard=r.choice(["mustache", "mustache", None])), hat=("cap", (232, 226, 208)), torso="kaftan", legs="breeches", c1=(62, 72, 108), c2=(170, 54, 46), c3=(170, 54, 46), collar=(170, 54, 46), trim=(170, 54, 46), cuff=(170, 54, 46), puff=False, belt=LEATHER, drop=.22, hose=(170, 54, 46), boot=True), "arquebus"
    elif kind == "rec": sp = dict(CASTX[_K0(("pa", "ar", "ps", "mq")[i % 4], 30 + i)]); w = KITX[_K0(("pa", "ar", "ps", "mq")[i % 4], 30 + i)]
    elif kind == "fr40": k = _K0("fr43", i); sp, w = dict(CASTX[k]), KITX[k]
    elif kind == "lomb": sp, w = S(**q, hat=r.choice([("celada", STEEL), ("bonnet", (110, 40, 40), WHITE), ("celada", (158, 162, 172), RED)]), torso=r.choice(["breast", "doublet"]), cross=RED, c1=a, c2=c, c3=(226, 200, 140), slash=True, collar=WHITE, hose=hs), r.choice(["pike", "arquebus", "pike"])
    elif kind == "agot": sp, w = S(**dict(q, age=r.randint(28, 52), beard=r.choice(["goatee", "stubble", "full"])), style=r.choice(["bob", "long"]), hat=r.choice([("hat", (80, 64, 52)), None, ("morion", (140, 142, 148))]), torso=r.choice(["buff", "rags"]), c1=(170, 144, 104), sl=(110, 80, 66), c2=(100, 78, 60), sash=(150, 50, 46), legs="breeches", puff=False, hose=(96, 80, 66), dirt=True, bandage=i % 3 == 0), r.choice(["pike", "pike", "musket"])
    CASTX[key] = sp; KITX[key] = w; return key
def mixd(c): return tuple(int(v * .82 + 14) for v in c)


cast11.ERA.update(ER); cast11.ERA.update({k + "16": v for k, v in KE.items() if k != "esp"}); cast11.ERA.update({"es43": (1618, 1665), "hol": (1560, 1625), "vil": (1500, 1660), "mozo": (1500, 1660), "tbl": (0, 3000)})
for k in KE: cast12.KERA.setdefault(k, KE[k])
cast12.K12 = K12
