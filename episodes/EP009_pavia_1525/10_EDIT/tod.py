# -*- coding: utf-8 -*-
"""Time of day v1 — every exterior plate in 11 lights, with the plate (not only the sky) graded.

Modes: dawn, morning, day, noon, golden, sunset, bluehour, night, overcast, storm, fog
  sky_tod(mode, t)            sky gradient + sun/moon disk with glow + tinted drifting clouds + stars / rain
  grade_plate(rgba, mode)     colour-grades a day-painted RGBA plate for that light (keeps alpha)
  register(BG)                for every exterior BG entry made by stage.over_sky(...): adds BG["<name>@<mode>"]
Characters: civil.LIGHTS gains the same keys, so SCN(..., key="golden") lights actors to match.
Use:  SCN("llanura@sunset", actors, key="sunset")   or   tod.bg("numancia", "bluehour")
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ink import Pen, W, H, mix

MODES = {
    #            sky top          sky bottom        sun/moon (x, y, r, col)              plate tint (mult, gain, lift, sat)          clouds
    "dawn":     dict(top=(64, 74, 122), bot=(248, 184, 150), sun=(0.18, 0.60, 46, (255, 214, 170)), mult=(236, 200, 196), gain=0.86, lift=(18, 8, 18), sat=0.85, cloud=(244, 180, 170), stars=40),
    "morning":  dict(top=(150, 192, 216), bot=(248, 234, 204), sun=(0.22, 0.24, 40, (255, 246, 214)), mult=(255, 246, 228), gain=1.0, lift=(4, 4, 0), sat=1.0, cloud=(252, 246, 232)),
    "day":      dict(top=(168, 200, 206), bot=(232, 226, 200), sun=None, mult=(255, 255, 255), gain=1.0, lift=(0, 0, 0), sat=1.0, cloud=(250, 244, 230)),
    "noon":     dict(top=(110, 170, 214), bot=(214, 230, 236), sun=(0.55, 0.07, 36, (255, 252, 236)), mult=(255, 255, 250), gain=1.04, lift=(0, 0, 4), sat=1.08, cloud=(255, 255, 255)),
    "golden":   dict(top=(186, 168, 150), bot=(255, 208, 140), sun=(0.84, 0.44, 64, (255, 224, 150)), mult=(255, 214, 160), gain=0.98, lift=(12, 4, 0), sat=1.05, cloud=(255, 214, 160), rays=True),
    "sunset":   dict(top=(72, 62, 112), bot=(250, 138, 80), sun=(0.76, 0.58, 58, (255, 170, 90)), mult=(232, 150, 116), gain=0.82, lift=(20, 6, 10), sat=0.95, cloud=(240, 130, 110), rays=True),
    "bluehour": dict(top=(28, 38, 88), bot=(126, 112, 164), sun=None, mult=(126, 136, 196), gain=0.62, lift=(8, 10, 26), sat=0.7, cloud=(120, 110, 160), stars=120),
    "night":    dict(top=(10, 16, 36), bot=(36, 48, 84), moon=(0.78, 0.17, 40, (246, 236, 206)), mult=(92, 108, 160), gain=0.56, lift=(8, 10, 24), sat=0.55, cloud=(60, 70, 100), stars=220),
    "overcast": dict(top=(168, 174, 180), bot=(208, 208, 204), sun=None, mult=(226, 228, 230), gain=0.9, lift=(6, 6, 8), sat=0.62, cloud=(186, 188, 192), heavy=True),
    "storm":    dict(top=(64, 70, 82), bot=(128, 132, 138), sun=None, mult=(170, 176, 190), gain=0.66, lift=(4, 6, 10), sat=0.5, cloud=(90, 94, 104), heavy=True, rain=True),
    "fog":      dict(top=(206, 210, 212), bot=(222, 224, 222), sun=(0.3, 0.3, 50, (250, 246, 232)), mult=(236, 236, 234), gain=0.95, lift=(30, 30, 30), sat=0.55, cloud=(230, 232, 232), fog=True),
}
LIGHT_KEYS = {
    "morning":  dict(dir=(0.75, -0.55), shadow=(140, 116, 110), sa=0.36, rim=(255, 236, 196), ra=0.50, tint=((240, 220, 190), 0.06)),
    "noon":     dict(dir=(-0.10, -0.99), shadow=(130, 104, 94), sa=0.42, rim=(255, 252, 236), ra=0.30, tint=None),
    "golden":   dict(dir=(-0.90, -0.30), shadow=(120, 84, 80), sa=0.46, rim=(255, 200, 120), ra=0.75, tint=((240, 170, 100), 0.12)),
    "sunset":   dict(dir=(-0.85, -0.25), shadow=(100, 64, 84), sa=0.50, rim=(255, 150, 90), ra=0.80, tint=((220, 110, 80), 0.18)),
    "bluehour": dict(dir=(0.5, -0.8), shadow=(44, 48, 96), sa=0.55, rim=(150, 165, 240), ra=0.50, tint=((60, 70, 140), 0.46)),
    "overcast": dict(dir=(0.0, -1.0), shadow=(120, 116, 116), sa=0.22, rim=(236, 236, 236), ra=0.18, tint=((190, 192, 196), 0.10)),
    "storm":    dict(dir=(0.3, -0.9), shadow=(60, 64, 82), sa=0.45, rim=(200, 210, 230), ra=0.30, tint=((80, 86, 104), 0.34)),
    "fog":      dict(dir=(0.0, -1.0), shadow=(170, 170, 170), sa=0.16, rim=(250, 250, 250), ra=0.12, tint=((226, 228, 228), 0.22)),
}


def _install_lights():
    import civil
    for k, v in LIGHT_KEYS.items(): civil.LIGHTS[k] = v
    if "night" in civil.LIGHTS:   # night actors must sit inside the darker graded plates
        civil.LIGHTS["night"] = dict(civil.LIGHTS["night"], tint=((44, 54, 110), 0.48), sa=0.58)
    civil.LIGHTS.setdefault("dawn", civil.LIGHTS.get("dawn")); civil.LIGHTS.setdefault("night", civil.LIGHTS.get("night"))
_install_lights()


def _grad(top, bot, k=1.25):
    a = np.linspace(0, 1, H)[:, None] ** k
    arr = np.array(top)[None, None, :] * (1 - a[..., None]) + np.array(bot)[None, None, :] * a[..., None]
    return np.repeat(arr, W, axis=1)


def _glow(arr, x, y, r, col, k=1.0):
    yy, xx = np.ogrid[0:H, 0:W]; d = np.sqrt((xx - x) ** 2 + (yy - y) ** 2)
    g = np.clip(1 - d / (r * 9), 0, 1) ** 2.2 * 0.55 * k
    arr += (np.array(col)[None, None, :] - arr) * g[..., None]
    return arr


def sky_tod(mode, t=0.0, seed=4):
    M = MODES[mode]; arr = _grad(M["top"], M["bot"])
    body = M.get("sun") or M.get("moon")
    if body: arr = _glow(arr, body[0] * W, body[1] * H, body[2] * (0.45 if M.get("moon") else 1.0), body[3], 1.3 if M.get("rays") else (0.5 if M.get("moon") else 1.0))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); pen = Pen(); r = random.Random(seed)
    if M.get("stars"):
        for i in range(M["stars"]):
            x = r.uniform(0, W); y = r.uniform(0, 600) ** 1.0; tw = 0.6 + 0.4 * math.sin(t * 2 + i)
            pen.ellipse(x, y, r.uniform(1, 2.4), r.uniform(1, 2.4), fill=(255, 250, 230, int(200 * tw)), outline=None, w=0)
    if body:
        bx, by, br, bc = body[0] * W, body[1] * H, body[2], body[3]
        pen.ellipse(bx, by, br, br, fill=bc + (255,), outline=None, w=0)
        if M.get("moon"):   # crescent: cut with the sky colour exactly at the moon's height
            sky_c = tuple(int(c) for c in np.clip(arr[int(min(H - 1, by)), int(min(W - 1, bx + br * 0.4))], 0, 255))
            pen.ellipse(bx + br * 0.38, by - br * 0.12, br * 0.86, br * 0.86, fill=sky_c + (255,), outline=None, w=0)
    if M.get("rays") and body:
        for i in range(9):
            a = math.pi * (0.9 + 0.12 * i) + math.sin(t * 0.2) * 0.02
            pen.poly([(bx, by), (bx + math.cos(a - 0.03) * 1600, by + math.sin(a - 0.03) * 1600), (bx + math.cos(a + 0.03) * 1600, by + math.sin(a + 0.03) * 1600)],
                     fill=body[3] + (16,), outline=None)
    ccol = M["cloud"]; n = 9 if M.get("heavy") else 4
    for i in range(n):   # tinted clouds drifting
        s = r.uniform(40, 90) * (1.6 if M.get("heavy") else 1.0); y = r.uniform(70, 360)
        x = (r.uniform(0, W + 400) + t * r.uniform(6, 14)) % (W + 400) - 200
        for dx, dy, rr in ((0, 0, 1.0), (0.9, 0.15, 0.75), (-0.9, 0.2, 0.7), (0.4, -0.35, 0.7), (-0.4, -0.3, 0.6)):
            pen.ellipse(x + dx * s, y + dy * s, rr * s * 1.3, rr * s * 0.7, fill=ccol + (190 if not M.get("heavy") else 235,), outline=None, w=0)
        pen.ellipse(x, y + s * 0.35, s * 1.6, s * 0.18, fill=tuple(int(c * 0.82) for c in ccol) + (120,), outline=None, w=0)   # shaded underside
    out = img.convert("RGBA"); out.alpha_composite(pen.result()); return out.convert("RGB")


def grade_plate(img, mode):
    M = MODES[mode]
    if mode == "day": return img
    a = np.asarray(img.convert("RGBA")).astype(np.float32); rgb = a[..., :3]
    lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    rgb = lum[..., None] + (rgb - lum[..., None]) * M["sat"]
    rgb = rgb * (np.array(M["mult"], np.float32) / 255.0) * M["gain"] + np.array(M["lift"], np.float32)
    if M.get("fog"):   # far things (higher up the frame) fade more into the fog
        yy = np.linspace(1, 0, a.shape[0], dtype=np.float32)[:, None, None]
        rgb = rgb + (np.array((226, 228, 228), np.float32) - rgb) * (0.25 + 0.45 * yy)
    a[..., :3] = np.clip(rgb, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


_GRADED = {}


def bg_fn(plate_name, fn, mode):
    from b01 import plate
    def f(t):
        key = (plate_name, mode)
        if key not in _GRADED: _GRADED[key] = grade_plate(plate(plate_name, fn), mode)
        img = sky_tod(mode, t).convert("RGBA"); img.alpha_composite(_GRADED[key]); out = img.convert("RGB")
        if MODES[mode].get("rain"): out = rain(out, t)
        if MODES[mode].get("fog"): out = fog_bands(out, t)
        return out
    return f


def rain(img, t, n=260, seed=9):
    pen = Pen(); r = random.Random(seed)
    for i in range(n):
        x = (r.uniform(0, W) + t * 220) % W; y = (r.uniform(0, H) + t * r.uniform(900, 1300)) % H
        pen.line([(x, y), (x - 10, y + 34)], (200, 210, 225, 120), 1.6)
    out = img.convert("RGBA"); out.alpha_composite(pen.result()); return out.convert("RGB")


def fog_bands(img, t, seed=3):
    pen = Pen(); r = random.Random(seed)
    for i in range(7):
        y = r.uniform(520, 1000); x = (r.uniform(0, W) + t * r.uniform(8, 20)) % (W + 800) - 400
        pen.ellipse(x, y, r.uniform(500, 900), r.uniform(50, 110), fill=(236, 238, 238, 70), outline=None, w=0)
    out = img.convert("RGBA"); out.alpha_composite(pen.result()); return out.convert("RGB")


def register(BG):
    """adds BG['<name>@<mode>'] for every exterior entry created by stage.over_sky (they carry .plate)"""
    n = 0
    for name, f in list(BG.items()):
        info = getattr(f, "plate", None)
        if not info or "@" in name: continue
        for mode in MODES:
            BG[f"{name}@{mode}"] = bg_fn(info[0], info[1], mode); n += 1
    return n


def bg(name, mode):
    from stage import BG
    return BG[f"{name}@{mode}"]
