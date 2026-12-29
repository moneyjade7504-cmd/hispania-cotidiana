import sys; sys.path.insert(0, ".")
from PIL import Image, ImageDraw, ImageFont
from ink import Pen, W, H
from civil import civ, pose
from acts import Hum
import cast43, outfits, arms, actions3, horse
names = ["fontaine", "melo", "enghien", "enghien_casco", "gassion", "isenburg", "alburquerque", "felipe4", "luis14", "ana", "mazarino", "renaudot",
         cast43.make("mosquetero", 1), cast43.make("mosquetero", 2), cast43.make("piquero43", 1), cast43.make("coracero_es", 1), cast43.make("coracero_fr", 1), cast43.make("mosquetero_fr", 3)]
sheet = Image.new("RGB", (1920, 1620), (236, 226, 200)); f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18); dr = ImageDraw.Draw(sheet)
for row in range(3):
    pen = Pen()
    for ci, who in enumerate(names[row * 6:row * 6 + 6]):
        x = 150 + ci * 320
        civ(pen, who, pose(), x - 50, 900, 320, 1, view="side")
        civ(pen, who, pose(), x + 70, 900, 260, 1, view="front")
        sh, wp = outfits.KIT.get(who, (None, None))
    bg = Image.new("RGBA", (W, H), (236, 226, 200, 255)); bg.alpha_composite(pen.img.resize((W, H)))
    sheet.paste(bg.convert("RGB").crop((0, 450, 1920, 990)), (0, row * 540))
    for ci, who in enumerate(names[row * 6:row * 6 + 6]): dr.text((40 + ci * 320, row * 540 + 6), who, font=f, fill=(60, 40, 30))
sheet.save("qc/cast43.jpg", quality=85)
pen = Pen()
Hum(cast43.make("mosquetero", 5), 300, 900, 380, 1, "mosquete", fire_at=0.2).draw(pen, 0.3, 4, "day")
Hum(cast43.make("mosquetero", 6), 700, 900, 380, 1, "mosquete", per=5.0, off=3.0).draw(pen, 0.3, 4, "day")
actions3.sedan_chair(pen, 1100, 900, 380, 1); Hum("fontaine", 1100, 900, 380, 1, "gout_sit").draw(pen, 0.4, 4, "day")
horse.Rider(cast43.make("coracero_fr", 7), 1600, 900, 340, -1, "trot", weapon="pistol", hcol="bay", speed=0, fire_per=1.0).draw(pen, 0.4, 4, "day")
bg = Image.new("RGBA", (W, H), (236, 226, 200, 255)); bg.alpha_composite(pen.img.resize((W, H))); bg.convert("RGB").crop((0, 380, 1920, 940)).save("qc/acts43.jpg")
print("ok")
