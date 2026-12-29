import sys; sys.path.insert(0, ".")
from PIL import Image, ImageDraw, ImageFont
import stage
names = ["pavia", "pavia_asedio@golden", "milan", "murallas_pv", "mirabello@night", "mirabello_brecha@fog", "parque@fog", "parque_abierto@overcast",
         "campo_fr", "campo_imp@dusk" if "campo_imp@dusk" in stage.BG else "campo_imp@sunset", "lujanes", "bidasoa", "mar", "prision", "tienda", "sala", "mirabello_hoy", "lujanes_hoy"]
sheet = Image.new("RGB", (1920, 1080 * 2)); f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22); d = ImageDraw.Draw(sheet)
for i, n in enumerate(names):
    im = stage.BG[n](0.5).resize((480, 270)); x, y = (i % 4) * 480, (i // 4) * 270 * 1
    sheet.paste(im, (x, y)); d.text((x + 6, y + 4), n, font=f, fill=(255, 230, 80))
sheet.crop((0, 0, 1920, 270 * 5)).save("qc/plates25.jpg", quality=82); print("ok")
