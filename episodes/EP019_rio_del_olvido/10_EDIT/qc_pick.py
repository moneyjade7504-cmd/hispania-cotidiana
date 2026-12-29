import sys; sys.argv = ["x", "list"] + sys.argv[1:]; sys.path.insert(0, ".")
from PIL import Image, ImageDraw, ImageFont
from ep10 import SC, frame
names = sys.argv[2].split(","); out = sys.argv[3]
sel = [s for s in SC if s["name"] in names]
sheet = Image.new("RGB", (1920, 360 * ((len(sel) + 2) // 3))); d = ImageDraw.Draw(sheet); f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 20)
for i, s in enumerate(sel):
    sheet.paste(frame(s, s["D"] * 0.6).resize((640, 360)), ((i % 3) * 640, (i // 3) * 360)); d.text(((i % 3) * 640 + 6, (i // 3) * 360 + 4), s["name"], font=f, fill=(255, 230, 80))
sheet.save(out, quality=86); print(out)
