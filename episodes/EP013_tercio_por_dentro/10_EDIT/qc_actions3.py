import sys; sys.path.insert(0, ".")
from PIL import Image
from ink import Pen, W, H
from acts import Hum
import cast25, actions3
rows = [[("arcabuz", "arcabucero_01", t) for t in (0.5, 1.2, 1.4, 1.9, 3.0, 4.6)],
        [("pike", "lansquenete_01", 0.4), ("pike_up", "piquero_es_01", 0), ("dig", "zapador_01", 0.3), ("quill", "francisco_preso", 1), ("kneel_up", "francisco_helm", 0.6), ("kneel_surrender", "francisco_helm", 2)],
        [("gout_sit", "leyva", 0.8), ("point", "pescara", 0.2), ("lift_king", "urbieta", 0.9), ("read_letter", "luisa", 0), ("kneel_pray", "carlos", 0), ("cannon", None, 0.1)]]
for k in ("arcabucero", "lansquenete", "piquero_es", "zapador"): cast25.make(k, 1)
sheet = Image.new("RGB", (1920, 810), (236, 226, 200))
for r, row in enumerate(rows):
    for c, (act, who, t) in enumerate(row):
        pen = Pen()
        if act == "cannon": actions3.cannon(pen, 800, 900, 70, t, 1, fire_at=0.0)
        else: Hum(who, 760, 900, 420, 1, act, weapon="estoque" if act == "kneel_surrender" else None).draw(pen, t, 6, "day")
        bg = Image.new("RGBA", (W, H), (236, 226, 200, 255)); bg.alpha_composite(pen.img.resize((W, H)))
        sheet.paste(bg.convert("RGB").crop((560, 420, 1200, 960)).resize((320, 270)), (c * 320, r * 270))
sheet.save("qc/actions3.jpg", quality=85); print("ok")
