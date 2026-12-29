# -*- coding: utf-8 -*-
"""EP006 visual upgrade: lit characters (cel shadow + rim light + outer contour), lively motion helpers,
atmosphere (motes, fog, bokeh) and a per-shot colour grade (bloom + vignette)."""
import math, random
import numpy as np
from PIL import Image, ImageChops, ImageFilter
from ink import Pen, SS, W, H, INK, lerp, clamp, mix, smooth
from people import draw_people
from navidad import pose

# ---------------------------------------------------------------- scene light (set by each shot)
LIGHTS = {
    "night":  dict(dir=(-0.55, -0.83), shadow=(60, 60, 130), sa=0.55, rim=(160, 185, 255), ra=0.8),
    "candle": dict(dir=(0.45, 0.89), shadow=(90, 60, 80), sa=0.5, rim=(255, 196, 110), ra=0.95),
    "warm":   dict(dir=(-0.6, -0.8), shadow=(120, 80, 70), sa=0.45, rim=(255, 214, 150), ra=0.65),
    "day":    dict(dir=(-0.6, -0.8), shadow=(150, 110, 100), sa=0.42, rim=(255, 246, 220), ra=0.55),
    "paper":  dict(dir=(-0.6, -0.8), shadow=(160, 120, 100), sa=0.38, rim=(255, 250, 236), ra=0.45),
}
SCENE = {"key": LIGHTS["paper"]}
def set_light(name, **over):
    d = dict(LIGHTS[name]); d.update(over); SCENE["key"] = d


def _shift(a, dx, dy):
    return ImageChops.offset(a, int(round(dx)), int(round(dy)))

FINISH = {"pro": True}   # set FINISH["pro"] = False to use the plain (old) style C everywhere

def draw_pro(pen, who, P, x, ground, height, light=None, key=None, view="front", finish=None):
    """draw_people (or draw_back for view="back") + volume: cel shadow on the side away from the light,
    rim light on the lit edge, thick outer contour. finish=False -> plain style C."""
    key = key or SCENE["key"]
    fn = draw_back if view == "back" else (lambda pn, *a: draw_people(pn, *a[:5], "C", a[5]))
    if not (FINISH["pro"] if finish is None else finish):
        return fn(pen, who, P, x, ground, height, light)
    sub = Pen(); out = fn(sub, who, P, x, ground, height, light)
    lay = sub.img; bb = lay.getbbox()
    if not bb: return out
    pad = int(height * SS * 0.03) + 6
    box = (max(0, bb[0] - pad), max(0, bb[1] - pad), min(lay.width, bb[2] + pad), min(lay.height, bb[3] + pad))
    c = lay.crop(box); A = c.getchannel("A")
    hs = height * SS; Lx, Ly = key["dir"]
    # shadow band (away from the light)
    D = hs * 0.075
    away = _shift(A, Lx * D, Ly * D)
    sm = ImageChops.multiply(A, ImageChops.invert(away)).filter(ImageFilter.GaussianBlur(hs * 0.004 + 0.5))
    sm = ImageChops.multiply(sm, A).point(lambda v: int(v * key["sa"]))
    shade_col = Image.new("RGB", c.size, key["shadow"])
    rgb = c.convert("RGB")
    rgb = Image.composite(ImageChops.multiply(rgb, shade_col.point(lambda v: min(255, v + 40))), rgb, sm)
    # rim light (towards the light)
    dr = hs * 0.016
    tow = _shift(A, -Lx * dr, -Ly * dr)
    rm = ImageChops.multiply(A, ImageChops.invert(tow)).point(lambda v: int(v * key["ra"]))
    rgb = Image.composite(ImageChops.screen(rgb, Image.new("RGB", c.size, key["rim"])), rgb, rm)
    lit = rgb.convert("RGBA"); lit.putalpha(A)
    # thick outer contour (sticker-like line weight)
    ro = max(2.0, hs * 0.0042)
    outer = A
    for i in range(8):
        a = i / 8 * 2 * math.pi
        outer = ImageChops.lighter(outer, _shift(A, math.cos(a) * ro, math.sin(a) * ro))
    ink = Image.new("RGBA", c.size, INK + (255,)); ink.putalpha(outer)
    ink.alpha_composite(lit)
    pen.img.alpha_composite(ink, (box[0], box[1]))
    return out


# ---------------------------------------------------------------- lively motion
def alive(t_, seed=0.0, **k):
    t = t_; k.pop("t", None)
    """idle life: smooth blink (half-lid frames), eye saccades, breathing, micro head tilt"""
    per = 3.1 + (seed * 0.37) % 1.4; ph = (t + seed * 1.7) % per
    eyes = "closed" if 0.05 < ph < 0.13 else ("half" if ph < 0.05 or 0.13 <= ph < 0.18 else "open")
    sac = int((t + seed) / 1.3); rnd = random.Random(int(seed * 100) + sac)
    gaze = (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.3, 0.2))
    br = math.sin(t * 2.2 + seed)
    p = pose(eyes=eyes, gaze=gaze, bob=1.2 + br * 1.2, tilt=math.sin(t * 0.9 + seed) * 2.2, t=t)
    p.update(k)
    if k.get("eyes") in ("closed", "happy"): p["eyes"] = k["eyes"]
    return p

def walk2(t_, speed=4.2, phase=0.0, arms=True, **k):
    t = t_; k.pop("t", None)
    """walk with counter-swinging arms, head bob and a little lag tilt"""
    ph = t * speed + phase; a = math.sin(ph)
    p = alive(t, phase, legL=(18 * a, 8 + 16 * max(0, -a)), legR=(-18 * a, 8 + 16 * max(0, a)), bob=abs(math.cos(ph)) * 5,
              tilt=math.cos(ph) * 2.5, lean=2)
    if arms:
        p["armL"] = (12 - 16 * a, 14 + 10 * max(0, a), "open"); p["armR"] = (12 + 16 * a, 14 + 10 * max(0, -a), "open")
    p.update(k); return p

def pop(u):  # squash-and-stretch scale for an appearing element
    from ink import back_out
    return back_out(clamp(u), 2.2)


# ---------------------------------------------------------------- atmosphere
def motes(pen, t, n=30, area=(0, 0, W, 1080), col=(255, 226, 160), seed=1, size=(1.5, 4.0), rise=30, alpha=150):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = area
    for i in range(n):
        bx, by = rnd.uniform(x0, x1), rnd.uniform(y0, y1); sp = rnd.uniform(0.4, 1.0); r = rnd.uniform(*size)
        y = y0 + ((by - y0 - t * rise * sp) % (y1 - y0)); x = bx + math.sin(t * 0.8 * sp + i) * 18
        a = int(alpha * (0.4 + 0.6 * max(0, math.sin(t * 2.0 * sp + i * 1.7))))
        if a > 8:
            pen.ellipse(x, y, r * 2.4, r * 2.4, fill=col + (a // 4,), outline=None, w=0)
            pen.ellipse(x, y, r, r, fill=col + (a,), outline=None, w=0)

def fog(pen, t, y, col=(170, 180, 220), alpha=34, n=7, seed=2, h=90):
    rnd = random.Random(seed)
    for i in range(n):
        x = (rnd.uniform(-300, W + 300) + t * rnd.uniform(10, 26)) % (W + 600) - 300
        pen.ellipse(x, y + rnd.uniform(-h * 0.4, h * 0.4), rnd.uniform(260, 480), h, fill=col + (alpha,), outline=None, w=0)

def bokeh(pen, t, n=8, seed=3, col=(255, 200, 120), y=(700, 1080), r=(40, 90), drift=12, alpha=40):
    """out-of-focus foreground lights"""
    rnd = random.Random(seed)
    for i in range(n):
        x = (rnd.uniform(-100, W + 100) + t * drift * rnd.uniform(0.6, 1.4)) % (W + 200) - 100
        yy = rnd.uniform(*y); rr = rnd.uniform(*r) * (1 + 0.04 * math.sin(t * 2 + i))
        pen.ellipse(x, yy, rr, rr, fill=col + (alpha,), outline=None, w=0)
        pen.ellipse(x, yy, rr * 0.8, rr * 0.8, fill=col + (alpha // 2,), outline=None, w=0)

def god_rays(pen, src, t, n=7, length=1400, spread=50, col=(255, 230, 170), alpha=22, base=90):
    for i in range(n):
        a = math.radians(base - spread / 2 + spread * (i + 0.5) / n + math.sin(t * 0.4 + i) * 2)
        w_ = 40 + 30 * math.sin(i * 1.7)
        p1 = (src[0] + math.cos(a) * length, src[1] + math.sin(a) * length)
        nx, ny = -math.sin(a), math.cos(a)
        pen.poly([src, (p1[0] + nx * w_, p1[1] + ny * w_), (p1[0] - nx * w_, p1[1] - ny * w_)], fill=col + (alpha,), outline=None)


# ---------------------------------------------------------------- colour grade
_VIG = {}
def _vignette(strength):
    k = round(strength, 2)
    if k not in _VIG:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.66)) ** 2)
        m = np.clip(1 - strength * np.clip(r - 0.45, 0, None) ** 1.6, 0, 1)
        _VIG[k] = Image.fromarray((m * 255).astype(np.uint8), "L")
    return _VIG[k]

GRADES = {
    "night":  dict(bloom=0.6, thr=175, vig=0.75, tint=(36, 44, 90), tint_a=0.10, sat=1.05),
    "candle": dict(bloom=0.65, thr=165, vig=1.0, tint=(80, 40, 20), tint_a=0.06, sat=1.08),
    "warm":   dict(bloom=0.35, thr=190, vig=0.7, tint=(90, 50, 20), tint_a=0.05, sat=1.05),
    "day":    dict(bloom=0.25, thr=210, vig=0.5, tint=(255, 230, 190), tint_a=0.04, sat=1.06),
    "paper":  dict(bloom=0.0, thr=255, vig=0.55, tint=(120, 90, 50), tint_a=0.03, sat=1.0),
    "sepia":  dict(bloom=0.3, thr=200, vig=1.1, tint=(110, 80, 40), tint_a=0.05, sat=1.0),
}
def grade(img, mood="paper"):
    g = GRADES[mood]
    if g["bloom"] > 0:
        sm = img.resize((W // 4, H // 4), Image.BILINEAR)
        thr = g["thr"]
        hi = sm.point(lambda v: max(0, v - thr) * 255 // max(1, 255 - thr))
        hi = hi.filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)
        hi = hi.point(lambda v: int(v * g["bloom"]))
        img = ImageChops.screen(img, hi)
    if g["tint_a"] > 0:
        img = Image.blend(img, ImageChops.multiply(img, Image.new("RGB", (W, H), tuple(min(255, c + 150) for c in g["tint"]))), g["tint_a"] * 4)
    if g["sat"] != 1.0:
        from PIL import ImageEnhance
        img = ImageEnhance.Color(img).enhance(g["sat"])
    if g["vig"] > 0:
        dark = Image.new("RGB", (W, H), (12, 10, 18))
        img = Image.composite(img, dark, _vignette(g["vig"]))
    return img


# ---------------------------------------------------------------- back view for any cast model
def draw_back(pen, who, P, x, ground, height, light=None):
    """the same model seen from behind (walking away, watching, over-the-shoulder shots)"""
    from navidad import CAST, shade
    from people import PROPS, CHILD, ell, limb, stripe_fill, fringe, mini_hat_back
    sp = CAST[who]; child = sp.get("child", False)
    G = dict(PROPS["C"])
    if child: G.update(CHILD["C"])
    if sp.get("build"):
        for k_ in ("sh_w", "waist_w", "hip_w"): G[k_] *= sp["build"]
    k = height / 100.0; lw = max(1.6, 3.4 * height / 520) * 1.32
    def tn(c): return mix(c, light[0], light[1]) if light else c
    def F(u, v): return (x + u * k, ground - (100 - v) * k - P.get("bob", 0))
    out = {}
    if not P.get("noshadow"): pen.ellipse(x, ground + 1.6 * k, 15 * k, 2.8 * k, fill=(20, 16, 20, 60), outline=None, w=0)
    sw, ww, hw = G["sh_w"], G["waist_w"], G["hip_w"]; yS, yW, yH = G["sh_y"], G["waist_y"], G["hip_y"]
    skin = tn(sp["skin"]); hair = tn(sp["hair"])
    # legs
    for s_, key_ in ((-1, "legL"), (1, "legR")):
        a_th = P.get(key_, (0, 0))[0] * 0.5
        hj = F(s_ * hw * 0.5, yH + 2); an = F(s_ * hw * 0.5 + a_th * 0.25, G["foot"] - 3)
        col = tn(sp["legs_col"])
        pen.poly(limb([hj, ((hj[0] + an[0]) / 2, (hj[1] + an[1]) / 2), an], [x_ * k for x_ in G["lw_"]]), fill=col, outline=INK, w=lw)
        pen.poly(ell(an[0], an[1] + 1.0 * k, 3.4 * k, 2.0 * k), fill=tn(sp["shoe"]), outline=INK, w=lw)
        out["foot" + key_[-1]] = an
    if sp["body"] == "dress":
        hem = sp.get("hem") or (96.5 if sp.get("long_skirt") else (89.0 if child else 91.0))
        pen.poly(smooth([F(-ww, yW), F(ww, yW), F(hw + 2, (yW + hem) / 2), F(hw + 6.5, hem), F(-(hw + 6.5), hem), F(-(hw + 2), (yW + hem) / 2)], 5), fill=tn(sp["bottom"]), outline=INK, w=lw)
        if sp.get("skirt_bands"):
            for j, bc in enumerate(sp["skirt_bands"]):
                v0 = hem - 2.4 - (len(sp["skirt_bands"]) - j) * 1.6
                pen.poly([F(-(hw + 6), v0), F(hw + 6, v0), F(hw + 6.3, v0 + 1.1), F(-(hw + 6.3), v0 + 1.1)], fill=tn(bc), outline=None)
    else:
        pen.poly(smooth([F(-ww, yW - 1), F(ww, yW - 1), F(hw * 1.02, yH + 4), F(-hw * 1.02, yH + 4)], 3), fill=tn(sp["bottom"]), outline=INK, w=lw)
    # arms (hanging / swinging)
    for s_, key_ in ((-1, "armL"), (1, "armR")):
        a = P.get(key_, (10, 6, "open")); a1 = a[0] if isinstance(a, tuple) else 30
        S = F(s_ * (sw - 1.5), yS + 2.6); E = (S[0] + s_ * math.sin(math.radians(a1)) * 11 * k, S[1] + math.cos(math.radians(a1)) * 11 * k)
        Hh = (E[0] + s_ * 1 * k, E[1] + 10 * k)
        pen.poly(limb([S, E, Hh], [x_ * k for x_ in G["aw"]]), fill=tn(sp.get("cardigan") or sp["top"]), outline=INK, w=lw)
        pen.ellipse(Hh[0], Hh[1] + 1.5 * k, G["hand"] * k, G["hand"] * k, fill=skin, outline=INK, w=lw * 0.8)
        out["hand" + key_[-1]] = Hh
    # torso back
    pen.poly(smooth([F(-sw * 0.8, yS - 0.6), F(-sw, yS + 2.4), F(-ww, yW), F(ww, yW), F(sw, yS + 2.4), F(sw * 0.8, yS - 0.6)], 4), fill=tn(sp["top"]), outline=INK, w=lw)
    for key_ in ("sash", "belt"):
        if sp.get(key_): pen.poly([F(-ww * 1.04, yW - 2), F(ww * 1.04, yW - 2), F(ww * 1.04, yW + 1), F(-ww * 1.04, yW + 1)], fill=tn(sp[key_]), outline=INK, w=lw * 0.7)
    if sp.get("apron"): pen.line([F(-ww, yW - 0.5), F(ww, yW - 0.5)], tn(sp["apron"]), lw * 1.5); pen.poly(ell(*F(0, yW), 2 * k, 1.4 * k), fill=tn(sp["apron"]), outline=INK, w=lw * 0.6)
    cloak = sp.get("ayate") or sp.get("cape")
    if cloak:
        pen.poly(smooth([F(-sw * 1.1, yS - 1), F(sw * 1.1, yS - 1), F(hw * 1.5, 86), F(0, 88), F(-hw * 1.5, 86)], 4), fill=tn(cloak), outline=INK, w=lw)
        if sp.get("ayate"):
            from guadalupe import mini_virgen
            mini_virgen(pen, *F(0, 69), 0.055 * k)
    if sp.get("sarape"):
        poly = smooth([F(-sw * 1.1, yS - 1), F(sw * 0.3, yS - 1.5), F(ww * 0.6, yW - 4), F(-sw * 0.9, yW + 2)], 3)
        pen.poly(poly, fill=tn(sp["sarape"][0]), outline=None); stripe_fill(pen, poly, [tn(c) for c in sp["sarape"]], 1.5 * k, -60); pen.poly(poly, fill=None, outline=INK, w=lw)
    if sp.get("poncho"):
        pc = tn(sp["poncho"][0]); pen.poly(smooth([F(-sw * 1.5, yS + 8), F(-sw * 0.5, yS - 1.6), F(sw * 0.5, yS - 1.6), F(sw * 1.5, yS + 8), F(sw * 1.25, yW + 2.5), F(0, yW + 6.5), F(-sw * 1.25, yW + 2.5)], 3), fill=pc, outline=INK, w=lw)
    if sp.get("shawl") and sp["hat"] != "rebozo":
        shp = smooth([F(-sw * 1.1, yS + 1), F(0, yS - 1.5), F(sw * 1.1, yS + 1), F(sw * 0.9, yS + 16), F(0, yS + 20), F(-sw * 0.9, yS + 16)], 4)
        pen.poly(shp, fill=tn(sp["shawl"]), outline=INK, w=lw)
        if sp.get("stripes"): stripe_fill(pen, shp, [tn(c) for c in sp["stripes"]], 1.0 * k, 70); pen.poly(shp, fill=None, outline=INK, w=lw)
    # head from behind
    hc, rx, ry = G["hc"] * 1.0, G["hrx"], G["hry"]
    hcn = F(0, hc)
    for s_ in (-1, 1): pen.poly(ell(hcn[0] + s_ * rx * 0.98 * k, hcn[1] + ry * 0.12 * k, rx * 0.16 * k, ry * 0.2 * k), fill=skin, outline=INK, w=lw)
    pen.poly(ell(hcn[0], hcn[1], rx * k, ry * k), fill=hair if sp["hair_style"] not in ("bald_fringe", "bald") else skin, outline=INK, w=lw * 1.1)
    hs = sp["hair_style"]
    if hs == "bald_fringe": pen.poly(smooth([F(-rx * 0.98, hc + ry * 0.1), F(-rx * 0.7, hc + ry * 0.7), F(rx * 0.7, hc + ry * 0.7), F(rx * 0.98, hc + ry * 0.1), F(0, hc + ry * 0.4)], 3), fill=hair, outline=INK, w=lw * 0.8)
    if hs in ("braids", "grey_braid"):
        for s_ in ((-1, 1) if hs == "braids" else (0,)):
            for i in range(6): c = F(s_ * rx * 0.45, hc + ry * 0.7 + i * 3.4); pen.poly(ell(c[0], c[1], rx * 0.17 * k, 2.0 * k), fill=hair, outline=INK, w=lw * 0.7)
            c = F(s_ * rx * 0.45, hc + ry * 0.7 + 6 * 3.4); pen.ellipse(c[0], c[1], 1.4 * k, 1.4 * k, fill=tn(sp.get("bow", (200, 40, 46))), outline=INK, w=lw * 0.5)
    if hs == "bun": c = F(0, hc - ry * 0.35); pen.poly(ell(c[0], c[1], rx * 0.42 * k, ry * 0.36 * k), fill=hair, outline=INK, w=lw)
    if hs == "ponytail": pen.poly(limb([F(0, hc - ry * 0.4), F(1, hc + ry * 0.4), F(2, hc + ry * 1.1)], [rx * 0.22 * k, rx * 0.2 * k, rx * 0.06 * k]), fill=hair, outline=INK, w=lw)
    if hs == "long": pen.poly(smooth([F(-rx * 1.05, hc), F(rx * 1.05, hc), F(rx * 1.0, yS + 8), F(-rx * 1.0, yS + 8)], 4), fill=hair, outline=INK, w=lw)
    mini_hat_back(pen, sp, F, hc, rx, ry, k, lw, tn)
    out["head"] = hcn; out["top"] = F(0, hc - ry)
    return out


# ---------------------------------------------------------------- camera language
def _frame(img, z, fx, fy):
    w, h = W / z, H / z
    x0 = clamp(fx * W - w / 2, 0, W - w); y0 = clamp(fy * H - h / 2, 0, H - h)
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h)) if abs(z - 1) > 1e-4 else img

SIZES = {"extreme_wide": 1.0, "wide": 1.05, "full": 1.25, "medium": 1.6, "medium_close": 2.0, "close": 2.6, "extreme_close": 3.6}

def camera(img, t, D, size="wide", focus=(0.5, 0.5), move=None, angle=None, amount=1.0, seed=0):
    """shot size + camera move + camera angle on a finished frame.
    size: extreme_wide/wide/full/medium/medium_close/close/extreme_close (or a number)
    move: None, push, pull, pan_l, pan_r, tilt_up, tilt_down, drift, handheld, whip_in, crash_zoom, orbit
    angle: None, low (looking up), high (looking down), dutch, worm, bird"""
    from ink import ease_io, ease_out, ease_in
    z = SIZES.get(size, size) if not isinstance(size, (int, float)) else size
    u = ease_io(t / max(D, 1e-3)); fx, fy = focus
    if move == "push": z *= lerp(1.0, 1.0 + 0.22 * amount, u)
    elif move == "pull": z *= lerp(1.0 + 0.22 * amount, 1.0, u)
    elif move in ("pan_l", "pan_r"): fx += (1 if move == "pan_r" else -1) * lerp(-0.12, 0.12, u) * amount; z = max(z, 1.25)
    elif move in ("tilt_up", "tilt_down"): fy += (-1 if move == "tilt_up" else 1) * lerp(-0.12, 0.12, u) * amount; z = max(z, 1.25)
    elif move == "drift": fx += math.sin(t * 0.35 + seed) * 0.02 * amount; fy += math.cos(t * 0.27 + seed) * 0.015 * amount; z *= 1.04
    elif move == "handheld": fx += (math.sin(t * 1.7 + seed) * 0.006 + math.sin(t * 4.1) * 0.002) * amount; fy += math.cos(t * 1.3 + seed) * 0.006 * amount; z *= 1.05
    elif move == "crash_zoom": z *= lerp(1.0, 1.0 + 0.9 * amount, ease_out(min(1, t / 0.35)))
    elif move == "whip_in": fx += (1 - ease_out(min(1, t / 0.4))) * 0.4 * amount; z = max(z, 1.2)
    elif move == "orbit": fx += math.sin(u * math.pi - math.pi / 2) * 0.06 * amount; z *= 1.08
    out = _frame(img, max(1.0, z), fx, fy)
    if move == "whip_in" and t < 0.4:
        k = int(60 * (1 - t / 0.4)) + 1
        out = out.filter(ImageFilter.BoxBlur(0)) if k <= 1 else out.resize((W // 4, H), Image.BILINEAR).filter(ImageFilter.BoxBlur(k // 4)).resize((W, H), Image.BILINEAR)
    if angle in ("low", "worm", "high", "bird"):
        d = {"low": 0.08, "worm": 0.16, "high": 0.08, "bird": 0.16}[angle] * W * amount
        if angle in ("low", "worm"): quad = (-d, 0, d * 0.15, H, W - d * 0.15, H, W + d, 0)   # verticals converge upward
        else: quad = (d * 0.15, 0, -d, H, W + d, H, W - d * 0.15, 0)                       # verticals converge downward
        big = out.resize((int(W * 1.0), H))
        out = big.transform((W, H), Image.QUAD, quad, Image.BICUBIC)
        out = _frame(out, 1.0 + 0.16 * amount * (2 if angle in ("worm", "bird") else 1), 0.5, 0.5)
    if angle == "dutch":
        a = 7 * amount * (1 if seed % 2 == 0 else -1)
        out = out.rotate(a, resample=Image.BICUBIC).resize((W, H))
        out = _frame(out, 1.0 + abs(math.radians(a)) * 1.9, 0.5, 0.5)
    return out


def over_shoulder(pen, who, side="left", h=1500, light=None, P=None):
    """a big back-view figure in the foreground corner (over-the-shoulder shot)"""
    x = 260 if side == "left" else W - 260
    draw_pro(pen, who, P or pose(), x, int(H + h * 0.52), h, light, view="back")


def face_focus(x, g, h, size="medium_close"):
    """v6: camera focus (fx, fy) that frames a character's face: the eyes sit on the upper third line for the given size"""
    z = SIZES.get(size, size) if not isinstance(size, (int, float)) else size
    eye_y = g - h * 0.905
    vh = 1080 / z
    cy = eye_y + vh * (0.5 - 0.42)   # eyes at 42% from the top of the visible window (room for hats)
    return (x / 1920, min(1.0, max(0.0, cy / 1080)))
