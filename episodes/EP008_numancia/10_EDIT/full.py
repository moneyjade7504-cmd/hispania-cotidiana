# -*- coding: utf-8 -*-
"""EP007 full episode: BATCH_01 (b01.py) + shots_a/b/c, batches of 20 scenes, QC stills, render, audio.
    python full.py list
    python full.py stills BATCH        (e.g. 2 -> qc/full/B02_*.png + contact sheets)
    python full.py render [--jobs N] [--only SC0021,...] [--force] [--batch 2]
"""
import os, sys, json, math, subprocess, wave
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
import b01
from b01 import FPS, W, H, Pen, comp, PL, paper_grain_overlay
import polish

PARTS = []
for mod in ("shots_a", "shots_b", "shots_c"):
    try:
        m = __import__(mod); PARTS += m.SHOTS
    except ModuleNotFoundError as e:
        if e.name != mod: raise

import scenery
UPGRADE = os.environ.get("EP7_V", "2") != "1"   # v02 look (scenery pass + turnaround actors); EP7_V=1 = original

def _wrap(fn, look, seed=0):
    mood, atm = look
    def f(t, D):
        img = fn(t, D)
        if UPGRADE:
            m_ = mood
            if mood == "warm":   # warm light is used indoors and outdoors: sky at the top = outdoors
                top = img.crop((0, 0, W, 120)).resize((1, 1), Image.BILINEAR).getpixel((0, 0))
                lum = sum(top) / 3; warm_wall = top[1] - top[2] > 8 and top[0] > top[1]   # brick/adobe wall (r>g>b) vs dusk sky (b>g)
                m_ = "warm" if (lum < 140 and warm_wall) else "day"
            img = scenery.enhance(img, t, m_, atm, seed)
        if atm:
            pen = Pen()
            if atm == "fog": PL.motes(pen, t, 20, (0, 300, W, 1080), (200, 210, 255), seed=3, alpha=80)
            if atm == "embers": PL.motes(pen, t, 30, (500, 300, W, 1080), (255, 200, 130), seed=5, rise=55)
            if atm == "dust": PL.motes(pen, t, 22, (0, 0, W, 1080), (255, 236, 200), seed=7, rise=10, alpha=90)
            img = comp(img, pen)
        return PL.grade(img, mood)
    return f

FUN = dict(b01.FUN)
CUTS = list(b01.CUTS)
IDS = list(b01.IDS)
VO_END = b01.TL[max(b01.TL)]["voEnd"] + 1.2
for i, (end, fn, look) in enumerate(PARTS):
    sid = "SC%04d" % (len(IDS) + 1)
    IDS.append(sid); CUTS.append(min(end, VO_END)); FUN[sid] = _wrap(fn, look, seed=i + 11)
if PARTS and len(PARTS) and CUTS[-1] < VO_END - 0.05 and "shots_c" in sys.modules:
    CUTS[-1] = VO_END
SC = []
for i, sid in enumerate(IDS):
    f0, f1 = round(CUTS[i] * FPS), round(CUTS[i + 1] * FPS)
    SC.append(dict(id=sid, f0=f0, f1=f1, start=f0 / FPS, D=(f1 - f0) / FPS, batch=i // 20 + 1))
TOTAL = SC[-1]["f1"] / FPS
BUILD = os.path.join(HERE, "build_full_v02" if UPGRADE else "build_full"); QC = os.path.join(HERE, "qc", "full")

# fade to black at the very end
_last = IDS[-1]; _lf = FUN[_last]
def _ending(t, D, f=_lf):
    img = f(t, D); k = b01.prog(t, D - 1.0, D)
    return Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), b01.ease_io(k)) if k > 0 else img
if "shots_c" in sys.modules: FUN[_last] = _ending

def render_scene(s):
    out = os.path.join(BUILD, f"{s['id']}.mp4")
    if "--only" in sys.argv and s["id"] not in sys.argv[sys.argv.index("--only") + 1].split(","): return out
    if "--batch" in sys.argv and str(s["batch"]) not in sys.argv[sys.argv.index("--batch") + 1].split(","): return out
    src = os.path.join(b01.BUILD, f"{s['id']}.mp4")
    n = s["f1"] - s["f0"]
    if s["batch"] == 1 and not UPGRADE and b01.seg_ok(src, n) and "--force" not in sys.argv:   # reuse the approved batch-1 renders
        if not b01.seg_ok(out, n):
            import shutil; shutil.copyfile(src, out)
        return out
    if b01.seg_ok(out, n) and "--force" not in sys.argv: return out
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                          "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", out], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(paper_grain_overlay(FUN[s["id"]](i / FPS, s["D"]), 5, 0.03).tobytes())
    p.stdin.close(); p.wait(); return out

def stills(batch):
    os.makedirs(QC, exist_ok=True)
    sel = [s for s in SC if s["batch"] == batch]
    rows = []
    for s in sel:
        ims = [FUN[s["id"]](u * s["D"], s["D"]).resize((480, 270), Image.LANCZOS) for u in (0.1, 0.5, 0.9)]
        row = Image.new("RGB", (1440, 270)); [row.paste(im, (i * 480, 0)) for i, im in enumerate(ims)]
        rows.append(row); print("still", s["id"], round(s["start"], 1), round(s["D"], 2), flush=True)
    for g in range(0, len(rows), 5):
        sheet = Image.new("RGB", (1440, 270 * len(rows[g:g + 5])))
        for k, r in enumerate(rows[g:g + 5]): sheet.paste(r, (0, k * 270))
        sheet.save(os.path.join(QC, f"B{batch:02d}_{g // 5 + 1}.png"))

def main():
    os.makedirs(BUILD, exist_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else "list"
    if mode == "list":
        for s in SC: print(s["id"], s["batch"], round(s["start"], 2), round(s["D"], 2), FUN[s["id"]].__name__ if hasattr(FUN[s["id"]], "__name__") else "")
        print("total", TOTAL, "scenes", len(SC)); return
    if mode == "stills":
        stills(int(sys.argv[2])); return
    if mode == "grid":   # one mid frame per scene, 5x4 grid per batch (fast QC overview)
        os.makedirs(QC, exist_ok=True)
        for b in [int(x) for x in sys.argv[2].split(",")]:
            sel = [s for s in SC if s["batch"] == b]
            sheet = Image.new("RGB", (5 * 384, 4 * 216))
            for i, s in enumerate(sel):
                im = FUN[s["id"]](s["D"] * 0.55, s["D"]).resize((384, 216), Image.LANCZOS)
                sheet.paste(im, ((i % 5) * 384, (i // 5) * 216))
            sheet.save(os.path.join(QC, f"grid_B{b:02d}.png")); print("grid", b, flush=True)
        return
    if mode == "render":
        for s in SC: FUN[s["id"]](0.0, 1.0) if s["batch"] > 1 else None   # warm plate cache once
        jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 7
        with Pool(jobs) as pool:
            pool.map(render_scene, sorted(SC, key=lambda s: -(s["f1"] - s["f0"])), chunksize=1)
        return
    if mode == "final":
        import audio_full
        lst = os.path.join(BUILD, "segs.txt")
        with open(lst, "w") as f:
            for s in SC: f.write(f"file '{s['id']}.mp4'\n")
        wav = os.path.join(BUILD, "mix_raw.wav"); audio_full.build(wav, SC, TOTAL)
        out = os.path.join(b01.EP, "11_EXPORT", "EP007_castilla_1200_v02.mp4" if UPGRADE else "EP007_castilla_1200_v01.mp4")
        tmp = out + ".tmp.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-af", "acompressor=threshold=0.25:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.8:level=false",
                        "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-shortest", tmp], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-c", "copy", "-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1",
                        "-movflags", "+faststart", out], check=True)
        os.remove(tmp); print("done", out, f"{TOTAL:.2f}s")

if __name__ == "__main__":
    main()
