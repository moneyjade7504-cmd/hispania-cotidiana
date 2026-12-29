"""Model sheet v01 for EP003_INK (04_CHARACTER_BIBLE/model_sheet_v01.png)."""
import sys
from anim import *

def main():
    img = paper(seed=4)
    pen = Pen(boil=0)
    pen.text((W / 2, 60), 'EP003 · INK ANIMATIC · MODEL SHEET v01', font('segoeuib.ttf', 40), CHAR)
    y = 520; h = 360
    figure(pen, 'legionary', 190, y, h, pose(age=0, pilum=True, R=(52, -150)))
    figure(pen, 'legionary', 470, y, h, pose(age=1, brow=-.3, mouth='frown'))
    figure(pen, 'legionary', 750, y, h, pose(age=2, eyes='half', mouth='line', brow=-.5))
    figure(pen, 'legionary_b', 1030, y, h, pose(sword=True, R=(70, -150), mouth='grit', brow_in=1), flip=True)
    figure(pen, 'celtiberian', 1320, y, h, pose(R=(86, -190), rhand='open', brow=.4, mouth='open'), flip=True)
    cx = 1620; sd = horse(pen, cx, y, 170, phase=.3, color=ASH)
    figure(pen, 'cesar', sd[0], sd[1] + 118 * 230 / 360, 230, pose(shield=False, mounted=True, R=(70, -150), L=(40, -140)))
    for x, t in ((190, 'LEGIONARIO A · joven'), (470, 'A · edad 1'), (750, 'A · edad 2'), (1030, 'LEGIONARIO B'), (1320, 'CELTÍBERO'), (1640, 'CÉSAR (a caballo)')):
        pen.text((x, y + 40), t, font('segoeuib.ttf', 24), CHAR)
    # expressions row
    ex = [('neutral', {}), ('determinado', dict(brow=-.4, brow_in=.8, mouth='grit')), ('preocupado', dict(brow=.7, brow_in=-.8, mouth='frown')),
          ('cansado', dict(eyes='half', brow=-.2, mouth='line')), ('sorpresa', dict(eyes='wide', brow=1.2, mouth='open')), ('sombrío', dict(eyes='half', brow=-.6, brow_in=.6, mouth='frown'))]
    for i, (n, kw) in enumerate(ex):
        x = 170 + i * 300
        figure(pen, 'legionary', x, 1010, 330, pose(shield=False, **kw))
        pen.text((x, 1040), n, font('segoeuib.ttf', 22), CHAR)
    # silhouette crowd sample
    for i in range(5):
        figure(pen, 'legionary', 1880 - i * 26, 1010, 120, pose(silhouette=NIGHT, walk=i * .4))
    out = comp(img, pen.result())
    p = ROOT / '04_CHARACTER_BIBLE' / 'model_sheet_v01.png'; out.save(p); print(p)

if __name__ == '__main__':
    main()
