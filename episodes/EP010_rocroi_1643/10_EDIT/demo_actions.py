"""Script-driven action demo (v4): what scriptact suggests for two lines, acted out."""
import sys, subprocess; sys.path.insert(0, '.')
from stage import SCN
from acts import Hum
import outfits, scriptact
L1 = "Los romanos lanzaron sus pilos y cargaron, pero los numantinos resistieron y lucharon cuerpo a cuerpo."
L2 = "De noche, los numantinos, agotados por el hambre, lloraban a sus muertos mientras un centinela vigilaba."
for L in (L1, L2): print(scriptact.plan_line(L))
rom = [outfits.make("hastatus", i) for i in range(3)]; num = [outfits.make("guerrero_c", i) for i in range(3)]
A = SCN("land_meseta_2@morning", key="morning", actors=[
    Hum(rom[0], 260, 900, 340, 1, "throw", weapon="pilum", once=True, per=1.6),
    Hum(rom[1], 140, 840, 300, 1, "throw", weapon="pilum", once=True, per=1.6, t0=0.25),
    Hum(rom[2], 80, 960, 360, 1, "charge", weapon="pilum", route=[(80, 960), (980, 960)], t0=1.6),
    Hum(num[0], 1500, 900, 350, -1, "block", shield="caetra", weapon="falcata"),
    Hum(num[1], 1300, 980, 370, -1, "strike", weapon="falcata", t0=2.4),
    Hum(outfits.make("hondero", 0), 1700, 820, 290, -1, "sling"),
], cam_=(1.0, 1.08, 0.5, 0.6))
B = SCN("numancia@night", key="night", actors=[
    Hum(num[2], 760, 1000, 380, 1, "weak", view="front34"),
    Hum(outfits.make("mujer", 2), 1060, 1010, 360, -1, "mourn", view="side"),
    Hum(outfits.make("lancero", 1), 1560, 940, 330, -1, "look_far", view="front34"),
], cam_=(1.06, 1.0, 0.5, 0.6))
FPS = 24
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "qc/demo_actions.mp4"], stdin=subprocess.PIPE)
for fn, D in ((A, 6.5), (B, 5.0)):
    for i in range(int(D * FPS)): ff.stdin.write(fn(i / FPS, D).convert("RGB").tobytes())
ff.stdin.close(); ff.wait(); print("ok")
