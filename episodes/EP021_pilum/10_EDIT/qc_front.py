import sys; sys.path.insert(0, ".")
from PIL import Image, ImageDraw, ImageFont
from ink import Pen, W, H
from civil import civ, pose, CAST
import cast25, outfits, stage
names = sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] else ["francisco", "francisco_helm", "carlos", "leyva", "pescara", "frundsberg", "margarita", "principe1",
                                                         cast25.make("arcabucero", 1), cast25.make("lansquenete", 2), cast25.make("gendarme", 1), "luisa"]
out = sys.argv[2] if len(sys.argv) > 2 else "qc/front_before.jpg"
sheet = Image.new("RGB", (1920, 1080), (236, 226, 200)); f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
for i, who in enumerate(names):
    pen = Pen(); P = pose(mouth="smile" if i % 3 == 0 else "line")
    civ(pen, who, P, 960, 1500, 1400, 1, view="front")
    im = Image.new("RGBA", (W, H), (236, 226, 200, 255)); im.alpha_composite(pen.img.resize((W, H)))
    im = im.convert("RGB").crop((560, 0, 1360, 600)).resize((480, 360))
    sheet.paste(im, ((i % 4) * 480, (i // 4) * 360)); ImageDraw.Draw(sheet).text(((i % 4) * 480 + 6, (i // 4) * 360 + 4), who, font=f, fill=(60, 40, 30))
sheet.save(out, quality=88); print(out)
