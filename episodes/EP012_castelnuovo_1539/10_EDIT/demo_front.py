"""v6 demo: characters facing the camera — address, present, nod, wave, point, portrait, and a 3/4 -> front turn."""
import sys, os, subprocess; sys.path.insert(0, ".")
from PIL import Image
from stage import SCN
from acts import Hum
import cast25, polish as PL, scenery
import ep9   # registers turista etc.
from ink import W, H
FPS = 24
shots = [
    (3.0, SCN("sala", [Hum("francisco", 960, 1060, 620, 1, "address")], key="interior",
              img_fx=lambda im, t, D: PL.camera(im, t, D, "extreme_close", PL.face_focus(960, 1060, 620, "extreme_close"), "push"))),
    (2.6, SCN("campo_imp", [Hum("pescara", 960, 1060, 620, 1, "point_cam")], img_fx=lambda im, t, D: PL.camera(im, t, D, "close", PL.face_focus(960, 1060, 620, "close"), "crash_zoom", amount=0.25))),
    (2.6, SCN("sala", [Hum("carlos", 700, 1040, 560, 1, "nod"), Hum("margarita", 1240, 1040, 540, -1, "present", talk=True)], key="interior",
              img_fx=lambda im, t, D: PL.camera(im, t, D, "full", (0.5, 0.45), "drift"))),
    (3.0, SCN("parque_abierto", [Hum(cast25.make("arcabucero", 900 + i), 360 + i * 300, 1000 + (i % 2) * 20, 440, 1, "portrait", view="front",
                                     weapon="arquebus") for i in range(5)], img_fx=lambda im, t, D: PL.camera(im, t, D, "wide", (0.5, 0.5), "pan_r"))),
    (2.6, SCN("lujanes", [Hum("turista", 960, 1040, 560, 1, "wave_cam")], img_fx=lambda im, t, D: PL.camera(im, t, D, "medium", PL.face_focus(960, 1040, 560, "medium"), "push"))),
    (3.0, SCN("murallas_pv", [Hum("leyva", 960, 1040, 600, 1, "turn", turn=[(0.0, 0), (0.9, 90)], stop_act="idle")],
              img_fx=lambda im, t, D: PL.camera(im, t, D, "close", PL.face_focus(960, 1040, 600, "close"), "push"))),
]
out = "qc/demo_front.mp4"
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
sheet = []
for D, fn in shots:
    for i in range(int(D * FPS)):
        t = i / FPS; im = PL.grade(scenery.enhance(fn(t, D), t, "day", None, 3), "day")
        p.stdin.write(im.tobytes())
        if i == int(D * FPS * 0.6): sheet.append(im.resize((640, 360)))
p.stdin.close(); p.wait()
s = Image.new("RGB", (1920, 720))
for k, im in enumerate(sheet): s.paste(im, ((k % 3) * 640, (k // 3) * 360))
s.save("qc/demo_front.jpg"); print(out)
