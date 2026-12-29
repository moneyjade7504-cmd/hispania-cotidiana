import sys; sys.path.insert(0, '.')
from stage import BG
from PIL import Image
names = ["numancia", "numancia_dusk", "numancia_snow", "numancia_burnt", "llanura", "muralla", "calle_n", "campamento", "circun", "circun_night", "rio_cerrado", "segeda",
         "roma", "yacimiento", "casa_celt", "senado", "museo", "teatro"]
cols = 6; out = Image.new("RGB", (cols * 320, 3 * 180))
for i, n in enumerate(names):
    out.paste(BG[n](1.0).resize((320, 180), Image.LANCZOS), ((i % cols) * 320, (i // cols) * 180))
out.save("qc/plates8.png"); print("ok")
