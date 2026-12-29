import sys; sys.path.insert(0, '.')
from stage import BG
from PIL import Image
names = ["alcoba", "hogar", "despensa", "telar_int", "molino_int", "enfermo", "matanza_yard", "tercia", "plaza", "plaza_fiesta", "corral", "street_b"]
out = Image.new("RGB", (4 * 480, 3 * 270))
for i, n in enumerate(names):
    out.paste(BG[n](1.0).resize((480, 270), Image.LANCZOS), ((i % 4) * 480, (i // 4) * 270))
out.save("qc/plates_v02.png"); print("ok")
