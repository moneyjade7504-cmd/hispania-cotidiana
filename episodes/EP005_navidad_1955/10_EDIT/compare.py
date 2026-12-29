import sys; sys.path.insert(0, '.')
from navidad import *
from people import draw_people
WHO = ["mama", "nino", "nina", "abuela", "vecino", "abuelo"]
H_ = {"mama": 520, "nino": 380, "nina": 350, "abuela": 470, "vecino": 540, "abuelo": 520}
POSES = {"mama": pose(armR=(40, 60, "open"), turn=0.3), "nino": pose(cold=1, mouth="brr", armL=(28, -118, "fist"), armR=(28, -118, "fist"), shoulders_up=1, brows=0.8, brow_shape="concerned"),
         "nina": pose(mouth="sing", armR=(30, 90, "fist"), eyes="closed"), "abuela": pose(mouth="talk", t=0.1, armR=(60, 50, "open"), turn=0.4),
         "vecino": pose(mouth="grin", turn=-0.3), "abuelo": pose(eyes="happy", mouth="laugh")}
for tag, fn in (("old", lambda pen, w, x: draw_person(pen, w, POSES[w], x, 1010, H_[w])),
                ("A", lambda pen, w, x: draw_people(pen, w, POSES[w], x, 1010, H_[w], "A")),
                ("B", lambda pen, w, x: draw_people(pen, w, POSES[w], x, 1010, H_[w] * 1.06, "B"))):
    bg = parchment(); pen = Pen()
    for i, w in enumerate(WHO):
        fn(pen, w, 170 + i * 316)
    img = composite(bg, pen.result())
    Pen_ = Pen(); label(Pen_, (960, 70), {"old": "BẢN CŨ", "A": "A · tròn mềm, đầu to", "B": "B · minh họa thanh mảnh"}[tag], 56, 255, "arialbd.ttf", INK, 5)
    composite(img, Pen_.result()).save(f'qc/cmp_{tag}.png')
print('ok')
