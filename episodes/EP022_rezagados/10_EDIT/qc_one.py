import sys; sys.path.insert(0, '.')
import ep8
from PIL import Image
ids = sys.argv[1].split(","); us = [0.5]
tiles = [ep8.frame(s, s["D"] * 0.6).resize((640, 360), Image.LANCZOS) for s in ep8.SC if s["name"] in ids]
out = Image.new("RGB", (640 * len(tiles), 360))
for i, im in enumerate(tiles): out.paste(im, (i * 640, 0))
out.save(sys.argv[2])
