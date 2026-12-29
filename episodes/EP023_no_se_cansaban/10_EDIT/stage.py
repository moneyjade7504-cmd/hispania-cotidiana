# -*- coding: utf-8 -*-
"""EP007 — declarative scene builder + background library + simple graphics for the full episode.
SCN(bg, actors=[...], under=fn(pen,t,D), over=fn(pen,t,D), img_fx=fn(img,t,D), cam=(z0,z1,fx,fy), top=fn(pen,t,D), key="day")
bg: name in BG (function t -> RGB image) or a callable."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
from ink import Pen, SS, W, H, lerp, clamp, mix, ease_io, ease_out, ease_in, prog, back_out
import b01
from b01 import plate, cam, stamp, label, MP, F, sky_img, village_plate, lane_plate, interior_plate, neighbor_plate, street_plate, hill_plate, church_close_plate, map_base, unroll, miniature
from civil import civ, pose, CAST, OUT, shade, LIGHTS, SKIN, walk_pose, walk_speed, blink, breathe, draw_head
from castilla import *
from world import *
from acts import Hum, Ani

# ------------------------------------------------------------------ extra cast for the full episode
CAST.update({
    "molinero": dict(sex="m", age=50, skin=SKIN[0], hair=(150, 140, 130), head="coif", coif=(236, 232, 220), beard="short", dress="tunic",
                     cloth=(214, 206, 186), belt=(110, 80, 54), sleeve="short", hose=(170, 160, 140), shoe=(110, 72, 44), build=1.15),
    "herrero": dict(sex="m", age=40, skin=SKIN[3], hair=(30, 24, 20), head="short", beard="full", dress="tunic", cloth=(80, 64, 56),
                    belt=(130, 90, 56), sleeve="short", hose=(70, 60, 52), shoe=(90, 60, 40), build=1.2),
    "mayordomo": dict(sex="m", age=45, skin=SKIN[0], hair=(70, 50, 36), head="short", beard="short", dress="long", cloth=(120, 40, 50),
                      belt=(200, 170, 80), sleeve="long", hose=(60, 50, 60), shoe=(60, 40, 30), build=1.1),
    "pastor": dict(sex="m", age=55, skin=SKIN[2], hair=(110, 100, 90), head="hat", hat=(150, 120, 80), beard="short", dress="tunic",
                   cloth=(130, 110, 90), belt=(80, 60, 40), sleeve="long", hose=(110, 96, 80), shoe=(100, 66, 40)),
    "tejedora": dict(sex="f", age=35, skin=SKIN[2], hair=(50, 34, 26), head="toca", toca=(200, 190, 160), dress="long", cloth=(150, 120, 70),
                     belt=(90, 64, 40), sleeve="long", shoe=(110, 72, 44)),
    "vecina3": dict(sex="f", age=50, skin=SKIN[1], hair=(90, 60, 40), head="toca", toca=(150, 110, 90), dress="long", cloth=(90, 100, 80),
                    under=(220, 210, 186), belt=(110, 80, 50), sleeve="long", shoe=(110, 72, 44), build=1.15),
    "vecino3": dict(sex="m", age=30, skin=SKIN[3], hair=(30, 24, 20), head="curly", beard="short", dress="tunic", cloth=(96, 112, 120),
                    belt=(80, 56, 36), sleeve="long", hose=(90, 80, 66), shoe=(100, 66, 40)),
    "pedro_manto": dict(sex="m", age=36, skin=SKIN[2], hair=(70, 46, 30), head="coif", coif=(120, 100, 80), beard="full", dress="long",
                        cloth=(86, 74, 64), belt=(86, 74, 64), sleeve="long", hose=(88, 74, 58), shoe=(110, 72, 44), build=1.12),
    "abuela_hoy": dict(sex="f", age=72, skin=SKIN[0], hair=(220, 216, 210), head="bun", dress="shirt", cloth=(70, 70, 90), belt=(70, 70, 90),
                       sleeve="long", hose=(60, 60, 70), shoe=(50, 46, 44), stoop=8),
    "nieto_hoy": dict(sex="m", age=9, skin=SKIN[1], hair=(90, 60, 36), head="short", dress="shirt", cloth=(220, 170, 60), belt=(220, 170, 60),
                      sleeve="short", hose=(70, 90, 130), shoe=(230, 230, 226)),
})
CAST["mingo_patch"] = dict(CAST["mingo"]); CAST["mingo_patch"]["patch"] = True
import cast2   # v02: named roles + 44 generated villagers

# ------------------------------------------------------------------ backgrounds
def sky(mode, t=0.0):
    pal = PAL[mode]; img = vgrad(W, H, pal["sky0"], pal["sky1"], 1.25)
    pen = Pen()
    if mode == "night": stars(pen, t, 180, seed=4, area=(0, 0, W, 560)); moon(pen, 1500, 180, 44)
    elif mode in ("day", "dawn"):
        cloud(pen, (300 + t * 12) % 2300 - 150, 170, 64); cloud(pen, (1300 + t * 9) % 2300 - 150, 120, 50)
    return comp(img, pen)

def over_sky(mode, plate_name, fn):
    def f(t):
        img = sky(mode, t).convert("RGBA"); img.alpha_composite(plate(plate_name, fn)); return img.convert("RGB")
    if mode == "day": f.plate = (plate_name, fn)   # v3: tod.register() builds the 11 time-of-day versions from it
    return f

BG = {
    "village_night": over_sky("night", "village_night_A", lambda: village_plate("night")),
    "village_dusk": over_sky("dusk", "village_dusk_A", lambda: village_plate("dusk")),
    "village_day": over_sky("day", "village_day_A", lambda: village_plate("day")),
    "lane_night": over_sky("night", "lane_night_A", lane_plate),
    "interior": lambda t: plate("interior", interior_plate),
    "neighbor_night": over_sky("night", "neighbor_night_A", neighbor_plate),
    "street_day": over_sky("day", "street_day_A", lambda: street_plate("day")),
    "street_dusk": over_sky("dusk", "street_dusk_A", lambda: street_plate("dusk")),
    "street_night": over_sky("night", "street_night_A", lambda: street_plate("night")),
    "hill_day": over_sky("day", "hill_day_A", lambda: hill_plate("day")),
    "hill_dawn": over_sky("dawn", "hill_dawn_A", lambda: hill_plate("dawn")),
    "church_1200": lambda t: plate("church_1200", lambda: church_close_plate(False)),
    "church_today": lambda t: plate("church_today", lambda: church_close_plate(True)),
    "map": lambda t: plate("map_iberia", map_base),
    "fields_summer": over_sky("day", "fields_summer_A", lambda: fields_plate("summer")),
    "fields_autumn": over_sky("dusk", "fields_autumn_A", lambda: fields_plate("autumn")),
    "fields_spring": over_sky("day", "fields_spring_A", lambda: fields_plate("spring")),
    "fields_fallow": over_sky("day", "fields_fallow_A", lambda: fields_plate("fallow")),
    "era": over_sky("day", "era_A", era_plate),
    "huerto": over_sky("day", "huerto_A", huerto_plate),
    "vina": over_sky("day", "vina_A", vina_plate),
    "monte": over_sky("day", "monte_A", lambda: monte_plate("day")),
    "monte_night": over_sky("night", "monte_night_A", lambda: monte_plate("night")),
    "rio": over_sky("day", "rio_A", rio_plate),
    "fuente": over_sky("day", "fuente_A", lambda: fuente_plate("day")),
    "fuente_dawn": over_sky("dawn", "fuente_dawn_A", lambda: fuente_plate("dawn")),
    "horno": over_sky("day", "horno_A", horno_plate),
    "forge": lambda t: plate("forge", forge_plate),
    "church_int": lambda t: plate("church_int", church_int_plate),
    "portico": lambda t: plate("portico", portico_plate),
    "market": lambda t: plate("market", market_plate),
    "ermita": lambda t: plate("ermita", ermita_plate),
    "frontier": lambda t: plate("frontier", frontier_plate),
    "night_room": lambda t: plate("night_room", night_room_plate),
    "parch": lambda t: plate("parch", parchment_bg),
}
def bg_snow(t):
    img = BG["street_day"](t); img = Image.blend(img, Image.new("RGB", img.size, (226, 232, 240)), 0.35)
    pen = Pen(); pen.poly([(0, 960), (W, 950), (W, H), (0, H)], fill=(240, 244, 248), outline=None); return comp(img, pen)
BG["street_snow"] = bg_snow
import world2 as _w2
_w2.register(BG, plate, over_sky)   # v02: new environments
import cast_n
import world_n as _wn
_wn.register(BG, plate, over_sky)   # EP008 environments
import land as _land
_land.register(BG, over_sky)   # v3: 10 landscape kinds x 3 variants (land_<kind>_<n>)
import outfits   # v3: role-based soldiers/civilians: outfits.make('hastatus', 3), outfits.KIT
import world25 as _w25
_w25.register(BG, plate, over_sky)   # v5: EP009 Pavía 1525 environments
import world43 as _w43
_w43.register(BG, plate, over_sky)   # v7: EP010 Rocroi 1643 environments
import world11 as _w11
_w11.register(BG, plate, over_sky)   # v9: EP011 La pica environments
import world12 as _w12
_w12.register(BG, plate, over_sky)   # v12: 3D-built places of EP012 Castelnuovo
import world13 as _w13
import world14 as _w14
_w13.register(BG, plate, over_sky)   # v13: EP013 places
_w14.register(BG, plate, over_sky)   # v14: EP014 the Roman camp
import world15 as _w15
_w15.register(BG, plate, over_sky)   # v15: EP015
import world16 as _w16
_w16.register(BG, plate, over_sky)   # v16: EP016
import world17 as _w17
_w17.register(BG, plate, over_sky)   # v17: EP017
import world18 as _w18
_w18.register(BG, plate, over_sky)   # v18: EP018
import world19 as _w19
_w19.register(BG, plate, over_sky)   # v19: EP019
import world20 as _w20
_w20.register(BG, plate, over_sky)   # v20: EP020
import world21 as _w21
_w21.register(BG, plate, over_sky)   # v20: EP020
import world22 as _w22
_w22.register(BG, plate, over_sky)   # v22: EP022
import world23 as _w23
_w23.register(BG, plate, over_sky)   # v23: EP023
import tod as _tod
_tod.register(BG)   # v3: BG['<exterior>@dawn|morning|day|noon|golden|sunset|bluehour|night|overcast|storm|fog']

def snow(pen, t, n=120, seed=3):
    r = random.Random(seed)
    for i in range(n):
        x = (r.uniform(0, W) + math.sin(t + i) * 30) % W; y = (r.uniform(0, H) + t * r.uniform(60, 120)) % H
        pen.ellipse(x, y, r.uniform(2, 4), r.uniform(2, 4), fill=(255, 255, 255, 220), outline=None, w=0)

# ------------------------------------------------------------------ scene builder
def SCN(bg, actors=(), under=None, over=None, img_fx=None, cam_=(1.0, 1.0, 0.5, 0.5), top=None, key="day", dark=0.0):
    def f(t, D):
        img = BG[bg](t) if isinstance(bg, str) else bg(t)
        if dark: img = darken(img, dark)
        pen = Pen()
        if under: under(pen, t, D)
        for a in sorted(actors, key=lambda a: getattr(a, "zs", a.g)):     # depth sort by ground line
            a.draw(pen, t, D, key)
        if over: over(pen, t, D)
        img = comp(img, pen)
        if img_fx: img = img_fx(img, t, D)
        z0, z1, fx, fy = cam_
        img = cam(img, lerp(z0, z1, ease_io(t / max(D, 1e-3))), fx, fy)
        if top:
            pen = Pen(); top(pen, t, D); img = comp(img, pen)
        return img
    return f

# ------------------------------------------------------------------ graphics helpers
def card(pen, cx, cy, w, h, u, fill=(238, 226, 196)):
    if u <= 0: return
    s = back_out(clamp(u)); w *= s; h *= s; a = int(255 * clamp(u * 2))
    pen.poly([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)], fill=fill + (a,), outline=OUT + (a,), w=4)

def tag(pen, cx, cy, text, u, size=52, fill=(238, 226, 196)):
    """small wooden label (Spanish word), pops in"""
    if u <= 0: return
    stamp(pen, cx, cy, [text], u, size=size)

def pop(t, at, d=0.35): return back_out(prog(t, at, at + d))

def cross_out(pen, cx, cy, r, u, col=(160, 40, 34)):
    if u <= 0: return
    for s_ in (-1, 1):
        pen.line([(cx - r, cy - r * s_), (lerp(cx - r, cx + r, ease_out(u)), lerp(cy - r * s_, cy + r * s_, ease_out(u)))], col, r * 0.14)

def check(pen, cx, cy, r, u, col=(70, 120, 60)):
    if u <= 0: return
    pts = [(cx - r, cy), (cx - r * 0.3, cy + r * 0.6), (cx + r, cy - r * 0.7)]
    k = ease_out(u) * 2
    if k < 1: pts = [pts[0], (lerp(pts[0][0], pts[1][0], k), lerp(pts[0][1], pts[1][1], k))]
    else: pts = [pts[0], pts[1], (lerp(pts[1][0], pts[2][0], k - 1), lerp(pts[1][1], pts[2][1], k - 1))]
    pen.line(pts, col, r * 0.16)

def heat(img, t, a=0.12):
    return Image.blend(img, Image.new("RGB", img.size, (255, 220, 150)), a)

def glow_fx(x, y, r, col=WARM, a=0.5, flicker=True):
    def f(img, t, D):
        fl = (0.85 + 0.15 * math.sin(t * 9) * math.sin(t * 5.3)) if flicker else 1.0
        return glow(img, x, y, r, col=col, a=a * fl)
    return f

def chain(*fx):
    def f(img, t, D):
        for g in fx:
            if g: img = g(img, t, D)
        return img
    return f

def night_fx(k=0.45):
    return lambda img, t, D: darken(img, k)

def wipe(a_fn, b_fn, t0, t1):
    """soft wipe between two scene functions"""
    def f(t, D):
        u = ease_io(prog(t, t0, t1))
        if u <= 0: return a_fn(t, D)
        if u >= 1: return b_fn(t, D)
        a = a_fn(t, D); b = b_fn(t, D); x = int(u * (W + 200)) - 100
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle([0, 0, max(0, x), H], fill=255); m = m.filter(ImageFilter.GaussianBlur(40))
        return Image.composite(b, a, m)
    return f

def dissolve(a_fn, b_fn, t0, t1):
    def f(t, D):
        u = ease_io(prog(t, t0, t1))
        if u <= 0: return a_fn(t, D)
        if u >= 1: return b_fn(t, D)
        return Image.blend(a_fn(t, D), b_fn(t, D), u)
    return f
