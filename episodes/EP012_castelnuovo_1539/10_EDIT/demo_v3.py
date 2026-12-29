"""Demo of the v3 upgrades: 8-direction locomotion + turning, time-of-day plates + matching light, landscape kinds, outfits."""
import sys, subprocess; sys.path.insert(0, '.')
from stage import SCN
from acts import Hum
import outfits, arms
FPS, OUT = 24, "qc/demo_v3.mp4"
def soldier(key, x, g, h, route, t0=0.0):
    sh, wp = outfits.KIT[key]
    return Hum(key, x, g, h, 1, "go", route=route, t0=t0, horizon=560, post=(lambda pen, o, t, s=sh, w=wp: arms.kit(s, w, h, 1)(pen, o, t)))
cast_r = [outfits.make("hastatus", i) for i in range(3)] + [outfits.make("signifer", 0)]
A = SCN("land_valle_1@golden", key="golden", actors=[
    Hum("guerrero", 260, 860, 330, 1, "go", route=[(260, 860), (900, 860), (980, 1010), (520, 1030)], horizon=560, stop_act="talk"),
    *[soldier(k, 1100 + i * 120, 760, 220, [(1100 - i * 120, 760), (2400 - i * 120, 760)], t0=0) for i, k in enumerate(reversed(cast_r))],
    Hum(outfits.make("pastor", 1), 1600, 980, 360, -1, "turn", turn=[(0.5, 180), (2.5, 90), (4.5, -45)]),
], cam_=(1.0, 1.06, 0.5, 0.6))
slinger = outfits.make("hondero", 0)
B = SCN("numancia@bluehour", key="bluehour", actors=[
    Hum("numantina", 700, 1060, 420, 1, "go", route=[(700, 1060), (900, 820), (960, 720)], horizon=600),
    Hum(slinger, 1500, 1000, 380, -1, "idle", view="front34", post=lambda pen, o, t: arms.kit(None, "sling", 380, -1)(pen, o, t)),
], cam_=(1.04, 1.0, 0.5, 0.55))
segs = [(A, 5.5), (B, 4.5)]
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", OUT], stdin=subprocess.PIPE)
for fn, D in segs:
    for i in range(int(D * FPS)):
        ff.stdin.write(fn(i / FPS, D).convert("RGB").tobytes())
ff.stdin.close(); ff.wait(); print("ok", OUT)
