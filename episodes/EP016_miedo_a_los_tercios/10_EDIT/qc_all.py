import sys; sys.argv = ["x", "list"]; sys.path.insert(0, ".")
from PIL import Image, ImageDraw, ImageFont
from ep10 import SC, frame
f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
for b in range(0, len(SC), 24):
    sel = SC[b:b + 24]; sheet = Image.new("RGB", (1920, 270 * 6)); d = ImageDraw.Draw(sheet)
    for i, s in enumerate(sel):
        try: im = frame(s, s["D"] * 0.55).resize((480, 270))
        except Exception as e: print("ERR", s["id"], e); continue
        sheet.paste(im, ((i % 4) * 480, (i // 4) * 270)); d.text(((i % 4) * 480 + 5, (i // 4) * 270 + 3), f"{s['id']} {s['name']}", font=f, fill=(255, 230, 80))
    sheet.save(f"qc/all_{b // 24:02d}.jpg", quality=84); print("sheet", b // 24, flush=True)
