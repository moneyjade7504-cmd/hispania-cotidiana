import sys, time; sys.path.insert(0, ".")
from guadalupe import *
from people import draw_people
import polish as PL
def scene(pro, t=1.0):
    img = Image.new("RGB", (W, H)); pen = Pen(); night_sky(pen, t, horizon=900); atrio_ground(pen, 860)
    basilica(pen, 960, 860, 0.8, "night", 1.0)
    if pro:
        PL.fog(pen, t, 870, alpha=40); 
    L = ((60, 70, 130), 0.28)
    PL.set_light("night")
    f = PL.draw_pro if pro else (lambda p, w, P, x, g, h, l=None: draw_people(p, w, P, x, g, h, "C", l))
    E = dict(abuela_g=dict(mouth="smile_open", eyes="open", sparkle=1, tears=0.7, brow_shape="sad"),
             jd=dict(mouth="smile_open", sparkle=1, emote="sparkle"), maria=dict(mouth="awe", brow_shape="raised", sparkle=1, emote="heart"),
             mama=dict(mouth="X", smile=0.7, eyes="happy"), papa=dict(mouth="grin", brows=0.4))
    for who, x, h in (("abuela_g", 420, 560), ("papa", 760, 600), ("jd", 1060, 420), ("maria", 1300, 410), ("mama", 1600, 580)):
        P = pose(t=t, smile=0.5); 
        if pro: P.update(E[who])
        f(pen, who, P, x, 1060, h, L)
    if pro:
        for x in (300, 1500): veladora(pen, x, 1060, 1.4, t)
        PL.motes(pen, t, 40, (0, 300, W, 1080)); PL.bokeh(pen, t, 5, y=(1040, 1120), alpha=30)
    img = composite(img, pen.result())
    return PL.grade(img, "night") if pro else img
t0 = time.time(); a = scene(False); b = scene(True); print("time", time.time() - t0)
sh = Image.new("RGB", (1920, 2160)); sh.paste(a, (0, 0)); sh.paste(b, (0, 1080)); sh.resize((1440, 1620)).save("qc/compare_v1_v2.png")
