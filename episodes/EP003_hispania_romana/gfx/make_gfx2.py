"""EP003 graphics for P2-P9: Numancia siege plan (4 layers), blurred map backdrops, paint recipes."""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parent; EP = OUT.parent
B = 'C:/Windows/Fonts/BOOKOSB.TTF'; I = 'C:/Windows/Fonts/BOOKOSBI.TTF'
INK = (52, 40, 32, 255); PARCH = (232, 216, 178, 255); RIVER = (70, 112, 134, 255); RED = (168, 50, 43, 255)
W, H, S = 1920, 1080, 2


def F(p, n):
    return ImageFont.truetype(p, round(n * S))


def P(x, y):
    return (x * W * S, y * H * S)


def canvas():
    im = Image.new('RGBA', (W * S, H * S)); return im, ImageDraw.Draw(im)


def save(im, name):
    im.resize((W, H), Image.Resampling.LANCZOS).save(OUT / name)


def smooth_loop(pts, n=4):
    for _ in range(n):
        out = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            out += [(.75 * a[0] + .25 * b[0], .75 * a[1] + .25 * b[1]), (.25 * a[0] + .75 * b[0], .25 * a[1] + .75 * b[1])]
        pts = out
    return pts


def numancia():
    # base: parchment, rivers, hill contours, town
    im, d = canvas()
    r = np.random.default_rng(5); n = r.random((40, 70)).astype(np.float32)
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W * S, H * S), Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(40))).astype(np.float32) / 255
    a = np.zeros((H * S, W * S, 4), np.float32); a[..., :3] = np.array(PARCH[:3]) * (.9 + .12 * n[..., None]); a[..., 3] = 255
    yy, xx = np.mgrid[0:H * S, 0:W * S]; q = ((xx / (W * S) - .5) ** 2 + (yy / (H * S) - .5) ** 2) * 2
    a[..., :3] *= (1 - .3 * q ** 1.5)[..., None]; im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    duero = [(.18, -.02), (.22, .2), (.30, .38), (.36, .56), (.33, .74), (.26, .9), (.22, 1.02)]
    merd = [(1.02, .62), (.82, .66), (.62, .68), (.46, .64), (.36, .56)]
    for line, w_ in ((duero, 26), (merd, 16)):
        pts = [P(*p) for p in line]
        d.line(pts, fill=INK, width=(w_ + 6) * S, joint='curve'); d.line(pts, fill=RIVER, width=w_ * S, joint='curve')
    for k, rr in enumerate((330, 270, 210, 150)):  # hill contour lines
        ring = [P(.52 + rr / W * math.cos(t) * 1.2, .44 + rr / H * math.sin(t) * .62) for t in np.linspace(0, 2 * math.pi, 90)]
        d.line(ring + [ring[0]], fill=(150, 120, 80, 255), width=round(2.5 * S))
    town = smooth_loop([(.47, .36), (.56, .34), (.6, .42), (.57, .5), (.48, .51), (.44, .44)], 3)
    d.polygon([P(*p) for p in town], fill=(214, 186, 140, 255)); d.line([P(*p) for p in town + [town[0]]], fill=INK, width=4 * S)
    for _ in range(70):
        x, y = r.uniform(.46, .58), r.uniform(.37, .49)
        d.rectangle((*P(x, y), *P(x + .008, y + .012)), fill=(160, 124, 90, 255), outline=INK, width=S)
    d.text(P(.52, .30), 'NUMANCIA', font=F(B, 40), fill=INK, anchor='mm', stroke_width=3 * S, stroke_fill=PARCH)
    d.text(P(.28, .30), 'Duero', font=F(I, 30), fill=RIVER, anchor='mm', stroke_width=3 * S, stroke_fill=PARCH)
    d.text(P(.75, .72), 'Merdancho', font=F(I, 28), fill=RIVER, anchor='mm', stroke_width=3 * S, stroke_fill=PARCH)
    x0, y0, x1, y1 = 1380 * S, 40 * S, 1880 * S, 140 * S
    d.rounded_rectangle((x0, y0, x1, y1), radius=14 * S, fill=PARCH, outline=INK, width=3 * S)
    d.text(((x0 + x1) / 2, y0 + 34 * S), 'El cerco de Numancia', font=F(B, 30), fill=INK, anchor='mm')
    d.text(((x0 + x1) / 2, y0 + 70 * S), '134-133 antes de Cristo · esquema', font=F(I, 22), fill=(110, 70, 50, 255), anchor='mm')
    for k, w_ in ((10, 6), (22, 2)):
        d.rectangle((k * S, k * S, W * S - k * S, H * S - k * S), outline=INK, width=w_ * S)
    save(im, 'numancia_base.png')
    # the 9 km wall with towers
    loop = smooth_loop([(.16, .14), (.5, .06), (.84, .14), (.92, .46), (.78, .84), (.46, .9), (.14, .78), (.08, .44)], 4)
    im, d = canvas(); pts = [P(*p) for p in loop]
    d.line(pts + [pts[0]], fill=INK, width=14 * S, joint='curve'); d.line(pts + [pts[0]], fill=(176, 64, 52, 255), width=9 * S, joint='curve')
    for i in range(0, len(loop), 3):
        x, y = P(*loop[i]); d.rectangle((x - 7 * S, y - 7 * S, x + 7 * S, y + 7 * S), fill=(120, 90, 60, 255), outline=INK, width=2 * S)
    d.text(P(.5, .03), 'muralla de ~9 km', font=F(B, 28), fill=PARCH, anchor='mm', stroke_width=4 * S, stroke_fill=INK)
    save(im, 'numancia_wall.png')
    # seven camps
    im, d = canvas()
    for i, (x, y) in enumerate([(.30, .09), (.70, .10), (.90, .30), (.88, .62), (.62, .88), (.30, .86), (.10, .58)]):
        X, Y = P(x, y); w_ = 46 * S
        d.rectangle((X - w_, Y - w_ * .7, X + w_, Y + w_ * .7), fill=(196, 70, 58, 255), outline=INK, width=4 * S)
        d.line((X - w_, Y, X + w_, Y), fill=INK, width=2 * S); d.line((X, Y - w_ * .7, X, Y + w_ * .7), fill=INK, width=2 * S)
        d.text((X, Y + w_ * .7 + 18 * S), f'castra {i + 1}', font=F(I, 20), fill=INK, anchor='mm', stroke_width=3 * S, stroke_fill=PARCH)
    save(im, 'numancia_camps.png')
    # river blocked: timber barrier with blades where the wall crosses the rivers
    im, d = canvas()
    for x, y, ang in ((.235, .14, 15), (.26, .9, -20), (.88, .64, 85)):
        X, Y = P(x, y); a_ = math.radians(ang); dx, dy = math.cos(a_) * 70 * S, math.sin(a_) * 70 * S
        d.line((X - dx, Y - dy, X + dx, Y + dy), fill=INK, width=18 * S); d.line((X - dx, Y - dy, X + dx, Y + dy), fill=(150, 104, 62, 255), width=12 * S)
        for k in range(-3, 4):
            px, py = X + dx * k / 3.5, Y + dy * k / 3.5
            d.polygon([(px, py - 14 * S), (px + 6 * S, py), (px, py + 14 * S), (px - 6 * S, py)], fill=(200, 204, 210, 255), outline=INK)
    d.text(P(.5, .97), 'río bloqueado', font=F(B, 26), fill=PARCH, anchor='mm', stroke_width=4 * S, stroke_fill=INK)
    save(im, 'numancia_river.png')


def blurs():
    for src, name in (('iberia_clean.png', 'bg_iberia_blur.png'), ('galia.png', 'bg_galia_blur.png')):
        Image.open(EP / 'maps' / src).convert('RGB').filter(ImageFilter.GaussianBlur(14)).save(OUT / name)
    for src, name in (('SCN_SENADO.jpg', 'bg_senado_blur.png'),):
        Image.open(EP / 'ai' / 'raw' / src).convert('RGB').resize((W, H)).filter(ImageFilter.GaussianBlur(10)).save(OUT / name)


RECIPES = {
    'valle': {"seed": 8, "items": [
        {"type": "sky", "top": "#8FB3CC", "bottom": "#E9DDB8", "clouds": 3, "cloud_y": [0.04, 0.15], "seed": 3},
        {"type": "mountains", "y": 0.42, "amp": 0.2, "color": "#8C9AA8", "haze": 0.5, "seed": 4, "blur": 1.5},
        {"type": "shape", "pts": [[-0.02, 0.05], [0.12, 0.12], [0.26, 0.3], [0.36, 0.62], [0.42, 1.02], [-0.02, 1.02]], "color": "#7B6E52", "strata": 40, "seed": 2},
        {"type": "shape", "pts": [[1.02, 0.08], [0.88, 0.14], [0.74, 0.32], [0.64, 0.62], [0.58, 1.02], [1.02, 1.02]], "color": "#86775A", "strata": 40, "seed": 5},
        {"type": "ground", "y": 0.66, "color": "#A99766", "color2": "#8F7E52", "seed": 6},
        {"type": "path", "pts": [[0.36, 1.05], [0.46, 0.82], [0.5, 0.7], [0.52, 0.62]], "width": 0.08, "color": "#C7AE78"},
        {"type": "cypress", "pts": [[0.08, 0.36, 0.12], [0.16, 0.42, 0.1], [0.84, 0.4, 0.12], [0.92, 0.34, 0.1]], "color": "#33503A"},
        {"type": "bushes", "y0": 0.3, "y1": 0.55, "n": 14, "color": "#5C6E40", "seed": 7}]},
    'cantabria': {"seed": 9, "items": [
        {"type": "sky", "top": "#7E97A8", "bottom": "#CFD3CC", "overcast": 2, "cloud": "#A3ABB0", "cloud_y": [0.0, 0.25], "seed": 6},
        {"type": "mountains", "y": 0.44, "amp": 0.26, "color": "#7D8C8C", "haze": 0.45, "seed": 3, "blur": 1.5},
        {"type": "hills", "y": 0.6, "amp": 0.12, "color": "#5F7D52", "haze": 0.15, "trees": 60, "seed": 5},
        {"type": "hills", "y": 0.8, "amp": 0.08, "color": "#6E8B57", "trees": 30, "seed": 8},
        {"type": "path", "pts": [[-0.05, 0.95], [0.4, 0.9], [0.8, 0.92], [1.05, 0.88]], "width": 0.07, "color": "#B49F72"}]},
    'segeda': {"seed": 4, "items": [
        {"type": "sky", "top": "#86AFCF", "bottom": "#F0DDB0", "clouds": 4, "cloud_y": [0.05, 0.22], "seed": 2},
        {"type": "hills", "y": 0.5, "amp": 0.06, "color": "#B9A46E", "haze": 0.3, "trees": 20, "seed": 3, "blur": 1},
        {"type": "shape", "pts": [[0.05, 0.85], [0.2, 0.62], [0.4, 0.56], [0.62, 0.56], [0.82, 0.62], [0.98, 0.85]], "color": "#B79C62", "seed": 4},
        {"type": "city", "x0": 0.26, "x1": 0.74, "y": 0.58, "height": 0.07, "domes": 0, "haze": 0, "seed": 9},
        {"type": "wall", "x0": 0.2, "x1": 0.5, "y_top": 0.6, "y_base": 0.72, "towers": [0.22], "tower_w": 0.05, "tower_h": 0.06, "seed": 3},
        {"type": "wall", "x0": 0.5, "x1": 0.66, "y_top": 0.66, "y_base": 0.72, "crenel": False, "seed": 4},
        {"type": "ground", "y": 0.8, "color": "#C8AE72", "color2": "#AE945C", "seed": 5},
        {"type": "rocks", "pts": [[0.69, 0.74, 0.03], [0.72, 0.745, 0.025], [0.75, 0.74, 0.03], [0.7, 0.72, 0.02]], "color": "#C9B48E"}]},
    'plano': {"seed": 2, "items": [
        {"type": "sky", "top": "#86AFCF", "bottom": "#F0DDB0", "clouds": 4, "cloud_y": [0.05, 0.22], "seed": 5},
        {"type": "mountains", "y": 0.5, "amp": 0.1, "color": "#9AA6B2", "haze": 0.55, "seed": 2, "blur": 2},
        {"type": "ground", "y": 0.56, "color": "#B8A66C", "color2": "#A08F58", "seed": 3}]},
}

if __name__ == '__main__':
    numancia(); blurs()
    (EP / 'paint').mkdir(exist_ok=True)
    for k, v in RECIPES.items():
        (EP / 'paint' / f'{k}.json').write_text(json.dumps(v, indent=1), encoding='utf-8')
    print('ok')
