"""PV01 code-made assets (run with the studio .venv python, -I):
  * ENV_SEVILLA_01 v02: fleur-de-lis (French royal arms, wrong for Seville 1522) removed from the banners
  * ENV_DECK_01 soft-focus variant for close-ups
  * ENV_SEA_01 flashback variant (sepia, faded) for "tres años antes"
  * PROP_LOGBOOK_01 (diario de a bordo page), GFX_DAYS_01 (a bordo / en tierra), GFX_GLOBE_01 (westward diagram)
"""
import json
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

P = Path(__file__).resolve().parents[1]; SB = P / '05_SCENE_BIBLE'; PR = P / '06_PROPS'; PR.mkdir(exist_ok=True)
INK, CHAR, STONE, PAPER, SEPIA, INDIGO, NIGHT = '#292929', '#505050', '#858585', '#E9E5DB', '#9B8064', '#596C87', '#303B4B'
SANS, SERIF_I = 'C:/Windows/Fonts/arialbd.ttf', 'C:/Windows/Fonts/BOOKOSBI.TTF'
W, H = 1920, 1080


def bg(env, name='MASTER_WIDE_v01.jpg'):
    return Image.open(SB / env / 'master_background' / f'{env}_{name}').convert('RGB')


def save(im, env, kind, name):
    d = SB / env / kind; d.mkdir(parents=True, exist_ok=True); im.save(d / name, quality=95); print(d / name)


# --- Seville: remove the fleurs-de-lis, keep plain banners --------------------------------
im = bg('ENV_SEVILLA_01'); a = np.asarray(im).astype(np.int16)
lum = a.mean(axis=2)
mask = np.zeros(lum.shape, np.uint8)
for x0, y0, x1, y1 in ((565, 250, 640, 640), (1855, 370, 1922, 670)):  # banner interiors (2048x1152 master)
    sub = lum[y0:y1, x0:x1]; med = np.median(sub)
    mask[y0:y1, x0:x1] = (sub > med + 28).astype(np.uint8)  # the light emblem on the dark cloth
mask = cv2.dilate(cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), np.ones((9, 9), np.uint8))
fixed = cv2.inpaint(np.asarray(im)[..., ::-1].copy(), mask * 255, 9, cv2.INPAINT_TELEA)[..., ::-1].copy()
# left banner is see-through cloth over stone: clone its own lower part over the emblem instead of inpainting
bx0, by0, bx1, by1, dy = 52, 110, 138, 275, 170
src = fixed[by0 + dy:by1 + dy, bx0:bx1].astype(np.float32); dst = fixed[by0:by1, bx0:bx1].astype(np.float32)
hh, ww = by1 - by0, bx1 - bx0; yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32); fe = 12
wgt = np.minimum.reduce([xx / fe, (ww - 1 - xx) / fe, yy / fe, (hh - 1 - yy) / fe]).clip(0, 1)[..., None]
fixed[by0:by1, bx0:bx1] = (src * wgt + dst * (1 - wgt)).astype(np.uint8)
mask[by0:by1, bx0:bx1] = np.maximum(mask[by0:by1, bx0:bx1], (wgt[..., 0] > .5).astype(np.uint8))
save(Image.fromarray(fixed), 'ENV_SEVILLA_01', 'master_background', 'ENV_SEVILLA_01_MASTER_WIDE_v02.jpg')
Image.fromarray(mask * 255).save(P / '12_QC' / 'sevilla_fix_mask.png')

# --- deck soft-focus (close-up camera variant) ---------------------------------------------
save(bg('ENV_DECK_01').filter(ImageFilter.GaussianBlur(9)), 'ENV_DECK_01', 'camera_variants', 'ENV_DECK_01_CU_SOFT_v01.jpg')

# --- open sea without the baked-in ship (the ship is now a sprite that sails) -----------------
sea = np.asarray(bg('ENV_SEA_01')).copy(); Hs, Ws = sea.shape[:2]
x0, y0, x1, y1 = int(.585 * Ws), int(.43 * Hs), int(.735 * Ws), int(.642 * Hs)  # ship incl. hull, down to the waterline
dx = (x1 - x0) + 40  # clone the same rows from just left of the ship: sky, clouds and horizon line continue
src = sea[y0:y1, x0 - dx:x1 - dx].astype(np.float32)
hh, ww = y1 - y0, x1 - x0; yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32); fe = 30
m = np.minimum.reduce([xx / fe, (ww - 1 - xx) / fe, yy / fe, np.full_like(yy, 1.0)]).clip(0, 1)[..., None]
empty = sea.copy(); empty[y0:y1, x0:x1] = (src * m + sea[y0:y1, x0:x1].astype(np.float32) * (1 - m)).astype(np.uint8)
mask = np.zeros(sea.shape[:2], np.uint8); mask[y0:y1, x0:x1] = (m[..., 0] * 255).astype(np.uint8)
save(Image.fromarray(empty), 'ENV_SEA_01', 'master_background', 'ENV_SEA_01_EMPTY_v02.jpg')
Image.fromarray(mask).save(P / '12_QC' / 'sea_fix_mask.png')

# --- sea flashback: sepia, faded -----------------------------------------------------------
s = ImageOps.colorize(ImageOps.grayscale(bg('ENV_SEA_01', 'EMPTY_v02.jpg')), black='#3a3128', white='#ece3cf', mid='#9B8064')
save(s.filter(ImageFilter.GaussianBlur(1.2)), 'ENV_SEA_01', 'camera_variants', 'ENV_SEA_01_FLASHBACK_v01.jpg')


# --- paper helper ----------------------------------------------------------------------------
def paper(w=W, h=H, seed=3, tone=PAPER):
    rng = np.random.default_rng(seed); base = np.array(Image.new('RGB', (w, h), tone)).astype(np.float32)
    n = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 30); n /= n.std() + 1e-6
    base *= (1 + .015 * n)[..., None]
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))


def font(p, s): return ImageFont.truetype(p, s)


def wobbly_line(d, pts, width, fill, seed=0):
    rng = np.random.default_rng(seed)
    pts = [(x + rng.normal(0, 1.2), y + rng.normal(0, 1.2)) for x, y in pts]
    d.line(pts, fill=fill, width=width, joint='curve')


# --- logbook page (insert) ------------------------------------------------------------------
pg = paper(seed=5, tone='#E3D9C4'); d = ImageDraw.Draw(pg)
d.rectangle((0, 0, W, H), outline=INK, width=6)
wobbly_line(d, [(W / 2, 40), (W / 2, H - 40)], 4, CHAR, 1)  # book gutter
d.text((W * .25, 120), 'Diario de a bordo', font=font(SERIF_I, 64), fill=INK, anchor='mm')
d.text((W * .25, 190), 'julio de 1522', font=font(SERIF_I, 40), fill=CHAR, anchor='mm')
days = ['lunes 7', 'martes 8', 'miércoles 9']
for i, t in enumerate(days):
    y = 300 + i * 150
    d.text((170, y), t, font=font(SERIF_I, 58), fill=INK, anchor='lm')
    if i < 2:  # Monday/Tuesday ticks are on the page; Wednesday's are written live (build.py)
        for k in range(4): wobbly_line(d, [(560 + k * 70, y - 30), (590 + k * 70, y + 30)], 5, CHAR, 10 + i * 4 + k)
for k in range(9):  # right page: faint ruled lines of earlier entries
    wobbly_line(d, [(W / 2 + 90, 200 + k * 85), (W - 120, 200 + k * 85)], 3, STONE, 40 + k)
d.text((W * .75, 120), 'Cabo Verde', font=font(SERIF_I, 56), fill=INK, anchor='mm')
pg.save(PR / 'PROP_LOGBOOK_01_v01.jpg', quality=95); print(PR / 'PROP_LOGBOOK_01_v01.jpg')
# position of "miércoles 9" for the circle highlight (fractions of the frame)
bb = d.textbbox((170, 600), days[2], font=font(SERIF_I, 58), anchor='lm')
ticks = [[[(560 + k * 70) / W, (600 - 30) / H], [(590 + k * 70) / W, (600 + 30) / H]] for k in range(4)]
json.dump({'miercoles_box': [bb[0] / W, bb[1] / H, bb[2] / W, bb[3] / H], 'ticks': ticks}, open(PR / 'logbook_marks.json', 'w'))

# --- two panels: a bordo / en tierra ---------------------------------------------------------
pn = paper(seed=8); d = ImageDraw.Draw(pn)
for x0, title, day, col in ((0, 'A BORDO', 'miércoles', INDIGO), (W // 2, 'EN TIERRA', 'jueves', SEPIA)):
    d.rectangle((x0 + 60, 140, x0 + W // 2 - 60, H - 200), outline=INK, width=6)
    d.text((x0 + W // 4, 250), title, font=font(SANS, 70), fill=INK, anchor='mm')
pn.save(PR / 'GFX_DAYS_01_v01.jpg', quality=95); print(PR / 'GFX_DAYS_01_v01.jpg')

# --- globe diagram: north-pole view, ship goes west (clockwise), sun goes west too ------------
gl = paper(seed=11); d = ImageDraw.Draw(gl); cx, cy, R = W * .42, H * .5, 330
d.ellipse((cx - R, cy - R, cx + R, cy + R), fill='#CFC6B4', outline=INK, width=7)
d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=INK)
d.text((cx, cy + 50), 'Polo Norte', font=font(SANS, 34), fill=CHAR, anchor='mm')
sx, sy = W * .84, H * .5  # sun
d.ellipse((sx - 70, sy - 70, sx + 70, sy + 70), fill='#E0B860', outline=INK, width=6)
for k in range(12):
    ang = k * np.pi / 6; d.line((sx + 95 * np.cos(ang), sy + 95 * np.sin(ang), sx + 130 * np.cos(ang), sy + 130 * np.sin(ang)), fill=INK, width=6)
d.text((sx, sy + 190), 'el sol', font=font(SANS, 40), fill=INK, anchor='mm')
gl.save(PR / 'GFX_GLOBE_01_v01.jpg', quality=95); print(PR / 'GFX_GLOBE_01_v01.jpg')
# the ship's westward circle (clockwise on screen seen from the north pole), as frame fractions
ring = [[(cx + (R + 70) * np.cos(t)) / W, (cy + (R + 70) * np.sin(t)) / H] for t in np.linspace(-np.pi / 2, 1.5 * np.pi - .25, 60)]
json.dump({'ring': ring, 'center': [cx / W, cy / H]}, open(PR / 'globe_ring.json', 'w'))


# --- small ship icon for the map / globe (ink caravel, transparent) ---------------------------
S = 4; sh = Image.new('RGBA', (160 * S, 150 * S)); d = ImageDraw.Draw(sh)
def P(pts): return [(x * S, y * S) for x, y in pts]
d.polygon(P([(10, 105), (150, 105), (132, 135), (28, 135)]), fill='#6B5440', outline=INK, width=4 * S)        # hull
d.line(P([(80, 105), (80, 15)]), fill=INK, width=4 * S); d.line(P([(40, 105), (40, 45)]), fill=INK, width=3 * S)  # masts
d.polygon(P([(55, 25), (105, 25), (110, 85), (50, 85)]), fill='#E9E5DB', outline=INK, width=3 * S)             # main sail
d.polygon(P([(40, 50), (12, 92), (40, 92)]), fill='#E9E5DB', outline=INK, width=3 * S)                        # lateen
d.line(P([(80, 15), (95, 10)]), fill='#596C87', width=4 * S)                                                   # pennant
sh.resize((160, 150), Image.Resampling.LANCZOS).save(PR / 'PROP_SHIP_ICON_01_v01.png'); print(PR / 'PROP_SHIP_ICON_01_v01.png')
