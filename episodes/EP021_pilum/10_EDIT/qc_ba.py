import os, sys; sys.path.insert(0, '.')
import full
from PIL import Image
ids = sys.argv[2].split(","); tag = sys.argv[1]
for sid in ids:
    s = next(x for x in full.SC if x["id"] == sid)
    full.FUN[sid](s["D"] * 0.5, s["D"]).resize((960, 540), Image.LANCZOS).save(f"qc/ba/{sid}_{tag}.png")
