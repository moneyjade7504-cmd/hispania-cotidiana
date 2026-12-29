"""EP004 graphics: book, ledger stack, blurred backdrops."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
OUT = Path(__file__).resolve().parent; EP = OUT.parent
B = 'C:/Windows/Fonts/BOOKOSB.TTF'; I = 'C:/Windows/Fonts/BOOKOSBI.TTF'; INK = (52, 40, 32, 255)
S = 2
def F(p, n): return ImageFont.truetype(p, n * S)
# book (generic hardcover with the real title of Parker's study)
W, H = 700, 900; im = Image.new('RGBA', (W * S, H * S)); d = ImageDraw.Draw(im)
d.rounded_rectangle((40 * S, 20 * S, 680 * S, 880 * S), 18 * S, fill=INK); d.rounded_rectangle((48 * S, 28 * S, 672 * S, 872 * S), 14 * S, fill=(110, 36, 34, 255))
d.rectangle((48 * S, 28 * S, 100 * S, 872 * S), fill=(80, 26, 24, 255))
d.rectangle((140 * S, 120 * S, 630 * S, 124 * S), fill=(215, 172, 76, 255)); d.rectangle((140 * S, 700 * S, 630 * S, 704 * S), fill=(215, 172, 76, 255))
for i, (t, f, y) in enumerate((('The Army of Flanders', F(B, 46), 200), ('and the', F(I, 38), 270), ('Spanish Road', F(B, 58), 330), ('1567-1659', F(I, 38), 440), ('Geoffrey Parker', F(B, 40), 600), ('1972', F(B, 44), 760))):
    w = d.textlength(t, font=f); d.text(((385 * S - w / 2), y * S), t, font=f, fill=(240, 222, 170, 255))
im.resize((W, H), Image.Resampling.LANCZOS).save(OUT / 'book.png')
# ledger stack with "411 folios"
W, H = 900, 760; im = Image.new('RGBA', (W * S, H * S)); d = ImageDraw.Draw(im)
for k in range(14):
    y = 700 - k * 26; dx = (k * 37) % 23 - 11
    d.polygon([((120 + dx) * S, (y - 40) * S), ((780 + dx) * S, (y - 40) * S), ((800 + dx) * S, y * S), ((100 + dx) * S, y * S)], fill=(236, 224, 192, 255), outline=INK, width=4 * S)
y = 700 - 14 * 26
d.polygon([(140 * S, (y - 260) * S), (760 * S, (y - 260) * S), (800 * S, y * S), (100 * S, y * S)], fill=(242, 232, 204, 255), outline=INK, width=4 * S)
for j in range(8):
    yy = y - 230 + j * 28; d.line([(190 * S, yy * S), (560 * S, yy * S)], fill=(120, 100, 80, 255), width=3 * S); d.text((600 * S, (yy - 14) * S), f'{(j * 37 + 12) % 90 + 10} esc.', font=F(I, 22), fill=(110, 60, 40, 255))
im.resize((W, H), Image.Resampling.LANCZOS).save(OUT / 'folios.png')
# blurred backdrops for text cards
for n in ('alpes', 'palacio', 'condado', 'noche', 'lorena'):
    b = Image.open(EP / 'paint' / f'{n}.png').convert('RGB').filter(ImageFilter.GaussianBlur(14))
    ImageEnhance.Brightness(b).enhance(.9).save(OUT / f'bg_{n}_blur.png')
print('gfx ok')
