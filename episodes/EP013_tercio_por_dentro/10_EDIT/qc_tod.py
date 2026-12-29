import sys, time; sys.path.insert(0, '.')
from PIL import Image
from stage import BG
import tod
modes = list(tod.MODES); names = ["numancia", "llanura", "calle_n"]
print(sum(1 for k in BG if "@" in k), "time-of-day backgrounds")
sheet = Image.new("RGB", (len(modes) * 240, len(names) * 135))
t0 = time.time()
for r, n in enumerate(names):
    for c, m in enumerate(modes):
        sheet.paste(BG[f"{n}@{m}"](2.0).resize((240, 135), Image.LANCZOS), (c * 240, r * 135))
sheet.save("qc/tod.jpg", quality=86); print("ok", round(time.time() - t0, 1), "s")
