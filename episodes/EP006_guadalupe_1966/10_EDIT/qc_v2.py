import sys; sys.path.insert(0, ".")
from villa2 import *
from people import stripe_fill
import villa2; villa2.stripe_fill = stripe_fill
tests = []
def T(fn):
    img = Image.new("RGB", (W, H), (200, 190, 170)); pen = Pen(); fn(pen); tests.append(composite(img, pen.result()).resize((640, 360)))
T(lambda p: (tepeyac(p, 1.0, roses=0.8), apparition(p, 960, 330, 0.8, 1.0, 1.0)))
T(lambda p: (colonial_room(p, 1.0), tilma(p, 960, 560, 0.9, 1.0, 1.0, 0.8, 0.5)))
T(lambda p: valle_map(p, 1.0))
T(lambda p: centro_map(p, 1.0))
T(lambda p: (tren(p, 900, 800, 1.0, 1.0), camion(p, 1500, 1000, 0.7), bicicleta(p, 300, 1000, 1.0, 1.0), estandarte(p, 160, 900, 1.0, 1.0, "PUEBLA")))
T(lambda p: (basilica_nueva(p, 960, 900, 0.9, "day", 1.0)))
T(lambda p: (puesto(p, 450, 1000, 1.0, "gorditas", 1.0), puesto(p, 1400, 1000, 1.0, "tamales", 1.0)))
T(lambda p: (telon(p, 800, 1000, 1100, 800, 1.0), caballito(p, 700, 1060, 0.9), camara_cajon(p, 1600, 1060, 1.0, 1.0)))
T(lambda p: (altar_1921(p, 1.0, 0.7, 0.4), crucifijo(p, 1500, 950, 1.0, 1.0, 1.0)))
T(lambda p: (east_la(p, 1.0), carro_alegorico(p, 960, 1060, 1.1, 1.0)))
T(lambda p: tv_room(p, 1.0, Image.new("RGB", (400, 300), (120, 120, 120))))
sh = Image.new("RGB", (1920, 1440))
for i, im in enumerate(tests): sh.paste(im, ((i % 3) * 640, (i // 3) * 360))
sh.save("qc/v2_assets.png"); print("ok")
