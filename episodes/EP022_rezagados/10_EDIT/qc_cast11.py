import sys; sys.path.insert(0, "."); sys.stdout.reconfigure(encoding="utf-8")
from PIL import Image, ImageDraw, ImageFont
from ink import Pen, W, H
from civil import civ, pose
from acts import Hum
import stage, cast11
f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18); bgc = (236, 226, 200, 255)
def flat(pen, box=None):
    im = Image.new("RGBA", (W, H), bgc); im.alpha_composite(pen.img.resize((W, H))); im = im.convert("RGB"); return im.crop(box) if box else im
kinds = [(k, 1) for k in ("falangita", "caballero_med", "suizo95", "piquero95", "rodelero95", "arcabucero03", "suizo22", "arcabucero22", "piquero22", "lansquenete22", "coselete", "pica_seca", "arcabucero36", "mosquetero67", "piquero99", "fusilero04")]
names = ["gran_capitan", "lautrec", "colonna", "carlos36", "londono", "eguiluz", "felipe5", "host"]
L = [cast11.make(*k) for k in kinds] + names; sheet = Image.new("RGB", (1920, 1290), bgc[:3]); d = ImageDraw.Draw(sheet)
for r in range(3):
    pen = Pen()
    for c, who in enumerate(L[r * 8:r * 8 + 8]): civ(pen, who, pose(), 80 + c * 238, 900, 330, 1, view="side"); civ(pen, who, pose(), 185 + c * 238, 900, 280, 1, view="front")
    sheet.paste(flat(pen, (0, 500, 1920, 930)), (0, r * 430))
    for c, who in enumerate(L[r * 8:r * 8 + 8]): d.text((20 + c * 238, r * 430 + 4), f"{who} {cast11.era_of(who)}", font=f, fill=(90, 40, 30))
sheet.save("qc/cast11.jpg", quality=86)
s2 = Image.new("RGB", (1920, 1080), bgc[:3])
for i, (a, t, kw) in enumerate((("alto", 1, {}), ("calar", 0.85, dict(at=0.5)), ("guardia", 1, dict(show=True, t_left=0.5, t_butt=0.2)), ("bote", 0.4, dict(t1=0.1, t2=1, t3=2, t4=3)), ("bote", 4, dict(t1=0.1, t2=1, t3=2, t4=3)), ("recibe", 1, {}))):
    pen = Pen(); Hum(cast11.make("coselete", 3 + i), 420, 1000, 460, 1, a, **kw).draw(pen, t, 5, "day"); s2.paste(flat(pen).resize((640, 360)), ((i % 3) * 640, (i // 3) * 360))
s2.crop((0, 0, 1920, 720)).save("qc/pica.jpg", quality=88); print("ok")
