"""turnaround of the fighting acts: 8 directions x acts"""
import sys; sys.path.insert(0, '.')
from PIL import Image
from ink import Pen, W, H
from acts import Hum
import cast11
V = [("front", 1), ("front34", 1), ("side", 1), ("back34", 1), ("back", 1), ("back34", -1), ("side", -1), ("front34", -1)]
R = [("coselete", "alto", {}, 1), ("coselete", "guardia", {}, 1), ("suizo22", "bote", dict(t1=-9, t2=-9, t3=-9, t4=-9), 1), ("coselete", "recibe", {}, 1), ("arcabucero22", "descarga", dict(fires=[0.9]), 1), ("arcabucero36", "descarga", dict(fires=[-0.6]), 1), ("fusilero04", "bayoneta", dict(at=-5), 1)]
sh = Image.new("RGB", (8 * 300, len(R) * 300), (214, 206, 180))
for r, (kd, act, kw, n) in enumerate(R):
    for c, (v, d) in enumerate(V):
        p = Pen(); Hum(cast11.make(kd, 1), 960, 800, 360, d, act, view=v, **kw).draw(p, 1.0, 3.0); s = p.img.width / W
        sh.paste(im := p.img.crop((int(960 * s - 280 * s), int(290 * s), int(960 * s + 280 * s), int(850 * s))).resize((300, 300)), (c * 300, r * 300), im)
sh.save("qc/dir8.jpg", quality=88)
