import sys; sys.path.insert(0, '.')
from PIL import Image
from stage import BG
import land
modes = ["morning", "day", "golden", "sunset", "night"]
sheet = Image.new("RGB", (10 * 192, 6 * 108))
for c, k in enumerate(land.KINDS):
    for r, m in enumerate(["day"] + modes):
        name = f"land_{k}_{1 + r % 3}" + ("" if r == 0 else f"@{m}")
        sheet.paste(BG[name](2.0).resize((192, 108), Image.LANCZOS), (c * 192, r * 108))
sheet.save("qc/land.jpg", quality=86); print(sum(1 for k in BG if k.startswith("land_")), "landscape backgrounds")
