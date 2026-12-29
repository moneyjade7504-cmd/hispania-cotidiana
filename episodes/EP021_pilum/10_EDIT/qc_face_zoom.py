import sys; sys.path.insert(0, ".")
from PIL import Image
from ink import Pen, W, H
from civil import civ, pose
import cast25
rows = [("francisco", dict()), ("margarita", dict(mouth="smile")), ("carlos", dict(eyes="wink", mouth="smile")), ("principe1", dict(brow="sad", mouth="sad")),
        ("leyva", dict(brow="angry", mouth="talk", mouth_open=0.7)), ("luisa", dict(eyes="half", brow="worried"))]
sheet = Image.new("RGB", (1920, 720), (236, 226, 200))
for i, (who, kw) in enumerate(rows):
    pen = Pen(); civ(pen, who, pose(**kw), 960, 2600, 2600, 1, view="front")
    im = Image.new("RGBA", (W, H), (236, 226, 200, 255)); im.alpha_composite(pen.img.resize((W, H)))
    sheet.paste(im.convert("RGB").crop((660, 0, 1260, 720)).resize((320, 384)), ((i % 6) * 320, 0))
pen = Pen()
for k, view in enumerate(("side", "front34", "front", "back34", "back")):
    civ(pen, "francisco", pose(), 220 + k * 380, 1000, 760, 1, view=view)
im = Image.new("RGBA", (W, H), (236, 226, 200, 255)); im.alpha_composite(pen.img.resize((W, H)))
sheet.paste(im.convert("RGB").crop((0, 200, 1920, 1080)).resize((1920 * 336 // 880, 336)), (0, 384))
sheet.save("qc/face_zoom.jpg", quality=88)
