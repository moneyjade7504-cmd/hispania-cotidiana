# -*- coding: utf-8 -*-
"""v15 cast of EP015: Marco in four ages, his instructor and fellow recruits (AD 120), the trades of Vegetius, the Republic, circus, Galba, today"""
import random, zlib
from fig3 import S, STEEL, STEEL_D, BRONZE, GOLD, WHITE, BLACK, RED, LEATHER
from act3 import CASTX, KITX, SHX
import cast11, cast12, cast14
from cast12 import SK, HR
from cast14 import CAL, TUN, SAG, CEN, OFI
MS = dict(skin=(226, 178, 134), hair=(74, 48, 32), style="curly"); BAR = dict(CAL, caligae=False, shoe=(150, 110, 74)); BF = dict(BAR, belt=(206, 176, 120))
N = {
    "marco": S(age=18, torso="tunic", c1=(158, 122, 80), c2=(110, 86, 60), drop=.22, **MS, **BF),
    "marco_f": S(age=18, torso="tunic", c1=(158, 122, 80), c2=(110, 86, 60), drop=.22, cloak=(110, 92, 70), cloak_len=.36, **MS, **BF),
    "marco_r": S(age=18, torso="tunic", c1=(228, 216, 188), **MS, **CAL),
    "marco_g": S(age=18, torso="tunic", c1=(228, 216, 188), hat=("cap", (134, 92, 60)), **MS, **CAL),
    "marco_s": S(age=18, torso="bare", c2=(214, 200, 172), c1=(214, 200, 172), **MS, **CAL),
    "marco_l": S(age=19, hat=("gallic", STEEL, None, RED), torso="segmentata", c1=(176, 44, 40), vaina="gladius", apron=True, **MS, **CAL),
    "marco_c": S(age=19, torso="segmentata", c1=(176, 44, 40), vaina="gladius", apron=True, **MS, **CAL),
    "marco_v": S(age=43, skin=(214, 164, 122), hair=(96, 74, 58), style="curly", beard="full", hat=("gallic", (184, 188, 196), None, RED), torso="segmentata", c1=(176, 44, 40), vaina="gladius", apron=True, scar=True, phal=True, build=1.08, **CAL),
    "marco_vc": S(age=43, skin=(214, 164, 122), hair=(96, 74, 58), style="curly", beard="full", torso="tunic", c1=(214, 200, 172), cloak=(150, 60, 50), cloak_len=.42, scar=True, build=1.08, **CAL),
    "instructor": S(age=46, skin=SK[2], hair=(70, 56, 46), beard="full", hat=("gallic", STEEL, "trans", RED), c1=(176, 44, 40), scar=True, build=1.12, tall=1.03, **CEN),
    "instructor_c": S(age=46, skin=SK[2], hair=(70, 56, 46), beard="full", c1=(176, 44, 40), scar=True, build=1.12, tall=1.03, **CEN),
    "legado": S(age=44, skin=SK[0], hair=(84, 64, 48), beard="full", gcol=(196, 160, 90), c1=WHITE, cloak=(130, 40, 60), cloak_trim=GOLD, cloak_len=.48, **OFI),
    "escriba": S(age=38, skin=SK[0], hair=(90, 66, 48), beard="short", torso="tunic", c1=(206, 190, 156), cloak=(96, 84, 72), cloak_len=.36, **CAL),
    "herrero": S(age=36, skin=SK[2], hair=(50, 38, 32), beard="full", torso="bare", c1=(112, 74, 46), c2=(112, 74, 46), build=1.18, dirt=True, **BAR),
    "carpintero": S(age=40, skin=SK[1], hair=(110, 78, 52), beard="short", torso="tunic", c1=(176, 140, 90), build=1.08, **BAR),
    "carnicero": S(age=42, skin=SK[0], hair=(70, 50, 38), beard="stubble", torso="tunic", c1=(206, 180, 160), build=1.2, belly=.5, **BAR),
    "cazador": S(age=30, skin=SK[2], hair=(84, 60, 42), beard="short", hat=("cap", (110, 84, 56)), torso="tunic", c1=(96, 112, 72), cloak=(120, 92, 62), cloak_len=.36, **BAR),
    "pescador": S(age=34, skin=SK[2], hair=(60, 46, 38), hat=("sun", (206, 176, 110)), torso="tunic", c1=(96, 130, 144), build=.92, **BAR),
    "pajarero": S(age=26, skin=SK[0], hair=(150, 108, 66), hat=("cap", (150, 60, 50)), torso="tunic", c1=(140, 150, 90), build=.88, **BAR),
    "pastelero": S(age=44, skin=SK[0], hair=(90, 66, 48), torso="tunic", c1=(240, 232, 214), belly=1.0, build=1.14, **BAR),
    "tejedor": S(age=30, skin=SK[0], hair=(120, 84, 56), style="bob", torso="tunic", c1=(150, 100, 130), build=.86, **BAR),
    "urbano": S(age=19, skin=(240, 206, 176), hair=(150, 108, 66), style="curly", torso="toga", c1=(240, 226, 210), c2=WHITE, trim=(190, 90, 120), puff=False, sleeve="short", legs="bare", belt=None, shoe=(170, 70, 60), build=.90),
    "madre15": S(sex="f", age=42, skin=SK[1], hair=(80, 60, 46), style="bun", torso="dress", c1=(120, 104, 70), puff=False, belt=(206, 180, 130), buttons=False),
    "padre15": S(age=46, skin=SK[2], hair=(96, 76, 60), beard="full", torso="tunic", c1=(134, 104, 74), drop=.24, hat=("sun", (206, 176, 110)), **BAR),
    "mario": S(age=50, skin=SK[1], hair=(120, 110, 100), gcol=(170, 174, 184), c1=(170, 40, 38), cloak=(160, 36, 36), cloak_len=.48, scar=True, build=1.1, **OFI),
    "josefo_p": S(age=30, skin=SK[2], hair=(46, 34, 28), style="curly", beard="full", torso="tunic", c1=(190, 170, 130), drop=.24, dirt=True, **BAR),
    "galba": S(age=71, skin=SK[1], hair=(206, 202, 196), gcol=(196, 160, 90), c1=WHITE, cloak=(120, 36, 70), cloak_trim=GOLD, cloak_len=.50, **OFI),
    "emperador4": S(age=40, skin=SK[0], hair=(120, 84, 54), style="bob", hat=("diadem",), torso="tunic", c1=(226, 206, 160), c2=(110, 50, 90), clavi=(170, 120, 50), trim=GOLD, drop=.27, legs="bracae", puff=False, sleeve="long", cloak=(110, 40, 84), cloak_trim=GOLD, cloak_len=.52, belt=GOLD, shoe=(150, 44, 44)),
    "murmillo": S(age=28, skin=SK[2], hair=(60, 44, 34), hat=("corinthian", BRONZE, (40, 84, 110)), torso="bare", c1=(170, 40, 38), c2=(170, 40, 38), build=1.16, vamb=BRONZE, greaves=True, **CAL),
    "tracio": S(age=26, skin=SK[1], hair=(60, 44, 34), hat=("corinthian", (176, 180, 188), RED), torso="bare", c1=(206, 170, 80), c2=(206, 170, 80), build=1.06, vamb=STEEL, greaves=True, **CAL),
    "arqueologa": S(sex="f", age=34, skin=SK[0], hair=(120, 78, 50), style="long", hat=("sun", (226, 206, 160)), torso="shirt", c1=(120, 140, 110), c2=(110, 100, 84), legs="jeans", puff=False, boot=True, shoe=(110, 80, 54)),
    "arqueologo": S(age=50, skin=SK[1], hair=(120, 112, 104), beard="short", hat=("sun", (206, 180, 130)), torso="shirt", c1=(206, 190, 160), c2=(84, 96, 120), legs="jeans", puff=False, boot=True, shoe=(110, 80, 54)),
    "host": dict(CASTX["host"]), "amiga": dict(CASTX["amiga"]), "amigo": dict(CASTX["amigo"])}
for k in ("host", "amiga", "amigo"): N[k]["c1"] = {"host": (122, 52, 50), "amiga": (66, 104, 116), "amigo": (170, 134, 72)}[k]
A120 = (98, 140); HOY = (2000, 2100); EMP = (50, 420); ER = {k: A120 for k in N}
ER.update({"marco_v": (138, 150), "marco_vc": (138, 150), "mario": (-110, -86), "josefo_p": (66, 70), "galba": (60, 69), "emperador4": (330, 460)})
ER.update({k: EMP for k in ("urbano", "murmillo", "tracio", "madre15", "padre15", "herrero", "carpintero", "carnicero", "cazador", "pescador", "pajarero", "pastelero", "tejedor")}); ER.update({k: HOY for k in ("host", "amiga", "amigo", "arqueologa", "arqueologo")})
CASTX.update(N); KITX.update({"instructor": "vitis", "instructor_c": "vitis", "marco_l": "pilum", "marco_v": "pilum"}); SHX.update({"marco_l": "s120", "marco_v": "s120", "murmillo": "murm", "tracio": "tracio"})
KE = {"rec": A120, "recg": A120, "recp": A120, "recs": A120, "l120": (98, 150), "c120": A120, "sg120": A120, "cam": A120, "lgm": (-112, -62), "rep": (-220, -105), "ene": (-200, 150), "prov": A120}
PROV = [((176, 60, 50), None, "bare"), ((62, 92, 78), None, "bracae"), ((226, 206, 160), ("cap", (150, 50, 44)), "bare"), ((120, 84, 120), None, "bare"), ((104, 84, 64), None, "bracae"), ((214, 190, 120), ("turban", (236, 228, 208)), "bare")]
_K0 = cast14.K12


def K12(kind, i=0):
    """EP015 kinds; anything else falls back to the earlier dealers"""
    if kind not in KE: return _K0(kind, i)
    key = f"{kind}_{i:02d}"
    if key in CASTX: return key
    r = random.Random(zlib.crc32(("v15" + key).encode())); sk = r.choice(SK[:3] + [(206, 156, 112)]); hr = r.choice(HR + [(150, 104, 60)]); w = sh = None; tu = r.choice([(228, 216, 188), (206, 188, 150), (190, 170, 134), (214, 200, 172)])
    q = dict(skin=sk, hair=hr, style=r.choice(["short", "curly", "short"]), beard=None, build=r.uniform(.92, 1.06), tall=r.uniform(.95, 1.04), age=r.randint(18, 22))
    if kind == "rec": sp = S(**q, torso="tunic", c1=tu, **CAL)
    elif kind == "recg": sp = S(**q, hat=("cap", r.choice([(134, 92, 60), (110, 76, 52), (150, 110, 74)])), torso="tunic", c1=tu, **CAL)
    elif kind == "recp": sp = S(**q, torso="tunic", c1=tu, **CAL); w, sh = "madera", "mimbre"
    elif kind == "recs": sp = S(**q, torso="bare", c1=tu, c2=tu, **CAL)
    elif kind in ("l120", "c120"):
        q.update(beard=r.choice([None, "full", "short", "stubble"]), age=r.randint(22, 42)); c_ = kind == "c120"
        sp = S(**q, hat=("gallic", r.choice([STEEL, (186, 190, 198)]), "trans" if c_ else None, RED), torso="hamata" if c_ or i % 3 == 2 else "segmentata", c1=(176, 44, 40), vaina="gladius", apron=True, **CAL); sp["phal"] = c_; w, sh = ("vitis", None) if c_ else (("pilum", "gladius")[i % 2], "s120")
    elif kind == "sg120": sp = S(**q, hat=("wolf", (150, 112, 74)), torso="hamata", c1=(176, 44, 40), vaina="gladius", **CAL); w = ("signum", "vexil", "aquila")[i % 3]
    elif kind == "cam":
        fem = i % 3 == 1; q.update(age=r.randint(20, 50), beard=None if fem else r.choice(["short", "full", None])); q["style"] = "bun" if fem else q["style"]
        sp = S(**q, sex="f" if fem else "m", hat=None if fem or i % 2 else ("sun", (206, 176, 110)), torso="dress" if fem else "tunic", c1=r.choice([(158, 122, 80), (134, 104, 74), (120, 112, 80), (170, 134, 96)]), drop=.24, **(dict(puff=False, belt=LEATHER, buttons=False) if fem else BAR))
    elif kind == "prov": c1, hat_, leg_ = PROV[i % 6]; q["skin"] = [SK[1], (236, 196, 162), SK[2], SK[0], (236, 196, 162), (170, 116, 78)][i % 6]; sp = S(**q, hat=hat_, torso="tunic", c1=c1, c2=(110, 92, 70), **dict(BAR, legs=leg_))
    elif kind == "lgm": q["age"] = r.randint(20, 40); sp = S(**q, hat=("monte", BRONZE, "cola", r.choice([RED, (60, 46, 44)])), torso="hamata", c1=r.choice([(176, 52, 44), (190, 160, 120)]), vaina="gladius", **CAL); w, sh = "pilum", ("s54", "s54b")[i % 2]
    elif kind == "rep": sp = S(**q, torso="toga" if i % 3 == 0 else "tunic", c1=r.choice([(232, 224, 204), (214, 200, 172), (196, 176, 140)]), drop=.23, **dict(BAR, belt=None if i % 3 == 0 else LEATHER))
    elif kind == "ene": q.update(beard="full", age=r.randint(22, 44), style="bob"); sp = S(**q, torso="sayo", c1=r.choice([(96, 92, 70), (110, 76, 60), (80, 92, 100)]), c2=(96, 80, 64), legs="bracae", puff=False, belt=LEATHER, shoe=(104, 76, 52)); w, sh = ("framea", "spatha")[i % 2], ("t2", "g3")[i % 2]
    CASTX[key] = sp; KITX[key] = w; SHX[key] = sh; return key


cast11.ERA.update(ER); cast11.ERA.update(KE)
for k in KE: cast12.KERA.setdefault(k, KE[k])
cast12.K12 = K12; cast14.K12 = K12
