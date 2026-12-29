# -*- coding: utf-8 -*-
"""EP008 «Numancia» — shot table, QC stills, render and mux (V6.2 rig + v02 upgrades: 8 views, expressions,
diverse cast, scenery pass).
    python ep8.py list
    python ep8.py stills [P0]                 -> qc/ep8_<part>.jpg (3 frames per shot)
    python ep8.py render [--jobs N] [--part P0] [--force]
    python ep8.py mux [P0|all]               -> 11_EXPORT/EP008_<part>_v01.mp4
"""
import os, sys, json, math, subprocess
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image, ImageFilter
from stage import *
import cast_n, arms, scenery
from arms import kit
from ink import paper_grain_overlay
import polish as PL

EP = os.path.dirname(HERE); FPS = 30
TL = {d["line"]: d for d in json.load(open(os.path.join(EP, "02_VOICEOVER", "timings.json"), encoding="utf-8"))["lines"]}
TOTAL_VO = json.load(open(os.path.join(EP, "02_VOICEOVER", "timings.json"), encoding="utf-8"))["total"]
PARTS = json.load(open(os.path.join(EP, "02_VOICEOVER", "parts.json"), encoding="utf-8"))
MAPS = r"D:\claude\episodes\EP003_hispania_romana\maps"
SFX = r"D:\claude\episodes\EP001_pilot_constantinopla_1min\audio\sfx"
BUILD = os.path.join(HERE, "build"); os.makedirs(BUILD, exist_ok=True)


def L0(n): return TL[n]["start"]
def L1(n): return TL[n]["end"]
def wt(n, word, occ=1):
    d = TL[n]; txt = d["text"]; i = -1
    for _ in range(occ): i = txt.find(word, i + 1)
    if i < 0: raise KeyError((n, word))
    return d["voStart"] + (d["voEnd"] - d["voStart"]) * i / max(1, len(txt))


def mapimg(name, *ovs):
    def load():
        im = Image.open(os.path.join(MAPS, name + ".png")).convert("RGBA").resize((W, H), Image.LANCZOS)
        for o in ovs:
            im.alpha_composite(Image.open(os.path.join(MAPS, o + ".png")).convert("RGBA").resize((W, H), Image.LANCZOS))
        return im.convert("RGB")
    return b01.cache("map:" + name + "+" + "+".join(ovs), load)


def xfade(a, b, k):
    return a if k <= 0 else (b if k >= 1 else Image.blend(a, b, k))


R = lambda who, x, g, h, d=1, act="idle", sh="scutum", wp="pilum", **k: Hum(who, x, g, h, d, act, post=kit(sh, wp, h, d), keep_who=True, **k)
C = lambda who, x, g, h, d=1, act="idle", sh="caetra", wp="falcata", **k: Hum(who, x, g, h, d, act, post=kit(sh, wp, h, d), keep_who=True, **k)
N = lambda who, x, g, h, d=1, act="idle", **k: Hum(who, x, g, h, d, act, keep_who=True, **k)
CAST["rey"] = dict(sex="m", age=50, skin=SKIN[2], hair=(40, 30, 24), head="short", beard="full", dress="robe", cloth=(110, 40, 90), trim=(214, 170, 80),
                   cloak=(214, 170, 80), belt=(214, 170, 80), sleeve="long", shoe=(120, 80, 50), torque=True)


# =================================================================== P0 — gancho (lines 1–7)
def op_cartago(t, D):   # "Roma había vencido a Cartago."
    def bg(t):
        img = sky("dusk", t).convert("RGBA"); pen = Pen()
        ridge(pen, 640, 30, (120, 86, 90), seed=5)
        for k in range(12):   # burning city silhouette
            x = 200 + k * 140; hh = 120 + (k * 53) % 130
            pen.poly([(x, 760), (x + 120, 760), (x + 120, 760 - hh), (x + 60, 760 - hh - 40), (x, 760 - hh)], fill=(52, 34, 40), outline=None)
        pen.poly([(-50, 760), (W + 50, 760), (W + 50, H + 50), (-50, H + 50)], fill=(84, 60, 56), outline=None)
        for k in range(7): flame(pen, 300 + k * 230, 720 - (k % 3) * 60, 160 + (k % 3) * 50, t, seed=k)
        for k in range(5): smoke(pen, 340 + k * 300, 560, t, seed=k, col=(70, 56, 56), alpha=110, n=9, rise=60, size=50)
        img.alpha_composite(pen.result()); return img.convert("RGB")
    acts = [R("rom03", 520, 1000, 400, 1, view="back34", wp="eagle", sh=None), R("rom07", 760, 1010, 380, 1, view="back34", sh=None), R("rom11", 300, 1020, 390, 1, view="back34", sh=None)]
    return SCN(bg, acts, cam_=(1.08, 1.0, 0.5, 0.55), key="dusk",
               top=lambda pen, t, D: stamp(pen, 960, 140, ["146 antes de Cristo", "Cartago"], prog(t, 0.2, 0.8), size=54))(t, D)


def op_mare(t, D):   # "Dominaba el Mediterráneo,"
    a = mapimg("mediterraneo"); b = mapimg("mediterraneo", "med_hispania", "med_cartago", "med_grecia")
    img = xfade(a, b, ease_io(prog(t, 0.2, D * 0.8)))
    return cam(img, lerp(1.0, 1.12, ease_io(t / D)), 0.45, 0.55)


def op_legiones(t, D):   # "tenía las legiones más temidas del mundo"
    acts = [R(cast_n.ROMANS[i], 1700 - i * 150 + (i % 2) * 40, 960 + (i % 3) * 22, 360 + (i % 3) * 16, -1, "walk", per=0.95,
              wp="vexillum" if i == 2 else "pilum", phase=i * 0.27) for i in range(11)]
    return SCN("llanura", acts, cam_=(1.15, 1.05, 0.5, 0.7), key="day")(t, D)


def op_reyes(t, D):   # "y generales que habían derrotado a reyes."
    def under(pen, t, D):
        u = ease_out(prog(t, 0.3, 0.9)); cx, cy = 1000 + 60 * u, 1050 - 40 * (1 - u)
        pen.poly([(cx - 40, cy), (cx + 40, cy), (cx + 46, cy - 30), (cx + 24, cy - 14), (cx, cy - 40), (cx - 24, cy - 14), (cx - 46, cy - 30)], fill=(214, 170, 80), outline=OUT, w=3)
    acts = [Hum("consul", 700, 1050, 480, 1, "idle", view="front34", post=kit(None, "gladius", 480, 1, ang=150), keep_who=True, brow="focused"),
            N("rey", 1180, 1050, 440, -1, "kneel", brow="sad", mouth="frown", eyes="half")]
    return SCN("llanura", acts, under=under, cam_=(1.05, 1.12, 0.5, 0.72), key="day")(t, D)


def op_cerro(t, D):   # "Y, sin embargo, durante veinte años no pudo con una pequeña ciudad en lo alto de un cerro, en lo que hoy es la provincia de Soria."
    cut = wt(3, "en lo que hoy") - L0(3)
    if t < cut:
        img = cam(BG["numancia"](t), lerp(1.0, 1.35, ease_io(t / cut)), 0.5, 0.42)
        pen = Pen(); stamp(pen, 960, 150, ["20 años"], prog(t, wt(3, "veinte") - L0(3) - 0.2, wt(3, "veinte") - L0(3) + 0.4), size=70)
        return comp(img, pen)
    u = t - cut; img = mapimg("iberia_clean", "ov_numancia")
    img = cam(img, lerp(1.2, 1.9, ease_io(prog(u, 0, D - cut))), 0.52, 0.30)
    pen = Pen(); stamp(pen, 960, 980, ["Soria"], prog(u, 0.3, 0.8), size=56)
    return comp(img, pen)


def op_pocos(t, D):   # "Sus habitantes no tenían grandes ejércitos ni enormes murallas de piedra."
    acts = [C("guerrero", 520, 620, 300, 1, view="front34", wp="spear"), C(cast_n.NUM_M[0], 820, 624, 290, 1, view="front34", wp="spear"),
            N(cast_n.NUM_F[0], 1150, 626, 280, -1, view="front34", brow="worried"), C(cast_n.NUM_M[2], 1420, 622, 295, -1, view="front34")]
    return SCN("muralla", acts, cam_=(1.45, 1.55, 0.5, 0.4), key="day")(t, D)


def op_consules(t, D):   # "Pero derrotaron a cónsul tras cónsul, humillaron a Roma ante el mundo y obligaron al Senado a enviar a su mejor general."
    c1 = wt(5, "humillaron") - L0(5); c2 = wt(5, "obligaron") - L0(5); c3 = wt(5, "a su mejor") - L0(5)
    if t < c1:   # three consuls in a row, each falls back defeated
        seq = ["nobilior", "pompeyo", "mancino"]; k = min(2, int(t / (c1 / 3))); u = t - k * c1 / 3
        acts = [Hum(seq[k], 900, 1000, 420, -1, "walk", per=1.3, stride=0.22, brow="sad", mouth="frown", keep_who=True, pose=dict(tilt=14)),
                C(cast_n.NUM_M[3], 1500, 1004, 380, -1, "idle", view="front34", wp="spear", mouth="smile")]
        img = SCN("llanura_dusk", acts, cam_=(1.1, 1.1, 0.5, 0.7), key="dusk")(u, c1 / 3)
        pen = Pen(); stamp(pen, 300, 150, [["153 a. C.", "143 a. C.", "137 a. C."][k].replace(" a. C.", " antes de Cristo")], prog(u, 0.05, 0.4), size=44)
        return comp(img, pen)
    if t < c3:
        acts = [Hum(n, 340 + i * 330, 1000, 420 + (i % 2) * 20, 1 if i < 2 else -1, "talk" if i % 2 else "worried", view="front34", keep_who=True)
                for i, n in enumerate(("senador1", "senador2", "senador3", "graco_padre", "polibio"))]
        return SCN("senado", acts, cam_=(1.0, 1.06, 0.5, 0.6), key="interior")(t - c1, c3 - c1)
    acts = [Hum("escipion", 620, 1010, 520, 1, "idle", view="front34", brow="focused", mouth="line", keep_who=True)] + \
           [R(cast_n.ROMANS[12 + i], 250 + i * 700, 990, 400, 1 if i == 0 else -1, "idle", view="front34") for i in range(2)]
    return SCN("campamento", acts, cam_=(1.25, 1.12, 0.36, 0.55), key="day",
               top=lambda pen, t, D: stamp(pen, 620, 150, ["Escipión Emiliano"], prog(t, 0.3, 0.8), size=52))(t - c3, D - c3)


def op_titulo(t, D):   # "Esa ciudad se llamaba Numancia."
    img = cam(BG["numancia_dusk"](t), lerp(1.15, 1.0, ease_io(t / D)), 0.5, 0.45)
    pen = Pen(); u = prog(t, 0.6, 1.4)
    if u > 0:
        s = 0.8 + 0.2 * back_out(u); a = int(255 * clamp(u * 2))
        pen.text((960, 200), "NUMANCIA", F("BOOKOSB.TTF", 150 * s), fill=(250, 238, 210), alpha=a)
        pen.text((960, 300), "133 antes de Cristo", F("BOOKOSBI.TTF", 44 * s), fill=(240, 226, 196), alpha=a)
    return comp(img, pen)


def op_resistir(t, D):   # "Y hoy vamos a contar por qué Roma tardó veinte años en vencerla, y por qué su nombre todavía significa resistir hasta el final."
    acts = [C("retogenes", 900, 640, 420, 1, view="front34", wp="spear", brow="focused", mouth="line"),
            C(cast_n.NUM_M[4], 520, 630, 320, 1, view="front34", wp="spear"), N("numantina", 1320, 632, 330, -1, view="front34", brow="focused")]
    def top(pen, t, D):
        k = wt(7, "resistir") - L0(7)
        stamp(pen, 960, 960, ["resistir hasta el final"], prog(t, k - 0.2, k + 0.4), size=60)
    return SCN("muralla_dusk", acts, top=top, cam_=(1.35, 1.7, 0.47, 0.36), key="dusk")(t, D)


def SUB(fn, off, name):
    """the remainder of a multi-beat shot function, starting `off` seconds into it, as its own cut"""
    D_full = {}
    def f(t, D): return fn(t + off, D + off)
    f.__name__ = name; return f


SHOTS = [  # (end time, fn, (mood, atmosphere))
    (L1(1), op_cartago, ("warm", "embers")),
    (wt(2, "tenía las legiones") - 0.1, op_mare, ("paper", None)),
    (wt(2, "y generales") - 0.1, op_legiones, ("day", "dust")),
    (L1(2), op_reyes, ("day", None)),
    (L1(3), op_cerro, ("day", None)),
    (L1(4), op_pocos, ("day", None)),
    (wt(5, "humillaron") - 0.12, op_consules, ("day", None)),
    (wt(5, "a su mejor") - 0.12, SUB(op_consules, wt(5, "humillaron") - 0.12 - L0(5), "op_senado"), ("hall", None)),
    (L1(5), SUB(op_consules, wt(5, "a su mejor") - 0.12 - L0(5), "op_escipion"), ("day", None)),
    (L1(6), op_titulo, ("warm", None)),
    (L1(7), op_resistir, ("warm", "embers")),
]


import meme8, shots8
P0_GAGS = {   # light meme beats in the hook (the elephant-free opening stays mostly epic)
    "op_cartago": [("sfx", 0.2, "synth:fire:2.4", 0.35)],
    "op_legiones": [("sfx", wt(2, "tenía las legiones"), "synth:steps:2.4", 0.3)],
    "op_reyes": [("punch", wt(2, "reyes"), 0.06), ("sfx", wt(2, "reyes") + 0.3, "file:clank", 0.25)],
    "op_cerro": [("punch", wt(3, "veinte"), 0.07)],
    "op_pocos": [("b", 980, 300, "¿Nosotros?", L0(4) + 0.6, L1(4), "l")],
    "op_consules": [("s", "stars", 900, 380, L0(5) + 0.3, wt(5, "humillaron") - 0.12), ("sfx", L0(5) + 0.2, "file:boing", 0.25)],
    "op_senado": [("s", "anger", 700, 420, wt(5, "humillaron"), wt(5, "a su mejor") - 0.12), ("b", 1100, 420, "¡Que vaya\nel mejor!", wt(5, "obligaron"), wt(5, "a su mejor") - 0.12, "l")],
    "op_escipion": [("sun", 620, 500, wt(5, "a su mejor"), L1(5)), ("punch", wt(5, "a su mejor"), 0.08)],
    "op_titulo": [("punch", L0(6) + 0.6, 0.1), ("shake", L0(6) + 0.6, 0.4, 10)],
    "op_resistir": [("punch", wt(7, "resistir"), 0.07)],
}
SHOTS = [tuple(x[:3]) + (P0_GAGS.get(x[1].__name__, []),) if len(x) == 3 else tuple(x) for x in SHOTS] + [tuple(x) for x in shots8.SHOTS]


def _wrap(fn, look, seed, gags=(), start=0.0):
    mood, atm = look
    def f(t, D):
        img = fn(t, D)
        if mood in ("day", "warm", "night", "candle"):   # "hall" = bright interior: no scenery pass
            m_ = mood
            if mood == "warm":
                top = img.crop((0, 0, W, 120)).resize((1, 1), Image.BILINEAR).getpixel((0, 0))
                m_ = "warm" if (sum(top) / 3 < 140 and top[1] - top[2] > 8 and top[0] > top[1]) else "day"
            img = scenery.enhance(img, t, m_, atm, seed)
        if atm:
            pen = Pen()
            if atm == "embers": PL.motes(pen, t, 30, (300, 300, W, 1080), (255, 200, 130), seed=5, rise=55)
            if atm == "dust": PL.motes(pen, t, 22, (0, 0, W, 1080), (255, 236, 200), seed=7, rise=10, alpha=90)
            img = comp(img, pen)
        img = PL.grade(img, {"day": "day", "warm": "warm", "paper": "paper", "night": "night", "candle": "candle", "hall": "day"}.get(mood, "day"))
        return meme8.apply(img, gags, t, start) if gags else img
    return f


SC = []; t0 = 0.0
for i, (end, fn, look, gags) in enumerate(SHOTS):
    f0, f1 = round(t0 * FPS), round(end * FPS)
    part = next((p["id"] for p in PARTS if p["start"] - 0.05 <= t0 < p["end"] - 0.05), PARTS[-1]["id"])
    if hasattr(fn, "start"): fn.start = f0 / FPS
    SC.append(dict(id="S%03d" % (i + 1), f0=f0, f1=f1, start=f0 / FPS, D=(f1 - f0) / FPS, part=part, fn=_wrap(fn, look, i + 3, gags, f0 / FPS), name=fn.__name__,
                   look=look, gags=gags)); t0 = end
TOTAL = SC[-1]["start"] + SC[-1]["D"]


def frame(s, t): return s["fn"](t, s["D"])


def render_scene(sid):
    s = next(x for x in SC if x["id"] == sid); out = os.path.join(BUILD, f"{sid}.mp4"); n = s["f1"] - s["f0"]
    if b01.seg_ok(out, n) and "--force" not in sys.argv: return out
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", out],
                         stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(paper_grain_overlay(frame(s, i / FPS), 5, 0.03).tobytes())
    p.stdin.close(); p.wait(); return out


def stills(part):
    rows = []
    for s in [x for x in SC if part in ("all", x["part"])]:
        ims = [frame(s, u * s["D"]).resize((480, 270), Image.LANCZOS) for u in (0.12, 0.5, 0.88)]
        row = Image.new("RGB", (1440, 270)); [row.paste(im, (i * 480, 0)) for i, im in enumerate(ims)]; rows.append(row)
        print("still", s["id"], s["name"], round(s["start"], 1), round(s["D"], 2), flush=True)
    sheet = Image.new("RGB", (1440, 270 * len(rows)))
    for k, r in enumerate(rows): sheet.paste(r, (0, k * 270))
    sheet.save(os.path.join(HERE, "qc", f"ep8_{part}.jpg"), quality=88)


def mux_all():
    import audio8
    lst = os.path.join(BUILD, "segs_all.txt")
    with open(lst, "w") as f:
        for s in SC: f.write(f"file '{s['id']}.mp4'\n")
    wav = os.path.join(BUILD, "mix_all.wav"); audio8.build(wav, SC, TOTAL)
    out = os.path.join(EP, "11_EXPORT", "EP008_numancia_v01.mp4"); tmp = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", "acompressor=threshold=0.25:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.8:level=false",
                    "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-shortest", tmp], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-c", "copy", "-movflags", "+faststart", out], check=True)
    os.remove(tmp); print("done", out, round(TOTAL, 2))


def mux(part):
    if part == "all": return mux_all()
    sel = [s for s in SC if part in ("all", s["part"])]
    lst = os.path.join(BUILD, f"segs_{part}.txt")
    with open(lst, "w") as f:
        for s in sel: f.write(f"file '{s['id']}.mp4'\n")
    a0, a1 = sel[0]["start"], sel[-1]["start"] + sel[-1]["D"]
    voice = os.path.join(EP, "02_VOICEOVER", "voice.wav")
    boom = os.path.join(SFX, "boom.wav"); whoosh = os.path.join(SFX, "whoosh.wav")
    out = os.path.join(EP, "11_EXPORT", f"EP008_{part}_v01.mp4")
    tt = next(s for s in sel if s["name"] == "op_titulo")["start"] - a0 + 0.6 if any(s["name"] == "op_titulo" for s in sel) else 1.0
    fc = (f"[1:a]atrim={a0:.3f}:{a1:.3f},asetpts=N/SR/TB,aformat=sample_rates=48000:channel_layouts=stereo[v];"
          f"[2:a]adelay={int(tt * 1000)}|{int(tt * 1000)},volume=-8dB,aformat=sample_rates=48000:channel_layouts=stereo[b];"
          f"[3:a]volume=-14dB,aformat=sample_rates=48000:channel_layouts=stereo[w];"
          f"[v][b][w]amix=inputs=3:normalize=0:duration=first,acompressor=threshold=0.25:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.8:level=false[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", voice, "-i", boom, "-i", whoosh, "-filter_complex", fc,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out], check=True)
    print("done", out)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "list"
    if mode == "list":
        for s in SC: print(s["id"], s["part"], s["name"], round(s["start"], 2), round(s["D"], 2))
    elif mode == "stills":
        stills(sys.argv[2] if len(sys.argv) > 2 else "P0")
    elif mode == "render":
        part = sys.argv[sys.argv.index("--part") + 1] if "--part" in sys.argv else "all"
        jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 6
        ids = [s["id"] for s in sorted(SC, key=lambda s: -(s["f1"] - s["f0"])) if part in ("all", s["part"])]
        for s in SC: s["fn"](0.0, 1.0)   # warm plate cache once
        with Pool(jobs) as pool: pool.map(render_scene, ids, chunksize=1)
    elif mode == "mux":
        mux(sys.argv[2] if len(sys.argv) > 2 else "P0")
