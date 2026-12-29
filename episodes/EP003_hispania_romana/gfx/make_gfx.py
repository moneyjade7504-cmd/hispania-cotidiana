"""Code-drawn graphics for EP003 (calendar, reason seals, overlays). Run with the kit venv."""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parent
B = 'C:/Windows/Fonts/BOOKOSB.TTF'; I = 'C:/Windows/Fonts/BOOKOSBI.TTF'
INK = (52, 40, 32, 255); PARCH = (236, 222, 186, 255); RED = (150, 38, 32, 255); BRONZE = (184, 137, 60, 255); BRONZE_HI = (226, 192, 116, 255)
S = 2


def F(p, n):
    return ImageFont.truetype(p, round(n * S))


def paper(w, h, seed=1):
    r = np.random.default_rng(seed)
    n = r.random((h // 40 + 2, w // 40 + 2)).astype(np.float32)
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((w, h), Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(30))).astype(np.float32) / 255
    a = np.zeros((h, w, 4), np.float32); a[..., :3] = np.array(PARCH[:3]) * (.9 + .12 * n[..., None]); a[..., 3] = 255
    yy, xx = np.mgrid[0:h, 0:w]; q = ((xx / w - .5) ** 2 + (yy / h - .5) ** 2) * 2.2
    a[..., :3] *= (1 - .25 * q ** 1.6)[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def calendar():
    """Roman wall calendar page: IANVARIVS / KAL(endae) = 1 ENERO."""
    w, h = 640 * S, 780 * S
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    pg = paper(w - 40 * S, h - 60 * S, 3); m = Image.new('L', pg.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, pg.width, pg.height), radius=18 * S, fill=255)
    im.paste(pg, (20 * S, 40 * S), m)
    d.rounded_rectangle((20 * S, 40 * S, w - 20 * S, h - 20 * S), radius=18 * S, outline=INK, width=5 * S)
    d.rectangle((20 * S, 40 * S, w - 20 * S, 170 * S), fill=RED, outline=INK, width=5 * S)
    for x in range(80, 600, 90):  # binding rings
        d.ellipse(((x - 12) * S, 18 * S, (x + 12) * S, 62 * S), outline=(90, 90, 96, 255), width=6 * S)
    d.text((w / 2, 108 * S), 'IANVARIVS', font=F(B, 60), fill=PARCH, anchor='mm', stroke_width=2 * S, stroke_fill=INK)
    d.text((w / 2, 380 * S), '1', font=F(B, 300), fill=INK, anchor='mm')
    d.text((w / 2, 590 * S), 'ENERO', font=F(B, 92), fill=RED, anchor='mm', stroke_width=2 * S, stroke_fill=INK)
    d.text((w / 2, 690 * S), 'KALENDAE IANVARIAE', font=F(I, 34), fill=(110, 76, 50, 255), anchor='mm')
    im.resize((w // S, h // S), Image.Resampling.LANCZOS).save(OUT / 'calendar.png')


def cloth():
    """Red velvet cloth that hides the calendar, with a big question mark."""
    w, h = 700 * S, 860 * S
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    pts = [(10 * S, 20 * S)] + [((10 + k * 68) * S, (20 + (8 if k % 2 else 0)) * S) for k in range(1, 10)] + [(690 * S, 20 * S), (680 * S, 840 * S)]
    pts += [((690 - k * 68) * S, (840 + (14 if k % 2 else 0)) * S) for k in range(1, 10)] + [(20 * S, 846 * S)]
    d.polygon(pts, fill=(124, 30, 34, 255), outline=INK, width=5 * S)
    for k in range(1, 9):  # folds
        x = (40 + k * 76) * S
        d.line([(x, 30 * S), (x + 14 * S, 430 * S), (x - 8 * S, 830 * S)], fill=(92, 20, 24, 255), width=10 * S)
        d.line([(x + 14 * S, 30 * S), (x + 26 * S, 430 * S), (x + 6 * S, 830 * S)], fill=(156, 48, 50, 255), width=4 * S)
    d.text((w / 2, h / 2), '?', font=F(B, 380), fill=(236, 210, 140, 255), anchor='mm', stroke_width=6 * S, stroke_fill=INK)
    im.resize((w // S, h // S), Image.Resampling.LANCZOS).save(OUT / 'cloth.png')


def seal(n, label, special=False):
    """Bronze medallion with a Roman numeral; the fifth one shows SPQR cracked in two."""
    w = h = 300 * S; im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); c = w / 2
    for r, col in ((140, INK), (134, BRONZE), (112, INK), (108, (122, 32, 28, 255) if special else (150, 112, 52, 255))):
        d.ellipse((c - r * S, c - r * S, c + r * S, c + r * S), fill=col)
    for k in range(24):  # rim beads
        a = 2 * math.pi * k / 24; x, y = c + math.cos(a) * 123 * S, c + math.sin(a) * 123 * S
        d.ellipse((x - 5 * S, y - 5 * S, x + 5 * S, y + 5 * S), fill=BRONZE_HI)
    if special:
        d.text((c, c - 8 * S), 'SPQR', font=F(B, 62), fill=BRONZE_HI, anchor='mm', stroke_width=2 * S, stroke_fill=INK)
        d.line([(c + 6 * S, c - 100 * S), (c - 10 * S, c - 40 * S), (c + 12 * S, c + 10 * S), (c - 8 * S, c + 60 * S), (c + 4 * S, c + 104 * S)], fill=INK, width=6 * S)
    else:
        d.text((c, c - 8 * S), n, font=F(B, 110), fill=BRONZE_HI, anchor='mm', stroke_width=3 * S, stroke_fill=INK)
    d.text((c, c + 74 * S), label, font=F(I, 26), fill=PARCH, anchor='mm', stroke_width=2 * S, stroke_fill=INK)
    im.resize((w // S, h // S), Image.Resampling.LANCZOS).save(OUT / f'seal_{n}.png')


def full_dark(alpha=.55):
    a = np.zeros((1080, 1920, 4), np.uint8); yy, xx = np.mgrid[0:1080, 0:1920]
    q = np.clip(((xx / 1920 - .5) ** 2 + (yy / 1080 - .5) ** 2) * 2.4, 0, 1)
    a[..., 3] = (255 * (alpha * .6 + alpha * .6 * q)).clip(0, 255).astype(np.uint8)
    Image.fromarray(a).save(OUT / 'dark.png')


def blurred(src, out, k=14):
    Image.open(src).convert('RGB').filter(ImageFilter.GaussianBlur(k)).save(OUT / out)


if __name__ == '__main__':
    calendar(); cloth(); full_dark()
    for n in ('I', 'II', 'III', 'IV'):
        seal(n, '')
    seal('V', '', special=True)
    blurred(OUT.parent / 'maps' / 'mediterraneo.png', 'bg_blur.png')
    print('ok')
