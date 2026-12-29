"""Key the plain beige background out of every CHR_*.jpg and write transparent PNGs to cut/."""
import sys
from pathlib import Path
sys.path.insert(0, r'D:/claude/unfolded-history-studio-v2')
from engine.render import key_background, open_rgba
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
f = ImageFont.truetype('arialbd.ttf', 18)
files = sorted((HERE / 'raw').glob('CHR_*.jpg'))
W = Image.new('RGBA', (7 * 200, 2 * 360), (40, 60, 70, 255))
for i, p in enumerate(files):
    im = key_background(open_rgba(p), 30)
    im = im.crop(im.getchannel('A').getbbox())
    im.save(HERE / 'cut' / f'{p.stem}.png')
    t = im.copy(); t.thumbnail((195, 350))
    W.alpha_composite(t, ((i % 7) * 200 + 100 - t.width // 2, (i // 7) * 360 + 355 - t.height))
    ImageDraw.Draw(W).text(((i % 7) * 200 + 4, (i // 7) * 360 + 4), p.stem[4:], font=f, fill=(255, 230, 90))
W.save(HERE / '_cut_check.png')
print(len(files), 'cut')
