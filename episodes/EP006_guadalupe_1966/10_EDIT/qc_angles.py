import sys; sys.path.insert(0, ".")
from guadalupe import *
import polish as PL
from castgen import GROUPS, pick
L = ((60, 70, 130), 0.28)
def base(t=1.0, crowd=True):
    img = Image.new("RGB", (W, H)); pen = Pen(); night_sky(pen, t, horizon=900); atrio_ground(pen, 840)
    basilica(pen, 960, 840, 0.86, "night", 1.0)
    PL.fog(pen, t, 860, alpha=30)
    if crowd: crowd_back(pen, t, 900, 16, 0.7, seed=3, light=L, candles=0.4)
    return img, pen
def scene(mode, t=1.0):
    PL.set_light("night"); PL.FINISH["pro"] = mode != "plain"
    img, pen = base(t, mode not in ("ots",))
    cast = [("abuela_g", 560, 560, dict(mouth="smile_open", sparkle=1, tears=0.6, brow_shape="sad", turn=0.35)),
            (pick("campesino", 3), 860, 600, dict(mouth="grin", turn=0.0)),
            ("jd", 1100, 430, dict(mouth="smile_open", sparkle=1, emote="sparkle", turn=-0.3)),
            (pick("mujer60", 6), 1380, 580, dict(mouth="X", smile=0.7, eyes="happy", turn=-0.45))]
    if mode == "ots":
        crowd_back(pen, t, 900, 16, 0.7, seed=3, light=L, candles=0.4)
        PL.over_shoulder(pen, "abuela_g", "left", 1500, L); PL.over_shoulder(pen, "papa", "right", 1600, L)
    elif mode == "back":
        for i, (w, x) in enumerate((("abuela_g", 700), ("papa", 960), ("mama", 1220))): PL.draw_pro(pen, w, PL.walk2(t, 4, i), x, 1080, 600, L, view="back")
    else:
        for who, x, h, e in cast: PL.draw_pro(pen, who, PL.alive(t, x / 300, **e), x, 1080, h, L)
    PL.motes(pen, t, 30, (0, 300, W, 1080))
    img = composite(img, pen.result()); img = PL.grade(img, "night")
    cams = {"plain": dict(size="wide"), "pro": dict(size="wide"), "back": dict(size="full", focus=(0.5, 0.6)), "ots": dict(size="wide"),
            "low": dict(size="full", angle="low", focus=(0.5, 0.45)), "high": dict(size="wide", angle="high"), "dutch": dict(size="medium", angle="dutch", focus=(0.3, 0.55), amount=1.4),
            "close": dict(size="close", focus=(560 / W, 580 / H)), "worm": dict(size="full", angle="worm", focus=(0.5, 0.45), amount=1.3)}
    return PL.camera(img, t, 4, **cams[mode])
modes = ["plain", "pro", "back", "ots", "low", "high", "dutch", "close", "worm"]
names = ["style C cu", "pro (moi)", "sau lung", "qua vai", "goc thap", "goc cao", "nghieng (dutch)", "can canh cam xuc", "goc sat dat"]
sh = Image.new("RGB", (1920, 1080))
from ink import label, font
for i, m in enumerate(modes):
    im = scene(m).resize((640, 360), Image.LANCZOS); p = Pen((640, 360)); p.text((320, 24), names[i], font("georgiab.ttf", 22), fill=(255, 250, 236), stroke=2, stroke_fill=(20, 20, 30))
    im = composite(im, p.result()); sh.paste(im, ((i % 3) * 640, (i // 3) * 360))
PL.FINISH["pro"] = True
sh.save("qc/demo_goc_may.png"); print("ok")
